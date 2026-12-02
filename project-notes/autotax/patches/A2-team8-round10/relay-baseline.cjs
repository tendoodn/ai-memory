const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const src=fs.readFileSync(__dirname+'/web-auth-sync.js');
const blob=crypto.createHash('sha1').update(`blob ${src.length}\0`).update(src).digest('hex');
assert.equal(blob,'575ffa51824c9349d75a4e1f2606e8f5f4342b5e');
const STORE='autotax_license_session_v1',SYNC='autotax_auth_sync_v1',MST='autotax_selected_mst_sync_v124g',WEB='autotax-web-auth-v1',origin='https://tracuuhoadon.top',uid='11111111-1111-4111-8111-111111111111',mst='1234567890';
const clone=structuredClone,flush=async()=>{for(let i=0;i<4;i++)await new Promise(setImmediate)};
async function setup(){
 const counters={storageGet:0,storageSet:0,statePosts:0,mstPosts:0,credentialMessages:0,otherMessages:0};
 const st={[STORE]:{access_token:'fixture',refresh_token:'fixture-refresh',user:{id:uid}},[MST]:{userId:uid,mst,syncedAt:100}};
 const winEvents={},docEvents={},storageEvents=[];
 const add=(reg,k,fn)=>(reg[k]??=[]).push(fn),emit=(reg,k,e)=>{for(const fn of reg[k]??[])fn(e)};
 const window={addEventListener:(k,f)=>add(winEvents,k,f),postMessage(m){if(m.type==='state')counters.statePosts++;if(m.type==='mst-state')counters.mstPosts++}};
 const document={hidden:false,addEventListener:(k,f)=>add(docEvents,k,f)};
 const chrome={runtime:{id:'fixture-extension',async sendMessage(m){if(m.type==='autotax-web-cache-owned-mst-password')counters.credentialMessages++;else counters.otherMessages++;return {ok:true,applied:true}}},storage:{local:{async get(keys){counters.storageGet++;return Object.fromEntries((Array.isArray(keys)?keys:[keys]).map(k=>[k,clone(st[k])]))},async set(values){counters.storageSet++;let changes={};for(const [k,v] of Object.entries(values)){changes[k]={oldValue:clone(st[k]),newValue:clone(v)};st[k]=clone(v)}for(const f of storageEvents)f(changes,'local')}},onChanged:{addListener:f=>storageEvents.push(f)}}};
 const context=vm.createContext({window,document,chrome,location:{origin},console,Date});
 vm.runInContext(src.toString('utf8'),context,{filename:'web-auth-sync.js',timeout:1000});await flush();
 return {counters,reset:()=>Object.keys(counters).forEach(k=>counters[k]=0),message:data=>emit(winEvents,'message',{source:window,origin,data:{source:WEB,...data}}),page:()=>emit(winEvents,'pageshow',{}),visibility:()=>emit(docEvents,'visibilitychange',{}),document};
}
(async()=>{
 console.log(JSON.stringify({node:process.version,sourceBlob:blob,mode:'actual R85 relay; isolated VM; mock chrome storage/runtime; no network; event counts only'}));
 let x=await setup();console.log(JSON.stringify({case:'startup',...x.counters}));assert.equal(x.counters.storageGet,2);x.reset();
 for(let i=0;i<20;i++){x.message({type:'pull'});x.page();x.visibility()}await flush();console.log(JSON.stringify({case:'20 pull+20 pageshow+20 visible events, one owner unchanged',...x.counters}));assert.deepEqual(x.counters,{storageGet:120,storageSet:0,statePosts:60,mstPosts:60,credentialMessages:0,otherMessages:0});
 x.reset();for(let i=0;i<20;i++){x.message({type:'mst-push',userId:uid,mst,syncedAt:101+i});await flush()}console.log(JSON.stringify({case:'20 same MST pushes with increasing timestamps',...x.counters}));assert.deepEqual(x.counters,{storageGet:60,storageSet:20,statePosts:0,mstPosts:20,credentialMessages:20,otherMessages:0});
 x.reset();for(let i=0;i<20;i++){x.message({type:'mst-push',userId:uid,mst,syncedAt:120});await flush()}console.log(JSON.stringify({case:'20 identical MST pushes with same timestamp',...x.counters}));assert.deepEqual(x.counters,{storageGet:40,storageSet:0,statePosts:0,mstPosts:0,credentialMessages:0,otherMessages:0});
 x.reset();for(let i=0;i<20;i++)x.message({type:'mst-password-updated',userId:uid,mst});await flush();console.log(JSON.stringify({case:'20 same owner/MST credential-update notifications',...x.counters}));assert.deepEqual(x.counters,{storageGet:20,storageSet:0,statePosts:0,mstPosts:0,credentialMessages:20,otherMessages:0});
 x.reset();x.document.hidden=true;for(let i=0;i<20;i++)x.visibility();await flush();console.log(JSON.stringify({case:'20 hidden visibility events',...x.counters}));assert.equal(x.counters.storageGet,0);
 console.log('6/6 baseline count assertions PASS; performance reduction, candidate behavior, actual Chrome/network/permission NOT_RUN. No source edit.');
})().catch(e=>{console.error(e);process.exitCode=1});
