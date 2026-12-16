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
