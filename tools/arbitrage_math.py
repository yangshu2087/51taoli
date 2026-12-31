"""Zero-dependency exact-decimal arbitrage math library for 51taoli research.

License: MIT (code only; see LICENSE and DATA-NOTICE.md).
Brand: 51taoli / 51套利研究组 (strictly read-only research utilities).

Implements canonical formulas documented in docs/en/FORMULAS.md:
1. Exact-decimal opening spread and signed closing cost (D(x, y) = 200 * (x - y) / (x + y)).
2. Up-to-20-level orderbook VWAP and taker slippage simulation (base qty or quote notional).
3. Cross-interval (1h / 4h / 8h / custom) native-interval funding annualization and
   four-leg fee payback hours.
4. Stablecoin quote FX spread decomposition (USDT / USDC / FDUSD / custom quote legs).

Data honesty invariant:
- Missing (None) inputs are NEVER coerced to zero.
- Insufficient 20-level depth NEVER extrapolates the last level.
- Nonpositive hourly net funding carry NEVER yields a finite payback for positive costs.
- All arithmetic uses isolated localcontext() with exact add/sub/mul and 28-digit
  ROUND_HALF_EVEN division so caller changes to decimal.getcontext() never affect results.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN, localcontext
from typing import Iterable, Optional, Sequence, Tuple, Union

DecimalLike = Union[Decimal, int, str, float]
OrderbookLevelInput = Union[Tuple[DecimalLike, DecimalLike], Sequence[DecimalLike]]

DEFAULT_PRECISION = 28
ZERO = Decimal("0")
ONE = Decimal("1")
HUNDRED = Decimal("100")
TWO_HUNDRED = Decimal("200")
HOURS_PER_DAY = Decimal("24")
HOURS_PER_YEAR = Decimal("8760")  # 24 * 365 (simple APR, no compounding)
MAX_ORDERBOOK_LEVELS = 20


def _sig_digits(value: Decimal) -> int:
    return max(1, len(value.as_tuple().digits))


def _exact_mul(a: Decimal, b: Decimal) -> Decimal:
    if a == ZERO or b == ZERO:
        return ZERO
    prec = max(DEFAULT_PRECISION, _sig_digits(a) + _sig_digits(b) + 4)
    with localcontext() as ctx:
        ctx.prec = prec
        ctx.rounding = ROUND_HALF_EVEN
        return a * b


def _exact_add(a: Decimal, b: Decimal) -> Decimal:
    if a == ZERO:
        return b
    if b == ZERO:
        return a
    ta = a.as_tuple()
    tb = b.as_tuple()
    assert isinstance(ta.exponent, int) and isinstance(tb.exponent, int)
    high = max(ta.exponent + len(ta.digits), tb.exponent + len(tb.digits))
    low = min(ta.exponent, tb.exponent)
    prec = max(DEFAULT_PRECISION, high - low + 4)
    with localcontext() as ctx:
        ctx.prec = prec
        ctx.rounding = ROUND_HALF_EVEN
        return a + b


def _exact_sub(a: Decimal, b: Decimal) -> Decimal:
    return _exact_add(a, b.copy_negate())


def _div(a: Decimal, b: Decimal, prec: int = DEFAULT_PRECISION) -> Decimal:
    with localcontext() as ctx:
        ctx.prec = prec
        ctx.rounding = ROUND_HALF_EVEN
        return a / b


def to_decimal(value: DecimalLike, field_name: str = "value") -> Decimal:
    """Parse an int, str, float, or Decimal into a finite Decimal (rejects bool/NaN/Inf)."""
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a numeric value, not bool")
    if isinstance(value, Decimal):
        dec = value
    elif isinstance(value, int):
        dec = Decimal(value)
    elif isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            raise ValueError(f"{field_name} cannot be empty")
        try:
            dec = Decimal(stripped)
        except InvalidOperation as exc:
            raise ValueError(f"{field_name} is not a valid decimal: {value!r}") from exc
    elif isinstance(value, float):
        try:
            dec = Decimal(str(value))
        except InvalidOperation as exc:
            raise ValueError(f"{field_name} is not a valid finite float: {value!r}") from exc
    else:
        raise ValueError(f"{field_name} has unsupported type: {type(value).__name__}")

    if not dec.is_finite():
        raise ValueError(f"{field_name} must be finite")
    return dec


def _to_positive_decimal(value: DecimalLike, field_name: str) -> Decimal:
    dec = to_decimal(value, field_name)
    if dec <= ZERO:
        raise ValueError(f"{field_name} must be > 0")
    return dec


def _to_nonnegative_decimal(value: DecimalLike, field_name: str) -> Decimal:
    dec = to_decimal(value, field_name)
    if dec < ZERO:
        raise ValueError(f"{field_name} must be >= 0")
    return dec


def quantize_decimal(value: Optional[Decimal], places: int = 6) -> Optional[Decimal]:
    """Round a Decimal to fixed decimal places with ROUND_HALF_EVEN; None stays None."""
    if value is None:
        return None
    if places < 0:
        raise ValueError("places must be >= 0")
    t = value.as_tuple()
    assert isinstance(t.exponent, int)
    int_digits = max(1, len(t.digits) + max(0, t.exponent))
    prec = max(DEFAULT_PRECISION, int_digits + places + 4)
    with localcontext() as ctx:
        ctx.prec = prec
        ctx.rounding = ROUND_HALF_EVEN
        quantum = Decimal("1").scaleb(-places)
        return value.quantize(quantum, rounding=ROUND_HALF_EVEN)


def signed_midpoint_diff_pct(
    x: Optional[DecimalLike],
    y: Optional[DecimalLike],
) -> Optional[Decimal]:
    """Signed midpoint difference D(x, y) = 200 * (x - y) / (x + y) in percent.

    Returns None if either input is None (missing != zero).
    Raises ValueError if a provided input is <= 0 or non-finite.
    """
    if x is None or y is None:
        return None
    dx = _to_positive_decimal(x, "x")
    dy = _to_positive_decimal(y, "y")
    num = _exact_mul(TWO_HUNDRED, _exact_sub(dx, dy))
    den = _exact_add(dx, dy)
    return _div(num, den)


@dataclass(frozen=True)
class SpreadCalculation:
    """Exact-decimal opening spread and signed closing cost."""

    open_spread_pct: Optional[Decimal]
    close_cost_pct: Optional[Decimal]
    close_spread_pct: Optional[Decimal]
    round_trip_gross_pct: Optional[Decimal]


def calculate_spreads(
    *,
    long_ask: Optional[DecimalLike] = None,
    short_bid: Optional[DecimalLike] = None,
    long_bid: Optional[DecimalLike] = None,
    short_ask: Optional[DecimalLike] = None,
) -> SpreadCalculation:
    """Calculate exact-decimal opening spread and signed closing cost.

    - Open: buy long leg at long_ask, sell short leg at short_bid -> D(short_bid, long_ask).
    - Close: sell long leg at long_bid, buy back short leg at short_ask ->
      close_cost_pct = D(short_ask, long_bid) = -close_spread_pct.
    - Round-trip gross spread (same-timestamp check only, not realized profit):
      open_spread_pct - close_cost_pct.
    """
    open_spread = signed_midpoint_diff_pct(short_bid, long_ask)
    close_cost = signed_midpoint_diff_pct(short_ask, long_bid)
    close_spread = close_cost.copy_negate() if close_cost is not None else None
    round_trip = (
        _exact_sub(open_spread, close_cost)
        if open_spread is not None and close_cost is not None
        else None
    )
    return SpreadCalculation(
        open_spread_pct=open_spread,
        close_cost_pct=close_cost,
        close_spread_pct=close_spread,
        round_trip_gross_pct=round_trip,
    )


@dataclass(frozen=True)
class OrderbookSlippageResult:
    """Result of walking up to 20 orderbook levels for taker execution."""

    side: str
    fully_filled: bool
    best_price: Optional[Decimal]
    worst_fill_price: Optional[Decimal]
    vwap: Optional[Decimal]
    slippage_pct: Optional[Decimal]
    levels_considered: int
    levels_consumed: int
    filled_base_qty: Decimal
    filled_quote_notional: Decimal
    shortfall_base_qty: Optional[Decimal]
    shortfall_quote_notional: Optional[Decimal]
    reason: Optional[str]


def simulate_orderbook_slippage(
    levels: Iterable[OrderbookLevelInput],
    *,
    side: str,
    target_base_qty: Optional[DecimalLike] = None,
    target_quote_notional: Optional[DecimalLike] = None,
    max_levels: int = MAX_ORDERBOOK_LEVELS,
) -> OrderbookSlippageResult:
    """Simulate taker execution across up to 20 orderbook levels using exact Decimals.

    Args:
        levels: Iterable of (price, available_base_qty) pairs.
        side: "buy" (walks asks ascending) or "sell" (walks bids descending).
        target_base_qty: Target quantity in base units (mutually exclusive with target_quote_notional).
        target_quote_notional: Target notional in quote currency (mutually exclusive with target_base_qty).
        max_levels: Maximum book depth to walk (1..20, default 20).

    Never extrapolates beyond available levels: if depth is insufficient, returns
    fully_filled=False with vwap=None and slippage_pct=None. Uses exact arbitrary-precision
    products/sums during depth sufficiency checks so tiny shortfalls never round away.
    """
    side_norm = side.strip().lower()
    if side_norm not in ("buy", "sell"):
        raise ValueError("side must be 'buy' or 'sell'")
    if not (1 <= max_levels <= MAX_ORDERBOOK_LEVELS):
        raise ValueError(f"max_levels must be between 1 and {MAX_ORDERBOOK_LEVELS}")
    if (target_base_qty is None) == (target_quote_notional is None):
        raise ValueError("Specify exactly one of target_base_qty or target_quote_notional")

    target_base = (
        _to_positive_decimal(target_base_qty, "target_base_qty")
        if target_base_qty is not None
        else None
    )
    target_quote = (
        _to_positive_decimal(target_quote_notional, "target_quote_notional")
        if target_quote_notional is not None
        else None
    )

    parsed_levels: list[tuple[Decimal, Decimal]] = []
    for idx, level in enumerate(levels):
        if len(level) != 2:
            raise ValueError(f"level[{idx}] must be a (price, qty) pair")
        price = _to_positive_decimal(level[0], f"level[{idx}].price")
        qty = _to_nonnegative_decimal(level[1], f"level[{idx}].qty")
        if qty == ZERO:
            continue
        parsed_levels.append((price, qty))

    parsed_levels.sort(key=lambda pair: pair[0], reverse=(side_norm == "sell"))
    book = parsed_levels[:max_levels]

    if not book:
        return OrderbookSlippageResult(
            side=side_norm,
            fully_filled=False,
            best_price=None,
            worst_fill_price=None,
            vwap=None,
            slippage_pct=None,
            levels_considered=0,
            levels_consumed=0,
            filled_base_qty=ZERO,
            filled_quote_notional=ZERO,
            shortfall_base_qty=target_base,
            shortfall_quote_notional=target_quote,
            reason="empty_orderbook",
        )

    best_price = book[0][0]
    worst_fill: Optional[Decimal] = None
    filled_base = ZERO
    filled_quote = ZERO
    levels_consumed = 0

    if target_base is not None:
        remaining_base = target_base
        for price, avail_qty in book:
            if remaining_base <= ZERO:
                break
            take_base = avail_qty if avail_qty < remaining_base else remaining_base
            take_quote = _exact_mul(price, take_base)
            filled_base = _exact_add(filled_base, take_base)
            filled_quote = _exact_add(filled_quote, take_quote)
            remaining_base = _exact_sub(remaining_base, take_base)
            worst_fill = price
            levels_consumed += 1

        if remaining_base > ZERO:
            return OrderbookSlippageResult(
                side=side_norm,
                fully_filled=False,
                best_price=best_price,
                worst_fill_price=worst_fill,
                vwap=None,
                slippage_pct=None,
                levels_considered=len(book),
                levels_consumed=levels_consumed,
                filled_base_qty=filled_base,
                filled_quote_notional=filled_quote,
                shortfall_base_qty=remaining_base,
                shortfall_quote_notional=None,
                reason="insufficient_depth",
            )
    else:
        assert target_quote is not None
        remaining_quote = target_quote
        for price, avail_qty in book:
            if remaining_quote <= ZERO:
                break
            level_quote = _exact_mul(price, avail_qty)
            if level_quote <= remaining_quote:
                take_base = avail_qty
                take_quote = level_quote
            else:
                take_quote = remaining_quote
                take_base = _div(take_quote, price)
            filled_base = _exact_add(filled_base, take_base)
            filled_quote = _exact_add(filled_quote, take_quote)
            remaining_quote = _exact_sub(remaining_quote, take_quote)
            worst_fill = price
            levels_consumed += 1

        if remaining_quote > ZERO:
            return OrderbookSlippageResult(
                side=side_norm,
                fully_filled=False,
                best_price=best_price,
                worst_fill_price=worst_fill,
                vwap=None,
                slippage_pct=None,
                levels_considered=len(book),
                levels_consumed=levels_consumed,
                filled_base_qty=filled_base,
                filled_quote_notional=filled_quote,
                shortfall_base_qty=None,
                shortfall_quote_notional=remaining_quote,
                reason="insufficient_depth",
            )

    if worst_fill == best_price:
        vwap = best_price
        slippage_pct = ZERO
    else:
        vwap = _div(filled_quote, filled_base)
        ratio = _div(vwap, best_price)
        if side_norm == "buy":
            slippage_pct = _exact_mul(HUNDRED, _exact_sub(ratio, ONE))
        else:
            slippage_pct = _exact_mul(HUNDRED, _exact_sub(ONE, ratio))

    return OrderbookSlippageResult(
        side=side_norm,
        fully_filled=True,
        best_price=best_price,
        worst_fill_price=worst_fill,
        vwap=vwap,
        slippage_pct=slippage_pct,
        levels_considered=len(book),
        levels_consumed=levels_consumed,
        filled_base_qty=filled_base,
        filled_quote_notional=filled_quote,
        shortfall_base_qty=ZERO if target_base is not None else None,
        shortfall_quote_notional=ZERO if target_quote is not None else None,
        reason=None,
    )


@dataclass(frozen=True)
class TwoLegExecutionResult:
    """Two-leg VWAP opening execution simulation (buy long asks, sell short bids)."""

    long_leg: OrderbookSlippageResult
    short_leg: OrderbookSlippageResult
    fully_filled: bool
    top_of_book_open_spread_pct: Optional[Decimal]
    vwap_open_spread_pct: Optional[Decimal]
    combined_slippage_pct: Optional[Decimal]
    reason: Optional[str]


def simulate_two_leg_open(
    long_asks: Iterable[OrderbookLevelInput],
    short_bids: Iterable[OrderbookLevelInput],
    *,
    target_base_qty: Optional[DecimalLike] = None,
    target_quote_notional: Optional[DecimalLike] = None,
    max_levels: int = MAX_ORDERBOOK_LEVELS,
) -> TwoLegExecutionResult:
    """Simulate simultaneous entry on both legs across up to 20 levels."""
    long_leg = simulate_orderbook_slippage(
        long_asks,
        side="buy",
        target_base_qty=target_base_qty,
        target_quote_notional=target_quote_notional,
        max_levels=max_levels,
    )
    short_leg = simulate_orderbook_slippage(
        short_bids,
        side="sell",
        target_base_qty=target_base_qty,
        target_quote_notional=target_quote_notional,
        max_levels=max_levels,
    )
    top_open = signed_midpoint_diff_pct(short_leg.best_price, long_leg.best_price)

    if not (long_leg.fully_filled and short_leg.fully_filled):
        reasons = []
        if not long_leg.fully_filled:
            reasons.append(f"long:{long_leg.reason}")
        if not short_leg.fully_filled:
            reasons.append(f"short:{short_leg.reason}")
        return TwoLegExecutionResult(
            long_leg=long_leg,
            short_leg=short_leg,
            fully_filled=False,
            top_of_book_open_spread_pct=top_open,
            vwap_open_spread_pct=None,
            combined_slippage_pct=None,
            reason=",".join(reasons),
        )

    assert long_leg.vwap is not None and short_leg.vwap is not None
    assert long_leg.slippage_pct is not None and short_leg.slippage_pct is not None
    vwap_open = signed_midpoint_diff_pct(short_leg.vwap, long_leg.vwap)
    combined_slip = _exact_add(long_leg.slippage_pct, short_leg.slippage_pct)
    return TwoLegExecutionResult(
        long_leg=long_leg,
        short_leg=short_leg,
        fully_filled=True,
        top_of_book_open_spread_pct=top_open,
        vwap_open_spread_pct=vwap_open,
        combined_slippage_pct=combined_slip,
        reason=None,
    )


@dataclass(frozen=True)
class FundingLeg:
    """Native-interval funding input for one leg ('perp' or 'spot')."""

    leg_type: str = "perp"
    rate_pct: Optional[DecimalLike] = None
    interval_hours: Optional[DecimalLike] = None


@dataclass(frozen=True)
class FundingCarryResult:
    """Cross-interval native funding comparison (preserving original intervals)."""

    available: bool
    long_leg_type: str
    short_leg_type: str
    long_interval_hours: Optional[Decimal]
    short_interval_hours: Optional[Decimal]
    native_interval_mismatch: bool
    long_hourly_rate_pct: Optional[Decimal]
    short_hourly_rate_pct: Optional[Decimal]
    hourly_net_rate_pct: Optional[Decimal]
    daily_net_rate_pct: Optional[Decimal]
    annualized_net_rate_pct: Optional[Decimal]
    reason: Optional[str]


def _resolve_leg_hourly_funding(
    leg: FundingLeg,
    side_label: str,
) -> tuple[Optional[Decimal], Optional[Decimal], Optional[str]]:
    leg_type = leg.leg_type.strip().lower()
    if leg_type not in ("perp", "spot"):
        raise ValueError(f"{side_label}.leg_type must be 'perp' or 'spot'")
    if leg_type == "spot":
        # Unlevered spot legs have no perpetual funding term.
        return ZERO, None, None
    if leg.rate_pct is None or leg.interval_hours is None:
        return None, None, f"missing_{side_label}_perp_funding"
    rate = to_decimal(leg.rate_pct, f"{side_label}.rate_pct")
    interval = _to_positive_decimal(leg.interval_hours, f"{side_label}.interval_hours")
    return _div(rate, interval), interval, None


def calculate_funding_carry(
    long_leg: FundingLeg,
    short_leg: FundingLeg,
) -> FundingCarryResult:
    """Calculate cross-interval hourly and simple annualized net funding rate (%).

    Positive funding means longs pay and shorts receive:
      hourly_net_rate_pct = (r_S / h_S) - (r_L / h_L)
      annualized_net_rate_pct = hourly_net_rate_pct * 24 * 365

    Preserves native settlement intervals (e.g. 1h vs 4h vs 8h).
    Missing perpetual funding is NEVER coerced to zero.
    """
    long_hourly, long_h, long_err = _resolve_leg_hourly_funding(long_leg, "long")
    short_hourly, short_h, short_err = _resolve_leg_hourly_funding(short_leg, "short")
    mismatch = (
        long_h is not None and short_h is not None and long_h != short_h
    )

    if long_err or short_err:
        reason = ",".join(err for err in (long_err, short_err) if err)
        return FundingCarryResult(
            available=False,
            long_leg_type=long_leg.leg_type.strip().lower(),
            short_leg_type=short_leg.leg_type.strip().lower(),
            long_interval_hours=long_h,
            short_interval_hours=short_h,
            native_interval_mismatch=mismatch,
            long_hourly_rate_pct=long_hourly,
            short_hourly_rate_pct=short_hourly,
            hourly_net_rate_pct=None,
            daily_net_rate_pct=None,
            annualized_net_rate_pct=None,
            reason=reason,
        )

    assert long_hourly is not None and short_hourly is not None
    hourly_net = _exact_sub(short_hourly, long_hourly)
    daily_net = _exact_mul(hourly_net, HOURS_PER_DAY)
    annualized_net = _exact_mul(hourly_net, HOURS_PER_YEAR)
    return FundingCarryResult(
        available=True,
        long_leg_type=long_leg.leg_type.strip().lower(),
        short_leg_type=short_leg.leg_type.strip().lower(),
        long_interval_hours=long_h,
        short_interval_hours=short_h,
        native_interval_mismatch=mismatch,
        long_hourly_rate_pct=long_hourly,
        short_hourly_rate_pct=short_hourly,
        hourly_net_rate_pct=hourly_net,
        daily_net_rate_pct=daily_net,
        annualized_net_rate_pct=annualized_net,
        reason=None,
    )


@dataclass(frozen=True)
class FundingPaybackResult:
    """Four-leg fee and execution-cost funding payback estimate in hours."""

    status: str  # "ok" | "no_recovery_needed" | "no_finite_payback" | "unavailable"
    four_leg_fee_pct: Optional[Decimal]
    total_cost_pct: Optional[Decimal]
    net_hourly_carry_pct: Optional[Decimal]
    annualized_net_carry_pct: Optional[Decimal]
    payback_hours: Optional[Decimal]
    payback_days: Optional[Decimal]
    reason: Optional[str]


def calculate_funding_payback(
    *,
    long_leg: FundingLeg,
    short_leg: FundingLeg,
    long_open_fee_pct: Optional[DecimalLike],
    short_open_fee_pct: Optional[DecimalLike],
    long_close_fee_pct: Optional[DecimalLike],
    short_close_fee_pct: Optional[DecimalLike],
    entry_spread_cost_pct: Optional[DecimalLike] = ZERO,
    slippage_cost_pct: Optional[DecimalLike] = ZERO,
    extra_cost_pct: Optional[DecimalLike] = ZERO,
    hourly_borrow_cost_pct: Optional[DecimalLike] = ZERO,
) -> FundingPaybackResult:
    """Estimate hours to recover four-leg fees + spread/slippage costs from net funding carry.

    - All percentage inputs are percentages of one-leg notional (e.g. 0.05 means 0.05%).
    - Any missing (None) fee leg, missing perpetual funding rate, or explicitly passed None
      cost input (e.g. slippage_cost_pct=None from insufficient depth) returns
      status="unavailable" (missing != zero). Explicit 0 is accepted.
    - Nonpositive total cost needs no recovery (payback_hours = 0).
    - Positive total cost with nonpositive net hourly carry has NO finite payback (None).
    """
    carry = calculate_funding_carry(long_leg, short_leg)
    fee_inputs = (
        ("long_open_fee_pct", long_open_fee_pct),
        ("short_open_fee_pct", short_open_fee_pct),
        ("long_close_fee_pct", long_close_fee_pct),
        ("short_close_fee_pct", short_close_fee_pct),
    )
    cost_inputs = (
        ("entry_spread_cost_pct", entry_spread_cost_pct),
        ("slippage_cost_pct", slippage_cost_pct),
        ("extra_cost_pct", extra_cost_pct),
        ("hourly_borrow_cost_pct", hourly_borrow_cost_pct),
    )
    missing_fees = [name for name, val in fee_inputs if val is None]
    missing_costs = [name for name, val in cost_inputs if val is None]

    if not carry.available or missing_fees or missing_costs:
        reasons = []
        if carry.reason:
            reasons.append(carry.reason)
        if missing_fees:
            reasons.append("missing_fee:" + ",".join(missing_fees))
        if missing_costs:
            reasons.append("missing_cost:" + ",".join(missing_costs))
        return FundingPaybackResult(
            status="unavailable",
            four_leg_fee_pct=None,
            total_cost_pct=None,
            net_hourly_carry_pct=None,
            annualized_net_carry_pct=None,
            payback_hours=None,
            payback_days=None,
            reason=";".join(reasons),
        )

    assert carry.hourly_net_rate_pct is not None
    # Negative maker fee credits are possible on some tiers, so fees allow signed decimals.
    fees = [to_decimal(val, name) for name, val in fee_inputs if val is not None]
    four_leg_fee = ZERO
    for val in fees:
        four_leg_fee = _exact_add(four_leg_fee, val)

    assert entry_spread_cost_pct is not None
    assert slippage_cost_pct is not None
    assert extra_cost_pct is not None
    assert hourly_borrow_cost_pct is not None
    entry_cost = to_decimal(entry_spread_cost_pct, "entry_spread_cost_pct")
    slip_cost = _to_nonnegative_decimal(slippage_cost_pct, "slippage_cost_pct")
    other_cost = to_decimal(extra_cost_pct, "extra_cost_pct")
    borrow_hourly = _to_nonnegative_decimal(hourly_borrow_cost_pct, "hourly_borrow_cost_pct")

    total_cost = _exact_add(
        _exact_add(four_leg_fee, entry_cost),
        _exact_add(slip_cost, other_cost),
    )
    net_hourly = _exact_sub(carry.hourly_net_rate_pct, borrow_hourly)
    annualized_net = _exact_mul(net_hourly, HOURS_PER_YEAR)

    if total_cost <= ZERO:
        return FundingPaybackResult(
            status="no_recovery_needed",
            four_leg_fee_pct=four_leg_fee,
            total_cost_pct=total_cost,
            net_hourly_carry_pct=net_hourly,
            annualized_net_carry_pct=annualized_net,
            payback_hours=ZERO,
            payback_days=ZERO,
            reason=None,
        )

    if net_hourly <= ZERO:
        return FundingPaybackResult(
            status="no_finite_payback",
            four_leg_fee_pct=four_leg_fee,
            total_cost_pct=total_cost,
            net_hourly_carry_pct=net_hourly,
            annualized_net_carry_pct=annualized_net,
            payback_hours=None,
            payback_days=None,
            reason="nonpositive_net_hourly_carry",
        )

    payback_hours = _div(total_cost, net_hourly)
    payback_days = _div(payback_hours, HOURS_PER_DAY)
    return FundingPaybackResult(
        status="ok",
        four_leg_fee_pct=four_leg_fee,
        total_cost_pct=total_cost,
        net_hourly_carry_pct=net_hourly,
        annualized_net_carry_pct=annualized_net,
        payback_hours=payback_hours,
        payback_days=payback_days,
        reason=None,
    )


@dataclass(frozen=True)
class StablecoinSpreadDecomposition:
    """Stablecoin quote FX decomposition (e.g. USDT vs USDC / FDUSD)."""

    available: bool
    long_quote_currency: str
    short_quote_currency: str
    nominal_open_spread_pct: Optional[Decimal]
    quote_fx_spread_pct: Optional[Decimal]
    usd_long_ask: Optional[Decimal]
    usd_short_bid: Optional[Decimal]
    usd_adjusted_open_spread_pct: Optional[Decimal]
    interaction_residual_pct: Optional[Decimal]
    nominal_close_cost_pct: Optional[Decimal]
    usd_adjusted_close_cost_pct: Optional[Decimal]
    reason: Optional[str]


def decompose_stablecoin_spread(
    *,
    long_ask: Optional[DecimalLike],
    short_bid: Optional[DecimalLike],
    long_quote_usd: Optional[DecimalLike],
    short_quote_usd: Optional[DecimalLike],
    long_quote_currency: str = "USDT",
    short_quote_currency: str = "USDC",
    long_bid: Optional[DecimalLike] = None,
    short_ask: Optional[DecimalLike] = None,
) -> StablecoinSpreadDecomposition:
    """Separate nominal price spread from stablecoin FX spread (USDT/USDC/FDUSD).

    - Nominal open spread: D(bid_S, ask_L)
    - Quote FX spread: D(u_S, u_L)
    - Exact USD-adjusted open spread: D(bid_S * u_S, ask_L * u_L)
    - Interaction residual: usd_adjusted_open_spread_pct - (nominal + quote_fx)

    Without valid FX observations (u_L or u_S is None), NEVER assumes 1:1 USD parity.
    """
    long_ccy = long_quote_currency.strip().upper() or "UNKNOWN"
    short_ccy = short_quote_currency.strip().upper() or "UNKNOWN"
    nominal_open = signed_midpoint_diff_pct(short_bid, long_ask)
    nominal_close = signed_midpoint_diff_pct(short_ask, long_bid)

    if long_quote_usd is None or short_quote_usd is None:
        return StablecoinSpreadDecomposition(
            available=False,
            long_quote_currency=long_ccy,
            short_quote_currency=short_ccy,
            nominal_open_spread_pct=nominal_open,
            quote_fx_spread_pct=None,
            usd_long_ask=None,
            usd_short_bid=None,
            usd_adjusted_open_spread_pct=None,
            interaction_residual_pct=None,
            nominal_close_cost_pct=nominal_close,
            usd_adjusted_close_cost_pct=None,
            reason="missing_fx_observation",
        )

    u_l = _to_positive_decimal(long_quote_usd, "long_quote_usd")
    u_s = _to_positive_decimal(short_quote_usd, "short_quote_usd")
    quote_fx = signed_midpoint_diff_pct(u_s, u_l)

    if long_ask is None or short_bid is None:
        return StablecoinSpreadDecomposition(
            available=False,
            long_quote_currency=long_ccy,
            short_quote_currency=short_ccy,
            nominal_open_spread_pct=nominal_open,
            quote_fx_spread_pct=quote_fx,
            usd_long_ask=None,
            usd_short_bid=None,
            usd_adjusted_open_spread_pct=None,
            interaction_residual_pct=None,
            nominal_close_cost_pct=nominal_close,
            usd_adjusted_close_cost_pct=None,
            reason="missing_leg_quote",
        )

    ask_l = _to_positive_decimal(long_ask, "long_ask")
    bid_s = _to_positive_decimal(short_bid, "short_bid")
    usd_ask_l = _exact_mul(ask_l, u_l)
    usd_bid_s = _exact_mul(bid_s, u_s)
    usd_open = signed_midpoint_diff_pct(usd_bid_s, usd_ask_l)

    assert nominal_open is not None and quote_fx is not None and usd_open is not None
    residual = _exact_sub(usd_open, _exact_add(nominal_open, quote_fx))

    usd_close: Optional[Decimal] = None
    if long_bid is not None and short_ask is not None:
        bid_l = _to_positive_decimal(long_bid, "long_bid")
        ask_s = _to_positive_decimal(short_ask, "short_ask")
        usd_close = signed_midpoint_diff_pct(
            _exact_mul(ask_s, u_s),
            _exact_mul(bid_l, u_l),
        )

    return StablecoinSpreadDecomposition(
        available=True,
        long_quote_currency=long_ccy,
        short_quote_currency=short_ccy,
        nominal_open_spread_pct=nominal_open,
        quote_fx_spread_pct=quote_fx,
        usd_long_ask=usd_ask_l,
        usd_short_bid=usd_bid_s,
        usd_adjusted_open_spread_pct=usd_open,
        interaction_residual_pct=residual,
        nominal_close_cost_pct=nominal_close,
        usd_adjusted_close_cost_pct=usd_close,
        reason=None,
    )
