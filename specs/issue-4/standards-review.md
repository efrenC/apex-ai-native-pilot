# Standards review (agent)

**Recommendation:** `needs_rework` (a human makes the final call)

The package is thorough and covers most standards, including the mandatory TS-3 edge cases. It has gaps that need fixing before approval: S6 is over the size limit, the Care agent access model contradicts the own-account-only rule, and several success metrics cannot be measured or tested as written.

| Rule | Status | Note |
| --- | --- | --- |
| AP-1 | pass | R1 and S1 put a versioned OpenAPI 3.1 API ahead of the page in S6. |
| AP-2 | pass | R3 and the S1 test adapter_makes_no_writes enforce read-only access; the order API is explicitly out of scope. |
| AP-3 | pass | S5 delivers an MCP tool with typed schema tests and a parity test against the REST API. |
| AP-4 | gap | R11 and S4 cite stateless services, but no acceptance test checks it. Add a test that two requests handled by different instances, or after a restart, give identical results. |
| AP-5 | pass | S4 and S6 check event fields (hashed key, latency, outcome, source). Consider also asserting the 'what' field, meaning the operation or tool name. |
| AP-6 | n/a | No LLM in the design (R18). |
| CS-1 | pass | R16 requires typed code; S1 cites it. |
| CS-2 | pass | R16 forbids secrets in code, and SD-4 scanning enforces it in CI. |
| CS-3 | pass | Covered by R16 and checked at code review. |
| CS-4 | pass | Docstrings are required by R16 and cited in S1 and S5. |
| RV-1 | pass | R16 requires every change to go through a pull request. |
| RV-2 | pass | R16 requires the agent-authored label and one human approval. |
| RV-3 | n/a | Applies at code review. The acceptance tests give reviewers something to check against. |
| RV-4 | n/a | Applies to the review process, not to this spec. |
| SD-1 | gap | S4 checks the event log and application logs only. R9 also bans personal data in URLs, but the account identifier design (path, query or header) is unspecified and untested. Specify it and add a test that no account number appears in URLs or access logs. |
| SD-2 | gap | Authentication is still open (Open question 5). S4 only tests own-account access, which conflicts with Care agents calling the MCP tool for customers they serve. Define the authorization model for agent callers and add a test for it. |
| SD-3 | pass | S5 tests schema validation, rejection of instruction-like input, and data-only output. |
| SD-4 | pass | R17 requires SCA, secret scan and SAST on every pull request. This is a CI control, so no story test is needed. |
| SD-5 | pass | R4 requires templated text, and tests in S1, S2, S3 and S6 check values against the system of record. S3 correctly refuses to assume a $25 difference. |
| SD-6 | pass | S1, S5 and S6 check disclosures. Which disclosures apply is still open (Open question 6). |
| SD-7 | pass | R9 plus the pre-commit and CI controls cover it. Keep test fixtures on example.com emails and 555-01xx numbers. |
| SD-8 | pass | R17 and S4 cover OWASP API1, API2 and API4 (object-level authorization, authentication, rate limits). Resolve the agent authorization point under SD-2. |
| TS-1 | pass | R14 and R15 require the shared checks in CI; S6 tests accessibility. Consider also citing TS-1 in S1 for the contract check. |
| TS-2 | pass | Every story has three Given/When/Then tests. |
| TS-3 | pass | Promo end (S2), add-ons and bundles (S3), unserved and partially served addresses (S3) are all covered. Boundary tests at exactly 30 days ahead and 60 days back would strengthen S2. |
| TS-4 | n/a | No LLM feature, and R18 requires an eval set of at least 20 cases if one is added later. |
| TS-5 | pass | R14 sets 80% on new code and 100% on pricing and eligibility; S2 and S3 cite it. |
| AG-1 to AG-10 | n/a | These govern the agent pipeline, not the product spec. The PRD proposes no agent write access, and the approver is left pending for a human (AG-4). |
| OB-1 to OB-6 | n/a | These govern agent run metrics and budgets. OB-3 traceability is cited in S4 but belongs to the pull request, not the service. |
| DoR-1 PRD content | gap | The PRD has the required sections, but some metrics cannot be measured or tested as written. View rate depends on the deferred notification link. 100% match 'on the test set' has no defined size. The p95 under 500 ms target has no test. Handle-time and call-reduction targets are relative to unknown baselines. |
| DoR-2 Story size | gap | S6 is estimated at 3 days, but Definition of Ready requires under 3 days. Split it, for example into the page with the explanation and the states for no roll-off or failure, plus accessibility and view logging. |
| DoR-3 Acceptance tests | pass | All six stories have Given/When/Then tests. |
| DoR-4 Standards check | pass | This review provides the check. |
| DoR-5 Named approver | gap | The approver is listed as 'Pending: human product owner' with no named person. |

## Gaps to fix
- Split or re-scope S6 so its estimate is under 3 days.
- Define how Care agents using the MCP tool are authorized to read the accounts of customers they serve. S4 currently permits only the caller's own account. Add an acceptance test for the agent role and for denial outside it.
- Decide the authentication mechanism (API key or OAuth) for the API and the MCP tool, closing Open question 5 or recording it as an explicit decision (SD-2).
- Add an AP-4 statelessness test, for example identical results across instances or after a restart.
- Add a latency acceptance test for the p95 under 500 ms target, or move it to a non-functional test plan.
- Make the success metrics measurable. Add a story for the measurement plan and control group, or defer the view-rate and call-reduction metrics together with the notification link. State the test set size for the 100% match metric.
- Reconcile the PRD (notification link in scope, item 4) with the epic (link deferred). Add a story for the link, or move it to Scope (out) with a follow-up.
- Specify how the account identifier is passed and add a test that it never appears in URLs or access logs (SD-1, R9).
- Name the human product owner as approver.

## Questions for the human approver
- Who is the named product owner approving this package?
- Should Care agents be able to look up any customer's account through the MCP tool, and under what authorization?
- Should the proactive notification link stay in this scope, or be a follow-up story once a channel and consent are confirmed?
- Are the 20% call reduction, 35% view rate and 1-minute handle-time targets acceptable as working assumptions, given that no baselines exist yet?
- Can a hold-out control group be agreed up front so the call reduction can be measured fairly?
