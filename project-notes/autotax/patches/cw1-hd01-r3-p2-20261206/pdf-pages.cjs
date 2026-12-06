const assert=require('node:assert/strict');
const {once}=require('node:events');
const fs=require('node:fs/promises');
const {createServer}=require('node:http');
const {resolve}=require('node:path');
const {createHash}=require('node:crypto');
const {chromium}=require('playwright');
const root=resolve(process.argv[2]);
const route=/^\/web\/(?:tax-pdf-source\.mjs|vendor\/pdfjs-4\.6\.82\/[\w.-]+\.mjs)$/;
const server=createServer(async(req,res)=>{
 const u=new URL(req.url,'http://127.0.0.1');
 if(u.pathname==='/probe')return res.writeHead(200,{'content-type':'text/html'}).end('<!doctype html><body></body>');
 if(!route.test(u.pathname))return res.writeHead(404).end();
 try{res.writeHead(200,{'content-type':'text/javascript'}).end(await fs.readFile(root+u.pathname));}
 catch{res.end();}
});
const invoice='Hóa đơn Mẫu số: 1 Ký hiệu: C26TAA Số: 001<br>Tên người bán: A Mã số thuế: 0000000011<br>Tên người mua: B Mã số thuế: 0000000012';
const second='Dòng hàng thứ hai: Bút bi, số lượng 12, tổng 36.000';
const graphic='<svg width="210" height="120"><rect x="20" y="20" width="170" height="80" fill="black"/></svg>';
const number=(p,n)=>'<p>Trang '+p+' / '+n+'</p>';
(async()=>{
 server.listen(0,'127.0.0.1');await once(server,'listening');
 const origin='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',chromiumSandbox:true});
 try{
  const context=await browser.newContext();
  const outbound=[];await context.route('**/*',r=>r.request().url().startsWith(origin+'/')?r.continue():(outbound.push(r.request().url()),r.abort()));
  const source=await context.newPage(),probe=await context.newPage();await probe.goto(origin+'/probe');
  const cases=[
   ['complete single page',[invoice],true,true],
   ['different seller not accepted',[invoice.replace('0000000011','0000000019')],true,false],
   ['distinct continuation with declared page count',[invoice+number(1,2),second+number(2,2)],true,true],
   ['missing page from declared source count',[invoice+number(1,2)],false,false],
   ['wrong continuation number',[invoice+number(1,2),second+number(1,2)],false,false],
   ['blank continuation',[invoice,''],false,false],
   ['white vector page',[invoice,graphic.replace('black','white')],false,false],
   ['duplicate continuation with different page numbers',[invoice+number(1,3),second+number(2,3),second+number(3,3)],false,false],
   ['image-only duplicate continuation',[invoice,graphic,graphic],false,false],
   ['different visual-only continuation',[invoice,graphic],true,true]
  ];
  const results=[];
  for(const [name,pages,wantStructure,wantIdentity] of cases){
   await source.setContent('<!doctype html><style>body{font:20px sans-serif}section{break-after:page;min-height:300px}section:last-child{break-after:auto}</style>'+pages.map(x=>'<section>'+x+'</section>').join(''));
   const bytes=await source.pdf({format:'A4',printBackground:true});
   const before=createHash('sha256').update(bytes).digest('hex');
   const r=await probe.evaluate(async b=>{
    const {verifyTaxPdf,verifyPdfStructure}=await import('/web/tax-pdf-source.mjs');
    const row={khmshdon:'1',khhdon:'C26TAA',shdon:'001',nbmst:'0000000011',nmmst:'0000000012'};
    const bytes=Uint8Array.from(atob(b),c=>c.charCodeAt(0));
    return {structure:await verifyPdfStructure(bytes),identity:await verifyTaxPdf(bytes,row),after:Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('')};
   },bytes.toString('base64'));
   const ok=r.structure===wantStructure&&r.identity===wantIdentity&&r.after===before;
   console.log(JSON.stringify({name,ok,want:[wantStructure,wantIdentity],observed:[r.structure,r.identity],bytesInvariant:r.after===before}));
   results.push(ok);
  }
  console.log(JSON.stringify({passed:results.filter(Boolean).length,cases:results.length,browser:browser.version(),outbound}));
  assert.ok(results.every(Boolean)&&outbound.length===0);
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1});
