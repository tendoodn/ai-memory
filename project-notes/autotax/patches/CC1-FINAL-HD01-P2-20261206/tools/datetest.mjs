import fs from 'node:fs';
const src=fs.readFileSync(process.argv[2],'utf8');
const start=src.indexOf('let invoiceDateFormatter;'),end=src.indexOf('\n',src.indexOf('function importDateKey('));
const api=new Function(src.slice(start,end)+';return {invoiceDateVN,importDateKey};')();
const cases=[['2026-12-03T17:00:00Z','04/12/2026'],['2026-12-01T17:00:00.000Z','02/12/2026'],['2026-12-04T00:00:00+07:00','04/12/2026'],
 ['2026-12-04','04/12/2026'],['04/12/2026','04/12/2026'],['2026-12-03T16:59:59Z','03/12/2026'],['','' ],['garbage','']];
let ok=0;for(const [i,e] of cases){const g=api.invoiceDateVN(i);const p=g===e;ok+=p;console.log(p?'PASS':'FAIL',JSON.stringify(i),'->',g,'expect',e);}
const k=[api.importDateKey('2026-12-03T17:00:00Z'),api.importDateKey('2026-12-01T17:00:00Z'),api.importDateKey('')];
const kp=k.join(',')==='20261204,20261202,99999999';ok+=kp;console.log(kp?'PASS':'FAIL','importDateKey',k.join(','));
console.log(`${ok}/${cases.length+1}`);
