# AI Pre-Trade Risk Checklist (`get_asset_risk_intel` & Risk RSS)

A wide cross-exchange spread is frequently a symptom of operational risk — suspended deposits/withdrawals, upcoming delistings, contract conversions, or expensive/exhausted borrow pools. Use this workflow to let your AI assistant run a structured risk screen **before** committing time or capital.

---

## Layer 1: Free Core Risk Highlights (No Key)

For fast awareness across major movers, consume the public risk RSS or signals endpoint backed by the compact public `signals` snapshot:

- **Core Risk Summary RSS:** `https://mcp.51taoli.com/rss/risk.xml`
- **Public Signals REST:** `curl -sS "https://mcp.51taoli.com/v1/signals?limit=10"`

> **Scope note:** The public risk feed carries high-priority highlights from the compact `signals` snapshot and does not query the full exchange announcement/lending database. For per-asset due diligence across 3,000+ assets, use Layer 2 below.

---

## Layer 2: Structured Asset Risk Intelligence (Starter / Pro)

### Via Paid REST API (`https://api.51taoli.com/developer/v1/risk-intel`)

```bash
# Starter & Pro: single-asset risk intelligence
curl -sS "https://api.51taoli.com/developer/v1/risk-intel?asset=BTC&announcement_limit=10" \
  -H "Authorization: Bearer $TAOLI_API_KEY"

# Pro only: batch up to 10 assets in one call
curl -sS "https://api.51taoli.com/developer/v1/risk-intel?assets=BTC,ETH,SOL&announcement_limit=5" \
  -H "Authorization: Bearer $TAOLI_API_KEY"
```

### Via Paid Remote MCP (`https://api.51taoli.com/developer/mcp`)

With a **Starter ($19/mo)** key (single-asset lookup) or **Pro ($99/mo)** key (batch lookup) connected to `https://api.51taoli.com/developer/mcp`, prompt your AI assistant:

> Use `get_asset_risk_intel` to inspect `<ASSET>` before I research this arbitrage route. Summarize:
> 1. Official exchange announcements (listings, delistings, margin/leverage/tick rule changes) with timestamps;
> 2. Deposit and withdrawal status (any suspended network or exchange);
> 3. Margin borrowing reference rates and public borrowable capacity;
> 4. Any missing or stale sections — explicitly report `N/A` / `null` and never treat missing data as "safe" or "zero".

---

## 4 Mandatory Interpretation Rules

Every AI prompt, script, and human operator consuming 51taoli risk data must respect these four rules:

1. **Missing (`null` / `N/A`) ≠ Safe / Zero:**
   - If an exchange's announcement feed, transfer status, or lending table is missing or stale, treat that venue as **unverified**, NOT as "no announcements", "transfers open", or "0% borrow rate".
2. **Public Borrowable Capacity ≠ Personal Account Quota:**
   - Margin lending capacity returned by `get_asset_risk_intel` reflects publicly reported venue pool information and reference rates. Your individual VIP tier, sub-account limits, collateral haircut, and actual borrowable quota can differ materially.
3. **Venue Coverage Is Not Identical Across Data Types:**
   - Core live price feeds cover **7 venues** (Binance, OKX, Bybit, Bitget, Gate, Hyperliquid, Aster) plus **5 staged expansion venues** (HTX, KuCoin, Lighter, Lighter RH, Arcus).
   - Official announcements, deposit/withdrawal status, and lending data primarily cover the first five centralized exchanges (**Binance, OKX, Bybit, Bitget, Gate**). Always check which venues are covered for your specific asset.
4. **Always Check Data Freshness & Source Clocks:**
   - Announcements, transfer status, and lending snapshots can update on different schedules than orderbook quotes. Check each section's timestamp (`updated_at_ms` / `observed_at_ms`) and verify directly on the exchange before executing any live trade.

---

## Combined Discovery → Risk → Monitor Workflow

```text
1. Discover candidate   → scan_top_opportunities / scan_funding_arbitrage (Free or Pro)
2. Inspect exact route  → search_routes(asset=...) + get_route + get_settled_funding (Starter/Pro)
3. Screen asset risks   → get_asset_risk_intel (Starter single-asset / Pro batch)
4. Verify & set alert   → open `details` / `calculator` / `monitor` link on https://51taoli.com
5. Execute (optional)   → confirm independently in your own self-hosted 51taoli-trader node
```

- **Read-only guarantee:** 51taoli never places trades and never holds exchange API credentials.
- **Commercial licensing:** Automated redistribution of 51taoli risk feeds or market data to third-party products requires a commercial license ($299+/mo — see [51taoli.com/subscription#commercial](https://51taoli.com/subscription#commercial)).
