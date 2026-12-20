# Spread Opportunity & Alert Pre-Fill Playbook

Go from AI opportunity discovery to a confirmed web / Telegram / Lark alert in under a minute — without keeping 12 exchange tabs open.

---

## Step 1: Scan V2 High-Threshold Spread Signals (Free, No Key)

### Option A — Ask Your AI Assistant via Remote MCP

Connect to `https://mcp.51taoli.com/mcp` and run:

> Check freshness with `get_data_status`. Then call `scan_top_opportunities` (`limit: 5`) and highlight routes with strong opening spread, acceptable closing spread, and fresh timestamps. Include the exact `details`, `calculator`, and `monitor` URLs for each route. Mark missing fields N/A and never trade.

### Option B — Query Free Edge REST Directly

```bash
# Top cross-exchange spread opportunities
curl -sS "https://mcp.51taoli.com/v1/opportunities?limit=5"

# V2 strong signals (high-threshold opening/closing spreads, sudden spikes, 15m index deviation)
curl -sS "https://mcp.51taoli.com/v1/signals?limit=5"
```

### Option C — Subscribe via RSS or Automated Broadcast

- **V2 Strong Signals RSS:** `https://mcp.51taoli.com/rss/signals.xml`
- Want automated Discord / Telegram group notifications? Import [`examples/n8n.json`](../examples/n8n.json).

---

## Step 2: Sanity-Check Spread Quality Before Acting

Before setting an alert or researching further, always verify four fields:

1. **Opening spread vs. closing spread:**
   - Opening spread uses **long ask** and **short bid**: `200 * (short_bid - long_ask) / (short_bid + long_ask)`.
   - Closing spread uses **long bid** and **short ask**: `200 * (short_ask - long_bid) / (short_ask + long_bid)`.
   - A large opening spread with a heavily adverse closing spread can lock you into a slow exit.
2. **Freshness & snapshot expiration:** Check `generated_at_ms`, `expires_at_ms`, and each leg's `observed_at_ms`. Never pre-fill a monitor from an expired snapshot (`503` or stale timestamp).
3. **Liquidity & quote currency:** Inspect open interest, 24h volume, and whether legs are quoted in `USDT`, `USDC`, or `USD`.
4. **Risk check (Starter / Pro):** Run [`get_asset_risk_intel`](risk.md) before assuming a wide spread is "free money" — wide spreads often happen right before delistings, chain halts, or contract migrations.

---

## Step 3: One-Click Return to 51taoli to Pre-Fill an Alert

Every opportunity returned by 51taoli MCP and REST includes three absolute URLs preserving the exact asset, direction, and long/short venues:

| Link Key | Target | What It Does |
| --- | --- | --- |
| `details` | `https://51taoli.com/opportunities/<symbol>?...` | Opens the route detail page with depth, history, and signal basis |
| `calculator` | `https://51taoli.com/calculator?...` | Opens the spread/funding payoff & cost calculator |
| `monitor` | `https://51taoli.com/monitor?kind=route_opportunity&...` | Pre-fills the monitor creation form with the exact route |

### How Alert Pre-Fill Works Safely

1. Click the `monitor` URL returned by your AI assistant or API response.
2. If you are not signed in yet, 51taoli preserves your pre-fill parameters across sign-in.
3. Once on `/monitor`, verify the live quote freshness, adjust your threshold and cooldown, pick your delivery channels (**Telegram `@taoli51_bot` DM / daily digest** or **Lark/Feishu**), and click **Confirm** to create the monitor.
4. **AI queries never write monitors automatically** — every alert requires explicit confirmation in your authenticated browser session.

---

## Step 4: Scale Up to Full-Market Scanning & History Rankings (Starter / Pro)

- **Starter ($19/mo · 10 monitors · 2 delivery targets):** Exact lookup across 3,000+ assets via `/developer/v1/routes?asset=<ASSET>` and `search_routes`, plus single-asset `get_asset_risk_intel`.
- **Pro ($99/mo · 100 monitors · 5 delivery targets):** Full-market `scan_top_opportunities`, historical rankings (`get_history_rankings` / `/developer/v1/rankings?days=1|3`), and batch risk intelligence.

> **Reminder:** Historical rankings are retrospective calculations on retained samples, not a live trading track record or a forward signal.
