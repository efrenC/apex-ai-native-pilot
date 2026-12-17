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
    with pytest.raises(StopRun, match="no replay recorded for this request"):
        pipeline.run(other, tmp_path)


def _fake_model(replies):
    """A stand-in model that returns the given replies in order."""
    from agents.llm import Completion

    def fake(stage, system, user, **kwargs):
        return Completion(replies.pop(0), 100, 100, 0.0, "fake", "claude-sonnet-5-5")
    return fake


def test_invalid_json_gets_one_repair(tmp_path, monkeypatch):
    test = {"name": "n", "given": "g", "when": "w", "then": "t"}
    story = {"id": "S1", "title": "T", "as_a": "a", "i_want": "b", "so_that": "c",
             "estimate_days": 1, "standards": [], "acceptance_tests": [test]}
    good = json.dumps({"epic": "E", "stories": [story]})
    review = json.dumps({"recommendation": "ready_for_human_approval", "summary": "ok", "checks": [],
                         "gaps_to_fix": [], "questions_for_human": []})
    monkeypatch.setattr(pipeline, "complete", _fake_model(["# PRD", '{"epic": "E", "stories": [', good, review]))
    metrics = pipeline.run(EXAMPLE, tmp_path)
    assert [s["stage"] for s in metrics["stages"]] == ["prd", "stories", "stories_repair", "review"]


def test_second_invalid_json_stops_the_run(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "complete", _fake_model(["# PRD", "{broken", "{still broken"]))
    with pytest.raises(StopRun, match="not valid JSON"):
        pipeline.run(EXAMPLE, tmp_path)


def test_provider_error_stops_the_run(tmp_path, monkeypatch):
    def broken(stage, system, user, **kwargs):
        raise RuntimeError("model not found")
    monkeypatch.setattr(pipeline, "complete", broken)
    with pytest.raises(StopRun, match="model call failed"):
        pipeline.run(EXAMPLE, tmp_path)


def test_story_text_reads_as_one_sentence():
    from agents.pipeline import render_stories
    data = {"epic": "E", "stories": [{
        "id": "S1", "title": "T", "estimate_days": 1, "standards": [],
        "as_a": "Bill payer", "i_want": "Advance notice.", "so_that": "I know when.",
        "acceptance_tests": [{"name": "n", "given": "An MCP client.", "when": "It calls.", "then": "It works."}]}]}
    text = render_stories(data)
    assert "As a bill payer, I want advance notice, so that I know when." in text
    assert "Given an MCP client; when it calls; then it works." in text


def test_recording_saves_one_folder_per_request_and_provider(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "REPLAY_ROOT", tmp_path / "replay")
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    monkeypatch.setenv("RECORD_REPLAY", "1")
    seen = []

    def fake(stage, system, user, replay_dir=None, **kwargs):
        seen.append(replay_dir)
        from agents.llm import Completion
        replies = {"prd": "# PRD", "stories": json.dumps({"epic": "E", "stories": []}),
                   "review": json.dumps({"recommendation": "needs_rework", "summary": "s", "checks": []})}
        return Completion(replies[stage], 1, 1, 0.0, "anthropic", "claude-sonnet-5-5")
    monkeypatch.setattr(pipeline, "complete", fake)
    pipeline.run(EXAMPLE, tmp_path / "out")
    folder = pipeline.replay_folder(EXAMPLE.read_text())
    assert seen[0] == folder / "anthropic"
    assert (folder / "request.md").exists()


def test_two_recordings_need_a_choice(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "REPLAY_ROOT", tmp_path)
    folder = pipeline.replay_folder(EXAMPLE.read_text())
    for name in ("anthropic", "openai"):
        (folder / name).mkdir(parents=True)
        (folder / name / "review.json").write_text("{}")
    (folder / "half-recorded").mkdir()  # a failed recording: ignored
    monkeypatch.delenv("REPLAY_FROM", raising=False)
    with pytest.raises(StopRun, match="REPLAY_FROM"):
        pipeline.replay_source(folder)
    monkeypatch.setenv("REPLAY_FROM", "openai")
    assert pipeline.replay_source(folder).name == "openai"


def test_empty_recording_folder_is_ignored(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "REPLAY_ROOT", tmp_path)
    folder = pipeline.replay_folder(EXAMPLE.read_text())
    (folder / "anthropic").mkdir(parents=True)  # left behind by a failed recording
    with pytest.raises(StopRun, match="no replay recorded"):
        pipeline.replay_source(folder)


def test_generated_tests_cannot_smuggle_code(tmp_path):
    """A story id or text crafted through a malicious request must never become executable code."""
    evil = "S1(): import os; os.system('echo pwned') #"
    stories = {"epic": "E", "stories": [{
        "id": evil, "title": "T'''); import os #", "acceptance_tests": [
            {"name": "x(): pass\nimport os", "given": "g\"\"\"", "when": "w", "then": "t"}]}]}
    out = tmp_path / "test_acceptance.py"
    write_acceptance_tests(stories, out)
    import ast
    tree = ast.parse(out.read_text())
    funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef)]
    imports = [n for n in tree.body if isinstance(n, ast.Import | ast.ImportFrom)]
    assert len(funcs) == 1 and len(imports) == 1  # only the file's own `import pytest`
    assert "system" not in [getattr(n, "attr", None) for n in ast.walk(funcs[0])]
