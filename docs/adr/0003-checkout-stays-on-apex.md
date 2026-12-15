# 0003: Hand off to Apex checkout instead of buying inside the assistant

**Status:** Accepted

## Context
Signing up for broadband or postpaid mobile needs identity checks, credit checks, number porting, an install date and regulatory disclosures. Agent checkout standards today cover retail products, not this.

## Decision
`start_checkout` returns a pre-filled link into Apex's existing checkout. The address is passed as a hashed key, not in clear text.

## Alternatives considered
- **Complete the order inside the assistant.** Not supported by any current standard for this kind of service, and it would put credit and identity steps outside Apex's controls.

## Consequences
- Apex keeps the customer relationship, the disclosures and the fraud controls.
- We measure the hand-off rate, not completed orders, until Apex's checkout reports back which orders came from AI channels.

## We would revisit this if
An agent commerce standard adds identity, credit and disclosure steps that Apex's security and legal teams accept.
