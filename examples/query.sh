#!/usr/bin/env bash
# 51taoli Read-Only Market Intelligence API shell/curl quickstart.
#
# License: MIT (example code only).
# Data Notice: This MIT license covers this sample script only and does NOT grant
# commercial redistribution rights for 51taoli market data, snapshots, or feeds.
#
# This sample sends REST GET requests, not MCP calls.
# Free MCP https://mcp.51taoli.com/mcp (5 tools): get_data_status,
# scan_top_opportunities, scan_funding_arbitrage, calculate_funding_payback,
# list_exchanges. Scans: limit <= 50, no scope. Read-only prompts/resources.
# Paid MCP https://api.51taoli.com/developer/mcp: Bearer, Starter 7 / Pro 8.
# REST uses separate paths and limits; only explicit paid mode sends a key.
# Requires curl 7.84+ and jq 1.6+.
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

get() {
  local response status body
  response=$(curl -sS --max-time 10 -w $'\n%{http_code}:%header{retry-after}' "$@")
  status=${response##*$'\n'}
  body=${response%$'\n'*}
  case "$status" in
    200:*) ;;
    429:*) echo "HTTP 429: back off; Retry-After: ${status#*:}" >&2; return 1 ;;
    409:*) echo "Cursor expired; restart at page 1." >&2; return 1 ;;
    *) echo "HTTP ${status%%:*}: data unavailable." >&2; return 1 ;;
  esac
  jq '
    if .stale or (.expires_at_ms != null and .expires_at_ms <= now * 1000)
      then error("Stale or expired snapshot; wait for a fresh generation.")
    elif .overall_status == "unavailable" then error("Snapshot unavailable.")
    elif .mode == "degraded" or .overall_status == "degraded"
      then "Degraded snapshot; verify timestamps before use.", .
      elif .items == [] or .exchanges == [] then "No matches in this snapshot; missing is not zero."
      elif .exchanges then [.exchanges[] | {id, display_name, perp_supported, spot_supported, trader_route_import_supported}]
      else . end
  ' <<< "$body"
}

case "$MODE" in
  free)
    echo "==> [Free Edge] 1. Data status (47-venue snapshot health)"
    get "${FREE_BASE_URL}/v1/status"

    echo "==> [Free Edge] 2. Top 3 spread opportunities"
    get "${FREE_BASE_URL}/v1/opportunities?limit=3"

    echo "==> [Free Edge] 3. Top 3 funding arbitrage pairs (native intervals preserved)"
    get "${FREE_BASE_URL}/v1/funding?view=pairs&limit=3"

    echo "==> [Free Edge] 4. V2 strong signals & compact risk highlights"
    get "${FREE_BASE_URL}/v1/signals?limit=3"

    echo "==> [Public Directory] 5. Canonical 47-exchange directory (/v2/public/exchanges)"
    get "${PAID_BASE_URL}/v2/public/exchanges"
    ;;

  paid)
    if [[ -z "${TAOLI_API_KEY:-}" ]]; then
      echo "Error: TAOLI_API_KEY is not set. Export TAOLI_API_KEY or run 'bash examples/query.sh free'." >&2
      exit 1
    fi

    echo "==> [Paid Developer] 1. Snapshot status"
    get "${PAID_BASE_URL}/developer/v1/status" \
      -H "Authorization: Bearer ${TAOLI_API_KEY}"

    echo "==> [Paid Developer] 2. Cursor-paginated exact routes for asset=${ASSET} (param is 'asset', not 'symbol')"
    get "${PAID_BASE_URL}/developer/v2/routes?limit=3" -G --data-urlencode "asset=${ASSET}" \
      -H "Authorization: Bearer ${TAOLI_API_KEY}"

    echo "==> [Paid Developer] 3. Structured risk intelligence for asset=${ASSET}"
    get "${PAID_BASE_URL}/developer/v1/risk-intel" -G --data-urlencode "asset=${ASSET}" \
      -H "Authorization: Bearer ${TAOLI_API_KEY}"
    ;;

  *)
    echo "Usage: bash examples/query.sh [free|paid] [ASSET]" >&2
    exit 1
    ;;
esac
