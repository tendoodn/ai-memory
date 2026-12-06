"""ADAPTED race reproduction for the sidebar collapse: the exact collapse() text from a given tendoo-ai-agent.js is
installed as an init script in a NEW Tendoo tab and driven like the content script (first call at DOMContentLoaded,
i.e. before Tendoo's SPA renders its layout, then MutationObserver + 1.3 s interval, as track() does).
Only the native sidebar toggle is clicked; the sidebar is re-expanded at the end.
usage: sidebar_race_test.py <tendoo-ai-agent.js> <ticket-id>"""
import json, re, sys
from playwright.sync_api import sync_playwright
src = open(sys.argv[1], encoding='utf-8').read(); T = sys.argv[2]
vis = re.search(r'^const visible=.*$', src, re.M).group(0)
tid = re.search(r'^const ticketId=.*$', src, re.M).group(0)
col = re.search(r'^const collapse=\(\)=>\{.*?^\};\n', src, re.M | re.S).group(0)
INIT = "(()=>{if(location.origin!=='https://seller-v3.tendoo.vn')return;let lastCollapseAttempt=0,listCollapseDone=false;" + vis + "\n" + tid + "\n" + col + """
 window.__cc1race={calls:0,doneAtCall:null,firstSider:null};
 const tick=()=>{window.__cc1race.calls++;const was=listCollapseDone;collapse();
   if(!was&&listCollapseDone&&window.__cc1race.doneAtCall===null){window.__cc1race.doneAtCall=window.__cc1race.calls;
     window.__cc1race.siderAtDone=!!document.querySelector('aside.ant-layout-sider')}};
 document.addEventListener('DOMContentLoaded',()=>{tick();new MutationObserver(tick).observe(document.documentElement,{childList:true,subtree:true});setInterval(tick,1300)});
})();"""
W = "()=>{const s=document.querySelector('aside.ant-layout-sider');return s?Math.round(s.getBoundingClientRect().width):-1}"
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    pg = ctx.new_page(); pg.on('dialog', lambda d: None); pg.add_init_script(INIT)
    pg.goto(f'https://seller-v3.tendoo.vn/ai-import-stock/ticket/{T}', wait_until='commit'); pg.wait_for_timeout(10000)
    res = {'width': pg.evaluate(W), 'race': pg.evaluate('window.__cc1race')}
    if res['width'] != -1 and res['width'] <= 125:
        pg.locator('button.sidebar-toggle-btn-floating').first.click(); pg.wait_for_timeout(800)
    res['restored'] = pg.evaluate(W); pg.close()
print(json.dumps(res))
print('RESULT', 'PASS' if 0 < res['width'] <= 125 and res['restored'] > 125 else 'FAIL', '(ADAPTED race: first call before SPA layout)')
