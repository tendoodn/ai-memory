"""ADAPTED instrumentation (panel page only, in-memory, removed on panel reload): wrap HDDT.convertTaxHtmlPdf and
HDDT.verifiedTaxPdf to record only the error message (first 100 chars) or result size. No invoice data recorded.
usage: instrument.py install|read"""
import json, sys
from playwright.sync_api import sync_playwright
INSTALL = """()=>{if(window.__cc1)return 'already';window.__cc1=[];const H=window.HDDT;const o1=H.convertTaxHtmlPdf,o2=H.verifiedTaxPdf;
 H.convertTaxHtmlPdf=async(...a)=>{const r=a[1]||{};const id=String(r.khhdon||'')+'-'+String(r.shdon||'');try{const b=await o1(...a);window.__cc1.push({fn:'convert',id,ok:true,bytes:b?b.length:null});return b;}catch(e){window.__cc1.push({fn:'convert',id,ok:false,err:String(e&&e.message||e).slice(0,100)});throw e;}};
 H.verifiedTaxPdf=async(...a)=>{const r=a[1]||{};const id=String(r.khhdon||'')+'-'+String(r.shdon||'');try{const b=await o2(...a);window.__cc1.push({fn:'verifiedTaxPdf',id,bytes:b?b.length:null});return b;}catch(e){window.__cc1.push({fn:'verifiedTaxPdf',id,err:String(e&&e.message||e).slice(0,100)});throw e;}};
 return Object.isFrozen(H)?'frozen':'installed';}"""
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333')
    pg = [x for x in b.contexts[0].pages if x.url.startswith('chrome-extension://mkiaplokedmdchiblhfgjgopbfnibhij/index.html')][0]
    print(json.dumps(pg.evaluate(INSTALL if sys.argv[1] == 'install' else '()=>window.__cc1||null'), ensure_ascii=False, indent=0))
