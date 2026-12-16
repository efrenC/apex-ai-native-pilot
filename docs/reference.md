# Reference notes

Background for the [proposal deck](https://efrenc.github.io/apex-ai-native-pilot/). Each section expands a point the slides make briefly.

## Identity federation for model access

*Expands the first row of the Risks slide.*

### The problem

The demo pipeline calls Claude and OpenAI with API keys stored as GitHub secrets. An API key is a password that never expires. If it leaks through a log, a forked workflow or a former contractor's laptop, anyone holding it can use it until someone notices and rotates it. Across an enterprise with dozens of pipelines and teams, that means hundreds of long-lived keys that nobody can fully track.

### How federation works

Instead of storing a secret, the pipeline proves who it is and exchanges that proof for short-lived access.

1. **The pipeline gets an identity token.** When a GitHub Actions job runs, GitHub can issue it a signed OIDC token. The token states which repository, branch, workflow and run is asking, and it is valid for minutes.
2. **The provider trusts the issuer, with rules.** The model provider (or the enterprise's model gateway) is configured in advance to trust that identity issuer, with a policy such as "only the intake workflow on `main` in this repository may call these models."
3. **The token is exchanged for short-lived access.** The provider checks the signature and the policy, then returns a credential that expires shortly after.
4. **Nothing is stored that can leak.** There is no key in the repository, in secrets or on a laptop.

It is single sign-on for machines. At Apex, the issuer would be Apex's own identity provider (for example Entra ID or Okta), usually with a model gateway between pipelines and model providers.

### Why it matters to Apex

| Benefit | What changes |
| --- | --- |
| Security | No long-lived keys in pipelines, which removes the most common way AI credentials leak |
| Control | Which team, repository or workflow may use which model, and at what spend, is set as policy in one place |
| Audit and cost | Every model call traces to a specific pipeline run, so cost per run, per team and per story is reportable ([OB standard](../standards/observability-and-cost.md)) |
| Offboarding | Removing access means changing a trust rule, not hunting for keys |

People follow the same pattern: developers using coding agents sign in to the model gateway through SSO, so no individual holds a raw API key.

### Why the demo uses API keys

Setting up federation means configuring trust between GitHub and each provider: about a day of setup that proves nothing about AI-native delivery. In the pilot plan it belongs in weeks 0–2, with the model gateway and the security review.

### In one sentence

The demo uses API keys stored as GitHub secrets. At Apex, pipelines would authenticate through identity federation: short-lived tokens from Apex's identity provider, scoped by policy to specific repositories and models, so no static keys exist to leak and every model call is traceable to a run and a cost center.

## How the automation works: what triggers what

*Expands the Demo 1 slide and the CI story. Everything below is defined in files in this repository; nothing runs on a separate server.*

### The short version

- **There are two workflows**, both in `.github/workflows/`: `intake.yml` runs the agents, and `ci.yml` runs the checks.
- **GitHub Actions runs them** on GitHub's machines when something happens in the repo: a label is added, code is pushed, or a pull request is opened.
- **"The agents" are three model calls made by one Python program** (`demo-1-intake/agents/pipeline.py`). Each agent is a prompt file plus one API call to Claude or OpenAI. They are not separate services and they have no access beyond what the workflow gives them.

```mermaid
flowchart TD
    A[Person opens an issue<br/>Intake request template] --> B{Triage lead adds<br/>the intake label<br/>Gate G1}
    B --> C[intake.yml starts<br/>on GitHub Actions]
    C --> D[Fetch issue text<br/>into request.md]
    D --> E[pipeline.py]
    E --> E1[Agent 1: PRD<br/>prompts/1_prd.md]
    E1 --> E2[Agent 2: stories + tests<br/>prompts/2_stories.md]
    E2 --> E3[Code: Given/When/Then<br/>to pytest file]
    E3 --> E4[Agent 3: standards review<br/>prompts/3_review.md]
    E4 --> F[Branch intake/issue-N<br/>pull request + issue comment]
    E -. stop rule AG-8 .-> X[Issue comment:<br/>why it stopped, no PR]
    F --> G{Product owner reviews<br/>and merges or rejects<br/>Gate G2}
    G --> H[Merge to main<br/>ci.yml runs all checks]
```

GitHub draws this diagram on the file's page; in a plain text editor it shows as text.

### Triggers

| When this happens | This workflow runs | Defined in | What it produces |
| --- | --- | --- | --- |
| The `intake` label is added to an issue | **Agentic intake** | `intake.yml`, the `on: issues: types: [labeled]` block, and the `if:` line that checks the label name | A branch `intake/issue-N`, a pull request labeled `agent-authored`, and a comment on the issue |
| Someone clicks **Run workflow** under Actions › Agentic intake and enters an issue number | **Agentic intake** (manual) | `intake.yml`, `workflow_dispatch` | Same as above |
| Any pull request is opened or updated, or anything is pushed to `main` | **CI** | `ci.yml`, `on: pull_request` and `push` | Pass or fail for each check job (below) |
| Anything under `docs/` changes on `main` | **pages-build-deployment** (GitHub's own) | Repo Settings › Pages | The updated deck at the Pages URL, usually within a minute or two |
| A pull request is opened **by the intake workflow itself** | Nothing | GitHub rule | See "Known limitation" below |

Labels other than `intake` do nothing. Removing the label doesn't stop a run that has already started; it only means adding it again starts a new run.

### Inside the intake run, step by step

Each step below is a named step in `intake.yml`. The same names appear in the run log.

1. **Checkout, set up Python, Install.** Gets the repo and installs `demo-1-intake/requirements.txt`.
2. **Fetch the request.** Uses the GitHub CLI to save the issue's title and body as `request.md`. The issue text is treated as data, never as instructions (AG-7).
3. **Run intake agents.** Runs `python -m agents.pipeline`. In order:
   - it checks the run mode (`LLM_PROVIDER`), and refuses replay outputs for a request they weren't recorded from;
   - the **PRD agent** writes `prd.md`;
   - the **story agent** returns stories as JSON; invalid JSON gets one repair attempt;
   - plain code (`agents/testgen.py`, no model) turns each Given/When/Then into a pytest test;
   - the **review agent** checks everything against `standards/` and returns pass, gap or n/a per rule;
   - after every model call the program records tokens, seconds and cost, and stops if the run exceeds its budget.
4. **Run generated acceptance tests.** They are expected to fail ("xfail") because nothing is built yet. This proves the test file runs.
5. **Open pull request for human approval.** Commits `specs/issue-N/` to a new branch, opens the PR with the run summary, labels it `agent-authored`, and comments on the issue.
6. **Tell the requester if the run stopped.** Runs only if an earlier step failed. It comments the reason on the issue, and no PR is opened.

### Where each part is defined

| What | File |
| --- | --- |
| When the agents run, and the steps | `.github/workflows/intake.yml` |
| The order of agents, the budget, the stop rules | `demo-1-intake/agents/pipeline.py` (`Run.execute`) |
| Which model is called, and replay mode | `demo-1-intake/agents/llm.py` |
| What each agent is told to do | `demo-1-intake/prompts/1_prd.md`, `2_stories.md`, `3_review.md` |
| What the review agent checks against | Every file in `standards/` |
| Given/When/Then to test code | `demo-1-intake/agents/testgen.py` |
| Token prices for the cost figures | `demo-1-intake/agents/pricing.json` (placeholders) |
| The issue form | `.github/ISSUE_TEMPLATE/intake-request.md` |
| The checks on every pull request | `.github/workflows/ci.yml` |
| Human gates and automatic stops | `standards/agent-guardrails.md` |

### Settings that control a run

All of these are set on GitHub under **Settings › Secrets and variables › Actions**. None are stored in the repo.

| Name | Kind | What it does | If not set |
| --- | --- | --- | --- |
| `LLM_PROVIDER` | Variable | `anthropic`, `openai` or `replay` | `replay`, which only works for the recorded sample request |
| `ANTHROPIC_MODEL` / `OPENAI_MODEL` | Variable | Which model to call | `claude-sonnet-5-5` / `gpt-6.2-astra` |
| `MAX_RUN_COST_USD` | Variable | Budget for one run; the run stops above it | `1` (one dollar) |
| `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` | Secret | Access to the model provider | The live run fails at the first model call |

The workflow can write to the repo and open pull requests only because of **Settings › Actions › General › Workflow permissions** (read and write, allowed to create pull requests). Turning that off, or disabling the workflow, pauses the agents (AG-9).

To switch models, change `LLM_PROVIDER` and add the label again. No code changes.

#### How a setting gets from GitHub to the code

Take `OPENAI_MODEL` as the example; every setting above follows the same path.

1. **GitHub stores it.** You create it under Settings › Secrets and variables › Actions › **Variables**, for example `OPENAI_MODEL` = `gpt-6.2-astra`. Until you create it, it doesn't exist.
2. **The workflow passes it to the run.** In `.github/workflows/intake.yml`, the job's `env:` block copies it into the run as an environment variable:
   ```yaml
   OPENAI_MODEL: ${{ vars.OPENAI_MODEL }}
   ```
   `vars.` reads variables; `secrets.` reads secrets (`ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}`). If the variable doesn't exist, the run gets an empty value.
3. **The code reads it, with a default.** `demo-1-intake/agents/llm.py`:
   ```python
   "openai": os.environ.get("OPENAI_MODEL") or "gpt-6.2-astra",
   ```
   An empty or missing value falls back to the default, so an unset variable never breaks a run.

The same pattern applies to the others:
- `LLM_PROVIDER` is read in `llm.py` (`provider_name()`). The workflow defaults it to `replay`.
- `MAX_RUN_COST_USD` is read in `pipeline.py` (`RUN_BUDGET_USD`). The workflow defaults it to `1`.
- The API keys are read by the Anthropic and OpenAI client libraries themselves.

On a laptop there is no step 1 or 2. Set the environment variable in the shell before running, for example `$env:OPENAI_MODEL="gpt-6.2-astra"` in PowerShell.

### Where to see what happened

| To see | Go to |
| --- | --- |
| Every run, live or finished | **Actions** tab › click the run › click the job › expand a step. The **Run intake agents** step prints one line per agent: model, seconds, tokens and cost. |
| Only intake runs, or only CI runs | Actions tab › pick the workflow in the left sidebar |
| Why a run stopped | The comment on the issue, or the red step in the Actions log |
| The package the agents wrote | The pull request › **Files changed** (`specs/issue-N/`) |
| Cost and timing | `specs/issue-N/run-metrics.json` in the PR, and the summary in the PR description |
| Check results on a pull request | The **Checks** section at the bottom of the PR's Conversation tab |
| The full log as a file | In a run, the **⋯** menu › **Download log archive** |

From a terminal with the GitHub CLI: `gh run list` lists runs, `gh run watch` follows the current one, and `gh run view <id> --log` prints a log.

### Known limitation: checks on the agents' pull requests need a person

GitHub doesn't start workflows for a pull request opened with the workflow's own token, so checks don't run when the agent opens its PR. Closing and reopening the PR starts them. GitHub then treats the bot like an outside contributor, so the run waits for the repo owner to click **Approve and run workflows** on the PR. Approving is safe: the PR adds only files under `specs/`, and the checks come from the repository's own CI workflow.

In production, the agent opens pull requests under its own GitHub App identity, so CI runs automatically and the human gate sits at merge approval (G2).

To refresh a PR's branch after `main` changes, rerun the agents: remove and re-add the `intake` label. The branch is rebuilt from the latest `main`.

### Branch protection

`main` has a ruleset that blocks force pushes and deletion. In this one-person demo, changes are pushed to `main` directly. At Apex, the ruleset would also require a pull request with passing checks and one human approval (RV-1, RV-2). Agent branches (`intake/issue-N`) aren't covered, because the workflow rebuilds them on each run.

### Cleaning up after a run

A run's package lives only on its branch, `intake/issue-N`, until a person merges the PR. Nothing reaches `main` without that merge. To discard a run:

1. Close the PR without merging, then click **Delete branch** on the PR page.
2. Close the issue.

Issue and PR numbers keep counting up; GitHub doesn't reuse them. The sample package in `specs/ai-shopping-plan-finder/` is on `main` on purpose, as the spec Demo 2 implements.

### Run it on a laptop

The same pipeline runs locally, without GitHub:

```bash
cd demo-1-intake
LLM_PROVIDER=anthropic python -m agents.pipeline examples/request-billing-faq.md --out ../specs/demo-local
```

On Windows PowerShell, set the variable first: `$env:LLM_PROVIDER="anthropic"`. The API key comes from the `ANTHROPIC_API_KEY` environment variable.
