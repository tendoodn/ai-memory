import vm from 'node:vm';
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
const root=process.argv[2]||fileURLToPath(new URL('../..',import.meta.url));
const panel=fs.readFileSync(root+'/official/panel.js','utf8'),coreSource=fs.readFileSync(root+'/official/tendoo-ai-core.js','utf8');
function cut(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i);assert.ok(i>=0&&j>i,a);return s.slice(i,j)}
const handlers=cut(panel,'async function withAiStockAction(','async function resumeStockInvoice(')+
 '\nfunction attach(){'+cut(panel,"  const importBtn=document.createElement('button');importBtn.type='button';","  card.append(meta,seller,priceLine,state,actions);")+'return {importBtn,skipBtn,cancelBtn};}';
const initSkip=cut(panel,'  card.dataset.skipped=String(skippedFlags','  const name=document.createElement');
const pause=()=>{let release;const promise=new Promise(r=>release=r);return {promise,release}};
const flush=async()=>{for(let i=0;i<4;i++)await new Promise(r=>setImmediate(r))};
const oldId='11111111-1111-1111-1111-111111111111',otherId='22222222-2222-2222-2222-222222222222',activeId='33333333-3333-3333-3333-333333333333';
const hist={poId:oldId,poCode:'NH-OLD',cancelledAt:100};
function fixture(input=null,opt={}){
 let owner='A',permitted=true,identityOK=true,job=input,flag=!!opt.skipped,queueOK=true,readHold=null,gate=opt.hold?pause():null,verifyHold=null;
 const row={key:'I1',nbmst:'1234567890',khhdon:'K',shdon:'01'},q={userId:'A',mst:'1234567890'},invoice={row,lines:opt.noLines?[]:[{}]},key=JSON.stringify([q.userId,q.mst,row.key,row.nbmst,row.khhdon,row.shdon]);
 function scoped(x){return x?{key,userId:q.userId,mst:q.mst,invoiceKey:row.key,...x}:null}job=scoped(job);
 const writes=[],tabs=[],statuses=[],starts=[],events=[],nodes=new Map(),detail=[];
 function el(){const e={dataset:{},hidden:false,disabled:false,textContent:'',className:'',classList:{toggle(){}},addEventListener(n,f){this[n]=f},setAttribute(){},append(...xs){detail.push(...xs);for(const x of xs)x.remove=()=>{const i=detail.indexOf(x);if(i>=0)detail.splice(i,1)}}};return e}
 const card={dataset:{skipped:String(flag)},isConnected:true,classList:{toggle(){}},querySelector:s=>nodes.get(s)||null};
 const inline={querySelector(s){return detail.find(x=>x.className?.split(' ').includes(s.slice(1)))||null},append(...xs){for(const x of xs){detail.push(x);x.remove=()=>{const i=detail.indexOf(x);if(i>=0)detail.splice(i,1)}}}};
 nodes.set('.tendoo-invoice-inline-actions',inline);
 const slots=new Map(),$=id=>{if(!slots.has(id))slots.set(id,el());return slots.get(id)};
 const ctx={URL,URLSearchParams,window:{},AutoTaxAiJournal:{read:async()=>{const captured=job;if(readHold){const h=readHold;readHold=null;await h.promise}return captured?{[key]:captured}:{}}},
 row,q,invoice,pick:{checked:true},card,ready:!opt.noLines,cachedJob:job,priorDraft:null,skippedFlags:{skip:flag},skipKey:'skip',actions:{append(){}},
 document:{createElement:el},$,stockButtonBusy:false,batchRunning:false,batchStarting:false,stockStatus:(...x)=>statuses.push(x),updateBatchControls(){},updateTendooImportTabs(){events.push(card.dataset.importGroup)},
 assertCurrentStockQueue:async()=>{if(!queueOK)throw Error('queue changed');if(gate)await gate.promise;if(!queueOK)throw Error('queue changed');return q},
 withTendooImportLock:fn=>fn(),readSavedDrafts:async()=>({}),stockRef:()=>'',legacyImportLocked:()=>!!opt.legacy,
 chrome:{storage:{local:{set:async x=>{writes.push(x);flag=x.skip===true},remove:async x=>{writes.push({remove:x});flag=false},get:async()=>({autotax_license_session_v1:{user:{id:owner}}})}},tabs:{create:async x=>tabs.push(x)},runtime:{sendMessage:async m=>{if(m.type==='autotax-tendoo-entitlement-check'){if(verifyHold){const h=verifyHold;verifyHold=null;await h.promise}return {allowed:permitted&&owner===q.userId}}if(m.type==='autotax-tendoo-identity-verify')return {ok:identityOK,storeId:'S1',accountId:'T1'};return {ok:false}}}}};
 const v=vm.createContext(ctx);vm.runInContext(coreSource,v);
 const api=ctx.window.AutoTaxAiCore;
 ctx.window.AutoTaxAiCore={...api,start:async()=>{starts.push(1);if(opt.startFail)throw Error('start failed');if(opt.nextJob)job=scoped(opt.nextJob)},remove:async()=>{throw Error('unexpected cancel')}};
 vm.runInContext(handlers,v);vm.runInContext(initSkip,v);
 const buttons=vm.runInContext('attach()',v);
 nodes.set('.autotax-ai-import-action',buttons.importBtn);nodes.set('.autotax-ai-skip-action',buttons.skipBtn);nodes.set('.autotax-ai-delete-action',buttons.cancelBtn);
 if(opt.legacy){card.dataset.legacyImportLocked='true';buttons.skipBtn.hidden=true}
 return {card,buttons,detail,writes,tabs,statuses,starts,events,decorate:()=>api.decorate(invoice,q,card,{verifyOrder:false}),
  setJob:x=>job=scoped(x),setOwner:x=>owner=x,setPermission:x=>permitted=x,setIdentity:x=>identityOK=x,setQueue:x=>queueOK=x,
  holdRead:()=>{readHold=pause();return readHold},holdVerify:()=>{verifyHold=pause();return verifyHold},
  release:()=>{gate?.release();gate=null},flag:()=>flag,link:()=>detail.find(x=>x.textContent==='Đơn đã hủy')};
}
let pass=0,fail=0;
async function run(name,test){try{await test();pass++;console.log('PASS '+name)}catch(e){fail++;console.log('FAIL '+name+' :: '+e.message)}}
const canceled={state:'CANCELLED',poId:oldId,poCode:'NH-OLD',cancelledAt:100,cancelHistory:[hist],createNhAttempt:{status:'CONFIRMED'}};
await run('fresh skip persists + explicit resume',async()=>{const x=fixture();await x.decorate();x.buttons.skipBtn.click();await flush();assert.equal(x.flag(),true);assert.equal(x.card.dataset.importGroup,'skipped');assert.equal(x.buttons.importBtn.textContent,'Nhập hàng lại');x.buttons.importBtn.click();await flush();assert.equal(x.flag(),false);assert.equal(x.starts.length,1)});
await run('confirmed canceled historical PO and confirmed create attempt permit skip',async()=>{const x=fixture(canceled);await x.decorate();assert.equal(x.buttons.importBtn.disabled,false);assert.equal(x.buttons.skipBtn.hidden,false);x.buttons.skipBtn.click();await flush();assert.equal(x.flag(),true)});
await run('skip hidden synchronously before first await',async()=>{const x=fixture(null,{hold:true});await x.decorate();x.buttons.importBtn.click();assert.equal(x.buttons.skipBtn.hidden,true);assert.equal(x.buttons.importBtn.disabled,true);x.release();await flush()});
await run('same-panel busy refuses concurrent skip and duplicate import',async()=>{const x=fixture(null,{hold:true});await x.decorate();x.buttons.importBtn.click();x.buttons.skipBtn.click();x.buttons.importBtn.click();await flush();assert.equal(x.writes.length,0);x.release();await flush();assert.equal(x.starts.length,1)});
await run('decoration while import awaiting cannot resurrect Skip',async()=>{const x=fixture(null,{hold:true});await x.decorate();x.buttons.importBtn.click();await x.decorate();assert.equal(x.buttons.skipBtn.hidden,true);assert.equal(x.buttons.importBtn.disabled,true);x.release();await flush()});
await run('restore Skip after rejected start if still eligible',async()=>{const x=fixture(null,{startFail:true});await x.decorate();x.buttons.importBtn.click();await flush();assert.equal(x.buttons.skipBtn.hidden,false);assert.equal(x.buttons.importBtn.disabled,false)});
await run('keep Skip hidden after operation enters uncertain creation',async()=>{const x=fixture(null,{nextJob:{state:'CREATING_ORDER',ticketId:'101',createNhAttempt:{status:'PENDING'}}});await x.decorate();x.buttons.importBtn.click();await flush();assert.equal(x.buttons.skipBtn.hidden,true);assert.equal(x.buttons.importBtn.disabled,true)});
await run('in-flight creation remains locked',async()=>{const x=fixture({state:'CREATING_ORDER',ticketId:'101',createNhAttempt:{status:'PENDING'}});await x.decorate();assert.equal(x.buttons.importBtn.disabled,true);assert.equal(x.buttons.skipBtn.hidden,true)});
await run('cancelled PO skipped flag survives reopen + adjacent real link',async()=>{const x=fixture(canceled,{skipped:true});await x.decorate();assert.equal(x.card.dataset.importGroup,'skipped');assert.ok(x.link());await x.link().click();assert.equal(x.tabs.length,1);assert.equal(new URL(x.tabs[0].url).searchParams.get('id'),oldId)});
await run('verified history survives newer canceled ticket without PO',async()=>{const x=fixture({state:'CANCELLED',cancelHistory:[hist]},{skipped:true});await x.decorate();assert.ok(x.link());await x.link().click();assert.equal(new URL(x.tabs[0].url).searchParams.get('id'),oldId)});
await run('choose newest valid immutable history not invalid or foreign entry',async()=>{const x=fixture({state:'CANCELLED',cancelHistory:[hist,{poId:otherId,poCode:'NH-NEW',cancelledAt:200},{poId:activeId,poCode:'OTHER OWNER',cancelledAt:300,userId:'B'},{poId:'bad',poCode:'BAD',cancelledAt:400}]},{skipped:true});await x.decorate();assert.ok(x.link());await x.link().click();assert.equal(new URL(x.tabs[0].url).searchParams.get('id'),otherId)});
await run('pending cancellation never invents confirmed history',async()=>{const x=fixture({state:'CANCEL_UNVERIFIED',poId:oldId,poCode:'NH-UNKNOWN'},{skipped:true});await x.decorate();assert.ok(!x.link());assert.equal(x.buttons.skipBtn.hidden,true)});
await run('no synthetic cancelled label on fresh skipped invoice',async()=>{const x=fixture(null,{skipped:true});await x.decorate();assert.ok(!x.link())});
await run('foreign parent job identity cannot show historical link',async()=>{const x=fixture({...canceled,userId:'B'},{skipped:true});await x.decorate();assert.ok(!x.link())});
await run('no history link with invalid id or missing cancellation timestamp',async()=>{const x=fixture({state:'CANCELLED',cancelHistory:[{poId:oldId,poCode:'NH-NO-DATE'},{poId:'bad',poCode:'BAD',cancelledAt:10}]},{skipped:true});await x.decorate();assert.ok(!x.link())});
await run('live draft PO is not new import skip eligibility',async()=>{const x=fixture({state:'DRAFT_SAVED',poId:activeId,poCode:'LIVE'});await x.decorate();assert.equal(x.buttons.skipBtn.hidden,true);x.buttons.skipBtn.click();await flush();assert.equal(x.writes.length,0)});
await run('open ticket with no create attempt may be skipped',async()=>{const x=fixture({state:'LINKING_REQUIRED',ticketId:'101'});await x.decorate();assert.equal(x.buttons.skipBtn.hidden,false);x.buttons.skipBtn.click();await flush();assert.equal(x.flag(),true)});
await run('uncertain API attempt cannot become new import by canceled label',async()=>{const x=fixture({...canceled,apiAttempt:{state:'UNCERTAIN'}},{skipped:true});await x.decorate();assert.equal(x.buttons.skipBtn.hidden,true);assert.equal(x.buttons.importBtn.disabled,true);assert.ok(!x.link())});
await run('missing invoice lines do not expose Skip',async()=>{const x=fixture(null,{noLines:true});await x.decorate();assert.equal(x.buttons.skipBtn.hidden,true);x.buttons.skipBtn.click();await flush();assert.equal(x.writes.length,0)});
await run('legacy import lock remains closed during decorate',async()=>{const x=fixture(null,{legacy:true});await x.decorate();assert.equal(x.buttons.skipBtn.hidden,true);assert.equal(x.buttons.importBtn.disabled,true)});
await run('history link denied on entitlement denial',async()=>{const x=fixture(canceled,{skipped:true});await x.decorate();assert.ok(x.link());x.setPermission(false);await x.link().click();assert.equal(x.tabs.length,0)});
await run('history link denied on Tendoo identity mismatch',async()=>{const x=fixture(canceled,{skipped:true});await x.decorate();assert.ok(x.link());x.setIdentity(false);await x.link().click();assert.equal(x.tabs.length,0)});
await run('history link rejects owner switch during permission wait',async()=>{const x=fixture(canceled,{skipped:true});await x.decorate();assert.ok(x.link());const h=x.holdVerify(),p=x.link().click();x.setOwner('B');h.release();await p;assert.equal(x.tabs.length,0)});
await run('history link rereads immutable record before navigation',async()=>{const x=fixture(canceled,{skipped:true});await x.decorate();assert.ok(x.link());const h=x.holdVerify(),p=x.link().click();x.setJob({state:'CANCELLED',cancelHistory:[{poId:otherId,poCode:'NH-NEW',cancelledAt:200}]});h.release();await p;assert.equal(x.tabs.length,0)});
await run('stale decorator cannot overwrite later active journal',async()=>{const x=fixture(null);const h=x.holdRead(),p=x.decorate();x.setJob({state:'CREATING_ORDER',ticketId:'101',createNhAttempt:{status:'PENDING'}});await x.decorate();h.release();await p;assert.equal(x.buttons.skipBtn.hidden,true);assert.equal(x.buttons.importBtn.disabled,true)});
await run('reject click with stale visible Skip after job becomes active',async()=>{const x=fixture(null);await x.decorate();x.setJob({state:'CREATING_ORDER',ticketId:'101',createNhAttempt:{status:'PENDING'}});x.buttons.skipBtn.click();await flush();assert.equal(x.writes.length,0)});
await run('reject skip if current queue changed',async()=>{const x=fixture(null);await x.decorate();x.setQueue(false);x.buttons.skipBtn.click();await flush();assert.equal(x.writes.length,0)});
await run('persisted skipped history survives missing lines without enabling import',async()=>{const x=fixture(canceled,{skipped:true,noLines:true});await x.decorate();assert.equal(x.card.dataset.importGroup,'skipped');assert.equal(x.buttons.importBtn.disabled,true);assert.equal(x.buttons.skipBtn.hidden,true);assert.ok(x.link());await x.link().click();assert.equal(x.tabs.length,1)});
await run('detached card cannot persist a stale skip click',async()=>{const x=fixture(null);await x.decorate();x.card.isConnected=false;x.buttons.skipBtn.click();await flush();assert.equal(x.writes.length,0)});
console.log('TOTAL '+pass+' PASS '+fail+' FAIL — actual panel handler and full core code; mocked DOM, storage and RPC; no real POST');
process.exitCode=fail?1:0;
