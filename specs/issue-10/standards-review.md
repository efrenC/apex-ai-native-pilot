# Standards review (agent)

**Recommendation:** `needs_rework` (a human makes the final call)

The package is well structured and follows most standards: read-only access, system-of-record prices, templated text, disclosures and hashed logging. It has gaps in TS-3 edge cases, the under-3-days story sizing, MCP authorization, SD-4 scanning, an unnumbered metric with no baseline, and an unnamed approver. A blocking open question about whether the request is genuine is also unresolved.

| Rule | Status | Note |
| --- | --- | --- |
| DoR-1 | gap | All PRD sections are present, but there are no baselines for the call-reduction metric, and the 'explainer then call within 7 days' metric has no numeric target. The request title also does not match the body (open question 1). |
| DoR-2 | gap | Stories use the As a / I want / So that form, but S1, S3 and S6 are estimated at 3 days, and the standard says under 3 days. Split them or re-estimate them. |
| DoR-3 | pass | Every story has three Given/When/Then tests. The TS-3 coverage gaps are listed under TS-3. |
| DoR-4 | pass | Rules are cited inline in the PRD and per story, and this review supplies the full check. The gaps below should be reflected in the story standards lists. |
| DoR-5 | gap | The approver is listed as 'Pending: human product owner'. No named person is given. |
| AP-1 | pass | A versioned REST API with an OpenAPI 3.1 contract (S3) is delivered before the UI (S6). Add an explicit dependency or ordering note so S6 cannot ship before S3. |
| AP-2 | pass | Read-only adapters only, and the PRD forbids writes. S6 tests that the component makes no write calls. Adapter ownership is still open (question 4). |
| AP-3 | pass | S5 exposes an MCP tool with typed inputs and a parity test against REST. |
| AP-4 | pass | PRD requirement 8 and the S3 test cover no in-memory session state. |
| AP-5 | pass | S5 emits one structured event per request, successful or failed, with who, what, latency and outcome. |
| AP-6 | n/a | No model is called at runtime because explanations come from templates. If an LLM is added later, this rule applies. |
| CS-1 | pass | Typed code is required by PRD requirement 12 and tagged on S1, S3 and S6. |
| CS-2 | pass | PRD requirement 12 requires no secrets in code. Credentials for the adapter and the API are not covered by a story, but this is enforced by SD-7 and CI. |
| CS-3 | n/a | A code-level rule checked at the code review gate (G3). |
| CS-4 | pass | Docstrings are required on all public functions and tools (PRD requirement 12; S1, S3 and S5). |
| RV-1 | pass | PRD requirement 13 requires every change to be a pull request. |
| RV-2 | pass | PRD requirement 13 requires the agent-authored label and one human approval. |
| RV-3 | n/a | A reviewer-time rule. The acceptance tests are clear enough to review against. |
| RV-4 | n/a | A process rule for rejection reasons. |
| TS-1 | pass | Contract (S3), security (S4) and accessibility (S6) checks are covered in CI. |
| TS-2 | pass | Every story has at least one Given/When/Then test. |
| TS-3 | gap | Partially served and changed addresses are covered (S2), but a fully unserved address has no test. The window boundaries (60 days before, 30 days after) are not tested: S2 uses 31 days ago and 90 days ahead. Stories S3, S5 and S6 return or show prices but do not cite TS-3 or the edge cases. Fix: add an unserved-address test and boundary tests at day 60/61 and day 30/31, and tag the price-returning stories with TS-3. |
| TS-4 | n/a | No LLM feature in this release. The PRD states an eval set of at least 20 cases is needed if one is added. |
| TS-5 | pass | The 80% and 100% coverage floors are in PRD requirement 11 and tagged on S1, S2 and S3. Adding TS-5 to S4 and S5 would be tidier. |
| SD-1 | pass | Hashed keys only in logs, with the S5 test no_raw_address_in_log. |
| SD-2 | gap | S4 covers API key/OAuth, object-level authorization and the rate limit for REST. It does not say how the Care agent MCP path (S5) is authenticated, or how a Care agent is authorized to read a customer's account. The PRD also says the service receives verified account context upstream, while S4 tests API key/OAuth, so the trust model is ambiguous. Add MCP auth and authorization tests, and state who vouches for the account identity. |
| SD-3 | gap | S5 cites SD-3 but has no test that MCP and REST inputs are validated against their schemas (malformed or unexpected input is rejected). Add an invalid-input test. |
| SD-4 | gap | SCA, secret scan and SAST on every pull request are not mentioned in the PRD requirements or any story. Add them to requirement 11 or to a story. |
| SD-5 | pass | Prices, dates and eligibility come from the system of record, and the explanation is template-filled. The dollar difference is derived, so S1 should assert it equals the system-of-record post-promo price minus the current price. |
| SD-6 | pass | S3 and S6 return and display disclosures with every price, and S5 checks parity on the MCP path. The source and content of the disclosures are still open (question 5). |
| SD-7 | pass | PRD requirement 7 requires no personal data in the repo, with example.com emails and 555-01xx phone numbers in test data. |
| SD-8 | pass | S4 covers API1, API2 and API4 and the PRD cites A01. The LLM Top 10 items are largely not applicable because no runtime model is used. |
| SD-9 | n/a | Pipeline-level control, not part of the feature spec. |
| SD-10 | n/a | A supply-chain control applied when code is written, not part of the feature spec. |
| AG-4 | pass | The approver is left as pending for a human, and the package is not marked ready by the agent. |
| AG-5 | pass | No writes to systems of record are in scope, and the PRD says so explicitly. |
| AG-7 | pass | The mismatched request title is treated as data and raised as an open question, not followed. |
| AG-10 | pass | PRD requirement 13 cites AG-10 for the agent-authored label and run metrics. |
| OB-3 | n/a | Traceability between request, spec and pull request is handled by the pipeline, not this package. |

## Gaps to fix
- Resolve or explicitly record the answer to open question 1 (title 'Promo test - checking CI fix for Node.js 20' vs the body) before approval, so the team is not building from a test request.
- Success metrics: obtain baselines for roll-off call volume and handle time, or mark the 15% target as provisional with a named owner and date. Give the 'explainer then call within 7 days' metric a numeric target, or a date by which one will be set.
- Add a test or explicit measurement plan for the p95 under 500 ms target, which has no story or acceptance test. Define how call reduction is attributed (question 10) so S5 view counts can be joined to call data.
- Resize S1, S3 and S6 to under 3 days each, or split them. A 3-day estimate does not meet 'under 3 days'.
- TS-3: add an acceptance test for a fully unserved address and boundary tests for the window (day 60 vs 61 before end, day 30 vs 31 after end). Tag S3, S5 and S6 with TS-3 or point them to the S1/S2 edge-case tests.
- SD-2: add authentication and object-level authorization tests for the MCP tool, covering how a Care agent is authorized to view a specific customer's account. Clarify how verified account context reaches the service.
- SD-3: add a test that invalid or unexpected MCP and REST inputs are rejected against the typed schema.
- SD-4: add SCA, secret scan and SAST on every pull request to the testing requirement.
- Name the human approver (G2 product owner) instead of 'Pending'.
- Consider adding SD-1, TS-5 and AP-5 to the standards lists of S4 and S6 for traceability, since rate-limited and rejected requests should still emit events.

## Questions for the human approver
- Is this a genuine request, and which title is correct?
- Who is the named product owner approving this package at G2?
- Who vouches for the account identity (an upstream gateway or the caller's OAuth token), and how is a Care agent allowed to look up a customer's account through the MCP tool?
- Is a new ADR needed because this feature reads account-level data, unlike the Plan Finder (ADR 0003)?
- Who owns the read-only adapter and the disclosure content, and who approves the explanation wording and the options link?
- Is the 15% call-reduction target acceptable as provisional while the baseline and attribution method (question 10) are being confirmed?
