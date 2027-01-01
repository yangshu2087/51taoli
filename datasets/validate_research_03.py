#!/usr/bin/env python3
"""Zero-dependency validator & reproducibility scaffold for 51taoli Research #03 monthly funding summaries.

License: MIT (code only; see LICENSE and DATA-NOTICE.md).
Brand: 51taoli / 51套利研究组 (strictly read-only, zero commercial links).

Strictly enforces datasets/research_03_schema.json:
- Required keys & additionalProperties: false at top level, cohorts, single-leg, and pair-carry levels.
- Explicit UTC calendar-month boundaries (window_start_utc / window_end_utc matching month_utc).
- Allowed native intervals strictly in {1, 2, 4, 8} hours; interval_changed expected slot bounds enforced.
- Full-month missing-rate arithmetic (0 <= missing_rate_pct <= 100) & passes_min_coverage consistency
  across single_leg_summaries and pair_carry_summaries (with required aligned_windows_expected).
- direction_flips <= max(0, observed - 1) on both single-leg and pair-carry summaries.
- No same-exchange FF pairings; composite primary-key uniqueness; strict symbol charset regex.
- Cohort summary reconciliation against single_leg_summaries.
- Missing-is-not-zero discipline (observed == 0 forces null metrics and passes_min_coverage == False).
- Zero prohibited commercial/branding tokens.

Usage:
  python3 datasets/validate_research_03.py --self-test
  python3 datasets/validate_research_03.py path/to/monthly_summary.json
"""
from __future__ import annotations

import argparse
from calendar import monthrange
from decimal import Decimal, ROUND_HALF_EVEN
import json
import math
from pathlib import Path
import re
from statistics import median
import sys
from typing import Any

# Self-safe character-class pattern so this validator does not self-match repository scans.
FORBIDDEN_TEXT = re.compile(
    r'\u674e\u5c0f\u5e74|xiao[y]i|小[亿]|referr[a]l[_-]?(?:code|url)?|go[_-]redir[e]ct[_-]?path|reb[a]te|返[佣]',
    re.I,
)
MONTH_RE = re.compile(r'\A([0-9]{4})-(0[1-9]|1[0-2])\Z')
METHODOLOGY_RE = re.compile(r'\Av[0-9]+\.[0-9]+\Z')
VENUE_RE = re.compile(r'\A[a-z0-9_-]{1,32}\Z')
SYMBOL_RE = re.compile(r'\A[A-Z0-9][A-Z0-9._-]{0,63}\Z')
VALID_ROUTE_TYPES = {'FF', 'SF', 'FS', 'TF', 'FT'}
VALID_PUBLICATION_STATUSES = {
    'schema_ready_awaiting_authorized_export',
    'authorized_published',
}
VALID_COHORTS = {'fixed_interval', 'interval_changed'}
ALLOWED_INTERVAL_HOURS = {1, 2, 4, 8}

TOP_LEVEL_KEYS = {
    'schema_version',
    'dataset_name',
    'publisher',
    'publication_status',
    'commercial_links_included',
    'window_mode',
    'month_utc',
    'window_start_utc',
    'window_end_utc',
    'min_coverage_pct',
    'methodology_version',
    'missing_value_policy',
    'cohorts',
    'single_leg_summaries',
    'pair_carry_summaries',
}
COHORT_KEYS = {
    'series_total',
    'series_passing_min_coverage',
    'series_below_min_coverage',
    'median_missing_rate_pct',
}
SINGLE_LEG_KEYS = {
    'exchange_id',
    'symbol',
    'cohort',
    'intervals_observed_hours',
    'expected_settlements',
    'observed_settlements',
    'missing_rate_pct',
    'passes_min_coverage',
    'positive_rate_share_pct',
    'direction_flips',
    'cumulative_rate_pct',
}
PAIR_CARRY_KEYS = {
    'symbol',
    'route_type',
    'long_exchange',
    'short_exchange',
    'cohort',
    'aligned_windows_expected',
    'aligned_windows_observed',
    'missing_rate_pct',
    'passes_min_coverage',
    'positive_carry_share_pct',
    'direction_flips',
    'gross_cumulative_net_pct',
}


def _is_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _is_nonneg_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and val >= 0


def _check_exact_keys(obj: dict[str, Any], required: set[str], label: str, errors: list[str]) -> bool:
    keys = set(obj.keys())
    missing = sorted(required - keys)
    extra = sorted(keys - required)
    if missing:
        errors.append(f'{label}: missing required field(s): {", ".join(missing)}')
    if extra:
        errors.append(f'{label}: unexpected additional field(s): {", ".join(extra)}')
    return not missing and not extra


def expected_utc_month_bounds(month_utc: str) -> tuple[str, str]:
    """Return exact [start, end) ISO-8601 UTC calendar month boundaries."""
    match = MONTH_RE.fullmatch(month_utc)
    if not match:
        raise ValueError(f'Invalid month_utc: {month_utc!r}')
    year, month = int(match.group(1)), int(match.group(2))
    next_year, next_month = (year + 1, 1) if month == 12 else (year, month + 1)
    return f'{year:04d}-{month:02d}-01T00:00:00Z', f'{next_year:04d}-{next_month:02d}-01T00:00:00Z'


def total_hours_in_month(month_utc: str) -> int:
    match = MONTH_RE.fullmatch(month_utc)
    if not match:
        raise ValueError(f'Invalid month_utc: {month_utc!r}')
    year, month = int(match.group(1)), int(match.group(2))
    return monthrange(year, month)[1] * 24


def expected_settlements_for_month(month_utc: str, interval_hours: Decimal) -> int:
    """Exact count of expected settlements in a full UTC calendar month for a fixed cadence."""
    if interval_hours <= 0:
        raise ValueError('interval_hours must be > 0')
    total_hours = Decimal(total_hours_in_month(month_utc))
    if total_hours % interval_hours != 0:
        raise ValueError(f'{total_hours}h month is not evenly divisible by {interval_hours}h')
    return int(total_hours // interval_hours)


def compute_missing_rate_pct(expected: int, observed: int) -> Decimal:
    """Compute exact full-month missing rate percentage rounded to 4 decimal places."""
    if expected <= 0:
        raise ValueError('expected must be > 0')
    if observed < 0 or observed > expected:
        raise ValueError(f'observed ({observed}) must be between 0 and expected ({expected})')
    rate = (Decimal(expected - observed) * Decimal('100')) / Decimal(expected)
    return rate.quantize(Decimal('0.0001'), rounding=ROUND_HALF_EVEN)


def validate_summary(payload: Any) -> list[str]:
    """Validate a Research #03 monthly summary object; returns a list of errors (empty = valid)."""
    errors: list[str] = []
    if not isinstance(payload, dict):
        return ['Root payload must be a JSON object']

    raw_dump = json.dumps(payload, ensure_ascii=False)
    if FORBIDDEN_TEXT.search(raw_dump):
        errors.append('Prohibited commercial or branding token detected in payload')

    _check_exact_keys(payload, TOP_LEVEL_KEYS, 'root', errors)

    if payload.get('schema_version') != '1.0.0':
        errors.append('schema_version must equal "1.0.0"')
    if payload.get('dataset_name') != '51taoli-research-03-monthly-funding-summary':
        errors.append('dataset_name mismatch')
    if payload.get('publisher') != '51taoli / 51套利研究组':
        errors.append('publisher must be "51taoli / 51套利研究组"')
    if payload.get('publication_status') not in VALID_PUBLICATION_STATUSES:
        errors.append(f'publication_status must be one of {sorted(VALID_PUBLICATION_STATUSES)}')
    if payload.get('commercial_links_included') is not False:
        errors.append('commercial_links_included must be false')
    if payload.get('window_mode') != 'full_month':
        errors.append('window_mode must be "full_month"')
    if payload.get('missing_value_policy') != 'null_is_never_zero; sparse_months_disclose_full_month_missing_rate':
        errors.append('missing_value_policy mismatch')
    meth = payload.get('methodology_version')
    if not isinstance(meth, str) or not METHODOLOGY_RE.fullmatch(meth):
        errors.append('methodology_version must match ^v[0-9]+\\.[0-9]+$')

    month_utc = payload.get('month_utc')
    if not isinstance(month_utc, str) or not MONTH_RE.fullmatch(month_utc):
        errors.append('month_utc must match YYYY-MM')
        return errors

    exp_start, exp_end = expected_utc_month_bounds(month_utc)
    month_hours = total_hours_in_month(month_utc)
    if payload.get('window_start_utc') != exp_start:
        errors.append(f'window_start_utc must equal {exp_start} for month_utc={month_utc}')
    if payload.get('window_end_utc') != exp_end:
        errors.append(f'window_end_utc must equal {exp_end} for month_utc={month_utc}')

    min_cov = payload.get('min_coverage_pct')
    if not _is_finite_number(min_cov) or not (0 <= min_cov <= 100):
        errors.append('min_coverage_pct must be a number in [0, 100]')
        return errors
    min_cov_dec = Decimal(str(min_cov))

    cohorts = payload.get('cohorts')
    if not isinstance(cohorts, dict) or set(cohorts.keys()) != VALID_COHORTS:
        errors.append('cohorts must contain exactly fixed_interval and interval_changed')
    else:
        for cname in sorted(VALID_COHORTS):
            cobj = cohorts[cname]
            if not isinstance(cobj, dict):
                errors.append(f'cohorts.{cname} must be an object')
                continue
            _check_exact_keys(cobj, COHORT_KEYS, f'cohorts.{cname}', errors)
            for k in ('series_total', 'series_passing_min_coverage', 'series_below_min_coverage'):
                if not _is_nonneg_int(cobj.get(k)):
                    errors.append(f'cohorts.{cname}.{k} must be an integer >= 0')
            med = cobj.get('median_missing_rate_pct')
            if med is not None and (not _is_finite_number(med) or not (0 <= med <= 100)):
                errors.append(f'cohorts.{cname}.median_missing_rate_pct must be null or in [0, 100]')

    single_rows = payload.get('single_leg_summaries')
    if not isinstance(single_rows, list):
        errors.append('single_leg_summaries must be an array')
        return errors

    cohort_buckets: dict[str, list[dict[str, Any]]] = {'fixed_interval': [], 'interval_changed': []}
    seen_single_keys: set[tuple[str, str]] = set()

    for idx, row in enumerate(single_rows):
        label = f'single_leg_summaries[{idx}]'
        if not isinstance(row, dict):
            errors.append(f'{label} must be an object')
            continue
        _check_exact_keys(row, SINGLE_LEG_KEYS, label, errors)

        vid = row.get('exchange_id')
        if not isinstance(vid, str) or not VENUE_RE.fullmatch(vid):
            errors.append(f'{label}: invalid exchange_id {vid!r}')
        sym = row.get('symbol')
        if not isinstance(sym, str) or not SYMBOL_RE.fullmatch(sym):
            errors.append(f'{label}: invalid symbol {sym!r}')
        if isinstance(vid, str) and isinstance(sym, str):
            pk = (vid, sym)
            if pk in seen_single_keys:
                errors.append(f'{label}: duplicate composite key (exchange_id={vid!r}, symbol={sym!r})')
            seen_single_keys.add(pk)

        cohort = row.get('cohort')
        if cohort not in VALID_COHORTS:
            errors.append(f'{label}: invalid cohort {cohort!r}')
            continue
        cohort_buckets[cohort].append(row)

        intervals = row.get('intervals_observed_hours')
        if (
            not isinstance(intervals, list)
            or not intervals
            or any(isinstance(h, bool) or not isinstance(h, int) or h not in ALLOWED_INTERVAL_HOURS for h in intervals)
        ):
            errors.append(
                f'{label}: intervals_observed_hours must be non-empty integers within {sorted(ALLOWED_INTERVAL_HOURS)}'
            )
            continue

        unique_intervals = sorted(set(intervals))
        if cohort == 'fixed_interval' and len(unique_intervals) != 1:
            errors.append(f'{label}: cohort fixed_interval cannot mix intervals {intervals}')
        elif cohort == 'interval_changed' and len(unique_intervals) < 2:
            errors.append(f'{label}: cohort interval_changed requires >= 2 distinct intervals')

        observed = row.get('observed_settlements')
        expected = row.get('expected_settlements')
        missing = row.get('missing_rate_pct')
        passes = row.get('passes_min_coverage')

        if not _is_nonneg_int(observed):
            errors.append(f'{label}: observed_settlements must be integer >= 0')
            continue
        if not isinstance(passes, bool):
            errors.append(f'{label}: passes_min_coverage must be boolean')
            continue
        if missing is not None and (not _is_finite_number(missing) or not (0 <= missing <= 100)):
            errors.append(f'{label}: missing_rate_pct must be null or in [0, 100]')

        if cohort == 'fixed_interval':
            if not (_is_nonneg_int(expected) and expected >= 1):
                errors.append(f'{label}: fixed_interval requires integer expected_settlements >= 1')
            elif len(unique_intervals) == 1:
                true_expected = expected_settlements_for_month(month_utc, Decimal(unique_intervals[0]))
                if expected != true_expected:
                    errors.append(f'{label}: expected_settlements={expected} != full_month {true_expected}')
        elif cohort == 'interval_changed' and expected is not None and len(unique_intervals) >= 2:
            min_expected = expected_settlements_for_month(month_utc, Decimal(max(unique_intervals)))
            max_expected = expected_settlements_for_month(month_utc, Decimal(min(unique_intervals)))
            if not (_is_nonneg_int(expected) and min_expected <= expected <= max_expected):
                errors.append(
                    f'{label}: interval_changed expected_settlements={expected} outside full_month bounds [{min_expected}, {max_expected}]'
                )

        if expected is not None:
            if not (_is_nonneg_int(expected) and expected >= 1):
                errors.append(f'{label}: expected_settlements must be integer >= 1 or null')
            elif observed > expected:
                errors.append(f'{label}: observed_settlements ({observed}) exceeds expected_settlements ({expected})')
            else:
                true_missing = compute_missing_rate_pct(expected, observed)
                if not _is_finite_number(missing) or abs(Decimal(str(missing)) - true_missing) > Decimal('0.001'):
                    errors.append(f'{label}: missing_rate_pct={missing} != exact {true_missing}')
                coverage = Decimal('100') - true_missing
                expected_pass = (observed > 0) and (coverage >= min_cov_dec)
                if passes is not expected_pass:
                    errors.append(
                        f'{label}: passes_min_coverage={passes} contradicts observed={observed}, coverage={coverage}%'
                    )
        else:
            if missing is not None:
                errors.append(f'{label}: missing_rate_pct must be null when expected_settlements is null')
            if passes is not False:
                errors.append(f'{label}: passes_min_coverage must be false when expected_settlements is null')

        pos_share = row.get('positive_rate_share_pct')
        flips = row.get('direction_flips')
        cum = row.get('cumulative_rate_pct')
        if pos_share is not None and (not _is_finite_number(pos_share) or not (0 <= pos_share <= 100)):
            errors.append(f'{label}: positive_rate_share_pct must be null or in [0, 100]')
        if flips is not None:
            if not _is_nonneg_int(flips):
                errors.append(f'{label}: direction_flips must be null or integer >= 0')
            elif flips > max(0, observed - 1):
                errors.append(f'{label}: direction_flips ({flips}) exceeds max possible ({max(0, observed - 1)})')
        if cum is not None and not _is_finite_number(cum):
            errors.append(f'{label}: cumulative_rate_pct must be null or finite number')

        if observed == 0:
            if passes is not False:
                errors.append(f'{label}: passes_min_coverage must be false when observed_settlements == 0')
            for metric in ('positive_rate_share_pct', 'direction_flips', 'cumulative_rate_pct'):
                if row.get(metric) is not None:
                    errors.append(f'{label}: {metric} must be null when observed_settlements == 0')

    # Reconcile cohorts summary against single_leg_summaries.
    if isinstance(cohorts, dict) and set(cohorts.keys()) == VALID_COHORTS:
        for cname in sorted(VALID_COHORTS):
            cobj = cohorts[cname]
            if not isinstance(cobj, dict):
                continue
            bucket = cohort_buckets[cname]
            exp_total = len(bucket)
            exp_pass = sum(1 for r in bucket if r.get('passes_min_coverage') is True)
            exp_below = sum(1 for r in bucket if r.get('passes_min_coverage') is False)
            if cobj.get('series_total') != exp_total:
                errors.append(f'cohorts.{cname}.series_total={cobj.get("series_total")} != {exp_total}')
            if cobj.get('series_passing_min_coverage') != exp_pass:
                errors.append(
                    f'cohorts.{cname}.series_passing_min_coverage={cobj.get("series_passing_min_coverage")} != {exp_pass}'
                )
            if cobj.get('series_below_min_coverage') != exp_below:
                errors.append(
                    f'cohorts.{cname}.series_below_min_coverage={cobj.get("series_below_min_coverage")} != {exp_below}'
                )
            non_null_missing = [
                Decimal(str(r['missing_rate_pct']))
                for r in bucket
                if _is_finite_number(r.get('missing_rate_pct'))
            ]
            declared_med = cobj.get('median_missing_rate_pct')
            if not non_null_missing:
                if declared_med is not None:
                    errors.append(
                        f'cohorts.{cname}.median_missing_rate_pct must be null when no series has missing_rate_pct'
                    )
            else:
                true_med = Decimal(str(median(non_null_missing)))
                if not _is_finite_number(declared_med) or abs(Decimal(str(declared_med)) - true_med) > Decimal('0.001'):
                    errors.append(f'cohorts.{cname}.median_missing_rate_pct={declared_med} != {true_med}')

    pair_rows = payload.get('pair_carry_summaries')
    if not isinstance(pair_rows, list):
        errors.append('pair_carry_summaries must be an array')
    else:
        seen_pair_keys: set[tuple[str, str, str, str]] = set()
        for idx, row in enumerate(pair_rows):
            label = f'pair_carry_summaries[{idx}]'
            if not isinstance(row, dict):
                errors.append(f'{label} must be an object')
                continue
            _check_exact_keys(row, PAIR_CARRY_KEYS, label, errors)

            sym = row.get('symbol')
            if not isinstance(sym, str) or not SYMBOL_RE.fullmatch(sym):
                errors.append(f'{label}: invalid symbol {sym!r}')
            rt = row.get('route_type')
            if rt not in VALID_ROUTE_TYPES:
                errors.append(f'{label}: invalid route_type {rt!r}')
            long_v = row.get('long_exchange')
            short_v = row.get('short_exchange')
            for leg_key, lv in (('long_exchange', long_v), ('short_exchange', short_v)):
                if not isinstance(lv, str) or not VENUE_RE.fullmatch(lv):
                    errors.append(f'{label}: invalid {leg_key} {lv!r}')
            if rt == 'FF' and isinstance(long_v, str) and long_v == short_v:
                errors.append(f'{label}: FF route cannot use identical long_exchange and short_exchange ({long_v!r})')

            if isinstance(sym, str) and isinstance(rt, str) and isinstance(long_v, str) and isinstance(short_v, str):
                ppk = (sym, rt, long_v, short_v)
                if ppk in seen_pair_keys:
                    errors.append(f'{label}: duplicate composite pair key {ppk!r}')
                seen_pair_keys.add(ppk)

            cohort = row.get('cohort')
            if cohort not in VALID_COHORTS:
                errors.append(f'{label}: invalid cohort {cohort!r}')

            aligned_exp = row.get('aligned_windows_expected')
            aligned = row.get('aligned_windows_observed')
            missing = row.get('missing_rate_pct')
            passes = row.get('passes_min_coverage')
            pos_carry = row.get('positive_carry_share_pct')
            flips = row.get('direction_flips')
            gross = row.get('gross_cumulative_net_pct')

            if not _is_nonneg_int(aligned):
                errors.append(f'{label}: aligned_windows_observed must be integer >= 0')
                continue
            if not isinstance(passes, bool):
                errors.append(f'{label}: passes_min_coverage must be boolean')
                continue
            if missing is not None and (not _is_finite_number(missing) or not (0 <= missing <= 100)):
                errors.append(f'{label}: missing_rate_pct must be null or in [0, 100]')
            if pos_carry is not None and (not _is_finite_number(pos_carry) or not (0 <= pos_carry <= 100)):
                errors.append(f'{label}: positive_carry_share_pct must be null or in [0, 100]')
            if flips is not None:
                if not _is_nonneg_int(flips):
                    errors.append(f'{label}: direction_flips must be null or integer >= 0')
                elif flips > max(0, aligned - 1):
                    errors.append(f'{label}: direction_flips ({flips}) exceeds max possible ({max(0, aligned - 1)})')
            if gross is not None and not _is_finite_number(gross):
                errors.append(f'{label}: gross_cumulative_net_pct must be null or finite number')

            min_month_windows = month_hours // max(ALLOWED_INTERVAL_HOURS)
            valid_fixed_windows = {month_hours // h for h in ALLOWED_INTERVAL_HOURS}

            if cohort == 'fixed_interval' and (not _is_nonneg_int(aligned_exp) or aligned_exp not in valid_fixed_windows):
                errors.append(
                    f'{label}: fixed_interval pair aligned_windows_expected ({aligned_exp}) must be in {sorted(valid_fixed_windows)}'
                )

            if aligned_exp is not None:
                if not (_is_nonneg_int(aligned_exp) and min_month_windows <= aligned_exp <= month_hours):
                    errors.append(
                        f'{label}: aligned_windows_expected ({aligned_exp}) must be integer in [{min_month_windows}, {month_hours}]'
                    )
                elif aligned > aligned_exp:
                    errors.append(
                        f'{label}: aligned_windows_observed ({aligned}) exceeds aligned_windows_expected ({aligned_exp})'
                    )
                else:
                    true_missing = compute_missing_rate_pct(aligned_exp, aligned)
                    if not _is_finite_number(missing) or abs(Decimal(str(missing)) - true_missing) > Decimal('0.001'):
                        errors.append(f'{label}: missing_rate_pct={missing} != exact {true_missing}')
                    coverage = Decimal('100') - true_missing
                    expected_pass = (aligned > 0) and (coverage >= min_cov_dec)
                    if passes is not expected_pass:
                        errors.append(
                            f'{label}: passes_min_coverage={passes} contradicts observed={aligned}, coverage={coverage}%'
                        )
            else:
                if missing is not None:
                    errors.append(f'{label}: missing_rate_pct must be null when aligned_windows_expected is null')
                if passes is not False:
                    errors.append(f'{label}: passes_min_coverage must be false when aligned_windows_expected is null')

            if aligned == 0:
                if passes is not False:
                    errors.append(f'{label}: passes_min_coverage must be false when aligned_windows_observed == 0')
                for metric in ('positive_carry_share_pct', 'direction_flips', 'gross_cumulative_net_pct'):
                    if row.get(metric) is not None:
                        errors.append(f'{label}: {metric} must be null when aligned_windows_observed == 0')

    return errors


def run_self_test() -> None:
    """Verify full_month sparse missing-rate math, schema strictness, and all anti-tamper guards."""
    schema_path = Path(__file__).resolve().parent / 'research_03_schema.json'
    schema = json.loads(schema_path.read_text(encoding='utf-8'))
    assert schema['properties']['window_mode']['const'] == 'full_month'
    assert schema['properties']['commercial_links_included']['const'] is False
    assert 'aligned_windows_expected' in schema['$defs']['pairCarrySummary']['required']

    expected_dec_8h = expected_settlements_for_month('2026-12', Decimal('8'))
    assert expected_dec_8h == 93, f'Expected 93, got {expected_dec_8h}'
    missing_1_of_93 = compute_missing_rate_pct(expected_dec_8h, 1)
    assert missing_1_of_93 == Decimal('98.9247'), f'Expected 98.9247, got {missing_1_of_93}'

    valid_fixture = {
        'schema_version': '1.0.0',
        'dataset_name': '51taoli-research-03-monthly-funding-summary',
        'publisher': '51taoli / 51套利研究组',
        'publication_status': 'schema_ready_awaiting_authorized_export',
        'commercial_links_included': False,
        'window_mode': 'full_month',
        'month_utc': '2026-12',
        'window_start_utc': '2026-12-01T00:00:00Z',
        'window_end_utc': '2027-01-01T00:00:00Z',
        'min_coverage_pct': 80.0,
        'methodology_version': 'v3.0',
        'missing_value_policy': 'null_is_never_zero; sparse_months_disclose_full_month_missing_rate',
        'cohorts': {
            'fixed_interval': {
                'series_total': 1,
                'series_passing_min_coverage': 0,
                'series_below_min_coverage': 1,
                'median_missing_rate_pct': 98.9247,
            },
            'interval_changed': {
                'series_total': 1,
                'series_passing_min_coverage': 1,
                'series_below_min_coverage': 0,
                'median_missing_rate_pct': 8.3333,
            },
        },
        'single_leg_summaries': [
            {
                'exchange_id': 'binance',
                'symbol': 'SYNTH_SPARSE',
                'cohort': 'fixed_interval',
                'intervals_observed_hours': [8],
                'expected_settlements': 93,
                'observed_settlements': 1,
                'missing_rate_pct': 98.9247,
                'passes_min_coverage': False,
                'positive_rate_share_pct': 100.0,
                'direction_flips': 0,
                'cumulative_rate_pct': 0.01,
            },
            {
                'exchange_id': 'bybit',
                'symbol': 'SYNTH_SWITCH',
                'cohort': 'interval_changed',
                'intervals_observed_hours': [8, 4],
                'expected_settlements': 120,
                'observed_settlements': 110,
                'missing_rate_pct': 8.3333,
                'passes_min_coverage': True,
                'positive_rate_share_pct': 62.7273,
                'direction_flips': 4,
                'cumulative_rate_pct': 1.25,
            },
        ],
        'pair_carry_summaries': [
            {
                'symbol': 'SYNTH_PAIR',
                'route_type': 'FF',
                'long_exchange': 'binance',
                'short_exchange': 'bybit',
                'cohort': 'fixed_interval',
                'aligned_windows_expected': 93,
                'aligned_windows_observed': 90,
                'missing_rate_pct': 3.2258,
                'passes_min_coverage': True,
                'positive_carry_share_pct': 75.5556,
                'direction_flips': 3,
                'gross_cumulative_net_pct': 1.42,
            },
        ],
    }
    errs = validate_summary(valid_fixture)
    assert not errs, f'Expected valid synthetic fixture, got errors: {errs}'

    def clone() -> dict[str, Any]:
        return json.loads(json.dumps(valid_fixture))

    negative_cases: list[tuple[str, Any]] = []

    def add_neg(name: str, mutator) -> None:
        obj = clone()
        mutator(obj)
        negative_cases.append((name, obj))

    add_neg('missing publication_status', lambda o: o.pop('publication_status'))
    add_neg('extra top-level raw_ticks', lambda o: o.__setitem__('raw_ticks', []))
    add_neg('wrong window_start_utc', lambda o: o.__setitem__('window_start_utc', '2026-12-31T00:00:00Z'))
    add_neg('sparse fake 0% missing', lambda o: o['single_leg_summaries'][0].__setitem__('missing_rate_pct', 0.0))
    add_neg('mixed intervals in fixed_interval', lambda o: o['single_leg_summaries'][0].__setitem__('intervals_observed_hours', [8, 4]))
    add_neg('illegal interval [720]', lambda o: o['single_leg_summaries'][0].__setitem__('intervals_observed_hours', [720]))
    add_neg('interval_changed out-of-bounds expected=50', lambda o: o['single_leg_summaries'][1].update({'expected_settlements': 50, 'observed_settlements': 45, 'missing_rate_pct': 10.0}))
    add_neg('interval_changed fake 0% on 2/150', lambda o: o['single_leg_summaries'][1].update({'expected_settlements': 150, 'observed_settlements': 2, 'missing_rate_pct': 0.0, 'passes_min_coverage': True}))
    add_neg('interval_changed null expected passes=True', lambda o: o['single_leg_summaries'][1].update({'expected_settlements': None, 'missing_rate_pct': None, 'passes_min_coverage': True}))
    add_neg('single_leg direction_flips > observed-1 (1 obs, 10 flips)', lambda o: o['single_leg_summaries'][0].__setitem__('direction_flips', 10))
    add_neg('single_leg duplicate composite key', lambda o: o['single_leg_summaries'].append(dict(o['single_leg_summaries'][0])))
    add_neg('single_leg invalid symbol charset', lambda o: o['single_leg_summaries'][0].__setitem__('symbol', 'btc/usdt'))
    add_neg('single_leg observed=0 with min_cov=0 passes=True', lambda o: (o.__setitem__('min_coverage_pct', 0.0), o['single_leg_summaries'][0].update({'observed_settlements': 0, 'missing_rate_pct': 100.0, 'passes_min_coverage': True, 'positive_rate_share_pct': None, 'direction_flips': None, 'cumulative_rate_pct': None})))
    add_neg('cohorts count mismatch', lambda o: o['cohorts']['fixed_interval'].__setitem__('series_total', 99))
    add_neg('pair missing aligned_windows_expected', lambda o: o['pair_carry_summaries'][0].pop('aligned_windows_expected'))
    add_neg('pair sparse 1/1 fake 100% coverage', lambda o: o['pair_carry_summaries'][0].update({'aligned_windows_expected': 1, 'aligned_windows_observed': 1, 'missing_rate_pct': 0.0, 'passes_min_coverage': True, 'direction_flips': 0}))
    add_neg('pair interval_changed below min_month_windows', lambda o: o['pair_carry_summaries'][0].update({'cohort': 'interval_changed', 'aligned_windows_expected': 1, 'aligned_windows_observed': 1, 'missing_rate_pct': 0.0, 'passes_min_coverage': True, 'direction_flips': 0}))
    add_neg('pair trailing newline venue bypass', lambda o: o['pair_carry_summaries'][0].__setitem__('short_exchange', 'binance\n'))
    add_neg('single_leg trailing newline symbol bypass', lambda o: o['single_leg_summaries'][0].__setitem__('symbol', 'BTC\n'))
    add_neg('pair observed > expected', lambda o: o['pair_carry_summaries'][0].update({'aligned_windows_observed': 94}))
    add_neg('pair same-exchange FF', lambda o: o['pair_carry_summaries'][0].__setitem__('short_exchange', 'binance'))
    add_neg('pair direction_flips > observed-1', lambda o: o['pair_carry_summaries'][0].__setitem__('direction_flips', 90))
    add_neg('pair duplicate composite key', lambda o: o['pair_carry_summaries'].append(dict(o['pair_carry_summaries'][0])))
    add_neg('pair 0 observed with fake win rate/return/passes', lambda o: o['pair_carry_summaries'][0].update({'aligned_windows_observed': 0, 'missing_rate_pct': 100.0, 'passes_min_coverage': True, 'positive_carry_share_pct': 100.0, 'gross_cumulative_net_pct': 42.0}))

    for case_name, bad_payload in negative_cases:
        assert validate_summary(bad_payload), f'Validator failed to reject negative case: {case_name}'

    print(
        f'OK: research_03_schema.json & validate_research_03.py self-test passed '
        f'({len(negative_cases)}/{len(negative_cases)} negative counterexamples rejected; full_month 98.9247% & all pair/cohort rules verified)'
    )


def main() -> None:
    parser = argparse.ArgumentParser(description='Validate 51taoli Research #03 monthly funding summaries.')
    parser.add_argument('file', nargs='?', help='Path to a Research #03 JSON summary file.')
    parser.add_argument('--self-test', action='store_true', help='Run built-in synthetic reproducibility checks.')
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return
    if not args.file:
        parser.error('Provide a JSON file path or pass --self-test')

    payload = json.loads(Path(args.file).read_text(encoding='utf-8'))
    errs = validate_summary(payload)
    if errs:
        print('\n'.join(errs), file=sys.stderr)
        sys.exit(1)
    print(f'OK: {args.file} conforms to Research #03 schema & missing-rate rules')


if __name__ == '__main__':
    main()
