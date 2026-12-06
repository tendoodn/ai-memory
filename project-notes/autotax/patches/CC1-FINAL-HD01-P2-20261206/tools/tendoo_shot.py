"""Screenshot + visible buttons of the Tendoo tab whose path contains <frag> (demo store). Private output."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT, FRAG, LABEL = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333')
    pg = [x for x in b.contexts[0].pages if 'tendoo.vn' in x.url and FRAG in x.url][-1]
    pg.screenshot(path=str(OUT / f'{LABEL}.private.png'))
    print(json.dumps(pg.evaluate("""()=>{const vis=e=>!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length);
     return [...document.querySelectorAll('button,a.ant-btn,[role=button]')].filter(vis).map(b=>(b.innerText||b.title||b.getAttribute('aria-label')||'').trim().replace(/\s+/g,' ').slice(0,40)).filter(Boolean)}"""), ensure_ascii=False))
