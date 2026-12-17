"""Deterministic step: turn Given/When/Then into an executable pytest suite.

Every acceptance test starts as a failing (xfail) placeholder that names the story it
proves. Engineers, or coding agents, make each one pass. This is how specs flow
straight into CI without a hand-off.
"""

from __future__ import annotations

import re
from pathlib import Path


def _ident(text: str) -> str:
    return re.sub(r"[^a-z0-9_]", "_", text.lower()).strip("_")[:60] or "case"


def write_acceptance_tests(stories: dict, path: Path) -> int:
    lines = [
        '"""Acceptance tests generated from the approved stories. Do not edit by hand; regenerate."""',
        "",
        "import pytest",
        "",
    ]
    count = 0
    for s in stories["stories"]:
        for t in s["acceptance_tests"]:
            count += 1
            # Model output becomes code here, so every piece is sanitized: identifiers to [a-z0-9_],
            # free text only inside a repr() string literal (SD-3, LLM05).
            name = f"test_{_ident(str(s['id']))}_{_ident(str(t['name']))}"
            doc = f"{s['id']} {s['title']}: Given {t['given']}; when {t['when']}; then {t['then']}."
            lines += [
                '@pytest.mark.xfail(reason="Not implemented yet", strict=False)',
                f"def {name}():",
                f"    {doc!r}",
                "    raise NotImplementedError",
                "",
                "",
            ]
    path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")
    return count
