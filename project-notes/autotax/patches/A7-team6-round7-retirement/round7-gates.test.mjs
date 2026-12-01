// A7 R7 independent retirement gates. Never run against real user storage or services.
// AUTOTAX_WEB_ROOT points at physical isolated checkout. AUTOTAX_A7_INDEX optional
// exact tree API metadata (head/tree/entries); otherwise require a staged Git index.
// Before module deletion run only physical and detachment gates; after deletion all.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';
const root=path.resolve(process.env.AUTOTAX_WEB_ROOT||fileURLToPath(new URL('../../',import.meta.url)));
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const exists=p=>fs.existsSync(path.join(root,p));
const modules=['docs/web/stock-cache.js','docs/web/tendoo-import.js'];
const mandatory=['docs/index.html','docs/lite/index.html','docs/web/web-results.js','docs/web/web.js','docs/web/premium-shell-v2.js','docs/web/lazy-modules-v130.js','docs/web/web.css','docs/web/interactive-hover-v1.css','docs/sw.js','docs/lite/sw.js','cloudflare/pages/build.mjs','docs/autotax-ui-v1249.css'];
const retired=/\b(?:AutoTaxWebStockCache|TendooImport|stock-cache\.js|tendoo-import\.js|stockExport|stockSku\w*|skuMap\w*|stockCatalog\w*|stockDownloadBtn|stockSingleBtn|stockMapBtn|stockCreateProducts\w*|saveSkuMap|closeSkuMap|downloadMappedStock|downloadSingleMappedStock|exportStock|restoreCatalog|commitCatalogFile|scheduleMismatchCheck|detectMismatch|persistMappings|createMissingProductsFile|allocateSpnCodes|autotax_web_stock_catalog_v113|autotax_web_sku_alias_v3_\w*|autotax_web_sku_map_v2_\w*|autotax_spn_counter_v123a_\w*|Tao_Them_SP_Tendoo\.xlsx)\b|(?:ensureExport\s*\(\s*['"]stock['"]|kind\s*===\s*['"]stock['"])/;
const hash=(type,b)=>createHash('sha1').update(`${type} ${b.length}\0`).update(b).digest('hex');
function index(){
 if(process.env.AUTOTAX_A7_INDEX){const j=JSON.parse(fs.readFileSync(process.env.AUTOTAX_A7_INDEX,'utf8').replace(/^\uFEFF/,''));assert.match(j.tree,/^[0-9a-f]{40}$/);return {tree:j.tree,entries:j.entries.filter(e=>e.type==='blob'||e.type==='commit')};}
 const entries=execFileSync('git',['-C',root,'ls-files','--stage','-z'],{maxBuffer:16<<20}).toString().split('\0').filter(Boolean).map(s=>{const m=/^(\d+) ([0-9a-f]{40}) 0\t([\s\S]+)$/.exec(s);assert(m,'unmerged/invalid index');return {mode:m[1],sha:m[2],path:m[3]};});
 const tree=process.env.AUTOTAX_A7_EXPECT_TREE;assert.match(tree||'',/^[0-9a-f]{40}$/,'supply exact A5/A7 tree lock');return {tree,entries};
}
function treeOf(entries){
 const top=new Map();for(const e of entries){let at=top;const parts=e.path.split('/');assert(parts.every(p=>p&&p!=='.'&&p!=='..'));for(const p of parts.slice(0,-1)){if(!at.has(p))at.set(p,new Map());at=at.get(p);assert(at instanceof Map);}assert(!at.has(parts.at(-1)));at.set(parts.at(-1),e);}
 function tree(m){const a=[...m].sort(([an,av],[bn,bv])=>Buffer.compare(Buffer.from(an+(av instanceof Map?'/':'')),Buffer.from(bn+(bv instanceof Map?'/':''))));return hash('tree',Buffer.concat(a.map(([n,v])=>Buffer.concat([Buffer.from(`${v instanceof Map?'40000':v.mode} ${n}\0`),Buffer.from(v instanceof Map?tree(v):v.sha,'hex')]))));}return tree(top);
}
const runtime=p=>(/^docs\//.test(p)||/^cloudflare\/pages\//.test(p)||/^scripts\//.test(p)||/^android-lite\//.test(p))&&/\.(?:js|mjs|cjs|ts|html|css|json|jsonc|webmanifest|sh|java|gradle|xml)$/.test(p)&&!/(?:\.test\.|\.fixture\.|\/tests?\/)/.test(p);
function hits(paths){const out=[];for(const p of paths){if(modules.includes(p)||!exists(p))continue;read(p).split('\n').forEach((line,i)=>{if(retired.test(line))out.push(`${p}:${i+1}: ${line.trim().slice(0,180)}`);});}return out;}
const legacyKey='autotax_web_sku_alias_v3_fixture';
const oldIndexKey='autotax_web_stock_catalog_v113';
function context(){const c=vm.createContext({TextEncoder,TextDecoder,Uint8Array,ArrayBuffer,DataView,Date,Map,Set,console,Intl});c.window=c;c.HDDT={TTHAI:{1:'Mới'},TTXLY:{5:'Đã cấp mã'}};for(const n of ['zip.js','xlsx.js','report.js','period-k.js'])vm.runInContext(read('docs/web/'+n),c,{filename:n});return c;}
const buy={key:'buy',kind:'purchase',form:'hddt',khmshdon:'1',khhdon:'C26TAA',shdon:'00000017',nbmst:'0101234567',nmmst:'0201234567',tdlap:'2026-11-30T07:00:00Z',tthai:1,ttxly:5,nbten:'Fixture NCC',nmten:'Fixture MST',tgtcthue:1250,tgtthue:100,tgtttbso:1350};
const sold={...buy,key:'sold',kind:'sold',shdon:'00000018',nbmst:buy.nmmst,nmmst:'0301234567',nbten:'Fixture MST',nmten:'Fixture KH',tgtcthue:2000,tgtthue:160,tgtttbso:2160};
const lines=[{ten:'Sản phẩm 1',ma:'000SKU-01',dvt:'Cái',sl:2,dgia:500,thtien:1000,tthue:80,tsuat:'8%'},{ten:'Sản phẩm 2',ma:'000SKU-02',dvt:'Cái',sl:1,dgia:250,thtien:250,tthue:20,tsuat:'8%'}];
const details=new Map([[buy.key,{source:'xml',head:{...buy},lines,fees:[],rates:[]}],[sold.key,{source:'xml',head:{...sold},lines:[{...lines[0],ma:'SOLD-01',sl:4,thtien:2000,tthue:160}],fees:[],rates:[]}]]);
const opts={withLines:true,sheets:{reduction:false,hdkd:false,list:true,risk:false,seller:false,adjust:false}};
const cell=(sheet,row,header)=>sheet.rows[row][sheet.columns.findIndex(c=>c.header===header)];
async function workbook(full){const c=context();const book=c.Report.buildSheets([sold,buy],details,opts);c.Report.projectDetailColumns(book,null,{full});const files=await c.Zip.readZip(c.Xlsx.buildXlsx(book));return {c,book,files};}
test('physical custody: complete locked tree and every physical blob',()=>{
 const {tree,entries}=index();assert.equal(treeOf(entries),tree,'metadata must reconstruct locked tree');const missing=[],bad=[];
 for(const e of entries){const p=path.join(root,e.path);if(!exists(e.path)){missing.push(e.path);continue;}if(e.mode==='160000'){bad.push(e.path+' submodule requires independent verification');continue;}const st=fs.lstatSync(p),b=e.mode==='120000'?Buffer.from(fs.readlinkSync(p)):fs.readFileSync(p);if(hash('blob',b)!==e.sha||(!st.isSymbolicLink()&&((st.mode&0o111)!==0)!==(e.mode==='100755')))bad.push(e.path);}
 assert.equal(bad.length,0,`bad blobs/modes: ${bad.join(', ')}`);assert.equal(missing.length,0,`${missing.length}/${entries.length} missing physical blobs; no full-tree acceptance`);
});
test('detachment: mandatory shared callers contain no retired symbols',()=>{
 for(const p of mandatory)assert(exists(p),'missing '+p);const found=hits(mandatory);assert.equal(found.length,0,found.join('\n'));
});
test('detachment: full tracked runtime/build/script graph, no missing inputs',()=>{
 const {entries}=index();const paths=entries.map(e=>e.path).filter(runtime).filter(p=>!modules.includes(p));const missing=paths.filter(p=>!exists(p));const found=hits(paths);assert.equal(missing.length+found.length,0,`missing runtime ${missing.length}/${paths.length}; literal references ${found.length}\n${found.join('\n')}`);
});
test('final deletion: both retired Web modules absent, not stubs',()=>{
 for(const p of modules)assert(!exists(p),p+' remains');
});
test('ordinary XLSX: both directions, actual 42/46 cells and source SKU, invoice totals once',async()=>{
 const {c,book,files}=await workbook(false);for(const name of ['Mua vào','Bán ra'])assert.equal(book.find(s=>s.name===name).columns.length,42);
 for(const name of ['Chi tiết mua vào','Chi tiết bán ra'])assert.equal(book.find(s=>s.name===name).columns.length,46);
 const p=book.find(s=>s.name==='Chi tiết mua vào'),s=book.find(s=>s.name==='Chi tiết bán ra');assert.equal(p.rows.length,2);assert.equal(s.rows.length,1);
 assert.equal(cell(p,0,'Mã hàng hóa'),'000SKU-01');assert.equal(cell(p,1,'Mã hàng hóa'),'000SKU-02');assert.equal(cell(s,0,'Mã hàng hóa'),'SOLD-01');assert.equal(cell(p,0,'Số hóa đơn'),'00000017');assert.equal(cell(p,0,'Tổng thanh toán'),1350);assert.equal(cell(p,1,'Tổng thanh toán'),null);assert.equal(cell(s,0,'Tổng thanh toán'),2160);
 const xml=c.Zip.text(files['xl/worksheets/sheet3.xml']);assert.match(xml,/000SKU-01/);assert.match(xml,/000SKU-02/);assert.match(xml,/00000017/);assert.match(xml,/\bMã hàng hóa\b/u);assert.match(xml,/<v>1350<\/v>/);assert.equal(typeof c.TendooImport,'undefined');assert.equal(typeof c.AutoTaxWebStockCache,'undefined');
});
test('ordinary XLSX: actual full 62-column export, not metadata only',async()=>{
 const {c,book,files}=await workbook(true);for(const name of ['Chi tiết mua vào','Chi tiết bán ra'])assert.equal(book.find(s=>s.name===name).columns.length,62);
 const p=book.find(s=>s.name==='Chi tiết mua vào');assert.equal(new Set(p.columns.map(x=>x.header)).size,62);assert.equal(cell(p,1,'Mã hàng hóa'),'000SKU-02');assert.equal(cell(p,1,'Tổng thanh toán'),null);const xml=c.Zip.text(files['xl/worksheets/sheet3.xml']);assert.match(xml,/<col min="62" max="62"/);assert.match(xml,/r="BJ1"/);assert.match(xml,/000SKU-02/);
});
test('ordinary XLSX: missing XML detail stays in reconciliation and summary',async()=>{
 const c=context(),book=c.Report.buildSheets([buy,sold],new Map([[buy.key,details.get(buy.key)]]),opts);c.Report.projectDetailColumns(book,null,{full:false});const s=book.find(s=>s.name==='Chi tiết chưa đầy đủ');assert(s);assert.equal(s.rows.length,1);assert.equal(s.rows[0][3],sold.shdon);assert.equal(book.find(s=>s.name==='Bán ra').rows.length,1);const files=await c.Zip.readZip(c.Xlsx.buildXlsx(book));assert.match(c.Zip.text(files['xl/workbook.xml']),/Chi tiết chưa đầy đủ/);
});
test('shared K arithmetic and preservation of PDF/MST and K dialog styling',()=>{
 const k=context().AutoTaxPeriodK;assert.equal(k.calculate(100,200,'100').value,1);assert.equal(k.calculate(100,200,'0').value,2);assert.equal(k.calculate(100,200,'-1').mode,'invalid');assert.equal(k.threshold('production'),4);
 const css=read('docs/web/web.css');for(const selector of ['stock-map-dialog','stock-grid','stock-actions'])assert(css.includes('.'+selector),selector+' shared style missing');
 for(const p of ['docs/index.html','docs/lite/index.html']){const h=read(p);for(const id of ['issuerPdfDialog','mstPasswordReminder','openingStockControl','openingStockInput','closeKWarning'])assert.match(h,new RegExp(`id=["']${id}["']`));assert.match(h,/id="issuerPdfDialog"[^>]*class="stock-map-dialog"/);assert.match(h,/id="mstPasswordReminder"[^>]*class="stock-map-dialog"/);}
});
// Actual WebResults producer in strict synthetic DOM, no generated nodes for missing IDs.
function boot(lite){
 const c=context(),html=read(lite?'docs/lite/index.html':'docs/index.html'),nodes=new Map(),events=new Map(),access=[],timers=[];
 const stored=new Map([[legacyKey,'old-record'],['autotax_imported_invoices_v122','[]'],['autotax:opening-stock:'+buy.nmmst+':2026-11-01','123']]);
 function el(tag='div'){const handlers=new Map();return {tagName:tag.toUpperCase(),value:'',open:false,hidden:false,children:[],dataset:{},style:{setProperty(){},removeProperty(){}},classList:{toggle(){}},setAttribute(){},append(...a){this.children.push(...a);},replaceChildren(...a){this.children=a;},focus(){},showModal(){this.open=true;},close(){this.open=false;this.fire('close');},addEventListener(n,f){if(!handlers.has(n))handlers.set(n,[]);handlers.get(n).push(f);},fire(n,e={}){for(const f of handlers.get(n)||[])f({target:this,preventDefault(){},...e});}};}
 for(const m of html.matchAll(/<([\w-]+)\b[^>]*\bid=["']([^"']+)["'][^>]*>/gi)){const n=el(m[1]);n.hidden=/\bhidden(?:\s|>|=)/.test(m[0]);nodes.set(m[2],n);}
 const get=id=>nodes.get(id)||null;const kinds=[{...el('input'),value:'purchase'},{...el('input'),value:'sold'}];
 Object.assign(c,{AutoTaxLite:lite,WebInvoiceApp:{getAccount:()=>({id:'fixture-owner'}),getMst:()=>buy.nmmst,getIssueDay:r=>r.tdlap.slice(0,10),searchedBothKinds:()=>true,busy:()=>false,peekDetail:()=>null},document:{readyState:'loading',body:el('body'),getElementById:get,createElement:el,querySelectorAll:q=>q.startsWith('input[name="kind"]')?kinds:[],addEventListener(n,f){if(!events.has(n))events.set(n,[]);events.get(n).push(f);},dispatchEvent(e){for(const f of events.get(e.type)||[])f(e);}},localStorage:{getItem(k){if(retired.test(k)||k===legacyKey)access.push('get '+k);return stored.get(k)??null;},setItem(k,v){if(retired.test(k)||k===legacyKey)access.push('set '+k);stored.set(k,String(v));},removeItem(k){access.push('remove '+k);stored.delete(k);},clear(){access.push('clear');stored.clear();}},indexedDB:{open(k){access.push('IDB open '+k);throw Error('no real storage');},deleteDatabase(k){access.push('IDB delete '+k);throw Error('no deletion');}},CustomEvent:class{constructor(type){this.type=type;}},matchMedia:()=>({matches:false}),setTimeout:f=>{timers.push(f);return timers.length;},clearTimeout(){},requestAnimationFrame:f=>{timers.push(f);return timers.length;},cancelAnimationFrame(){}});
 for(const name of ['TendooImport','AutoTaxWebStockCache'])Object.defineProperty(c,name,{get(){access.push('global '+name);throw Error('retired module accessed');}});
 let view;c.AutoTaxInvoiceLedger={init(){},filter:r=>r,render(r,x){view=x;},reset(){}};
 get('mstFree').value=buy.nmmst;get('fromDate').value='2026-11-01';if(get('stockPlatform'))get('stockPlatform').value='tendoo';
 vm.runInContext(read('docs/web/web-results.js'),c,{filename:'web-results.js'});c.document.dispatchEvent({type:'DOMContentLoaded'});return {c,get,stored,access,timers,view:()=>view};
}
for(const lite of [false,true])test(`actual WebResults ${lite?'Lite':'root'} boot/selection/imported marker/opening stock; no retired storage or globals`,async()=>{
 const b=boot(lite),{c,get,stored,access,timers}=b;c.WebResults.finish([buy,sold]);const v=b.view();assert(v);const key=v.importedKey(buy);get('resultRows').fire('change',{target:{closest:q=>q==='input.invoice-imported'?{checked:true,dataset:{imported:key}}:null}});assert(JSON.parse(stored.get('autotax_imported_invoices_v122')).includes(key));assert.equal(c.WebResults.excelRows().length,2);
 if(lite){assert.equal(get('openingStockInput').value,'123');get('openingStockToggle').fire('click');assert.equal(get('openingStockEditor').hidden,false);get('openingStockToggle').fire('click');assert.equal(get('openingStockEditor').hidden,true);}else{get('openingStockToggle').fire('click');get('openingStockInput').value='100';get('openingStockSave').fire('click');assert([...stored].some(([k,v])=>k.startsWith('autotax:opening-stock-v2:')&&v.includes('100')),'opening stock save missing');}
 c.WebResults.resetForSearch();c.document.dispatchEvent({type:'autotax-web-user-ready'});get('mstFree').fire('input');for(let i=0;i<timers.length&&i<50;i++)timers[i]();await new Promise(r=>setImmediate(r));assert.equal(stored.get(legacyKey),'old-record');assert.equal(access.length,0,access.join('\n'));
});
