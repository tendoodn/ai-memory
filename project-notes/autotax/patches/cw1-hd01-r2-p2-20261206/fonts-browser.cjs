const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const {createServer}=require('node:http');
const {once}=require('node:events');
const path=require('node:path');
const {chromium}=require('playwright');
const root=path.resolve(process.argv[2]);
const routes=/^\/web\/(?:tax-(?:print-html|html-render|pdf-source)\.mjs|vendor\/(?:qr-arase|pdfjs-4\.6\.82)\/[\w.-]+\.mjs)$/;
const server=createServer(async (req,res)=>{
 const name=new URL(req.url,'http://127.0.0.1').pathname;
 if(name==='/test')return res.writeHead(200,{'content-type':'text/html'}).end('<!doctype html><html><body></body></html>');
 if(!routes.test(name))return res.writeHead(404).end();
 try{res.writeHead(200,{'content-type':'application/javascript'}).end(await fs.readFile(root+name));}
 catch{res.end();}
});
(async()=>{
 server.listen(0,'127.0.0.1');await once(server,'listening');
 const origin='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',chromiumSandbox:true});
 try{
  const page=await browser.newPage();
  const outbound=[];
  await page.route('**/*',r=>r.request().url().startsWith(origin+'/')?r.continue():(outbound.push(r.request().url()),r.abort()));
  await page.goto(origin+'/test');
  console.log(JSON.stringify({browser:browser.version(),network:'loopback fixture only'}));
  const fixtures=await Promise.all(process.argv.slice(3).map(async f=>(await fs.readFile(f)).toString('base64')));
  const output=await page.evaluate(async ([ttf,woff2])=>{
   const {prepareTaxPrint,archivePrintPayload,convertTaxHtmlPdf}=await import('/web/tax-print-html.mjs');
   const {getDocument,GlobalWorkerOptions}=await import('/web/vendor/pdfjs-4.6.82/pdf.mjs');
   GlobalWorkerOptions.workerSrc='/web/vendor/pdfjs-4.6.82/pdf.worker.mjs';
   const row={khmshdon:'1',khhdon:'C26TAA',shdon:'001',nbmst:'0000000011',nmmst:'0000000012'};
   const enc=s=>new TextEncoder().encode(s);
   const decode=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
   const html=`<!doctype html><html><head><link rel="stylesheet" href="styles/main.css" media="print"></head>
    <body><div class="main-page"><p style="color:white">Hóa đơn Mẫu số: 1 Ký hiệu: C26TAA Số: 001</p>
    <p style="color:white">Tên người bán: Người A Mã số thuế: 0000000011</p> <p style="color:white">Tên người mua: Người B Mã số thuế: 0000000012</p>
    <p class="specimen">III MMMMM III WWWW</p></div></body></html>`;
   const files=(rule='',style='TaxFixture,serif',name='invoices.html')=>({
    ['tax/'+name]:enc(html),'tax/styles/main.css':enc(rule+'\n.specimen{font:48px '+style+';margin:0;padding:0}'),
    'tax/fonts/probe.ttf':decode(ttf),'tax/fonts/probe.woff2':decode(woff2)
   });
   const raster=async bytes=>{
    const job=getDocument({data:bytes,disableFontFace:true,isEvalSupported:false});
    try {
     const pdf=await job.promise,pg=await pdf.getPage(1),viewport=pg.getViewport({scale:1});
     const canvas=document.createElement('canvas');canvas.width=Math.ceil(viewport.width);canvas.height=Math.ceil(viewport.height);
     const ctx=canvas.getContext('2d');await pg.render({canvasContext:ctx,viewport}).promise;
     const pix=ctx.getImageData(0,0,canvas.width,canvas.height).data;
     let right=-1,ink=0;
     for(let j=0;j<pix.length;j+=4)if(pix[j]<60&&pix[j+1]<60&&pix[j+2]<60){ink++;right=Math.max(right,(j/4)%canvas.width);}
     return {right,ink};
    } finally {await job.destroy();}
   };
   const testResults=[];
   const check=(name,ok,detail={})=>testResults.push({name,ok,...detail});
   const face='@font-face{font-family:TaxFixture;src:url(../fonts/probe.ttf) format("truetype");font-weight:400}';
   const base=await raster(await convertTaxHtmlPdf(files(),row));
   const embedded=await raster(await convertTaxHtmlPdf(files(face),row));
   check('Relative TTF actually changes PDF raster glyphs',base.ink>0&&embedded.ink>0&&Math.abs(embedded.ink-base.ink)>200,{base,embedded});
   const font2='@font-face{font-family:TaxFixture;src:url(data:font/woff2;base64,'+woff2+') format("woff2")}';
   const inline=await raster(await convertTaxHtmlPdf(files(font2,'TaxFixture,serif','invoice.html'),row));
   check('Inline WOFF2 actually changes PDF raster glyphs',inline.ink>0&&Math.abs(inline.ink-base.ink)>200,{inline});
   const negative=async(name,rule,override={})=>{
    try{await convertTaxHtmlPdf({...files(rule),...override},row);check(name,false);}
    catch(e){check(name,true,{message:e.message});}
   };
   await negative('Remote font denied','@font-face{font-family:TaxFixture;src:url(https://invalid.example/font.woff2)}');
   await negative('Path escapes invoice root denied',face.replace('../fonts','../../fonts'));
   await negative('Local system font denied',face.replace('url(../fonts/probe.ttf) format("truetype")','local("Arial")'));
   await negative('Missing font denied',face.replace('probe.ttf','missing.ttf'));
   await negative('Mime/signature mismatch denied',face,{'tax/fonts/probe.ttf':decode(woff2)});
   await negative('Browser-detected corrupt font denied',face,{'tax/fonts/probe.ttf':new Uint8Array([0,1,0,0,0,0])});
   await negative('Format mismatch denied',face.replace('truetype','opentype'));
   await negative('Font URL outside descriptor denied','.specimen{background-image:url(../fonts/probe.ttf)}');
   await negative('Font face budget enforced',face.repeat(17));
   check('Output source CSP permits only embedded fonts',prepareTaxPrint(archivePrintPayload(files(face)),row).includes("font-src data:"));
   return testResults;
  },fixtures);
  for(const row of output)console.log(JSON.stringify(row));console.log(JSON.stringify({cases:output.length,passed:output.filter(x=>x.ok).length,outbound}));
  assert.ok(output.every(x=>x.ok)&&!outbound.length);
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1});
