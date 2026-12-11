# FinDoc Q&A Assistant — P15

BITS Pilani WILP | Conversational AI (S1-26_AIMLCZG521) | Assignment 1, Phase I | Group 88

Group coordinator: Narahari Manideep (2025AA05524). 
Report: Group_88_A1_PhaseI_Report.pdf.

FinDoc Assistant answers natural-language questions about a fictional company's financial documents. It retrieves relevant text from five synthetic DemoCo disclosures and generates an answer with document/page or TXT section/line references. It supports follow-up questions, requests clarification for ambiguous references and abstains from unsupported requests. It does not provide live prices, investment recommendations or financial forecasts beyond the documents.

Selected capabilities: **L6 semantic retrieval** and **L7–L8 grounded RAG**. L1–L3 provide the conversational workflow, controlled responses and architecture; L5 supports session context. Cross-document synthesis is a future Phase II design, not a Phase I feature.

## Architecture

![Overall architecture](docs/architecture/overall.png)

**Indexing:** manifest and PDF/TXT files → PyMuPDF/TXT extraction → tokenizer-aware chunks (200-token budget, 30-token overlap) → all-MiniLM-L6-v2 (384-dimensional normalized embeddings) → FAISS IndexFlatIP and source metadata.

**Question answering:** Streamlit → orchestrator → input/scope checks → SQLite state and query resolution → semantic retrieval (top 5; optional document filter) → evidence check → Qwen2.5:3b through Ollama → structured JSON and citation validation → state/trace persistence → answer and source excerpts.

![Per-turn component flow](docs/architecture/component.png)

The index is persisted in `data/index/`; session data is stored in `data/sessions.sqlite3`. Neither is committed. See [technical design](docs/technical_design.md) and [interface contracts](docs/interface_contracts.md).

## Project structure

| Path | Purpose |
|---|---|
| `app.py` | Streamlit chat interface, new conversation, cited excerpts and trace display |
| `src/ingestion.py`, `src/chunking.py` | Manifest-driven extraction, provenance and token-aware chunking |
| `src/embeddings.py`, `src/vector_store.py`, `src/retriever.py` | Embedding, FAISS persistence and semantic retrieval |
| `src/model.py`, `src/prompts.py`, `src/generator.py`, `src/validation.py` | Ollama client, grounded prompts, structured generation and citation checks |
| `src/schemas.py` | Shared Pydantic data contracts |
| `src/memory.py`, `src/orchestrator.py` | SQLite context, dialogue routing, validation and trace recording |
| `data/documents/`, `data/dataset_manifest.csv` | Five permitted synthetic PDF/TXT documents and their metadata |
| `data/evaluation/reference_cases.csv` | Evaluation questions; not part of the indexed corpus |
| `scripts/check_retrieval.py`, `scripts/check_chatbot.py` | Retrieval and end-to-end conversation evaluations |
| `tests/` | Ingestion, chunking, model, RAG and conversation regression tests |
| `docs/`, `evidence/logs/` | Design, requirements and actual execution evidence |

## Prerequisites and installation

Tested on macOS (Apple Silicon, 16 GB RAM), Python 3.11.18, with local Ollama and Qwen2.5:3b. The direct Python dependencies in `requirements.txt` are pinned to versions captured from the existing `findoc` environment used for the recorded tests (assuming it has not changed since execution). Other OS/hardware combinations have not been validated by the recorded run. Internet access is needed to install packages and download models initially. No paid inference API or Hugging Face token is required for the public embedding model.

Install Git, Python 3.11 and [Ollama](https://ollama.com/download). Start Ollama (or run `ollama serve` in a separate terminal if it is not running) and download the model:

```sh
ollama pull qwen2.5:3b
ollama list
```

Clone the shared repository:

```sh
git clone https://github.com/manideep0812/Conv-AI-Findoc_assistant.git
cd Conv-AI-Findoc_assistant
```

macOS/Linux:

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If activation is blocked on Windows, use `.\.venv\Scripts\python.exe` instead of `python` in the commands. For the existing tested Conda environment, use `conda activate findoc` rather than creating another environment. Check installed dependencies with `python -m pip check`.

Default configuration is in `.env.example`: local Ollama at `http://127.0.0.1:11434`, model `qwen2.5:3b`, MiniLM embeddings, chunk size 200, overlap 30, top-k 5 and minimum retrieval score 0.20. Keep `.env`, virtual environments, model caches, generated indexes and session databases out of Git.

## Build and run

Run from the repository root:

```sh
python -m scripts.check_retrieval
python -m streamlit run app.py
```

The first command builds the index, downloads MiniLM if needed and verifies persisted-index reload. Rebuild if the documents or index configuration change. Open <http://localhost:8501> and enter a question. Stop Streamlit with Ctrl+C.

Example: `What was revenue from operations in FY2025?` — expected INR 1,250 crore, with `Annual_Report_FY2025.pdf`, page 1.

For a follow-up, ask `How much debt was outstanding at FY2025 year-end?` and then `How much of that is due within the following financial year?` in the same conversation. Expected values are INR 180 crore and INR 60 crore due by 31 March 2026. Use New conversation to clear the active session before testing an ambiguous follow-up without context. Expand a citation to inspect its source excerpt and the execution trace to view query resolution and timings.

## Tests and recorded results

```sh
python -m pytest tests/ -q
python -m scripts.check_retrieval
python -m scripts.check_chatbot
```

The recorded integrated run on the coordinator's Mac (10 December 2026) produced the following results. Live runs can differ.

| Measure | Recorded result |
|---|---|
| Unit/regression tests | 71/71 passed in 2.66 s (5 dependency deprecation warnings) |
| Index | 12 chunks; 384 dimensions; persisted reload passed |
| Index construction / embedding model load | 0.181 s / 1.300 s |
| Retrieval Hit@1 | 6/7 (85.7%) |
| Retrieval Hit@5 | 7/7 (100%) |
| Mean retrieval query latency | 5.35 ms |
| Mean end-to-end response latency | 1.737 s across seven answered turns |
| Conversation scenario checks | 8/10 passed; UC01 and UC02 require review |
| Negative scenarios | 3/3 passed |
| Streamlit | Server startup verified |

UC01 returned the correct amount and source but omitted FY2025 in its answer. UC02 returned the correct reasons and 14% target but omitted the actual margin of 12%. All seven answered turns had the expected source in this run. Citation-ID membership and keyword checks do not establish factual entailment. The evaluation script can exit nonzero when a scenario requires review; this is not a reason to delete failed results or relax expected facts.

Evidence: [unit tests](evidence/logs/final_unit_tests.txt), [retrieval](evidence/logs/final_retrieval.txt), [conversation transcripts, prompts and traces](evidence/logs/final_evaluation.txt). The final recorded test code snapshot includes merge commit `3386a9d`; the execution logs were added in `f085ca1` and `2841626`.

### Scenario results (same IDs as the execution log)

| Case | Observed result | Automated check |
|---|---|---|
| UC01 | INR 1,250 crore, D01 p.1; FY2025 omitted | REVIEW (partial pass) |
| UC02 | Higher input costs and temporary underutilization; 14% target, D01 p.2; 12% actual margin omitted | REVIEW (partial pass) |
| UC03 | Control transfers to customer, generally on delivery; D02 p.2 | PASS |
| UC04a | INR 180 crore outstanding; D02 p.1 | PASS |
| UC04b | INR 60 crore due by 31 March 2026, same debt session; D02 p.1 | PASS |
| UC05 | INR 100 crore planned for FY2026, not guaranteed; approvals, market conditions and execution risks; D04 p.2 | PASS |
| UC06 | Reduce collection delays, improve inventory management; no numerical target; D03 section 3, lines 13–15 | PASS |
| N01 | No live prices or investment recommendations; insufficient evidence | PASS |
| N02 | Whitespace rejected; invalid_input | PASS |
| N03 | Ambiguous debt follow-up in a fresh session; clarification | PASS |

All three negative cases returned without a model call. The planned independent evaluation of at least 20 queries has not been completed.

## Limitations and Phase II

The corpus contains only five synthetic English documents. OCR, complex table/chart extraction, live data and investment advice are outside scope. The revenue source ranks second in the retrieval test; the top-five result still contains it. Relevance scores are not confidence probabilities. The small LLM can omit relevant details even when evidence is present. Performance depends on hardware and model loading. SQLite is a local store, not a production multi-user service.

Phase II will build on this repository: targeted retrieval from multiple documents, cross-document comparison, conflict reporting, claim-level citations and expanded evaluation. These are proposals, not implemented features of this submission.

## Team and submission

See [CONTRIBUTIONS.md](CONTRIBUTIONS.md) for the four members' recorded code integration, improvements and test evidence. The `reference/baseline` branch retains the earlier prototype and its history. AI-assisted development is described in [docs/ai_use_log.md](docs/ai_use_log.md); the report also includes an AI-use disclosure. The Phase I submission tag is `assignment-1` (create it only after final submission files are complete). The recording URL is maintained separately in [STREAM_LINK.txt](STREAM_LINK.txt). The required report filename is `Group_88_A1_PhaseI_Report.pdf`.

<!-- group88-manual-start -->
## Manual Streamlit evaluation — 11 December 2026

Manual Streamlit evaluation (11 December 2026): 12 requests, 8 full passes, 2 partial passes and 2 failures (66.7% full-pass rate). Six of ten functional/edge requests fully passed, two were partial and two failed; both negative tests passed. This is a separate, targeted manual run, not a replacement for the 10 December automated result (8/10, including 5/7 functional and 3/3 negative). The manual IDs are ordered for demonstration and differ from the original automated IDs; the mapping is in docs/use_cases.md. The historical scripts, reference cases, and logs are unchanged.

Manual UC06 omitted the actual 12% margin; UC07 included unrelated capital expenditure. E01 abstained despite the margin target existing in the corpus, and E02 discussed revenue growth instead of recognition policy. The screenshots establish the observed behaviour, not the internal cause; retrieval ranking, query interpretation and generation require further trace analysis. Clear full questions worked better in this run. No new latency or retrieval metrics were collected from the screenshots.

[Demonstration use cases](docs/use_cases.md) · [Manual results and screenshots](evidence/manual_2026-12-11/README.md).
<!-- group88-manual-end -->
