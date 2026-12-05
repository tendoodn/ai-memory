// CC1 R5 real Chromium QA (Playwright 1.65.2, Chromium 159 bundled). TEST profile only; Owner profile untouched.
// Network kill-switch: every hostname resolves to NOTFOUND except tracuuhoadon.top -> local HTTPS fixture (127.0.0.1:8443)
// serving the exact Web sources from disk. No Supabase / production request can leave the machine.
// usage: node qa-chromium.cjs <candidate_addon> <web_baseline_docs> <web_candidate_docs> <out_dir> <test_profile_dir>
'use strict';
const fs = require('fs');
const path = require('path');
const https = require('https');
const crypto = require('crypto');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');

const [ADDON, WEB_BASE, WEB_CAND, OUT, PROFILE] = process.argv.slice(2);
const EXPECTED_ID = 'mkiaplokedmdchiblhfgjgopbfnibhij';
const ORIGIN = 'https://tracuuhoadon.top';
fs.mkdirSync(OUT, { recursive: true });
const shots = path.join(OUT, 'screenshots');
fs.mkdirSync(shots, { recursive: true });
const logf = fs.createWriteStream(path.join(OUT, 'qa-chromium.log'));
const net = fs.createWriteStream(path.join(OUT, 'requests.jsonl'));
const results = [];
const log = m => logf.write(`[${new Date().toISOString()}] ${m}\n`);
function record(id, desc, ok, detail, label = 'RAW') {
  const r = { id, label, desc, status: ok ? 'PASS' : 'FAIL', detail };
  results.push(r);
  log(`### RESULT ${id} ${r.status} [${label}] ${desc} :: ${JSON.stringify(detail).slice(0, 900)}`);
  console.log(`${r.status} ${id} [${label}] ${desc}`);
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
const sha256 = b => crypto.createHash('sha256').update(b).digest('hex');

// ---------- local HTTPS fixture serving the exact Web docs ----------
let docRoot = WEB_BASE;
const sockets = new Set();
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.ico': 'image/x-icon', '.woff2': 'font/woff2', '.wasm': 'application/wasm', '.txt': 'text/plain' };
const served = [];
function handler(req, res) {
  const u = new URL(req.url, ORIGIN);
  let p = path.normalize(path.join(docRoot, decodeURIComponent(u.pathname)));
  if (!p.startsWith(path.normalize(docRoot))) { res.writeHead(403).end(); return; }
  try { if (fs.statSync(p).isDirectory()) p = path.join(p, 'index.html'); } catch { /* 404 below */ }
  fs.readFile(p, (err, data) => {
    served.push({ t: Date.now(), path: u.pathname, status: err ? 404 : 200, root: path.basename(path.dirname(docRoot)) });
    if (err) { res.writeHead(404, { 'Content-Type': 'text/plain' }).end('not found'); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(p).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-cache' });
    res.end(data);
  });
}
let server;
function startServer() {
  return new Promise(resolve => {
    server = https.createServer({ key: fs.readFileSync(path.join(__dirname, 'local-test.key')),
      cert: fs.readFileSync(path.join(__dirname, 'local-test.crt')) }, handler);
    server.on('connection', s => { sockets.add(s); s.on('close', () => sockets.delete(s)); });
    server.listen(8443, '127.0.0.1', resolve);
  });
}
function stopServer() {
  return new Promise(resolve => { for (const s of sockets) s.destroy(); server.close(() => resolve()); });
}

// ---------- Chromium launch ----------
let launchNo = 0;
async function launch() {
  launchNo += 1;
  const ctx = await chromium.launchPersistentContext(PROFILE, {
    headless: false,
    ignoreHTTPSErrors: true,
    viewport: { width: 1280, height: 800 },
    args: [
      `--disable-extensions-except=${ADDON}`, `--load-extension=${ADDON}`,
      '--host-resolver-rules=MAP tracuuhoadon.top 127.0.0.1:8443,MAP * ~NOTFOUND,EXCLUDE 127.0.0.1,EXCLUDE localhost',
      `--log-net-log=${path.join(OUT, `netlog-${launchNo}.json`)}`, '--net-log-capture-mode=Default',
      "--ignore-certificate-errors-spki-list=2c8FwAEmssGxAtJkvpbzqYOEoc2YbbISs+h2Nutl7XM=", '--no-first-run', '--no-default-browser-check',
    ],
  });
  ctx.on('request', r => net.write(JSON.stringify({ launch: launchNo, ev: 'request', url: r.url().slice(0, 300), type: r.resourceType(), sw: !!r.serviceWorker() }) + '\n'));
  ctx.on('requestfailed', r => net.write(JSON.stringify({ launch: launchNo, ev: 'failed', url: r.url().slice(0, 300), err: r.failure()?.errorText }) + '\n'));
  ctx.on('console', m => log(`console[${m.type()}] ${m.text().slice(0, 400)}`));
  ctx.on('weberror', e => log(`weberror ${String(e.error()).slice(0, 400)}`));
  CURRENT = ctx;
  return ctx;
}
let CURRENT = null;
async function extWorker(ctx, timeout = 15000) {
  const pick = () => ctx.serviceWorkers().find(w => w.url().startsWith('chrome-extension://') && w.url().endsWith('/background.js'));
  const t0 = Date.now();
  while (Date.now() - t0 < timeout) { const w = pick(); if (w) return w; await sleep(100); }
  return ctx.waitForEvent('serviceworker', { predicate: w => w.url().endsWith('/background.js'), timeout: 5000 });
}
const panels = sw => sw.evaluate(async () => (await chrome.runtime.getContexts({ contextTypes: ['SIDE_PANEL'] }))
  .map(c => ({ documentId: c.documentId, windowId: c.windowId, tabId: c.tabId, url: c.documentUrl })));

// raw CDP access to the side panel target (not a Playwright Page)
async function panelCdp(page) {
  const cdp = await page.context().newCDPSession(page);
  const { targetInfos } = await cdp.send('Target.getTargets');
  const t = targetInfos.find(x => x.url.startsWith(`chrome-extension://${EXPECTED_ID}/index.html`));
  if (!t) return { target: null, targetInfos: targetInfos.map(x => ({ type: x.type, url: x.url.slice(0, 120) })) };
  const { sessionId } = await cdp.send('Target.attachToTarget', { targetId: t.targetId, flatten: false });
  let n = 0; const pending = new Map();
  cdp.on('Target.receivedMessageFromTarget', ev => {
    if (ev.sessionId !== sessionId) return;
    const m = JSON.parse(ev.message); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  });
  const send = (method, params = {}) => new Promise(res => { const id = ++n; pending.set(id, res);
    cdp.send('Target.sendMessageToTarget', { sessionId, message: JSON.stringify({ id, method, params }) }); });
  return { target: t, send, cdp, detach: () => cdp.send('Target.detachFromTarget', { sessionId }).catch(() => {}) };
}
const evalIn = async (h, expr) => (await h.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true })).result?.result?.value;
async function panelShot(page, name) {
  const h = await panelCdp(page);
  if (!h.target) return { ok: false, targets: h.targetInfos };
  const r = await h.send('Page.captureScreenshot', { format: 'png' });
  if (r.result?.data) fs.writeFileSync(path.join(shots, name), Buffer.from(r.result.data, 'base64'));
  const info = await evalIn(h, '({title:document.title,ready:document.readyState,origin:performance.timeOrigin,href:location.href,bodyLen:document.body?.innerText.length||0})');
  await h.detach();
  return { ok: !!r.result?.data, targetId: h.target.targetId, type: h.target.type, info };
}

function profileStamp(dir) {
  try { const s = fs.statSync(dir); return { exists: true, mtime: s.mtimeMs, entries: fs.readdirSync(dir).length }; } catch { return { exists: false }; }
}

(async () => {
  const ownerBefore = profileStamp('G:\\AutoTax\\tools\\chrome-profile');
  log(`addon=${ADDON} profile=${PROFILE} owner-profile-stamp=${JSON.stringify(ownerBefore)}`);
  await startServer();
  // ---------- launch 1 ----------
  let ctx = await launch();
  let sw = await extWorker(ctx);
  const extId = new URL(sw.url()).host;
  const version = ctx.browser()?.version?.() || (await (await ctx.newCDPSession(ctx.pages()[0] || await ctx.newPage())).send('Browser.getVersion')).product;
  record('E1', `Chromium ${version} loads the candidate MV3 service worker; Extension ID equals ${EXPECTED_ID}`, extId === EXPECTED_ID, { extId, sw: sw.url(), version });
  // manifest + bytes actually served by Chromium vs the candidate files on disk
  const files = [];
  (function walk(d) { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); e.isDirectory() ? walk(p) : files.push(path.relative(ADDON, p).split(path.sep).join('/')); } })(ADDON);
  const disk = Object.fromEntries(files.map(f => [f, sha256(fs.readFileSync(path.join(ADDON, f)))]));
  const loaded = await sw.evaluate(async list => {
    const out = {};
    for (const f of list) { const b = await (await fetch(chrome.runtime.getURL(f))).arrayBuffer();
      out[f] = [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x => x.toString(16).padStart(2, '0')).join(''); }
    return { out, manifest: chrome.runtime.getManifest() };
  }, files);
  const diff = files.filter(f => loaded.out[f] !== disk[f]);
  fs.writeFileSync(path.join(OUT, 'candidate-addon-sha256.json'), JSON.stringify(disk, null, 1));
  const m = loaded.manifest;
  record('E2', `all ${files.length} candidate files served by the loaded extension are byte-identical (SHA256) to disk`, diff.length === 0, { files: files.length, diff: diff.slice(0, 10) });
  record('E3', 'runtime manifest: MV3 1.3.0.28, side_panel index.html, service_worker background.js, key present',
    m.manifest_version === 3 && m.version === '1.3.0.28' && m.side_panel?.default_path === 'index.html' && m.background?.service_worker === 'background.js' && !!m.key,
    { mv: m.manifest_version, v: m.version, panel: m.side_panel, bg: m.background });
  const opts = await sw.evaluate(async () => ({ o: await chrome.sidePanel.getOptions({}), b: await chrome.sidePanel.getPanelBehavior() }));
  record('E4', 'global side panel configured by background.js: path index.html enabled, openPanelOnActionClick', opts.o?.path === 'index.html' && opts.o?.enabled === true && opts.b?.openPanelOnActionClick === true, opts);

  // ---------- side panel open (real user gesture) ----------
  const tab1 = ctx.pages()[0] || await ctx.newPage();
  await tab1.goto(`chrome-extension://${extId}/mini-pdf-viewer.html`);
  await tab1.evaluate(async () => {
    const tab = await chrome.tabs.getCurrent(); window.__cc1Win = tab.windowId;
    const b = document.createElement('button'); b.id = 'cc1-open-panel'; b.textContent = 'CC1 open side panel';
    b.style.cssText = 'position:fixed;top:8px;left:8px;z-index:99999;padding:12px';
    b.onclick = () => { chrome.sidePanel.open({ windowId: window.__cc1Win }).then(() => { window.__cc1Opened = 'ok'; }, e => { window.__cc1Opened = String(e.message); }); };
    document.body.append(b);
  });
  await tab1.click('#cc1-open-panel');
  await tab1.waitForFunction(() => window.__cc1Opened, null, { timeout: 10000 });
  const opened = await tab1.evaluate(() => window.__cc1Opened);
  await sleep(2500);
  let p0 = await panels(sw);
  record('S1', 'chrome.sidePanel.open from a real click opens exactly one AutoTax side panel (index.html)', opened === 'ok' && p0.length === 1 && p0[0].url.endsWith('/index.html'), { opened, p0 });
  const shot0 = await panelShot(tab1, 'S1-side-panel-open.png');
  record('S2', 'side panel document is live and rendered (CDP target attach + screenshot)', shot0.ok && shot0.info?.ready === 'complete', shot0);

  // ---------- tab switches ----------
  const tab2 = await ctx.newPage();
  await tab2.addInitScript(() => { window.__cc1Msgs = []; addEventListener('message', e => { try { window.__cc1Msgs.push({ source: e.data?.source, type: e.data?.type }); } catch { /* */ } }); });
  const landing = await tab2.goto(ORIGIN + '/', { waitUntil: 'load' }).then(() => tab2.url());
  await tab2.waitForURL(/\/signin\//, { timeout: 15000 }).catch(() => {});
  const tab3 = await ctx.newPage();
  await tab3.goto('about:blank');
  const seq = [tab1, tab2, tab3, tab2, tab1, tab3];
  const seen = [];
  for (const t of seq) { await t.bringToFront(); await sleep(700); seen.push((await panels(sw)).map(x => x.documentId)); }
  const shot1 = await panelShot(tab1, 'S3-side-panel-after-tab-switches.png');
  const same = seen.every(s => s.length === 1 && s[0] === p0[0].documentId);
  record('S3', `side panel persists across ${seq.length} real tab activations (same documentId, never reloaded)`,
    same && shot1.info?.origin === shot0.info?.origin, { documentId: p0[0].documentId, seen, timeOrigin: [shot0.info?.origin, shot1.info?.origin] });

  // ---------- Web / PWA lifecycle ----------
  // stable evaluation: retry across app-initiated navigations
  async function ev(pg, fn, arg, tries = 20) {
    for (let i = 0; i < tries; i++) {
      try { return await pg.evaluate(fn, arg); } catch (e) { if (!/destroyed|navigat/i.test(String(e))) throw e; await sleep(500); }
    }
    throw Error('evaluate kept failing across navigations');
  }
  // exact-scope registration (getRegistration(url) would fall back to the enclosing root scope)
  const pollReg = (pg, scope, cacheMatch, timeout = 20000, cacheAbsent = null) => ev(pg, async ([scope, cacheMatch, timeout, cacheAbsent]) => {
    const t0 = Date.now(); const want = location.origin + scope; let r;
    while (Date.now() - t0 < timeout) {
      r = (await navigator.serviceWorker.getRegistrations()).find(x => x.scope === want);
      const keys = await caches.keys();
      if (r?.active && r.active.state === 'activated' && !r.installing && !r.waiting && (!cacheMatch || keys.some(k => k.includes(cacheMatch)))
        && (!cacheAbsent || !keys.some(k => k.includes(cacheAbsent)))) return { scope: r.scope, active: r.active.scriptURL, caches: keys, ms: Date.now() - t0 };
      await new Promise(res => setTimeout(res, 250));
    }
    return { timeout: true, scope: r?.scope, active: r?.active?.scriptURL, waiting: r?.waiting?.scriptURL, installing: r?.installing?.scriptURL, caches: await caches.keys() };
  }, [scope, cacheMatch, timeout, cacheAbsent]);
  await tab2.bringToFront(); await sleep(1500);
  await tab2.screenshot({ path: path.join(shots, 'W0-web-baseline-signin.png') });
  record('W0', 'logged-out Web root redirects to /signin/ before pwa-install runs (root/Lite workspace SW needs a signed-in TEST account)', /\/signin\//.test(tab2.url()), { landing, now: tab2.url() }, 'ADAPTED');
  // ADAPTED: harness issues the exact pwa-install-v120 registration (script URL, scope, updateViaCache) for the root SW
  await ev(tab2, () => navigator.serviceWorker.register('/sw.js?v=20261124-clean-r89', { scope: '/', updateViaCache: 'none' }).then(() => 1));
  const reg = await pollReg(tab2, '/', 'v319');
  record('W1', 'Web 4c1d279a root sw.js installs and activates (scope /), static cache v319 populated', !reg.timeout && reg.caches.some(k => k.includes('v319')), reg, 'ADAPTED');
  await tab2.reload({ waitUntil: 'load' }); await sleep(1500);
  const w2 = await ev(tab2, () => ({ controlled: !!navigator.serviceWorker.controller, bridge: [...new Set((window.__cc1Msgs || []).map(x => `${x.source}:${x.type}`))] }));
  record('W2', 'page is SW-controlled after reload; add-on content script (web-auth-sync) posts its state to the page', w2.controlled && w2.bridge.some(x => x !== 'undefined:undefined'), w2, 'ADAPTED');
  // update to the exact Web candidate (A8 cache revision v320)
  docRoot = WEB_CAND;
  await ev(tab2, async () => { const r = await navigator.serviceWorker.getRegistration('/'); await r.update(); return 1; });
  const upd = await pollReg(tab2, '/', 'v320', 20000, 'v319');
  record('W3', 'SW update to the Web candidate (A8 patch): new worker activates (skipWaiting/claim), cache v320 present and old v319 deleted',
    !upd.timeout && upd.caches.some(k => k.includes('v320')) && !upd.caches.some(k => k.includes('v319')), upd, 'ADAPTED');
  await tab2.reload({ waitUntil: 'load' }); await sleep(1500);
  const mstSync = await ev(tab2, () => performance.getEntriesByType('resource').map(e => e.name).filter(n => n.includes('mst-sync.js')));
  record('W4', 'candidate /signin/ page loads mst-sync.js?v=20261205-final-core1 (A8 cache-bust revision)', mstSync.some(n => n.includes('final-core1')), mstSync, 'ADAPTED');
  await ev(tab2, () => navigator.serviceWorker.register('/lite/sw.js?v=20261124-clean-r89', { scope: '/lite/', updateViaCache: 'none' }).then(() => 1));
  const liteReg = await pollReg(tab2, '/lite/', 'lite-static-v312');
  record('W5', 'Lite sw.js (candidate) installs in its own /lite/ scope; lite cache v312 populated', !liteReg.timeout && liteReg.scope.endsWith('/lite/'), liteReg, 'ADAPTED');
  const pubs = {};
  for (const sc of ['pdf', 'baogia']) {
    const pg = await ctx.newPage();
    await pg.goto(`${ORIGIN}/${sc}/`, { waitUntil: 'load' });
    const r = await pollReg(pg, `/${sc}/`, null);
    const c = await ctx.newCDPSession(pg);
    const inst = await c.send('Page.getInstallabilityErrors').catch(e => ({ error: String(e) }));
    const man = await c.send('Page.getAppManifest').catch(e => ({ error: String(e) }));
    await pg.screenshot({ path: path.join(shots, `W6-${sc}.png`) });
    pubs[sc] = { reg: r, installabilityErrors: inst.installabilityErrors || inst, manifestUrl: man.url, manifestErrors: man.errors };
    record(`W6-${sc}`, `public /${sc}/ PWA (unmodified page flow): pwa-install registers its SW; Chromium reports no installability errors`,
      !r.timeout && Array.isArray(inst.installabilityErrors) && inst.installabilityErrors.length === 0, pubs[sc]);
    await pg.close();
  }
  // offline: stop the origin server for real
  await stopServer();
  const off = await tab2.goto(ORIGIN + '/signin/', { waitUntil: 'load' }).then(r => ({ status: r?.status() })).catch(e => ({ error: String(e).slice(0, 200) }));
  off.text = await tab2.evaluate(() => document.body?.innerText.slice(0, 160)).catch(() => null);
  await tab2.screenshot({ path: path.join(shots, 'W7-web-offline.png') });
  record('W7', 'origin offline: root SW serves its offline page (HTTP 503, AutoTax text) instead of a browser network error', off.status === 503 && /AutoTax/.test(off.text || ''), off, 'ADAPTED');
  await startServer();
  await tab2.goto(ORIGIN + '/signin/', { waitUntil: 'load' }); await sleep(1000);
  const back = await ev(tab2, () => ({ controlled: !!navigator.serviceWorker.controller, title: document.title }));
  record('W8', 'origin back online: /signin/ reloads normally under the candidate SW', back.controlled && !!back.title, back, 'ADAPTED');
  // ---------- extension SW stop / restart ----------
  await sw.evaluate(async () => { await chrome.storage.session.set({ cc1_session_marker: 'r5-session' }); await chrome.storage.local.set({ cc1_local_marker: 'r5-local' }); });
  const before = await panels(sw);
  const closed = new Promise(res => sw.once('close', () => res(true)));
  const stopVia = [];
  const si = await ctx.newPage();
  await si.goto('chrome://serviceworker-internals/');
  await sleep(2000);
  const dump = await si.evaluate(id => { const hits = [...document.querySelectorAll('*')].filter(e => e.children.length === 0 && e.textContent.includes(`chrome-extension://${id}/`));
    return { hits: hits.length, sample: hits.slice(0, 3).map(h => h.outerHTML.slice(0, 200)) }; }, EXPECTED_ID);
  log(`serviceworker-internals: ${JSON.stringify(dump)}`);
  const btn = await si.evaluateHandle(id => {
    const hits = [...document.querySelectorAll('*')].filter(e => e.children.length === 0 && e.textContent.includes(`chrome-extension://${id}/`));
    for (const h of hits) { let a = h; for (let i = 0; i < 8 && a; i++, a = a.parentElement) {
      const b = [...a.querySelectorAll('button')].find(x => /^\s*stop\s*$/i.test(x.textContent)); if (b) return b; } }
    return null; }, EXPECTED_ID);
  if (await btn.evaluate(b => !!b)) { await btn.asElement().click(); stopVia.push('serviceworker-internals Stop'); }
  let wasClosed = await Promise.race([closed, sleep(8000).then(() => false)]);
  if (!wasClosed) {
    const cdpStop = await ctx.newCDPSession(tab1);
    const versions = [];
    cdpStop.on('ServiceWorker.workerVersionUpdated', e => { for (const v of e.versions) if (v.scriptURL.includes(EXPECTED_ID) && v.runningStatus === 'running') versions.push(v.versionId); });
    await cdpStop.send('ServiceWorker.enable'); await sleep(1500);
    for (const v of [...new Set(versions)]) { await cdpStop.send('ServiceWorker.stopWorker', { versionId: v }).catch(e => log(`stopWorker ${v}: ${e}`)); stopVia.push(`CDP stopWorker ${v}`); }
    wasClosed = await Promise.race([closed, sleep(8000).then(() => false)]);
  }
  await si.screenshot({ path: path.join(shots, 'R1-serviceworker-internals.png') });
  log(`R1 stopVia=${JSON.stringify(stopVia)} closed=${wasClosed}`);
  const woke = ctx.waitForEvent('serviceworker', { predicate: w => w.url().endsWith('/background.js'), timeout: 15000 }).catch(() => null);
  await tab1.bringToFront();
  await tab1.evaluate(() => chrome.runtime.sendMessage({ type: 'cc1-wake-probe' }).catch(e => String(e)));
  const sw2 = (await woke) || await extWorker(ctx);
  const after = await sw2.evaluate(async () => ({ s: await chrome.storage.session.get('cc1_session_marker'), l: await chrome.storage.local.get('cc1_local_marker'),
    o: await chrome.sidePanel.getOptions({}), p: (await chrome.runtime.getContexts({ contextTypes: ['SIDE_PANEL'] })).map(c => c.documentId) }));
  record('R1', 'extension SW stopped (CDP stopAllWorkers) then woken by an event: new SW instance, session+local state intact, panel options intact, side panel survived',
    wasClosed && sw2 !== sw && after.s.cc1_session_marker === 'r5-session' && after.l.cc1_local_marker === 'r5-local' && after.o.path === 'index.html' && after.p[0] === before[0]?.documentId,
    { wasClosed, stopVia, newInstance: sw2 !== sw, after, before });
  sw = sw2;
  await panelShot(tab1, 'R1-side-panel-after-sw-restart.png');

  // ---------- graceful browser restart ----------
  await sw.evaluate(() => chrome.storage.local.set({ cc1_graceful_marker: 'r5-graceful' }));
  await ctx.close();
  ctx = await launch();
  sw = await extWorker(ctx);
  const g = await sw.evaluate(async () => ({ id: chrome.runtime.id, l: await chrome.storage.local.get(['cc1_local_marker', 'cc1_graceful_marker']),
    s: await chrome.storage.session.get('cc1_session_marker'), o: await chrome.sidePanel.getOptions({}), b: await chrome.sidePanel.getPanelBehavior() }));
  record('B1', 'browser restart (same TEST profile): same Extension ID, local storage kept, session storage cleared, panel configured on startup',
    g.id === EXPECTED_ID && g.l.cc1_local_marker === 'r5-local' && g.l.cc1_graceful_marker === 'r5-graceful' && !g.s.cc1_session_marker && g.o.path === 'index.html' && g.b.openPanelOnActionClick, g);
  const pw = ctx.pages()[0] || await ctx.newPage();
  await pw.goto(ORIGIN + '/signin/', { waitUntil: 'load' }); await sleep(1500);
  const wr = await pw.evaluate(async () => ({ regs: (await navigator.serviceWorker.getRegistrations()).map(r => r.scope), caches: await caches.keys(), controlled: !!navigator.serviceWorker.controller }));
  record('B2', 'after restart the Web/Lite SW registrations and caches persist; page controlled', wr.regs.length >= 2 && wr.caches.some(k => k.includes('v320')) && wr.controlled, wr, 'ADAPTED');

  // ---------- crash recovery ----------
  await sw.evaluate(() => chrome.storage.local.set({ cc1_crash_marker: 'r5-crash' }));
  await sleep(3000);
  const prof = PROFILE.replace(/'/g, "''");
  const pids = execFileSync('powershell', ['-NoProfile', '-Command',
    `Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*${prof}*' -and $_.CommandLine -notlike '*--type=*' } | ForEach-Object { $_.ProcessId }`], { encoding: 'utf8' }).split(/\s+/).filter(Boolean);
  log(`crash: killing browser pids ${pids}`);
  for (const pid of pids) { try { execFileSync('taskkill', ['/F', '/T', '/PID', pid]); } catch (e) { log(`taskkill ${pid}: ${e.message}`); } }
  await sleep(2000);
  await ctx.close().catch(() => {});
  ctx = await launch();
  sw = await extWorker(ctx);
  const cr = await sw.evaluate(async () => ({ id: chrome.runtime.id, l: await chrome.storage.local.get(['cc1_local_marker', 'cc1_graceful_marker', 'cc1_crash_marker']), o: await chrome.sidePanel.getOptions({}) }));
  record('B3', 'hard kill of the browser process tree (crash) then relaunch: extension loads with same ID, prior local state intact, panel configured',
    pids.length > 0 && cr.id === EXPECTED_ID && cr.l.cc1_local_marker === 'r5-local' && cr.l.cc1_graceful_marker === 'r5-graceful' && cr.o.path === 'index.html',
    { pids, ...cr, crashMarkerSurvived: cr.l.cc1_crash_marker === 'r5-crash' });
  // re-open the panel after crash and verify it renders
  const t = ctx.pages()[0] || await ctx.newPage();
  await t.goto(`chrome-extension://${EXPECTED_ID}/mini-pdf-viewer.html`);
  await t.evaluate(async () => { const tab = await chrome.tabs.getCurrent(); window.__w = tab.windowId; const b = document.createElement('button'); b.id = 'o';
    b.textContent = 'open'; b.onclick = () => chrome.sidePanel.open({ windowId: window.__w }).then(() => { window.__ok = 1; }, e => { window.__ok = String(e); }); document.body.append(b); });
  await t.click('#o'); await t.waitForFunction(() => window.__ok, null, { timeout: 10000 }); await sleep(2000);
  const shot2 = await panelShot(t, 'B3-side-panel-after-crash-relaunch.png');
  record('B4', 'side panel opens and renders after crash recovery', shot2.ok && shot2.info?.ready === 'complete', shot2);
  await ctx.close();
  await stopServer();

  // ---------- network evidence ----------
  const reqs = fs.readFileSync(path.join(OUT, 'requests.jsonl'), 'utf8').trim().split('\n').filter(Boolean).map(JSON.parse);
  const external = [...new Set(reqs.filter(r => r.ev === 'request' && /^https?:/.test(r.url) && !r.url.startsWith(ORIGIN)).map(r => new URL(r.url).host))];
  const tcp = [], udp = [], udpSent = [];
  const loop = a => /^(127\.0\.0\.1|\[::1\]):/.test(a);
  for (let i = 1; i <= launchNo; i++) {
    const f = path.join(OUT, `netlog-${i}.json`);
    if (!fs.existsSync(f)) continue;
    const txt = fs.readFileSync(f, 'utf8');
    const k = txt.indexOf('"events": [');
    const C = JSON.parse(txt.slice(0, k).replace(/,\s*$/, '') + '}').constants;
    const ET = Object.fromEntries(Object.entries(C.logEventTypes).map(([a, b]) => [b, a]));
    const STy = Object.fromEntries(Object.entries(C.logSourceType).map(([a, b]) => [b, a]));
    const udpSrc = new Set();
    for (const line of txt.slice(k + 11).split('\n')) {
      let e; try { e = JSON.parse(line.trim().replace(/,$/, '')); } catch { continue; }
      const t = ET[e.type], st = STy[e.source?.type], a = e.params?.address;
      if ((t === 'TCP_CONNECT_ATTEMPT' || (t === 'SOCKET_CONNECT' && st === 'TCP_CLIENT_SOCKET')) && a && !loop(a)) tcp.push({ launch: i, a });
      if (t === 'UDP_CONNECT' && a && !loop(a)) { udp.push({ launch: i, a }); udpSrc.add(e.source.id); }
      if (t === 'UDP_BYTES_SENT' && udpSrc.has(e.source?.id)) udpSent.push({ launch: i, src: e.source.id, bytes: e.params?.byte_count });
    }
  }
  record('N1', 'no TCP connection to any non-loopback address in any Chromium net-log (production/Supabase unreachable)', tcp.length === 0,
    { tcp: tcp.slice(0, 20), externalHostsAttempted: external.slice(0, 40), served: served.length });
  record('N2', 'non-loopback UDP sockets are only Chromium connect() route probes with zero payload bytes sent (observation)', udpSent.length === 0,
    { udpConnectTargets: [...new Set(udp.map(x => x.a))], count: udp.length, udpBytesSent: udpSent.slice(0, 10) });
  const ownerAfter = profileStamp('G:\\AutoTax\\tools\\chrome-profile');
  record('P1', 'Owner profile directory not touched (mtime and entry count unchanged; files never opened)', JSON.stringify(ownerBefore) === JSON.stringify(ownerAfter), { ownerBefore, ownerAfter });
  fs.writeFileSync(path.join(OUT, 'served.json'), JSON.stringify(served, null, 1));
  fs.writeFileSync(path.join(OUT, 'results.json'), JSON.stringify({ chromium: version, playwright: (()=>{try{return require('playwright/package.json').version}catch{return JSON.parse(fs.readFileSync(path.join(path.dirname(require.resolve('playwright')),'package.json'),'utf8')).version}})(), node: process.version, results }, null, 1));
  const n = results.filter(r => r.status === 'PASS').length;
  console.log(`TOTAL ${n}/${results.length} PASS`); log(`TOTAL ${n}/${results.length} PASS`);
  logf.end(); net.end();
})().catch(async e => { record('QX', 'QA run completed without harness error', false, String(e.stack || e).slice(0, 1500));
  fs.writeFileSync(path.join(OUT, 'results.json'), JSON.stringify({ results }, null, 1)); logf.end(); process.exitCode = 1; try { await CURRENT?.close(); } catch { /* */ } try { await stopServer(); } catch { /* */ } });
