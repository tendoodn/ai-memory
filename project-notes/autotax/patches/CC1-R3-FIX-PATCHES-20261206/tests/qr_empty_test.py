"""BUG-TAXQR-1 regression test (RAW module, synthetic fixture; no invoice data).
Runs prepareTaxPrint from <root>/web/tax-print-html.mjs in headless Chromium.
usage: python -X utf8 -I qr_empty_test.py <root> [--expect-pre]"""
import sys, os, json, threading, functools, http.server
from playwright.sync_api import sync_playwright
root = os.path.abspath(sys.argv[1]); pre = '--expect-pre' in sys.argv
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
H = functools.partial(Q, directory=root)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:%d' % srv.server_address[1]
MAIN = ('<div class="main-page"><div>HÓA ĐƠN GIÁ TRỊ GIA TĂNG</div> <div>Mẫu số: 1</div> <div>Ký hiệu: C26TAA</div> <div>Số: 00000001</div>' 
        ' <div>Tên người bán: CONG TY THU NGHIEM A</div> <div>Mã số thuế: 0000000001</div>' 
        ' <div>Tên người mua: CONG TY THU NGHIEM B</div> <div>Mã số thuế: 0000000002</div> %s <div id="cks">CN=SIGNER TEST, O=TEST</div></div>')
def doc(qr): return '<html><head><meta http-equiv="Content-Type" content="text/html; charset=utf-8"><script src="details.js"></script></head><body>' + MAIN % qr + '</body></html>'
cases = [  # name, qr block, expected (ok, imgs) or error substring
 ('empty value', '<input type="hidden" id="qrcodeContent" value=""><div id="qrcodeTable"></div>', (True, 0)),
 ('missing value attr', '<input type="hidden" id="qrcodeContent"><div id="qrcodeTable"></div>', (True, 0)),
 ('valid ascii qr', '<input type="hidden" id="qrcodeContent" value="TEST|0000000001|C26TAA|1"><div id="qrcodeTable"></div>', (True, 1)),
 ('too long qr', '<input type="hidden" id="qrcodeContent" value="' + 'A' * 231 + '"><div id="qrcodeTable"></div>', 'Unsupported QR data'),
 ('non-ascii qr', '<input type="hidden" id="qrcodeContent" value="ĐƠN"><div id="qrcodeTable"></div>', 'Unsupported QR data'),
 ('empty qr, no table', '<input type="hidden" id="qrcodeContent" value="">', 'Missing/ambiguous'),
 ('duplicate content', '<input type="hidden" id="qrcodeContent" value=""><input type="hidden" id="qrcodeContent" value=""><div id="qrcodeTable"></div>', 'Missing/ambiguous'),
]
if pre:  # R2 baseline: the empty cases must FAIL with the bug message
    cases[0] = (cases[0][0], cases[0][1], 'Unsupported QR data'); cases[1] = (cases[1][0], cases[1][1], 'Unsupported QR data')
    cases[5] = (cases[5][0], cases[5][1], 'Unsupported QR data')
JS = """async ([html,row])=>{const m=await import('/web/tax-print-html.mjs');
 const b=new TextEncoder().encode(html);const payload={html:'invoice.html',entries:{'invoice.html':m.base64(b)}};
 try{const out=m.prepareTaxPrint(payload,row);const t=document.createElement('template');t.innerHTML=out;
  const table=t.content.querySelector('#qrcodeTable');return {ok:true,imgs:table?table.querySelectorAll('img').length:-1,
   tableText:table?table.textContent.trim():null,hasScript:/<script/i.test(out)};}
 catch(e){return {ok:false,error:String(e.message)}}}"""
row = {'khmshdon': '1', 'khhdon': 'C26TAA', 'shdon': '1', 'nbmst': '0000000001', 'nmmst': '0000000002'}
passed = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.path.join(os.environ['LOCALAPPDATA'], 'ms-playwright', 'chromium-1255', 'chrome-win64', 'chrome.exe'), args=['--headless=new'])
    pg = b.new_page(); pg.goto(base + '/web/tax-print-html.mjs')
    for name, qr, exp in cases:
        r = pg.evaluate(JS, [doc(qr), row])
        ok = (r['ok'] and (r['ok'], r['imgs']) == exp and r['tableText'] == '' and not r['hasScript']) if isinstance(exp, tuple) else (not r['ok'] and exp in r['error'])
        passed += ok; print('PASS' if ok else 'FAIL', name, json.dumps(r, ensure_ascii=False)[:160])
    b.close()
srv.shutdown(); print('%d/%d %s' % (passed, len(cases), 'pre-fix expectations' if pre else 'post-fix expectations'))
sys.exit(0 if passed == len(cases) else 1)
