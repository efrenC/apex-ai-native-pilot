# Secure by design

- **SD-1** Customer addresses are personal data. Log a hashed address key, never the raw address, outside the request scope.
- **SD-2** Public endpoints are rate-limited and require an API key or OAuth client; agent traffic is identified, not blocked.
- **SD-3** Prompt-injection defense: tool inputs are validated against schemas; tool outputs never contain instructions.
- **SD-4** Dependency, secret and IaC scanning run on every pull request (SCA, secret scan, SAST).
- **SD-5** Prices and eligibility shown to a customer must come from the system of record, never from model text.
- **SD-6** Regulatory disclosures (e.g., broadband label fields) travel with every price returned to an agent.
- **SD-7** No secrets or personal data in the repo, ever. Pre-commit hooks block them on the laptop; CI blocks them again on every pull request and scans the full history.
- **SD-9** Least privilege in pipelines. Model keys exist only in the step that calls the model; the repository token only in steps that talk to GitHub; generated code never runs where either is available. Model output that becomes code is sanitized first: identifiers reduced to safe characters, free text only inside string literals.
- **SD-10** Dependencies come from approved registries and are locked with hashes before agents write production code; a package an agent suggests is checked to exist and be the intended one before it is added.
- **SD-8** OWASP is the baseline. Every pull request is checked against the OWASP Top 10 (web), the OWASP API Security Top 10 (the Plan Finder is an API) and the OWASP Top 10 for LLM Applications (the agents and the MCP server).

## OWASP coverage: what is checked, and how

| OWASP risk | Our control | Checked by |
| --- | --- | --- |
| A01 Broken access control / API1 object-level authorization | Plan Finder exposes no customer records; checkout happens on Apex (ADR 0003) | Design review; RV checklist |
| A02 Cryptographic failures | HTTPS only for the hosted server; addresses hashed in logs (SD-1) | Test `no_raw_address_in_log` |
| A03 Injection / LLM01 Prompt injection | Typed tool schemas; tool output is data, never instructions (SD-3) | Semgrep `p/owasp-top-ten`, Bandit |
| A04 Insecure design | ADRs, standards review agent, human gates (AG) | Demo 1 standards review |
| A05 Security misconfiguration | Server binds to localhost unless told otherwise; security headers | Bandit; OWASP ZAP baseline scan |
| A06 Vulnerable components / LLM03 Supply chain | Pinned dependencies, reviewed updates | `pip-audit` |
| A07 Identification and authentication / API2 | API key or OAuth for the public endpoint (SD-2, open gap) | Flagged by Demo 1 review |
| A08 Software and data integrity | PR review by a human, CODEOWNERS, no direct pushes to `main` | Branch protection |
| A09 Logging and monitoring failures | Event log for every tool call; run metrics for every agent run (OB) | Tests |
| A10 SSRF | Server makes no outbound calls from user input | Semgrep |
| API4 Unrestricted resource consumption / LLM10 Unbounded consumption | Rate limits (SD-2); run budget stop (AG-8, OB-4) | Test `budget_stop` |
| LLM02 Sensitive information disclosure | No PII in prompts, logs, URLs or commits (SD-1, SD-7) | PII hook, tests |
| LLM05 Improper output handling | Prices and eligibility from systems of record, never model text (SD-5); model output sanitized before it becomes code (SD-9) | Plan Finder tests; `test_generated_tests_cannot_smuggle_code` |
| LLM06 Excessive agency | Intake agents have no tools: they return text only. Agents draft, humans approve; no merge, deploy or spend rights (AG); keys scoped to one step (SD-9) | Workflow permissions; PR gate |
| LLM09 Misinformation | Standards review agent; human approval of every package | PR gate |

## Pre-commit hooks (run `python -m pre_commit install` once per clone)

Private keys, secrets (detect-secrets), personal data (`scripts/check_pii.py`: SSNs, card numbers, phone numbers, emails), `.env` files, large files, broken YAML/JSON, and lint. Test data uses `example.com` emails and `555-01xx` phone numbers.
