import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {webcrypto} from 'node:crypto';
const root=process.argv[2]||process.env.WEB_ROOT||'/tmp/a5/web';
const A='1111111111',B='2222222222',C='3333333333';
const U='11111111-1111-4111-8111-111111111111',V='22222222-2222-4222-8222-222222222222';
const key=u=>'autotax_web_selected_mst_v1:'+u;
function events(){
 const handlers=new Map();
 return {handlers,addEventListener(n,f){if(!handlers.has(n))handlers.set(n,[]);handlers.get(n).push(f)},dispatchEvent(e){for(const f of handlers.get(e.type)||[])f(e);return true}};
}
class Ev{constructor(type,opt={}){this.type=type;Object.assign(this,opt)}}
function element(){return {...events(),value:'',open:true,classList:{remove(){},toggle(){}},replaceChildren(){this.value=''},add(){}}}
function setup(store=new Map()){
 const elements=new Map(),get=id=>{if(!elements.has(id))elements.set(id,element());return elements.get(id)};
 const document={...events(),readyState:'complete',getElementById:get};
 const sent=[];const window={...events(),document,postMessage(m){sent.push(m)},AutoTaxSharedMstVault:{get:async()=> 'fixture-password'},AutoTaxTier:{free_only:false}};
 const localStorage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)};
 const ctx={window,document,localStorage,location:{origin:'https://fixture.invalid'},CustomEvent:Ev,Event:Ev,Option:class{},setTimeout,clearT¶»§q«^