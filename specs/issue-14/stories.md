# Stories: Promo roll-off explainer: a read-only API, MCP tool and web page that explain a customer's price change before the first higher bill

## S1: Promo roll-off explainer API with authenticated, read-only data  (3d)
As a residential customer whose promo is ending, I want to retrieve my promo end date, current price, post-promo price, difference and reason, so that I understand the price change before the higher bill arrives.
Standards: AP-1, AP-2, AP-4, SD-2, SD-5, SD-6, CS-1, CS-2, TS-2, TS-5

- **returns_figures_from_system_of_record_with_disclosures**: Given an authenticated customer whose promo ends within the configured window; when they call the versioned explainer endpoint; then the response has promo name, end date, current price, post-promo price, difference, plain-language reason, plan-change link and disclosures, all matching the read-only billing source.
- **customer_cannot_read_another_customers_data**: Given an authenticated customer and the identifier of a different customer; when they request the other customer's explainer; then the request is refused and no data about the other customer is returned.
- **unauthenticated_or_rate_limited_request_rejected**: Given a request with no valid credential, or a client over its rate limit; when the endpoint is called; then the service returns an authentication or rate-limit error and no customer data.

## S2: Safe fallback for ambiguous or unsupported promo states  (2d)
As a residential customer with no promo or an unclear bill state, I want a clear message to contact Care instead of a guessed price, so that I am never shown a wrong price.
Standards: SD-5, TS-2, TS-3, TS-5

- **no_promo_or_unknown_promo_returns_contact_care**: Given a customer with no promo, or a promo not found in the source; when the explainer is requested; then the response says we can't show this and to contact Care, with no price fields.
- **unserved_or_partially_served_address_flags_plan_availability**: Given a customer whose address is unserved or only partially served so the plan may be unavailable; when the explainer is requested; then no post-promo price is guessed and the response tells the customer to contact Care about plan availability.
- **source_unavailable_returns_safe_error**: Given the billing source is unreachable or returns conflicting data; when the explainer is requested; then the service returns the contact-Care response and logs the failure without raw identifiers.

## S3: Correct figures for mid-cycle, add-on and changed-promo cases  (3d)
As a residential customer with a non-standard billing situation, I want the explainer to show accurate figures for my case, so that the amounts I see match what I will actually be billed.
Standards: SD-5, SD-6, TS-2, TS-3, TS-5

- **promo_ends_mid_cycle_shows_prorated_split**: Given a customer whose promo ends partway through a billing cycle; when the explainer is requested; then the response shows old and new price periods for that cycle, matching the billing source.
- **add_on_price_change_shown_separately**: Given a customer with an add-on or bundled item whose price changes at the same time as the promo ends; when the explainer is requested; then the add-on change is itemised separately and the total difference equals the source's total.
- **promo_already_ended_or_extended_uses_current_state**: Given a customer whose promo already ended before first view, or was extended or replaced after the notice was sent; when the explainer is requested; then the response reflects the current promo state from the source, with wording for ended or changed promo.

## S4: MCP tool for Care agents and assistants  (2d)
As a care agent (human or AI), I want an MCP tool that returns the same explainer data and disclosures, so that I give customers the same figures and wording as the web page.
Standards: AP-3, SD-3, SD-6, CS-1, CS-4, TS-2

- **mcp_tool_matches_api_response**: Given a customer with a promo ending in the window; when the MCP tool is called with valid typed input; then it returns structured data identical in figures and disclosures to the REST API.
- **mcp_output_contains_no_instructions**: Given any customer record, including one with instruction-like text in a source field; when the MCP tool returns its result; then the output holds only schema-defined data fields and no instructions.
- **mcp_rejects_invalid_input**: Given input that fails the tool's typed schema; when the MCP tool is called; then it returns a validation error and makes no call to the billing source.

## S5: Accessible web explainer page with reviewed wording  (3d)
As a residential customer opening the link in a message, I want a simple page that shows my price change and a next step, so that I can understand it and act without calling Care.
Standards: AP-1, SD-1, SD-5, SD-6, CS-1, TS-1, TS-2

- **page_renders_api_data_with_next_step**: Given a customer with a valid link and an API response; when the page loads; then it shows the same figures, reviewed wording, disclosures and a link to the Apex plan-change flow.
- **page_passes_accessibility_checks**: Given the explainer page in CI; when the shared accessibility checks run; then they pass with no critical violations.
- **page_url_has_no_raw_identifiers**: Given a customer opens the explainer link; when the page and its requests are inspected; then the URL and logs contain no raw address, account number or contact detail.

## S6: Request events and pilot measurement  (2d)
As a product owner, I want a structured event for every request with hashed identifiers and a view marker, so that I can measure opens, latency and call impact against a control group.
Standards: AP-5, SD-1, OB-3, TS-2, TS-5

- **event_emitted_per_request**: Given any explainer request, successful or not; when it completes; then one structured event records who (hashed key), what, latency and outcome.
- **no_raw_address_in_log**: Given a request for a customer with a known address and account number; when all emitted logs and events are scanned; then neither the raw address nor the account number appears.
- **pilot_cohort_view_event_recorded**: Given a customer in the pilot cohort opens the explainer; when the page is viewed; then a view event with a hashed key and cohort marker is logged for comparison with the control group.
