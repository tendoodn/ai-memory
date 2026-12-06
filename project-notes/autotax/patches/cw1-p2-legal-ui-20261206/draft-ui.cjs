const assert=require('node:assert/strict');
const {once}=require('node:events');
const {createServer}=require('node:http');
const fs=require('node:fs/promises');
const {resolve}=require('node:path');
const {chromium}=require('playwright');
const dist=resolve(process.argv[2]);
const route='/dieu-khoan-su-dung/';
const script='/assets/content-protection-v1.js';
const allowed=new Set([route,script,'/assets/autotax-logo-supplied-dark-v4.svg','/assets/autotax-logo-supplied-light-v4.svg']);
const server=createServer(async(req,res)=>{
 const url=new URL(req.url,'http://localhost').pathname;
 if(!allowed.has(url)){res.writeHead(404).end();return;}
 const file=resolve(dist,'.'+url+(url===route?'index.html':''));
 res.writeHead(200,{'Content-Type':url===route?'text/html; charset=utf-8':url===script?'text/javascript':'image/svg+xml'}).end(await fs.readFile(file));
});
(async()=>{
 server.listen(0,'127.0.0.1');
 await once(server,'listening');
 const origin='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',chromiumSandbox:true});
 try {
  for(const [width,height] of [[390,844],[1280,900]]){
   const page=await browser.newPage({viewport:{width,height}});
   await page.route('**/*',r=>r.request().url().startsWith(origin+'/')?r.continue():r.abort());
   assert.equal((await page.goto(origin+route,{timeout:12000})).status(),200);
   assert.equal(await page.locator('meta[name=robots]').getAttribute('content'),'noindex,nofollow');
   assert.match(await page.locator('article .note').innerText(),/CHƯA CÓ HIỆU LỰC/);
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   assert(await page.locator('img').evaluate(i=>i.complete&&i.naturalWidth>0));
   assert.equal(await page.locator('form').count(),0);
   assert.deepEqual(await page.locator('script').evaluateAll(scripts=>scripts.map(s=>new URL(s.src).pathname)),[script]);
   await page.locator('a[href="#thanh-toan"]').click();
   assert.equal(new URL(page.url()).hash,'#thanh-toan');
   console.log(JSON.stringify({width,height,chromium:browser.version(),status:'PASS'}));
   await page.close();
  }
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;}).finally(()=>server.close());
