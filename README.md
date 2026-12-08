# FinDoc Assistant | P15 | Phase I
BITS Pilani WILP — Conversational AI. Synthetic financial documents only. No paid APIs, investment advice or live stock prices.

## Architecture
Manifest → PDF/TXT extraction → tokenizer-aware chunks → MiniLM (384-dimensional normalized vectors) → FAISS exact inner-product search. Each question passes through input validation, SQLite context lookup, query resolution, top-5 retrieval, Qwen2.5:3b via Ollama, Pydantic validation of JSON and retrieved source IDs, state update and Streamlit display. See `docs/architecture/` and `docs/technical_design.md`; review diagrams against the final code before submission. Phase I selects L6 semantic retrieval and L7–L8 grounded RAG, with L1–L3 workflow and L5 context support.

## Setup (Python 3.11, Git, Ollama)
Install Ollama from https://ollama.com/download and start the app (Linux/headless: `ollama serve` in a separate terminal if not already running). Run `ollama pull qwen2.5:3b` and `ollama list`. No Hugging Face token is required for public MiniLM; initial model download requires internet. Keep model files in their normal local caches.

macOS/Linux:
```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```
Windows PowerShell (with Python 3.11 installed):
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```
If PowerShell activation is blocked, use `.\.venv\Scripts\python.exe` in place of `python` rather than weakening security policy. Existing Conda users can instead activate their Python 3.11 environment. Do not commit `.env` or virtual environments.

## Build and run
From repository root, run:
```sh
python -m scripts.check_retrieval
python -m streamlit run app.py
```
Open http://localhost:8501. Index files are generated locally; rebuild if the source corpus or index configuration changes. To test, ask `What was revenue from operations in FY2025?` Expected: INR 1,250 crore with Annual Report p.1, based on the synthetic document (not a pre-recorded output). For a multi-turn demo, ask `How much debt was outstanding at FY2025 year-end?` then `How much of that is due within the following financial year?` Expected: INR 180 crore then INR 60 crore due by 31 March 2026. Use New conversation between unrelated scenarios.

## Tests and evidence
```sh
python -m pytest tests/ -q
python -m scripts.check_chatbot
```
`check_chatbot` runs six functional scenarios (seven question turns) plus three negative cases and prints the actual prompt, source IDs, trace and response. Nonzero exit means review is required. Record actual outputs, including failures, in `evidence/`; manually verify every factual claim against cited text. `data/evaluation/` is never indexed. Earlier logs in `evidence/historical/` refer to the pre-cleanup implementation and are not fresh verification of this snapshot. The final report must identify which version was tested.

## Limitations
Text-based PDFs and UTF-8 TXT only. Small synthetic English corpus. Cosine relevance and source-ID validation do not prove factual entailment; threshold 0.20 is provisional. LLM responses and latency vary with hardware/model execution. No advanced cross-document synthesis in Phase I. Earlier run: 8/10 automated scenario checks, UC02 and UC06 pending manual review. Do not claim all tests passed until actual rerun and review.

## Ownership
See `CONTRIBUTIONS.md` for actual member-specific code, tests, commits, cross-reviews and video timestamps. Update with genuine work; do not reassign existing code authorship. See `docs/ai_use_log.md` for AI assistance. Final report and Stream URL must match the submitted branch/tag `assignment-1`.

## Team Development Status

The current main branch contains the shared foundation,
document-processing baseline and semantic retrieval module.

The complete earlier prototype is preserved in the
reference/baseline branch with its original development history.

Grounded RAG and conversational application integration will
be incorporated through reviewed team contributions.

Existing prototype code was developed with AI assistance.
Individual ownership is recorded based on actual implementation,
modifications, testing and review work.
