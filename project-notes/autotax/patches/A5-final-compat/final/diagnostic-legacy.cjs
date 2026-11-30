'use strict';
// Regression: one deliberate login/logout on either surface must be reflected
// on both surfaces. A stale Web focus/refresh must not revive logged-out state.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const web=fs.readFileSync(path.join(__dirname,'../../docs/auth-extension-bridge.js'),'utf8');
const extension=fs.readFileSync(path.join(__dirname,'../../official/web-auth-sync.js'),'utf8');
const background=fs.readFileSync(path.join(__dirname,'../../official/background.js'),'utf8');
const STORE='autotax_license_session_v1';
const SYNC='autotax_auth_sync_v1';
const MANUAL='autotax_extension_explicit_logout_v12412';
const A={access_token:'fixture-token-A',refresh_token:'fixture-refresh-A',
 user:{id:'aaaaaaaa-aaaa-4aaa-aaaa-aaaaaaaaaaaa'}};
const B={access_token:'fixture-token-B',refresh_token:'fixture-refresh-B',
 user:{id:'bbbbbbbb-bbbb-4bbb-bbbb-bbbbbbbbbbbb'}};
async function create(startWeb,startExtension){
 let webSession=startWeb;
 const events=new Map(),storageListeners=[],authListeners=[];
 const box=new Map(),storage=new Map();
 if(startExtension){
  box.set(STORE,startExtension);
  box.set(SYNC,{state:'signed_in',session:startExtension,syncedAt:1,source:'extension-refresh'});
 }else box.set(SYNC,{state:'unknown',session:null,syncedAt:0});
 const localStorage={
  getItem:key=>storage.get(key)||null,
  setItem:(key,value)=>storage.set(key,String(value)),
  removeItem:key=>storage.delete(key)
 };
 const win={
  addEventListener:(name,fn)=>{const arr=events.get(name)||[];arr.push(fn);events.set(name,arr)},
  postMessage:msg=>Promise.resolve().then(()=>{
   for(const fn of events.get('message')||[])
    fn({source:win,origin:'https://tracuuhoadon.top',data:msg});
  })
 };
 const chrome={storage:{
  local:{
   get:async keys=>{
    const out={};
    for(const key of Array.isArray(keys)?keys:[keys])out[key]=box.get(key);
    return out;
   },
   set:async record=>{
    const changes={};
    for(const [key,value] of Object.entries(record)){
     changes[key]={oldValue:box.get(key),newValue:value};
     box.set(key,value);
    }
    for(const callback of storageListeners)
     Promise.resolve().then(()=>callback(changes,'local'));
   }
  },onChanged:{addListener:fn=>storageListeners.push(fn)}
 },runtime:{id:'fixture-extension',sendMessage:async msg=>{if(msg.type!=='autotax-auth-commit-v12')return {ok:false};try{return await commit(msg,'web')}catch(e){console.log('DIAGNOSTIC worker exception',msg.state,'explicitLogin='+!!msg.explicitLogin,e.name,e.message);throw e}}}};
 const begin=background.indexOf("const SESSION_STORE=");
 const end=background.indexOf('chrome.runtime.onMessage.addListener',begin);
 assert(begin>=0&&end>begin);
 const commit=new Function('chrome',background.slice(begin,end)+'\nreturn commitAuthState;')(chrome);
 const client={auth:{
  getSession:async()=>({data:{session:webSession}}),
  setSession:async({access_token})=>{
   webSession=[A,B].find(item=>item.access_token===access_token)||null;
   for(const cb of authListeners)cb('SIGNED_IN',webSession);
   return{error:webSession?null:{message:'invalid fixture'}};
  },
  signOut:async()=>{
   webSession=null;
   for(const cb of authListeners)cb('SIGNED_OUT',null);
   return {error:null};
  },
  onAuthStateChange:cb=>{
   authListeners.push(cb);
   Promise.resolve().then(()=>cb('INITIAL_SESSION',webSession));
   return{data:{subscription:{unsubscribe(){}}}};
  }
 }};
 win.AutoTaxSharedClient=client;
 const document={addEventListener(){},dispatchEvent(){},getElementById(){return null}};
 const location={origin:'https://tracuuhoadon.top'};
 const CustomEvent=class{constructor(type,options){this.type=type;this.detail=options?.detail}};
 new Function('window','chrome','location','document',extension)(win,chrome,location,document);
 new Function('window','document','location','localStorage','queueMicrotask','setTimeout',web)(
  win,document,location,localStorage,fn=>Promise.resolve().then(fn),()=>{});
 const settle=async()=>{for(let i=0;i<180;i++)await Promise.resolve()};
 await settle();
 return{win,chrome,client,box,settle,getWeb:()=>webSession};
}
function expectBoth(name,env,wanted,source){
 const webToken=env.getWeb()?.access_token||null;
 const extToken=env.box.get(STORE)?.access_token||null;
 assert.equal(webToken,wanted,name+' Web');
 assert.equal(extToken,wanted,name+' Add-on');
 if(source)assert.equal(env.box.get(MANUAL)?.source,source,name+' logout source');
 console.log('PASS '+name);
}
async function run(){
 const ext=await create(A,A);
 await ext.chrome.storage.local.set({
  [STORE]:null,
  [SYNC]:{state:'signed_out',session:null,syncedAt:Date.now(),
    source:'extension',explicitLogout:true},
  [MANUAL]:{at:Date.now(),userId:A.user.id,source:'extension'}
 });
 await ext.settle();
 expectBoth('Add-on logout -> Web logout',ext,null,'extension');
 ext.win.postMessage({source:'autotax-web-auth-v1',type:'push',state:'signed_in',
  session:A,syncedAt:Date.now()+1000});
 await ext.settle();
 expectBoth('stale browser token cannot revive Add-on',ext,null,'extension');
 await ext.client.auth.setSession({access_token:B.access_token});
 ext.win.AutoTaxAuthBridgeExplicitLogin(B);
 await ext.settle();
 expectBoth('explicit Web login -> Add-on login',ext,B.access_token);
 const fromWeb=await create(A,A);
 await fromWeb.client.auth.signOut();
 await fromWeb.settle();
 expectBoth('Web logout -> Add-on logout',fromWeb,null,'web');
 await fromWeb.chrome.storage.local.set({
  [STORE]:B,
  [SYNC]:{state:'signed_in',session:B,syncedAt:Date.now()+1200,
   source:'extension',explicitLogin:true},
  [MANUAL]:null
 });
 await fromWeb.settle();
 expectBoth('explicit Add-on login -> Web login',fromWeb,B.access_token);
 const newTab=await create(A,null);
 await newTab.settle();
 expectBoth('Web existing login seeds new Add-on',newTab,A.access_token);
 const panel=await create(null,A);
 await panel.settle();
 expectBoth('Add-on saved login seeds fresh Web tab',panel,A.access_token);
 console.log('PASS 7/7 Web↔Add-on auth regression scenarios');
}
run().catch(err=>{console.error(err);process.exitCode=1});
