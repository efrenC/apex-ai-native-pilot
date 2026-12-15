# Architecture Decision Records

One page per decision that someone might reasonably question. Each says what we chose, what else we considered, and what would make us change our mind.

| # | Decision | Status |
| --- | --- | --- |
| [0001](0001-start-agents-at-intake.md) | Start agentic delivery at intake, not code generation | Accepted |
| [0002](0002-mcp-for-ai-assistants.md) | Expose Plan Finder to AI assistants through MCP | Accepted |
| [0003](0003-checkout-stays-on-apex.md) | Hand off to Apex checkout instead of buying inside the assistant | Accepted |
| [0004](0004-prices-from-systems-of-record.md) | Prices and eligibility come only from systems of record, never from model text | Accepted |
| [0005](0005-model-agnostic-agents.md) | Keep the agent pipeline model-agnostic (Claude or OpenAI) | Accepted |
| [0006](0006-github-as-jira-stand-in.md) | Use GitHub Issues and Actions as the stand-in for Apex's Jira in the demo | Accepted (demo only) |
| [0007](0007-deterministic-test-generation.md) | Generate acceptance tests with plain code, not a model | Accepted |
