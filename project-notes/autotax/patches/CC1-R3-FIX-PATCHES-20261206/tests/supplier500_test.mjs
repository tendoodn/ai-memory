// BUG-TENDOO-SUPPLIER-500 MOCK/ADAPTED unit test: resolveSupplier is extracted verbatim from
// <addon>/tendoo-direct-api.js and run against a scripted in-memory Tendoo contacts API.
// No network, no Tendoo account. usage: node supplier500_test.mjs <addon-root>
import fs from 'node:fs';
const src=fs.readFileSync(process.argv[2]+'/tendoo-direct-api.js','utf8');
const body=src.slice(src.indexOf('  function normalName(value){'),src.indexOf('  // TEST10:'));
const BIZ='11111111-1111-4111-8111-111111111111',OTHER='22222222-2222-4222-8222-222222222222';
const uid=n=>'aaaaaaaa-0000-4000-8000-'+String(n).padStart(12,'0');
const NAME='CONG TY THU NGHIEM NCC',MST='0000000009';
function api(sc){
  const log={get:0,post:0,progress:[]};let created=0;
  const db=[...(sc.contacts||[])];
  const page=(rows,p,size=100)=>rows.slice((p-1)*size,p*size);
  async function getJson(_b,method,path,body,_t,transport){
    if(method==='GET'){
      log.get++;
      if(sc.getFail&&sc.getFail(log.get))
        {const e=Error('Tendoo API /business/v2/contacts HTTP 500');e.httpStatus=500;throw e;}
      const q=new URLSearchParams(path.split('?')[1]);const p=Number(q.get('page'));
      const visible=db.filter(c=>!c.hiddenUntilGet||log.get>=c.hiddenUntilGet);
      const rows=q.get('search')?visible.filter(c=>c.contact_name===q.get('search')):visible;
      return {data:page(rows,p),meta:{total_pages:sc.totalPages??Math.max(1,Math.ceil(rows.length/100))}};
    }
    const send=async()=>{
      log.post++;const step=sc.posts[log.post-1]||{status:500};
      if(step.persist){db.push({id:uid(900+(++created)),business_id:BIZ,contact_name:body.contact_name,
        contact_role:'supplier',billing_info:{tax_code:body.billing_info.tax_code},hiddenUntilGet:step.visibleAfterGet?log.get+step.visibleAfterGet:0});}
      if(step.throw)throw new TypeError('Failed to fetch');
      if(step.status>=400){const e=Error('Tendoo API /business/v2/contacts HTTP '+step.status);e.httpStatus=step.status;throw e;}
      const last=db.at(-1);
      return step.noId?{success:true,data:{}}:{success:true,data:{id:last.id,business_id:BIZ,contact_name:last.contact_name}};
    };
    return transport?transport(send):send();
  }
  const progress=async(_t,_k,text)=>{log.progress.push(text)};
  const PATHS={contacts:'/business/v2/contacts'};
  const tokenOK=v=>/^[0-9a-f-]{36}$/i.test(String(v||''));
  function requireData(v,l){if(!v||typeof v!=='object'||Array.isArray(v))throw Error(l+' không trả dữ liệu hợp lệ.');return v;}
  const fns=new Function('getJson','progress','PATHS','tokenOK','requireData',body+';return {resolveSupplier};')(getJson,progress,PATHS,tokenOK,requireData);
  return {log,db,run:(opts={})=>fns.resolveSupplier('Bearer x',BIZ,MST,NAME,1,'k',null,{requeryWaits:[0,0,0],...opts})};
}
const contact=(n,name,tax,biz=BIZ)=>({id:uid(n),business_id:biz,contact_name:name,contact_role:'supplier',billing_info:{tax_code:tax}});
const cases=[
 ['S1 500 but created -> found on re-query, no 2nd POST',{posts:[{status:500,persist:true}]},
   (r,l)=>r.ok&&l.post===1&&r.v.id===uid(901)],
 ['S2 500 not created, re-query proves absent -> exactly one retry POST succeeds',{posts:[{status:500},{status:200,persist:true}]},
   (r,l)=>r.ok&&l.post===2&&r.v.id===uid(901)],
 ['S3 500 twice not created -> safe stop after 2 POSTs',{posts:[{status:500},{status:500}]},
   (r,l)=>!r.ok&&l.post===2&&/Dừng an toàn/.test(r.e)&&r.err.supplierUnconfirmed===true],
 ['S4 500 and re-query GET fails -> no retry, safe stop',{posts:[{status:500}],getFail:n=>n>=3},
   (r,l)=>!r.ok&&l.post===1&&/chưa thể kiểm chứng/.test(r.e)],
 ['S5 422 rejection -> one re-query, no retry',{posts:[{status:422}]},
   (r,l)=>!r.ok&&l.post===1&&/HTTP 422/.test(r.e)],
 ['S6 blocked before send (scope) -> no re-query, no POST',{posts:[]},
   (r,l)=>!r.ok&&l.post===0&&r.e==='scope changed'&&!l.progress.some(t=>/tìm lại/.test(t)),{transport:()=>{throw Error('scope changed')}}],
 ['S7 2xx without id (ambiguous) but created -> found, no 2nd POST',{posts:[{status:200,noId:true,persist:true}]},
   (r,l)=>r.ok&&l.post===1&&r.v.id===uid(901)],
 ['S8 existing compatible supplier -> no POST',{contacts:[contact(1,NAME,MST)],posts:[]},
   (r,l)=>r.ok&&l.post===0&&r.v.id===uid(1)],
 ['S9 same name, different known MST -> safe stop, no POST',{contacts:[contact(1,NAME,'0000000008')],posts:[]},
   (r,l)=>!r.ok&&l.post===0&&/khác MST/.test(r.e)],
 ['S10 >10 pages store (incomplete scan) -> no retry after 500',{contacts:[],totalPages:12,posts:[{status:500}]},
   (r,l)=>!r.ok&&l.post===1&&/chưa thể kiểm chứng/.test(r.e)],
 ['S11 401 on POST -> no re-query, no retry',{posts:[{status:401}]},
   (r,l)=>!r.ok&&l.post===1&&!l.progress.some(t=>/tìm lại/.test(t))],
 ['S12 first compatible in Tendoo order; other-store contact ignored',{contacts:[contact(5,NAME,MST,OTHER),contact(6,NAME,''),contact(7,NAME,MST)],posts:[]},
   (r,l)=>r.ok&&l.post===0&&r.v.id===uid(6)],
 ['S13 timeout, contact visible only after delay (3rd lookup) -> adopted, 1 POST',{posts:[{throw:true,persist:true,visibleAfterGet:3}]},
   (r,l)=>r.ok&&l.post===1&&r.v.id===uid(901)],
];
let pass=0;
for(const [name,sc,check,opts] of cases){
  const a=api(sc);let r;
  try{r={ok:true,v:await a.run(opts)}}catch(err){r={ok:false,e:String(err.message),err}}
  const ok=!!check(r,a.log);pass+=ok;
  console.log(ok?'PASS':'FAIL',name,'| posts='+a.log.post,'gets='+a.log.get,r.ok?'id='+r.v.id.slice(-3):'err='+r.e.slice(0,90));
}
console.log(pass+'/'+cases.length);process.exit(pass===cases.length?0:1);
