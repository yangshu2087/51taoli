# 51taoli — English quickstart

51taoli / 51套利研究组 · [X](https://x.com/51taoli) · [YouTube](https://www.youtube.com/@51taoli) · [Telegram Community](https://t.me/taoli51) · [Telegram Announcements](https://t.me/news_51taoli)

[Full guide](README.md) · [中文](README.zh-CN.md) · [MCP hub](https://51taoli.com/en/mcp-api/) · [11 Local Tools (9 Calculators + 2 Diagnostics)](https://51taoli.com/en/tools/) · [Tool Comparisons](https://51taoli.com/en/compare/tools/) · [AI Fact Sheet](https://51taoli.com/ai-info/) · [Coins](https://51taoli.com/en/coins/) · [Exchange Comparisons](https://51taoli.com/en/compare/) · [Guides](https://51taoli.com/guides/) · [Funding](https://51taoli.com/funding/)

Read-only markets across **47 exchanges (45 derivatives / 31 spot)**. The [self-hosted terminal](https://51taoli.com/download/) accepts one-click route import for **42 exchanges**; **5 are observation-only** (BYDFi, GMTrade, Binance Alpha, BybitFi, GateFi). Import never places an order. Check both legs, the node version and live account permissions.

## Connect via Streamable HTTP

**Free** · `https://mcp.51taoli.com/mcp` · no key. Five independent tools: `get_data_status`, `scan_top_opportunities`, `scan_funding_arbitrage`, `calculate_funding_payback`, `list_exchanges`. Scans use `limit` 1–50 and **no `scope`**. Read-only `prompts` and `resources` are separate capabilities.

**Developer** · `https://api.51taoli.com/developer/mcp` · Bearer API key. Starter: 7 tools; Pro: 8 tools. Use `tools/list` on the selected remote; do not assume the catalogs are additive.

| Client | Free setup |
| --- | --- |
| Claude Code | `claude mcp add --transport http taoli https://mcp.51taoli.com/mcp` |
| Claude Desktop | Settings → Connectors → Add custom connector → paste the free URL and connect without authentication. For local stdio configuration use the bridge below instead. |
| Cursor | In `.cursor/mcp.json`: `{"mcpServers":{"taoli":{"url":"https://mcp.51taoli.com/mcp"}}}` |
| Codex CLI | `codex mcp add taoli --url https://mcp.51taoli.com/mcp` |
| ChatGPT | If enabled for your workspace, turn on Developer mode under Settings → Apps → Advanced settings. Create a custom app with the free MCP URL and **No authentication**. |
| Generic MCP | Select Streamable HTTP, set the free URL without headers, initialize, then request `tools/list`. |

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

## Check the data

Call `get_data_status` first, then `scan_top_opportunities` with `{"limit":3}`. For free REST, try `curl -sS "https://mcp.51taoli.com/v1/funding?limit=3"`. For zero-key machine manifests and a cache-only Markdown snapshot (strictly 0 origin fetches), use `https://mcp.51taoli.com/llms-api.txt`, `https://mcp.51taoli.com/skill.md`, and `https://mcp.51taoli.com/v1/live.md`. An empty list is not a zero rate. Withhold expired results and honor `Retry-After` on HTTP 429.

Three RSS feeds: [signals](https://mcp.51taoli.com/rss/signals.xml?lang=en), [funding](https://mcp.51taoli.com/rss/funding.xml?lang=en), [risk](https://mcp.51taoli.com/rss/risk.xml?lang=en). Append `?lang=en` to any feed for English. n8n templates: [3-feed broadcast](examples/n8n.json), [47-venue risk radar](examples/n8n-risk-radar.json) (post-delivery ack), and [daily funding digest](examples/n8n-daily-digest.json) (post-delivery ack). Standalone configs for all 6 MCP clients live in [`examples/clients/`](examples/clients/README.md). Check publication time and `get_data_status`: delayed, stale or degraded feeds are not live quotes.

## Open-source math tools & 47-exchange research dataset

- [Zero-dependency Node.js MCP stdio bridge (`packages/mcp-bridge/`)](packages/mcp-bridge/README.md): lightweight read-only passthrough strictly allowlisting `https://mcp.51taoli.com/mcp` and `https://api.51taoli.com/developer/mcp` (`TAOLI_API_KEY`).
- [Zero-dependency arbitrage math (`tools/`)](tools/README.md): exact-decimal Python ([`arbitrage_math.py`](tools/arbitrage_math.py)) and TypeScript ([`arbitrage_math.ts`](tools/arbitrage_math.ts)) libraries for spreads, 20-level VWAP slippage, cross-interval (`1h`/`2h`/`4h`/`8h`) funding payback, and stablecoin FX decomposition.
- [47-exchange research dataset (`datasets/`)](datasets/DATASET_CARD.md): zero-commercial-link [`exchanges_47_research.csv`](datasets/exchanges_47_research.csv), [`exchanges_47_research.json`](datasets/exchanges_47_research.json), Kaggle-ready [`kaggle_verify.ipynb`](datasets/kaggle_verify.ipynb) (missing VIP0 maker fees left empty/`null`), and Research #03 schema [`research_03_schema.json`](datasets/research_03_schema.json).

[Formulas](docs/en/FORMULAS.md) · [47 exchanges](docs/en/EXCHANGES-47.md) · [FAQ](docs/en/FAQ.md)

[AI index](llms.txt) · [API contract](llms-api.txt) · [Agent Skill](SKILL.md) · [OpenAPI](openapi.yaml) · [Registry manifest](server.json) · [Extended card](mcp/server-card.json) · [Product docs](docs/README.md)

[MIT](LICENSE) · [Data notice](DATA-NOTICE.md) · [Changelog](CHANGELOG.md) · [Cite](CITATION.cff)
