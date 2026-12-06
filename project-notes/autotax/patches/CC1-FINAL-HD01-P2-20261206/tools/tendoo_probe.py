"""Demo store: optional click on a visible button with exact text inside the Tendoo ticket tab (<frag>), then report
'Tạo phiếu nhập' button state and the product rows' link status text. usage: tendoo_probe.py <frag> [click-text] [nth]"""
import json, sys, time
from playwright.sync_api import sync_playwright
FRAG = sys.argv[1]; CLICK = sys.argv[2] if len(sys.argv) > 2 else None; NTH = int(sys.argv[3]) if len(sys.argv) > 3 else 0
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333')
    pg = [x for x in b.contexts[0].pages if 'tendoo.vn' in x.url and FRAG in x.url][-1]
    if CLICK:
        pg.get_by_role('button', name=CLICK, exact=True).nth(NTH).click(); time.sleep(2.5)
    print(json.dumps(pg.evaluate(r"""()=>{const vis=e=>!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length);
     const btn=[...document.querySelectorAll('button')].filter(vis).filter(b=>/Tạo phiếu nhập$/.test(b.innerText.trim()));
     const rows=[...document.querySelectorAll('tr, [class*=row]')].filter(vis).map(r=>r.innerText.replace(/\s+/g,' ').trim()).filter(t=>/Liên kết|Chưa liên kết|Đã liên kết|Tạo mới/.test(t)).slice(0,6);
     const notices=[...document.querySelectorAll('[class*=autotax],[id*=autotax]')].filter(vis).map(e=>e.innerText.replace(/\s+/g,' ').slice(0,200));
     return {url:location.pathname,create_btn:btn.map(b=>({text:b.innerText.trim(),disabled:b.disabled||b.getAttribute('aria-disabled')==='true',cls:b.className.slice(0,60)})),rows,notices:[...new Set(notices)].slice(0,5)};}"""), ensure_ascii=False, indent=1))
