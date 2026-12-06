"""ADAPTED in-memory probe (panel page only): when DOMParser parses a CQT print HTML that has #qrcodeContent, record only
the QR value's length and character classes (ascii-printable, non-ascii, control, newline) - never the value itself.
usage: qrprobe.py install|read"""
import json, sys
from playwright.sync_api import sync_playwright
INSTALL = """()=>{if(window.__cc1qr)return 'already';window.__cc1qr=[];const o=DOMParser.prototype.parseFromString;
 DOMParser.prototype.parseFromString=function(s,t){const d=o.call(this,s,t);try{const q=d.querySelector&&d.querySelector('#qrcodeContent');
  if(q){const v=q.getAttribute('value')||'';let pr=0,na=0,ct=0,nl=0;for(const c of v){const k=c.codePointAt(0);if(k===10||k===13)nl++;else if(k<32||k===127)ct++;else if(k>126)na++;else pr++;}
  window.__cc1qr.push({len:v.length,printable:pr,nonascii:na,control:ct,newline:nl,fields:v.split('|').length,
   ok_rule:!!v&&v.length<=230&&/^[\x20-\x7e]+$/.test(v)});}}catch(e){}return d;};return 'installed';}"""
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp('http://127.0.0.1:9333')
    pg = [x for x in b.contexts[0].pages if x.url.startswith('chrome-extension://mkiaplokedmdchiblhfgjgopbfnibhij/index.html')][0]
    print(json.dumps(pg.evaluate(INSTALL if sys.argv[1] == 'install' else '()=>window.__cc1qr||null')))
