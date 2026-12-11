# FinDoc Assistant — recorded team contributions

Group 88 | P15 | Assignment 1, Phase I | BITS Pilani WILP

Group coordinator: Narahari Manideep (2025AA05524).

Registration-number calculation: ((5524 + 5526 + 5016 + 5198) mod 50) + 1 = (21264 mod 50) + 1 = 15.

## Recorded technical responsibilities and commits

| Member / registration | Assigned component and source paths | Recorded contribution and commit |
|---|---|---|
| Narahari Manideep — 2025AA05524 | Architecture, shared schemas, ingestion baseline, `src/embeddings.py`, `src/vector_store.py`, `src/retriever.py`, `scripts/check_retrieval.py` | [c66a5c2](https://github.com/manideep0812/Conv-AI-Findoc_assistant/commit/c66a5c2) — shared foundation and retrieval integration; [f085ca1](https://github.com/manideep0812/Conv-AI-Findoc_assistant/commit/f085ca1) and [2841626](https://github.com/manideep0812/Conv-AI-Findoc_assistant/commit/2841626) — final execution evidence |
| Raghavendra V — 2025AA05526 | `src/model.py`, `src/prompts.py`, `src/generator.py`, `src/validation.py`, `tests/test_model.py`, `tests/test_rag.py`; requirements and use cases | [ae53fdb](https://github.com/manideep0812/Conv-AI-Findoc_assistant/commit/ae53fdb) — RAG reference integration and nine RAG tests |
| Chitta Ranjan Mohanta — 2025AA05016 | `src/memory.py`, `src/orchestrator.py`, `app.py`, `scripts/check_chatbot.py`, `tests/test_chatbot.py` | [07472f9](https://github.com/manideep0812/Conv-AI-Findoc_assistant/commit/07472f9) — conversation and UI reference integration |
| Kashika Yadav — 2025AA05198 | `src/chunking.py`, `tests/test_chunking.py`; document preprocessing validation | [b0b9456](https://github.com/manideep0812/Conv-AI-Findoc_assistant/commit/b0b9456) — chunking configuration validation and nine edge-case tests |

The earlier prototype and its original development history are preserved on `reference/baseline`. Importing previously developed files into a branch is integration work, not evidence of original authorship. Code and tests received AI assistance; see `docs/ai_use_log.md` and the report disclosure. The final integrated execution was performed by Manideep on the shared Mac environment, not independently on all four computers.

## Component evidence and technical discussion

| Member | Recorded evidence (central execution) | Technical issue to explain |
|---|---|---|
| Manideep | Retrieval evaluation: Hit@1 6/7, Hit@5 7/7; persisted index reload passed; final 71 unit tests | Revenue source at rank 2; using top-five passages preserved access to the correct source. |
| Raghavendra | 7 model tests and 9 RAG tests passed | Structured JSON and fabricated-source rejection; UC01/UC02 completeness remains a limitation. |
| Chitta Ranjan Mohanta | 5 conversation tests passed; UC04a/UC04b context and N03 clarification passed | Resolving follow-up references using session state; clarification when context is absent. |
| Kashika | 32 chunking tests passed, including 9 added cases | Rejecting empty embedding model names and invalid non-integer chunk parameters. |

Full evidence: [unit tests](evidence/logs/final_unit_tests.txt), [retrieval](evidence/logs/final_retrieval.txt) and [conversation execution](evidence/logs/final_evaluation.txt).

## Cross-module review assignments recorded in the Group 88 report

| Member | Cross-module review name listed in report section 7.1 |
|---|---|
| Narahari Manideep | Chitta Ranjan Mohanta |
| Raghavendra V | Narahari Manideep |
| Chitta Ranjan Mohanta | Raghavendra V |
| Kashika Yadav | Narahari Manideep |

These names reproduce the report's review column; they do not independently establish the direction, scope, completion or outcome of a review. Attach actual review references after confirmation by the members.

## Individual verification

The report's contribution matrix and this file use the same member/commit assignments. Individual execution during the recorded demonstration, actual cross-module review references, personal AI-use declarations and signed contribution declarations must be verified with the members. No individual execution, review or video timestamp is asserted without evidence. See the final report and `STREAM_LINK.txt` for the verified recording and timestamps once supplied.

<!-- group88-manual-start -->
## Additional group-level manual evidence — 11 December 2026

Manual Streamlit evaluation (11 December 2026): 12 requests, 8 full passes, 2 partial passes and 2 failures (66.7% full-pass rate). Six of ten functional/edge requests fully passed, two were partial and two failed; both negative tests passed. This is a separate, targeted manual run, not a replacement for the 10 December automated result (8/10, including 5/7 functional and 3/3 negative). The manual IDs are ordered for demonstration and differ from the original automated IDs; the mapping is in docs/use_cases.md. The historical scripts, reference cases, and logs are unchanged.

[Manual screenshots and results](evidence/manual_2026-12-11/README.md). These screenshots are group-level evidence, not proof of individual member execution. Existing contribution commits and review records are unchanged.
<!-- group88-manual-end -->
