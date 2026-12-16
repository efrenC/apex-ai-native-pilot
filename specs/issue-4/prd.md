# PRD: Promo roll-off explainer

## Problem
Each month, customers whose 12-month promotional price ends see their bill rise by about $25 and call Care to ask why. Agents spend call time explaining a change that is predictable and documented. The Care operations lead wants customers to understand the increase before they call.

The request does not say which channel, which customers, or what the call volume is today. This PRD proposes the smallest digital fix that can ship in 2 to 4 weeks. It makes the roll-off visible and explained in plain language, in a form that both customers and Care agents can use.

## Target users
- **Primary:** Apex customers (assumed to be residential broadband) whose promo ends within the next 30 days or ended within the last 60 days.
- **Secondary:** Care agents, who need the same explanation to read to a customer in seconds. The explanation is exposed to them as an agent-callable tool (AP-3).
- **Stakeholder:** The Care operations lead, who owns the call-volume outcome.

## Success metrics
Baselines are unknown (see Open questions). Targets below are working assumptions to be confirmed by the product owner.

| Metric | Baseline | Target |
| --- | --- | --- |
| Roll-off-tagged calls per month among customers who received the explainer link | Unknown; measure in week 1 | 20% lower than a comparable group that did not receive it, within 2 billing cycles of launch |
| Explainer view rate (views ÷ customers sent the link) | n/a | At least 35% |
| Average handle time on roll-off calls where the agent uses the explainer tool | Unknown; measure in week 1 | 1 minute shorter than the baseline |
| Explainer price and date matching the system of record | n/a | 100% on the test set (SD-5) |
| p95 API response time | n/a | Under 500 ms |
| Raw addresses or account numbers found in logs | n/a | 0 (SD-1) |

## Scope (in)
1. A **versioned read-only "promo roll-off" API** (OpenAPI 3.1). For one authenticated account it returns:
   - promo name
   - promo end date
   - current monthly price
   - price after roll-off
   - the dollar difference
   - the reason in plain language
   - required regulatory disclosures
2. An **MCP tool** for the same capability, with typed inputs and plain-language descriptions, so Care agents and other agents can call it.
3. A **simple customer-facing explainer page** that calls the API and shows the same information, with a link to existing self-service options (for example, "Review my plan").
4. **Linking to the explainer** from one existing customer notification channel, if one is available (see Open questions). If none is available, the page and API ship without the proactive link.
5. **Event logging and a measurement plan** so call-reduction can be assessed (AP-5, OB-1 to OB-3).

## Scope (out)
- Building a new notification or messaging platform.
- Retention offers, discounts, re-promo, or any plan change or order. Writes go through the existing order API (AP-2) and are not part of this work.
- Changing promo terms, pricing, or bill presentation.
- Chat or voice bots that answer roll-off questions in free text.
- Business or wireless-only accounts, unless the data shows they are a significant share (see Open questions).
- Any use of an LLM to produce prices, dates, or eligibility text (SD-5).

## Requirements
**Functional**
1. **R1 API first (AP-1).** Ship the versioned API and OpenAPI contract before the explainer page.
2. **R2 Agent-callable (AP-3).** Expose the same capability as an MCP tool with typed inputs and plain-language descriptions.
3. **R3 Read-only (AP-2).** Read promo and price data only through a read-only adapter to the system of record. No writes to billing, serviceability, or orders.
4. **R4 System of record (SD-5).** All prices and dates come from the system of record. Explanatory text is templated, not model-generated.
5. **R5 Disclosures (SD-6).** Required regulatory disclosures (for example, broadband label fields) are returned with every price.
6. **R6 Plain language.** The page and tool state in one or two sentences: what the promo was, when it ended or ends, what the new price is, and why it changed.
7. **R7 No promo case.** If an account has no promo ending in the window, the API returns a clear "no upcoming roll-off" response, not an error.

**Security and privacy**
8. **R8 Authenticated access (SD-2, OWASP API1/API2).** Access is authenticated. A caller can only retrieve data for the account it is authorized for. Public endpoints are rate-limited. Agent traffic is identified, not blocked.
9. **R9 Personal data (SD-1, SD-7).** Logs contain a hashed account key only, with no raw address, account number, or contact details. No personal data in the repo, URLs, or prompts.
10. **R10 Input validation (SD-3).** Tool inputs are validated against schemas. Tool outputs are data only and never contain instructions.

**Quality and operations**
11. **R11 Stateless (AP-4).** No session state in process memory.
12. **R12 Observability (AP-5).** Every request emits a structured event (who, what, latency, outcome), including whether it came from the page or the agent tool.
13. **R13 Edge cases (TS-3).** Acceptance tests cover:
    - promo ending today, in the past, and in the future
    - a promo that ends mid-cycle
    - add-on or bundle rules that change the post-promo price
    - accounts with more than one promo
    - an address that is unserved or partially served, if it affects pricing
14. **R14 Tests (TS-1, TS-2, TS-5).** Every story has Given/When/Then tests written first. Coverage is at least 80% on new code and 100% on pricing and eligibility rules. Shared contract, security, and accessibility checks run in CI.
15. **R15 Accessibility.** The explainer page passes the shared accessibility checks (TS-1).
16. **R16 Code and review (CS-1 to CS-4, RV-1, RV-2).** Typed code with docstrings, no secrets in code, and every change through a pull request labeled `agent-authored` with one human approval.
17. **R17 Security scanning (SD-4, SD-8).** SCA, secret scan, and SAST run on every pull request, with OWASP checks.
18. **R18 LLM use (AP-6, TS-4).** The design needs no LLM. If one is added later, it must go through the model gateway with approved models only, and it needs an eval set of at least 20 cases with a pass threshold set in the spec.

## Assumptions
- Roll-off drivers are mostly the 12-month promo ending with a roughly $25 increase, as the request states. Other causes of bill increases are out of scope.
- Promo end date and post-promo price are available from an existing system of record through a read-only adapter.
- Customers can already authenticate to an Apex self-service channel, and the explainer can reuse that authentication.
- At least one existing channel (for example, email, SMS, or bill notice) can include a link without building new messaging infrastructure.
- Care can tag calls as "promo roll-off" today, or can start tagging within the first week.
- The target in the metrics table (20% fewer roll-off calls) is a working assumption, since no target was given.
- No deadline was given, so the work is planned as a 2 to 4 week effort for a team of 4 to 6.

## Open questions
1. What is the current monthly volume of roll-off calls, and the average handle time? Is there a call-reason code to measure it?
2. Is the $25 increase uniform, or does it vary by plan, bundle, or add-ons? Where are the rules held?
3. Which system of record holds promo end dates and post-promo prices, and does a read-only adapter already exist?
4. Which customer channels exist for a proactive notice (email, SMS, app, bill message)? Is customer consent in place for each, and who owns them?
5. What authentication will the explainer page use, and does the public endpoint need an API key or OAuth client (SD-2, flagged as an open gap in the OWASP table)?
6. Which regulatory disclosures must accompany the post-promo price?
7. Is there a legal or compliance requirement on how and when customers must be told about promo expiry?
8. Should the explainer show any next-step options (for example, "Review plans"), or only information? Retention offers are out of scope here.
9. Do business or wireless accounts have the same roll-off problem, and should they be included later?
10. Can a control group be held out (customers not sent the link) so the call reduction can be measured fairly?

## Approver
Pending: human product owner
