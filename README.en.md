<p align="center"><img src="assets/brand/51taoli-logo-horizontal.jpg" alt="51taoli" width="440"></p>

# 51taoli — Cross-market arbitrage research

**Compare cross-exchange spreads, funding rates and dual-asset ratios. Study history, set alerts, and use a separate self-hosted terminal when you choose to execute.**

[**Open 51taoli →**](https://51taoli.com) · [**Markets →**](https://51taoli.com/markets) · [**Community →**](https://t.me/taoli51) · [**中文完整指南**](README.md)

51taoli (also written **51TaoLi** or **51套利**) brings cryptocurrency spot markets, perpetual futures and TradFi/RWA products into a common research workflow. The product UI and detailed guides are currently Chinese-first. [Public step-by-step guides](https://51taoli.com/community) include screenshots, worked explanations and feature links; no sign-in is required to read them.

![Cross-exchange market table with long and short legs, spreads and funding](assets/screenshots/markets.jpg)

## What can I explore?

| Feature | What it helps you do | Guide |
| --- | --- | --- |
| Cross-exchange markets | Filter assets, venues, route types and research signals | [Markets](docs/MARKETS.md) |
| Funding rates | Compare native intervals, next settlement events and historical funding | [Funding](docs/FUNDING.md) |
| Dual-asset research | Compare BTC/ETH, metals, stock pairs or a custom pair | [Dual assets](docs/DUAL.md) |
| History and backtesting | Inspect historical spreads, conditional results and cost assumptions | [History](docs/HISTORY-AND-BACKTEST.md) |
| Market alerts | Watch a defined object and condition without continuously refreshing | [Monitoring](docs/MONITORING.md) |
| Market information | Check exchange announcements, deposit/withdrawal status and lending | [Information](docs/INFORMATION.md) |
| TradFi / RWA | Distinguish tokenized products, derivatives and traditional securities | [TradFi](docs/TRADFI.md) |
| Subscription & account | Compare Free / Starter / Pro tiers, redeem codes and referrals | [Subscription](docs/SUBSCRIPTION.md) |
| Personal trading terminal | Install a separate node on your own Linux server | [Trader](docs/TRADER.md) |

## Start with a route, not just a percentage

1. Choose an asset and the exact long and short products.
2. Check opening/closing quotes, timestamps and historical coverage.
3. Review funding, liquidity, fees and borrowing requirements.
4. Set a monitor, or bring a supported route into your own terminal for confirmation.

Theoretical spreads are not executable profit. Historical optimization is a retrospective calculation, not a live trading track record.

## Route types

The first letter is the **long** leg; the second is the **short** leg.

- **S**: cryptocurrency spot.
- **F**: futures or perpetual derivatives, including stock perpetuals.
- **T**: TradFi/RWA spot-type products.
- Routes: **FF, SF, FS, SS, TF, FT and TT**.

```text
Opening spread (%)      = 200 × (short bid − long ask) / (short bid + long ask)
Closing cost spread (%) = 200 × (short ask − long bid) / (short ask + long bid)
```

Closing cost spread retains its sign; it is not an absolute value. Missing quotes are unavailable, not zero. [Concepts and worked example](docs/CONCEPTS.md)

## Funding and relative prices

Funding keeps the exchange's original settlement interval. “Estimated next net receipt” is a funding estimate for the relevant settlement event, not total profit after fees and slippage.

![Dual-asset BTC ETH ratio and historical chart](assets/screenshots/dual.jpg)

Dual-asset ratios compare two assets. They are different from same-asset cross-exchange spread percentages and are not returns. [Glossary](docs/GLOSSARY.md)

## Market sources

- **Core live venues (7)**: **Binance, OKX, Bybit, Bitget, Gate, Hyperliquid and Aster** (exchange announcements, deposit/withdrawal status and lending mainly cover the first five).
- **Staged expansion sources (5)**: **HTX, KuCoin, Lighter, Lighter RH and Arcus** are being integrated in stages subject to catalog and live verification, and do not imply full production coverage across every product. Actual availability is always shown on the live website.

## Research platform vs. personal terminal

The website handles research and alerts. The separate trading terminal runs on your own Linux x86_64 server, accessed through HTTPS in a browser. Route import and a saved paused card are not an executed order. Account credentials belong in your own node, never in public issues or Telegram messages.

[Installation guide](https://51taoli.com/download) · [Subscription](https://51taoli.com/subscription) · [FAQ](docs/FAQ.md) · [Search by keyword](docs/SEARCH.md)

## Get help

- Website: [51taoli.com](https://51taoli.com)
- Community: [@taoli51](https://t.me/taoli51)
- Announcements: [@news_51taoli](https://t.me/news_51taoli)
- Reviewed FAQ assistant: [@taoli51_bot](https://t.me/taoli51_bot)
- Feedback: [GitHub Issues](https://github.com/yangshu2087/51taoli/issues/new/choose)

<sub>Screenshots show the actual interface (see [Interface Guide](docs/INTERFACE.md) for capture date; docs last reviewed: 2026-12-09); live values and entitlements may change.</sub>
