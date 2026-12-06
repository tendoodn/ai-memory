"""CC1 policy guard for the TEST profile (v2, gateway-aware).
AutoTax sends Tax-portal API calls through the Supabase gateway (autotax-demo-gateway, body {op,url,...}) and auto-solves
the Tax CAPTCHA for sco-query (cash-register invoices). CC1 must not automate CAPTCHA, so while <out>/ARMED exists every
gateway call with op=='captcha' or a sco-query URL, and every direct Tax /api/captcha or /api/sco-query/ request, is
aborted before it leaves the browser. Only the op name and the URL path are inspected; the body also carries the Tax
session token, which is never logged or stored. Disarmed (file absent) during the Owner's own manual login.
Stops when <out>/STOP exists.
usage: python -X utf8 -I guard.py <out_dir>
"""
import json, re, sys, time
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
log = (OUT / 'guard-blocked.jsonl').open('a', encoding='utf-8')
DIRECT = re.compile(r'^https://hoadondientu\.gdt\.gov\.vn/api/(captcha|sco-query/)')
GW = re.compile(r'^https://lggtdlxztweyyzdcjkbg\.supabase\.co/functions/v1/autotax-demo-gateway')
T0 = time.time()

def note(**kw):
    log.write(json.dumps({'t': round(time.time() - T0, 2), **kw}) + '\n'); log.flush()

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333')
    ctx = b.contexts[0]
    def direct(route, _req=None):
        if (OUT / 'ARMED').exists():
            note(blocked='direct', path=urlsplit(route.request.url).path); return route.abort('blockedbyclient')
        route.continue_()
    def gateway(route, _req=None):
        op, path = '?', ''
        try:
            body = json.loads(route.request.post_data or '{}'); op = str(body.get('op', '?'))[:20]
            path = urlsplit(str(body.get('url', ''))).path[:80]
        except Exception:
            pass
        if (OUT / 'ARMED').exists() and (op == 'captcha' or '/sco-query/' in path):
            note(blocked='gateway', op=op, path=path); return route.abort('blockedbyclient')
        note(allowed='gateway', op=op, path=re.sub(r'\d{6,}', '<n>', path), armed=(OUT / 'ARMED').exists())
        route.continue_()
    # Keep JS dialogs open for the user/driver: without a listener Playwright auto-dismisses them.
    ctx.on('dialog', lambda d: None)
    for _p in ctx.pages: _p.on('dialog', lambda d: None)
    ctx.on('page', lambda _p: _p.on('dialog', lambda d: None))
    ctx.route(DIRECT, direct); ctx.route(GW, gateway)
    note(guard='active-v2', pages=len(ctx.pages))
    while not (OUT / 'STOP').exists():
        # Pump Playwright's event loop on any live page; a page closing under us (add-on reload, tab close)
        # must not stop the guard.
        try:
            time.sleep(0.5) if not ctx.pages else ctx.pages[-1].wait_for_timeout(500)
        except Exception as e:
            note(guard='page-closed-retry', err=type(e).__name__)
            time.sleep(0.5)
