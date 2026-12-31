#!/usr/bin/env python3
"""Check public contracts, links, datasets, client configs, screenshots and n8n workflows."""
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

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
DRIFT = re.compile(
    r'(?<!\d)15[\s*-]*(?:家|所|(?:trader[\w-]*\s+|supported\s+)?(?:venues?|exchanges?)\b)'
    r'|(?<!\d)3[\s-]*(?:个?工具|(?:free\s+)?tools?\b)'
    r'|\u674e\u5c0f\u5e74|xiao[y]i|小[亿]|referr[a]l[_-](?:code|url)|go[_-]redir[e]ct[_-]path|\breb[a]te\b|返[佣](?:邀请)?码',
    re.I,
)
DATASET_FORBIDDEN = re.compile(
    r'\u674e\u5c0f\u5e74|xiao[y]i|小[亿]|referr[a]l[_-]?(?:code|url)?|go[_-]redir[e]ct[_-]?path|\breb[a]te\b|返[佣]',
    re.I,
)
FREE_URL = 'https://mcp.51taoli.com/mcp'
PAID_URL = 'https://api.51taoli.com/developer/mcp'
OBSERVATION_VENUES = {'bydfi', 'gmtrade', 'bybitfi', 'gatefi', 'binance_alpha'}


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
    for tier, count in [('starter', 7), ('pro', 8)]:
        if len({t['name'] for t in paid['tools'] if tier in t['tiers']}) != count:
            errors.append(f'server-card.json: expected {count} {tier} tools')


def check_workflow_legacy(workflow):
    node, = [n for n in workflow['nodes'] if n['id'] == 'dedup-format']
    # Run only the Code node, not the schedule, feeds or delivery nodes.
    test = r"""
const vm = require('node:vm');
const code = require('node:fs').readFileSync(0, 'utf8');
const fixture = `
  const state = {};
  const $getWorkflowStaticData = () => state;
  const $input = {all: () => ['a','b','b','c','d','e','f','g'].map(guid => ({json:{guid}}))};
  function run() { ${code} }
  for (const [batch, seen] of [['abcde','abcde'], ['fg','abcdefg'], ['','abcdefg']]) {
    const ids = run().map(item => item.json.guid).join('');
    if (ids !== batch || state.seenIds.join('') !== seen)
      throw Error('Expected emitted IDs ' + batch + ' and saved IDs ' + seen);
  }
`;
vm.runInNewContext(fixture, {}, {timeout: 1000, contextCodeGeneration: {strings:false, wasm:false}});
"""
    result = subprocess.run(['node', '-e', test], input=node['parameters']['jsCode'],
                            text=True, capture_output=True)
    if result.returncode:
        errors.append(f'examples/n8n.json: deduplication regression\n{result.stderr}')


def check_workflow_risk_radar(workflow):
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
  const $ = (name) => ({ all: () => lastPrepared });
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

  // 3. Partial delivery failure: item 0 fails (ok:false), item 1 succeeds (ok:true).
  const ack1 = runAck([
    { json: { ok: false, error_code: 429 }, pairedItem: { item: 0 } },
    { json: { ok: true, result: { message_id: 1 } }, pairedItem: { item: 1 } }
  ]);
  if (state.confirmedIds.join(',') !== 'r-info' || ack1[0].json.confirmed !== false || ack1[1].json.confirmed !== true)
    throw Error('Only delivered item should be confirmed; got ' + JSON.stringify(state.confirmedIds));

  // 4. Next run retries failed item r-urg and skips already confirmed r-info.
  const batch2 = runPrep([
    { json: { overall_status: 'ok', expires_at_ms: Date.now() + 60000 } },
    { json: { guid: 'r-info', title: 'Routine notice' } },
    { json: { guid: 'r-urg', title: 'OKX deposit suspended for maintenance' } }
  ]);
  if (batch2.map(x => x.json.ackId).join(',') !== 'r-urg')
    throw Error('Expected retry of unconfirmed r-urg, got ' + batch2.map(x => x.json.ackId));

  // 5. Delivery succeeds on retry -> now both confirmed, third run emits nothing.
  runAck([{ json: { ok: true }, pairedItem: { item: 0 } }]);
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
    prep, = [n for n in workflow['nodes'] if n['id'] == 'prepare-daily-digest']
    ack, = [n for n in workflow['nodes'] if n['id'] == 'confirm-digest-delivered']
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
  const $ = (name) => ({ all: () => lastPrepared });
  function runPrep(items) { currentInputs = items; lastPrepared = (function(){ ${prep} })(); return lastPrepared; }
  function runAck(deliveryOutputs) { currentInputs = deliveryOutputs; return (function(){ ${ack} })(); }

  const sampleFeed = [
    { json: { overall_status: 'ok', expires_at_ms: Date.now() + 60000 } },
    { json: { guid: 'f1', title: 'BTC 1h vs 8h funding pair', link: 'https://51taoli.com/funding/' } },
    { json: { guid: 'f2', title: 'ETH 4h vs 8h funding pair', link: 'https://51taoli.com/funding/' } }
  ];

  // 1. Build digest without mutating state before delivery.
  const d1 = runPrep(sampleFeed);
  if (d1.length !== 1 || d1[0].json.itemCount !== 2)
    throw Error('Expected 1 digest with 2 items');
  if ((state.confirmedDigests || []).length !== 0 || (state.confirmedItemIds || []).length !== 0)
    throw Error('Prepare node must NOT write confirmed state before delivery');

  // 2. Delivery fails (Lark/Feishu error code or HTTP 502) -> nothing confirmed.
  const failAck = runAck([{ json: { code: 19021, msg: 'sign error' }, pairedItem: { item: 0 } }]);
  if (failAck[0].json.confirmed !== false || state.confirmedDigests.length !== 0 || state.confirmedItemIds.length !== 0)
    throw Error('Failed delivery must not confirm digest');

  // 3. Retry succeeds -> digestKey and ackIds committed; subsequent same-day run emits 0.
  const d2 = runPrep(sampleFeed);
  if (d2.length !== 1) throw Error('Retry after failure must rebuild digest');
  const okAck = runAck([{ json: { ok: true }, pairedItem: { item: 0 } }]);
  if (okAck[0].json.confirmed !== true || state.confirmedDigests.length !== 1 || state.confirmedItemIds.length !== 2)
    throw Error('Successful delivery must confirm digest and item IDs');

  const d3 = runPrep(sampleFeed);
  if (d3.length !== 0) throw Error('Same UTC day after confirmed delivery must emit 0 digests');
`;
vm.runInNewContext(fixture, {}, {timeout: 1000, contextCodeGeneration: {strings:false, wasm:false}});
"""
    result = subprocess.run(['node', '-e', test], input=payload, text=True, capture_output=True)
    if result.returncode:
        errors.append(f'examples/n8n-daily-digest.json: post-delivery ack regression\n{result.stderr}')


def check_datasets():
    csv_path = ROOT / 'datasets' / 'exchanges_47_research.csv'
    json_path = ROOT / 'datasets' / 'exchanges_47_research.json'
    nb_path = ROOT / 'datasets' / 'kaggle_verify.ipynb'
    card_path = ROOT / 'datasets' / 'DATASET_CARD.md'

    for path in (csv_path, json_path, nb_path, card_path):
        if not path.is_file():
            errors.append(f'datasets: missing required file {path.relative_to(ROOT)}')
            return

    # Dual raw scan on CSV, JSON, notebook, and card for zero commercial/referral strings.
    for path in (csv_path, json_path, nb_path, card_path):
        raw_text = path.read_text(encoding='utf-8')
        for lineno, line in enumerate(raw_text.splitlines(), 1):
            if DATASET_FORBIDDEN.search(line):
                errors.append(f'{path.relative_to(ROOT)}:{lineno}: prohibited commercial/branding token in dataset artifact')

    with csv_path.open('r', encoding='utf-8', newline='') as fh:
        csv_rows = list(csv.DictReader(fh))
    json_doc = json.loads(json_path.read_text(encoding='utf-8'))
    json_rows = json_doc.get('exchanges', [])

    if len(csv_rows) != 47 or len(json_rows) != 47:
        errors.append(f'datasets: expected 47 venues in CSV ({len(csv_rows)}) and JSON ({len(json_rows)})')
        return

    csv_ids = [r['exchange_id'] for r in csv_rows]
    json_ids = [r['exchange_id'] for r in json_rows]
    if csv_ids != json_ids or len(set(csv_ids)) != 47:
        errors.append('datasets: CSV and JSON exchange_id lists do not match or contain duplicates')

    if json_doc.get('commercial_links_included') is not False:
        errors.append('datasets/exchanges_47_research.json: commercial_links_included must be false')

    # Verify canonical 47 / 45 / 31 / 42 / 5 counts on BOTH CSV and JSON.
    csv_perp = sum(1 for r in csv_rows if r['perp_supported'] == 'true')
    csv_spot = sum(1 for r in csv_rows if r['spot_supported'] == 'true')
    csv_imp = sum(1 for r in csv_rows if r['trader_route_import_supported'] == 'true')
    csv_obs = {r['exchange_id'] for r in csv_rows if r['observation_only'] == 'true'}

    json_perp = sum(1 for r in json_rows if r['perp_supported'] is True)
    json_spot = sum(1 for r in json_rows if r['spot_supported'] is True)
    json_imp = sum(1 for r in json_rows if r['trader_route_import_supported'] is True)
    json_obs = {r['exchange_id'] for r in json_rows if r['observation_only'] is True}

    if (csv_perp, csv_spot, csv_imp) != (45, 31, 42) or csv_obs != OBSERVATION_VENUES:
        errors.append(f'datasets/exchanges_47_research.csv: unexpected coverage counts {(csv_perp, csv_spot, csv_imp, sorted(csv_obs))}')
    if (json_perp, json_spot, json_imp) != (45, 31, 42) or json_obs != OBSERVATION_VENUES:
        errors.append(f'datasets/exchanges_47_research.json: unexpected coverage counts {(json_perp, json_spot, json_imp, sorted(json_obs))}')

    # Verify unverified maker fees remain strictly empty/null (never fabricated).
    for row in csv_rows:
        if row['vip0_perp_maker_fee_pct'] != '' or row['vip0_spot_maker_fee_pct'] != '':
            errors.append(f"datasets/exchanges_47_research.csv: {row['exchange_id']} must leave missing maker fees empty")
        parts = urlsplit(row['official_url'])
        if parts.scheme != 'https' or parts.query or parts.fragment:
            errors.append(f"datasets/exchanges_47_research.csv: non-clean official_url for {row['exchange_id']}: {row['official_url']}")

    for row in json_rows:
        if row['vip0_perp_maker_fee_pct'] is not None or row['vip0_spot_maker_fee_pct'] is not None:
            errors.append(f"datasets/exchanges_47_research.json: {row['exchange_id']} must leave missing maker fees null")
        parts = urlsplit(str(row['official_url']))
        if parts.scheme != 'https' or parts.query or parts.fragment:
            errors.append(f"datasets/exchanges_47_research.json: non-clean official_url for {row['exchange_id']}: {row['official_url']}")

    # Validate notebook JSON structure.
    nb = json.loads(nb_path.read_text(encoding='utf-8'))
    if nb.get('nbformat') != 4 or not nb.get('cells'):
        errors.append('datasets/kaggle_verify.ipynb: expected nbformat 4 with non-empty cells')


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
        if filename != 'README.md' and FREE_URL not in text:
            errors.append(f'examples/clients/{filename}: expected free MCP URL {FREE_URL}')


errors = []
SCAN_SUFFIXES = {'.md', '.txt', '.json', '.yaml', '.yml', '.cff', '.py', '.ts', '.sh', '.csv', '.ipynb', '.toml'}
for page in ROOT.rglob('*'):
    relative = page.relative_to(ROOT)
    if '.git' in relative.parts or relative.parts[:2] == ('docs', 'history'):
        continue
    if page.suffix not in SCAN_SUFFIXES and page.name != 'LICENSE':
        continue
    for number, line in enumerate(page.read_text(encoding='utf-8').splitlines(), 1):
        if DRIFT.search(line):
            errors.append(f'{relative}:{number}: outdated coverage or prohibited branding')
        for path in re.findall(r'https://51taoli\.com(/[\w/-]+)', line):
            if not path.endswith('/'):
                errors.append(f'{relative}:{number}: missing trailing slash: {path}')

N8N_CHECKERS = {
    'examples/n8n.json': check_workflow_legacy,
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
    f'MCP, datasets (47 venues CSV+JSON), 6 client configs, and {len(N8N_CHECKERS)} n8n workflow checks passed'
)
