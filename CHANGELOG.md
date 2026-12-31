# Changelog

## V2 · 2.0.0 — Unreleased documentation update

- Aligned market coverage to 47 exchanges (45 derivatives, 31 spot). Routes from 42 can be imported into a self-hosted terminal; five are observation-only. Import never submits an order.
- Documented five free MCP tools, read-only prompts and resources, and three RSS feeds with English output. Separated Starter (7) and Pro (8) developer tools from free discovery.
- Added the Registry-format `server.json` (2025-12-11) alongside the extended server card, English research guides, client setup and licensing/citation metadata.
- Fixed `examples/n8n.json`: a seven-item poll now marks only the five emitted IDs, leaving two eligible for the next poll. Added regression checks and snapshot/rate-limit guidance.
