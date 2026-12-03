// Actual customer loadPackages block + full combo decorator, synthetic DOM and RPC only.
// Usage: node combo-catalog-fixture.cjs <Web docs directory>
const fs=require('fs'),path=require('path'),vm=require('vm'),crypto=require('crypto');
const root=process.argv[2];if(!root)throw Error('docs directory required');
const customer=fs.readFileSync(path.join(root,'customer.js'),'utf8');
const combo=fs.readFileSync(path.join(root,'combo-portal-v118.js'),'utf8');
const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const start=customer.indexOf('const mstPackageMeta=new Map();'),end=customer.indexOf('// Bank QR is valid',start);
if(start<0||end<0)throw Error('Exact function boundaries changed; review new source before replay');
const slice=customer.slice(start,end);
const row=(code,family='mst',name=code)=>({code,family,name,quantity:3,validity_days:30,price_vnd:1000,is_combo:true});
const data365=row('DATA365','storage'); const mst=row('MST1');const t=row('T100','invoice');const extra=row('COMBO_A');
function card(title,description='original'){const h={textContent:title},p={textContent:description};return {dataset:{},querySelector:q=>q==='h3'?h:q==='p'?p:null,name:title,desc:p};}
async function run(name,rows,codes,withTendoo=false){
 const cards=[];const list={replaceChildren(fragment){cards.splice(0,cards.length,...fragment.childNodes.filter(x=>x.querySelector))},querySelector:()=>cards[0],querySelectorAll:()=>cards};
 const combos=codes.map(package_code=>({package_code,invoice_quantity:55,invoice_validity_days:30}));
 const c={console:{warn(){}},window:null,document:{createDocumentFragment:()=>({childNodes:[],append(x){this.childNodes.push(x)}}),getElementById:id=>id==='packageList'?list:null},$:id=>id==='packageList'?list:null,packageCatalogForUi:async()=>rows,packageCard:({title,description})=>({card:card(title,description)}),vnMoney:()=>'',addText(){},tendooPackageCard:withTendoo?card('TENDOO365'):null,MutationObserver:class{observe(){}},AutoTaxSharedClient:{rpc:async name=>({data:name==='addon_list_packages'?rows:[],error:null}),from:()=>({select:async()=>({data:combos,error:null})}),auth:{getSession:async()=>({data:{session:null}})}},supabase:{},addEventListener(){}};c.window=c;
 vm.createContext(c);vm.runInContext(slice,c);await vm.runInContext('loadPackages("synthetic-owner")',c);vm.runInContext(combo,c);await new Promise(setImmediate);
 const decorated=cards.filter(x=>x.dataset.autotaxCombo).map(x=>x.dataset.autotaxCombo).sort();const expected=codes.slice().sort();const data365Visible=cards.some(x=>x.name==='DATA365');const pass=JSON.stringify(decorated)===JSON.stringify(expected)&&!data365Visible;
 return {name,expected,decorated,data365Visible,rendered:cards.map(x=>x.name),pass};
}
(async()=>{const cases=[await run('single additional combo',[extra],['COMBO_A']),await run('legacy DATA365 returned alongside active combo',[data365,extra],['COMBO_A']),await run('standard MST and invoice order',[mst,t],['MST1']),await run('separate Tendoo card before additional combo',[extra],['COMBO_A'],true)];const result={source:{customer:sha(customer),combo:sha(combo),slice:sha(slice)},mode:'adapted VM, actual source slice + full decorator; mock RPC, no network',cases,pass:cases.filter(x=>x.pass).length,fail:cases.filter(x=>!x.pass).length};console.log(JSON.stringify(result,null,2));process.exitCode=result.fail?1:0})().catch(e=>{console.error(e);process.exitCode=2});
