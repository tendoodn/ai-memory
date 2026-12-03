#!/usr/bin/env python3
"""Read-only version-pair check for old/new docs or build roots; no network."""
import argparse, hashlib, json, pathlib, sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

NAMES = ('customer.js', 'combo-portal-v118.js')
PAGE = 'web/account-embedded.html'
ORIGIN = 'https://example.invalid/'

class Tags(HTMLParser):
    def __init__(self):
        super().__init__(); self.base = None; self.scripts = []
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == 'base' and self.base is None and d.get('href'):
            self.base = d['href']
        if tag == 'script' and d.get('src'):
            self.scripts.append(d['src'])

def inspect(root):
    parser = Tags(); parser.feed((root / PAGE).read_text(encoding='utf-8'))
    page = urljoin(ORIGIN, PAGE); base = urljoin(page, parser.base or page)
    rows = {}
    for name in NAMES:
        matches = [(i, urljoin(base, s)) for i, s in enumerate(parser.scripts)
                   if urlsplit(urljoin(base, s)).path.rsplit('/', 1)[-1] == name]
        if len(matches) != 1:
            raise ValueError(f'{root}: expected exactly one {name} script, found {len(matches)}')
        index, url = matches[0]; parts = urlsplit(url)
        if parts.netloc != urlsplit(ORIGIN).netloc or parts.path != '/' + name:
            raise ValueError(f'{root}: unexpected script path for {name}: {url}')
        data = (root / name).read_bytes()
        rows[name] = {'index': index, 'url': url, 'sha256': hashlib.sha256(data).hexdigest()}
    if rows[NAMES[0]]['index'] >= rows[NAMES[1]]['index']:
        raise ValueError(f'{root}: customer script must precede combo decorator')
    return rows

def check(old, new):
    before, after = inspect(old), inspect(new)
    issues = []
    for name in NAMES:
        if before[name]['sha256'] != after[name]['sha256'] and before[name]['url'] == after[name]['url']:
            issues.append(f'{name}: changed bytes, unchanged URL')
    return {'before': before, 'after': after, 'issues': issues,
            'status': 'FAIL' if issues else 'PASS',
            'scope': 'static pair/version gate only; browser caching and rollback NOT_RUN'}

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('old', type=pathlib.Path); p.add_argument('new', type=pathlib.Path)
    a = p.parse_args()
    try:
        result = check(a.old, a.new); print(json.dumps(result, indent=2)); sys.exit(bool(result['issues']))
    except (OSError, ValueError) as e:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(e)})); sys.exit(2)
