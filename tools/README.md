# 51taoli Zero-Dependency Arbitrage Math Library (`tools/`)

**51taoli / 51套利研究组** · [Canonical Formulas](../docs/en/FORMULAS.md) · [47-Exchange Dataset](../datasets/DATASET_CARD.md) · [MIT Code License](../LICENSE) · [Data Notice](../DATA-NOTICE.md)

Standalone, zero-dependency, **exact-decimal** recalculation libraries in **Python 3.9+** (`decimal.Decimal`) and **TypeScript / Node.js 22+** (`BigInt`-backed `ExactDecimal` with 28 significant digits and `ROUND_HALF_EVEN`).

Use these modules to independently verify spreads, 20-level VWAP taker slippage, cross-interval funding carry, four-leg fee payback hours, and stablecoin quote FX decomposition offline — with **zero external packages** and **zero IEEE-754 floating-point drift**.

> **Read-only research utilities only.** Missing (`null` / `None`) inputs are never coerced to zero; insufficient 20-level depth never extrapolates the last level; nonpositive carry never produces a finite payback for positive costs.

---

## Files

| File | Runtime | Description |
| --- | --- | --- |
| [`arbitrage_math.py`](arbitrage_math.py) | Python 3.9+ stdlib | Exact `Decimal` implementation of all 4 arbitrage formula families |
| [`test_arbitrage_math.py`](test_arbitrage_math.py) | `python3 -m unittest` | Unit tests verifying worked examples, 20-level cap, and missing-is-not-zero invariants |
| [`arbitrage_math.ts`](arbitrage_math.ts) | Node.js 22+ (`--experimental-strip-types`) | Exact `ExactDecimal` (`BigInt`) implementation with identical math semantics |
| [`test_arbitrage_math.ts`](test_arbitrage_math.ts) | `node --experimental-strip-types --test` | Native `node:test` parity tests mirroring Python test cases |

---

## Implemented Capabilities

1. **Opening Spread & Signed Closing Cost** (`calculate_spreads` / `calculateSpreads`):
   - Signed midpoint difference `D(x, y) = 200 × (x − y) / (x + y)` in percent.
   - `open_spread_pct = D(short_bid, long_ask)` (buy long at ask, sell short at bid).
   - `close_cost_pct = D(short_ask, long_bid) = −close_spread_pct` (preserves sign; never absolute value).
2. **20-Level Orderbook VWAP & Taker Slippage** (`simulate_orderbook_slippage`, `simulate_two_leg_open` / `simulateOrderbookSlippage`, `simulateTwoLegOpen`):
   - Walks asks ascending (`buy`) or bids descending (`sell`), capped at `max_levels <= 20`.
   - Supports sizing by `target_base_qty` or `target_quote_notional`.
   - Returns `fully_filled = False` and `vwap = None`, `slippage_pct = None` when depth is insufficient (never extrapolates).
3. **Cross-Interval (`1h` / `4h` / `8h`) Funding Annualization & Four-Leg Fee Payback** (`calculate_funding_carry`, `calculate_funding_payback` / `calculateFundingCarry`, `calculateFundingPayback`):
   - Preserves native settlement intervals (`hourly_net = r_S / h_S − r_L / h_L`, simple APR `= hourly_net × 8760`).
   - Unlevered `spot` legs contribute `0` perpetual funding; missing `perp` funding returns `available = False` (never `0`).
   - Sums four explicit fee legs (`long_open`, `short_open`, `long_close`, `short_close`) plus optional entry spread cost, slippage cost, and hourly borrow cost.
4. **Stablecoin Quote FX Decomposition** (`decompose_stablecoin_spread` / `decomposeStablecoinSpread`):
   - Separates nominal spread `D(bid_S, ask_L)` from quote FX spread `D(u_S, u_L)` across `USDT`, `USDC`, `FDUSD`, or any quote pair.
   - Reprices both legs in USD (`D(bid_S × u_S, ask_L × u_L)`) and reports the exact non-linear interaction residual.
   - Missing FX observations (`u_L` or `u_S` is null) never default to 1:1 USD parity.

---

## Quick Usage & Verification

### Run Tests Locally

```bash
# Python unit tests (zero third-party packages)
python3 -m unittest discover -s tools -p "test_*.py" -v

# TypeScript unit tests (Node.js 22+, zero npm packages)
node --experimental-strip-types --test tools/test_arbitrage_math.ts
```

### Python Example

```python
from tools.arbitrage_math import (
    FundingLeg,
    calculate_funding_payback,
    calculate_spreads,
    decompose_stablecoin_spread,
    quantize_decimal,
    simulate_orderbook_slippage,
)

spreads = calculate_spreads(long_bid="99.90", long_ask="100", short_bid="101", short_ask="101.10")
print("Open:", quantize_decimal(spreads.open_spread_pct, 4), "%")      # 0.9950 %
print("Close cost:", quantize_decimal(spreads.close_cost_pct, 4), "%") # 1.1940 %

slip = simulate_orderbook_slippage([("100", "1"), ("101", "2")], side="buy", target_base_qty="3")
print("VWAP:", quantize_decimal(slip.vwap, 4), "Slippage:", quantize_decimal(slip.slippage_pct, 4), "%")

payback = calculate_funding_payback(
    long_leg=FundingLeg("perp", "0.01", "1"),
    short_leg=FundingLeg("perp", "0.12", "8"),
    long_open_fee_pct="0.05",
    short_open_fee_pct="0.05",
    long_close_fee_pct="0.05",
    short_close_fee_pct="0.05",
)
print("Payback hours:", payback.payback_hours)  # 40

fx = decompose_stablecoin_spread(
    long_ask="100",
    short_bid="100",
    long_quote_usd="1",
    short_quote_usd="0.998",
    long_quote_currency="USDC",
    short_quote_currency="USDT",
)
print("USD-adjusted open:", quantize_decimal(fx.usd_adjusted_open_spread_pct, 4), "%")  # -0.2002 %
```

### TypeScript Example (Node.js 22+)

```ts
import { calculateFundingPayback, calculateSpreads } from "./arbitrage_math.ts";

const spreads = calculateSpreads({ longBid: "99.90", longAsk: "100", shortBid: "101", shortAsk: "101.10" });
console.log("Open %:", spreads.openSpreadPct?.toFixed(4)); // 0.9950

const payback = calculateFundingPayback({
  longLeg: { legType: "perp", ratePct: "0.01", intervalHours: "1" },
  shortLeg: { legType: "perp", ratePct: "0.12", intervalHours: "8" },
  longOpenFeePct: "0.05",
  shortOpenFeePct: "0.05",
  longCloseFeePct: "0.05",
  shortCloseFeePct: "0.05",
});
console.log("Payback hours:", payback.paybackHours?.toString()); // 40
```

---

## 简体中文速览

`tools/` 提供 **0 外部依赖** 的 Python 与 TypeScript 精确十进制套利复算库，与 [公式文档](../docs/en/FORMULAS.md) 口径完全一致：
- **开差与带符号清差**：使用十进制精确计算 `200 × (x − y) / (x + y)`，保留清差正负号，绝不取绝对值。
- **20 档盘口 VWAP 滑点**：支持按基础币数量或计价名义本金遍历最多 20 档盘口；深度不足直接返回不可用（`None`/`null`），绝不外推最后一档。
- **跨周期资金费与四边手续费回本**：保留 `1h` / `4h` / `8h` 原始结算周期，缺失永续费率或任一边手续费均返回不可用（缺失不等于零），净费率不为正时不给出有限回本小时数。
- **稳定币汇差拆分**：针对 `USDT` / `USDC` / `FDUSD` 等不同计价腿，分别给出名义开差、稳定币汇差、美元重定价开差与非线性交叉余项；缺少汇率观测时绝不默认 1:1 锚定。

本目录代码按 [MIT 许可](../LICENSE) 开源；与行情数据使用边界见 [DATA-NOTICE.md](../DATA-NOTICE.md)。
