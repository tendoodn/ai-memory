import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import fs from 'node:fs';
const root=process.env.WEB_ROOT||'/tmp/a5r/web-final';
const A='1111111111',B='2222222222',C='3333333333',U='owner-a',V='owner-b';
const key=u=>'autotax_web_selected_mst_v1:'+u;
function bus(){const m=new Map();return {on:(n,f)=>m.set(n,[...(m.get(n)||[]),f]),emit:(n,e)=>{for(const f of m.get(n)||[])f(e)}}}
class E{constructor(type,opts={}){this.type=type;Object.assign(this,opts)}}
function setup(store=new Map()){
 const elements=new Map(),docBus=bus(),winBus=bus();
 function get(id){if(!elements.has(id)){const b=bus();elements.set(id,{value:'',open:true,classList:{remove(){},toggle(){}},replaceChildren(){this.value=''},add(){},addEventListener:b.on,dispatchEvent:e=>b.emit(e.type,e)})}return elements.get(id)}
 let epoch='',cloud=async()=> 'fixture-value',allowed=new Set([A,B,C]);
 const document={readyState:'complete',getElementById:get,addEventListener:docBus.on,dispatchEvent:e=>docBus.emit(e.type,e)};
 const posts=[],window={addEventListener:winBus.on,postMessage:m=>posts.push(m),AutoTaxSharedMstVault:{get:m=>cloud(m),importLocal:async()=>{}},AutoTaxTier:{free_only:false},AutoTaxAuthBridgeCredentialEpoch:()=>epoch,AutoTaxAuthBridgeLogoutContext:()=>({authority:epoch?{active:true}:null,blocked:false})};
 vm.runInNewContext(fs.readFileSync(root+'/docs/web/vault.js','utf8'),{window,document,localStorage:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v))},location:{origin:'https://fixture.invalid'},Event:E,CustomEvent:E,Option:class{},setTimeout,clearTimeout,console});
 const api=window.GdtVault,profiles=[A,B,C].map(mst=>({mst,display_name:mst,mst_allowed:true}));
 const install=(u,rights=allowed,rows=profiles)=>{allowed=rights;return api.setUser(u,rows,'invoice',m=>allowed.has(m))};
 function click(m){const row={firstElementChild:{textContent:m}},button={disabled:false,textContent:'Dùng MST này',closest:()=>row};docBus.emit('click',{isTrusted:true,target:{closest:()=>button}});get('mst').value=m;get('mst').dispatchEvent(new E('change'))}
 return {api,install,click,get,store,posts,docBus,winBus,window,epoch:v=>epoch=v,cloud:f=>cloud=f,rights:v=>allowed=v};
}
test('MST immediately persisted only by trusted picker',async()=>{let x=setup();await x.install(U);x.click(B);assert.equal(x.store.get(key(U)),B);assert.equal(x.store.has('autotax_last_searched_mst_'+U),false)});
test('passive selection does not update local preference',async()=>{let x=setup();await x.install(U);await x.api.select(B);x.get('mst').value=C;x.get('mst').dispatchEvent(new E('change',{isTrusted:true}));assert.equal(x.store.has(key(U)),false)});
test('unauthorized or pending selection not stored',async()=>{let x=setup();await x.install(U,new Set([A]));x.click(B);assert.equal(x.store.has(key(U)),false);x.rights(new Set());x.click(A);assert.equal(x.store.has(key(U)),false)});
test('reopen restores Web preference instead of scan record or old mirror',async()=>{let x=setup(new Map([[key(U),B],['autotax_last_mst_'+U,C],['autotax_last_searched_mst_'+U,A]]));await x.install(U);assert.equal(x.get('mstFree').value,B);assert.equal(x.store.get('autotax_last_searched_mst_'+U),A)});
test('revoked preference not restored; re-login restores authorized choice',async()=>{let x=setup(new Map([[key(U),B]]));await x.install(U,new Set([A]));assert.equal(x.get('mstFree').value,A);await x.api.setUser(null,[],'invoice');await x.install(U,new Set([A,B]));assert.equal(x.get('mstFree').value,B)});
test('account switch clears old selector and uses own preference',async()=>{let x=setup(new Map([[key(U),B],[key(V),C]]));await x.install(U);assert.equal(x.get('mstFree').value,B);await x.install(V);assert.equal(x.get('mstFree').value,C)});
test('peer choice ignored; same-origin preference accepted only with rights',async()=>{let x=setup();await x.install(U,new Set([A,B]));x.click(B);x.docBus.emit('autotax-sync-selected-mst',{detail:{userId:U,mst:A}});assert.equal(x.get('mstFree').value,B);x.winBus.emit('storage',{key:key(U),newValue:C});assert.equal(x.get('mstFree').value,B);x.winBus.emit('storage',{key:key(U),newValue:A});assert.equal(x.get('mstFree').value,A)});
test('export requires explicit matching canonical scope and current rights',async()=>{let x=setup();x.epoch('E1');await x.install(U,new Set([A]));assert.equal(await x.api.exportCredential(A,{ownerId:U,p0Epoch:'E1'}),'fixture-value');assert.equal(await x.api.exportCredential(A,{ownerId:V,p0Epoch:'E1'}),null);assert.equal(await x.api.exportCredential(A),null);assert.equal(await x.api.exportCredential(B,{ownerId:U,p0Epoch:'E1'}),null)});
test('export response discarded on same-owner epoch change',async()=>{let x=setup();x.epoch('E1');await x.install(U);let release;x.cloud(()=>new Promise(r=>release=r));const pending=x.api.exportCredential(A,{ownerId:U,p0Epoch:'E1'});x.epoch('E2');release('fixture-value');assert.equal(await pending,null)});
test('export response discarded on rights revocation',async()=>{let x=setup();x.epoch('E1');await x.install(U);let release;x.cloud(()=>new Promise(r=>release=r));const pending=x.api.exportCredential(A,{ownerId:U,p0Epoch:'E1'});x.rights(new Set());release('fixture-value');assert.equal(await pending,null)});
