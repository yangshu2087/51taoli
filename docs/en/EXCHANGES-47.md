# Which exchanges does 51taoli cover?

**47 exchanges** provide market coverage: **45 derivatives / 31 spot**. These categories overlap. **42** support one-click route import into the self-hosted terminal and **5** are observation-only. Import is not order execution.

[Live directory](https://51taoli.com/exchanges/) · [Public JSON](https://api.51taoli.com/v2/public/exchanges) · [FAQ](FAQ.md)

| Market tier | Import eligible (42) | Observation only (5) |
| --- | --- | --- |
| T1 · 7 | Binance, OKX, Bybit, Bitget, Gate, Hyperliquid, Aster | None |
| T2 · 9 | HTX, Kraken, Backpack, KuCoin, Nado, Arcus, Lighter, MEXC, Lighter RH | None |
| T3 · 16 | BingX, CoinW, XT, LBank, Toobit, WEEX, Bitunix, Crypto.com, Pionex, BloFin, Phemex, Bitfinex, WhiteBIT, Bitrue, Ourbit | BYDFi |
| T4 · 13 | EdgeX, Paradex, Extended, GMX, PopDEX, Pacifica, ApeX, Variational, Ondo Perps, QFEX, OKX DEX | GMTrade, Binance Alpha |
| T5 · 2 | None | BybitFi, GateFi |

## Check three different things

1. **Market coverage.** Use free MCP `list_exchanges` or `GET /v2/public/exchanges` on `api.51taoli.com`. Inspect `perp_supported`, `spot_supported` and `operational_status`. Listing does not guarantee fresh quotes, full depth, announcements or transfers for every asset.
2. **Route import.** Check `trader_route_import_supported` on **both** legs. A true flag is necessary but not sufficient: the node must also recognize the instruments, multipliers and route. Never substitute a similarly named market to bypass a block.
3. **Live permissions.** The [self-hosted terminal](https://51taoli.com/download/) receives parameters for review. A saved card starts paused. Confirm account mode, permissions, available margin, liquidity and local restrictions independently. Neither MCP nor REST submits orders or needs exchange credentials.

Market tiers describe coverage, not safety ratings or subscription plans. In particular, related brands can have separate margin accounts. [How to compare two legs](FORMULAS.md).
