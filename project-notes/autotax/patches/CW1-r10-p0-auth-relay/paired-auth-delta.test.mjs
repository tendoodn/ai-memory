import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {randomUUID} from 'node:crypto';
import {setTimeout as sleep} from 'node:timers/promises';
import {pathToFileURL} from 'node:url';
const root=process.env.WEB_ROOT||'/tmp/a5r/web-draft',tax=process.env.AUTOTAX_NATIVE_ROOT||'/tmp/a5r/tax-draft';
process.env.AUTOTAX_NATIVE_ROOT=tax;
const nativeOriginal=fs.readFileSync(tax+'/tests/p0/native-harness.mjs','utf8');
const oldReturn='return {get data(){return data},writes,messages';
assert.equal(nativeOriginal.split(oldReturn).length,2);
const adapter=nativeOriginal.replace(oldReturn,'return {storage,get data(){return data},writes,messages');
const adapterPath=new URL('./native-harness-adapter.mjs',import.meta.url);
fs.writeFileSync(adapterPath,adapter);
const {setup,uid,other,S,A,F,P,sess,settle,until,deferred,now}=await import(adapterPath.href);
const origin='https://tracuuhoadon.top';
const bridge=fs.readFileSync(root+'/docs/auth-extension-bridge.js','utf8');
const relay=fs.readFileSync(process.env.P0_RELAY||tax+'/official/web-auth-sync.js','utf8');
const clone=x=>structuredClone(x);
function between(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i+a.length);assert(i>=0&&j>i,a);return s.slice(i,j)}
function eventBus(){const m=new Map();return {on:(n,f)=>m.set(n,[...(m.get(n)||[]),f]),off:(n,f)=>m.set(n,(m.get(n)||[]).filter(x=>x!==f)),emit:(n,e)=>{for(const f of [...(m.get(n)||[])])f(e)}}}
function web(h,{current=null,want=sess(uid,'web-login'),connected=true,store=new Map(),dropAck=0,holdAck=false}={}){
 let local=clone(current),candidate=clone(want),callback,held=[],stageOpts=[],posts=[],navigations=[],emails=[],messages=[],localSets=0,localOuts=0,authGate=null;
 const wh=eventBus(),dh=eventBus(),elements=new Map(),listeners=new Map();
 function el(id){if(!elements.has(id))elements.set(id,{value:'',textContent:'',hidden:false,disabled:false,addEventListener:(n,f)=>listeners.set(id+':'+n,f),classList:{toggle(){},remove(){}}});return elements.get(id)}
 function authEvent(n,s){callback?.(n,clone(s))}
 const client={auth:{getSession:async()=>({data:{session:clone(local)},error:null}),
  setSession:async({access_token,refresh_token})=>{const s=[candidate,h.data[S],local].find(x=>x?.access_token===access_token);assert(s,'fixture token');local={...clone(s),refresh_token};localSets++;authEvent('SIGNED_IN',local);return {data:{session:clone(local)},error:null}},
  signInWithPassword:async()=>{await authGate?.promise;local=clone(candidate);localSets++;authEvent('SIGNED_IN',local);return {data:{session:clone(local)},error:null}},
  signOut:async()=>{local=null;localOuts++;authEvent('SIGNED_OUT',null);return {error:null}},
  onAuthStateChange:f=>{callback=f;f('INITIAL_SESSION',clone(local))}}};
 const doc={getElementById:el,hidden:false,addEventListener:dh.on,dispatchEvent:e=>dh.emit(e.type,e)};
 const stage=(_url,_key,opts)=>{stageOpts.push(clone(opts));return {auth:{
  signInWithPassword:async()=>{await authGate?.promise;return {data:{session:clone(candidate)},error:null}},
  setSession:async()=>{await authGate?.promise;return {data:{session:clone(candidate)},error:null}},
  verifyOtp:async()=>{await authGate?.promise;return {data:{session:clone(candidate)},error:null}}}}};
 const w={AutoTaxSharedClient:client,supabase:{createClient:stage},AutoTaxSharedMstVault:{unlockForLogin:async()=>{}},addEventListener:wh.on,removeEventListener:wh.off,postMessage:m=>{
  posts.push(clone(m));
  if(m.type==='p0-ack'&&dropAck>0){dropAck--;return}
  if(m.type==='p0-ack'&&holdAck){held.push(clone(m));return}
  setImmediate(()=>wh.emit('message',{source:w,origin,data:clone(m)}))
 }};
 const ls={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)};
 const runtime={id:'fixture',sendMessage:msg=>msg.type==='autotax-auth-commit-v12'?h.dispatch(msg,{id:'fixture',url:origin+'/signin/'}):Promise.resolve({ok:false})};
 const ctx={window:w,document:doc,localStorage:ls,location:{origin},crypto:{randomUUID},console,Date,setTimeout,clearTimeout,CustomEvent:class{constructor(type,x){this.type=type;this.detail=x?.detail}},chrome:{runtime,storage:h.storage}};
 vm.runInNewContext(bridge,ctx,{filename:'actual Web bridge'});
 if(connected)vm.runInNewContext(relay,ctx,{filename:'actual Add-on relay'});
 function producer(path,kind='password'){
  const src=fs.readFileSync(root+'/'+path,'utf8');
  const helpers=src.includes('function beginLogin()')?between(src,'function beginLogin()','\n function message('):'';
  el('webLoginEmail').value=kind==='username'?'fixture-user':candidate.user.email;
  el('webLoginPassword').value='fixture-password';el('webLoginSubmit').textContent='Đăng nhập';el('webOtpCode').value='123456';
  const code=kind==='otp'?between(src,"$('webOtpForm')?.addEventListener","$('webOtpResend')?.addEventListener"):between(src,"$('webLoginForm')?.addEventListener","$('webSignupForm')?.addEventListener");
  const pc={window:w,client,$:el,authFlow:{usernameSession:async()=>({access_token:candidate.access_token,refresh_token:candidate.refresh_token})},
   loginPending:false,signupPending:false,otpRequestPending:false,otpBusy:false,activeScreen:'webResetSentDialog',otpEmail:candidate.user.email,otpType:'signup',otpCooldown(){},
   message:(id,v,b)=>messages.push({id,v,b}),saveEmail:e=>emails.push(e),proceed:u=>navigations.push(u?.id||local?.user.id),
   errorText:e=>String(e?.message||e),setTimeout,clearTimeout,console,recoveryClient(){throw Error('not recovery')}};
  vm.runInNewContext(helpers+'\n'+code,pc,{filename:path+' actual submit handler'});
  return listeners.get((kind==='otp'?'webOtpForm':'webLoginForm')+':submit')({preventDefault(){}});
 }
 return {w,store,posts,navigations,emails,messages,stageOpts,local:()=>local,sets:()=>localSets,outs:()=>localOuts,
  producer,holdAuth:()=>authGate=deferred(),setCandidate:x=>candidate=clone(x),
  releaseAck:()=>{holdAck=false;for(const m of held.splice(0))w.postMessage(m)},
  ackCount:()=>held.length};
}
const LOGIN='docs/signin/signin-auth-v1.js',R28='docs/signin/r28/signin-auth-v1.js';
async function active(){const h=setup({initial:sess()});const p=h.panel('canonical');await p.login(sess(uid,'canonical'));assert.equal(h.authority().state,'signed_in');assert.equal(h.authority().active,true);return {h,p}}
async function ready(h,w){await settle();await sleep(12);await settle()}
test('actual worker and relay report a legacy stale logout as unconfirmed',async()=>{
 const h=setup({initial:sess(uid)}),w=web(h,{current:h.data[S]});
 await ready(h,w);
 const requestId=randomUUID();
 w.w.postMessage({source:'autotax-web-auth-v1',type:'push',state:'signed_out',
   explicitLogout:true,syncedAt:now-200,requestId});
 await until(()=>w.posts.some(p=>p.type==='auth-ack'&&p.requestId===requestId),'correlated legacy ACK');
 assert.equal(w.posts.find(p=>p.type==='auth-ack'&&p.requestId===requestId).ok,false);
 assert.equal(h.authority().state,'signed_in');
 assert.equal(w.local()?.user.id,uid);
 assert.equal(h.writes.length,0);
});
test('canonical logout retains authority across worker restart while ACK is pending',async()=>{
 const {h}=await active(),w=web(h,{current:h.data[S],holdAck:true});
 await ready(h,w);
 const pending=w.w.AutoTaxAuthBridgeExplicitLogout();
 await until(()=>w.ackCount()>0,'committed worker logout ACK');
 assert.equal(h.authority().state,'signed_out');
 const expected=h.authority();
 h.restart();
 w.releaseAck();
 assert.equal(await pending,true);
 await ready(h,w);
 assert.equal(w.local(),null);
 assert.deepEqual(h.authority(),expected);
});
