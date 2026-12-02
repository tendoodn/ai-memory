const {test}=require('node:test');
const assert=require('node:assert/strict');
const {readFileSync}=require('node:fs');
const vm=require('node:vm');

const source=readFileSync(process.env.P0_RELAY||'addon/web-auth-sync.js','utf8');
const STORE='autotax_license_session_v1';
const SYNC='autotax_auth_sync_v1';
const LOGOUT='autotax_extension_explicit_logout_v12412';
const AUTHORITY='autotax_p0_authority_v1';
const OWNER='11111111-1111-4111-8111-111111111111';
const NEXT='22222222-2222-4222-8222-222222222222';
const session=id=>({user:{id},access_token:'synthetic-access',refresh_token:'synthetic-refresh'});
const signedIn=(id,at)=>({[STORE]:session(id),[SYNC]:{state:'signed_in',syncedAt:at,session:session(id)},[LOGOUT]:null});
const signedOut=at=>({[STORE]:null,[SYNC]:{state:'signed_out',syncedAt:at},[LOGOUT]:{at}});
const flush=()=>new Promise(setImmediate);
async function relay(){
 const origin='https://tracuuhoadon.top';
 const listeners={},posts=[],messages=[],pending=[];
 let data=signedIn(OWNER,100),hold=false,reply=()=>({ok:true,applied:true});
 const window={addEventListener:(type,fn)=>{listeners[type]=fn;},postMessage:msg=>posts.push(msg)};
 const chrome={runtime:{id:'synthetic',async sendMessage(msg){messages.push(msg);return reply(msg);}},storage:{
  local:{get(keys){
   const snapshot=Object.fromEntries(keys.map(key=>[key,structuredClone(data[key])]));
   if(!hold)return Promise.resolve(snapshot);
   return new Promise(resolve=>pending.push(()=>resolve(snapshot)));
  }},onChanged:{addListener:fn=>{listeners.storage=fn;}},
 }};
 vm.runInNewContext(source,{window,chrome,document:{hidden:false,addEventListener(){}},location:{origin},console,Date});
 await flush();
 posts.length=0;
 return {posts,messages,hold(value){hold=value;},release(){pending.splice(0).forEach(resolve=>resolve());},
  change(fields){
   const changes=Object.fromEntries(Object.entries(fields).map(([key,value])=>[key,{oldValue:data[key],newValue:value}]));
   data={...data,...fields};
   listeners.storage(changes,'local');
  },
  send(msg){listeners.message({origin,source:window,data:{source:'autotax-web-auth-v1',...msg}});},
  reply(fn){reply=fn;},dispose(){delete chrome.runtime.id;}};
}
const logout={type:'push',state:'signed_out',explicitLogout:true,syncedAt:200,requestId:OWNER};
const update={type:'mst-password-updated',userId:OWNER,mst:'0000000001',syncedAt:100};
const success=e=>e.type==='auth-ack'&&e.ok;
test('late passive read does not publish after durable logout',async()=>{
 const r=await relay();
 r.hold(true);r.send({type:'pull'});r.hold(false);
 r.change(signedOut(200));await flush();
 r.release();await flush();
 assert.deepEqual(r.posts.filter(x=>x.type==='state').map(x=>x.state),['signed_out']);
});
test('owner transition cancels pending credential work',async()=>{
 const r=await relay();
 r.hold(true);r.send(update);r.hold(false);
 r.change(signedIn(NEXT,200));await flush();
 r.release();await flush();
 assert.equal(r.messages.length,0);
});
test('legacy logout returns a correlated negative ACK for a no-op',async()=>{
 const r=await relay();
 r.reply(()=>({ok:true,applied:false}));
 r.send(logout);await flush();
 assert.deepEqual(r.posts.filter(x=>x.type==='auth-ack').map(x=>[x.requestId,x.ok]),[[OWNER,false]]);
});
test('legacy applied logout and durable idempotent logout both acknowledge',async()=>{
 for(const unchanged of [false,true]){
  const r=await relay();
  r.reply(()=>{r.change(signedOut(200));return {ok:true,applied:!unchanged,unchanged};});
  r.send(logout);await flush();
  assert.equal(r.posts.filter(success).length,1);
 }
});
test('legacy applied response cannot confirm a later signed-in snapshot',async()=>{
 const r=await relay();
 r.reply(()=>{r.change(signedIn(NEXT,300));return {ok:true,applied:true};});
 r.send(logout);await flush();
 assert.equal(r.posts.filter(success).length,0);
});
test('two independent same-timestamp credential changes are forwarded',async()=>{
 const r=await relay();
 r.send(update);r.send(update);await flush();
 assert.equal(r.messages.length,2);
});
test('invalidated extension context does not publish a pending read',async()=>{
 const r=await relay();
 r.hold(true);r.send({type:'pull'});r.dispose();
 r.release();await flush();
 assert.equal(r.posts.length,0);
});
test('canonical ACK keeps action correlation and authority from worker',async()=>{
 const r=await relay();
 const p0={actionId:'synthetic-action-1234'};
 const authority={active:true,state:'signed_out',ownerId:'',epoch:'new',revision:5};
 r.reply(()=>({ok:true,applied:true,status:'applied',authority}));
 r.send({...logout,p0});await flush();
 const [ack]=r.posts.filter(x=>x.type==='p0-ack');
 assert.equal(ack.actionId,p0.actionId);
 assert.equal(ack.status,'applied');
 assert.equal(ack.authority,authority);
 assert.equal(r.posts.filter(x=>x.type==='auth-ack').length,0);
});
