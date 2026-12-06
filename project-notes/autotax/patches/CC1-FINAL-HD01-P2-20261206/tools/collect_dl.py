"""Copy finished TEST-profile downloads (Playwright artifacts dir) into a private folder as <label>-<n>.<ext>.
Already-collected source paths are recorded in <out>/collected.txt. Read-only towards the browser."""
import json, shutil, sys, hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT, LABEL = Path(sys.argv[1]), sys.argv[2]; OUT.mkdir(parents=True, exist_ok=True)
seen_f = OUT / 'collected.txt'; seen = set(seen_f.read_text().split('\n')) if seen_f.exists() else set()
JS = """()=>[...document.querySelector('downloads-manager').shadowRoot.querySelectorAll('downloads-item')].map(i=>{const d=i.data||{};return {state:d.state,path:d.filePath,total:d.total,mime:d.fileExternallyRemoved}})"""
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); pg = b.contexts[0].new_page(); pg.goto('chrome://downloads'); pg.wait_for_timeout(1500)
    items = pg.evaluate(JS); pg.close()
n = 0
for it in items:
    src = Path(it['path'] or '')
    if it['path'] in seen or not src.exists(): continue
    head = src.read_bytes()[:5]; ext = 'zip' if head[:2] == b'PK' else 'pdf' if head == b'%PDF-' else 'bin'
    dst = OUT / f'{LABEL}-{n}.{ext}'; shutil.copyfile(src, dst); n += 1
    with seen_f.open('a') as f: f.write(it['path'] + '\n')
    print(json.dumps({'dst': dst.name, 'bytes': dst.stat().st_size, 'sha256': hashlib.sha256(dst.read_bytes()).hexdigest(), 'state': it['state']}))
print('collected', n, 'of', len(items))
