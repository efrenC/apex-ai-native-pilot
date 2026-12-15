# 0005: Keep the agent pipeline model-agnostic

**Status:** Accepted

## Context
Apex allows partner tools only inside its approved model list, and model prices and quality change every few months.

## Decision
All model calls go through one small function (`agents/llm.py`). The provider and model are chosen with environment variables. A replay mode runs the pipeline offline from recorded outputs.

## Consequences
- Switching models is a configuration change, not a code change.
- We can compare cost and quality across models on the same requests (OB-5).
- Prompts are plain Markdown files, reviewed like code.

## We would revisit this if
Apex standardizes on one model gateway with its own SDK; then `llm.py` calls the gateway instead.
