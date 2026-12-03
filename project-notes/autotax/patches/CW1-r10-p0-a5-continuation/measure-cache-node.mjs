import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { performance } from 'node:perf_hooks';
import { setTimeout as sleep } from 'node:timers/promises';
import vm from 'node:vm';

const [variant, file] = process.argv.slice(2);
assert.ok(['base', 'candidate'].includes(variant) && file && globalThis.gc);
const source = readFileSync(file, 'utf8');
const adapted = source.replace(/\}\)\(\);\s*$/, `
window.lab = {
  remember, memory,
  clear() { for (const key of memory.keys()) ${variant === 'candidate' ? 'forgetMemory(key)' : 'memory.delete(key)'}; },
  has(key) { return memory.has(key); },
};
})();`);
assert.notEqual(source, adapted);
const context = vm.createContext({ window: {}, performance, queueMicrotask });
vm.runInContext(adapted, context);
vm.runInContext(`
const scope = {userId:'cw1-synthetic', mst:'1234567890'};
const row = i => ({kind:'sold', khmshdon:'1', khhdon:'TEST', shdon:String(i), nbmst:scope.mst, nmmst:'0123456789'});
const keyFor = i => 'xmlmeta4|'+scope.userId+'|'+scope.mst+'|'+window.AutoTaxInvoiceCache.identity(row(i))+'|original-xml';
const savedRecord = (i, size) => ({key:keyFor(i), expiresAt:0, durableXml:true,
  detail:{source:'xml', xml:new Uint8Array(size).fill((i % 251)+1)}});
const add = (first, end, size) => {
  const times = [];
  for (let i = first; i < end; i++) {
    const record = savedRecord(i, size);
    const t = performance.now();
    window.lab.remember(record.key, record);
    times.push(performance.now()-t);
  }
  return times;
};
let idbGets = 0;
// Only the IndexedDB readonly callback shape is simulated. A fixture recreates
// the evicted XML record and lets the source execute the public fallback path.
const db = { transaction(store, mode) {
  if (store !== 'invoices' || mode !== 'readonly') throw Error('unexpected fixture operation');
  const tx = { objectStore: () => ({get(key) {
    if (key !== keyFor(0)) throw Error('unexpected fixture key');
    idbGets++;
    const request = {result:savedRecord(0, 512*1024)};
    queueMicrotask(() => { request.onsuccess(); tx.oncomplete(); });
    return request;
  }}) };
  return tx;
}};
globalThis.indexedDB = {open() {
  const request = {result:db};
  queueMicrotask(() => request.onsuccess());
  return request;
}};
`, context);
const run = code => vm.runInContext(code, context);
const stats = () => run('window.AutoTaxInvoiceCache.stats()');
const samples = [];
async function sample(phase) {
  await sleep(25);
  globalThis.gc();
  await sleep(25);
  globalThis.gc();
  const {rss, heapUsed, external, arrayBuffers} = process.memoryUsage();
  const result = { phase, rss, heapUsed, external, arrayBuffers, ...stats() };
  samples.push(result);
  console.log(JSON.stringify(result));
  return result;
}
function summary(values) {
  const ordered = [...values].sort((a,b) => a-b);
  const quantile = p => Number(ordered[Math.ceil(p*ordered.length)-1].toFixed(6));
  return { n:ordered.length, p50Ms:quantile(0.50), p95Ms:quantile(0.95), maxMs:ordered.at(-1) };
}

console.log(JSON.stringify({variant,node:process.version, measurement:'Node process after forced GC', persistence:'mock IndexedDB callback', scope:'one synthetic Node VM module instance'}));
const empty = await sample('empty');
run('add(0, 200, 64)');
assert.equal(stats().memoryItems, 180);
assert.ok(!run('window.lab.has(keyFor(0))'));
assert.ok(run('window.lab.has(keyFor(199))'));
console.log('count cap PASS 180/200 small entries, oldest first');
run('window.lab.clear()');
const admissions = run('add(0, 180, 512*1024)');
const burst = await sample('burst-180x512KiB');
assert.equal(burst.memoryItems, variant === 'candidate' ? 63 : 180);
if (variant === 'candidate') {
  assert.equal(burst.memoryByteLimit, 32*1024*1024);
  assert.ok(burst.memoryEstimatedBytes <= burst.memoryByteLimit);
  assert.ok(!run('window.lab.has(keyFor(0))'));
}
const result = await run(`(async () => {
  const t = performance.now();
  const returned = await window.AutoTaxInvoiceCache.getXml(scope,row(0));
  const lookupMs = performance.now()-t;
  const warm = [];
  for (let i=0;i<300;i++) {
    const start=performance.now();
    const hit=await window.AutoTaxInvoiceCache.getXml(scope,row(0));
    if (hit !== returned) throw Error('expected warm object identity');
    warm.push(performance.now()-start);
  }
  return {lookupMs,warm,length:returned.xml.length, first:returned.xml[0], last:returned.xml.at(-1),idbGets};
})()`);
assert.equal(result.length, 512*1024);
assert.equal(result.first, 1);
assert.equal(result.last, 1);
assert.equal(result.idbGets, variant === 'candidate' ? 1 : 0);
console.log(JSON.stringify({admission:summary(admissions),warm:summary(result.warm),firstLookupMs:result.lookupMs,idbGets:result.idbGets}));
const soakStart = performance.now();
const soakAdmissions = [];
for (let batch=0; batch<15; batch++) {
  const first = (batch+1)*180;
  soakAdmissions.push(...run(`add(${first}, ${first+180}, 512*1024)`));
  const point = await sample(`soak-${batch+1}`);
  assert.equal(point.memoryItems, burst.memoryItems);
  if (variant === 'candidate') assert.ok(point.memoryEstimatedBytes <= burst.memoryByteLimit);
  await sleep(2000);
}
const soak = samples.filter(point => point.phase.startsWith('soak-'));
console.log(JSON.stringify({soakSeconds:(performance.now()-soakStart)/1000,churnAdmissions:2700,
  burstArrayBuffersDelta:burst.arrayBuffers-empty.arrayBuffers, burstRssDelta:burst.rss-empty.rss,
  soakRssRange:[Math.min(...soak.map(x=>x.rss)),Math.max(...soak.map(x=>x.rss))],
  soakArrayBuffersRange:[Math.min(...soak.map(x=>x.arrayBuffers)),Math.max(...soak.map(x=>x.arrayBuffers))],
  soakAdmissions:summary(soakAdmissions)}));
