import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {setImmediate as tick} from 'node:timers/promises';
const code=fs.readFileSync(process.argv[2],'utf8');
const A='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', B='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb';
const M1='0123456789', M2='0123456788', origin='https://tracuuhoadon.top';
const MIRROR='autotax_p0_web_authority_v1', FENCE='autotax_p0_web_logout_authority_v1';
const session=(id=A,token='a')=>({user:{id},access_token:'fixture-'+token,refresh_token:'fixture-r-'+token});
const auth=(revision=10,{epoch='epoch-a',ownerId=A,state='signed_in',mst=M1,active=true}={})=>({version:1,epoch,revision,ownerId,state,mst,active});
const snap=(a,s=session(a.ownerId,a.ownerId===A?'a':'b'),extra={})=>({type:'state',state:a.state,session:a.state==='signed_in'?s:null,syncedAt:1,authority:a,...extra});
function fixture({local=session(),store=new Map(),ready=true,holdSet=false}={}){
 let time=10000,seq=0,uuid=0, jobs=[],cb,selected=M1,owner=ready?local?.user.id:'',profiles=ready?[M1,M2].map(mst=>({mst})):[],sets=0,outs=0;
 const wEvents=new Map(),dEvents=new Map(),posts=[];let releaseSet;const heldSet=new Promise(resolve=>releaseSet=resolve);
 const add=(map,n,f)=>map.set(n,[...(map.get(n)||[]),f]);
 const emit=(map,n,e)=>{for(const f of [...(map.get(n)||[])])f(e)};
 const schedule=(fn,ms=0)=>{const job={fn,time:time+ms,seq:seq++,cancel:false};jobs.push(job);return job};
 const setLocal=(event,s)=>{local=s;cb?.(event,s)};
 const w={addEventListener:(n,f)=>add(wEvents,n,f),removeEventListener:(n,f)=>wEvents.set(n,(wEvents.get(n)||[]).filter(x=>x!==f)),postMessage:m=>posts.push(structuredClone(m)),
 GdtVault:{getOwner:()=>owner,getProfiles:()=>profiles},AutoTaxSharedClient:{auth:{getSession:async()=>({data:{session:local}}),setSession:async({access_token,refresh_token})=>{sets++;if(holdSet)await heldSet;const id=access_token==='fixture-b'?B:A;setLocal('SIGNED_IN',{user:{id},access_token,refresh_token});owner=id;profiles=[M1,M2].map(mst=>({mst}));return{error:null}},signOut:async()=>{outs++;setLocal('SIGNED_OUT',null);owner=''},onAuthStateChange:f=>{cb=f;f('INITIAL_SESSION',local)}}}};
 const doc={getElementById:n=>n==='mst'||n==='mstFree'?{value:selected}:null,addEventListener:(n,f)=>add(dEvents,n,f),dispatchEvent:e=>{if(e.type==='autotax-sync-selected-mst')selected=e.detail.mst;emit(dEvents,e.type,e)}};
 vm.runInNewContext(code,{window:w,document:doc,location:{origin},localStorage:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)},Date:class extends Date{static now(){return time}},setTimeout:schedule,clearTimeout:j=>{if(j)j.cancel=true},crypto:{randomUUID:()=>`action-${String(++uuid).padStart(16,'0')}`},CustomEvent:class{constructor(type,opts){this.type=type;this.detail=opts.detail}},console});
 const advance=async ms=>{const until=time+ms;await tick();while(true){jobs.sort((a,b)=>a.time-b.time||a.seq-b.seq);const j=jobs.find(x=>!x.cancel&&x.time<=until);if(!j)break;j.cancel=true;time=j.time;j.fn();await tick()}time=until;await tick()};
 const receive=m=>emit(wEvents,'message',{source:w,origin,data:{source:'autotax-extension-auth-v1',...m}});
 const select=(mst,intent='selection')=>{selected=mst;doc.dispatchEvent(new docEvent('autotax-web-mst-selected',{userId:owner,mst,...(intent?{intent}:{})}))};
 class docEvent{constructor(type,detail){this.type=type;this.detail=detail}}
 const ack=(m,status,authority)=>receive({type:'p0-ack',actionId:m.p0.actionId,status,authority});
 return {advance,receive,select,ack,posts,store,w,setLocal,releaseSet,ready:(id=A)=>{owner=id;profiles=[M1,M2].map(mst=>({mst}));doc.dispatchEvent(new docEvent('autotax-vault-mst-ready',{userId:id}))},get selected(){return selected},get local(){return local},get sets(){return sets},get outs(){return outs},actions:()=>posts.filter(m=>m.p0),pulls:()=>posts.filter(m=>m.type==='pull'),legacy:()=>posts.filter(m=>['push','mst-push'].includes(m.type)&&!m.p0),refresh:s=>setLocal('TOKEN_REFRESHED',s)};
}
const boot=async(opts={})=>{const f=fixture(opts);await f.advance(0);f.receive(snap(auth()));await f.advance(1);return f};
let pass=0,fail=0;const test=async(n,fn)=>{try{await fn();console.log('PASS',n);pass++}catch(e){console.log('FAIL',n,e.stack);fail++}};

const signedOut=(rev=12)=>auth(rev,{epoch:'out',ownerId:'',state:'signed_out',mst:''});
await test('same owner epoch conflict reconciles once preserving explicit logout intent',async()=>{const f=await boot();const done=f.w.AutoTaxAuthBridgeExplicitLogout();const [m]=f.actions();f.ack(m,'conflict',auth(11,{mst:M2}));await f.advance(1);const n=f.actions()[1];assert(n);assert.equal(n.p0.epoch,m.p0.epoch);assert.equal(n.p0.baseRevision,11);assert.notEqual(n.p0.actionId,m.p0.actionId);assert.equal(n.syncedAt,m.syncedAt);assert.equal(n.userId,m.userId);f.ack(n,'applied',signedOut());assert.equal(await done,true)});
await test('different epoch same owner conflict never reissues logout',async()=>{const f=await boot();const done=f.w.AutoTaxAuthBridgeExplicitLogout();const [m]=f.actions();f.ack(m,'conflict',auth(11,{epoch:'new-login'}));await f.advance(2000);assert.equal(await done,false);assert.equal(f.actions().length,1)});
await test('different owner conflict never reissues logout',async()=>{const f=await boot();const done=f.w.AutoTaxAuthBridgeExplicitLogout();const [m]=f.actions();f.ack(m,'conflict',auth(11,{epoch:'new-login',ownerId:B}));await f.advance(2000);assert.equal(await done,false);assert.equal(f.actions().length,1)});
await test('second conflict fails without third logical action',async()=>{const f=await boot();const done=f.w.AutoTaxAuthBridgeExplicitLogout();const [m]=f.actions();f.ack(m,'conflict',auth(11));await f.advance(1);const n=f.actions()[1];assert(n);f.ack(n,'conflict',auth(12));await f.advance(2000);assert.equal(await done,false);assert.equal(f.actions().length,2)});
await test('missing ACK replays exact original action only',async()=>{const f=await boot();const done=f.w.AutoTaxAuthBridgeExplicitLogout();await f.advance(400);assert.equal(f.actions().length,2);assert.deepEqual(f.actions()[0],f.actions()[1]);await f.advance(1400);assert.equal(await done,false)});
await test('missing ACK on reconciled action replays that action only',async()=>{const f=await boot();const done=f.w.AutoTaxAuthBridgeExplicitLogout();const [m]=f.actions();f.ack(m,'conflict',auth(11));await f.advance(1);await f.advance(400);assert.equal(f.actions().length,3);assert.deepEqual(f.actions()[1],f.actions()[2]);await f.advance(1400);assert.equal(await done,false)});
await test('session owner changes while conflict read pending, no retry',async()=>{const f=await boot();const done=f.w.AutoTaxAuthBridgeExplicitLogout();const [m]=f.actions();let release;f.w.AutoTaxSharedClient.auth.getSession=()=>new Promise(r=>release=r);f.ack(m,'conflict',auth(11));await f.advance(1);f.setLocal('SIGNED_IN',session(B,'b'));release({data:{session:session(A)}});await f.advance(2000);assert.equal(await done,false);assert.equal(f.actions().filter(m=>m.explicitLogout).length,1)});
await test('fresh same-owner explicit login during conflict read invalidates pending logout',async()=>{const f=await boot();const done=f.w.AutoTaxAuthBridgeExplicitLogout();const [m]=f.actions();let release;f.w.AutoTaxSharedClient.auth.getSession=()=>new Promise(r=>release=r);f.ack(m,'conflict',auth(11));await f.advance(1);f.setLocal('SIGNED_IN',session(A,'fresh'));f.w.AutoTaxAuthBridgeExplicitLogin(session(A,'fresh'));release({data:{session:session(A)}});await f.advance(2000);assert.equal(await done,false);assert.equal(f.actions().filter(m=>m.explicitLogout).length,1)});
await test('conflict read timeout cannot later issue logout',async()=>{const f=await boot();const done=f.w.AutoTaxAuthBridgeExplicitLogout();const [m]=f.actions();let release;f.w.AutoTaxSharedClient.auth.getSession=()=>new Promise(r=>release=r);f.ack(m,'conflict',auth(11));await f.advance(1500);assert.equal(await done,false);release({data:{session:session(A)}});await f.advance(2000);assert.equal(f.actions().length,1)});
await test('duplicate ACK with newer signed-in epoch not reported as logout success',async()=>{const f=await boot();const done=f.w.AutoTaxAuthBridgeExplicitLogout();const [m]=f.actions();f.ack(m,'duplicate',auth(12,{epoch:'fresh-login'}));assert.equal(await done,false);assert.equal(f.actions().length,1)});
console.log(`LOGOUT ${pass} PASS ${fail} FAIL`);process.exitCode=fail?1:0;
