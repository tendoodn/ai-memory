const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const {createServer}=require('node:http');
const {once}=require('node:events');
const {resolve}=require('node:path');
const {chromium}=require('playwright');
const root=resolve(process.argv[2]);
const configuredSample=process.argv[3],addon=process.argv[4];
const taxOnly=process.env.QA_TAX_ONLY==="1";
const server=createServer(async (req,res)=>{
 const path=new URL(req.url,'http://localhost').pathname;
 if(path==='/probe.html'){res.writeHead(200,{'Content-Type':'text/html'}).end('<!doctype html><body></body>');return;}
 if(path==='/addon-zip-batch.js'&&addon){
  res.writeHead(200,{'Content-Type':'text/javascript'}).end(await fs.readFile(resolve(addon,'zip-batch.js')));return;
 }
 if(!/^\/web\/(?:(?:zip|pdf-name-v121|web-pdf|export-zip)\.js|pdf-export-policy-v1\.mjs|tax-(?:print-html|html-render|pdf-source)\.mjs|vendor\/(?:qr-arase|pdfjs-4\.6\.82)\/[A-Za-z0-9_.-]+\.mjs)$/.test(path)){
  res.writeHead(404).end();return;
 }
 try{res.writeHead(200,{'Content-Type':'text/javascript'}).end(await fs.readFile(resolve(root,'.'+path)));}
 catch{res.end();}
});
const png='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aWioAAAAASUVORK5CYII=';
(async()=>{
 server.listen(0,'127.0.0.1');
 await once(server,'listening');
 const origin='http://127.0.0.1:'+server.address().port;
 const b=await chromium.launch({executablePath:'/usr/bin/chromium',chromiumSandbox:true});
 try{
  const page=await b.newPage();
  const blocked=[];
  await page.route('**/*',r=>{
   if(r.request().url().startsWith(origin+'/')) return r.continue();
   blocked.push(r.request().url());return r.abort();
  });
  await page.goto(origin+'/probe.html',{timeout:10000});
  for(const script of ['/web/zip.js',...(taxOnly?[]:['/web/pdf-name-v121.js','/web/web-pdf.js','/web/export-zip.js']),...(addon?['/addon-zip-batch.js']:[])]){
   await page.addScriptTag({url:origin+script});
  }
  const cases=await page.evaluate(async ({png,sample,addon,taxOnly})=>{
   const {archivePrintPayload,prepareTaxPrint,convertTaxHtmlPdf}=await import('/web/tax-print-html.mjs');
   const {verifyPdfStructure}=await import('/web/tax-pdf-source.mjs');
   const row={khmshdon:'1',khhdon:'C26TAA',shdon:'001',nbmst:'0000000011',nmmst:'0000000012'};
   const enc=s=>new TextEncoder().encode(s);
   const pic=Uint8Array.from(atob(png),c=>c.charCodeAt(0));
   const make=(f,ref='./styles/base.css')=>`<!doctype html><html><head><link rel="stylesheet" href="${ref}" media="print"></head><body><div class="main-page"><h1>Hóa đơn</h1> <p>Mẫu số: ${f} Ký hiệu: C26TAA Số: 001</p> <p>Tên người bán: Người A Mã số thuế: 0000000011</p> <p>Tên người mua: Người B Mã số thuế: 0000000012</p> <img src="./styles/image.png"></div></body></html>`;
   const getFiles=(name,html)=>({['tax/'+name]:enc(html),'tax/styles/base.css':enc('.main-page{font-family:sans-serif;background-image:url(image.png)}'),
    'tax/styles/image.png':pic});
   const result=[];
   const check=(name,passed,extra={})=>result.push({name,status:passed?'PASS':'FAIL',...extra});
   const rejects=(files,inv)=>{try{prepareTaxPrint(archivePrintPayload(files),inv);return false;}catch{return true;}};
   let examplePdf;
   for(const [name,form] of [['invoice.html','1'],['invoices.html','2']]){
    const files=getFiles(name,make(form));
    const zip=Zip.writeZip(Object.entries(files).map(([name,data])=>({name,data})));
    const out=await Zip.readZip(zip,{maxEntries:150,maxTotalBytes:48*1024*1024});
    check(name+' ZIP and local resources',Zip.invoiceHtmlEntries(out).length===3);
    const html=prepareTaxPrint(archivePrintPayload(out),{...row,khmshdon:form});
    check(name+' isolated inline output',!/<(?:link|script)\b/i.test(html)&&html.includes('data:image/png;base64,'));
    const pdf=await convertTaxHtmlPdf(out,{...row,khmshdon:form});examplePdf=pdf;
    check(name+' original local renderer emits parseable PDF',await verifyPdfStructure(pdf),{bytes:pdf.length});
    check(name+' wrong seller rejected',rejects(out,{...row,khmshdon:form,nbmst:'0000000099'}));
   }
   const originAssets=getFiles('invoice.html',make('1'));
   check('ambiguous invoice HTML rejected',rejects({...originAssets,'tax/invoices.html':enc(make('1'))},row));
   check('external stylesheet rejected',rejects(getFiles('invoice.html',make('1','https://invalid.test/a.css')),row));
   check('parent traversal rejected',rejects(getFiles('invoice.html',make('1','../styles/base.css')),row));
   check('archive CSS external URL rejected',rejects({...originAssets,'tax/styles/base.css':enc('img {background:url(https://invalid.test/image.png)}')},row));
   check('inline executable source rejected',rejects(getFiles('invoice.html',make('1').replace('</head>','<script>throw Error()</script></head>')),row));
   const qrMarkup=(v)=>'<input id="qrcodeContent" type="hidden" value="'+v+'"><div id="qrcodeTable"></div>';
   const qrCase=v=>getFiles('invoice.html',make('1').replace('</div></body>',qrMarkup(v)+'</div></body>'));
   const content=html=>{const t=document.createElement('template');t.innerHTML=html;return t.content.querySelector('#qrcodeTable');};
   const empty=prepareTaxPrint(archivePrintPayload(qrCase('')),row);
   check('legitimate empty QR retains an empty placeholder',content(empty)?.childElementCount===0);
   check('empty QR still yields valid PDF bytes',await verifyPdfStructure(await convertTaxHtmlPdf(qrCase(''),row)));
   check('normal QR is rendered',content(prepareTaxPrint(archivePrintPayload(qrCase('TEST-SYNTHETIC')),row))?.querySelector('img')?.src.startsWith('data:image/png;'));
   check('malformed non-ASCII QR fails',rejects(qrCase('ế'),row));
   check('overlong QR fails',rejects(qrCase('Q'.repeat(231)),row));
   check('fake PDF header rejected',!(await verifyPdfStructure(enc('%PDF-1.4\n'+'x'.repeat(80)+'\n%%EOF'))));
   if(taxOnly)return result;
   const saved=[],calls=[];
   const example={...row,kind:'purchase',form:'hddt'};
   const duplicate={...example,shdon:'1',khhdon:'c26taa'};
   const differentSeller={...example,nbmst:'0000000022'};
   window.WebInvoiceApp={getAccount:()=>({id:'test-owner'}),getMst:()=>row.nmmst,getPeriod:()=>({}),progress(){},
    saveFile:(...args)=>window.AutoTaxZipExport.capture(...args)};
   window.AutoTaxDownloadFolder={saveRootArchive:async(name,bytes)=>{saved.push({name,bytes});},saveRootFile(){}};
   let available=true;
   window.AutoTaxPdfSource={resolve:async(row,app,options)=>{
    calls.push(options.taxOnly?'tax':options.renderedOnly?'pdf':'legacy');
    if(!available||options.taxOnly&&row.nbmst===differentSeller.nbmst)return {};
    return {bytes:examplePdf,sourceMethod:options.taxOnly?'tax-html-local-raster':'autotax-existing-renderer'};
   }};
   const zipEntries=async()=>Zip.readZip(saved.at(-1).bytes,{maxEntries:150,maxTotalBytes:48*1024*1024});
   const pdfNames=files=>Object.keys(files).filter(n=>n.endsWith('.pdf'));
   for(const [mode,label,requested,outCount] of [['pdf','pdf','pdf,pdf',2],['tax','pdfTax','tax,tax',1],['original','pdfOriginal','tax,tax,pdf',2]]){
    calls.length=0;
    const out=await AutoTaxZipExport.batch(()=>WebPdfExport.create([example,duplicate,differentSeller],mode,()=>true,{explicit:true}),label);
    const files=await zipEntries(),report=new TextDecoder().decode(files['THONG_TIN_NGUON.txt']);
    check('Web ZIP '+mode+' selection, count and same-number sellers',
      pdfNames(files).length===outCount&&out.count===outCount&&calls.sort().join(',')===requested.split(',').sort().join(',')&&
      report.includes('PDF goc NCC: 0')&&pdfNames(files).every(n=>!n.endsWith('_Goc.pdf')));
   }
   available=false;
   const missing=await AutoTaxZipExport.batch(()=>WebPdfExport.create([example],'original',()=>true,{explicit:true}),'pdfOriginal');
   const missingFiles=await zipEntries();
   check('Web all missing yields diagnostics ZIP only',missing.count===0&&missing.errors.length===1&&pdfNames(missingFiles).length===0);
   if(addon){
    for(const [mode,suffix,kind] of [['pdf','_pdf.zip','dung_lai'],['tax','_pdf_thue.zip','trong_dong'],['original','_pdf_goc.zip','trong_dong']]){
     const token=NativeZipBatch.begin(row.nmmst,'synthetic','','',()=>true,mode);
     const filename=AutoTaxPdfNames.name(row,{},kind,row.nbmst);
     await NativeZipBatch.capture('HoaDon/test/test/PDF/'+filename,examplePdf,'application/pdf','one-invoice',token,kind==='trong_dong'?'TAX_PDF':'AUTOTAX_REBUILT');
     const x=await NativeZipBatch.finish(token);
     check('Add-on ZIP grouping '+mode,x.name.endsWith(suffix)&&x.count===1&&pdfNames(await zipEntries()).length===1);
    }
   }
   if(sample){
    const fields={};
    for(const m of sample.matchAll(/^\s*(\w+):\s*("(?:[^"\\]|\\.)*")/gm)){
     if(['templateHtml','bgDataUri','signDataUri'].includes(m[1]))fields[m[1]]=JSON.parse(m[2]);
    }
    const template=document.createElement('template');template.innerHTML=fields.templateHtml;
    const body=template.content;
    const [khmshdon,khhdon,shdon]=[...body.querySelectorAll('.heading-content .code-content b')].map(b=>b.textContent.split(':').at(-1).trim());
    const inv={khmshdon,khhdon,shdon};
    let field;
    for(const el of body.querySelectorAll('.content-info .data-item')){
     const label=el.querySelector('.di-label')?.textContent.toLowerCase().trim().replace(/:$/,'');
     if(label==='tên người bán')field='nbmst';
     if(label==='tên người mua')field='nmmst';
     if(label==='mã số thuế'&&field)inv[field]=el.querySelector('.di-value')?.textContent.trim();
    }
    const f={'invoice.html':enc(fields.templateHtml),'viewinvoice-bg.jpg':Uint8Array.from(atob(fields.bgDataUri.split(',')[1]),c=>c.charCodeAt(0)),
      'sign-check.jpg':Uint8Array.from(atob(fields.signDataUri.split(',')[1]),c=>c.charCodeAt(0))};
    const pdf=await convertTaxHtmlPdf(f,inv);
    check('private 3in1 bundled sample renders locally',await verifyPdfStructure(pdf),{bytes:pdf.length});
   }
   return result;
  },{png,addon:Boolean(addon),taxOnly,sample:configuredSample?await fs.readFile(configuredSample,'utf8'):null});
  for(const c of cases)console.log(JSON.stringify({chromium:b.version(),...c}));
  assert(cases.every(c=>c.status==='PASS'),JSON.stringify(cases.filter(x=>x.status!=='PASS')));
  assert.equal(blocked.length,0,'Unexpected outbound request');
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>server.close());
