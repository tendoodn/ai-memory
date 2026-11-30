import vm from 'node:vm';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
// Actual scheduler from the candidate patch. Ticket logic below is transcribed from
// ffb100e6 official/tendoo-ai-agent.js lines 131–213. No network or real account.
const patch=readFileSync(new URL('A6-round2.patch',import.meta.url),'utf8');
const scheduler=patch.split('diff --git ')[1].split('\n').filter(l=>l.startsWith('+')&&!l.startsWith('+++')).map(l=>l.slice(1)).join('\n');
const business=`
async function inspectTicket(){
 const id=ticketId();if(!id||checkRunning||automaticCreated||Date.now()-manualClickAt<4500)return;
 if(Date.now()-lastCheckAt<1800)return;
 checkRunning=true;lastCheckAt=Date.now();
 try{
  const server=await send({type:'autotax-ai-ticket-check'});
  if(!server?.ok||String(server.ticketId)!==id||
    !Number.isInteger(server.total)||server.total<1||
    !Number.isInteger(server.linked)||server.linked<0||server.linked>server.total)return;
  managedTicket=true; // exact voucher matched a registered AutoTax invoice
  if(!server.allLinked||server.linked!==server.total){
   // Pause automatic creation only; the human may click Create NH while incomplete.
   if(linkNoticeTicket!==id){linkNoticeTicket=id;detailNotice(LINK_NEEDED_TEXT,'linking');}
   stageOnce('LINKING_REQUIRED',{total:server.total,linked:server.linked});
   return;
  }
  if(linkNoticeTicket===id){document.querySelector('#autotax-ai-nh-notice[data-kind="linking"]')?.remove();linkNoticeTicket='';}
  stageOnce('TICKET_ALL_LINKED',{total:server.total,linked:server.linked});
  // Tickets which NEVER required manual SKU linking can advance automatically.
  // Any ticket recorded as missing remains paused until the native click.
  if(server.autoEligible===true&&!server.requiresManualClick&&!manualTicketCreateBusy){
   manualTicketCreateBusy=true;automaticCreated=true;manualClickAt=Date.now();
   void send({type:'autotax-ai-create-nh-from-ticket',autoAllLinked:true})
    .then(result=>{
     if(!result?.ok)showPriceAlert('Tự tạo NH chưa được Tendoo xác nhận: '+String(result?.error||'Đang đối soát').slice(0,160));
     else if(!['DRAFT_SAVED','IMPORTED'].includes(result.finalState))
      showPriceAlert('NH đã tạo, chưa xác nhận lưu/nhập: '+String(result.finalError||'Đang xác minh').slice(0,160));
    }).catch(e=>showPriceAlert(String(e?.message||e).slice(0,160)))
    .finally(()=>{manualTicketCreateBusy=false});
  }
  // Tickets that ever had missing links require a human click; linking the
  // last row is not itself a create-order instruction.

 }finally{checkRunning=false}
}
let followTicketStamp=0;
function followTicketNh(stamp){
 followTicketStamp=stamp;
 const started=Date.now(),route=location.href;
 const tick=async()=>{
  if(followTicketStamp!==stamp||location.href!==route||!ticketId())return;
  const ref=await send({type:'autotax-ai-ticket-nh-ref'});
  const waited=Date.now()-started;
  if(ref?.ok&&/^[0-9a-f-]{36}$/i.test(String(ref.poId||''))&&ref.poCode&&
     (!ref.pending||waited>90000)&&!manualTicketCreateBusy||
     ref?.ok&&ref.poId&&ref.poCode&&waited>150000){
   const u=new URL('https://seller-v3.tendoo.vn/goods/inventory/import-book');
   u.search=new URLSearchParams({dialog:'ImportBookDetails',size:'full',placement:'top',id:ref.poId,po_code:ref.poCode}).toString();
   if(location.href===route)location.assign(u.href);
   return;
  }
  if(waited<10*60*1000)setTimeout(tick,manualTicketCreateBusy?4000:2500);
 };
 setTimeout(tick,4000);
}
let manualTicketCreateBusy=false;
window.addEventListener?.('click',event=>{
 const button=event.target?.closest?.('button,[role="button"]');
 if(!ticketId()||!managedTicket||!event.isTrusted||!button||!createButtonText(button))return;
 event.preventDefault();event.stopImmediatePropagation();
 if(manualTicketCreateBusy)return;
 manualTicketCreateBusy=true;manualClickAt=Date.now();
 detailNotice('AutoTax đang tạo phiếu nhập từ ticket này. Trang sẽ tự chuyển sang phiếu NH; không bấm lại.','progress');
 followTicketNh(manualClickAt);
 void send({type:'autotax-ai-create-nh-from-ticket',manualTicketClick:true})
  .then(result=>{
   if(result?.incomplete){followTicketStamp=0;detailNotice(String(result.error||LINK_NEEDED_TEXT).slice(0,200),'linking');return}
   if(!result?.ok)showPriceAlert('Tendoo chưa xác nhận tạo/lưu NH: '+
      String(result?.error||'Đang đối soát').slice(0,160));
   else if(!['DRAFT_SAVED','IMPORTED'].includes(result.finalState))
    showPriceAlert('Đã tạo NH nhưng chưa xác minh lưu/nhập. Giữ đúng ID phiếu, không tạo trùng. '+
      String(result.finalError||'').slice(0,120));
  }).catch(error=>showPriceAlert(String(error?.message||error).slice(0,160)))
  .finally(()=>{manualTicketCreateBusy=false});
},true);`;
const track=`function track(){
 if(location.href!==lastUrl){
  if(location.pathname!=='/ai-import-stock')listCollapseDone=false;
  lastUrl=location.href;lastCheckAt=0;resolvedSupplier=null;supplierResolveBusy=false; supplierAttempts=0;
  supplierFilled=false;fetchingSupplier=false;supplierClickedIntent=null;manualClickAt=0;
  supplierPickerSince=0;supplierQuery='';supplierDiagnostic='';supplierNoticeAt=0;aiContextMemo=null;
  supplierPickerBaseline=new Set();supplierInputBaseline=new Set();supplierSearchControl=null;
  supplierPickerOriginPo='';supplierPickerOpenedAt=0;
  supplierLookupAt=0;supplierLookupResult=null;supplierCreateStarted=false;
  supplierCreateSubmitted=false;supplierCreateAt=0;supplierSearchAt=0;
  supplierUiChosen=false;supplierUiChosenAt=0;
  finishBusy=false;finishLocked=false;lastFinishAt=0;discountBusy=false;discountManual=false;discountApplied=false;discountAttempt=0;lastDraftPopupPo='';
  pendingPayment=null;confirmingPayment=false;confirmedPaymentPo='';
  if(ticketId())priceReviewNeeded=false;
  // R18API: never downgrade persisted NH/Ticket states on navigation.
  document.querySelector('#autotax-ai-nh-notice[data-kind="linking"]')?.remove();
  if(ticketId()){automaticCreated=false;createButtonMissing=0;lastLinkStage='';linkNoticeTicket=''}
  else managedTicket=false;
 }
 collapse();
 if(ticketId()){
  void inspectTicket().catch(()=>{});
 }else if(location.pathname==='/goods/inventory/import-book'){
  // R17API: NH completion is owned by authenticated background API, not DOM clicks.
  // The UI remains available for user inspection/manual action.
  // Do not trigger the visual automation in this build.
  void checkTicketDeleteNotice().catch(()=>{});
 }
}`;
const flush=async()=>{for(let i=0;i<20;i++)await Promise.resolve()};
function fixture(path='/ai-import-stock/ticket/101',hidden=false){
 let now=100000,obs=[],timers=[],events={},click,assigned=[],calls=[];
 const location={pathname:path,href:'https://seller-v3.tendoo.vn'+path,assign:u=>assigned.push(u)};
 const ctx={location,URL,URLSearchParams,Date:{now:()=>now},document:{hidden,documentElement:{},querySelector:()=>null,addEventListener:(k,f)=>(events[k]??=[]).push(f)},window:{addEventListener:(k,f)=>{if(k==='click')click=f}},MutationObserver:class{constructor(f){this.f=f}observe(){if(!obs.includes(this))obs.push(this)}disconnect(){obs=obs.filter(x=>x!==this)}},send:q=>new Promise(resolve=>calls.push({q,resolve})),ticketId:()=>/^\/ai-import-stock\/ticket\/(\d{1,14})\/?$/.exec(location.pathname)?.[1]||'',detailNotice:()=>{},showPriceAlert:()=>{},stageOnce:()=>{},createButtonText:()=>true,collapse:()=>{},checkTicketDeleteNotice:async()=>{},LINK_NEEDED_TEXT:'fixture',lastUrl:'',checkRunning:false,automaticCreated:false,manualClickAt:0,lastCheckAt:0,managedTicket:false,linkNoticeTicket:''};
 const set=(fn,ms,repeat)=>{let t={fn,ms,repeat,at:now+ms,live:true};timers.push(t);return t};ctx.setTimeout=(f,ms)=>set(f,ms,false);ctx.setInterval=(f,ms)=>set(f,ms,true);ctx.clearTimeout=ctx.clearInterval=t=>{if(t)t.live=false};
 const c=vm.createContext(ctx);const run=s=>vm.runInContext(s,c);run(business+'\n'+track+'\n'+scheduler);
 return {ctx,run,calls,assigned,route(p){location.pathname=p;location.href='https://seller-v3.tendoo.vn'+p;for(const o of obs)o.f([])},hide(v){ctx.document.hidden=v;for(const f of events.visibilitychange||[])f()},click(){click({target:{closest:()=>({})},isTrusted:true,preventDefault(){},stopImmediatePropagation(){}})},async advance(ms){let end=now+ms;for(;;){let t=timers.filter(x=>x.live&&x.at<=end).sort((a,b)=>a.at-b.at)[0];if(!t)break;now=t.at;if(t.repeat)t.at+=t.ms;else t.live=false;t.fn();await flush()}now=end;await flush()},by(type){return calls.filter(x=>x.q.type===type)}};
}
const server=(id,linked=1,manual=false)=>({ok:true,ticketId:id,total:1,linked,allLinked:linked===1,autoEligible:true,requiresManualClick:manual});
const CHECK='autotax-ai-ticket-check',CREATE='autotax-ai-create-nh-from-ticket',FOLLOW='autotax-ai-ticket-nh-ref';
let n=0;async function test(name,fn){await fn();n++;console.log('PASS '+name)}
await test('automatic create initiated visible completes hidden without duplicate',async()=>{let f=fixture();f.by(CHECK)[0].resolve(server('101'));await flush();assert.equal(f.by(CREATE).length,1);f.hide(true);await f.advance(10000);f.by(CREATE)[0].resolve({ok:true,finalState:'IMPORTED'});await flush();assert.equal(f.run('manualTicketCreateBusy'),false);f.hide(false);await f.advance(5000);assert.equal(f.by(CREATE).length,1)});
await test('manual create with missing SKU continues hidden; journal follow survives',async()=>{let f=fixture();f.by(CHECK)[0].resolve(server('101',0,true));await flush();assert.equal(f.by(CREATE).length,0);f.click();f.click();assert.equal(f.by(CREATE).length,1);assert.equal(f.by(CREATE)[0].q.manualTicketClick,true);f.hide(true);await f.advance(4000);assert.equal(f.by(FOLLOW).length,1);f.by(CREATE)[0].resolve({ok:true,finalState:'DRAFT_SAVED'});await flush();f.by(FOLLOW)[0].resolve({ok:true,poId:'12345678-1234-1234-1234-123456789012',poCode:'NH-TEST',pending:false});await flush();assert.equal(f.assigned.length,1);assert.match(f.assigned[0],/NH-TEST/);assert.equal(f.by(CREATE).length,1)});
await test('new eligible ticket arriving while hidden is checked on resume',async()=>{let f=fixture('/ai-import-stock',true);f.route('/ai-import-stock/ticket/202');await f.advance(10000);assert.equal(f.by(CHECK).length,0);f.hide(false);assert.equal(f.by(CHECK).length,1);f.by(CHECK)[0].resolve(server('202'));await flush();assert.equal(f.by(CREATE).length,1)});
await test('new ticket requiring manual action does not auto-create on resume',async()=>{let f=fixture('/ai-import-stock',true);f.route('/ai-import-stock/ticket/303');f.hide(false);f.by(CHECK)[0].resolve(server('303',0,true));await flush();await f.advance(3000);assert.equal(f.by(CREATE).length,0)});
await test('resume during pending same-ticket check does not start duplicate check',async()=>{let f=fixture();f.hide(true);await f.advance(5000);f.hide(false);assert.equal(f.by(CHECK).length,1);f.by(CHECK)[0].resolve(server('101'));await flush();assert.equal(f.by(CREATE).length,1)});
console.log('TOTAL '+n+' PASS — exact business excerpts + mocked DOM/RPC/clock; no real Tendoo transaction');
