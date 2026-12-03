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
ROOT = Path('/workspace/cw1-auth-hotfix')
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
        if path=='/rest/v1/addon_mst_assignments' and MODE.get('slow_assignments'):
            with SYNC: CALLS.append('assignments_started')
            MODE['slow_assignments'].wait(12)
            with SYNC: CALLS.append('assignments_finished')
        if path.startswith(('/rest/','/functions/')):
            self.send([])
            return
        target=MODE.get('site_root',DOCS)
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
            if MODE.get('early_capacity') is not None:
                self.send(str(MODE['early_capacity']).encode())
            elif MODE.get('fallback_capacity') is not None:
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
        if req.path.endswith('/rpc/autotax_share_groups_list_v1'):
            with SYNC: CALLS.append('groups')
            self.send([{'id':'fixture-group','name':'Nhóm kiểm thử','owner_id':OWNER,'status':'active','shared_msts':[]}])
            return
        if req.path.endswith('/rpc/addon_list_packages'):
            with SYNC: CALLS.append('packages_started')
            if MODE.get('slow_packages'): MODE['slow_packages'].wait(12)
            self.send([
                {'code':'MST1','family':'mst','name':'Gói MST mẫu','quantity':1,'validity_days':365,'price_vnd':100000},
                {'code':'T100','family':'invoice','name':'Gói hóa đơn mẫu','quantity':100,'validity_days':0,'price_vnd':100000},
            ])
            return
        if req.path.endswith('/rpc/autotax_tendoo_catalog_v126'):
            with SYNC: CALLS.append('tendoo_started')
            if MODE.get('slow_tendoo'): MODE['slow_tendoo'].wait(12)
            with SYNC: CALLS.append('tendoo_finished')
            self.send({'code':'TENDOO365','feature':'tendoo_import_stock','validity_days':365,'price_vnd':100000,'active':False})
            return
        if req.path.endswith('/rpc/autotax_my_entitlements_v118'):
            with SYNC: CALLS.append('entitlements_started')
            if MODE.get('slow_entitlements'): MODE['slow_entitlements'].wait(12)
            with SYNC: CALLS.append('entitlements_finished')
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


def expanded(page,mobile):
    menu=page.locator('html')
    if menu.get_attribute('data-at-sidebar')!='expanded':
        page.locator('#atSidebarTrigger' if mobile else '#atSidebarEdgeToggle').click(timeout=3500)
    assert menu.get_attribute('data-at-sidebar')=='expanded'

def prepare(browser,path,mobile):
    ctx=launch(browser,mobile)
    page=ctx.new_page()
    sign_in_ui(page,path)
    page.wait_for_selector('#atSidebar',state='attached')
    page.wait_for_function("() => !document.documentElement.classList.contains('autotax-auth-gated')",timeout=4000)
    return ctx,page

def share_latency(browser,path,mobile):
    slow_entitlements,slow_assignments=threading.Event(),threading.Event()
    MODE.update(early_capacity=2,capacity=2,slow_entitlements=slow_entitlements,slow_assignments=slow_assignments)
    ctx,page=prepare(browser,path,mobile)
    try:
        if path=='/lite/':
            page.wait_for_function("navigator.serviceWorker.controller !== null", timeout=6000)
        expanded(page,mobile)
        settings=page.locator('#atSettingsSection')
        if settings.evaluate('d=>d.open'): settings.locator('summary').click(timeout=3500)
        start=time.monotonic()
        settings.locator('summary').click(timeout=3500)
        item=settings.locator('[data-at-go=settings-share]')
        item.wait_for(state='visible',timeout=3000)
        menu_ms=round((time.monotonic()-start)*1000)
        assert point('entitlements_finished')==0,'menu waited for the full entitlement payload'
        start=time.monotonic()
        item.click(timeout=3500)
        f=page.frame_locator('#atAccountFrame')
        f.get_by_text('Nhóm kiểm thử',exact=True).wait_for(state='visible',timeout=4500)
        content_ms=round((time.monotonic()-start)*1000)
        assert point('assignments_started')==0,'MST assignments loaded before opening the grant editor'
        assert point('packages_started')==0 and point('tendoo_started')==0,'share tab preloaded purchase catalogs'
        assert point('legacy_share_gate')==1,'capacity request duplicated'
        print(json.dumps({'path':path,'mobile':mobile,'case':'share','menu_ms':menu_ms,'content_ms':content_ms,'calls':CALLS}),flush=True)
    finally:
        slow_entitlements.set();slow_assignments.set();ctx.close()

def share_without_assignments(browser,path,mobile):
    slow_assignments=threading.Event()
    MODE.update(capacity=2,slow_assignments=slow_assignments)
    ctx,page=prepare(browser,path,mobile)
    try:
        expanded(page,mobile)
        settings=page.locator('#atSettingsSection')
        if not settings.evaluate('d=>d.open'): settings.locator('summary').click(timeout=3500)
        start=time.monotonic()
        settings.locator('[data-at-go=settings-share]').click(timeout=3000)
        frame=page.frame_locator('#atAccountFrame')
        frame.get_by_text('Nhóm kiểm thử',exact=True).wait_for(state='visible',timeout=4000)
        assert point('assignments_started')==0
        print(json.dumps({'path':path,'mobile':mobile,'case':'groups-only','content_ms':round((time.monotonic()-start)*1000),'calls':CALLS}),flush=True)
    finally:
        slow_assignments.set();ctx.close()

def catalog_latency(browser,path,mobile):
    slow_packages=threading.Event()
    MODE.update(slow_packages=slow_packages)
    ctx,page=prepare(browser,path,mobile)
    try:
        expanded(page,mobile)
        catalog=page.locator('#atCatalogSection')
        if not catalog.evaluate('d=>d.open'): catalog.locator('summary').click(timeout=3500)
        start=time.monotonic()
        catalog.locator('[data-at-go=pricing]').click(timeout=3500)
        page.locator('#atPricingCards article').first.wait_for(state='visible',timeout=3000)
        main_css=page.locator('#atPricingTabs button.is-active').evaluate("e=>getComputedStyle(e).backgroundColor")
        sub_css=page.locator('#atInvoicePricingSubtabs button.is-active').evaluate("e=>getComputedStyle(e).backgroundColor")
        assert main_css==sub_css,'primary and invoice sub-tabs have different styles'
        page.wait_for_timeout(180)
        assert point('packages_started')==0,'catalog fetched plans even though the fixed price list was selected'
        print(json.dumps({'path':path,'mobile':mobile,'case':'catalog','content_ms':round((time.monotonic()-start)*1000)-180,'calls':CALLS}),flush=True)
        page.locator('#atPricingTabs [data-cat=autotax_plans], #atPricingTabs [data-category=autotax_plans]').or_(page.get_by_role('button',name='Gói AutoTax',exact=True)).first.click(timeout=3000)
        assert progress(page,lambda:point('packages_started')==1,seconds=2)
        page.locator('#atInvoicePricingSubtabs').wait_for(state='hidden',timeout=1500)
    finally:
        slow_packages.set();ctx.close()


def buy_latency(browser,path,mobile):
    slow_tendoo=threading.Event()
    MODE.update(slow_tendoo=slow_tendoo)
    ctx,page=prepare(browser,path,mobile)
    try:
        expanded(page,mobile)
        settings=page.locator('#atSettingsSection')
        if not settings.evaluate('d=>d.open'): settings.locator('summary').click(timeout=3500)
        start=time.monotonic()
        settings.locator('[data-at-go=settings-account]').click(timeout=3500)
        frame=page.frame_locator('#atAccountFrame')
        standard=frame.locator('#packageList > article.plan').filter(has_text='Gói MST mẫu')
        standard.wait_for(state='visible',timeout=4000)
        elapsed=round((time.monotonic()-start)*1000)
        assert point('tendoo_started')==1
        assert point('tendoo_finished')==0,'standard plans waited for the external Tendoo catalog'
        expected=['H3', 'P', 'STRONG', 'P', 'BUTTON']
        assert standard.evaluate('e=>[...e.children].map(n=>n.tagName)')==expected
        assert frame.locator('#tendoo365SaleContainer').evaluate('e=>[...e.children].map(n=>n.tagName)')==expected
        assert standard.get_by_role('button').is_enabled()
        assert not frame.locator('#tendoo365SaleContainer button').is_enabled()
        print(json.dumps({'path':path,'mobile':mobile,'case':'purchase','content_ms':elapsed,'calls':CALLS}),flush=True)
    finally:
        slow_tendoo.set();ctx.close()


def switch_settings(browser,path,mobile):
    MODE.update(capacity=2)
    ctx,page=prepare(browser,path,mobile)
    try:
        settings=page.locator('#atSettingsSection')
        frame=page.frame_locator('#atAccountFrame')
        def choose(panel):
            expanded(page,mobile)
            if not settings.evaluate('d=>d.open'): settings.locator('summary').click(timeout=3500)
            settings.locator('[data-at-go=settings-'+panel+']').click(timeout=3500)
        choose('share')
        frame.get_by_text('Nhóm kiểm thử',exact=True).wait_for(state='visible',timeout=4500)
        page.locator('#atAccountFrame').evaluate("e=>e.contentWindow.qaFrameCanary=true")
        choose('account')
        frame.get_by_text('Gói MST mẫu',exact=True).wait_for(state='visible',timeout=4500)
        choose('inbox')
        frame.locator('#customerInbox').wait_for(state='visible',timeout=4500)
        choose('guide')
        page.locator('#atGuideCard').wait_for(state='visible',timeout=4000)
        choose('share')
        frame.get_by_text('Nhóm kiểm thử',exact=True).wait_for(state='visible',timeout=4500)
        assert page.locator('#atAccountFrame').evaluate("e=>e.contentWindow.qaFrameCanary===true")
        assert point('packages_started')==1,'account switch loaded multiple package catalogs'
    finally:ctx.close()


BASELINE = Path('/workspace/cw1-auth-hotfix/web-production-recovery/.cloudflare-pages-dist')
REVISION = '20261203-p1-final1'

def cache_controller(page, present, removed=None):
    check = """async ({present,removed})=>{
      const keys=await caches.keys();
      return !!navigator.serviceWorker.controller && keys.includes(present) &&
        (!removed || !keys.includes(removed));
    }"""
    assert progress(page,lambda: page.evaluate(check,{'present':present,'removed':removed}),seconds=18),{
        'page':page.url,'cache':present,'previous':removed
    }

def update_worker(page,root,present,removed):
    MODE['site_root']=root
    page.evaluate("""async()=>{
      const controller=navigator.serviceWorker.controller;
      if(!controller)throw Error('Missing worker controller');
      const script=new URL(controller.scriptURL);
      const scope=new URL('./',script).pathname;
      const r=await navigator.serviceWorker.getRegistration(scope);
      if(r){await r.update();return}
      const registered=await navigator.serviceWorker.register(script.href,{scope,updateViaCache:'none'});
      await registered.update();
    }""")
    cache_controller(page,present,removed)
    page.reload(wait_until='domcontentloaded',timeout=15000)
    assert session(page)['user']['id']==OWNER
    assert page.evaluate("localStorage.getItem('p1-qa-cache-sentinel')")=='keep'

def add_reminder_probe(page):
    settings=page.locator('#atSettingsSection')
    mobile=page.evaluate("matchMedia('(max-width:900px)').matches")
    expanded(page,mobile)
    if not settings.evaluate('e=>e.open'):
        settings.locator('summary').click(timeout=4000)
    settings.locator('[data-at-go=settings-account]').click(timeout=4000)
    frame=page.frame_locator('#atAccountFrame')
    frame.locator('#mstCapacity').get_by_text('2 MST',exact=True).wait_for(timeout=7000)
    assert REVISION in page.locator('#atAccountFrame').get_attribute('src')
    assert frame.locator('script[src*="/customer.js?v='+REVISION+'"]').count()==1
    assert frame.locator('script[src*="/mst-share-v1.js?v='+REVISION+'"]').count()==1

def actual_workbook(page):
    page.wait_for_function("!!window.AutoTaxHeavy",timeout=8000)
    stats=page.evaluate(r"""async()=>{
      await AutoTaxHeavy.ensureExport('excel');
      const pending=new Set(),set=window.setTimeout,clear=window.clearTimeout,Base=window.Worker;
      let started=0,stopped=0,workerResults=0;
      window.Worker=class extends Base {
        constructor(...args){super(...args);started++;this.addEventListener('message',event=>{if(event.data?.ok===true)workerResults++})}
        terminate(){stopped++;return super.terminate()}
      };
      window.setTimeout=(fn,delay,...args)=>{
        const handle=set(fn,delay,...args);
        if(delay===120000)pending.add(handle);
        return handle;
      };
      window.clearTimeout=handle=>{pending.delete(handle);return clear(handle)};
      try{
        const fixture=[{name:'P1',columns:[{header:'Code'},{header:'Total'}],rows:[['Sample',42]]}];
        const actual=await AutoTaxFastWorkbook.build(fixture);
        const negative=[{...fixture[0],cannotClone:()=>true}];
        const fallback=await AutoTaxFastWorkbook.build(negative);
        const workbooks=await Promise.all([Zip.readZip(actual),Zip.readZip(fallback)]);
        const sha=async archive=>Object.fromEntries(await Promise.all(Object.keys(archive).sort().map(async name=>{
          const hash=await crypto.subtle.digest('SHA-256',archive[name]);
          return [name,Array.from(new Uint8Array(hash)).join(',')];
        })));
        const first=await sha(workbooks[0]),second=await sha(workbooks[1]);
        return {started,stopped,workerResults,pending:pending.size,members:Object.keys(first).length,
         same:JSON.stringify(first)===JSON.stringify(second),
         scripts:[...document.scripts].map(s=>s.src).filter(url=>/\/(report|workbook-fast-v120)\.js\?v=/.test(url))};
      }finally {
        window.Worker=Base;window.setTimeout=set;window.clearTimeout=clear;
        for(const handle of pending)clear(handle);
      }
    }""")
    assert stats['started']==stats['stopped']==2 and stats['workerResults']==1,stats
    assert stats['pending']==0 and stats['members']>2 and stats['same'],stats
    assert len(stats['scripts'])==2 and all(REVISION in url for url in stats['scripts']),stats
    return stats

def update_rollback(browser,path,mobile):
    is_lite=path=='/lite/'
    before='autotax-lite-static-v305-sidebar1' if is_lite else 'autotax-root-static-v313-sidebar1'
    after='autotax-lite-static-v306-p1-final1' if is_lite else 'autotax-root-static-v314-p1-final1'
    MODE.update(site_root=BASELINE,capacity=2)
    ctx=launch(browser,mobile)
    try:
        page=ctx.new_page()
        sign_in_ui(page,path)
        cache_controller(page,before)
        page.evaluate("localStorage.setItem('p1-qa-cache-sentinel','keep')")
        update_worker(page,DOCS,after,before)
        add_reminder_probe(page)
        stats=actual_workbook(page)
        ctx.set_offline(True)
        try:
            assert page.evaluate("""async rev=>{
             const resource='/web/premium-shell-v2.js?v='+rev;
             const response=await fetch(resource);
             return response.ok && (await response.text()).includes('account-embedded.html?build='+rev);
            }""",REVISION)
        finally:ctx.set_offline(False)
        update_worker(page,BASELINE,before,after)
        assert page.locator('script[src*="premium-shell-v2.js?v=20261203-sidebar1"]').count()==1
        print(json.dumps({'path':path,'mobile':mobile,'cache':'before -> candidate -> before','offline_versioned_asset':True,'worker':stats}),flush=True)
    finally:ctx.close()

checks=[
 ('Web PC, versioned graph, native XLSX worker, cache rollback',lambda b:update_rollback(b,'/',False)),
 ('Lite mobile, versioned graph, native XLSX worker, cache rollback',lambda b:update_rollback(b,'/lite/',True)),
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
