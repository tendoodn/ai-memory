"""Demo store: click <text> (button role, exact) in the Tendoo tab whose URL contains <frag>, then watch every Tendoo tab
(URL path, visible AutoTax notices / ant messages / modals) and the panel card for <card> for <secs>. Private output."""
import json, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT, LABEL, FRAG, TEXT, CARD, SECS = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], float(sys.argv[6])
TD = r"""()=>{const vis=e=>!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length);
 const n=[...document.querySelectorAll('[class*=autotax],[id*=autotax],.ant-message,.ant-notification,[role=alert],.ant-modal-content,.ant-drawer-content')].filter(vis).map(e=>e.innerText.replace(/\s+/g,' ').slice(0,260)).filter(Boolean);
 const f=[...document.querySelectorAll('input')].filter(vis).filter(i=>/supplier|ncc|vendor|partner/i.test(i.id+i.name+i.placeholder)).map(i=>(i.placeholder||i.name||i.id).slice(0,30)+'='+(i.value?'set':'empty'));
 return {url:location.pathname,notes:[...new Set(n)].slice(0,6),supplier_inputs:f};}"""
CARDJS = r"""([c])=>{const vis=e=>!!(e&&(e.offsetWidth||e.offsetHeight||e.getClientRects().length));const n=[...document.querySelectorAll('#tendooImportList > *')].find(x=>x.innerText.includes(c));
 return n?{card:n.innerText.replace(/\s+/g,' ').slice(0,240),skip_visible:[...n.querySelectorAll('button')].some(b=>b.innerText.trim()==='Bỏ qua'&&vis(b)),
 tabs:['tendooTabPending','tendooTabDone','tendooTabCancelled','tendooTabSkipped'].map(i=>(document.getElementById(i)||{}).innerText.replace(/\s+/g,' '))}:{card:null};}"""
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    tg = [x for x in ctx.pages if 'tendoo.vn' in x.url and FRAG in x.url][-1]
    panel = [x for x in ctx.pages if x.url.startswith('chrome-extension://mkiaplokedmdchiblhfgjgopbfnibhij/index.html')][0]
    tg.keyboard.press('Escape'); time.sleep(0.5)
    if TEXT != '-': tg.get_by_role('button', name=TEXT, exact=True).first.click()
    t0 = time.time(); last = None; trace = []
    while time.time() - t0 < SECS:
        s = {'panel': panel.evaluate(CARDJS, [CARD]), 'tendoo': []}
        for x in ctx.pages:
            if 'tendoo.vn' in x.url:
                try: s['tendoo'].append(x.evaluate(TD))
                except Exception as e: s['tendoo'].append({'err': str(e)[:50]})
        k = json.dumps(s, ensure_ascii=False)
        if k != last: s['t'] = round(time.time() - t0, 1); trace.append(s); last = k; print(re.sub(r'\d{9,}', '<n>', k)[:1100], flush=True)
        time.sleep(1)
    for i, x in enumerate([x for x in ctx.pages if 'tendoo.vn' in x.url]): x.screenshot(path=str(OUT / f'{LABEL}-tab{i}.private.png'))
    (OUT / f'{LABEL}.private.json').write_text(json.dumps(trace, ensure_ascii=False, indent=1), encoding='utf-8')
