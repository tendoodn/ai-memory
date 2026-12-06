"""Passive watcher (demo store): every second, record changes of the panel cards whose text contains any <card> substring
(card text, progress line, status line, visible buttons) and of Tendoo tab paths + visible AutoTax/ant notices.
DOM only; no storage/cookies/tokens. Private output. Stops on <out>/STOP or after <secs>.
usage: tendoo_watch.py <out_dir> <secs> <card> [<card>...]"""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); SECS = float(sys.argv[2]); CARDS = sys.argv[3:]
PANEL = r"""(cards)=>{const vis=e=>!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length);const out={};
 for(const a of document.querySelectorAll('article.tendoo-import-card')){const t=a.innerText.replace(/\s+/g,' ');const k=cards.find(c=>t.includes(c));if(!k)continue;
  out[k]={card:t.slice(0,260),progress:(a.querySelector('.tendoo-direct-progress')||{}).textContent||'',btns:[...a.querySelectorAll('button,a')].filter(vis).map(b=>b.innerText.trim()).filter(Boolean)};}
 out._status=(document.getElementById('tendooImportStatus')||{}).textContent||'';
 out._tabs=[...document.querySelectorAll('[role=tab],.tendoo-import-tab')].map(e=>e.innerText.trim()).filter(Boolean).slice(0,4);
 const pop=document.getElementById('autotaxAiProgressStatus');out._popup=pop&&vis(pop)?pop.textContent:'';return out;}"""
TAB = r"""()=>{const vis=e=>!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length);
 return {path:location.pathname,notes:[...new Set([...document.querySelectorAll('[class*=autotax],[id*=autotax],.ant-message,.ant-notification,.ant-modal')].filter(vis).map(e=>e.innerText.replace(/\s+/g,' ').slice(0,240)).filter(Boolean))].slice(0,4)}}"""
t0 = time.time(); last = {}
with sync_playwright() as p, (OUT / 'watch.private.jsonl').open('a', encoding='utf-8') as f:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    ctx.on('page', lambda pg: pg.on('dialog', lambda d: None))
    for pg in ctx.pages: pg.on('dialog', lambda d: None)
    while time.time() - t0 < SECS and not (OUT / 'STOP').exists():
        snap = {}
        try:
            panel = [x for x in ctx.pages if x.url.startswith('chrome-extension://mkiaplokedmdchiblhfgjgopbfnibhij/index.html')]
            if panel: snap['panel'] = panel[0].evaluate(PANEL, CARDS)
            snap['tendoo'] = [x.evaluate(TAB) for x in ctx.pages if 'tendoo.vn' in x.url and '/todo' not in x.url]
        except Exception as e: snap = {'err': str(e)[:120]}
        key = json.dumps(snap, ensure_ascii=False, sort_keys=True)
        if key != last.get('k'):
            f.write(json.dumps({'t': round(time.time() - t0, 1), **snap}, ensure_ascii=False) + '\n'); f.flush(); last['k'] = key
        time.sleep(1)
