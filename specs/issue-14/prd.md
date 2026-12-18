# PRD: Promo roll-off explainer

## Problem
Each month, customers whose 12-month promotional price ends see their bill rise by about $25 and call Care to ask why. Care agents spend a lot of call time explaining the same thing. Customers get no clear explanation before the higher bill arrives.

The request is vague ("something digital"). This PRD narrows it to one testable idea: give each affected customer a clear, accurate explanation of their price change before the first higher bill, and give Care agents the same explanation in the same words.

**Unknown today:** the monthly volume of roll-off calls, the handle time per call, and what customers are told now (see Open questions).

## Target users
- **Primary: residential customers whose promo is about to end or just ended.** They want to know what changes, when, by how much, and what their options are.
- **Secondary: Care agents (human and AI).** They need the same figures and wording, so answers are consistent.
- **Internal stakeholder: the Care operations lead,** who requested this and owns the call-reduction outcome.

## Success metrics
Targets are proposals. Baselines are unknown and must be confirmed by the product owner (see Open questions).

| Metric | Target | How measured |
| --- | --- | --- |
| Roll-off-tagged calls from customers who viewed the explainer vs. a comparable group who did not | At least 20% fewer, measured over the 60 days after launch | Care call-reason tags + explainer view events (AP-5) |
| Share of notified customers who open the explainer | At least 30% | Event log |
| Accuracy of promo end date, current price, and post-promo price vs. the system of record | 100% match on the full test set (SD-5) | Automated tests; weekly sample audit of 50 live responses |
| p95 API response time | Under 800 ms | Event log latency field (AP-5) |
| Explainer responses that carry required disclosures | 100% (SD-6) | Contract test |
| Raw addresses or account identifiers in logs | 0 | Test `no_raw_address_in_log` (SD-1) |

## Scope (in)
1. **Versioned read-only API** (OpenAPI 3.1, AP-1) that, for one authenticated customer, returns:
   - promo name and end date
   - current monthly price
   - price after the promo ends
   - the difference
   - the reason in plain language (promo ended, standard price applies)
   - required regulatory disclosures (SD-6)
   - a link to Apex's existing plan-change and payment flow
2. **MCP server** exposing the same capability with typed inputs and plain-language descriptions (AP-3), so Care agents and customer-facing assistants can use it.
3. **A simple, accessible web explainer page** that renders the API response and is reachable from a link.
4. **Fixed, reviewed wording templates.** Figures are filled in from the system of record, and no model text is used for prices or dates (SD-5).
5. **Data access through a read-only adapter** to the billing/promo source (AP-2).
6. **Structured event for every request** (AP-5) with hashed identifiers only (SD-1).
7. **A small pilot cohort** (size to be set by the product owner) so call impact can be compared against a control group.

## Scope (out)
- Any write to billing, orders, or promo records (AP-2, AG-5). Plan changes and retention offers stay in the existing order flow.
- Creating new retention offers, discounts, or bill credits.
- Building a new notification or email/SMS system. We assume an existing channel can carry a link (see Open questions).
- Changes to how promos are configured or priced.
- Business-customer and wireless promo types (assumed out until confirmed).
- A chatbot or free-text LLM answers about the bill. This is deliberate, to keep the customer-facing path deterministic.
- Full bill explanation beyond the promo roll-off (taxes, fees, usage).

## Requirements
**Functional**
- **R1** Given a verified customer with a promo ending within a configurable window (assumed 30 days before to 30 days after), the API returns the fields listed in Scope 1.
- **R2** Customers with no promo, an unknown promo, or an ambiguous bill state get a safe "we can't show this, contact Care" response. The service never guesses a price.
- **R3** The explainer page shows the same data as the API, with a clear next step to the Apex plan-change flow.
- **R4** The MCP tool returns structured data with the disclosures attached, and its output contains no instructions (SD-3).
- **R5** Edge cases (TS-3) are covered in acceptance tests:
  - promo ends mid-cycle, so the prorated bill is partly old price and partly new
  - customers with add-ons or bundled items whose price changes at the same time
  - an unserved or partially served address, where the plan may no longer be available
  - a promo already ended before the customer first views the page
  - a promo extended or replaced after the notice was sent

**Non-functional and standards**
- **R6** Access control: a customer can only retrieve their own data. This is a new exposure compared with the Plan Finder, which exposes no customer records (SD-8, A01/API1). Authentication is required (SD-2).
- **R7** Rate limiting on all public endpoints (SD-2).
- **R8** No raw address, account number, or contact detail in logs, URLs, or prompts (SD-1, SD-7). Only a hashed key is logged.
- **R9** Typed code with pydantic or TypeScript strict mode (CS-1), no secrets in code (CS-2), and docstrings an agent can read on every tool (CS-4).
- **R10** Tests:
  - TS-1 shared contract, security, and accessibility checks
  - TS-2 Given/When/Then for every story
  - TS-5 coverage of 80% on new code and 100% on pricing and eligibility logic
- **R11** TS-4 (LLM evals) does not apply, because no LLM is in the customer-facing path. If one is added later, an eval set of at least 20 cases is required first.
- **R12** The service is stateless (AP-4).
- **R13** Delivery follows RV-1 and RV-2: PR-based, labeled `agent-authored`, with human approval at G2 and G3. Run metrics are recorded (OB-1 to OB-3, AG-10).

## Assumptions
- **A1** A read-only source for promo end dates and post-promo prices exists and can be reached through an adapter. If not, scope must shrink or a dependency must be built first.
- **A2** Apex already has a channel (email, SMS, app, or bill message) that can carry a link, owned by another team. We supply the content and link, not the sending.
- **A3** Customers can be authenticated through an existing Apex login or token so the link can be personalised. Without this, only a generic explainer is possible.
- **A4** The roll-off price difference varies by customer. The "$25" from the request is typical, not a fixed value.
- **A5** The 20% call-reduction and 30% open-rate targets are placeholders until a baseline exists.
- **A6** Residential, US, English-only for the first release.
- **A7** A 2 to 4 week build by 4 to 6 people is feasible, given A1 to A3 hold.

## Open questions
1. What is the current monthly volume of roll-off calls, their average handle time, and the cost per call? (Needed to confirm the targets.)
2. Which system holds promo end dates and post-promo prices, and can we get read-only access? Who owns it?
3. Which channel sends the pre-roll-off message, who owns it, and can it include a personalised link?
4. How will customers be authenticated when they open the link?
5. Can Care agents tag roll-off calls consistently enough to measure the outcome? Is there a control group we can hold back?
6. What do customers see today about promo end dates (bill messages, welcome materials)? Is there already approved wording?
7. Which disclosures are required for this notice (SD-6), and who in Legal or Compliance approves the wording?
8. Are there regulatory rules on notice timing for price changes that set the 30-day window?
9. Should the explainer show retention or plan-change options, and are there approved offers to link to?
10. What pilot cohort size and region are acceptable?

## Approver
Pending: human product owner
