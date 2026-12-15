# Testing standards

- **TS-1 Fit-to-standard tests.** Every service runs the shared contract, security and accessibility checks in CI.
- **TS-2 Fit-to-feature tests.** Every user story has at least one acceptance test written as Given / When / Then before code is written.
- **TS-3 Edge cases are mandatory.** Stories touching eligibility or pricing must cover: unserved address, partially served address, promo end, and add-on rules.
- **TS-4 AI behavior has evals.** Any feature using an LLM has an eval set (at least 20 cases) with a pass threshold set in the spec.
- **TS-5 Coverage floor.** 80% line coverage on new code; 100% on pricing and eligibility rules.
