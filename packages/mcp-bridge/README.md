# 51taoli — Zero-Dependency Read-Only MCP stdio Bridge

**51taoli / 51套利研究组** · [MCP & API Hub](https://51taoli.com/mcp-api/) · [English Hub](https://51taoli.com/en/mcp-api/) · [MIT License](../../LICENSE) · [Data Notice](../../DATA-NOTICE.md)

A lightweight, **zero-dependency** Node.js 20+ CLI bridge that forwards local stdio JSON-RPC 2.0 MCP traffic to 51taoli's official Streamable HTTP MCP remotes — ideal for stdio-only desktop clients (such as Claude Desktop local config) without installing third-party bridge trees.

## Security & Scope

- **Strict remote allowlist:** Only allows `https://mcp.51taoli.com/mcp` (Free Edge, 5 read-only tools, no key) and `https://api.51taoli.com/developer/mcp` (Paid Developer, Starter 7 / Pro 8 tools via `TAOLI_API_KEY`). Any other URL or HTTP downgrade is rejected.
- **Zero secret leakage:** `TAOLI_API_KEY` is never sent to the free remote, never printed to stdout/stderr, and never written to disk.
- **Read-only & timeout-protected:** Default `15s` request timeout (`--timeout-ms`), full `MCP-Protocol-Version` and `Mcp-Session-Id` propagation, and clean JSON-RPC 2.0 / SSE forwarding.

## Usage

Prefer the free remote URL directly when your client supports Streamable HTTP. For stdio, use the script in this repository; no npm install is needed. The script waits for JSON-RPC on stdin.

### Free Edge Remote (No API Key, 5 Tools)

```bash
# From the root of the downloaded or cloned repository (Node.js 20+)
node packages/mcp-bridge/bin/taoli-mcp-bridge.mjs
```

### Paid Developer Remote (Starter 7 / Pro 8 Tools)

```bash
export TAOLI_API_KEY="td1.<account_id>.<secret>"
node packages/mcp-bridge/bin/taoli-mcp-bridge.mjs --url https://api.51taoli.com/developer/mcp
```

### Claude Desktop `claude_desktop_config.json` Snippet

Replace the sample script path with its absolute path on your computer. If Desktop cannot find `node`, use the full path to the Node.js executable. Restart Desktop, confirm `tools/list` returns five free tools and call `get_data_status` with `{}`.

```json
{
  "mcpServers": {
    "taoli": {
      "command": "node",
      "args": ["/absolute/path/to/51taoli/packages/mcp-bridge/bin/taoli-mcp-bridge.mjs", "--url", "https://mcp.51taoli.com/mcp"]
    }
  }
}
```

## Run Local Tests

```bash
node --test packages/mcp-bridge/test/bridge.test.mjs
```
