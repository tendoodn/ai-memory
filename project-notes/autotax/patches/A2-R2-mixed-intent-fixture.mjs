// PROPOSED contract fixture only: adds intent to posts during simulated selection.
// Old Web source bytes remain unchanged; this is NOT an implemented A1 integration.
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {setImmediate as tick} from 'node:timers/promises';
const A='autotax_auth_sync_v1', S='autotax_license_session_v1', F='autotax_extension_explicit_logout_v12412', M='autotax_selected_mst_sync_v124g';
const WA='autotax_auth_web_sync_at_v1', MA='autotax_mst_web_sync_at_v124g:';
const origin='https://tracuuhoadon.top', uid='11111111-1111-4111-8111-111111111111', other='22222222-2222-4222-8222-222222222222', mst='1234567890', mst2='1234567891';
const now=1800000000000;
const session=(id=uid,token='fake-access',refresh='fake-refresh')=>({user:{id},access_token:token,refresh_token:refresh,token_type:'bearer'});
const s=session(), s2=session(other,'fake-other','fake-other-r');
const sign=(session=s,syncedAt=now-100,explicitLogin=false)=>({state:'signed_in',session,syncedAt,explicitLogin});
const seed=()=>({[S]:s,[A]:{...sign(),source:'web'},[F]:null,[M]:{userId:uid,mst,syncedAt:now-100,source:'web'}});
const paths={main:process.env.AUTOTAX_WEB_MAIN_BRIDGE||'web-main.js',paired:process.env.AUTOTAX_WEB_PAIRED_BRIDGE||'web-paired.js'};
const roots={before:process.env.AUTOTAX_A2_BEFORE||'before',after:process.env.AUTOTAX_A2_AFTER||'after'};
function fixture(web,variant,{initial=seed(),current=s,tabs=2,webAt=now-1,mstAt=now-1}={}){
 let data=structuredClone(initial),local=current, time=now,seq=0,jobs=[],listeners=[],observers=[],pages=[];
 let stats={authWrites:0,mstWrites:0,authPush:0,mstPush:0,publish:0,mstPublish:0,credentialCalls:0,acks:0,signouts:0,setSessions:0};
 const store=new Map([[WA,String(webAt)],[MA+uid,String(mstAt)]]);
 function schedule(fn,delay=1){const j={fn,time:time+delay,seq:seq++,cancel:false};jobs.push(j);return j;}
 const D=class extends Date{static now(){return time}};
 const storage={get:async keys=>Object.fromEntries((typeof keys==='string'?[keys]:keys).map(k=>[k,structuredClone(data[k])])),set:async values=>{
  if(S in values||A in values)stats.authWrites++;if(M in values)stats.mstWrites++;
  const changes={};for(const [k,v] of Object.entries(values)){if(JSON.stringify(data[k])!==JSON.stringify(v))changes[k]={oldValue:data[k],newValue:v};data[k]=structuredClone(v)};
  if(Object.keys(changes).length)for(const f of observers)schedule(()=>f(changes,'local'));
 }};
 const runtime={id:'fixture',getURL:p=>'chrome-extension://fixture/'+p,onMessage:{addListener:f=>listeners.push(f)}};
 const bgFile=fs.readFileSync(`${roots[variant]}/official/background.js`,'utf8');
 const start=bgFile.indexOf("const SESSION_STORE='autotax_license_session_v1';"), end=bgFile.indexOf('// First installation must not overwrite',start);
 assert(start>=0&&end>start,'background scope missing');const bg=bgFile.slice(start,end);
 const b=vm.createContext({chrome:{runtime,storage:{local:storage}},URL,Date:D,console});
 vm.runInContext(bg+'\nglobalThis.commit=commitAuthState;globalThis.mst=commitWebMst;',b);
 const sendMessage=msg=>new Promise((resolve,reject)=>{if(msg.type==='autotax-web-cache-owned-mst-password'){stats.credentialCalls++;resolve({ok:false});return;} // simulated first credential attempt unavailable
  for(const f of listeners){const r=f(msg,{url:origin+'/',id:'fixture'},resolve);if(r===true||r===false)return}reject(Error('unhandled '+msg.type))});
 const source=fs.readFileSync(paths[web],'utf8'), content=fs.readFileSync(`${roots[variant]}/official/web-auth-sync.js`,'utf8');
 const signal=(event,session)=>pages.forEach(p=>p.callback?.(event,session));
 for(let i=0;i<tabs;i++){
  let handlers=new Map(),dh=new Map(),selected=mst,p={},explicitSelection=false;
  const add=(map,n,f)=>map.set(n,[...(map.get(n)||[]),f]);const dispatch=(map,n,e)=>[...(map.get(n)||[])].forEach(f=>f(e));
  const w={addEventListener:(n,f)=>add(handlers,n,f),removeEventListener:(n,f)=>handlers.set(n,(handlers.get(n)||[]).filter(x=>x!==f)),postMessage:m=>{
   if(explicitSelection&&m.source==='autotax-web-auth-v1'&&m.type==='mst-push')m={...m,intent:'selection'};
   if(m.type==='push')stats.authPush++;if(m.type==='mst-push')stats.mstPush++;if(m.type==='state')stats.publish++;if(m.type==='mst-state')stats.mstPublish++;if(m.type==='auth-ack')stats.acks++;
   schedule(()=>dispatch(handlers,'message',{source:w,origin,data:structuredClone(m)}));
  },GdtVault:{getOwner:()=>local?.user.id},AutoTaxSharedClient:{auth:{getSession:async()=>({data:{session:local}}),setSession:async ({access_token,refresh_token})=>{let v=[s,s2].find(x=>x.access_token===access_token);if(!v)throw Error('unknown fixture');local={...v,refresh_token};stats.setSessions++;signal('SIGNED_IN',local);return {error:null}},signOut:async()=>{local=null;stats.signouts++;signal('SIGNED_OUT',null)},onAuthStateChange:f=>{p.callback=f;f('INITIAL_SESSION',local)}}}};
  const doc={hidden:false,getElementById:n=>n==='mst'?{value:selected}:null,addEventListener:(n,f)=>add(dh,n,f),dispatchEvent:e=>{if(e.type==='autotax-sync-selected-mst')selected=e.detail.mst;dispatch(dh,e.type,e)}};
  const ctx={window:w,document:doc,location:{origin},localStorage:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)},Date:D,setTimeout:schedule,clearTimeout:j=>j.cancel=true,crypto:{randomUUID:()=>uid},CustomEvent:class{constructor(type,opt){this.type=type;this.detail=opt.detail}},console,chrome:{runtime:{id:'fixture',sendMessage},storage:{local:storage,onChanged:{addListener:f=>observers.push(f)}}}};
  // Separate Web and extension JS worlds, shared DOM message bus.
  vm.runInNewContext(source,ctx);vm.runInNewContext(content,ctx);
  p.w=w;p.select=value=>{selected=value;explicitSelection=true;try{doc.dispatchEvent({type:'autotax-web-mst-selected',detail:{userId:local?.user.id,mst:value}})}finally{explicitSelection=false}};pages.push(p);
 }
 async function drain(limit=3000){let steps=0;while(jobs.length&&steps<limit){jobs.sort((a,b)=>a.time-b.time||a.seq-b.seq);const j=jobs.shift();if(j.cancel)continue;time=Math.max(time,j.time);j.fn();for(let k=0;k<24;k++)await Promise.resolve();steps++}await tick();return {steps,pending:jobs.length}}
 return {drain,stats,data:()=>data,local:()=>local,commit:b.commit,mst:b.mst,pages,refresh:()=>signal('TOKEN_REFRESHED',local),login:v=>{local=v;pages[0].w.AutoTaxAuthBridgeExplicitLogin(v)},logout:()=>pages[0].w.AutoTaxAuthBridgeExplicitLogout(),pull:()=>pages.forEach(p=>p.w.postMessage({source:'autotax-web-auth-v1',type:'pull'},origin)),sendCredentialUpdated:()=>pages[0].w.postMessage({source:'autotax-web-auth-v1',type:'mst-password-updated',userId:uid,mst},origin)};
}
let pass=0,fail=0;
async function test(label,fn){try{let out=await fn();console.log('PASS',label,JSON.stringify(out));pass++}catch(e){console.log('FAIL',label,e.message);fail++}}
for(const web of ['main','paired']){
 await test(`${web} baseline reproduction`,async()=>{let f=fixture(web,'before');let d=await f.drain(3000);assert(f.stats.authWrites>0);return {...f.stats,...d}});
 await test(`${web} W2 stable / 100 callbacks / bounded`,async()=>{let f=fixture(web,'after');let d=await f.drain();assert.equal(d.pending,0);assert.equal(f.stats.authWrites,0);assert.equal(f.stats.mstWrites,0);for(let i=0;i<100;i++)f.refresh();d=await f.drain();assert.equal(d.pending,0);assert.equal(f.stats.authWrites,0);assert.equal(f.stats.mstWrites,0);return {...f.stats,...d}});
 await test(`${web} new installation seeds signed-in Web`,async()=>{let f=fixture(web,'after',{initial:{[A]:{state:'unknown',syncedAt:0}},webAt:0,mstAt:0});const d=await f.drain();assert.equal(d.pending,0);assert.equal(f.data()[S]?.user.id,uid);assert(f.stats.authWrites>=1&&f.stats.authWrites<=3);return {...f.stats,...d}});
 await test(`${web} explicit switch and logout fence`,async()=>{let f=fixture(web,'after');await f.drain();f.login(s2);let d=await f.drain();assert.equal(d.pending,0);assert.equal(f.data()[S]?.user.id,other);const ack=f.logout();d=await f.drain();assert.equal(d.pending,0);assert.equal(await ack,true);assert.equal(f.data()[S],null);const n=f.stats.authWrites;await f.commit(sign(s2,now+500),'web');assert.equal(f.stats.authWrites,n);return {...f.stats,...d}});
 await test(`${web} changed MST calls credential; reselect retries after simulated credential failure`,async()=>{let f=fixture(web,'after');await f.drain();f.pages[0].select(mst2);await f.drain();const first=f.stats.credentialCalls;assert(first>0);const writes=f.stats.mstWrites;f.pages[0].select(mst2);await f.drain();assert.equal(f.stats.mstWrites,writes);assert(f.stats.credentialCalls>first,`credential calls first=${first}, after reselect=${f.stats.credentialCalls}, writes=${f.stats.mstWrites}`);return f.stats});
 await test(`${web} separate credential updated message remains functional`,async()=>{let f=fixture(web,'after');await f.drain();let prev=f.stats.credentialCalls;f.sendCredentialUpdated();await f.drain();assert.equal(f.stats.credentialCalls,prev+1);return f.stats});
}
await test('delayed different auth revision after observed identical newer revision',async()=>{let f=fixture('paired','after',{tabs:0});await f.commit(sign(s,now-10),'web');await f.commit(sign(session(uid,'delayed-token'),now-50),'web');assert.equal(f.data()[S].access_token,s.access_token,`accepted ${f.data()[S].access_token} at ${f.data()[A].syncedAt}; no-op did not advance durable revision`);return f.stats});
await test('delayed different MST revision after observed same newer revision',async()=>{let f=fixture('paired','after',{tabs:0});await f.mst({userId:uid,mst,syncedAt:now-10});await f.mst({userId:uid,mst:mst2,syncedAt:now-50});assert.equal(f.data()[M].mst,mst,`accepted ${f.data()[M].mst} at ${f.data()[M].syncedAt}`);return f.stats});
console.log(`TOTAL ${pass} PASS ${fail} FAIL`);process.exitCode=fail?1:0;
