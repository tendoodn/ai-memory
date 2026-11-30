import test from 'node:test';
import assert from 'node:assert/strict';
import {setup,sess,uid,other,S,P,settle,deferred,until,clone} from './native-harness.mjs';
const K='autotax_native_logout_pending_v1';
const sent=x=>x.messages.filter(m=>m.msg.explicitLogout).map(m=>m.msg);
const begin=x=>x.messages.filter(m=>m.msg.logoutIntent?.kind==='begin');
const intercept=(p,fn)=>{const send=p.ctx.chrome.runtime.sendMessage;p.ctx.chrome.runtime.sendMessage=m=>fn(m,send)};
async function active(events='late'){const x=setup({events}),p=x.panel('old');await p.login(sess(uid,'active'));await x.flush();return {x,p}}
async function reopen(x,name='fresh'){x.restart();const p=x.panel(name);p.api.seed(null,null);await p.api.init();await settle();return p}
const retry=async(p,x)=>{const fn=p.eventsFor.get('generated:button:click');assert.equal(typeof fn,'function');fn();await until(()=>x.data[S]===null,'retry logout');await settle();await x.flush()};
test('restart and reopen preserves pending warning, no auto-send, exact retry envelope',async()=>{
 const {x,p}=await active();intercept(p,async(m,send)=>{if(m.explicitLogout)throw Error('offline');return send(m)});
 await p.api.performLogout();assert.equal(x.data[S].access_token,'active');assert.equal(p.api.session(),null);
 const record=clone(x.data[K]);assert(record);assert.deepEqual(Object.keys(record).sort(),['actionId','active','baseRevision','epoch','owner','startedAt','state','version']);
 assert.equal(record.owner,uid);assert.equal(record.epoch,x.authority().epoch);
 // The worker has not seen the lost transport, so compare the durable
 // envelope to the explicit retry, not to a fabricated auth message.
 const count=sent(x).length,writeCount=x.writes.length;const fresh=await reopen(x);
 assert.equal(sent(x).length,count);assert.equal(x.writes.length,writeCount);
 assert.equal(fresh.api.session(),null);assert.match(fresh.el('lic-login-status').textContent,/chưa lưu/);
 await retry(fresh,x);const m=sent(x).at(-1);
 assert.equal(m.p0.actionId,record.actionId);assert.equal(m.p0.baseRevision,record.baseRevision);assert.equal(m.p0.epoch,record.epoch);assert.equal(m.syncedAt,record.startedAt);
 assert.equal(x.data[K],null);assert.equal(fresh.api.session(),null);
});
test('pending same epoch across worker restart and intervening MST, only correlated conflict allows rebase',async()=>{
 const {x,p}=await active();intercept(p,async(m,send)=>{if(m.explicitLogout)throw Error('offline');return send(m)});
 await p.api.performLogout();const record=clone(x.data[K]);await x.webMst();await x.flush();
 const fresh=await reopen(x);const n=sent(x).length;assert.equal(fresh.api.session(),null);assert.equal(sent(x).length,n);
 await retry(fresh,x);const a=sent(x).slice(n);assert.equal(a.length,2);assert.equal(a[0].p0.actionId,record.actionId);
 assert.equal(a[0].p0.baseRevision,record.baseRevision);assert.notEqual(a[1].p0.actionId,record.actionId);assert.equal(a[1].p0.epoch,record.epoch);
 assert.equal(a[1].p0.baseRevision,record.baseRevision+1);assert.equal(x.data[K],null);
});
for(const owner of [uid,other])test('new login invalidates old pending record, owner '+owner,async()=>{
 const {x,p}=await active();intercept(p,async(m,send)=>{if(m.explicitLogout)throw Error('offline');return send(m)});
 await p.api.performLogout();const stale=clone(x.data[K]);const b=x.panel('new');await b.login(sess(owner,'new-login'));await x.flush();
 assert.equal(x.data[K],null);const n=sent(x).length;const fresh=await reopen(x);
 assert.equal(fresh.api.session().access_token,'new-login');assert.equal(sent(x).length,n);
 const old=await x.dispatch({type:'autotax-auth-commit-v12',state:'signed_out',explicitLogout:true,userId:stale.owner,intent:'logout',syncedAt:stale.startedAt,p0:{version:1,epoch:stale.epoch,baseRevision:stale.baseRevision,actionId:stale.actionId}});
 assert.equal(old.status,'conflict');assert.equal(x.data[S].access_token,'new-login');
});
test('two panels share pending action; one durable begin and one canonical logout',async()=>{
 const {x,p}=await active();const b=x.panel('second');const wait=deferred();
 intercept(p,async(m,send)=>{if(m.explicitLogout)await wait.promise;return send(m)});
 const first=p.api.performLogout();await until(()=>!!x.data[K],'durable pending');
 const action=clone(x.data[K]);await b.api.performLogout();wait.resolve();await first;await x.flush();
 assert.equal(x.data[S],null);assert.equal(x.data[K],null);assert.equal(x.writes.filter(w=>w[K]?.state==='pending').length,1);
 assert(sent(x).every(m=>m.p0.actionId===action.actionId));
 assert.equal(x.writes.filter(w=>w[S]===null).length,1);
});
test('worker restart after durable begin but lost begin ACK: fresh panel can retry exact stored action',async()=>{
 const {x,p}=await active();const hold=deferred();let intercepted=false;
 intercept(p,async(m,send)=>{const r=await send(m);if(m.logoutIntent?.kind==='begin'&&!intercepted){intercepted=true;await hold.promise;throw Error('begin ACK lost')}return r});
 const old=p.api.performLogout();await until(()=>!!x.data[K],'begin persisted');
 const record=clone(x.data[K]);const fresh=await reopen(x);assert.equal(fresh.api.session(),null);assert.equal(sent(x).length,0);
 await retry(fresh,x);hold.resolve();await old;assert.equal(sent(x).length,1);assert.equal(sent(x)[0].p0.actionId,record.actionId);
});
test('durable persistence failure stops logout write, keeps explicit warning, retry can persist then commit',async()=>{
 const {x,p}=await active();const set=p.ctx.chrome.storage.local.set;let fail=true;
 p.ctx.chrome.storage.local.set=async obj=>{if(fail&&obj[K]?.state==='pending')throw Error('disk unavailable');return set(obj)};
 await p.api.performLogout();assert.equal(x.data[S].access_token,'active');assert.equal(x.data[K],undefined);assert.equal(sent(x).length,0);
 assert.match(p.el('lic-login-status').textContent,/Chưa lưu được yêu cầu chờ/);assert.equal(p.api.session(),null);
 fail=false;await retry(p,x);assert.equal(x.data[K],null);
});
test('native authority persistence operations reject Web sender and stale epoch',async()=>{
 const {x}=await active();const q=x.authority(),op={kind:'begin',owner:q.ownerId,epoch:q.epoch,active:q.active,baseRevision:q.revision,actionId:'valid_action_id_0001',startedAt:1800000000000};
 const bad=await x.dispatch({type:'autotax-p0-native-authority-v1',logoutIntent:op},{id:'fixture',url:'https://tracuuhoadon.top/'});
 assert.equal(bad.ok,false);assert.equal(x.data[K],undefined);
 const badEpoch=await x.dispatch({type:'autotax-p0-native-authority-v1',logoutIntent:{...op,epoch:'stale'}});
 assert.equal(badEpoch.intentStatus,'conflict');assert.equal(x.data[K],undefined);
});
