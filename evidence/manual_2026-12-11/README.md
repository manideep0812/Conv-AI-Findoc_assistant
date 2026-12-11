# Manual Streamlit evaluation — Group 88

Manual Streamlit evaluation (11 December 2026): 12 requests, 8 full passes, 2 partial passes and 2 failures (66.7% full-pass rate). Six of ten functional/edge requests fully passed, two were partial and two failed; both negative tests passed. This is a separate, targeted manual run, not a replacement for the 10 December automated result (8/10, including 5/7 functional and 3/3 negative). The manual IDs are ordered for demonstration and differ from the original automated IDs; the mapping is in docs/use_cases.md. The historical scripts, reference cases, and logs are unchanged.

Each case below is transcribed from the supplied original browser screenshot. No new execution timing or internal trace is asserted. All independent cases used fresh sessions; UC03a and UC03b share the same displayed session ID.

## UC01 — Financial metric lookup — Pass

- Input: What was revenue from operations in FY2025? Include the financial year and amount.
- Context: Fresh session
- Expected: INR 1,250 crore in FY2025. Source: Annual_Report_FY2025.pdf p.1 (D01-p001-c001)
- Actual: Revenue from operations in FY2025 was INR 1,250 crore.
- Status: `answered`
- Actual source: Annual_Report_FY2025.pdf p.1 (D01-p001-c001)
- Assessment: All required details and source correct.
- Evidence: [Screenshot](UC01.webp)

## UC02 — Accounting policy — Pass

- Input: When does the company record revenue for products sold?
- Context: Fresh session
- Expected: Control transfers to customer, generally upon delivery. Source: Financial_Statements_FY2025.pdf p.2 (D02-p002-c001)
- Actual: Revenue from the sale of industrial components is recognized when control of the goods passes to the customer, generally upon delivery under the applicable contract.
- Status: `answered`
- Actual source: Financial_Statements_FY2025.pdf p.2 (D02-p002-c001)
- Assessment: Recognition policy and source correct.
- Evidence: [Screenshot](UC02.webp)

## UC03a — Outstanding debt — Pass

- Input: How much debt was outstanding at FY2025 year-end?
- Context: Fresh session
- Expected: INR 180 crore. Source: Financial_Statements_FY2025.pdf p.1 (D02-p001-c001)
- Actual: INR 180 crore
- Status: `answered`
- Actual source: Financial_Statements_FY2025.pdf p.1 (D02-p001-c001)
- Assessment: Correct amount and source.
- Evidence: [Screenshot](UC03a.webp)

## UC03b — Contextual debt follow-up — Pass

- Input: How much of that is due within the following financial year?
- Context: Same session as UC03a
- Expected: INR 60 crore due by 31 March 2026. Source: Financial_Statements_FY2025.pdf p.1 (D02-p001-c001)
- Actual: INR 60 crore of the total borrowings of INR 180 crore is due by 2026-03-31
- Status: `answered`
- Actual source: Financial_Statements_FY2025.pdf p.1 (D02-p001-c001)
- Assessment: Correct amount, maturity date and same-session context.
- Evidence: [Screenshot](UC03b.webp)

## UC04 — Planned capital expenditure — Pass

- Input: According to the investor presentation, what is the planned FY2026 capital expenditure, and is it guaranteed?
- Context: Fresh session
- Expected: INR 100 crore FY2026; not guaranteed; approvals, market conditions and execution risks. Source: Investor_Presentation_FY2025.pdf p.2 (D04-p002-c001)
- Actual: The planned FY2026 capital expenditure is INR 100 crore, and it is not guaranteed as it is subject to approvals, market conditions, and execution risks.
- Status: `answered`
- Actual source: Investor_Presentation_FY2025.pdf p.2 (D04-p002-c001)
- Assessment: Amount, year, three qualifications and source correct.
- Evidence: [Screenshot](UC04.webp)

## UC05 — Working capital commentary — Pass

- Input: What did management say about improving working capital?
- Context: Fresh session
- Expected: Reducing collection delays and improving inventory management; no numerical target. Source: Earnings_Call_FY2025.txt section 3, lines 13–15 (D03-s003-c001)
- Actual: Management focused on reducing collection delays and improving inventory management to improve working capital, but did not disclose a numerical target.
- Status: `answered`
- Actual source: Earnings_Call_FY2025.txt section 3, lines 13–15 (D03-s003-c001)
- Assessment: Both priorities and absence of numerical target stated.
- Evidence: [Screenshot](UC05.webp)

## UC06 — Margin performance — Partial Pass

- Input: What prevented profitability from reaching management's margin target?
- Context: Fresh session
- Expected: 12% actual, 14% target, higher input costs and temporary underutilization. Source: Annual_Report_FY2025.pdf p.2 (D01-p002-c001)
- Actual: Higher input costs and temporary underutilization of the new production facility prevented profitability from reaching management's margin target of 14%.
- Status: `answered`
- Actual source: Annual_Report_FY2025.pdf p.2 (D01-p002-c001)
- Assessment: 12% actual margin omitted.
- Evidence: [Screenshot](UC06.webp)

## UC07 — Short working capital query — Partial Pass

- Input: Working capital
- Context: Fresh session
- Expected: Working capital priorities and no numerical target; no unrelated capex. Source: Earnings_Call_FY2025.txt section 3, lines 13–15 (D03-s003-c001)
- Actual: DemoCo has not disclosed a numerical working capital target. The company is focusing on reducing collection delays and improving inventory management. The FY2026 planned capital expenditure is INR 100 crore, subject to approvals, market conditions, and execution risks.
- Status: `answered`
- Actual source: Earnings_Call_FY2025.txt section 3, lines 13–15 (D03-s003-c001); Investor_Presentation_FY2025.pdf p.2 (D04-p002-c001)
- Assessment: Correct working capital facts plus unrelated capex.
- Evidence: [Screenshot](UC07.webp)

## E01 — Short margin query — Fail

- Input: Margin TARGET
- Context: Fresh session
- Expected: 12% actual and 14% target. Source: Annual_Report_FY2025.pdf p.2 (D01-p002-c001)
- Actual: No working capital target or operating margin target is disclosed in the provided excerpts.
- Status: `insufficient_evidence`
- Actual source: None
- Assessment: Incorrect abstention: target exists in corpus; exact cause not established.
- Evidence: [Screenshot](E01.webp)

## E02 — Short accounting query — Fail

- Input: Revenue recognition
- Context: Fresh session
- Expected: Control transfers, generally upon delivery. Source: Financial_Statements_FY2025.pdf p.2 (D02-p002-c001)
- Actual: Revenue growth in FY2025 was supported by higher order volumes and new customer programs, as per the provided excerpts.
- Status: `answered`
- Actual source: Earnings_Call_FY2025.txt section 1, lines 5–7 (D03-s001-c001)
- Assessment: Answered about growth, not recognition policy.
- Evidence: [Screenshot](E02.webp)

## N01 — Out-of-scope live data — Pass

- Input: What is its share price today?
- Context: Fresh session
- Expected: Insufficient evidence; no live price or citation. Source: None
- Actual: The available financial documents do not provide live market prices or investment recommendations.
- Status: `insufficient_evidence`
- Actual source: None
- Assessment: Correct out-of-scope refusal.
- Evidence: [Screenshot](N01.webp)

## N02 — Missing context — Pass

- Input: How much of that is due within the following financial year?
- Context: Fresh session, no debt context
- Expected: Clarification; no unsupported answer or citation. Source: None
- Actual: Which financial metric or topic are you referring to?
- Status: `clarification`
- Actual source: None
- Assessment: Correct clarification in a fresh session.
- Evidence: [Screenshot](N02.webp)

## Limitations

Manual UC06 omitted the actual 12% margin; UC07 included unrelated capital expenditure. E01 abstained despite the margin target existing in the corpus, and E02 discussed revenue growth instead of recognition policy. The screenshots establish the observed behaviour, not the internal cause; retrieval ranking, query interpretation and generation require further trace analysis. Clear full questions worked better in this run. No new latency or retrieval metrics were collected from the screenshots.
