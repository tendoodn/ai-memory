"""Reload the unpacked AutoTax add-on in the TEST profile and report its version and pages (no storage/tokens read)."""
import json, time
from playwright.sync_api import sync_playwright
EXT = 'chrome-extension://mkiaplokedmdchiblhfgjgopbfnibhij/'
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    pages = [x for x in ctx.pages if x.url.startswith(EXT)]
    print('before', [x.url[len(EXT):] for x in pages])
    pg = pages[0] if pages else ctx.new_page()
    if not pages: pg.goto(EXT + 'index.html')
    try: pg.evaluate('chrome.runtime.reload()')
    except Exception as e: print('reload raised', str(e)[:80])
    time.sleep(4)
    np = ctx.new_page(); np.goto(EXT + 'index.html'); time.sleep(2)
    print('manifest', np.evaluate('chrome.runtime.getManifest().version'), np.title()[:40])
    print('after', [x.url[len(EXT):] for x in ctx.pages if x.url.startswith(EXT)])
