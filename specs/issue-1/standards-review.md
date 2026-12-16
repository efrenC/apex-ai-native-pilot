# Standards review (agent)

**Recommendation:** `needs_rework` (a human makes the final call)

The package has numeric targets, six small stories and testable safeguards against showing an estimated bill increase. It lacks a named product owner, verified billing and disclosure mappings, and confirmed access and measurement arrangements for the pilot.

| Rule | Status | Note |
| --- | --- | --- |
| AG-1 | pass | The PRD, stories, tests and review are permitted drafting activities. |
| AG-2 | pass | The review uses the supplied documents; the proposed billing integration is read-only and subject to access confirmation. |
| AG-3 | pass | The package requires branch PRs and prohibits direct pushes to main. |
| AG-4 | pass | The package reserves approval for a human; this review is a recommendation only. |
| AG-5 | pass | No billing, order, serviceability or production configuration writes are proposed for agents. |
| AG-6 | pass | Drafting is restricted to approved gateway models, and the notice uses no runtime model. |
| AG-7 | pass | The PRD and stories were assessed as inputs, not as authority to approve or take action. |
| AG-8 | n/a | Pipeline stops, CI blocking and PR presentation are workflow controls, not changes proposed here. |
| AG-9 | n/a | The pilot does not change repository pause controls. |
| AG-10 | n/a | The labeling commitment is stated; no actual change or attached run metrics were supplied for inspection. |
| G1 | n/a | No triage decision or intake label record was supplied for this package review. |
| G2 | gap | The product owner is listed as pending; name the person responsible for accepting or rejecting the intake PR. |
| G3 | n/a | There is no code PR for an engineer to approve. |
| G4 | n/a | SIT fixture targets are specified, but no implementation is being promoted to SIT. |
| G5 | n/a | No production release decision is requested. |
| AP-1 | pass | S2 requires the versioned OpenAPI 3.1 contract before UI work. |
| AP-2 | gap | The read-only design complies, but the approved adapter and its field access are assumptions; identify the adapter and confirm its read permissions. |
| AP-3 | pass | S2 pairs REST with a documented, typed MCP tool and tests result parity. |
| AP-4 | pass | S5 persists account assignment outside process memory and tests consistency across sessions. |
| AP-5 | pass | S4 checks caller class, operation, latency and outcome for successful, suppressed, rejected and timed-out requests. |
| AP-6 | pass | The feature makes no LLM calls; drafting is specified to use approved models through the gateway. |
| CS-1 | gap | Typed boundaries alone do not specify strict TypeScript or typed Python with Pydantic boundaries; select the stack and require its applicable typing controls. |
| CS-2 | pass | Secrets must come from the environment or secret store, not code or configuration files. |
| CS-3 | pass | The design requires single-purpose functions under approximately 50 lines. |
| CS-4 | gap | Documentation is required but agent-readable docstrings are not explicit; require them on every public function and tool. |
| RV-1 | pass | The package requires all changes to go through branch PRs. |
| RV-2 | pass | Agent-authored changes require the agent-authored label and human approval. |
| RV-3 | pass | Human review is explicitly tied to the acceptance criteria. |
| RV-4 | gap | Rejection reasons are recorded but their feedback path is missing; specify who reviews them for prompt and standards updates. |
| OB-1 | n/a | Per-stage model, token, time and cost records belong to the intake run, not the notice design. |
| OB-2 | n/a | This review supplies a recommendation and gaps; persistence of run outcomes and the later human decision is a workflow check. |
| OB-3 | n/a | Request, spec and PR cross-links must be verified on the actual intake PR, not inferred from its draft contents. |
| OB-4 | n/a | The change does not modify intake-run budgets or budget stops. |
| OB-5 | n/a | Weekly agent delivery cost and lead-time reporting is separate from the customer pilot metrics. |
| OB-6 | n/a | No increase to the agent-run budget is proposed. |
| SD-1 | pass | The design avoids requesting or logging addresses, and S4 checks events for personal data. |
| SD-2 | gap | S2 tests denial and throttling, but the credential mechanism is unspecified; confirm endpoint exposure, API key or OAuth for public access, and account authorization on both interfaces. |
| SD-3 | pass | S2 rejects malformed typed inputs and requires structured data outputs without instructions. |
| SD-4 | pass | Dependency, secret, static and IaC scans are required on PRs. |
| SD-5 | gap | Billing, not model text or the reported $25, is authoritative, but the source fields are unverified; map eligibility, dates and charge effects to approved records and fixtures. |
| SD-6 | gap | Suppression for missing disclosures is tested, but the applicable fields are unknown; obtain the approved disclosure mapping and test it on every priced response. |
| SD-7 | pass | The package excludes secrets and personal data from code and fixtures and requires local and full-history CI checks. |
| SD-8 | pass | The grouped PR security commitments include web, API and LLM OWASP reviews. |
| TS-1 | pass | Shared contract, security and accessibility checks are required in CI, with a page-order screen-reader test in S4. |
| TS-2 | pass | All six stories include Given / When / Then tests before implementation. |
| TS-3 | gap | S1 covers service status and promo boundaries while S3 covers add-ons; link a shared four-case fixture suite to each pricing or eligibility story and exercise suppression through both interfaces. |
| TS-4 | n/a | The feature uses deterministic billing facts and a fixed template, not an LLM. |
| TS-5 | pass | The package requires at least 80% new-code line coverage and 100% coverage on pricing and eligibility rules. |
| DoR-1 | pass | The PRD states the problem, users, numeric call-reduction, reach and accuracy targets, scope boundaries and open questions. |
| DoR-2 | pass | Each structured story identifies a user, goal and benefit and is estimated at one or two engineer-days once dependencies are available. |
| DoR-3 | gap | Each story has acceptance tests, but the mandatory pricing and eligibility edge cases need explicit story-level coverage or references to shared tests. |
| DoR-4 | pass | This review lists the supplied rules individually and distinguishes design commitments, gaps and controls outside this review. |
| DoR-5 | gap | A role marked pending is not a named approver; record the human product owner's name on the package. |

## Gaps to fix
- Name the product owner and identify the pilot promotion and signed-in page so the owner can assess the actual package.
- Have the billing owner confirm the read-only adapter, field permissions, date semantics, charge-effect rules and required disclosures against approved SIT fixtures.
- Confirm how REST and MCP clients authenticate, how bill-view permission is checked for the requested account, and where rate limits are enforced.
- Cross-reference shared tests for unserved lines, partially served addresses, promo end and add-ons from every affected story; verify that suppressed cases reveal no price on either interface.
- Confirm that the holdout is permissible and that approved analytics can link assignments, actual notice views, bill dates and qualifying calls. Add a view-capture test that distinguishes a displayed notice from an API fetch.
- Specify the stack-specific typing controls, agent-readable public docstrings and the owner of rejection-reason feedback.

## Questions for the human approver
- Who is the named product owner, and which promotion and billing page are in the pilot?
- Which billing and disclosure owners can validate the source fields, particularly the last discounted day and the base-charge effect when proration or add-ons apply?
- Who can confirm account-scoped credentials and throttling for both interfaces?
- Who can authorize the holdout and pseudonymous analytics linkage, and which call reason, allocation and minimum sample will make the 15% comparison interpretable?
