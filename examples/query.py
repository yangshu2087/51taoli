#!/usr/bin/env python3
"""51taoli Read-Only Market Intelligence API example (Free Edge & Paid Developer).

License: MIT (example code only).
Data Notice: This MIT license covers this sample script only and does NOT grant
commercial redistribution rights for 51taoli market data, snapshots, or feeds.
Commercial licensing ($299+/mo): https://51taoli.com/subscription#commercial

Usage:
  # Free Edge Layer (no API key required)
  python3 examples/query.py --endpoint opportunities --limit 5
  python3 examples/query.py --endpoint funding --limit 5
  python3 examples/query.py --endpoint signals --limit 5
  python3 examples/query.py --endpoint status

  # Paid Developer Layer (Starter / Pro; set TAOLI_API_KEY in environment)
  export TAOLI_API_KEY="td1.<account_id>.<secret>"
  python3 examples/query.py --mode paid --endpoint routes --asset BTC --limit 5
  python3 examples/query.py --mode paid --endpoint risk-intel --asset BTC
  python3 examples/query.py --mode paid --endpoint opportunities --scope top200 --limit 5
  python3 examples/query.py --mode paid --endpoint funding --limit 5
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

FREE_BASE_URL = os.environ.get("TAOLI_FREE_BASE_URL", "https://mcp.51taoli.com").rstrip("/")
PAID_BASE_URL = os.environ.get("TAOLI_PAID_BASE_URL", "https://api.51taoli.com").rstrip("/")


def build_request(args: argparse.Namespace) -> tuple[str, dict[str, str]]:
    headers = {
        "Accept": "application/json",
        "User-Agent": "51taoli-public-example-python/1.0",
    }

    if args.mode == "free":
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

    api_key = os.environ.get("TAOLI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit(
            "TAOLI_API_KEY is not set. Export TAOLI_API_KEY or run with --mode free."
        )
    headers["Authorization"] = f"Bearer {api_key}"

    if args.endpoint == "routes":
        if not args.asset:
            raise SystemExit("--asset is required for --endpoint routes (parameter name is `asset`).")
        params = {"asset": args.asset, "limit": min(args.limit, 20)}
        return f"{PAID_BASE_URL}/developer/v1/routes?{urlencode(params)}", headers

    if args.endpoint == "opportunities":
        params = {"scope": args.scope, "limit": args.limit}
        if args.venue:
            params["venue"] = args.venue
        return f"{PAID_BASE_URL}/developer/v1/opportunities?{urlencode(params)}", headers

    if args.endpoint == "funding":
        params = {"scope": args.scope, "limit": args.limit}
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
        params = {"days": args.days, "limit": min(args.limit, 20)}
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
            409: "Snapshot rotated during pagination; restart from offset=0.",
            429: f"Rate or UTC daily limit reached. Retry-After: {retry_after or 'see headers'}s.",
            503: "Snapshot unavailable or service circuit protection active; retry shortly.",
        }
        hint = hints.get(exc.code, "Request failed.")
        print(f"HTTP {exc.code}: {hint}\nResponse: {body}", file=sys.stderr)
        raise SystemExit(1) from None
    except URLError as exc:
        print(f"Network error contacting {url}: {exc.reason}", file=sys.stderr)
        raise SystemExit(1) from None


def main() -> None:
    parser = argparse.ArgumentParser(description="51taoli Read-Only API example (Free & Paid).")
    parser.add_argument(
        "--mode",
        choices=("free", "paid"),
        default="paid" if os.environ.get("TAOLI_API_KEY") else "free",
        help="API tier (defaults to 'paid' if TAOLI_API_KEY is set, otherwise 'free').",
    )
    parser.add_argument(
        "--endpoint",
        choices=("opportunities", "funding", "signals", "status", "routes", "risk-intel", "rankings"),
        default="opportunities",
    )
    parser.add_argument("--asset", default="", help="Asset symbol (e.g. BTC). Required for routes/risk-intel.")
    parser.add_argument("--venue", default="", help="Optional exchange filter (e.g. binance).")
    parser.add_argument("--scope", choices=("top200", "full"), default="top200", help="Paid scan scope (`full` requires Pro).")
    parser.add_argument("--days", type=int, choices=(1, 3), default=1, help="Window for paid rankings (1 or 3).")
    parser.add_argument("--limit", type=int, default=5, help="Result limit.")
    args = parser.parse_args()

    url, headers = build_request(args)
    data = fetch_json(url, headers)
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
