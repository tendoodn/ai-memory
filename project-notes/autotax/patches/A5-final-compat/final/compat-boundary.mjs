import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {setImmediate as tick} from 'node:timers/promises';
import {randomUUID} from 'node:crypto';
// Actual R3 bridge + vault, actual query-controls choose() excerpt, actual A2 R2
// content and worker auth/MST region. DOM/Chrome/IndexedDB/RPC and credentials
// are synthetic. No intent injection: only actual vault code creates intent.
const [webRoot,taxRoot,queryPath]=process.argv.slice(2);
const bridge=fs.readFileSync(`${webRoot}/docs/auth-extension-bridge.js`,'utf8'),vault=fs.readFileSync(`${webRoot}/docs/web/vault.js`,'utf8'),content=fs.readFileSync(`${taxRoot}/official/web-auth-sync.js`,'utf8'),bgFile=fs.readFileSync(`${taxRoot}/official/background.js`,'utf8'),query=fs.readFileSync(queryPath,'utf8');
function between(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i+a.length);assert(i>=0&&j>i);return s.slice(i,j)}
const bg=between(bgFile,"const SESSION_STORE='autotax_license_session_v1';",'// First installation must not overwrite');
const route=between(bgFile,"  if(msg?.type==='autotax-web-cache-owned-mst-password'){","  if(msg?.type==='autotax-web-read-addon-mst-password'){");
const choose=between(query,'function choose(mst){','function openEdit(');
const P0='autotax_p0_authority_v1';
const AUTH='autotax_auth_sync_v1',SESSION='autotax_license_session_v1',FENCE='autotax_extension_explicit_logout_v12412',MST='autotax_selected_mst_sync_v124g',WA='autotax_auth_web_sync_at_v1',MA='autotax_mst_web_sync_at_v124g:',MR='autotax_mst_web_sync_record_r3:';
const origin='https://tracuuhoadon.top',uid='11111111-1111-4111-8111-111111111111',other='22222222-2222-4222-8222-222222222222',m1='1234567890',m2='1234567891',m3='1234567892',now=1800000000000;
const s={user:{id:uid},access_token:'fixture-A',refresh_token:'fixture-RA'},s2={user:{id:other},access_token:'fixture-B',refresh_token:'fixture-RB'};
const seed=()=>({[SESSION]:s,[AUTH]:{state:'signed_in',session:s,syncedAt:now-100,source:'web'},[FENCE]:null,[MST]:{userId:uid,mst:m1,syncedAt:now-100,source:'web'}});
function fixture({initial=seed(),current=s,tabs=2,dropFirst=0,dropAck=0,credentialMode="failure",holdSave=false,webSource=bridge}={}){
 let data=structuredClone(initial),local=current,time=now,seq=0,jobs=[],listeners=[],observers=[],pages=[],posts=[],drops=dropFirst;
 const store=new Map([[WA,String(now-1)],[MA+uid,String(now-100)]]),db=new Map([['keys:account:'+uid,'fake-key'],['keys:account:'+other,'fake-key']]);
 const stats={authWrites:0,mstWrites:0,authorityWrites:0,credentialCalls:0,acks:0,dropped:0,droppedAck:0,webWrites:0};
 const heldSaves=[];
 const heldCredentials=[];
 stats.credentialReads=0;stats.credentialWrites=0;stats.ready=0;
 const read=async(uid,mst)=>{
  stats.credentialReads++;
  if(credentialMode==='hold')return new Promise(resolve=>heldCredentials.push(ok=>resolve(ok?{ok:true,mst,password:'fixture-password'}:{ok:false})));
  return credentialMode==='success'?{ok:true,mst,password:'fixture-password'}:{ok:false};
 };
 const schedule=(fn,d=1)=>{let j={fn,t:time+d,seq:seq++,cancel:false};jobs.push(j);return j};
 const DateMock=class extends Date{static now(){return time}};
 const storage={get:async keys=>Object.fromEntries((typeof keys==='string'?[keys]:keys).map(k=>[k,structuredClone(data[k])])),set:async values=>{if(SESSION in values||AUTH in values)stats.authWrites++;if(MST in values)stats.mstWrites++;if(P0 in values)stats.authorityWrites++;const changes={};for(const [k,v] of Object.entries(values)){if(JSON.stringify(data[k])!==JSON.stringify(v))changes[k]={oldValue:data[k],newValue:v};data[k]=structuredClone(v)};if(Object.keys(changes).length)for(const f of observers)schedule(()=>f(changes,'local'));}};
 const runtime={id:'fixture',getURL:p=>'chrome-extension://fixture/'+p,onMessage:{addListener:f=>listeners.push(f)},sendMessage:async msg=>{if(msg.type==='autotax-owned-mst-password-ready')stats.ready++;return {ok:true}}};
 let ctx;function startWorker(){listeners=[];ctx=vm.createContext({chrome:{runtime,storage:{local:storage}},URL,Date:DateMock,console,crypto:{randomUUID},
 readLastWebMstCredential:read,currentAutoTaxAccountId:async()=>data[FENCE]?.at?'':data[SESSION]?.user?.id||'',
 DemoSecureStorage:{setItem:async(key,value)=>{assert.equal(value,'fixture-password');stats.credentialWrites++;}}});
 vm.runInContext(bg+'\nglobalThis.commit=commitAuthState;globalThis.mst=commitWebMst;\nglobalThis.cacheRoute=(msg,sender,reply)=>{'+route+'};',ctx);}
 startWorker();
 const sendMessage=msg=>new Promise((resolve,reject)=>{if(msg.type==='autotax-web-cache-owned-mst-password'){stats.credentialCalls++;ctx.cacheRoute(msg,{url:origin+'/',id:'fixture'},resolve);return}if(msg.type==='autotax-web-read-addon-mst-password'){resolve({ok:false});return}for(const f of listeners){const r=f(msg,{url:origin+'/',id:'fixture'},resolve);if(r===true||r===false)return}reject(Error('unhandled '+msg.type))});
 const signal=(event,session)=>pages.forEach(p=>p.callback?.(event,session));
 const indexedDB={open(){const req={};queueMicrotask(()=>{req.result={transaction(){const tx={objectStore:name=>({get:key=>{const r={};queueMicrotask(()=>{r.result=db.get(name+':'+key);r.onsuccess?.()});return r},put:(v,key)=>{db.set(name+':'+key,v);queueMicrotask(()=>tx.oncomplete?.())},delete:key=>{db.delete(name+':'+key);queueMicrotask(()=>tx.oncomplete?.())}})};return tx}};req.onsuccess?.()});return req}};
 function page(){const p={},wh=new Map(),dh=new Map(),elements=new Map();
  const add=(m,n,f)=>m.set(n,[...(m.get(n)||[]),f]);const dispatch=(m,n,e)=>[...(m.get(n)||[])].forEach(f=>f(e));
  const el=id=>{if(!elements.has(id)){const h=new Map();elements.set(id,{value:'',textContent:'',open:id==='atMstList',classList:{remove(){},toggle(){}},replaceChildren(){},add(){},close(){this.open=false},addEventListener:(n,f)=>add(h,n,f),dispatchEvent:e=>dispatch(h,e.type,e)})}return elements.get(id)};
  el('mst').value=m1;el('mstFree').value=m1;
  const doc={readyState:'complete',hidden:false,getElementById:el,addEventListener:(n,f)=>add(dh,n,f),dispatchEvent:e=>dispatch(dh,e.type,e)};
  const w={addEventListener:(n,f)=>add(wh,n,f),removeEventListener:(n,f)=>wh.set(n,(wh.get(n)||[]).filter(x=>x!==f)),postMessage:m=>{posts.push(structuredClone(m));if(m.source==='autotax-web-auth-v1'&&m.type==='push'&&drops>0){drops--;stats.dropped++;return}if(m.type==='p0-ack'&&dropAck>0){dropAck--;stats.droppedAck++;return}if(m.type==='auth-ack'||m.type==='p0-ack')stats.acks++;schedule(()=>dispatch(wh,'message',{source:w,origin,data:structuredClone(m)}))},AutoTaxSharedMstVault:{get:async()=> 'fixture-password',save:async()=>{},importLocal:async()=>{}},AutoTaxSharedClient:{rpc:async()=>({error:null}),auth:{getSession:async()=>({data:{session:local}}),setSession:async({access_token,refresh_token})=>{const v=[s,s2].find(x=>x.access_token===access_token)||{user:{id:access_token==='fixture-B'?other:uid},access_token};local={...v,refresh_token};signal('SIGNED_IN',local);return {error:null}},signOut:async()=>{local=null;signal('SIGNED_OUT',null)},onAuthStateChange:f=>{p.callback=f;f('INITIAL_SESSION',local)}}}};
  const localStorage={getItem:k=>store.get(k)??null,setItem:(k,v)=>{stats.webWrites++;store.set(k,String(v))},removeItem:k=>store.delete(k)};
  const crypto={randomUUID,getRandomValues:a=>a.fill(7),subtle:{encrypt:async()=>{if(holdSave)await new Promise(resolve=>heldSaves.push(resolve));return new Uint8Array([1,2,3]).buffer},decrypt:async()=>new TextEncoder().encode('fixture-password').buffer}};
  const environment={window:w,document:doc,location:{origin},localStorage,Date:DateMock,setTimeout:schedule,clearTimeout:j=>j.cancel=true,crypto,TextEncoder,TextDecoder,Uint8Array,indexedDB,Option:class{},Event:class{constructor(type,opts){this.type=type;this.isTrusted=false;this.bubbles=opts?.bubbles}},CustomEvent:class{constructor(type,opts){this.type=type;this.detail=opts?.detail}},queueMicrotask,console,chrome:{runtime:{id:'fixture',sendMessage},storage:{local:storage,onChanged:{addListener:f=>observers.push(f)}}}};
  vm.runInNewContext(webSource,environment);vm.runInNewContext(content,environment);vm.runInNewContext(vault,environment);
  // Evaluate the exact production choose() handler, not a synthetic intent field.
  const chooseCtx={window:w,document:doc,Event:environment.Event,$:el,working:false,locked:()=>false,active:()=>el('mstFree').value,profiles:()=>w.GdtVault.getProfiles(),refresh:()=>{}};vm.runInNewContext(choose+'\nglobalThis.choose=choose;',chooseCtx);
  p.w=w;p.ready=(id=local?.user.id)=>doc.dispatchEvent({type:'autotax-web-user-ready',detail:{userId:id}});p.setOwner=(id,rows=[m1,m2,m3])=>w.GdtVault.setUser(id,rows,'invoice');p.selected=()=>el('mstFree').value;p.passive=value=>{el('mst').value=value;el('mst').dispatchEvent(new environment.Event('change',{bubbles:true}))};
  p.use=(mst,{trusted=true,wrongButton=false}={})=>{el('atMstList').open=true;const row={firstElementChild:{textContent:mst}};const button={disabled:false,textContent:wrongButton?'Sửa':'Dùng MST này',closest:s=>s==='.at-mst-row'?row:null};const target={closest:s=>s==='#atMstRows .at-mst-actions > button:first-child'?button:null};doc.dispatchEvent({type:'click',isTrusted:trusted,target});chooseCtx.choose(mst)};
  p.inject=m=>w.postMessage({source:'autotax-extension-auth-v1',...m});p.replay=m=>w.postMessage(m);p.save=(mst=m1)=>w.GdtVault.saveAfterLogin(mst,'fixture-password');pages.push(p);return p;
 }
 for(let i=0;i<tabs;i++)page();
 async function drain(limit=3000){let steps=0;for(let i=0;i<24;i++)await Promise.resolve();while(jobs.length&&steps<limit){jobs.sort((a,b)=>a.t-b.t||a.seq-b.seq);let j=jobs.shift();if(j.cancel)continue;time=Math.max(time,j.t);j.fn();for(let k=0;k<32;k++)await Promise.resolve();steps++}await tick();assert.equal(jobs.length,0,'queue did not settle')}
 const count=type=>posts.filter(m=>m.source==='autotax-web-auth-v1'&&m.type===type).length;
 return {pages,stats,store,posts,data:()=>data,local:()=>local,drain,count,restart:startWorker,releaseSaves:()=>heldSaves.splice(0).forEach(resolve=>resolve()),heldSaves,releaseCredentials:(ok=false)=>heldCredentials.splice(0).forEach(resolve=>resolve(ok)),sendMessage,init:async()=>{for(const p of pages)await p.setOwner(local?.user.id);await drain()},inject:m=>pages.forEach(p=>p.inject(m)),refresh:(v=local)=>{local=v;signal('TOKEN_REFRESHED',local)},login:v=>{local=v;signal('SIGNED_IN',local);pages[0].w.AutoTaxAuthBridgeExplicitLogin(v)},logout:()=>pages[0].w.AutoTaxAuthBridgeExplicitLogout()};
}
let pass=0,fail=0;async function test(name,fn){try{let r=await fn();pass++;console.log('PASS',name,JSON.stringify(r??{}))}catch(e){fail++;console.log('FAIL',name,e.stack)}}
const actions=f=>f.posts.filter(m=>m.source==='autotax-web-auth-v1'&&m.p0);
const selection=f=>actions(f).filter(m=>m.type==='mst-push');
const canonical=f=>f.data()[P0];

const legacyWeb=fs.readFileSync(`${taxRoot}/docs/auth-extension-bridge.js`,'utf8');
await test('new Web explicit logout and concurrent MST CAS must complete same-epoch logout',async()=>{
 const f=fixture();await f.init();f.pages[0].use(m2);await f.drain();const old=canonical(f);f.pages[1].use(m3);const done=f.logout();await f.drain();const ack=await done;console.log('OBS',JSON.stringify({ack,workerState:canonical(f).state,workerEpoch:canonical(f).epoch,sameEpoch:old.epoch===canonical(f).epoch,localSignedIn:!!f.local(),statuses:f.posts.filter(m=>m.type==='p0-ack').map(m=>m.status)}));assert.equal(ack,true);assert.equal(canonical(f).state,'signed_out');assert.equal(f.local(),null);
});
await test('old bundled Web explicit login before canonical activation after legitimate logout',async()=>{
 const f=fixture({webSource:legacyWeb,tabs:1});await f.init();const ack=f.logout();await f.drain();await ack;assert.equal(f.data()[SESSION],null);f.login(s2);await f.drain();console.log('OBS legacy-login',JSON.stringify({state:f.data()[AUTH]?.state,authority:canonical(f)?.revision,owner:f.data()[SESSION]?.user?.id,frames:f.posts.filter(m=>m.source==='autotax-web-auth-v1'&&m.type==='push').map(m=>({state:m.state,explicitLogin:m.explicitLogin,explicitLogout:m.explicitLogout,at:m.syncedAt}))}));assert.equal(f.data()[SESSION]?.user.id,other);
});
await test('new Web + worker refuses stale legacy login after canonical activation and restart',async()=>{
 const f=fixture();await f.init();f.pages[0].use(m2);await f.drain();const before=canonical(f);f.restart();const stale={source:'autotax-web-auth-v1',type:'push',state:'signed_in',session:s2,syncedAt:now+2000,explicitLogin:true};f.pages[0].replay(stale);await f.drain();assert.equal(canonical(f).revision,before.revision);assert.equal(f.data()[SESSION].user.id,uid);
});
console.log(`COMPAT ${pass} PASS ${fail} FAIL`);process.exitCode=fail?1:0;
