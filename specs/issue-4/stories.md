# Stories: Promo roll-off explainer: read-only API, agent tool and customer page; the proactive notification link is deferred until a channel is confirmed.

## S1: Versioned promo roll-off API: core response  (2d)
As a care agent or customer-facing app, I want a versioned read-only API that returns the promo roll-off details for one account, so that everyone explains the price change from the same system-of-record data.
Standards: AP-1, AP-2, SD-5, SD-6, TS-2, CS-1, CS-4

- **returns_rolloff_details_from_system_of_record**: Given an account whose promo ends within 30 days and the read-only adapter holds its price data; when the roll-off endpoint is called for that account; then the response has promo name, end date, current price, post-promo price, dollar difference, a templated plain-language reason and the regulatory disclosures, all matching the system of record.
- **no_upcoming_rolloff_is_not_an_error**: Given an account with no promo ending in the window; when the roll-off endpoint is called; then it returns a success status with a clear no-upcoming-roll-off result and no price fields.
- **adapter_makes_no_writes**: Given the adapter is wrapped with a spy that records every call; when the endpoint handles any request; then only read operations are recorded and nothing is sent to billing, serviceability or orders.

## S2: Promo date windows and multiple promos  (2d)
As a customer whose promo is ending or has ended, I want the right promo and dates shown whatever the timing or number of promos, so that the explanation is correct for my situation.
Standards: TS-2, TS-3, TS-5, SD-5

- **promo_end_today_past_future_and_outside_window**: Given accounts with promos ending today, 20 days ago, in 25 days, 90 days ago and in 60 days; when the endpoint is called for each; then the first three return roll-off details and the last two return no-upcoming-roll-off.
- **promo_ending_mid_cycle**: Given a promo that ends partway through a billing cycle; when the endpoint is called; then the response gives the exact end date and the post-promo price as held in the system of record, with no estimate made by the service.
- **account_with_more_than_one_promo**: Given an account with two promos, one ending within the window and one not; when the endpoint is called; then the response explains the ending promo and the post-promo price reflects the other promo remaining active.

## S3: Add-on, bundle and address serviceability rules  (2d)
As a customer with add-ons or an address with limited service, I want the post-promo price to reflect my add-ons and serviceability, so that I am never shown a price that does not apply to me.
Standards: TS-2, TS-3, TS-5, SD-5, AP-2

- **addon_or_bundle_changes_post_promo_price**: Given two accounts on the same promo, one with a bundle or add-on that changes the post-promo price; when the endpoint is called for each; then each response shows the post-promo price and difference from the system of record, and the difference is not assumed to be $25.
- **unserved_address_returns_no_price**: Given an account whose address is unserved in the serviceability system; when the endpoint is called; then the response says the price cannot be confirmed and to contact Care, with no price figure and no error.
- **partially_served_address_flagged**: Given an account whose address is served for only some of its services; when the endpoint is called; then the response shows prices only for the served services and flags that the rest cannot be confirmed.

## S4: Authenticated access, privacy-safe logging and events  (2d)
As a security reviewer and Care operations lead, I want access limited to the caller's own account and every request logged without personal data, so that customer data is protected and call reduction can be measured.
Standards: SD-1, SD-2, SD-7, SD-8, AP-4, AP-5, OB-3, TS-2

- **caller_cannot_read_another_account**: Given a caller authenticated for account A; when it requests roll-off details for account B; then the request is rejected and no data for account B is returned.
- **no_raw_address_or_account_number_in_log**: Given a successful request has been handled; when the emitted event and application logs are inspected; then they hold a hashed account key, latency, outcome and source (page or agent tool), and no raw address, account number or contact details.
- **rate_limit_enforced_and_agent_traffic_identified**: Given a client that exceeds the configured request rate; when it sends further requests; then they are rejected with a rate-limit response, and traffic from an agent client is labelled as agent in the event log rather than blocked.

## S5: MCP tool for the roll-off explanation  (2d)
As a care agent or other agent, I want an MCP tool that returns the same roll-off explanation, so that I can read a correct explanation to a customer in seconds.
Standards: AP-3, SD-3, CS-4, TS-2, SD-6

- **mcp_tool_matches_api_response**: Given an account with an upcoming roll-off; when the MCP tool is called with a valid account reference; then it returns the same prices, dates, reason text and disclosures as the REST API.
- **mcp_tool_rejects_invalid_input**: Given a tool call with a missing or malformed account reference, or extra instruction-like text in a field; when the tool validates its input against the typed schema; then the call is rejected with a clear error and nothing is passed on to the adapter.
- **mcp_output_is_data_only**: Given any successful tool call; when the output is inspected; then it contains only typed data fields and the templated explanation, with no instructions to the calling agent.

## S6: Customer explainer page  (3d)
As a apex customer whose promo is ending or has ended, I want a simple page that explains my price change in plain language, so that I understand the increase without calling Care.
Standards: AP-1, TS-1, TS-2, SD-5, SD-6, AP-5

- **page_shows_plain_language_explanation**: Given a signed-in customer with an upcoming roll-off; when they open the explainer page; then it shows the promo, end date, new price, difference, reason in one or two sentences, the disclosures and a link to Review my plan.
- **page_handles_no_rolloff_and_api_failure**: Given a signed-in customer with no upcoming roll-off, and separately an API failure; when the page loads in each case; then the first shows a clear no-upcoming-change message and the second shows a retry message with no invented price.
- **page_passes_accessibility_and_logs_view**: Given the page is rendered in CI; when the shared accessibility checks run and the page is viewed; then no accessibility violations are reported and a view event with its source is logged for the view-rate metric.
