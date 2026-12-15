# 0004: Prices and eligibility come only from systems of record

**Status:** Accepted

## Context
A wrong price shown to a customer is a regulatory and trust problem. Language models can paraphrase or invent numbers.

## Decision
Plan Finder computes every price and eligibility answer in plain code from data (`data/` in the demo, read-only adapters in the pilot). The server instructions tell assistants to quote only what the tools return, and every price carries its disclosure text.

## Consequences
- The rules are unit-tested (16 tests), including promo end and add-on rules.
- An assistant can still misreport a number; the pilot adds an automated audit of sampled conversations.

## We would revisit this if
Never for the source of truth. The audit method may change.
