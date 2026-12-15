# Instructions for coding agents (and the people reviewing them)

This file is read by AI coding agents (Claude Code, Cursor, Codex and others) before they change anything in this repository. People should read it too: it is the shortest summary of how we build.

## Before you change code
1. Read the spec for the change in `specs/<name>/` (PRD, stories, acceptance tests). No spec, no change: open an intake issue instead.
2. Read the standards in `standards/`. Rule ids (AP-, CS-, RV-, TS-, SD-, AG-, OB-) are referenced in specs, code reviews and commit messages.
3. Check `docs/adr/` for decisions already made. Don't reverse one without writing a new ADR.

## While you change code
- Make the acceptance test for the story pass first; keep every other test green (TS-2).
- Keep functions short, typed and documented (CS-1, CS-3, CS-4).
- Prices and eligibility come from `data/` or the system-of-record adapter, never from model output (SD-5).
- Never log raw addresses or other personal data (SD-1). Never add secrets to the repo (CS-2).
- Stay inside your guardrails: see `standards/agent-guardrails.md`.

## When you finish
- Run `ruff check .` and the tests for the demo you touched.
- Open a pull request labeled `agent-authored`, link the story id, and list which standards apply. A human approves every merge (RV-2).

## Commands
```bash
cd demo-2-plan-finder && pip install -e ".[dev]" && python -m pytest -q
cd demo-1-intake && pip install -r requirements.txt && python -m pytest -q tests
ruff check .
pre-commit run --all-files   # secrets, personal data, lint (run `pre-commit install` once)
```

## Map
| Path | What it is |
| --- | --- |
| `demo-1-intake/` | Agentic intake: request → PRD → stories + tests → standards review |
| `demo-2-plan-finder/` | MCP server that answers plan and price questions for AI assistants |
| `standards/` | The rules people and agents follow |
| `docs/adr/` | Why the code is built this way |
| `templates/` | PRD template used by people and the intake agents |
| `specs/` | Ready packages produced by intake and approved by a human |
