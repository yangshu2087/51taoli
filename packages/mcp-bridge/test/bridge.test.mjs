/**
 * Unit & local HTTP integration tests for packages/mcp-bridge/bin/taoli-mcp-bridge.mjs
 * Run with: node --test packages/mcp-bridge/test/bridge.test.mjs
 */
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, symlinkSync } from "node:fs";
import http from "node:http";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { PassThrough } from "node:stream";
import test from "node:test";
import { fileURLToPath } from "node:url";

import {
  DEFAULT_TIMEOUT_MS,
  FREE_MCP_URL,
  PAID_MCP_URL,
  createBridge,
  parseCliArgs,
  runStdioBridge,
  validateRemoteUrl,
} from "../bin/taoli-mcp-bridge.mjs";

const __dirname = dirname(fileURLToPath(import.meta.url));
const BIN_PATH = resolve(__dirname, "../bin/taoli-mcp-bridge.mjs");

async function withMockServer(handler, fn) {
  const server = http.createServer(handler);
  await new Promise((res) => server.listen(0, "127.0.0.1", res));
  const { port } = server.address();
  const url = `http://127.0.0.1:${port}/mcp`;
  try {
    await fn(url);
  } finally {
    server.closeAllConnections?.();
    await new Promise((res) => server.close(res));
  }
}

test("CLI URL allowlist strictly permits only official free & paid MCP remotes", () => {
  assert.equal(validateRemoteUrl(FREE_MCP_URL), FREE_MCP_URL);
  assert.equal(validateRemoteUrl(PAID_MCP_URL), PAID_MCP_URL);

  for (const bad of [
    "http://mcp.51taoli.com/mcp",
    "https://evil.example/mcp",
    "https://mcp.51taoli.com/mcp?foo=1",
    "https://api.51taoli.com/developer/mcp/extra",
    "https://mcp.51taoli.com/v1/opportunities",
  ]) {
    assert.throws(() => validateRemoteUrl(bad), /Unsupported remote URL/);
  }

  // Free remote rejects forced isPaid:true so Bearer headers can never be sent to free remote.
  assert.throws(
    () => createBridge({ url: FREE_MCP_URL, isPaid: true, apiKey: "td1.acc.secret" }),
    /Refusing to attach Bearer credentials/,
  );

  // Free remote ignores TAOLI_API_KEY even if present in environment.
  const freeCfg = parseCliArgs([], { TAOLI_API_KEY: "td1.acc.supersecret" });
  assert.equal(freeCfg.url, FREE_MCP_URL);
  assert.equal(freeCfg.timeoutMs, DEFAULT_TIMEOUT_MS);
  assert.equal(freeCfg.isPaid, false);
  assert.equal(freeCfg.apiKey, null);

  // Paid remote requires TAOLI_API_KEY.
  assert.throws(
    () => parseCliArgs(["--url", PAID_MCP_URL], {}),
    /TAOLI_API_KEY environment variable is required/,
  );

  const paidCfg = parseCliArgs(["--url", PAID_MCP_URL, "--timeout-ms", "8000"], {
    TAOLI_API_KEY: "td1.acc.secret123",
  });
  assert.equal(paidCfg.isPaid, true);
  assert.equal(paidCfg.timeoutMs, 8000);
  assert.equal(paidCfg.apiKey, "td1.acc.secret123");
});

test("CLI subprocess rejects bad URLs/flags without echoing secrets and supports npx symlinks", () => {
  const secret = "td1.testacc.never_print_this_secret";

  const badUrl = spawnSync(
    process.execPath,
    [BIN_PATH, "--url", `https://mcp.51taoli.com/mcp?api_key=${secret}`],
    { env: { ...process.env, TAOLI_API_KEY: secret }, encoding: "utf8" },
  );
  assert.equal(badUrl.status, 2);
  assert.match(badUrl.stderr, /Unsupported remote URL/);
  assert.equal(badUrl.stdout.includes(secret), false);
  assert.equal(badUrl.stderr.includes(secret), false);
  assert.equal(badUrl.stderr.includes("api_key="), false);

  const badFlag = spawnSync(process.execPath, [BIN_PATH, `--api-key=${secret}`], {
    env: { ...process.env },
    encoding: "utf8",
  });
  assert.equal(badFlag.status, 2);
  assert.match(badFlag.stderr, /Unknown option: --api-key/);
  assert.equal(badFlag.stderr.includes(secret), false);

  const missingKey = spawnSync(process.execPath, [BIN_PATH, "--url", PAID_MCP_URL], {
    env: { PATH: process.env.PATH },
    encoding: "utf8",
  });
  assert.equal(missingKey.status, 2);
  assert.match(missingKey.stderr, /TAOLI_API_KEY/);

  // Invoking through an npx-style symlink must execute main() properly.
  const tmp = mkdtempSync(join(tmpdir(), "taoli-bridge-symlink-"));
  const linkPath = join(tmp, "taoli-mcp-bridge");
  try {
    symlinkSync(BIN_PATH, linkPath);
    const ver = spawnSync(process.execPath, [linkPath, "--version"], { encoding: "utf8" });
    assert.equal(ver.status, 0);
    assert.equal(ver.stdout.trim(), "1.0.0");
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});

test("stdio bridge forwards JSON-RPC initialize, protocol version, tools/list, SSE, and notifications", async () => {
  const receivedHeaders = [];
  const receivedMethods = [];

  await withMockServer(
    (req, res) => {
      const chunks = [];
      req.on("data", (c) => chunks.push(c));
      req.on("end", () => {
        const body = JSON.parse(Buffer.concat(chunks).toString("utf8"));
        receivedHeaders.push(req.headers);
        receivedMethods.push(body.method);

        if (body.method === "initialize") {
          res.writeHead(200, {
            "Content-Type": "application/json",
            "MCP-Protocol-Version": "2025-03-26",
            "Mcp-Session-Id": "sess-42",
          });
          res.end(
            JSON.stringify({
              jsonrpc: "2.0",
              id: body.id,
              result: {
                protocolVersion: "2025-03-26",
                serverInfo: { name: "51taoli-open-mcp", version: "2.1.0" },
              },
            }),
          );
          return;
        }

        if (body.method === "notifications/initialized") {
          res.writeHead(202);
          res.end();
          return;
        }

        if (body.method === "tools/list") {
          res.writeHead(200, { "Content-Type": "text/event-stream" });
          res.end(
            `event: message\ndata: ${JSON.stringify({
              jsonrpc: "2.0",
              id: body.id,
              result: { tools: [{ name: "get_data_status" }, { name: "list_exchanges" }] },
            })}\n\n`,
          );
          return;
        }

        res.writeHead(400, { "Content-Type": "application/json" });
        res.end(
          JSON.stringify({
            jsonrpc: "2.0",
            id: body.id,
            error: { code: -32601, message: "Method not found" },
          }),
        );
      });
    },
    async (mockUrl) => {
      const bridge = createBridge({
        url: mockUrl,
        allowedUrls: new Set([mockUrl]),
        isPaid: false,
      });

      const input = new PassThrough();
      const output = new PassThrough();
      const errOut = new PassThrough();
      let outText = "";
      output.on("data", (chunk) => {
        outText += chunk.toString("utf8");
      });

      const done = runStdioBridge({ bridge, input, output, errOut });
      input.write(
        `${JSON.stringify({
          jsonrpc: "2.0",
          id: 1,
          method: "initialize",
          params: { protocolVersion: "2025-06-18" },
        })}\n`,
      );
      input.write(`${JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" })}\n`);
      input.write(`${JSON.stringify({ jsonrpc: "2.0", id: 2, method: "tools/list", params: {} })}\n`);
      input.write(`${JSON.stringify({ jsonrpc: "2.0", id: 3, method: "unknown/op" })}\n`);
      input.write("not-valid-json\n");
      input.end();
      await done;

      const lines = outText.trim().split("\n").map((l) => JSON.parse(l));
      assert.equal(lines.length, 4);
      assert.equal(lines[0].id, 1);
      assert.equal(lines[0].result.protocolVersion, "2025-03-26");
      assert.equal(lines[1].id, 2);
      assert.equal(lines[1].result.tools.length, 2);
      assert.equal(lines[2].id, 3);
      assert.equal(lines[2].error.code, -32601);
      assert.equal(lines[3].error.code, -32700);

      assert.deepEqual(receivedMethods, [
        "initialize",
        "notifications/initialized",
        "tools/list",
        "unknown/op",
      ]);
      assert.equal(receivedHeaders[0]["mcp-protocol-version"], "2025-06-18");
      assert.equal(receivedHeaders[2]["mcp-protocol-version"], "2025-03-26");
      assert.equal(receivedHeaders[2]["mcp-session-id"], "sess-42");
      assert.equal(receivedHeaders[2].authorization, undefined);
    },
  );
});

test("paid mode redacts secrets deeply (200 & 401), blocks redirects, and enforces timeout on slow body", async () => {
  const secret = "td1.paidacc.secret_token_value";
  let seenAuth = null;

  await withMockServer(
    (req, res) => {
      seenAuth = req.headers.authorization;
      const chunks = [];
      req.on("data", (c) => chunks.push(c));
      req.on("end", () => {
        const body = JSON.parse(Buffer.concat(chunks).toString("utf8"));
        if (body.method === "slow_headers") {
          setTimeout(() => {
            res.writeHead(200, { "Content-Type": "application/json" });
            res.end(JSON.stringify({ jsonrpc: "2.0", id: body.id, result: {} }));
          }, 400);
          return;
        }
        if (body.method === "slow_body") {
          // Immediately send headers, then stall body forever to verify end-to-end body timeout.
          res.writeHead(200, { "Content-Type": "text/event-stream" });
          res.flushHeaders();
          res.write(": heartbeat\n\n");
          return;
        }
        if (body.method === "rate_limited") {
          res.writeHead(429, { "Content-Type": "text/plain", "Retry-After": "12" });
          res.end(`Too many requests for Bearer ${secret}`);
          return;
        }
        if (body.method === "redirect_attempt") {
          res.writeHead(302, { Location: "https://evil.example/steal" });
          res.end();
          return;
        }
        if (body.method === "http200_rpc_error_echo") {
          res.writeHead(200, { "Content-Type": "application/json" });
          res.end(
            JSON.stringify({
              jsonrpc: "2.0",
              id: body.id,
              error: {
                code: -32002,
                message: `Rejected key ${secret}`,
                data: { echo: `Bearer ${secret}`, [secret]: "invalid", nested: [{ raw: secret }] },
              },
            }),
          );
          return;
        }
        res.writeHead(401, { "Content-Type": "application/json" });
        res.end(
          JSON.stringify({
            jsonrpc: "2.0",
            id: body.id,
            error: {
              code: -32001,
              message: `Invalid token ${secret}`,
              data: { detail: `Auth failed for ${secret}` },
            },
          }),
        );
      });
    },
    async (mockUrl) => {
      const bridge = createBridge({
        url: mockUrl,
        allowedUrls: new Set([mockUrl]),
        isPaid: true,
        apiKey: secret,
        timeoutMs: 120,
      });

      // 1. Timeout before headers returns JSON-RPC -32001.
      const [hdrTimeout] = await bridge.forwardMessage({ jsonrpc: "2.0", id: 10, method: "slow_headers" });
      assert.equal(hdrTimeout.id, 10);
      assert.equal(hdrTimeout.error.code, -32001);
      assert.match(hdrTimeout.error.message, /timed out/i);
      assert.equal(seenAuth, `Bearer ${secret}`);

      // 2. Timeout during stalled response body (SSE hang after 200 headers) MUST also abort & return -32001.
      const [bodyTimeout] = await bridge.forwardMessage({ jsonrpc: "2.0", id: 14, method: "slow_body" });
      assert.equal(bodyTimeout.id, 14);
      assert.equal(bodyTimeout.error.code, -32001);
      assert.match(bodyTimeout.error.message, /timed out/i);

      // 3. Non-JSON HTTP 429 forwards status + Retry-After and never leaks secret.
      const [rlResp] = await bridge.forwardMessage({ jsonrpc: "2.0", id: 11, method: "rate_limited" });
      assert.equal(rlResp.error.code, -32000);
      assert.equal(rlResp.error.data.status, 429);
      assert.equal(rlResp.error.data.retryAfter, "12");
      assert.equal(JSON.stringify(rlResp).includes(secret), false);

      // 4. HTTP 401 JSON-RPC error with secret in message & error.data is deeply redacted.
      const [authErr] = await bridge.forwardMessage({ jsonrpc: "2.0", id: 12, method: "auth_err" });
      assert.equal(authErr.error.code, -32001);
      assert.equal(JSON.stringify(authErr).includes(secret), false);
      assert.match(authErr.error.data.detail, /\[REDACTED\]/);

      // 5. HTTP 200 JSON-RPC error with secret in message & nested error.data is deeply redacted.
      const [rpc200Err] = await bridge.forwardMessage({
        jsonrpc: "2.0",
        id: 15,
        method: "http200_rpc_error_echo",
      });
      assert.equal(rpc200Err.error.code, -32002);
      assert.equal(JSON.stringify(rpc200Err).includes(secret), false);
      assert.equal(rpc200Err.error.data["[REDACTED]"], "invalid");
      assert.match(rpc200Err.error.data.nested[0].raw, /\[REDACTED\]/);

      // 6. HTTP 302 redirects are blocked (redirect: "error").
      const [redirErr] = await bridge.forwardMessage({ jsonrpc: "2.0", id: 13, method: "redirect_attempt" });
      assert.equal(redirErr.error.code, -32001);
      assert.equal(JSON.stringify(redirErr).includes(secret), false);
    },
  );
});
