# Stories: Promo roll-off bill explainer: show customers when their promo ends, what they will pay next, and why

## S1: Read-only promo roll-off calculation from the system of record  (3d)
As a care operations lead, I want the service to read promo end date and prices through a read-only adapter and work out the real dollar difference, so that every price and date shown is exact and never guessed.
Standards: AP-2, AG-5, SD-5, CS-1, CS-4, TS-2, TS-3, TS-5

- **promo_ending_today_returns_actual_delta**: Given an account whose 12-month promo ends today and whose post-promo price is $25 higher; when the roll-off calculation runs; then it returns the end date, current price, post-promo price and a $25 difference, all taken from the system of record.
- **multiple_promos_each_reported**: Given an account with two promos that end on different dates; when the roll-off calculation runs; then each promo is returned with its own end date and price change, and the earliest one is flagged as next.
- **add_on_with_own_promo_listed_separately**: Given an account with an add-on that has its own promo and price; when the roll-off calculation runs; then the add-on price change is shown as its own line and is not folded into the base plan difference.

## S2: Handle accounts that are out of window, unserved or unavailable  (2d)
As a residential customer, I want a clear and safe answer when my promo is not rolling off, my address is not fully served, or data is unavailable, so that I am never shown a wrong or guessed price.
Standards: SD-5, AP-2, TS-2, TS-3, TS-5

- **no_promo_or_ended_promo_states**: Given one account with no promo, one whose promo ended 31 days ago, and one whose promo ends in 90 days; when the explainer is requested for each; then each gets a distinct state of no promo, promo ended, or not yet in window, and none shows a roll-off price rise.
- **partially_served_or_changed_address_returns_safe_state**: Given an account whose service address is only partially served or was changed after the promo started; when the explainer is requested; then it returns an address-review state with no post-promo price and points the customer to Apex support.
- **system_of_record_unavailable_returns_safe_message**: Given the system of record times out or returns an error; when the explainer is requested; then it returns a safe retry message and no price or date.

## S3: Versioned REST API with template explanation and disclosures  (3d)
As a digital product engineer, I want a versioned REST endpoint with an OpenAPI 3.1 contract that returns the roll-off details, a templated explanation and required disclosures, so that the UI and other channels can use one consistent, agent-readable contract.
Standards: AP-1, AP-4, SD-5, SD-6, CS-1, CS-4, TS-1, TS-2, TS-5

- **response_matches_openapi_contract**: Given the published OpenAPI 3.1 contract for version 1; when a valid request is made for an account in window; then the response validates against the contract and includes end date, current price, new price, difference and explanation.
- **disclosures_returned_with_every_price**: Given an account with a post-promo price; when the explainer is requested; then the regulatory disclosure fields are in the response alongside the price.
- **explanation_is_template_filled_with_sor_values**: Given system-of-record values for an account; when the explanation text is built; then it comes from a fixed template with those values inserted, uses no model call, and holds no session state in memory.

## S4: Authentication, object-level authorization and rate limiting  (2d)
As a security reviewer, I want the endpoint to accept only verified account context, return only that account's data, and limit request rates, so that no customer can see another customer's promo or price data.
Standards: SD-2, SD-8, AP-4, TS-1, TS-2

- **other_accounts_data_denied**: Given a caller verified for account A; when the caller requests the explainer for account B; then the request is rejected with a forbidden response and no data from account B.
- **missing_credentials_rejected**: Given a request with no API key or OAuth token; when it reaches the endpoint; then it is rejected as unauthorized and nothing is read from the system of record.
- **rate_limit_enforced**: Given a client that exceeds the configured request limit; when it sends another request; then it receives a 429 response and the event is logged.

## S5: MCP tool plus structured events with hashed identifiers  (2d)
As a care agent or AI assistant, I want an MCP tool that returns the same explainer, with every request logged safely, so that explanations are consistent across channels and explainer views can be measured against roll-off calls.
Standards: AP-3, AP-5, SD-1, SD-3, SD-7, CS-4, TS-2

- **mcp_tool_matches_rest_result**: Given an account in window and the MCP tool with typed inputs; when the tool is called and the REST endpoint is called for the same account; then both return the same prices, dates, explanation and disclosures.
- **event_emitted_per_request**: Given any explainer request, successful or failed; when the request completes; then one structured event records who, what, latency and outcome using a hashed account key, and it can be counted as an explainer view.
- **no_raw_address_in_log**: Given a request for an account with a known service address; when the logs and events are inspected after the request; then they contain only hashed keys and no raw address or other personal data.

## S6: Accessible web component that shows the explainer  (3d)
As a residential customer, I want to see when my promo ends, my new price and why it changes, with a link to my options on Apex, so that I understand the bill change before it arrives and do not need to call Care.
Standards: AP-1, AP-2, CS-1, TS-1, TS-2, TS-3, SD-6

- **component_shows_roll_off_details**: Given a logged-in customer whose promo ends in 20 days; when the component loads and calls the API; then it shows the end date, current price, new price, difference, explanation, disclosures and a link to Apex options.
- **component_shows_safe_states**: Given the API returns no promo, address review, or system unavailable; when the component renders; then it shows the matching plain message and no price.
- **component_passes_accessibility_checks**: Given the component in each display state; when the shared accessibility checks run in CI; then they pass with no critical violations, and the component makes no write calls to any system.
