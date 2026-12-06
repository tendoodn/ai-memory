const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {readFile}=require('node:fs/promises');
const {createServer}=require('node:http');
const {once}=require('node:events');
const {resolve}=require('node:path');
const {chromium}=require('playwright');
const dist=resolve(process.argv[2]),src=resolve(process.argv[3]);
const policy={
 '/dieu-khoan-su-dung/':'c91828e75da54093111cb43f5797d508830267d95ce58e0b9d3e561f55246187',
 '/chinh-sach-bao-mat/':'c51462006e16d21291292ef077eef5f1c27218c4e69c1e316f543295dbecfe80',
 '/chinh-sach-thanh-toan-va-hoan-tien/':'40d150574d68b6cc1994204b0867eee891fd7c9c81035f66b9e8f1c306a2d055'
};
const allowed=new Set(['/','/lite/','/hddt/',...Object.keys(policy),'/assets/legal-policy-p2.css']);
const server=createServer(async(req,res)=>{
 const url=new URL(req.url,'http://localhost').pathname;
 if(!allowed.has(url)){res.writeHead(404);res.end();return;}
 const path=url.endsWith('/')?url+'index.html':url;
 const file=resolve(dist,'.'+path);
 const data=await readFile(file,'utf8');
 res.writeHead(200,{'Content-Type':path.endsWith('.css')?'text/css':'text/html; charset=utf-8'}).end(data);
});
const sha=text=>createHash('sha256').update(text).digest('hex');
(async()=>{
 server.listen(0,'127.0.0.1');
 await once(server,'listening');
 const origin='http://127.0.0.1:'+server.address().port;
 const b=await chromium.launch({executablePath:'/usr/bin/chromium',chromiumSandbox:true});
 try{
  for(const viewport of [{width:390,height:844},{width:1280,height:900}]){
   const page=await b.newPage({viewport,javaScriptEnabled:false});
   await page.route('**/*',r=>r.request().url().startsWith(origin+'/')?r.continue():r.abort());
   for(const [route,expected] of Object.entries(policy)){
    assert.equal((await page.goto(origin+route,{timeout:10000})).status(),200);
    assert.equal(await page.locator('meta[name="robots"]').getAttribute('content'),'noindex,nofollow');
    const text=(await page.locator('section h2, section p').evaluateAll(nodes=>nodes.map(n=>n.textContent))).join('\n')+'\n';
    assert.equal(sha(text),expected,route+' built');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),route+' viewport overflow');
    const html=await readFile(resolve(src,'.'+route+'index.html'),'utf8');
    await page.setContent(html);
    const source=(await page.locator('section h2, section p').evaluateAll(nodes=>nodes.map(n=>n.textContent))).join('\n')+'\n';
    assert.equal(sha(source),expected,route+' source');
    console.log(JSON.stringify({route,width:viewport.width,status:'PASS',bodySha256:expected, chromium:b.version()}));
   }
   await page.close();
  }
 }finally{await b.close();}
})().catch(error=>{console.error(error);process.exitCode=1;}).finally(()=>server.close());
