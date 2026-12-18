# PRD: Promo roll-off explainer

## Problem
Each month, customers whose 12-month promotion ends see their bill rise (the requester cites about $25) and call Care to ask why. Agents spend time explaining the same thing. The requester wants customers to understand the change before they call, and success is "fewer roll-off calls."

We don't yet know how many calls this is, how long each takes, or what customers ask. The first deliverable is therefore a measurable baseline, then a small, read-only explainer that shows a customer what changed and why.

## Target users
- **Primary:** Residential customers whose promotional price has ended, or ends within the next 30 days.
- **Secondary:** Care agents, who can use the same explanation during a call. This also lets AI agents call it (AP-3).
- **Internal:** The Care operations lead (requester), who needs call-volume reporting.

## Success metrics
Baselines are unknown (see Open questions). Targets below are proposals for the product owner to confirm.

| Metric | Baseline | Target |
| --- | --- | --- |
| Roll-off calls per 100 customers hitting roll-off (Care disposition code or equivalent) | Measure in week 1 from the prior 3 months | 20% relative reduction within 60 days of launch |
| Share of customers reaching roll-off who open the explainer | 0% | At least 30% |
| Avg handle time on roll-off calls | Measure in week 1 | 10% reduction (agent use of the explainer) |
| Explainer p95 response time | n/a | Under 500 ms |
| Price and date values that match the system of record | n/a | 100% (SD-5) |
| Raw addresses in logs | n/a | 0 (SD-1) |
| Line coverage on new code / pricing rules | n/a | 80% / 100% (TS-5) |

## Scope (in)
1. **Baseline report (week 1):** Roll-off call volume, handle time and top call reasons for the last 3 months, from existing Care reporting (read-only).
2. **Roll-off explainer API:** Given an authenticated customer account, it returns:
   - promo name and end date
   - current price
   - price after roll-off, and the dollar difference
   - the customer's available next steps
   - required regulatory disclosures
3. **MCP tool** exposing the same capability, with typed inputs and plain-language descriptions (AP-3).
4. **Simple customer-facing explainer page/component** (React + TypeScript) consuming that API. It uses fixed template wording, not model-generated text.
5. **Structured event logging and a dashboard query** for views and outcomes (AP-5).
6. **Draft message wording** for a future proactive notice, delivered as content only.

## Scope (out)
- Sending emails, SMS or push notifications, or any new outbound campaign.
- Creating, changing, extending or removing promotions or prices, and any write to billing, serviceability or orders (AG-5, AP-2).
- Offering retention discounts or new promotions.
- LLM-generated explanations or a chatbot (avoids TS-4 eval scope and SD-5 risk in v1).
- Bill-dispute handling and payment features.
- Business customers and wireless-only plans (unless the product owner says otherwise).

## Requirements
- **R1 API first (AP-1):** Versioned, OpenAPI 3.1 contract published before the UI is built.
- **R2 Agent-callable (AP-3):** MCP server with a tool equivalent to the REST endpoint.
- **R3 Read-only data (AP-2):** Promo and price data come from a read-only adapter to billing/pricing systems. The service has no write path.
- **R4 System-of-record values (SD-5):** All prices, dates and eligibility come from the system of record, never from model text or hard-coded values.
- **R5 Disclosures (SD-6):** Required regulatory disclosures, such as broadband label fields, accompany every price returned.
- **R6 Access control (SD-2, A01/API1):** The endpoint returns data only for the authenticated customer. It requires an API key or OAuth client, is rate-limited, and agent traffic is identified rather than blocked.
- **R7 Personal data (SD-1, SD-7):** Logs carry a hashed account key, never a raw address or name. No personal data goes into the repo, prompts or URLs.
- **R8 Stateless (AP-4):** No session state in process memory.
- **R9 Observability (AP-5):** Every request emits an event with who, what, latency and outcome. This includes whether the customer later called Care, if joinable.
- **R10 Edge cases (TS-3):** Acceptance tests cover:
    - promo ending today, in the past, or in the future
    - customer with no promo
    - promo already extended or replaced
    - add-on or bundle credits that also end
    - price that does not change
    - address with partial or no service, returning a safe "can't explain" response
- **R11 Testing (TS-1, TS-2, TS-5):** Given/When/Then acceptance tests are written before code. The shared contract, security and accessibility checks run in CI. Coverage is 80% overall and 100% on pricing and eligibility logic.
- **R12 Code and review (CS-1 to CS-4, RV-1, RV-2):** Typed code with pydantic models at boundaries, docstrings on all tools, and work delivered by pull request. Agent-authored PRs carry the `agent-authored` label and need one human approval.
- **R13 Pipeline security (SD-4, SD-9, SD-10):** SCA, secret and SAST scans run on every PR. Dependencies are locked and come from approved registries.
- **R14 Plain language and accessibility:** The explainer is written at a reading level the product owner approves and passes the accessibility checks in TS-1.
- **R15 Size:** Target delivery is 3 weeks for 4 to 5 people. Week 1 covers baseline and API contract, week 2 the API, MCP tool and page, and week 3 testing, SIT and hardening.

## Assumptions
- The explainer is shown inside an existing authenticated Apex account experience, so the caller's identity is already established. Care agents access it through their existing tooling.
- The roll-off case is a single broadband promo ending after 12 months with a price increase. The "$25" is an example, not a fixed amount.
- A read-only adapter to the system holding promo and price data exists or can be built within the timeline.
- Care already tags roll-off calls, or call reasons can be classified well enough to give a baseline.
- The 20% call-reduction and 30% open-rate targets are placeholders pending baseline data.
- Fixed template text is acceptable for v1, so no LLM is involved and TS-4 does not apply. If an LLM is later added, it must go through the model gateway with approved models only (AP-6) and have a 20+ case eval set.

## Open questions
1. How many roll-off calls occur per month, and what is the average handle time? Is there a reliable Care disposition code?
2. Which system is the source of truth for promo end dates and post-promo prices, and is read access available?
3. How are customers authenticated in the channel where this will live (app, web or both)? Is a Care-agent view needed in v1?
4. Can customers act on the information, for example by moving to a new promo or plan? If yes, where does that happen, since this service does not write?
5. Which regulatory disclosures apply to a post-promo price, and who owns the approved wording?
6. Are customers currently notified before roll-off, and through which channel? Could the explainer link ride along on an existing notice?
7. Does the pricing change involve bundled add-ons or credits beyond the headline promo?
8. Is there a deadline, such as a billing cycle or campaign, that should shape sequencing?
9. Who owns the final customer-facing wording: Care, Marketing or Legal?

## Approver
Pending: human product owner
