<p align="center"><img src="assets/brand/51taoli-logo-horizontal.jpg" alt="51taoli · Cross-Market Arbitrage MCP & API" width="440"></p>

# 51taoli — Cross-Exchange Arbitrage MCP, REST API & Market Intelligence

**Connect your AI assistant in 30 seconds with zero sign-up. Discover cross-exchange spreads, native-interval funding opportunities, and V2 strong signals across 47 exchanges (45 perp + 31 spot, T1–T5) — then upgrade for full-market exact route queries, asset risk intelligence, and real-time Telegram/Lark alerts.**

[**MCP & API Hub →**](https://51taoli.com/mcp-api/) · [**Open Live Desk →**](https://51taoli.com/) · [**47 Exchanges →**](https://51taoli.com/exchanges/) · [**Pricing & Plans →**](https://51taoli.com/subscription/) · [**中文完整版 (README.zh-CN.md)**](README.zh-CN.md)

> **Free tier finds opportunities and simulates 20-level slippage. Paid tiers automate monitoring and unlock full-market AI/API queries.**  
> Strictly **read-only** research and monitoring — no order execution, no exchange private keys, and no automatic monitor writes.

---

## 30-Second Quick Start for AI Assistants (No API Key Required)

### 1. Copy-paste prompt for Claude / Cursor / Codex / ChatGPT

> Connect to https://mcp.51taoli.com/mcp. Check freshness with get_data_status, then list the top three results each from scan_top_opportunities and scan_funding_arbitrage. Show venues, opening spread or funding per native interval, timestamp, and detail/alert links. Mark missing values N/A. Never trade. If disconnected, walk me through MCP setup.

### 2. Connect via Remote Streamable HTTP MCP

**Free** · `https://mcp.51taoli.com/mcp` · no key. Five independent tools: `get_data_status`, `scan_top_opportunities`, `scan_funding_arbitrage`, `calculate_funding_payback`, `list_exchanges`. Scans use `limit` 1–50 and **no `scope`**. Read-only `prompts` and `resources` are separate capabilities.

**Developer** · `https://api.51taoli.com/developer/mcp` · Bearer API key. Starter: 7 tools; Pro: 8 tools. Use `tools/list` on the selected remote; do not assume the catalogs are additive.

| Client | Free 3-step setup |
| --- | --- |
| **Cherry Studio** | Settings → MCP Servers → Add → Type: **Streamable HTTP**, URL: `https://mcp.51taoli.com/mcp`, No auth → Save & enable; run the prompt above. |
| **Cursor** | Create/edit `.cursor/mcp.json`: `{"mcpServers":{"taoli":{"url":"https://mcp.51taoli.com/mcp"}}}` → reload MCP tools → ask Cursor to call `get_data_status`. |
| **Claude Desktop** | Settings → Connectors → Add custom connector → paste `https://mcp.51taoli.com/mcp` with **No authentication** (or use the local stdio bridge below — never enable both). |
| **Claude Code** | Run `claude mcp add --transport http taoli https://mcp.51taoli.com/mcp` → verify with `/mcp` → run the starter prompt. |
| **Codex CLI** | `codex mcp add taoli --url https://mcp.51taoli.com/mcp` |
| **ChatGPT** | If enabled for your workspace, turn on Developer mode under Settings → Apps → Advanced settings. Create a custom app with `https://mcp.51taoli.com/mcp` and **No authentication**. |
| **Generic MCP / Dify / Coze** | Select Streamable HTTP (where supported), set `https://mcp.51taoli.com/mcp` without auth headers, initialize, then request `tools/list`. |

**Claude Desktop stdio alternative**: only if direct HTTP is unavailable. Clone or download this repository, install Node.js 20+, and replace the example path below with the absolute path to the [local bridge](packages/mcp-bridge/README.md). Merge into `claude_desktop_config.json`, restart, check for 5 tools and call `get_data_status`. Do not also enable Connectors.

```json
{"mcpServers":{"taoli":{"command":"node","args":["/absolute/path/to/51taoli/packages/mcp-bridge/bin/taoli-mcp-bridge.mjs","--url","https://mcp.51taoli.com/mcp"]}}}
```

For paid access, set `TAOLI_API_KEY` privately. Use only clients supporting custom Bearer headers; never paste a key into chat or commit it to a project. Claude Code can store the expanded header in local configuration.

```bash
claude mcp add --transport http taoli-paid https://api.51taoli.com/developer/mcp --header "Authorization: Bearer $TAOLI_API_KEY"
codex mcp add taoli-paid --url https://api.51taoli.com/developer/mcp --bearer-token-env-var TAOLI_API_KEY
```

For Cursor use `{"mcpServers":{"taoli-paid":{"url":"https://api.51taoli.com/developer/mcp","headers":{"Authorization":"Bearer ${env:TAOLI_API_KEY}"}}}}`. Other HTTP clients: send `Authorization: Bearer <key>` only to the developer URL. If the connector offers no custom headers, use the free remote.

---

## Run Live Public Queries Right Now (No Key)

All free edge endpoints run on Cloudflare Edge over low-latency shared snapshots (no artificial delay) and return canonical deep links back to [51taoli.com](https://51taoli.com/) for route details (including live 20-level orderbook & slippage simulation) and pre-filled alert creation:

```bash
# 1. Top cross-exchange spread opportunities (Top 200 / V2 strong signals)
curl -sS "https://mcp.51taoli.com/v1/opportunities?limit=5"

# 2. Extreme funding-rate arbitrage pairs (native intervals preserved)
curl -sS "https://mcp.51taoli.com/v1/funding?limit=5"

# 3. Real-time V2 strong signals & core risk summary
curl -sS "https://mcp.51taoli.com/v1/signals?limit=5"

# 4. Full 47-exchange directory (T1–T5 tiers, perp/spot support, 42 eligible for import, 5 observation-only)
curl -sS "https://api.51taoli.com/v2/public/exchanges"

# 5. Cache-only live Markdown snapshot (0 origin fetches), compact API contract & Agent Skill spec
curl -sS "https://mcp.51taoli.com/v1/live.md"
curl -sS "https://mcp.51taoli.com/llms-api.txt"
curl -sS "https://mcp.51taoli.com/skill.md"
```

Need a paid full-market exact query (Starter / Pro)? Note that `/developer/v1/routes` and cursor-paginated `/developer/v2/routes` filter by `asset` (not `symbol`):

```bash
curl -sS "https://api.51taoli.com/developer/v2/routes?asset=BTC&limit=5" \
  -H "Authorization: Bearer $TAOLI_API_KEY"
```

See runnable clients in [`examples/query.sh`](examples/query.sh), [`examples/query.py`](examples/query.py), [`examples/query.ts`](examples/query.ts), MCP client configs in [`examples/clients/`](examples/clients/README.md), and n8n workflows ([`examples/n8n.json`](examples/n8n.json), [`examples/n8n-risk-radar.json`](examples/n8n-risk-radar.json), [`examples/n8n-daily-digest.json`](examples/n8n-daily-digest.json)).

---

## 3 Free Channelized RSS Feeds

Drop these into any RSS reader, n8n workflow, Discord webhook, or Telegram channel bot (edge-cached 30–60s, zero auth):

| Feed | URL | Content |
| --- | --- | --- |
| **V2 Strong Signals** | `https://mcp.51taoli.com/rss/signals.xml` | High-threshold spread & funding strong signals (supports optional `?exchange=` filter) |
| **Extreme Funding Rates** | `https://mcp.51taoli.com/rss/funding.xml` | Native-interval extreme funding rates & cross-venue net funding pairs (`?exchange=` supported) |
| **Core Risk Summary** | `https://mcp.51taoli.com/rss/risk.xml` | Compact high-priority announcement & transfer-status risk highlights (`?exchange=` supported) |

Append `?lang=en` to any feed for English. All three n8n templates ([3-feed broadcast](examples/n8n.json), [47-venue risk radar](examples/n8n-risk-radar.json), [daily funding digest](examples/n8n-daily-digest.json)) use post-delivery confirmation: configure Telegram, Discord, or Lark/Feishu before activation; items are only marked confirmed after an explicit positive delivery receipt. Check publication time and `get_data_status`: delayed, stale or degraded feeds are not live quotes.

---

## Plans & Quotas

One unified subscription covers **web research + real-time monitoring alerts + REST API & Remote MCP** across three transparent tiers:

| Capability | Free ($0 · Forever) | Starter ($19/mo · $199/yr) | Pro ($99/mo · $999/yr) |
| --- | --- | --- | --- |
| **Core Positioning** | Zero-login market discovery & 20-level slippage simulation | Active traders needing instant alerts & AI verification | Full-time arbitrageurs & quants needing high quotas & full-market API |
| **Web Research** | All 47 exchanges (45 perp + 31 spot) live spread & funding desks, no-login 20-level orderbook & slippage simulator, cross-exchange transfer/announcement drawers, 42-venue route import (5 observation-only) | Everything in Free + custom 47-venue workflows | Everything in Starter + 1D/3D historical top rankings |
| **Remote MCP & REST API** | No-key edge MCP (5 tools, read-only prompts and resources) + REST + public `GET /v2/public/exchanges` | Paid 7-tool MCP + Developer REST (incl. `/developer/v2/routes` cursor pagination): full-market exact routes (`search_routes` / `get_route`), official 1/3/7d `get_settled_funding`, single-asset `get_asset_risk_intel` (announcements & transfer status) | Paid 8-tool MCP + full-market scanning (`scope=full`, `limit<=100` on `scan_top_opportunities` / `scan_funding_arbitrage`), 1d/3d `get_history_rankings`, batch `get_asset_risk_intel` (up to 20 assets) |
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
| [`llms-api.txt`](llms-api.txt) | Compact single-source API & MCP contract synced with `https://mcp.51taoli.com/llms-api.txt` |
| [`SKILL.md`](SKILL.md) | 2026 standard AI Agent Skill spec (Claude Code / Codex / OpenClaw / Cherry Studio / Cursor) synced with `https://mcp.51taoli.com/skill.md` |
| [`openapi.yaml`](openapi.yaml) | OpenAPI 3.1 specification covering Free Edge (`/v1/*`), Public Directory (`/v2/public/exchanges`), and Paid Developer (`/developer/v1/*`, `/developer/v2/routes`) APIs |
| [`server.json`](server.json) | Official MCP Registry format (2025-12-11) |
| [`mcp/server-card.json`](mcp/server-card.json) | Extended card with separate free and paid catalogs |
| [`examples/query.py`](examples/query.py) | Runnable Python client supporting Free, Public Exchanges, and Paid modes |
| [`examples/query.ts`](examples/query.ts) | Runnable TypeScript / Node 20+ client supporting Free, Public Exchanges, and Paid modes |
| [`examples/query.sh`](examples/query.sh) | Runnable shell / curl quickstart for Free, Public Exchanges, and Paid endpoints |
| [`examples/n8n.json`](examples/n8n.json) | Importable n8n workflow template (3-feed RSS → Telegram / Discord community broadcast) |
| [`examples/n8n-risk-radar.json`](examples/n8n-risk-radar.json) | Production n8n template: 47-venue transfer/risk RSS radar with post-delivery confirmation |
| [`examples/n8n-daily-digest.json`](examples/n8n-daily-digest.json) | Production n8n template: daily extreme funding digest with post-delivery confirmation |
| [`packages/mcp-bridge/README.md`](packages/mcp-bridge/README.md) | Zero-dependency read-only Node.js stdio-to-Streamable-HTTP bridge ([`taoli-mcp-bridge.mjs`](packages/mcp-bridge/bin/taoli-mcp-bridge.mjs)) strictly allowlisting official free & paid MCP remotes |
| [`examples/clients/README.md`](examples/clients/README.md) | Standalone MCP client configs for Claude Code, Claude Desktop, Cursor, Codex CLI, ChatGPT, and Generic MCP |
| [`tools/README.md`](tools/README.md) | Zero-dependency exact-decimal arbitrage math library ([`tools/arbitrage_math.py`](tools/arbitrage_math.py) & [`tools/arbitrage_math.ts`](tools/arbitrage_math.ts) + unit tests): spreads, 20-level VWAP slippage, cross-interval funding payback, and stablecoin FX decomposition |
| [`datasets/DATASET_CARD.md`](datasets/DATASET_CARD.md) | Zero-commercial-link 47-exchange research dataset ([`exchanges_47_research.csv`](datasets/exchanges_47_research.csv), [`exchanges_47_research.json`](datasets/exchanges_47_research.json)) & Kaggle verification notebook ([`kaggle_verify.ipynb`](datasets/kaggle_verify.ipynb)) |
| [`datasets/research_03_schema.json`](datasets/research_03_schema.json) | Research #03 monthly historical funding summary JSON Schema (`full_month` missing-rate & cohort separation rules; zero fabricated numbers) + validator [`datasets/validate_research_03.py`](datasets/validate_research_03.py) |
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
- The [self-hosted terminal](https://51taoli.com/download/) accepts one-click route import for **42 exchanges**; **5 are observation-only** (BYDFi, GMTrade, Binance Alpha, BybitFi, GateFi). Import never places an order. Check both legs, the node version and live account permissions.
- Check `trader_route_import_supported` in the [directory](https://51taoli.com/exchanges/) or `GET https://api.51taoli.com/v2/public/exchanges`. Tier alone does not establish eligibility.
- **Route types:** `FF` (perp–perp), `SF` / `FS` (spot–perp), `SS` (spot–spot), and `TF` / `FT` / `TT` (TradFi/RWA spot legs).

---

## Open-Source Boundary, Licensing & Compliance

- **What is open vs. closed:** Only integration specifications (`openapi.yaml`, `llms.txt`, `mcp/server-card.json`), runnable client examples, recipes, and public guides are published in this repository. The 47-venue data collection cluster, core indexing and arbitrage engine, risk-intelligence computation, billing system, and production deployment configurations are **strictly closed-source**.
- **License boundary:** Example code, scripts and templates is provided under the **MIT License**. **This code license does NOT grant commercial redistribution rights** for 51taoli market data, snapshots, RSS feeds, or API responses. Contact us through official channels for commercial data licensing inquiries.
- **Read-only guarantee:** Every MCP tool and REST endpoint is strictly **read-only**. 51taoli never places orders, never handles exchange API secrets, and never writes alerts automatically from an AI query — deep links only pre-fill `/monitor` for explicit user review and confirmation.
- **Data honesty & risk disclaimers:**
  - **Missing is not zero:** `null`, `N/A`, or missing fields mean data is unavailable or expired — never zero fee, zero funding, or zero risk.
  - **Lending disabled in V2 Phase 1:** Standalone web lending pages are retired and developer risk-intel explicitly returns `lending.available: false`; check live borrow availability directly on your exchange.
  - **Quotes are not guaranteed profit:** Opening/closing spreads, estimated next net funding, 20-level slippage simulations, and historical rankings are analytical snapshots and retrospective calculations, not executable live returns.
- **Security:** Never share API keys, exchange secrets, or account credentials in public GitHub issues or Telegram chats. See [`SECURITY.md`](SECURITY.md).

---

## Objective Positioning vs. Other Arbitrage MCP Platforms

Different platforms optimize for different workflows (see full side-by-side audits at [51taoli.com/en/compare/tools/](https://51taoli.com/en/compare/tools/)):

| Platform | Primary Strength | Scope & Access Boundary vs. 51taoli |
| --- | --- | --- |
| **51taoli** | Zero-login 47 exchanges (45 perp / 31 spot across CEX + Perp DEX + TradFi/RWA), free 5-tool Remote MCP (`https://mcp.51taoli.com/mcp`), cache-only `/v1/live.md`, 20-level orderbook slippage simulation, 3 RSS feeds, and 42-venue self-hosted terminal | Free scans cover Top 200 (not full market); strictly read-only web/MCP (never places orders from web or AI); 5 venues are observation-only. |
| **Countroom** | 59 venues across CEX/DEX/RWA, 6 languages, L2 $1k/$10k/$50k depth snapshots, `llms-api.txt`, 12-tool OAuth MCP | Remote MCP requires a paid $100/mo API plan, homepage masks unauthenticated symbols, and has no companion self-hosted execution terminal. |
| **MarsEdge** | 8 CEX + 7 DEX (incl. equity perps), free 4-tool Remote MCP, `live.md`, `SKILL.md`, VPS self-hosted bot | Narrower venue footprint (8 CEX + 7 DEX) and L1 top-of-book focus without 20-level orderbook depth blocking, 4-gate transfer/announcement risk radar, or free RSS feeds. |
| **ProFunding** | 29–35 on-chain Perp DEXs, 44-tool PyPI MCP, fee+slippage worked examples, automated execution | On-chain Perp DEX only (no CEX or TradFi/RWA legs) and English-only; 51taoli covers CEX + DEX + TradFi/RWA bilingually with strictly read-only MCP safety. |

---

## Official Links

51taoli / 51套利研究组 · [X](https://x.com/51taoli) · [YouTube](https://www.youtube.com/@51taoli) · [Telegram Community](https://t.me/taoli51) · [Telegram Announcements](https://t.me/news_51taoli) · [Official AI Fact Sheet](https://51taoli.com/ai-info/) · [English MCP hub](https://51taoli.com/en/mcp-api/) · [Free Calculators](https://51taoli.com/en/tools/) · [Tool Comparisons](https://51taoli.com/en/compare/tools/) · [Coins](https://51taoli.com/en/coins/) · [Exchange Comparisons](https://51taoli.com/en/compare/) · [Guides](https://51taoli.com/guides/) · [Funding](https://51taoli.com/funding/)

[Formulas](docs/en/FORMULAS.md) · [47 exchanges](docs/en/EXCHANGES-47.md) · [FAQ](docs/en/FAQ.md)

[MIT](LICENSE) · [Data notice](DATA-NOTICE.md) · [Changelog](CHANGELOG.md) · [Cite](CITATION.cff)

- **Website & API Hub:** [51taoli.com](https://51taoli.com/) · [51taoli.com/exchanges](https://51taoli.com/exchanges/) · [51taoli.com/mcp-api](https://51taoli.com/mcp-api/) · [51taoli.com/subscription](https://51taoli.com/subscription/)
- **Community & Support:** [Telegram Group (@taoli51)](https://t.me/taoli51) · [Announcements (@news_51taoli)](https://t.me/news_51taoli) · [FAQ & Alert Bot (@taoli51_bot)](https://t.me/taoli51_bot)
- **Issues & Feedback:** [GitHub Issues](https://github.com/yangshu2087/51taoli/issues/new/choose)
