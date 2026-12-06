const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const {join}=require('node:path');
const root=process.argv[2];
const source=fs.readFileSync(join(root,'tendoo-direct-api.js'),'utf8');
function excerpt(start,end){
 const a=source.indexOf(start),b=source.indexOf(end,a+1);
 assert.ok(a>=0&&b>a);return source.slice(a,b);
}
const scope=excerpt('  const AI_TICKET_TERMINAL=', '  async function aiSettledLinkage(')
 +excerpt('  async function aiCreateNH(', '  // R20: Resume a VERIFIED');
const uid='00000000-0000-4000-8000-000000000001';
const store='00000000-0000-4000-8000-000000000002';
const biz='00000000-0000-4000-8000-000000000003';
const po='00000000-0000-4000-8000-000000000004';
const mst='0000000011',key='fixture-job',live={storeId:store,businessId:biz,activeBusinessId:biz};
function fixture({voucher={},lost=false,denied=false,shop=live}={}){
 let job={userId:uid,mst,ticketId:'101',storeId:store,businessId:biz,invoiceKey:'I',state:'TICKET_READY'};
 const counts={reads:0,posts:0,pricing:0,waits:0};
 const mutate=async(k,cb)=>{assert.equal(k,key);const patch=cb(job);if(patch)job={...job,...patch};return {applied:!!patch,job};};
 const c={
  requireServerMutation(){},aiTicketIntent:m=>m,aiAuthorityKeys:['authority'],AI_JOB_STORE:'jobs',
  chrome:{storage:{local:{get:async()=>({authority:'scope',jobs:{[key]:job}})}}},
  aiAuthoritySnapshot:data=>data.authority,aiCreatingNh:new Set(),aiTicketCancelRunning:new Set(),
  aiVoucherId:n=>/^\d+$/.test(n),aiCheckIntent(){},aiSkipKey:()=> 'skip',
  aiAssertScope:async(_i,_k,j,a)=>{assert.equal(a,'scope');assert.equal(j,job);},
  AutoTaxTendooFeatureGate:{requirePermission:async()=>{if(denied)throw Error('permission fixture');}},
  requireFreshAuth:async()=> 'fixture',assertVerifiedIdentity:async()=>shop,assertBatchStore(){},
  AI_VOUCHERS:'/voucher',AI_CREATE_NH:'/create',delay:async()=>counts.waits++,
  aiFetch:async(_auth,_store,method,path,body,dispatch)=>{
   if(method==='GET'){counts.reads++;return {data:{voucherId:'101',extractStatus:'SUCCESS',totalProducts:2,linkedProducts:1,...voucher}};}
   assert.equal(path,'/create');assert.equal(body.voucherId,101);
   dispatch();counts.posts++;
   if(lost)throw Error('connection lost fixture');
   return {data:{id:po,purchase_order_code:'NH1',business_id:biz}};
  },
  aiModifyCAS:mutate,aiModify:mutate,aiIntentSame:(a,b)=>a===b,
  crypto:require('node:crypto'),aiMutationTransport:(_i,_k,_j,_a,_auth,_live,onDispatch)=>onDispatch,
  tokenOK:id=>/^[\da-f-]{36}$/i.test(id),aiIntentArgs:()=>({}),
  AutoTaxTendooHeadlessPricing:{fromCreatedOrder:x=>x},
  aiApiFinalize:async ({pricingInput})=>{assert.equal(pricingInput.id,po);counts.pricing++;return {ok:true,state:'IMPORTED'};},
  recoverCreatedOrder:async()=>null,redactError:e=>String(e)
 };
 vm.createContext(c);vm.runInContext(scope+'\nglobalThis.run=aiCreateNH;',c);
 return {counts,run:manual=>c.run({jobKey:key,userId:uid,mst,manualTicketClick:manual})};
}
const t=[];
const check=async(name,body)=>{await body();console.log(JSON.stringify({name,status:'PASS'}));t.push(name);};
(async()=>{
 await check('Automatic incomplete pauses and never POSTs',async()=>{const f=fixture();assert.equal((await f.run(false)).incomplete,true);assert.equal(f.counts.posts,0);});
 await check('Manual incomplete shares normal create and finalization',async()=>{const f=fixture();assert.equal((await f.run(true)).finalized,true);assert.deepEqual(f.counts,{reads:1,posts:1,pricing:1,waits:0});});
 await check('Manual missing SKU counts never poll or block provider request',async()=>{const f=fixture({voucher:{totalProducts:null,linkedProducts:null}});await f.run(true);assert.deepEqual(f.counts,{reads:1,posts:1,pricing:1,waits:0});});
 await check('Manual and fully linked automatic finalization have same outcome',async()=>{const f=fixture({voucher:{linkedProducts:2}});await f.run(false);assert.deepEqual(f.counts,{reads:1,posts:1,pricing:1,waits:0});});
 for(const status of ['CANCELED','CANCELLED','DELETED'])await check('Terminal '+status+' denies creation after provider readback',async()=>{const f=fixture({voucher:{status}});assert.equal((await f.run(true)).ok,false);assert.equal(f.counts.posts,0);});
 await check('Wrong ticket or unfinished extraction still denied',async()=>{for(const voucher of [{voucherId:'999'},{extractStatus:'PENDING'}]){const f=fixture({voucher});assert.equal((await f.run(true)).ok,false);assert.equal(f.counts.posts,0);}});
 await check('Wrong store and permission denied prevent POST',async()=>{for(const options of [{shop:{...live,storeId:po}},{denied:true}]){const f=fixture(options);await assert.rejects(f.run(true));assert.equal(f.counts.posts,0);}});
 await check('Lost POST response and retry yield only one write',async()=>{const f=fixture({lost:true});await assert.rejects(f.run(true));await assert.rejects(f.run(true));assert.equal(f.counts.posts,1);});
 await check('Concurrent manual requests yield one write',async()=>{const f=fixture();const r=await Promise.allSettled([f.run(true),f.run(true)]);assert.equal(r.filter(x=>x.status==='fulfilled').length,1);assert.equal(f.counts.posts,1);});
 const pricing=require(join(root,'tendoo-ai-api-native-build.js'));
 const line={sku_id:po,product_id:store,uom_id:biz,quantity:1,new_price:1000};
 const pricingInput={id:po,po_details:[line],created_po_at:'2026-12-06T00:00:00Z'};
 const supplier={id:uid,info:{contact_name:'Fixture'}};
 for(const [name,total,complete] of [['Equal authoritative total imports',1000,true],['Unequal total saves draft',999,false]])await check(name,async()=>{
   const calculated={price_info:{total_amount_final:total},po_details:[{...line,price_info:{total_amount:total,pricing_calculated:total}}]};
   const input=pricing.makeCalculation(pricingInput,supplier);
   assert.equal(input.contact_id,uid);
   const r=pricing.makeInbound({input,calculated,supplier,issuedAt:pricingInput.created_po_at,invoiceTotal:1000,cash:complete?{id:po,name:'Cash fixture'}:null,forceDraft:true});
   assert.equal(r.complete,complete);assert.equal(r.body.supplier_id,uid);
   assert.equal(r.body.order_status,complete?'completed':'processing');
   assert.equal(r.body.price_snapshot.total_amount_final,total);
 });
 console.log(JSON.stringify({cases:t.length,passed:t.length,scope:'real source workers and pricing; mocked transport, identity and journal'}));
})().catch(e=>{console.error(e);process.exitCode=1});
