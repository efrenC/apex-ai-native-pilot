"""What Apex learns from AI-assisted shoppers: summarize the Plan Finder event log.

Usage: python -m plan_finder.insights
"""

from __future__ import annotations

from collections import Counter

from .events import read_events


def summarize(events: list[dict]) -> dict:
    """Funnel and demand signals from raw events."""
    lookups = [e for e in events if e["event"] == "address_lookup"]
    recs = [e for e in events if e["event"] == "recommendation"]
    handoffs = [e for e in events if e["event"] == "checkout_handoff"]
    unique_addresses = {e["addr_key"] for e in lookups}
    return {
        "address_lookups": len(lookups),
        "unique_addresses": len(unique_addresses),
        "recommendations": len(recs),
        "checkout_handoffs": len(handoffs),
        "lookup_to_handoff_rate": round(len(handoffs) / len(unique_addresses), 3) if unique_addresses else 0.0,
        "by_channel": dict(Counter(e.get("channel", "unknown") for e in lookups)),
        "availability_results": dict(Counter(e["result"] for e in lookups)),
        "plans_recommended": dict(Counter(e["plan"] for e in recs if e.get("plan"))),
        "needs_mentioned": dict(Counter(n for e in recs for n in e.get("needs", []))),
        "mobile_attach_requests": sum(1 for e in recs if e.get("mobile_lines", 0) > 0),
        "unserved_demand_by_zip": dict(Counter(e["zip"] for e in events if e["event"] == "unserved_demand")),
    }


def main() -> None:
    report = summarize(read_events())
    width = max(len(k) for k in report)
    print("Apex Plan Finder: what AI shoppers told us\n")
    for key, value in report.items():
        print(f"{key.ljust(width)}  {value}")


if __name__ == "__main__":
    main()
