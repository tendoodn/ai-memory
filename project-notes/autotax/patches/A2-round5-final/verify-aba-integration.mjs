import test from 'node:test';
import assert from 'node:assert/strict';
import {setup,sess,uid,other,S,P,clone,deferred,settle,until} from './native-harness.mjs';
test('old refresh after logout/relogin same owner + restart, storage delayed',async()=>{
 const x=setup({events:'late'}),a=x.panel('old'),b=x.panel('current'),http=deferred();a.settings.refresh=()=>http.promise;
 const pending=a.api.refreshToken();await until(()=>x.refreshCount()===1,'old HTTP');
 await b.api.performLogout();await b.login(sess(uid,'new-login'));assert.equal(x.data[S].access_token,'new-login');x.restart();
 http.resolve(sess(uid,'old-native-refresh'));assert.equal(await pending,false);assert.equal(x.data[S].access_token,'new-login');assert.notEqual(a.api.session()?.access_token,'old-native-refresh');await x.flush();assert.equal(a.api.session()?.access_token,'new-login');
});
test('logout during refresh, early events',async()=>{
 const x=setup(),a=x.panel(),http=deferred();a.settings.refresh=()=>http.promise;const pending=a.api.refreshToken();await until(()=>x.refreshCount()===1,'HTTP');await a.api.performLogout();http.resolve(sess(uid,'old'));assert.equal(await pending,false);assert.equal(x.data[S],null);assert.equal(a.api.session(),null)
});
test('A to B to A, held HTTP, delayed events, restart',async()=>{
 const x=setup({events:'late'}),a=x.panel('old'),b=x.panel('current'),http=deferred();a.settings.refresh=()=>http.promise;
 const pending=a.api.refreshToken();await until(()=>x.refreshCount()===1,'old HTTP');await b.login(sess(other,'B'));await b.login(sess(uid,'new-A'));x.restart();http.resolve(sess(uid,'old-A'));
 assert.equal(await pending,false);assert.equal(x.data[S].access_token,'new-A');assert.notEqual(a.api.session()?.access_token,'old-A');await x.flush();assert.equal(a.api.session()?.access_token,'new-A')
});
test('two native panels share lock, second adopts canonical rotated token',async()=>{
 const x=setup(),a=x.panel('a');await a.login(sess(uid,'active'));const b=x.panel('b'),http=deferred();a.settings.refresh=()=>http.promise;b.settings.refresh=async()=>{throw Error('unexpected second network rotation')};
 const aJob=a.api.refreshToken(),bJob=b.api.refreshToken();await until(()=>x.refreshCount()===1,'first refresh');await settle();try{assert.equal(x.refreshCount(),1);}finally{http.resolve(sess(uid,'rotated'))}
 assert.equal(await aJob,true);assert.equal(await bJob,true);assert.equal(x.refreshCount(),1);assert.equal(a.api.session().refresh_token,'R-rotated');assert.equal(b.api.session().refresh_token,'R-rotated');assert.equal(x.lockLog.length,2)
});
test('CAS conflict after Web MST action, no restamp',async()=>{
 const x=setup({events:'late'}),a=x.panel(),http=deferred();a.settings.refresh=()=>http.promise;
 const pending=a.api.refreshToken();await until(()=>x.refreshCount()===1,'HTTP');await x.webMst();http.resolve(sess(uid,'candidate'));assert.equal(await pending,false);assert.equal(x.data[S].access_token,'initial');assert.equal(a.api.session().access_token,'initial');assert.equal(a.refreshMessages().length,1);assert.equal(x.writes.length,1)
});
test('old ACK arrives after newer same-owner login',async()=>{
 const x=setup(),a=x.panel('old'),b=x.panel('new'),held=deferred();a.settings.ack=async(r,m)=>m.intent==='refresh'?held.promise.then(()=>r):r;
 const pending=a.api.refreshToken();await until(()=>x.data[S].access_token==='fresh-old','commit');await settle();
 try{assert.equal(a.api.session().access_token,'initial');await b.login(sess(uid,'new-login'));await settle();}finally{held.resolve()}
 assert.equal(await pending,false);assert.equal(x.data[S].access_token,'new-login');assert.equal(a.api.session().access_token,'new-login');assert(!x.emitted.some(e=>e.name==='old'&&e.session?.access_token==='fresh-old'));
});
test('old network failure cannot adopt new login as successful refresh',async()=>{
 const x=setup({events:'late'}),a=x.panel('old'),b=x.panel('new'),http=deferred();a.settings.refresh=()=>http.promise;
 const pending=a.api.refreshToken();await until(()=>x.refreshCount()===1,'HTTP');await b.api.performLogout();await b.login(sess(uid,'new-login'));http.reject(Error('old refresh token rejected'));
 assert.equal(await pending,false);assert.equal(x.data[S].access_token,'new-login');assert.notEqual(a.api.session()?.access_token,'new-login');await x.flush();assert.equal(a.api.session()?.access_token,'new-login');
});
test('replay actual native refresh after new login and restart',async()=>{
 const x=setup(),a=x.panel();assert(await a.api.refreshToken());const old=a.refreshMessages()[0];await a.login(sess(uid,'new'));const before=x.writes.length;x.restart();const ack=await x.dispatch(old);assert.equal(ack.status,'conflict');assert.equal(x.writes.length,before);assert.equal(x.data[S].access_token,'new')
});
test('held status entitlement after same-owner relogin cannot grant old result',async()=>{
 const x=setup({events:'late'}),a=x.panel('old'),b=x.panel('new'),hold=deferred();a.settings.status=()=>hold.promise;
 const pending=a.api.status();await until(()=>x.requests.some(r=>r.name==='old'&&r.kind.includes('my_entitlements')),'status HTTP');await b.login(sess(uid,'new-login'));hold.resolve({allowed:true,old:true});
 const result=await pending;assert.equal(result?.allowed,false);assert.equal(a.api.license()?.old,undefined);await x.flush();assert.equal(a.api.session()?.access_token,'new-login')
});
test('forced reset stale completion cannot logout new same-owner login',async()=>{
 const x=setup({events:'late',initial:sess(uid,'forced',{autotax_force_password_change:true})}),a=x.panel('old'),b=x.panel('new'),hold=deferred();
 a.el('lic-forced-password-new').value='password-new1';a.el('lic-forced-password-confirm').value='password-new1';a.settings.reset=()=>hold.promise;
 const pending=a.api.completeForcedPassword();await until(()=>x.requests.some(r=>r.name==='old'&&r.kind.includes('admin-password-reset')),'reset HTTP');await b.login(sess(uid,'new-login'));hold.resolve({ok:true});await pending;assert.equal(x.data[S].access_token,'new-login');assert(!x.messages.some(m=>m.name==='old'&&m.msg.explicitLogout));
});

test('early migration epoch change cancels pending native result before send',async()=>{
 const x=setup(),a=x.panel(),http=deferred();a.settings.refresh=()=>http.promise;
 const pending=a.api.refreshToken();await until(()=>x.refreshCount()===1,'HTTP');await x.webMst();await settle();http.resolve(sess(uid,'candidate'));
 assert.equal(await pending,false);assert.equal(x.data[S].access_token,'initial');assert.equal(a.api.session().access_token,'initial');assert.equal(a.refreshMessages().length,0);assert.equal(x.writes.length,1);
});
