# MCP Client Configurations (`examples/clients/`)

**51taoli / 51套利研究组** · [Free MCP (`https://mcp.51taoli.com/mcp`)](https://51taoli.com/mcp-api/) · [Registry Manifest](../../server.json) · [Extended Server Card](../../mcp/server-card.json)

Drop-in configuration templates for the 6 primary MCP clients covering **47 exchanges (45 perp + 31 spot, 42 import-eligible / 5 observation-only)**. Every endpoint is strictly **read-only** (never places orders, never collects exchange secrets).

## Free vs. Paid Remotes

- **Free Edge Remote (`https://mcp.51taoli.com/mcp`, no API key):** 5 independent read-only tools (`get_data_status`, `scan_top_opportunities`, `scan_funding_arbitrage`, `calculate_funding_payback`, `list_exchanges`), scan `limit` 1–50, **no `scope`**. Read-only `prompts` and `resources` are separate capabilities.
- **Paid Developer Remote (`https://api.51taoli.com/developer/mcp`, Bearer `TAOLI_API_KEY`):** Starter 7 tools / Pro 8 tools. Call `tools/list` on your selected remote; catalogs are not additive.

## Client Files

| Client | Config File | Target Path / Setup |
| --- | --- | --- |
| **Claude Code** | [`claude-code.json`](claude-code.json) | Copy to project `.mcp.json` or run `claude mcp add --transport http taoli https://mcp.51taoli.com/mcp` |
| **Claude Desktop** | [`claude-desktop.json`](claude-desktop.json) | Prefer Settings → Connectors → `https://mcp.51taoli.com/mcp` (no auth). For stdio instead, use Node.js 20+, replace the example path with the absolute path to the [local bridge](../../packages/mcp-bridge/README.md), merge into `claude_desktop_config.json` and restart. |
| **Cursor** | [`cursor.json`](cursor.json) | Copy/merge into `.cursor/mcp.json` |
| **Codex CLI** | [`codex-cli.toml`](codex-cli.toml) | Merge into `~/.codex/config.toml` or run `codex mcp add taoli --url https://mcp.51taoli.com/mcp` |
| **ChatGPT** | [`chatgpt.json`](chatgpt.json) | Developer mode custom app settings (`Settings -> Apps -> Advanced settings -> Developer mode`) |
| **Generic MCP** | [`generic-mcp.json`](generic-mcp.json) | Streamable HTTP remote URLs, headers, and sample JSON-RPC 2.0 `initialize` / `tools/list` payloads |

## Paid Developer Mode (Starter 7 / Pro 8 Tools)

Never paste `TAOLI_API_KEY` into public chats or commit it to Git:

- **Claude Code:** `claude mcp add --transport http taoli-paid https://api.51taoli.com/developer/mcp --header "Authorization: Bearer $TAOLI_API_KEY"`
- **Codex CLI:** uncomment `[mcp_servers.taoli-paid]` in [`codex-cli.toml`](codex-cli.toml) or run `codex mcp add taoli-paid --url https://api.51taoli.com/developer/mcp --bearer-token-env-var TAOLI_API_KEY`
- **Cursor:** add `"taoli-paid": {"url": "https://api.51taoli.com/developer/mcp", "headers": {"Authorization": "Bearer ${env:TAOLI_API_KEY}"}}` inside `mcpServers`
- **Generic MCP:** send `Authorization: Bearer $TAOLI_API_KEY` only to `https://api.51taoli.com/developer/mcp`
