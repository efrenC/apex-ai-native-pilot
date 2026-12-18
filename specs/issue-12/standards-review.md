# Standards review (agent)

**Recommendation:** `needs_rework` (a human makes the final call)

The PRD is strong on scope, edge-case tests and system-of-record discipline, but the package has gaps against the Definition of Ready and a few standards. Three stories are sized at 3 days, two scope items and several metrics and requirements have no story or test, AP-5 logging is only tested on the page, and SD-3 and SD-8 are not covered by tests or requirements.

| Rule | Status | Note |
| --- | --- | --- |
| DoR | gap | PRD sections are present, but S2, S5 and S6 are 3 days, not 'under 3 days'. Scope items 5 (dashboard query) and 6 (draft notice wording) have no story. Call-based baselines are unknown by design, though S1 addresses this. |
| AG-1 | n/a | Agent permission rule; applies to the pipeline, not the spec. |
| AG-2 | n/a | Agent permission rule; applies to the pipeline, not the spec. |
| AG-3 | n/a | Agent permission rule; applies to the pipeline, not the spec. |
| AG-4 | pass | Approver is listed as 'Pending: human product owner'; the package is not marked ready. |
| AG-5 | pass | Writes to billing, serviceability and orders are explicitly out of scope; R3 states there is no write path. |
| AG-6 | pass | No LLM in v1; the page uses fixed template text. |
| AG-7 | n/a | No agent reads untrusted data in this spec. |
| AG-8 | n/a | Pipeline stop rules, not a spec concern. |
| AG-9 | n/a | Pipeline control, not a spec concern. |
| AG-10 | n/a | Applied at pull request time; R12 already requires the agent-authored label. |
| AP-1 | pass | R1 and S2 require a versioned OpenAPI 3.1 contract before the UI. Consider adding a contract-validation test. |
| AP-2 | pass | R3 and S2 require a read-only adapter and S2 tests that values come from it; writes are out of scope. |
| AP-3 | pass | R2 and S5 cover an MCP tool with typed inputs and plain-language description, and test parity with REST. |
| AP-4 | pass | R8 requires no in-process session state, and S2 and S6 list AP-4. No explicit test, which is acceptable for a design constraint. |
| AP-5 | gap | AP-5 requires an event for every request, but only S6 tests logging, and only for page views. S2 (REST) and S5 (MCP) do not list AP-5 and have no event test. Add AP-5 and a logging acceptance test to S2 and S5. The dashboard query and the 'later called Care' join (R9) also have no story. |
| AP-6 | n/a | No LLM calls in v1. The assumptions section notes the gateway requirement if one is added later. |
| CS-1 | pass | R12 requires typed code with pydantic at boundaries; S2, S5 and S6 list CS-1. |
| CS-2 | pass | Covered by R12 (CS-1 to CS-4) and R7. Secret scanning is in R13. |
| CS-3 | pass | Covered by R12. |
| CS-4 | pass | R12 requires docstrings on tools, and S2 and S5 list CS-4. |
| RV-1 | pass | R12 requires delivery by pull request. |
| RV-2 | pass | R12 requires the agent-authored label and one human approval. |
| RV-3 | n/a | Review-time practice; acceptance criteria exist to review against. |
| RV-4 | n/a | Review-time practice. |
| TS-1 | pass | R11 requires contract, security and accessibility checks in CI; S5 and S6 list TS-1 and S6 tests accessibility. |
| TS-2 | pass | Every story has Given/When/Then acceptance tests. R14 (reading level) and the p95 target have no test; see gaps. |
| TS-3 | pass | Unserved and partially served addresses (S3), promo end today, past and future (S2), add-on credit ending (S3), and no promo, extended and no-change cases (S4) are all covered. |
| TS-4 | n/a | No LLM feature in v1; the PRD records that an eval set of 20+ cases is needed if one is added. |
| TS-5 | pass | R11 sets 80% overall and 100% on pricing and eligibility; the pricing stories (S2 to S4) and S6 list TS-5. |
| SD-1 | pass | R7 requires a hashed account key in logs; S1 tests no personal data and S6 tests no_raw_address_in_log. |
| SD-2 | pass | R6 and S5 test missing credentials and rate limiting. S2, the REST story, does not list SD-2, so confirm the REST endpoint is covered by the same tests. |
| SD-3 | gap | S5 lists SD-3 but has no test that tool inputs are validated against the schema (malformed or oversized input rejected) or that tool output carries no instructions. Add an acceptance test. |
| SD-4 | pass | R13 requires SCA, secret scan and SAST on every PR. |
| SD-5 | pass | R4 and the S2, S3 and S4 tests require prices, dates and eligibility from the system of record; the page uses fixed template wording. |
| SD-6 | pass | R5 requires disclosures with every price; S2 and S4 test them. Wording ownership is an open question. |
| SD-7 | pass | R7 and R13 cover this; S1 and S6 test it. |
| SD-8 | gap | The PRD cites A01/API1 only. It does not require every PR to be checked against the OWASP Top 10, API Security Top 10 and LLM Top 10. Add SD-8 to R13, and S5 should state which OWASP checks apply. |
| SD-9 | pass | R13 covers least privilege in pipelines. |
| SD-10 | pass | R13 requires locked dependencies from approved registries. |
| OB-1 | n/a | Per-run agent metrics belong to the pipeline, not this feature spec. |
| OB-2 | n/a | Pipeline run outcome recording. |
| OB-3 | n/a | Traceability is created when the pull request is opened. |
| OB-4 | n/a | Pipeline token budget. |
| OB-5 | n/a | Weekly pilot reporting, not a feature requirement. |
| OB-6 | n/a | Cost levers guidance. |

## Gaps to fix
- Definition of Ready: S2, S5 and S6 are each 3 days, but the standard says under 3 days. Split them, for example S2 into contract plus endpoint, S5 into MCP tool and access control, and S6 into page and logging.
- Scope item 6 (draft proactive notice wording) and scope item 5 (dashboard query for views and outcomes) have no story or acceptance test. Add stories, or move them to out of scope or a follow-up.
- AP-5: add an acceptance test to S2 and S5 that each REST and MCP request emits an event with who, what, latency and outcome. Add a story or test for the 'customer later called Care' join (R9), or say it is deferred.
- SD-3: add an S5 acceptance test that malformed or out-of-schema tool inputs are rejected and that tool output contains only data.
- SD-8: add SD-8 to R13 so every PR is checked against the OWASP Top 10, API Security Top 10 and LLM Top 10, and reference it in S5.
- Success metrics have no tests or measurement stories: p95 under 500 ms (add a latency check), 30% open rate and call-reduction measurement (S6 events must carry what is needed), and R14 reading level and plain-language approval (add an acceptance test or a human sign-off step).
- S5 combines missing credentials and rate limiting in one test. Split them so each failure mode is verified separately.
- Confirm that S2 (REST) also lists SD-2 and has an authentication and access-control test for the REST endpoint, not just the MCP tool.

## Questions for the human approver
- Do you accept the proposed targets (20% relative reduction in roll-off calls, 30% open rate, 10% handle-time reduction) as placeholders until the week 1 baseline is in?
- Should the 3-day stories be split, or is a waiver of the 'under 3 days' rule acceptable for this pilot?
- Should draft proactive-notice wording and the dashboard query stay in v1 scope? If so, which stories cover them?
- Who owns the regulatory disclosure wording and the final customer-facing wording: Care, Marketing or Legal?
- Is a Care-agent view needed in v1, and how are agents authenticated, given the stated assumption of an existing authenticated experience?
