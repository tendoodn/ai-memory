import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
const root=process.argv[2];
const source=fs.readFileSync(`${root}/docs/mst-share-v1.js`,'utf8');
const owner='fixture-owner',m1='0100000001',m2='0100000002',m3='0100000003',denied='0100000004';
class El {
 constructor(tag='div',doc){this.tagName=tag.toUpperCase();this.doc=doc;this.children=[];this.parentNode=null;this._text='';this.hidden=false;this.listeners=new Map();this.attributes={};this.value='';this.checked=false;this.disabled=false;this.open=false;this.classList={toggle(){},add(){},remove(){}}}
 set id(v){this._id=v;this.doc.ids.set(v,this)} get id(){return this._id}
 set textContent(v){this._text=String(v);this.children=[]} get textContent(){return this._text+this.children.map(x=>x.textContent).join('')}
 get childElementCount(){return this.children.length}
 append(...nodes){for(const n of nodes){n.parentNode=this;this.children.push(n)}}
 replaceChildren(...nodes){this.children=[];this._text='';this.append(...nodes)}
 before(n){const i=this.parentNode.children.indexOf(this);n.parentNode=this.parentNode;this.parentNode.children.splice(i,0,n)}
 after(n){const i=this.parentNode.children.indexOf(this);n.parentNode=this.parentNode;this.parentNode.children.splice(i+1,0,n)}
 setAttribute(k,v){this.attributes[k]=String(v)}
 addEventListener(k,fn){this.listeners.set(k,[...(this.listeners.get(k)||[]),fn])}
 fire(type,data={}){const ev={type,defaultPrevented:false,preventDefault(){this.defaultPrevented=true},...data};for(const f of this.listeners.get(type)||[])f(ev);return ev}
 querySelectorAll(s){const out=[];const scan=e=>{for(const c of e.children){if(s==='label'&&c.tagName==='LABEL'||s==='input'&&c.tagName==='INPUT'||s==='input:checked'&&c.tagName==='INPUT'&&c.checked||s==='button'&&c.tagName==='BUTTON')out.push(c);scan(c)}};scan(this);return out}
 querySelector(s){return this.querySelectorAll(s)[0]||null}
 showModal(){this.open=true} close(){this.open=false;this.fire('close')} focus(){}
}
async function fixture({catalog=[{mst:m1,display_name:'HOÀNG THANH HÙNG',mst_allowed:true},{mst:m2,display_name:'ĐỖ THỊ MẬN',mst_allowed:true},{mst:m3,mst_allowed:true},{mst:denied,display_name:'Không có quyền',mst_allowed:false}]}={}){
 const doc={ids:new Map(),getElementById(id){return this.ids.get(id)||null},createElement(tag){return new El(tag,this)},addEventListener(){},dispatchEvent(){}};
 const ids=[...source.matchAll(/\$\('([^']+)'\)/g)].map(x=>x[1]);
 for(const id of new Set(ids)){let e=new El('div',doc);e.id=id}
 // Candidate adds its own controls at runtime, not part of source HTML.
 doc.ids.delete('atShareMstSearch');doc.ids.delete('atShareMstSearchStatus');
 const $=id=>doc.getElementById(id),form=$('atShareMstForm');
 $('atShareMstDialog').append(form);form.append($('atShareMstChoices'),$('atShareMstStatus'),$('atShareMstSave'),$('atShareMstClose'));
 const members=[{user_id:'member1',display_name:'Member One',shared_msts:[m1,m3]},{user_id:'member2',display_name:'Member Two',shared_msts:[m2]}];
 const calls=[];let authCb;const client={auth:{getSession:async()=>({data:{session:{user:{id:owner}}}}),onAuthStateChange(fn){authCb=fn}},from:()=>({select:()=>({eq:async()=>({data:catalog})})}),rpc:async(name,args)=>{calls.push({name,args});switch(name){case'autotax_share_capacity_v1':return {data:5};case'autotax_share_groups_list_v1':return {data:[{id:'g1',owner_id:owner,name:'Fixture',status:'active'}]};case'autotax_share_members_list_v1':return{data:members};case'autotax_share_set_msts_v1':return{data:true};case'autotax_share_passwords_pending_v1':return{data:[]};default:throw Error('Unexpected RPC '+name)}}};
 const win={AutoTaxSharedClient:client,AutoTaxAccountRequirePaid:()=>true,AutoTaxAccountIsFree:()=>false,addEventListener(){}};win.parent=win;
 vm.runInNewContext(source,{window:win,document:doc,location:{origin:'https://fixture.invalid'},CustomEvent:class{constructor(type){this.type=type}},queueMicrotask,console});
 const settle=async()=>{for(let i=0;i<30;i++)await Promise.resolve()};await settle();$('atShareGroups').querySelector('button').fire('click');await settle();
 const open=i=>{let gear=$('atShareMemberRows').querySelectorAll('button').filter(x=>x.className==='autotax-share-gear')[i];assert(gear);gear.fire('click');assert($('atShareMstDialog').open)};
 open(0);
 return {$,calls,settle,open,rows:()=>$('atShareMstChoices').querySelectorAll('label'),visible:()=>$('atShareMstChoices').querySelectorAll('label').filter(x=>!x.hidden).map(x=>x.querySelector('input').value),checked:()=>$('atShareMstChoices').querySelectorAll('input:checked').map(x=>x.value),search:q=>{const field=$('atShareMstSearch');assert(field,'search input missing');field.value=q;field.fire('input')},authCb};
}
let passed=0,failed=0;
async function test(name,fn){try{await fn();passed++;console.log('PASS',name)}catch(e){failed++;console.log('FAIL',name,e.message)}}
await test('only granted MSTs displayed; previous checks preserved',async()=>{const f=await fixture();assert.deepEqual(f.visible(),[m1,m2,m3]);assert.deepEqual(f.checked(),[m1,m3])});
await test('search partial MST, including leading zero',async()=>{const f=await fixture();f.search('000002');assert.deepEqual(f.visible(),[m2])});
await test('formatted MST search',async()=>{const f=await fixture();f.search('0100-000-003');assert.deepEqual(f.visible(),[m3])});
await test('case and Vietnamese accent insensitive search',async()=>{const f=await fixture();f.search('do thi man');assert.deepEqual(f.visible(),[m2]);f.search('HOÀNG HÙNG');assert.deepEqual(f.visible(),[m1])});
await test('filter hidden checked MSTs preserved during save, no search RPC',async()=>{const f=await fixture();let before=f.calls.length;f.search('do thi man');f.rows().find(r=>r.querySelector('input').value===m2).querySelector('input').checked=true;assert.deepEqual(f.checked(),[m1,m2,m3]);assert.equal(f.calls.length,before);f.$('atShareMstForm').fire('submit');await f.settle();const saves=f.calls.filter(x=>x.name==='autotax_share_set_msts_v1');assert.equal(saves.length,1);assert.equal(saves[0].args.p_group,'g1');assert.equal(saves[0].args.p_user,'member1');assert.equal(JSON.stringify(saves[0].args.p_msts),JSON.stringify([m1,m2,m3]))});
await test('unchecking visible row preserves other hidden checks',async()=>{const f=await fixture();f.search(m1);f.rows()[0].querySelector('input').checked=false;assert.deepEqual(f.checked(),[m3]);f.search('');assert.deepEqual(f.visible(),[m1,m2,m3]);assert.deepEqual(f.checked(),[m3])});
await test('no matches and clear search; no unauthorized MSTs surfaced',async()=>{const f=await fixture();f.search(denied);assert.deepEqual(f.visible(),[]);assert.equal(f.$('atShareMstSearchStatus').hidden,false);f.search('');assert.deepEqual(f.visible(),[m1,m2,m3]);assert.equal(f.$('atShareMstSearchStatus').hidden,true)});
await test('dialog reopened for another member resets query and uses own checks',async()=>{const f=await fixture();f.search(m1);f.$('atShareMstClose').fire('click');f.open(1);assert.equal(f.$('atShareMstSearch').value,'');assert.deepEqual(f.visible(),[m1,m2,m3]);assert.deepEqual(f.checked(),[m2]);assert.equal(f.$('atShareMstSearchStatus').hidden,true)});
await test('Enter in search does not submit, IME composition untouched',async()=>{const f=await fixture();const field=f.$('atShareMstSearch');assert(field);assert.equal(field.fire('keydown',{key:'Enter',isComposing:false}).defaultPrevented,true);assert.equal(field.fire('keydown',{key:'Enter',isComposing:true}).defaultPrevented,false);assert.equal(f.calls.filter(x=>x.name==='autotax_share_set_msts_v1').length,0);assert.equal(field.attributes['aria-controls'],'atShareMstChoices')});
await test('empty permitted catalog retains original empty message',async()=>{const f=await fixture({catalog:[{mst:denied,mst_allowed:false}]});assert.equal(f.rows().length,0);assert(f.$('atShareMstChoices').textContent.includes('Hãy cấp quyền MST'));f.search('abc');assert.equal(f.$('atShareMstSearchStatus').hidden,true);assert(f.$('atShareMstChoices').textContent.includes('Hãy cấp quyền MST'))});
console.log(`TOTAL ${passed} PASS ${failed} FAIL — actual component JS, mocked DOM/RPC/auth, not Chrome`);process.exitCode=failed?1:0;
