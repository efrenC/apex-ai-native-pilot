# 0007: Generate acceptance tests with plain code, not a model

**Status:** Accepted

## Context
Acceptance tests are the contract between the spec and the code. They must match the approved stories exactly.

## Decision
The Story Writer agent outputs stories as JSON. `agents/testgen.py`, which is ordinary code, turns each Given/When/Then into a pytest test marked "expected to fail" until it is implemented.

## Consequences
- The same approved stories always produce the same tests.
- Engineers and coding agents work to make each test pass; progress is visible in CI as tests flip from xfail to pass.
