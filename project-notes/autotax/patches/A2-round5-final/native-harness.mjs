import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {setImmediate as tick} from 'node:timers/promises';
export const uid='11111111-1111-4111-8111-111111111111',other='22222222-2222-4222-8222-222222222222';
export const S='autotax_license_session_v1',A='autotax_auth_sync_v1',F='autotax_extension_explicit_logout_v12412',M='autotax_selected_mst_sync_v124g',P='autotax_p0_authority_v1';
export const now=1800000000000;
export const sess=(id=uid,t='initial',metadata={})=>({user:{id,email:id===uid?'first@gmail.com':'second@gmail.com',email_confirmed_at:'2026-01-01',app_metadata:metadata},access_token:t,refresh_token:'R-'+t,expires_at:now/1000+3600});
export const clone=x=>structuredClone(x);
export const deferred=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b});return {promise,resolve,reject}};
export async function settle(n=25){for(let i=0;i<n;i++)await tick()}
export async function until(f,label){for(let i=0;i<150;i++){if(f())return;await tick()}throw Error('wait: '+label)}
const root=process.env.AUTOTAX_NATIVE_ROOT||process.cwd();
const bgRaw=fs.readFileSync(root+'/official/background.js','utf8'),licRaw=fs.readFileSync(root+'/official/license.js','utf8');
const start=bgRaw.indexOf("const SESSION_STORE='autotax_license_session_v1';"),end=bgRaw.indexOf('// First installation must not overwrite',start);
assert(start>=0&&end>start);
const workerSource=bgRaw.slice(start,end);
assert(licRaw.trimEnd().endsWith('})();'));
const licenseSource=licRaw.trimEnd().slice(0,-5)+
  '\n;globalThis.nativeFixture={refreshToken,auth,performLogout,status,check,changePassword,completeForcedPassword,openOtp,init,session:()=>structuredClone(session),epoch:()=>authActionEpoch,license:()=>structuredClone(license),seed:(s,a)=>{session=structuredClone(s);if(typeof nativeViewAuthority!=="undefined")nativeViewAuthority=structuredClone(a);},getAuthority:()=>typeof nativeViewAuthority==="undefined"?null:structuredClone(nativeViewAuthority)};\n})();';
const nativeSender={id:'fixture',url:'chrome-extension://fixture/index.html'};
const webSender={id:'fixture',url:'https://tracuuhoadon.top/'};
export function setup({initial=sess(),events='early',locks=true}={}){
 let data=initial?{[S]:clone(initial),[A]:{state:'signed_in',session:clone(initial),syncedAt:now-100,source:'web'},[F]:null,[M]:null}:{};
 let listeners=[],pendingEvents=[],observers=[],worker,clock=now;
 const writes=[],messages=[],requests=[],errors=[],secure=[],emitted=[],lockLog=[];
 let lockTail=Promise.resolve();
 const sharedLocks={request:(name,fn)=>{lockLog.push(name);const job=lockTail.then(fn,fn);lockTail=job.catch(()=>{});return job}};
 const get=async(keys)=>keys==null?clone(data):Object.fromEntries((typeof keys==='string'?[keys]:keys).map(k=>[k,clone(data[k])]));
 const notify=(change)=>{for(const f of observers)f(clone(change),'local')};
 const set=async(changes)=>{
  const changed={};for(const [k,v] of Object.entries(changes)){changed[k]={oldValue:clone(data[k]),newValue:clone(v)};data[k]=clone(v)}
  writes.push(clone(changes));if(events==='early')notify(changed);else pendingEvents.push(changed);
 };
 const storage={local:{get,set,remove:async keys=>{for(const k of typeof keys==='string'?[keys]:keys)delete data[k]}},onChanged:{addListener:f=>observers.push(f)}};
 const date=class extends Date{static now(){return ++clock}};
 const logger={log(){},warn(...x){errors.push(x.join(' '))},error(...x){errors.push(x.join(' '))}};
 function restart(){
  listeners=[];
  const runtime={id:'fixture',getURL:p=>'chrome-extension://fixture/'+p,onMessage:{addListener:f=>listeners.push(f)},sendMessage:async()=>({ok:true})};
  worker=vm.createContext({chrome:{runtime,storage},URL,crypto:{randomUUID},Date:date,console:logger,
   currentAutoTaxAccountId:async()=>data[F]?.at?'':data[S]?.user?.id,readLastWebMstCredential:async()=>({ok:false}),DemoSecureStorage:{setItem:async(...x)=>secure.push(x)}});
  vm.runInContext(workerSource+'\n;globalThis.workerFixture={snapshot:p0Snapshot};',worker);
 }
 restart();
 const authority=()=>clone(worker.workerFixture.snapshot(data));
 const dispatch=(msg,sender=nativeSender)=>new Promise((resolve,reject)=>{
  for(const f of listeners){let used=false;const ret=f(clone(msg),sender,x=>{used=true;resolve(clone(x))});if(ret||used)return}
  reject(Error('unhandled '+msg.type))
 });
 const webMst=async(mst='1234567890')=>{const a=authority();return dispatch({type:'autotax-web-mst-select-v1',userId:a.ownerId,mst,syncedAt:clock+1,intent:'selection',p0:{version:1,epoch:a.epoch,baseRevision:a.revision,actionId:randomUUID()}},webSender)};
 function panel(name='panel'){
  const settings={refresh:async()=>sess(uid,'fresh-'+name),login:async()=>sess(uid,'login-'+name),otp:async()=>sess(uid,'otp-'+name),status:async()=>({allowed:true}),user:async()=>clone(data[S]?.user||{}),reset:async()=>({ok:true}),ack:async result=>result};
  const elements=new Map(),docHandlers=new Map(),eventsFor=new Map();
  function el(id){
   if(id==='license-card')return null;
   if(!elements.has(id)){
    const e={id,value:'',textContent:'',hidden:false,disabled:false,checked:true,open:false,dataset:{},style:{},className:'',childElementCount:0,
     classList:{add(){},remove(){},toggle(){},contains(){return false}},querySelectorAll:()=>[],querySelector:()=>el('query-child'),append(){},appendChild(){},replaceChildren(){},remove(){},setAttribute(){},removeAttribute(){},animate(){},
     addEventListener:(type,f)=>eventsFor.set(id+':'+type,f),removeEventListener(){},showModal(){e.open=true},close(){e.open=false}};
    elements.set(id,e)
   }return elements.get(id);
  }
  const document={getElementById:el,querySelectorAll:()=>[],querySelector:()=>null,createElement:tag=>el('generated:'+tag),body:el('body'),hidden:false,addEventListener:(type,f)=>docHandlers.set(type,f),
   dispatchEvent:e=>{if(e.type==='autotax-license-change')emitted.push({name,session:clone(e.detail.session),license:clone(e.detail.license)})}};
  const window={AutoTaxSharedMstVault:{setAuthProvider(){},unlocked:async()=>false,unlock:async()=>({unlocked:false}),resume:async()=>false,lock(){},rekey:async()=>true},addEventListener(){}};
  const mockSecure={getItem:async()=>null,setItem:async(...args)=>secure.push(args),removeItem:async()=>{}};
  const runtime={id:'fixture',getURL:p=>'chrome-extension://fixture/'+p,sendMessage:async msg=>{
   messages.push({name,msg:clone(msg)});
   if(!['autotax-auth-commit-v12','autotax-p0-native-authority-v1'].includes(msg.type))return {ok:true};
   const result=await dispatch(msg);
   if(msg.type==='autotax-auth-commit-v12')return settings.ack(result,clone(msg));
   return result
  },onMessage:{addListener(){}}};
  const response=data=>({ok:true,status:200,json:async()=>clone(data)});
  const fetch=async(url,options={})=>{
   const u=new URL(url),kind=u.pathname+u.search;requests.push({name,kind,body:options.body||'',token:options.headers?.Authorization||'',method:options.method||'GET'});
   let value;
   if(kind.includes('grant_type=refresh_token'))value=await settings.refresh(options);
   else if(kind.includes('grant_type=password'))value=await settings.login(options);
   else if(u.pathname==='/auth/v1/verify')value=await settings.otp(options);
   else if(u.pathname==='/auth/v1/user'&&options.method!=='PUT')value=await settings.user(options);
   else if(u.pathname.includes('autotax_my_entitlements_v118'))value=await settings.status(options);
   else if(u.pathname.includes('autotax-admin-password-reset'))value=await settings.reset(options);
   else if(u.pathname==='/auth/v1/user')value={ok:true};
   else value=[];
   return response(value);
  };
  const ctx=vm.createContext({window,document,chrome:{runtime,storage,tabs:{create:async()=>({})}},URL,crypto:{randomUUID},Date:date,structuredClone,AbortSignal,fetch,
   console:logger,CustomEvent:class{constructor(type,options){this.type=type;this.detail=options?.detail}},matchMedia:()=>({matches:true}),setTimeout:()=>0,clearTimeout(){},setInterval:()=>0,clearInterval(){},
   DemoSecureStorage:mockSecure,AutoTaxAccountFlow:{normalizeEmail:s=>String(s).trim().toLowerCase(),message:e=>String(e?.message||e),usernameSession:async()=>settings.login({})},
   navigator:locks?{locks:sharedLocks}:{}});
  vm.runInContext(licenseSource,ctx,{filename:'official/license.js'});
  const api=ctx.nativeFixture;api.seed(data[F]?.at?null:data[S]||null,authority());
  const p={name,api,settings,el,eventsFor,docHandlers,ctx,
   login:async(next)=>{settings.login=async()=>clone(next);el('lic-email').value=next.user.email;el('lic-password').value='fixture-password';await api.auth('login');await settle()},
   registerDom:async()=>{docHandlers.get('DOMContentLoaded')();await settle()},
   otpLogin:async(next)=>{settings.otp=async()=>clone(next);api.openOtp(next.user.email,'email');el('lic-otp-code').value='123456';await eventsFor.get('lic-otp-form:submit')({preventDefault(){}});await settle()},
   refreshMessages:()=>messages.filter(x=>x.name===name&&x.msg.type==='autotax-auth-commit-v12'&&x.msg.intent==='refresh').map(x=>x.msg)};
  return p
 }
 return {get data(){return data},writes,messages,requests,errors,secure,emitted,lockLog,authority,dispatch,webMst,panel,restart,flush:async()=>{const old=pendingEvents;pendingEvents=[];for(const e of old)notify(e);await settle()},setEvents:mode=>{events=mode},refreshCount:()=>requests.filter(x=>x.kind.includes('grant_type=refresh_token')).length};
}
