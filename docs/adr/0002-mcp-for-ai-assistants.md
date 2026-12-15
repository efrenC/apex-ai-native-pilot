# 0002: Expose Plan Finder to AI assistants through MCP

**Status:** Accepted

## Context
Shoppers ask ChatGPT, Claude and Gemini which provider to choose. Those assistants need a structured, trustworthy way to ask Apex "what is available at this address and what does it cost?"

## Decision
Build Plan Finder as a Model Context Protocol (MCP) server with typed tools (`check_availability`, `recommend_plan`, `start_checkout`). It runs over stdio for desktop assistants and over Streamable HTTP for hosted ones.

## Alternatives considered
- **REST API only.** Still needed (AP-1) and easy to add, but assistants would need custom integration code for each one.
- **Publish prices on web pages for AI to read.** Assistants can't apply address eligibility from a page, so they would keep misquoting.
- **Wait for a telecom-specific commerce standard.** None covers address-based service yet; waiting cedes the ground.

## Consequences
- One server works across several assistants.
- Tool descriptions are part of the product; they are written for the model that reads them.
- MCP is still evolving; the SDK version is pinned and the business rules live outside the MCP layer (`catalog.py`) so they survive protocol changes.

## We would revisit this if
A major assistant drops MCP support, or a telecom commerce standard emerges that covers serviceability.
