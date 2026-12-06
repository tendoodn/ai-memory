// CC1-FIX-DATE-1 Web: invoiceCalendarDay (web.js) and isoDay (invoice-cache-v120.js) extracted verbatim.
import fs from 'node:fs';
const root=process.argv[2];
const web=fs.readFileSync(root+'/docs/web/web.js','utf8'),cache=fs.readFileSync(root+'/docs/web/invoice-cache-v120.js','utf8');
const cut=(s,a,b)=>{const i=s.indexOf(a);if(i<0)throw Error('missing '+a);return s.slice(i,s.indexOf(b,i));};
const pv=cut(web,'const parseVnDate=','\nconst dateOnly');
const w=new Function(pv+cut(web,'let vnInstantDayFormat;','\nconst invoiceIssueDay')+';return invoiceCalendarDay;')();
const c=new Function(cut(cache,'let vnInstantDayFormat;','\nconst savedRowDay')+';return isoDay;')();
const cases=[['2026-12-03T17:00:00Z','2026-12-04'],['2026-12-01T17:00:00.000Z','2026-12-02'],['2026-12-03T16:59:59Z','2026-12-03'],
 ['2026-12-04T00:00:00+07:00','2026-12-04'],['2026-11-30T17:30:00Z','2026-12-01'],['2026-12-04','2026-12-04'],['04/12/2026','2026-12-04'],['2026-12-04T09:00:00','2026-12-04'],['','']];
let ok=0,n=0;for(const [i,e] of cases)for(const [nm,f] of [['web',w],['cache',c]]){n++;const g=f(i)||'';const p=g===e;ok+=p;console.log(p?'PASS':'FAIL',nm,JSON.stringify(i),'->',g,'expect',e);}
console.log('TZ='+(process.env.TZ||'local')+' '+ok+'/'+n);process.exit(ok===n?0:1);
