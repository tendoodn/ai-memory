import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const root='/tmp/a4team6/web/',read=p=>fs.readFileSync(root+p,'utf8');
const q=read('docs/web/query-controls-v1.js'),w=read('docs/web/web.js');
const section=(src,a,b)=>{const i=src.indexOf(a),j=src.indexOf(b,i+a.length);assert(i>=0&&j>i,a);return src.slice(i,j)};
const A='2000000000',B='2000000001',C='2000000002',D='2000000003';
for(const page of ['docs/index.html','docs/lite/index.html']){
 test('current '+page+' MST dialog links exact existing controls',()=>{
  const html=read(page);
  for(const id of ['atMstList','atMstRows','atMstFilter','atMstPrev','atMstNext','atMstPage','atEditGrant'])assert.equal((html.match(new RegExp('id="'+id+'"','g'))||[]).length,1,id);
  assert.equal((html.match(/id="atMstQuickOpen"/g)||[]).length,page==='docs/index.html'?1:0,'Web-only Excel quick import remains separate from Lite');
  assert.match(html,/src="\/web\/query-controls-v1\.js\?v=[^"]+"/);
  assert.match(html,/href="\/web\/query-controls-v1\.css\?v=[^"]+"/);
 });
}
test('actual paidReady rejects Free and unverified/wrong-account entitlement',()=>{
 const src=section(w,'const isTracuuOnly=','const isLiteSurface=');
 const ctx={account:{id:'A'},window:{AutoTaxTier:{free_only:false}}};
 vm.runInNewContext(src+'\nthis.setOwner=v=>verifiedTierOwner=v;this.check=paidReady;',ctx);
 assert.equal(ctx.check(),false);ctx.setOwner('A');assert.equal(ctx.check(),true);
 ctx.window.AutoTaxTier.free_only=true;assert.equal(ctx.check(),false);
 ctx.window.AutoTaxTier.free_only=false;ctx.account={id:'B'};assert.equal(ctx.check(),false);
 ctx.account=null;assert.equal(ctx.check(),false);
});
const branch=section(q,"pendingGrant=true;","}catch(error){").replace("try{","");
const fence=section(q,"const same=()=>{if(requestedOwner!==owner()","const statusEl=");
async function replay(kind){
 let account='A',allowed=new Set([A,B]),calls=[];
 const ctx={r:{mst:C},pendingGrant:false,requestedOwner:'A',owner:()=>account,dialog:{open:true},rpc:async(n,p)=>{
  calls.push(n);
  if(n==='addon_list_my_mst_assignments'){
   const snapshot=[...allowed].map(mst=>({mst,mst_allowed:true}));
   if(kind==='revocation')allowed.delete(B);
   else if(kind==='owner')account='B';
   else if(kind==='logout')account='';
   else if(kind==='close')ctx.dialog.open=false;
   return snapshot;
  }
  if(n==='addon_set_allowed_msts_v115'){allowed=new Set(p.p_msts);return {success:true}}
  if(n==='autotax_mst_permission_set_v129'){assert.equal(p.p_mst,C);assert.equal(p.p_grant,true);allowed.add(C);return {success:true,allowed:true}}
  assert.fail('unexpected '+n);
 }};
 vm.runInNewContext(fence+'\nthis.go=async()=>{'+branch+'};',ctx);
 return {ctx,calls,get allowed(){return allowed}};
}
test('actual importQuick preserves concurrent revocation; never restores revoked B',async()=>{
 const f=await replay('revocation');await f.ctx.go();assert(f.allowed.has(C));assert(!f.allowed.has(B),'Stale whitelist restores B revoked by another tab');
});
for(const kind of ['owner','logout','close'])test('actual importQuick stops before grant after '+kind+' while snapshot pending',async()=>{
 const f=await replay(kind);await assert.rejects(f.ctx.go(),/account_changed/);
 assert.deepEqual(f.calls,['addon_list_my_mst_assignments']);assert(!f.allowed.has(C));
});
