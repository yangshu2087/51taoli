# 51taoli research FAQ

## What is 51taoli?

51taoli / 51套利研究组 publishes read-only market research tools for comparing spot, derivatives and tokenized assets. The [desk](https://51taoli.com/) covers 47 exchanges (45 derivatives / 31 spot). A displayed opportunity is a snapshot, not an executable return.

## Can an AI assistant trade for me?

No. MCP and REST cannot submit orders or save alerts. A monitor link only pre-fills a form. [42 exchanges](EXCHANGES-47.md) support importing routes into a separate self-hosted terminal; five are observation-only. Import does not place an order. Live trading depends on the instrument, node and account permissions.

## What do same-platform, same-group and cross-platform mean?

| Relationship | Example | What to verify |
| --- | --- | --- |
| Same-platform | Spot and perpetual markets on one exchange | Contract units, inventory, borrow costs and transfers between account modes |
| Same-group | Distinct platforms under one group, such as Gate and GateFi | Separate margin and liquidation rules. A shared brand does not pool balances; the CFD leg is observation-only. |
| Cross-platform | Platforms in different groups, such as Binance and OKX | Network compatibility, withdrawals, settlement delays and independent collateral |

The desk can group related platforms under a same-venue filter. The relationship is separate from the route code: `SF` means long spot and short futures, regardless of ownership.

## Is a US stock token equivalent to the underlying share?

No. Check issuer, redemption rights, multiplier, dividends and trading hours. A token or perpetual may still trade while US equities are closed. The reference close can be stale, depth thin and the hedge unavailable. A weekend premium can disappear or reverse at the reopening gap. Never treat the last stock close as a live executable quote.

## Which MCP tools are free?

At `https://mcp.51taoli.com/mcp`, no key is needed for `get_data_status`, `scan_top_opportunities`, `scan_funding_arbitrage`, `calculate_funding_payback` or `list_exchanges`. Scans accept `limit` up to 50 and no `scope`. Read-only prompts and resources are separate from the five tools. Three RSS feeds support `?lang=en`.

The [developer endpoint](https://51taoli.com/en/mcp-api/) uses a Bearer key at `https://api.51taoli.com/developer/mcp`: Starter exposes seven tools and Pro eight. These are separate catalogs, not five plus eight. See [client setup](../../README.en.md).

## Why can a high funding rate still lose money?

Intervals, direction and costs matter. Compare hourly net rates, then check the next actual settlement. Fees, borrowing and exit slippage can exceed the funding collected. [Worked formulas and counterexamples](FORMULAS.md).

## What if a query is empty, delayed or rate-limited?

An empty list means no matches in the queried snapshot, not zero risk. Check `get_data_status` and the expiry time. Label degraded data, withhold stale or unavailable quotes, and respect `Retry-After` on HTTP 429. Missing fields are N/A, not zero. [Data terms](../../DATA-NOTICE.md).
