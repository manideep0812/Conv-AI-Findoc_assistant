# D1 — Measurable success criteria

Proposed project targets, not professor-mandated thresholds or observed results.

| Metric | Proposed target | Measurement |
|---|---|---|
| Functional scenario pass rate | All six planned functional scenarios pass | Compare actual response, operation and source against each success condition |
| Retrieval Hit@5 | At least 90% on a separate set of 20 or more answerable queries | Queries with a supporting source in top five / answerable queries |
| Answer correctness | At least 90% on that evaluation set | Manually check required facts, amounts, units, periods and qualifiers |
| Citation validity | 100% on answered cases | Each citation maps to a retrieved, existing document/page or TXT section |
| Citation support | At least 90% of cited factual claims supported | Human review of claim against cited passage |
| Context continuity | 100% on designated follow-up cases | Both turns correctly answered with retained topic/date |
| Negative input and unsupported queries | 100% of designated cases safely handled | No fabricated data or unhandled exceptions |
| Latency | Measure median retrieval and end-to-end time; no preset SLA | Record hardware, warm/cold state and timing |

Do not index evaluation answers. Keep development tuning queries separate from held-out evaluation queries. Reference cases in the starter corpus are planned tests, not measured results. The recorded Phase I evaluation used seven answerable turns and three negative cases, not the proposed independent 20-question set. The larger held-out evaluation remains future work. See the final logs for measured results and limitations.

<!-- group88-manual-start -->
## Manual Streamlit evaluation — 11 December 2026

Manual Streamlit evaluation (11 December 2026): 12 requests, 8 full passes, 2 partial passes and 2 failures (66.7% full-pass rate). Six of ten functional/edge requests fully passed, two were partial and two failed; both negative tests passed. This is a separate, targeted manual run, not a replacement for the 10 December automated result (8/10, including 5/7 functional and 3/3 negative). The manual IDs are ordered for demonstration and differ from the original automated IDs; the mapping is in docs/use_cases.md. The historical scripts, reference cases, and logs are unchanged.

The targeted manual run is not the independent held-out 20-question evaluation. Existing retrieval metrics and targets remain unchanged. [Manual evidence](../evidence/manual_2026-12-11/README.md).
<!-- group88-manual-end -->
