# Shared component contracts — Phase I

All paths relative to project root. IDs are stable within a corpus revision; page numbers 1-based. TXT sections preserve document headings and optional line range. A source locator is either a PDF page or TXT section/lines, not both. All examples use fictional corpus data.

```json
{
  "document_id": "D02",
  "filename": "Financial_Statements_FY2025.pdf",
  "format": "pdf",
  "page": 1,
  "section": null,
  "line_start": null,
  "line_end": null,
  "text": "Extracted original source text"
}
```

`PageRecord` uses this shape. `Chunk` adds `chunk_id` (e.g. D02-p001-c001), `corpus_revision` and token count; text holds the chunk rather than full page. `Evidence` includes a `Chunk` and numeric cosine `score`. Index metadata row ordering must match FAISS vector ordering. `IndexManifest` includes embedding model, dimension, chunk parameters, file hashes, revision and count. Document ID and filename come from the manifest, not model output.

`SessionState`: session_id, active_context (entity, topic, period, document_id, reporting_date, where known), recent_messages (role/content/status/source_ids). No fabricated values for unknown fields. New explicit facts supersede context; ambiguity leads to clarification.

`ModelAnswer` contract:

```json
{"status":"answered","answer":"Total borrowings were INR 180 crore at 31 March 2025.","source_ids":["D02-p001-c001"]}
```

Allowed model statuses: answered, insufficient_evidence, clarification. Application-only statuses: invalid_input, error. Answered requires nonempty answer and at least one unique source ID belonging to the current evidence. Non-answered statuses must not cite fabricated evidence (baseline: empty source_ids). Model must not return arbitrary filenames. `FinalResponse` includes status, answer, resolved citations (document_id, filename, page/section/lines, chunk_id), and optional trace_id. UI may show ranked evidence separately from cited evidence.

`TurnTrace`: trace_id, session_id, original_query, resolved_query, action, document_filter, ranked evidence IDs + scores, model status, validated status, latency_ms (retrieval, generation, total), error stage (if any). A skipped stage is null, not zero. No fabricated timings. Avoid secrets and private data; synthetic test traces can be retained as evidence.

The executable data contracts are defined in `src/schemas.py`; this document summarizes the interfaces. See the source and execution logs for actual validation behavior.
