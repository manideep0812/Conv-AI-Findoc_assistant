"""Persistent exact cosine index with validated metadata and corpus hashes."""
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import faiss

from src.chunking import ChunkConfig
from src.embeddings import Embedder
from src.ingestion import load_manifest
from src.schemas import Chunk, IndexManifest

ROOT = Path(__file__).resolve().parents[1]


class IndexError_(RuntimeError):
    pass


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def corpus_file_hashes(root):
    root = Path(root)
    manifest = root / "data/dataset_manifest.csv"
    paths = [manifest] + [
        root / "data/documents" / row["filename"]
        for row in load_manifest(manifest)
    ]
    return {str(path.relative_to(root)): file_hash(path) for path in paths}


@dataclass
class VectorStore:
    index: object
    chunks: list[Chunk]
    manifest: IndexManifest


def build_index(chunks, root=ROOT, config=None, embedder=None):
    root = Path(root)
    config = config or ChunkConfig.from_env()
    chunks = list(chunks)
    if not chunks:
        raise IndexError_("Cannot index an empty chunk collection.")
    if len({c.chunk_id for c in chunks}) != len(chunks):
        raise IndexError_("Duplicate chunk IDs.")
    if len({c.corpus_revision for c in chunks}) != 1:
        raise IndexError_("Mixed corpus revisions.")
    if any(c.token_count > config.chunk_size for c in chunks):
        raise IndexError_("Chunk exceeds configured token budget.")
    embedder = embedder or Embedder(config.embedding_model)
    if embedder.model_name != config.embedding_model:
        raise IndexError_("Embedding model mismatch.")
    if config.chunk_size + 2 > embedder.max_seq_length:
        raise IndexError_("Chunk budget exceeds embedding context length.")
    hashes = corpus_file_hashes(root)
    vectors = embedder.encode([c.text for c in chunks])
    index = faiss.IndexFlatIP(embedder.dimension)
    index.add(vectors)
    manifest = IndexManifest(
        embedding_model=config.embedding_model, dimension=embedder.dimension,
        chunk_size=config.chunk_size, chunk_overlap=config.chunk_overlap,
        file_hashes=hashes, corpus_revision=chunks[0].corpus_revision,
        count=len(chunks),
    )
    if hashes != corpus_file_hashes(root):
        raise IndexError_("Source files changed while building index.")
    directory = root / "data/index"
    directory.mkdir(parents=True, exist_ok=True)
    index_tmp = directory / "vectors.faiss.tmp"
    metadata_tmp = directory / "metadata.json.tmp"
    faiss.write_index(index, str(index_tmp))
    payload = {
        "manifest": manifest.model_dump(mode="json"),
        "chunks": [c.model_dump(mode="json") for c in chunks],
        "index_sha256": file_hash(index_tmp),
    }
    metadata_tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    index_tmp.replace(directory / "vectors.faiss")
    metadata_tmp.replace(directory / "metadata.json")
    return manifest


def load_index(root=ROOT, config=None):
    root = Path(root)
    config = config or ChunkConfig.from_env()
    directory = root / "data/index"
    index_path = directory / "vectors.faiss"
    try:
        payload = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
        manifest = IndexManifest.model_validate(payload["manifest"])
        chunks = [Chunk.model_validate(row) for row in payload["chunks"]]
        if manifest.file_hashes != corpus_file_hashes(root):
            raise IndexError_("Source files changed; rebuild the index.")
        if (manifest.embedding_model, manifest.chunk_size, manifest.chunk_overlap) != (
            config.embedding_model, config.chunk_size, config.chunk_overlap
        ):
            raise IndexError_("Index configuration changed; rebuild the index.")
        if file_hash(index_path) != payload["index_sha256"]:
            raise IndexError_("Index and metadata do not match; rebuild the index.")
        index = faiss.read_index(str(index_path))
        if (index.metric_type != faiss.METRIC_INNER_PRODUCT or
            index.d != manifest.dimension or index.ntotal != manifest.count or
            len(chunks) != manifest.count or not chunks or
            len({c.chunk_id for c in chunks}) != len(chunks) or
            any(c.corpus_revision != manifest.corpus_revision for c in chunks)):
            raise IndexError_("Inconsistent index metadata; rebuild the index.")
        return VectorStore(index, chunks, manifest)
    except IndexError_:
        raise
    except Exception as exc:
        raise IndexError_(f"Cannot load index; build or repair it first: {exc}") from exc
