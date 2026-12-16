# Apex AI-Native Delivery Pilot

A proposal and two working demos for a fictional US telecom provider, **Apex Communications**, prepared by **the Firm** as a case exercise.

**Presentation:** https://efrenC.github.io/apex-ai-native-pilot/ (source in [`/docs`](docs/index.html))

## The answer, in one line

Start agents where Apex's delivery actually stalls (intake and specs), use that team to put Apex into AI shopping with an address-aware Plan Finder, and decide whether to scale on a 12-week evidence scorecard.

| Supporting thought | Proof in this repo |
| --- | --- |
| 1. Start around the code, not in it | [Demo 1: Agentic intake](demo-1-intake/): Issue → agents → PRD, stories, tests, standards review → PR for human approval |
| 2. Make Apex readable by AI agents | [Demo 2: Apex Plan Finder](demo-2-plan-finder/): MCP server for Claude, ChatGPT and other assistants |
| 3. Run the pilot as an evidence engine | [Presentation](docs/index.html): plan, team, scorecard, economics, risks, questions |

## Repository map

```
docs/                  GitHub Pages presentation
demo-1-intake/         Agentic intake pipeline (Claude or OpenAI, plus offline replay)
demo-2-plan-finder/    Plan Finder MCP server, tests, scripted demo client, insights
AGENTS.md / CLAUDE.md  Instructions every coding agent reads first
standards/             Codified architecture, coding, review, testing, security, agent guardrails, observability and cost
templates/             PRD template
docs/adr/              Architecture Decision Records: why the code is built this way
docs/reference.md      Reference notes behind the deck (e.g. identity federation)
specs/                 Ready packages produced by Demo 1 (the Plan Finder spec is here)
data/                  Demo Data Kit: plans, prices, sample addresses
.github/workflows/     intake.yml (agentic intake), ci.yml (tests and Definition-of-Ready checks)
```

## Quick start

```bash
# Demo 2
cd demo-2-plan-finder && pip install -e ".[dev]" && python -m pytest -q && python -m plan_finder.demo_client

# Demo 1 tests
cd demo-1-intake && python -m pytest -q

# Code standards (CS-1, CS-3)
ruff check .

# Secrets and personal data hooks (once per clone), then run them on everything
pip install pre-commit && python -m pre_commit install && python -m pre_commit run --all-files

# Demo 1 (offline sample, then live)
cd demo-1-intake && pip install -r requirements.txt
LLM_PROVIDER=replay python -m agents.pipeline examples/request-ai-shopping.md --out ../specs/demo
LLM_PROVIDER=anthropic python -m agents.pipeline examples/request-billing-faq.md --out ../specs/billing
```

Each demo's README states clearly what is real and what is imagined.

_Apex Communications and its details are fictional. API keys belong in environment variables or GitHub secrets, never in this repository._
