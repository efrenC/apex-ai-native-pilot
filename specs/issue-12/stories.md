# Stories: Promo roll-off explainer: baseline, read-only API, MCP tool and customer page

## S1: Roll-off call baseline report  (2d)
As a care operations lead, I want a report of roll-off call volume, handle time and top call reasons for the last 3 months, so that we can set real targets and measure whether the explainer reduces calls.
Standards: AP-2, SD-1, SD-7, TS-2

- **baseline_report_covers_three_months**: Given read-only access to existing Care reporting with roll-off disposition codes; when the baseline report is run; then it shows monthly roll-off call count, average handle time and top call reasons for the prior 3 months.
- **baseline_report_has_no_personal_data**: Given care call records that contain customer names and addresses; when the baseline report output is inspected; then it contains only aggregate figures and no names, addresses or raw account numbers.
- **baseline_report_flags_missing_disposition_code**: Given no reliable roll-off disposition code exists in the Care data; when the baseline report is run; then it states that calls were classified by call reason and marks the figures as an estimate.

## S2: Versioned roll-off explainer API for promo timing  (3d)
As a apex developer building the explainer page, I want a versioned REST endpoint, defined in OpenAPI 3.1, that returns promo name, end date, current price, post-promo price, difference and disclosures, so that customers can see what changes and when, using values from the system of record.
Standards: AP-1, AP-2, AP-4, SD-5, SD-6, CS-1, CS-4, TS-2, TS-3, TS-5

- **promo_ending_in_future_returns_full_explanation**: Given an authenticated customer whose 12-month promo ends in 20 days; when the roll-off endpoint is called; then it returns promo name, end date, current price, post-promo price, dollar difference and the required disclosures, all from the read-only adapter.
- **promo_ending_today**: Given an authenticated customer whose promo ends today; when the roll-off endpoint is called; then it returns the end date as today and the post-promo price that applies from tomorrow.
- **promo_already_ended**: Given an authenticated customer whose promo ended 10 days ago; when the roll-off endpoint is called; then it returns the end date in the past, the price now charged and the dollar difference from the old price.

## S3: Safe handling of service gaps and add-on credit endings  (2d)
As a customer whose service or credits are unusual, I want the explainer to return a safe answer for unserved or partly served addresses and to include add-on credits that also end, so that I am never shown a wrong price or a misleading explanation.
Standards: SD-1, SD-5, SD-6, TS-2, TS-3, TS-5

- **unserved_address_returns_cannot_explain**: Given an authenticated customer whose address is not served; when the roll-off endpoint is called; then it returns a safe 'can't explain' response with no price figures and a pointer to Care.
- **partially_served_address_returns_cannot_explain**: Given an authenticated customer whose address has only partial service; when the roll-off endpoint is called; then it returns the safe 'can't explain' response and does not estimate a price.
- **add_on_credit_ending_is_itemized**: Given a customer whose bundle credit ends on the same date as the promo; when the roll-off endpoint is called; then the total difference includes the credit loss and each ending item is listed separately.

## S4: No-change roll-off cases  (1d)
As a customer with no promo, an extended promo or an unchanged price, I want a clear response that says nothing is changing, or what already changed, so that I am not alarmed or told about a price rise that will not happen.
Standards: SD-5, SD-6, TS-2, TS-3, TS-5

- **customer_with_no_promo**: Given an authenticated customer with no active or recent promo; when the roll-off endpoint is called; then it returns a 'no promotion on your account' status with the current price and disclosures.
- **promo_extended_or_replaced**: Given a customer whose promo was extended or replaced by a new promo; when the roll-off endpoint is called; then it returns the new promo end date and does not report the old end date as a price rise.
- **price_does_not_change**: Given a customer whose post-promo price equals the current price; when the roll-off endpoint is called; then it returns a zero dollar difference and a 'your price is not changing' status.

## S5: MCP tool and access control for the explainer  (3d)
As a care agent or AI agent, I want an MCP tool equal to the REST endpoint that returns data only for the authenticated customer, so that I can explain a roll-off during a call without exposing other customers' data.
Standards: AP-1, AP-3, SD-2, SD-3, SD-8, CS-1, CS-4, TS-2, TS-1

- **mcp_tool_matches_rest_response**: Given an authenticated customer with a promo ending soon; when the MCP tool and the REST endpoint are both called; then both return the same values and the tool has typed inputs and a plain-language description.
- **other_customer_account_denied**: Given a caller authenticated as customer A; when the caller requests the explanation for customer B; then the request is rejected with an authorization error and no data for customer B is returned.
- **missing_credentials_or_rate_limit_rejected**: Given a request with no API key or OAuth token, and a client that exceeds its rate limit; when each request is sent; then the first is rejected as unauthenticated and the second is throttled, with agent traffic identified rather than blocked.

## S6: Customer explainer page with event logging  (3d)
As a customer reaching promo roll-off, I want a plain-language, accessible page showing what is changing and why, so that I understand the change before I call Care, and Apex can measure whether it helps.
Standards: AP-4, AP-5, SD-1, SD-5, SD-6, CS-1, TS-1, TS-2, TS-5

- **page_shows_fixed_template_with_api_values**: Given the API returns a promo ending in 20 days with a $25 increase; when the customer opens the explainer page; then the page shows fixed template wording with the API's dates, prices and disclosures and passes the accessibility checks.
- **view_event_logged_with_hashed_key**: Given a customer opens the explainer page; when the request completes; then an event with who, what, latency and outcome is logged using a hashed account key.
- **no_raw_address_in_log**: Given a customer whose address is known to the system; when the page is viewed and all emitted logs are scanned; then no raw address or name appears in any log outside the request scope.
