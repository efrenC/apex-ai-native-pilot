# Agent observability and model cost

If leadership can't see what agents did and what it cost, the pilot proves nothing.

## What every agent run records
- **OB-1** Per stage: model used, input and output tokens, seconds, cost in dollars. (Demo 1 writes these to `run-metrics.json`.)
- **OB-2** Outcome: what was produced, the reviewer's recommendation, gaps flagged, and the human decision when it is made.
- **OB-3** Traceability: the request, the spec and the pull request link to each other.

## Choosing models
| Task | Default | Why |
| --- | --- | --- |
| Drafting (PRD, stories) | Mid-size model | Good quality at lower cost |
| Review against standards | Strongest approved model | Mistakes here are expensive |
| Bulk or repetitive work (renaming, formatting) | Smallest approved model | Cheapest |

Switch with `LLM_PROVIDER` and `ANTHROPIC_MODEL` / `OPENAI_MODEL`; never hard-code a model in code.

## Budgets
- **OB-4** Each pipeline run has a token budget (pilot default: $1 per intake run). Exceeding it stops the run (AG-8).
- **OB-5** Weekly report: cost per delivered story and lead time per story, compared with the baseline. This feeds the investment scorecard.
- **OB-6** Cost levers to try before asking for more budget: shorter prompts, sending only the standards a stage needs, caching repeated context, using a smaller model for drafting.
