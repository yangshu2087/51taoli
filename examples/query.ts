/**
 * 51taoli Read-Only Market Intelligence API example (Free Edge, Public Directory & Paid Developer).
 *
 * License: MIT (example code only).
 * Data Notice: This MIT license covers this sample script only and does NOT grant
 * commercial redistribution rights for 51taoli market data, snapshots, or feeds.
 *
 * Requirements: Node.js 20+ (built-in fetch) or Bun / Deno.
 *
 * Usage:
 *   # Free Edge & Public Directory (no API key required)
 *   npx tsx examples/query.ts opportunities --limit=5
 *   npx tsx examples/query.ts funding --limit=5
 *   npx tsx examples/query.ts signals --limit=5
 *   npx tsx examples/query.ts status
 *   npx tsx examples/query.ts exchanges
 *
 *   # Paid Developer Layer (Starter / Pro)
 *   export TAOLI_API_KEY="td1.<account_id>.<secret>"
 *   npx tsx examples/query.ts routes --mode=paid --asset=BTC --limit=5
 *   npx tsx examples/query.ts risk-intel --mode=paid --asset=BTC
 *   npx tsx examples/query.ts rankings --mode=paid --window=3d --limit=10
 */

type Mode = "free" | "paid";
type Endpoint =
  | "opportunities"
  | "funding"
  | "signals"
  | "status"
  | "exchanges"
  | "routes"
  | "risk-intel"
  | "rankings";

interface RouteLinks {
  details: string;
  monitor: string;
}

const FREE_BASE_URL = (process.env.TAOLI_FREE_BASE_URL ?? "https://mcp.51taoli.com").replace(/\/+$/, "");
const PAID_BASE_URL = (process.env.TAOLI_PAID_BASE_URL ?? "https://api.51taoli.com").replace(/\/+$/, "");

function parseArgs(argv: string[]) {
  const endpoint = (argv[0] ?? "opportunities") as Endpoint;
  const opts: Record<string, string> = {};
  for (const arg of argv.slice(1)) {
    if (arg.startsWith("--")) {
      const [k, v = "true"] = arg.slice(2).split("=", 2);
      opts[k] = v;
    }
  }
  const explicitMode = opts.mode as Mode | undefined;
  const mode: Mode =
    explicitMode ??
    (endpoint === "signals"
      ? "free"
      : endpoint === "routes" || endpoint === "risk-intel" || endpoint === "rankings"
        ? "paid"
        : process.env.TAOLI_API_KEY
          ? "paid"
          : "free");
  return {
    endpoint,
    mode,
    asset: opts.asset ?? "",
    venue: opts.venue ?? "",
    scope: opts.scope ?? "top200",
    window: opts.window ?? "3d",
    cursor: opts.cursor ?? "",
    limit: opts.limit ?? "5",
  };
}

function buildUrlAndHeaders(cfg: ReturnType<typeof parseArgs>): { url: string; headers: Record<string, string> } {
  const headers: Record<string, string> = {
    Accept: "application/json",
    "User-Agent": "51taoli-public-example-ts/2.0",
  };

  if (cfg.endpoint === "exchanges") {
    return { url: `${PAID_BASE_URL}/v2/public/exchanges`, headers };
  }

  if (cfg.mode === "free") {
    const params = new URLSearchParams({ limit: cfg.limit });
    if (cfg.asset) params.set("symbol", cfg.asset);
    if (cfg.venue) params.set("venue", cfg.venue);

    switch (cfg.endpoint) {
      case "opportunities":
        return { url: `${FREE_BASE_URL}/v1/opportunities?${params}`, headers };
      case "funding":
        params.set("view", "pairs");
        return { url: `${FREE_BASE_URL}/v1/funding?${params}`, headers };
      case "signals":
        params.set("category", "all");
        return { url: `${FREE_BASE_URL}/v1/signals?${params}`, headers };
      case "status":
        return { url: `${FREE_BASE_URL}/v1/status`, headers };
      default:
        throw new Error(`Endpoint '${cfg.endpoint}' requires --mode=paid and TAOLI_API_KEY.`);
    }
  }

  if (cfg.endpoint === "signals") {
    throw new Error("Endpoint 'signals' is a Free Edge endpoint; pass --mode=free (no API key required).");
  }

  const apiKey = (process.env.TAOLI_API_KEY ?? "").trim();
  if (!apiKey) {
    throw new Error("TAOLI_API_KEY is not set. Export TAOLI_API_KEY or pass --mode=free.");
  }
  headers.Authorization = `Bearer ${apiKey}`;

  switch (cfg.endpoint) {
    case "routes": {
      const params = new URLSearchParams({ limit: cfg.limit });
      if (cfg.asset) params.set("asset", cfg.asset);
      if (cfg.cursor) params.set("cursor", cfg.cursor);
      return { url: `${PAID_BASE_URL}/developer/v2/routes?${params}`, headers };
    }
    case "opportunities": {
      const params = new URLSearchParams({ scope: cfg.scope, limit: cfg.limit });
      if (cfg.asset) params.set("symbol", cfg.asset);
      if (cfg.venue) params.set("venue", cfg.venue);
      return { url: `${PAID_BASE_URL}/developer/v1/opportunities?${params}`, headers };
    }
    case "funding": {
      const params = new URLSearchParams({ scope: cfg.scope, limit: cfg.limit });
      if (cfg.asset) params.set("symbol", cfg.asset);
      if (cfg.venue) params.set("venue", cfg.venue);
      return { url: `${PAID_BASE_URL}/developer/v1/funding?${params}`, headers };
    }
    case "risk-intel": {
      if (!cfg.asset) throw new Error("--asset=<SYMBOL> is required for risk-intel.");
      const params = new URLSearchParams({ asset: cfg.asset });
      if (cfg.venue) params.set("venue", cfg.venue);
      return { url: `${PAID_BASE_URL}/developer/v1/risk-intel?${params}`, headers };
    }
    case "rankings": {
      const params = new URLSearchParams({ window: cfg.window, limit: cfg.limit });
      return { url: `${PAID_BASE_URL}/developer/v1/rankings?${params}`, headers };
    }
    case "status":
      return { url: `${PAID_BASE_URL}/developer/v1/status`, headers };
    default:
      throw new Error(`Unsupported paid endpoint: ${cfg.endpoint}`);
  }
}

async function main(): Promise<void> {
  const cfg = parseArgs(process.argv.slice(2));
  const { url, headers } = buildUrlAndHeaders(cfg);

  const response = await fetch(url, { method: "GET", headers });
  if (!response.ok) {
    const body = await response.text();
    const retryAfter = response.headers.get("retry-after");
    const guidance: Record<number, string> = {
      401: "Check TAOLI_API_KEY (missing, malformed, expired, or revoked).",
      403: "Check your Starter/Pro subscription tier for this endpoint or scope.",
      409: "Cursor snapshot expired; restart pagination from page 1.",
      429: `Rate or UTC daily limit reached. Retry-After: ${retryAfter ?? "unknown"}s.`,
      503: "Snapshot unavailable or service protection active; retry shortly.",
    };
    console.error(`HTTP ${response.status}: ${guidance[response.status] ?? "Request failed."}`);
    console.error(body);
    process.exit(1);
  }

  const payload = (await response.json()) as {
    items?: Array<{ symbol?: string; asset?: string; links?: RouteLinks }>;
  };
  console.log(JSON.stringify(payload, null, 2));
}

main().catch((err: unknown) => {
  console.error(err instanceof Error ? err.message : String(err));
  process.exit(1);
});
