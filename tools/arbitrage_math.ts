/**
 * Zero-dependency exact-decimal arbitrage math library for 51taoli research.
 *
 * License: MIT (code only; see LICENSE and DATA-NOTICE.md).
 * Brand: 51taoli / 51套利研究组 (strictly read-only research utilities).
 *
 * Runs directly on Node.js 22+ (`node --experimental-strip-types`) with zero npm packages.
 * Uses a BigInt-backed ExactDecimal implementation (28 significant digits, ROUND_HALF_EVEN)
 * matching Python's decimal.Decimal default context.
 */

export type DecimalLike = ExactDecimal | string | number | bigint;
export type OrderbookLevelInput = readonly [DecimalLike, DecimalLike];

export const DEFAULT_PRECISION = 28;
export const MAX_ORDERBOOK_LEVELS = 20;

const TEN = 10n;

function absBigInt(n: bigint): bigint {
  return n < 0n ? -n : n;
}

function pow10(exp: number): bigint {
  if (exp < 0) throw new RangeError("pow10 exponent must be >= 0");
  return TEN ** BigInt(exp);
}

function digitCount(absVal: bigint): number {
  return absVal === 0n ? 1 : absVal.toString().length;
}

function roundHalfEvenDiv(num: bigint, den: bigint): bigint {
  const neg = (num < 0n) !== (den < 0n);
  const a = absBigInt(num);
  const b = absBigInt(den);
  let q = a / b;
  const r = a % b;
  const twiceR = r * 2n;
  if (twiceR > b || (twiceR === b && (q & 1n) === 1n)) {
    q += 1n;
  }
  return neg && q !== 0n ? -q : q;
}

/**
 * Exact finite decimal represented as coeff * 10^exp.
 * All arithmetic uses BigInt; division defaults to 28 significant digits with ROUND_HALF_EVEN.
 */
export class ExactDecimal {
  readonly coeff: bigint;
  readonly exp: number;

  constructor(coeff: bigint, exp: number) {
    if (!Number.isInteger(exp)) {
      throw new RangeError("exp must be an integer");
    }
    if (coeff === 0n) {
      this.coeff = 0n;
      this.exp = 0;
    } else {
      this.coeff = coeff;
      this.exp = exp;
    }
  }

  static from(value: DecimalLike, fieldName = "value"): ExactDecimal {
    if (value instanceof ExactDecimal) return value;
    if (typeof value === "bigint") return new ExactDecimal(value, 0);
    if (typeof value === "number") {
      if (!Number.isFinite(value)) {
        throw new RangeError(`${fieldName} must be finite`);
      }
      return ExactDecimal.parse(String(value), fieldName);
    }
    if (typeof value === "string") {
      return ExactDecimal.parse(value, fieldName);
    }
    throw new TypeError(`${fieldName} has unsupported type`);
  }

  static parse(raw: string, fieldName = "value"): ExactDecimal {
    const s = raw.trim();
    if (!s) throw new RangeError(`${fieldName} cannot be empty`);
    const match = /^([+-])?(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:[eE]([+-]?\d+))?$/.exec(s);
    if (!match) {
      throw new RangeError(`${fieldName} is not a valid decimal: ${raw}`);
    }
    const sign = match[1] === "-" ? -1n : 1n;
    const intPart = match[2] ?? "";
    const fracPart = match[3] ?? match[4] ?? "";
    const sciExp = match[5] ? Number.parseInt(match[5], 10) : 0;
    const digits = (intPart + fracPart).replace(/^0+(?=\d)/, "");
    const coeff = BigInt(digits) * sign;
    const exp = sciExp - fracPart.length;
    return new ExactDecimal(coeff, exp);
  }

  normalize(): ExactDecimal {
    if (this.coeff === 0n) return ExactDecimal.ZERO;
    let c = this.coeff;
    let e = this.exp;
    while (c % TEN === 0n) {
      c /= TEN;
      e += 1;
    }
    return new ExactDecimal(c, e);
  }

  isZero(): boolean {
    return this.coeff === 0n;
  }

  isPositive(): boolean {
    return this.coeff > 0n;
  }

  isNegative(): boolean {
    return this.coeff < 0n;
  }

  neg(): ExactDecimal {
    return this.coeff === 0n ? ExactDecimal.ZERO : new ExactDecimal(-this.coeff, this.exp);
  }

  abs(): ExactDecimal {
    return this.coeff < 0n ? new ExactDecimal(-this.coeff, this.exp) : this;
  }

  cmp(other: DecimalLike): -1 | 0 | 1 {
    const b = ExactDecimal.from(other);
    if (this.coeff === 0n && b.coeff === 0n) return 0;
    if (this.coeff >= 0n && b.coeff < 0n) return 1;
    if (this.coeff < 0n && b.coeff >= 0n) return -1;
    const minExp = Math.min(this.exp, b.exp);
    const aScaled = this.coeff * pow10(this.exp - minExp);
    const bScaled = b.coeff * pow10(b.exp - minExp);
    if (aScaled < bScaled) return -1;
    if (aScaled > bScaled) return 1;
    return 0;
  }

  equals(other: DecimalLike): boolean {
    return this.cmp(other) === 0;
  }

  add(other: DecimalLike): ExactDecimal {
    const b = ExactDecimal.from(other);
    if (this.coeff === 0n) return b;
    if (b.coeff === 0n) return this;
    const minExp = Math.min(this.exp, b.exp);
    const aScaled = this.coeff * pow10(this.exp - minExp);
    const bScaled = b.coeff * pow10(b.exp - minExp);
    return new ExactDecimal(aScaled + bScaled, minExp);
  }

  sub(other: DecimalLike): ExactDecimal {
    return this.add(ExactDecimal.from(other).neg());
  }

  mul(other: DecimalLike): ExactDecimal {
    const b = ExactDecimal.from(other);
    return new ExactDecimal(this.coeff * b.coeff, this.exp + b.exp);
  }

  div(other: DecimalLike, precision = DEFAULT_PRECISION): ExactDecimal {
    const b = ExactDecimal.from(other);
    if (b.coeff === 0n) throw new RangeError("Division by zero");
    if (this.coeff === 0n) return ExactDecimal.ZERO;
    if (!Number.isInteger(precision) || precision < 1) {
      throw new RangeError("precision must be a positive integer");
    }

    const neg = (this.coeff < 0n) !== (b.coeff < 0n);
    const num = absBigInt(this.coeff);
    const den = absBigInt(b.coeff);
    const lenNum = digitCount(num);
    const lenDen = digitCount(den);

    // Choose k so that floor(num * 10^k / den) has exactly `precision` digits.
    let k = precision + lenDen - lenNum;
    const scaleNum = (shift: number): [bigint, bigint] =>
      shift >= 0 ? [num * pow10(shift), den] : [num, den * pow10(-shift)];

    let [sNum, sDen] = scaleNum(k);
    const minBound = pow10(precision - 1);
    const maxBound = pow10(precision);
    let qApprox = sNum / sDen;
    while (qApprox < minBound) {
      k += 1;
      [sNum, sDen] = scaleNum(k);
      qApprox = sNum / sDen;
    }
    while (qApprox >= maxBound) {
      k -= 1;
      [sNum, sDen] = scaleNum(k);
      qApprox = sNum / sDen;
    }

    let q = roundHalfEvenDiv(sNum, sDen);
    let exp = this.exp - b.exp - k;
    if (q === maxBound) {
      q /= TEN;
      exp += 1;
    }
    return new ExactDecimal(neg ? -q : q, exp).normalize();
  }

  toFixed(places = 6): string {
    if (!Number.isInteger(places) || places < 0) {
      throw new RangeError("places must be a non-negative integer");
    }
    const targetExp = -places;
    let rounded: bigint;
    if (this.exp >= targetExp) {
      rounded = this.coeff * pow10(this.exp - targetExp);
    } else {
      rounded = roundHalfEvenDiv(this.coeff, pow10(targetExp - this.exp));
    }
    const neg = rounded < 0n;
    const digits = absBigInt(rounded).toString();
    if (places === 0) {
      return (neg ? "-" : "") + digits;
    }
    const padded = digits.padStart(places + 1, "0");
    const intPart = padded.slice(0, padded.length - places);
    const fracPart = padded.slice(padded.length - places);
    return `${neg ? "-" : ""}${intPart}.${fracPart}`;
  }

  toString(): string {
    const n = this.normalize();
    if (n.coeff === 0n) return "0";
    const neg = n.coeff < 0n;
    const digits = absBigInt(n.coeff).toString();
    if (n.exp >= 0) {
      return `${neg ? "-" : ""}${digits}${"0".repeat(n.exp)}`;
    }
    const decimalPos = digits.length + n.exp;
    if (decimalPos > 0) {
      return `${neg ? "-" : ""}${digits.slice(0, decimalPos)}.${digits.slice(decimalPos)}`;
    }
    return `${neg ? "-" : ""}0.${"0".repeat(-decimalPos)}${digits}`;
  }

  toNumber(): number {
    return Number(this.toString());
  }

  static readonly ZERO = new ExactDecimal(0n, 0);
  static readonly ONE = new ExactDecimal(1n, 0);
  static readonly HUNDRED = new ExactDecimal(100n, 0);
  static readonly TWO_HUNDRED = new ExactDecimal(200n, 0);
  static readonly HOURS_PER_DAY = new ExactDecimal(24n, 0);
  static readonly HOURS_PER_YEAR = new ExactDecimal(8760n, 0);
}

function toPositiveDecimal(value: DecimalLike, fieldName: string): ExactDecimal {
  const dec = ExactDecimal.from(value, fieldName);
  if (!dec.isPositive()) {
    throw new RangeError(`${fieldName} must be > 0`);
  }
  return dec;
}

function toNonNegativeDecimal(value: DecimalLike, fieldName: string): ExactDecimal {
  const dec = ExactDecimal.from(value, fieldName);
  if (dec.isNegative()) {
    throw new RangeError(`${fieldName} must be >= 0`);
  }
  return dec;
}

/**
 * Signed midpoint difference D(x, y) = 200 * (x - y) / (x + y) in percent.
 * Returns null if either input is null/undefined (missing != zero).
 */
export function signedMidpointDiffPct(
  x: DecimalLike | null | undefined,
  y: DecimalLike | null | undefined,
): ExactDecimal | null {
  if (x == null || y == null) return null;
  const dx = toPositiveDecimal(x, "x");
  const dy = toPositiveDecimal(y, "y");
  return ExactDecimal.TWO_HUNDRED.mul(dx.sub(dy)).div(dx.add(dy));
}

export interface SpreadInput {
  longAsk?: DecimalLike | null;
  shortBid?: DecimalLike | null;
  longBid?: DecimalLike | null;
  shortAsk?: DecimalLike | null;
}

export interface SpreadCalculation {
  openSpreadPct: ExactDecimal | null;
  closeCostPct: ExactDecimal | null;
  closeSpreadPct: ExactDecimal | null;
  roundTripGrossPct: ExactDecimal | null;
}

/**
 * Calculate exact-decimal opening spread and signed closing cost.
 * - openSpreadPct = D(shortBid, longAsk)
 * - closeCostPct = D(shortAsk, longBid) = -closeSpreadPct (signed, never abs)
 */
export function calculateSpreads(input: SpreadInput): SpreadCalculation {
  const openSpreadPct = signedMidpointDiffPct(input.shortBid, input.longAsk);
  const closeCostPct = signedMidpointDiffPct(input.shortAsk, input.longBid);
  const closeSpreadPct = closeCostPct ? closeCostPct.neg() : null;
  const roundTripGrossPct =
    openSpreadPct && closeCostPct ? openSpreadPct.sub(closeCostPct) : null;
  return { openSpreadPct, closeCostPct, closeSpreadPct, roundTripGrossPct };
}

export interface OrderbookSlippageOptions {
  side: "buy" | "sell";
  targetBaseQty?: DecimalLike | null;
  targetQuoteNotional?: DecimalLike | null;
  maxLevels?: number;
}

export interface OrderbookSlippageResult {
  side: "buy" | "sell";
  fullyFilled: boolean;
  bestPrice: ExactDecimal | null;
  worstFillPrice: ExactDecimal | null;
  vwap: ExactDecimal | null;
  slippagePct: ExactDecimal | null;
  levelsConsidered: number;
  levelsConsumed: number;
  filledBaseQty: ExactDecimal;
  filledQuoteNotional: ExactDecimal;
  shortfallBaseQty: ExactDecimal | null;
  shortfallQuoteNotional: ExactDecimal | null;
  reason: string | null;
}

/**
 * Simulate taker execution across up to 20 orderbook levels using exact decimals.
 * Never extrapolates beyond available levels: insufficient depth returns vwap=null, slippagePct=null.
 */
export function simulateOrderbookSlippage(
  levels: Iterable<OrderbookLevelInput>,
  options: OrderbookSlippageOptions,
): OrderbookSlippageResult {
  const side = options.side;
  if (side !== "buy" && side !== "sell") {
    throw new RangeError("side must be 'buy' or 'sell'");
  }
  const maxLevels = options.maxLevels ?? MAX_ORDERBOOK_LEVELS;
  if (!Number.isInteger(maxLevels) || maxLevels < 1 || maxLevels > MAX_ORDERBOOK_LEVELS) {
    throw new RangeError(`maxLevels must be between 1 and ${MAX_ORDERBOOK_LEVELS}`);
  }
  const hasBase = options.targetBaseQty != null;
  const hasQuote = options.targetQuoteNotional != null;
  if (hasBase === hasQuote) {
    throw new RangeError("Specify exactly one of targetBaseQty or targetQuoteNotional");
  }

  const targetBase = hasBase ? toPositiveDecimal(options.targetBaseQty!, "targetBaseQty") : null;
  const targetQuote = hasQuote
    ? toPositiveDecimal(options.targetQuoteNotional!, "targetQuoteNotional")
    : null;

  const parsed: Array<[ExactDecimal, ExactDecimal]> = [];
  let idx = 0;
  for (const level of levels) {
    if (!Array.isArray(level) || level.length !== 2) {
      throw new RangeError(`level[${idx}] must be a [price, qty] pair`);
    }
    const price = toPositiveDecimal(level[0], `level[${idx}].price`);
    const qty = toNonNegativeDecimal(level[1], `level[${idx}].qty`);
    if (!qty.isZero()) {
      parsed.push([price, qty]);
    }
    idx += 1;
  }

  parsed.sort((a, b) => (side === "buy" ? a[0].cmp(b[0]) : b[0].cmp(a[0])));
  const book = parsed.slice(0, maxLevels);

  if (book.length === 0) {
    return {
      side,
      fullyFilled: false,
      bestPrice: null,
      worstFillPrice: null,
      vwap: null,
      slippagePct: null,
      levelsConsidered: 0,
      levelsConsumed: 0,
      filledBaseQty: ExactDecimal.ZERO,
      filledQuoteNotional: ExactDecimal.ZERO,
      shortfallBaseQty: targetBase,
      shortfallQuoteNotional: targetQuote,
      reason: "empty_orderbook",
    };
  }

  const bestPrice = book[0][0];
  let worstFillPrice: ExactDecimal | null = null;
  let filledBaseQty = ExactDecimal.ZERO;
  let filledQuoteNotional = ExactDecimal.ZERO;
  let levelsConsumed = 0;

  if (targetBase) {
    let remainingBase = targetBase;
    for (const [price, availQty] of book) {
      if (!remainingBase.isPositive()) break;
      const takeBase = availQty.cmp(remainingBase) < 0 ? availQty : remainingBase;
      const takeQuote = price.mul(takeBase);
      filledBaseQty = filledBaseQty.add(takeBase);
      filledQuoteNotional = filledQuoteNotional.add(takeQuote);
      remainingBase = remainingBase.sub(takeBase);
      worstFillPrice = price;
      levelsConsumed += 1;
    }

    if (remainingBase.isPositive()) {
      return {
        side,
        fullyFilled: false,
        bestPrice,
        worstFillPrice,
        vwap: null,
        slippagePct: null,
        levelsConsidered: book.length,
        levelsConsumed,
        filledBaseQty,
        filledQuoteNotional,
        shortfallBaseQty: remainingBase,
        shortfallQuoteNotional: null,
        reason: "insufficient_depth",
      };
    }
  } else {
    let remainingQuote = targetQuote!;
    for (const [price, availQty] of book) {
      if (!remainingQuote.isPositive()) break;
      const levelQuote = price.mul(availQty);
      let takeBase: ExactDecimal;
      let takeQuote: ExactDecimal;
      if (levelQuote.cmp(remainingQuote) <= 0) {
        takeBase = availQty;
        takeQuote = levelQuote;
      } else {
        takeQuote = remainingQuote;
        takeBase = takeQuote.div(price);
      }
      filledBaseQty = filledBaseQty.add(takeBase);
      filledQuoteNotional = filledQuoteNotional.add(takeQuote);
      remainingQuote = remainingQuote.sub(takeQuote);
      worstFillPrice = price;
      levelsConsumed += 1;
    }

    if (remainingQuote.isPositive()) {
      return {
        side,
        fullyFilled: false,
        bestPrice,
        worstFillPrice,
        vwap: null,
        slippagePct: null,
        levelsConsidered: book.length,
        levelsConsumed,
        filledBaseQty,
        filledQuoteNotional,
        shortfallBaseQty: null,
        shortfallQuoteNotional: remainingQuote,
        reason: "insufficient_depth",
      };
    }
  }

  let vwap: ExactDecimal;
  let slippagePct: ExactDecimal;
  if (worstFillPrice && worstFillPrice.equals(bestPrice)) {
    vwap = bestPrice;
    slippagePct = ExactDecimal.ZERO;
  } else {
    vwap = filledQuoteNotional.div(filledBaseQty);
    const ratio = vwap.div(bestPrice);
    slippagePct =
      side === "buy"
        ? ExactDecimal.HUNDRED.mul(ratio.sub(ExactDecimal.ONE))
        : ExactDecimal.HUNDRED.mul(ExactDecimal.ONE.sub(ratio));
  }

  return {
    side,
    fullyFilled: true,
    bestPrice,
    worstFillPrice,
    vwap,
    slippagePct,
    levelsConsidered: book.length,
    levelsConsumed,
    filledBaseQty,
    filledQuoteNotional,
    shortfallBaseQty: targetBase ? ExactDecimal.ZERO : null,
    shortfallQuoteNotional: targetQuote ? ExactDecimal.ZERO : null,
    reason: null,
  };
}

export interface TwoLegExecutionResult {
  longLeg: OrderbookSlippageResult;
  shortLeg: OrderbookSlippageResult;
  fullyFilled: boolean;
  topOfBookOpenSpreadPct: ExactDecimal | null;
  vwapOpenSpreadPct: ExactDecimal | null;
  combinedSlippagePct: ExactDecimal | null;
  reason: string | null;
}

export function simulateTwoLegOpen(
  longAsks: Iterable<OrderbookLevelInput>,
  shortBids: Iterable<OrderbookLevelInput>,
  options: Omit<OrderbookSlippageOptions, "side">,
): TwoLegExecutionResult {
  const longLeg = simulateOrderbookSlippage(longAsks, { ...options, side: "buy" });
  const shortLeg = simulateOrderbookSlippage(shortBids, { ...options, side: "sell" });
  const topOfBookOpenSpreadPct = signedMidpointDiffPct(shortLeg.bestPrice, longLeg.bestPrice);

  if (!longLeg.fullyFilled || !shortLeg.fullyFilled) {
    const reasons: string[] = [];
    if (!longLeg.fullyFilled) reasons.push(`long:${longLeg.reason}`);
    if (!shortLeg.fullyFilled) reasons.push(`short:${shortLeg.reason}`);
    return {
      longLeg,
      shortLeg,
      fullyFilled: false,
      topOfBookOpenSpreadPct,
      vwapOpenSpreadPct: null,
      combinedSlippagePct: null,
      reason: reasons.join(","),
    };
  }

  const vwapOpenSpreadPct = signedMidpointDiffPct(shortLeg.vwap, longLeg.vwap);
  const combinedSlippagePct = longLeg.slippagePct!.add(shortLeg.slippagePct!);
  return {
    longLeg,
    shortLeg,
    fullyFilled: true,
    topOfBookOpenSpreadPct,
    vwapOpenSpreadPct,
    combinedSlippagePct,
    reason: null,
  };
}

export interface FundingLeg {
  legType?: "perp" | "spot";
  ratePct?: DecimalLike | null;
  intervalHours?: DecimalLike | null;
}

export interface FundingCarryResult {
  available: boolean;
  longLegType: "perp" | "spot";
  shortLegType: "perp" | "spot";
  longIntervalHours: ExactDecimal | null;
  shortIntervalHours: ExactDecimal | null;
  nativeIntervalMismatch: boolean;
  longHourlyRatePct: ExactDecimal | null;
  shortHourlyRatePct: ExactDecimal | null;
  hourlyNetRatePct: ExactDecimal | null;
  dailyNetRatePct: ExactDecimal | null;
  annualizedNetRatePct: ExactDecimal | null;
  reason: string | null;
}

function resolveLegHourlyFunding(
  leg: FundingLeg,
  label: "long" | "short",
): { hourly: ExactDecimal | null; interval: ExactDecimal | null; legType: "perp" | "spot"; err: string | null } {
  const legType = leg.legType ?? "perp";
  if (legType !== "perp" && legType !== "spot") {
    throw new RangeError(`${label}.legType must be 'perp' or 'spot'`);
  }
  if (legType === "spot") {
    return { hourly: ExactDecimal.ZERO, interval: null, legType, err: null };
  }
  if (leg.ratePct == null || leg.intervalHours == null) {
    return { hourly: null, interval: null, legType, err: `missing_${label}_perp_funding` };
  }
  const rate = ExactDecimal.from(leg.ratePct, `${label}.ratePct`);
  const interval = toPositiveDecimal(leg.intervalHours, `${label}.intervalHours`);
  return { hourly: rate.div(interval), interval, legType, err: null };
}

/**
 * Calculate cross-interval hourly and simple annualized net funding rate (%).
 * Preserves native settlement intervals (1h / 4h / 8h / custom); missing perp funding != zero.
 */
export function calculateFundingCarry(longLeg: FundingLeg, shortLeg: FundingLeg): FundingCarryResult {
  const l = resolveLegHourlyFunding(longLeg, "long");
  const s = resolveLegHourlyFunding(shortLeg, "short");
  const nativeIntervalMismatch =
    l.interval != null && s.interval != null && !l.interval.equals(s.interval);

  if (l.err || s.err) {
    const reason = [l.err, s.err].filter(Boolean).join(",");
    return {
      available: false,
      longLegType: l.legType,
      shortLegType: s.legType,
      longIntervalHours: l.interval,
      shortIntervalHours: s.interval,
      nativeIntervalMismatch,
      longHourlyRatePct: l.hourly,
      shortHourlyRatePct: s.hourly,
      hourlyNetRatePct: null,
      dailyNetRatePct: null,
      annualizedNetRatePct: null,
      reason,
    };
  }

  const hourlyNetRatePct = s.hourly!.sub(l.hourly!);
  const dailyNetRatePct = hourlyNetRatePct.mul(ExactDecimal.HOURS_PER_DAY);
  const annualizedNetRatePct = hourlyNetRatePct.mul(ExactDecimal.HOURS_PER_YEAR);
  return {
    available: true,
    longLegType: l.legType,
    shortLegType: s.legType,
    longIntervalHours: l.interval,
    shortIntervalHours: s.interval,
    nativeIntervalMismatch,
    longHourlyRatePct: l.hourly,
    shortHourlyRatePct: s.hourly,
    hourlyNetRatePct,
    dailyNetRatePct,
    annualizedNetRatePct,
    reason: null,
  };
}

export interface FundingPaybackInput {
  longLeg: FundingLeg;
  shortLeg: FundingLeg;
  longOpenFeePct: DecimalLike | null | undefined;
  shortOpenFeePct: DecimalLike | null | undefined;
  longCloseFeePct: DecimalLike | null | undefined;
  shortCloseFeePct: DecimalLike | null | undefined;
  entrySpreadCostPct?: DecimalLike | null;
  slippageCostPct?: DecimalLike | null;
  extraCostPct?: DecimalLike | null;
  hourlyBorrowCostPct?: DecimalLike | null;
}

export interface FundingPaybackResult {
  status: "ok" | "no_recovery_needed" | "no_finite_payback" | "unavailable";
  fourLegFeePct: ExactDecimal | null;
  totalCostPct: ExactDecimal | null;
  netHourlyCarryPct: ExactDecimal | null;
  annualizedNetCarryPct: ExactDecimal | null;
  paybackHours: ExactDecimal | null;
  paybackDays: ExactDecimal | null;
  reason: string | null;
}

/**
 * Estimate hours to recover four-leg fees + spread/slippage costs from net funding carry.
 * Missing fee, missing perpetual funding, or explicitly passed null cost input
 * (e.g. slippageCostPct: null from insufficient depth) returns status="unavailable" (never zero).
 */
export function calculateFundingPayback(input: FundingPaybackInput): FundingPaybackResult {
  const carry = calculateFundingCarry(input.longLeg, input.shortLeg);
  const feePairs: Array<[string, DecimalLike | null | undefined]> = [
    ["longOpenFeePct", input.longOpenFeePct],
    ["shortOpenFeePct", input.shortOpenFeePct],
    ["longCloseFeePct", input.longCloseFeePct],
    ["shortCloseFeePct", input.shortCloseFeePct],
  ];
  const optionalCostPairs: Array<[string, DecimalLike | null | undefined]> = [
    ["entrySpreadCostPct", input.entrySpreadCostPct],
    ["slippageCostPct", input.slippageCostPct],
    ["extraCostPct", input.extraCostPct],
    ["hourlyBorrowCostPct", input.hourlyBorrowCostPct],
  ];
  const missingFees = feePairs.filter(([, v]) => v == null).map(([k]) => k);
  // Distinguish omitted (undefined -> 0) from explicitly missing (null -> unavailable).
  const missingCosts = optionalCostPairs.filter(([, v]) => v === null).map(([k]) => k);

  if (!carry.available || missingFees.length > 0 || missingCosts.length > 0) {
    const reasons: string[] = [];
    if (carry.reason) reasons.push(carry.reason);
    if (missingFees.length > 0) reasons.push(`missing_fee:${missingFees.join(",")}`);
    if (missingCosts.length > 0) reasons.push(`missing_cost:${missingCosts.join(",")}`);
    return {
      status: "unavailable",
      fourLegFeePct: null,
      totalCostPct: null,
      netHourlyCarryPct: null,
      annualizedNetCarryPct: null,
      paybackHours: null,
      paybackDays: null,
      reason: reasons.join(";"),
    };
  }

  let fourLegFeePct = ExactDecimal.ZERO;
  for (const [name, val] of feePairs) {
    fourLegFeePct = fourLegFeePct.add(ExactDecimal.from(val!, name));
  }
  const entryCost = ExactDecimal.from(
    input.entrySpreadCostPct === undefined ? 0 : input.entrySpreadCostPct!,
    "entrySpreadCostPct",
  );
  const slipCost = toNonNegativeDecimal(
    input.slippageCostPct === undefined ? 0 : input.slippageCostPct!,
    "slippageCostPct",
  );
  const extraCost = ExactDecimal.from(
    input.extraCostPct === undefined ? 0 : input.extraCostPct!,
    "extraCostPct",
  );
  const borrowHourly = toNonNegativeDecimal(
    input.hourlyBorrowCostPct === undefined ? 0 : input.hourlyBorrowCostPct!,
    "hourlyBorrowCostPct",
  );

  const totalCostPct = fourLegFeePct.add(entryCost).add(slipCost).add(extraCost);
  const netHourlyCarryPct = carry.hourlyNetRatePct!.sub(borrowHourly);
  const annualizedNetCarryPct = netHourlyCarryPct.mul(ExactDecimal.HOURS_PER_YEAR);

  if (!totalCostPct.isPositive()) {
    return {
      status: "no_recovery_needed",
      fourLegFeePct,
      totalCostPct,
      netHourlyCarryPct,
      annualizedNetCarryPct,
      paybackHours: ExactDecimal.ZERO,
      paybackDays: ExactDecimal.ZERO,
      reason: null,
    };
  }

  if (!netHourlyCarryPct.isPositive()) {
    return {
      status: "no_finite_payback",
      fourLegFeePct,
      totalCostPct,
      netHourlyCarryPct,
      annualizedNetCarryPct,
      paybackHours: null,
      paybackDays: null,
      reason: "nonpositive_net_hourly_carry",
    };
  }

  const paybackHours = totalCostPct.div(netHourlyCarryPct);
  const paybackDays = paybackHours.div(ExactDecimal.HOURS_PER_DAY);
  return {
    status: "ok",
    fourLegFeePct,
    totalCostPct,
    netHourlyCarryPct,
    annualizedNetCarryPct,
    paybackHours,
    paybackDays,
    reason: null,
  };
}

export interface StablecoinDecompositionInput {
  longAsk: DecimalLike | null | undefined;
  shortBid: DecimalLike | null | undefined;
  longQuoteUsd: DecimalLike | null | undefined;
  shortQuoteUsd: DecimalLike | null | undefined;
  longQuoteCurrency?: string;
  shortQuoteCurrency?: string;
  longBid?: DecimalLike | null;
  shortAsk?: DecimalLike | null;
}

export interface StablecoinSpreadDecomposition {
  available: boolean;
  longQuoteCurrency: string;
  shortQuoteCurrency: string;
  nominalOpenSpreadPct: ExactDecimal | null;
  quoteFxSpreadPct: ExactDecimal | null;
  usdLongAsk: ExactDecimal | null;
  usdShortBid: ExactDecimal | null;
  usdAdjustedOpenSpreadPct: ExactDecimal | null;
  interactionResidualPct: ExactDecimal | null;
  nominalCloseCostPct: ExactDecimal | null;
  usdAdjustedCloseCostPct: ExactDecimal | null;
  reason: string | null;
}

/**
 * Decompose nominal spread vs stablecoin quote FX spread (USDT / USDC / FDUSD).
 * Without valid FX observations (uL or uS is null), never assumes 1:1 USD parity.
 */
export function decomposeStablecoinSpread(
  input: StablecoinDecompositionInput,
): StablecoinSpreadDecomposition {
  const longQuoteCurrency = (input.longQuoteCurrency ?? "USDT").trim().toUpperCase() || "UNKNOWN";
  const shortQuoteCurrency = (input.shortQuoteCurrency ?? "USDC").trim().toUpperCase() || "UNKNOWN";
  const nominalOpenSpreadPct = signedMidpointDiffPct(input.shortBid, input.longAsk);
  const nominalCloseCostPct = signedMidpointDiffPct(input.shortAsk, input.longBid);

  if (input.longQuoteUsd == null || input.shortQuoteUsd == null) {
    return {
      available: false,
      longQuoteCurrency,
      shortQuoteCurrency,
      nominalOpenSpreadPct,
      quoteFxSpreadPct: null,
      usdLongAsk: null,
      usdShortBid: null,
      usdAdjustedOpenSpreadPct: null,
      interactionResidualPct: null,
      nominalCloseCostPct,
      usdAdjustedCloseCostPct: null,
      reason: "missing_fx_observation",
    };
  }

  const uL = toPositiveDecimal(input.longQuoteUsd, "longQuoteUsd");
  const uS = toPositiveDecimal(input.shortQuoteUsd, "shortQuoteUsd");
  const quoteFxSpreadPct = signedMidpointDiffPct(uS, uL);

  if (input.longAsk == null || input.shortBid == null) {
    return {
      available: false,
      longQuoteCurrency,
      shortQuoteCurrency,
      nominalOpenSpreadPct,
      quoteFxSpreadPct,
      usdLongAsk: null,
      usdShortBid: null,
      usdAdjustedOpenSpreadPct: null,
      interactionResidualPct: null,
      nominalCloseCostPct,
      usdAdjustedCloseCostPct: null,
      reason: "missing_leg_quote",
    };
  }

  const askL = toPositiveDecimal(input.longAsk, "longAsk");
  const bidS = toPositiveDecimal(input.shortBid, "shortBid");
  const usdLongAsk = askL.mul(uL);
  const usdShortBid = bidS.mul(uS);
  const usdAdjustedOpenSpreadPct = signedMidpointDiffPct(usdShortBid, usdLongAsk);
  const interactionResidualPct = usdAdjustedOpenSpreadPct!.sub(
    nominalOpenSpreadPct!.add(quoteFxSpreadPct!),
  );

  let usdAdjustedCloseCostPct: ExactDecimal | null = null;
  if (input.longBid != null && input.shortAsk != null) {
    const bidL = toPositiveDecimal(input.longBid, "longBid");
    const askS = toPositiveDecimal(input.shortAsk, "shortAsk");
    usdAdjustedCloseCostPct = signedMidpointDiffPct(askS.mul(uS), bidL.mul(uL));
  }

  return {
    available: true,
    longQuoteCurrency,
    shortQuoteCurrency,
    nominalOpenSpreadPct,
    quoteFxSpreadPct,
    usdLongAsk,
    usdShortBid,
    usdAdjustedOpenSpreadPct,
    interactionResidualPct,
    nominalCloseCostPct,
    usdAdjustedCloseCostPct,
    reason: null,
  };
}
