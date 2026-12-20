<p align="center"><img src="assets/brand/51taoli-logo-horizontal.jpg" alt="51taoli · Cross-Market Arbitrage MCP & API" width="440"></p>

# 51taoli — Cross-Exchange Arbitrage MCP, REST API & Market Intelligence

**Connect your AI assistant in 30 seconds with zero sign-up. Discover cross-exchange spreads, native-interval funding opportunities, and V2 strong signals across 12 venues — then upgrade for full-market 3,000+ asset queries, risk intelligence, and real-time Telegram/Lark alerts.**

[**MCP & API Hub →**](https://51taoli.com/mcp-api) · [**Open Markets →**](https://51taoli.com/markets) · [**Pricing & Plans →**](https://51taoli.com/subscription) · [**中文完整版 (README.zh-CN.md)**](README.zh-CN.md)

> **Free tier finds opportunities. Paid tiers help verify risk and track them continuously.**  
> Strictly **read-only** research and monitoring — no order execution, no exchange private keys, and no automatic monitor writes.

---

## 30-Second Quick Start for AI Assistants (No API Key Required)

### 1. Copy-paste prompt for Claude / Cursor / Codex / ChatGPT

> Connect to https://mcp.51taoli.com/mcp. Check freshness with get_data_status, then list the top three results each from scan_top_opportunities and scan_funding_arbitrage. Show venues, opening spread or funding per native interval, timestamp and detail/calculator/alert links. Mark missing values N/A. Never trade. If disconnected, walk me through MCP setup.

### 2. Connect via Remote Streamable HTTP MCP

**Free public endpoint (no key, no registration):** `https://mcp.51taoli.com/mcp`  
**Paid professional endpoint (Starter / Pro Bearer key):** `https://api.51taoli.com/developer/mcp`

| Client | Free (No Key) | Paid (Starter / Pro) |
| --- | --- | --- |
| **Claude Code** | `claude mcp add --transport http taoli https://mcp.51taoli.com/mcp` | `claude mcp add --transport http taoli https://api.51taoli.com/developer/mcp --header "Authorization: Bearer <YOUR_KEY>"` |
| **Codex CLI** | `codex mcp add taoli --url https://mcp.51taoli.com/mcp` | `codex mcp add taoli --url https://api.51taoli.com/developer/mcp --bearer-token-env-var TAOLI_API_KEY` |
| **Cursor** (`mcp.json`) | `{"mcpServers":{"taoli":{"url":"https://mcp.51taoli.com/mcp"}}}` | `{"mcpServers":{"taoli":{"url":"https://api.51taoli.com/developer/mcp","headers":{"Authorization":"Bearer <YOUR_KEY>"}}}}` |
| **Generic Streamable HTTP** | `{"type":"streamable-http","url":"https://mcp.51taoli.com/mcp"}` | `{"type":"streamable-http","url":"https://api.51taoli.com/developer/mcp","headers":{"Authorization":"Bearer <YOUR_KEY>"}}` |

> **ChatGPT note:** In ChatGPT Developer Mode with custom MCP support, create an app using `https://mcp.51taoli.com/mcp` with no authentication. Never paste a paid Bearer key directly into chat messages.

---

## Run 3 Live Public Queries Right Now (No Key)

All free endpoints run on Cloudflare Edge over low-latency shared snapshots (no artificial delay) and return absolute deep links back to [51taoli.com](https://51taoli.com) for route details, payoff calculation, and pre-filled alert creation:

```bash
# 1. Top cross-exchange spread opportunities (Top 200 / V2 strong signals)
curl -sS "https://mcp.51taoli.com/v1/opportunities?limit=5"

# 2. Extreme funding-rate arbitrage pairs (native intervals preserved)
curl -sS "https://mcp.51taoli.com/v1/funding?limit=5"

# 3. Real-time V2 strong signals & core risk summary
curl -sS "https://mcp.51taoli.com/v1/signals?limit=5"
```

Need a paid full-market exact query (Starter / Pro)? Note that `/developer/v1/routes` filters by `asset` (not `symbol`):

```bash
curl -sS "https://api.51taoli.com/developer/v1/routes?asset=BTC&limit=5" \
  -H "Authorization: Bearer $TAOLI_API_KEY"
```

See runnable clients in [`examples/query.sh`](examples/query.sh), [`examples/query.py`](examples/query.py), [`examples/query.ts`](examples/query.ts), and [`examples/n8n.json`](examples/n8n.json).

---

## 3 Free Channelized RSS Feeds

Drop these into any RSS reader, n8n workflow, Discord webhook, or Telegram channel bot (edge-cached 30–60s, zero auth):

| Feed | URL | Content |
| --- | --- | --- |
| **V2 Strong Signals** | `https://mcp.51taoli.com/rss/signals.xml` | High-threshold spread signals, sudden spikes, and index deviations |
| **Extreme Funding Rates** | `https://mcp.51taoli.com/rss/funding.xml` | Native-interval extreme funding rates & cross-venue net funding pairs |
| **Core Risk Summary** | `https://mcp.51taoli.com/rss/risk.xml` | Compact high-priority risk highlights from the public signals snapshot |

Import [`examples/n8n.json`](examples/n8n.json) to turn these feeds into an automated Telegram / Discord broadcast with deduplication.

---

## Plans, Quotas & Commercial Licensing

One unified subscription covers **web research + real-time monitoring alerts + REST API & Remote MCP**:

| Capability | Free ($0) | Starter ($19/mo · $199/yr) | Pro ($99/mo · $999/yr) | Commercial ($299+/mo) |
| --- | --- | --- | --- | --- |
| **Core Positioning** | Zero-friction opportunity discovery | Automated tracking & AI-assisted verification | Full-market scanning & multi-channel automation | Commercial redistribution & SLA |
| **Web Research** | Guest: Top 200 across 12 venues; Signed-in: basic full market | Full research pages, 20-level depth, backtest, dual-asset, announcements/transfers/lending | All Starter web research capabilities | By contract |
| **Remote MCP & REST API** | No-key edge layer: `get_data_status`, `scan_top_opportunities`, `scan_funding_arbitrage` (Top 200 & V2 summaries, no artificial delay) | Personal Bearer key: full-market 3,000+ asset exact routes (`search_routes` / `get_route`), official 1/3/7d `get_settled_funding`, single-asset `get_asset_risk_intel` | Pro Bearer key: full-market `scan_top_opportunities` / `scan_funding_arbitrage`, `get_history_rankings`, batch `get_asset_risk_intel` | Custom high-frequency / white-label access |
| **Rate & Daily Quota** | Edge fair-use rate limit | **20 req/min · 1,500 req/UTC day** | **60 req/min · 15,000 req/UTC day** | Contract custom |
| **Alerts & Delivery** | 3 public RSS feeds + public Telegram channel | **10 monitors · 2 targets** (Telegram `@taoli51_bot` DM & daily digest + Lark/Feishu) | **100 monitors · 5 targets** (Telegram + Lark/Feishu + Phase 2 signed Webhook) | Contract custom |
| **Perks & Billing** | — | Stripe monthly/annual, redeem codes, referrals | Annual includes 10 Starter 1-month gift codes | Invoice / commercial agreement |

- **Quota disclaimer:** Listed per-minute and UTC-day numbers are **personal upper caps**, subject to fair-use policies and global capacity protection.
- **Commercial redistribution ($299+/month):** Republishing 51taoli market data, snapshots, or feeds inside third-party paid apps, bots, terminals, SaaS products, or white-label services requires a separate commercial agreement. Contact us via [51taoli.com/subscription#commercial](https://51taoli.com/subscription#commercial).

---

## Repository Map & Integration Artifacts

This repository (`51taoli-public`) is the **single official open integration hub** for 51taoli:

| Path | Purpose |
| --- | --- |
| [`llms.txt`](llms.txt) | Concise machine-readable site, endpoint, and MCP guide for AI agents |
| [`openapi.yaml`](openapi.yaml) | OpenAPI 3.1 specification for both Free Edge (`/v1/*`) and Paid Developer (`/developer/v1/*`) APIs |
| [`mcp/server-card.json`](mcp/server-card.json) | Standard MCP directory card for Glama, mcp.so, and Official MCP Registry |
| [`examples/query.py`](examples/query.py) | Runnable Python client supporting both Free and Paid modes |
| [`examples/query.ts`](examples/query.ts) | Runnable TypeScript / Node 20+ client supporting both Free and Paid modes |
| [`examples/query.sh`](examples/query.sh) | Runnable shell / curl quickstart for Free and Paid endpoints |
| [`examples/n8n.json`](examples/n8n.json) | Importable n8n workflow template (RSS → Telegram / Discord community broadcast) |
| [`recipes/funding-arbitrage.md`](recipes/funding-arbitrage.md) | Playbook: scanning native-interval funding arbitrage and verifying 1/3/7d settlements |
| [`recipes/spread-alert.md`](recipes/spread-alert.md) | Playbook: discovering V2 spread signals and pre-filling web/Telegram monitors |
| [`recipes/risk.md`](recipes/risk.md) | Playbook: AI pre-trade risk checklist (announcements, deposit/withdraw halts, lending) |
| [`docs/README.md`](docs/README.md) | Full product guides, screenshots, formulas, and FAQ (Chinese-first) |

---

## Market Coverage & Product Workflow

![Cross-exchange market table with long and short legs, spreads and funding](assets/screenshots/markets.jpg)

- **Core live venues (7):** Binance, OKX, Bybit, Bitget, Gate, Hyperliquid, and Aster (exchange announcements, deposit/withdrawal status, and lending mainly cover the first five).
- **Staged expansion venues (5):** HTX, KuCoin, Lighter, Lighter RH, and Arcus are rolled out in stages subject to live catalog and verification; actual live coverage is always shown on [51taoli.com](https://51taoli.com).
- **Route types:** `FF` (perp–perp), `SF` / `FS` (spot–perp), `SS` (spot–spot), and `TF` / `FT` / `TT` (TradFi/RWA spot legs).
- **Research vs. execution:** 51taoli handles market intelligence, backtesting, AI queries, and alerts. When you decide to execute, use the separate self-hosted personal terminal [`51taoli-trader`](https://51taoli.com/download) on your own server.

---

## Open-Source Boundary, Licensing & Compliance

- **What is open vs. closed:** Only integration specifications (`openapi.yaml`, `llms.txt`, `mcp/server-card.json`), runnable client examples, recipes, and public guides are published in this repository. The 12-venue data collection cluster, core indexing and arbitrage engine, risk-intelligence computation, billing system, and production deployment configurations are **strictly closed-source**.
- **License boundary:** Sample code in [`examples/`](examples/query.py) is provided under the **MIT License**. **This code license does NOT grant commercial redistribution rights** for 51taoli market data, snapshots, RSS feeds, or API responses. Commercial redistribution requires a separate agreement starting at **$299+/month** ([details](https://51taoli.com/subscription#commercial)).
- **Read-only guarantee:** Every MCP tool and REST endpoint is strictly **read-only**. 51taoli never places orders, never handles exchange API secrets, and never writes alerts automatically from an AI query — deep links only pre-fill `/monitor` for explicit user review and confirmation.
- **Data honesty & risk disclaimers:**
  - **Missing is not zero:** `null`, `N/A`, or missing fields mean data is unavailable or expired — never zero fee, zero funding, or zero risk.
  - **Public lending capacity is not personal quota:** Public exchange borrowable capacity and reference interest rates do not guarantee what your individual account can borrow.
  - **Quotes are not guaranteed profit:** Opening/closing spreads, estimated next net funding, and historical rankings are analytical snapshots and retrospective calculations, not executable live returns.
- **Security:** Never share API keys, exchange secrets, or account credentials in public GitHub issues or Telegram chats. See [`SECURITY.md`](SECURITY.md).

---

## Official Links

- **Website & API Hub:** [51taoli.com](https://51taoli.com) · [51taoli.com/mcp-api](https://51taoli.com/mcp-api) · [51taoli.com/subscription](https://51taoli.com/subscription)
- **Community & Support:** [Telegram Group (@taoli51)](https://t.me/taoli51) · [Announcements (@news_51taoli)](https://t.me/news_51taoli) · [FAQ & Alert Bot (@taoli51_bot)](https://t.me/taoli51_bot)
- **Issues & Feedback:** [GitHub Issues](https://github.com/yangshu2087/51taoli/issues/new/choose)
