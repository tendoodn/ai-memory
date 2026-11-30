import argparse, base64, hashlib, json, os, pathlib, tempfile, time
import prepare
from playwright.sync_api import sync_playwright

P=pathlib.Path
ORIGIN='https://tracuuhoadon.top'
ID='mkiaplokedmdchiblhfgjgopbfnibhij'
AUTH='autotax_auth_sync_v1'; MST='autotax_selected_mst_sync_v124g'
USERS=['00000000-0000-4000-8000-000000000001','00000000-0000-4000-8000-000000000002']
MSTS=['0000000001','0000000002','0000000003']
CASES=['mst-1','mst-3','mst-8','mst-20','stable','web-A-B','addon-A-B','web-logout-relogin','addon-logout-relogin','late-install','stale-owner']
WEB={'main':'29cb0a53a72828d17bd883c4a13d435f3ddcb0de','p0':'0c82c1a42df7f609e9b1c9fcb8a1e58d3bd9951d'}
ADD={'main':('0d95cadad26c31d42f19f845eecaedaad8a563a0','575ffa51824c9349d75a4e1f2606e8f5f4342b5e'),'unified':('ecb5e82c65dde7ce32ac712a4f269c4949d139c1','b4700657bc01d32f9421fe690dc99f196f470c4c')}
MANIFEST='c83ddb3a2f2c6635c6bf3ad5e2f9ab89ae0d215c'
def blob(p):
    b=p.read_bytes(); return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def session(i):
    return dict(user=dict(id=USERS[i],email=f'fake{i}@example.invalid'),access_token=f'A3-FAKE-ACCESS-{i}',refresh_token=f'A3-FAKE-REFRESH-{i}',token_type='bearer',expires_at=4102444800)
def verify(w,a,wname,aname):
    if not w.is_file() or not (a/'manifest.json').is_file(): raise ValueError('Missing bridge or full unpacked official/')
    m=json.loads((a/'manifest.json').read_text()); key=hashlib.sha256(base64.b64decode(m['key'])).hexdigest()[:32]
    if ''.join(chr(97+int(x,16)) for x in key)!=ID: raise ValueError('Wrong extension ID')
    got=[blob(a/x) for x in ['background.js','web-auth-sync.js']]
    if wname in WEB and blob(w)!=WEB[wname]: raise ValueError('Wrong baseline bridge blob')
    if aname in ADD and (tuple(got)!=ADD[aname] or blob(a/'manifest.json')!=MANIFEST): raise ValueError('Wrong baseline addon blob')
    return dict(bridge=blob(w),background=got[0],content=got[1],manifest=blob(a/'manifest.json'),version=m['version'])
FIXTURE=(P(__file__).resolve().parent/'fixture.html').read_text(encoding='utf-8')
DIAGNOSTICS=['retry-same-mst','late-auth-revision','late-mst-revision','restart-auth','restart-mst','restart-logout','restart-owner','retry-two-tabs']
RESTART_CASES={'restart-auth','restart-mst','restart-logout','restart-owner'}

def policy():
    for root in ['/etc/chromium/policies/managed','/etc/opt/chrome/policies/managed']:
        for f in P(root).glob('*.json'):
            try: d=json.loads(f.read_text())
            except (ValueError,OSError): continue
            if '*' in d.get('ExtensionInstallBlocklist',[]): return str(f)
    return None

def run_case(pw,w,a,case,browser):
    with tempfile.TemporaryDirectory(prefix='a3-profile-') as profile:
        def launch(load):
            args=['--disable-background-networking','--no-first-run']
            if load: args += ['--disable-extensions-except='+str(a),'--load-extension='+str(a)]
            c=pw.chromium.launch_persistent_context(profile,channel='chromium' if not browser else None,executable_path=browser,headless=False,args=args)
            def route(r):
                u=r.request.url
                if u==ORIGIN+'/a3-contract.js' and r.request.method=='GET': r.fulfill(body=(w.parent/'autotax-contract.js').read_bytes(),content_type='application/javascript')
                elif u==ORIGIN+'/a3-bridge.js' and r.request.method=='GET': r.fulfill(body=w.read_bytes(),content_type='application/javascript')
                elif u in [ORIGIN+'/a3',ORIGIN+'/a3?tab=2'] and r.request.method=='GET': r.fulfill(body=FIXTURE.replace('__TOKENS__',json.dumps([session(0),session(1)])),content_type='text/html')
                elif u.startswith('chrome-extension://'+ID+'/'): r.continue_()
                else: r.abort()
            c.route('**/*',route); return c
        if case=='late-install':
            c=launch(False)
            try: p=c.new_page(); p.goto(ORIGIN+'/a3'); p.evaluate('a3.seed(0);localStorage.setItem("a3-preinstall","yes")'); assert p.evaluate('a3.read().user.id')==USERS[0]
            finally: c.close()
        c=launch(True)
        try:
            sw=next((s for s in c.service_workers if s.url.startswith('chrome-extension://'+ID+'/')),None)
            if sw is None: sw=c.wait_for_event('serviceworker',predicate=lambda s:s.url.startswith('chrome-extension://'+ID+'/'),timeout=8000)
            def observe(worker):
                worker.evaluate('''()=>{globalThis.a3events=[];globalThis.a3requests=[];chrome.storage.onChanged.addListener((d,a)=>{if(a==='local')for(const k of ['autotax_auth_sync_v1','autotax_selected_mst_sync_v124g'])if(d[k])a3events.push({k,t:Date.now(),owner:k==='autotax_selected_mst_sync_v124g'?d[k].newValue?.userId:null,mst:k==='autotax_selected_mst_sync_v124g'?d[k].newValue?.mst:null})});chrome.runtime.onMessage.addListener(m=>{if(['autotax-auth-commit-v12','autotax-web-mst-select-v1'].includes(m?.type))a3requests.push({type:m.type,at:m.syncedAt});})}''')
            observe(sw);pre_restart_events=[]
            p=c.new_page(); p.goto(ORIGIN+'/a3'); q=c.new_page(); q.goto(ORIGIN+'/a3?tab=2')
            p.wait_for_timeout(750)
            def snap(): return sw.evaluate('''async()=>{let d=await chrome.storage.local.get(['autotax_auth_sync_v1','autotax_selected_mst_sync_v124g']);return {state:d.autotax_auth_sync_v1?.state||null,user:d.autotax_auth_sync_v1?.session?.user?.id||null,mst:d.autotax_selected_mst_sync_v124g?.mst||null,owner:d.autotax_selected_mst_sync_v124g?.userId||null,authAt:d.autotax_auth_sync_v1?.syncedAt||0,mstAt:d.autotax_selected_mst_sync_v124g?.syncedAt||0,explicitLogin:!!d.autotax_auth_sync_v1?.explicitLogin,delayedToken:d.autotax_auth_sync_v1?.session?.access_token==='A3-FAKE-DELAYED-ACCESS'}}''')
            def addon(state,i=0):
                x=c.new_page()
                try:
                    x.goto('chrome-extension://'+ID+'/index.html'); return x.evaluate('m=>chrome.runtime.sendMessage(m)',dict(type='autotax-auth-commit-v12',state=state,session=session(i) if state=='signed_in' else None,syncedAt=int(time.time()*1000),explicitLogin=state=='signed_in',explicitLogout=state=='signed_out'))
                finally: x.close()
            def wait_user(uid):
                deadline=time.monotonic()+4
                while time.monotonic()<deadline:
                    if snap()['user']==uid and all(t.evaluate('a3.read()?.user?.id||null')==uid for t in [p,q]): return True
                    p.wait_for_timeout(50)
                return False
            checks={'seed':wait_user(USERS[0])}; expected=USERS[0]; last=None; action_at=None; pick_times=[]; diagnostic={}
            def wait_mst(uid,mst):
                deadline=time.monotonic()+4
                while time.monotonic()<deadline:
                    d=snap()
                    if d['owner']==uid and d['mst']==mst and all(t.locator('#mst').input_value()==mst for t in [p,q]): return True
                    p.wait_for_timeout(50)
                return False
            if case=='late-install': checks['persisted-web']=p.evaluate('a3.wasSeeded') and p.evaluate('a3.read().user.id')==USERS[0]
            if case.startswith('mst-'):
                delay=int(case.split('-')[1]); pick_times=p.evaluate('([ms,msDelay])=>new Promise(resolve=>{let i=0,ts=[];function next(){ts.push(a3.pick(ms[i++]));if(i===ms.length)resolve(ts);else setTimeout(next,msDelay)}next()})',[MSTS,delay]); action_at=pick_times[-1]; last=MSTS[-1]
            elif case in ['web-A-B','addon-A-B','stale-owner']:
                if case=='stale-owner':
                    p.evaluate('a3.pick("0000000001")'); checks['seed-mst-A']=wait_mst(USERS[0],MSTS[0])
                if case=='addon-A-B': checks['addon-ack']=bool(addon('signed_in',1).get('ok'))
                else: p.evaluate('a3.login(1)')
                expected=USERS[1]; checks['switch']=wait_user(expected)
                if case=='stale-owner':
                    p.evaluate('a3.pick("0000000002")'); checks['seed-mst-B']=wait_mst(USERS[1],MSTS[1]);
                    # Exercise real content/runtime path, not only Web fixture owner guard.
                    stale_at=p.evaluate('u=>{let t=Date.now();a3.post("mst-push",{userId:u,mst:"0000000001",syncedAt:t+1});return t}',USERS[0])
                    last=MSTS[1]
            elif 'logout-relogin' in case:
                if case.startswith('web'): checks['ack']=p.evaluate('a3.logout()')
                else: checks['addon-ack']=bool(addon('signed_out').get('ok'))
                checks['logout']=wait_user(None) and snap()['state']=='signed_out'; p.evaluate('a3.login(1)'); expected=USERS[1]; checks['relogin']=wait_user(expected)
            elif case=='stable': p.reload(); q.reload()
            elif case=='retry-same-mst':
                p.evaluate('localStorage.setItem("a3-fail-export","1");a3.pick("0000000001")'); checks['seed-mst']=wait_mst(USERS[0],MSTS[0]);p.wait_for_timeout(500)
                diagnostic['attemptsBefore']=p.evaluate('a3.exports().length');p.evaluate('localStorage.removeItem("a3-fail-export");a3.pick("0000000001")');p.wait_for_timeout(1000)
                diagnostic['attemptsAfter']=p.evaluate('a3.exports().length');diagnostic['retryObserved']=diagnostic['attemptsAfter']>diagnostic['attemptsBefore']>0
            elif case=='retry-two-tabs':
                p.evaluate('localStorage.setItem("a3-fail-export","1");a3.pick("0000000001")'); checks['seed-mst']=wait_mst(USERS[0],MSTS[0]);p.wait_for_timeout(750)
                before=p.evaluate('a3.exports().length');before_state=snap();p.evaluate('localStorage.removeItem("a3-fail-export")')
                # Genuine fixture selection events; never fabricate intent:selection for an unmodified A1.
                p.evaluate('a3.pick("0000000001")');q.evaluate('a3.pick("0000000001")');p.wait_for_timeout(1000)
                after=p.evaluate('a3.exports().length');after_state=snap()
                diagnostic.update(attemptsBefore=before,attemptsAfter=after,retryObserved=after>before>0,retryAttempts=after-before,durableRevisionUnchanged=before_state['mstAt']==after_state['mstAt'])
                checks['seed-export-observed']=before>0;checks['retry-owner']=after_state['owner']==USERS[0] and after_state['mst']==MSTS[0]
            elif case in RESTART_CASES:
                if not checks['seed']:raise RuntimeError('Restart diagnostic requires authenticated seed')
                if case in ('restart-mst','restart-owner'):
                    p.evaluate('a3.pick("0000000001")');checks['seed-mst-A']=wait_mst(USERS[0],MSTS[0]);
                    if not checks['seed-mst-A']:raise RuntimeError('MST seed not observed')
                if case=='restart-owner':
                    p.evaluate('a3.login(1)');expected=USERS[1];checks['switch']=wait_user(expected)
                    p.evaluate('a3.pick("0000000002")');checks['seed-mst-B']=wait_mst(expected,MSTS[1]);last=MSTS[1]
                    if not checks['switch'] or not checks['seed-mst-B']:raise RuntimeError('B seed not observed')
                if case=='restart-logout':
                    checks['ack']=p.evaluate('a3.logout()');expected=None;checks['logout']=wait_user(None) and snap()['state']=='signed_out'
                    if not checks['logout']:raise RuntimeError('Logout not observed')
                original=snap();fresh=int(time.time()*1000)+1000
                if case in ('restart-auth','restart-mst'):
                    if case=='restart-auth':
                        p.evaluate('([t,e])=>a3.post("push",{state:"signed_in",session:a3.token(0),syncedAt:t,explicitLogin:e})',[fresh,original['explicitLogin']]);kind='autotax-auth-commit-v12';field='authAt'
                    else:
                        p.evaluate('([t,u])=>a3.post("mst-push",{userId:u,mst:"0000000001",syncedAt:t})',[fresh,USERS[0]]);kind='autotax-web-mst-select-v1';field='mstAt'
                    p.wait_for_timeout(750);received=sw.evaluate('globalThis.a3requests||[]');observed=snap()
                    checks['fresh-request-received']=any(x['type']==kind and x['at']==fresh for x in received)
                    checks['no-op-before-restart']=observed[field]==original[field]
                    if not checks['fresh-request-received'] or not checks['no-op-before-restart'] or original[field]>=fresh-40:raise RuntimeError('No-op ordering precondition not met')
                pre_restart_events=sw.evaluate('globalThis.a3events||[]')
                # Stop only the actual extension worker using the permitted Chromium test CDP session.
                # Unsupported Target.closeTarget is an ERROR; never reload/replace the extension or use a fake restart.
                cdp=c.new_cdp_session(p);url=sw.url
                targets=cdp.send('Target.getTargets')['targetInfos'];matched=[t for t in targets if t.get('type')=='service_worker' and t.get('url')==url]
                if len(matched)!=1:raise RuntimeError('Cannot uniquely identify extension worker target')
                old_id=matched[0]['targetId'];old_sw=sw
                if not cdp.send('Target.closeTarget',{'targetId':old_id}).get('success'):raise RuntimeError('Worker stop unsupported')
                deadline=time.monotonic()+5
                while time.monotonic()<deadline:
                    if not any(t['targetId']==old_id for t in cdp.send('Target.getTargets')['targetInfos']):break
                    p.wait_for_timeout(50)
                else:raise RuntimeError('Old worker target did not terminate')
                # Wake real background via the existing bridge; cross-tab stale transport after restart.
                if case=='restart-auth':q.evaluate('([t,e])=>a3.post("push",{state:"signed_in",session:{...a3.token(0),access_token:"A3-FAKE-DELAYED-ACCESS"},syncedAt:t,explicitLogin:e})',[fresh-40,original['explicitLogin']])
                elif case=='restart-mst':q.evaluate('([t,u])=>a3.post("mst-push",{userId:u,mst:"0000000002",syncedAt:t})',[fresh-40,USERS[0]])
                elif case=='restart-logout':q.evaluate('t=>a3.post("push",{state:"signed_in",session:a3.token(0),syncedAt:t})',fresh)
                else:q.evaluate('([t,u])=>a3.post("mst-push",{userId:u,mst:"0000000001",syncedAt:t})',[fresh,USERS[0]])
                deadline=time.monotonic()+8;new_sw=None
                while time.monotonic()<deadline:
                    new_sw=next((w for w in c.service_workers if w is not old_sw and w.url==url),None)
                    if new_sw:break
                    p.wait_for_timeout(100)
                if not new_sw:raise RuntimeError('No new extension worker observed')
                new_ids=[t['targetId'] for t in cdp.send('Target.getTargets')['targetInfos'] if t.get('type')=='service_worker' and t.get('url')==url and t['targetId']!=old_id]
                if len(new_ids)!=1:raise RuntimeError('New worker target not verified')
                sw=new_sw;observe(sw);p.wait_for_timeout(750);post=snap()
                diagnostic.update(restartVerified=True,oldTarget=old_id,newTarget=new_ids[0],counterGapDuringRestart=True,before=original,after=post)
                if case=='restart-auth':diagnostic['staleRejected']=not post['delayedToken'] and post['authAt']==original['authAt']
                elif case=='restart-mst':diagnostic['staleRejected']=post['mst']==MSTS[0] and post['mstAt']==original['mstAt']
                elif case=='restart-logout':diagnostic['staleRejected']=post['state']=='signed_out' and post['user'] is None
                else:diagnostic['staleRejected']=post['owner']==USERS[1] and post['mst']==MSTS[1]
                # Outcome remains OBSERVED or INCONCLUSIVE; target restart and storage result are evidence, not UI acceptance.
            elif case in ('late-auth-revision','late-mst-revision'):
                # Keep observations separate; revision contract needs A1/A2/owner review.
                if case=='late-mst-revision':
                    p.evaluate('a3.pick("0000000001")');checks['seed-mst']=wait_mst(USERS[0],MSTS[0]);
                    p.evaluate('u=>{let t=Date.now()+1000;a3.post("mst-push",{userId:u,mst:"0000000001",syncedAt:t});setTimeout(()=>a3.post("mst-push",{userId:u,mst:"0000000002",syncedAt:t-40}),100)}',USERS[0])
                else:
                    p.evaluate('()=>{let t=Date.now()+1000,s=a3.token(0);a3.post("push",{state:"signed_in",session:s,syncedAt:t});setTimeout(()=>a3.post("push",{state:"signed_in",session:{...s,access_token:"A3-FAKE-DELAYED-ACCESS"},syncedAt:t-40}),100)}')
                p.wait_for_timeout(500)
                diagnostic['delayedMstAccepted']=snap()['mst']==MSTS[1] if case=='late-mst-revision' else None
                if case=='late-auth-revision': diagnostic['delayedAuthAccepted']=sw.evaluate('async()=>{let d=await chrome.storage.local.get("autotax_auth_sync_v1");return d.autotax_auth_sync_v1?.session?.access_token==="A3-FAKE-DELAYED-ACCESS"}')
            p.wait_for_timeout(1000); quiet=int(time.time()*1000); p.wait_for_timeout(4000); quiet_end=quiet+4000
            events=sw.evaluate('globalThis.a3events||null')
            if events is not None:events=pre_restart_events+events
            if events is None: raise RuntimeError('SW restarted; counters lost')
            end=snap(); checks['account']=wait_user(expected)
            if case=='stale-owner': checks['owner-fence']=end['owner']==USERS[1] and end['mst']==MSTS[1] and not any(e['owner']==USERS[0] and e['t']>=stale_at for e in events) and not any(e['owner']==USERS[0] and e['t']>=stale_at for e in p.evaluate('a3.exports()'))
            if last: checks['mst']=end['mst']==last and end['owner']==expected and all(t.locator('#mst').input_value()==last for t in [p,q])
            counts={k:sum(e['k']==k for e in events) for k in [AUTH,MST]}; tail={k:sum(e['k']==k and quiet<=e['t']<quiet_end for e in events) for k in [AUTH,MST]}
            loop=sum(tail.values())>5; checks['quiet']=not loop
            latency=next((e['t']-action_at for e in events if e['k']==MST and e['owner']==expected and e['mst']==last and action_at is not None and e['t']>=action_at),None)
            if case.startswith('mst-'): checks['last-write-observed']=latency is not None
            if case=='stable': checks['stable-zero']=sum(tail.values())==0
            exports=p.evaluate('a3.exports()'); diagnostic['finalOwner']=end['owner']; diagnostic['finalMst']=end['mst']
            return dict(status=('OBSERVED' if all(checks.values()) else 'INCONCLUSIVE') if case in DIAGNOSTICS else ('PASS' if all(checks.values()) else 'FAIL'),checks=checks,writes=counts,quietWrites=tail,loop=loop,credentialExports=len(exports),credentialEvents=exports,mstLastWriteMs=latency,pickTimes=pick_times,diagnostic=diagnostic)
        finally: c.close()

def plan(config,diagnostics=False):
    return [dict(web=w,addon=a,case=c,group='baseline' if w in WEB and a in ADD else 'patch',status='NOT_RUN') for w in config['web'] for a in config['addon'] for c in CASES+(DIAGNOSTICS if diagnostics else [])]

def verify_prepared(config):
    expected=config['verified']; lockdir=P(config['lockDir'])
    if set(config['web'])-{'main','p0','a1'} or set(config['addon'])-{'main','unified','a2'}:raise ValueError('unknown matrix input')
    if not config['web'] or not config['addon']:raise ValueError('empty matrix')
    for name,root in config['roots'].items():
        if name in prepare.PINS:
            bad=prepare.recover(prepare.load_lock(lockdir,name),P(root),False)
            if bad:raise ValueError('baseline lock mismatch '+name+' '+str(bad[:3]))
    for n,p in config['web'].items():
        if blob(P(p).parent/'autotax-contract.js')!='5b3e520421e8b09034003b000cdbafbfc26c0733':raise ValueError('wrong Web contract')
        if blob(P(p))!=expected['web:'+n]:raise ValueError('prepared bridge changed: '+n)
        if n in WEB and blob(P(p))!=WEB[n]:raise ValueError('wrong baseline bridge')
        if n=='a1' and blob(P(p))!='4c32df22c4f6b1c33540a9c4ff9d123a3bb0de63':raise ValueError('wrong A1 bridge')
    for n,p in config['addon'].items():
        root=P(p); got={q.relative_to(root).as_posix():blob(q) for q in root.rglob('*') if q.is_file()}
        if got!=expected['addon:'+n]:raise ValueError('prepared official tree changed: '+n)
        if got.get('manifest.json')!=MANIFEST:raise ValueError('wrong manifest')
        if n in ADD and (got.get('background.js'),got.get('web-auth-sync.js'))!=ADD[n]:raise ValueError('wrong baseline addon')
        if n=='a2' and (got.get('background.js'),got.get('web-auth-sync.js'))!=('e77d36283410414f871038b0f54637a29dc560b6','de711ceaf59d3bcb9698fc2e780432f25790afd5'):raise ValueError('wrong A2 R2 source')
        verify(P(next(iter(config['web'].values()))),root,'skip',n)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--inputs',default='inputs.r2.json');ap.add_argument('--out',default='results.r2.json');ap.add_argument('--browser');ap.add_argument('--offline-confirmed',action='store_true');ap.add_argument('--policy-confirmed',action='store_true');ap.add_argument('--preflight',action='store_true');ap.add_argument('--diagnostics',action='store_true');ap.add_argument('--plan-only',action='store_true');opt=ap.parse_args()
    default={'web':{'main':'','p0':'','a1':''},'addon':{'main':'','unified':'','a2':''}}
    config=json.loads(P(opt.inputs).read_text()) if P(opt.inputs).exists() else default
    rows=plan(config,opt.diagnostics);out=P(opt.out);out.parent.mkdir(parents=True,exist_ok=True)
    def persist():out.write_text(json.dumps(rows,indent=2),encoding='utf-8')
    if opt.plan_only:persist();print('NOT_RUN planned:',len(rows));return 0
    blocked=policy()
    if blocked:
        for row in rows:row['reason']='ExtensionInstallBlocklist [*]'
        persist();print('NOT_RUN: ExtensionInstallBlocklist [*] in',blocked);return 2
    if opt.preflight:print('No wildcard in checked Linux paths. Must verify chrome://policy manually.');return 0
    if not opt.offline_confirmed or not opt.policy_confirmed:ap.error('Require OS network disconnected and authorized chrome://policy confirmation')
    try:verify_prepared(config)
    except Exception as e:
        for row in rows:row['reason']='unverified input: '+str(e)
        persist();print('NOT_RUN unverified inputs');return 2
    persist()
    if not P(opt.inputs).exists():print('NOT_RUN: no prepared inputs');return 2
    with sync_playwright() as pw:
        for row in rows:
            wn,an,case=row['web'],row['addon'],row['case'];w=P(config['web'][wn]);a=P(config['addon'][an])
            try:row.update(blobs=verify(w,a,wn,an),**run_case(pw,w,a,case,opt.browser))
            except Exception as e:row.update(status='ERROR',reason=type(e).__name__+': '+str(e).splitlines()[0][:250])
            print(json.dumps(row),flush=True);persist()
    return 0 if all(r['status']=='PASS' for r in rows if r['case'] in CASES) else 2
if __name__=='__main__':raise SystemExit(main())
