# Standards review (agent)

**Recommendation:** `needs_rework` (a human makes the final call)

The package is strong: it covers the architecture, privacy and edge-case rules, and every story is 1-2 days with Given/When/Then tests. It still has gaps: the in-scope notice copy has no story or tests, authentication of the public endpoint and MCP tool is untested and undefined for Care agents, and the approver is not named.

| Rule | Status | Note |
| --- | --- | --- |
| DoR-1 PRD content | pass | Problem, users, numeric success metrics, scope in/out and open questions are present. Baselines are unknown, but the targets are numeric and a week-1 baseline measurement is stated. |
| DoR-2 Story size | pass | All six stories are estimated at 1-2 days, under the 3-day limit. |
| DoR-3 Acceptance tests | pass | S1-S6 each have three Given/When/Then tests. The notice-copy scope item has no story, so no tests (see gaps). |
| DoR-5 Named approver | gap | The approver is listed as 'Pending: human product owner' with no name. The Definition of Ready requires a named human approver. |
| AP-1 | pass | Requirement 2 publishes the OpenAPI 3.1 contract before the UI. S1 is the API and S5 is the page built on it. |
| AP-2 | pass | Read-only adapters are required. Writes, credits and plan changes are out of scope, and S5 tests that the page has no order actions. |
| AP-3 | pass | S4 exposes an MCP tool with typed input, schema rejection and a parity test against REST. |
| AP-4 | pass | Requirement 7 and S1 cite statelessness. There is no dedicated test, but none is mandated. |
| AP-5 | pass | S6 event_emitted_per_request covers success and failure. The p95 latency metric is measured from the event log. |
| AP-6 | n/a | No LLM at runtime. Explanations come from approved templates. |
| CS-1 | pass | Requirement 12 and S1/S5 cite typed code. pydantic or TypeScript strict is committed. |
| CS-2 | pass | Requirement 12 covers no secrets in code. SD-7 and the secret scan back it up. |
| CS-3 | n/a | Implementation-level rule, not checkable at spec level. |
| CS-4 | pass | Requirement 12 and S1/S4 require docstrings on public functions and tools. |
| RV-1 | pass | Requirement 13 makes every change a pull request. |
| RV-2 | pass | Requirement 13 covers the agent-authored label and one human approval. |
| RV-3 | n/a | Applies at code review time. |
| RV-4 | n/a | Applies at code review time. |
| TS-1 | pass | Requirement 10 and S5 run the shared contract, security and accessibility checks in CI. |
| TS-2 | pass | Every story has at least one Given/When/Then test. The notice-copy scope item is the exception (see gaps). |
| TS-3 | pass | Promo end is covered by S1 promo_already_ended and S2 promo_ends_mid_cycle. Add-on rules are covered by S2, and unserved and partially served addresses by S3. |
| TS-4 | n/a | No LLM feature. Requirement 3 correctly requires 20+ evals if one is added later. |
| TS-5 | pass | Requirement 10 states 80% line coverage and 100% on pricing and eligibility rules. S2 and S3 cite TS-5. The accuracy metric cites TS-5 where it means correctness tests, which is a minor mislabel. |
| SD-1 | pass | S6 no_raw_address_in_log checks the address and the account number. S3 logs a hashed address key. |
| SD-2 | gap | S6 tests the rate limit and client identification, but no test shows an unauthenticated request is rejected (401). The auth mechanism for the MCP tool and for agent or Care callers is not defined. |
| SD-3 | pass | S4 tests schema rejection of malformed or extra arguments and that output contains no instructions. |
| SD-4 | pass | Requirement 11 runs SCA, secret scan and SAST on each PR. |
| SD-5 | pass | Requirement 3 sources all prices and dates from the system of record. Template text is selected, not generated. S1 and S2 tests compare against the system of record. |
| SD-6 | pass | Disclosures are returned by the API in S1, by the MCP tool in S4 and shown on the page in S5. Which disclosures apply is an open question. |
| SD-7 | pass | Requirement 6 and S6 cover no secrets or personal data. The repo hooks enforce it. |
| SD-8 | pass | Requirement 11 applies OWASP checks, and S1 returns_only_own_account covers API1. The MCP caller gap is flagged under SD-2. |
| SD-9 | n/a | Pipeline rule, not a feature requirement. |
| SD-10 | pass | Requirement 11 locks dependencies with hashes. |
| AG-4/AG-5/AG-10 | pass | Approval is left to a human, writes to systems of record are out of scope, and the agent-authored label is required. |
| AG-1/2/3/6/7/8/9 | n/a | Pipeline and agent-behavior rules, not applicable to the content of the spec. |
| OB-1 to OB-6 | n/a | Run metrics and budgets belong to the pipeline, not the spec. |

## Gaps to fix
- Notice copy and outbound link are in scope, but no story or Given/When/Then tests cover them. The primary metric depends on customers receiving the link. Add a story (for example S7: notice copy selected from approved templates, with the link and timing offset passed to the existing channel, plus a test for no raw account or address in the link), or move it out of scope if no channel exists.
- SD-2 and OWASP API2: add acceptance tests for an unauthenticated request, which should be rejected with 401 and logged with no data returned. Also add a test for an expired or invalid token.
- Define how the MCP tool authenticates and which account it may read. S4 says 'same authenticated account', but the primary callers are Care agents and AI agents, not the customer. Add an access-control test showing a caller can only read accounts it is authorized for (OWASP API1) and that agent traffic is identified in the event log.
- The secondary user (Care agent) has no story. Either add one covering how a Care agent opens the explanation for a customer on a call, with its authorization rules, or remove Care agents from the target users.
- Name the human approver in the PRD, for example a named product owner, instead of 'Pending: human product owner'.
- Success metric 1 depends on a hold-out group and a week-1 baseline that are not yet owned or confirmed (open questions 1 and 7). Give the metric an owner and a decision point, or state the fallback if the hold-out is refused.
- S1 and S4 return prices but do not cite TS-3 or TS-5. Add them for traceability, and add a test for a billing or catalog read failure so the response never shows a price that did not come from the system of record.

## Questions for the human approver
- Who is the named product owner approving this package?
- Can Care agents and AI agents call the API or MCP tool for a customer's account, and under what identity and authorization?
- Is the notice delivery in or out of the first release, given that the hold-out metric requires customers to receive the link?
- Are Care and Legal willing to accept a hold-out group so the 20% reduction can be measured?
- Who owns the approved template wording and the regulatory disclosure text?
