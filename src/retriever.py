"""Semantic top-k retrieval over the normalized FAISS index."""
import os

from src.embeddings import Embedder
from src.schemas import Evidence
from src.vector_store import ROOT, load_index


class RetrievalError(RuntimeError):
    pass


class Retriever:
    def __init__(self, root=ROOT, store=None, embedder=None):
        self.store = store if store is not None else load_index(root)
        self.embedder = embedder if embedder is not None else Embedder(self.store.manifest.embedding_model)
        if (self.embedder.dimension != self.store.manifest.dimension or
            self.embedder.model_name != self.store.manifest.embedding_model):
            raise RetrievalError("Query embedding model differs from index model.")

    def retrieve(self, query, top_k=None, document_id=None):
        if not isinstance(query, str) or not query.strip():
            raise RetrievalError("Query must not be empty.")
        top_k = int(os.getenv("TOP_K", "5")) if top_k is None else top_k
        if not isinstance(top_k, int) or top_k <= 0:
            raise RetrievalError("top_k must be a positive integer.")
        if document_id is not None and document_id not in {c.document_id for c in self.store.chunks}:
            raise RetrievalError(f"Unknown document ID: {document_id}")
        vector = self.embedder.encode([query.strip()])
        # Exact search over all vectors when a source filter is requested;
        # filtering then taking top-k is equivalent to ranking that subset.
        n = len(self.store.chunks) if document_id is not None else min(top_k, len(self.store.chunks))
        scores, indices = self.store.index.search(vector, n)
        results = []
        for score, index in zip(scores[0], indices[0]):
            if index < 0:
                continue
            chunk = self.store.chunks[int(index)]
            if document_id is not None and chunk.document_id != document_id:
                continue
            results.append(Evidence(chunk=chunk, score=max(-1.0, min(1.0, float(score)))))
            if len(results) == top_k:
                break
        return results


def retrieve(query, top_k=5, document_id=None):
    return Retriever().retrieve(query, top_k, document_id)
