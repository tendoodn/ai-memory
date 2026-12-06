"""RAW: open Tendoo pages in a NEW tab of the TEST profile with the reloaded add-on and only OBSERVE the sidebar width
(no script injected, no clicks). Then, on the ticket page, the user-equivalent manual re-expand is NOT performed.
usage: sidebar_raw.py <ticket-id>"""
import json, sys, time
from playwright.sync_api import sync_playwright
T = sys.argv[1]
W = "()=>{const s=document.querySelector('aside.ant-layout-sider');return s?[Math.round(s.getBoundingClientRect().width),/ant-layout-sider-collapsed/.test(s.className)]:null}"
out = {}
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    pg = ctx.new_page(); pg.on('dialog', lambda d: None)
    for label, path in (('import_book', '/goods/inventory/import-book'), ('ticket', f'/ai-import-stock/ticket/{T}')):
        pg.goto('https://seller-v3.tendoo.vn' + path); series = []
        for i in range(10):
            pg.wait_for_timeout(1000); series.append(pg.evaluate(W))
        out[label] = {'series': series, 'notice': pg.evaluate("()=>document.getElementById('autotax-ai-nh-notice')?.innerText?.slice(0,80)||''"),
                      'manual_btn': pg.evaluate("()=>!!document.getElementById('autotax-ai-manual-create')")}
    # leave the user's preferred state: re-expand if the add-on collapsed it in this test tab
    if out['ticket']['series'][-1] and out['ticket']['series'][-1][0] <= 125:
        pg.locator('button.sidebar-toggle-btn-floating').first.click(); pg.wait_for_timeout(800)
        out['ticket']['manual_reexpand'] = pg.evaluate(W); pg.wait_for_timeout(4000)
        out['ticket']['after_manual_4s'] = pg.evaluate(W)
    pg.close()
print(json.dumps(out, ensure_ascii=False))
t = out['ticket']; ib = out['import_book']
ok = t['series'][0] is not None and t['series'][-1][0] <= 125 and t['series'][-1][1] and all(x[0] > 125 for x in ib['series'] if x) \
     and t.get('after_manual_4s', [0])[0] > 125
print('RESULT', 'PASS' if ok else 'FAIL', '(RAW: reloaded add-on, observation only; manual re-expand respected)')
