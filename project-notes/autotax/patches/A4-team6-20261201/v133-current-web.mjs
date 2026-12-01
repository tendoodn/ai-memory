import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const read=p=>fs.readFileSync('/tmp/a4team6/web/'+p,'utf8');const query=read('docs/web/query-controls-v1.js'),web=read('docs/index.html'),lite=read('docs/lite/index.html');
const extract=(src,start,end)=>{
 const a=src.indexOf(start),b=src.indexOf(end,a+start.length);
 assert.ok(a>=0&&b>a,'Missing source section: '+start);return src.slice(a,b);
};
const mkNode=()=>({children:[],textContent:'',append(...nodes){this.children.push(...nodes)},replaceChildren(){this.children=[]},addEventListener(){}});
const catalog=Array.from({length:23},(_,i)=>({mst:String(2000000000+i),display_name:'Profile '+i,mst_allowed:i%2===0,shared_readonly:i===10}));
const borrowed=query.split('\n').find(l=>l.trim().startsWith('const borrowed='));
assert.ok(borrowed);
test('v133 fixed 10 rows, filter and confirmed status; shared profiles read-only',()=>{
 const els={atMstFilter:{value:''},atMstRows:mkNode(),atMstPage:{},atMstPrev:{},atMstNext:{},mst:{value:'',dispatchEvent(){}},atMstList:{close(){this.open=false}}};
 const env={$:id=>els[id],page:1,working:false,profiles:()=>catalog,owner:()=>'A',label:p=>p.display_name,document:{createElement:mkNode},cloudLabel:()=>['fixture','none'],button:(label,fn)=>({label,click:fn}),locked:()=>false,active:()=>els.mst.value,window:{},requestAnimationFrame(){},measureCloudListNames(){},openEdit(){},openDelete(){},refresh(){},Event:class{}};
 vm.runInNewContext(borrowed+'\n'+extract(query,'function renderList(){','function manage(){')+extract(query,'function choose(mst){','function openEdit('),env);
 for(const [page,size] of [[1,10],[2,10],[3,3],[1,10]]){
  env.page=page;env.renderList();assert.equal(els.atMstRows.children.length,size);assert.equal(els.atMstPage.textContent,page+' / 3');
  assert.equal(els.atMstPrev.disabled,page===1);assert.equal(els.atMstNext.disabled,page===3);
  for(let i=0;i<size;i++){
   const p=catalog[(page-1)*10+i],row=els.atMstRows.children[i],strip=row.children[2];
   assert.equal(row.children[0].textContent,p.mst);assert.equal(strip.children[0].textContent,p.mst_allowed?'Đã cấp quyền gói MST':'Chưa cấp quyền gói MST');
   assert.equal(strip.children[2].children[1].disabled,p.shared_readonly);assert.equal(strip.children[2].children[2].disabled,p.shared_readonly);
  }
 }
 els.atMstFilter.value='Profile 22';env.renderList();assert.equal(els.atMstRows.children.length,1);env.choose(catalog[22].mst);assert.equal(els.mst.value,catalog[22].mst);
 env.choose('2999999999');assert.equal(els.mst.value,catalog[22].mst);
 env.locked=()=>true;env.choose(catalog[0].mst);assert.equal(els.mst.value,catalog[22].mst);
});
test('v133 per-profile grant is explicit delta, owner/paid/shared guards and server readback',async()=>{
 const p=catalog[1],els={atEditMst:{value:p.mst},atEditName:{value:p.display_name},atEditPassword:{value:''},atEditGrant:{checked:true},atMstSave:{},atMstAccountSecret:{value:''},atMstEdit:{close(){this.closed=true}},atMstEditStatus:{},atMstListStatus:{}};
 let account='A',paid=true,result={success:true,allowed:true},calls=[],messages=[],refreshes=0;
 const env={$:id=>els[id],working:false,editing:p,editingOwner:'A',owner:()=>account,profiles:()=>catalog,normalize:v=>String(v).replace(/\D/g,''),valid:v=>/^\d{10}$/.test(v),status:(id,msg)=>messages.push(msg),window:{AutoTaxRequirePaid:()=>paid,AutoTaxRefreshWebAccount:async()=>{refreshes++},GdtVault:{}},rpc:async(n,p)=>{calls.push([n,p.p_mst,p.p_grant]);return result},active:()=>'',refresh(){}};
 vm.runInNewContext(borrowed+'\n'+extract(query,'async function saveEdit(e){','function openDelete('),env);
 const submit=()=>env.saveEdit({preventDefault(){}});
 await submit();assert.deepEqual(calls,[['autotax_mst_permission_set_v129',p.mst,true]]);assert.equal(refreshes,1);assert.equal(els.atMstEdit.closed,true);
 calls=[];els.atMstEdit.closed=false;env.editing=catalog[10];els.atEditMst.value=catalog[10].mst;await submit();assert.equal(calls.length,0);
 env.editing=p;els.atEditMst.value=p.mst;account='B';await submit();assert.equal(calls.length,0);
 account='A';paid=false;await submit();assert.equal(calls.length,0);
 paid=true;result={success:false,allowed:false};await submit();assert.equal(calls.length,1);assert.equal(els.atMstEdit.closed,false);assert(messages.some(x=>x.includes('Máy chủ chưa xác nhận')));
});
// PROPOSED seam, not implemented as a fake product. Contract tests fail if real
// controller/controls are missing. Backend fixture is only an injected transport.
test('v133 bulk grant controller: cross-page draft, owner fencing, quota, conflict and confirmed readback',async()=>{
 for(const id of ['atMstBulkOpen','atMstBulkSave','atMstBulkCancel','atMstBulkSummary'])
  assert.ok(web.includes('id="'+id+'"')&&lite.includes('id="'+id+'"'),'UNIMPLEMENTED bulk grant UI: '+id);
 assert.match(query,/function createMstGrantDraft\s*\(/,'UNIMPLEMENTED real bulk grant controller');
 const env={window:{},document:{readyState:'loading',addEventListener(){}}};
 const end=query.lastIndexOf('})();');assert.ok(end>0);
 // Only expose existing lexical function inside the VM; no product export needed.
 vm.runInNewContext(query.slice(0,end)+'\nwindow.testCreate=createMstGrantDraft;\n'+query.slice(end),env);
 const A='A',B='B',first=catalog[1].mst,second=catalog[13].mst,third=catalog[21].mst,shared=catalog[10].mst,foreign='2999999999';
 let owner=A,sessionEpoch=1,capacity=4,revision=1,allowed=new Set([catalog[0].mst]),calls=[],reads=0,failReadback=false,delay=null;
 const clone=()=>({owner,epoch:sessionEpoch,revision,capacity,profiles:catalog.map(p=>({...p,mst_allowed:allowed.has(p.mst)})),allowed:[...allowed]});
 const controller=env.window.testCreate({getContext:clone,applyDelta:async req=>{
  calls.push(JSON.parse(JSON.stringify(req)));
  if(delay)await delay.promise;
  if(req.owner!==owner||req.epoch!==sessionEpoch)return {success:false,code:'account_changed'};
  if(req.expectedRevision!==revision)return {success:false,code:'revision_conflict'};
  assert.ok(Array.isArray(req.changes));assert.ok(!('p_msts' in req)&&!('msts' in req),'No stale full whitelist');
  const next=new Set(allowed);
  for(const c of req.changes){
   const p=catalog.find(p=>p.mst===c.mst);
   if(!p||p.shared_readonly)return {success:false,code:'forbidden'};
   c.grant?next.add(c.mst):next.delete(c.mst);
  }
  if(next.size>capacity)return {success:false,code:'mst_capacity_reached'};
  allowed=next;revision++;return {success:true,revision,allowed:[...allowed]};
 },readback:async()=>{reads++;if(failReadback)throw Error('readback_failed');return clone()}});
 const pending=()=>JSON.parse(JSON.stringify(controller.getPending())).sort((a,b)=>a.mst.localeCompare(b.mst));
 controller.begin();controller.toggle(first,true);controller.toggle(second,true);
 // Different pages / filter / cloud rerender all reconstruct rows from same draft.
 for(const visible of [catalog.slice(0,10),catalog.slice(10,20),catalog.slice(20),catalog.filter(p=>p.mst===first)]){
  const view=controller.view(visible);assert.equal(view.length,visible.length);
  for(const mst of [first,second])if(visible.some(p=>p.mst===mst))assert.equal(view.find(p=>p.mst===mst)?.checked,true,'Selected MST must appear checked on every visit');
  if(visible.some(p=>p.mst===shared))assert.equal(view.find(p=>p.mst===shared)?.disabled,true,'Shared rows cannot be toggled');
 }
 assert.deepEqual(pending(),[{mst:first,grant:true},{mst:second,grant:true}]);
 controller.toggle(shared,true);controller.toggle(foreign,true);assert.equal(pending().length,2,'shared/foreign denied');
 // Another tab changed unrelated MST; stale revision must reject, not revoke it.
 allowed.add(third);revision++;
 assert.equal((await controller.save()).success,false);assert.equal(allowed.has(third),true);assert.equal(pending().length,2);
 controller.reconcile(clone());assert.equal((await controller.save()).success,true);
 assert.equal(calls.length,2);assert.deepEqual([...allowed].sort(),[catalog[0].mst,first,second,third].sort());assert.ok(reads>0);assert.equal(pending().length,0);
 controller.begin();controller.toggle(first,false);controller.toggle(catalog[3].mst,true);assert.equal((await controller.save()).success,true,'quota-neutral revoke/grant swap is atomic');assert(!allowed.has(first));
 controller.begin();controller.toggle(first,true);assert.equal((await controller.save()).success,false,'quota exceeded');assert(!allowed.has(first));
 controller.cancel();assert.equal(pending().length,0);
 // External revocation must never be restored by an unrelated stale grant.
 controller.begin();controller.toggle(first,true);allowed.delete(catalog[0].mst);revision++;
 assert.equal((await controller.save()).success,false);controller.reconcile(clone());
 assert.equal((await controller.save()).success,true);assert(!allowed.has(catalog[0].mst));
 controller.begin();controller.toggle(first,false);controller.toggle(catalog[5].mst,true);capacity=0;
 assert.equal((await controller.save()).success,false,'Expired package cannot gain new grants');assert(!allowed.has(catalog[5].mst));
 capacity=4;controller.cancel();
 controller.begin();controller.toggle(second,false);controller.toggle(first,true);owner=B;sessionEpoch++;
 const before=calls.length;assert.equal((await controller.save()).success,false);assert.equal(calls.length,before);assert.equal(pending().length,0,'never leak draft to next account');
 owner=A;sessionEpoch++;controller.begin();controller.toggle(second,false);failReadback=true;
 assert.equal((await controller.save()).success,false,'RPC success without confirmed readback is not UI success');
 // In-flight duplicate save is coalesced, account switch/logout fences stale completion.
 failReadback=false;controller.reconcile(clone());controller.begin();controller.toggle(third,false);
 let release;delay={promise:new Promise(r=>release=r)};const count=calls.length;
 const one=controller.save(),two=controller.save();await Promise.resolve();assert.equal(calls.length,count+1);
 owner='';sessionEpoch++;release();assert.equal((await one).success,false);assert.equal((await two).success,false);assert.equal(pending().length,0);
});
test('v133 importQuick never overwrites another tab grant using stale full whitelist',async()=>{
 const start=query.indexOf('if(decision===\'grant\'){',query.indexOf('async function importQuick()'));
 assert.ok(start>=0);const grant=extract(query.slice(start),'pendingGrant=true;','}catch(error){');
 const A='2000000000',B='2000000001',C='2000000002',D='2000000003';
 let server=new Set([A,B]),calls=[];
 const env={r:{mst:C},pendingGrant:false,same(){},rpc:async(n,p)=>{
  calls.push(n);
  if(n==='addon_list_my_mst_assignments'){const snapshot=[...server].map(mst=>({mst,mst_allowed:true}));server.add(D);return snapshot}
  if(n==='addon_set_allowed_msts_v115'){server=new Set(p.p_msts);return {success:true}}
  if(n==='autotax_mst_permission_set_v129'){assert.equal(p.p_mst,C);assert.equal(p.p_grant,true);server.add(D);server.add(C);return {success:true,allowed:true}}
  assert.fail('Unexpected RPC '+n);
 }};
 vm.runInNewContext('this.run=async()=>{'+grant.replace('try{','')+'}',env);await env.run();
 assert.ok(server.has(C)&&server.has(D),'Concurrent D grant must survive import of C; stale full-list write loses D');
 assert.ok(!calls.includes('addon_set_allowed_msts_v115'),'Use owner-safe delta, not full whitelist overwrite');
});
