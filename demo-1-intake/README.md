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

# Record live runs as offline fallbacks (one folder per request, one subfolder per provider)
RECORD_REPLAY=1 LLM_PROVIDER=anthropic python -m agents.pipeline examples/request-promo-rolloff.md --out ../specs/demo-claude
RECORD_REPLAY=1 LLM_PROVIDER=openai    python -m agents.pipeline examples/request-promo-rolloff.md --out ../specs/demo-openai

# Replay one of them offline; REPLAY_FROM picks which when both exist
REPLAY_FROM=anthropic LLM_PROVIDER=replay python -m agents.pipeline examples/request-promo-rolloff.md --out ../specs/demo-replay
```

Override models with `ANTHROPIC_MODEL` / `OPENAI_MODEL` (must be on the approved list).

## Run it in GitHub (the live demo)

1. Repo **Settings → Secrets and variables → Actions**: add `ANTHROPIC_API_KEY` and/or `OPENAI_API_KEY` as secrets, and variable `LLM_PROVIDER` = `anthropic` or `openai`.
2. **Settings → Actions → General → Workflow permissions**: Read and write, and tick "Allow GitHub Actions to create and approve pull requests".
3. Open a new issue with the **Intake request** template (paste `examples/request-billing-faq.md` for a fresh, unseen request).
4. Add the `intake` label. Watch the Action, then open the pull request it creates.
5. Approve it, or request changes, as the product owner.

## How the code works

```
agents/
  pipeline.py   The run: calls the three agents in order, writes the package, enforces the budget, records metrics.
  llm.py        One function, complete(), that talks to Claude, OpenAI or replay. Swap models here, nowhere else.
  testgen.py    Plain code that turns Given/When/Then into pytest tests (no model involved).
  pricing.json  Token rates (placeholders) and the baseline assumption.
prompts/        One Markdown file per agent. Reviewed like code.
replay/         Recorded outputs for offline runs: replay/<request-title>-<hash>/<provider>/. Replay only answers the exact request it was recorded for.
tests/          15 tests of the pipeline itself: JSON parsing and repair, cost math, test generation, budget stop, replay rules, full replay run.
```

Automatic stops (AG-8) are implemented as `StopRun`: unparsable model output, or run cost above `MAX_RUN_COST_USD` (default $1).

Run the tests: `python -m pytest -q`

### Changes the panel might ask for, and where to make them

| Ask | Where | Size |
| --- | --- | --- |
| Make the PRD stricter (e.g. require a risk section) | `prompts/1_prd.md` and `templates/prd.md` | Text only |
| Add a new standard the reviewer must check | A new rule in `standards/*.md` (the reviewer reads every file) | Text only |
| Add a stage, e.g. "security threat model" | New prompt file + one `self.agent(...)` call in `Run.execute()` | Small |
| Use a cheaper model for drafting only | `ANTHROPIC_MODEL` per stage in `llm.py` (see OB table) | Small |
| Stop the run when the reviewer says `needs_rework` | Check `review["recommendation"]` in `Run.execute()` and raise `StopRun` | 2 lines |
| Post the package to Jira instead of a PR | Replace the PR step in `.github/workflows/intake.yml` with a Jira MCP or API call | Medium |
