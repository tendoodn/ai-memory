"""Chromium launches real AutoTax pages with a loopback Auth provider."""
import argparse
import base64
import itertools
import json
import mimetypes
import re
import shutil
import subprocess
import tempfile
import threading
import time
import sys
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument('--variant',choices=['before','after','nov30'],required=True)
parser.add_argument('--docs',type=Path)
parser.add_argument('--followup',action='store_true')
parser.add_argument('--assert-candidate',action='store_true')
parser.add_argument('--reject-frame-verification',action='store_true')
parser.add_argument('--interactive',action='store_true')
parser.add_argument('--soak',action='store_true')
parser.add_argument('--relay',action='store_true')
args=parser.parse_args()
ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / {'after':'web-production-recovery/docs','before':'web-live-b772ce6b/docs','nov30':'web-nov30-live/docs'}[args.variant]
if args.docs: DOCS = args.docs.resolve()
ANDROID_UA='Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Mobile Safari/537.36'
EXTENSION = ROOT / 'owner-candidate'
MOCKS = ROOT / 'deps'
REMOTE = 'https://lggtdlxztweyyzdcjkbg.supabase.co'
SITE = 'https://tracuuhoadon.top'
OWNER = '00000000-0000-4000-8000-000000000001'
OTHER = '00000000-0000-4000-8000-000000000002'
CALLS = []
TOKEN_SEQ = itertools.count(1)
DATA = {}
SYNC = threading.Lock()
MODE = {}
RESULTS=[]

def b64(obj):
    return base64.urlsafe_b64encode(json.dumps(obj).encode()).rstrip(b'=').decode()

def new_session(owner, sid=None, ttl=3600):
    sid = sid or str(uuid.uuid4())
    version = next(TOKEN_SEQ)
    now = int(time.time())
    user = {'id': owner, 'email': 'fixture@gmail.com', 'aud': 'authenticated', 'role': 'authenticated',
            'app_metadata': {}, 'user_metadata': {}, 'created_at': '2026-01-01T00:00:00Z'}
    tok = f'{b64({"alg":"HS256"})}.{b64({"sub":owner,"session_id":sid,"iat":now,"exp":now+ttl,"version":version})}.fixture'
    refresh = 'fixture-refresh-' + str(version)
    DATA[refresh] = (owner, sid)
    DATA[tok] = user
    return {'user': user, 'access_token':tok, 'refresh_token':refresh, 'token_type':'bearer',
            'expires_in':ttl, 'expires_at':now+ttl}

def point(kind):
    with SYNC:
        return CALLS.count(kind)

def rewrite(text):
    sdk = r'https://(?:cdn\.jsdelivr\.net/npm|unpkg\.com)/@supabase/supabase-js@2\.76\.1/dist/umd/supabase\.js'
    return re.sub(sdk, '/fixture-sdk.js', text).replace(REMOTE, ORIGIN).replace(SITE, ORIGIN)

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def send(self, data, typ='application/json', code=200):
        if isinstance(data, (list,dict,int)):
            data=json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Type',typ)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Headers','*')
        self.send_header('Access-Control-Allow-Methods','GET,POST,OPTIONS,PATCH')
        self.send_header('Service-Worker-Allowed','/')
        self.end_headers()
        if data:
            try: self.wfile.write(data)
            except BrokenPipeError: pass
    def do_HEAD(self):
        self.send(b'',code=200)
    def do_OPTIONS(self):
        self.send(b'', code=204)
    def do_GET(self):
        req = urlsplit(self.path)
        path = req.path
        if path == '/auth/v1/user':
            supplied=self.headers.get('Authorization','').removeprefix('Bearer ')
            if supplied==MODE.get('reject_delayed_token'):
                with SYNC:CALLS.append('delayed_user_verification')
                time.sleep(1.4)
                self.send({'msg':'Fixture session unavailable','code':'session_not_found','error_code':'session_not_found'},code=403)
                return
            if MODE.get('reject_user'):
                with SYNC:CALLS.append('rejected_user_verification')
                self.send({'msg':'Fixture session unavailable','code':'session_not_found','error_code':'session_not_found'},code=403)
                return
            user=DATA.get(self.headers.get('Authorization','').removeprefix('Bearer '))
            if user:
                with SYNC:CALLS.append('accepted_user_verification')
                self.send(user)
            else:
                self.send({'msg':'Fixture token rejected','code':'bad_jwt'}, code=401)
            return
        if path == '/fixture-sdk.js':
            self.send((MOCKS/'supabase-2.76.1.js').read_bytes(),'text/javascript')
            return
        if path == '/fixture-bridge':
            self.send(b'<!doctype html><script src="/fixture-sdk.js"></script><script src="/autotax-contract.js"></script><script src="/auth-extension-bridge.js"></script><body>Loopback auth</body>', 'text/html')
            return
        if path.startswith(('/rest/','/functions/')):
            self.send([])
            return
        target=ROOT/'web-live-b772ce6b/docs' if MODE.get('older_worker') else DOCS
        file=(target/path.lstrip('/')).resolve()
        if not file.is_relative_to(target.resolve()):
            self.send({},code=404);return
        if file.is_dir(): file=file/'index.html'
        if not file.exists():
            self.send({},code=404);return
        mime=mimetypes.guess_type(str(file))[0] or 'application/octet-stream'
        data=file.read_bytes()
        if file.suffix in ['.html','.js','.json','.webmanifest']:
            data=rewrite(data.decode()).encode()
            mime+='; charset=utf-8'
        self.send(data,mime)
    def do_POST(self):
        req=urlsplit(self.path)
        body=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0'))) or b'{}')
        if req.path=='/auth/v1/token':
            kind=parse_qs(req.query).get('grant_type',[''])[0]
            if kind=='password' and body.get('email')=='otp@gmail.com':
                self.send({'msg':'Email not confirmed','code':'email_not_confirmed','error_code':'email_not_confirmed'},code=400)
                return
            with SYNC:
                CALLS.append(kind)
                if kind=='password':
                    material=new_session(OTHER if body.get('email')=='other@gmail.com' else OWNER, ttl=MODE.get('password_ttl',3600))
                elif kind=='refresh_token':
                    before=DATA.pop(body.get('refresh_token'),None)
                    material=new_session(*before) if before else None
                else: material=None
            if kind=='refresh_token':
                if MODE.get('delay_refresh'): time.sleep(MODE['delay_refresh'])
                if MODE.get('refuse_refresh'): material=None
            if material:self.send(material)
            else:self.send({'msg':'Fixture refresh rejected','code':'refresh_token_already_used'},code=400)
            return
        if req.path=='/auth/v1/verify':
            with SYNC:
                CALLS.append('otp')
                proof=new_session(OWNER)
                proof['user']['email']=body.get('email') or 'fixture@gmail.com'
                self.send(proof)
            return
        if req.path=='/auth/v1/logout':
            with SYNC: CALLS.append('logout')
            if MODE.get('delay_logout'):
                time.sleep(MODE['delay_logout'])
            with SYNC: CALLS.append('logout_complete')
            self.send(b'',code=204)
            return
        if req.path=='/rest/v1/rpc/qa_verify_workspace_user':
            token=self.headers.get('Authorization','').removeprefix('Bearer ')
            who=DATA.get(token)
            self.send({'owner':who['id']} if who else {'message':'No session'},code=200 if who else 401)
            return
        if '/rpc/' in req.path:
            with SYNC: CALLS.append(req.path.rsplit('/',1)[1])
        if req.path.endswith('/rpc/autotax_share_capacity_v1'):
            self.send(1)
            return
        if req.path.endswith('/rpc/autotax_my_entitlements_v118'):
            self.send({'allowed':True,'packages':{'invoice':{'remaining':2,'purchased':3},'mst':{'active_quantity':1}},'share_profiles':[]})
            return
        self.send([])

server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
ORIGIN='http://lggtdlxztweyyzdcjkbg.localhost:'+str(server.server_port)
threading.Thread(target=server.serve_forever,daemon=True).start()

def route_local(context):
    context.route('**/*',lambda route: route.continue_() if route.request.url.startswith((ORIGIN+'/', 'chrome-extension://')) else route.abort())

def option(page, widget, value):
    page.locator(widget).fill(value,timeout=5000)

def sign_in_ui(page,next_page='/',email='fixture@gmail.com', redirect=True):
    page.goto(ORIGIN+'/signin/?next='+next_page,wait_until='domcontentloaded')
    option(page,'#webLoginEmail',email)
    option(page,'#webLoginPassword','synthetic-test-only')
    page.locator('#webLoginSubmit').click(timeout=5000)
    if redirect:
        try: page.wait_for_url(ORIGIN+next_page,timeout=9000)
        except Exception:
            raise AssertionError('Login form status: '+page.locator('#webLoginStatus').text_content(timeout=3000))

def session(page):
    return page.evaluate('async()=> {const r=await AutoTaxSharedClient.auth.getSession();return r.data.session}')

def login_direct(page,email='fixture@gmail.com'):
    return page.evaluate("""async email=>{
      const t=await AutoTaxAuthBridgeBeginLogin();
      try{
        const {data,error}=await t.client.auth.signInWithPassword({email,password:'synthetic-test-only'});
        if(error)throw error;
        return (await AutoTaxAuthBridgeExplicitLogin(data.session,t)).user.id;
      }finally{AutoTaxAuthBridgeCancelLogin(t)}
    }""",email)

def launch(browser,mobile=False):
    mobile_opts={'viewport':{'width':393,'height':851},'is_mobile':True,'has_touch':True,'user_agent':ANDROID_UA} if mobile else {}
    context=browser.new_context(**mobile_opts)
    route_local(context)
    return context

def progress(page, predicate, seconds=10):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        if predicate():return True
        page.wait_for_timeout(30)
    return predicate()

def state(frame):
    try:
        return frame.evaluate("""() => ({
          url:location.pathname, layout:document.documentElement.dataset.atEmbeddedPanel,
          js:typeof refresh, dash:document.querySelector('#dashboard')?.hidden,
          status:document.querySelector('#accountSessionPending')?.hidden,
          note:document.querySelector('#accountSessionPending')?.textContent,
          profile:!!window.AutoTaxAccountFlow,
          script:!!window.AutoTaxFreshLogin
        })""")
    except Exception as error:
        return str(error).splitlines()[0]

def navigate(page, name, mobile):
    if mobile and page.locator('html').get_attribute('data-at-sidebar')!='expanded':
        page.locator('#atSidebarTrigger').click()
    group=page.locator('#atSettingsSection')
    if not group.evaluate('e=>e.open'):
        group.locator('summary').click()
    item=page.locator(f'[data-at-go=settings-{name}]')
    if name=='share' and item.evaluate('e=>e.hidden'):
        item.evaluate('e=>e.hidden=false')  # dry-run route fixture, no account rights assigned
    item.click(timeout=5000)

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
    print('Chromium',browser.version, 'docs',DOCS,flush=True)
    for mobile,path in ((False,'/'),(True,'/'),(True,'/lite/')):
        ctx=launch(browser,mobile)
        page=ctx.new_page()
        errors=[]
        failed=[]
        page.on('pageerror',lambda error: errors.append(str(error).splitlines()[0]))
        page.on('response',lambda res:failed.append((urlsplit(res.url).path,res.status)) if res.status>=400 else None)
        sign_in_ui(page,path)
        page.locator("#atSidebar").wait_for(state="visible",timeout=10000)
        if args.reject_frame_verification:
            MODE['reject_user']=True
            navigate(page,'account',mobile)
            child=page.locator('#atAccountFrame').element_handle().content_frame()
            retry=child.locator('#accountSessionPending button')
            retry.wait_for(timeout=10000)
            assert not child.locator('#dashboard').is_visible()
            assert point('logout')==0 and session(page)['user']['id']==OWNER
            MODE.clear()
            retry.press('Enter',timeout=5000)
            child.locator('#autotaxAccountSummary').wait_for(timeout=5000)
            print('PASS denial stays closed, no logout, retry succeeds',mobile,path,flush=True)
            RESULTS.append(True)
        first_frame_url=None
        for name in ['account','share','inbox','guide','account','inbox']:
            mark=len(CALLS)
            try:
                navigate(page,name,mobile)
                if name=='guide':
                    page.locator('#atGuideCard').wait_for(state='visible',timeout=3000)
                    result={'guide':True}
                else:
                    handle=page.locator('#atAccountFrame').element_handle()
                    child=handle.content_frame()
                    page.wait_for_timeout(450)
                    result=state(child)
                    target={'account':'#autotaxAccountSummary','share':'#autotaxSharePanel','inbox':'#customerInbox'}[name]
                    result['visible']=child.locator(target).is_visible()
                    result['parentClient']=child.evaluate('window.AutoTaxSharedClient===window.parent.AutoTaxSharedClient')
                    if first_frame_url is None: first_frame_url=child.url
                    result['sameFrame']=child.url==first_frame_url
                calls=CALLS[mark:]
                if args.assert_candidate:
                    assert bool(result.get('guide') or (result['visible'] and result['parentClient'] and result['sameFrame'])),result
                    assert not errors,errors
                    if name=='inbox':
                        assert calls.count('autotax_chat_v1')==1 and calls.count('addon_feedback_my_inbox')==1,calls
                RESULTS.append(True)
                print(json.dumps({'mobile':mobile,'tab':name,'state':result,'calls':CALLS[mark:],'errors':errors,'HTTP':failed[-12:]},ensure_ascii=False),flush=True)
            except Exception as error:
                RESULTS.append(False)
                print('FAIL',mobile,path,name,str(error)[:1500],errors,failed[-12:],flush=True)
        for theme in ('light','dark'):
            snapshot=page.evaluate("""async theme=>{
              AutoTaxPremiumUI.closeAccount();
              AutoTaxTheme.set(theme);
              document.getElementById('results').hidden=false;
              for(const id of ['resultPagePrev','resultPageNext']) document.getElementById(id).disabled=true;
              await new Promise(resolve=>setTimeout(resolve,250));
              return Object.fromEntries(['resultPageSize','resultPagePrev','resultPageNext','clearLocalInvoiceHistory'].map(id=>{
                const style=getComputedStyle(document.getElementById(id));
                return [id,{ink:style.webkitTextFillColor,bg:style.backgroundColor,opacity:Number(style.opacity)}];
              }));
            }""",theme)
            def contrast(colors):
                def luminance(value):
                    comps=[int(x) for x in re.findall(r'\d+',value)[:3]]
                    rgb=[x/255 for x in comps]
                    lin=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
                    return sum(x*y for x,y in zip(lin,[.2126,.7152,.0722]))
                a,b=sorted([luminance(colors['ink']),luminance(colors['bg'])])
                return round((b+.05)/(a+.05),2)
            measure={k:{**v,'contrast':contrast(v)} for k,v in snapshot.items()}
            print(json.dumps({'theme':theme,'mobile':mobile,'path':path,'pager':measure}),flush=True)
            if args.assert_candidate:
                good=all(v['contrast']>=4.5 and v['opacity']==1 for v in measure.values())
                RESULTS.append(good)
                if not good:
                    print('FAIL pager contrast',theme,mobile,path,flush=True)
                    print(page.evaluate('''()=>{
                      const e=document.querySelector('#clearLocalInvoiceHistory'), a=[];
                      function scan(list){
                        for(const r of list){
                          if(r.selectorText&&r.style?.backgroundColor){
                            try{if(e.matches(r.selectorText))a.push([r.selectorText,r.style.backgroundColor,r.style.getPropertyPriority('background-color')]);}catch{}
                          }else if(r.cssRules&&(!r.conditionText||!r.media||matchMedia(r.conditionText).matches))scan(r.cssRules);
                        }
                      }
                      for(const s of document.styleSheets){try{scan(s.cssRules);}catch{}}
                      return {inline:e.getAttribute('style'),rules:a};
                    }'''),flush=True)
        MODE.clear()
        ctx.close()
    browser.close()
server.shutdown()
print(f'TOTAL {sum(RESULTS)}/{len(RESULTS)} PASS',flush=True)
sys.exit(0 if all(RESULTS) else 1)
