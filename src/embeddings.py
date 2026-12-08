"""Local normalized sentence embeddings."""
import numpy as np
from sentence_transformers import SentenceTransformer

from src.chunking import ChunkConfig


class EmbeddingError(RuntimeError):
    pass


class Embedder:
    def __init__(self, model_name=None):
        self.model_name = model_name or ChunkConfig.from_env().embedding_model
        try:
            self.model = SentenceTransformer(self.model_name, device="cpu")
            self.dimension = int(self.model.get_sentence_embedding_dimension())
            self.max_seq_length = int(self.model.max_seq_length)
        except Exception as exc:
            raise EmbeddingError(f"Could not load embedding model: {exc}") from exc

    def encode(self, texts):
        texts = list(texts)
        if not texts or any(not isinstance(t, str) or not t.strip() for t in texts):
            raise EmbeddingError("Nonempty text inputs are required.")
        try:
            vectors = self.model.encode(
                texts, convert_to_numpy=True, normalize_embeddings=True,
                show_progress_bar=False,
            )
            vectors = np.ascontiguousarray(vectors, dtype=np.float32)
        except Exception as exc:
            raise EmbeddingError(f"Embedding failed: {exc}") from exc
        if vectors.shape != (len(texts), self.dimension):
            raise EmbeddingError("Unexpected embedding shape.")
        if not np.isfinite(vectors).all() or not np.allclose(
            np.linalg.norm(vectors, axis=1), 1.0, atol=1e-4
        ):
            raise EmbeddingError("Embeddings must be finite unit vectors.")
        return vectors


def encode(texts):
    return Embedder().encode(texts)
