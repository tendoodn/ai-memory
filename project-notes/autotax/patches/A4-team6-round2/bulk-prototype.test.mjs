import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const root=process.env.AUTOTAX_WEB_ROOT||'/tmp/a4r2/web';
const source=fs.readFileSync(root+'/docs/web/query-controls-v1.js','utf8');
const start=source.indexOf('function createMstGrantDraft('),end=source.indexOf('function createMstDialogFlow(',start);
assert(start>=0&&end>start);
const ctx={};vm.runInNewContext(source.slice(start,end),ctx);
const create=ctx.createMstGrantDraft, mount=ctx.mountMstGrantPrototype;
const M=i=>String(2000000000+i),plain=v=>JSON.parse(JSON.stringify(v));
const delay=()=>{let resolve;const promise=new Promise(r=>resolve=r);return {promise,resolve}};
function fixture({capacity=5,paid=true,free=false,adapter=true}={}){
 let s={owner:'A',epoch:1,revision:1,capacity,paid,free,allowed:[M(0),M(1)],profiles:Array.from({length:23},(_,i)=>({mst:M(i),display_name:'Fixture '+i,mst_allowed:i===0||i===1||i===10,shared_readonly:i===10}))};
 let seq=0,requests=[],reads=0,logs=[],inflight=null,failAck='',failRead=false,wrongAck=false,readMutation=null,pendingOutcome=false;
 const update=()=>{s.profiles=s.profiles.map(p=>({...p,mst_allowed:p.shared_readonly||s.allowed.includes(p.mst)}))};
 const get=()=>plain(s);
 const external=(mst,grant)=>{const n=new Set(s.allowed);grant?n.add(mst):n.delete(mst);s.allowed=[...n];s.revision++;update()};
 const apply=async req=>{
  req=plain(req);requests.push(req);
  if(inflight)await inflight.promise;
  if(failAck==='transport')throw Error('unknown');
  if(req.owner!==s.owner||req.epoch!==s.epoch)return {success:false,code:'account_changed'};
  if(req.expectedRevision!==s.revision)return {success:false,code:'revision_conflict'};
  if(!s.paid||s.free)return {success:false,code:'not_paid'};
  if(failAck)return {success:false,code:failAck};
  const next=new Set(s.allowed);
  for(const c of req.changes){const p=s.profiles.find(p=>p.mst===c.mst);if(!p||p.shared_readonly)return {success:false,code:'forbidden'};c.grant?next.add(c.mst):next.delete(c.mst)}
  if(next.size>s.capacity)return {success:false,code:'mst_capacity_reached'};
  s.allowed=[...next];s.revision++;update();logs.push(req.requestId);
  return {success:true,requestId:wrongAck?'wrong':req.requestId,revision:s.revision};
 };
 const read=async req=>{reads++;if(failRead)throw Error('readback');if(readMutation)readMutation();const raw=get();if(req?.requestId&&!pendingOutcome)raw.requestOutcome={requestId:req.requestId,status:logs.includes(req.requestId)?'committed':'not_committed'};return raw};
 const c=create({getContext:get,applyDelta:adapter?apply:undefined,readback:adapter?read:undefined,makeRequestId:()=> 'request-'+(++seq)});
 return {c,get,external,requests,logs,get reads(){return reads},set:(k,v)=>{s[k]=v},hold:()=>{inflight=delay();return inflight},fail:v=>failAck=v,failRead:v=>failRead=v,wrongAck:()=>wrongAck=true,mutateRead:fn=>readMutation=fn,pendingOutcome:v=>pendingOutcome=v};
}
const ok=r=>assert.equal(r.success,true,JSON.stringify(r));
const err=(r,code)=>{assert.equal(r.success,false);assert.equal(r.code,code)};
function begin(f){ok(f.c.begin());return f.c}
test('draft across 10/10/3 pages, filter and rerender; one confirmed write',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));ok(c.toggle(M(13),true));ok(c.toggle(M(22),true));
 const all=f.get().profiles;
 for(const i of [0,1,2,1,0]){const rows=all.slice(i*10,i*10+10);const out=c.view(rows);assert.equal(out.length,rows.length);for(const m of [M(3),M(13),M(22)])if(rows.some(p=>p.mst===m))assert.equal(out.find(p=>p.mst===m).checked,true)}
 assert.equal(c.view(all.filter(p=>p.mst===M(13)))[0].checked,true);
 assert.equal(c.getState().selected,5);assert.equal(f.requests.length,0);
 ok(await c.save());assert.equal(f.requests.length,1);assert.equal(f.reads,1);
 assert.deepEqual(f.requests[0].changes,[3,13,22].map(i=>({mst:M(i),grant:true})));assert.equal(c.getPending().length,0);
});
test('dirty delta removes no-op and cancel never writes',()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(0),true));assert.equal(c.getPending().length,0);ok(c.toggle(M(3),true));ok(c.toggle(M(3),false));assert.equal(c.getPending().length,0);ok(c.toggle(M(12),true));ok(c.cancel());assert.equal(c.getPending().length,0);assert.equal(f.requests.length,0)
});
test('shared/foreign/invalid blocked; quota-neutral swap',async()=>{
 const f=fixture({capacity:2}),c=begin(f);
 for(const m of [M(10),M(99),'123'])err(c.toggle(m,true),'forbidden');
 assert.equal(c.view(f.get().profiles)[10].disabled,true);
 ok(c.toggle(M(0),false));ok(c.toggle(M(13),true));ok(await c.save());assert.deepEqual(f.get().allowed.sort(),[M(1),M(13)].sort())
});
test('quota excess local rejection no transport; capacity reduced after begin',async()=>{
 const f=fixture({capacity:2}),c=begin(f);ok(c.toggle(M(3),true));err(await c.save(),'mst_capacity_reached');assert.equal(f.requests.length,0)
});
test('Free / unpaid / expired / missing context fail closed',async()=>{
 for(const opt of [{paid:false},{free:true}]){const f=fixture(opt);err(f.c.begin(),'not_paid');assert.equal(f.requests.length,0)}
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.set('paid',false);err(await c.save(),'not_paid');assert.equal(f.requests.length,0);
 f.set('owner','');assert.equal(c.getPending().length,0);
});
test('adapter absent cannot write or claim success',async()=>{const f=fixture({adapter:false}),c=begin(f);ok(c.toggle(M(3),true));err(await c.save(),'backend_unavailable');assert.equal(f.requests.length,0)});
test('concurrent D grant retained; explicit review required before retry',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.external(M(4),true);
 err(await c.save(),'revision_conflict');assert.equal(f.requests.length,0);
 err(c.reconcile(f.get(),{confirm:true}),'review_required');
 ok(c.reconcile(f.get(),{confirm:true,resolve:{[M(3)]:true}}));ok(await c.save());assert(f.get().allowed.includes(M(4)));assert(f.get().allowed.includes(M(3)));
});
test('concurrent revoke B retained, no stale snapshot re-grant',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.external(M(1),false);
 err(await c.save(),'revision_conflict');ok(c.reconcile(f.get(),{confirm:true,resolve:{[M(3)]:true}}));ok(await c.save());
 assert(!f.get().allowed.includes(M(1)));assert.equal(f.requests.length,1);assert(!('p_msts' in f.requests[0]));assert.deepEqual(f.requests[0].changes,[{mst:M(3),grant:true}]);
});
test('ABA same MST grant/revoke requires explicit intent review, drop preserves revoke',()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.external(M(3),true);f.external(M(3),false);
 err(c.reconcile(f.get(),{confirm:true}),'review_required');ok(c.reconcile(f.get(),{confirm:true,resolve:{[M(3)]:'drop'}}));assert.equal(c.getPending().length,0);assert(!f.get().allowed.includes(M(3)));
});
test('revision conflict at commit time rejects entire transaction',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));const gate=f.hold(),p=c.save();await Promise.resolve();f.external(M(4),true);gate.resolve();
 err(await p,'revision_conflict');assert.equal(f.requests.length,1);assert(!f.get().allowed.includes(M(3)));assert(f.get().allowed.includes(M(4)));assert.equal(c.getPending().length,1);
});
test('inflight double click coalesced; cancel cannot undo accepted transaction',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));const gate=f.hold(),p=c.save(),q=c.save();assert.equal(p,q);err(c.cancel(),'busy');await Promise.resolve();assert.equal(f.requests.length,1);gate.resolve();ok(await p);ok(await q);assert.equal(f.logs.length,1);
});
for(const kind of ['switch','logout','same-account-relogin']){
 test('owner/epoch fence '+kind+' clears draft and rejects pending completion',async()=>{
  const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));const gate=f.hold(),p=c.save();await Promise.resolve();
  if(kind==='switch')f.set('owner','B');else if(kind==='logout')f.set('owner','');else f.set('epoch',2);
  gate.resolve();err(await p,'account_changed');assert.equal(c.getPending().length,0);assert.equal(f.logs.length,0);
 });
}
test('unknown commit response freezes pending; no blind retry',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.fail('transport');err(await c.save(),'unknown_commit');err(await c.save(),'not_editable');assert.equal(f.requests.length,1);assert.equal(c.getState().state,'uncertain');
});
test('failed readback does not show success or repeat write',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.failRead(true);err(await c.save(),'readback_failed');err(await c.save(),'not_editable');assert.equal(f.logs.length,1);assert.equal(f.requests.length,1);assert.equal(c.getPending().length,1);
});
test('wrong ACK and readback mismatch do not show success',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.wrongAck();err(await c.save(),'invalid_ack');assert.equal(f.reads,0);
 const g=fixture(),d=begin(g);ok(d.toggle(M(3),true));g.mutateRead(()=>g.external(M(3),false));err(await d.save(),'readback_mismatch');assert.equal(g.requests.length,1);
});
test('owner changes during readback fence, accepted transaction is not repeated',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.mutateRead(()=>f.set('owner','B'));err(await c.save(),'account_changed');assert.equal(f.logs.length,1);assert.equal(c.getPending().length,0);
});
test('server rejection retains draft; shared becoming read-only blocks retry',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.fail('trial_mst_already_used');err(await c.save(),'trial_mst_already_used');assert.equal(c.getPending().length,1);assert(!f.get().allowed.includes(M(3)));
 const p=f.get().profiles;p[3].shared_readonly=true;f.set('profiles',p);f.set('revision',2);err(c.reconcile(f.get(),{confirm:true,resolve:{[M(3)]:true}}),'review_required');assert.equal(f.requests.length,1)
});
test('invalid duplicate/malformed/contradictory snapshot rejects draft',()=>{
 const f=fixture();f.set('allowed',[M(0),M(0)]);err(f.c.begin(),'invalid_context');
 const g=fixture();g.set('allowed',[M(10)]);err(g.c.begin(),'invalid_context');
});
function dom(){
 const doc={createElement(tag){return {tag,ownerDocument:doc,children:[],textContent:'',value:'',disabled:false,checked:false,events:{},setAttribute(){},append(...x){this.children.push(...x)},replaceChildren(...x){this.children=x},addEventListener(t,f){this.events[t]=f},async fire(t){if(this.disabled&&t==='click')return;return this.events[t]?.()}}}};
 return doc.createElement('section');
}
test('actual prototype renderer: 10/page, checkbox retained, one save, no real adapter',async()=>{
 const f=fixture(),host=dom(),ui=mount(host,f.c,()=>f.get().profiles);
 const [field,summary,rows,pager,actions,notice]=host.children;
 const [prev,info,next]=pager.children,[begin,cancel,save]=actions.children;
 assert.equal(rows.children.length,10);assert.equal(info.textContent,'1 / 3');await begin.fire('click');
 let checkbox=rows.children[3].children[0];checkbox.checked=true;await checkbox.fire('change');await next.fire('click');assert.equal(rows.children.length,10);assert.equal(rows.children[0].children[0].disabled,true);
 checkbox=rows.children[3].children[0];checkbox.checked=true;await checkbox.fire('change');await next.fire('click');assert.equal(rows.children.length,3);await prev.fire('click');assert.equal(rows.children[3].children[0].checked,true);
 field.value='Fixture 3';await field.fire('input');assert.equal(rows.children.length,1);assert.equal(rows.children[0].children[0].checked,true);
 assert.match(summary.textContent,/2 thay đổi/);assert.equal(f.requests.length,0);await save.fire('click');assert.equal(f.requests.length,1);assert.match(notice.textContent,/Mô phỏng: đã xác minh/);
});
test('production init and RPC paths remain disconnected from prototype',()=>{
 const remaining=source.slice(end);assert.doesNotMatch(remaining,/createMstGrantDraft\s*\(|mountMstGrantPrototype\s*\(/);
 assert.doesNotMatch(source,/autotax_mst_permission_batch_v1/);
 const a=source.indexOf('async function importQuick(');assert(a>0);assert.match(source.slice(a),/addon_set_allowed_msts_v115/);
});

test('uncertain commit cannot be dismissed by begin/cancel; authoritative review only',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.failRead(true);
 err(await c.save(),'readback_failed');err(c.begin(),'not_editable');err(c.cancel(),'readback_required');
 err(await c.loadReview(),'readback_failed');f.failRead(false);
 const review=await c.loadReview();ok(review);ok(c.reconcile(review.snapshot,{confirm:true,resolve:{[M(3)]:'drop'}}));
 assert.equal(c.getPending().length,0);assert.equal(f.requests.length,1);
});
test('actual renderer conflict review requires explicit choices, then one new save',async()=>{
 const f=fixture(),host=dom();mount(host,f.c,()=>f.get().profiles);
 const [field,summary,rows,pager,actions,notice,panel]=host.children;
 const [begin,cancel,save,review]=actions.children;
 await begin.fire('click');const cb=rows.children[3].children[0];cb.checked=true;await cb.fire('change');
 f.external(M(1),false);await save.fire('click');assert.equal(f.requests.length,0);assert.equal(review.disabled,false);
 await review.fire('click');assert.equal(panel.children.length,3);
 const choice=panel.children[1].children[0],accept=panel.children[2];
 await accept.fire('click');assert.match(notice.textContent,/Chọn cách xử lý/);
 choice.value='keep';await choice.fire('change');await accept.fire('click');
 assert.equal(f.requests.length,0);assert.equal(save.disabled,false);await save.fire('click');
 assert.equal(f.requests.length,1);assert(!f.get().allowed.includes(M(1)));assert.match(notice.textContent,/Mô phỏng/);
});

test('ambiguous write cannot be retried until server reports terminal request outcome',async()=>{
 const f=fixture(),c=begin(f);ok(c.toggle(M(3),true));f.fail('transport');err(await c.save(),'unknown_commit');
 err(c.reconcile(f.get(),{confirm:true,resolve:{[M(3)]:true}}),'readback_required');
 f.pendingOutcome(true);err(await c.loadReview(),'commit_status_pending');err(c.cancel(),'readback_required');assert.equal(f.requests.length,1);
 f.pendingOutcome(false);const review=await c.loadReview();ok(review);ok(c.reconcile(review.snapshot,{confirm:true,resolve:{[M(3)]:true}}));
 f.fail('');ok(await c.save());assert.equal(f.requests.length,2);assert.equal(f.logs.length,1);
});
