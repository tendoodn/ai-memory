import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import vm from 'node:vm';
import {setImmediate as tick} from 'node:timers/promises';

// Execute the real scoped background functions and real push branch with
// deterministic fake Chrome storage. No real credentials, network or timers.
const root=resolve(process.env.AUTOTAX_W2_ROOT||'.');
const bg=readFileSync(resolve(root,'official/background.js'),'utf8');
const bridge=readFileSync(resolve(root,'official/web-auth-sync.js'),'utf8');
function between(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i+a.length);assert(i>=0&&j>i,`missing source anchors: ${a}`);return s.slice(i,j);}
const auth=between(bg,"const SESSION_STORE='autotax_license_session_v1';",'// First installation must not overwrite');
const push=between(bridge," if(msg.type!=='push')return;",'\n});\nchrome.storage.onChanged');
const A='autotax_auth_sync_v1',S='autotax_license_session_v1',F='autotax_extension_explicit_logout_v12412',M='autotax_selected_mst_sync_v124g';
const uid='11111111-1111-4111-8111-111111111111',other='22222222-2222-4222-8222-222222222222';
const now=1_800_000_000_000;
const session=(id=uid,token='fake-access',refresh='fake-refresh')=>({user:{id},access_token:token,refresh_token:refresh,token_type:'bearer'});
const sign=(s=session(),at=now-100,explicitLogin=false)=>({state:'signed_in',session:s,syncedAt:at,explicitLogin});
const out=(at=now,explicitLogout=true)=>({state:'signed_out',syncedAt:at,explicitLogout,requestId:uid});
function setup(initial={}){
 const data=structuredClone(initial),stats={reads:0,writes:0,events:0,publishes:0,acks:0},listeners=[];
 const runtime={id:'fixture',onMessage:{addListener:f=>listeners.push(f)},getURL:p=>'chrome-extension://fixture/'+p};
 const ctx=vm.createContext({Date:class extends Date{static now(){return now}},URL,chrome:{runtime,storage:{local:{get:async keys=>{stats.reads++;return Object.fromEntries(keys.map(k=>[k,structuredClone(data[k])]));},set:async values=>{stats.writes++;const changed=Object.keys(values).some(k=>JSON.stringify(data[k])!==JSON.stringify(values[k]));Object.assign(data,structuredClone(values));if(changed)stats.events++;}}}},console});
 vm.runInContext(auth+'\n globalThis.commit=commitAuthState;globalThis.mst=commitWebMst;',ctx);
 const send=(msg,sender={url:'https://tracuuhoadon.top/',id:'fixture'})=>new Promise((resolve,reject)=>{for(const listener of listeners){const handled=listener(msg,sender,resolve);if(handled===true||handled===false)return;}reject(Error('not handled'));});
 const publish=async()=>{stats.publishes++};
 const bridgeContext=vm.createContext({Date:ctx.Date,chrome:{runtime:{sendMessage:send}},cleanSession:s=>s,publish,EXT_SOURCE:'fixture',origin:'https://tracuuhoadon.top',window:{postMessage:msg=>{if(msg.type==='auth-ack')stats.acks++}}});
 const onPush=vm.runInContext('(msg)=>{'+push+'\n}',bridgeContext);
 const drive=async msg=>{onPush({type:'push',...msg});await tick();await tick();};
 return {data,stats,send,drive,commit:ctx.commit,mst:ctx.mst};
}
const seed=()=>({[S]:session(),[A]:{...sign(),source:'web'},[F]:null});

// Proposed contract and explicit negative restart gates. Fake tokens only.
const mst='1234567890',mst2='1234567891';
const m=(value=mst,at=now-100,intent)=>({userId:uid,mst:value,syncedAt:at,...(intent===undefined?{}:{intent})});
const seedMst=()=>({...seed(),[M]:{...m(),source:'web'}});
test('same MST explicit selection permits one retry, duplicate is silent',async()=>{const h=setup(seedMst());const first=await h.mst(m(mst,now-10,'selection'));assert.equal(first.retryCredential,true);assert.equal(first.applied,false);assert.equal(h.stats.writes,0);const repeat=await h.mst(m(mst,now-10,'selection'));assert.equal(repeat.retryCredential,undefined);assert.equal(h.stats.writes,0);});
test('explicit new selection may retry again, legacy and declared echo never retry',async()=>{const h=setup(seedMst());assert.equal((await h.mst(m(mst,now-20,'selection'))).retryCredential,true);assert.equal((await h.mst(m(mst,now-19))).retryCredential,undefined);assert.equal((await h.mst(m(mst,now-18,'echo'))).retryCredential,undefined);assert.equal((await h.mst(m(mst,now-17,'selection'))).retryCredential,true);assert.equal(h.stats.writes,0);});
test('declared passive echo neither changes MST nor fences a genuine selection',async()=>{const h=setup(seedMst());await h.mst(m(mst2,now+100,'echo'));assert.equal(h.stats.writes,0);assert.equal((await h.mst(m(mst2,now-10,'selection'))).applied,true);assert.equal(h.stats.writes,1);});
test('unknown intent, invalid sender, owner mismatch and logout reject retry',async()=>{const h=setup(seedMst());assert.equal((await h.mst(m(mst,now-10,'other'))).ok,false);assert.equal((await h.send({type:'autotax-web-mst-select-v1',...m(mst,now-10,'selection')},{url:'https://invalid.invalid/',id:'fixture'})).ok,false);assert.equal((await h.mst({...m(mst,now-10,'selection'),userId:other})).ok,false);assert.equal(h.stats.writes,0);await h.commit(out(),'web');assert.equal((await h.mst(m(mst,now+2,'selection'))).ok,false);assert.equal(h.stats.writes,1);});
test('late auth observation rejects distinct revision without publish',async()=>{const h=setup(seed());await h.drive(sign(session(),now-10));await h.drive(sign(session(uid,'late'),now-50));assert.equal(h.stats.writes,0);assert.equal(h.stats.publishes,0);assert.equal(h.data[A].syncedAt,now-100);});
test('late same-source auth revision does not prevent next fresh token',async()=>{const h=setup(seed());await h.commit(sign(session(),now-10),'web');await h.commit(sign(session(uid,'late'),now-50),'web');await h.commit(sign(session(uid,'fresh'),now-9),'web');assert.equal(h.data[S].access_token,'fresh');assert.equal(h.stats.writes,1);});
test('passive no-op cannot veto explicit login or logout',async()=>{const h=setup(seed());await h.commit(sign(session(),now+10),'web');await h.commit(sign(session(other),now-10,true),'web');assert.equal(h.data[S].user.id,other);await h.commit(sign(session(other),now+12,true),'web');await h.commit(out(now),'web');assert.equal(h.data[S],null);assert.equal(h.stats.writes,2);});
test('same MST late revision rejected and next newer choice accepted',async()=>{const h=setup(seedMst());await h.mst(m(mst,now-10));assert.equal((await h.mst(m(mst2,now-50))).applied,false);assert.equal((await h.mst(m(mst2,now-9,'selection'))).applied,true);assert.equal(h.stats.writes,1);});
test('stale observation cannot cross account switch',async()=>{const h=setup(seedMst());await h.mst(m(mst,now+50));await h.commit(sign(session(other),now-5,true),'web');assert.equal((await h.mst({...m(mst,now+51,'selection'),userId:uid})).ok,false);assert.equal((await h.mst({...m(mst2,now+1,'selection'),userId:other})).applied,true);assert.equal(h.stats.writes,2);});
// These two acceptance gates intentionally remain FAIL until owner approves
// durable semantics or source revisions. Do not interpret them as accepted.
test('GATE: auth observed ordering survives worker restart',async()=>{const h=setup(seed());await h.commit(sign(session(),now-10),'web');const restarted=setup(h.data);await restarted.commit(sign(session(uid,'late'),now-50),'web');assert.equal(restarted.data[S].access_token,'fake-access');});
test('GATE: MST observed ordering survives worker restart',async()=>{const h=setup(seedMst());await h.mst(m(mst,now-10));const restarted=setup(h.data);await restarted.mst(m(mst2,now-50));assert.equal(restarted.data[M].mst,mst);});
