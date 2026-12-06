"""Read-only probe of the Tendoo demo store in a NEW tab of the TEST profile (no clicks that write, no storage/cookies/tokens).
1) import-book rows for given NH codes -> private json; prints status/total/supplier-present only.
2) layout sidebar candidates (collapse/expand toggle) on import-book and a ticket page.
usage: tendoo_r3_probe.py <private-out.json> <ticket-id> NH26 NH27 ..."""
import json, re, sys
from playwright.sync_api import sync_playwright
OUT, TICKET, CODES = sys.argv[1], sys.argv[2], sys.argv[3:]
SIDEBAR_JS = r"""()=>{
 const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0};
 const d=e=>{const r=e.getBoundingClientRect();return {tag:e.tagName,cls:String(e.className&&e.className.baseVal!==undefined?e.className.baseVal:e.className).slice(0,160),id:e.id,aria:e.getAttribute('aria-label')||e.getAttribute('title')||'',
  text:(e.innerText||'').trim().slice(0,30),x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height)}};
 const sel='[class*="sider" i],[class*="sidebar" i],[class*="collapse" i],[class*="trigger" i],[class*="fold" i],[class*="toggle" i],[class*="menu-btn" i],[class*="hamburger" i],[aria-label*="menu" i],[aria-label*="collapse" i]';
 const c=[...document.querySelectorAll(sel)].filter(vis).slice(0,60).map(d);
 const nav=[...document.querySelectorAll('aside,nav,[class*="sider" i],[class*="sidebar" i]')].filter(vis).slice(0,10).map(d);
 return {w:innerWidth,h:innerHeight,candidates:c,nav};
}"""
res = {}
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    pg = ctx.new_page(); pg.on('dialog', lambda d: None)
    pg.goto('https://seller-v3.tendoo.vn/goods/inventory/import-book'); pg.wait_for_timeout(6000)
    rows = pg.evaluate("()=>[...document.querySelectorAll('tbody tr, .ant-table-row, [role=row]')].map(r=>r.innerText.replace(/\\s+/g,' ').trim())")
    res['rows'] = {c: [r for r in rows if re.search(r'\b' + c + r'\b', r)] for c in CODES}
    res['sidebar_list'] = pg.evaluate(SIDEBAR_JS)
    pg.goto(f'https://seller-v3.tendoo.vn/ai-import-stock/ticket/{TICKET}'); pg.wait_for_timeout(6000)
    res['sidebar_ticket'] = pg.evaluate(SIDEBAR_JS)
    pg.close()
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for c, rs in res['rows'].items():
    for r in rs:
        st = [w for w in ('Lưu nháp', 'Nháp', 'Đã nhập', 'Hoàn thành', 'Đã hủy', 'Hủy', 'Chờ') if w in r]
        money = re.findall(r'\d{1,3}(?:[.,]\d{3})+', r)
        print(c, 'status', st, 'amounts', money[-3:], 'len', len(r))
for k in ('sidebar_list', 'sidebar_ticket'):
    s = res[k]; print(k, 'viewport', s['w'], s['h'])
    for e in s['nav'] + s['candidates']:
        print(' ', json.dumps(e, ensure_ascii=False))
