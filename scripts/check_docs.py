#!/usr/bin/env python3
"""Check public contracts, links, datasets, client configs, screenshots and n8n workflows."""
import ast
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

try:
    import tomllib  # Python 3.11+
except ImportError:
    tomllib = None

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted(p for p in ROOT.rglob('*.md') if '.git' not in p.parts)
LINK = re.compile(r'!?\[[^\]\n]*\]\(([^\s)]+)(?:\s+"[^"]*")?\)|(?:src|href)=["\']([^"\']+)["\']')
FENCE = re.compile(r'^```[^\n]*\n.*?^```\s*$', re.M | re.S)


def anchors(path):
    content = FENCE.sub('', path.read_text())
    result = set(re.findall(r'\bid=["\']([^"\']+)["\']', content))
    counts = {}
    for heading in re.findall(r'^#{1,6}\s+(.+?)\s*#*$', content, re.M):
        heading = re.sub(r'<[^>]+>', '', heading).strip().lower()
        slug = re.sub(r'[^\w\-\s]', '', heading).replace(' ', '-')
        number = counts.get(slug, 0)
        counts[slug] = number + 1
        result.add(f'{slug}-{number}' if number else slug)
    return result


# Self-safe character-class patterns so scripts/check_docs.py does not self-match.
# Note: intentionally no \b around reb[a]te so snake_case variants (e.g. *_pct) are caught.
DRIFT = re.compile(
    r'(?<!\d)15[\s*-]*(?:家|所|(?:trader[\w-]*\s+|supported\s+)?(?:venues?|exchanges?)\b)'
    r'|(?<!\d)3[\s-]*(?:个?工具|(?:free\s+)?tools?\b)'
    r'|\u674e\u5c0f\u5e74|xiao[y]i|小[亿]|referr[a]l[_-](?:code|url)|go[_-]redir[e]ct[_-]path|reb[a]te|返[佣](?:邀请)?码',
    re.I,
)
DATASET_FORBIDDEN = re.compile(
    r'\u674e\u5c0f\u5e74|xiao[y]i|小[亿]|referr[a]l[_-]?(?:code|url)?|go[_-]redir[e]ct[_-]?path|reb[a]te|返[佣]',
    re.I,
)
PROMO_URL_PATH = re.compile(
    r'/(?:inv[i]te|j[o]in|r[e]f|reg[i]ster|sh[a]re|r/af|partn[e]r|g[o])(?:/|$)',
    re.I,
)
PROMO_URL_QUERY = re.compile(
    r'(?:https?:)?//[a-z0-9-]+(?:\.[a-z0-9-]+)+[^\s)\'"<>]*[?&](?:r[e]f|referr[a]l|inv[i]te|inv[i]te_code|aff|affil[i]ate|vipC[o]de|channelC[o]de)=',
    re.I,
)
PROMO_EXTERNAL_URL_PATH = re.compile(
    r'(?:https?:)?//(?!(?:github\.com|51taoli\.com|api\.51taoli\.com|mcp\.51taoli\.com|t\.me)\b)'
    r'(?:partn[e]r\.[a-z0-9-]+(?:\.[a-z0-9-]+)+'
    r'|[a-z0-9-]+(?:\.[a-z0-9-]+)+(?::\d+)?(?:/[^\s)\'"<>]*)?/(?:inv[i]te|j[o]in|r[e]f|reg[i]ster|sh[a]re|r/af|partn[e]r|g[o]|b)(?:/|$|\?))',
    re.I,
)
FREE_TOOL_NAMES = (
    'get_data_status',
    'scan_top_opportunities',
    'scan_funding_arbitrage',
    'calculate_funding_payback',
    'list_exchanges',
)
SSOT_NUMBER_DRIFT = re.compile(
    r'(?<!\d)(?:4[689]|5[0-8])\s*(?:家|所|exchanges?\b|venues?\b)'
    r'|(?<!\d)(?:[6789])\s*(?:free\s+tools?\b|个?免费工具)'
    r'|免费\s*[6789]\s*工具'
    r'|no\s+API\s+key,\s*(?:[0-46-9]|\d{2,})\s*tools?\b'
    r'|Free\s+MCP\s+Tools\s*\(\s*(?:[0-46-9]|\d{2,})\s*Tools?'
    r'|Available\s+Free\s+Tools\s*\(\s*(?:[0-46-9]|\d{2,})\s*\)'
    r'|Starter[:：\s]+(?:[0-689]|\d{2,})\s*(?:tools?|工具)'
    r'|Pro[:：\s]+(?:[0-79]|\d{2,})\s*(?:tools?|工具)'
    r'|(?<!\d)[1-9]\s*(?:origin\s+fetch|次回源)',
    re.I,
)
FREE_URL = 'https://mcp.51taoli.com/mcp'
PAID_URL = 'https://api.51taoli.com/developer/mcp'
OBSERVATION_VENUES = {'bydfi', 'gmtrade', 'bybitfi', 'gatefi', 'binance_alpha'}
UNPOPULATED_PERP_TAKER_VENUES = {'variational', 'gmtrade', 'bybitfi', 'gatefi', 'binance_alpha', 'okx_dex'}
DATASET_FIELDS = [
    'exchange_id',
    'display_name',
    'tier',
    'venue_category',
    'venue_family_id',
    'perp_supported',
    'spot_supported',
    'orderbook_tier',
    'trader_route_import_supported',
    'observation_only',
    'operational_status',
    'vip0_perp_maker_fee_pct',
    'vip0_perp_taker_fee_pct',
    'vip0_spot_maker_fee_pct',
    'vip0_spot_taker_fee_pct',
    'vip0_tradfi_spot_taker_fee_pct',
    'vip0_cfd_taker_fee_pct',
    'fee_basis',
    'fee_verified_at',
    'official_url',
]


def parse_toml_strict(text, label):
    """Parse TOML using stdlib tomllib (3.11+) or a strict fallback validator (3.9-3.10)."""
    if tomllib is not None:
        return tomllib.loads(text)
    data = {}
    current = data
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('[') and line.endswith(']'):
            section_path = line[1:-1].strip()
            if not section_path or any(not re.match(r'^[A-Za-z0-9_-]+$', p.strip()) for p in section_path.split('.')):
                raise ValueError(f'{label}:{lineno}: invalid TOML table header: {raw}')
            current = data
            for part in section_path.split('.'):
                current = current.setdefault(part.strip(), {})
            continue
        if '=' not in line:
            raise ValueError(f'{label}:{lineno}: invalid TOML assignment: {raw}')
        key, val = line.split('=', 1)
        key = key.strip()
        val = val.strip()
        if not re.match(r'^[A-Za-z0-9_-]+$', key):
            raise ValueError(f'{label}:{lineno}: invalid TOML key: {key}')
        if not (len(val) >= 2 and val[0] == '"' and val[-1] == '"'):
            raise ValueError(f'{label}:{lineno}: expected quoted string value in TOML: {raw}')
        current[key] = json.loads(val)
    return data


def check_server(server):
    if not server.get('name') or not server.get('version'):
        errors.append('server.json: name and version are required')
    if server.get('$schema') != 'https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json':
        errors.append('server.json: wrong Registry schema')
    if set(server) - {'$schema', 'name', 'title', 'description', 'repository', 'version', 'websiteUrl', 'remotes'}:
        errors.append('server.json: unexpected top-level field')
    description = server.get('description')
    if not isinstance(description, str) or not description.strip() or len(description) > 100:
        errors.append('server.json: description must contain 1–100 characters')
    if '"authentication":' in json.dumps(server):
        errors.append('server.json: use remotes[].headers, not authentication')
    free, paid = server['remotes']
    if free != {'type': 'streamable-http', 'url': FREE_URL}:
        errors.append('server.json: expected the unauthenticated free remote')
    if paid['type'] != 'streamable-http' or paid['url'] != PAID_URL:
        errors.append('server.json: wrong developer remote')
    header, = paid['headers']
    if (header['name'] != 'Authorization' or header.get('value') != 'Bearer {TAOLI_API_KEY}'
            or not header['isRequired'] or not header['isSecret']):
        errors.append('server.json: require a secret Authorization header')


def check_card(card):
    free, paid = card['remotes']
    if (free['url'], paid['url']) != (FREE_URL, PAID_URL):
        errors.append('server-card.json: unexpected remote URLs')
    tools = {t['name']: t for t in free['tools']}
    if set(tools) != {'get_data_status', 'scan_top_opportunities', 'scan_funding_arbitrage',
                      'calculate_funding_payback', 'list_exchanges'} or len(free['tools']) != 5:
        errors.append('server-card.json: expected five distinct free tools')
    for name in ('scan_top_opportunities', 'scan_funding_arbitrage'):
        props = tools[name]['inputSchema']['properties']
        if 'scope' in props or props['limit']['maximum'] != 50:
            errors.append(f'server-card.json: wrong free scan parameters for {name}')
    if tools['scan_funding_arbitrage']['inputSchema']['properties'].get('sort_mode', {}).get('enum') != ['signed_desc', 'abs_desc']:
        errors.append('server-card.json: free scan_funding_arbitrage must declare sort_mode (signed_desc/abs_desc)')
    for name, tool in tools.items():
        if not isinstance(tool.get('inputSchema'), dict):
            errors.append(f'server-card.json: free tool {name} must include inputSchema')
    for tier, count in [('starter', 7), ('pro', 8)]:
        if len({t['name'] for t in paid['tools'] if tier in t['tiers']}) != count:
            errors.append(f'server-card.json: expected {count} {tier} tools')


def check_n8n_topology(label, workflow, prep_id, deliver_id, ack_id):
    nodes = workflow.get('nodes', [])
    by_id = {n['id']: n for n in nodes}
    by_name = {n['name']: n for n in nodes}
    connections = workflow.get('connections', {})

    for src_name, targets in connections.items():
        if src_name not in by_name:
            errors.append(f'{label}: connection source missing node {src_name!r}')
            continue
        for branch in targets.get('main', []):
            for edge in branch:
                if edge.get('node') not in by_name:
                    errors.append(f'{label}: connection target missing node {edge.get("node")!r}')

    prep = by_id[prep_id]
    deliver = by_id[deliver_id]
    ack = by_id[ack_id]

    if deliver.get('disabled') is True:
        errors.append(f'{label}: default delivery node {deliver_id!r} must not be disabled')
    full_resp = (
        deliver.get('parameters', {})
        .get('options', {})
        .get('response', {})
        .get('response', {})
        .get('fullResponse')
    )
    if full_resp is not True:
        errors.append(f'{label}: default delivery node {deliver_id!r} must enable fullResponse: true')

    prep_targets = [e['node'] for br in connections.get(prep['name'], {}).get('main', []) for e in br]
    deliver_targets = [e['node'] for br in connections.get(deliver['name'], {}).get('main', []) for e in br]
    if deliver['name'] not in prep_targets:
        errors.append(f'{label}: {prep["name"]!r} must connect to {deliver["name"]!r}')
    if ack['name'] in prep_targets:
        errors.append(f'{label}: {prep["name"]!r} must NOT bypass delivery into {ack["name"]!r}')
    if ack['name'] not in deliver_targets:
        errors.append(f'{label}: {deliver["name"]!r} must connect to {ack["name"]!r}')


def check_workflow_broadcast(workflow):
    check_n8n_topology('examples/n8n.json', workflow, 'dedup-format', 'send-telegram', 'confirm-delivered')
    prep, = [n for n in workflow['nodes'] if n['id'] == 'dedup-format']
    ack, = [n for n in workflow['nodes'] if n['id'] == 'confirm-delivered']
    payload = json.dumps({'prep': prep['parameters']['jsCode'], 'ack': ack['parameters']['jsCode']})
    test = r"""
const vm = require('node:vm');
const { prep, ack } = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const fixture = `
  const state = {};
  const $getWorkflowStaticData = () => state;
  let currentInputs = [];
  let lastPrepared = [];
  const $input = { all: () => currentInputs };
  const $ = () => ({ all: () => lastPrepared });
  function runPrep(items) { currentInputs = items; lastPrepared = (function(){ ${prep} })(); return lastPrepared; }
  function runAck(deliveryOutputs) { currentInputs = deliveryOutputs; return (function(){ ${ack} })(); }

  const rawItems = ['a','b','b','c','d','e','f','g'].map(guid => ({json:{guid}}));
  const batch1 = runPrep(rawItems);
  if (batch1.map(x => x.json.guid).join('') !== 'abcde')
    throw Error('Expected first 5 unique items abcde');
  if ((state.confirmedIds || []).length !== 0)
    throw Error('Prepare node must NOT write confirmedIds before delivery');

  // Passthrough of prepared objects without HTTP/API receipt MUST be rejected.
  const passthroughAck = runAck(batch1);
  if (passthroughAck.some(x => x.json.confirmed) || state.confirmedIds.length !== 0)
    throw Error('Passthrough objects without positive delivery receipt must NOT be confirmed');

  // Explicit positive receipts confirm a,b,c,d,e; next batch emits f,g.
  const okReceipts = batch1.map((_, idx) => ({ json: { statusCode: 200, body: { ok: true } }, pairedItem: { item: idx } }));
  const ack1 = runAck(okReceipts);
  if (ack1.some(x => !x.json.confirmed) || state.confirmedIds.join('') !== 'abcde')
    throw Error('Expected abcde confirmed');

  const batch2 = runPrep(rawItems);
  if (batch2.map(x => x.json.guid).join('') !== 'fg')
    throw Error('Expected remaining fg');
  // Partial failure: f fails (Telegram ok:false), g succeeds (Discord HTTP 204).
  runAck([
    { json: { statusCode: 200, body: { ok: false } }, pairedItem: { item: 0 } },
    { json: { statusCode: 204, body: '' }, pairedItem: { item: 1 } }
  ]);
  if (state.confirmedIds.join('') !== 'abcdeg')
    throw Error('Expected only g confirmed on partial failure; got ' + state.confirmedIds.join(''));

  const batch3 = runPrep(rawItems);
  if (batch3.map(x => x.json.guid).join('') !== 'f')
    throw Error('Expected failed item f to retry on next run');
`;
vm.runInNewContext(fixture, {}, {timeout: 1000, contextCodeGeneration: {strings:false, wasm:false}});
"""
    result = subprocess.run(['node', '-e', test], input=payload, text=True, capture_output=True)
    if result.returncode:
        errors.append(f'examples/n8n.json: post-delivery ack regression\n{result.stderr}')


def check_workflow_risk_radar(workflow):
    check_n8n_topology('examples/n8n-risk-radar.json', workflow, 'prepare-risk-alerts', 'deliver-telegram', 'confirm-delivered')
    prep, = [n for n in workflow['nodes'] if n['id'] == 'prepare-risk-alerts']
    ack, = [n for n in workflow['nodes'] if n['id'] == 'confirm-delivered']
    payload = json.dumps({'prep': prep['parameters']['jsCode'], 'ack': ack['parameters']['jsCode']})
    test = r"""
const vm = require('node:vm');
const { prep, ack } = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const fixture = `
  const state = {};
  const $getWorkflowStaticData = () => state;
  let currentInputs = [];
  let lastPrepared = [];
  const $input = { all: () => currentInputs };
  const $ = () => ({ all: () => lastPrepared });
  function runPrep(items) { currentInputs = items; lastPrepared = (function(){ ${prep} })(); return lastPrepared; }
  function runAck(deliveryOutputs) { currentInputs = deliveryOutputs; return (function(){ ${ack} })(); }

  // 1. Unavailable status or HTTP 503 error object emits nothing and never mutates state.
  const blocked = runPrep([
    { json: { overall_status: 'unavailable' } },
    { json: { guid: 'r1', title: 'Binance withdraw suspended' } }
  ]);
  const blockedErr = runPrep([
    { json: { error: { message: 'HTTP 503' } } },
    { json: { guid: 'r1', title: 'Binance withdraw suspended' } }
  ]);
  if (blocked.length !== 0 || blockedErr.length !== 0 || (state.confirmedIds || []).length !== 0)
    throw Error('Unavailable status must block alerts without mutating state');

  // 2. Prepare prioritizes urgent items and NEVER marks confirmed before delivery.
  const batch1 = runPrep([
    { json: { overall_status: 'ok', expires_at_ms: Date.now() + 60000 } },
    { json: { guid: 'r-info', title: 'Routine notice' } },
    { json: { guid: 'r-urg', title: 'OKX deposit suspended for maintenance' } },
    { json: { guid: 'r-urg', title: 'Duplicate item' } }
  ]);
  if (batch1.map(x => x.json.ackId).join(',') !== 'r-urg,r-info')
    throw Error('Expected urgent-first deduped batch, got ' + batch1.map(x => x.json.ackId));
  if ((state.confirmedIds || []).length !== 0)
    throw Error('Prepare node must NOT write confirmedIds before delivery');

  // 3. Passthrough of prepared items or empty objects MUST be rejected (no false confirmation).
  const ptAck = runAck([batch1[0], { json: {} }]);
  if (ptAck.some(x => x.json.confirmed) || state.confirmedIds.length !== 0)
    throw Error('Passthrough / empty objects must NOT confirm delivery');

  // 4. Partial delivery failure: item 0 fails (HTTP 429), item 1 succeeds (HTTP 200 ok:true).
  const ack1 = runAck([
    { json: { statusCode: 429, body: { ok: false, error_code: 429 } }, pairedItem: { item: 0 } },
    { json: { statusCode: 200, body: { ok: true, result: { message_id: 1 } } }, pairedItem: { item: 1 } }
  ]);
  if (state.confirmedIds.join(',') !== 'r-info' || ack1[0].json.confirmed !== false || ack1[1].json.confirmed !== true)
    throw Error('Only delivered item should be confirmed; got ' + JSON.stringify(state.confirmedIds));

  // 5. Next run retries failed item r-urg and skips already confirmed r-info.
  const batch2 = runPrep([
    { json: { overall_status: 'ok', expires_at_ms: Date.now() + 60000 } },
    { json: { guid: 'r-info', title: 'Routine notice' } },
    { json: { guid: 'r-urg', title: 'OKX deposit suspended for maintenance' } }
  ]);
  if (batch2.map(x => x.json.ackId).join(',') !== 'r-urg')
    throw Error('Expected retry of unconfirmed r-urg, got ' + batch2.map(x => x.json.ackId));

  // 6. Delivery succeeds on retry -> now both confirmed, third run emits nothing.
  runAck([{ json: { statusCode: 200, body: { ok: true } }, pairedItem: { item: 0 } }]);
  const batch3 = runPrep([
    { json: { overall_status: 'ok', expires_at_ms: Date.now() + 60000 } },
    { json: { guid: 'r-info', title: 'Routine notice' } },
    { json: { guid: 'r-urg', title: 'OKX deposit suspended for maintenance' } }
  ]);
  if (batch3.length !== 0 || state.confirmedIds.length !== 2)
    throw Error('Expected 0 items after both confirmed');
`;
vm.runInNewContext(fixture, {}, {timeout: 1000, contextCodeGeneration: {strings:false, wasm:false}});
"""
    result = subprocess.run(['node', '-e', test], input=payload, text=True, capture_output=True)
    if result.returncode:
        errors.append(f'examples/n8n-risk-radar.json: post-delivery ack regression\n{result.stderr}')


def check_workflow_daily_digest(workflow):
    check_n8n_topology('examples/n8n-daily-digest.json', workflow, 'prepare-daily-digest', 'deliver-telegram', 'confirm-digest-delivered')
    if workflow.get('settings', {}).get('timezone') != 'UTC':
        errors.append('examples/n8n-daily-digest.json: settings.timezone must be UTC')
    discord, = [n for n in workflow['nodes'] if n['id'] == 'deliver-discord']
    discord_expr = str(discord.get('parameters', {}).get('jsonBody', ''))
    if '$json.discordText' not in discord_expr:
        errors.append('examples/n8n-daily-digest.json: optional Discord node must send whole-item $json.discordText')
    prep, = [n for n in workflow['nodes'] if n['id'] == 'prepare-daily-digest']
    ack, = [n for n in workflow['nodes'] if n['id'] == 'confirm-digest-delivered']
    payload = json.dumps({'prep': prep['parameters']['jsCode'], 'ack': ack['parameters']['jsCode']})
    test = r"""
const vm = require('node:vm');
const { prep, ack } = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const fixture = `
  const RealDate = Date;
  let mockNowMs = RealDate.parse('2026-12-31T07:00:00.000Z');
  class MockDate extends RealDate {
    constructor(...args) { super(...(args.length ? args : [mockNowMs])); }
    static now() { return mockNowMs; }
  }
  Date = MockDate;

  const state = {};
  const $getWorkflowStaticData = () => state;
  let currentInputs = [];
  let lastPrepared = [];
  const $input = { all: () => currentInputs };
  const $ = () => ({ all: () => lastPrepared });
  function runPrep(items) { currentInputs = items; lastPrepared = (function(){ ${prep} })(); return lastPrepared; }
  function runAck(deliveryOutputs) { currentInputs = deliveryOutputs; return (function(){ ${ack} })(); }

  // Construct 10 long worst-case RSS funding items to verify Telegram <= 3800 and Discord <= 1950 whole-item budgets.
  const longFeed = [
    { json: { overall_status: 'ok', expires_at_ms: mockNowMs + 86400000 } },
    ...Array.from({ length: 10 }, (_, i) => ({
      json: {
        guid: 'long-f-' + i,
        title: 'ASSET' + i + ' Long Binance 8h vs Short Hyperliquid 1h Extreme Funding Spread ' + 'X'.repeat(120),
        contentSnippet: 'Detailed funding breakdown and cross-interval summary text ' + 'Y'.repeat(300),
        link: 'https://51taoli.com/funding/?asset=ASSET' + i + '&long=binance&short=hyperliquid&route=ff-' + 'z'.repeat(180)
      }
    }))
  ];

  // 1. Before 08:00 UTC, do not publish yet.
  if (runPrep(longFeed).length !== 0)
    throw Error('Should wait until 08:00 UTC before building daily digest');

  // 2. At 08:00 UTC, build both primary (<= 3800) and Discord (<= 1950) whole-item digests without confirming.
  mockNowMs = RealDate.parse('2026-12-31T08:00:00.000Z');
  const d1 = runPrep(longFeed);
  if (d1.length !== 1 || d1[0].json.text.length > 3800 || d1[0].json.itemCount < 1)
    throw Error('Digest must be 1 item and <= 3800 chars; got len=' + (d1[0] && d1[0].json.text.length));
  if (d1[0].json.discordText.length > 1950 || d1[0].json.discordAckIds.length < 1 || d1[0].json.discordAckIds.length >= d1[0].json.ackIds.length)
    throw Error('Discord digest must be <= 1950 chars with a strict whole-item subset of ackIds');
  if ((state.confirmedDigests || []).length !== 0 || (state.confirmedItemIds || []).length !== 0)
    throw Error('Prepare node must NOT write confirmed state before delivery');
  if (!state.pendingDigest || state.pendingDigest.digestKey !== 'funding-digest:2026-12-31')
    throw Error('Expected pendingDigest buffered for retry safety');

  // 3. Passthrough object MUST be rejected (no false confirmation).
  const ptAck = runAck(d1);
  if (ptAck[0].json.confirmed !== false || state.confirmedDigests.length !== 0)
    throw Error('Passthrough object must NOT confirm digest');

  // 4. Lark/Feishu error code -> failed delivery leaves pendingDigest intact for retry.
  const failAck = runAck([{ json: { statusCode: 200, body: { code: 19021, msg: 'sign error' } }, pairedItem: { item: 0 } }]);
  if (failAck[0].json.confirmed !== false || state.confirmedDigests.length !== 0 || !state.pendingDigest)
    throw Error('Failed delivery must keep pendingDigest and not confirm');

  // 5. Next hourly tick (09:00 UTC) automatically retries pendingDigest even if RSS changed.
  mockNowMs = RealDate.parse('2026-12-31T09:00:00.000Z');
  const d2 = runPrep([]);
  if (d2.length !== 1 || d2[0].json.retryAttempt !== 2 || d2[0].json.digestKey !== 'funding-digest:2026-12-31')
    throw Error('Next hourly tick must automatically retry pendingDigest');

  // 6. Discord HTTP 204 delivery MUST confirm ONLY discordAckIds (never unsent tail items).
  const discordAck = runAck([{ json: { statusCode: 204, body: '' }, pairedItem: { item: 0 } }]);
  if (
    discordAck[0].json.confirmed !== true ||
    discordAck[0].json.channel !== 'discord' ||
    state.confirmedItemIds.length !== d2[0].json.discordAckIds.length ||
    state.confirmedItemIds.join(',') !== d2[0].json.discordAckIds.join(',')
  )
    throw Error('Discord delivery must confirm ONLY discordAckIds, never unsent items');
  if (state.pendingDigest !== null || state.confirmedDigests.length !== 1)
    throw Error('Confirmed delivery must record digestKey and clear pendingDigest');

  // 7. Subsequent same-day tick (10:00 UTC) emits nothing.
  mockNowMs = RealDate.parse('2026-12-31T10:00:00.000Z');
  if (runPrep(longFeed).length !== 0)
    throw Error('Same UTC day after confirmed delivery must emit 0 digests');
`;
vm.runInNewContext(fixture, {}, {timeout: 1000, contextCodeGeneration: {strings:false, wasm:false}});
"""
    result = subprocess.run(['node', '-e', test], input=payload, text=True, capture_output=True)
    if result.returncode:
        errors.append(f'examples/n8n-daily-digest.json: post-delivery ack/length/retry regression\n{result.stderr}')


def check_datasets():
    csv_path = ROOT / 'datasets' / 'exchanges_47_research.csv'
    json_path = ROOT / 'datasets' / 'exchanges_47_research.json'
    nb_path = ROOT / 'datasets' / 'kaggle_verify.ipynb'
    card_path = ROOT / 'datasets' / 'DATASET_CARD.md'
    r3_schema_path = ROOT / 'datasets' / 'research_03_schema.json'
    r3_val_path = ROOT / 'datasets' / 'validate_research_03.py'

    for path in (csv_path, json_path, nb_path, card_path, r3_schema_path, r3_val_path):
        if not path.is_file():
            errors.append(f'datasets: missing required file {path.relative_to(ROOT)}')
            return

    # Dual raw scan on CSV, JSON, notebook, card, and Research #03 schema for zero commercial/referral strings.
    for path in (csv_path, json_path, nb_path, card_path, r3_schema_path):
        raw_text = path.read_text(encoding='utf-8')
        for lineno, line in enumerate(raw_text.splitlines(), 1):
            if DATASET_FORBIDDEN.search(line):
                errors.append(f'{path.relative_to(ROOT)}:{lineno}: prohibited commercial/branding token in dataset artifact')

    # Validate Research #03 JSON Schema & reproducibility validator self-test.
    r3_schema = json.loads(r3_schema_path.read_text(encoding='utf-8'))
    if r3_schema.get('properties', {}).get('window_mode', {}).get('const') != 'full_month':
        errors.append('datasets/research_03_schema.json: window_mode const must be full_month')
    r3_res = subprocess.run([sys.executable, str(r3_val_path), '--self-test'], text=True, capture_output=True)
    if r3_res.returncode:
        errors.append(f'datasets/validate_research_03.py --self-test failed\n{r3_res.stderr}')

    with csv_path.open('r', encoding='utf-8', newline='') as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != DATASET_FIELDS:
            errors.append(f'datasets/exchanges_47_research.csv: unexpected columns {reader.fieldnames}')
            return
        csv_rows = list(reader)

    json_doc = json.loads(json_path.read_text(encoding='utf-8'))
    json_rows = json_doc.get('exchanges', [])

    if len(csv_rows) != 47 or len(json_rows) != 47:
        errors.append(f'datasets: expected 47 venues in CSV ({len(csv_rows)}) and JSON ({len(json_rows)})')
        return

    if json_doc.get('commercial_links_included') is not False:
        errors.append('datasets/exchanges_47_research.json: commercial_links_included must be false')

    # Row-by-row, field-by-field parity between CSV and JSON + fee/URL honesty checks.
    seen_ids = set()
    for idx, (c_row, j_row) in enumerate(zip(csv_rows, json_rows), 1):
        if set(j_row.keys()) != set(DATASET_FIELDS):
            errors.append(f'datasets/exchanges_47_research.json: row {idx} key mismatch')
            continue
        vid = j_row['exchange_id']
        seen_ids.add(vid)
        for field in DATASET_FIELDS:
            jv = j_row[field]
            cv = c_row[field]
            expected_csv = '' if jv is None else ('true' if jv is True else 'false' if jv is False else str(jv))
            if cv != expected_csv:
                errors.append(f'datasets: CSV/JSON mismatch at {vid}.{field}: csv={cv!r} vs json={jv!r}')

        if j_row['trader_route_import_supported'] == j_row['observation_only']:
            errors.append(f'datasets: {vid} trader_route_import_supported must invert observation_only')
        if j_row['vip0_perp_maker_fee_pct'] is not None or j_row['vip0_spot_maker_fee_pct'] is not None:
            errors.append(f'datasets: {vid} must leave missing maker fees null/empty')

        # Known missing perp taker fee venues must remain null (never coerced to 0),
        # and every populated VIP0 taker fee must be strictly positive.
        if vid in UNPOPULATED_PERP_TAKER_VENUES and j_row['vip0_perp_taker_fee_pct'] is not None:
            errors.append(f'datasets: {vid} must keep vip0_perp_taker_fee_pct null (not fabricated)')
        for fee_col in ('vip0_perp_taker_fee_pct', 'vip0_spot_taker_fee_pct', 'vip0_tradfi_spot_taker_fee_pct', 'vip0_cfd_taker_fee_pct'):
            fv = j_row[fee_col]
            if fv is not None and (not isinstance(fv, (int, float)) or isinstance(fv, bool) or fv <= 0):
                errors.append(f'datasets: {vid}.{fee_col} must be null or > 0 (got {fv!r})')

        parts = urlsplit(str(j_row['official_url']))
        decoded_path = unquote(unquote(parts.path))
        if (
            parts.scheme != 'https'
            or not parts.netloc
            or parts.query
            or parts.fragment
            or PROMO_URL_PATH.search(parts.path)
            or PROMO_URL_PATH.search(decoded_path)
        ):
            errors.append(f'datasets: non-clean official_url for {vid}: {j_row["official_url"]}')

    if len(seen_ids) != 47:
        errors.append(f'datasets: expected 47 unique exchange_id values, got {len(seen_ids)}')

    # Verify canonical 47 / 45 / 31 / 42 / 5 counts, non-null taker fee counts across CSV & JSON, and JSON summary block.
    perp_n = sum(1 for r in json_rows if r['perp_supported'] is True)
    spot_n = sum(1 for r in json_rows if r['spot_supported'] is True)
    imp_n = sum(1 for r in json_rows if r['trader_route_import_supported'] is True)
    obs_set = {r['exchange_id'] for r in json_rows if r['observation_only'] is True}
    if (perp_n, spot_n, imp_n) != (45, 31, 42) or obs_set != OBSERVATION_VENUES:
        errors.append(f'datasets: unexpected coverage counts {(perp_n, spot_n, imp_n, sorted(obs_set))}')

    csv_fee_counts = {
        'perp': sum(1 for r in csv_rows if r['vip0_perp_taker_fee_pct'] != ''),
        'spot': sum(1 for r in csv_rows if r['vip0_spot_taker_fee_pct'] != ''),
        'tradfi': sum(1 for r in csv_rows if r['vip0_tradfi_spot_taker_fee_pct'] != ''),
        'cfd': sum(1 for r in csv_rows if r['vip0_cfd_taker_fee_pct'] != ''),
    }
    json_fee_counts = {
        'perp': sum(1 for r in json_rows if r['vip0_perp_taker_fee_pct'] is not None),
        'spot': sum(1 for r in json_rows if r['vip0_spot_taker_fee_pct'] is not None),
        'tradfi': sum(1 for r in json_rows if r['vip0_tradfi_spot_taker_fee_pct'] is not None),
        'cfd': sum(1 for r in json_rows if r['vip0_cfd_taker_fee_pct'] is not None),
    }
    expected_fee_counts = {'perp': 41, 'spot': 31, 'tradfi': 3, 'cfd': 0}
    if csv_fee_counts != expected_fee_counts or json_fee_counts != expected_fee_counts:
        errors.append(f'datasets: unexpected populated taker fee counts csv={csv_fee_counts} json={json_fee_counts}')

    summary = json_doc.get('summary', {})
    expected_summary = {
        'total_exchanges': 47,
        'perp_supported_count': 45,
        'spot_supported_count': 31,
        'trader_route_import_supported_count': 42,
        'observation_only_count': 5,
        'vip0_perp_taker_fee_populated_count': 41,
        'vip0_spot_taker_fee_populated_count': 31,
        'vip0_perp_maker_fee_populated_count': 0,
        'vip0_spot_maker_fee_populated_count': 0,
    }
    for key, val in expected_summary.items():
        if summary.get(key) != val:
            errors.append(f'datasets/exchanges_47_research.json: summary.{key} expected {val}, got {summary.get(key)!r}')

    # Validate notebook JSON structure, AST syntax of every code cell, and core Kaggle assertions.
    nb = json.loads(nb_path.read_text(encoding='utf-8'))
    if nb.get('nbformat') != 4 or not nb.get('cells'):
        errors.append('datasets/kaggle_verify.ipynb: expected nbformat 4 with non-empty cells')
        return
    code_sources = []
    for idx, cell in enumerate(nb['cells']):
        if cell.get('cell_type') == 'code':
            src = ''.join(cell.get('source', []))
            try:
                tree = ast.parse(src)
                compile(tree, f'datasets/kaggle_verify.ipynb#cell-{idx}', 'exec')
            except (SyntaxError, ValueError) as exc:
                errors.append(f'datasets/kaggle_verify.ipynb: code cell {idx} syntax/compile error: {exc}')
            code_sources.append(src)
    joined_code = '\n'.join(code_sources)
    for token in ('/kaggle/input', 'exchanges_47_research.csv', 'vip0_perp_maker_fee_pct', '== 47', '== 45', '== 31', '== 42', '== 5'):
        if token not in joined_code:
            errors.append(f'datasets/kaggle_verify.ipynb: missing expected verification token {token!r}')


def check_client_configs():
    expected = {
        'claude-code.json',
        'claude-desktop.json',
        'cursor.json',
        'codex-cli.toml',
        'chatgpt.json',
        'generic-mcp.json',
        'README.md',
    }
    clients_dir = ROOT / 'examples' / 'clients'
    for filename in sorted(expected):
        path = clients_dir / filename
        if not path.is_file():
            errors.append(f'examples/clients: missing {filename}')
            continue
        text = path.read_text(encoding='utf-8')
        if filename.endswith('.json'):
            json.loads(text)
        elif filename.endswith('.toml'):
            parsed = parse_toml_strict(text, f'examples/clients/{filename}')
            taoli_cfg = parsed.get('mcp_servers', {}).get('taoli', {})
            if taoli_cfg.get('url') != FREE_URL:
                errors.append(f'examples/clients/{filename}: [mcp_servers.taoli].url must equal {FREE_URL}')
        if filename != 'README.md' and FREE_URL not in text:
            errors.append(f'examples/clients/{filename}: expected free MCP URL {FREE_URL}')


def check_agent_manifests():
    llms_txt = ROOT / 'llms.txt'
    llms_api = ROOT / 'llms-api.txt'
    skill_md = ROOT / 'SKILL.md'
    readme_en = ROOT / 'README.md'
    readme_quick = ROOT / 'README.en.md'
    readme_zh = ROOT / 'README.zh-CN.md'

    for path in (llms_txt, llms_api, skill_md, readme_en, readme_quick, readme_zh):
        if not path.is_file():
            errors.append(f'missing required manifest/doc: {path.name}')
            continue
        text = path.read_text(encoding='utf-8')
        if FREE_URL not in text or PAID_URL not in text or '/v1/live.md' not in text:
            errors.append(f'{path.name}: must reference free/paid MCP URLs and /v1/live.md')
        for tool_name in FREE_TOOL_NAMES:
            if tool_name not in text:
                errors.append(f'{path.name}: missing canonical free MCP tool {tool_name!r}')
        for required_token in ('47', '45', '31', '42'):
            if not re.search(rf'(?<!\d){required_token}(?!\d)', text):
                errors.append(f'{path.name}: missing canonical SSOT count {required_token}')
        if not re.search(r'(?:Starter[:：\s]*7|付费\s*7\s*工具)', text, re.I) or not re.search(
            r'(?:Pro[:：\s]*8|付费\s*8\s*工具)', text, re.I
        ):
            errors.append(f'{path.name}: must accurately state Starter 7 / Pro 8 paid MCP tool counts')
        if not re.search(r'(?:0\s+origin\s+fetch|0\s*回源)', text, re.I):
            errors.append(f'{path.name}: must declare zero-origin-fetch guarantee for /v1/live.md')
        if SSOT_NUMBER_DRIFT.search(text):
            errors.append(f'{path.name}: detected drifted exchange/tool/origin-fetch count')

    if llms_txt.is_file():
        t = llms_txt.read_text(encoding='utf-8')
        for token in ('llms-api.txt', 'skill.md', 'sort_mode', '2h'):
            if token not in t:
                errors.append(f'llms.txt: missing required V3 token {token!r}')
    if readme_quick.is_file():
        t = readme_quick.read_text(encoding='utf-8')
        if '9 Free Calculators' in t or '2h' not in t:
            errors.append('README.en.md: must reference 11 local tools (not 9 Free Calculators) and 2h interval')
    if llms_api.is_file():
        t = llms_api.read_text(encoding='utf-8')
        for phrase in ('47 exchanges (45 perpetual, 31 spot)', '42 eligible, 5 observation-only', 'no API key, 5 tools', 'Starter 7 tools / Pro 8 tools', 'strictly 0 origin fetches'):
            if phrase not in t:
                errors.append(f'llms-api.txt: missing canonical SSOT phrase {phrase!r}')
    if skill_md.is_file():
        t = skill_md.read_text(encoding='utf-8')
        if not t.startswith('---\nname: 51taoli-arbitrage-mcp'):
            errors.append('SKILL.md: missing expected YAML frontmatter header')
        for phrase in ('47 exchanges (45 perpetual / 31 spot; 42 self-hosted Trader import eligible, 5 observation-only)', 'Free, 5 tools', 'Available Free Tools (5)', 'Starter 7 / Pro 8 tools', '0 origin fetches'):
            if phrase not in t:
                errors.append(f'SKILL.md: missing canonical SSOT phrase {phrase!r}')


def check_mcp_bridge():
    bridge_dir = ROOT / 'packages' / 'mcp-bridge'
    pkg_path = bridge_dir / 'package.json'
    bin_path = bridge_dir / 'bin' / 'taoli-mcp-bridge.mjs'
    test_path = bridge_dir / 'test' / 'bridge.test.mjs'
    readme_path = bridge_dir / 'README.md'

    for path in (pkg_path, bin_path, test_path, readme_path):
        if not path.is_file():
            errors.append(f'packages/mcp-bridge: missing required file {path.relative_to(ROOT)}')
            return

    pkg = json.loads(pkg_path.read_text(encoding='utf-8'))
    if pkg.get('license') != 'MIT':
        errors.append('packages/mcp-bridge/package.json: license must be MIT')
    if pkg.get('dependencies'):
        errors.append('packages/mcp-bridge/package.json: must have zero external dependencies')
    bin_entry = (pkg.get('bin') or {}).get('taoli-mcp-bridge')
    if not bin_entry or not (bridge_dir / bin_entry).is_file():
        errors.append('packages/mcp-bridge/package.json: bin.taoli-mcp-bridge target missing')

    for doc in ('README.md', 'README.en.md', 'README.zh-CN.md', 'SKILL.md',
                'examples/clients/README.md', 'examples/clients/claude-desktop.json',
                'packages/mcp-bridge/README.md'):
        if pkg['name'] in (ROOT / doc).read_text(encoding='utf-8'):
            errors.append(f'{doc}: use direct HTTP or the local bridge, not the unpublished npm package')

    bin_text = bin_path.read_text(encoding='utf-8')
    if FREE_URL not in bin_text or PAID_URL not in bin_text:
        errors.append('packages/mcp-bridge/bin/taoli-mcp-bridge.mjs: must allowlist official free and paid MCP URLs')

    for script in (bin_path, test_path):
        res = subprocess.run(['node', '--check', str(script)], text=True, capture_output=True)
        if res.returncode:
            errors.append(f'{script.relative_to(ROOT)}: syntax check failed\n{res.stderr}')


errors = []
SCAN_SUFFIXES = {'.md', '.txt', '.json', '.yaml', '.yml', '.cff', '.py', '.ts', '.mjs', '.sh', '.csv', '.ipynb', '.toml'}
for page in ROOT.rglob('*'):
    relative = page.relative_to(ROOT)
    if '.git' in relative.parts or relative.parts[:2] == ('docs', 'history'):
        continue
    if page.suffix not in SCAN_SUFFIXES and page.name != 'LICENSE':
        continue
    for number, line in enumerate(page.read_text(encoding='utf-8').splitlines(), 1):
        if DRIFT.search(line):
            errors.append(f'{relative}:{number}: outdated coverage or prohibited branding')
        if PROMO_URL_QUERY.search(line) or PROMO_EXTERNAL_URL_PATH.search(unquote(unquote(line))):
            errors.append(f'{relative}:{number}: prohibited commercial query or promo path in URL')
        for path in re.findall(r'https://51taoli\.com(/[\w/-]+)', line):
            if not path.endswith('/'):
                errors.append(f'{relative}:{number}: missing trailing slash: {path}')

N8N_CHECKERS = {
    'examples/n8n.json': check_workflow_broadcast,
    'examples/n8n-risk-radar.json': check_workflow_risk_radar,
    'examples/n8n-daily-digest.json': check_workflow_daily_digest,
}
discovered_n8n = {str(p.relative_to(ROOT)) for p in (ROOT / 'examples').glob('n8n*.json')}
for unknown in sorted(discovered_n8n - set(N8N_CHECKERS)):
    errors.append(f'{unknown}: missing n8n workflow verification harness in scripts/check_docs.py')

for name, check in [('server.json', check_server), ('mcp/server-card.json', check_card), *N8N_CHECKERS.items()]:
    try:
        check(json.loads((ROOT / name).read_text(encoding='utf-8')))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        errors.append(f'{name}: {exc}')

try:
    check_datasets()
except (OSError, ValueError, KeyError, TypeError) as exc:
    errors.append(f'datasets: {exc}')

try:
    check_client_configs()
except (OSError, ValueError) as exc:
    errors.append(f'examples/clients: {exc}')

try:
    check_mcp_bridge()
except (OSError, ValueError, KeyError) as exc:
    errors.append(f'packages/mcp-bridge: {exc}')

try:
    check_agent_manifests()
except OSError as exc:
    errors.append(f'agent manifests: {exc}')

links = 0
images = set()
for page in FILES:
    content = FENCE.sub('', page.read_text(encoding='utf-8'))
    for match in LINK.finditer(content):
        url = urlsplit(next(g for g in match.groups() if g is not None))
        if url.scheme or url.netloc:
            continue
        links += 1
        target = (page.parent / unquote(url.path)).resolve() if url.path else page
        label = f'{page.relative_to(ROOT)}: {match.group(0)}'
        if not target.is_relative_to(ROOT) or not target.is_file():
            errors.append(f'Missing or out-of-repository file: {label}')
            continue
        if target.suffix.lower() in {'.png', '.jpg', '.jpeg', '.svg', '.webp'}:
            images.add(target)
        if url.fragment and target.suffix == '.md' and unquote(url.fragment) not in anchors(target):
            errors.append(f'Missing anchor: {label}')

for image in (ROOT / 'assets' / 'screenshots').glob('*'):
    if image not in images:
        errors.append(f'Unreferenced screenshot: {image.relative_to(ROOT)}')

if errors:
    print('\n'.join(errors), file=sys.stderr)
    sys.exit(1)
print(
    f'OK: {len(FILES)} Markdown files, {links} local references, {len(images)} referenced images; '
    f'MCP, mcp-bridge, datasets (47 venues CSV+JSON parity), 6 client configs (incl. TOML), and {len(N8N_CHECKERS)} n8n post-delivery ack workflows passed'
)
