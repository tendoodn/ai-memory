"""Owner-confirmed Tendoo demo store. Click one control ('Nhập hàng' or 'Bỏ qua' or other text) on the stock-list
card whose text contains <card>, or (card='-') a panel control by id; then watch for <secs>: card text, whether the
card's 'Bỏ qua' is visible, status line, tab counts, open dialogs, and the Tendoo tab URL + visible AutoTax notices.
Private output (card text has supplier names); never reads storage or tokens.
usage: tendoo_act.py <out_dir> <label> <card|-> <button-text|#id> <secs>"""
import json, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT, LABEL, CARD, BTN, SECS = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5])
FIND = """([card])=>{const nodes=[...document.querySelectorAll('#tendooImportList > *')];return nodes.findIndex(n=>n.innerText.includes(card));}"""
STATE = """([card])=>{const vis=e=>!!(e&&(e.offsetWidth||e.offsetHeight||e.getClientRects().length));
 const n=[...document.querySelectorAll('#tendooImportList > *')].find(x=>x.innerText.includes(card));
 const btns=n?[...n.querySelectorAll('button')].map(b=>({t:b.innerText.trim(),vis:vis(b),dis:b.disabled})):[];
 return {card:n?n.innerText.replace(/\s+/g,' ').slice(0,300):null,btns,status:(document.getElementById('tendooImportStatus')||{}).textContent||'',
  tabs:['tendooTabPending','tendooTabDone','tendooTabCancelled','tendooTabSkipped'].map(i=>(document.getElementById(i)||{}).innerText||'').map(s=>s.replace(/\s+/g,' ')),
  dialogs:[...document.querySelectorAll('dialog[open],[role=dialog],[role=alertdialog]')].filter(vis).map(d=>d.innerText.replace(/\s+/g,' ').slice(0,400))};}"""
TENDOO = """()=>{const vis=e=>!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length);
 const notes=[...document.querySelectorAll('[class*=autotax],[id*=autotax],[class*=ant-message],[class*=ant-notification],[role=alert],.ant-modal')].filter(vis).map(e=>e.innerText.replace(/\s+/g,' ').slice(0,300)).filter(Boolean);
 return {url:location.pathname+location.hash,notes:[...new Set(notes)].slice(0,8),title:(document.querySelector('h1,h2,.page-title')||{}).innerText||''};}"""
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    pg = [x for x in ctx.pages if x.url.startswith('chrome-extension://mkiaplokedmdchiblhfgjgopbfnibhij/index.html')][0]
    trace = []; t0 = time.time()
    pg.on('dialog', lambda d: (print('DIALOG', d.type, re.sub(r'\d{9,}', '<n>', d.message)[:300], flush=True), d.accept()))
    if CARD == '-':
        pg.click(BTN)
    else:
        idx = pg.evaluate(FIND, [CARD]); assert idx >= 0, 'card not found'
        card = pg.locator('#tendooImportList > *').nth(idx)
        card.get_by_role('button', name=BTN, exact=True).first.click()
    last = None
    while time.time() - t0 < SECS:
        s = pg.evaluate(STATE, [CARD if CARD != '-' else '§']); tds = []
        for x in ctx.pages:
            if 'tendoo.vn' in x.url:
                try: tds.append(x.evaluate(TENDOO))
                except Exception as e: tds.append({'err': str(e)[:60]})
        s['tendoo'] = tds; key = json.dumps(s, ensure_ascii=False)
        if key != last: s['t'] = round(time.time() - t0, 1); trace.append(s); last = key; print(re.sub(r'\d{9,}', '<n>', json.dumps(s, ensure_ascii=False))[:900], flush=True)
        time.sleep(1)
    pg.screenshot(path=str(OUT / f'{LABEL}.private.png'))
    (OUT / f'{LABEL}.private.json').write_text(json.dumps(trace, ensure_ascii=False, indent=1), encoding='utf-8')
