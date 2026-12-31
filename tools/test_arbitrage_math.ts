/**
 * Unit tests for tools/arbitrage_math.ts (Node.js 22+ built-in node:test, zero dependencies).
 * Run with: node --experimental-strip-types --test tools/test_arbitrage_math.ts
 */
import assert from "node:assert/strict";
import test from "node:test";

import {
  ExactDecimal,
  calculateFundingCarry,
  calculateFundingPayback,
  calculateSpreads,
  decomposeStablecoinSpread,
  signedMidpointDiffPct,
  simulateOrderbookSlippage,
  simulateTwoLegOpen,
} from "./arbitrage_math.ts";

test("ExactDecimal avoids IEEE-754 float drift", () => {
  const sum = ExactDecimal.from("0.1").add("0.2");
  assert.equal(sum.toString(), "0.3");
  assert.equal(ExactDecimal.from("1").div("3").toFixed(6), "0.333333");
  assert.equal(ExactDecimal.from("2.5").toFixed(0), "2"); // ROUND_HALF_EVEN
  assert.equal(ExactDecimal.from("3.5").toFixed(0), "4"); // ROUND_HALF_EVEN
});

test("calculateSpreads matches docs/en/FORMULAS.md worked example", () => {
  const res = calculateSpreads({
    longBid: "99.90",
    longAsk: "100",
    shortBid: "101",
    shortAsk: "101.10",
  });
  assert.equal(res.openSpreadPct?.toFixed(4), "0.9950");
  assert.equal(res.closeCostPct?.toFixed(4), "1.1940");
  assert.equal(res.closeSpreadPct?.toFixed(4), "-1.1940");
  assert.equal(res.roundTripGrossPct?.toFixed(4), "-0.1990");

  // Signed negative closing cost is preserved (never abs)
  const favorableClose = calculateSpreads({ longBid: "101", shortAsk: "100" });
  assert.equal(favorableClose.openSpreadPct, null);
  assert.equal(favorableClose.closeCostPct?.toFixed(4), "-0.9950");
  assert.equal(favorableClose.closeSpreadPct?.toFixed(4), "0.9950");

  // Missing != zero; non-positive throws
  assert.equal(signedMidpointDiffPct(null, "100"), null);
  assert.throws(() => signedMidpointDiffPct("0", "100"), RangeError);
  assert.throws(() => signedMidpointDiffPct("-1", "100"), RangeError);
});

test("simulateOrderbookSlippage matches FORMULAS.md and enforces 20-level cap", () => {
  const buy = simulateOrderbookSlippage(
    [
      ["101", "2"],
      ["100", "1"],
    ],
    { side: "buy", targetBaseQty: "3" },
  );
  assert.equal(buy.fullyFilled, true);
  assert.equal(buy.bestPrice?.toString(), "100");
  assert.equal(buy.vwap?.toFixed(4), "100.6667");
  assert.equal(buy.slippagePct?.toFixed(4), "0.6667");
  assert.equal(buy.levelsConsumed, 2);

  // 25 bid levels: only top 20 are considered
  const bids: Array<[string, string]> = Array.from({ length: 25 }, (_, i) => [String(100 - i), "1"]);
  const full20 = simulateOrderbookSlippage(bids, { side: "sell", targetBaseQty: "20" });
  assert.equal(full20.fullyFilled, true);
  assert.equal(full20.levelsConsidered, 20);
  assert.equal(full20.vwap?.toString(), "90.5");
  assert.equal(full20.slippagePct?.toString(), "9.5");

  // 21 units exceeds 20-level cap -> never extrapolates
  const short = simulateOrderbookSlippage(bids, { side: "sell", targetBaseQty: "21" });
  assert.equal(short.fullyFilled, false);
  assert.equal(short.vwap, null);
  assert.equal(short.slippagePct, null);
  assert.equal(short.shortfallBaseQty?.toString(), "1");
  assert.equal(short.reason, "insufficient_depth");

  // Quote notional mode
  const byQuote = simulateOrderbookSlippage(bids, { side: "sell", targetQuoteNotional: "199" });
  assert.equal(byQuote.fullyFilled, true);
  assert.equal(byQuote.filledBaseQty.toString(), "2");
  assert.equal(byQuote.vwap?.toString(), "99.5");
  assert.equal(byQuote.slippagePct?.toString(), "0.5");

  // Single-level non-terminating quote fill must have exact 0 slippage (no rounding sign flip)
  const single = simulateOrderbookSlippage([["7", "100"]], { side: "buy", targetQuoteNotional: "100" });
  assert.equal(single.fullyFilled, true);
  assert.equal(single.vwap?.toString(), "7");
  assert.equal(single.slippagePct?.toString(), "0");

  // Exact-depth boundary: 1.000000000000001 * 0.999999999999999 = 1 - 1e-30 < 1 (parity with Python)
  const boundary = simulateOrderbookSlippage(
    [["1.000000000000001", "0.999999999999999"]],
    { side: "buy", targetQuoteNotional: "1" },
  );
  assert.equal(boundary.fullyFilled, false);
  assert.equal(boundary.vwap, null);
  assert.equal(boundary.slippagePct, null);
  assert.equal(boundary.reason, "insufficient_depth");
  assert.equal(boundary.shortfallQuoteNotional?.equals("1e-30"), true);

  // Two-leg simulation
  const twoLeg = simulateTwoLegOpen(
    [
      ["100", "1"],
      ["101", "2"],
    ],
    [
      ["103", "1"],
      ["102", "2"],
    ],
    { targetBaseQty: "3" },
  );
  assert.equal(twoLeg.fullyFilled, true);
  assert.equal(twoLeg.topOfBookOpenSpreadPct?.toFixed(4), "2.9557");
  assert.equal(twoLeg.vwapOpenSpreadPct?.toFixed(4), "1.6420");
});

test("calculateFundingCarry & calculateFundingPayback handle 1h/4h/8h and missing data", () => {
  // Short +0.12%/8h vs Long +0.01%/1h -> +0.005%/h -> 43.8% APR
  const carry = calculateFundingCarry(
    { legType: "perp", ratePct: "0.01", intervalHours: "1" },
    { legType: "perp", ratePct: "0.12", intervalHours: "8" },
  );
  assert.equal(carry.available, true);
  assert.equal(carry.nativeIntervalMismatch, true);
  assert.equal(carry.hourlyNetRatePct?.toString(), "0.005");
  assert.equal(carry.annualizedNetRatePct?.toString(), "43.8");

  // 4-leg fees 0.05% each = 0.20% -> 40 hours
  const ok = calculateFundingPayback({
    longLeg: { legType: "perp", ratePct: "0.01", intervalHours: "1" },
    shortLeg: { legType: "perp", ratePct: "0.12", intervalHours: "8" },
    longOpenFeePct: "0.05",
    shortOpenFeePct: "0.05",
    longCloseFeePct: "0.05",
    shortCloseFeePct: "0.05",
  });
  assert.equal(ok.status, "ok");
  assert.equal(ok.fourLegFeePct?.toString(), "0.2");
  assert.equal(ok.paybackHours?.toString(), "40");

  // Spot long vs 4h perp short
  const sf = calculateFundingCarry(
    { legType: "spot" },
    { legType: "perp", ratePct: "0.04", intervalHours: "4" },
  );
  assert.equal(sf.available, true);
  assert.equal(sf.hourlyNetRatePct?.toString(), "0.01");
  assert.equal(sf.annualizedNetRatePct?.toString(), "87.6");

  // Negative carry -> no finite payback
  const neg = calculateFundingPayback({
    longLeg: { legType: "perp", ratePct: "0.01", intervalHours: "1" },
    shortLeg: { legType: "perp", ratePct: "0.06", intervalHours: "8" },
    longOpenFeePct: "0.05",
    shortOpenFeePct: "0.05",
    longCloseFeePct: "0.05",
    shortCloseFeePct: "0.05",
  });
  assert.equal(neg.status, "no_finite_payback");
  assert.equal(neg.paybackHours, null);

  // Missing fee leg -> unavailable (missing != zero)
  const missingFee = calculateFundingPayback({
    longLeg: { legType: "perp", ratePct: "0.01", intervalHours: "1" },
    shortLeg: { legType: "perp", ratePct: "0.12", intervalHours: "8" },
    longOpenFeePct: null,
    shortOpenFeePct: "0.05",
    longCloseFeePct: "0.05",
    shortCloseFeePct: "0.05",
  });
  assert.equal(missingFee.status, "unavailable");
  assert.equal(missingFee.paybackHours, null);

  // Explicitly passed null optional costs (e.g. slippagePct=null from thin depth) MUST return unavailable, never 0
  const thin = simulateOrderbookSlippage([["100", "1"]], { side: "buy", targetBaseQty: "2" });
  assert.equal(thin.slippagePct, null);
  for (const field of [
    "slippageCostPct",
    "entrySpreadCostPct",
    "extraCostPct",
    "hourlyBorrowCostPct",
  ] as const) {
    const res = calculateFundingPayback({
      longLeg: { legType: "perp", ratePct: "0.01", intervalHours: "1" },
      shortLeg: { legType: "perp", ratePct: "0.12", intervalHours: "8" },
      longOpenFeePct: "0.05",
      shortOpenFeePct: "0.05",
      longCloseFeePct: "0.05",
      shortCloseFeePct: "0.05",
      [field]: null,
    });
    assert.equal(res.status, "unavailable");
    assert.equal(res.paybackHours, null);
    assert.equal(res.reason?.includes(`missing_cost:${field}`), true);
  }
});

test("decomposeStablecoinSpread matches FORMULAS.md and never assumes USD parity", () => {
  const res = decomposeStablecoinSpread({
    longAsk: "100",
    shortBid: "100",
    longQuoteUsd: "1",
    shortQuoteUsd: "0.998",
    longQuoteCurrency: "USDC",
    shortQuoteCurrency: "USDT",
  });
  assert.equal(res.available, true);
  assert.equal(res.nominalOpenSpreadPct?.toString(), "0");
  assert.equal(res.quoteFxSpreadPct?.toFixed(4), "-0.2002");
  assert.equal(res.usdAdjustedOpenSpreadPct?.toFixed(4), "-0.2002");
  assert.equal(res.interactionResidualPct?.toString(), "0");

  // Non-zero spread + FDUSD depeg has non-zero interaction residual
  const fdusd = decomposeStablecoinSpread({
    longAsk: "100",
    shortBid: "102",
    longQuoteUsd: "1.0002",
    shortQuoteUsd: "0.9950",
    longQuoteCurrency: "USDT",
    shortQuoteCurrency: "FDUSD",
    longBid: "99.9",
    shortAsk: "102.1",
  });
  assert.equal(fdusd.available, true);
  assert.notEqual(fdusd.interactionResidualPct?.toString(), "0");
  assert.notEqual(fdusd.usdAdjustedCloseCostPct, null);

  // Missing FX observation -> never assumes 1:1 parity
  const missingFx = decomposeStablecoinSpread({
    longAsk: "100",
    shortBid: "101",
    longQuoteUsd: "1",
    shortQuoteUsd: null,
    longQuoteCurrency: "USDT",
    shortQuoteCurrency: "FDUSD",
  });
  assert.equal(missingFx.available, false);
  assert.equal(missingFx.reason, "missing_fx_observation");
  assert.equal(missingFx.usdAdjustedOpenSpreadPct, null);
});
