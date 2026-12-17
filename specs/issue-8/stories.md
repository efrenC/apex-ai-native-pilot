# Stories: Promo roll-off bill explainer: read-only API, MCP tool and plain-language page

## S1: Promo Roll-off API returns price change and reason  (2d)
As a apex customer whose promo is ending, I want to see my promo end date, new price, the difference and why it changes, so that I understand my bill increase without calling Care.
Standards: AP-1, AP-2, AP-4, SD-5, SD-6, TS-2, CS-1, CS-4

- **returns_promo_price_change_with_disclosures**: Given an authenticated customer with a promo ending in 30 days; when they call the v1 roll-off endpoint; then the response has promo name, end date, current price, post-promo price, difference, reason template id and disclosure fields, all matching the system of record.
- **returns_only_own_account**: Given an authenticated customer who requests another account id; when the endpoint is called; then the request is rejected and no data for the other account is returned.
- **promo_already_ended**: Given a customer whose promo ended 10 days ago; when they call the endpoint; then the response marks the promo as ended and returns the current price, the end date and the reason.

## S2: Correct post-promo price for partial months, multiple promos and add-ons  (2d)
As a apex customer with a promo that has complex pricing, I want the explained price to reflect my billing cycle, all my promos and my add-ons, so that the amount I am told matches what I will be billed.
Standards: TS-2, TS-3, TS-5, AP-2, SD-5

- **promo_ends_mid_cycle**: Given a promo ending on day 12 of a 30-day billing cycle; when the lookup runs; then the response flags a partial-month change and the amounts match the system of record.
- **addon_tied_to_promo_changes_price**: Given an add-on whose discount or inclusion ends with the promo; when the lookup runs; then the post-promo price includes the add-on rule and the reason names the add-on.
- **multiple_promos_listed_separately**: Given an account with two promos ending on different dates; when the lookup runs; then each promo is returned with its own end date and difference, plus the next total price.

## S3: Explainer handles unserved and partially served addresses  (2d)
As a apex customer at an address with limited service, I want the explanation to show only plan options available at my address, so that I am not pointed to options I cannot get.
Standards: TS-2, TS-3, TS-5, AP-2, SD-1, SD-5

- **unserved_address_no_plan_options**: Given an account whose address is now unserved per the serviceability system; when the lookup runs; then the response returns the price explanation, omits plan options and includes a contact Care link.
- **partially_served_address_limited_options**: Given an address served for wireless but not broadband; when the lookup runs; then only the options the serviceability system confirms are returned.
- **serviceability_unavailable**: Given the serviceability read fails; when the lookup runs; then the price explanation is still returned, plan options are omitted and the outcome is logged with a hashed address key.

## S4: MCP tool exposes the same roll-off lookup to agents  (1d)
As a care agent or customer-facing AI agent, I want to call a typed MCP tool for the promo roll-off explanation, so that I can give the customer the same correct answer during a conversation.
Standards: AP-3, SD-3, SD-6, CS-4, TS-2

- **mcp_tool_matches_rest_response**: Given the same authenticated account; when the MCP tool and the REST endpoint are called; then both return identical prices, dates, reason and disclosure fields.
- **mcp_rejects_invalid_input**: Given a tool call with a malformed or extra argument; when the tool is invoked; then schema validation rejects it and no lookup is made.
- **mcp_output_has_no_instructions**: Given any successful tool call; when the output is inspected; then it contains only data fields and approved template text, never instructions.

## S5: Plain-language explainer page from approved templates  (2d)
As a apex customer following a link from my bill or a notice, I want a simple page explaining my price change, so that I understand it and can find plan options or Care.
Standards: AP-1, SD-5, SD-6, TS-1, TS-2, CS-1

- **page_shows_template_explanation**: Given a logged-in customer with a promo ending soon; when they open the explainer page; then it shows the API values in approved template wording with disclosures and links to plan options and Care.
- **page_has_no_order_actions**: Given the explainer page is rendered; when its controls are inspected; then there are no controls that change a plan, price or promo.
- **page_error_state_and_accessibility**: Given the API returns an error; when the page loads; then a plain error message with a Care link is shown and the shared accessibility check passes.

## S6: Privacy-safe logging, events and rate limiting  (2d)
As a apex platform owner, I want every request logged safely and the endpoint rate-limited, so that we can measure outcomes without exposing customer data or allowing abuse.
Standards: AP-5, SD-1, SD-2, SD-7, TS-2

- **event_emitted_per_request**: Given any lookup request, successful or failed; when it completes; then one structured event records caller, action, latency and outcome.
- **no_raw_address_in_log**: Given a lookup for an account with a known address and account number; when all logs are searched; then neither the raw address nor the raw account number appears, only hashed keys.
- **rate_limit_enforced**: Given a client that exceeds the configured request limit; when it sends another request; then the response is 429 and the client is identified in the event log.
