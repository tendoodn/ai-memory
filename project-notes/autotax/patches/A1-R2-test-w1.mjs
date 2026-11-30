import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const [oldPath,newPath]=process.argv.slice(2);
const old=fs.readFileSync(oldPath,'utf8'), fixed=fs.readFileSync(newPath,'utf8');
const A={user:{id:'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'},access_token:'fixture-A',refresh_token:'fixture-rA'},B={user:{id:'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb'},access_token:'fixture-B',refresh_token:'fixture-rB'};
const AT='autotax_auth_web_sync_at_v1', FENCE='autotax_web_logout_fence_v12415', MST='autotax_mst_web_sync_at_v124g:';
const key=s=>JSON.stringify([s?.user?.id,s?.access_token,s?.refresh_token]);
function fixture(source,delay,{idempotent=false,session=A,extSession=A,extAt=999,webAt=1000,tabs=2}={}){
 let t=1000,seq=0,jobs=[],store=new Map([[AT,String(webAt)]]),local=session, ext={state:extSession?'signed_in':'unknown',session:extSession,syncedAt:extAt},writes=0,pushes=0,mstPush=0,applies=0,signouts=0;
 const pages=[],origin='https://fixture.invalid';
 const schedule=(fn,d=0)=>{let j={fn,t:t+d,seq:seq++,cancel:false};jobs.push(j);return j};
 const broadcast=(m,d=delay)=>pages.forEach(p=>schedule(()=>p.receive(m),d));
 const state=()=>broadcast({...ext,type:'state'});
 const events=(event,s)=>pages.forEach(p=>p.authcb?.(event,s));
 function commit(m,p){pushes++;let same=key(ext.session)===key(m.session)&&ext.state===m.state;
  if(idempotent&&same&&!m.explicitLogin&&!m.explicitLogout)return; // hypothetical W2, NOT actual code
  if(m.syncedAt<ext.syncedAt||(!m.explicitLogin&&ext.session&&m.session&&ext.session.user.id!==m.session.user.id)){state();return}
  if(ext.explicitLogout&&!m.explicitLogin&&m.state==='signed_in'){state();return}
  writes++;ext={state:m.state,session:m.session,syncedAt:m.syncedAt,authSource:'web',explicitLogin:!!m.explicitLogin,explicitLogout:!!m.explicitLogout};state();
  if(m.requestId)schedule(()=>p.receive({type:'auth-ack',requestId:m.requestId,ok:true}),delay);
 }
 function page(){let handlers=new Map(),dh=new Map(),mst='0100000001',p={};
  const add=(map,n,f)=>{let a=map.get(n)||[];a.push(f);map.set(n,a)};
  const dispatch=(map,n,e)=>[...(map.get(n)||[])].forEach(f=>f(e));
  let w={addEventListener:(n,f)=>add(handlers,n,f),removeEventListener:(n,f)=>handlers.set(n,(handlers.get(n)||[]).filter(x=>x!==f)),postMessage:m=>{if(m.type==='pull')schedule(()=>p.receive({...ext,type:'state'}),delay);if(m.type==='push')schedule(()=>commit(m,p),delay);if(m.type==='mst-push')mstPush++},GdtVault:{getOwner:()=>local?.user.id},AutoTaxSharedClient:{auth:{getSession:async()=>({data:{session:local}}),setSession:async ({access_token,refresh_token})=>{let s=[A,B].find(s=>s.access_token===access_token);if(!s)throw Error('unknown fixture');local={...s,refresh_token};applies++;events('SIGNED_IN',local);return {error:null}},signOut:async()=>{signouts++;local=null;events('SIGNED_OUT',null)},onAuthStateChange:cb=>{p.authcb=cb;cb('INITIAL_SESSION',local)}}}};
  p.receive=m=>dispatch(handlers,'message',{source:w,origin,data:{source:'autotax-extension-auth-v1',...m}});
  p.w=w;p.mst=()=>mst;p.select=value=>{mst=value;dispatch(dh,'autotax-web-mst-selected',{detail:{userId:local?.user.id,mst:value}})};
  let doc={getElementById:n=>n==='mst'?{value:mst}:null,addEventListener:(n,f)=>add(dh,n,f),dispatchEvent:e=>{if(e.type==='autotax-sync-selected-mst')mst=e.detail.mst;dispatch(dh,e.type,e)}};
  vm.runInNewContext(source,{window:w,document:doc,location:{origin},localStorage:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)},Date:class extends Date{static now(){return t}},setTimeout:schedule,clearTimeout:j=>j.cancel=true,crypto:{randomUUID:()=> '12345678-1234-1234-1234-123456789012'},CustomEvent:class{constructor(type,opt){this.type=type;this.detail=opt.detail}},console});pages.push(p);return p;
 }
 for(let i=0;i<tabs;i++)page();
 async function drain(limit=3000){let steps=0;while(jobs.length&&steps<limit){jobs.sort((a,b)=>a.t-b.t||a.seq-b.seq);let j=jobs.shift();if(j.cancel)continue;t=Math.max(t,j.t);j.fn();for(let i=0;i<16;i++)await Promise.resolve();steps++}return {steps,pending:jobs.length}}
 return {pages,store,drain,state,inject:m=>broadcast({type:'state',...m}),login:s=>{local=s;events('SIGNED_IN',s);pages[0].w.AutoTaxAuthBridgeExplicitLogin(s)},extLogin:s=>{ext={state:'signed_in',session:s,syncedAt:Math.max(t,Number(store.get(AT)))+1,authSource:'extension',explicitLogin:true};state()},extLogout:()=>{ext={state:'signed_out',session:null,syncedAt:Math.max(t,Number(store.get(AT)))+1,authSource:'extension',explicitLogout:true};state()},webLogout:()=>{let ack=pages[0].w.AutoTaxAuthBridgeExplicitLogout();local=null;events('SIGNED_OUT',null);return ack},refresh:()=>events('TOKEN_REFRESHED',local),reload:i=>{pages.splice(i,1);page()},mst:m=>broadcast({type:'mst-state',...m}),stats:()=>({writes,pushes,mstPush,applies,signouts,local:local?.user.id,ext:ext.session?.user.id,time:t,extAt:ext.syncedAt})};
}
let passed=0,failed=0;async function test(n,fn){try{let r=await fn();console.log('PASS',n,JSON.stringify(r??{}));passed++}catch(e){console.log('FAIL',n,e.message);failed++}}
for(const d of [1,3,8,20]){
 await test(`baseline echo d=${d}ms`,async()=>{let f=fixture(old,d);let r=await f.drain(3000);let s=f.stats();assert(s.writes>100);return {...s,...r}});
 await test(`new Web + old Add-on model d=${d}ms`,async()=>{let f=fixture(fixed,d);let r=await f.drain();assert.equal(f.stats().writes,0);assert.equal(r.pending,0);for(let i=0;i<20;i++){f.state();f.refresh()}await f.drain();assert.equal(f.stats().writes,0);return f.stats()});
 await test(`old Web + hypothetical W2 d=${d}ms`,async()=>{let f=fixture(old,d,{idempotent:true});let r=await f.drain();assert.equal(f.stats().writes,0);assert.equal(r.pending,0);return f.stats()});
 await test(`seed / A->B / logout / relogin / F5 d=${d}ms`,async()=>{let f=fixture(fixed,d,{extSession:null,extAt:0});await f.drain();assert.equal(f.stats().ext,A.user.id);f.extLogin(B);await f.drain();assert.equal(f.stats().local,B.user.id);let previous=f.stats().writes;f.state();await f.drain();assert.equal(f.stats().writes,previous);f.extLogout();await f.drain();assert.equal(f.stats().local,undefined);assert.equal(f.stats().writes,previous);let logoutAt=f.stats().extAt;f.login(A);await f.drain();assert.equal(f.stats().ext,A.user.id);f.inject({state:'signed_out',session:null,syncedAt:logoutAt,explicitLogout:true,authSource:'extension'});await f.drain();assert.equal(f.stats().local,A.user.id);previous=f.stats().writes;f.reload(0);await f.drain();assert.equal(f.stats().writes,previous);let ack=f.webLogout();await f.drain();assert.equal(await ack,true);assert.equal(f.stats().ext,undefined);return f.stats()});
 await test(`Web explicit A->B / passive logout / stale explicit login d=${d}ms`,async()=>{let f=fixture(fixed,d);await f.drain();f.login(B);await f.drain();assert.equal(f.stats().local,B.user.id);assert.equal(f.stats().ext,B.user.id);let before=f.stats().writes;f.inject({state:'signed_out',session:null,syncedAt:f.stats().extAt+1,authSource:'extension',explicitLogout:false});f.inject({state:'signed_in',session:A,syncedAt:999,authSource:'extension',explicitLogin:true});await f.drain();assert.equal(f.stats().local,B.user.id);assert.equal(f.stats().writes,before);return f.stats()});
 await test(`rejected passive mismatch is bounded d=${d}ms`,async()=>{let f=fixture(fixed,d,{extSession:B});let r=await f.drain();assert.equal(r.pending,0);assert.equal(f.stats().local,A.user.id);assert.equal(f.stats().ext,B.user.id);assert.equal(f.stats().writes,0);assert(f.stats().pushes<=2);let before=f.stats().pushes;for(let i=0;i<20;i++)f.state();await f.drain();assert.equal(f.stats().pushes,before);return f.stats()});
 await test(`MST stale/equal cross-tab d=${d}ms`,async()=>{let f=fixture(fixed,d);await f.drain();let id=A.user.id;f.pages[0].select('0100000002');let rev=Number(f.store.get(MST+id));f.mst({userId:id,mst:'0100000001',syncedAt:rev-1});await f.drain();assert.equal(f.stats().mstPush,1);f.mst({userId:id,mst:'0100000002',syncedAt:rev});await f.drain();assert(f.pages.every(p=>p.mst()==='0100000002'));assert.equal(f.stats().mstPush,1);return f.stats()});
}
console.log(`TOTAL ${passed} PASS ${failed} FAIL; synthetic VM, actual W2 not tested`);process.exitCode=failed?1:0;
