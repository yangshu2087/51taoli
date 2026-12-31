#!/usr/bin/env python3
"""Check public contracts, links and screenshots. Node.js runs the offline n8n fixture."""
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


DRIFT = re.compile(
    r'(?<!\d)15[\s*-]*(?:家|所|(?:trader[\w-]*\s+|supported\s+)?(?:venues?|exchanges?)\b)'
    r'|(?<!\d)3[\s-]*(?:个?工具|(?:free\s+)?tools?\b)'
    r'|\u674e\u5c0f\u5e74|xiao[y]i|小[亿]|referral[_-]code|返佣(?:邀请)码', re.I
)
FREE_URL = 'https://mcp.51taoli.com/mcp'
PAID_URL = 'https://api.51taoli.com/developer/mcp'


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


def check_workflow(workflow):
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


errors = []
for page in ROOT.rglob('*'):
    relative = page.relative_to(ROOT)
    if '.git' in relative.parts or relative.parts[:2] == ('docs', 'history'):
        continue
    if page.suffix not in {'.md', '.txt', '.json', '.yaml', '.yml', '.cff', '.py', '.ts', '.sh'} and page.name != 'LICENSE':
        continue
    for number, line in enumerate(page.read_text().splitlines(), 1):
        if DRIFT.search(line):
            errors.append(f'{relative}:{number}: outdated coverage or prohibited branding')
        for path in re.findall(r'https://51taoli\.com(/[\w/-]+)', line):
            if not path.endswith('/'):
                errors.append(f'{relative}:{number}: missing trailing slash: {path}')

for name, check in [('server.json', check_server), ('mcp/server-card.json', check_card),
                    ('examples/n8n.json', check_workflow)]:
    try:
        check(json.loads((ROOT / name).read_text()))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        errors.append(f'{name}: {exc}')

links = 0
images = set()
for page in FILES:
    content = FENCE.sub('', page.read_text())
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
print(f'OK: {len(FILES)} Markdown files, {links} local references, {len(images)} referenced images; MCP and n8n checks passed')
