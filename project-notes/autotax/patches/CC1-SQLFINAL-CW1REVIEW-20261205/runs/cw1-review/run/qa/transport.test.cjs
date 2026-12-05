const assert=require('node:assert/strict');
const test=require('node:test');
const vm=require('node:vm');
const fs=require('node:fs');
const {webcrypto,randomUUID}=require('node:crypto');
const root=require('node:path').resolve(__dirname,'..');
const source=fs.readFileSync(root+'/addon/vault-proof-transport.js','utf8');
const ROUTE='https://tracuuhoadon.top/vault-proof/';
const EXT='mkiaplokedmdchiblhfgjgopbfnibhij';
const prefix='autotax-vault-proof:';
const slot='autotax_vault_device_proof_pending_v1';
const owner=randomUUID(),session=randomUUID();
const grant='fixture.grant.signature';
const binding={owner,session,epoch:2,challenge:randomUUID(),purpose:'recover',publicKey:'A'.repeat(392)};
const token=(aal='aal2',sub=owner,sid=session,exp=Date.now()/1000+500)=>
 'fixture.'+Buffer.from(JSON.stringify({sub,session_id:sid,aal,exp})).toString('base64url')+'.fixture';
const event=()=>{
 const callbacks=new Set();
 return {addListener:f=>callbacks.add(f),removeListener:f=>callbacks.delete(f),
  emit:(...args)=>[...callbacks].map(fn=>fn(...args)),clear:()=>callbacks.clear(),count:()=>callbacks.size};
};
function fixture(){
 const caller={id:EXT,documentId:'panel-document',url:'chrome-extension://'+EXT+'/index.html'};
 const onMessage=event(),onMessageExternal=event(),onChanged=event(),onRemoved=event(),onUpdated=event();
 const value={},tabs=new Map();
 let stamp='authority-1',jwt=token(),tabId=1,requests=[],now=Date.now();
 class Clock extends Date{static now(){return now;}}
 const dispatch=(event,msg,sender)=>new Promise(resolve=>{
  if(!event.emit(msg,sender,resolve).some(Boolean))resolve(undefined);
 });
 const api={
  runtime:{id:EXT,onMessage,onMessageExternal,getURL:path=>new URL(path,caller.url).href,
   sendMessage:msg=>{requests.push(structuredClone(msg));return dispatch(onMessage,msg,caller);}},
  storage:{onChanged,session:{
   get:async key=>({[key]:structuredClone(value[key])}),
   set:async record=>{Object.assign(value,structuredClone(record));onChanged.emit({[slot]:{newValue:structuredClone(value[slot])}},'session');},
   remove:async key=>{delete value[key];onChanged.emit({[key]:{}},'session');},
  }},
  tabs:{onRemoved,onUpdated,create:async opts=>{const tab={id:tabId++,...opts};tabs.set(tab.id,tab);return tab;},
   update:async(id,opts)=>{Object.assign(tabs.get(id),opts);onUpdated.emit(id,{url:opts.url});},
   get:async id=>tabs.get(id),remove:async id=>{tabs.delete(id);onRemoved.emit(id);}},
 };
 function worker(){
  for(const evt of [onMessage,onMessageExternal,onRemoved,onUpdated])evt.clear();
  const q={chrome:api,atob,Date:Clock};vm.runInNewContext(source,q);
  q.AutoTaxVaultProofTransport.install(api,async()=>jwt?{token:jwt,stamp}:null);
 }
 worker();
 const q={chrome:api,window:{},crypto:webcrypto,atob,Date:Clock,setTimeout,clearTimeout};
 vm.runInNewContext(source,q);
 const send=(action,id,payload={},sender=caller)=>dispatch(onMessage,{type:prefix+action,id,...payload},sender);
 const page=(id,extra={})=>({origin:new URL(ROUTE).origin,url:ROUTE+'#'+id,frameId:0,tab:{id:value[slot]?.tab},
  documentId:'first-party-document',...extra});
 const external=(action,id,payload={},sender=page(id))=>dispatch(onMessageExternal,{type:prefix+action,id,...payload},sender);
 return {api,value,tabs,caller,send,external,page,worker,requests,onChanged,
  prove:(signal,authority=async()=>({token:jwt,generation:stamp}))=>q.AutoTaxAddonVaultDeviceProof(binding,authority,signal),
  setToken:value=>{jwt=value},setStamp:value=>{stamp=value},expire:()=>{now+=66000;}};
}
const tick=()=>new Promise(resolve=>setImmediate(resolve));
async function pending(f){
 for(let i=0;i<30;i++){if(f.value[slot])return f.value[slot].id;await tick();}
 assert.fail('Missing pending operation');
}
test('valid first-party completion is correlated, single-use and cleans tab and listener',async()=>{
 const f=fixture(),ask=f.prove();
 const id=await pending(f);
 const response=await f.external('claim',id);
 assert.equal(response.ok,true);
 assert.deepEqual(Object.keys(response.binding).sort(),Object.keys(binding).sort());
 assert.equal((await f.external('claim',id)).ok,false);
 const end=await Promise.all([f.external('finish',id,{grant}),f.external('finish',id,{grant})]);
 assert.equal(end.filter(item=>item.ok).length,1);
 assert.equal(await ask,grant);
 await tick();
 assert.equal(f.value[slot],undefined);
 assert.equal(f.tabs.size,0);
 assert.equal(f.onChanged.count(),0);
 assert.equal(f.requests.some(v=>JSON.stringify(v).includes('fixture.')),false);
});
test('regular web pages, foreign origin, iframe, other tab, and reload cannot receive or finish request',async()=>{
 const f=fixture(),id=randomUUID();
 assert.equal(await f.send('start',id,{binding},{...f.caller,url:'https://tracuuhoadon.top/'}),undefined);
 assert.equal((await f.send('start',id,{binding})).ok,true);
 for(const [sender,expected] of [
  [f.page(id,{origin:'https://other.example'}),undefined],
  [f.page(id,{frameId:1}),undefined],
  [f.page(id,{tab:{id:900}}),false],
  [f.page(id,{url:ROUTE+'?x=1#'+id}),false],
 ])assert.equal((await f.external('claim',id,{},sender))?.ok,expected);
 assert.equal((await f.external('finish',id,{grant})).ok,false);
 assert.equal((await f.external('claim',id)).ok,true);
 assert.equal((await f.external('finish',id,{grant},f.page(id,{documentId:'reload'}))).ok,false);
 assert.equal((await f.external('finish',id,{grant:'arbitrary'})).ok,false);
 assert.equal((await f.send('stop',id,{}, {...f.caller,documentId:'other-panel'})).ok,true);
 assert.ok(f.value[slot]);
 assert.equal((await f.external('cancel',id)).ok,true);
 assert.equal(f.value[slot],undefined);
});
test('AAL1, wrong owner, wrong session, expiry and revoked local authority fail before launch or callback',async()=>{
 const f=fixture(),id=randomUUID();
 for(const jwt of [token('aal1'),token('aal2',randomUUID()),token('aal2',owner,randomUUID()),
  token('aal2',owner,session,1),null]){
  f.setToken(jwt);
  assert.equal((await f.send('start',id,{binding})).ok,false);
  assert.equal(f.tabs.size,0);
 }
 f.setToken(token());
 assert.equal((await f.send('start',id,{binding})).ok,true);
 assert.equal((await f.external('claim',id)).ok,true);
 f.setStamp('authority-2');
 assert.equal((await f.external('finish',id,{grant})).ok,false);
 f.setStamp('authority-1');f.expire();
 assert.equal((await f.external('finish',id,{grant})).ok,false);
});
test('service worker restart between claim and callback preserves only the active request',async()=>{
 const f=fixture(),ask=f.prove();
 const id=await pending(f);
 assert.equal((await f.external('claim',id)).ok,true);
 f.worker();
 assert.equal((await f.send('start',randomUUID(),{binding})).ok,false);
 assert.equal((await f.external('finish',id,{grant})).ok,true);
 assert.equal(await ask,grant);
});
test('abort, tab close, and navigation terminate wait; late callback and owner change cannot reopen',async()=>{
 for(const action of ['abort','close','navigate','swap']){
  const f=fixture(),abort=new AbortController();
  const ask=assert.rejects(f.prove(abort.signal),{code:'MST_DEVICE_VERIFICATION_REQUIRED'});
  const id=await pending(f);
  assert.equal((await f.external('claim',id)).ok,true);
  const tab=f.value[slot].tab;
  if(action==='abort')abort.abort();
  if(action==='close')await f.api.tabs.remove(tab);
  if(action==='navigate')await f.api.tabs.update(tab,{url:'https://example.invalid/'});
  if(action==='swap'){f.setStamp('new-owner-generation');assert.equal((await f.external('finish',id,{grant})).ok,false);
   abort.abort();}
  await ask;await tick();
  assert.notEqual((await f.external('finish',id,{grant}))?.ok,true);
  assert.equal(f.value[slot],undefined);
  assert.equal(f.onChanged.count(),0);
  if(action==='navigate')assert.equal(f.tabs.get(tab).url,'https://example.invalid/');
 }
});
