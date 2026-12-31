#!/usr/bin/env node
/**
 * 51taoli / 51套利研究组 — Zero-dependency read-only stdio-to-Streamable-HTTP MCP bridge.
 *
 * License: MIT (code only; see LICENSE and DATA-NOTICE.md).
 * Requirements: Node.js 20+ (built-in fetch, zero external dependencies).
 *
 * Security invariants:
 * - Strictly allowlists only the two official 51taoli MCP remotes:
 *   1. Free Edge (no key): https://mcp.51taoli.com/mcp
 *   2. Paid Developer (Bearer TAOLI_API_KEY): https://api.51taoli.com/developer/mcp
 * - Never sends TAOLI_API_KEY to the free remote and blocks HTTP redirects (`redirect: "error"`).
 * - End-to-end timeout covers both HTTP connection/headers and full response body reading.
 * - Recursively redacts secrets across all stdout JSON-RPC payloads and stderr diagnostics.
 */

import { realpathSync } from "node:fs";
import { createInterface } from "node:readline";
import { fileURLToPath } from "node:url";

export const VERSION = "1.0.0";
export const FREE_MCP_URL = "https://mcp.51taoli.com/mcp";
export const PAID_MCP_URL = "https://api.51taoli.com/developer/mcp";
export const ALLOWED_REMOTE_URLS = Object.freeze(new Set([FREE_MCP_URL, PAID_MCP_URL]));
export const DEFAULT_TIMEOUT_MS = 15_000;
export const MIN_TIMEOUT_MS = 1_000;
export const MAX_TIMEOUT_MS = 120_000;
export const DEFAULT_PROTOCOL_VERSION = "2025-06-18";

const USAGE = `Usage: taoli-mcp-bridge [options]

Zero-dependency read-only stdio -> Streamable HTTP bridge for 51taoli MCP.

Options:
  --url <url>          Remote MCP URL (default: ${FREE_MCP_URL})
                       Allowed:
                         - ${FREE_MCP_URL} (Free, no key, 5 tools)
                         - ${PAID_MCP_URL} (Paid, requires TAOLI_API_KEY env var)
  --timeout-ms <ms>    Per-request HTTP timeout in ms (default: ${DEFAULT_TIMEOUT_MS}, range ${MIN_TIMEOUT_MS}-${MAX_TIMEOUT_MS})
  -v, --version        Print bridge version
  -h, --help           Show this help message
`;

export function sanitizeSecretText(text, apiKey = null) {
  let clean = String(text ?? "");
  if (apiKey) {
    clean = clean.split(apiKey).join("[REDACTED]");
  }
  clean = clean.replace(/Bearer\s+[A-Za-z0-9._~+/=-]+/gi, "Bearer [REDACTED]");
  clean = clean.replace(/\btd1\.[A-Za-z0-9_-]+\.[A-Za-z0-9._~+/=-]+/g, "td1.[REDACTED]");
  return clean;
}

export function sanitizeDeep(value, apiKey = null) {
  if (typeof value === "string") {
    return sanitizeSecretText(value, apiKey);
  }
  if (Array.isArray(value)) {
    return value.map((item) => sanitizeDeep(item, apiKey));
  }
  if (value && typeof value === "object") {
    const out = {};
    for (const [k, v] of Object.entries(value)) {
      out[sanitizeSecretText(k, apiKey)] = sanitizeDeep(v, apiKey);
    }
    return out;
  }
  return value;
}

function redactUrlForError(rawUrl) {
  try {
    const u = new URL(rawUrl.trim());
    const suffix = u.search || u.hash || u.username || u.password ? " (query/credentials redacted)" : "";
    return `${u.protocol}//${u.host}${u.pathname}${suffix}`;
  } catch {
    return "[invalid-url]";
  }
}

export function validateRemoteUrl(rawUrl, allowedUrls = ALLOWED_REMOTE_URLS) {
  if (typeof rawUrl !== "string" || !rawUrl.trim()) {
    throw new Error("Remote URL must be a non-empty string.");
  }
  const normalized = rawUrl.trim();
  let parsed;
  try {
    parsed = new URL(normalized);
  } catch {
    throw new Error("Invalid remote URL syntax.");
  }
  // Exact canonical match prevents host/path/query smuggling or scheme downgrade.
  if (!allowedUrls.has(parsed.href) || parsed.href !== normalized) {
    throw new Error(
      `Unsupported remote URL: ${redactUrlForError(normalized)}. Allowed remotes: ${Array.from(allowedUrls).join(", ")}`,
    );
  }
  return parsed.href;
}

export function parseCliArgs(argv, env = process.env, allowedUrls = ALLOWED_REMOTE_URLS) {
  let url = FREE_MCP_URL;
  let timeoutMs = DEFAULT_TIMEOUT_MS;
  let showHelp = false;
  let showVersion = false;

  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "-h" || arg === "--help") {
      showHelp = true;
      continue;
    }
    if (arg === "-v" || arg === "--version") {
      showVersion = true;
      continue;
    }
    if (arg === "--url" || arg.startsWith("--url=")) {
      const value = arg.includes("=") ? arg.slice("--url=".length) : argv[++i];
      if (!value) throw new Error("Missing value for --url");
      url = value;
      continue;
    }
    if (arg === "--timeout-ms" || arg.startsWith("--timeout-ms=")) {
      const raw = arg.includes("=") ? arg.slice("--timeout-ms=".length) : argv[++i];
      const parsed = Number(raw);
      if (!Number.isInteger(parsed) || parsed < MIN_TIMEOUT_MS || parsed > MAX_TIMEOUT_MS) {
        throw new Error(`--timeout-ms must be an integer between ${MIN_TIMEOUT_MS} and ${MAX_TIMEOUT_MS}`);
      }
      timeoutMs = parsed;
      continue;
    }
    const flagName = String(arg).split("=", 1)[0];
    throw new Error(`Unknown option: ${flagName}`);
  }

  if (showHelp || showVersion) {
    return { showHelp, showVersion, url, timeoutMs, isPaid: false, apiKey: null };
  }

  const validatedUrl = validateRemoteUrl(url, allowedUrls);
  const isPaid = validatedUrl === PAID_MCP_URL;
  let apiKey = null;
  if (isPaid) {
    const rawKey = typeof env.TAOLI_API_KEY === "string" ? env.TAOLI_API_KEY.trim() : "";
    if (!rawKey) {
      throw new Error(
        "TAOLI_API_KEY environment variable is required when using https://api.51taoli.com/developer/mcp.",
      );
    }
    apiKey = rawKey;
  }

  return { showHelp: false, showVersion: false, url: validatedUrl, timeoutMs, isPaid, apiKey };
}

function hasJsonRpcId(msg) {
  return Boolean(
    msg &&
      typeof msg === "object" &&
      Object.prototype.hasOwnProperty.call(msg, "id") &&
      msg.id !== undefined,
  );
}

function isJsonRpcErrorObject(value) {
  return Boolean(
    value &&
      typeof value === "object" &&
      !Array.isArray(value) &&
      value.jsonrpc === "2.0" &&
      value.error &&
      typeof value.error === "object" &&
      typeof value.error.code === "number" &&
      typeof value.error.message === "string",
  );
}

/**
 * Parse text/event-stream body into JSON payloads from SSE data: frames.
 */
export function parseSseJsonEvents(bodyText) {
  const events = [];
  const blocks = String(bodyText || "").split(/\r?\n\r?\n/);
  for (const block of blocks) {
    const dataLines = [];
    for (const line of block.split(/\r?\n/)) {
      if (line.startsWith("data:")) {
        dataLines.push(line.slice(5).trimStart());
      }
    }
    if (dataLines.length === 0) continue;
    const raw = dataLines.join("\n").trim();
    if (!raw || raw === "[DONE]") continue;
    events.push(JSON.parse(raw));
  }
  return events;
}

export function createBridge(options = {}) {
  const allowedUrls = options.allowedUrls ?? ALLOWED_REMOTE_URLS;
  const url = validateRemoteUrl(options.url ?? FREE_MCP_URL, allowedUrls);
  const timeoutMs = options.timeoutMs ?? DEFAULT_TIMEOUT_MS;
  if (!Number.isInteger(timeoutMs) || timeoutMs < 50 || timeoutMs > MAX_TIMEOUT_MS) {
    throw new Error(`timeoutMs must be an integer between 50 and ${MAX_TIMEOUT_MS}`);
  }
  if (url === FREE_MCP_URL && options.isPaid === true) {
    throw new Error("Refusing to attach Bearer credentials to the free MCP remote.");
  }
  // In default production allowlist mode, paid auth is strictly bound to PAID_MCP_URL.
  const isPaid =
    allowedUrls === ALLOWED_REMOTE_URLS ? url === PAID_MCP_URL : Boolean(options.isPaid ?? url === PAID_MCP_URL);
  const apiKey = isPaid && typeof options.apiKey === "string" ? options.apiKey.trim() : null;
  if (isPaid && !apiKey) {
    throw new Error("Paid remote requires a non-empty apiKey (from TAOLI_API_KEY).");
  }
  const fetchImpl = options.fetchImpl ?? globalThis.fetch;
  if (typeof fetchImpl !== "function") {
    throw new Error("Global fetch is unavailable; Node.js 20+ is required.");
  }

  let protocolVersion = DEFAULT_PROTOCOL_VERSION;
  let sessionId = null;

  function makeRpcError(id, code, message, data) {
    const err = { code, message: sanitizeSecretText(message, apiKey) };
    if (data !== undefined) err.data = sanitizeDeep(data, apiKey);
    return { jsonrpc: "2.0", id, error: err };
  }

  async function forwardMessage(msg) {
    if (!msg || typeof msg !== "object" || Array.isArray(msg)) {
      return [makeRpcError(null, -32600, "Invalid Request: expected a JSON-RPC 2.0 object")];
    }

    const expectResponse = hasJsonRpcId(msg);
    const reqId = expectResponse ? msg.id : null;

    if (
      msg.method === "initialize" &&
      msg.params &&
      typeof msg.params.protocolVersion === "string" &&
      msg.params.protocolVersion.trim()
    ) {
      protocolVersion = msg.params.protocolVersion.trim();
    }

    const headers = {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      "MCP-Protocol-Version": protocolVersion,
      "User-Agent": `51taoli-mcp-bridge/${VERSION}`,
    };
    if (sessionId) {
      headers["Mcp-Session-Id"] = sessionId;
    }
    if (isPaid && apiKey) {
      headers.Authorization = `Bearer ${apiKey}`;
    }

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    let response;
    let rawBody = "";
    try {
      response = await fetchImpl(url, {
        method: "POST",
        headers,
        body: JSON.stringify(msg),
        redirect: "error",
        signal: controller.signal,
      });

      const respProtocol = response.headers?.get?.("mcp-protocol-version");
      if (respProtocol && respProtocol.trim()) {
        protocolVersion = respProtocol.trim();
      }
      const respSession = response.headers?.get?.("mcp-session-id");
      if (respSession && respSession.trim()) {
        sessionId = respSession.trim();
      }

      if (response.status === 202 || response.status === 204) {
        await response.body?.cancel?.().catch(() => {});
        return [];
      }

      // Keep the abort timer active throughout response body reading as well.
      rawBody = await response.text();
    } catch (err) {
      if (!expectResponse) return [];
      const isTimeout = Boolean(
        controller.signal.aborted ||
          (err && (err.name === "AbortError" || err.code === "ABORT_ERR")),
      );
      const message = isTimeout
        ? `Upstream MCP request timed out after ${timeoutMs}ms`
        : `Upstream MCP network error: ${err instanceof Error ? err.message : String(err)}`;
      return [makeRpcError(reqId, -32001, message)];
    } finally {
      clearTimeout(timer);
    }

    const contentType = (response.headers?.get?.("content-type") || "").toLowerCase();

    if (!response.ok) {
      if (!expectResponse) return [];
      if (rawBody.trim()) {
        try {
          const parsedErr = JSON.parse(rawBody);
          if (isJsonRpcErrorObject(parsedErr)) {
            return [
              sanitizeDeep(
                {
                  ...parsedErr,
                  id: parsedErr.id !== undefined && parsedErr.id !== null ? parsedErr.id : reqId,
                },
                apiKey,
              ),
            ];
          }
        } catch {
          // Fall through to synthesized JSON-RPC error.
        }
      }
      const retryAfter = response.headers?.get?.("retry-after") || undefined;
      return [
        makeRpcError(reqId, -32000, `Upstream MCP returned HTTP ${response.status}`, {
          status: response.status,
          ...(retryAfter ? { retryAfter } : {}),
        }),
      ];
    }

    if (!rawBody.trim()) {
      return [];
    }

    let payloads;
    try {
      if (contentType.includes("text/event-stream")) {
        payloads = parseSseJsonEvents(rawBody);
      } else {
        const parsed = JSON.parse(rawBody);
        payloads = Array.isArray(parsed) ? parsed : [parsed];
      }
    } catch {
      if (!expectResponse) return [];
      return [makeRpcError(reqId, -32603, "Upstream MCP returned malformed response payload")];
    }

    const sanitized = payloads.map((payload) => sanitizeDeep(payload, apiKey));
    for (const payload of sanitized) {
      if (
        msg.method === "initialize" &&
        payload &&
        typeof payload === "object" &&
        payload.result &&
        typeof payload.result.protocolVersion === "string"
      ) {
        protocolVersion = payload.result.protocolVersion;
      }
    }
    return sanitized;
  }

  return {
    url,
    timeoutMs,
    isPaid,
    getState: () => ({ protocolVersion, sessionId }),
    forwardMessage,
  };
}

export async function runStdioBridge(options = {}) {
  const input = options.input ?? process.stdin;
  const output = options.output ?? process.stdout;
  const errOut = options.errOut ?? process.stderr;
  const bridge = options.bridge ?? createBridge(options);

  const rl = createInterface({ input, crlfDelay: Infinity });
  let chain = Promise.resolve();

  const processLine = async (line) => {
    const trimmed = line.trim();
    if (!trimmed) return;
    let parsed;
    try {
      parsed = JSON.parse(trimmed);
    } catch {
      output.write(
        `${JSON.stringify({
          jsonrpc: "2.0",
          id: null,
          error: { code: -32700, message: "Parse error: invalid JSON" },
        })}\n`,
      );
      return;
    }

    try {
      const responses = await bridge.forwardMessage(parsed);
      for (const resp of responses) {
        output.write(`${JSON.stringify(resp)}\n`);
      }
    } catch (err) {
      const safeMsg = sanitizeSecretText(err instanceof Error ? err.message : String(err));
      errOut.write(`[51taoli-mcp-bridge] Unexpected error: ${safeMsg}\n`);
      if (hasJsonRpcId(parsed)) {
        output.write(
          `${JSON.stringify({
            jsonrpc: "2.0",
            id: parsed.id,
            error: { code: -32603, message: `Bridge internal error: ${safeMsg}` },
          })}\n`,
        );
      }
    }
  };

  for await (const line of rl) {
    chain = chain.then(() => processLine(line));
  }
  await chain;
}

async function main() {
  let cfg;
  try {
    cfg = parseCliArgs(process.argv.slice(2), process.env);
  } catch (err) {
    process.stderr.write(`${sanitizeSecretText(err instanceof Error ? err.message : String(err))}\n`);
    process.exitCode = 2;
    return;
  }

  if (cfg.showHelp) {
    process.stdout.write(USAGE);
    return;
  }
  if (cfg.showVersion) {
    process.stdout.write(`${VERSION}\n`);
    return;
  }

  const bridge = createBridge({
    url: cfg.url,
    timeoutMs: cfg.timeoutMs,
    isPaid: cfg.isPaid,
    apiKey: cfg.apiKey,
  });
  await runStdioBridge({ bridge });
}

function isDirectEntry() {
  if (!process.argv[1]) return false;
  try {
    return realpathSync(fileURLToPath(import.meta.url)) === realpathSync(process.argv[1]);
  } catch {
    return fileURLToPath(import.meta.url) === process.argv[1];
  }
}

if (isDirectEntry()) {
  main().catch((err) => {
    process.stderr.write(`${sanitizeSecretText(err instanceof Error ? err.message : String(err))}\n`);
    process.exitCode = 1;
  });
}
