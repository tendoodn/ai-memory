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
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument('--variant',choices=['before','after','nov30'],required=True)
parser.add_argument('--followup',action='store_true')
parser.add_argument('--existing-session',action='store_true')
parser.add_argument('--docs',type=Path,required=True)
parser.add_argument('--only',default='')
parser.add_argument('--interactive',action='store_true')
parser.add_argument('--soak',action='store_true')
parser.add_argument('--relay',action='store_true')
args=parser.parse_args()
ROOT = Path(__file__).resolve().parents[2]
DOCS=args.docs.resolve()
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
        if isinstance(data, (list,dict)):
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
        if path=='/rest/v1/addon_mst_password_v118':
            with SYNC:CALLS.append('vault_read')
            time.sleep(MODE.get('delay_vault',0))
            self.send([])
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
            if kind=='password' and MODE.get('delay_password'): time.sleep(MODE['delay_password'])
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
        if req.path.endswith('/rpc/autotax_share_capacity_v1'):
            with SYNC: CALLS.append('legacy_share_gate')
            if MODE.get('fallback_capacity') is not None:
                self.send(str(MODE['fallback_capacity']).encode())
            else: self.send({'message':'Fixture capacity endpoint temporarily unavailable'},code=503)
            return
        if req.path.endswith('/rpc/addon_list_my_mst_assignments'):
            with SYNC: CALLS.append('profiles_started')
            gate,completed=MODE.get('profile_gate'),MODE.get('profile_completed')
            if gate:
                gate.wait(18)
                completed.set()
            with SYNC: CALLS.append('profiles_finished')
            self.send([])
            return
        if req.path.endswith('/rpc/autotax_tracuu_access_v1'):
            self.send({'free_only':MODE.get('free_only',False),'free_active':False})
            return
        if req.path.endswith('/rpc/autotax_my_entitlements_v118'):
            mst={} if MODE.get('fallback_capacity') is not None else {'active_quantity':MODE.get('capacity',1)}
            self.send({'allowed':True,'packages':{'invoice':{'remaining':2},'mst':mst},'share_profiles':MODE.get('shared_profiles',[])})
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
        try: page.wait_for_function('path=>location.pathname+location.search===path',arg=next_page,timeout=10000)
        except Exception:
            form=page.evaluate("""()=>({url:location.pathname,
              status:document.getElementById('webLoginStatus')?.textContent,
              busy:window.__autotaxLoginBusy,
              reason:document.getElementById('webLoginForm')?.checkValidity()})""")
            raise AssertionError(f'Login: {form}; fixture request types: {CALLS}')

def session(page):
    page.wait_for_function('!!window.AutoTaxSharedClient',timeout=8500)
    return page.evaluate('async()=>{const r=await Promise.race([AutoTaxSharedClient.auth.getSession(),new Promise((_,reject)=>setTimeout(()=>reject(Error("SDK session timed out")),8500))]);return r.data.session}')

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

def hold_sdk_lock(context, suffix):
    holder=context.new_page()
    holder.goto(ORIGIN+'/fixture-bridge')
    holder.evaluate("""async suffix=>{
      await AutoTaxSharedClient.auth.getSession();
      return new Promise(ready=>navigator.locks.request('lock:'+AutoTaxSharedClient.auth.storageKey+':'+suffix,
        ()=>new Promise(release=>{ window.qaRelease=release;ready(true); })));
    }""",suffix)
    return holder

def held_previous_lock(browser,path,installed):
    ctx=launch(browser,True)
    try:
        holder=hold_sdk_lock(ctx,'autotax-handoff-v2')
        start=point('password')
        mobile=ctx.new_page()
        if installed:
            mobile.add_init_script("""(() => {
             if(location.pathname==='/lite/'||location.pathname==='/signin/')
              sessionStorage.setItem('autotax_qa_pwa','1');
            })()""")
            # Install the real Lite worker against same-origin fixtures.
            holder.evaluate("navigator.serviceWorker.register('/lite/sw.js')")
            holder.wait_for_function("navigator.serviceWorker.getRegistration('/lite/').then(r=>!!r?.active)",timeout=8500)
        sign_in_ui(mobile,path,redirect=False)
        try: mobile.wait_for_function('path=>location.pathname===path',arg=path,timeout=11000)
        except Exception:
            raise AssertionError('Signin stayed on form: '+mobile.locator('#webLoginStatus').inner_text())
        assert (point('password')-start)==1
        assert session(mobile)['user']['id']==OWNER
        assert mobile.evaluate("async()=>{const r=await AutoTaxSharedClient.rpc('qa_verify_workspace_user');return r.data?.owner}")==OWNER
        if installed:
            assert mobile.evaluate("!!navigator.serviceWorker.controller")
        assert holder.evaluate("navigator.locks.query().then(s=>s.held.some(x=>x.name.endsWith(':autotax-handoff-v2')))")
        if args.variant=='after':
            assert session(mobile).get('autotax_lock_scope')
        holder.evaluate('window.qaRelease()')
    finally:ctx.close()

def renewed_session_keeps_lock_scope(browser):
    ctx=launch(browser,True)
    try:
        page=ctx.new_page()
        sign_in_ui(page,'/lite/')
        before=session(page)
        assert before.get('autotax_lock_scope')
        refreshed=page.evaluate("""async()=>{const result=await AutoTaxSharedClient.auth.refreshSession();
          if(result.error)throw result.error;return result.data.session.autotax_lock_scope;}""")
        assert refreshed==before['autotax_lock_scope']
        suffix='autotax-session-'+refreshed
        page.evaluate("""suffix=>new Promise(ready=>navigator.locks.request(
          'lock:'+AutoTaxSharedClient.auth.storageKey+':'+suffix,
          ()=>new Promise(release=>{window.qaRelease=release;ready(true)})))""",suffix)
        next_page=ctx.new_page()
        next_page.add_init_script("sessionStorage.setItem('autotax_auth_pause_restore_v1','1')")
        next_page.goto(ORIGIN+'/signin/?manual=1&next=/lite/',wait_until='domcontentloaded')
        option(next_page,'#webLoginEmail','fixture@gmail.com')
        option(next_page,'#webLoginPassword','synthetic-test-only')
        next_page.locator('#webLoginSubmit').tap()
        next_page.wait_for_function("location.pathname==='/lite/'",timeout=10000)
        assert session(next_page)['autotax_lock_scope']!=refreshed
        page.evaluate('window.qaRelease()')
    finally:ctx.close()

def fallback_menu(browser):
    ctx=launch(browser)
    try:
        MODE.update(fallback_capacity=1)
        page=ctx.new_page()
        mark=point('legacy_share_gate')
        sign_in_ui(page)
        page.wait_for_function("document.querySelector('[data-at-go=settings-share]')?.hidden===false",timeout=4000)
        assert point('legacy_share_gate')-mark==1
    finally:ctx.close()

def delayed_refresh_cannot_replace_login(browser):
    ctx=launch(browser,True)
    try:
        first=ctx.new_page()
        sign_in_ui(first,'/lite/')
        existing=session(first)
        start=point('refresh_token')
        MODE.update(delay_refresh=3.5,refuse_refresh=True)
        first.evaluate("""()=>{window.qaOldRefresh=AutoTaxSharedClient.auth.refreshSession().catch(()=>null)}""")
        assert progress(first,lambda:point('refresh_token')>start)
        second=ctx.new_page()
        second.add_init_script("sessionStorage.setItem('autotax_auth_pause_restore_v1','1')")
        second.goto(ORIGIN+'/signin/?manual=1&next=/lite/',wait_until='domcontentloaded')
        option(second,'#webLoginEmail','fixture@gmail.com')
        option(second,'#webLoginPassword','synthetic-test-only')
        second.locator('#webLoginSubmit').tap()
        second.wait_for_function("location.pathname==='/lite/'",timeout=10000)
        fresh=session(second)
        assert fresh['access_token']!=existing['access_token']
        first.evaluate('()=>Promise.race([window.qaOldRefresh,new Promise((_,reject)=>setTimeout(()=>reject(Error("Old refresh timed out")),8000))])')
        assert session(second)['access_token']==fresh['access_token']
        assert point('logout')==0
    finally:ctx.close()

def share_entry(browser,path,mobile,want,free=False):
    profile_gate,profile_completed=threading.Event(),threading.Event()
    MODE.update(capacity=2 if want and not free else 0,free_only=free)
    if want: MODE.update(profile_gate=profile_gate,profile_completed=profile_completed)
    if not want:
        MODE['shared_profiles']=[{'mst':'0123456789','shared_readonly':True}]
    ctx=launch(browser,mobile)
    try:
        page=ctx.new_page()
        mark=point('legacy_share_gate')
        profile_finished=point('profiles_finished')
        sign_in_ui(page,path)
        share=page.locator('[data-at-go=settings-share]')
        if want:
            page.wait_for_function("document.querySelector('[data-at-go=settings-share]')?.hidden===false",timeout=2700)
            assert not profile_completed.is_set(), 'sharing waited for a slower profile result'
            assert point('legacy_share_gate')==mark, 'sidebar repeated the capacity RPC'
            page.evaluate("()=>{window.qaNavEntry=document.querySelector('[data-at-go=settings-share]');}")
            if mobile and page.locator('html').get_attribute('data-at-sidebar')!='expanded':
                page.locator('#atSidebarTrigger').tap()
            settings=page.locator('#atSettingsSection')
            if not settings.evaluate('e=>e.open'):
                settings.locator('summary').click()
            share.click()
            page.locator('#atAccountPanelTitle').wait_for(state='visible')
            assert page.locator('#atAccountPanelTitle').inner_text()=='Chia sẻ MST'
            frame=page.frame_locator('#atAccountFrame')
            frame.locator('#autotaxSharePanel').wait_for(state='visible',timeout=6500)
            frame.locator('#atShareNotice').wait_for(state='hidden',timeout=6500)
            assert point('legacy_share_gate')==mark, 'embedded share panel repeated the capacity RPC'
        else:
            assert progress(page,lambda:point('profiles_finished')>profile_finished)
            assert share.get_attribute('hidden') is not None
    finally:
        profile_gate.set()
        ctx.close()

def signin_button_visible_during_grant(browser):
    ctx=launch(browser,True)
    try:
        MODE.update(delay_password=1.3,delay_vault=8)
        page=ctx.new_page()
        sign_in_ui(page,'/lite/',redirect=False)
        assert progress(page,lambda:point('password')==1)
        button=page.locator('#webLoginSubmit')
        assert button.is_visible() and button.is_enabled()
        button.tap()
        page.wait_for_function("location.pathname==='/lite/'",timeout=10000)
        assert point('password')==1
        assert point('vault_read')==0
        MODE.update(delay_logout=7)
        if page.locator('html').get_attribute('data-at-sidebar')!='expanded':
            page.locator('#atSidebarTrigger').tap()
        page.locator('#atSideLogout').tap()
        page.wait_for_url('**/signin/**',timeout=6000)
        page.locator('#webLoginSubmit').wait_for(state='visible',timeout=5000)
        assert point('logout_complete')==0
    finally:ctx.close()

def locked_write_keeps_form_without_banner(browser):
    ctx=launch(browser,True)
    try:
        holder=hold_sdk_lock(ctx,'autotax-write-v1')
        page=ctx.new_page()
        sign_in_ui(page,'/lite/',redirect=False)
        assert progress(page,lambda:point('accepted_user_verification')>0)
        page.wait_for_function("window.__autotaxLoginBusy===false",timeout=7000)
        assert '/signin/' in page.url
        assert page.locator('#webLoginSubmit').is_visible() and page.locator('#webLoginSubmit').is_enabled()
        assert not page.locator('#webLoginStatus').is_visible()
        assert holder.evaluate("localStorage.getItem(AutoTaxSharedClient.auth.storageKey)") is None
        holder.evaluate('window.qaRelease()')
        page.locator('#webLoginSubmit').tap()
        page.wait_for_function("location.pathname==='/lite/'",timeout=8000)
    finally:ctx.close()

def signin_keeps_share_destination(browser):
    from urllib.parse import quote
    ctx=launch(browser,True)
    try:
        page=ctx.new_page()
        page.goto(ORIGIN+'/signin/?next='+quote('/lite/?panel=share',safe=''),wait_until='domcontentloaded')
        page.locator('#webLoginForm').wait_for(state='visible',timeout=5000)
        option(page,'#webLoginEmail','fixture@gmail.com')
        option(page,'#webLoginPassword','synthetic-test-only')
        page.locator('#webLoginSubmit').tap()
        page.wait_for_function("location.pathname+location.search==='/lite/?panel=share'",timeout=10000)
        page.locator('#atAccountPanelTitle').wait_for(state='visible',timeout=5000)
        assert page.locator('#atAccountPanelTitle').inner_text()=='Chia sẻ MST'
    finally:ctx.close()

checks=[
 ('mobile Web login with prior SDK lock held',lambda b:held_previous_lock(b,'/',False)),
 ('Lite login with active PWA worker and prior SDK lock held',lambda b:held_previous_lock(b,'/lite/',True)),
 ('paid Web settings without duplicate or reload',lambda b:share_entry(b,'/',False,True)),
 ('paid Lite settings with slow profile and capacity endpoint unavailable',lambda b:share_entry(b,'/lite/',True,True)),
 ('membership alone cannot expose the menu',lambda b:share_entry(b,'/',False,False)),
 ('authorized free tier keeps its existing menu',lambda b:share_entry(b,'/lite/',True,True,True)),
 ('late failed refresh cannot erase newly signed-in session',delayed_refresh_cannot_replace_login),
 ('legacy entitlement shape uses one verified fallback',fallback_menu),
 ('refresh keeps scope, next login works during the held refreshed scope',renewed_session_keeps_lock_scope),
 ('login preserves the same-origin Chia sẻ MST link',signin_keeps_share_destination),
 ('login button stays visible, skips vault, and mobile logout navigates before the server reply',signin_button_visible_during_grant),
 ('busy commit leaves visible login button and no banner',locked_write_keeps_form_without_banner),
]
results=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True)
    print('Chromium',browser.version,'source',str(DOCS),flush=True)
    for name,test in checks:
        if args.only and not any(word in name for word in args.only.split(',')):continue
        MODE.clear()
        CALLS.clear()
        try:
            test(browser)
            results.append(True)
            print('PASS',name,flush=True)
        except Exception as error:
            results.append(False)
            print('FAIL',name,type(error).__name__,(str(error).splitlines() or ['assertion'])[0],flush=True)
    browser.close()
server.shutdown()
print(f'TOTAL {sum(results)}/{len(results)} PASS',flush=True)
raise SystemExit(0 if all(results) else 1)
