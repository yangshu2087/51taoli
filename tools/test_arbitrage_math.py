"""Unit tests for tools/arbitrage_math.py (stdlib unittest, zero dependencies)."""
from __future__ import annotations

from decimal import Decimal, localcontext
import unittest

from tools.arbitrage_math import (
    FundingLeg,
    calculate_funding_carry,
    calculate_funding_payback,
    calculate_spreads,
    decompose_stablecoin_spread,
    quantize_decimal,
    signed_midpoint_diff_pct,
    simulate_orderbook_slippage,
    simulate_two_leg_open,
)


class SpreadCalculationTests(unittest.TestCase):
    def test_formulas_md_worked_example(self) -> None:
        # From docs/en/FORMULAS.md: L = 99.90 / 100, S = 101 / 101.10
        res = calculate_spreads(
            long_bid="99.90",
            long_ask="100",
            short_bid="101",
            short_ask="101.10",
        )
        self.assertEqual(quantize_decimal(res.open_spread_pct, 4), Decimal("0.9950"))
        self.assertEqual(quantize_decimal(res.close_cost_pct, 4), Decimal("1.1940"))
        self.assertEqual(quantize_decimal(res.close_spread_pct, 4), Decimal("-1.1940"))
        self.assertEqual(quantize_decimal(res.round_trip_gross_pct, 4), Decimal("-0.1990"))

    def test_negative_closing_cost_preserves_sign(self) -> None:
        # Favorable exit: short_ask < long_bid yields negative close_cost_pct (never abs).
        res = calculate_spreads(long_bid="101", short_ask="100")
        self.assertIsNone(res.open_spread_pct)
        self.assertIsNone(res.round_trip_gross_pct)
        self.assertEqual(quantize_decimal(res.close_cost_pct, 4), Decimal("-0.9950"))
        self.assertEqual(quantize_decimal(res.close_spread_pct, 4), Decimal("0.9950"))

    def test_missing_is_not_zero_and_nonpositive_rejected(self) -> None:
        self.assertIsNone(signed_midpoint_diff_pct(None, "100"))
        self.assertIsNone(signed_midpoint_diff_pct("100", None))
        with self.assertRaises(ValueError):
            signed_midpoint_diff_pct("0", "100")
        with self.assertRaises(ValueError):
            signed_midpoint_diff_pct("-5", "100")
        with self.assertRaises(ValueError):
            signed_midpoint_diff_pct(True, "100")  # type: ignore[arg-type]


class OrderbookSlippageTests(unittest.TestCase):
    def test_formulas_md_buy_example(self) -> None:
        # Buying 3 units against 1@100 and 2@101 -> VWAP 100.6667, slippage 0.6667%
        asks = [("101", "2"), ("100", "1")]  # intentionally unsorted to verify sorting
        res = simulate_orderbook_slippage(asks, side="buy", target_base_qty="3")
        self.assertTrue(res.fully_filled)
        self.assertEqual(res.best_price, Decimal("100"))
        self.assertEqual(res.worst_fill_price, Decimal("101"))
        self.assertEqual(quantize_decimal(res.vwap, 4), Decimal("100.6667"))
        self.assertEqual(quantize_decimal(res.slippage_pct, 4), Decimal("0.6667"))
        self.assertEqual(res.levels_consumed, 2)

    def test_sell_by_quote_notional_and_20_level_cap(self) -> None:
        # 25 levels provided, each 1 unit; 20-level cap means only top 20 bids are usable.
        bids = [(str(100 - i), "1") for i in range(25)]
        ok = simulate_orderbook_slippage(bids, side="sell", target_base_qty="20")
        self.assertTrue(ok.fully_filled)
        self.assertEqual(ok.levels_considered, 20)
        self.assertEqual(ok.levels_consumed, 20)
        self.assertEqual(ok.vwap, Decimal("90.5"))
        self.assertEqual(ok.slippage_pct, Decimal("9.5"))

        # Requesting 21 units exceeds 20-level cap -> MUST NOT extrapolate!
        short = simulate_orderbook_slippage(bids, side="sell", target_base_qty="21")
        self.assertFalse(short.fully_filled)
        self.assertIsNone(short.vwap)
        self.assertIsNone(short.slippage_pct)
        self.assertEqual(short.shortfall_base_qty, Decimal("1"))
        self.assertEqual(short.reason, "insufficient_depth")

        # Quote notional fill across top 2 bid levels: 100 + 99 = 199 quote -> 2 base
        by_quote = simulate_orderbook_slippage(bids, side="sell", target_quote_notional="199")
        self.assertTrue(by_quote.fully_filled)
        self.assertEqual(by_quote.filled_base_qty, Decimal("2"))
        self.assertEqual(by_quote.vwap, Decimal("99.5"))
        self.assertEqual(by_quote.slippage_pct, Decimal("0.5"))

        # Single-level non-terminating quote fill must have exact 0 slippage (no -1e-25 artifact)
        single = simulate_orderbook_slippage([("7", "100")], side="buy", target_quote_notional="100")
        self.assertTrue(single.fully_filled)
        self.assertEqual(single.vwap, Decimal("7"))
        self.assertEqual(single.slippage_pct, Decimal("0"))

        # Exact-depth boundary: 1.000000000000001 * 0.999999999999999 = 1 - 1e-30 < 1
        # Must NOT round up to 1 and falsely report fully_filled=True (parity with TS).
        boundary = simulate_orderbook_slippage(
            [("1.000000000000001", "0.999999999999999")],
            side="buy",
            target_quote_notional="1",
        )
        self.assertFalse(boundary.fully_filled)
        self.assertIsNone(boundary.vwap)
        self.assertIsNone(boundary.slippage_pct)
        self.assertEqual(boundary.reason, "insufficient_depth")
        self.assertEqual(boundary.shortfall_quote_notional, Decimal("1E-30"))

        # Must remain immune to caller mutating global Decimal context precision.
        with localcontext() as ctx:
            ctx.prec = 4
            iso = calculate_spreads(long_ask="100", short_bid="101")
            self.assertEqual(quantize_decimal(iso.open_spread_pct, 4), Decimal("0.9950"))

    def test_two_leg_open_execution(self) -> None:
        long_asks = [("100", "1"), ("101", "2")]
        short_bids = [("103", "1"), ("102", "2")]
        sim = simulate_two_leg_open(long_asks, short_bids, target_base_qty="3")
        self.assertTrue(sim.fully_filled)
        # Top open: D(103, 100) = 200*3/203 = 2.9557%
        self.assertEqual(quantize_decimal(sim.top_of_book_open_spread_pct, 4), Decimal("2.9557"))
        # VWAP long = 302/3, VWAP short = 307/3 -> D(307/3, 302/3) = 200*5/609 = 1.6420%
        self.assertEqual(quantize_decimal(sim.vwap_open_spread_pct, 4), Decimal("1.6420"))

        # Insufficient short depth blocks VWAP spread
        blocked = simulate_two_leg_open(long_asks, [("103", "1")], target_base_qty="3")
        self.assertFalse(blocked.fully_filled)
        self.assertIsNone(blocked.vwap_open_spread_pct)
        self.assertEqual(blocked.reason, "short:insufficient_depth")


class FundingCarryAndPaybackTests(unittest.TestCase):
    def test_cross_interval_1h_vs_8h_formulas_md_example(self) -> None:
        # Short +0.12%/8h, Long +0.01%/1h -> +0.005%/h -> 43.8% APR
        carry = calculate_funding_carry(
            FundingLeg("perp", "0.01", "1"),
            FundingLeg("perp", "0.12", "8"),
        )
        self.assertTrue(carry.available)
        self.assertTrue(carry.native_interval_mismatch)
        self.assertEqual(carry.hourly_net_rate_pct, Decimal("0.005"))
        self.assertEqual(carry.annualized_net_rate_pct, Decimal("43.8"))

        # Four-leg fees 0.05% x 4 = 0.20% -> 40 hours payback
        payback = calculate_funding_payback(
            long_leg=FundingLeg("perp", "0.01", "1"),
            short_leg=FundingLeg("perp", "0.12", "8"),
            long_open_fee_pct="0.05",
            short_open_fee_pct="0.05",
            long_close_fee_pct="0.05",
            short_close_fee_pct="0.05",
        )
        self.assertEqual(payback.status, "ok")
        self.assertEqual(payback.four_leg_fee_pct, Decimal("0.20"))
        self.assertEqual(payback.payback_hours, Decimal("40"))

    def test_4h_vs_8h_and_spot_perp(self) -> None:
        # SF (spot long, 4h perp short +0.04%/4h -> 0.01%/h -> 87.6% APR)
        sf = calculate_funding_carry(
            FundingLeg("spot"),
            FundingLeg("perp", "0.04", "4"),
        )
        self.assertTrue(sf.available)
        self.assertEqual(sf.hourly_net_rate_pct, Decimal("0.01"))
        self.assertEqual(sf.annualized_net_rate_pct, Decimal("87.6"))

    def test_nonpositive_carry_and_missing_inputs(self) -> None:
        # Halve short rate to 0.06%/8h -> hourly net = -0.0025%/h -> no finite payback
        neg = calculate_funding_payback(
            long_leg=FundingLeg("perp", "0.01", "1"),
            short_leg=FundingLeg("perp", "0.06", "8"),
            long_open_fee_pct="0.05",
            short_open_fee_pct="0.05",
            long_close_fee_pct="0.05",
            short_close_fee_pct="0.05",
        )
        self.assertEqual(neg.status, "no_finite_payback")
        self.assertIsNone(neg.payback_hours)

        # Missing perp funding or missing fee leg -> unavailable (NEVER treated as 0)
        missing_fee = calculate_funding_payback(
            long_leg=FundingLeg("perp", "0.01", "1"),
            short_leg=FundingLeg("perp", "0.12", "8"),
            long_open_fee_pct=None,
            short_open_fee_pct="0.05",
            long_close_fee_pct="0.05",
            short_close_fee_pct="0.05",
        )
        self.assertEqual(missing_fee.status, "unavailable")
        self.assertIsNone(missing_fee.payback_hours)

        missing_funding = calculate_funding_carry(
            FundingLeg("perp", None, "8"),
            FundingLeg("perp", "0.12", "8"),
        )
        self.assertFalse(missing_funding.available)
        self.assertIsNone(missing_funding.hourly_net_rate_pct)

        # Explicit None optional cost (e.g. slippage_pct=None from insufficient depth)
        # MUST return unavailable, NEVER coerced to 0 (parity with TS).
        thin_book = simulate_orderbook_slippage([("100", "1")], side="buy", target_base_qty="2")
        self.assertIsNone(thin_book.slippage_pct)
        for field in (
            "slippage_cost_pct",
            "entry_spread_cost_pct",
            "extra_cost_pct",
            "hourly_borrow_cost_pct",
        ):
            kwargs = {
                "long_leg": FundingLeg("perp", "0.01", "1"),
                "short_leg": FundingLeg("perp", "0.12", "8"),
                "long_open_fee_pct": "0.05",
                "short_open_fee_pct": "0.05",
                "long_close_fee_pct": "0.05",
                "short_close_fee_pct": "0.05",
                field: None,
            }
            missing_cost = calculate_funding_payback(**kwargs)
            self.assertEqual(missing_cost.status, "unavailable")
            self.assertIsNone(missing_cost.payback_hours)
            self.assertIn(f"missing_cost:{field}", missing_cost.reason or "")

        # Nonpositive total cost (e.g. favorable entry spread exceeds fees) -> 0 hours
        free_entry = calculate_funding_payback(
            long_leg=FundingLeg("perp", "0.01", "1"),
            short_leg=FundingLeg("perp", "0.12", "8"),
            long_open_fee_pct="0.05",
            short_open_fee_pct="0.05",
            long_close_fee_pct="0.05",
            short_close_fee_pct="0.05",
            entry_spread_cost_pct="-0.30",
        )
        self.assertEqual(free_entry.status, "no_recovery_needed")
        self.assertEqual(free_entry.payback_hours, Decimal("0"))


class StablecoinDecompositionTests(unittest.TestCase):
    def test_formulas_md_example_and_fdusd_interaction(self) -> None:
        # Nominal prices both 100, u_L = 1 (USDC), u_S = 0.998 (USDT) -> -0.2002%
        res = decompose_stablecoin_spread(
            long_ask="100",
            short_bid="100",
            long_quote_usd="1",
            short_quote_usd="0.998",
            long_quote_currency="USDC",
            short_quote_currency="USDT",
        )
        self.assertTrue(res.available)
        self.assertEqual(res.nominal_open_spread_pct, Decimal("0"))
        self.assertEqual(quantize_decimal(res.quote_fx_spread_pct, 4), Decimal("-0.2002"))
        self.assertEqual(quantize_decimal(res.usd_adjusted_open_spread_pct, 4), Decimal("-0.2002"))
        self.assertEqual(res.interaction_residual_pct, Decimal("0"))

        # Non-zero nominal spread + FDUSD depeg exposes non-zero interaction residual
        fdusd = decompose_stablecoin_spread(
            long_ask="100",
            short_bid="102",
            long_quote_usd="1.0002",
            short_quote_usd="0.9950",
            long_quote_currency="USDT",
            short_quote_currency="FDUSD",
            long_bid="99.9",
            short_ask="102.1",
        )
        self.assertTrue(fdusd.available)
        self.assertIsNotNone(fdusd.interaction_residual_pct)
        self.assertNotEqual(fdusd.interaction_residual_pct, Decimal("0"))
        self.assertIsNotNone(fdusd.usd_adjusted_close_cost_pct)

    def test_missing_fx_never_assumes_parity(self) -> None:
        res = decompose_stablecoin_spread(
            long_ask="100",
            short_bid="101",
            long_quote_usd="1",
            short_quote_usd=None,
            long_quote_currency="USDT",
            short_quote_currency="FDUSD",
        )
        self.assertFalse(res.available)
        self.assertEqual(res.reason, "missing_fx_observation")
        self.assertEqual(quantize_decimal(res.nominal_open_spread_pct, 4), Decimal("0.9950"))
        self.assertIsNone(res.usd_adjusted_open_spread_pct)


if __name__ == "__main__":
    unittest.main()
