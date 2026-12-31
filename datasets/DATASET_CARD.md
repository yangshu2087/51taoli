# Dataset Card: 51taoli 47-Exchange Capabilities & VIP0 Base Fee Research Table

**Publisher:** 51taoli / 51套利研究组 · [Live 47-Exchange Directory](https://51taoli.com/exchanges/) · [Public JSON API](https://api.51taoli.com/v2/public/exchanges) · [Formulas](../docs/en/FORMULAS.md) · [Data Notice](../DATA-NOTICE.md)

## Overview

This pure-research dataset provides a **two-layer physically separated**, zero-commercial-link reference snapshot of the **47 crypto and TradFi/RWA trading venues** monitored by 51taoli (**45 derivatives/perpetual**, **31 spot**, across tiers **T1–T5**):

- [`exchanges_47_research.csv`](exchanges_47_research.csv) — Flat UTF-8 CSV table (47 rows × 20 columns) for pandas, DuckDB, R, Excel, and Kaggle notebooks.
- [`exchanges_47_research.json`](exchanges_47_research.json) — Structured JSON snapshot with summary metadata and typed `null` / boolean / numeric fields.
- [`kaggle_verify.ipynb`](kaggle_verify.ipynb) — Reproducible verification and exploratory analysis notebook pre-configured for Kaggle `/kaggle/input` auto-discovery and one-click `Save & Run All`.

### Two-Layer Physical Separation Guarantee

This open research repository is **physically separated** from any commercial onboarding layer:

- **Zero commercial signup URLs, zero affiliate parameters, zero promotional codes, and zero fee-discount marketing fields.**
- Every `official_url` points strictly to the venue's clean public homepage (`https://...`) with no query strings or tracking parameters.
- All records are verified automatically by [`scripts/check_docs.py`](../scripts/check_docs.py) on both CSV and JSON outputs.

---

## Snapshot Coverage Summary (`source_snapshot_date: 2026-12-30`)

| Dimension | Count | Notes |
| --- | --- | --- |
| **Total Venues** | **47** | 26 CEX · 19 DEX · 2 CFD/Ecosystem zones |
| **Market Tiers** | **T1: 7 · T2: 9 · T3: 16 · T4: 13 · T5: 2** | Coverage classification only, not a safety rating |
| **Derivatives / Perp Supported** | **45** | Spot-only venues: Binance Alpha, OKX DEX |
| **Spot Supported** | **31** | Overlapping with perp coverage |
| **Self-Hosted Terminal Route Import Eligible** | **42** | One-click route import into `51taoli-trader` (import never places orders) |
| **Observation-Only Venues** | **5** | `bydfi`, `gmtrade`, `binance_alpha`, `bybitfi`, `gatefi` |
| **Orderbook Depth Tiers** | **A: 14 · B: 26 · C: 7** | A = direct L2 WS; B = secondary/REST; C = quote/pool-only |
| **VIP0 Perp Taker Fee Populated** | **41 / 47** | 6 venues `null`/empty (`variational`, `gmtrade`, `bybitfi`, `gatefi`, `binance_alpha`, `okx_dex`) |
| **VIP0 Spot Taker Fee Populated** | **31 / 47** | Matches all 31 spot-supported venues |
| **VIP0 Maker Fees Populated** | **0 / 47** | Intentionally empty/`null` — never fabricated |

---

## Schema Reference (20 Columns)

| Column | Type (JSON / CSV) | Description |
| --- | --- | --- |
| `exchange_id` | `string` | Canonical snake_case venue identifier (e.g. `binance`, `hyperliquid`, `okx_dex`) |
| `display_name` | `string` | Human-readable venue name |
| `tier` | `string` | Coverage tier (`T1`–`T5`); coverage grouping only, not a security endorsement |
| `venue_category` | `string` | `cex`, `dex`, or `cfd` |
| `venue_family_id` | `string` | Parent venue family (related brands may still maintain separate margin accounts) |
| `perp_supported` | `boolean` | Whether perpetual/derivatives markets are covered |
| `spot_supported` | `boolean` | Whether spot markets are covered |
| `orderbook_tier` | `string` | Orderbook collection tier (`A`, `B`, `C`) |
| `trader_route_import_supported` | `boolean` | Eligible for one-click route import into self-hosted `51taoli-trader` (42 true, 5 false) |
| `observation_only` | `boolean` | Exact complement of `trader_route_import_supported` (5 true) |
| `operational_status` | `string` | Public feed status snapshot (`live`, `live_rest`, `unavailable_pending_recovery`, etc.) |
| `vip0_perp_maker_fee_pct` | `number \| null` | Public VIP0 perpetual maker fee (%) — **left `null`/empty because unverified in source** |
| `vip0_perp_taker_fee_pct` | `number \| null` | Public VIP0 estimated perpetual taker fee (%) |
| `vip0_spot_maker_fee_pct` | `number \| null` | Public VIP0 spot maker fee (%) — **left `null`/empty because unverified in source** |
| `vip0_spot_taker_fee_pct` | `number \| null` | Public VIP0 estimated spot taker fee (%) |
| `vip0_tradfi_spot_taker_fee_pct` | `number \| null` | Public VIP0 estimated TradFi/RWA spot taker fee (%) where applicable |
| `vip0_cfd_taker_fee_pct` | `number \| null` | Public VIP0 estimated CFD taker fee (%) (`null` where unavailable) |
| `fee_basis` | `string` | Provenance label (`public_base_tier_estimated`) |
| `fee_verified_at` | `string (ISO date)` | Last manual/scheduled verification date of public VIP0 fee schedule |
| `official_url` | `string (HTTPS URL)` | Clean official venue homepage without tracking or invite parameters |

---

## Data Honesty & Limitations

1. **Missing is NEVER zero:** Empty CSV cells and JSON `null` values mean data is unavailable, unverified, or not applicable — never `0%` fee. In particular, `vip0_perp_maker_fee_pct` and `vip0_spot_maker_fee_pct` are intentionally left empty across all 47 rows because the upstream configuration records public VIP0 taker baselines only.
2. **Account-specific fees vary:** Actual trading fees depend on VIP volume tiers, native token fee payments, temporary zero-fee promotions, maker/taker execution, and regional account rules. Always confirm live fees inside your own exchange account.
3. **Import eligibility is not order execution:** `trader_route_import_supported = true` only indicates the venue is eligible for one-click parameter import into the self-hosted terminal. Import never submits orders; live availability still requires checking both legs, instruments, node version, and account permissions.

---

## Reproducibility & Kaggle Usage

1. Upload `datasets/exchanges_47_research.csv`, `datasets/exchanges_47_research.json`, and `datasets/DATASET_CARD.md` as a public Kaggle Dataset.
2. Attach `datasets/kaggle_verify.ipynb` as a linked public Kaggle Notebook and click **Save & Run All**.
3. The notebook automatically detects `/kaggle/input/**/exchanges_47_research.csv` (and falls back to local repo paths when executed offline), runs all integrity assertions, and renders fee-distribution and tier-coverage visuals.

## Citation & Licensing

- **Code & Notebook (`kaggle_verify.ipynb`):** [MIT License](../LICENSE).
- **Research Dataset & Market Metadata:** See [DATA-NOTICE.md](../DATA-NOTICE.md) and [CITATION.cff](../CITATION.cff). Always cite the publisher (`51taoli / 51套利研究组`), snapshot date (`2026-12-30`), and missing-value rules when reproducing results.
