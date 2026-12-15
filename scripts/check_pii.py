"""Block commits that contain personal data (SD-1, SD-7).

Used by the pre-commit hook and by CI. Flags US SSNs, payment card numbers (Luhn-checked),
phone numbers and email addresses. Test data must use reserved domains (example.com, .example, .test)
and 555-01xx phone numbers. A line can be exempted with the comment `pii-ok` plus a reason.

Usage: python scripts/check_pii.py FILE [FILE ...]   (exit code 1 if anything is found)
"""

import re
import sys
from pathlib import Path

SSN = re.compile(r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b")
CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")
PHONE = re.compile(r"(?<![\d.])\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}\b")

SAFE_EMAIL_DOMAINS = ("example.com", "example.org", "example.net", ".example", ".test", "users.noreply.github.com")
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".ico", ".svg", ".lock"}


def luhn_ok(number: str) -> bool:
    digits = [int(d) for d in number][::-1]
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d > 4 else d * 2) for i, d in enumerate(digits))
    return total % 10 == 0


def findings_in_line(line: str) -> list[str]:
    if "pii-ok" in line:
        return []
    found = [f"SSN {m.group()}" for m in SSN.finditer(line)]
    for m in CARD.finditer(line):
        digits = re.sub(r"\D", "", m.group())
        if 13 <= len(digits) <= 19 and luhn_ok(digits):
            found.append("payment card number")
    for m in PHONE.finditer(line):
        if not re.search(r"555[-. ]01\d\d$", m.group()):
            found.append(f"phone {m.group()}")
    for m in EMAIL.finditer(line):
        if not m.group().lower().endswith(SAFE_EMAIL_DOMAINS):
            found.append(f"email {m.group()}")
    return found


def scan(path: Path) -> list[str]:
    if path.suffix.lower() in SKIP_SUFFIXES or not path.is_file():
        return []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return []
    return [f"{path}:{n}: {item}" for n, line in enumerate(lines, 1) for item in findings_in_line(line)]


def main(paths: list[str]) -> int:
    problems = [p for name in paths for p in scan(Path(name))]
    for p in problems:
        print(p)
    if problems:
        print("\nPossible personal data found (SD-7). Replace with test data, or mark the line `pii-ok: <reason>`.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
