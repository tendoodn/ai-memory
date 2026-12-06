"""Start a purchase scan with 'Nhập hàng Tendoo' ON and no download formats (Owner-confirmed Tendoo demo store),
wait for the in-panel stock list, then print the list's visible text (long digit runs masked) and its controls.
Creates nothing in Tendoo: the list is a review step; imports start only from explicit buttons."""
import json, re, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
SETUP = """()=>{const $=id=>document.getElementById(id);
 for(const i of document.querySelectorAll('input[name=fmt]')){if(i.checked){i.checked=false;i.dispatchEvent(new Event('change',{bubbles:true}));}}
 for(const i of document.querySelectorAll('input[name=kind]')){const w=i.value==='purchase';if(i.checked!==w){i.checked=w;i.dispatchEvent(new Event('change',{bubbles:true}));}}
 const t=$('tendooImportCheck');if(!t.checked){t.checked=true;t.dispatchEvent(new Event('change',{bubbles:true}));}
 $('from').value='2026-12-02';$('from').dispatchEvent(new Event('change',{bubbles:true}));$('to').value='2026-12-04';$('to').dispatchEvent(new Event('change',{bubbles:true}));
 $('fromText').value='02/12/2026';$('toText').value='04/12/2026';
 return {tendoo:t.checked,fmts:[...document.querySelectorAll('input[name=fmt]:checked')].map(i=>i.value),kinds:[...document.querySelectorAll('input[name=kind]:checked')].map(i=>i.value)};}"""
VIEW = """()=>{const v=document.body.classList.contains('autotax-stock-list-view');const vis=e=>!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length);
 const ctr=[...document.querySelectorAll('button,input[type=checkbox],a[role=button]')].filter(vis).map(b=>({id:b.id||'',cls:(b.className||'').toString().slice(0,40),text:(b.innerText||b.value||b.title||'').trim().slice(0,40),disabled:!!b.disabled,checked:b.checked}));
 return {stock:v,busy:document.body.classList.contains('busy'),status:document.getElementById('status').textContent,dialogs:[...document.querySelectorAll('dialog[open],.modal.show,[role=dialog]')].filter(vis).map(d=>d.innerText.slice(0,300)),ctr};}"""
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333')
    pg = [x for x in b.contexts[0].pages if x.url.startswith('chrome-extension://mkiaplokedmdchiblhfgjgopbfnibhij/index.html')][0]
    print('config', pg.evaluate(SETUP)); pg.bring_to_front(); t0 = time.time(); pg.click('#run')
    while time.time() - t0 < 300:
        v = pg.evaluate(VIEW)
        if v['stock'] or v['dialogs'] or (time.time() - t0 > 20 and not v['busy']): break
        time.sleep(1.5)
    v = pg.evaluate(VIEW); v['wall_s'] = round(time.time() - t0, 1)
    v['list_text'] = pg.evaluate("()=>{const l=document.querySelector('.autotax-stock-list-view #tendooImportList, #tendooImportList');return l?l.innerText:''}")
    v['log_tail'] = pg.evaluate("()=>document.getElementById('log').innerText.slice(-1500)")
    pg.screenshot(path=str(OUT / 'tendoo-list.private.png'))
    s = json.dumps(v, ensure_ascii=False, indent=1); (OUT / 'tendoo-list.private.json').write_text(s, encoding='utf-8')
    print(re.sub(r'\d{9,}', '<n>', s)[:6000])
