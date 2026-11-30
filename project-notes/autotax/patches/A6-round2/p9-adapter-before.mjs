import vm from 'node:vm';
// Scheduler excerpts from tax 7aa7d0b3. Business functions and browser are mocked.
const tendoo = `track();new MutationObserver(track).observe(document.documentElement,{childList:true,subtree:true});
setInterval(track,1300);`;
const mini = `let scheduled=false;function refresh(){if(scheduled)return;scheduled=true;requestAnimationFrame(()=>{scheduled=false;captcha();ensure()})}new MutationObserver(refresh).observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['src','class','disabled','aria-disabled','aria-selected','style']});document.addEventListener('visibilitychange',()=>{auth().then(refresh)});document.addEventListener('focusin',refresh);` + `auth().then(refresh);if(!standalone)setInterval(()=>{if(!document.hidden)auth().then(()=>{if(entitled&&status?.textContent==='Đăng nhập AutoTax và kiểm tra gói sử dụng.')setStatus('');buttons();refresh()})},10000);`;
const license = `let lastEntitlementCheck=Date.now();
const refreshOnReturn=()=>{
 if(document.hidden||!session?.access_token||checking||
    document.querySelector('dialog[open]')||
    document.body.classList.contains('autotax-scanning'))return;
 if(Date.now()-lastEntitlementCheck<90000)return;
 lastEntitlementCheck=Date.now();
 void check().catch(error=>console.warn('Chưa cập nhật gói AutoTax:',error.message));
};
document.addEventListener('visibilitychange',refreshOnReturn);
window.addEventListener('focus',refreshOnReturn);
setInterval(refreshOnReturn,120000);
setInterval(()=>{if(authScreen==='otp')updateOtpButtons()},1000);`;
async function run(name, code) {
 let now=0, hidden=false, raf=[], observers=[], timers=[], events={}, counts={};
 const inc=k=>counts[k]=(counts[k]||0)+1;
 const listener=(k,fn)=>(events[k]??=[]).push(fn);
 const doc={get hidden(){return hidden},documentElement:{},body:{classList:{contains:()=>false}},querySelector:()=>null,addEventListener:listener};
 const ctx={document:doc,window:{addEventListener:listener,postMessage:()=>{}},location:{origin:"https://fixture.invalid"},chrome:{storage:{onChanged:{addListener:()=>{}}}},matchMedia:()=>({addEventListener:()=>{}}),console,Date:{now:()=>now},MutationObserver:class{constructor(fn){this.fn=fn}observe(){if(!observers.includes(this.fn))observers.push(this.fn)}disconnect(){observers=observers.filter(fn=>fn!==this.fn)}},requestAnimationFrame:fn=>raf.push(fn),setInterval:(fn,ms)=>{const t={fn,ms,next:now+ms,repeat:true,live:true};timers.push(t);return t},clearInterval:t=>{t.live=false},setTimeout:(fn,ms)=>{const t={fn,ms,next:now+ms,repeat:false,live:true};timers.push(t);return t},clearTimeout:t=>{t.live=false},track:()=>inc('track'),captcha:()=>inc('captcha'),ensure:()=>inc('ensure'),auth:()=>{inc('auth');return Promise.resolve(true)},buttons:()=>inc('buttons'),setStatus:()=>inc('setStatus'),standalone:false,entitled:true,status:null,session:{access_token:'fixture'},checking:false,check:()=>{inc('check');return Promise.resolve()},authScreen:'login',updateOtpButtons:()=>inc('otpUpdate')};
 vm.runInNewContext(code,ctx);
 await Promise.resolve();
 const phases=[];
 for (const [label,duration,hide,mutations] of [['visible-burst',60000,false,true],['hidden-burst',60000,true,true],['visible-idle',120000,false,false]]){
  counts={}; hidden=hide;
  if(label!=='visible-burst'){for(const fn of events.visibilitychange||[])fn();if(!hidden)for(const fn of events.focus||[])fn();await Promise.resolve()}
  for(let end=now+duration;now<end;){now+=10;
   for(const t of [...timers])if(t.live&&now>=t.next){inc('timer_'+t.ms);if(t.repeat)t.next+=t.ms;else t.live=false;t.fn()}
   if(mutations&&now%50===0)for(const fn of observers){inc('observerDelivery');fn([])}
   await Promise.resolve();
   if(!hidden&&now%20===0){const jobs=raf;raf=[];for(const fn of jobs){inc('raf');fn(now)}}
  }
  phases.push({phase:label,ms:duration,...counts});
 }
 console.log(JSON.stringify({name,phases}));
}
console.log('Node',process.version,'| fixture: 20 observer deliveries/s, 50 simulated frames/s, no timer throttling; auth/check stubbed; init excluded from counters');
await run('tendoo',tendoo);await run('mini',mini);await run('license',license);
