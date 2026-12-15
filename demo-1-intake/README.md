# Demo 1: Agentic intake

**Why start here:** Apex's engineers are capable; work stalls *around* the code, in intake tickets, backlog hygiene, approvals and hand-offs. This demo hands that work to agents and keeps the decisions with people.

```
Business request (GitHub Issue)
   │  Human gate 1: triage lead adds the "intake" label
   ▼
Intake Analyst agent ──► PRD (Definition of Ready)
Story Writer agent ────► stories + Given/When/Then acceptance tests
Test generator (code) ─► executable pytest suite (xfail until built)
Standards Reviewer ────► rule-by-rule check against /standards, gaps flagged
   │  Pull request labeled agent-authored, with run metrics (time, tokens, $)
   ▼
Human gate 2: product owner approves or requests changes
```

## What's real and what's imagined

| Part | Status |
| --- | --- |
| Three agents, prompts, standards, test generation, metrics | **Real**, runs on Claude or OpenAI |
| GitHub Issue → Action → pull request flow | **Real**, in this repo |
| Replay mode | **Pre-authored sample outputs** for offline fallback. Not a live capture; label it as such if used |
| Apex Jira, approval chains and baseline cycle time | **Imagined**. GitHub stands in for Jira; the 10-day baseline is an assumption to replace with measured data in week 1 |

## Run it locally

```bash
cd demo-1-intake
pip install -r requirements.txt

# Offline (no key): pre-authored sample
LLM_PROVIDER=replay python -m agents.pipeline examples/request-ai-shopping.md --out ../specs/demo

# Live on Claude
export ANTHROPIC_API_KEY=...            # Windows PowerShell: $env:ANTHROPIC_API_KEY="..."
LLM_PROVIDER=anthropic python -m agents.pipeline examples/request-ai-shopping.md --out ../specs/demo-claude

# Live on OpenAI (same pipeline, different approved model)
export OPENAI_API_KEY=...
LLM_PROVIDER=openai python -m agents.pipeline examples/request-ai-shopping.md --out ../specs/demo-openai

# Record a live run as the new replay fallback
RECORD_REPLAY=1 LLM_PROVIDER=anthropic python -m agents.pipeline examples/request-ai-shopping.md --out ../specs/demo
```

Override models with `ANTHROPIC_MODEL` / `OPENAI_MODEL` (must be on the approved list).

## Run it in GitHub (the live demo)

1. Repo **Settings → Secrets and variables → Actions**: add `ANTHROPIC_API_KEY` and/or `OPENAI_API_KEY` as secrets, and variable `LLM_PROVIDER` = `anthropic` or `openai`.
2. **Settings → Actions → General → Workflow permissions**: Read and write, and tick "Allow GitHub Actions to create and approve pull requests".
3. Open a new issue with the **Intake request** template (paste `examples/request-billing-faq.md` for a fresh, unseen request).
4. Add the `intake` label. Watch the Action, then open the pull request it creates.
5. Approve it, or request changes, as the product owner.
