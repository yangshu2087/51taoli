---
name: 51taoli-arbitrage-mcp
description: Read-only cross-exchange crypto & TradFi/RWA arbitrage spreads, native-interval funding rates, and risk summaries across 47 exchanges (45 perp / 31 spot) via 51taoli's zero-key Remote MCP.
version: "2.1.0"
license: MIT
homepage: https://51taoli.com/en/mcp-api/
mcp_endpoint: https://mcp.51taoli.com/mcp
---

# 51taoli Arbitrage Intelligence Skill (`SKILL.md`)

Use this skill whenever the user asks about cross-exchange crypto or TradFi/RWA spreads, funding-rate arbitrage (1h/2h/4h/8h native intervals), fee payback hours, or exchange coverage across **47 exchanges (45 perpetual / 31 spot; 42 self-hosted Trader import eligible, 5 observation-only)**.

## Quick Connection (Zero API Key)
- **Remote Streamable HTTP MCP (Free, 5 tools):** `https://mcp.51taoli.com/mcp`
- **Claude Code:** `claude mcp add --transport http taoli https://mcp.51taoli.com/mcp`
- **Codex CLI:** `codex mcp add taoli --url https://mcp.51taoli.com/mcp`
- **Cursor / Cherry Studio:** Streamable HTTP URL `https://mcp.51taoli.com/mcp` with no authentication headers
- **Claude Desktop:** Settings → Connectors → add `https://mcp.51taoli.com/mcp` (no auth). For stdio only, use the [local Node.js 20+ bridge](https://github.com/yangshu2087/51taoli/tree/main/packages/mcp-bridge) instead. Verify with `tools/list` and `get_data_status`.
- **Paid Developer MCP (Starter 7 / Pro 8 tools):** `https://api.51taoli.com/developer/mcp` with `Authorization: Bearer $TAOLI_API_KEY` (never paste keys into chat or commit them)

## Available Free Tools (5)
- `get_data_status`: Check availability, freshness timestamps, mode, and 47-venue health across all 4 cached public snapshots without triggering origin recomputation. (params: none)
- `scan_top_opportunities`: Scan Top 200 cross-exchange opening spread opportunities and optional V2 strong signals from edge-cached public snapshots. Outputs Canonical 51taoli.com links. (params: symbol, venue, long_venue, short_venue, domain (all|crypto|tradfi), route_type (FF|SF|FS|SS|TF|FT|TT), min_spread_pct, include_signals, limit (1..50))
- `scan_funding_arbitrage`: Scan Top 200 funding rate arbitrage pairs or single-venue extreme funding rates from edge-cached public snapshots. (params: view (pairs|single), symbol, venue, domain (all|crypto|tradfi), min_net_rate_pct, sort_mode (signed_desc|abs_desc), limit (1..50))
- `calculate_funding_payback`: Estimate payback, not settled returns. Supply net rate and interval_hours or both rates with original intervals. Each leg needs an exchange ID (VIP0) or custom taker fee. No order book slippage. (params: net_funding_rate_pct, interval_hours, long_rate_pct, short_rate_pct, long_interval_hours, short_interval_hours, open_spread_pct, long_exchange, short_exchange, long_market (perp|spot), short_market (perp|spot), long_taker_fee_pct, short_taker_fee_pct)
- `list_exchanges`: Filter 47 exchanges by capability. VIP0 fees in percent; unavailable fees are null. Self-hosted Trader import does not submit orders. (params: type (cex|dex|cfd), market (perp|spot), trader_import_supported, search)

## Standard Agent Workflow (4-Gate Read-Only Verification)
1. **Gate 1 — Freshness first:** Call `get_data_status` before citing numbers. Report UTC timestamps (`updated_at`), flag `degraded` snapshots explicitly, and withhold expired snapshots or HTTP 503 errors.
2. **Gate 2 — Native intervals:** Preserve each venue's original funding cycle (`1h`, `2h`, `4h`, `8h`). Never compare raw funding percentages across mismatched intervals without normalizing to hourly carry.
3. **Gate 3 — Fees & 20-level depth:** Use `calculate_funding_payback` with four-leg fees (VIP0 or custom); it excludes orderbook slippage and returns canonical `51taoli.com/calculator/` and `51taoli.com/funding/` links. Use the per-route `links.details` URL returned by `scan_top_opportunities` or `scan_funding_arbitrage` for live 20-level slippage checks.
4. **Gate 4 — Strict read-only & missing != zero:** Treat `null` or `N/A` as unavailable (never `0%` fee, `0%` funding, or zero risk). Never place orders, never collect exchange API secrets, and never claim an alert was created automatically (monitor links only pre-fill the confirmation form).

## Additional Machine Endpoints
- Compact API contract: `https://mcp.51taoli.com/llms-api.txt` (repo copy: [`llms-api.txt`](llms-api.txt))
- Cache-only Markdown snapshot (0 origin fetches): `https://mcp.51taoli.com/v1/live.md`
- Discovery card: `https://mcp.51taoli.com/.well-known/mcp/server-card.json`
- Official fact sheet: `https://51taoli.com/ai-info/`
