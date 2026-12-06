"""ADAPTED live check of the patched tendoo-ai-agent.js collapse() on the real Tendoo demo UI, in NEW tabs of the TEST profile.
The exact function text (visible, ticketId, collapse) is extracted from the patched file and evaluated in the page;
chrome.* is not needed by it. Only the native sidebar toggle is clicked (UI-only), and the original sidebar state is
restored at the end. usage: sidebar_collapse_test.py <tendoo-ai-agent.js> <ticket-id>"""
import json, re, sys
from playwright.sync_api import sync_playwright
src = open(sys.argv[1], encoding='utf-8').read(); TICKET = sys.argv[2]
vis = re.search(r'^const visible=.*$', src, re.M).group(0)
body = re.search(r'^const ticketId=.*?^};\n', src, re.M | re.S).group(0)
body = re.sub(r'^const createButtonText=.*?\n(?=const ticketId)', '', body, flags=re.M | re.S)
HARNESS = "async()=>{let lastCollapseAttempt=0,listCollapseDone=false;" + vis + "\n" + body + """
 const w=()=>Math.round(document.querySelector('aside.ant-layout-sider')?.getBoundingClientRect().width??-1);
 const before=w(); collapse(); await new Promise(r=>setTimeout(r,900)); const after=w();
 const doneAfter1=listCollapseDone; collapse(); await new Promise(r=>setTimeout(r,500));
 return {before,after,clicked:before>125&&after<before,doneAfter1,secondCallNoop:w()===after,
  siderCls:document.querySelector('aside.ant-layout-sider')?.className.match(/ant-layout-sider-collapsed/)?.[0]||''};}"""
RESTORE = """async()=>{const s=()=>document.querySelector('aside.ant-layout-sider')?.getBoundingClientRect().width??-1;
 if(s()<=125){document.querySelector('button.sidebar-toggle-btn-floating')?.click();await new Promise(r=>setTimeout(r,900))}return Math.round(s())}"""
out = {}
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    pg = ctx.new_page(); pg.on('dialog', lambda d: None)
    for label, path in (('ticket', f'/ai-import-stock/ticket/{TICKET}'), ('list', '/ai-import-stock'), ('import_book', '/goods/inventory/import-book')):
        pg.goto('https://seller-v3.tendoo.vn' + path); pg.wait_for_timeout(5000)
        out[label] = pg.evaluate(HARNESS)
        out[label]['restored_width'] = pg.evaluate(RESTORE)
    pg.close()
print(json.dumps(out, ensure_ascii=False, indent=1))
ok = out['ticket']['clicked'] and out['ticket']['secondCallNoop'] and out['list']['clicked'] and not out['import_book']['clicked'] \
     and out['import_book']['after'] == out['import_book']['before'] and all(v['restored_width'] > 125 for v in out.values())
print('RESULT', 'PASS' if ok else 'FAIL', '(ADAPTED: patched function text on real Tendoo DOM)')
