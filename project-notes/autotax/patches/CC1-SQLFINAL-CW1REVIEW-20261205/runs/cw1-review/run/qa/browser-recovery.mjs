import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import vm from 'node:vm';
const { chromium }=createRequire(import.meta.url)('playwright');
import { createBroker } from '../web/supabase/functions/autotax-vault-broker-v1/broker.mjs';
import { createDeviceVerifier } from '../web/supabase/functions/autotax-vault-broker-v1/device.mjs';
import { createWorkerKek } from '../web/cloudflare/vault-key-service/kek.mjs';
import { deviceGrant } from '../web/cloudflare/vault-key-service/issuer/device-route.mjs';

const site='https://tracuuhoadon.top',rp=new URL(site).hostname;
const ext='mkiaplokedmdchiblhfgjgopbfnibhij';
const issuer='cw1-synthetic-issuer';
const owner=crypto.randomUUID(),other=crypto.randomUUID(),session=crypto.randomUUID();
const b64=x=>Buffer.from(x).toString('base64'),b64u=x=>Buffer.from(x).toString('base64url');
const enc=new TextEncoder(),dec=new TextDecoder();
const hash=async x=>Buffer.from(await crypto.subtle.digest('SHA-256',x)).toString('hex');
const keyData=crypto.getRandomValues(new Uint8Array(32));
const key=await crypto.subtle.importKey('raw',keyData,'AES-GCM',false,['encrypt','decrypt']);
const iv=crypto.getRandomValues(new Uint8Array(12));
const password='synthetic MST password only';
const protectedMst='1234567890',unownedMst='1234567891';
const ciphertext=b64(await crypto.subtle.encrypt({name:'AES-GCM',iv},key,enc.encode(password)));
let epoch=3, signCounter=0;
const row=mst=>({mst,iv:b64(iv),ciphertext,identity_iv:null,identity_ciphertext:null});
const rows=[row(protectedMst),row(unownedMst)];
const snapshot=()=>({epoch,rows,legacy:[]});
const signed=await crypto.subtle.generateKey({name:'ECDSA',namedCurve:'P-256'},true,['sign','verify']);
const sessions=new Map();
const makeSession=(sub=owner,sid=session,aal='aal2')=>{
 const bearer='fixture.'+b64u(JSON.stringify({sub,session_id:sid,aal,exp:Math.floor(Date.now()/1000)+600}))+'.fixture';
 sessions.set(bearer,{id:sub});
 return {user:{id:sub},access_token:bearer,refresh_token:'fixture-never-persisted'};
};
const active=makeSession(),token=active.access_token;
const tickets=new Map(),pending=new Map();
const kek=createWorkerKek({environment:'staging',active:'v1',
 secret:JSON.stringify({v1:b64(crypto.getRandomValues(new Uint8Array(32)))})});
const envelope=await kek.wrap(keyData,enc.encode('autotax-mst-vault-broker:v1:'+owner+':'+epoch));
keyData.fill(0);
let live=true,credential=null,eligible=true;
const calls=[];
function check(sub,sid,version){
 if(!live||sub!==owner||sid!==session||version!==epoch)throw Error('Synthetic scope ended');
}
const db=async (op,sub,sid,version,data)=>{
 check(sub,sid,version);calls.push('broker:'+op);
 if(op==='check')return true;
 if(op==='issue'){
  assert.equal(data.purpose,'recover');
  const binding={challenge:data.id,owner:sub,session:sid,epoch:version,purpose:data.purpose,
   publicKeyHash:await hash(Buffer.from(data.public_key,'base64'))};
  pending.set(data.id,{...data,binding,expiresAt:Date.now()+90000});
  return true;
 }
 if(op==='consume'){
  const p=pending.get(data.id);
  if(!p||p.nonce_hash!==data.nonce_hash||p.expiresAt<Date.now())throw Error('Synthetic nonce consumed');
  pending.delete(data.id);
  return {...p,envelope};
 }
 throw Error('Unexpected broker operation');
};
const broker=createBroker({origins:[site],db,kms:kek,authenticate:async bearer=>sessions.get(bearer),
 snapshot,verifyDevice:createDeviceVerifier({issuer,publicKey:b64(await crypto.subtle.exportKey('spki',signed.publicKey))})});
const issuerEnv={AUTOTAX_VAULT_DEVICE_ISSUER:issuer,
 AUTOTAX_VAULT_GRANT_SIGNING_KEY:b64(await crypto.subtle.exportKey('pkcs8',signed.privateKey)),
 AUTOTAX_VAULT_CEREMONY_STORE:{async fetch(request){
  const op=new URL(request.url).pathname.split('/').at(-1),{args:[arg]}=await request.json();
  if(op==='pendingBinding'){
   const record=pending.get(arg.challenge);
   return Response.json(record?{...record.binding,expiresAt:record.expiresAt}:null);
  }
  if(op==='trustedCredentials')return Response.json(eligible?[credential]:[]);
  if(op==='credential')return Response.json(credential);
  if(op==='issue'){tickets.set(arg.ticket,arg);return Response.json(true);}
  if(op==='read')return Response.json(tickets.get(arg)||null);
  if(op==='consumeAuthorized'){
   if(!live||arg.binding.epoch!==epoch||credential.counter!==arg.previousCounter||!tickets.delete(arg.ticket))
    return Response.json(false);
   credential.counter=arg.newCounter;
   signCounter++;
   return Response.json(true);
  }
  throw Error('Unexpected synthetic ceremony operation');
 }}};
const issuerPath='/api/autotax-vault-device-proof-v1';
const assets=new Map();
for(const [path,mime] of [['/vault-proof/index.html','text/html'],['/autotax-contract.js','application/javascript'],
 ['/vault-proof/ceremony.mjs','application/javascript'],['/vault-device-proof-web-v1.mjs','application/javascript'],
 ['/vault-device-proof-adapter-v1.mjs','application/javascript'],['/profile-credential.js','application/javascript']]){
 assets.set(path,{mime,content:await readFile(new URL('../web/docs'+path,import.meta.url),'utf8')});
}
const engineText=await readFile(new URL('../web/docs/mst-vault-v2.js',import.meta.url),'utf8');
const contract=assets.get('/autotax-contract.js').content;
const contentScript=await readFile(new URL('../addon/web-auth-sync.js',import.meta.url),'utf8');
const CSP="default-src 'none'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'";
const bound=new URL('/vault-proof/',site).href;
const browser=await chromium.launch({executablePath:process.env.CW1_CHROMIUM||'/usr/bin/chromium',chromiumSandbox:true});
const context=await browser.newContext({serviceWorkers:'block'});
const result=[];
let webSession=null;
let request,browserGrant;
const homeStorage='sb-lggtdlxztweyyzdcjkbg-auth-token';
const storageScript=await readFile(new URL('../addon/secure-storage.js',import.meta.url),'utf8');

try{
 await context.route('**/*',async route=>{
  const req=route.request(),url=new URL(req.url());
  if(url.origin!==site)return route.abort();
  if(url.pathname===issuerPath){
   const body=req.postData(),action=JSON.parse(body).action;
   calls.push('issuer:'+action);
   const response=await deviceGrant(new Request(req.url(),{method:req.method(),headers:await req.allHeaders(),body}),
    issuerEnv,{origin:site,authenticate:async bearer=>sessions.get(bearer),db});
   return route.fulfill({status:response.status,headers:Object.fromEntries(response.headers),body:await response.text()});
  }
  if(url.pathname==='/fixture-addon-storage.js')return route.fulfill({contentType:'application/javascript',body:storageScript});
  if(['/fixture-register','/fixture-web'].includes(url.pathname))return route.fulfill({contentType:'text/html',
   body:'<!doctype html><title>AutoTax synthetic fixture</title>'});
  const path=url.pathname==='/vault-proof/'?'/vault-proof/index.html':url.pathname;
  const asset=assets.get(path);
  if(!asset)return route.fulfill({status:404,body:''});
  return route.fulfill({headers:{'content-type':asset.mime,...(url.pathname==='/vault-proof/'?
   {'content-security-policy':CSP,'cache-control':'no-store'}:{})},body:asset.content});
 });
 const page=await context.newPage();
 const cdp=await context.newCDPSession(page);
 await cdp.send('WebAuthn.enable');
 const {authenticatorId}=await cdp.send('WebAuthn.addVirtualAuthenticator',{options:{
  protocol:'ctap2',transport:'internal',hasResidentKey:true,hasUserVerification:true,
  isUserVerified:true,automaticPresenceSimulation:true,
 }});
 await page.goto(site+'/fixture-register');
 const registered=await page.evaluate(async ({rp,owner})=>{
  const credential=await navigator.credentials.create({publicKey:{
   rp:{id:rp,name:'AutoTax fixture'},user:{id:new TextEncoder().encode(owner),name:'synthetic',displayName:'synthetic'},
   challenge:crypto.getRandomValues(new Uint8Array(32)),pubKeyCredParams:[{type:'public-key',alg:-7}],
   authenticatorSelection:{residentKey:'required',userVerification:'required'},timeout:5000,
  }});
  return credential.id;
 },{rp,owner});
 const virtual=(await cdp.send('WebAuthn.getCredentials',{authenticatorId})).credentials[0];
 const priv=await crypto.subtle.importKey('pkcs8',Buffer.from(virtual.privateKey,'base64'),
  {name:'ECDSA',namedCurve:'P-256'},true,['sign']);
 const {x,y}=await crypto.subtle.exportKey('jwk',priv);
 const cose=Buffer.concat([Buffer.from([0xa5,1,2,3,0x26,0x20,1,0x21,0x58,0x20]),
  Buffer.from(x,'base64url'),Buffer.from([0x22,0x58,0x20]),Buffer.from(y,'base64url')]);
 credential={id:registered,owner,active:true,enrollmentTrust:'independently-approved',
  deviceType:'singleDevice',backedUp:false,revision:1,counter:0,cosePublicKey:b64u(cose),userHandle:b64u(enc.encode(owner))};
 await page.exposeBinding('fixtureExtensionMessage',(_source,extension,message)=>{
  assert.equal(extension,ext);
  assert.equal(message.id,request.id);
  // The transport boundary is tested separately against actual worker source.
  if(message.type.endsWith(':claim'))return {ok:true,binding:request.binding,until:Date.now()+18000};
  if(message.type.endsWith(':finish')){
   assert.deepEqual(Object.keys(message).sort(),['grant','id','type']);
   browserGrant=message.grant;
   return {ok:true};
  }
  return {ok:true};
 });
 await page.exposeBinding('fixtureBrowserInputs',()=>({relay:active,webSession}));
 await page.addInitScript({content:`
 if(location.pathname==='/vault-proof/'){
  const wrapped=globalThis.chrome||{};
  globalThis.chrome=wrapped;
  wrapped.runtime={id:${JSON.stringify(ext)},sendMessage:(...args)=>window.fixtureExtensionMessage(...args)};
  const data=window.fixtureBrowserInputs();
  wrapped.storage={local:{get:async()=>{const {relay}=await data;return {autotax_license_session_v1:relay};}},onChanged:{addListener(){}}};
  void data.then(({webSession})=>{
   if(webSession)localStorage.setItem(${JSON.stringify(homeStorage)},JSON.stringify(webSession));
   else localStorage.removeItem(${JSON.stringify(homeStorage)});
  });
  ${contract}
  ${contentScript}
 }`});

 const scopeOf=binding=>({owner,session,epoch:binding.epoch,aal:'aal2',generation:1,token});
 async function nativeProof(mode,binding,authority,signal){
  await authority();
  if(mode==='web'){
   await page.goto(site+'/fixture-web');
   return page.evaluate(async ({binding,scope})=>
    (await import('/vault-device-proof-web-v1.mjs')).proveVaultDevice(binding,async()=>scope),
   {binding,scope:scopeOf(binding)});
  }
  request={id:crypto.randomUUID(),binding};browserGrant=null;
  await page.goto(site+'/fixture-register');
  await page.goto(bound+'#'+request.id);
  if(mode==='cancel')await page.getByRole('button',{name:'Hủy'}).click();
  const element=page.locator('#status');
  await page.waitForFunction(()=>document.querySelector('#cancel')?.hidden,null,{timeout:18000});
  if(!browserGrant)throw Error(await element.textContent());
  signal.throwIfAborted();
  return browserGrant;
 }

 function vault(mode,{access=token,proof=nativeProof,legacy=false}={}){
  let complete=0,generation=1,now=Date.now();
  class Clock extends Date{static now(){return now;}}
  const globals={crypto,TextEncoder,TextDecoder,atob,btoa,AbortController,Date:Clock};
  vm.runInNewContext(engineText,globals);
  const localKeys=new Map(),saved=new Map();
  if(legacy)localKeys.set(owner,key);
  const engine=globals.AutoTaxMstVaultV2.create({
   context:async()=>({userId:owner,token:access}),generation:()=>generation,
   keyOp:async (slot,op,data)=>{
    if(op==='get')return localKeys.get(slot);
    if(op==='set')localKeys.set(slot,data);
    if(op==='delete')localKeys.delete(slot);
   },
   uncrypt:async (local,row)=>dec.decode(await crypto.subtle.decrypt(
    {name:'AES-GCM',iv:Buffer.from(row.iv,'base64')},local,Buffer.from(row.ciphertext,'base64'))),
   rpc:async(ctx,name)=>{
    assert.equal(name,'autotax_vault_snapshot_v2');
    return snapshot();
   },
   broker:async(ctx,body)=>{
    if(body.action==='complete')complete++;
    const response=await broker(new Request(site+'/api/autotax-vault-broker-v1',{method:'POST',
     headers:{Origin:site,Authorization:'Bearer '+ctx.token},body:JSON.stringify(body)}));
    if(!response.ok){const data=await response.json();throw Error(data.code);}
    return response.json();
   },
   deviceProof:async(...args)=>{
    try{return await proof(mode,...args);}
    catch(error){if(process.env.CW1_DEBUG)console.error(mode,error.message);throw error;}
   },
  });
  return {engine,saved,complete:()=>complete,localKeys,age:ms=>{now+=ms;},invalidate(){
   generation++;engine.lock();
  },restore:()=>engine.run('restore',[owner,new Set([protectedMst]),async(mst,value,guard)=>{
   await guard();saved.set(mst,value);return true;
  }])};
 }
 for(const mode of ['web','web-before-addon','addon-before-web','relay-only']){
  webSession=mode==='web-before-addon'?active:null;
  const fixture=vault(mode);
  assert.equal((await fixture.restore()).value,1,mode);
  assert.deepEqual([...fixture.saved],[[protectedMst,password]]);
  assert.equal(fixture.localKeys.get(owner+':vault-v2:'+epoch).extractable,false);
  assert.equal(fixture.complete(),1);
  result.push({case:mode,status:'PASS',localWrites:fixture.saved.size});
 }
 await page.goto(site+'/fixture-web');
 await page.addScriptTag({url:site+'/profile-credential.js'});
 await page.addScriptTag({url:site+'/fixture-addon-storage.js'});
 const stored=await page.evaluate(async ({owner,mst,other,password})=>{
  const noop=async()=>{};
  const web=window.AutoTaxProfileVault,addon=window.DemoSecureStorage;
  const addonKey='gdt:'+owner+':'+mst;
  const webWrite=await web.cacheFromCloud(owner,mst,password,noop);
  const addonWrite=await addon.setItemIfAbsent(addonKey,password,noop);
  const noOverwrite=!(await web.cacheFromCloud(owner,mst,'replacement',noop))&&
   !(await addon.setItemIfAbsent(addonKey,'replacement',noop));
  function stored(db,store,id){
   return new Promise((resolve,reject)=>{
    const req=indexedDB.open(db);
    req.onerror=()=>reject(req.error);
    req.onsuccess=()=>{
     const value=req.result.transaction(store).objectStore(store).get(id);
     value.onsuccess=()=>resolve(value.result);value.onerror=()=>reject(value.error);
    };
   });
  }
  const content=await Promise.all([
   stored('autotax_gdt_device_credentials_v2','credentials',owner+':'+mst),
   stored('autotax_demo_auth_v1','values',addonKey),
  ]);
  return {webWrite,addonWrite,noOverwrite,encrypted:content.every(row=>row.iv.length===12&&row.data.length>password.length),
   readsMatch:await web.get(owner,mst)===password&&await addon.getItem(addonKey)===password,
   otherEmpty:!(await web.get(other,mst))&&!(await addon.getItem('gdt:'+other+':'+mst))};
 },{owner,mst:protectedMst,other,password});
 assert.deepEqual(stored,{webWrite:true,addonWrite:true,noOverwrite:true,encrypted:true,readsMatch:true,otherEmpty:true});
 result.push({case:'web-and-addon-encrypted-indexeddb-readback',status:'PASS'});
 const noAuth=makeSession(owner,session,'aal1');
 const weak=vault('web',{access:noAuth.access_token});
 await assert.rejects(weak.restore(),{code:'MST_VAULT_LOCKED'});
 assert.equal(weak.complete(),0);
 result.push({case:'aal1-no-release',status:'PASS'});

 webSession=makeSession(other,crypto.randomUUID());
 const mismatch=vault('different-web-owner');
 await assert.rejects(mismatch.restore(),{code:'MST_VAULT_LOCKED'});
 assert.equal(mismatch.complete(),0);
 result.push({case:'different-web-owner',status:'PASS'});
 webSession=null;

 eligible=false;
 const noCredential=vault('no-enrolled-credential');
 await assert.rejects(noCredential.restore(),{code:'MST_VAULT_LOCKED'});
 assert.equal(noCredential.complete(),0);
 eligible=true;
 result.push({case:'no-enrolled-credential',status:'PASS'});
 await cdp.send('WebAuthn.setAutomaticPresenceSimulation',{authenticatorId,enabled:false});
 const cancelled=vault('cancel');
 await assert.rejects(cancelled.restore(),{code:'MST_VAULT_LOCKED'});
 assert.equal(cancelled.complete(),0);
 await cdp.send('WebAuthn.setAutomaticPresenceSimulation',{authenticatorId,enabled:true});
 result.push({case:'explicit-cancel',status:'PASS'});

 for(const change of ['logout','epoch-change']){
  const fixture=vault('web',{proof:async(...args)=>{
   const grant=await nativeProof(...args);
   if(change==='logout'){fixture.invalidate();live=false;}
   else epoch++;
   return grant;
  }});
  await assert.rejects(fixture.restore(),{code:'MST_VAULT_LOCKED'});
  assert.equal(fixture.saved.size,0);
  assert.equal(fixture.complete(),change==='logout'?0:1);
  live=true;epoch=3;
  result.push({case:change,status:'PASS'});
 }
 const inherited=vault('legacy',{legacy:true,proof:()=>assert.fail('Legacy valid key requested a passkey')});
 assert.equal((await inherited.restore()).value,1);
 assert.equal(inherited.complete(),0);
 result.push({case:'legacy-key-preserved',status:'PASS'});

 let finish,count=0;
 const shared=vault('web',{proof:async(...args)=>{
  count++;
  await new Promise(resolve=>{finish=resolve;});
  return nativeProof(...args);
 }});
 const first=shared.restore();
 for(let i=0;!finish&&i<300;i++)await new Promise(resolve=>setTimeout(resolve,10));
 assert.equal(typeof finish,'function');
 shared.age(17000);
 const second=shared.restore();
 await new Promise(resolve=>setTimeout(resolve,50));
 assert.equal(count,1);
 finish();await Promise.all([first,second]);
 assert.equal(shared.complete(),1);
 result.push({case:'dedupe-across-15s-while-passkey-pending',status:'PASS'});

 assert.equal(signCounter,7);
 console.log(JSON.stringify({browser:browser.version(),kind:'Chromium WebAuthn, virtual authenticator, synthetic DB/auth and adapted extension messaging',
  cases:result,issuerGrants:signCounter,requests:calls},null,2));
} catch(error){
 console.error(JSON.stringify({cases:result,calls,issuerGrants:signCounter}));
 throw error;
} finally{
 await browser.close();
}
