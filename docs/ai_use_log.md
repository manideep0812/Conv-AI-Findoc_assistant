# AI assistance log

| Tool | Purpose | Assisted files | Student changes and verification | Member |
|---|---|---|---|---|
| ChatGPT | Draft D1/D2 and synthetic dataset; assemble D3.1 scaffold and setup checker | docs/, data/, README.md, requirements.txt, earlier setup checker (removed from final snapshot) | Integrated implementation executed centrally; individual review confirmation belongs in the contribution records | Group-level assistance |

Each member must complete their own AI-use declaration; do not claim unperformed verification.

## AI Assistance Entry — D3.2 Local LLM Integration

- **Date:** 06 December 2026
- **AI tool:** ChatGPT
- **Purpose:** Implementation guidance, code generation, testing support and documentation assistance.
- **Affected files:**
  - `src/model.py`
  - `scripts/check_model.py`
  - `tests/test_model.py`
  - `README.md`
- **AI contribution:** Suggested the Ollama client implementation, structured JSON generation, exception handling and mocked unit tests.
- **Human contribution:** Configured the local development environment, installed Ollama, downloaded the model, integrated the generated code, executed the integration and unit tests, and collected runtime evidence.
- **Verification:** Two successful integration executions and seven passing automated unit tests.
- **Limitations identified:** Potential inaccuracies in standalone LLM responses, limited performance benchmarking and the absence of document grounding at this stage.
- **Evidence:** Actual terminal outputs stored in `evidence/logs/`.

## AI Assistance Entry — D3.3 Shared Data Contracts

- **Date:** 06 December 2026
- **AI tool:** ChatGPT
- **Purpose:** Pydantic schema implementation, validation rules, automated testing and documentation assistance.
- **Affected files:**
  - `src/schemas.py`
  - `tests/test_schemas.py`
  - `README.md`
- **AI contribution:** Suggested schema implementations based on the existing D2 interface contracts, validation rules, positive and negative test cases, and documentation.
- **Human contribution:** Integrated the implementation, executed schema verification commands, generated the JSON schema, performed automated tests and collected execution evidence.
- **Design refinement:** Made source_ids a mandatory field in the ModelAnswer schema to enforce explicit structured responses.
- **Verification:** All 42 schema tests passed in two executions.
- **Limitations:** Structural validation does not establish factual accuracy, citation entailment or persistent session isolation.
- **Evidence:** `evidence/logs/D3_03_schema_unit_tests.txt`.

## AI Assistance Entry — D3.4 Document Ingestion

- **Date:** 07 December 2026
- **AI tool:** ChatGPT
- **Purpose:** Document ingestion implementation, manifest validation, provenance preservation, automated testing and documentation assistance.
- **Affected files:**
  - `src/ingestion.py`
  - `scripts/check_ingestion.py`
  - `tests/test_ingestion.py`
  - `README.md`
- **AI contribution:** Suggested manifest-driven PDF and TXT extraction, section detection, source metadata preservation, exception handling and positive and negative test cases.
- **Human contribution:** Integrated the implementation, executed ingestion against the five financial documents, inspected the extracted content, executed automated tests and collected runtime evidence.
- **Design refinement:** Retained TXT preamble information and improved handling of missing CSV field values.
- **Verification:** Five documents successfully processed into 12 records. All 18 ingestion tests and all 67 cumulative regression tests passed.
- **Observed limitations:** Repeated PDF headers and footers, no OCR support and non-blocking SWIG-related deprecation warnings.
- **Evidence:** Document ingestion and regression testing logs stored in `evidence/logs/`.

## Final integration and documentation assistance

ChatGPT assisted with project planning, code scaffolding (including schemas, ingestion, model, retrieval and conversation components), debugging, regression tests, Git workflow, report and documentation revisions. The sample report also records Claude assistance with an earlier prototype and report structure. The earlier prototype and final implementation are distinct; their history is preserved in Git. Qwen2.5:3b is the local runtime generation model and MiniLM is the embedding model, not evidence of human authorship.

Manideep executed the final integrated tests and evaluations on the shared Mac: 71/71 unit tests, 7/7 Hit@5 and 8/10 automated conversation checks. This verifies the recorded run, not each member's independent execution or review. Group 88 report section 9.1 still requires member-specific descriptions of AI-assisted parts. The report and contribution declarations must describe each member's actual assistance, modifications, review and demonstration. This documentation revision also received ChatGPT assistance.

<!-- group88-manual-start -->
## Manual evaluation documentation update — 11 December 2026

ChatGPT assisted with transcription, classification, and alignment of the report and repository documentation using the actual browser screenshots supplied by the team. No application code or automated evaluation logs were changed.
<!-- group88-manual-end -->
