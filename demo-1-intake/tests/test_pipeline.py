"""Fit-to-standard tests for the intake pipeline itself (TS-1)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from agents import pipeline
from agents.pipeline import StopRun, cost_usd, extract_json
from agents.testgen import write_acceptance_tests

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "request-ai-shopping.md"


def test_extract_json_from_fenced_block():
    assert extract_json('Here you go:\n```json\n{"a": 1}\n```', "stories") == {"a": 1}


def test_extract_json_from_bare_reply():
    assert extract_json('noise {"a": {"b": 2}} noise', "stories") == {"a": {"b": 2}}


def test_unparsable_output_stops_the_run():
    with pytest.raises(StopRun):
        extract_json("I could not do that.", "stories")


def test_cost_uses_model_rate_or_default():
    assert cost_usd("claude-sonnet-5-5", 1_000_000, 0) == 3.0
    assert cost_usd("unknown-model", 0, 1_000_000) == 15.0


def test_testgen_writes_one_test_per_acceptance_test(tmp_path):
    stories = {"epic": "E", "stories": [{
        "id": "S1", "title": "T", "acceptance_tests": [
            {"name": "first case", "given": "g", "when": "w", "then": "t"},
            {"name": "second-case!", "given": "g", "when": "w", "then": "t"},
        ]}]}
    out = tmp_path / "test_acceptance.py"
    assert write_acceptance_tests(stories, out) == 2
    text = out.read_text()
    assert "def test_s1_first_case" in text and "def test_s1_second_case" in text
    compile(text, str(out), "exec")  # generated code is valid Python


def test_replay_run_produces_a_complete_ready_package(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "replay")
    metrics = pipeline.run(EXAMPLE, tmp_path)
    for name in ["prd.md", "stories.json", "stories.md", "test_acceptance.py",
                 "standards-review.md", "run-metrics.json"]:
        assert (tmp_path / name).exists(), name
    assert metrics["human_decision"] == "pending"  # agents never approve (AG-4)
    assert json.loads((tmp_path / "run-metrics.json").read_text())["acceptance_tests"] == 12


def test_budget_stop(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "replay")
    monkeypatch.setattr(pipeline, "RUN_BUDGET_USD", 0.01)
    with pytest.raises(StopRun):
        pipeline.run(EXAMPLE, tmp_path)


def test_generated_acceptance_suite_runs(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "replay")
    pipeline.run(EXAMPLE, tmp_path)
    result = subprocess.run([sys.executable, "-m", "pytest", "-q", str(tmp_path / "test_acceptance.py")],
                            capture_output=True, text=True)
    assert "12 xfailed" in result.stdout


def test_replay_refuses_a_different_request(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "replay")
    other = Path(__file__).resolve().parents[1] / "examples" / "request-billing-faq.md"
    with pytest.raises(StopRun, match="different request"):
        pipeline.run(other, tmp_path)
