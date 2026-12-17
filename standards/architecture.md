# Architecture standards (codified for agents and people)

These rules are read by the intake agents and by human reviewers. A spec that breaks one must say why.

## Patterns
- **AP-1 API first.** Every customer-facing capability is exposed as a versioned API before any UI. Contracts are OpenAPI 3.1 or MCP tool schemas.
- **AP-2 Read-only adapters to systems of record.** Pilot services never write to billing, serviceability or order systems directly. Writes go through the existing order API.
- **AP-3 Agent-callable by design.** Customer-facing services expose an MCP server alongside REST, with typed inputs and plain-language descriptions.
- **AP-4 Stateless services.** Session state lives in the caller or a managed store, never in process memory.
- **AP-5 Observability built in.** Every request emits a structured event (who, what, latency, outcome) to the event log.
- **AP-6 Approved models only.** LLM calls go through a model gateway (Apex's, or the pilot's), using models on Apex's approved list. A gateway is a single controlled entry point to the models: it enforces the approved list, tracks cost and logs use.

## Tooling
- Python 3.12+ or TypeScript 5+ for services. React + TypeScript for UI components.
- GitHub for source, Actions for CI, environment promotion dev → SIT → prod with manual approval gates.
