"""Agentic intake: raw request -> PRD -> stories + acceptance tests -> standards review.

Agents draft; people decide. The output is a "ready package" that a human approves
in a pull request. No agent marks anything ready (AG-4, Definition of Ready item 5).

Stages
    1. Intake Analyst agent  -> prd.md
    2. Story Writer agent    -> stories.json, stories.md
    3. Test generator (code) -> test_acceptance.py
    4. Standards Reviewer    -> standards-review.md
    Every stage's model, tokens, seconds and cost go to run-metrics.json (OB-1).

Usage:
    LLM_PROVIDER=replay    python -m agents.pipeline examples/request-ai-shopping.md --out ../specs/demo
    LLM_PROVIDER=anthropic python -m agents.pipeline <request.md> --out <dir>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path

from .llm import Completion, complete, provider_name
from .testgen import write_acceptance_tests

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = Path(__file__).resolve().parents[1] / "prompts"
PRICING = json.loads((Path(__file__).resolve().parent / "pricing.json").read_text(encoding="utf-8"))
RUN_BUDGET_USD = float(os.environ.get("MAX_RUN_COST_USD", "1.0"))  # OB-4


class StopRun(RuntimeError):
    """Raised when an automatic stop (AG-8) fires. A human must look before rerunning."""


# ---------- helpers ----------

def load_standards() -> str:
    """All codified standards, concatenated, so every agent works to the same rules."""
    files = sorted((ROOT / "standards").glob("*.md"))
    return "\n\n".join(f"<<< {f.name} >>>\n{f.read_text(encoding='utf-8')}" for f in files)


def extract_json(text: str, stage: str) -> dict:
    """Pull the JSON object out of a model reply, or stop the run if there isn't one."""
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    raw = fenced.group(1) if fenced else text[text.find("{"): text.rfind("}") + 1]
    try:
        return json.loads(raw)
    except json.JSONDecodeError as err:
        raise StopRun(f"{stage}: model output is not valid JSON ({err}); needs a human look") from err


REPAIR_PROMPT = (
    "You repair JSON. You receive text that should be one JSON object and the parser error. "
    "Return ONLY the corrected JSON object with the same content. "
    "Inside string values, use single quotes, never double quotes."
)


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Dollar cost of one call, using the rates in pricing.json (placeholders until contracted)."""
    table = PRICING["per_million_tokens"]
    rates = table.get(model.split(":")[-1], table["default"])
    return round(input_tokens / 1e6 * rates["input"] + output_tokens / 1e6 * rates["output"], 4)


# ---------- rendering ----------

def clause(text: str) -> str:
    """Turn a model-written sentence into a clause: no trailing period, lower-case first word
    unless it's an acronym (MCP) or the word I."""
    text = text.strip().rstrip(".").strip()
    if len(text) > 1 and text[0].isupper() and text[1].islower():
        text = text[0].lower() + text[1:]
    return text


def render_stories(data: dict) -> str:
    """Stories as readable Markdown for the human approver."""
    lines = [f"# Stories: {data['epic']}", ""]
    for s in data["stories"]:
        lines += [
            f"## {s['id']}: {s['title']}  ({s['estimate_days']}d)",
            f"As a {clause(s['as_a'])}, I want {clause(s['i_want'])}, so that {clause(s['so_that'])}.",
            f"Standards: {', '.join(s['standards'])}",
            "",
        ]
        for t in s["acceptance_tests"]:
            lines.append(f"- **{t['name']}**: Given {clause(t['given'])}; when {clause(t['when'])}; "
                         f"then {clause(t['then'])}.")
        lines.append("")
    return "\n".join(lines)


def render_review(data: dict) -> str:
    """The reviewer agent's rule-by-rule findings as Markdown."""
    lines = [
        "# Standards review (agent)",
        "",
        f"**Recommendation:** `{data['recommendation']}` (a human makes the final call)",
        "",
        data["summary"],
        "",
        "| Rule | Status | Note |",
        "| --- | --- | --- |",
        *[f"| {c['rule']} | {c['status']} | {c['note']} |" for c in data["checks"]],
    ]
    if data.get("gaps_to_fix"):
        lines += ["", "## Gaps to fix", *[f"- {g}" for g in data["gaps_to_fix"]]]
    if data.get("questions_for_human"):
        lines += ["", "## Questions for the human approver", *[f"- {q}" for q in data["questions_for_human"]]]
    return "\n".join(lines) + "\n"


def same_text(text: str) -> str:
    """Compare requests ignoring line endings and extra spaces."""
    return " ".join(text.split())


REPLAY_ROOT = Path(__file__).resolve().parents[1] / "replay"


def replay_folder(request: str) -> Path:
    """One folder per request: a readable name from its first line plus a short hash of the whole text.

    The same request always maps to the same folder, so replay can never answer a different one (AG-8).
    """
    title = re.search(r"^\s*(?:#+\s*|\**subject:\**\s*)(.+)$", request, re.I | re.M)
    name = title.group(1) if title else next((line for line in request.splitlines() if line.strip()), "")
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or "request"
    digest = hashlib.sha256(same_text(request).encode("utf-8")).hexdigest()[:8]
    return REPLAY_ROOT / f"{slug}-{digest}"


def replay_source(folder: Path) -> Path:
    """Which recording to replay: REPLAY_FROM (anthropic or openai) if set, otherwise the only one there."""
    wanted = os.environ.get("REPLAY_FROM")
    # only complete recordings count: a failed recording can leave an empty folder behind
    recorded = sorted(p for p in folder.glob("*") if (p / "review.json").exists()) if folder.exists() else []
    if wanted:
        recorded = [p for p in recorded if p.name == wanted]
    if not recorded:
        raise StopRun("no replay recorded for this request; set LLM_PROVIDER to anthropic or openai "
                      "to run the agents, or record one with RECORD_REPLAY=1")
    if len(recorded) > 1:
        names = ", ".join(p.name for p in recorded)
        raise StopRun(f"several recordings for this request ({names}); choose one with REPLAY_FROM")
    return recorded[0]


# ---------- the pipeline ----------

class Run:
    """One intake run: calls the agents in order and keeps the metrics."""

    def __init__(self, request: str, out_dir: Path):
        self.request = request
        self.out = out_dir
        self.standards = load_standards()
        self.stages: list[dict] = []
        self.replay_dir: Path | None = None
        out_dir.mkdir(parents=True, exist_ok=True)

    def agent(self, stage: str, prompt_file: str, user_message: str) -> str:
        """Call one agent using its prompt file."""
        return self.call(stage, (PROMPTS / prompt_file).read_text(encoding="utf-8"), user_message)

    def call(self, stage: str, system: str, user_message: str) -> str:
        """Call the model, record metrics, and enforce the run budget (OB-4, AG-8)."""
        try:
            res: Completion = complete(stage, system, user_message, replay_dir=self.replay_dir)
        except Exception as err:  # provider errors: bad key, unknown model, quota, network
            raise StopRun(f"{stage}: model call failed ({type(err).__name__}: {str(err)[:300]})") from err
        cost = cost_usd(res.model, res.input_tokens, res.output_tokens)
        self.stages.append({
            "stage": stage, "model": f"{res.provider}:{res.model}", "seconds": res.seconds,
            "input_tokens": res.input_tokens, "output_tokens": res.output_tokens, "cost_usd": cost,
        })
        print(f"  [{stage}] {res.provider}:{res.model}  {res.seconds}s  "
              f"{res.input_tokens}+{res.output_tokens} tokens  ${cost}")
        if self.total_cost() > RUN_BUDGET_USD:
            raise StopRun(f"run cost ${self.total_cost()} exceeded budget ${RUN_BUDGET_USD}")
        return res.text

    def agent_json(self, stage: str, prompt_file: str, user_message: str) -> dict:
        """Call an agent that must return JSON. One repair attempt, then stop (AG-8)."""
        text = self.agent(stage, prompt_file, user_message)
        try:
            return extract_json(text, stage)
        except StopRun as first_error:
            print(f"  [{stage}] output was not valid JSON; one repair attempt")
            repaired = self.call(f"{stage}_repair", REPAIR_PROMPT, f"ERROR: {first_error}\n\nTEXT:\n{text}")
            return extract_json(repaired, stage)

    def total_cost(self) -> float:
        return round(sum(s["cost_usd"] for s in self.stages), 4)

    def write(self, name: str, text: str) -> None:
        (self.out / name).write_text(text.rstrip("\n") + "\n", encoding="utf-8")  # one final newline

    def choose_replay_dir(self) -> None:
        """Pick where recorded outputs are read from (replay) or saved to (RECORD_REPLAY=1)."""
        folder = replay_folder(self.request)
        if provider_name() == "replay":
            self.replay_dir = replay_source(folder)
            print(f"  replaying {self.replay_dir.relative_to(REPLAY_ROOT)}")
        elif os.environ.get("RECORD_REPLAY") == "1":
            self.replay_dir = folder / provider_name()
            self.replay_dir.mkdir(parents=True, exist_ok=True)
            (folder / "request.md").write_text(self.request.rstrip("\n") + "\n", encoding="utf-8")
            print(f"  recording to replay/{self.replay_dir.relative_to(REPLAY_ROOT)}")

    def execute(self) -> dict:
        print(f"Intake pipeline ({provider_name()}, budget ${RUN_BUDGET_USD})")
        self.choose_replay_dir()

        prd = self.agent("prd", "1_prd.md", f"STANDARDS:\n{self.standards}\n\nREQUEST:\n{self.request}")
        self.write("prd.md", prd)

        stories = self.agent_json("stories", "2_stories.md", f"STANDARDS:\n{self.standards}\n\nPRD:\n{prd}")
        self.write("stories.json", json.dumps(stories, indent=2))
        self.write("stories.md", render_stories(stories))
        n_tests = write_acceptance_tests(stories, self.out / "test_acceptance.py")

        review = self.agent_json(
            "review", "3_review.md",
            f"STANDARDS:\n{self.standards}\n\nPRD:\n{prd}\n\nSTORIES:\n{json.dumps(stories, indent=2)}",
        )
        self.write("standards-review.md", render_review(review))

        metrics = {
            "provider": provider_name(),
            "stages": self.stages,
            "agent_seconds_total": round(sum(s["seconds"] for s in self.stages), 2),
            "tokens_total": sum(s["input_tokens"] + s["output_tokens"] for s in self.stages),
            "cost_usd_total": self.total_cost(),
            "budget_usd": RUN_BUDGET_USD,
            "stories": len(stories["stories"]),
            "acceptance_tests": n_tests,
            "story_points_days": sum(s["estimate_days"] for s in stories["stories"]),
            "review_recommendation": review["recommendation"],
            "gaps": len(review.get("gaps_to_fix", [])),
            "human_decision": "pending",
            "baseline_assumption": PRICING["baseline_assumption"],
        }
        self.write("run-metrics.json", json.dumps(metrics, indent=2))
        print(
            f"\nReady package: {metrics['stories']} stories, {n_tests} acceptance tests, "
            f"{metrics['gaps']} gaps flagged, ${metrics['cost_usd_total']} in tokens, "
            f"{metrics['agent_seconds_total']}s of agent time. Review: {review['recommendation']}."
        )
        return metrics


def run(request_path: Path, out_dir: Path) -> dict:
    """Run the intake pipeline on one request file."""
    return Run(request_path.read_text(encoding="utf-8"), out_dir).execute()


def main() -> None:
    parser = argparse.ArgumentParser(description="Agentic intake pipeline")
    parser.add_argument("request", type=Path, help="Markdown file with the raw business request")
    parser.add_argument("--out", type=Path, required=True, help="Folder for the ready package")
    args = parser.parse_args()
    try:
        run(args.request, args.out)
    except StopRun as stop:
        raise SystemExit(f"STOPPED (AG-8): {stop}") from None


if __name__ == "__main__":
    main()
