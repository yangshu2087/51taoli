<p align="center"><img src="assets/brand/51taoli-logo-horizontal.jpg" alt="51taoli · Cross-Market Arbitrage MCP & API" width="440"></p>

# 51taoli — Cross-Exchange Arbitrage MCP, REST API & Market Intelligence

**Connect your AI assistant in 30 seconds with zero sign-up. Discover cross-exchange spreads, native-interval funding opportunities, and V2 strong signals across 47 exchanges (45 perp + 31 spot, T1–T5) — then upgrade for full-market exact route queries, asset risk intelligence, and real-time Telegram/Lark alerts.**

[**MCP & API Hub →**](https://51taoli.com/mcp-api) · [**Open Live Desk →**](https://51taoli.com) · [**47 Exchanges →**](https://51taoli.com/exchanges) · [**Pricing & Plans →**](https://51taoli.com/subscription) · [**中文完整版 (README.zh-CN.md)**](README.zh-CN.md)

> **Free tier finds opportunities and simulates 20-level slippage. Paid tiers automate monitoring and unlock full-market AI/API queries.**  
> Strictly **read-only** research and monitoring — no order execution, no exchange private keys, and no automatic monitor writes.

---

## 30-Second Quick Start for AI Assistants (No API Key Required)

### 1. Copy-paste prompt for Claude / Cursor / Codex / ChatGPT

> Connect to https://mcp.51taoli.com/mcp. Check freshness with get_data_status, then list the top three results each from scan_top_opportunities and scan_funding_arbitrage. Show venues, opening spread or funding per native interval, timestamp, and detail/alert links. Mark missing values N/A. Never trade. If disconnected, walk me through MCP setup.

### 2. Connect via Remote Streamable HTTP MCP

**Free public endpoint (no key, no registration, 3 tools):** `https://mcp.51taoli.com/mcp`  
**Paid professional endpoint (Starter / Pro Bearer key, 8 tools):** `https://api.51taoli.com/developer/mcp`

| Client | Free (No Key) | Paid (Starter / Pro) |
| --- | --- | --- |
| **Claude Code** | `claude mcp add --transport http taoli https://mcp.51taoli.com/mcp` | `claude mcp add --transport http taoli https://api.51taoli.com/developer/mcp --header "Authorization: Bearer <YOUR_KEY>"` |
| **Codex CLI** | `codex mcp add taoli --url https://mcp.51taoli.com/mcp` | `codex mcp add taoli --url https://api.51taoli.com/developer/mcp --bearer-token-env-var TAOLI_API_KEY` |
| **Cursor** (`mcp.json`) | `{"mcpServers":{"taoli":{"url":"https://mcp.51taoli.com/mcp"}}}` | `{"mcpServers":{"taoli":{"url":"https://api.51taoli.com/developer/mcp","headers":{"Authorization":"Bearer <YOUR_KEY>"}}}}` |
| **Generic Streamable HTTP** | `{"type":"streamable-http","url":"https://mcp.51taoli.com/mcp"}` | `{"type":"streamable-http","url":"https://api.51taoli.com/developer/mcp","headers":{"Authorization":"Bearer <YOUR_KEY>"}}` |

> **ChatGPT note:** In ChatGPT Developer Mode with custom MCP support, create an app using `https://mcp.51taoli.com/mcp` with no authentication. Never paste a paid Bearer key directly into chat messages.

---

## Run Live Public Queries Right Now (No Key)

All free edge endpoints run on Cloudflare Edge over low-latency shared snapshots (no artificial delay) and return canonical deep links back to [51taoli.com](https://51taoli.com) for route details (including live 20-level orderbook & slippage simulation) and pre-filled alert creation:

```bash
# 1. Top cross-exchange spread opportunities (Top 200 / V2 strong signals)
curl -sS "https://mcp.51taoli.com/v1/opportunities?limit=5"

# 2. Extreme funding-rate arbitrage pairs (native intervals preserved)
curl -sS "https://mcp.51taoli.com/v1/funding?limit=5"

# 3. Real-time V2 strong signals & core risk summary
curl -sS "https://mcp.51taoli.com/v1/signals?limit=5"

# 4. Full 47-exchange directory (T1–T5 tiers, perp/spot support, 15 trader-supported venues, /go/<id> links)
curl -sS "https://api.51taoli.com/v2/public/exchanges"
```

Need a paid full-market exact query (Starter / Pro)? Note that `/developer/v1/routes` and cursor-paginated `/developer/v2/routes` filter by `asset` (not `symbol`):

```bash
curl -sS "https://api.51taoli.com/developer/v2/routes?asset=BTC&limit=5" \
  -H "Authorization: Bearer $TAOLI_API_KEY"
```

See runnable clients in [`examples/query.sh`](examples/query.sh), [`examples/query.py`](examples/query.py), [`examples/query.ts`](examples/query.ts), and [`examples/n8n.json`](examples/n8n.json).

---

## 3 Free Channelized RSS Feeds

Drop these into any RSS reader, n8n workflow, Discord webhook, or Telegram channel bot (edge-cached 30–60s, zero auth):

| Feed | URL | Content |
| --- | --- | --- |
| **V2 Strong Signals** | `https://mcp.51taoli.com/rss/signals.xml` | High-threshold spread & funding strong signals (supports optional `?exchange=` filter) |
| **Extreme Funding Rates** | `https://mcp.51taoli.com/rss/funding.xml` | Native-interval extreme funding rates & cross-venue net funding pairs (`?exchange=` supported) |
| **Core Risk Summary** | `https://mcp.51taoli.com/rss/risk.xml` | Compact high-priority announcement & transfer-status risk highlights (`?exchange=` supported) |

Import [`examples/n8n.json`](examples/n8n.json) to turn these feeds into an automated Telegram / Discord broadcast with deduplication.

---

## Plans & Quotas

One unified subscription covers **web research + real-time monitoring alerts + REST API & Remote MCP** across three transparent tiers:

| Capability | Free ($0 · Forever) | Starter ($19/mo · $199/yr) | Pro ($99/mo · $999/yr) |
| --- | --- | --- | --- |
| **Core Positioning** | Zero-login market discovery & 20-level slippage simulation | Active traders needing instant alerts & AI verification | Full-time arbitrageurs & quants needing high quotas & full-market API |
| **Web Research** | All 47 exchanges (45 perp + 31 spot) live spread & funding desks, no-login 20-level orderbook & slippage simulator, cross-exchange transfer/announcement drawers, 15-venue trader launch | Everything in Free + custom 47-venue workflows | Everything in Starter + 1D/3D historical top rankings |
| **Remote MCP & REST API** | No-key edge layer (3 tools): `get_data_status`, `scan_top_opportunities`, `scan_funding_arbitrage` (Top 200 & V2 summaries, no artificial delay) + public `GET /v2/public/exchanges` | Paid 7-tool MCP + Developer REST (incl. `/developer/v2/routes` cursor pagination): full-market exact routes (`search_routes` / `get_route`), official 1/3/7d `get_settled_funding`, single-asset `get_asset_risk_intel` (announcements & transfer status) | Paid 8-tool MCP + full-market scanning (`scope=full`, `limit<=100` on `scan_top_opportunities` / `scan_funding_arbitrage`), 1d/3d `get_history_rankings`, batch `get_asset_risk_intel` (up to 20 assets) |
| **Rate & Daily Quota** | Edge fair-use rate limit | **20 req/min · 1,500 req/UTC day** | **60 req/min · 15,000 req/UTC day** |
| **Alerts & Delivery** | 3 public RSS feeds + public Telegram channel (0 custom monitors) | **25 real-time monitors** · Telegram `@taoli51_bot` + **3 Lark/Feishu webhooks** | **200 real-time monitors** · Telegram `@taoli51_bot` + **8 Lark/Feishu webhooks** |
| **Perks & Billing** | No card required | Stripe monthly/yearly, redeem codes, 1:1 paid points (`$1 = 1 point`) | Seamless prorated upgrades, 1:1 paid points, yearly plan gifts **10 Starter 1-month redeem codes** |

- **Quota disclaimer:** Listed per-minute and UTC-day numbers are **personal upper caps**, subject to fair-use policies and global capacity protection.
- **Retired legacy features:** Dual-asset ratio research, standalone web lending rate pages, and standalone conditional backtesting pages have been retired in V2 so compute stays focused on 47-venue same-asset arbitrage and real-time 20-level orderbook slippage simulation.

---

## Repository Map & Integration Artifacts

This repository (`51taoli-public`) is the **single official open integration hub** for 51taoli:

| Path | Purpose |
| --- | --- |
| [`llms.txt`](llms.txt) | Concise machine-readable site, endpoint, and MCP guide for AI agents |
| [`openapi.yaml`](openapi.yaml) | OpenAPI 3.1 specification covering Free Edge (`/v1/*`), Public Directory (`/v2/public/exchanges`), and Paid Developer (`/developer/v1/*`, `/developer/v2/routes`) APIs |
| [`mcp/server-card.json`](mcp/server-card.json) | Standard MCP directory card for Glama, mcp.so, and Official MCP Registry |
| [`examples/query.py`](examples/query.py) | Runnable Python client supporting Free, Public Exchanges, and Paid modes |
| [`examples/query.ts`](examples/query.ts) | Runnable TypeScript / Node 20+ client supporting Free, Public Exchanges, and Paid modes |
| [`examples/query.sh`](examples/query.sh) | Runnable shell / curl quickstart for Free, Public Exchanges, and Paid endpoints |
| [`examples/n8n.json`](examples/n8n.json) | Importable n8n workflow template (RSS → Telegram / Discord community broadcast) |
| [`recipes/funding-arbitrage.md`](recipes/funding-arbitrage.md) | Playbook: scanning native-interval funding arbitrage and verifying 1/3/7d settlements |
| [`recipes/spread-alert.md`](recipes/spread-alert.md) | Playbook: discovering V2 spread signals and pre-filling web/Telegram/Lark monitors |
| [`recipes/risk.md`](recipes/risk.md) | Playbook: AI pre-trade risk checklist (announcements & deposit/withdraw status) |
| [`docs/README.md`](docs/README.md) | Full product guides, formulas, and FAQ (Chinese-first) |

---

## Market Coverage, Exchange Directory & Execution Boundary

![51taoli live arbitrage desk overview and cross-exchange route cards](assets/screenshots/opportunities.jpg)

- **Market Intelligence Coverage — 47 Exchanges (45 Perp + 31 Spot, T1–T5):**
  - **T1 Core (7):** Binance, OKX, Bybit, Bitget, Gate, Hyperliquid, Aster
  - **T2 Expansion (9):** HTX, Kraken, Backpack, KuCoin, Nado, Arcus, Lighter, MEXC, Lighter RH
  - **T3 Additional CEX (16):** BingX, CoinW, XT, LBank, Toobit, WEEX, Bitunix, Crypto.com, Pionex, BloFin, Phemex, Bitfinex, WhiteBIT, BYDFi, Bitrue, Ourbit
  - **T4 On-Chain / DEX / Derivatives (13):** EdgeX, Paradex, Extended, GMX, PopDEX, Pacifica, ApeX, Variational, GMTrade, Ondo Perps, QFEX, Binance Alpha, OKX DEX
  - **T5 Ecosystem Zones (2):** BybitFi, GateFi
- **Live Execution Layering (`51taoli-trader`):**
  - The market desk monitors all **47 exchanges** for spreads, funding, and 20-level orderbook slippage.
  - The independent self-hosted personal trading terminal ([`51taoli-trader`](https://51taoli.com/download)) currently supports **one-click route import for 15 exchanges**: all 7 T1 venues (Binance, OKX, Bybit, Bitget, Gate, Hyperliquid, Aster) plus 8 T2 venues (HTX, Kraken, Backpack, KuCoin, Nado, Arcus, Lighter, MEXC).
  - Remaining exchanges (Lighter RH and T3–T5) are currently read-only market monitoring venues and are evaluated for staged live-execution onboarding in subsequent waves — unsupported venues are explicitly blocked from silent downgrade or misrouted import.
- **Unified 47-Exchange Directory & Dynamic Official/Partner Links:**
  - Both the market web app and trading terminal share the unified **47-exchange directory** ([51taoli.com/exchanges](https://51taoli.com/exchanges) and `GET https://api.51taoli.com/v2/public/exchanges`), supporting automatic official / latest partner rebate link synchronization via `/go/<id>`. Specific rebate rates and eligibility rules are always subject to exchange confirmation and live display on the page.
- **Route types:** `FF` (perp–perp), `SF` / `FS` (spot–perp), `SS` (spot–spot), and `TF` / `FT` / `TT` (TradFi/RWA spot legs).

---

## Open-Source Boundary, Licensing & Compliance

- **What is open vs. closed:** Only integration specifications (`openapi.yaml`, `llms.txt`, `mcp/server-card.json`), runnable client examples, recipes, and public guides are published in this repository. The 47-venue data collection cluster, core indexing and arbitrage engine, risk-intelligence computation, billing system, and production deployment configurations are **strictly closed-source**.
- **License boundary:** Sample code in [`examples/`](examples/query.py) is provided under the **MIT License**. **This code license does NOT grant commercial redistribution rights** for 51taoli market data, snapshots, RSS feeds, or API responses. Contact us through official channels for commercial data licensing inquiries.
- **Read-only guarantee:** Every MCP tool and REST endpoint is strictly **read-only**. 51taoli never places orders, never handles exchange API secrets, and never writes alerts automatically from an AI query — deep links only pre-fill `/monitor` for explicit user review and confirmation.
- **Data honesty & risk disclaimers:**
  - **Missing is not zero:** `null`, `N/A`, or missing fields mean data is unavailable or expired — never zero fee, zero funding, or zero risk.
  - **Lending disabled in V2 Phase 1:** Standalone web lending pages are retired and developer risk-intel explicitly returns `lending.available: false`; check live borrow availability directly on your exchange.
  - **Quotes are not guaranteed profit:** Opening/closing spreads, estimated next net funding, 20-level slippage simulations, and historical rankings are analytical snapshots and retrospective calculations, not executable live returns.
- **Security:** Never share API keys, exchange secrets, or account credentials in public GitHub issues or Telegram chats. See [`SECURITY.md`](SECURITY.md).

---

## Official Links

- **Website & API Hub:** [51taoli.com](https://51taoli.com) · [51taoli.com/exchanges](https://51taoli.com/exchanges) · [51taoli.com/mcp-api](https://51taoli.com/mcp-api) · [51taoli.com/subscription](https://51taoli.com/subscription)
- **Community & Support:** [Telegram Group (@taoli51)](https://t.me/taoli51) · [Announcements (@news_51taoli)](https://t.me/news_51taoli) · [FAQ & Alert Bot (@taoli51_bot)](https://t.me/taoli51_bot)
- **Issues & Feedback:** [GitHub Issues](https://github.com/yangshu2087/51taoli/issues/new/choose)
