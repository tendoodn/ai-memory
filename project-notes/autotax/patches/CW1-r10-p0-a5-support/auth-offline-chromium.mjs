import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import {resolve,sep} from 'node:path';
const require=createRequire(import.meta.url);
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const files=process.argv.slice(2).map(dir=>resolve(dir,'docs'));
assert.equal(files.length,2);
const bridge='/auth-extension-bridge.js?v=20261130-w1-auth-mst-p0';
const contract='/autotax-contract.js?v=1.3.0.1';
async function start(root){
 const server=createServer(async(req,res)=>{
  const path=new URL(req.url,'http://127.0.0.1').pathname;
  if(['/probe.html','/lite/probe.html'].includes(path)){
   res.setHeader('Content-Type','text/html');res.end('<!doctype html><title>SW asset lab</title>');return;
  }
  const target=resolve(root,'.'+path);
  if(!target.startsWith(root+sep)){res.writeHead(404).end();return;}
  try{const data=await readFile(target);if(path.endsWith('.js'))res.setHeader('Content-Type','text/javascript');res.end(data);}
  catch{res.writeHead(404).end();}
 });
 await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
 return server;
}
const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',headless:true});
try{
 console.log(browser.version());
 for(const [i,root] of files.entries()){
  const server=await start(root);
  try{
   for(const scope of ['/','/lite/']){
    const ctx=await browser.newContext({serviceWorkers:'allow'});
    try{
     const page=await ctx.newPage();
     await page.goto('http://127.0.0.1:'+server.address().port+scope+'probe.html');
     await page.evaluate(async scope=>{
      await navigator.serviceWorker.register(scope+'sw.js',{scope,updateViaCache:'none'});
      await navigator.serviceWorker.ready;
     },scope);
     await page.waitForFunction(()=>!!navigator.serviceWorker.controller);
     const warm=await page.evaluate(async urls=>{
      const statuses=[];
      for(const url of urls)statuses.push((await fetch(url)).status);
      return statuses;
     },[bridge,contract]);
     await page.waitForFunction(async({scope,contract,base})=>{
      const names=await caches.keys();
      const name=names.find(x=>x.startsWith(scope==='/lite/'?'autotax-lite-static-':'autotax-root-static-'));
      if(!name)return false;
      const entry=await (await caches.open(name)).match(contract);
      return !!entry===(base&&scope==='/lite/');
     },{scope,contract,base:i===0});
     await ctx.setOffline(true);
     const offline=await page.evaluate(async urls=>{
      const statuses=[];
      for(const url of urls)statuses.push(await fetch(url).then(r=>r.status,()=>0));
      return statuses;
     },[bridge,contract]);
     assert.deepEqual(warm,[200,200]);
     assert.deepEqual(offline,[200,i===0&&scope==='/lite/'?200:0]);
     const nav=await page.reload();
     assert.equal(nav.status(),503);
     console.log(JSON.stringify({version:i===0?'base':'proposed',scope,bridge,contract,warm,offline,offlineNavigation:nav.status()}));
    }finally{await ctx.close();}
   }
  }finally{await new Promise(ok=>server.close(ok));}
 }
 console.log('PASS targeted browser observations; Lite warm Auth contract asset differs with exact allowlist');
}finally{await browser.close();}
