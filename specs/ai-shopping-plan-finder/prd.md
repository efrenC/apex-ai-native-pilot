# PRD: Apex Plan Finder for AI shopping assistants

## Problem
Shoppers increasingly ask AI assistants (ChatGPT, Gemini, Claude) which internet provider to choose. Apex plans and prices depend on the service address, so assistants cannot answer accurately and Apex is missing or misquoted. Apex has no agent-readable source of truth for availability and price.

## Target users
- Primary: households shopping for home internet through an AI assistant, including movers.
- Secondary: existing Apex internet customers adding Apex Mobile lines.
- Internal: Digital Sales (conversion), Care (fewer misquote complaints).

## Success metrics
- 100% of prices returned to assistants match the system of record (0 misquotes in audit of 200 sampled responses).
- p95 response time under 800 ms for availability checks.
- At least 5% of served-address lookups end in a checkout hand-off within 60 days of launch.
- Mobile attach requested in at least 15% of recommendations.
- Unserved-address demand captured by ZIP for 100% of not-served lookups.

## Scope (in)
- Agent-callable availability check by street + ZIP (AP-3).
- Plan recommendation by household size and needs, with promo and regular pricing and disclosure (SD-5, SD-6).
- Apex Mobile priced only alongside internet.
- Hand-off link into existing Apex checkout with cart pre-filled (AP-2).
- Event log and weekly insights report (AP-5).

## Scope (out)
- Completing purchase, identity, credit check or porting inside the assistant.
- Business (SMB) plans.
- Paid placement in AI assistants (handled by Marketing).

## Requirements
1. MCP server exposing check_availability, recommend_plan, start_checkout, with a REST twin (AP-1, AP-3).
2. Read-only adapter to the serviceability system; no writes (AP-2).
3. Raw addresses never logged; hashed keys only (SD-1).
4. Rate limiting and client identification for agent traffic (SD-2).
5. Every price response includes the promo-terms disclosure (SD-6).

## Assumptions
- Serviceability can be queried in real time via an internal API (to confirm).
- Checkout accepts a pre-filled cart via URL parameters.
- Spring moving season starts mid-March; launch target is end of February.

## Open questions
- Which AI surfaces does Apex want first (ChatGPT app, Gemini, Claude)?
- Who owns the broadband facts label data, and can it be served per address?
- What attribution model will Sales accept for AI-assisted orders?

## Approver
Pending: human product owner
