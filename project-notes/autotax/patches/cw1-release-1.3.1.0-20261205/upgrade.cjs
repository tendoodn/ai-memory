const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const path=require('node:path');
const {chromium}=require('playwright');
const dir=process.argv[2];
const ext=path.join(dir,'ext');
const id='mkiaplokedmdchiblhfgjgopbfnibhij';
async function check(version, original) {
 const context=await chromium.launchPersistentContext(path.join(dir,'profile'),{
  executablePath:'/usr/bin/chromium',chromiumSandbox:true,headless:true, timeout:12000,
  ignoreDefaultArgs:['--disable-extensions'],
  proxy:{server:'http://127.0.0.1:9'},
  args:['--disable-extensions-except='+ext,'--load-extension='+ext]
 });
 try {
  const extensionPage=await context.newPage();
  await extensionPage.goto('chrome://extensions/');
  console.log('Installed extensions:', await extensionPage.locator('extensions-item').count());
  const candidate=await context.newPage();
  const launch=await candidate.goto('chrome-extension://'+id+'/manifest.json').catch(error=>({status:()=>error.message}));
  console.log('Extension manifest navigation:', launch?.status());
  const worker=context.serviceWorkers().find(w=>w.url().startsWith('chrome-extension://'+id+'/'))||
   await context.waitForEvent('serviceworker',{predicate:w=>w.url().startsWith('chrome-extension://'+id+'/'),timeout:12000});
  const actual=await worker.evaluate(async original=>{
   if(original){
    await chrome.storage.local.set({cw1_version_test:'synthetic-local'});
    await chrome.storage.sync.set({cw1_version_test:'synthetic-sync'});
   }
   const [local,sync]=await Promise.all([chrome.storage.local.get('cw1_version_test'),chrome.storage.sync.get('cw1_version_test')]);
   const manifest=chrome.runtime.getManifest();
   return {id:chrome.runtime.id, version:manifest.version, display:manifest.version_name,local:local.cw1_version_test,sync:sync.cw1_version_test};
  },original);
  assert.deepEqual(actual,{id,version,display:original?'1.3.0.4.18':'1.3.1.0',local:'synthetic-local',sync:'synthetic-sync'});
  console.log(JSON.stringify({chromium:context.browser().version(), ...actual, status:'PASS'}));
 }finally{await context.close();}
}
(async()=>{
 await check('1.3.0.28',true);
 for(const name of ['index.html','manifest.json','autotax-contract.js']){
  await fs.copyFile(path.join(dir,'new',name),path.join(ext,name));
 }
 await check('1.3.1.0',false);
})().catch(error=>{console.error(error);process.exitCode=1;});
