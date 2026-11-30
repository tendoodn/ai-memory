import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {randomUUID} from 'node:crypto';
import {setImmediate as tick} from 'node:timers/promises';
// Protocol/writer and content relay tests. Actual scoped source; mock Chrome,
// storage, RPC, secure cache, no Web producer injection or browser acceptance.
const root=process.argv[2]||process.cwd();
const raw=fs.readFileSync(root+'/official/background.js','utf8');
const content=fs.readFileSync(root+'/official/web-auth-sync.js','utf8');
const start=raw.indexOf("const SESSION_STORE='autotax_license_session_v1';");
const end=raw.indexOf('// First installation must not overwrite',start);
assert(start>=0&&end>start);
const block=raw.slice(start,end);
const A='autotax_auth_sync_v1',S='autotax_license_session_v1',F='autotax_extension_explicit_logout_v12412',M='autotax_selected_mst_sync_v124g',P='autotax_p0_authority_v1';
const uid='11111111-1111-4111-8111-111111111111',other='22222222-2222-4222-8222-222222222222';
const m1='1234567890',m2='1234567891',m3='1234567892',origin='https://tracuuhoadon.top',now=1800000000000;
const session=(id=uid,t='fake-A')=>({user:{id},access_token:t,refresh_token:'refresh-'+t});
const seed=()=>({[S]:session(),[A]:{state:'signed_in',session:session(),syncedAt:now-100,source:'web'},[F]:null,[M]:{userId:uid,mst:m1,syncedAt:now-100,source:'web'}});
const clone=x=>structuredClone(x);
let serial=0;
const envelope=(authority,actionId='action-'+String(++serial).padStart(16,'0'))=>({version:1,epoch:authority.epoch,baseRevision:authority.revision,actionId});
const mst=(authority,m=m1,id=uid,p0=envelope(authority))=>({type:'autotax-web-mst-select-v1',userId:id,mst:m,syncedAt:now+100,intent:'selection',p0});
const auth=(authority,next=session(uid,'fake-B'),flags={},p0=envelope(authority))=>({type:'autotax-auth-commit-v12',state:'signed_in',session:next,syncedAt:now+200,intent:'refresh',...flags,p0});
const logout=(authority,id=uid)=>({type:'autotax-auth-commit-v12',state:'signed_out',explicitLogout:true,userId:id,syncedAt:now+300,p0:envelope(authority)});
const webSender={id:'fixture',url:origin+'/'},nativeSender={id:'fixture',url:'chrome-extension://fixture/index.html'};
function setup(initial=seed()){
 const data=clone(initial),writes=[],listeners=[],events=[],secure=[],reads=[];
 const state={clock:now,fetch:async(id,m)=>({ok:true,mst:m,password:'fixture-password'})};
 const get=async(keys)=>Object.fromEntries(keys.map(k=>[k,clone(data[k])]));
 const set=async(changes)=>{
  const changed={};for(const k of Object.keys(changes)){changed[k]={oldValue:clone(data[k]),newValue:clone(changes[k])};data[k]=clone(changes[k]);}
  writes.push(clone(changes));for(const f of events)f(changed,'local');
 };
 const runtime={id:'fixture',getURL:p=>'chrome-extension://fixture/'+p,onMessage:{addListener:f=>listeners.push(f)},sendMessage:async()=>({ok:true})};
 const chrome={runtime,storage:{local:{get,set},onChanged:{addListener:f=>events.push(f)}}};
 const ctx=vm.createContext({chrome,URL,crypto:{randomUUID},Date:class extends Date{static now(){return state.clock}},console,
  currentAutoTaxAccountId:async()=>data[F]?.at?'':data[S]?.user?.id,
  readLastWebMstCredential:async(id,m)=>{reads.push([id,m]);return state.fetch(id,m)},
  DemoSecureStorage:{setItem:async(k,v)=>{secure.push([k,v])}}});
 vm.runInContext(block+'\n;globalThis.api={commitAuthState,commitWebMst,cacheOwnedMstCredential,authority:typeof p0Snapshot==="function"?p0Snapshot:null}',ctx);
 const dispatch=(msg,sender=webSender)=>new Promise((resolve,reject)=>{
  for(const f of listeners){let used=false;const ret=f(clone(msg),sender,x=>{used=true;resolve(clone(x))});if(ret||used)return;}
  reject(Error('unhandled '+msg.type));
 });
 const authority=()=>{if(!ctx.api.authority)throw Error('missing durable P0 writer');return clone(ctx.api.authority(data))};
 const credential=(msg,sender=webSender)=>ctx.api.cacheOwnedMstCredential(msg,sender).then(clone);
 return {data,writes,secure,reads,state,chrome,events,authority,dispatch,credential};
}
const settled=async()=>{for(let i=0;i<12;i++)await tick()};
test('bootstrap snapshot read only; no secrets in authority',()=>{
 const x=setup(),a=x.authority();assert.equal(a.revision,0);assert.equal(a.active,false);assert.equal(a.ownerId,uid);assert.equal(a.mst,m1);assert.equal(x.writes.length,0);assert(!JSON.stringify(a).includes('fake-A'));
});
test('auth restart: accepted rotation, identical passive no write, stale CAS and replay rejected',async()=>{
 let x=setup();const base=x.authority(),first=auth(base);const won=await x.dispatch(first);assert.equal(won.status,'applied');assert.equal(won.authority.revision,1);
 const old=auth(base,session(uid,'old-replay'));const count=x.writes.length;
 await x.dispatch({type:'autotax-auth-commit-v12',state:'signed_in',session:session(uid,'fake-B'),syncedAt:now+299999});
 assert.equal(x.writes.length,count);
 x=setup(x.data);const reject=await x.dispatch(old);assert.equal(reject.status,'conflict');assert.equal(x.data[S].access_token,'fake-B');assert.equal(x.writes.length,0);
 const duplicate=await x.dispatch(first);assert.equal(duplicate.status,'duplicate');assert.equal(x.writes.length,0);
 const next=await x.dispatch(auth(x.authority(),session(uid,'fake-C')));assert.equal(next.status,'applied');assert.equal(next.authority.revision,2);
});
test('MST restart: same-MST action persists metadata only, old revision cannot overwrite',async()=>{
 let x=setup();const base=x.authority(),first=mst(base);const won=await x.dispatch(first);
 assert.equal(won.status,'applied');assert.equal(won.applied,false);assert.deepEqual(Object.keys(x.writes[0]),[P]);assert.equal(won.retryCredential,true);
 const stale=mst(base,m2);
 await x.dispatch({type:'autotax-web-mst-select-v1',userId:uid,mst:m1,syncedAt:now+99999,intent:'echo'});
 assert.equal(x.writes.length,1);
 x=setup(x.data);assert.equal((await x.dispatch(stale)).status,'conflict');assert.equal(x.data[M].mst,m1);assert.equal(x.writes.length,0);
 const dup=await x.dispatch(first);assert.equal(dup.status,'duplicate');assert(!dup.retryCredential);assert.equal(x.writes.length,0);
 assert.equal((await x.dispatch(mst(x.authority(),m2))).status,'applied');assert.equal(x.data[M].mst,m2);
});
test('two-tab CAS: one winner, conflict returns canonical value; no restamp',async()=>{
 const x=setup(),base=x.authority();const results=await Promise.all([x.dispatch(mst(base,m2)),x.dispatch(mst(base,m3))]);
 assert.deepEqual(results.map(z=>z.status),['applied','conflict']);assert.equal(results[1].authority.mst,m2);assert.equal(x.data[M].mst,m2);assert.equal(x.writes.length,1);
});
test('actionId reuse with different payload is conflict, duplicate never writes',async()=>{
 const x=setup(),base=x.authority(),first=mst(base,m2);assert.equal((await x.dispatch(first)).status,'applied');
 assert.equal((await x.dispatch({...first,mst:m3})).status,'conflict');assert.equal((await x.dispatch(first)).status,'duplicate');assert.equal(x.writes.length,1);
});
test('epoch rotates on explicit same-owner login, logout, account switch and ABA',async()=>{
 let x=setup();const first=await x.dispatch(mst(x.authority(),m2));const a=first.authority,stale=mst(a,m3);
 const same=await x.dispatch(auth(a,session(),{explicitLogin:true,intent:'login'}));assert.equal(same.status,'applied');assert.notEqual(same.authority.epoch,a.epoch);assert.equal(same.authority.mst,'');
 const b=await x.dispatch(auth(x.authority(),session(other,'fake-other'),{explicitLogin:true,intent:'login'}));assert.equal(b.authority.ownerId,other);
 const out=await x.dispatch(logout(b.authority,other));assert.equal(out.authority.state,'signed_out');
 const relog=await x.dispatch(auth(out.authority,session(),{explicitLogin:true,intent:'login'}));assert.equal(relog.authority.ownerId,uid);
 x=setup(x.data);assert.equal((await x.dispatch(stale)).status,'conflict');assert.equal(x.authority().mst,'');assert.equal(x.writes.length,0);
});
test('invalid owner, stale logout, invalid origin, forged sender, echo action rejected',async()=>{
 const x=setup(),a=x.authority();assert.equal((await x.dispatch(mst(a,m2,other))).status,'rejected_owner');
 assert.equal((await x.dispatch(logout(a,other))).status,'rejected_owner');
 assert.equal((await x.dispatch(auth(a,session(other,'other-token')))).status,'rejected_owner');
 assert.equal((await x.dispatch({...mst(a,m2),intent:'echo'})).status,'invalid_action');
 assert.equal((await x.dispatch(auth(a),{id:'foreign',url:origin+'/'})).ok,false);
 assert.equal((await x.dispatch(mst(a,m2),{id:'fixture',url:'https://example.invalid/'})).ok,false);assert.equal(x.writes.length,0);
});
test('passive echo and legacy mutating Web cannot downgrade after canonical activation',async()=>{
 const x=setup();await x.dispatch(mst(x.authority(),m2));const n=x.writes.length;
 const oldAuth=await x.dispatch({type:'autotax-auth-commit-v12',state:'signed_in',session:session(uid,'old-token'),syncedAt:now+299999});
 const oldMst=await x.dispatch({type:'autotax-web-mst-select-v1',userId:uid,mst:m3,syncedAt:now+299999,intent:'selection'});
 assert.equal(oldAuth.status,'upgrade_required');assert.equal(oldMst.status,'upgrade_required');assert.equal(x.writes.length,n);assert.equal(x.data[M].mst,m2);
});
test('bounded durable replay ledger, no token/password duplication',async()=>{
 const x=setup(),first=mst(x.authority(),m1);await x.dispatch(first);
 for(let i=0;i<40;i++)assert.equal((await x.dispatch(mst(x.authority(),m1))).status,'applied');
 assert.equal(x.data[P].recent.length,32);assert.equal(x.authority().revision,41);
 const data=JSON.stringify(x.data[P]);assert(!/fake-A|refresh-fake|fixture-password|access_token|refresh_token/.test(data));
 const y=setup(x.data);assert.equal((await y.dispatch(first)).status,'conflict');assert.equal(y.writes.length,0);
});
test('torn canonical metadata fails closed; no legacy reinitialization',async()=>{
 const x=setup();await x.dispatch(mst(x.authority(),m2));const d=clone(x.data);d[M].mst=m3;const y=setup(d);assert.equal(y.authority().invalid,true);
 assert.equal((await y.dispatch(mst(y.authority(),m1))).status,'invalid_authority');assert.equal(y.writes.length,0);
});
test('credential request epoch + revision guard; coalescing, failure retry, success suppression',async()=>{
 const x=setup();const first=await x.dispatch(mst(x.authority(),m2));const req=z=>({userId:uid,mst:m2,reason:'selection',p0Epoch:z.authority.epoch,p0Revision:z.authority.revision,p0ActionId:z.actionId});
 assert.equal((await x.credential({...req(first),p0Epoch:'stale'})).ok,false);
 x.state.fetch=async()=>({ok:false});assert.equal((await x.credential(req(first))).ok,false);assert.equal(x.reads.length,1);
 const retry=await x.dispatch(mst(x.authority(),m2));assert.equal(retry.retryCredential,true);
 let release;const held=new Promise(r=>release=r);x.state.fetch=async()=>held;
 const p=x.credential(req(retry));await settled();const q=x.credential(req(retry));await settled();assert.equal(x.reads.length,2);
 release({ok:true,mst:m2,password:'fixture-password'});assert.equal((await p).ok,true);assert.equal((await q).ok,true);assert.equal(x.secure.length,1);
 const done=await x.dispatch(mst(x.authority(),m2));assert.equal(done.credentialNeeded,false);
 const update=await x.credential({userId:uid,mst:m2,reason:'credential-updated',p0Epoch:done.authority.epoch});
 assert.equal(update.ok,true);assert.equal(x.reads.length,3);
});
test('credential request from old epoch rejected after logout and same-account relogin + restart',async()=>{
 let x=setup();const first=await x.dispatch(mst(x.authority(),m2));const req={userId:uid,mst:m2,reason:'selection',p0Epoch:first.authority.epoch,p0Revision:first.authority.revision,p0ActionId:first.actionId};
 const out=await x.dispatch(logout(x.authority()));const login=await x.dispatch(auth(out.authority,session(),{explicitLogin:true,intent:'login'}));
 await x.dispatch(mst(login.authority,m2));x=setup(x.data);
 assert.equal((await x.credential(req)).ok,false);assert.equal(x.reads.length,0);assert.equal(x.secure.length,0);
});
test('credential dispatch replay after restart rejected; a new explicit action can retry',async()=>{
 let x=setup();const first=await x.dispatch(mst(x.authority(),m2));
 const req=z=>({userId:uid,mst:m2,reason:'selection',p0Epoch:z.authority.epoch,p0Revision:z.authority.revision,p0ActionId:z.actionId});
 assert.equal((await x.credential(req(first))).ok,true);assert.equal(x.reads.length,1);
 x=setup(x.data);assert.equal((await x.credential(req(first))).ok,false);assert.equal(x.reads.length,0);
 const next=await x.dispatch(mst(x.authority(),m2));assert.equal(next.retryCredential,true);
 assert.equal((await x.credential(req(next))).ok,true);assert.equal(x.reads.length,1);
});
test('actual content relay forwards envelope and sends ACK; metadata-only update does not republish auth',async()=>{
 const x=setup(),posted=[],handlers={};const window={addEventListener:(n,f)=>handlers[n]=f,postMessage:m=>posted.push(clone(m))};
 const chrome={runtime:{id:'fixture',sendMessage:msg=>msg.type==='autotax-web-cache-owned-mst-password'?x.credential(msg):x.dispatch(msg)},storage:x.chrome.storage};
 const c=vm.createContext({window,document:{hidden:false,addEventListener(){}},location:{origin},chrome,console,URL});
 vm.runInContext(content,c);await settled();const state=posted.find(z=>z.type==='state');assert.equal(state.authority.epoch,x.authority().epoch);posted.length=0;
 const action=mst(state.authority,m1);handlers.message({source:window,origin,data:{...action,source:'autotax-web-auth-v1',type:'mst-push'}});await settled();
 const ack=posted.find(z=>z.type==='p0-ack');assert.equal(ack?.actionId,action.p0.actionId);assert.equal(ack?.status,'applied');assert.equal(ack.authority.revision,1);
 assert.equal(posted.filter(z=>z.type==='state').length,0);assert.equal(posted.filter(z=>z.type==='p0-authority').length,1);assert.equal(x.data[M].mst,m1);
});
test('native legacy still works for current explicit logout; durable epoch invalidates old versioned action',async()=>{
 const x=setup();const first=await x.dispatch(mst(x.authority(),m2));x.state.clock=now+1000;
 const out=await x.dispatch({type:'autotax-auth-commit-v12',state:'signed_out',explicitLogout:true,syncedAt:now+1000},nativeSender);
 assert.equal(out.applied,true);assert.equal(x.authority().state,'signed_out');assert.notEqual(x.authority().epoch,first.authority.epoch);
 const y=setup(x.data);assert.equal((await y.dispatch(mst(first.authority,m3))).status,'conflict');
});
test('GATE native unversioned stale same-owner refresh must not overwrite relogin after restart',async()=>{
 // Actual license.js legacy save stamps after awaited refresh; old and new
 // request are indistinguishable without captured epoch/base from that producer.
 let x=setup();await x.dispatch(mst(x.authority(),m1));const out=await x.dispatch(logout(x.authority()));
 await x.dispatch(auth(out.authority,session(uid,'new-login'),{explicitLogin:true,intent:'login'}));
 x=setup(x.data);x.state.clock=now+2000;
 await x.dispatch({type:'autotax-auth-commit-v12',state:'signed_in',session:session(uid,'old-native-refresh'),syncedAt:now+2000},nativeSender);
 assert.equal(x.data[S].access_token,'new-login');
});
