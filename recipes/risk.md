# AI Pre-Trade Risk Checklist (`get_asset_risk_intel` & Risk RSS)

A wide cross-exchange spread is frequently a symptom of operational risk — suspended deposits/withdrawals, upcoming delistings, contract conversions, or network maintenance. Use this workflow to let your AI assistant run a structured risk screen **before** committing time or capital.

---

## Layer 1: Free Core Risk Highlights (No Key)

For fast awareness across major movers, consume the public risk RSS or signals endpoint backed by the compact public `signals` snapshot:

- **Core Risk Summary RSS:** `https://mcp.51taoli.com/rss/risk.xml`
- **Public Signals REST:** `curl -sS "https://mcp.51taoli.com/v1/signals?limit=10"`

> **Scope note:** The public risk feed carries high-priority announcement and transfer-status highlights from the compact `signals` snapshot. For per-asset due diligence, use Layer 2 below.

---

## Layer 2: Structured Asset Risk Intelligence (Starter / Pro)

### Via Paid REST API (`https://api.51taoli.com/developer/v1/risk-intel`)

```bash
# Starter & Pro: single-asset risk intelligence
curl -sS "https://api.51taoli.com/developer/v1/risk-intel?asset=BTC" \
  -H "Authorization: Bearer $TAOLI_API_KEY"

# Pro only: batch up to 20 assets in one call
curl -sS "https://api.51taoli.com/developer/v1/risk-intel?assets=BTC&assets=ETH&assets=SOL" \
  -H "Authorization: Bearer $TAOLI_API_KEY"
```

### Via Paid Remote MCP (`https://api.51taoli.com/developer/mcp`)

With a **Starter ($19/mo)** key (single-asset lookup) or **Pro ($99/mo)** key (batch lookup up to 20 assets) connected to `https://api.51taoli.com/developer/mcp`, prompt your AI assistant:

> Use `get_asset_risk_intel` to inspect `<ASSET>` before I research this arbitrage route. Summarize:
> 1. Official exchange announcements (listings, delistings, margin/leverage/tick rule changes) with timestamps;
> 2. Deposit and withdrawal status (any suspended network or exchange);
> 3. Any missing or disabled sections (note that `lending` returns `available: false` in V2 Phase 1) — explicitly report `N/A` / `null` and never treat missing data as "safe" or "zero".

---

## 4 Mandatory Interpretation Rules

Every AI prompt, script, and human operator consuming 51taoli risk data must respect these four rules:

1. **Missing (`null` / `N/A` / `available: false`) ≠ Safe / Zero:**
   - If an exchange's announcement feed or transfer status is missing or stale, treat that venue as **unverified**, NOT as "no announcements" or "transfers open".
2. **Standalone Lending Collection Is Disabled in V2 Phase 1:**
   - `get_asset_risk_intel` explicitly returns `lending: {"available": false, "reason": "lending_collection_disabled_v2_phase1"}`. Standalone web lending pages have been retired; always verify live borrow rates and personal borrowable quota directly inside your exchange account.
3. **Venue Coverage Is Not Identical Across Data Types:**
   - Live price/funding monitoring spans **47 exchanges** (45 perp + 31 spot across T1–T5; see `GET https://api.51taoli.com/v2/public/exchanges`).
   - Official announcement and deposit/withdrawal status feeds cover a subset of venues (primarily major centralized exchanges such as Binance, OKX, Bybit, Bitget, Gate, KuCoin, HTX, and WhiteBIT depending on feed type). Always verify which venues are covered for your specific asset.
4. **Always Check Data Freshness & Event Timestamps:**
   - Announcements (`announcements[]`) and transfer-status events (`transfers[]`) update on different schedules than orderbook quotes. Check each event's `observed_at_ms` timestamp (and note that an empty array does not guarantee zero operational risk) and verify directly on the exchange before executing any live trade.

---

## Combined Discovery → Risk → Monitor Workflow

```text
1. Discover candidate   → scan_top_opportunities / scan_funding_arbitrage (Free or Pro)
2. Inspect exact route  → search_routes(asset=...) + get_route + get_settled_funding (Starter/Pro)
3. Screen asset risks   → get_asset_risk_intel (Starter single-asset / Pro up to 20 assets)
4. Verify & set alert   → open `details` (20-level slippage) / `monitor` link on https://51taoli.com
5. Execute (optional)   → confirm independently in your own self-hosted 51taoli-trader node (15 supported venues)
```

- **Read-only guarantee:** 51taoli never places trades and never holds exchange API credentials.
- **Data licensing:** Sample scripts are MIT-licensed for personal/internal use; commercial redistribution of 51taoli feeds or snapshots requires separate authorization.
