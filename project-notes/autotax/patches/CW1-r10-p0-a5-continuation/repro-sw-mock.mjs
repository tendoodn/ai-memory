import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join, resolve, sep} from 'node:path';
import vm from 'node:vm';

const origin = 'https://cw1.synthetic.invalid';
const contract = '/autotax-contract.js?v=1.3.0.1';
const previousInvoice = '/web/invoice-cache-v120.js?v=20261128-qa13-enrich';
const currentInvoice = '/web/invoice-cache-v120.js?v=20261203-p0-memory1';
const fromFile = request => typeof request === 'string' ? request : request.url;
const cacheKey = request => new URL(fromFile(request), origin).href;

async function factory(scope) {
  const bank = new Map();
  const fetch = async request => {
    const url = new URL(fromFile(request), origin);
    if (!state.online) throw Error('mock offline');
    assert.equal(url.origin, origin);
    const target = resolve(state.dir, '.' + url.pathname);
    if (!target.startsWith(state.dir + sep)) return new Response(null, {status:404});
    try { return new Response(await readFile(target)); }
    catch { return new Response(null, {status:404}); }
  };
  const cacheStorage = {
    async open(name) {
      if (!bank.has(name)) bank.set(name, new Map());
      const cache = bank.get(name);
      return {
        async add(request) {
          const response = await fetch(request);
          if (!response.ok) throw Error('uncacheable');
          cache.set(cacheKey(request), response);
        },
        async match(request) { return cache.get(cacheKey(request))?.clone(); },
        async put(request, response) { cache.set(cacheKey(request), response); },
      };
    },
    async keys() { return [...bank.keys()]; },
    async delete(name) { return bank.delete(name); },
  };
  const state = {online:true, dir:null, claims:0};
  return {
    state, bank,
    async boot(dir) {
      state.dir = resolve(dir, 'docs');
      state.online = true;
      const handlers = {};
      const self = {
        location:{origin},
        addEventListener(type, fn) { handlers[type] = fn; },
        skipWaiting() {},
        clients:{async claim() { state.claims++; }},
      };
      vm.runInNewContext(await readFile(join(state.dir, scope === '/' ? 'sw.js' : 'lite/sw.js'), 'utf8'), {
        self, URL, Response, fetch, caches:cacheStorage,
      });
      async function fire(type, request) {
        let response;
        const pending = [];
        handlers[type]({request, waitUntil(p) { pending.push(p); }, respondWith(p) { response = p; }});
        if (type === 'fetch') response = await (response ?? fetch(request)).catch(() => Response.error());
        await Promise.all(pending);
        return response;
      }
      await fire('install');
      await fire('activate');
      return (path, mode='same-origin') => fire('fetch', {url:new URL(path, origin).href, mode, method:'GET'});
    },
  };
}

for (const scope of ['/', '/lite/']) {
  const runtimes = await factory(scope);
  const baseline = await runtimes.boot('base');
  const onlineBase = await baseline(contract);
  assert.equal(onlineBase.status, 200);
  runtimes.state.online = false;
  const baseOffline = (await baseline(contract)).status;
  assert.equal(baseOffline, scope === '/lite/' ? 200 : 0);
  const prior = await runtimes.boot('prior');
  assert.equal((await prior(contract)).status, 200);
  runtimes.state.online = false;
  const priorOffline = (await prior(contract)).status;
  assert.equal(priorOffline, 0);
  const candidate = await runtimes.boot('candidate');
  runtimes.state.online = false;
  const coldCandidate = (await candidate(contract)).status;
  assert.equal(coldCandidate, 0);
  runtimes.state.online = true;
  const warm = await candidate(contract);
  assert.equal(warm.status, 200);
  const expected = await readFile('candidate/docs/autotax-contract.js');
  assert.deepEqual(Buffer.from(await warm.arrayBuffer()), expected);
  assert.equal((await candidate(contract+'&unexpected=1')).status, 200);
  runtimes.state.online = false;
  const offline = await candidate(contract);
  assert.equal(offline.status, 200);
  assert.deepEqual(Buffer.from(await offline.arrayBuffer()), expected);
  assert.equal((await candidate(contract+'&unexpected=1')).status, 0);
  assert.equal((await candidate(scope, 'navigate')).status, 503);
  console.log(JSON.stringify({scope, exactContract:{baseOffline,priorOffline,coldCandidate,afterWarm:offline.status},unlistedQueryOffline:0,offlineNav:503}));

  const previous = await runtimes.boot('stage-graph');
  runtimes.state.online = false;
  assert.equal((await previous(previousInvoice)).status, 200);
  const updated = await runtimes.boot('candidate');
  runtimes.state.online = false;
  const afterUpdate = [(await updated(previousInvoice)).status, (await updated(currentInvoice)).status];
  assert.deepEqual(afterUpdate, [0,200]);
  assert.equal(runtimes.bank.size, 1);
  const rollback = await runtimes.boot('stage-graph');
  runtimes.state.online = false;
  const afterRollback = [(await rollback(previousInvoice)).status, (await rollback(currentInvoice)).status];
  assert.deepEqual(afterRollback, [200,0]);
  assert.equal(runtimes.bank.size, 1);
  console.log(JSON.stringify({scope,afterUpdate,afterRollback,queryOrder:['previous','current'],claims:runtimes.state.claims,model:'mock CacheStorage/fetch; no real tab'}));
}
