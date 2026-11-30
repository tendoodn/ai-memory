import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {randomUUID} from 'node:crypto';
import {setTimeout as sleep} from 'node:timers/promises';
const webRoot=process.env.WEB_ROOT||'/tmp/a5r/web-final';
const taxRoot=process.env.AUTOTAX_NATIVE_ROOT||'/tmp/a5r/tax-draft';
process.env.AUTOTAX_NATIVE_ROOT=taxRoot;
const original=fs.readFileSync(taxRoot+'/tests/p0/native-harness.mjs','utf8');
const marker='return {get data(){return data},writes,messages';
assert.equal(original.split(marker).length,2);
const adapter=new URL('./native-harness-bridge-adapter.mjs',import.meta.url);
fs.writeFileSync(adapter,original.replace(marker,'return {storage,get data(){return data},writes,messages'));
const {setup,sess,uid,other,S,settle,until}=await import(adapter.href);
const bridge=fs.readFileSync(webRoot+'/docs/auth-extension-bridge.js','utf8');
const relay=fs.readFileSync(taxRoot+'/official/web-auth-sync.js','utf8');
const origin='https://tracuuhoadon.top',copy=structuredClone;
function bus(){const h=new Map();return {on:(n,f)=>h.set(n,[...(h.get(n)||[]),f]),off:(n,f)=>h.set(n,(h.get(n)||[]).filter(x=>x!==f)),emit:(n,e)=>{for(const f of [...(h.get(n)||[])])f(e)}}}
function page(h,{current=null,candidate=sess(uid,'web-candidate'),connected=true,seen=false,hold=false}={}){
 let local=copy(current),cb,sets=0,outs=0;const held=[],posts=[],opts=[],store=new Map(seen?[['autotax_web_peer_seen_v1','1']]:[]),wbus=bus(),dbus=bus();
 const auth={getSession:async()=>({data:{session:copy(local)},error:null}),setSession:async arg=>{const chosen=[candidate,h.data[S],local].find(x=>x?.access_token===arg.access_token);assert(chosen);local=copy(chosen);sets++;cb?.('SIGNED_IN',copy(local));return {data:{session:copy(local)},error:null}},signOut:async()=>{local=null;outs++;cb?.('SIGNED_OUT',null);return {error:null}},onAuthStateChange:f=>{cb=f;f('INITIAL_SESSION',copy(local))}};
 const document={getElementById:()=>null,addEventListener:dbus.on,dispatchEvent:e=>dbus.emit(e.type,e),hidden:false};
 const w={AutoTaxSharedClient:{auth},supabase:{createClient:(_u,_k,o)=>{opts.push(copy(o));return {auth:{}}}},addEventListener:wbus.on,removeEventListener:wbus.off,postMessage:m=>{
  posts.push(copy(m));if(hold&&m.type==='p0-ack'){held.push(copy(m));return}setImmediate(()=>wbus.emit('message',{source:w,origin,data:copy(m)}))}};
 const localStorage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)};
 const context={window:w,document,localStorage,location:{origin},crypto:{randomUUID},Date,setTimeout,clearTimeout,console,CustomEvent:class{constructor(t,o){this.type=t;this.detail=o?.detail}},chrome:{runtime:{id:'fixture',sendMessage:m=>h.dispatch(m,{url:origin+'/',id:'fixture'})},storage:h.storage}};
 vm.runInNewContext(bridge,context);if(connected)vm.runInNewContext(relay,context);
 return {w,local:()=>local,sets:()=>sets,outs:()=>outs,posts,opts,held,
 release(){hold=false;for(const m of held.splice(0))w.postMessage(m)},
 async login(s=candidate){w.__autotaxLoginBusy=true;let ticket;try{ticket=await w.AutoTaxAuthBridgeBeginLogin();return await w.AutoTaxAuthBridgeExplicitLogin(s,ticket)}finally{w.AutoTaxAuthBridgeCancelLogin(ticket);w.__autotaxLoginBusy=false}}};
}
async function ready(){await settle();await sleep(15);await settle()}
async function active(){const h=setup({initial:sess()});const p=h.panel('canonical');await p.login(sess(uid,'canonical'));assert.equal(h.authority().active,true);return {h,p}}
test('real worker and relay: Web local commit waits for correlated login ACK',async()=>{
 const h=setup({initial:null}),w=page(h,{hold:true});await ready();
 const action=w.login();await until(()=>w.held.length,'ACK received by relay');
 assert.equal(w.local(),null);assert.equal(w.sets(),0);assert.equal(h.data[S].user.id,uid);
 w.release();await action;assert.equal(w.local().user.id,uid);assert.equal(w.opts[0].auth.persistSession,false);
});
test('real native logout propagates to Web and same owner Web relogin reaches worker',async()=>{
 const {h,p}=await active(),w=page(h,{current:h.data[S]});await ready();
 await p.api.performLogout();await ready();assert.equal(h.authority().state,'signed_out');assert.equal(w.local(),null);
 await w.login();await ready();assert.equal(h.data[S]?.user.id,uid);assert.equal(w.local()?.user.id,uid);
});
test('different Web owner rejected before worker and local writes',async()=>{
 const {h}=await active(),w=page(h,{current:h.data[S],candidate:sess(other,'other-owner')});await ready();const n=h.writes.length;
 await assert.rejects(w.login(),/tài khoản khác/);assert.equal(w.local().user.id,uid);assert.equal(h.data[S].user.id,uid);assert.equal(h.writes.length,n);
});
test('real native login of B cannot replace Web A',async()=>{
 const h=setup({initial:null}),w=page(h);await ready();await w.login();
 const p=h.panel('conflict');await p.login(sess(other,'native-conflict'));await ready();
 assert.equal(h.data[S]?.user.id,uid);assert.equal(w.local()?.user.id,uid);
});
test('known disconnected peer fails closed; unobserved standalone stays usable',async()=>{
 const h=setup({initial:null}),w=page(h,{connected:false,seen:true});
 await assert.rejects(w.login(),/Chưa xác nhận/);assert.equal(w.sets(),0);
 const s=page(h,{connected:false});await s.login();assert.equal(s.local().user.id,uid);assert.equal(h.data[S],undefined);
});
test('Web logout ACK from real worker preserves confirmation',async()=>{
 const {h}=await active(),w=page(h,{current:h.data[S]});await ready();
 assert.equal(await w.w.AutoTaxAuthBridgeExplicitLogout(),true);await ready();assert.equal(h.authority().state,'signed_out');assert.equal(w.local(),null);
});
