# PRD: Explain promo roll-off before the bill rises

## Problem

The Care operations lead reports a monthly spike in calls when a 12-month promotion ends and a customer’s bill rises by $25. Customers need to know **which discount is ending, when it ends, and what changes** before they see the higher bill. The reported $25 increase is not a pricing rule; each notice must use the customer’s billing record (SD-5).

## Target users

- **Primary:** Authenticated customers who view their bill online and have a qualifying promotion about to end.
- **Secondary:** Care operations staff who need to know whether advance notice reduces roll-off calls. No new Care workflow is proposed.

## Success metrics

- **Primary pilot target:** At least **15% fewer roll-off calls per 100 eligible accounts** in the notice group than in a concurrent holdout. Randomly assign eligible accounts before the notice window; count calls from 30 days before promo end through 30 days after, including accounts that never visit the page. Report group sizes, rates and uncertainty. Do not claim a reduction if call tagging or sample size cannot support the comparison.
- **Delivery target:** At least **95%** of eligible notice-group accounts that open the billing page during the notice window see the notice on their first qualifying visit.
- **Accuracy gate:** **100%** of displayed dates, amounts and required disclosures match approved billing fixtures in SIT; **zero** notices disclose another account’s information.

## Scope (in)

Pilot one notice on the authenticated web billing page for one 12-month promotion. Show it during the 30 calendar days before the recorded promo end date. Explain the change to the **recurring service charge**, not the expected total bill. Include account-level holdout assignment and a Care call-rate readout. Target **2–4 weeks for 4–6 people** to ship the pilot; outcome measurement continues afterward.

## Scope (out)

Email, SMS, push notifications, mobile app changes, bill redesign, renewal offers, chatbots, changes to orders or billing, and forecasting taxes, usage or total bill. No expansion to other promotions until the pilot is reviewed.

## Requirements

Each story is scoped for one engineer in under three days, assuming the integrations below exist. Write the tests before implementation (TS-2).

| Story | Acceptance tests |
|---|---|
| **1. Billing facts.** As a customer, I want the notice to use my recorded offer so that I can trust the explanation. | **Given** a matching active promotion with authoritative end date, current and post-promo recurring charges, effective date and required disclosures, **when** the read-only adapter is called, **then** it returns those facts without estimating a price. **Given** missing or conflicting facts or an unavailable source, **when** called, **then** it returns no displayable notice, not a default $25 increase. |
| **2. Eligibility.** As a customer, I want a notice only when the change applies to my service. | **Given** an otherwise eligible account, **when** checked 31 days before end, 30 days before end, and on or after end, **then** the results are hidden, visible and hidden respectively. **Given** an unserved address with no qualifying service, **when** checked, **then** no notice appears. For a partially served address, only the subscribed qualifying service may appear. **Given** an add-on or overlapping discount makes the service-charge change ambiguous, **when** checked, **then** suppress the notice rather than include an unsupported amount (TS-3). |
| **3. Account access.** As a signed-in customer, I want only authorized callers to retrieve my notice. | **Given** a valid customer-scoped credential, **when** the versioned REST endpoint or typed MCP tool is called, **then** both return the same authorized facts and disclosures. **Given** an expired credential or another account’s identifier, **when** requested, **then** neither interface returns account data. Reject invalid inputs and rate-limit calls above the approved limit. |
| **4. Advance explanation.** As a customer viewing my bill, I want to see what changes and when so that I do not have to call for an explanation. | **Given** an eligible notice-group viewer, **when** the billing page loads, **then** it names the discount, states its end date, and labels the current and new monthly service charges and effective date, with disclosures. Screen readers receive the same information. **Given** a holdout viewer or a failed lookup, **when** the page loads, **then** ordinary billing content remains available without the notice. |
| **5. Measurement.** As the Care operations lead, I want comparable call rates so that I can decide whether to expand the notice. | **Given** synthetic assignments, page visits, impressions and tagged calls, **when** the pilot report runs, **then** accounts stay in one group across visits, each eligible account counts once in its group denominator, and repeat in-window calls count separately. Non-visitors remain in the primary comparison; out-of-window calls do not. |

**Standards check — design commitments; verification pending:**

| Rules | Compliance requirement or gap |
|---|---|
| AP-1–AP-5 | Publish an OpenAPI 3.1 contract and typed, plainly described MCP tool before UI integration. Use read-only adapters; keep assignment state outside the service. Emit caller, action, latency and outcome for every request. **Gap:** approved account-scoped source and authorization path not confirmed. |
| AP-6, TS-4 | No runtime LLM or generated prices; feature evals are not applicable. Intake agents use only approved gateway models. |
| CS-1–CS-4 | Typed boundaries, environment-managed secrets, single-purpose functions under about 50 lines, and docstrings for public functions and tools. |
| RV-1–RV-4 | Branch PRs only; label agent changes `agent-authored`, require human approval against acceptance tests, and record rejection reasons. |
| TS-1–TS-3, TS-5 | Run shared contract, security and accessibility checks in CI, plus the story tests above. Require ≥80% new-code line coverage and 100% for pricing and eligibility rules. |
| SD-1–SD-3 | Do not collect addresses for the notice. Use HTTPS, schema validation, data-only tool responses, authentication, account authorization, identified agent traffic and rate limits. **Gap:** confirm delegated customer authorization for MCP; an API key alone must not grant account access. |
| SD-4–SD-8 | Run dependency, secret, static and IaC scans on PRs. Use synthetic fixtures; block secrets and personal data before commit and in CI, including history scans. Return system-of-record prices, eligibility and disclosures together. Review web, API and LLM OWASP risks, including MCP access. |
| AG-4, AG-5, AG-8–AG-10; OB-1–OB-4 | Agents neither approve nor write production records. Preserve run metrics, budget stops, pause controls and request-to-PR traceability. Human approval is required at readiness, code, SIT and release gates. |

## Assumptions

- An existing authenticated billing page, read-only billing adapter and customer-scoped authorization can support one promotion without creating a new identity or billing system.
- A managed experiment facility and an approved privacy-preserving way to link Care call reasons to pilot groups are available. No personal data is needed in application logs.
- The 30-day window, 15% reduction and 95% delivery targets are proposals, not Apex baselines. A pull-based notice will not reach customers who do not visit the page.

## Open questions

- Which promotion and page should pilot first? Who owns the authoritative discount, dates, recurring-charge fields and disclosure mapping? If any field cannot be verified, exclude that case.
- Does Compliance permit a randomized holdout for this **supplemental** notice, with all required notices unchanged? Which time zone and end-date convention does billing use?
- How many eligible accounts visit the page before roll-off, what is the baseline tagged call rate, and how reliably can Care identify these calls? Use those figures to agree on sample size and observation period before launch.
- Which authenticated REST/MCP access path, rate limit, experiment facility and reporting join are approved? If unavailable, return the scope to the product owner rather than build new infrastructure within the pilot.
- Who is the named human product owner for G2? Readiness approval remains outstanding.

## Approver

Pending: human product owner
