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
| MCP server, rules, pricing math, disclosures, event log, insights report, 14 tests | **Real** |
| Works in Claude Desktop (stdio) and over HTTPS for ChatGPT / remote clients | **Real** |
| Plans and prices | **Real for the demo**: the case's Demo Data Kit |
| Serviceability for 8 sample addresses | **Imagined**: replaced by a read-only adapter to Apex's system of record in the pilot |
| Checkout URL `shop.apex.example` | **Imagined**: Apex's existing checkout in the pilot |

## Run it

```bash
cd demo-2-plan-finder
pip install -e ".[dev]"
python -m pytest -q                     # 14 tests
python -m plan_finder.demo_client       # scripted shoppers over real MCP, then the insights report
python -m plan_finder.insights          # what AI shoppers told us
```

### Claude Desktop (primary live demo)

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

### Hosted for ChatGPT (backup / second surface)

```bash
python -m plan_finder.server --http      # serves http://localhost:8000/mcp
cloudflared tunnel --url http://localhost:8000   # quick public HTTPS URL, or deploy the Dockerfile
```

In ChatGPT: **Settings → Apps & Connectors → Advanced → Developer mode**, then add a connector with the `https://…/mcp` URL.

### Try these addresses

| Address | ZIP | Availability |
| --- | --- | --- |
| 12 Maple Ave | 65801 | All plans |
| 2201 Lakeview Dr | 43220 | All plans |
| 88 River Rd | 43215 | Up to Apex 500 |
| 5 Cedar Hill | 33647 | Up to Apex 500 |
| 7 Quarry Ln | 40999 | Not served (demand logged) |
