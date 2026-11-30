import test from 'node:test';
import assert from 'node:assert/strict';
import {setup,sess,uid,other,S,P,settle,deferred,until} from './native-harness.mjs';
const sent=x=>x.messages.filter(m=>m.msg.explicitLogout).map(m=>m.msg);
async function active(events='late'){
 const x=setup({events}),p=x.panel('logout');await p.login(sess(uid,'active'));await x.flush();
 return {x,p};
}
function intercept(p,fn){
 const send=p.ctx.chrome.runtime.sendMessage;
 p.ctx.chrome.runtime.sendMessage=async m=>fn(m,send);
}
for(const events of ['early','late'])test('actual logout conflicts with same-epoch Web MST, safely reconciles '+events,async()=>{
 const {x,p}=await active(events);let first=true;
 intercept(p,async(m,send)=>{if(m.explicitLogout&&first){first=false;assert.equal((await x.webMst()).status,'applied');x.restart()}return send(m)});
 const epoch=x.authority().epoch;await p.api.performLogout();await x.flush();
 assert.equal(x.data[S],null);assert.equal(x.authority().state,'signed_out');assert.equal(p.api.session(),null);
 const actions=sent(x);assert.equal(actions.length,2);assert.equal(actions[0].p0.epoch,epoch);assert.equal(actions[1].p0.epoch,epoch);
 assert.notEqual(actions[0].p0.actionId,actions[1].p0.actionId);assert.equal(actions[1].p0.baseRevision,actions[0].p0.baseRevision+1);
});
test('actual logout cannot rebase onto same-owner new epoch',async()=>{
 const {x,p}=await active();const b=x.panel('new');let first=true;
 intercept(p,async(m,send)=>{if(m.explicitLogout&&first){first=false;await b.login(sess(uid,'new-login'));x.restart()}return send(m)});
 await p.api.performLogout();await x.flush();assert.equal(x.data[S].access_token,'new-login');assert.equal(sent(x).length,1);
 assert.match(p.el('lic-login-status').textContent,/thay đổi|chưa lưu/);
});
test('actual logout cannot rebase onto different owner',async()=>{
 const {x,p}=await active();const b=x.panel('new');let first=true;
 intercept(p,async(m,send)=>{if(m.explicitLogout&&first){first=false;await b.login(sess(other,'new-owner'));x.restart()}return send(m)});
 await p.api.performLogout();await x.flush();assert.equal(x.data[S].user.id,other);assert.equal(sent(x).length,1);
});
test('double lost ACK after durable logout reconciles signed-out without fresh action',async()=>{
 const {x,p}=await active();p.settings.ack=async(r,m)=>{if(m.explicitLogout)throw Error('lost ACK');return r};
 await p.api.performLogout();await x.flush();assert.equal(x.data[S],null);assert.equal(p.api.session(),null);
 const actions=sent(x);assert.equal(actions.length,2);assert.deepEqual(actions[0],actions[1]);
 assert.match(p.el('lic-login-status').textContent,/Đã đăng xuất AutoTax/);
});
test('double transport failure retains retry and never restores same-epoch session',async()=>{
 const {x,p}=await active();let fail=true;
 intercept(p,async(m,send)=>{if(m.explicitLogout&&fail)throw Error('transport offline');return send(m)});
 await p.api.performLogout();assert.equal(p.api.session(),null);assert.equal(x.data[S].access_token,'active');
 await x.webMst();await x.flush();assert.equal(p.api.session(),null);assert.match(p.el('lic-login-status').textContent,/chưa lưu/);
 assert.equal(typeof p.eventsFor.get('generated:button:click'),'function');
 fail=false;await p.api.performLogout();await x.flush();assert.equal(x.data[S],null);assert.equal(p.api.session(),null);
 assert.match(p.el('lic-login-status').textContent,/Đã đăng xuất AutoTax/);
});
test('two consecutive conflicts leave visible failure, explicit retry completes same epoch',async()=>{
 const {x,p}=await active();let remaining=2,n=0;
 intercept(p,async(m,send)=>{if(m.explicitLogout&&remaining>0){remaining--;await x.webMst('123456789'+(++n))}return send(m)});
 await p.api.performLogout();await x.flush();assert.equal(x.data[S].access_token,'active');assert.equal(p.api.session(),null);
 assert.match(p.el('lic-login-status').textContent,/chưa lưu/);assert.equal(sent(x).length,2);
 await p.api.performLogout();await x.flush();assert.equal(x.data[S],null);assert.equal(p.api.session(),null);
});
test('legacy explicit login after activation fails closed without bypass',async()=>{
 const {x}=await active();const before=x.writes.length;
 const r=await x.dispatch({type:'autotax-auth-commit-v12',state:'signed_in',session:sess(other,'old-legacy'),explicitLogin:true,syncedAt:1800000300000},{id:'fixture',url:'https://tracuuhoadon.top/'});
 assert.equal(r.status,'upgrade_required');assert.equal(x.writes.length,before);assert.equal(x.data[S].access_token,'active');
});

test('same-epoch competing native token refresh does not defeat logout',async()=>{
 const {x,p}=await active();const otherPanel=x.panel('refresh');let first=true;
 intercept(p,async(m,send)=>{if(m.explicitLogout&&first){first=false;assert.equal(await otherPanel.api.refreshToken(),true)}return send(m)});
 await p.api.performLogout();await x.flush();assert.equal(x.data[S],null);assert.equal(p.api.session(),null);
 const actions=sent(x);assert.equal(actions.length,2);assert.equal(actions[0].p0.epoch,actions[1].p0.epoch);
});
test('failed initial authority read retains visible retry; real retry click completes',async()=>{
 const {x,p}=await active();let fail=true;
 intercept(p,async(m,send)=>{if(m.type==='autotax-p0-native-authority-v1'&&fail)throw Error('offline');return send(m)});
 await p.api.performLogout();assert.equal(p.api.session(),null);assert.equal(x.data[S].access_token,'active');
 assert.match(p.el('lic-login-status').textContent,/chưa lưu/);assert.equal(sent(x).length,0);
 fail=false;p.eventsFor.get('generated:button:click')();await until(()=>x.data[S]===null,'retry click');await settle();await x.flush();
 assert.equal(p.api.session(),null);assert.match(p.el('lic-login-status').textContent,/Đã đăng xuất AutoTax/);
});
test('superseded logout never clears remembered credentials after new owner login',async()=>{
 const {x,p}=await active();const b=x.panel('new');let first=true,removes=0;
 p.ctx.DemoSecureStorage.removeItem=async()=>{removes++};
 intercept(p,async(m,send)=>{if(m.explicitLogout&&first){first=false;await b.login(sess(other,'new-owner'))}return send(m)});
 await p.api.performLogout();await x.flush();assert.equal(x.data[S].user.id,other);assert.equal(removes,0);
});
test('actual bundled legacy Web producer: preactivation relogin works; activated explicit login cannot downgrade',async()=>{
 const fs=await import('node:fs'),vm=await import('node:vm');
 const origin='https://tracuuhoadon.top',webSender={id:'fixture',url:origin+'/'};
 const bridge=fs.readFileSync('docs/auth-extension-bridge.js','utf8'),relay=fs.readFileSync('official/web-auth-sync.js','utf8');
 for(const versioned of [false,true]){
  const x=setup(),p=x.panel('native');
  if(versioned)await p.login(sess(uid,'activated'));
  const replies=[],handlers=new Map(),values=new Map(),authListeners=[];
  let webSession=x.data[S];
  const window={addEventListener:(n,f)=>{const v=handlers.get(n)||[];v.push(f);handlers.set(n,v)},
   removeEventListener(){},postMessage:m=>queueMicrotask(()=>{for(const f of handlers.get('message')||[])f({source:window,origin,data:m})})};
  const client={auth:{getSession:async()=>({data:{session:webSession}}),
   setSession:async({access_token})=>{webSession=access_token==='new-legacy'?sess(other,'new-legacy'):x.data[S];return {error:null}},
   signOut:async()=>{webSession=null;return {error:null}},
   onAuthStateChange:f=>{authListeners.push(f);queueMicrotask(()=>f('INITIAL_SESSION',webSession));return {data:{subscription:{unsubscribe(){}}}}}}};
  window.AutoTaxSharedClient=client;
  const chrome={runtime:{id:'fixture',sendMessage:async m=>{if(m.type!=='autotax-auth-commit-v12')return {ok:false};
   const r=await x.dispatch(m,webSender);replies.push({m,r});return r}},storage:p.ctx.chrome.storage};
  const c=vm.createContext({window,document:{hidden:false,addEventListener(){},dispatchEvent(){},getElementById(){return null}},location:{origin},
   chrome,localStorage:{getItem:k=>values.get(k)||null,setItem:(k,v)=>values.set(k,String(v)),removeItem:k=>values.delete(k)},
   queueMicrotask,setTimeout:()=>0,clearTimeout(){},URL,console,Date:class extends Date{static now(){return 1800000000200}},CustomEvent:class{constructor(t,o){this.type=t;this.detail=o?.detail}}});
  vm.runInContext(relay,c);vm.runInContext(bridge,c);await settle();
  if(!versioned){
   await x.dispatch({type:'autotax-auth-commit-v12',state:'signed_out',explicitLogout:true,syncedAt:1800000000200},{id:'fixture',url:'chrome-extension://fixture/index.html'});await settle();
  }
  const before=x.writes.length;webSession=sess(other,'new-legacy');window.AutoTaxAuthBridgeExplicitLogin(webSession);await settle(70);
  const login=replies.findLast(z=>z.m.explicitLogin);
  assert(login,'actual legacy producer sent explicit login');
  if(versioned){assert.equal(login.r.status,'upgrade_required');assert.equal(x.writes.length,before);assert.equal(x.data[S].access_token,'activated')}
  else{assert.equal(x.data[S]?.access_token,'new-legacy');assert.equal(x.authority().active,false)}
 }
});
