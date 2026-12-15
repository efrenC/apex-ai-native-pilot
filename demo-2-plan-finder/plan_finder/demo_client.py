"""Scripted shopper walkthrough over real MCP (backup for the live demo).

Starts the Plan Finder over stdio, or connects to a hosted one, and plays
four shoppers through it. Then prints what Apex learned.

Usage:
    python -m plan_finder.demo_client                       # local stdio
    python -m plan_finder.demo_client --url https://host/mcp # hosted
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamablehttp_client

SHOPPERS = [
    ("Family of four, both parents work from home", "claude",
     [("recommend_plan", {"street": "2201 Lakeview Dr", "zip_code": "43220", "household_size": 4,
                          "needs": ["work_from_home", "video_calls"], "mobile_lines": 2}),
      ("start_checkout", {"street": "2201 Lakeview Dr", "zip_code": "43220", "plan_id": "apex-500",
                          "mobile_lines": 2})]),
    ("Gamer roommates where Gig is not offered", "chatgpt",
     [("recommend_plan", {"street": "5 Cedar Hill", "zip_code": "33647", "household_size": 5, "needs": ["gaming"]})]),
    ("Single streamer comparing options", "gemini",
     [("check_availability", {"street": "12 Maple Ave", "zip_code": "65801"})]),
    ("Rural household outside the footprint", "chatgpt",
     [("check_availability", {"street": "7 Quarry Ln", "zip_code": "40999"})]),
]


async def play(session: ClientSession) -> None:
    tools = await session.list_tools()
    print("Tools exposed to AI assistants:", ", ".join(t.name for t in tools.tools), "\n")
    for title, channel, calls in SHOPPERS:
        print(f"=== {title}  (via {channel})")
        for name, args in calls:
            result = await session.call_tool(name, {**args, "channel": channel})
            payload = json.loads(result.content[0].text)
            print(f"-> {name}: {json.dumps(payload, indent=2)[:900]}\n")


async def main_async(url: str | None) -> None:
    if url:
        async with streamablehttp_client(url) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                await play(session)
    else:
        params = StdioServerParameters(command=sys.executable, args=["-m", "plan_finder.server"])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                await play(session)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", help="Hosted MCP endpoint, e.g. https://example.com/mcp")
    asyncio.run(main_async(parser.parse_args().url))
    from .insights import main as insights_main
    print()
    insights_main()


if __name__ == "__main__":
    main()
