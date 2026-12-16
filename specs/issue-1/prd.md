# PRD: Advance notice of a broadband promo ending

## Problem
The care operations lead reports a monthly spike in calls when a 12-month promotion ends and customers see a $25 bill increase. Customers need to know **when the discount ends, what charge changes, and why** before they see the higher bill. The reported $25 is not a pricing rule; the notice must use each account’s billing record.

## Target users
- Primary: authenticated broadband customers authorized to view the bill for an account in the pilot.
- Requester: the care operations lead, who needs to know whether advance notice reduces roll-off calls.

## Success metrics
- **Primary target:** 15% fewer roll-off calls per 100 eligible accounts offered the notice versus a concurrent holdout receiving the usual experience. Randomly assign accounts before the notice window; count repeat calls and include accounts that never visit the billing page. Count calls from 30 days before promo end through 30 days after the first affected bill is issued.
- **Reach:** at least 50% of accounts assigned to the notice record a notice view before the promotion ends. Report reach separately from call reduction so low traffic is distinguishable from an ineffective explanation.
- **Accuracy gate:** 100% of displayed dates, discount amounts and disclosures match approved billing fixtures in SIT; zero notices display when required data is missing or contradictory. Targets are proposed, not existing Apex baselines.

## Scope (in)
Pilot one notice on one existing signed-in billing page for one broadband promotion. Show it during the 30 calendar days before the discount ends. Include the read-only API, equivalent MCP tool, page component and pilot measurement. Target 2–4 weeks for 4–6 people to build, assuming the dependencies below exist; outcome measurement continues after release.

## Scope (out)
Email, SMS, push notifications, wireless plans, new care-agent tools, replacement offers, checkout, billing changes, and predictions of the customer’s next total bill. No LLM generates or interprets customer-facing content.

## Requirements
Each story below is sized for one engineer in under three days once dependencies are confirmed. Write the acceptance tests before implementation (TS-2).

| Story | Given / When / Then acceptance test |
|---|---|
| As a bill payer, I want advance notice specific to my promotion so that I know when my discount ends. | **Given** an approved billing fixture with 30 days remaining, **when** the eligibility check runs, **then** return the recorded end date and expiring monthly discount. At 31 days remaining or after the discount ends, return no notice. For an unserved address return none; for a partially served address use only the active, qualifying broadband line, never address-level availability (TS-3). |
| As a bill payer, I want the explanation to distinguish my discount from my whole bill so that I understand the increase. | **Given** a $25 expiring base-service discount and an unaffected add-on, **when** I view the billing page, **then** it explains that the discount ends on the recorded date and the monthly base charge increases by $25 as a result. It does not say the total bill will increase by exactly $25. Repeat with a different recorded amount. If an overlapping promotion or add-on makes the effect uncertain, or a required disclosure is absent, show no notice (SD-5, SD-6, TS-3). |
| As an authorized billing client, I want the same account-scoped result across interfaces so that customers get consistent information. | **Given** an authenticated caller with billing permission, **when** it requests the versioned REST endpoint or equivalent typed MCP tool, **then** both return the same structured facts and applicable disclosures. A caller without permission for that account receives no account facts; malformed inputs are rejected. Publish the OpenAPI 3.1 and tool contracts before UI work (AP-1, AP-3, SD-2, SD-3). |
| As a bill payer, I want my billing page to work even if the notice is unavailable. | **Given** a timeout or incomplete billing record, **when** I open the page, **then** normal billing content remains available, no estimate appears, and the request outcome is logged without personal data. With a valid record, the notice is readable by a screen reader in page order (AP-5, TS-1). |
| As the care operations lead, I want to compare calls across pilot groups so that I can decide whether to expand the notice. | **Given** synthetic accounts assigned to notice and holdout, **when** visits, repeat calls and a non-visitor are included in a test report, **then** only the notice group can see the notice, reach counts distinct viewers once, and call rates use all assigned accounts as denominators. |

Standards check (design commitments, not implementation sign-off):

| Rules | Compliance or gap |
|---|---|
| AP-1–AP-6 | Versioned REST and MCP; read-only billing adapter; stateless service with pilot assignment outside process memory. Log caller class, operation, latency and outcome on every request. No runtime model; drafting uses approved models through the gateway. Billing fields and adapter access are unconfirmed. |
| CS-1–CS-4 | Require typed boundaries, secrets from the environment or secret store, single-purpose functions under approximately 50 lines, and documented public functions and tools. |
| RV-1–RV-4 | Branch PRs only; label agent-authored changes, require human approval against acceptance criteria, and record rejection reasons. |
| TS-1–TS-5 | Run shared contract, security and accessibility checks in CI. Test promo-end boundaries including the final active day, unserved/partially served addresses and add-on cases. Require ≥80% line coverage on new code and 100% on pricing and eligibility rules. TS-4 is not applicable to the non-LLM feature. |
| SD-1–SD-3 | Do not request or log addresses. Require authenticated, account-authorized, rate-limited access; identify agent clients. Validate typed inputs and return data, not instructions. Authentication integration remains to be verified. |
| SD-4–SD-8 | Billing is authoritative; attach required disclosures to every returned price. Keep personal data and secrets out of code, logs and fixtures. Require pre-commit and full-history CI checks, PR dependency, secret, static and IaC scans, and web, API and LLM OWASP reviews. Disclosure mapping needs confirmation. |

## Assumptions
- A signed-in billing page and an approved read-only source exist that can identify the promotion, its last discounted day, the amount lost and applicable disclosures without estimating a future bill.
- A concurrent account-level holdout is permissible and will not withhold any required communication. An approved analytics environment can link pseudonymous account assignments, notice views, affected bill dates and care call reasons.
- The reported broadband use case is suitable for one pilot cohort. No delivery deadline was provided.

## Open questions
- Which promotion, billing page and human product owner will sponsor the pilot? Who confirms that a holdout is allowed?
- Which source fields distinguish the last discounted day from the first higher-priced service day, including proration and add-on interactions? Which disclosures must accompany them? If these cannot be verified, exclude the affected accounts.
- Can the existing billing authorization, rate limits and read-only adapter support both interfaces within the build window?
- Which call reason reliably identifies a roll-off question? What are baseline call volume, billing-page reach and eligible cohort size? Before launch, agree on the allocation, sample size and observation period needed to assess the 15% target; report an inconclusive result if volume is insufficient.

## Approver
Pending: human product owner
