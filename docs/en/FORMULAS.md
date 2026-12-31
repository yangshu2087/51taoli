# How 51taoli calculates spreads and funding

[Market desk](https://51taoli.com/) · [Funding](https://51taoli.com/funding/) · [Coverage](EXCHANGES-47.md) · [FAQ](FAQ.md)

These are worked examples, **not live quotes**. L is the long leg, S the short leg. Normalize contract multipliers and units first. Use synchronized, positive best bids and asks, not last trades or mark prices. Missing or expired input means N/A.

## Opening spread and closing cost

For comparable prices define the signed midpoint difference `D(x,y) = 200 × (x − y) / (x + y)` in percent.

| Action | Executable side at the top of the book | Formula |
| --- | --- | --- |
| Open | Buy L at ask; sell S at bid | `open_spread_pct = D(bid_S, ask_L)` |
| Close | Sell L at bid; buy S back at ask | `close_cost_pct = D(ask_S, bid_L) = −close_spread_pct` |

If L quotes 99.90 / 100 and S quotes 101 / 101.10, opening is **+0.9950%**, but closing immediately costs **+1.1940%**. Subtracting gives roughly **−0.1990 percentage points** before fees. A positive opening spread alone is not profit. For a later exit use the later book; a negative closing cost is favorable, not an absolute value.

## Funding at native intervals

For equal notionals, use signed percentage rates `r` per native interval `h` in hours. At positive funding the long pays and the short receives. An unlevered spot leg has no perpetual funding term; missing perpetual funding is not zero.

- Hourly net rate: `g = r_S / h_S − r_L / h_L`.
- Simple annualized net rate: `g × 24 × 365`. This assumes unchanged rates, no compounding and no leverage adjustment.
- At the **next settlement**, count only legs settling then, with their original signs and intervals. Historical totals use actual settlement events, not this projection.

Example: short +0.12% per 8h and long +0.01% per 1h give **+0.005% per hour**, or **43.8% annualized**. Subtracting the raw prints to claim +0.11% every hour mixes intervals.

## Funding payback in hours

For a positive cost `C` and positive hourly net carry `g`, `hours = C / g`. Use percentages of the same one-leg notional. For negative-entry-spread recovery alone, `C = max(0, −open_spread_pct)`. For round-trip research estimate closing cost minus opening spread plus both legs’ entry and exit fees and slippage. Do not count a cost twice if already using fill prices. Subtract hourly borrowing costs from carry where applicable.

At C = 0.20% and g = 0.005%/h, estimated recovery is **40 hours**. Halve the short rate above to 0.06%/8h and g becomes −0.0025%/h: there is **no finite funding payback** for positive costs. A nonpositive cost needs no recovery. Actual settlements are discrete, not hourly accruals.

## Slippage across up to 20 levels

Walk asks upward to buy or bids downward to sell. At each level take `q_i = min(remaining quantity, available quantity)`. For a fully covered quantity `Q`:

- `VWAP = Σ(price_i × q_i) / Q`.
- Buy slippage: `100 × (VWAP / best_ask − 1)`. Sell slippage: `100 × (1 − VWAP / best_bid)`.

Buying three units against one at 100 and two at 101 gives VWAP 100.6667 and slippage 0.6667%, not the unweighted average 100.50. If only two units are visible across 20 levels, the full three-unit estimate is unavailable. Never extrapolate the last level or assume a zero-cost fill.

## Stablecoin quote differences

The nominal desk comparison treats quote units as 1:1. Let `u_L` and `u_S` be current USD values of one unit of each quote currency.

- Quote FX spread: `D(u_S, u_L)`.
- USD-adjusted opening spread: `D(bid_S × u_S, ask_L × u_L)`. Reprice both legs; adding two rounded percentages is not exact.

At equal nominal prices of 100, with `u_L = 1` and `u_S = 0.998`, the nominal spread is zero but the USD-adjusted spread is about **−0.2002%**. A peg is not a redemption or conversion guarantee. Without valid FX observations, do not infer USD parity.
