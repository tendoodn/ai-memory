from pathlib import Path
from playwright.sync_api import sync_playwright
import json
import sys
root=Path(sys.argv[1]); CHROME=sys.argv[2]; w=root/'w1/docs'; a=root/'aone'; results=[]
policies={x:(w/x/'index.html').read_text(encoding='utf-8') for x in ['dieu-khoan-su-dung','chinh-sach-bao-mat','chinh-sach-thanh-toan-va-hoan-tien']}
# TEST-only transformation of non-body draft metadata; never modify product policy pages.
# CC1 ADAPTED: bs4 not installed (no download); same three TEST-only edits with stdlib re, each asserted to hit exactly once.
import re
def _one(pat,rep,s):
 out,n=re.subn(pat,rep,s,count=1,flags=re.S);assert n==1,pat;return out
active={}
for route,html in policies.items():
 s=_one(r'<meta name="robots" content="[^"]*">','<meta name="robots" content="index,follow">',html)
 s=_one(r'<p class="meta">','<p class="meta" data-policy-version="fixture-v1">',s)
 s=_one(r'<p class="note">.*?</p>','<p class="note">TEST fixture only</p>',s);active[route]=s
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=CHROME,headless=True,chromium_sandbox=True,args=['--disable-dev-shm-usage'])
 for surface,folder,helper in [('web',w/'web',w/'web/legal-checkout-v1.js'),('addon',a,a/'legal-checkout-v1.js')]:
  page=browser.new_page();page.route('**/*',lambda route:route.abort());page.route('http://localhost:8765/legal-fixture',lambda route:route.fulfill(status=200,content_type='text/html',body='<html></html>'));page.goto('http://localhost:8765/legal-fixture');assert page.evaluate('isSecureContext && !!crypto.subtle');page.set_content('<form><span data-at-legal-preview-links>Preview</span><div id="signup" hidden></div></form><dialog id="checkout"><form method="dialog"><p id="summary"></p><div id="consent" hidden></div><button value="accept">Accept</button><button value="cancel">Cancel</button></form></dialog><button id="history">History</button><button id="more">More</button><button data-legal-refund-copy disabled hidden>Copy</button><p id="status"></p><div id="account" hidden></div>');page.add_script_tag(path=str(folder/'legal-presentation-v1.js'));page.add_script_tag(path=str(helper));
  def test(name,expr,arg=None):
   try:
    ok=page.evaluate(expr,arg);assert ok is True,ok;results.append([surface,name,'PASS']);print('PASS',surface,name,flush=True)
   except Exception as e:
    results.append([surface,name,'FAIL']);print('FAIL',surface,name,type(e).__name__,str(e)[:240],flush=True)
  page.evaluate("""()=>{window.E=AutoTaxLegalCheckout;window.p={version:'fixture-v1',...E.hashes};window.v={...p,status:'active',contentVerified:true};window.h=document.querySelector('#signup');window.ok=()=>true;window.expectReject=async f=>{try{await f();return false}catch{return true}};}""")
  # Synthetic fetch adapter, byte-exact original policy body; no HTTP.
  test('draft blocked',"async pages=>await expectReject(()=>E.verifyPublishedPolicy(p,async url=>({ok:true,url,text:async()=>pages[url.split('/').at(-2)]})))",policies)
  test('all three published body hashes and version verified in fixture',"async pages=>{const x=await E.verifyPublishedPolicy(p,async url=>({ok:true,url,text:async()=>pages[url.split('/').at(-2)]}));return x.contentVerified===true&&x.version===p.version}",active)
  broken=dict(active);broken['chinh-sach-thanh-toan-va-hoan-tien']=active['chinh-sach-thanh-toan-va-hoan-tien'].replace('<section','<section',1).replace('</h2>',' altered</h2>',1)
  test('third page tampered blocked',"async pages=>await expectReject(()=>E.verifyPublishedPolicy(p,async url=>({ok:true,url,text:async()=>pages[url.split('/').at(-2)]})))",broken)
  test('first signup mounts unchecked A1 control',"async()=>await expectReject(()=>E.signupMetadata(async()=>v,h,ok))&&!h.hidden&&!h.querySelector('input').checked")
  test('unchecked signup denied',"async()=>await expectReject(()=>E.signupMetadata(async()=>v,h,ok))")
  test('checked signup sends all three exact metadata hashes',"async()=>{h.querySelector('input').checked=true;const x=await E.signupMetadata(async()=>v,h,ok);return x.terms_accepted===true&&x.terms_version===p.version&&x.payment_sha256===p.payment_sha256&&E.signupStillCurrent(h,x)}")
  test('policy version switch clears assent',"async()=>await expectReject(()=>E.signupMetadata(async()=>({...v,version:'v2'}),h,ok))&&!h.querySelector('input').checked")
  test('inactive no metadata / stale state must first reset',"async()=>{const rejected=await expectReject(()=>E.signupMetadata(async()=>null,h,ok));const x=await E.signupMetadata(async()=>null,h,ok);return rejected&&Object.keys(x).length===0&&h.hidden}")
  test('checkout without assent denied',"async()=>{const d=document.querySelector('#checkout');const promise=E.askDialog(d,document.querySelector('#consent'),document.querySelector('#summary'))('TEST',{policy:v,scope:'package',version:v.version});d.close('accept');return !(await promise)}")
  test('checkout explicit assent accepted',"async()=>{const d=document.querySelector('#checkout');const promise=E.askDialog(d,document.querySelector('#consent'),document.querySelector('#summary'))('TEST',{policy:v,scope:'cloud',version:v.version});d.querySelector('input').checked=true;d.close('accept');return await promise}")
  test('history receipt A1 only, no unverified refund submit',"async()=>{const receipt={receipt_id:'40000000-0000-4000-8000-000000000001',transaction_id:'50000000-0000-4000-8000-000000000001',transaction_kind:'package',policy_version:v.version,accepted_at:'2026-12-06T01:00:00Z',amount_vnd:1000,...E.hashes};const start={owner:'test'},engine={readId:async()=>start,check:async()=>start,history:async()=>[receipt]};const host=document.querySelector('#account');window.clear=E.mountHistory({host,open:document.querySelector('#history'),more:document.querySelector('#more'),status:document.querySelector('#status'),engine,current:()=>true});document.querySelector('#history').click();await new Promise(r=>setTimeout(r,20));return host.textContent.includes(receipt.receipt_id)&&!host.textContent.includes('Gửi yêu cầu liên quan')&&host.querySelectorAll('.at-legal-ui').length===1}")
  test('refund detail shows reference and no money approval',"async()=>{document.querySelector('#account button').click();await new Promise(r=>setTimeout(r,20));return document.querySelector('#status').textContent.includes('Chưa xác minh số tiền')&&!document.querySelector('[data-legal-refund-copy]').disabled}")
  test('logout disposes private history and copy action',"()=>{clear();return document.querySelector('#account').hidden&&document.querySelector('#account').textContent===''&&document.querySelector('[data-legal-refund-copy]').disabled}")
  page.close()
 browser.close()
print(f'{sum(x[2]=="PASS" for x in results)}/{len(results)} PASS Chromium DOM (provider and effective-policy metadata fixture)')
assert all(x[2]=='PASS' for x in results)
