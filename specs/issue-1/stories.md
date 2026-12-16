# Stories: Advance notice of a broadband promotion ending

## S1: Check the active broadband line and notice window  (2d)
As a Bill payer, I want Advance notice when my broadband discount is about to end., so that I know which discount I will lose and when..
Standards: AP-2, SD-5, TS-2, TS-3, TS-5

- **notice_window_boundaries**: Given Approved read-only billing fixtures place a qualifying line at 31 days remaining, 30 days remaining, its final discounted day and the following day.; when Eligibility is checked for each fixture.; then Only the 30-day and final-day cases return the recorded end date and expiring monthly discount..
- **unserved_address**: Given An unserved address has no active broadband line.; when Eligibility is checked.; then No notice is returned..
- **partially_served_address**: Given A partially served address has one active qualifying broadband line within the notice window.; when Eligibility is checked.; then Only that line supplies notice facts, regardless of other services available at the address..

## S2: Expose the same authorized facts through REST and MCP  (2d)
As a Billing client, I want An account-scoped notice result through either interface., so that I can present consistent billing facts and disclosures..
Standards: AP-1, AP-2, AP-3, CS-1, SD-2, SD-3, SD-5, SD-6, TS-1, TS-2

- **contract_parity_before_ui**: Given The versioned OpenAPI 3.1 contract and documented typed MCP schema are published before UI work.; when An authenticated caller with bill-view permission requests the same eligible account through both interfaces.; then Both return identical structured billing facts with all applicable disclosures and no instructions..
- **account_access_denied**: Given A caller is unauthenticated or lacks bill-view permission for the requested account.; when It requests a notice through either interface.; then Access is denied without revealing account facts..
- **invalid_or_excess_requests**: Given An identified agent client submits malformed input or exceeds its rate limit.; when Either interface handles the request.; then The request is rejected with the corresponding validation or rate-limit error and no account facts..

## S3: Explain the base charge change without predicting the bill  (2d)
As a Bill payer, I want An explanation of how my expiring discount affects my base charge., so that I do not mistake the discount amount for a forecast of my total bill..
Standards: AP-2, SD-5, SD-6, TS-2, TS-3, TS-5

- **account_specific_explanation**: Given Approved SIT fixtures include a $25 discount and a different recorded discount, each with an unaffected add-on.; when The signed-in billing page renders each notice from billing facts using a fixed template.; then Each notice gives the recorded end date, attributes the matching monthly base charge increase to discount expiry, and includes the recorded disclosures without predicting a total..
- **uncertain_charge_effect**: Given An overlapping promotion, add-on rule or proration makes the base charge increase uncertain.; when The notice result is requested.; then No notice or estimated increase is returned..
- **missing_or_conflicting_facts**: Given A required billing fact or disclosure is missing or contradicts the approved billing record.; when The notice result is requested.; then No notice is returned or displayed..

## S4: Keep the billing page accessible and available  (1d)
As a Bill payer, I want A readable billing page even when notice data is unavailable., so that I can still review my normal billing information..
Standards: AP-5, SD-1, TS-1, TS-2

- **notice_failure_isolated**: Given The notice request times out or the billing record is incomplete.; when I open the billing page.; then Normal billing content remains available without a notice or estimate..
- **screen_reader_order**: Given A valid notice is displayed.; when I read the billing page with a screen reader.; then The explanation and disclosures are read in page order..
- **privacy_safe_request_events**: Given Notice requests include successes, suppressed notices, rejections and timeouts.; when Each request completes.; then A structured event records caller class, operation, latency and outcome without addresses or other personal data..

## S5: Assign eligible accounts before the notice window  (1d)
As a Care operations lead, I want A stable, randomized account-level holdout., so that I can compare the notice with the usual billing experience..
Standards: AP-4, TS-2, TS-3

- **assignment_independent_of_visits**: Given Eligible pilot accounts have not yet entered the notice window.; when Random assignment runs using the agreed allocation.; then Each account receives one persistent notice or holdout assignment outside process memory without needing a page visit..
- **holdout_stays_unexposed**: Given Otherwise qualifying accounts in both groups are within the notice window.; when Authorized clients request notices across sessions through either interface.; then Only notice-group accounts receive the notice and holdout accounts retain the usual experience..

## S6: Report roll-off calls and notice reach separately  (2d)
As a Care operations lead, I want Call rates for both groups and a distinct measure of notice reach., so that I can distinguish low exposure from an ineffective explanation..
Standards: TS-2, TS-3

- **call_rate_includes_repeat_calls_and_nonvisitors**: Given Synthetic groups include nonvisitors and repeated roll-off calls inside and outside the observation window.; when Calls are counted from 30 days before promo end through 30 days after the first affected bill is issued.; then Each rate counts all in-window roll-off calls, including repeats, per 100 assigned eligible accounts, including nonvisitors..
- **reach_counts_accounts_once**: Given Notice-group accounts include repeat viewers, nonvisitors and accounts with no view before promo end.; when The report calculates reach against the 50% target.; then Reach is the distinct count of accounts with a pre-end view divided by all notice-group accounts..
- **call_reduction_decision**: Given The agreed sample size and observation period define sufficient data for comparison.; when The report evaluates the 15% relative call-rate reduction target against the concurrent holdout.; then It reports call reduction separately from reach and marks the comparison inconclusive if data are insufficient..
