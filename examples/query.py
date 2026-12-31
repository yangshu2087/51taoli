#!/usr/bin/env python3
"""51taoli Read-Only Market Intelligence API example (Free Edge, Public Directory & Paid Developer).

License: MIT (example code only).
Data Notice: This MIT license covers this sample script only and does NOT grant
commercial redistribution rights for 51taoli market data, snapshots, or feeds.

This sample sends REST GET requests, not MCP calls.
Free MCP https://mcp.51taoli.com/mcp (5 tools): get_data_status,
scan_top_opportunities, scan_funding_arbitrage, calculate_funding_payback,
list_exchanges. Scans: limit <= 50, no scope. Read-only prompts/resources.
Paid MCP https://api.51taoli.com/developer/mcp: Bearer, Starter 7 / Pro 8.
REST uses separate paths and limits; only explicit paid mode sends a key.

Usage:
  # Free Edge & Public Directory (no API key required)
  python3 examples/query.py --endpoint opportunities --limit 5
  python3 examples/query.py --endpoint funding --limit 5
  python3 examples/query.py --endpoint signals --limit 5
  python3 examples/query.py --endpoint status
  python3 examples/query.py --endpoint exchanges

  # Paid Developer Layer (Starter / Pro; set TAOLI_API_KEY in environment)
  export TAOLI_API_KEY="td1.<account_id>.<secret>"
  python3 examples/query.py --mode paid --endpoint routes --asset BTC --limit 5
  python3 examples/query.py --mode paid --endpoint risk-intel --asset BTC
  python3 examples/query.py --mode paid --endpoint opportunities --scope top200 --limit 5
  python3 examples/query.py --mode paid --endpoint funding --limit 5
  python3 examples/query.py --mode paid --endpoint rankings --window 3d --limit 10
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

FREE_BASE_URL = os.environ.get("TAOLI_FREE_BASE_URL", "https://mcp.51taoli.com").rstrip("/")
PAID_BASE_URL = os.environ.get("TAOLI_PAID_BASE_URL", "https://api.51taoli.com").rstrip("/")


def build_request(args: argparse.Namespace) -> tuple[str, dict[str, str]]:
    headers = {
        "Accept": "application/json",
        "User-Agent": "51taoli-public-example-python/2.0",
    }

    if args.endpoint == "exchanges":
        return f"{PAID_BASE_URL}/v2/public/exchanges", headers

    if args.mode == "free":
        if args.scope:
            raise SystemExit("--scope is for paid scans only.")
        if args.endpoint == "opportunities":
            params = {"limit": args.limit}
            if args.asset:
                params["symbol"] = args.asset
            if args.venue:
                params["venue"] = args.venue
            return f"{FREE_BASE_URL}/v1/opportunities?{urlencode(params)}", headers

        if args.endpoint == "funding":
            params = {"view": "pairs", "limit": args.limit}
            if args.asset:
                params["symbol"] = args.asset
            if args.venue:
                params["venue"] = args.venue
            return f"{FREE_BASE_URL}/v1/funding?{urlencode(params)}", headers

        if args.endpoint == "signals":
            params = {"category": "all", "limit": args.limit}
            if args.asset:
                params["symbol"] = args.asset
            if args.venue:
                params["venue"] = args.venue
            return f"{FREE_BASE_URL}/v1/signals?{urlencode(params)}", headers

        if args.endpoint == "status":
            return f"{FREE_BASE_URL}/v1/status", headers

        raise SystemExit(
            f"Endpoint '{args.endpoint}' requires --mode paid (Starter/Pro TAOLI_API_KEY)."
        )

    if args.endpoint == "signals":
        raise SystemExit(
            "Endpoint 'signals' is a Free Edge endpoint; run with --mode free (no API key required)."
        )

    api_key = os.environ.get("TAOLI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit(
            "TAOLI_API_KEY is not set. Export TAOLI_API_KEY or run with --mode free."
        )
    headers["Authorization"] = f"Bearer {api_key}"

    if args.endpoint == "routes":
        params: dict[str, object] = {"limit": min(args.limit, 100)}
        if args.asset:
            params["asset"] = args.asset
        if args.cursor:
            params["cursor"] = args.cursor
        return f"{PAID_BASE_URL}/developer/v2/routes?{urlencode(params)}", headers

    if args.endpoint == "opportunities":
        params = {"scope": args.scope or "top200", "limit": args.limit}
        if args.asset:
            params["symbol"] = args.asset
        if args.venue:
            params["venue"] = args.venue
        return f"{PAID_BASE_URL}/developer/v1/opportunities?{urlencode(params)}", headers

    if args.endpoint == "funding":
        params = {"scope": args.scope or "top200", "limit": args.limit}
        if args.asset:
            params["symbol"] = args.asset
        if args.venue:
            params["venue"] = args.venue
        return f"{PAID_BASE_URL}/developer/v1/funding?{urlencode(params)}", headers

    if args.endpoint == "risk-intel":
        if not args.asset:
            raise SystemExit("--asset is required for --endpoint risk-intel (e.g. --asset BTC).")
        params = {"asset": args.asset}
        if args.venue:
            params["venue"] = args.venue
        return f"{PAID_BASE_URL}/developer/v1/risk-intel?{urlencode(params)}", headers

    if args.endpoint == "rankings":
        params = {"window": args.window, "limit": min(args.limit, 100)}
        return f"{PAID_BASE_URL}/developer/v1/rankings?{urlencode(params)}", headers

    if args.endpoint == "status":
        return f"{PAID_BASE_URL}/developer/v1/status", headers

    raise SystemExit(f"Unsupported paid endpoint: {args.endpoint}")


def fetch_json(url: str, headers: dict[str, str], timeout: float = 10.0) -> dict:
    req = Request(url, headers=headers, method="GET")
    try:
        with urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        retry_after = exc.headers.get("Retry-After")
        hints = {
            401: "Check TAOLI_API_KEY (missing, malformed, expired, or revoked).",
            403: "Check your Starter/Pro subscription tier for this endpoint or scope.",
            409: "Cursor snapshot expired; restart pagination from page 1.",
            429: f"Rate or UTC daily limit reached. Wait for Retry-After: {retry_after or 'back off before retrying'}.",
            503: "Snapshot unavailable or service circuit protection active; retry shortly.",
        }
        hint = hints.get(exc.code, "Request failed.")
        print(f"HTTP {exc.code}: {hint}\nResponse: {body}", file=sys.stderr)
        raise SystemExit(1) from None
    except URLError as exc:
        print(f"Network error contacting {url}: {exc.reason}", file=sys.stderr)
        raise SystemExit(1) from None


def main() -> None:
    parser = argparse.ArgumentParser(description="51taoli Read-Only API example (Free, Public & Paid).")
    parser.add_argument(
        "--mode",
        choices=("free", "paid"),
        default="free",
        help="Use paid only for Developer REST (default: free).",
    )
    parser.add_argument(
        "--endpoint",
        choices=("opportunities", "funding", "signals", "status", "exchanges", "routes", "risk-intel", "rankings"),
        default="opportunities",
    )
    parser.add_argument("--asset", default="", help="Asset symbol (e.g. BTC). Required for risk-intel.")
    parser.add_argument("--venue", default="", help="Optional exchange filter (e.g. binance).")
    parser.add_argument("--scope", choices=("top200", "full"), help="Paid scan scope (`full` requires Pro).")
    parser.add_argument("--window", choices=("1d", "3d"), default="3d", help="Window for Pro historical rankings (1d or 3d).")
    parser.add_argument("--cursor", default="", help="Opaque cursor for /developer/v2/routes pagination.")
    parser.add_argument("--limit", type=int, default=5, help="Result limit.")
    args = parser.parse_args()

    url, headers = build_request(args)
    data = fetch_json(url, headers)
    expires = data.get("expires_at_ms")
    if data.get("stale") or (expires is not None and expires <= time.time() * 1000):
        raise SystemExit("Stale or expired snapshot; wait for a fresh generation.")
    if data.get("overall_status") == "unavailable":
        raise SystemExit("Snapshot unavailable.")
    if "degraded" in (data.get("mode"), data.get("overall_status")):
        print("Degraded snapshot; verify timestamps before use.", file=sys.stderr)
    if data.get("items") == [] or data.get("exchanges") == []:
        print("No matches in this snapshot; missing is not zero.", file=sys.stderr)
    if args.endpoint == "exchanges":
        fields = ("id", "display_name", "perp_supported", "spot_supported", "trader_route_import_supported")
        data = [{key: row.get(key) for key in fields} for row in data["exchanges"]]
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
