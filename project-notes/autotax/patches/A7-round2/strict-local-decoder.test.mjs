import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {webcrypto} from 'node:crypto';
import {resolve} from 'node:path';
import vm from 'node:vm';

// Offline Node harness: actual cache and invoice parser sources; simulated
// OPFS and locks, DOM adapter only. No Chrome, network, credentials or Cloud.
// Install an authorized @xmldom/xmldom locally, or point AUTOTAX_XML_DOM_MODULE
// at an existing installation. This test never installs dependencies itself.
const require=createRequire(import.meta.url);
const dom=require(process.env.AUTOTAX_XML_DOM_MODULE||'@xmldom/xmldom');
const root=process.env.AUTOTAX_XML_CACHE_ROOT||resolve(import.meta.dirname,'../..');
const cacheSrc=readFileSync(resolve(root,'official/web/local-xml-v1.js'),'utf8');
const parserSrc=readFileSync(resolve(root,'official/web/hddt-api.js'),'utf8');
if(!Object.getOwnPropertyDescriptor(dom.Element.prototype,'children'))
  Object.defineProperty(dom.Element.prototype,'children',{get(){return Array.from(this.childNodes||[]).filter(n=>n.nodeType===1)}});
if(!dom.Document.prototype.querySelector)dom.Document.prototype.querySelector=function(tag){
  if(tag!=='parsererror')throw Error('unsupported test selector');
  return this.getElementsByTagName(tag)[0]||null;
};
if(!dom.Element.prototype.closest)dom.Element.prototype.closest=function(selector){
  const names=selector.split(',').map(x=>x.trim());
  for(let n=this;n?.nodeType===1;n=n.parentNode)if(names.includes(n.localName))return n;
  return null;
};
class StrictDOMParser{
  parseFromString(s,type){
    if(s.includes('\0'))throw Error('XML contains NUL');
    return new dom.DOMParser({onError(level,msg){throw Error(`${level}: ${msg}`)}}).parseFromString(s,type);
  }
}
const missing=()=>Object.assign(Error('not found'),{name:'NotFoundError'});
function dir(){
  const dirs=new Map(),files=new Map();
  return {
    async getDirectoryHandle(n,o={}){if(!dirs.has(n)){if(!o.create)throw missing();dirs.set(n,dir())}return dirs.get(n)},
    async getFileHandle(n,o={}){
      if(!files.has(n)){if(!o.create)throw missing();files.set(n,new Blob())}
      return {async getFile(){return files.get(n)},async createWritable(){let value;return {async write(b){value=new Blob([b])},async close(){files.set(n,value)},async abort(){}}}};
    },
    async removeEntry(n){if(!dirs.delete(n)&&!files.delete(n))throw missing()},
  };
}
function setup(){
  const top=dir(),network=()=>{throw Error('network forbidden in XML cache test')};
  const ctx=vm.createContext({TextDecoder,TextEncoder,Uint8Array,ArrayBuffer,URL,URLSearchParams,DOMParser:StrictDOMParser,XMLSerializer:dom.XMLSerializer,
    crypto:webcrypto,btoa,atob,fetch:network,navigator:{storage:{getDirectory:async()=>top},locks:{request:async(_key,...args)=>args.at(-1)()}},
    location:{href:'chrome-extension://fixture/official/index.html',origin:'chrome-extension://fixture'},document:{currentScript:null},console});
  ctx.window=ctx;
  vm.runInContext(parserSrc,ctx,{filename:'official/web/hddt-api.js'});
  const original=ctx.HDDT.invoiceFromXml;let parserCalls=0;
  ctx.HDDT.invoiceFromXml=xml=>{parserCalls++;return original(xml)};
  vm.runInContext(cacheSrc,ctx,{filename:'official/web/local-xml-v1.js'});
  return {cache:ctx.AutoTaxLocalXml,calls:()=>parserCalls};
}
const scope={userId:'12345678-1234-4234-8234-123456789abc',mst:'0100000002'};
const row={kind:'purchase',form:'hddt',nbmst:'0100000001',nmmst:scope.mst,khmshdon:'1',khhdon:'C26TAA',shdon:'0000123'};
const body=(over={})=>{const r={...row,...over};return `<HDon><DLHDon><TTChung><KHMSHDon>${r.khmshdon}</KHMSHDon><KHHDon>${r.khhdon}</KHHDon><SHDon>${r.shdon}</SHDon></TTChung><NDHDon><NBan><MST>${r.nbmst}</MST><Ten>Công ty bán</Ten></NBan><NMua><MST>${r.nmmst}</MST><Ten>Người mua</Ten></NMua><DSHHDVu><HHDVu><TChat>1</TChat><THHDVu>Hàng hóa</THHDVu><SLuong>1</SLuong><ThTien>100</ThTien></HHDVu></DSHHDVu></NDHDon></DLHDon></HDon>`};
const bytes8=s=>new Uint8Array(Buffer.from(s,'utf8'));
function bytes16(s,endian,bom=false){const b=Buffer.from(s,'utf16le');if(endian==='BE')b.swap16();return new Uint8Array(bom?Buffer.concat([Buffer.from(endian==='LE'?[255,254]:[254,255]),b]):b)}
const declaration=(label='UTF-16')=>`<?xml version="1.0" encoding="${label}"?>`;
const shaRow=async(c,r,s)=>c.hash(new TextEncoder().encode(JSON.stringify(c.identity(s,r))));
async function check(bytes,want,{r=row,s=scope,skipRestore=false,noParse=false}={}){
  const {cache:c,calls}=setup();const before=bytes.slice(),digest=await c.hash(bytes);
  const actual=c.parse(s,r,bytes);const parseOk=!!actual;
  if(actual){assert.equal(actual.xml,bytes);assert.equal(actual.files['invoice.xml'],bytes);assert.equal(actual.head.nbten,'Công ty bán');assert.equal(actual.lines[0].ten,'Hàng hóa');}
  if(noParse)assert.equal(calls(),0,'rejected before invoking invoice parser');
  let restoreOk=false,pendingOk=false,withPendingOk=false;
  if(c.identity(s,r)&&bytes.length&&bytes.length<=c.MAX&&!skipRestore){
    const {generation}=await c.beginCloudRecovery(s,async()=>{});
    // Seed pre-existing raw cache directly, including malformed bytes; public
    // preferredWrite validates before storing but existing files may predate it.
    assert.equal((await c.write(s,r,bytes)).ok,true);
    const locator={file:await shaRow(c,r,s),kind:r.kind,form:r.form,generation,sha:digest};
    const got=await c.readPending(s,locator);restoreOk=!!got;
    if(got){assert.deepEqual(got.xml,before);assert.equal(await c.hash(got.xml),digest)}
    pendingOk=!!await c.pendingLocator(s,r,generation,digest);
    withPendingOk=!!await c.withPending(s,locator,x=>{assert.deepEqual(x.xml,before);return true});
  }else if(c.identity(s,r)&&(!bytes.length||bytes.length>c.MAX))await assert.rejects(c.write(s,r,bytes),/invalid_xml_size/);
  assert.deepEqual(bytes,before);assert.equal(await c.hash(bytes),digest);
  assert.deepEqual([parseOk,restoreOk,pendingOk,withPendingOk],[want,want,want,want], 'parse / restore / locator / withPending');
}
const cases=[
 ['UTF8 valid',()=>bytes8(body()),true],
 ['UTF16LE BOM',()=>bytes16(declaration()+body(),'LE',true),true],
 ['UTF16BE BOM',()=>bytes16(declaration()+body(),'BE',true),true],
 ...['LE','BE'].flatMap(e=>[false,true].map(d=>[`UTF16${e} no BOM declaration=${d}`,()=>bytes16((d?declaration(): '')+body(),e),true])),
 ['wrong seller',()=>bytes8(body({nbmst:'0100000009'})),false],
 ['wrong buyer',()=>bytes8(body({nmmst:'0100000009'})),false],
 ['wrong sample',()=>bytes8(body({khmshdon:'2'})),false],
 ['wrong series',()=>bytes8(body({khhdon:'C26TBB'})),false],
 ['wrong invoice number',()=>bytes8(body({shdon:'124'})),false],
 ['wrong owner',()=>bytes8(body()),false,{s:{...scope,mst:'0100000003'},noParse:true}],
 ['invalid form',()=>bytes8(body()),false,{r:{...row,form:'invalid'},noParse:true}],
 ['DOCTYPE denied',()=>bytes8('<!DOCTYPE HDon>'+body()),false,{noParse:true}],
 ['ENTITY denied',()=>bytes8('<!DOCTYPE HDon [<!ENTITY x "x">]>'+body()),false,{noParse:true}],
 ['malformed XML',()=>bytes8(body().replace('</HDon>','</Wrong>')),false],
 ['invalid UTF8',()=>new Uint8Array([0xc3,0x28]),false,{noParse:true}],
 ['oversize XML',()=>new Uint8Array(5*1024*1024+1),false,{noParse:true}],
];
for(const [name,get,want,opts] of cases)test(`baseline19: ${name}`,()=>check(get(),want,opts));
function bytes32(s,endian,bom=false){const chars=Array.from(s);const b=Buffer.alloc(chars.length*4+(bom?4:0));if(bom)b[endian==='LE'?'writeUInt32LE':'writeUInt32BE'](0xfeff,0);chars.forEach((c,i)=>b[endian==='LE'?'writeUInt32LE':'writeUInt32BE'](c.codePointAt(0),i*4+(bom?4:0)));return new Uint8Array(b)}
for(const e of ['LE','BE']){
  for(const bom of [true,false])test(`extra: reject UTF32${e} BOM=${bom}`,()=>check(bytes32(body(),e,bom),false,{noParse:true}));
  test(`extra: UTF16${e} leading whitespace`,()=>check(bytes16(' \t\r\n'+body(),e),true));
  test(`extra: UTF16${e} endian-specific declaration`,()=>check(bytes16(declaration('UTF-16'+e)+body(),e),true));
  test(`extra: UTF16${e} opposite declaration`,()=>check(bytes16(declaration('UTF-16'+(e==='LE'?'BE':'LE'))+body(),e),false,{noParse:true}));
  test(`extra: UTF16${e} odd byte count`,()=>check(bytes16(body(),e).slice(0,-1),false,{noParse:true}));
  test(`extra: UTF16${e} invalid surrogate`,()=>check(bytes16(body().replace('Hàng hóa','\uD800'),e),false,{noParse:true}));
  test(`extra: UTF16${e} beyond sniff bound`,()=>check(bytes16(' '.repeat(257)+body(),e),false,{noParse:true}));
  test(`extra: UTF16${e} DTD`,()=>check(bytes16('<!DOCTYPE HDon>'+body(),e),false,{noParse:true}));
}
test('extra: empty input rejected',()=>check(new Uint8Array(),false,{noParse:true}));
test('extra: original locator bound to form/owner/generation/hash',async()=>{
  const {cache:c}=setup(),b=bytes16(body(),'LE'),digest=await c.hash(b);
  const {generation}=await c.beginCloudRecovery(scope,async()=>{});
  assert.equal((await c.write(scope,row,b)).ok,true);
  const loc={file:await shaRow(c,row,scope),kind:row.kind,form:row.form,generation,sha:digest};
  assert.ok(await c.readPending(scope,loc));
  assert.equal(await c.readPending(scope,{...loc,form:'mtt'}),null);
  assert.equal(await c.readPending(scope,{...loc,generation:'12345678-1234-4234-8234-123456789abd'}),null);
  assert.equal(await c.readPending({...scope,userId:'12345678-1234-4234-8234-123456789abd'},loc),null);
  assert.equal(await c.withPending(scope,{...loc,sha:'a'.repeat(64)},()=>{throw Error('must not send')}),null);
  await c.clear(scope.userId,scope.mst);
  assert.equal(await c.readPending(scope,loc),null);
});
// Compatibility cases exercised on both the pristine and patched source.
test('compat: UTF8 BOM',()=>check(new Uint8Array(Buffer.concat([Buffer.from([239,187,191]),Buffer.from(body())])),true));
for(const enc of ['iso-8859-1','windows-1258'])test(`compat: ${enc} declared`,()=>{
  const xml=`<?xml version="1.0" encoding="${enc}"?>`+body().replace('Người mua','Nguoi mua');
  const b=new Uint8Array(Buffer.from(xml,'latin1'));
  assert.equal(new TextDecoder(enc,{fatal:true}).decode(b),xml);
  return check(b,true);
});
for(const e of ['LE','BE'])test(`compat: BOM ${e} is authoritative over declaration`,()=>check(bytes16(declaration('UTF-16'+(e==='LE'?'BE':'LE'))+body(),e,true),true));
test('compat: valid mtt row and locator',()=>check(bytes8(body()),true,{r:{...row,form:'mtt'}}));
test('compat: sold row with absent buyer in stored identity',()=>check(bytes8(body()),true,{r:{...row,kind:'sold',nmmst:''},s:{...scope,mst:row.nbmst}}));
