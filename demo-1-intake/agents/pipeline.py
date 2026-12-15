"""Agentic intake: raw request -> PRD -> stories + acceptance tests -> standards review.

Agents draft; people decide. The output is a "ready package" that a human approves
in a pull request. Nothing is marked ready by an agent (Definition of Ready, item 5).

Usage:
    python -m agents.pipeline examples/request-ai-shopping.md --out ../specs/ai-shopping
    LLM_PROVIDER=anthropic python -m agents.pipeline <request.md> --out <dir>
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from .llm import complete, provider_name
from .testgen import write_acceptance_tests

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = Path(__file__).resolve().parents[1] / "prompts"
PRICING = json.loads((Path(__file__).resolve().parent / "pricing.json").read_text(encoding="utf-8"))


def load_standards() -> str:
    parts = []
    for f in sorted((ROOT / "standards").glob("*.md")):
        parts.append(f"<<< {f.name} >>>\n{f.read_text(encoding='utf-8')}")
    return "\n\n".join(parts)


def extract_json(text: str) -> dict:
    """Pull the first JSON object out of a model reply."""
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    raw = fenced.group(1) if fenced else text[text.find("{"): text.rfind("}") + 1]
    return json.loads(raw)


def cost_usd(model: str, tin: int, tout: int) -> float:
    rates = PRICING["per_million_tokens"].get(model.split(":")[-1], PRICING["per_million_tokens"]["default"])
    return round(tin / 1e6 * rates["input"] + tout / 1e6 * rates["output"], 4)


def render_stories(data: dict) -> str:
    lines = [f"# Stories: {data['epic']}", ""]
    for s in data["stories"]:
        lines += [
            f"## {s['id']}: {s['title']}  ({s['estimate_days']}d)",
            f"As a {s['as_a']}, I want {s['i_want']}, so that {s['so_that']}.",
            f"Standards: {', '.join(s['standards'])}",
            "",
        ]
        for t in s["acceptance_tests"]:
            lines.append(f"- **{t['name']}**: Given {t['given']}; when {t['when']}; then {t['then']}.")
        lines.append("")
    return "\n".join(lines)


def render_review(data: dict) -> str:
    lines = [
        "# Standards review (agent)",
        "",
        f"**Recommendation:** `{data['recommendation']}` (a human makes the final call)",
        "",
        data["summary"],
        "",
        "| Rule | Status | Note |",
        "| --- | --- | --- |",
    ]
    lines += [f"| {c['rule']} | {c['status']} | {c['note']} |" for c in data["checks"]]
    if data.get("gaps_to_fix"):
        lines += ["", "## Gaps to fix", *[f"- {g}" for g in data["gaps_to_fix"]]]
    if data.get("questions_for_human"):
        lines += ["", "## Questions for the human approver", *[f"- {q}" for q in data["questions_for_human"]]]
    return "\n".join(lines) + "\n"


def run(request_path: Path, out_dir: Path) -> dict:
    request = request_path.read_text(encoding="utf-8")
    standards = load_standards()
    out_dir.mkdir(parents=True, exist_ok=True)
    stages = []

    def step(stage: str, prompt_file: str, user: str):
        res = complete(stage, (PROMPTS / prompt_file).read_text(encoding="utf-8"), user)
        stages.append({
            "stage": stage, "model": f"{res.provider}:{res.model}", "seconds": res.seconds,
            "input_tokens": res.input_tokens, "output_tokens": res.output_tokens,
            "cost_usd": cost_usd(res.model, res.input_tokens, res.output_tokens),
        })
        print(f"  [{stage}] {res.provider}:{res.model}  {res.seconds}s  {res.input_tokens}+{res.output_tokens} tokens")
        return res.text

    print(f"Intake pipeline ({provider_name()})")
    prd = step("prd", "1_prd.md", f"STANDARDS:\n{standards}\n\nREQUEST:\n{request}")
    (out_dir / "prd.md").write_text(prd, encoding="utf-8")

    stories = extract_json(step("stories", "2_stories.md", f"STANDARDS:\n{standards}\n\nPRD:\n{prd}"))
    (out_dir / "stories.json").write_text(json.dumps(stories, indent=2), encoding="utf-8")
    (out_dir / "stories.md").write_text(render_stories(stories), encoding="utf-8")
    n_tests = write_acceptance_tests(stories, out_dir / "test_acceptance.py")

    review = extract_json(step(
        "review", "3_review.md",
        f"STANDARDS:\n{standards}\n\nPRD:\n{prd}\n\nSTORIES:\n{json.dumps(stories, indent=2)}",
    ))
    (out_dir / "standards-review.md").write_text(render_review(review), encoding="utf-8")

    metrics = {
        "provider": provider_name(),
        "stages": stages,
        "agent_seconds_total": round(sum(s["seconds"] for s in stages), 2),
        "tokens_total": sum(s["input_tokens"] + s["output_tokens"] for s in stages),
        "cost_usd_total": round(sum(s["cost_usd"] for s in stages), 4),
        "stories": len(stories["stories"]),
        "acceptance_tests": n_tests,
        "story_points_days": sum(s["estimate_days"] for s in stories["stories"]),
        "review_recommendation": review["recommendation"],
        "gaps": len(review.get("gaps_to_fix", [])),
        "human_decision": "pending",
        "baseline_assumption": PRICING["baseline_assumption"],
    }
    (out_dir / "run-metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(
        f"\nReady package: {metrics['stories']} stories, {n_tests} acceptance tests, "
        f"{metrics['gaps']} gaps flagged, ${metrics['cost_usd_total']} in tokens, "
        f"{metrics['agent_seconds_total']}s of agent time. Review: {review['recommendation']}."
    )
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("request", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    run(args.request, args.out)


if __name__ == "__main__":
    main()
