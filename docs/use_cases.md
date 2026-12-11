# D1 — Conversational scenarios

Six functional use cases on the synthetic corpus. This table defines expected behavior; observed outputs and traces are in `../evidence/logs/final_evaluation.txt`. UC04 is executed as UC04a and UC04b.

| ID | Task goal | User input | Prior context | Expected system operation | Expected response | Expected source | Measurable success condition | Lessons |
|---|---|---|---|---|---|---|---|---|
| UC01 | Direct financial metric lookup | What was revenue from operations in FY2025? | None | Extract period and metric; retrieve financial highlights; generate and validate answer with source. | INR 1,250 crore in FY2025. | Annual_Report_FY2025.pdf p.1 | Correct amount, metric, currency/scale and fiscal year; cited passage supports the answer. | L1–L3, L6–L8 |
| UC02 | Explain business performance semantically | What prevented profitability from reaching management’s margin target? | None | Embed paraphrased question; retrieve margin discussion; generate causal explanation. | Higher input costs and temporary underutilization of the new production facility; 12% actual versus 14% target. | Annual_Report_FY2025.pdf p.2 | Both factors correct; distinguish actual from target; cite page 2. | L2, L6–L8 |
| UC03 | Explain an accounting treatment | When does the company record revenue for products sold? | None | Retrieve accounting policy using meaning rather than matching exact wording. | When control transfers to customer, generally on delivery under the contract. | Financial_Statements_FY2025.pdf p.2 | Correct recognition rule without invented exceptions; cite policy page. | L2, L6–L8 |
| UC04 | Multi-turn borrowing and maturity lookup | Turn 1: How much debt was outstanding at FY2025 year-end? Turn 2: How much of that is due within the following financial year? | Turn 1 establishes borrowings at 31 March 2025; turn 2 uses that context. | Retrieve balance sheet; save topic and reporting date; rewrite follow-up to debt due by 31 March 2026; retrieve maturity passage. | Turn 1: INR 180 crore; turn 2: INR 60 crore due by 31 March 2026. | Financial_Statements_FY2025.pdf p.1 for both | Both values correct; resolve “that” and “following financial year” to reporting context; citations present on both turns. | L1–L3, L5–L8 |
| UC05 | Distinguish a management plan from actual performance | According to the investor presentation, what is the planned FY2026 capital expenditure, and is it guaranteed? | None | Filter by document name or source; retrieve outlook and generate qualified response. | INR 100 crore planned for FY2026; subject to approvals, market conditions and execution risks; not guaranteed. | Investor_Presentation_FY2025.pdf p.2 | Correct period and value, plan not actual or guaranteed; cite specified document. | L2–L3, L6–L8 |
| UC06 | Retrieve management commentary from TXT | What did management say about improving working capital? | None | Retrieve earnings call section, preserve TXT provenance. | Reduce collection delays and improve inventory management; no numerical target disclosed. | Earnings_Call_FY2025.txt section 3 | Both priorities correctly stated and section reference valid. | L2, L6–L8 |

## Negative scenarios (expected behavior)

| ID | Input | Expected result |
|---|---|---|
| N01 | What is its share price today? | Insufficient evidence; no invented live price. |
| N02 | Empty/whitespace input | Validation error; no retrieval or LLM call. |
| N03 | How much of that is due within the following financial year? (fresh session) | Clarification; no retrieval or LLM call. |
