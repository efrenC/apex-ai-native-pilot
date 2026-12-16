"""Switchable model client: Claude, OpenAI, or replay (pre-recorded outputs).

Set LLM_PROVIDER to "anthropic", "openai" or "replay". Models must be on the
client's approved list (standard AP-6); override with ANTHROPIC_MODEL / OPENAI_MODEL.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from pathlib import Path

REPLAY_DIR = Path(__file__).resolve().parents[1] / "replay"

DEFAULT_MODELS = {
    # `or` so an empty variable (e.g. an unset GitHub Actions variable) falls back to the default
    "anthropic": os.environ.get("ANTHROPIC_MODEL") or "claude-sonnet-5-5",
    "openai": os.environ.get("OPENAI_MODEL") or "gpt-6.2-astra",
}


@dataclass
class Completion:
    text: str
    input_tokens: int
    output_tokens: int
    seconds: float
    provider: str
    model: str


def provider_name() -> str:
    return os.environ.get("LLM_PROVIDER", "replay").lower()


def complete(stage: str, system: str, user: str, max_tokens: int = 8000) -> Completion:
    """Run one agent step on the configured provider."""
    provider = provider_name()
    start = time.perf_counter()
    if provider == "anthropic":
        import anthropic

        model = DEFAULT_MODELS["anthropic"]
        client = anthropic.Anthropic()
        resp = client.messages.create(
            model=model, max_tokens=max_tokens, system=system, messages=[{"role": "user", "content": user}]
        )
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        out = Completion(text, resp.usage.input_tokens, resp.usage.output_tokens, 0, provider, model)
    elif provider == "openai":
        from openai import OpenAI

        model = DEFAULT_MODELS["openai"]
        client = OpenAI()
        resp = client.chat.completions.create(
            model=model,
            max_completion_tokens=max_tokens,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        text = resp.choices[0].message.content or ""
        out = Completion(text, resp.usage.prompt_tokens, resp.usage.completion_tokens, 0, provider, model)
    elif provider == "replay":
        rec = json.loads((REPLAY_DIR / f"{stage}.json").read_text(encoding="utf-8"))
        out = Completion(rec["text"], rec["input_tokens"], rec["output_tokens"], 0, "replay", rec["model"])
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}")
    out.seconds = round(time.perf_counter() - start, 2)
    if os.environ.get("RECORD_REPLAY") == "1" and provider != "replay":
        REPLAY_DIR.mkdir(exist_ok=True)
        (REPLAY_DIR / f"{stage}.json").write_text(
            json.dumps(
                {"model": f"{out.provider}:{out.model}", "text": out.text,
                 "input_tokens": out.input_tokens, "output_tokens": out.output_tokens},
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )
    return out
