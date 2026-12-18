# Standards review (agent)

**Recommendation:** `needs_rework` (a human makes the final call)

The package is well structured and the standards mapping is mostly sound, with prices from the system of record, no LLM in the customer path and a read-only design. It still has gaps against the Definition of Ready and the standards: three stories are sized at 3 days, TS-3 edge cases are missing on stories that touch pricing, the MCP tool has no access-control or authentication test, no approver is named, and scanning, rate-limit values and pilot size are unspecified.

| Rule | Status | Note |
| --- | --- | --- |
| DoR-1 PRD content | gap | Problem, users, metrics with numbers, scope in/out and open questions are present. However, baselines are unknown (targets are placeholders) and the pilot cohort size has no number. |
| DoR-2 Story size and form | gap | All stories use As a / I want / so that. S1, S3 and S5 are estimated at 3 days, but the Definition of Ready requires under 3 days. |
| DoR-3 Acceptance tests | pass | Every story S1 to S6 has Given/When/Then tests. |
| DoR-4 Standards check | gap | The PRD cites many rules inline but has no explicit per-rule compliance table. SD-4, SD-9, SD-10, CS-3 and the OB and AG rules are not addressed. |
| DoR-5 Named human approver | gap | The approver is 'Pending: human product owner', which is a role and not a named person. |
| AG-1 | pass | The package is a draft produced for human review. |
| AG-2 | n/a | Applies to agent behaviour during drafting, not to the spec content. |
| AG-3 | pass | R13 requires PR-based delivery. |
| AG-4 | pass | Approval is left to a human at G2 and G3, and the PRD is not marked ready. |
| AG-5 | pass | Scope out forbids any write to billing, orders or promo records. |
| AG-6 | n/a | No model is used in the service. Drafting-time model use is governed by AP-6. |
| AG-7 | pass | S4 tests that instruction-like text in a source field does not reach the MCP output. |
| AG-8 | n/a | Pipeline stop rules, not a feature requirement. |
| AG-9 | n/a | Process control, not a feature requirement. |
| AG-10 | pass | R13 requires the agent-authored label and run metrics. |
| AP-1 | pass | A versioned OpenAPI 3.1 API is built first, and the web page renders the API response. |
| AP-2 | pass | A read-only adapter is specified. The existence of the source is unconfirmed (A1, open question 2), but the design complies. |
| AP-3 | pass | S4 provides an MCP server with typed inputs. |
| AP-4 | pass | R12 requires a stateless service. There is no explicit test, but this is acceptable for a design rule. |
| AP-5 | pass | S6 emits one structured event per request with who, what, latency and outcome. |
| AP-6 | n/a | No LLM in the runtime path (R11). |
| CS-1 | pass | R9 and the story standards require typed code. |
| CS-2 | pass | R9 requires no secrets in code. |
| CS-3 | n/a | Code-level rule, checked at G3. |
| CS-4 | pass | R9 and S4 require docstrings an agent can read. |
| RV-1 | pass | R13 requires PR-based delivery. |
| RV-2 | pass | R13 requires the agent-authored label and human approval. |
| RV-3 | n/a | Applies at code review time. |
| RV-4 | n/a | Applies at code review time. |
| OB-1 | pass | R13 requires run metrics. |
| OB-2 | pass | R13 requires run metrics and outcome recording. |
| OB-3 | pass | R13 and S6 cover traceability. The request, spec and PR links are not shown in the package, but this is acceptable at draft stage. |
| OB-4 | n/a | Pipeline budget, not a feature requirement. |
| OB-5 | n/a | Reporting rule. |
| OB-6 | n/a | Cost guidance. |
| SD-1 | pass | R8, S5 and S6 require hashed keys only and test for no raw address in logs. The format of the personalised link token should be stated (see questions). |
| SD-2 | gap | Authentication and rate limiting are required and tested in S1. The rate-limit values are not specified, the authentication mechanism is unresolved (A3, open question 4), and S4 (MCP) has no authentication or rate-limit test. |
| SD-3 | pass | S4 tests that the MCP output holds only schema-defined data and rejects invalid input. |
| SD-4 | gap | No requirement or acceptance criterion says that SCA, secret scan and SAST run on every PR. Add this to R10 or the definition of done. |
| SD-5 | pass | Prices and dates come from the billing source and use fixed wording templates. Confirm that proration and the difference are read from the source and not computed (see questions). |
| SD-6 | pass | Disclosures are carried in the API, MCP and page, with a contract test. The required disclosure content is unconfirmed (open question 7). |
| SD-7 | pass | R8 plus the S5 and S6 tests cover no personal data in logs, URLs or prompts. |
| SD-8 | gap | R6 names A01/API1, but only S1 tests object-level authorization. S4 has no test that the MCP tool returns only the caller's own customer data. The package does not state that the PR will be checked against the OWASP API and LLM lists. |
| SD-9 | n/a | Pipeline control, not a feature requirement. |
| SD-10 | gap | No requirement for locked, hashed dependencies from approved registries. Add one line to R9 or R10. |
| TS-1 | gap | R10 lists the shared contract, security and accessibility checks, but only S5 carries the accessibility test. S1 and S4 do not list TS-1 or a contract and security check in their standards or tests. |
| TS-2 | pass | Every story has Given/When/Then tests. |
| TS-3 | gap | Edge cases are concentrated in S2 and S3. S1, S4 and S5 return or display pricing but have no edge-case tests (unserved or partially served address, promo end, add-on rules). S2 lacks promo end and add-on cases. Add shared parameterised edge-case tests to each pricing story, or explicitly require S4 and S5 to run the S2 and S3 fixtures. |
| TS-4 | n/a | No LLM in the customer path (R11), with a trigger condition stated. |
| TS-5 | pass | R10 sets 80% on new code and 100% on pricing and eligibility. S4 and S5 do not list TS-5 in their standards, so add it for consistency. |

## Gaps to fix
- Split or trim S1, S3 and S5 (each 3 days) so every story is estimated under 3 days, as the Definition of Ready requires. For example, split S1 into the core read API and the auth plus rate-limit hardening.
- Add TS-3 edge-case tests (unserved address, partially served address, promo end, add-on rules) to S1, S4 and S5, or explicitly bind them to the S2 and S3 fixtures. Add promo-end and add-on cases to S2 where it returns pricing outcomes.
- Add an MCP authentication and object-level authorization test to S4 (caller can only retrieve their own customer data; unauthenticated calls are rejected). Add a rate-limit check for the MCP endpoint.
- State concrete rate-limit values for SD-2 and a numeric pilot cohort size or placeholder range, and record the baselines for the call-volume and open-rate targets once known.
- Add a requirement that SCA, secret scan and SAST run on every PR (SD-4), and that dependencies are locked with hashes from approved registries (SD-10).
- Add TS-1 contract and security checks to S1 and S4, and add TS-5 to the standards lists of S4 and S5.
- Add an explicit per-rule standards compliance table to the PRD (the DoR-4 standards check), listing rules not covered such as SD-4, SD-9 and SD-10 as n/a or complying.
- Name the human approver (a person, not just a role) in the Approver section.

## Questions for the human approver
- Who is the named product owner approving this package at G2?
- Are proration, the price difference and add-on totals returned by the billing source, or computed by this service? If computed, the logic needs deterministic code, 100% coverage and tests against the source, to satisfy SD-5.
- How is the personalised link identified without putting raw identifiers in the URL (for example an opaque, expiring token), and how does it map to the authenticated customer?
- What rate limits are acceptable for the public API and MCP endpoints?
- Is the 3-day estimate on S1, S3 and S5 a firm upper bound, and are the stories to be split?
- Who approves the required disclosures and wording (Legal or Compliance), and are disclosure fields defined for this notice?
- Is the 20% call-reduction target acceptable as a placeholder until the baseline in open question 1 is known?
