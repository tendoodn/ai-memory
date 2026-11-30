import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import test from 'node:test';
const root=process.argv[2]||process.cwd();
const src=fs.readFileSync(root+'/docs/web/web.js','utf8');
const first=src.indexOf('let accountRefreshEpoch=');
const end=src.indexOf('async function signIntoTax(',first);
assert(first>=0&&end>first);
// All refresh/epoch/share/tier functions taken unchanged from actual source.
const code=src.slice(first,end);
const ids={A:'1111111111',B:'2222222222',C:'3333333333'};
const shareIds={A:'4444444444',B:'5555555555',C:'6666666666'};
const profile=who=>({mst:ids[who],display_name:who+' personal',mst_allowed:true});
const shared=who=>({mst:shareIds[who],display_name:who+' shared',shared_readonly:true});
const ok=data=>({data,error:null}),err=()=>({data:null,error:{message:'fixture unavailable'}});
const defer=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b});return {promise,resolve,reject}};
const session=who=>who?{user:{id:who,email:who+'@fixture.invalid'},access_token:'fixture-'+who}:null;
function rig({legacy=false,entError=false,profileError=false,fallbackError=false,shareError=false,block=null,blockOwner='A'}={}){
 let auth='A';const trace=[],calls=[],g=defer(),entered=defer();let used=false;
 const reply=(kind,who,value)=>{calls.push([kind,who]);if(kind===block&&who===blockOwner&&!used){used=true;entered.resolve();return g.promise}return Promise.resolve(value)};
 const data=(kind,who)=>{
  if(kind==='ent')return who==='A'&&entError?err():ok({packages:{mst:{active_quantity:1}},...(who==='A'&&legacy?{}:{share_profiles:[shared(who)]}),share_mst_allowed:[shareIds[who]]});
  if(kind==='profiles')return who==='A'&&profileError?err():ok([profile(who)]);
  if(kind==='share')return who==='A'&&shareError?err():ok([shared(who)]);
  if(kind==='fallback')return who==='A'&&fallbackError?err():ok([profile(who)]);
  if(kind==='tier')return ok({free_only:false,free_active:false,marker:who});
  throw Error('unknown '+kind);
 };
 const names={autotax_my_entitlements_v118:'ent',addon_list_my_mst_assignments:'profiles',autotax_share_profiles_v1:'share',autotax_tracuu_access_v1:'tier'};
 let c;let picker={owner:'',rows:[]},notice='';const mark=(kind,...args)=>trace.push([kind,...args]);
 c={account:{id:'A',email:'A@fixture.invalid'},verifiedTierOwner:'A',cloudRestoreRun:null,cloudRestorePaused:null,modeOptions:['mst'],selectedMode:'mst',profileMsts:[],profileAllowedMsts:[],sharedAllowedMsts:[],profileDisplayNames:new Map(),profileVerifiedNames:new Set(),busy:false,details:new Map(),pendingDetails:new Map(),rows:[],
  client:{auth:{getSession:()=>{const who=auth;return reply('session',who,{data:{session:session(who)},error:null})}},rpc:n=>{assert(names[n],n);const who=auth;return reply(names[n],who,data(names[n],who))},from:n=>{assert.equal(n,'addon_mst_assignments');const who=auth;return {select:()=>({order:()=>reply('fallback',who,data('fallback',who))})}}},
  window:{AutoTaxTier:{free_only:false,marker:'A'},AutoTaxWebAccount:{sync:a=>mark('account',a?.id??null)},AutoTaxMemberCacheReset:{check:({userId})=>reply('reset',userId,{cleared:false})},AutoTaxAccountFlow:{quotaModes:()=>({selected:'mst',options:['mst']})},WebResults:{resetForSearch:()=>mark('reset-results')},GdtVault:{setUser:(who,rows,mode)=>{picker={owner:who||'',rows:rows.map(p=>p.mst)};mark('picker',who||null,picker.rows.slice(),mode);return reply('vault',who,undefined)}},AutoTaxSharedMstVault:{unlocked:async()=>false}},
  document:{documentElement:{dataset:{}},dispatchEvent:e=>mark('ready',e.detail.userId)},CustomEvent:class{constructor(type,opts){this.type=type;this.detail=opts.detail}},
  show:m=>{notice=m;mark('notice',m)},$:id=>id==='notice'?{textContent:notice}:{removeAttribute:()=>mark('header')},syncTierUi:t=>{c.window.AutoTaxTier=t;mark('tier',t.marker||'reset')},syncUsageMode:()=>mark('mode',c.selectedMode),normalizedMst:v=>String(v||'').replace(/\D/g,''),isTracuuOnly:()=>c.window.AutoTaxTier.free_only===true,boundTracuuMst:()=>'',maybeRemindTaxPassword:p=>mark('reminder',p.map(x=>x.mst)),restoreLatestLocalResults:async()=>{mark('restore',c.account?.id)},warmCloudXml:()=>mark('warm',c.account?.id),setPlanStatusLine:s=>mark('plan',s),console:{warn:()=>{}}};
 const ctx=vm.createContext(c);vm.runInContext(code,ctx,{filename:'actual-web-refresh.js'});
 const switchTo=who=>{auth=who;return ctx.refreshAccount({force:true})};
 const snapshot=()=>JSON.stringify({owner:c.account?.id??null,tier:c.verifiedTierOwner,tierData:c.window.AutoTaxTier,profiles:c.profileMsts,allowed:c.profileAllowedMsts,shared:c.sharedAllowedMsts,names:[...c.profileDisplayNames],picker,notice,trace});
 const wait=()=>Promise.race([entered.promise,new Promise((_,reject)=>{const timer=setTimeout(()=>reject(Error('gate not reached: '+block)),1000);timer.unref()})]);
 return {ctx,c,trace,calls,g,wait,switchTo,snapshot,get picker(){return picker},get notice(){return notice},data};
}
async function race(opts,next,oldReply,{relogin=false,reject=false}={}){
 const x=rig(opts);const old=x.ctx.refreshAccount({force:true});await x.wait();await x.switchTo(next);if(relogin)await x.switchTo('A');const snap=x.snapshot();const traceStart=x.trace.length;
 if(reject)x.g.reject(Error('late fixture rejection'));else x.g.resolve(oldReply(x));await old;
 assert.equal(x.snapshot(),snap,`late effects: ${JSON.stringify(x.trace.slice(traceStart))}`);
}
const normal=async(x,who='A')=>{await x.ctx.refreshAccount({force:true});assert.deepEqual([...x.c.profileMsts],[ids[who],shareIds[who]]);assert.equal(x.picker.owner,who);assert.deepEqual([...x.picker.rows],[ids[who],shareIds[who]]);assert(x.trace.some(t=>t[0]==='ready'&&t[1]===who));assert(x.trace.some(t=>t[0]==='plan'));};
test('authoritative share array reused, no duplicate RPC',async()=>{const x=rig();await normal(x);assert(!x.calls.some(t=>t[0]==='share'||t[0]==='fallback'))});
test('legacy share response uses fallback once and renders current account',async()=>{const x=rig({legacy:true});await normal(x);assert.equal(x.calls.filter(t=>t[0]==='share').length,1)});
test('profile RLS fallback success, current owner',async()=>{const x=rig({profileError:true});await normal(x);assert.equal(x.calls.filter(t=>t[0]==='fallback').length,1)});
test('entitlement failure shows current-owner preview only',async()=>{const x=rig({entError:true});await x.ctx.refreshAccount();assert.equal(x.picker.owner,'A');assert.deepEqual([...x.picker.rows],[ids.A,shareIds.A]);assert(x.notice.includes('Trạng thái gói'));assert(!x.trace.some(t=>t[0]==='plan'))});
test('same-owner concurrent ordinary refresh coalesces',async()=>{const x=rig({block:'ent'});const a=x.ctx.refreshAccount();await x.wait();const b=x.ctx.refreshAccount();assert.equal(a,b);x.g.resolve(x.data('ent','A'));await a;assert.equal(x.calls.filter(t=>t[0]==='ent').length,1)});
test('late getSession after B completes cannot change owner',()=>race({block:'session'},'B',()=>({data:{session:session('A')},error:null})));
for(const k of ['ent','profiles','tier','reset'])test('late parallel '+k+' after B completes',()=>race({block:k},'B',x=>k==='reset'?{cleared:true}:x.data(k,'A')));
test('late shared fallback success after B completes',()=>race({legacy:true,block:'share'},'B',x=>x.data('share','A')));
test('late shared fallback rejection after logout',()=>race({legacy:true,block:'share'},null,()=>null,{reject:true}));
test('late shared fallback after logout then same-A login',()=>race({legacy:true,block:'share'},null,x=>x.data('share','A'),{relogin:true}));
test('late RLS fallback successful entitlement after B completes',()=>race({profileError:true,block:'fallback'},'B',x=>x.data('fallback','A')));
test('late RLS fallback failed payload must not overwrite B notice',()=>race({profileError:true,block:'fallback'},'B',()=>err()));
test('late RLS fallback with failed entitlement must not bind A rows to B picker',()=>race({profileError:true,entError:true,block:'fallback'},'B',x=>x.data('fallback','A')));
test('late RLS fallback with failed entitlement must not revive picker after logout',()=>race({profileError:true,entError:true,block:'fallback'},null,x=>x.data('fallback','A')));
test('late RLS fallback failed payload must not overwrite logout notice',()=>race({profileError:true,block:'fallback'},null,()=>err()));
test('late RLS fallback after logout/relogin A must not render stale preview',()=>race({profileError:true,entError:true,block:'fallback'},null,x=>x.data('fallback','A'),{relogin:true}));
test('late RLS fallback rejection after B completes',()=>race({profileError:true,block:'fallback'},'B',()=>null,{reject:true}));
test('late successful picker await after B completes: no final stale event/plan',()=>race({block:'vault'},'B',()=>undefined));
test('late preview picker await after B completes: no final stale event/notice',()=>race({entError:true,block:'vault'},'B',()=>undefined));
test('late picker await after logout/relogin A: no final stale event/plan',()=>race({block:'vault'},null,()=>undefined,{relogin:true}));
test('same-owner forced refresh invalidates old share await',()=>race({legacy:true,block:'share'},'A',x=>x.data('share','A')));
