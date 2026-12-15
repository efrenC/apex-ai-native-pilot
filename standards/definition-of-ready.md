# Definition of Ready (what the intake agents must produce)

A request is **ready to build** when it has:

1. **A PRD** (template: `templates/prd.md`) with: problem, target users, success metrics with numbers, scope in and out, and open questions.
2. **User stories** in the form "As a… I want… so that…", each small enough for one engineer in under 3 days.
3. **Acceptance tests** for every story in Given / When / Then (see TS-2, TS-3).
4. **A standards check** listing every applicable rule (AP-, CS-, RV-, TS-, SD-) and whether the spec complies, with gaps flagged.
5. **A named human approver** who accepts or rejects the package. Agents never mark their own work ready.
