"""CC1 driver for one AutoTax Add-on download run in the Owner-authorized TEST profile (exact build bb49884d).
Sets only UI controls (date 02/12/2026-04/12/2026, kinds, formats, Tendoo import OFF), clicks Tim kiem as a trusted
input event, and records the panel's progress/status/log text until body.busy clears. Reads no storage/tokens.
The panel log can contain invoice numbers/seller names; the raw panel log is kept private, outside the evidence package.
usage: python -X utf8 -I drive_run.py <out_dir> <label> <fmt,fmt,...> [kinds=purchase,sold]
"""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT, LABEL, FMTS = Path(sys.argv[1]), sys.argv[2], sys.argv[3].split(',')
KINDS = (sys.argv[4].split('=', 1)[1] if len(sys.argv) > 4 else 'purchase,sold').split(',')
OUT.mkdir(parents=True, exist_ok=True)
SETUP = """([fmts,kinds])=>{
 const $=id=>document.getElementById(id);
 for(const i of document.querySelectorAll('input[name=fmt]')){if(i.checked!==fmts.includes(i.value)){i.checked=fmts.includes(i.value);i.dispatchEvent(new Event('change',{bubbles:true}));}}
 for(const i of document.querySelectorAll('input[name=kind]')){if(i.checked!==kinds.includes(i.value)){i.checked=kinds.includes(i.value);i.dispatchEvent(new Event('change',{bubbles:true}));}}
 const t=$('tendooImportCheck');if(t&&t.checked){t.checked=false;t.dispatchEvent(new Event('change',{bubbles:true}));}
 $('from').value='2026-12-02';$('from').dispatchEvent(new Event('change',{bubbles:true}));
 $('to').value='2026-12-04';$('to').dispatchEvent(new Event('change',{bubbles:true}));
 $('fromText').value='02/12/2026';$('toText').value='04/12/2026';
 return {fmts:[...document.querySelectorAll('input[name=fmt]:checked')].map(i=>i.value),kinds:[...document.querySelectorAll('input[name=kind]:checked')].map(i=>i.value),
  from:$('from').value,to:$('to').value,tendoo:$('tendooImportCheck')?.checked,run:!$('run').disabled};
}"""
STATE = """()=>({busy:document.body.classList.contains('busy'),bar:document.getElementById('bar').value,
 status:document.getElementById('status').textContent,log:document.getElementById('log').innerText})"""
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333')
    pg = [x for x in b.contexts[0].pages if x.url.startswith('chrome-extension://mkiaplokedmdchiblhfgjgopbfnibhij/index.html')][0]
    cfg = pg.evaluate(SETUP, [FMTS, KINDS]); print('config', json.dumps(cfg), flush=True)
    assert cfg['from'] == '2026-12-02' and cfg['to'] == '2026-12-04' and sorted(cfg['fmts']) == sorted(FMTS) and not cfg['tendoo'], cfg
    pg.bring_to_front(); t0 = time.time(); pg.click('#run')
    started, last, trace = False, None, []
    while time.time() - t0 < 1800:
        s = pg.evaluate(STATE); el = round(time.time() - t0, 1)
        key = (s['busy'], s['bar'], s['status'][:80])
        if key != last: trace.append({'t': el, 'busy': s['busy'], 'bar': s['bar'], 'status': s['status'][:200]}); print(el, key, flush=True); last = key
        started = started or s['busy']
        if started and not s['busy']: break
        if not started and el > 600: print('never started'); break
        time.sleep(1)
    s = pg.evaluate(STATE)
    res = {'label': LABEL, 'formats': FMTS, 'kinds': KINDS, 'started': started, 'wall_s': round(time.time() - t0, 1), 'trace': trace,
           'final_status': s['status'], 'log': s['log']}
    (OUT / f'{LABEL}.private.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print('DONE', LABEL, 'wall', res['wall_s'], 'status', s['status'][:200], flush=True)
