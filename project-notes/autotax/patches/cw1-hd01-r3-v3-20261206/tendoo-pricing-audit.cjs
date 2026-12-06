const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const root=process.argv[2];
const source=fs.readFileSync(path.join(root,'tendoo-direct-api.js'),'utf8');
const slice=(text,start,end)=>{
 const a=text.indexOf(start),b=text.indexOf(end,a+1);
 assert.ok(a>=0&&b>a);return text.slice(a,b);
};
const scopes=slice(source,'  function aiIntentSnapshot','  function aiCheckIntent')+
 slice(source,'  const apiFinalizing=new Set();','  async function onAction(');
const build=require(path.join(root,'tendoo-ai-api-native-build.js'));
const owner='00000000-0000-4000-8000-000000000001',store='00000000-0000-4000-8000-000000000002';
const biz='00000000-0000-4000-8000-000000000003',po='00000000-0000-4000-8000-000000000004';
const supplier={id:owner,info:{contact_name:'Synthetic supplier'}};
function fixture(tendooTotal,{lose=false}={}){
 const scope={storeId:store,businessId:biz,activeBusinessId:biz};
 let job={userId:owner,mst:'0000000011',state:'ORDER_READY',invoiceCurrency:'VND',poId:po,poCode:'NH-TEST',
   invoiceTotal:1000,storeId:store,businessId:biz,sellerName:'Synthetic Seller',sellerMst:'0000000019'};
 let writes=0,seen=null,precheck=0;
 const poLine={sku_id:po,product_id:store,uom_id:biz,quantity:1,new_price:1000};
 const ctx={
  requireServerMutation(){},aiTicketIntent:()=>null,aiAuthorityKeys:[],AI_JOB_STORE:'jobs',
  chrome:{storage:{local:{get:async()=>({jobs:{one:job}})}},runtime:{getURL:s=>s}},
  aiAuthoritySnapshot:()=>({owner}),tokenOK:s=>/^[\da-f-]{36}$/i.test(s),
  AutoTaxTendooAiNativeBuild:build,AutoTaxTendooFeatureGate:{requirePermission:async()=>{}},
  aiAssertScope:async()=>{},requireFreshAuth:async()=> 'test',assertVerifiedIdentity:async()=>scope,
  URLSearchParams,requireData:d=>d,PATHS:{cancelOrderDetail:'/detail',aiNativePricing:'/price',
   aiNativePrecheck:'/precheck',aiNativeInbound:'/inbound'},progress:async()=>{},
  resolveSupplier:async()=>supplier,crypto:require('node:crypto'),Date,redactError:e=>String(e),
  activeCashSource:async()=>({id:owner,name:'Synthetic cash'}),
  aiModifyCAS:async(_k,fn)=>{const edit=fn(job);if(edit)job={...job,...edit};return {applied:!!edit,job};},
  aiMutationTransport:(_i,_k,_j,_a,_auth,_scope,onSend)=>onSend,
  aiIntentArgs:()=>({}),
  getJson:async(_auth,method,p,_data,_trace,dispatch)=>{
   if(p.startsWith('/detail?'))return {data:{id:po,purchase_order_code:'NH-TEST',business_id:biz,purchase_order_status:'processing',payment_status:'unpaid'}};
   if(p==='/price')return {data:{price_info:{total_amount_final:tendooTotal},po_details:[{...poLine,price_info:{total_amount:tendooTotal,pricing_calculated:tendooTotal}}]}};
   if(p==='/precheck'){precheck++;return {data:{has_negative_quantity_stock:false}};}
   assert.ok(method==='PUT'&&p==='/inbound/'+po);
   seen=JSON.parse(JSON.stringify(job.apiAttempt));dispatch();writes++;
   if(lose)throw Error('Disconnected fixture');
   return {success:true,data:{id:po}};
  },
  onAction:async()=>{
   if(lose)return {ok:false};
   // Model provider readback drifting to the invoice total after a manual edit.
   job={...job,tendooTotal:1000,state:tendooTotal===1000?'IMPORTED':'DRAFT_SAVED'};
   return {ok:true,state:job.state};
  }
 };
 vm.createContext(ctx);vm.runInContext(scopes+'\nglobalThis.run=aiApiFinalize;',ctx);
 return {run:()=>ctx.run({headless:true,jobKey:'one',userId:owner,mst:job.mst,poId:po,poCode:'NH-TEST',
   pricingInput:{id:po,po_details:[poLine],created_po_at:'2026-12-06T00:00:00Z'}}),
  get job(){return job},get writes(){return writes},get seen(){return seen},get precheck(){return precheck}};
}
(async()=>{
 for(const [got,wanted] of [[1000,'IMPORT'],[999,'DRAFT']]){
  const f=fixture(got);const result=await f.run();
  assert.equal(result.ok,true);
  assert.equal(f.writes,1);assert.equal(f.precheck,wanted==='IMPORT'?1:0);
  assert.equal(f.seen.state,'PENDING');assert.equal(f.seen.poId,po);assert.ok(f.seen.stamp>0);
  assert.deepEqual(f.seen.pricing,{actual:got,expected:1000,intent:wanted,version:1});
  assert.equal(f.job.tendooTotal,1000);
  assert.equal(f.job.apiAttempt.pricing.actual,got);
  console.log('PASS',wanted,'captures decision before send; readback total stays separate');
 }
 const f=fixture(999,{lose:true});
 await f.run().catch(()=>{});
 assert.equal((await f.run()).ok,false);
 assert.equal(f.writes,1);assert.equal(f.job.apiAttempt.state,'UNCERTAIN');
 assert.equal(f.job.apiAttempt.pricing.actual,999);
 console.log('PASS uncertain send remains locked with its original pricing');
 const worker=fs.readFileSync(path.join(root,'native-runner.js'),'utf8');
 const filter=slice(worker,'      const aiGoods=',"      if(!storedSession");
 const c={};vm.createContext(c);vm.runInContext(filter+'\nglobalThis.filter=aiGoods;',c);
 const lines=c.filter([{ten:'item',tchat:'Hàng hóa, dịch vụ',sl:1,dgia:1000},{ten:'discount',tchat:'Chiết khấu thương mại',sl:null,dgia:-100},{ten:'comment',tchat:'Ghi chú, diễn giải'}]);
 assert.equal(lines.length,2);assert.equal(lines[1].dgia,-100);
 console.log('PASS queue displays unlinked adjustment without editing amounts');
 console.log('4/4 source + mocked transport/identity/readback');
})().catch(e=>{console.error(e);process.exitCode=1});
