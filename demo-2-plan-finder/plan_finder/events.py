"""Structured event log (standard AP-5). Addresses are logged only as hashed keys (SD-1)."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

LOG_PATH = Path(os.environ.get("PLAN_FINDER_LOG", Path(__file__).resolve().parents[1] / "events.jsonl"))


def log_event(event: str, **fields) -> None:
    """Append one event as a JSON line."""
    record = {"ts": round(time.time(), 3), "event": event, **fields}
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")


def read_events() -> list[dict]:
    """Read all events; empty list if no log yet."""
    if not LOG_PATH.exists():
        return []
    return [json.loads(line) for line in LOG_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
