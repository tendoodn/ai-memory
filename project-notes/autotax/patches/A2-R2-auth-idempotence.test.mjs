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

test('first Web seed writes once from unknown',async()=>{const h=setup({[A]:{state:'unknown',syncedAt:0}});await h.drive(sign());assert.equal(h.stats.writes,1);assert.equal(h.data[S].user.id,uid);assert.equal(h.stats.publishes,1);});
test('100 identical auth pushes with advancing timestamps cause zero writes and direct publishes',async t=>{const h=setup(seed());for(let i=0;i<100;i++)await h.drive(sign(session(),now-99+i));t.diagnostic(JSON.stringify(h.stats));assert.equal(h.stats.reads,100);assert.equal(h.stats.writes,0);assert.equal(h.stats.events,0);assert.equal(h.stats.publishes,0);assert.equal(h.data[A].syncedAt,now-100);});
test('identical stale push is silent',async()=>{const h=setup(seed());await h.drive(sign(session(),now-101));assert.equal(h.stats.writes,0);assert.equal(h.stats.publishes,0);});
test('same token echo from extension retains persisted source',async()=>{const h=setup(seed());await h.commit(sign(session(),now-1),'extension');assert.equal(h.stats.writes,0);assert.equal(h.data[A].source,'web');});
test('changed refresh token writes, preserving extension-refresh source',async()=>{const h=setup(seed());await h.commit(sign(session(uid,'fake-access','fake-new-refresh'),now-1),'extension');assert.equal(h.stats.writes,1);assert.equal(h.data[A].source,'extension-refresh');assert.equal(h.data[S].refresh_token,'fake-new-refresh');});
test('changed access token writes',async()=>{const h=setup(seed());await h.drive(sign(session(uid,'fake-new-access'),now-1));assert.equal(h.stats.writes,1);});
test('explicit login flag change writes, identical subsequent flag is silent',async()=>{const h=setup(seed());await h.drive(sign(session(),now-2,true));await h.drive(sign(session(),now-1,true));assert.equal(h.stats.writes,1);assert.equal(h.stats.publishes,1);assert.equal(h.data[A].explicitLogin,true);});
test('inconsistent persisted copies are repaired, not deduplicated',async()=>{const d=seed();d[S]=session(uid,'different');const h=setup(d);await h.drive(sign(session(),now-1));assert.equal(h.stats.writes,1);assert.equal(h.data[S].access_token,'fake-access');});
test('implicit account switch remains blocked; explicit switch allowed',async()=>{const h=setup(seed());await h.commit(sign(session(other),now-2),'web');assert.equal(h.stats.writes,0);await h.commit(sign(session(other),now-1,true),'web');assert.equal(h.data[S].user.id,other);assert.equal(h.stats.writes,1);});
test('logout commits once, duplicate logout only acknowledges',async()=>{const h=setup(seed());await h.drive(out());await h.drive(out(now+1));assert.equal(h.stats.writes,1);assert.equal(h.stats.publishes,1);assert.equal(h.stats.acks,2);assert.equal(h.data[A].state,'signed_out');assert.equal(h.data[F].at,now);});
test('logout fence blocks implicit or stale explicit login and allows new explicit login',async()=>{const h=setup(seed());await h.commit(out(),'web');await h.commit(sign(session(),now+1),'web');await h.commit(sign(session(),now,true),'web');assert.equal(h.stats.writes,1);await h.commit(sign(session(),now+2,true),'web');assert.equal(h.stats.writes,2);assert.equal(h.data[F],null);});
test('old distinct revision remains rejected',async()=>{const h=setup(seed());await h.commit(sign(session(uid,'different'),now-101),'web');assert.equal(h.stats.writes,0);});
test('queue serializes concurrent auth and MST commits',async()=>{const h=setup(seed());const m={userId:uid,mst:'1234567890',syncedAt:now-2};await Promise.all([h.commit(out(),'web'),h.mst(m)]);assert.equal(h.stats.writes,1);assert.equal(h.data[M],undefined);});
test('identical MST with later timestamp is a no-op; changed MST writes',async()=>{const h=setup(seed());const m={userId:uid,mst:'1234567890',syncedAt:now-3};await h.mst(m);await h.mst({...m,syncedAt:now-2});assert.equal(h.stats.writes,1);await h.mst({...m,mst:'1234567891',syncedAt:now-1});assert.equal(h.stats.writes,2);assert.equal(h.data[M].mst,'1234567891');});
test('wrong MST account and invalid origin remain rejected',async()=>{const h=setup(seed());const r=await h.mst({userId:other,mst:'1234567890',syncedAt:now-1});assert.equal(r.ok,false);const s=await h.send({type:'autotax-auth-commit-v12',...sign()},{url:'https://invalid.invalid/',id:'fixture'});assert.equal(s.ok,false);assert.equal(h.stats.writes,0);});
