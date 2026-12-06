"""CC1 passive monitor for the Owner-authorized TEST profile (CDP 127.0.0.1:9333).
Logs only: time, target kind, method, host, path (query/fragment dropped, long tokens masked), resource type, status.
No headers, cookies, bodies or query strings are read or written. Samples CPU time and working set of the TEST
profile's Chromium processes once per second. Stops when <out>/STOP exists.
usage: python -X utf8 -I monitor.py <out_dir>
"""
import json, re, subprocess, sys, time, threading
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
net = (OUT / 'requests.jsonl').open('a', encoding='utf-8'); res = (OUT / 'resources.jsonl').open('a', encoding='utf-8')
T0 = time.time()

def clean(url):
    u = urlsplit(url)
    if u.scheme not in ('http', 'https'): return None
    path = re.sub(r'[A-Za-z0-9_\-]{32,}', '<masked>', u.path)
    return u.hostname, path[:160]

def sampler():
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object { $_.CommandLine -like '*cc1-final\\test-profile*' } | "
          "ForEach-Object { $p = Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue; if ($p) { '{0} {1}' -f $p.TotalProcessorTime.TotalSeconds, $p.WorkingSet64 } }")
    while not (OUT / 'STOP').exists():
        try:
            lines = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True, timeout=20).stdout.split()
            v = [float(x) for x in lines]
            cpu, ws = sum(v[0::2]), sum(v[1::2])
            res.write(json.dumps({'t': round(time.time() - T0, 1), 'procs': len(v) // 2, 'cpu_s': round(cpu, 2), 'ws_mb': round(ws / 2**20, 1)}) + '\n'); res.flush()
        except Exception as e:
            res.write(json.dumps({'t': round(time.time() - T0, 1), 'err': str(e)[:80]}) + '\n')
        time.sleep(1)

threading.Thread(target=sampler, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333')
    ctx = b.contexts[0]
    def kind(req):
        try:
            if req.service_worker: return 'sw'
        except Exception: pass
        try: return 'page:' + (urlsplit(req.frame.page.url).hostname or 'ext')
        except Exception: return '?'
    def rec(ev, req, status=None, err=None):
        c = clean(req.url)
        if not c: return
        net.write(json.dumps({'t': round(time.time() - T0, 3), 'ev': ev, 'by': kind(req), 'm': req.method, 'host': c[0], 'path': c[1],
                              'type': req.resource_type, 'status': status, 'err': err}) + '\n'); net.flush()
    # Keep JS dialogs open for the user/driver: without a listener Playwright auto-dismisses them.
    ctx.on('dialog', lambda d: None)
    for _p in ctx.pages: _p.on('dialog', lambda d: None)
    ctx.on('page', lambda _p: _p.on('dialog', lambda d: None))
    ctx.on('request', lambda r: rec('req', r))
    ctx.on('requestfinished', lambda r: rec('done', r, status=(r.response().status if r.response() else None)))
    ctx.on('requestfailed', lambda r: rec('fail', r, err=(r.failure or '')[:60]))
    net.write(json.dumps({'t': 0, 'ev': 'start', 'pages': len(ctx.pages), 'sws': len(ctx.service_workers)}) + '\n'); net.flush()
    while not (OUT / 'STOP').exists():
        b.contexts[0].pages[0].wait_for_timeout(500) if b.contexts[0].pages else time.sleep(0.5)
