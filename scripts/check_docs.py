#!/usr/bin/env python3
"""Check local Markdown links, image references and anchors without dependencies."""
from pathlib import Path
import re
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


errors = []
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
print(f'OK: {len(FILES)} Markdown files, {links} local references, {len(images)} referenced images')
