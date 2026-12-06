"""Read-only diagnosis: open a Tendoo page in a NEW tab, list JS execution contexts via CDP and check whether the
AutoTax content script's isolated world exists (window.__AutoTaxAiAgent) and what it sees for the sidebar.
No clicks; nothing written. usage: agent_world_probe.py <path>"""
import json, sys
from playwright.sync_api import sync_playwright
PATH = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    pg = ctx.new_page(); pg.on('dialog', lambda d: None)
    s = ctx.new_cdp_session(pg); ctxs = []
    s.on('Runtime.executionContextCreated', lambda e: ctxs.append(e['context']))
    s.send('Runtime.enable')
    pg.goto('https://seller-v3.tendoo.vn' + PATH, wait_until='commit'); pg.wait_for_timeout(12000)
    out = []
    for c in ctxs:
        aux = c.get('auxData', {}); row = {'id': c['id'], 'name': c.get('name', '')[:40], 'type': aux.get('type'), 'origin': c.get('origin', '')[:60]}
        if aux.get('type') == 'isolated':
            try:
                r = s.send('Runtime.evaluate', {'contextId': c['id'], 'returnByValue': True, 'expression':
                    "({agent:!!window.__AutoTaxAiAgent,path:location.pathname,sider:Math.round(document.querySelector('aside.ant-layout-sider')?.getBoundingClientRect().width??-1),"
                    "trig:!!document.querySelector('button.sidebar-toggle-btn-floating'),chrome:typeof chrome?.runtime?.id})"})
                row['eval'] = r.get('result', {}).get('value')
            except Exception as e:
                row['eval'] = 'ERR ' + type(e).__name__
        out.append(row)
    pg.close()
print(json.dumps(out, ensure_ascii=False, indent=0))
