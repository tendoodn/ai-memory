import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {setImmediate as tick} from 'node:timers/promises';
const root=process.env.WEB_ROOT||'/tmp/a5r/web-final';
const LOGIN='docs/signin/signin-auth-v1.js',R28='docs/signin/r28/signin-auth-v1.js';
const candidate={user:{id:'owner-a',email:'fixture@example.test'},access_token:'synthetic-a',refresh_token:'synthetic-r'};
function between(s,a,b){const i=s.indexOf(a),j=s.indexOf(b,i+a.length);assert(i>=0&&j>i,a);return s.slice(i,j)}
function fixture(path,kind){
 const src=fs.readFileSync(root+'/'+path,'utf8'),els=new Map(),handlers=new Map(),events=[];
 const $=id=>{if(!els.has(id))els.set(id,{value:'',textContent:'',hidden:false,disabled:false,addEventListener:(n,f)=>handlers.set(id+':'+n,f)});return els.get(id)};
 $('webLoginEmail').value=kind==='username'?'fixture-user':candidate.user.email;$('webLoginPassword').value='synthetic';$('webOtpCode').value='123456';
 const stage={auth:{signInWithPassword:async()=>{events.push('stage-email');return {data:{session:candidate}}},setSession:async()=>{events.push('stage-username');return {data:{session:candidate}}},verifyOtp:async()=>{events.push('stage-otp');return {data:{session:candidate}}}}};
 let resolve,reject;const ack=new Promise((a,b)=>{resolve=a;reject=b}),ticket={client:stage};
 const window={AutoTaxAuthBridgeBeginLogin:async()=>{events.push('begin');return ticket},AutoTaxAuthBridgeCancelLogin:t=>{assert.equal(t,ticket);events.push('cancel')},AutoTaxAuthBridgeExplicitLogin:async(s,t)=>{assert.equal(s,candidate);assert.equal(t,ticket);events.push('await-ack');return ack},AutoTaxSharedMstVault:{unlockForLogin:async()=>events.push('vault')}};
 const sharedCall=()=>{events.push('unexpected-shared-auth');return {data:{session:candidate}}};
 const context={window,$,client:{auth:{signInWithPassword:sharedCall,setSession:sharedCall,verifyOtp:sharedCall}},authFlow:{usernameSession:async()=>({access_token:candidate.access_token,refresh_token:candidate.refresh_token})},loginPending:false,otpRequestPending:false,otpBusy:false,activeScreen:'webResetSentDialog',otpEmail:candidate.user.email,otpType:'signup',otpCooldown(){},message:(id,v,b)=>{if(b)events.push('error:'+v)},errorText:e=>e.message,saveEmail:()=>events.push('save-email'),proceed:()=>events.push('navigate'),setTimeout,clearTimeout,console};
 const helpers=between(src,'function beginLogin()','\n function message(');
 const handler=kind==='otp'?between(src,"$('webOtpForm')?.addEventListener","$('webOtpResend')?.addEventListener"):between(src,"$('webLoginForm')?.addEventListener","$('webSignupForm')?.addEventListener");
 vm.runInNewContext(helpers+'\n'+handler,context,{filename:path+' actual producer'});
 return {events,resolve,reject,start:()=>handlers.get((kind==='otp'?'webOtpForm':'webLoginForm')+':submit')({preventDefault(){}})};
}
async function until(f){for(let i=0;i<100;i++){if(f())return;await tick()}throw Error('no staged ACK')}
for(const [path,kind] of [[LOGIN,'email'],[LOGIN,'username'],[R28,'email'],[R28,'username'],[R28,'otp']]){
 test(path+' '+kind+' awaits ACK before navigation or shared auth',async()=>{
  const x=fixture(path,kind),p=x.start();await until(()=>x.events.includes('await-ack'));
  assert.equal(x.events.includes('navigate'),false);assert.equal(x.events.includes('save-email'),false);assert.equal(x.events.includes('unexpected-shared-auth'),false);
  x.resolve(candidate);await p;assert.equal(x.events.filter(e=>e==='navigate').length,1);assert.equal(x.events.includes('save-email'),true);
 });
 test(path+' '+kind+' rejected ACK does not navigate',async()=>{
  const x=fixture(path,kind),p=x.start();await until(()=>x.events.includes('await-ack'));x.reject(Error('account_conflict'));await p;
  assert.equal(x.events.includes('navigate'),false);assert.equal(x.events.includes('save-email'),false);assert.equal(x.events.includes('unexpected-shared-auth'),false);assert(x.events.includes('error:account_conflict'));
 });
}
