"""Build, reload and evaluate the real local semantic index in one run."""
import time

from src.chunking import ChunkConfig, create_chunks
from src.embeddings import Embedder
from src.ingestion import extract_documents
from src.retriever import Retriever, RetrievalError
from src.vector_store import ROOT, build_index, load_index


CASES = [
    ("UC01", "What was revenue from operations in FY2025?", "D01-p001-c001", None),
    ("UC02", "What prevented profitability from reaching management's margin target?", "D01-p002-c001", None),
    ("UC03", "When does the company record revenue for products sold?", "D02-p002-c001", None),
    ("UC04a", "How much debt was outstanding at FY2025 year-end?", "D02-p001-c001", None),
    ("UC04b", "How much of the FY2025 year-end borrowings is due by 31 March 2026?", "D02-p001-c001", None),
    ("UC05", "What is the planned FY2026 capital expenditure and is it guaranteed?", "D04-p002-c001", "D04"),
    ("UC06", "What did management say about improving working capital?", "D03-s003-c001", None),
]


def main():
    config = ChunkConfig.from_env()
    records = extract_documents(ROOT)
    chunks = create_chunks(records, config)
    start = time.perf_counter()
    embedder = Embedder(config.embedding_model)
    print(f"Model: {embedder.model_name}; dimension: {embedder.dimension}; device: CPU", flush=True)
    print(f"Model loading: {time.perf_counter() - start:.3f} s")
    start = time.perf_counter()
    manifest = build_index(chunks, ROOT, config, embedder)
    print(f"Index build: {time.perf_counter() - start:.3f} s; vectors: {manifest.count}; index: IndexFlatIP")
    store = load_index(ROOT, config)
    assert store.index.ntotal == len(chunks)
    assert store.index.d == embedder.dimension == 384
    retriever = Retriever(ROOT, store, embedder)
    print("Persisted index reload: PASS")
    hits = []
    latencies = []
    for case, query, expected, source_filter in CASES:
        start = time.perf_counter()
        evidence = retriever.retrieve(query, top_k=5, document_id=source_filter)
        elapsed = (time.perf_counter() - start) * 1000
        latencies.append(elapsed)
        ids = [e.chunk.chunk_id for e in evidence]
        rank = ids.index(expected) + 1 if expected in ids else None
        hits.append(rank)
        assert all(a.score >= b.score for a, b in zip(evidence, evidence[1:]))
        if source_filter:
            assert all(e.chunk.document_id == source_filter for e in evidence)
        print(f"\n{case}: {query}\nExpected: {expected}; rank: {rank}; latency: {elapsed:.2f} ms")
        for e in evidence:
            print(f"  {e.chunk.chunk_id}: {e.score:.4f}")
    for query, source in [("   ", None), ("Revenue", "D99")]:
        try:
            retriever.retrieve(query, document_id=source)
        except RetrievalError as exc:
            print(f"Negative retrieval check: PASS ({exc})")
        else:
            raise AssertionError("Expected a retrieval error")
    n = len(hits)
    hit1 = sum(r == 1 for r in hits)
    hit5 = sum(r is not None for r in hits)
    print(f"\nHit@1: {hit1}/{n} ({hit1/n:.1%})")
    print(f"Hit@5: {hit5}/{n} ({hit5/n:.1%})")
    print(f"Mean query latency: {sum(latencies)/n:.2f} ms")
    print("Note: UC04b uses an already resolved query; conversational memory is not tested here.")
    print("Retrieval verification:", "PASS" if hit5 == n else "REVIEW - missed expected source(s)")
    if hit5 != n:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
