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
