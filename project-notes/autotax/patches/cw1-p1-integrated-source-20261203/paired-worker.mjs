import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import readline from 'node:readline';

const src=fs.readFileSync(process.env.CW1_PAIR_BACKGROUND,'utf8');
const start=src.indexOf("const SESSION_STORE=");
const end=src.indexOf("function commitWebMst(",start);
assert(start>=0&&end>start);
const unit=src.slice(start,end);
const owner='00000000-0000-4000-8000-000000000001';
const other='00000000-0000-4000-8000-000000000002';
const extension='fixture-extension-id';
const native={id:extension,url:'chrome-extension://'+extension+'/index.html'};
const web={id:extension,url:'https://tracuuhoadon.top/signin/'};
const key='autotax_license_session_v1';
const sync='autotax_auth_sync_v1';
const signout='autotax_extension_explicit_logout_v12412';

function harness(fetch){
 const store={};
 let listener;
 const ctx=vm.createContext({
  chrome:{runtime:{id:extension,getURL:x=>'chrome-extension://'+extension+'/'+x,
   onMessage:{addListener:callback=>{listener=callback}}},
  storage:{local:{get:async keys=>structuredClone(Object.fromEntries(keys.map(k=>[k,store[k]]))),
   set:async next=>Object.assign(store,structuredClone(next))}}},
  fetch,globalFixture:store,crypto,URL,TextEncoder,AbortSignal,atob,
  AutoTaxContract:{supabase:{url:'https://fixture.invalid',publishableKey:'synthetic'}}
 });
 vm.runInContext(unit+'\nfunction viewFixture(){return p0Snapshot(globalFixture)}',ctx,{filename:'background-auth-slice.js'});
 const state=()=>structuredClone(ctx.viewFixture());
 const send=(message,sender=web)=>new Promise(resolve=>{
  const wait=listener(message,sender,resolve);
  if(wait===undefined)resolve(undefined);
 });
 return {store,state,send};
}
function action(a,extras){
 return {type:'autotax-auth-commit-v12',syncedAt:Date.now(),...extras,
  p0:{version:1,epoch:a.epoch,baseRevision:a.revision,actionId:crypto.randomUUID()}};
}
function refreshParams(a,current){
 return {type:'autotax-p0-refresh-v1',epoch:a.epoch,ownerId:a.ownerId,accessToken:current.access_token,refreshToken:current.refresh_token};
}
function session(id=owner, rev=1, sid='synthetic-session'){
 const token='fixture.'+Buffer.from(JSON.stringify({session_id:sid,rev})).toString('base64url')+'.fixture';
 return {user:{id},access_token:token,refresh_token:'fixture:'+rev,expires_at:Math.floor(Date.now()/1000)+3600};
}
function reply(payload){
 return {ok:true,json:async()=>payload};
}
async function bootWorker(fetch){
 const h=harness(fetch);
 const initial=await h.send(action(h.state(),{state:'signed_in',explicitLogin:true,session:session()}));
 assert(initial.ok);
 return h;
}

const worker=harness(async()=>{throw Error('Worker fixture may not access network')});
readline.createInterface({input:process.stdin}).on('line',async line=>{
 let value;
 try{
  const input=JSON.parse(line);
  if(input.op==='seed'){
   const extra={state:'signed_in',session:input.session,explicitLogin:true};
   value=await worker.send(input.canonical?action(worker.state(),extra):
    {type:'autotax-auth-commit-v12',syncedAt:Date.now(),...extra});
  }else if(input.op==='get'){
   value=Object.fromEntries(input.keys.map(k=>[k,worker.store[k]]));
  }else if(input.op==='inspect')value=worker.state();
  else if(input.op==='message')value=await worker.send(input.message);
  process.stdout.write(JSON.stringify({value:value??null})+'\n');
 }catch(error){process.stdout.write(JSON.stringify({error:String(error)})+'\n')}
});
