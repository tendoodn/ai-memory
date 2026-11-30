import vm from 'node:vm';
// Scheduler excerpts from tax 7aa7d0b3. Business functions and browser are mocked.
const tendoo = "const TRACK_DELAY_MS=250;\nlet trackTimer=null,trackInterval=null,lastTrackAt=-Infinity;\nconst trackOwnedSelector='#autotax-ai-price-warning,#autotax-ai-nh-notice';\nconst trackOwnedNode=node=>{\n const el=node?.nodeType===1?node:node?.parentElement;\n return !!el?.closest?.(trackOwnedSelector);\n};\nfunction trackOwnedMutation(record){\n if(trackOwnedNode(record.target))return true;\n const nodes=[...record.addedNodes,...record.removedNodes];\n return nodes.length>0&&nodes.every(trackOwnedNode);\n}\n// Throttle passive scans, not native click handlers or in-flight transactions.\nfunction runTrack(){\n if(document.hidden)return;\n lastTrackAt=Date.now();\n track();\n}\nfunction queueTrack(){\n if(document.hidden||trackTimer!==null)return;\n trackTimer=setTimeout(()=>{\n  trackTimer=null;\n  runTrack();\n },TRACK_DELAY_MS);\n}\nconst trackObserver=new MutationObserver(records=>{\n if(records.length&&records.every(trackOwnedMutation))return;\n queueTrack();\n});\nfunction syncTrackVisibility(){\n if(document.hidden){\n  trackObserver.disconnect();\n  if(trackTimer!==null)clearTimeout(trackTimer);\n  if(trackInterval!==null)clearInterval(trackInterval);\n  trackTimer=trackInterval=null;\n  return;\n }\n if(trackInterval!==null)return;\n trackObserver.observe(document.documentElement,{childList:true,subtree:true});\n trackInterval=setInterval(()=>{\n  if(trackTimer===null&&Date.now()-lastTrackAt>=TRACK_DELAY_MS)runTrack();\n },1300);\n runTrack();\n}\ndocument.addEventListener('visibilitychange',syncTrackVisibility);\nsyncTrackVisibility();";
const mini = "let scheduled=false;function refresh(){if(document.hidden||scheduled)return;scheduled=true;requestAnimationFrame(()=>{scheduled=false;if(document.hidden)return;captcha();ensure()})}new MutationObserver(refresh).observe(document.documentElement,{subtree:true,childList:true,attributes:true,attributeFilter:['src','class','disabled','aria-disabled','aria-selected','style']});document.addEventListener('visibilitychange',()=>{if(!document.hidden)auth().then(refresh)});document.addEventListener('focusin',refresh);window.addEventListener('message',e=>{if(e.source!==window||e.origin!==location.origin||e.data?.type!=='AT_MINI_PROFILE')return;const n=String(e.data.mst||'');const next=/^(?:\\d{10}|\\d{12}|\\d{13})$/.test(n)?n:'';if(next!==portalMst){portalMst=next;portalStopped=false;authEpoch++;entitled=false;authAt=0;marked.clear();if(active)active.reject(Error('Phiên Cổng Thuế đã thay đổi.'));refresh();Promise.resolve(checking).then(()=>auth(true)).then(refresh);}else if(next&&e.data.verified===true&&portalStopped&&!busy){portalStopped=false;authAt=0;auth(true).then(refresh);}});window.postMessage({type:'AT_MINI_PROFILE_REQUEST'},location.origin);chrome.storage.onChanged.addListener((changes,area)=>{if(area==='local'&&changes.autotax_license_session_v1){authEpoch++;entitled=false;authAt=0;refresh();Promise.resolve(checking).then(()=>auth(true)).then(refresh);}});matchMedia('(prefers-color-scheme: dark)').addEventListener?.('change',refresh);if(!document.hidden)auth().then(refresh);if(!standalone)setInterval(()=>{if(!document.hidden)auth().then(()=>{if(entitled&&status?.textContent==='Đăng nhập AutoTax và kiểm tra gói sử dụng.')setStatus('');buttons();refresh()})},10000);";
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
 let otpUiTimer=null;
 function syncOtpUiTimer(){
  if(authScreen!=='otp'||document.hidden||session?.access_token){
   if(otpUiTimer!==null){clearInterval(otpUiTimer);otpUiTimer=null}
   return;
  }
  // Recompute from otpSentAt, including after a hidden tab becomes visible.
  updateOtpButtons();
  if(otpUiTimer===null)otpUiTimer=setInterval(syncOtpUiTimer,1000);
 }
 document.addEventListener('visibilitychange',syncOtpUiTimer);
syncOtpUiTimer();`;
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
