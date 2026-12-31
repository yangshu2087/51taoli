# Funding-Rate Arbitrage Playbook (Native Intervals & 1/3/7d Verification)

Compare cross-exchange perpetual funding opportunities across **47 exchanges (45 perp + 31 spot)** without falling into the annualized-rate trap. Every 51taoli funding query preserves the exchange's **original settlement interval** (`1h`, `4h`, `8h`, etc.) alongside timestamps and canonical deep links.

---

## Step 1: Discover Extreme Funding Pairs (Free, No Key)

### Via Remote MCP (`https://mcp.51taoli.com/mcp`)

Prompt your AI assistant:

> Check data freshness with `get_data_status`, then call `scan_funding_arbitrage` with `limit: 5`. For each candidate, report the asset, long venue + interval + raw rate, short venue + interval + raw rate, next settlement timestamp, opening spread, and the detail/monitor links. Mark any missing field as N/A. Do not execute any trade.

### Via Public REST API

```bash
curl -sS "https://mcp.51taoli.com/v1/funding?limit=5"
```

### Via Channelized RSS

Subscribe to extreme funding updates in any reader or automation flow:

```text
https://mcp.51taoli.com/rss/funding.xml?lang=en
```

---

## Step 2: Check What Makes a Funding Pair Actually Work

Use the free `calculate_funding_payback` tool with the inputs advertised by `tools/list`. Include costs once and compare [native intervals and counterexamples](../docs/en/FORMULAS.md):

1. **Interval mismatch:** A `1h` funding rate of `0.05%` and an `8h` funding rate of `0.05%` settle on completely different cadences. Always inspect both `long_interval_hours` and `short_interval_hours`.
2. **Entry & exit friction:** Positive net funding can be wiped out by a negative opening spread or wide closing spread. Open the route's `details` link (`https://51taoli.com/arbitrage/?slug=...`) to use the free 20-level orderbook & slippage simulator and estimate entry/exit cost and payback time.
3. **Next settlement clock:** Verify `next_settlement_ms` against the snapshot's `generated_at_ms` so you know which leg settles next and whether the snapshot is still fresh.

---

## Step 3: Verify Historical 1 / 3 / 7-Day Official Settlements (Starter / Pro)

A single extreme funding print often mean-reverts before you break even on entry/exit fees. With a **Starter ($19/mo)** or **Pro ($99/mo)** Bearer key on `https://api.51taoli.com`, inspect exact routes and official settled funding windows:

```bash
# 1. Look up exact routes for a target asset (parameter is `asset`, not `symbol`)
curl -sS "https://api.51taoli.com/developer/v2/routes?asset=BTC&sort=open_spread_desc&limit=5" \
  -H "Authorization: Bearer $TAOLI_API_KEY"

# 2. Fetch official 1d / 3d / 7d net settled funding using the returned route_id
curl -sS "https://api.51taoli.com/developer/v1/settled-funding?asset=BTC&route_id=<ROUTE_ID>" \
  -H "Authorization: Bearer $TAOLI_API_KEY"
```

Via Paid MCP (`https://api.51taoli.com/developer/mcp`):
1. Call `search_routes` with `{"asset": "BTC", "limit": 5}`.
2. Call `get_settled_funding` with `{"asset": "BTC", "route_id": "<ROUTE_ID>"}`.
3. Call `get_asset_risk_intel` to verify there is no delisting, contract adjustment, or deposit/withdraw halt affecting either venue (see [`recipes/risk.md`](risk.md)).

---

## Step 4: Track Automatically Instead of Refreshing Manually

Every Free Edge (`https://mcp.51taoli.com`) funding or opportunity response includes canonical absolute links back to 51taoli:

- **`details`**: `https://51taoli.com/arbitrage/?slug=...` — inspect live 20-level depth, slippage simulation, history charts, and funding cadence (single-venue funding items link to `https://51taoli.com/funding/?...`).
- **`monitor`**: `https://51taoli.com/monitor/?kind=route_opportunity&create=1&...` — pre-fills the web alert form for your manual review and confirmation (Starter: 25 monitors · TG + 3 Feishu; Pro: 200 monitors · TG + 8 Feishu).

> **Read-only boundary:** Opening a pre-filled `/monitor` link never creates an alert automatically. Sign in, check quote freshness, and confirm delivery targets (Telegram `@taoli51_bot` / Lark/Feishu).

---

## Data Honesty Reminders

- **`null` / `N/A` is not zero:** A `null` 1d/3d/7d settled funding value means the official summary is unavailable, expired, or not applicable (e.g., spot-only leg) — never zero funding.
- **Estimated next net funding is not guaranteed profit:** Funding rates fluctuate until settlement; trading fees, spread cost, and actual exchange borrow costs still apply.
- **Execution boundary:** 51taoli APIs and MCP tools are strictly read-only. If you execute trades, use your own independent self-hosted [`51taoli-trader`](https://51taoli.com/download/) node (currently supporting one-click route import for 42 exchanges; 5 observation-only; import never submits an order and live permissions apply).
