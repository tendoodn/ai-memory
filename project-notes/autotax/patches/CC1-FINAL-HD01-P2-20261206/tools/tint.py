"""Measure the share of cream-tinted pixels (R-B > 6, R > 200) in JPEG page images: detects the CQT bronze-drum
background without exposing content. Uses a separate headless Chromium (not the TEST profile)."""
import base64, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
JS = """async (u)=>{const i=new Image();i.src=u;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;
 const x=c.getContext('2d');x.drawImage(i,0,0);const d=x.getImageData(0,0,c.width,c.height).data;let t=0,n=0,k2=0;
 for(let k=0;k<d.length;k+=16){n++;if(d[k]>200&&d[k]-d[k+2]>6)t++;if(d[k]+d[k+1]+d[k+2]<384)k2++;}return {w:i.width,h:i.height,tint_pct:+(100*t/n).toFixed(2),ink_pct:+(100*k2/n).toFixed(2)};}"""
with sync_playwright() as p:
    import os; b = p.chromium.launch(executable_path=os.path.join(os.environ['LOCALAPPDATA'], 'ms-playwright', 'chromium-1255', 'chrome-win64', 'chrome.exe'), args=['--headless=new']); pg = b.new_page()
    for f in sys.argv[1:]:
        u = 'data:image/jpeg;base64,' + base64.b64encode(Path(f).read_bytes()).decode()
        print(Path(f).name, json.dumps(pg.evaluate(JS, u)))
    b.close()
