# Demo 2: Apex Plan Finder

**The launch:** AI shopping assistants can't quote Apex because plans and prices depend on the address. Plan Finder is an MCP server that gives any assistant a safe, governed way to answer "what can I get at my address, and what should I buy?", then hands the shopper to Apex's own checkout. Every query is logged so Apex learns how AI shoppers decide.

## Tools exposed to assistants

| Tool | What it does |
| --- | --- |
| `check_availability(street, zip_code)` | Plans orderable at the address, with promo and regular prices and disclosure |
| `recommend_plan(street, zip_code, household_size, needs, mobile_lines)` | Best-fit plan, why, alternatives, mobile add-on pricing |
| `start_checkout(street, zip_code, plan_id, mobile_lines)` | Pre-filled hand-off link into Apex checkout (no PII in the URL) |
| resource `apex://catalog` | Full plan catalog |

## What's real and what's imagined

| Part | Status |
| --- | --- |
| MCP server, rules, pricing math, disclosures, event log, insights report, 16 tests | **Real** |
| Works in Claude Desktop (stdio) and over HTTPS for ChatGPT / remote clients | **Real** |
| Plans and prices | **Real for the demo**: the case's Demo Data Kit |
| Serviceability for 8 sample addresses | **Imagined**: replaced by a read-only adapter to Apex's system of record in the pilot |
| Checkout URL `shop.apex.example` | **Imagined**: Apex's existing checkout in the pilot |

## Run it

```bash
cd demo-2-plan-finder
pip install -e ".[dev]"
python -m pytest -q                     # 16 tests
python -m plan_finder.demo_client       # scripted shoppers over real MCP, then the insights report
python -m plan_finder.insights          # what AI shoppers told us
```

### Claude Desktop with a local config (only if your app version loads local servers)

Add to `%APPDATA%\Claude\claude_desktop_config.json` (Windows) and restart Claude Desktop:

```json
{
  "mcpServers": {
    "apex-plan-finder": {
      "command": "python",
      "args": ["-m", "plan_finder.server"],
      "cwd": "C:\\path\\to\\apex-ai-native-pilot\\demo-2-plan-finder"
    }
  }
}
```

Then ask: *"We're a family of four, both of us work from home, at 2201 Lakeview Dr, 43220. What internet should we get, and can we add two phone lines?"*

### Hosted, for Claude and ChatGPT (the live demo)

```bash
python -m plan_finder.server --http      # serves http://127.0.0.1:8000/mcp
cloudflared tunnel --url http://127.0.0.1:8000 --http-host-header 127.0.0.1:8000
```

The server only accepts requests addressed to itself (DNS-rebinding protection), so the tunnel must present the local address: that's what `--http-host-header` does. Without it, every request through the tunnel gets HTTP 421. The quick tunnel prints a new `https://….trycloudflare.com` address each time it starts; the connector URL is that address plus `/mcp`.

- **Claude:** Customize › Connectors › add a custom connector with the `https://…/mcp` URL.
- **ChatGPT (web):** chatgpt.com/plugins › **+** › Add custom MCP server, with the same URL. Worked on a free account in rehearsal.

For a stable address, deploy the Dockerfile instead.

### Try these addresses

| Address | ZIP | Availability |
| --- | --- | --- |
| 12 Maple Ave | 65801 | All plans |
| 2201 Lakeview Dr | 43220 | All plans |
| 88 River Rd | 43215 | Up to Apex 500 |
| 5 Cedar Hill | 33647 | Up to Apex 500 |
| 7 Quarry Ln | 40999 | Not served (demand logged) |

## How the code works

```
plan_finder/
  catalog.py      Business rules only: plans, address matching, recommendation, pricing, checkout link. No MCP here.
  server.py       The MCP layer: three tools + one resource. Each tool looks up the address, calls catalog, logs an event.
  events.py       Append-only JSON-lines event log. Addresses are hashed before logging (SD-1).
  insights.py     Turns the event log into "what AI shoppers told us" (funnel, needs, unserved demand).
  demo_client.py  A real MCP client that plays four shoppers through the server (backup for the live demo).
tests/            16 tests: one per acceptance criterion, plus standards checks (no PII in logs or URLs).
```

Why it is split this way: the rules in `catalog.py` are the part Apex must trust, so they have no dependency on MCP or any model ([ADR 0004](../docs/adr/0004-prices-from-systems-of-record.md)). `server.py` is a thin adapter that could be swapped for REST or a future protocol ([ADR 0002](../docs/adr/0002-mcp-for-ai-assistants.md)).

### Changes the panel might ask for, and where to make them

| Ask | Where | Size |
| --- | --- | --- |
| Add or reprice a plan | `data/plans.json` (and `availability_tiers`) | Data only |
| Change who gets which plan | `NEED_TO_MIN_TIER` and `recommend()` in `catalog.py` | A few lines + a test |
| Add a new need, e.g. "smart_home" | `NEED_TO_MIN_TIER` in `catalog.py`; mention it in the `recommend_plan` docstring | 2 lines + a test |
| Add a bundle discount for mobile lines | `mobile_quote()` in `catalog.py` | Small + tests |
| New tool, e.g. `compare_plans` | New `@mcp.tool()` function in `server.py` calling `catalog` | Small |
| Rate limiting / agent identification (SD-2) | Middleware in front of the HTTP transport | Medium; flagged as a gap by the Demo 1 review |
