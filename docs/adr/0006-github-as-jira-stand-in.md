# 0006: Use GitHub as the stand-in for Apex's Jira in the demo

**Status:** Accepted for the demo only

## Context
We don't have access to Apex's Jira, Confluence or approval tools for a case exercise.

## Decision
GitHub Issues stand in for intake tickets, labels for triage, pull requests for the approval gate, and Actions for the pipeline.

## Consequences
- The flow is real and inspectable, not a slide.
- In the pilot, the same agents connect to Jira and Confluence through their MCP connectors; the gates map to Jira workflow transitions.
