"""CC1 native Chromium MV3 check: calendar popover must not cover the date inputs (Add-on index.html, real panel.css/datepicker.js).
Loads the unpacked Add-on (exact bytes) in a FRESH TEST profile; every DNS name resolves NOTFOUND (no network, no login,
no Tendoo/Tax/Supabase traffic). Opens the extension's own index.html, opens #dateRangeDialog and each date field.
usage: python -X utf8 -I calendar-native.py <chrome.exe> <out_dir> <label>=<addon_dir> [<label>=<addon_dir> ...]
"""
import json
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

CHROME, OUT = sys.argv[1], Path(sys.argv[2])
VARIANTS = [a.split('=', 1) for a in sys.argv[3:]]
OUT.mkdir(parents=True, exist_ok=True)
SIZES = [(320, 480), (320, 560), (360, 640), (400, 600), (400, 720), (480, 800), (500, 1000), (360, 420)]
MEASURE = """(which)=>{
 const r=e=>{if(!e)return null;const b=e.getBoundingClientRect();return {l:b.left,t:b.top,r:b.right,b:b.bottom,w:b.width,h:b.height}};
 const pop=document.getElementById('at-calendar-'+which);
 const foot=pop&&pop.querySelector('.u431-foot'),sel=pop&&pop.querySelector('.u431-d[aria-selected="true"]'),grid=pop&&pop.querySelector('.u431-g');
 return {open:!!pop&&pop.matches(':popover-open'),vw:innerWidth,vh:innerHeight,pop:r(pop),from:r(document.getElementById('fromText')),to:r(document.getElementById('toText')),
  foot:r(foot),grid:r(grid),sel:r(sel),scrollH:pop&&pop.scrollHeight,clientH:pop&&pop.clientHeight,zoom:pop&&pop.currentCSSZoom,
  apply:r(document.getElementById('dateRangeApply')),dialogOpen:document.getElementById('dateRangeDialog').open};
}"""


def inter(a, b):
    return a and b and a['l'] < b['r'] - 0.5 and b['l'] < a['r'] - 0.5 and a['t'] < b['b'] - 0.5 and b['t'] < a['b'] - 0.5


def inside(a, vw, vh):
    return a and a['l'] >= -0.5 and a['t'] >= -0.5 and a['r'] <= vw + 0.5 and a['b'] <= vh + 0.5


summary = {}
with sync_playwright() as p:
    for label, ext in VARIANTS:
        rows, log = [], (OUT / f'calendar-{label}.log').open('w', encoding='utf-8')
        with tempfile.TemporaryDirectory(prefix='cc1-test-profile-') as prof:
            ctx = p.chromium.launch_persistent_context(prof, executable_path=CHROME, headless=True, viewport={'width': 400, 'height': 720},
                args=[f'--disable-extensions-except={ext}', f'--load-extension={ext}', '--host-resolver-rules=MAP * ~NOTFOUND'])
            sw = ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event('serviceworker', timeout=15000)
            ext_id = sw.url.split('/')[2]
            log.write(f'chromium {ctx.browser.version if ctx.browser else "?"} ext {ext_id} profile=fresh-temp network=NOTFOUND\n')
            page = ctx.new_page()
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)[:200]))
            for w, h in SIZES:
                page.set_viewport_size({'width': w, 'height': h})
                page.goto(f'chrome-extension://{ext_id}/index.html')
                page.wait_for_timeout(700)
                page.evaluate("()=>{const d=document.getElementById('dateRangeDialog');if(!d.open)document.getElementById('openDateRange').click();if(!d.open)d.showModal();}")
                page.wait_for_timeout(300)
                for which in ('from', 'to'):
                    page.click(f'#{which}Text')
                    page.wait_for_timeout(450)
                    m = page.evaluate(MEASURE, which)
                    shot = OUT / f'shot-{label}-{w}x{h}-{which}.png'
                    page.screenshot(path=str(shot))
                    checks = {
                        'open': m['open'],
                        'no_cover_from': not inter(m['pop'], m['from']),
                        'no_cover_to': not inter(m['pop'], m['to']),
                        'pop_in_viewport': inside(m['pop'], m['vw'], m['vh']),
                        'selected_day_visible': bool(m['sel']) and m['sel']['t'] >= m['pop']['t'] - 0.5 and m['sel']['b'] <= m['pop']['b'] + 0.5,
                        'footer_reachable': bool(m['foot']) and (m['foot']['b'] <= m['pop']['b'] + 0.5 or m['scrollH'] > m['clientH']),
                    }
                    ok = all(checks.values())
                    rows.append({'size': f'{w}x{h}', 'which': which, 'ok': ok, 'checks': checks, 'm': m})
                    log.write(f"{'PASS' if ok else 'FAIL'} {label} {w}x{h} {which} {json.dumps(checks)} pop={m['pop']} from={m['from']} to={m['to']} zoom={m['zoom']}\n")
                    page.keyboard.press('Escape')
                    page.wait_for_timeout(150)
            log.write(f'pageerrors={json.dumps(errors[:10], ensure_ascii=False)}\n')
            ctx.close()
        n = sum(r['ok'] for r in rows)
        summary[label] = {'pass': n, 'total': len(rows), 'fail': [f"{r['size']}/{r['which']}:" + ','.join(k for k, v in r['checks'].items() if not v) for r in rows if not r['ok']]}
        log.write(f'TOTAL {label} {n}/{len(rows)}\n'); log.close()
        (OUT / f'calendar-{label}.json').write_text(json.dumps(rows, indent=1), encoding='utf-8')
print(json.dumps(summary, indent=1, ensure_ascii=False))
