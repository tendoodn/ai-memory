"""Read-only: shape of row.tdlap values as the panel received them (digits kept only for date/time; no other fields)."""
import json
from playwright.sync_api import sync_playwright
JS = """()=>{const out=[];const seen=new Set();
 for(const k of Object.keys(window)){try{const v=window[k];if(v&&typeof v==='object'&&Array.isArray(v.invoices))for(const i of v.invoices){const t=i?.row?.tdlap;if(t&&!seen.has(t)){seen.add(t);out.push(t)}}}catch{}}
 return out;}"""
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333')
    pg = [x for x in b.contexts[0].pages if x.url.startswith('chrome-extension://mkiaplokedmdchiblhfgjgopbfnibhij/index.html')][0]
    print(json.dumps(pg.evaluate(JS)))
