import {readFileSync} from 'node:fs';
// Reuse the local exact-excerpt fixture. Compare both schedulers with the same
// deferred old-ticket check; this is a diagnostic, not a real server replay.
const src=readFileSync(new URL('A6-round2-tendoo.mjs',import.meta.url),'utf8');
const body=src.slice(src.indexOf('const business='),src.indexOf('let n=0;'));
const scenario=`
let f=fixture();const old=f.by(CHECK)[0];f.hide(true);f.route('/ai-import-stock/ticket/202');await f.advance(3000);f.hide(false);await f.advance(300);old.resolve(server('101'));await flush();
const oldCreates=f.by(CREATE).length;if(oldCreates){f.by(CREATE)[0].resolve({ok:true,finalState:'IMPORTED'});await flush()}
await f.advance(10000);console.log(JSON.stringify({oldCreates,newChecks:f.by(CHECK).length-1,newCreates:f.by(CREATE).length-oldCreates,automaticCreated:f.run('automaticCreated')}));`;
const prefix="import vm from 'node:vm';\nimport assert from 'node:assert/strict';\n";
const before="track();new MutationObserver(track).observe(document.documentElement,{childList:true,subtree:true});\nsetInterval(track,1300);";
const patch=readFileSync(new URL('A6-round2.patch',import.meta.url),'utf8');
const after=patch.split('diff --git ')[1].split('\n').filter(l=>l.startsWith('+')&&!l.startsWith('+++')).map(l=>l.slice(1)).join('\n');
for(const [name,scheduler] of [['baseline',before],['candidate',after]]){
 console.log(name);await import('data:text/javascript;base64,'+Buffer.from(prefix+'const scheduler='+JSON.stringify(scheduler)+';\n'+body+scenario).toString('base64'));
}
