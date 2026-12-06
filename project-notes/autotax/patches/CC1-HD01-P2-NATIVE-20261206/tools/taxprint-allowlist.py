"""CC1 MOCK check of the PDF Thue (trong dong) HTML print allowlist delta (HHDVU/LTSUAT) on exact frozen vs ticket bytes.
Synthetic CQT-shaped invoice.html (no real invoice/identity); real Chromium, secure loopback, all other traffic aborted.
usage: python -X utf8 -I taxprint-allowlist.py <chrome.exe> <out_dir> <label>=<addon_dir> ...
"""
import json
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

CHROME, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
VARIANTS = [a.split('=', 1) for a in sys.argv[3:]]
ROW = {'khmshdon': '1', 'khhdon': 'C26TAA', 'shdon': '123', 'nbmst': '0100000001', 'nmmst': '0100000002'}
BODY = chr(10).join([
    '<div class="main-page" style="background:url(viewinvoice-bg.jpg)"><h1>HÓA ĐƠN GIÁ TRỊ GIA TĂNG</h1>',
    '<p>Mẫu số: 1</p>', '<p>Ký hiệu: C26TAA</p>', '<p>Số: 00000123</p>',
    '<p>Tên người bán: CONG TY MAU A</p>', '<p>Mã số thuế: 0100000001</p>',
    '<p>Tên người mua: CONG TY MAU B</p>', '<p>Mã số thuế: 0100000002</p>',
    '<table><tr><td> {ROWS} </td></tr></table>', '<input id="qrcodeContent" type="hidden" value="CC1-SYNTHETIC-QR">',
    '<div id="qrcodeTable"></div><img src="sign-check.jpg"><span id="cks">CN=SYNTHETIC SIGNER, O=TEST</span></div>'])
DOC = '<html><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8"><style>.main-page{width:700px}</style><script src="details.js"></script></head><body>{B}</body></html>'
CASES = {
    'P1 custom CQT line tags HHDVU+LTSUAT': '<hhdvu><span>Hang mau</span><ltsuat>10%</ltsuat></hhdvu>',
    'P0 control without custom tags': '<span>Hang mau</span><span>10%</span>',
    'N1 unknown element still rejected': '<xyzunknown>Hang mau</xyzunknown>',
    'N2 HHDVU with event attribute still rejected': '<hhdvu onclick="x()">Hang mau</hhdvu>',
}
EXPECT = {  # (frozen, ticket); a rejection must carry the stated reason
    'P1': ('REJECT:Unsupported print element', 'OK'), 'P0': ('OK', 'OK'),
    'N1': ('REJECT:Unsupported print element', 'REJECT:Unsupported print element'),
    'N2': ('REJECT:Unsupported print element', 'REJECT:Unsupported print attribute')}
JS = """async ([html,row,full])=>{
 const c=document.createElement('canvas');c.width=c.height=16;const x=c.getContext('2d');x.fillStyle='#c8a050';x.fillRect(0,0,16,16);
 const jpeg=Uint8Array.from(atob(c.toDataURL('image/jpeg',0.9).split(',')[1]),ch=>ch.charCodeAt(0));
 const files={'inv/invoice.html':new TextEncoder().encode(html),'inv/viewinvoice-bg.jpg':jpeg,'inv/sign-check.jpg':jpeg,'inv/details.js':new TextEncoder().encode('')};
 const m=await import('/web/tax-print-html.mjs');
 try{const out=m.prepareTaxPrint(m.archivePrintPayload(files),row);
  if(!full)return {r:'OK',len:out.length};
  const pdf=await m.convertTaxHtmlPdf(files,row);
  const head=String.fromCharCode(...pdf.slice(0,5)),tail=new TextDecoder().decode(pdf.slice(-8));
  const pages=(new TextDecoder('latin1').decode(pdf).match(/\\/Type \\/Page\\b/g)||[]).length;
  return {r:'OK',pdfBytes:pdf.length,head,eof:/%%EOF/.test(tail),pages};
 }catch(e){return {r:'REJECT',err:String(e.message).slice(0,120)}}
}"""
results = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True)
    for label, root in VARIANTS:
        root = Path(root)
        page = b.new_page(); page.route('**/*', lambda r: r.abort())
        def serve(route, _request=None, root=root):
          try:
            path = route.request.url.split('localhost:8767', 1)[1].split('?')[0]
            f = root / path.lstrip('/')
            if path == '/': route.fulfill(status=200, content_type='text/html', body='<!doctype html><title>cc1</title>')
            elif f.is_file(): route.fulfill(status=200, content_type='text/javascript' if f.suffix in ('.mjs', '.js') else 'application/octet-stream', body=f.read_bytes())
            else: route.fulfill(status=404, body='')
          except Exception as e:
            print('ROUTE-ERR', repr(e), flush=True); route.abort()
        page.route(re.compile(r'^http://localhost:8767/'), serve)
        page.goto('http://localhost:8767/')
        for name, rows in CASES.items():
            cid = name.split()[0]
            r = page.evaluate(JS, [DOC.replace('{B}', BODY.replace('{ROWS}', rows)), ROW, cid == 'P1' and label == 'ticket'])
            want = EXPECT[cid][0 if label == 'frozen' else 1]
            got = r['r'] + (':' + r['err'] if r['r'] == 'REJECT' else '')
            ok = got == want and (not r.get('pdfBytes') or (r['head'] == '%PDF-' and r['eof'] and r['pages'] == 1 and r['pdfBytes'] > 20000))
            results.append({'variant': label, 'id': cid, 'desc': name, 'expected': want, 'observed': r, 'status': 'PASS' if ok else 'FAIL'})
            print('PASS' if ok else 'FAIL', label, name, '::', json.dumps(r, ensure_ascii=False), flush=True)
        page.close()
    b.close()
(OUT / 'taxprint-allowlist-results.json').write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding='utf-8')
print(f"TOTAL {sum(r['status'] == 'PASS' for r in results)}/{len(results)} PASS [MOCK fixture]")
