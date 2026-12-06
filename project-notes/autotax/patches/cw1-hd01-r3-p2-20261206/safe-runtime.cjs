const assert=require('node:assert/strict');
const vm=require('node:vm');
const {readFileSync}=require('node:fs');
const {join}=require('node:path');
const root=process.argv[2];
function source(file){return readFileSync(join(root,file),'utf8')}
const uid='10000000-0000-4000-8000-000000000001';
const other='10000000-0000-4000-8000-000000000002';
function vaultFixture(){
 let now=1_000_000,owner=uid,reply=null,calls=0;
 class Time extends Date{static now(){return now}}
 const c={TextEncoder,TextDecoder,Date:Time,console};
 vm.createContext(c);vm.runInContext(source('mst-vault-v2.js'),c);
 const vault=c.AutoTaxMstVaultV2.create({
  context:async()=>({userId:owner,token:'session-fixture'}),
  rpc:async()=>{calls++;return reply();},keyOp:async()=>null
 });
 return {vault,setResponse(v){reply=v},advance(n){now+=n},switchOwner(){owner=other;vault.lock()},count:()=>calls};
}
const missing=()=>{throw Object.assign(Error('missing fixture'),{status:404,code:'PGRST202'})};
const rows={epoch:1,rows:[],legacy:[]};
const check=async(name,fn)=>{await fn();console.log(JSON.stringify({name,result:'PASS'}));};
(async()=>{
 await check('initial concurrent requests share one missing capability probe',async()=>{
  const f=vaultFixture();f.setResponse(missing);
  const result=await Promise.all(Array.from({length:8},()=>f.vault.run('unlocked',[])));
  assert.ok(result.every(x=>x.handled===false));assert.equal(f.count(),1);
  for(let ms=30_000;ms<300_000;ms+=30_000){f.advance(30_000);assert.equal((await f.vault.run('unlocked',[])).handled,false);}
  assert.equal(f.count(),1);f.advance(30_000);await f.vault.run('unlocked',[]);assert.equal(f.count(),2);
 });
 await check('established V2 refuses downgrade when RPC becomes missing',async()=>{
  const f=vaultFixture();f.setResponse(()=>rows);assert.equal((await f.vault.run('unlocked',[])).handled,true);
  f.setResponse(missing);await assert.rejects(()=>f.vault.run('unlocked',[]),/missing fixture/);
 });
 await check('unexpected errors fail instead of pretending unsupported',async()=>{
  const f=vaultFixture();f.setResponse(()=>{throw Object.assign(Error('denied fixture'),{status:403})});
  await assert.rejects(()=>f.vault.run('unlocked',[]),/denied fixture/);
 });
 await check('stale first probe cannot seed a new owner cooldown',async()=>{
  const f=vaultFixture();let unfreeze,started;
  const beginning=new Promise(r=>started=r);
  f.setResponse(()=>new Promise((_,reject)=>{unfreeze=reject;started();}));
  const old=f.vault.run('unlocked',[]);await beginning;f.switchOwner();
  f.setResponse(()=>rows);assert.equal((await f.vault.run('unlocked',[])).handled,true);
  unfreeze(Object.assign(Error('missing fixture'),{status:404,code:'PGRST202'}));
  await assert.rejects(old);assert.equal(f.count(),2);
 });
 await check('MTT action returns honest partial warning without a request',async()=>{
  const seen=[];
  const c={URL,URLSearchParams,TextEncoder,TextDecoder,Response,AbortController,DOMException,
   crypto:require('node:crypto').webcrypto,document:{currentScript:null},
   location:{href:'https://test.invalid/web/'}, setTimeout,clearTimeout,setInterval,clearInterval,
   WebTaxTransport:async url=>{seen.push(url);return new Response(JSON.stringify({datas:[],total:0}),{headers:{'content-type':'application/json'}})},
   WebTaxState:{token:'fixture'},
  };
  c.window=c;vm.createContext(c);vm.runInContext(source('web/hddt-api.js'),c);
  const input={tuNgay:'01/12/2026',denNgay:'06/12/2026',kinds:['purchase','sold'],forms:['mtt']};
  const warning=[];const out=await c.HDDT.search({...input,onWarn:x=>warning.push(x)});
  assert.equal(seen.length,0);assert.equal(out.rows.length,0);assert.equal(out.skipped.length,1);
  assert.match(warning[0],/xác minh trực tiếp/);
  const mixed=await c.HDDT.search({...input,kinds:['purchase'],forms:['mtt','hddt']});
  assert.equal(seen.length,1);
  assert.match(seen[0],/\/query\//);
  assert.equal(mixed.skipped.length,1);
  if('listComplete' in mixed)assert.equal(mixed.listComplete,false);

 });
 const webRoot=process.argv[3];
 if(webRoot) await check('idle cadence reduces planned Web reads but keeps explicit refresh paths',async()=>{
  const text=readFileSync(join(webRoot,'web/web.js'),'utf8');
  assert.match(text,/const profileRefreshInterval=120000/);
  assert.match(text,/mstGrantReturnPending=false/);
  assert.match(text,/cloudRestoreRun===run&&account\?\.id===userId/);
  assert.doesNotMatch(text,/if\(cloudRestoreRun&&reason!==/);
  const min=21*60;
  console.log(JSON.stringify({modelOnly:true,seconds:min,rootTicksBefore:Math.floor(min/45),rootTicksAfter:Math.floor(min/120),accountIframeTicksBefore:Math.floor(min/30),accountIframeTicksAfter:Math.floor(min/120)}));
 });
})().catch(e=>{console.error(e);process.exitCode=1;});
