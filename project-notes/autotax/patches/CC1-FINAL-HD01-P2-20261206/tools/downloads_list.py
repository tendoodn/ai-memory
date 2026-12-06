"""List chrome://downloads entries of the TEST profile (file name, state, path dir, bytes). Read-only."""
import json, sys
from playwright.sync_api import sync_playwright
JS = """()=>{const m=document.querySelector('downloads-manager');const items=m.shadowRoot.querySelectorAll('downloads-item');
return [...items].map(i=>{const d=i.data||{};return {file:d.fileName,state:d.state,path:d.filePath,total:d.total,received:d.receivedBytes,danger:d.dangerType,url:(d.url||'').slice(0,40)}});}"""
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333'); ctx = b.contexts[0]
    pg = ctx.new_page(); pg.goto('chrome://downloads'); pg.wait_for_timeout(1500)
    print(json.dumps(pg.evaluate(JS), ensure_ascii=False, indent=1)); pg.close()
