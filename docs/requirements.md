# D1 — Requirements

## Functional requirements

| ID | Requirement | Lesson |
|---|---|---|
| FR01 | Accept natural-language financial questions and reject empty input | L1–L2 |
| FR02 | Use a conversation manager to select actions: clarify, retrieve, answer or fallback | L1–L3 |
| FR03 | Extract PDF page text and TXT section/line metadata | L3/L6 |
| FR04 | Chunk documents and retain stable source IDs | L6 |
| FR05 | Generate embeddings and create a persistent semantic index | L6 |
| FR06 | Retrieve and rank relevant evidence using semantic similarity | L6 |
| FR07 | Load/update bounded session context; support follow-ups and reset | L3/L5 |
| FR08 | Generate answers based only on retrieved evidence | L7–L8 |
| FR09 | Return structured status, answer and valid source IDs; resolve PDF pages/TXT sections | L2/L7–L8 |
| FR10 | Preserve financial figures, units, periods and actual-versus-outlook distinctions | L2/L7–L8 |
| FR11 | Refuse unsupported queries or request clarification if evidence/context is inadequate | L2/L7–L8 |
| FR12 | Handle missing files, empty index and model errors gracefully | L2–L3 |
| FR13 | Provide text UI and log query, evidence, response and latency for evaluation | L1–L3 |

## Non-functional requirements

| ID | Requirement |
|---|---|
| NFR01 | No paid API or cloud service required for local execution; measure actual resource use |
| NFR02 | Answers traceable to correct evidence; no fabricated citations |
| NFR03 | Use authorized/synthetic data; no personal data or committed secrets |
| NFR04 | Reproducible installation, dependency versions, README and safe data |
| NFR05 | Modular, independently testable code; meaningful four-member ownership |
| NFR06 | Measure retrieval and end-to-end latency on stated hardware; handle errors without crashing |

## Evaluation evidence

These are acceptance requirements, not claims that every criterion passed. The final evaluation and its limitations are recorded in `../README.md` and `../evidence/logs/final_evaluation.txt`. UC01 and UC02 did not meet all answer-completeness checks.

<!-- group88-manual-start -->
## Manual validation — 11 December 2026

Manual Streamlit evaluation (11 December 2026): 12 requests, 8 full passes, 2 partial passes and 2 failures (66.7% full-pass rate). Six of ten functional/edge requests fully passed, two were partial and two failed; both negative tests passed. This is a separate, targeted manual run, not a replacement for the 10 December automated result (8/10, including 5/7 functional and 3/3 negative). The manual IDs are ordered for demonstration and differ from the original automated IDs; the mapping is in docs/use_cases.md. The historical scripts, reference cases, and logs are unchanged.

Manual UC06 omitted the actual 12% margin; UC07 included unrelated capital expenditure. E01 abstained despite the margin target existing in the corpus, and E02 discussed revenue growth instead of recognition policy. The screenshots establish the observed behaviour, not the internal cause; retrieval ranking, query interpretation and generation require further trace analysis. Clear full questions worked better in this run. No new latency or retrieval metrics were collected from the screenshots.
<!-- group88-manual-end -->
