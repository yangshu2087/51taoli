#!/usr/bin/env python3
"""Zero-dependency validator & reproducibility scaffold for 51taoli Research #03 monthly funding summaries.

License: MIT (code only; see LICENSE and DATA-NOTICE.md).
Brand: 51taoli / 51套利研究组 (strictly read-only, zero commercial links).

Validates an authorized monthly funding summary JSON against datasets/research_03_schema.json:
- Explicit UTC full_month window accounting (sparse months must disclose true missing_rate_pct, never 0%).
- Strict separation between fixed_interval and interval_changed (e.g. 8h -> 4h -> 8h) cohorts.
- Missing-is-not-zero discipline and zero prohibited commercial/branding strings.

Usage:
  python3 datasets/validate_research_03.py --self-test
  python3 datasets/validate_research_03.py path/to/monthly_summary.json
"""
from __future__ import annotations

import argparse
from calendar import monthrange
from decimal import Decimal, ROUND_HALF_EVEN
import json
from pathlib import Path
import re
import sys
from typing import Any

# Self-safe character-class pattern so this validator does not self-match repository scans.
FORBIDDEN_TEXT = re.compile(
    r'\u674e\u5c0f\u5e74|xiao[y]i|小[亿]|referr[a]l[_-]?(?:code|url)?|go[_-]redir[e]ct[_-]?path|reb[a]te|返[佣]',
    re.I,
)
MONTH_RE = re.compile(r'^([0-9]{4})-(0[1-9]|1[0-2])$')
VENUE_RE = re.compile(r'^[a-z0-9_-]{1,32}$')
VALID_ROUTE_TYPES = {'FF', 'SF', 'FS', 'TF', 'FT'}


def expected_settlements_for_month(month_utc: str, interval_hours: Decimal) -> int:
    """Exact count of expected settlements in a full UTC calendar month for a fixed cadence."""
    match = MONTH_RE.match(month_utc)
    if not match:
        raise ValueError(f'Invalid month_utc: {month_utc!r}')
    if interval_hours <= 0:
        raise ValueError('interval_hours must be > 0')
    year, month = int(match.group(1)), int(match.group(2))
    days = monthrange(year, month)[1]
    total_hours = Decimal(days * 24)
    if total_hours % interval_hours != 0:
        raise ValueError(f'{days * 24}h month is not evenly divisible by {interval_hours}h')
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

    if payload.get('schema_version') != '1.0.0':
        errors.append('schema_version must equal "1.0.0"')
    if payload.get('dataset_name') != '51taoli-research-03-monthly-funding-summary':
        errors.append('dataset_name mismatch')
    if payload.get('publisher') != '51taoli / 51套利研究组':
        errors.append('publisher must be "51taoli / 51套利研究组"')
    if payload.get('commercial_links_included') is not False:
        errors.append('commercial_links_included must be false')
    if payload.get('window_mode') != 'full_month':
        errors.append('window_mode must be "full_month"')
    if payload.get('missing_value_policy') != 'null_is_never_zero; sparse_months_disclose_full_month_missing_rate':
        errors.append('missing_value_policy mismatch')

    month_utc = payload.get('month_utc')
    if not isinstance(month_utc, str) or not MONTH_RE.match(month_utc):
        errors.append('month_utc must match YYYY-MM')
        return errors

    min_cov = payload.get('min_coverage_pct')
    if not isinstance(min_cov, (int, float)) or isinstance(min_cov, bool) or not (0 <= min_cov <= 100):
        errors.append('min_coverage_pct must be a number in [0, 100]')
        return errors

    cohorts = payload.get('cohorts')
    if not isinstance(cohorts, dict) or set(cohorts.keys()) != {'fixed_interval', 'interval_changed'}:
        errors.append('cohorts must contain exactly fixed_interval and interval_changed')

    single_rows = payload.get('single_leg_summaries')
    if not isinstance(single_rows, list):
        errors.append('single_leg_summaries must be an array')
        return errors

    for idx, row in enumerate(single_rows):
        if not isinstance(row, dict):
            errors.append(f'single_leg_summaries[{idx}] must be an object')
            continue
        vid = row.get('exchange_id', '')
        if not isinstance(vid, str) or not VENUE_RE.match(vid):
            errors.append(f'single_leg_summaries[{idx}]: invalid exchange_id {vid!r}')
        cohort = row.get('cohort')
        intervals = row.get('intervals_observed_hours')
        if not isinstance(intervals, list) or not intervals or any(
            not isinstance(h, (int, float)) or isinstance(h, bool) or h <= 0 for h in intervals
        ):
            errors.append(f'single_leg_summaries[{idx}]: intervals_observed_hours must be non-empty positive numbers')
            continue

        unique_intervals = sorted({Decimal(str(h)) for h in intervals})
        if cohort == 'fixed_interval' and len(unique_intervals) != 1:
            errors.append(
                f'single_leg_summaries[{idx}]: cohort fixed_interval cannot mix intervals {intervals}'
            )
        elif cohort == 'interval_changed' and len(unique_intervals) < 2:
            errors.append(
                f'single_leg_summaries[{idx}]: cohort interval_changed requires >= 2 distinct intervals'
            )
        elif cohort not in {'fixed_interval', 'interval_changed'}:
            errors.append(f'single_leg_summaries[{idx}]: invalid cohort {cohort!r}')

        observed = row.get('observed_settlements')
        expected = row.get('expected_settlements')
        missing = row.get('missing_rate_pct')
        passes = row.get('passes_min_coverage')

        if not isinstance(observed, int) or isinstance(observed, bool) or observed < 0:
            errors.append(f'single_leg_summaries[{idx}]: observed_settlements must be integer >= 0')
            continue

        if cohort == 'fixed_interval' and len(unique_intervals) == 1:
            true_expected = expected_settlements_for_month(month_utc, unique_intervals[0])
            if expected != true_expected:
                errors.append(
                    f'single_leg_summaries[{idx}]: expected_settlements={expected} != full_month {true_expected}'
                )
            elif observed > true_expected:
                errors.append(f'single_leg_summaries[{idx}]: observed_settlements exceeds full_month expected')
            else:
                true_missing = compute_missing_rate_pct(true_expected, observed)
                if missing is None or abs(Decimal(str(missing)) - true_missing) > Decimal('0.001'):
                    errors.append(
                        f'single_leg_summaries[{idx}]: missing_rate_pct={missing} != exact full_month {true_missing}'
                    )
                coverage = Decimal('100') - true_missing
                expected_pass = coverage >= Decimal(str(min_cov))
                if passes is not expected_pass:
                    errors.append(
                        f'single_leg_summaries[{idx}]: passes_min_coverage={passes} contradicts coverage {coverage}%'
                    )

        # Missing-is-not-zero check: 0 observations must yield null rate metrics, never 0.
        if observed == 0:
            for metric in ('positive_rate_share_pct', 'direction_flips', 'cumulative_rate_pct'):
                if row.get(metric) is not None:
                    errors.append(f'single_leg_summaries[{idx}]: {metric} must be null when observed_settlements == 0')

    pair_rows = payload.get('pair_carry_summaries')
    if not isinstance(pair_rows, list):
        errors.append('pair_carry_summaries must be an array')
    else:
        for idx, row in enumerate(pair_rows):
            if not isinstance(row, dict):
                errors.append(f'pair_carry_summaries[{idx}] must be an object')
                continue
            if row.get('route_type') not in VALID_ROUTE_TYPES:
                errors.append(f'pair_carry_summaries[{idx}]: invalid route_type {row.get("route_type")!r}')
            if row.get('cohort') not in {'fixed_interval', 'interval_changed'}:
                errors.append(f'pair_carry_summaries[{idx}]: invalid cohort {row.get("cohort")!r}')

    return errors


def run_self_test() -> None:
    """Verify full_month sparse missing-rate math and cohort separation using synthetic fixtures."""
    schema_path = Path(__file__).resolve().parent / 'research_03_schema.json'
    schema = json.loads(schema_path.read_text(encoding='utf-8'))
    assert schema['properties']['window_mode']['const'] == 'full_month'
    assert schema['properties']['commercial_links_included']['const'] is False

    # Synthetic fixture 1: 8h contract in 31-day December with 1 observation -> 93 expected, 98.9247% missing.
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
                'median_missing_rate_pct': None,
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
                'expected_settlements': None,
                'observed_settlements': 110,
                'missing_rate_pct': None,
                'passes_min_coverage': True,
                'positive_rate_share_pct': 62.7273,
                'direction_flips': 4,
                'cumulative_rate_pct': 1.25,
            },
        ],
        'pair_carry_summaries': [],
    }
    errs = validate_summary(valid_fixture)
    assert not errs, f'Expected valid synthetic fixture, got errors: {errs}'

    # Negative test 1: claiming 0% missing rate on 1/93 sparse December series MUST fail.
    bad_missing = json.loads(json.dumps(valid_fixture))
    bad_missing['single_leg_summaries'][0]['missing_rate_pct'] = 0.0
    assert validate_summary(bad_missing), 'Validator must reject fake 0% missing rate on sparse month'

    # Negative test 2: mixing 8h and 4h inside fixed_interval cohort MUST fail.
    bad_cohort = json.loads(json.dumps(valid_fixture))
    bad_cohort['single_leg_summaries'][0]['intervals_observed_hours'] = [8, 4]
    assert validate_summary(bad_cohort), 'Validator must reject mixed intervals in fixed_interval cohort'

    print('OK: research_03_schema.json & validate_research_03.py self-test passed (full_month 98.9247% & cohort separation verified)')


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
