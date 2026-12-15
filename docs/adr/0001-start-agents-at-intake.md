# 0001: Start agentic delivery at intake, not code generation

**Status:** Accepted

## Context
Apex says its engineers are capable and that work is held up by intake tickets, backlog hygiene, approval chains, alignment and hand-offs, not by writing code.

## Decision
The pilot's first agents turn a raw request into a ready package: PRD, stories, Given/When/Then acceptance tests and a standards review. A human approves every package.

## Alternatives considered
- **Coding agents first.** Visible, but it speeds up the part that isn't the bottleneck and pushes more unreviewed code into the same slow approval chain.
- **Test or release agents first.** Valuable later; they depend on good specs and tests existing first.

## Consequences
- Mistakes are caught before code exists, where they are cheapest.
- Every later agent (dev, test, CI) gets a precise spec to work from.
- The win is measured in intake-to-ready cycle time, so we need Apex's baseline in week 1.

## We would revisit this if
Measured baseline data shows intake is fast and the delay is elsewhere (for example, environment provisioning).
