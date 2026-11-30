import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const src=fs.readFileSync(process.argv[2]+'/docs/customer.js','utf8');
const between=(a,b)=>{const i=src.indexOf(a),j=src.indexOf(b,i);assert(i>=0&&j>i);return src.slice(i,j)};
const handler=between('async function action(id,fn){','$("passwordOpenBtn").addEventListener');
const observer=between("client.auth.onAuthStateChange((event,session)=>{\n if(event==='SIGNED_OUT')",'\nrefresh();');
const session=(id='A',token='one')=>({user:{id},access_token:token,refresh_token:'r-'+token});
const auth=(epoch='a',revision=1,state='signed_in',ownerId='A')=>({active:true,epoch,revision,state,ownerId});
const defer=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b});return{promise,resolve,reject}};
const tick=()=>new Promise(r=>setImmediate(r));
function setup({mode='true',legacy=false,missing=false,missingContext=false}={}){
 let s=session(),a=legacy?null:auth(),login=1,callback,authCb,hide,reads=0,bridgeCalls=0,local=0,closed=0,successClosed=0,navigated=0,readHook,signHook,bridgeHook,cleanup=[],messages=[];
 const els=new Map();const $=id=>{if(!els.has(id))els.set(id,{disabled:false,textContent:id==='logoutBtn'?'Đăng xuất':'',hidden:false,addEventListener:(_,f)=>{if(id==='logoutBtn')callback=f}});return els.get(id)};
 const confirm=()=>{if(!legacy)a=auth('out',2,'signed_out','');return true};
 const w={addEventListener:(e,f)=>{if(e==='pagehide')hide=f},AutoTaxAuthBridgeLogoutContext:()=>({login,blocked:false,authority:a?{...a}:null}),AutoTaxAuthBridgeExplicitLogout:async()=>{bridgeCalls++;if(bridgeHook)return bridgeHook();if(mode==='reject')throw Error('transport');return mode==='true'?confirm():mode==='malformed'?{ok:true}:false}};
 if(missing)delete w.AutoTaxAuthBridgeExplicitLogout;
 if(missingContext)delete w.AutoTaxAuthBridgeLogoutContext;
 const set=(event,value)=>{s=value;authCb?.(event,value)};
 const ctx=vm.createContext({$,window:w,client:{auth:{getSession:async()=>{reads++;if(readHook)return readHook(reads);return{data:{session:s},error:null}},signOut:async o=>{assert.equal(o.scope,'local');local++;if(signHook)return signHook();set('SIGNED_OUT',null);return{error:null}},onAuthStateChange:f=>authCb=f}},location:{replace:p=>{assert.equal(p,'/');navigated++}},closePayment:()=>{closed++;cleanup.push('payment')},closePaymentSuccess:()=>{successClosed++;cleanup.push('success')},showMessage:(m,bad,target)=>{messages.push({m,bad,target});$('accountMessage').textContent=m},prettyError:e=>e.message,queueMicrotask,checking:false,state:{},lastQuotaSnapshot:'',paymentOwnerId:'',refresh:async()=>{}});
 vm.runInContext(handler+'\n'+observer,ctx,{filename:'actual customer.js logout/observer'});
 return {click:()=>callback(),el:$,confirm,set,change:(id='B',token='two')=>{login++;if(!legacy)a=auth('new-'+login,login+10,'signed_in',id);set('SIGNED_IN',session(id,token))},epoch:()=>{a=auth('new',10,'signed_in','A')},hide:()=>hide?.(),bridge:f=>bridgeHook=f,read:f=>readHook=f,sign:f=>signHook=f,session:()=>s,stats:()=>({bridgeCalls,local,navigated,closed,successClosed,messages,reads,cleanup})};
}
function retained(x){const o=x.stats();assert.equal(o.local,0);assert.equal(o.navigated,0);assert.equal(o.closed,0);assert.equal(o.successClosed,0);assert(x.session());assert.equal(x.el('logoutBtn').disabled,false);assert.equal(x.el('logoutBtn').textContent,'Thử lại đăng xuất');assert(o.messages.some(m=>m.bad&&/đăng xuất|Đăng xuất/.test(m.m)));}
for(const mode of ['false','reject','malformed'])test('actual caller retains account and retry on '+mode,async()=>{const x=setup({mode});await x.click();retained(x)});
test('missing bridge is failure, never local-only logout',async()=>{const x=setup({missing:true});await x.click();retained(x)});
test('true canonical ACK completes once',async()=>{const x=setup();await x.click();await tick();const o=x.stats();assert.equal(o.bridgeCalls,1);assert.equal(o.local,1);assert.equal(o.navigated,1);assert.equal(x.session(),null);assert.equal(o.closed,1);assert.equal(o.successClosed,1)});
test('true old Add-on ACK completes once',async()=>{const x=setup({legacy:true});await x.click();assert.equal(x.stats().local,1);assert.equal(x.stats().navigated,1)});
test('double click in flight and retry after false',async()=>{const x=setup(),d=defer();x.bridge(()=>d.promise);const p=x.click();await tick();const second=x.click();await tick();const count=x.stats().bridgeCalls;d.resolve(false);await Promise.all([p,second]);assert.equal(count,1);retained(x);x.bridge(()=>x.confirm());await x.click();assert.equal(x.stats().bridgeCalls,2);assert.equal(x.stats().navigated,1)});
test('owner switch while bridge pending ignores old true',async()=>{const x=setup(),d=defer();x.bridge(()=>d.promise);const p=x.click();await tick();x.change();d.resolve(true);await p;assert.equal(x.stats().local,0);assert.equal(x.stats().navigated,0);assert.equal(x.session().user.id,'B')});
test('same owner new epoch while bridge pending ignores old true',async()=>{const x=setup(),d=defer();x.bridge(()=>d.promise);const p=x.click();await tick();x.change('A','new');d.resolve(true);await p;assert.equal(x.stats().local,0);assert.equal(x.stats().navigated,0);assert.equal(x.session().access_token,'new')});
test('new canonical epoch while post-ACK read pending rejects cleanup',async()=>{const x=setup(),d=defer();x.read(n=>n===2?d.promise:{data:{session:x.session()}});const p=x.click();await tick();x.epoch();d.resolve({data:{session:x.session()}});await p;assert.equal(x.stats().local,0);assert.equal(x.stats().navigated,0)});
test('pagehide invalidates late ACK',async()=>{const x=setup(),d=defer();x.bridge(()=>d.promise);const p=x.click();await tick();x.hide();x.confirm();d.resolve(true);await p;assert.equal(x.stats().local,0);assert.equal(x.stats().navigated,0)});
test('local SDK error after confirmed global ACK retains retry',async()=>{const x=setup();x.sign(()=>({error:Error('SDK local failure')}));await x.click();assert.equal(x.stats().navigated,0);assert(x.session());assert.equal(x.el('logoutBtn').disabled,false);assert(x.stats().messages.some(m=>m.bad));x.sign(()=>{x.set('SIGNED_OUT',null);return{error:null}});await x.click();assert.equal(x.stats().bridgeCalls,1);assert.equal(x.stats().local,2);assert.equal(x.stats().navigated,1)});
test('bridge already applied confirmed local signout avoids duplicate SDK call',async()=>{const x=setup();x.bridge(()=>{x.confirm();x.set('SIGNED_OUT',null);return true});await x.click();assert.equal(x.stats().local,0);assert.equal(x.stats().navigated,1)});
test('new session during local SDK await cannot navigate or clear new payment',async()=>{const x=setup(),d=defer();x.sign(()=>d.promise);const p=x.click();await tick();x.change('B');d.resolve({error:null});await p;assert.equal(x.stats().navigated,0);assert.equal(x.stats().closed,0);assert.equal(x.session().user.id,'B')});
test('initial read error does not send logout',async()=>{const x=setup();x.read(()=>({error:Error('read failed')}));await x.click();retained(x);assert.equal(x.stats().bridgeCalls,0)});

test('old cached bridge without logout context fails closed',async()=>{const x=setup({missingContext:true});await x.click();retained(x);assert.equal(x.stats().bridgeCalls,0)});
test('true ACK while canonical authority stays signed in is not confirmation',async()=>{const x=setup();x.bridge(()=>true);await x.click();retained(x)});
test('failed logout warning cleared on owner switch, new session preserved',async()=>{const x=setup({mode:'false'});await x.click();retained(x);x.change();assert.equal(x.el('logoutBtn').textContent,'Đăng xuất');assert.equal(x.el('accountMessage').textContent,'');assert.equal(x.session().user.id,'B')});
