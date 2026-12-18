# Stories: Explain an upcoming promotion end on the billing page before the recurring service charge changes.

## S1: Read the recorded promotion and charges  (2d)
As a customer with the pilot promotion, I want my notice to use the discount and charges on my billing record, so that I can trust the amount shown.
Standards: AP-2, CS-1, SD-5, SD-6, TS-2, TS-3, TS-5

- **match_billing_fixtures**: Given approved SIT billing fixtures contain complete records for the active pilot promotion; when the read-only adapter retrieves each record; then every discount name, end date, current and new recurring charge, effective date and required disclosure matches its fixture.
- **suppress_unverified_facts**: Given the source is unavailable or a required fact is missing or conflicting; when the adapter is asked for notice facts; then it returns no displayable notice and never substitutes a default $25 increase.

## S2: Check the notice window and qualifying service  (2d)
As a customer approaching promotion end, I want A notice only when the change applies to my subscribed service, so that I do not mistake another service's price for mine.
Standards: AP-2, SD-5, TS-2, TS-3, TS-5

- **check_calendar_boundaries**: Given an otherwise eligible account has a recorded promotion end date; when eligibility is checked using billing calendar dates; then the account qualifies from 30 days before end through the day before end, but not earlier or on or after end.
- **limit_to_subscribed_service**: Given one address is unserved and another is partially served with one qualifying subscription; when eligibility is checked for both during the window; then no service qualifies at the unserved address and only the qualifying subscription passes at the partially served address.
- **suppress_ambiguous_change**: Given an add-on or overlapping discount makes the new recurring service charge ambiguous; when eligibility is checked during the notice window; then the service does not qualify for a notice.

## S3: Authorize notice access through REST and MCP  (2d)
As a signed-in customer, I want only callers authorized for my account to retrieve my notice, so that my billing details stay private.
Standards: AP-1, AP-3, AP-5, CS-1, SD-1, SD-2, SD-3, SD-6, TS-1, TS-2

- **match_authorized_responses**: Given A versioned OpenAPI 3.1 contract and a typed, plainly described MCP tool are published before UI integration; when A caller with approved customer-scoped authorization requests the same notice through both interfaces; then both return the same account-authorized billing facts and disclosures as data only.
- **deny_unauthorized_or_invalid_requests**: Given test cases include an expired credential, an API key alone, another account's identifier and a malformed input; when each case is submitted to both interfaces; then both reject every case without returning account data.
- **limit_and_log_requests**: Given an identified client makes calls below and above the approved rate limit; when either interface processes the calls; then excess calls are throttled and every call logs caller, action, latency and outcome without personal data.

## S4: Assign pilot accounts before the notice window  (1d)
As a care operations lead, I want eligible accounts randomly assigned to notice or holdout before their window opens, so that visiting the billing page does not determine who enters the comparison.
Standards: AP-4, TS-2

- **assign_once_before_visits**: Given A holdout is approved and eligible accounts have not entered their notice windows; when the managed experiment facility randomly assigns accounts; then each account has exactly one stored group assignment before its window opens, without requiring a page visit.
- **preserve_group_across_visits**: Given an assigned account opens its bill in separate sessions; when different service instances look up its group; then both retrieve the same assignment from the managed facility.

## S5: Explain the recurring charge on the billing page  (2d)
As a customer viewing my bill, I want to see which discount ends, when it ends and what monthly service charge replaces the current one, so that I understand the change without mistaking it for a forecast of my total bill.
Standards: AP-1, SD-5, SD-6, TS-1, TS-2, TS-3

- **explain_change_accessibly**: Given an eligible notice-group customer has verified billing facts; when the customer first opens the billing page during the window; then visible and screen-reader content identically names the discount and labels its end date, current and new monthly service charges, effective date and disclosures.
- **preserve_ordinary_billing**: Given the viewer is in holdout, is ineligible or has a failed notice lookup; when the billing page loads; then ordinary billing content and required notices remain available without the pilot notice.

## S6: Measure first-visit delivery and roll-off calls  (2d)
As a care operations lead, I want A report comparing delivery and call rates against pilot targets, so that I can judge whether the evidence supports expanding the notice.
Standards: AP-2, SD-1, TS-2

- **measure_first_visit_delivery**: Given synthetic notice-group visits include repeated visits and missed first impressions; when the report checks delivery against the 95% target; then it divides accounts shown the notice on their first qualifying visit by all eligible notice-group accounts with a qualifying visit.
- **compare_calls_by_assigned_group**: Given synthetic groups include non-visitors, repeat tagged calls and calls outside the observation window; when the report counts each tagged roll-off call from 30 days before through 30 days after promotion end, inclusive; then it reports group sizes, calls per 100 distinct eligible accounts including non-visitors, and relative reduction versus holdout with uncertainty against the 15% target.
- **withhold_unsupported_conclusion**: Given call tagging is unreliable or the sample is too small for the agreed comparison; when the report summarizes the pilot outcome; then it identifies the limitation without claiming a reduction.
