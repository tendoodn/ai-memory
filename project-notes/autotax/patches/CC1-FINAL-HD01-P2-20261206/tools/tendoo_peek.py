"""Read-only: list TEST-profile tabs (origin + path) and the Tendoo tab's visible store header text (first 300 chars,
digits masked). No storage/cookies/tokens are read."""
import json, re
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    for pg in ctx.pages:
        u = urlsplit(pg.url); print('TAB', u.scheme, u.hostname, u.path[:60])
        if (u.hostname or '').endswith('tendoo.vn'):
            t = pg.evaluate("()=>document.body.innerText.slice(0,600)")
            print(re.sub(r'\d{6,}', '<n>', t).replace('\n', ' | ')[:600])
