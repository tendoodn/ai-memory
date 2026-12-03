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
parser.add_argument('--soak',action='store_true')
parser.add_argument('--relay',action='store_true')
args=parser.parse_args()
ROOT = Path('/workspace/cw1-auth-hotfix')
DOCS = ROOT / {'after':'web-production-recovery/docs','before':'web-live-49134a8a/docs','nov30':'web-nov30-live/docs'}[args.variant]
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
                self.send({'msg':'Fixture session unavailable','code':'session_not_found','error_code':'session_not_found'},code=403)
                return
            user=DATA.get(self.headers.get('Authorization','').removeprefix('Bearer '))
            if user:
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
        target=ROOT/'web-live-49134a8a/docs' if MODE.get('older_worker') else DOCS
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
        if req.path.endswith('/rpc/autotax_my_entitlements_v118'):
            self.send({'allowed':False,'packages':{'invoice':{},'mst':{}},'share_profiles':[]})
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

def clean_login(browser,mobile=False):
    ctx=launch(browser,mobile)
    try:
        page=ctx.new_page()
        path='/lite/' if mobile else '/'
        sign_in_ui(page,path)
        assert session(page)['user']['id']==OWNER
        assert 'signin/' not in page.url
    finally:ctx.close()

def terminal_rejection(browser):
    MODE['reject_user']=True
    ctx=launch(browser)
    try:
        page=ctx.new_page()
        sign_in_ui(page,'/',redirect=False)
        page.wait_for_function("!document.getElementById('webLoginSubmit').disabled && document.getElementById('webLoginStatus').classList.contains('error')",timeout=6000)
        assert '/signin/' in page.url
        text=page.locator('#webLoginStatus').inner_text()
        assert text.strip()
        if args.variant=='after':
            assert 'session_not_found' not in text, repr(text)
            assert session(page) is None
    finally:ctx.close()

def protect_completed_login(browser):
    MODE.update(delay_refresh=1.4,refuse_refresh=True)
    ctx=launch(browser)
    try:
        first=ctx.new_page();first.goto(ORIGIN+'/fixture-bridge')
        second=ctx.new_page();second.goto(ORIGIN+'/fixture-bridge')
        previous=new_session(OWNER)
        first.evaluate("""async s=>{
            await AutoTaxSharedClient.auth.getSession();
            localStorage.setItem('sb-lggtdlxztweyyzdcjkbg-auth-token',JSON.stringify(s));
        }""",previous)
        started=point('refresh_token')
        first.evaluate("()=>{window.oldRefresh=AutoTaxSharedClient.auth.refreshSession().then(r=>Boolean(r.error))}")
        assert progress(first,lambda:point('refresh_token')>started,4),'stale refresh did not start'
        # The second context completes a real SDK password grant before
        # the old refresh is rejected. No real accounts or provider calls.
        second.evaluate("""async()=>{
          const r=await AutoTaxSharedClient.auth.signInWithPassword({email:'fixture@gmail.com',password:'fixture-only'});
          if(r.error||!r.data.session)throw Error('fixture sign-in failed');
        }""")
        assert first.evaluate('window.oldRefresh')
        kept=session(second)
        assert kept is not None and kept['refresh_token']!=previous['refresh_token'],'late refresh error erased the fresh login'
    finally:ctx.close()

def ordinary_signin(page, path='/', manual=False):
    page.wait_for_url(re.compile(r'/signin/\?'),timeout=11000,wait_until='commit')
    query=parse_qs(urlsplit(page.url).query)
    assert query.get('next')==[path], page.url
    assert 'auth' not in query, page.url
    if manual:
        assert query.get('manual')==['1'], page.url
    page.locator('#webLoginForm').wait_for(state='visible',timeout=4000)
    assert page.locator('#webLoginStatus').inner_text().strip()==''
    assert page.locator('.at-workspace-signin-link, #atSigninRecoverSession').count()==0

def handoff_loss(browser):
    ctx=launch(browser)
    try:
        ctx.add_init_script("""(()=>{if(location.pathname==='/')sessionStorage.setItem('autotax_auth_login_grace_v19',String(Date.now()));})()""")
        page=ctx.new_page();page.goto(ORIGIN+'/',wait_until='domcontentloaded')
        ordinary_signin(page)
    finally:ctx.close()

def mobile_pending(browser, missing_account=False):
    MODE.update(delay_refresh=20,refuse_refresh=True)
    ctx=launch(browser,True)
    try:
        if missing_account:
            ctx.route('**/web/account-modal.js?*',lambda route: route.abort())
        current=new_session(OWNER)
        current['expires_at']=int(time.time())-3
        ctx.add_init_script(script="""(s=>{if(location.pathname==='/lite/')localStorage.setItem(
          'sb-lggtdlxztweyyzdcjkbg-auth-token',JSON.stringify(s))})(%s)""" % json.dumps(current))
        page=ctx.new_page();page.goto(ORIGIN+'/lite/',wait_until='domcontentloaded')
        assert page.locator('html').evaluate("html=>html.classList.contains('autotax-auth-gated')")
        assert page.locator('.at-workspace-signin-link').count()==0
        ordinary_signin(page,'/lite/',True)
    finally:ctx.close()

def logout(browser, mobile=False, via_iframe=False):
    MODE['delay_logout']=4
    ctx=launch(browser,mobile)
    try:
        path='/lite/' if mobile else '/'
        page=ctx.new_page()
        sign_in_ui(page,path)
        page.evaluate("localStorage.setItem('fixture-invoice-cache','preserve')")
        began=point('logout')
        completed=point('logout_complete')
        if via_iframe:
            frame=page.evaluate_handle("""()=>{const el=document.createElement('iframe');
             el.src='/web/account-embedded.html?embedded=1';document.body.append(el);return el}""").as_element().content_frame()
            frame.wait_for_function("window.AutoTaxSignOut && !document.getElementById('dashboard').hidden",timeout=7000)
        start=time.monotonic()
        if via_iframe:
            frame.locator('#accountSettingsToggle').evaluate('el=>el.click()')
            frame.locator('#accountLogoutMenu').evaluate('el=>el.click()')
        else:
            page.evaluate("()=>{void AutoTaxWebAccount.logout()}")
        page.wait_for_url(re.compile(r'/signin/\?'),timeout=9000,wait_until='commit')
        elapsed=time.monotonic()-start
        assert elapsed<3.5, elapsed
        assert point('logout')==began+1
        assert point('logout_complete')==completed
        ordinary_signin(page,path,True)
        assert session(page) is None
        assert page.evaluate("localStorage.getItem('fixture-invoice-cache')")=='preserve'
        assert progress(page,lambda:point('logout_complete')==completed+1,5)
        print(json.dumps({'logout_to_normal_signin_ms':round(elapsed*1000),'iframe':via_iframe,'mobile':mobile}),flush=True)
    finally:ctx.close()

def worker_relay(browser, canonical, different_owner=False):
    worker=subprocess.Popen(['node',str(Path(__file__).with_name('paired-worker.mjs'))],
                            stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    lock=threading.Lock()
    def rpc(request):
        with lock:
            worker.stdin.write(json.dumps(request)+'\n')
            worker.stdin.flush()
            reply=json.loads(worker.stdout.readline())
        if 'error' in reply:
            raise AssertionError(reply['error'])
        return reply['value']

    ctx=launch(browser)
    try:
        page=ctx.new_page()
        sign_in_ui(page)
        active=session(page)
        seeded=new_session(OTHER) if different_owner else active
        assert rpc({'op':'seed','canonical':canonical,'session':seeded})['ok']
        previous=rpc({'op':'inspect'})
        assert previous['ownerId']==seeded['user']['id']
        observed=[]
        def record(request):
            result=rpc(request)
            if request.get('op')=='message':
                msg=request['message']
                observed.append((msg.get('type'),msg.get('state'),msg.get('syncedAt'),msg.get('explicitLogout'),
                                 msg.get('p0'),result))
            return result
        ctx.expose_function('fixtureRuntime',record)
        source=(ROOT/'owner-baseline/web-auth-sync.js').read_text()
        ctx.add_init_script("""(() => {
            if(window!==top)return;
            window.chrome=window.chrome||{};
            window.chrome.runtime={id:'fixture-extension-id',sendMessage:message=>
                fixtureRuntime({op:'message',message:JSON.parse(JSON.stringify(message))})};
            window.chrome.storage={local:{get:keys=>fixtureRuntime({op:'get',keys})},
              onChanged:{addListener:()=>{}}};
            window.addEventListener('message',e=>{
                if(e.data?.source==='autotax-extension-auth-v1'&&e.data.type==='state')
                    window.fixtureSawAddonState=true;
            });
        })();
        if(window===top){"""+source+"}")
        page.goto(ORIGIN+'/',wait_until='domcontentloaded')
        page.wait_for_function("window.fixtureSawAddonState && (!document.documentElement.classList.contains('autotax-auth-gated'))",timeout=8000)
        if args.variant=='after' and not different_owner:
            page.wait_for_timeout(200)
            from_initial_load=len([event for event in observed if event[1]=='signed_in'])
            page.evaluate("""()=>{for(let n=0;n<4;n++)postMessage({source:'autotax-web-auth-v1',type:'pull'},location.origin)}""")
            page.wait_for_timeout(250)
            assert len([event for event in observed if event[1]=='signed_in'])==from_initial_load, 'identical Add-on snapshots echoed back to the worker'
        element=page.evaluate_handle("""()=>{const el=document.createElement('iframe');
          el.src='/web/account-embedded.html?embedded=1';document.body.append(el);return el}""").as_element()
        frame=element.content_frame()
        frame.wait_for_function("window.AutoTaxSharedClient && !document.getElementById('dashboard').hidden",timeout=8000)
        assert frame.evaluate("!window.__AutoTaxWebAuthSync"), 'fixture installed content script in iframe'
        frame.locator('#accountSettingsToggle').evaluate('el=>el.click()')
        frame.locator('#accountLogoutMenu').evaluate('el=>el.click()')
        if args.variant=='after':
            ordinary_signin(page,manual=True)
        else:
            page.wait_for_timeout(2800)
        after=rpc({'op':'inspect'})
        if different_owner:
            assert after==previous, (previous,after)
        else:
            assert after['state']=='signed_out', (previous,after,observed)
            assert after['ownerId']==''
            assert after['epoch']!=previous['epoch']
            assert after['active']==canonical
    finally:
        ctx.close()
        worker.terminate()
        worker.wait(timeout=5)

def delayed_relay_logout(browser):
    ctx=launch(browser)
    try:
        page=ctx.new_page()
        sign_in_ui(page)
        original=session(page)
        page.evaluate("""()=>{const t=Number(localStorage.getItem('autotax_auth_explicit_login_at_v1'));
         postMessage({source:'autotax-extension-auth-v1',type:'state',state:'signed_out',
          authSource:'extension',explicitLogout:true,syncedAt:t-1},location.origin)}""")
        page.wait_for_timeout(450)
        assert session(page)['access_token']==original['access_token']
    finally:ctx.close()

def soak(browser):
    MODE['password_ttl']=127
    cases=[]
    try:
        for mobile,path in [(True,'/lite/'),(False,'/')]:
            ctx=launch(browser,mobile)
            page=ctx.new_page()
            sign_in_ui(page,path)
            start=time.monotonic()
            active=session(page)
            assert active['user']['id']==OWNER
            cases.append((ctx,page,path,start,active['refresh_token']))
        refresh_count=point('refresh_token')
        for ctx,page,path,start,token in cases:
            page.wait_for_timeout(max(0,(125-(time.monotonic()-start))*1000))
            assert urlsplit(page.url).path==path, page.url
            active=session(page)
            assert active['user']['id']==OWNER
            assert active['refresh_token']!=token, 'no refreshed credential after two minutes'
            probe=page.evaluate("""async()=>{const {data}=await AutoTaxSharedClient.auth.getSession();
             const r=await AutoTaxFreshLogin.verify(data.session);return r.data.user?.id}""")
            assert probe==OWNER
            assert not page.locator('html').evaluate("el=>el.classList.contains('autotax-auth-gated')")
            print(json.dumps({'route':path,'observed_seconds':round(time.monotonic()-start,2),
                  'refresh_requests_during_measurement':point('refresh_token')-refresh_count,
                  'credential_rotated':True,'verified_owner':True}),flush=True)
    finally:
        for ctx,*_ in cases:
            ctx.close()

def protect_completed_login_from_stale_user_probe(browser):
    ctx=launch(browser)
    try:
        first=ctx.new_page();first.goto(ORIGIN+'/fixture-bridge')
        second=ctx.new_page();second.goto(ORIGIN+'/fixture-bridge')
        old=new_session(OWNER)
        MODE['reject_delayed_token']=old['access_token']
        first.evaluate("""async s=>{
            await AutoTaxSharedClient.auth.getSession();
            localStorage.setItem('sb-lggtdlxztweyyzdcjkbg-auth-token',JSON.stringify(s));
        }""",old)
        started=point('delayed_user_verification')
        first.evaluate("""s=>{
          const promise=window.AutoTaxFreshLogin?AutoTaxFreshLogin.verify(s):AutoTaxSharedClient.auth.getUser(s.access_token);
          window.oldProbe=promise.then(r=>Boolean(r.error));
        }""",old)
        assert progress(first,lambda:point('delayed_user_verification')>started,4)
        second.evaluate("""async()=>{
          const result=await AutoTaxSharedClient.auth.signInWithPassword({email:'fixture@gmail.com',password:'fixture-only'});
          if(result.error||!result.data.session)throw Error('fixture sign-in failed');
        }""")
        assert first.evaluate('window.oldProbe')
        kept=session(second)
        assert kept is not None and kept['access_token']!=old['access_token'],'late user verification erased the fresh login'
    finally:ctx.close()

checks=[('clean_root_login',clean_login),('clean_mobile_lite_login',lambda b:clean_login(b,True)),
 ('fresh_403_stays_on_signin',terminal_rejection),('late_refresh_failure_keeps_new_session',protect_completed_login),
 ('late_user_verification_keeps_new_session',protect_completed_login_from_stale_user_probe),
 ('lost_handoff_returns_to_normal_form',handoff_loss),('mobile_slow_restore_returns_to_normal_form',mobile_pending),
 ('mobile_missing_account_script_returns_to_normal_form',lambda b:mobile_pending(b, True)),
 ('desktop_logout_with_slow_server',logout),('mobile_lite_logout_with_slow_server',lambda b:logout(b,True)),
 ('account_iframe_logout_with_slow_server',lambda b:logout(b,via_iframe=True)),
 ('old_addon_logout_relay_ignored_after_login',delayed_relay_logout)]
def mobile_standalone_touch(browser):
    ctx=launch(browser,True)
    try:
        page=ctx.new_page()
        cdp=ctx.new_cdp_session(page)
        cdp.send('Emulation.setEmulatedMedia',{'features':[{'name':'display-mode','value':'standalone'}]})
        page.goto(ORIGIN+'/login/?next=%2Flite%2F',wait_until='domcontentloaded')
        page.locator('#webLoginEmail').fill('fixture@gmail.com',timeout=5000)
        page.locator('#webLoginPassword').fill('fixture-only',timeout=5000)
        page.locator('#webLoginSubmit').tap(timeout=5000)
        page.wait_for_url(ORIGIN+'/lite/',timeout=10000)
    finally:ctx.close()

def active_signin(browser):
    ctx=launch(browser)
    try:
        page=ctx.new_page()
        sign_in_ui(page)
        page.goto(ORIGIN+'/signin/?manual=1',wait_until='domcontentloaded')
        page.wait_for_url(ORIGIN+'/',timeout=5500)
        assert session(page)['user']['id']==OWNER
    finally:ctx.close()

def addon_reauth_at_manual_form(browser):
    ctx=launch(browser)
    try:
        ctx.add_init_script("if(location.pathname==='/signin/')sessionStorage.setItem('autotax_auth_pause_restore_v1','1')")
        page=ctx.new_page()
        page.goto(ORIGIN+'/signin/?manual=1&next=%2Flite%2F',wait_until='domcontentloaded')
        page.wait_for_function('Boolean(window.AutoTaxAuthBridgeReady)')
        session_data=new_session(OWNER)
        page.evaluate("""session=>postMessage({source:'autotax-extension-auth-v1',type:'state',
          authSource:'extension',explicitLogin:true,state:'signed_in',syncedAt:Date.now(),
          session,authority:{active:true,version:1,epoch:'qa-addon-login',revision:2,ownerId:session.user.id,state:'signed_in'}},location.origin)""",session_data)
        page.wait_for_url(ORIGIN+'/lite/',timeout=6500)
        assert session(page)['user']['id']==OWNER
    finally:ctx.close()

def previous_extension_login_is_not_replayed(browser):
    ctx=launch(browser)
    try:
        page=ctx.new_page()
        sign_in_ui(page)
        past=page.evaluate('Date.now()-10000')
        page.evaluate("()=>{void AutoTaxWebAccount.logout()}")
        ordinary_signin(page,manual=True)
        page.evaluate("""([credential,at])=>postMessage({source:'autotax-extension-auth-v1',type:'state',
          authSource:'extension',explicitLogin:true,state:'signed_in',syncedAt:at,session:credential},location.origin)""",
          [new_session(OWNER),past])
        page.wait_for_timeout(700)
        assert session(page) is None
    finally:ctx.close()

def pinch_and_printscreen(browser):
    ctx=launch(browser,True)
    try:
        page=ctx.new_page()
        page.goto(ORIGIN+'/signin/',wait_until='domcontentloaded')
        page.wait_for_function("document.documentElement.classList.contains('autotax-mobile-lock')",timeout=3500)
        result=page.evaluate("""()=>{const e=new KeyboardEvent('keydown',{key:'PrintScreen',bubbles:true,cancelable:true});
          document.querySelector('#webLoginForm').dispatchEvent(e);
          return [e.defaultPrevented,document.querySelector('meta[name=viewport]').content]}""")
        assert result[0] and 'user-scalable=no' in result[1], result
    finally:ctx.close()

def old_pwa_worker_updates_without_clearing_session(browser):
    ctx=launch(browser,True)
    MODE['older_worker']=True
    try:
        page=ctx.new_page()
        page.goto(ORIGIN+'/fixture-bridge',wait_until='domcontentloaded')
        page.evaluate("""async()=>{await navigator.serviceWorker.register('/sw.js',{scope:'/'});
          await navigator.serviceWorker.ready;
          localStorage.setItem('fixture-invoice-cache','preserve') }""")
        page.wait_for_function("navigator.serviceWorker.controller && caches.keys().then(keys=>keys.includes('autotax-root-static-v309-pdfnotice2'))")
        MODE['older_worker']=False
        await_update=page.evaluate("""async()=>{const reg=await navigator.serviceWorker.getRegistration();
          await reg.update();return Boolean(reg.scope)}""")
        assert await_update
        page.wait_for_function("caches.keys().then(keys=>keys.includes('autotax-root-static-v310-auth-simple4') && !keys.includes('autotax-root-static-v309-pdfnotice2'))",timeout=9500)
        page.goto(ORIGIN+'/lite/',wait_until='domcontentloaded')
        ordinary_signin(page,'/lite/')
        page.locator('#webLoginEmail').fill('fixture@gmail.com')
        page.locator('#webLoginPassword').fill('fixture-only')
        page.locator('#webLoginSubmit').tap()
        page.wait_for_url(ORIGIN+'/lite/',timeout=10000)
        assert session(page)['user']['id']==OWNER
        page.evaluate("()=>{void AutoTaxWebAccount.logout()}")
        ordinary_signin(page,'/lite/',True)
        assert page.evaluate("localStorage.getItem('fixture-invoice-cache')")=='preserve'
    finally:ctx.close()

if args.followup:
    checks=[('standalone_phone_tap_legacy_entry',mobile_standalone_touch),
            ('already_authenticated_opens_workspace_from_signin',active_signin),
            ('verified_addon_login_leaves_manual_form',addon_reauth_at_manual_form),
            ('signin_browser_pinch_and_printscreen_guard',pinch_and_printscreen)]
    if args.variant=='after':
        checks.append(('previous_extension_login_does_not_restore_logged_out_web',previous_extension_login_is_not_replayed))
        checks.append(('actual_old_pwa_service_worker_updates_then_touch_login_and_logout',old_pwa_worker_updates_without_clearing_session))

if args.relay:
    checks=[('iframe_logs_out_legacy_baseline_addon',lambda b:worker_relay(b,False)),
            ('iframe_logs_out_canonical_baseline_addon',lambda b:worker_relay(b,True)),
            ('iframe_does_not_logout_other_addon_account',lambda b:worker_relay(b,True,True))]
if args.soak:
    checks=[('125_second_desktop_and_mobile_token_refresh',soak)]
fails=0
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,chromium_sandbox=True,
                                   args=['--disable-background-networking','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE lggtdlxztweyyzdcjkbg.localhost'])
        print(json.dumps({'variant':args.variant,'chromium_version':browser.version,'cases':len(checks),'provider':'loopback mock'}),flush=True)
        for label,check in checks:
            MODE.clear()
            try:
                check(browser)
                print('PASS',label,flush=True)
            except Exception as err:
                fails+=1
                print('FAIL',label,(str(err).splitlines() or [type(err).__name__])[0],flush=True)
        browser.close()
finally:server.shutdown()
print('TOTAL',len(checks)-fails,'PASS',fails,'FAIL')
raise SystemExit(bool(fails))
