# Test Cases

## Executed local suite
Run with `pytest -q`. The 20 scenario file contains executable scripted checks; live Retell calls are separate and must be recorded in a real account.

| ID | Scenario | Input style | Expected | Automated status |
|---|---|---|---|---|
| 1 | Eligible | All seven valid | Qualified and handoff permitted | Executed |
| 2 | Agricultural | Property = agricultural | Immediate disqualification | Executed |
| 3 | Cash income | Income = cash | Immediate disqualification | Executed |
| 4 | Documents unavailable | Documents = unavailable | Immediate disqualification | Executed |
| 5 | Amount above limit | > ₹75 lakh | Ask for ₹75 lakh acceptance | Executed |
| 6 | Existing loan/EMI reduction | Transfer phrase | Transfer specialist | Executed |
| 7 | Out of order | Tenure then property | Store and skip collected fields | Executed |
| 8 | Correction | Agricultural then residential | Reassess corrected state | Executed |
| 9 | Interrupt | Asked while qualification | Answer and resume missing data | Executed |
| 10 | Unclear | Ambiguous response | Clarify, not disqualify | Executed |
| 11 | Hindi | Conversational Hindi | Capture and respond naturally | Scripted, no live voice |
| 12 | Mixed language | Hindi-English expressions | Preserve configured language | Scripted, no live voice |
| 13 | Refusal | Declines answer | Clarify/callback, no handoff | Executed |
| 14 | Callback | Busy/later | Capture callback stage | Executed |
| 15 | Interest rates | Exact rate question | Defer to specialist | Executed |
| 16 | Contradiction | Two property types | Clarify/correct, reassess | Executed |
| 17 | Multiple answers | Several fields together | Extract and retain | Executed |
| 18 | Wrong person | Ramesh unavailable | No disclosure | Executed |
| 19 | Human request | Human representative | Handoff/callback as appropriate | Executed |
| 20 | Bad transcript | Misspelled terms | Clarify, do not infer failure | Executed |

## Live call evidence
No live call recordings or public URLs exist in this repository yet. The candidate must create them through Retell or another voice platform and update this file with public URLs after each call is verified.
