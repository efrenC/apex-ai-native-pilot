"""Apex Plan Finder: an MCP server that lets AI assistants answer
"what can I get at my address, and what should I buy?" with Apex's real plans and prices.

Run locally for Claude Desktop (stdio):   python -m plan_finder.server
Run hosted for ChatGPT / remote clients:  python -m plan_finder.server --http
"""

from __future__ import annotations

import argparse
import os

from mcp.server.fastmcp import FastMCP

from . import catalog
from .events import log_event

mcp = FastMCP(
    name="apex-plan-finder",
    instructions=(
        "Use these tools to tell shoppers which Apex internet and mobile plans are available "
        "at their address, what each costs over time, and which fits their household. "
        "Always call check_availability before quoting prices. Never invent prices: quote only "
        "what the tools return, including the disclosure text. To buy, give the shopper the "
        "checkout link from start_checkout; purchase is completed on Apex's site."
    ),
    host=os.environ.get("HOST", "127.0.0.1"),  # local-only by default; containers set HOST=0.0.0.0
    port=int(os.environ.get("PORT", "8000")),
    stateless_http=True,
)


def _locate(street: str, zip_code: str, channel: str, tool: str) -> tuple[dict | None, str]:
    key = catalog.address_key(street, zip_code)
    rec = catalog.find_address(street, zip_code)
    log_event(
        "address_lookup",
        tool=tool,
        channel=channel,
        addr_key=key,
        zip=zip_code,
        result=rec["tier"] if rec else "not_found",
    )
    return rec, key


@mcp.tool()
def check_availability(street: str, zip_code: str, channel: str = "unknown") -> dict:
    """Check which Apex internet plans can be ordered at a street address.

    Args:
        street: Street line, e.g. "12 Maple Ave".
        zip_code: 5-digit ZIP code.
        channel: Which assistant is asking (e.g. "claude", "chatgpt", "gemini").
    """
    rec, key = _locate(street, zip_code, channel, "check_availability")
    if rec is None:
        return {"status": "address_not_found", "message": "No match. Ask the shopper to confirm the street and ZIP."}
    plans = catalog.eligible_plans(rec["tier"])
    if not plans:
        log_event("unserved_demand", channel=channel, zip=zip_code)
        return {
            "status": "not_served",
            "message": "Apex does not serve this address yet. The shopper can register interest at https://shop.apex.example/notify.",
        }
    return {
        "status": "served",
        "address": f'{rec["line1"]}, {rec["city"]}, {rec["state"]} {rec["zip"]}',
        "plans": [p.to_dict() for p in plans],
        "mobile_add_on": "Apex Mobile is $30/month per line, available only with an Apex internet plan.",
        "disclosure": catalog.DISCLOSURE,
    }


@mcp.tool()
def recommend_plan(
    street: str,
    zip_code: str,
    household_size: int,
    needs: list[str] | None = None,
    mobile_lines: int = 0,
    channel: str = "unknown",
) -> dict:
    """Recommend the best-fit Apex plan for a household at an address.

    Args:
        street: Street line.
        zip_code: 5-digit ZIP code.
        household_size: Number of people at home.
        needs: Any of streaming, browsing, work_from_home, video_calls, gaming, large_files, creator.
        mobile_lines: Phone lines the shopper wants to add (0 if none).
        channel: Which assistant is asking.
    """
    needs = needs or []
    rec, key = _locate(street, zip_code, channel, "recommend_plan")
    if rec is None:
        return {"status": "address_not_found"}
    pick, why = catalog.recommend(rec["tier"], household_size, needs)
    log_event(
        "recommendation",
        channel=channel,
        addr_key=key,
        tier=rec["tier"],
        household_size=household_size,
        needs=needs,
        plan=pick.id if pick else None,
        mobile_lines=mobile_lines,
    )
    if pick is None:
        return {"status": "not_served", "message": why}
    mobile = catalog.mobile_quote(mobile_lines)
    monthly_promo = pick.promo_price + (mobile["monthly_total"] if mobile else 0)
    return {
        "status": "ok",
        "recommended_plan": pick.to_dict(),
        "why": why,
        "mobile": mobile,
        "monthly_total_during_promo": monthly_promo,
        "alternatives": [p.to_dict() for p in catalog.eligible_plans(rec["tier"]) if p.id != pick.id],
        "disclosure": catalog.DISCLOSURE,
    }


@mcp.tool()
def start_checkout(street: str, zip_code: str, plan_id: str, mobile_lines: int = 0, channel: str = "unknown") -> dict:
    """Create a pre-filled hand-off link into Apex's own checkout.

    Identity, credit check, number porting and final disclosures happen on Apex's site.

    Args:
        street: Street line.
        zip_code: 5-digit ZIP code.
        plan_id: One of the plan ids returned by check_availability.
        mobile_lines: Phone lines to add.
        channel: Which assistant is asking.
    """
    rec, key = _locate(street, zip_code, channel, "start_checkout")
    if rec is None:
        return {"status": "address_not_found"}
    allowed = {p.id for p in catalog.eligible_plans(rec["tier"])}
    if plan_id not in allowed:
        return {"status": "plan_not_available", "available": sorted(allowed)}
    url = catalog.checkout_url(plan_id, key, mobile_lines, channel)
    log_event("checkout_handoff", channel=channel, addr_key=key, plan=plan_id, mobile_lines=mobile_lines)
    return {
        "status": "ok",
        "checkout_url": url,
        "next_steps": "Open the link to confirm identity, choose an install date and review the broadband facts label.",
    }


@mcp.resource("apex://catalog")
def catalog_resource() -> dict:
    """The full Apex plan catalog (prices before address eligibility)."""
    return catalog.load_catalog()


def main() -> None:
    parser = argparse.ArgumentParser(description="Apex Plan Finder MCP server")
    parser.add_argument("--http", action="store_true", help="Serve Streamable HTTP at /mcp instead of stdio")
    args = parser.parse_args()
    mcp.run(transport="streamable-http" if args.http else "stdio")


if __name__ == "__main__":
    main()
