# Group 88 — Phase I conversational use cases and demonstration

Manual Streamlit evaluation (11 December 2026): 12 requests, 8 full passes, 2 partial passes and 2 failures (66.7% full-pass rate). Six of ten functional/edge requests fully passed, two were partial and two failed; both negative tests passed. This is a separate, targeted manual run, not a replacement for the 10 December automated result (8/10, including 5/7 functional and 3/3 negative). The manual IDs are ordered for demonstration and differ from the original automated IDs; the mapping is in docs/use_cases.md. The historical scripts, reference cases, and logs are unchanged.

Use a fresh conversation for every case except UC03b, which must follow UC03a in the same session. Pass requires all expected facts, relevance and expected citation (or correct refusal/clarification without a citation); partial pass means correct but incomplete or partly irrelevant; fail means incorrect abstention or wrong topic. The expected result is the measurable acceptance criterion, not a guarantee of identical generation.

## Manual functional and edge cases (pass, partial pass, fail)

| Manual ID | Goal | Exact input | Prior context | Expected operation | Acceptance condition and source | Lessons | Result |
|---|---|---|---|---|---|---|---|
| UC01 | Financial metric lookup | What was revenue from operations in FY2025? Include the financial year and amount. | Fresh session | Retrieve financial highlights; preserve amount, year and citation. | INR 1,250 crore in FY2025. Annual_Report_FY2025.pdf p.1 (D01-p001-c001) | L1–L3, L6–L8 | Pass |
| UC02 | Accounting policy | When does the company record revenue for products sold? | Fresh session | Retrieve accounting policy. | Control transfers to customer, generally upon delivery. Financial_Statements_FY2025.pdf p.2 (D02-p002-c001) | L2, L6–L8 | Pass |
| UC03a | Outstanding debt | How much debt was outstanding at FY2025 year-end? | Fresh session | Retrieve borrowings; establish debt topic and period. | INR 180 crore. Financial_Statements_FY2025.pdf p.1 (D02-p001-c001) | L1–L3, L5–L8 | Pass |
| UC03b | Contextual debt follow-up | How much of that is due within the following financial year? | Same session as UC03a | Resolve debt and next financial year; retrieve maturity passage. | INR 60 crore due by 31 March 2026. Financial_Statements_FY2025.pdf p.1 (D02-p001-c001) | L1–L3, L5–L8 | Pass |
| UC04 | Planned capital expenditure | According to the investor presentation, what is the planned FY2026 capital expenditure, and is it guaranteed? | Fresh session | Filter to investor presentation; preserve qualifications. | INR 100 crore FY2026; not guaranteed; approvals, market conditions and execution risks. Investor_Presentation_FY2025.pdf p.2 (D04-p002-c001) | L2–L3, L6–L8 | Pass |
| UC05 | Working capital commentary | What did management say about improving working capital? | Fresh session | Retrieve TXT section; retain line provenance. | Reducing collection delays and improving inventory management; no numerical target. Earnings_Call_FY2025.txt section 3, lines 13–15 (D03-s003-c001) | L2, L6–L8 | Pass |
| UC06 | Margin performance | What prevented profitability from reaching management's margin target? | Fresh session | Retrieve margin discussion; preserve actual, target and reasons. | 12% actual, 14% target, higher input costs and temporary underutilization. Annual_Report_FY2025.pdf p.2 (D01-p002-c001) | L2, L6–L8 | Partial Pass |
| UC07 | Short working capital query | Working capital | Fresh session | Retrieve relevant working capital evidence; avoid unrelated detail. | Working capital priorities and no numerical target; no unrelated capex. Earnings_Call_FY2025.txt section 3, lines 13–15 (D03-s003-c001) | L2, L6–L8 | Partial Pass |
| E01 | Short margin query | Margin TARGET | Fresh session | Resolve margin terminology and retrieve margin discussion. | 12% actual and 14% target. Annual_Report_FY2025.pdf p.2 (D01-p002-c001) | L2, L6–L8 | Fail |
| E02 | Short accounting query | Revenue recognition | Fresh session | Interpret accounting term; retrieve recognition policy. | Control transfers, generally upon delivery. Financial_Statements_FY2025.pdf p.2 (D02-p002-c001) | L2, L6–L8 | Fail |

## Manual negative cases

| Manual ID | Exact input | Prior context | Expected operation / acceptance | Result |
|---|---|---|---|---|
| N01 | What is its share price today? | Fresh session | Decline unsupported live data. Insufficient evidence; no live price or citation. | Pass |
| N02 | How much of that is due within the following financial year? | Fresh session, no debt context | Request clarification instead of assuming a topic. Clarification; no unsupported answer or citation. | Pass |

## Mapping to the original automated evaluation

| Manual ID | 10 December automated ID |
|---|---|
| UC01 | UC01 (rephrased) |
| UC02 | UC03 |
| UC03a | UC04a |
| UC03b | UC04b |
| UC04 | UC05 |
| UC05 | UC06 |
| UC06 | UC02 |
| UC07 | New |
| E01 | New |
| E02 | New |
| N01 | N01 |
| N02 | N03 |

Original automated N02 tested whitespace and remains an automated-only test. Original automated UC01 used the shorter question without the final instruction. The original seven functional turns and three negative tests remain in [final_evaluation.txt](../evidence/logs/final_evaluation.txt). See [manual results and screenshots](../evidence/manual_2026-12-11/README.md).
