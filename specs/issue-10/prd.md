# PRD: Promo roll-off bill explainer

## Problem
Each month, customers whose 12-month promotion ends see their bill rise by $25 and call Care to ask why. Agents spend call time explaining a change that is predictable and known in advance. Customers currently have no clear digital way to see when their promo ends, what their new price will be, and what their options are before the bill arrives.

The request title ("Promo test - checking CI fix for Node.js 20") does not match the body. This PRD is based on the body text (see Open questions).

## Target users
- **Primary:** Residential customers whose promotional price is ending within the next 60 days (assumed window).
- **Secondary:** Care agents, who can use the same explainer during a call (via the API or MCP tool) so explanations are consistent.
- **Requester:** Care operations lead.

## Success metrics
Baselines are not provided and must be confirmed before build (see Open questions). Targets below are assumptions.

| Metric | Target |
| --- | --- |
| Promo roll-off calls per 1,000 promo-ending accounts | 15% lower than baseline within 60 days of launch (assumed target) |
| Explainer price/date accuracy vs. system of record | 100% match in tests (SD-5, TS-5) |
| Explainer response time (p95) | Under 500 ms |
| Requests that emit a structured event (AP-5) | 100% |
| Raw addresses or other personal data in logs | 0 (SD-1) |
| Customers who open the explainer and then call about the same promo within 7 days | Tracked and reported; no target until a baseline exists |

## Scope (in)
- A versioned, read-only REST API (OpenAPI 3.1) that returns, for an authenticated customer's account: promo end date, current monthly price, post-promo monthly price, the dollar difference, and a plain-language explanation (AP-1, AP-2).
- An MCP tool exposing the same capability with typed inputs and plain-language descriptions (AP-3).
- One small web page or UI component that calls the API and shows the explanation and a link to Apex-owned options. Plan changes happen on Apex, not in this service.
- Explanation text produced from fixed templates filled with system-of-record values. No LLM generates customer-facing text.
- Required regulatory disclosures returned with every price (SD-6).
- Structured event logging for every request using hashed identifiers (AP-5, SD-1).
- Measurement of explainer views against roll-off call volume.

## Scope (out)
- Proactive outbound messages (email, SMS, push, bill inserts). Consent and channel rules are unknown. This is a likely follow-up.
- Any write to billing, orders, or promo systems, including extending or re-applying promos (AP-2, AG-5).
- Plan comparison or retention offers, and negotiation or personalized offers.
- Bill dispute handling and non-promo bill increases (fees, taxes, rate changes).
- Wireless promos, unless confirmed in scope (see Open questions).
- LLM-generated customer text. If added later, it needs an eval set of at least 20 cases (TS-4).

## Requirements
1. **API first.** Ship the versioned API and its OpenAPI 3.1 contract before the UI (AP-1).
2. **Agent-callable.** Expose an MCP server tool alongside REST (AP-3).
3. **Read-only.** Retrieve promo and price data only through read-only adapters. No writes to any system of record (AP-2, AG-5).
4. **System-of-record prices.** All prices, dates and eligibility shown come from the system of record, never from model or template-invented text (SD-5).
5. **Disclosures.** Include regulatory disclosures, such as broadband label fields, with every price returned (SD-6).
6. **Access control.** A customer can see only their own account's data. Require authentication and object-level authorization (SD-2, OWASP A01/API1). The endpoint is rate-limited (SD-2).
7. **Privacy.** Log only hashed account or address keys outside the request scope (SD-1). No personal data in the repo, prompts or test data. Test data uses `example.com` emails and `555-01xx` phones (SD-7).
8. **Statelessness.** No session state in process memory (AP-4).
9. **Observability.** Emit a structured event (who, what, latency, outcome) for every request (AP-5).
10. **Edge cases (TS-3).** Acceptance tests must cover:
    - promo already ended;
    - promo ending today or within the window;
    - no promo on the account;
    - account with a partially served or changed service address;
    - add-on rules, where an add-on carries its own promo or price;
    - multiple promos on one account;
    - system-of-record unavailable, which returns a safe message and never a guessed price.
11. **Testing.** Contract, security and accessibility checks run in CI (TS-1). Every story has Given/When/Then tests written before code (TS-2). Coverage is at least 80% on new code and 100% on pricing and eligibility logic (TS-5).
12. **Standards.** Typed code with pydantic or strict TypeScript (CS-1), no secrets in code (CS-2), docstrings on all public functions and tools (CS-4).
13. **Review and delivery.** Changes arrive as agent-authored pull requests with one human approval (RV-1, RV-2, AG-10).

## Assumptions
- A read-only adapter to promo and pricing data exists or can be built within the timeframe (AP-2).
- Customers reach the explainer through an existing authenticated Apex channel (logged-in account page or app). This service receives verified account context and does not perform login itself.
- The scope is residential broadband customers with a 12-month promo that rolls off to a price $25 higher. The explainer shows the actual delta per account, not a fixed $25.
- The explainer window is 60 days before promo end through 30 days after.
- Customer-facing text is template-based, so no model is used at runtime and the AP-6 and TS-4 eval requirements do not apply to this release.
- The 15% call reduction is an assumed target pending a baseline from Care operations.
- Work fits 2 to 4 weeks for a team of 4 to 6.

## Open questions
1. The title ("Promo test - checking CI fix for Node.js 20") appears to be unrelated test text. Is this request genuine, and is the title wrong?
2. What is the current monthly volume of roll-off calls, and the average handle time? We need a baseline to confirm the 15% target.
3. Where should the explainer live (web account page, mobile app, Care agent desktop)? Which of these is the first channel?
4. Is there an authenticated, system-of-record source for promo end date and post-promo price, and who owns the read-only adapter?
5. Which regulatory disclosures must accompany a post-promo price in this context (SD-6)?
6. Does the $25 increase apply uniformly, or does it vary by plan or region?
7. Are wireless promos included, or broadband only?
8. Can Care or Marketing approve the explanation wording and the "options" destination link? Who signs off on the text?
9. Are proactive outbound notifications desired as a next phase, and who owns consent rules?
10. How will call reduction be attributed to the explainer (control group, before/after comparison)?
11. Security docs say the Plan Finder exposes no customer records (ADR 0003). This feature does read account-level data, so should it follow a new ADR or the same pattern?

## Approver
Pending: human product owner
