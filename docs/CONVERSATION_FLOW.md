# Conversation Flow

## 1. Greeting and verification
- Greet with the company and agent identity.
- Ask whether `customer_name` is speaking.
- Wrong person: disclose nothing and end.
- Busy: capture callback preference.

## 2. Offer
After verification, explain the existing-customer LAP offer, up to ₹75 lakh, in short language.

## 3. Qualification
Capture these fields in any order:
1. Property type
2. Ownership
3. Original documents
4. Loan amount
5. Occupation and income mode
6. Market value
7. Tenure

Answers supplied together or earlier are retained. The agent returns to only missing fields.

## 4. Decision gates
- Transfer phrase: transfer stage, specialist handoff, end call.
- Agricultural: disqualify immediately.
- Documents unavailable: disqualify immediately.
- Cash income: disqualify immediately.
- Tenure outside 3-15: disqualify immediately.
- Amount over ₹75 lakh: explain limit and ask for acceptance at ₹75 lakh.
- Missing fields: continue qualification.

## 5. Final handoff
Only proceed when all fields have valid values and backend `final_handoff_permitted` is true. Summarize and confirm, then hand off to a senior expert.
