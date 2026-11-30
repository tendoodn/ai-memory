import test from 'node:test';
import assert from 'node:assert/strict';
import {setup,sess,uid,other,S,P,clone,deferred,settle,until} from './native-harness.mjs';
test('native refresh on migration, canonical ACK and no extra passive writes',async()=>{
 const x=setup(),p=x.panel();assert.equal(x.authority().active,false);
 assert.equal(await p.api.refreshToken(),true);assert.equal(p.api.session().access_token,'fresh-panel');assert.equal(x.data[S].access_token,'fresh-panel');assert.equal(x.authority().active,true);assert.equal(x.writes.length,1);
 const msg=p.refreshMessages()[0];assert.equal(msg.p0.baseRevision,0);assert.match(msg.p0.epoch,/^legacy:/);assert.equal(msg.intent,'refresh');
 const count=x.writes.length;assert.equal((await x.dispatch({type:'autotax-auth-commit-v12',state:'signed_in',session:clone(x.data[S]),syncedAt:1800000000100})).status,'unchanged');assert.equal(x.writes.length,count);
});
test('legacy stale token rejected; native authority read restricted',async()=>{
 const x=setup(),p=x.panel();await p.login(sess(uid,'current'));const q=x.authority(),before=x.writes.length;
 const r=await x.dispatch({type:'autotax-auth-commit-v12',state:'signed_in',session:sess(uid,'stale'),syncedAt:1800000000120});
 assert.equal(r.status,'upgrade_required');assert.equal(x.data[S].access_token,'current');assert.equal(x.writes.length,before);assert.deepEqual(x.authority(),q);
 for(const sender of [{id:'fixture',url:'https://tracuuhoadon.top/'},{id:'other',url:'chrome-extension://fixture/index.html'},{id:'fixture',url:'chrome-extension://fixture/index.html.fake'}]){
  const result=await x.dispatch({type:'autotax-p0-native-authority-v1'},sender);assert.equal(result.ok,false);assert.equal(result.session,undefined)
 }
});
test('network failure retains stored session',async()=>{
 const x=setup(),p=x.panel();p.settings.refresh=async()=>{throw Error('offline')};
 assert.equal(await p.api.refreshToken(),false);assert.equal(x.data[S].access_token,'initial');assert.equal(p.api.session().access_token,'initial');assert.equal(x.writes.length,0);
});
for(const events of ['early','late'])test('commit before publish, storage '+events+' ACK',async()=>{
 const x=setup({events}),p=x.panel(),ack=deferred();p.settings.ack=async(r,m)=>m.intent==='refresh'?ack.promise.then(()=>r):r;
 const refresh=p.api.refreshToken();await until(()=>x.writes.length===1,'durable commit');await settle();
 try{assert.equal(x.data[S].access_token,'fresh-panel');assert.equal(p.api.session().access_token,'initial');assert(!x.emitted.some(e=>e.session?.access_token==='fresh-panel'));}finally{ack.resolve();}
 assert.equal(await refresh,true);await x.flush();assert.equal(p.api.session().access_token,'fresh-panel');assert.equal(x.writes.length,1);
});
test('lost ACK resends exact action, one write',async()=>{
 const x=setup(),p=x.panel();let n=0;p.settings.ack=async(r,m)=>{if(m.intent==='refresh'&&++n===1)throw Error('lost ACK');return r};
 assert.equal(await p.api.refreshToken(),true);const m=p.refreshMessages();assert.equal(m.length,2);assert.deepEqual(m[0],m[1]);assert.equal(x.writes.length,1);assert.equal(p.api.session().access_token,'fresh-panel');
});
test('native explicit login/logout',async()=>{
 const x=setup({initial:null}),p=x.panel();await p.login(sess(uid,'native-login'));assert.equal(p.api.session()?.access_token,'native-login');assert.equal(x.data[S]?.access_token,'native-login');const e=x.authority().epoch;
 await p.api.performLogout();assert.equal(p.api.session(),null);assert.equal(x.data[S],null);assert.equal(x.authority().state,'signed_out');assert.notEqual(x.authority().epoch,e);
 assert(x.messages.some(x=>x.msg.explicitLogin&&x.msg.p0));assert(x.messages.some(x=>x.msg.explicitLogout&&x.msg.p0&&x.msg.userId===uid));
});
test('status/check gets entitlement and identity without passive write',async()=>{
 const x=setup(),p=x.panel();p.settings.user=async()=>({...x.data[S].user,app_metadata:{test:'fresh'}});
 const result=await p.api.check();assert.equal(result.allowed,true);assert.equal(p.api.session().user.app_metadata.test,'fresh');assert.equal(x.writes.length,0);
});
test('ordinary password change commits verified token before PUT',async()=>{
 const x=setup(),p=x.panel();p.el('lic-current-password').value='old-password';p.el('lic-new-password').value='new-password1';p.settings.login=async()=>sess(uid,'password-verified');
 await p.api.changePassword();assert.equal(x.data[S].access_token,'password-verified');assert.equal(p.api.session().access_token,'password-verified');
 const put=x.requests.find(r=>r.kind==='/auth/v1/user'&&r.method==='PUT');assert.equal(put?.token,'Bearer password-verified');assert.equal(x.writes.length,1);
});
test('forced password reset canonically logs out',async()=>{
 const x=setup({initial:sess(uid,'forced',{autotax_force_password_change:true})}),p=x.panel();p.el('lic-forced-password-new').value='password-new1';p.el('lic-forced-password-confirm').value='password-new1';
 await p.api.completeForcedPassword();assert.equal(x.data[S],null);assert.equal(p.api.session(),null);assert.equal(x.authority().state,'signed_out');assert(x.messages.some(x=>x.msg.explicitLogout&&x.msg.p0));
});
test('OTP actual event path commit before publish',async()=>{
 const x=setup({initial:null}),p=x.panel();await p.registerDom();const hold=deferred();p.settings.ack=async(r,m)=>m.explicitLogin?hold.promise.then(()=>r):r;
 const job=p.otpLogin(sess(uid,'otp-verified'));await until(()=>x.writes.length===1,'OTP commit');await settle();try{assert.equal(p.api.session(),null);assert.equal(x.data[S].access_token,'otp-verified');}finally{hold.resolve()}
 await job;assert.equal(p.api.session().access_token,'otp-verified');assert.equal(x.writes.length,1);
});
