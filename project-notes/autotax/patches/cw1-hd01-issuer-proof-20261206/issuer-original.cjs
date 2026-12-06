const assert=require('node:assert/strict');
const {once}=require('node:events');
const fs=require('node:fs/promises');
const {createServer}=require('node:http');
const path=require('node:path');
const {chromium}=require('playwright');
const [web,addon]=process.argv.slice(2).map(p=>path.resolve(p));
const server=createServer(async(req,res)=>{
 const url=new URL(req.url,'http://127.0.0.1').pathname;
 if(url==='/test')return res.writeHead(200,{'content-type':'text/html'}).end('<!doctype html><body></body>');
 const accepted=/^\/(web|addon)\/(web\/(?:pdf-export-policy-v1\.mjs|tax-pdf-source\.mjs|pdf-name-v121\.js|zip\.js|export-zip\.js|vendor\/pdfjs-4\.6\.82\/[\w.-]+\.mjs)|zip-batch\.js|pdf-filename\.js)$/;
 const parsed=url.match(accepted);
 if(!parsed)return res.writeHead(404).end();
 try{res.writeHead(200,{'content-type':'application/javascript; charset=utf-8'}).end(await fs.readFile(path.join(parsed[1]==='web'?web:addon,parsed[2])));}
 catch{res.end();}
});
(async()=>{
 server.listen(0,'127.0.0.1');await once(server,'listening');
 const origin='http://127.0.0.1:'+server.address().port;
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',chromiumSandbox:true});
 try{
  const ctx=await browser.newContext(),outbound=[];
  await ctx.route('**/*',r=>r.request().url().startsWith(origin+'/')?r.continue():(outbound.push(r.request().url()),r.abort()));
  const print=await ctx.newPage();
  const invoice=async seller=>{
   await print.setContent('<h1>Hóa đơn</h1><p>Mẫu số: 1 Ký hiệu: K99TST Số: 001</p>'+
    '<p>Tên người bán: Synthetic seller Mã số thuế: '+seller+'</p>'+
    '<p>Tên người mua: Synthetic buyer Mã số thuế: 0000000012</p><p>Test output only</p>');
   return (await print.pdf({format:'A4'})).toString('base64');
  };
  const a=await invoice('0000000011'),b=await invoice('0000000013');
  for(const surface of ['web','addon']){
   const p=await ctx.newPage();
   await p.goto(origin+'/test');
   for(const f of ['web/zip.js',surface==='web'?'web/pdf-name-v121.js':'pdf-filename.js',surface==='web'?'web/export-zip.js':'zip-batch.js']){
    await p.addScriptTag({url:origin+'/'+surface+'/'+f});
   }
   const results=await p.evaluate(async({surface,a,b})=>{
    const {selectPdf,pdfInvoiceKey}=await import('/'+surface+'/web/pdf-export-policy-v1.mjs');
    const decode=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
    const same=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
    const bytes=[decode(a),decode(b)];
    const rows=['0000000011','0000000013'].map(nbmst=>({nbmst,nmmst:'0000000012',khmshdon:'1',khhdon:'K99TST',shdon:'001'}));
    const out=[];
    const test=(name,ok)=>out.push({name,status:ok?'PASS':'FAIL'});
    let current=true,providerCalls=0,fallbackCalls=0;
    const select=(row,doc,mode='original',expected=row)=>selectPdf({
     mode,invoiceKey:pdfInvoiceKey(row),invoice:expected,current:()=>current,
     adapters:{
      ISSUER_ORIGINAL_BYTES:async({invoiceKey})=>{providerCalls++;return {invoiceKey,status:'ok',origin:'ISSUER_ORIGINAL_BYTES',sourceMethod:'issuer-original-bytes',bytes:doc};},
      TAX_PDF:async({invoiceKey})=>{fallbackCalls++;return {invoiceKey,status:'ok',origin:'TAX_PDF',sourceMethod:'verified-tax-pdf-bytes',bytes:bytes[0]};},
      AUTOTAX_REBUILT:async({invoiceKey})=>({invoiceKey,status:'ok',origin:'AUTOTAX_REBUILT',sourceMethod:'autotax-existing-renderer',bytes:bytes[0]})
     },verify:async()=>true
    });
    const verified=await select(rows[0],bytes[0]);
    test('original validates actual invoice identity and preserves bytes',verified.origin==='ISSUER_ORIGINAL_BYTES'&&same(verified.bytes,bytes[0])&&verified.bytes!==bytes[0]&&fallbackCalls===0);
    const wrong=await select(rows[0],bytes[1]);
    test('same number and different seller never counted as original',wrong.origin==='TAX_PDF'&&wrong.attempts[0].status==='invalid_document');
    const noRow=await select(rows[0],bytes[0],'original',null);
    test('missing invoice identity cannot authorize original',noRow.origin==='TAX_PDF');
    const anotherRow=await select(rows[0],bytes[1],'original',rows[1]);
    test('PDF identity must match the key requested by caller',anotherRow.origin==='TAX_PDF');
    const before=providerCalls;
    await select(rows[0],bytes[0],'tax');await select(rows[0],bytes[0],'pdf');
    test('ordinary and Tax never invoke issuer',providerCalls===before);
    let closed=false;
    try{await selectPdf({mode:'original',invoiceKey:pdfInvoiceKey(rows[0]),invoice:rows[0],
     current:()=>current,adapters:{ISSUER_ORIGINAL_BYTES:async()=>{current=false;return {status:'unavailable'}}},verify:()=>true});}catch(e){closed=e.name==='PdfScopeError';}
    test('owner scope change stops selection',closed);current=true;
    const captured=[];
    window.AutoTaxDownloadFolder={saveRootArchive:async(name,data)=>captured.push({name,data}), saveRootFile(){}};
    window.WebInvoiceApp={getMst:()=>rows[0].nmmst,getRows:()=>[],getPeriod:()=>({})};
    const write=async(mode,entries)=>{
     const initialArchives=captured.length;
     if(surface==='web'){
      await AutoTaxZipExport.batch(async()=>{
       for(const [row,data,kind,label] of entries)await AutoTaxZipExport.capture(AutoTaxPdfNames.name(row,{},kind),data,'application/pdf',{identity:pdfInvoiceKey(row),current:()=>true,sourceKind:label});
      },mode==='original'?'pdfOriginal':'pdf');
     }else{
      const token=NativeZipBatch.begin(rows[0].nmmst,'TEST','','',()=>true,mode);
      try{
       for(const [row,data,kind,label] of entries)await NativeZipBatch.capture(AutoTaxPdfNames.name(row,{},kind),data,'application/pdf',pdfInvoiceKey(row),token,label);
       await NativeZipBatch.finish(token);
      }catch(e){NativeZipBatch.cancel(token);throw e;}
     }
     if(captured.length===initialArchives)return {};
     return Zip.readZip(captured.at(-1).data,{maxEntries:150,maxTotalBytes:48*1024*1024});
    };
    const good=[[rows[0],bytes[1],'trong_dong','TAX_PDF'],[rows[0],verified.bytes,'goc','ISSUER_ORIGINAL_BYTES'],[rows[1],bytes[1],'goc','ISSUER_ORIGINAL_BYTES']];
    const zipped=await write('original',good);
    const names=Object.keys(zipped).filter(n=>n.endsWith('.pdf'));
    test('real ZIP retains one exact original per distinct issuer',names.length===2&&rows.every((r,i)=>{
     const name=names.find(n=>n.endsWith(AutoTaxPdfNames.name(r,{},'goc')));return name&&same(zipped[name],bytes[i]);
    }));
    if(surface==='addon'){
     const manifest=new TextDecoder().decode(zipped['THONG_TIN_NGUON.txt']);
     test('Add-on manifest reports actual number of originals',manifest.includes('Số PDF gốc từ NCC: 2'));
     if(!manifest.includes('Số PDF gốc từ NCC: 2'))out.at(-1).detail={manifest,entries:Object.keys(zipped)};
    }
    const bad=[[rows[0],bytes[0],'goc','TAX_PDF']];
    for(const [mode,entries] of [['original',bad],['pdf',[good[1]]]]){
     let denied=false;
     try{const z=await write(mode,entries);denied=!Object.keys(z).some(n=>n.endsWith('.pdf'));}catch{denied=true;}
     test(mode+' excludes mislabelled/misrouted original',denied);
    }
    return out;
   },{surface,a,b});
   for(const result of results)console.log(JSON.stringify({surface,...result}));
   assert.ok(results.every(x=>x.status==='PASS'));
   await p.close();
  }
  assert.equal(outbound.length,0);
  console.log(JSON.stringify({browser:browser.version(),outbound,classification:'Chromium fixture with synthetic provider bytes'}));
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1});
