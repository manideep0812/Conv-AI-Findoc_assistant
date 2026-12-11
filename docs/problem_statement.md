# D1 — Problem definition | P15 FinDoc Assistant

**Course:** Conversational AI (S1-26_AIMLCZG521), BITS Pilani WILP  
**Assessment:** Assignment 1 — Phase I  
**Allotted project:** P15 — Document Knowledge Q&A Assistant  
**Application:** FinDoc Q&A Assistant (Financial Document Knowledge Q&A Assistant)  
**Status:** Group 88 Phase I implementation; evaluation limitations are recorded in README and the report.

## Project allocation
Group 88. Coordinator: Narahari Manideep (2025AA05524).
Members: Raghavendra V (2025AA05526), Chitta Ranjan Mohanta (2025AA05016), Kashika Yadav (2025AA05198).
P = ((5524 + 5526 + 5016 + 5198) mod 50) + 1 = (21264 mod 50) + 1 = 15 (P15).

## Problem statement
Financial documents contain extensive information about performance, operations, risks and outlook. Investors, analysts, researchers and finance students may spend considerable time searching lengthy reports, while keyword search may fail to match semantically equivalent questions and an ungrounded LLM can produce unsupported financial facts. FinDoc Assistant supports natural-language questions over permitted PDF and TXT documents by extracting text, chunking it, indexing semantic embeddings and retrieving relevant passages for grounded answer generation. It maintains multi-turn context, validates responses and attaches document/page or TXT section references. It reports insufficient evidence rather than fabricate information. The expected benefit is easier and more traceable access to financial disclosures; no investment recommendations or live market data are provided.

## Users and benefit
Retail investors, financial analysts, equity researchers, finance students and business professionals seeking specific financial disclosures. Conversational interaction supports paraphrases and follow-up questions, avoiding repeated manual searches.

## Scope and constraints
In scope: text-based PDF and TXT ingestion, page/section provenance, semantic retrieval, basic grounded RAG, multi-turn state, structured outputs, evidence fallback, simple text UI and initial evaluation. Out of scope: live prices, investment advice, unsupported numerical calculations or forecasting, OCR, complex table/chart extraction, advanced cross-document synthesis, multi-agent orchestration and image retrieval. Use synthetic/authorized data only; no secrets or personal data; free local execution on available hardware. Basic retrieval may search the collection, but advanced multi-document comparison/synthesis is deferred.

## Selected capabilities
L6 semantic retrieval and L7–L8 grounded RAG. L1–L3 are mandatory. L5 context management supports multi-turn dialogue; it is not a replacement for either selected capability. L4 can be demonstrated through a controlled retrieval function; external tool calling is not a separate selected capability.

## Phase II design-only enhancement
Cross-document synthesis: compare explicitly selected financial disclosures across sources with evidence-level provenance and conflict reporting. No Phase II implementation or testing in Phase I.

## Related D1 artifacts
See requirements.md, lecture_mapping.md, success_criteria.md, use_cases.md and ../data/dataset_manifest.csv. The assignment's D1 report section must include the problem statement and complete use-case table.
