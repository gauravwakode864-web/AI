# Improvements

## Current implementation decisions
- Eligibility is implemented in backend code rather than solely in a prompt.
- Corrections clear terminal disqualification and reassess the answer set.
- Transfer detection is checked before fresh-loan and disqualification logic.
- A >₹75 lakh request remains blocked pending customer acceptance of ₹75 lakh; it is not silently rewritten before confirmation.
- Unclear transcripts remain pending and trigger clarification instead of an eligibility failure.

## Pending from testing
- Live voice barge-in behavior.
- Hindi STT accuracy.
- Real rate and guarantee handling.
- Retell response latency and call disconnect behavior.
- Recording/transcript public-access validation.

Do not add live-test claims to this document until the call, transcript, and recording have been independently verified.
