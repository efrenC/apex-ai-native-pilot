# Standards review (agent)

**Recommendation:** `needs_rework` (a human makes the final call)

The pilot has numeric targets, six stories estimated at one or two days each, and tests that reject unverified prices. Build readiness is blocked by an unnamed G2 approver, unconfirmed billing and authorization paths, unresolved experiment dependencies, and incomplete story-level edge-case coverage.

| Rule | Status | Note |
| --- | --- | --- |
| AG-1 | pass | The package drafts requirements, stories and tests without implementing or releasing the feature. |
| AG-2 | gap | Read-only access is specified, but the approved sources for billing facts and the Care reporting join are not identified; obtain owner confirmation for both. |
| AG-3 | pass | The package requires branch PRs and prohibits direct changes to main. |
| AG-4 | pass | The package leaves readiness approval to a human and grants agents no approval or merge authority. |
| AG-5 | pass | Billing access is read-only, and neither production configuration changes by agents nor writes to billing or orders are proposed. |
| AG-6 | pass | Intake uses approved gateway models, and the feature sends no customer billing facts to a runtime model. |
| AG-7 | n/a | The feature introduces no agent that reads documents or billing facts as commands. |
| AG-8 | n/a | Pipeline stops, rework display and CI regression blocking are existing workflow controls, not changes requested by this pilot. |
| AG-9 | pass | The package preserves the existing human pause controls for agent runs. |
| AG-10 | pass | The package requires agent-authored labeling and preservation of run metrics; attachment is verified on the actual PR. |
| G1 | n/a | The intake label is a triage workflow artifact, not supplied for this package review. |
| G2 | gap | The approver is listed as pending; name the accountable product owner and route the revised intake PR to that person. |
| G3 | n/a | Engineer approval is reserved for the subsequent code PR. |
| G4 | n/a | QA approval requires SIT results; the PRD specifies accuracy gates rather than claiming they have passed. |
| G5 | n/a | The release owner makes the production decision after implementation and SIT. |
| AP-1 | pass | S3 requires a versioned OpenAPI 3.1 contract before billing-page integration. |
| AP-2 | gap | The adapter design is read-only, but its approved account-scoped source is an assumption; confirm the adapter, owner and field mapping before relying on S1's estimate. |
| AP-3 | pass | S3 pairs REST with a typed, plainly described MCP tool and tests response parity. |
| AP-4 | pass | S4 stores assignment outside the service and tests consistent lookup across instances. |
| AP-5 | pass | S3 requires caller, action, latency and outcome for every request, including throttled calls, without personal data. |
| AP-6 | pass | The package specifies approved gateway models for intake and no model calls in the billing feature. |
| CS-1 | gap | Typed boundaries are required, but the implementation profile is unspecified; identify the existing stack and require Python type hints with Pydantic boundaries or strict TypeScript as applicable. |
| CS-2 | pass | Secrets are environment-managed rather than embedded in code or configuration. |
| CS-3 | pass | The design commitments require single-purpose functions under about 50 lines. |
| CS-4 | pass | The package requires docstrings for public functions and tools. |
| RV-1 | pass | All proposed changes use branch PRs. |
| RV-2 | pass | Agent-authored PRs require the origin label and human approval. |
| RV-3 | pass | Review is explicitly against the story acceptance tests, not just the diff. |
| RV-4 | gap | Rejection reasons are recorded, but their feedback path is unspecified; link the existing process that uses them to revise prompts and standards. |
| OB-1 | n/a | Per-stage model, token, time and cost records belong to the intake run; no run-metrics artifact was supplied for audit. |
| OB-2 | n/a | Persisting the output, review findings and eventual human decision is a run-level workflow responsibility. |
| OB-3 | gap | Traceability is promised but no request, spec and PR cross-links are supplied; add reciprocal links to the intake package. |
| OB-4 | pass | The package preserves the existing intake budget stop and requests no budget exception. |
| OB-5 | n/a | Weekly cost and lead-time reporting concerns pilot delivery operations, not the customer call-rate report in S6. |
| OB-6 | n/a | No increase to the agent-run budget is requested. |
| TS-1 | pass | The PRD requires shared contract, security and accessibility checks in CI. |
| TS-2 | pass | All six stories have Given/When/Then tests, and the PRD requires them before implementation. |
| TS-3 | gap | S2 covers all four mandatory cases, but S1 and S5 cite TS-3 without testing their own outcomes for those cases; reuse the S2 fixtures to assert adapter facts or suppression and the resulting page content. |
| TS-4 | n/a | The notice feature uses no LLM, so it does not require a feature behavior eval set. |
| TS-5 | pass | The PRD requires at least 80% line coverage on new code and 100% on pricing and eligibility rules. |
| SD-1 | pass | The notice does not collect addresses and request events exclude personal data. |
| SD-2 | gap | S3 tests denial and throttling, but the account-delegated REST/MCP credential path and numeric rate limit are undecided; approve the credential scope, limit, interval and enforcement key. |
| SD-3 | pass | S3 tests malformed-input rejection and requires schema-validated inputs and data-only outputs. |
| SD-4 | pass | The package mandates dependency, secret, static and IaC scans on PRs. |
| SD-5 | gap | S1 correctly forbids estimated prices, but the pilot offer and authoritative charge and eligibility fields remain unverified; obtain the source owner's mapping and approved fixtures. |
| SD-6 | gap | Both interfaces must return disclosures with prices, but the required disclosure set is unknown; have Compliance validate the offer-specific mapping and test suppression when a disclosure is missing. |
| SD-7 | pass | Synthetic fixtures, pre-commit and CI blocking, and history scans are explicit commitments. |
| SD-8 | pass | The package calls for web, API and LLM OWASP review, including account access through MCP. |
| DoR-1 | pass | The PRD identifies the problem, users, scope and open questions, with targets of 15%, 95%, 100% fixture accuracy and zero cross-account disclosures. |
| DoR-2 | pass | All six structured stories identify a user, goal and benefit and estimate less than three engineer-days, conditional on the stated integrations existing. |
| DoR-3 | gap | Every story has acceptance tests, but pricing-edge assertions are incomplete outside S2; add the TS-3 cases at the affected story boundaries. |
| DoR-4 | gap | The PRD groups requirements without distinguishing several unresolved rules from compliant designs; attach this per-rule review and carry its unresolved gaps into the intake PR. |
| DoR-5 | gap | A role placeholder is not a named human approver; identify the G2 product owner. |

## Gaps to fix
- Name the G2 owner, select the promotion and billing page, and cross-link the request, revised spec and intake PR.
- Obtain Billing and Compliance sign-off on the read-only account-scoped adapter, source fields, disclosures, fixture set, time zone and end-date convention.
- Approve the customer-delegated access path for REST and MCP and set a testable per-client limit and interval; preserve denial for an API key alone.
- Reuse fixtures for unserved, partially served, promo-end and add-on cases across the affected stories, asserting what the adapter returns and what the customer sees. Include missing-disclosure suppression.
- Confirm holdout permission, the managed assignment facility and the privacy-preserving Care join. Distinguish pre-window enrollment eligibility in S4 from in-window display eligibility in S2.
- Use baseline calls, tagging reliability and expected cohort size to set a usable evidence threshold for S6; specify that zero holdout calls yield no relative-reduction claim.
- Document the applicable typing profile, link the rejection-feedback process, and attach the per-rule findings to the PR.

## Questions for the human approver
- Who owns the G2 decision, and which promotion and billing page are in the pilot?
- Who can certify the billing facts, disclosure set and calendar semantics, and which approved adapter exposes them for one authorized account?
- Which delegated credential and rate policy are approved for REST and MCP?
- Does Compliance allow withholding only this supplemental notice, and which facility can assign accounts before their display window opens?
- Who owns the approved Care join, and what baseline, tagging quality and sample size will make the 15% comparison interpretable?
