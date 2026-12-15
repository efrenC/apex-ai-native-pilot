"""Fit-to-feature and fit-to-standard tests for the Plan Finder (TS-2, TS-3, TS-5)."""

import importlib
import json

import pytest


@pytest.fixture(autouse=True)
def isolated_log(tmp_path, monkeypatch):
    monkeypatch.setenv("PLAN_FINDER_LOG", str(tmp_path / "events.jsonl"))
    import plan_finder.events as events
    importlib.reload(events)
    import plan_finder.server as server
    importlib.reload(server)
    yield tmp_path / "events.jsonl"


def _server():
    import plan_finder.server as server
    return server


def test_fully_served_address_gets_all_three_plans():
    out = _server().check_availability("12 Maple Ave", "65801")
    assert out["status"] == "served"
    assert [p["plan_id"] for p in out["plans"]] == ["apex-300", "apex-500", "apex-gig"]


def test_partially_served_address_tops_out_at_500():
    out = _server().check_availability("88 River Rd", "43215")
    assert [p["plan_id"] for p in out["plans"]] == ["apex-300", "apex-500"]


def test_unserved_address_returns_not_served_and_logs_demand(isolated_log):
    out = _server().check_availability("7 Quarry Ln", "40999", channel="chatgpt")
    assert out["status"] == "not_served"
    events = [json.loads(line) for line in isolated_log.read_text().splitlines()]
    assert any(e["event"] == "unserved_demand" and e["zip"] == "40999" for e in events)


def test_unknown_address():
    assert _server().check_availability("1 Nowhere St", "00000")["status"] == "address_not_found"


def test_partial_street_does_not_match_a_real_address():
    assert _server().check_availability("12", "65801")["status"] == "address_not_found"


def test_unit_number_after_known_street_still_matches():
    assert _server().check_availability("12 Maple Ave Unit 2", "65801")["status"] == "served"


def test_family_of_four_working_from_home_gets_500():
    out = _server().recommend_plan("2201 Lakeview Dr", "43220", 4, ["work_from_home"])
    assert out["recommended_plan"]["plan_id"] == "apex-500"


def test_gamer_household_gets_gig_where_available():
    out = _server().recommend_plan("19 Harbor Way", "33602", 2, ["gaming"])
    assert out["recommended_plan"]["plan_id"] == "apex-gig"


def test_gamer_household_downgrades_where_gig_unavailable():
    out = _server().recommend_plan("5 Cedar Hill", "33647", 5, ["gaming"])
    assert out["recommended_plan"]["plan_id"] == "apex-500"
    assert "not available" in out["why"]


def test_promo_end_two_year_cost_is_correct():
    out = _server().recommend_plan("12 Maple Ave", "65801", 1, ["streaming"])
    plan = out["recommended_plan"]
    assert plan["plan_id"] == "apex-300"
    assert plan["two_year_cost"] == 40 * 12 + 65 * 12


def test_mobile_lines_priced_only_with_internet():
    out = _server().recommend_plan("12 Maple Ave", "65801", 3, ["streaming"], mobile_lines=2)
    assert out["mobile"]["monthly_total"] == 60
    assert out["monthly_total_during_promo"] == 55 + 60


def test_checkout_rejects_plan_not_available_at_address():
    out = _server().start_checkout("88 River Rd", "43215", "apex-gig")
    assert out["status"] == "plan_not_available"


def test_checkout_link_contains_no_raw_address():
    out = _server().start_checkout("12 Maple Ave", "65801", "apex-500", mobile_lines=1, channel="claude")
    assert out["status"] == "ok"
    assert "Maple" not in out["checkout_url"] and "65801" not in out["checkout_url"]


def test_every_price_carries_disclosure():
    out = _server().check_availability("12 Maple Ave", "65801")
    assert "12 months" in out["disclosure"]


def test_logs_never_contain_raw_street(isolated_log):
    _server().recommend_plan("450 Oak St Apt 3B", "65802", 2, ["streaming"])
    assert "Oak" not in isolated_log.read_text()


def test_insights_funnel(isolated_log):
    s = _server()
    s.check_availability("12 Maple Ave", "65801", channel="claude")
    s.recommend_plan("12 Maple Ave", "65801", 4, ["work_from_home"], mobile_lines=2, channel="claude")
    s.start_checkout("12 Maple Ave", "65801", "apex-500", 2, channel="claude")
    s.check_availability("7 Quarry Ln", "40999", channel="chatgpt")
    from plan_finder.events import read_events
    from plan_finder.insights import summarize
    report = summarize(read_events())
    assert report["checkout_handoffs"] == 1
    assert report["unique_addresses"] == 2
    assert report["mobile_attach_requests"] == 1
    assert report["unserved_demand_by_zip"] == {"40999": 1}
