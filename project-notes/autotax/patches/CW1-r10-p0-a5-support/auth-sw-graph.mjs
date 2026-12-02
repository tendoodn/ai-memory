import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {join} from 'node:path';
import vm from 'node:vm';
const roots=process.argv.slice(2);
assert.equal(roots.length,2);
const origin='https://tracuuhoadon.top';
const pages=[['/','index.html','root'],['/lite/','lite/index.html','lite'],
 ['/login/','login/index.html','root'],['/signin/','signin/index.html','root']];
for(const root of roots){
 const read=path=>readFileSync(join(root,'docs',path),'utf8');
 const lists={};
 for(const [key,file,ident] of [['root','sw.js','STATIC'],['lite','lite/sw.js','STATIC_ASSETS']]){
  const scope={self:{location:{origin},addEventListener(){}},URL,Set};
  vm.runInNewContext(read(file)+';globalThis.fixtureAssets='+ident,scope);
  lists[key]=new Set(scope.fixtureAssets.map(v=>new URL(v,origin).href));
  const absent=[...lists[key]].map(v=>new URL(v).pathname).filter(p=>!existsSync(join(root,'docs',p.slice(1))));
  console.log(JSON.stringify({root,key,allowlist:lists[key].size,missingAtSource:absent}));
 }
 for(const [route,file,key] of pages){
  const urls=[...read(file).matchAll(/<script\b[^>]*\bsrc\s*=\s*["']([^"']+)["']/gi)]
    .map(match=>new URL(match[1],origin+route)).filter(url=>url.origin===origin);
  const bridge=urls.filter(url=>url.pathname==='/auth-extension-bridge.js');
  assert.equal(bridge.length,1,route);
  assert.ok(lists[key].has(bridge[0].href),route);
  const authGaps=urls.filter(url=>/auth|account-flow|autotax-contract|customer|pwa-install|\/vault/i.test(url.pathname)&&!lists[key].has(url.href));
  console.log(JSON.stringify({root,route,key,bridge:bridge[0].pathname+bridge[0].search,authGaps:authGaps.map(x=>x.pathname+x.search)}));
 }
}
console.log('PASS: exact page bridge URL exists in the applicable SW allowlist for all four entrypoints');
