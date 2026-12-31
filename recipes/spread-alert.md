# Spread Opportunity & Alert Pre-Fill Playbook

Go from AI opportunity discovery to a confirmed web / Telegram / Lark alert in under a minute — without keeping 47 exchange tabs open.

---

## Step 1: Scan V2 High-Threshold Spread Signals (Free, No Key)

### Option A — Ask Your AI Assistant via Remote MCP

Connect to `https://mcp.51taoli.com/mcp` and run:

> Check freshness with `get_data_status`. Then call `scan_top_opportunities` (`limit: 5`) and highlight routes with strong opening spread, acceptable closing spread, and fresh timestamps. Include the exact `details` and `monitor` URLs for each route. Mark missing fields N/A and never trade.

### Option B — Query Free Edge & Public Directory REST Directly

```bash
# Top cross-exchange spread opportunities across 47 exchanges
curl -sS "https://mcp.51taoli.com/v1/opportunities?limit=5"

# V2 strong signals (high-threshold opening/closing spreads, sudden spikes, 15m index deviation)
curl -sS "https://mcp.51taoli.com/v1/signals?limit=5"

# Canonical 47-exchange directory (T1–T5 tiers, perp/spot support, 42 eligible for import, 5 observation-only; no automatic orders)
curl -sS "https://api.51taoli.com/v2/public/exchanges"
```

### Option C — Subscribe via RSS or Automated Broadcast

- **V2 Strong Signals RSS:** `https://mcp.51taoli.com/rss/signals.xml?lang=en`
- Want automated Discord / Telegram group notifications? Import [`examples/n8n.json`](../examples/n8n.json). It polls every five minutes and marks at most five emitted items. Check publication time and degraded status before relying on a delayed alert.

---

## Step 2: Sanity-Check Spread Quality Before Acting

Before setting an alert or researching further, always verify four fields:

1. **Opening spread vs. closing spread:**
   - Opening spread uses **long ask** and **short bid**: `200 * (short_bid - long_ask) / (short_bid + long_ask)`.
   - Closing cost (`close_cost_pct`) uses **long bid** and **short ask**: `200 * (short_ask - long_bid) / (short_ask + long_bid)`.
   - A large opening spread with a heavily adverse closing spread can lock you into a slow exit.
2. **20-level orderbook & slippage simulation (Free, No Login):** Open the returned `details` URL (`https://51taoli.com/arbitrage/?slug=...`) to inspect live 20-level depth and estimate taker slippage for your target order size.
3. **Freshness & snapshot expiration:** Check `generated_at_ms`, `expires_at_ms`, and each leg's `observed_at_ms`. Never pre-fill a monitor from an expired snapshot (`503` or stale timestamp).
4. **Risk check (Starter / Pro):** Run [`get_asset_risk_intel`](risk.md) before assuming a wide spread is "free money" — wide spreads often happen right before delistings, chain halts, or contract migrations.

---

## Step 3: One-Click Return to 51taoli to Pre-Fill an Alert

Every opportunity returned by 51taoli MCP and REST includes canonical absolute URLs preserving the exact asset, direction, and long/short venues:

| Link Key | Target | What It Does |
| --- | --- | --- |
| `details` | `https://51taoli.com/arbitrage/?slug=...` | Opens the route detail workbench with live 20-level depth, slippage simulator, history charts, and signal basis |
| `monitor` | `https://51taoli.com/monitor/?kind=route_opportunity&create=1&...` | Pre-fills the monitor creation form with the exact route |

### How Alert Pre-Fill Works Safely

1. Click the `monitor` URL returned by your AI assistant or API response.
2. If you are not signed in yet, 51taoli preserves your pre-fill parameters across sign-in.
3. Once on `/monitor`, verify the live quote freshness, adjust your threshold and trigger direction, pick your delivery channels (**Telegram `@taoli51_bot`** or **Lark/Feishu**), and click **Confirm** to save the monitor.
4. **AI queries never write monitors automatically** — every alert requires explicit confirmation in your authenticated browser session.

---

## Step 4: Scale Up to Full-Market Scanning & History Rankings (Starter / Pro)

- **Starter ($19/mo · $199/yr · 25 monitors · Telegram + 3 Lark/Feishu channels):** Exact lookup across 47 exchanges via `/developer/v1/routes?asset=<ASSET>`, `/developer/v2/routes`, and `search_routes`, plus single-asset `get_asset_risk_intel` (20 req/min · 1,500 req/UTC day).
- **Pro ($99/mo · $999/yr · 200 monitors · Telegram + 8 Lark/Feishu channels):** Full-market `scan_top_opportunities`, historical rankings (`get_history_rankings` / `/developer/v1/rankings?window=1d|3d`), and batch risk intelligence up to 20 assets (60 req/min · 15,000 req/UTC day).

> **Reminder:** Historical rankings are retrospective calculations on retained samples, not a live trading track record or a forward signal.
