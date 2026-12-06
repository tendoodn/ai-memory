"""Read-only: hash the add-on files as served by the loaded extension (chrome-extension:// fetch from its own page)."""
import sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    pg = next(x for x in ctx.pages if x.url.startswith('chrome-extension://') and x.url.endswith('/index.html'))
    print(json.dumps(pg.evaluate("""async(fs)=>{const o={};for(const f of fs){const b=await (await fetch('/'+f,{cache:'no-store'})).arrayBuffer();
      o[f]=[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('').slice(0,16)}
      o.version=chrome.runtime.getManifest().version_name;return o}""", sys.argv[1:])))
