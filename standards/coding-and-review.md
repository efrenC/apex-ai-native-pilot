# Coding and review standards

## Coding
- **CS-1** Typed code: Python type hints with pydantic models at boundaries; TypeScript strict mode.
- **CS-2** No secrets in code or config. Secrets come from the environment or the secret store.
- **CS-3** Functions under ~50 lines; one responsibility each.
- **CS-4** Every public function and tool has a docstring an agent can read.

## Review (human and agent)
- **RV-1** Every change is a pull request. No direct pushes to main.
- **RV-2** Agent-authored changes are labeled `agent-authored` and need one human approval.
- **RV-3** Reviews check the change against its spec's acceptance criteria, not just the diff.
- **RV-4** A reviewer can reject with a reason. Rejection reasons are logged and feed back into the prompts and standards.
