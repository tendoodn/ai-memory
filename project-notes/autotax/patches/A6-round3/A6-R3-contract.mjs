import assert from 'node:assert/strict';
import vm from 'node:vm';
// Exact existing background function, candidate ffb100e6 lines 2212-2226.
const existing = `async function autotaxOpenTicketNh(tabId,jobKey,result){
 try{
  const job=(await chrome.storage.local.get('autotax_ai_ticket_jobs_v1')).autotax_ai_ticket_jobs_v1?.[jobKey];
  const poId=String(result?.poId||job?.poId||''),poCode=String(result?.poCode||job?.poCode||'');
  if(!/^[0-9a-f-]{36}$/i.test(poId)||!poCode||poCode.length>64||job?.poId&&job.poId!==poId)return false;
  const state=result?.finalState||job?.state;
  if(state==='IMPORTED'&&(await chrome.storage.local.get('autotax_tendoo_open_completed_v1')).autotax_tendoo_open_completed_v1===false)return false;
  const tab=await chrome.tabs.get(tabId).catch(()=>null);
  if(!tab||!/^https:\\/\\/seller-v3\\.tendoo\\.vn\\/ai-import-stock\\/ticket\\//.test(String(tab.url||'')))return false;
  const u=new URL('https://seller-v3.tendoo.vn/goods/inventory/import-book');
  u.search=new URLSearchParams({dialog:'ImportBookDetails',size:'full',placement:'top',id:poId,po_code:poCode}).toString();
  await chrome.tabs.update(tabId,{url:u.href,active:true});
  return true;
 }catch{return false}
}`;
const url=id=>'https://seller-v3.tendoo.vn/ai-import-stock/ticket/'+id;
const po={poId:'12345678-1234-1234-1234-123456789012',poCode:'NH-TEST',state:'DRAFT_SAVED',ticketId:'101',userId:'A'};
let pass=0,fail=0;
for(const [id,shouldOpen] of [['101',true],['202',false]]){
 let updates=0;
 const chrome={storage:{local:{get:async()=>({autotax_ai_ticket_jobs_v1:{j:po}})}},tabs:{get:async()=>({url:url(id)}),update:async()=>{updates++}}};
 const ctx=vm.createContext({chrome,URL,URLSearchParams});
 const opened=await vm.runInContext(existing+'\nautotaxOpenTicketNh(1,"j",{})',ctx);
 const ok=opened===shouldOpen&&updates===Number(shouldOpen);ok?pass++:fail++;
 console.log(`${ok?'PASS':'FAIL'} existing opener: current=${id}, updates=${updates}, expected=${Number(shouldOpen)}`);
}
console.log(`EXISTING ${pass} PASS ${fail} FAIL`);
// Contract model only: not integrated source, no actual RPC/POST. The worker
// independently derives identity; view generation is not an authorization.
const context={ticketId:'101',route:url('101'),account:'A',mst:'M1',store:'S1',generation:1,document:'D1',job:'J1',authEpoch:1};
const equal=(a,b)=>Object.keys(context).every(k=>a[k]===b[k]);
let n=0;const test=(name,f)=>{f();n++;console.log('SPEC PASS '+name)};
for(const [name,change] of [['ticket',{ticketId:'202',route:url('202'),generation:2,job:'J2'}],['route ABA',{generation:3}],['account switch',{account:'B',authEpoch:2}],['logout',{account:'',authEpoch:2}],['same-user re-login',{authEpoch:3}],['MST switch',{mst:'M2'}],['store switch',{store:'S2'}],['remount',{document:'D2'}],['job replacement',{job:'J2'}]])test('reject stale '+name,()=>assert.equal(equal(context,{...context,...change}),false));
test('visibility alone keeps context valid',()=>assert.equal(equal(context,{...context,hidden:true}),true));
test('fresh ticket can start after stale completion',()=>{const next={...context,ticketId:'202',route:url('202'),generation:2,job:'J2'};assert.equal(equal(context,next),false);assert.equal(equal(next,next),true)});
test('accepted operation completes journal without navigating new route',()=>{const journal=new Map();const next={...context,ticketId:'202',route:url('202'),generation:2,job:'J2'};journal.set(context.job,'CONFIRMED');assert.equal(journal.get('J1'),'CONFIRMED');assert.equal(equal(context,next),false)});
console.log(`SPEC ${n} PASS; contract model only, NOT product fix or Chrome acceptance`);
process.exitCode=fail?1:0;
