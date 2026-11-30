import assert from 'node:assert/strict';
import vm from 'node:vm';
// Exact unmodified poll excerpt, official/license.js 135733e3 lines 511, 590–629.
const poll=`function paymentStatusPollMs(hidden){return hidden?15000:5000}
let statusPollBusy=false,lastStatusPollAt=0;
timer=setInterval(async()=>{
 if(epoch!==paymentEpoch)return;
 if(!inline){
  const remain=Number.isFinite(expires)?Math.max(0,Math.ceil((expires-Date.now())/1000)):600;
  $('lic-qr-countdown').textContent='QR còn hiệu lực: '+String(Math.floor(remain/60)).padStart(2,'0')+':'+String(remain%60).padStart(2,'0');
 }
 if(statusPollBusy||Date.now()-lastStatusPollAt<paymentStatusPollMs(document.hidden))return;
 statusPollBusy=true;lastStatusPollAt=Date.now();
 try{
  const order=await rpc('addon_my_order_status',{p_order_id:d.order.order_id});
  if(epoch!==paymentEpoch)return;
  if(order?.status==='paid'){
   if(inline)closePayment(true);
   else{
    clearInterval(timer);timer=null;img.hidden=true;
    info.textContent='✓ Thanh toán thành công! Gói '+code+' đã kích hoạt. Bấm Đóng QR để thoát.';
    $('lic-qr-countdown').textContent='Đã xác nhận thanh toán thành công';
    $('lic-coupon-apply').disabled=true;
   }
   await check();
   notify('Thanh toán thành công, gói '+code+' đã được kích hoạt.');
   if(inline){
    data365Active=true;
    if($('tendooData365Buy'))$('tendooData365Buy').hidden=true;
    document.dispatchEvent(new CustomEvent('autotax-data365-active'));
   }
   return;
  }
  if(['cancelled','failed','refunded'].includes(order?.status)){
   if(inline)closePayment(true);else{clearInterval(timer);timer=null;img.hidden=true;info.textContent='Đơn không còn hiệu lực ('+order.status+'). Bấm Đóng QR để thoát.';}
   notify('Đơn không còn hiệu lực: '+order.status);return;
  }
  if(Number.isFinite(expires)&&Date.now()>expires){
   if(inline)closePayment(true);else{clearInterval(timer);timer=null;img.hidden=true;info.textContent='QR đã hết hạn 10 phút. Không sử dụng mã cũ. Bấm Đóng QR để thoát.';$('lic-qr-countdown').textContent='QR đã hết hạn';}
   notify('QR đã hết hạn 10 phút. Tạo đơn mới nếu chưa thanh toán.');
  }
 }catch(error){if(epoch===paymentEpoch)notify('Đang chờ thanh toán: '+error.message)}
 finally{statusPollBusy=false}
},5000);`;
function make(hidden=false,expiry=1e6){let now=100000,fn=null,els={},calls=[],notifications=[],checks=0;const c=vm.createContext({Date:{now:()=>now},document:{hidden},inline:false,epoch:1,paymentEpoch:1,timer:null,expires:expiry,img:{hidden:false},info:{textContent:''},code:'FIXTURE',d:{order:{order_id:'fake-order'}},$:(id)=>els[id]??={},setInterval:(f,ms)=>{assert.equal(ms,5000);fn=f;return 1},clearInterval:()=>{fn=null},rpc:(name,args)=>new Promise(resolve=>calls.push({name,args,resolve,at:now})),check:async()=>checks++,notify:s=>notifications.push(s)});vm.runInContext(poll,c);return {c,calls,els,notifications,checks:()=>checks,live:()=>!!fn,tick:()=>{now+=5000;return fn?.()}}}
let f=make(true),p=f.tick();assert.equal(f.calls.length,1);f.calls[0].resolve({status:'pending'});await p;await f.tick();await f.tick();assert.equal(f.calls.length,1);p=f.tick();assert.equal(f.calls.length,2);f.calls.at(-1).resolve({status:'pending'});await p;assert.equal(f.calls[1].at-f.calls[0].at,15000);f.c.document.hidden=false;p=f.tick();assert.equal(f.calls.length,3);f.calls.at(-1).resolve({status:'pending'});await p;assert.equal(f.calls[2].at-f.calls[1].at,5000);console.log('PASS QR hidden 15s / visible 5s cadence (after initial poll)');
f=make();p=f.tick();await f.tick();await f.tick();assert.equal(f.calls.length,1);f.calls[0].resolve({status:'paid'});await p;assert.equal(f.live(),false);assert.equal(f.checks(),1);assert.equal(f.els['lic-qr-countdown'].textContent,'Đã xác nhận thanh toán thành công');console.log('PASS QR slow RPC busy guard and paid confirmation');
f=make(false,100001);p=f.tick();f.calls[0].resolve({status:'pending'});await p;assert.equal(f.live(),false);assert.equal(f.els['lic-qr-countdown'].textContent,'QR đã hết hạn');assert.equal(f.checks(),0);console.log('PASS QR expiry without false paid confirmation');
f=make();p=f.tick();f.c.paymentEpoch=2;f.calls[0].resolve({status:'paid'});await p;assert.equal(f.checks(),0);assert.notEqual(f.els['lic-qr-countdown'].textContent,'Đã xác nhận thanh toán thành công');console.log('PASS QR stale payment epoch ignored');
console.log('TOTAL 4 PASS — unchanged QR poll excerpt with mocked RPC, not real payment');
