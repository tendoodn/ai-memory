const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const {createServer}=require('node:http');
const {once}=require('node:events');
const {resolve}=require('node:path');
const {chromium}=require('playwright');
const [root,input,out]=process.argv.slice(2);
const server=createServer(async(req,res)=>{
 const path=new URL(req.url,'http://127.0.0.1').pathname;
 if(path==='/probe')return res.writeHead(200,{'content-type':'text/html'}).end('<!doctype html><body></body>');
 if(!/^\/web\/(?:tax-(?:print-html|html-render|pdf-source)\.mjs|vendor\/(?:qr-arase|pdfjs-4\.6\.82)\/[a-zA-Z0-9_.-]+\.mjs)$/.test(path))return res.writeHead(404).end();
 try{res.writeHead(200,{'content-type':'text/javascript'}).end(await fs.readFile(root+path));}catch{res.end();}
});
(async()=>{
 await fs.mkdir(out,{recursive:true});
 const sample=await fs.readFile(input,'utf8');
 // Extract only the approved background resource for comparison. All invoice,
 // parties, quantities and text in this fixture are synthetic.
 const match=sample.match(/^\s*bgDataUri:\s*("(?:[^"\\]|\\.)*")/m);
 assert.ok(match);
 const bg=JSON.parse(match[1]).split(',')[1];
 server.listen(0,'127.0.0.1');await once(server,'listening');
 const origin='http://127.0.0.1:'+server.address().port;
 const b=await chromium.launch({executablePath:'/usr/bin/chromium',chromiumSandbox:true});
 try{
  const ctx=await b.newContext(),outbound=[];
  await ctx.route('**/*',r=>r.request().url().startsWith(origin+'/')?r.continue():(outbound.push(r.request().url()),r.abort()));
  const p=await ctx.newPage();await p.goto(origin+'/probe');
  const pair=await p.evaluate(async bg=>{
   const {prepareTaxPrint,archivePrintPayload,convertTaxHtmlPdf}=await import('/web/tax-print-html.mjs');
   const enc=s=>new TextEncoder().encode(s),parse=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
   const inv={khmshdon:'1',khhdon:'C26TAA',shdon:'123',nbmst:'0900000011',nmmst:'0900000012'};
   const style='.main-page{padding:36px;font:17px Arial;background:url(trong-dong.jpg) center/contain no-repeat}p{margin:.6em 0}table{width:100%;border-collapse:collapse} td,th{padding:5px;border:1px solid #444}';
   const body='<div class="main-page"><h1>Hóa đơn TEST</h1> <p>Mẫu số: 1 Ký hiệu: C26TAA Số: 123</p> <p>Tên người bán: TEST A Mã số thuế: 0900000011</p> <p>Tên người mua: TEST B Mã số thuế: 0900000012</p> <table><thead><tr><th>STT</th><th>Mặt hàng</th></tr></thead><tbody>%ITEMS%</tbody></table> <p>Tổng cộng TEST</p></div>';
   const files=(n,official)=>({'invoice.html':enc('<!doctype html><html><head><style>'+style+
    (official?'@media print{.main-page{background:none;border:none}}':'')+
    '</style></head><body>'+body.replace('%ITEMS%',Array.from({length:n},(_,i)=>'<tr><td>'+String(i+1)+'</td><td>TEST-ITEM-'+String(i+1).padStart(3,'0')+'</td></tr>').join(''))+'</body></html>'),
    'trong-dong.jpg':parse(bg)});
   const print=await convertTaxHtmlPdf(files(8,true),inv),screen=await convertTaxHtmlPdf(files(8,false),inv);
   return {print:[...print],screen:[...screen],searchableHtml:prepareTaxPrint(archivePrintPayload(files(72,true)),inv)};
  },bg);
  const native=await ctx.newPage();
  await native.setContent(pair.searchableHtml);
  await native.addStyleTag({content:'@page{size:A4;margin:12mm}tr{break-inside:avoid}thead{display:table-header-group}.main-page{padding:0!important}'});
  const vector=await native.pdf({preferCSSPageSize:true,printBackground:true});
  const outcomes=[];
  for (const [name,bytes] of [['Tax-CSS-in-TEST.pdf',Buffer.from(pair.print)],['Tax-nen-HTML-TEST.pdf',Buffer.from(pair.screen)],['Tax-lop-chu-Chromium-RESEARCH.pdf',vector]]){
   const report=await p.evaluate(async b=>{
    const {getDocument,GlobalWorkerOptions}=await import('/web/vendor/pdfjs-4.6.82/pdf.mjs');
    GlobalWorkerOptions.workerSrc='/web/vendor/pdfjs-4.6.82/pdf.worker.mjs';
    const job=getDocument({data:Uint8Array.from(atob(b),x=>x.charCodeAt(0)),isEvalSupported:false});
    try{
     const doc=await job.promise,count=doc.numPages,records=[];
     for(let n=1;n<=count;n++){
      const page=await doc.getPage(n),text=(await page.getTextContent()).items.map(x=>x.str).join(' ');
      const view=page.getViewport({scale:.25}),c=document.createElement('canvas');c.width=Math.ceil(view.width);c.height=Math.ceil(view.height);
      const cx=c.getContext('2d');await page.render({canvasContext:cx,viewport:view}).promise;
      const rgba=cx.getImageData(0,0,c.width,c.height).data;
      let tinted=0;for(let i=0;i<rgba.length;i+=4)if(rgba[i]>235&&rgba[i+1]>218&&rgba[i+2]<rgba[i]-10)tinted++;
      records.push({textLength:text.length,items:[...text.matchAll(/TEST-ITEM-(\d{3})/g)].map(x=>Number(x[1])),tinted:Math.round(tinted/(rgba.length/4)*10000)/100});
     }
     return records;
    }finally{await job.destroy();}
   },bytes.toString('base64'));
   await fs.writeFile(resolve(out,name),bytes);
   outcomes.push({name,bytes:bytes.length,pages:report});
  }
  assert.equal(outcomes[0].pages.length,1);assert.equal(outcomes[1].pages.length,1);
  assert.ok(outcomes[1].pages[0].tinted>outcomes[0].pages[0].tinted+2);
  assert.deepEqual(outcomes[2].pages.flatMap(p=>p.items),Array.from({length:72},(_,i)=>i+1));
  assert.ok(outcomes[2].pages.every(p=>p.items.length>0));
  assert.deepEqual(outbound,[]);
  console.log(JSON.stringify({outcomes,browser:b.version(),outbound},null,2));
 }finally{await b.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1});
