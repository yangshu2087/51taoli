#!/usr/bin/env bash
# 51taoli Read-Only Market Intelligence API shell/curl quickstart.
#
# License: MIT (example code only).
# Data Notice: This MIT license covers this sample script only and does NOT grant
# commercial redistribution rights for 51taoli market data, snapshots, or feeds.
#
# Usage:
#   # Free Edge & Public Directory (no API key required)
#   bash examples/query.sh free
#
#   # Paid Developer Layer (Starter / Pro; export TAOLI_API_KEY first)
#   export TAOLI_API_KEY="td1.<account_id>.<secret>"
#   bash examples/query.sh paid BTC

set -euo pipefail

MODE="${1:-free}"
ASSET="${2:-BTC}"
FREE_BASE_URL="${TAOLI_FREE_BASE_URL:-https://mcp.51taoli.com}"
PAID_BASE_URL="${TAOLI_PAID_BASE_URL:-https://api.51taoli.com}"

case "$MODE" in
  free)
    echo "==> [Free Edge] 1. Data status (47-venue snapshot health)"
    curl -sS "${FREE_BASE_URL}/v1/status"
    echo ""

    echo "==> [Free Edge] 2. Top 3 spread opportunities"
    curl -sS "${FREE_BASE_URL}/v1/opportunities?limit=3"
    echo ""

    echo "==> [Free Edge] 3. Top 3 funding arbitrage pairs (native intervals preserved)"
    curl -sS "${FREE_BASE_URL}/v1/funding?view=pairs&limit=3"
    echo ""

    echo "==> [Free Edge] 4. V2 strong signals & compact risk highlights"
    curl -sS "${FREE_BASE_URL}/v1/signals?limit=3"
    echo ""

    echo "==> [Public Directory] 5. Canonical 47-exchange directory (/v2/public/exchanges)"
    curl -sS "${PAID_BASE_URL}/v2/public/exchanges"
    echo ""
    ;;

  paid)
    if [[ -z "${TAOLI_API_KEY:-}" ]]; then
      echo "Error: TAOLI_API_KEY is not set. Export TAOLI_API_KEY or run 'bash examples/query.sh free'." >&2
      exit 1
    fi

    echo "==> [Paid Developer] 1. Snapshot status"
    curl -sS "${PAID_BASE_URL}/developer/v1/status" \
      -H "Authorization: Bearer ${TAOLI_API_KEY}"
    echo ""

    echo "==> [Paid Developer] 2. Cursor-paginated exact routes for asset=${ASSET} (param is 'asset', not 'symbol')"
    curl -sS "${PAID_BASE_URL}/developer/v2/routes?asset=${ASSET}&limit=3" \
      -H "Authorization: Bearer ${TAOLI_API_KEY}"
    echo ""

    echo "==> [Paid Developer] 3. Structured risk intelligence for asset=${ASSET}"
    curl -sS "${PAID_BASE_URL}/developer/v1/risk-intel?asset=${ASSET}" \
      -H "Authorization: Bearer ${TAOLI_API_KEY}"
    echo ""
    ;;

  *)
    echo "Usage: bash examples/query.sh [free|paid] [ASSET]" >&2
    exit 1
    ;;
esac
