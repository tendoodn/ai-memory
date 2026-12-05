// CC1 P1 focused Windows MV3 run on the EXACT paired Add-on a9b5c020 (+ Web 1822ccd3 served locally).
// Focus: Side Panel opened through the real Web bridge (externally_connectable -> sidePanel.open({windowId})),
// tab/window switches, close/reopen, MV3 service-worker stop -> event wake, graceful restart and crash relaunch.
// TEST profile only (fresh dir); Owner profile untouched. Network kill-switch: every host NOTFOUND except
// tracuuhoadon.top -> local HTTPS fixture 127.0.0.1:8443 serving the exact Web docs. Never navigates to excluded
// routes (/hddt /pdf /tp /baogia /mst /k /ms); the bridge is driven from /signin/ only.
// usage: node qa-p1-sidepanel.cjs <addon_dir> <web_docs_dir> <out_dir> <fresh_test_profile_dir>
'use strict';
const fs = require('fs');
const path = require('path');
const https = require('https');
const crypto = require('crypto');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');

const [ADDON, WEB, OUT, PROFILE] = process.argv.slice(2);
const EXPECTED_ID = 'mkiaplokedmdchiblhfgjgopbfnibhij';
const ORIGIN = 'https://tracuuhoadon.top';
const OWNER_PROFILE = 'G:\\AutoTax\\tools\\chrome-profile';
if (fs.existsSync(PROFILE) && fs.readdirSync(PROFILE).length) throw Error('profile must be fresh/empty: ' + PROFILE);
fs.mkdirSync(OUT, { recursive: true });
const shots = path.join(OUT, 'screenshots');
fs.mkdirSync(shots, { recursive: true });
const logf = fs.createWriteStream(path.join(OUT, 'qa-p1-sidepanel.log'));
const net = fs.createWriteStream(path.join(OUT, 'requests.jsonl'));
const results = [];
const log = m => logf.write(`[${new Date().toISOString()}] ${m}\n`);
function record(id, desc, ok, detail, label = 'RAW') {
  const r = { id, label, desc, status: ok ? 'PASS' : 'FAIL', detail };
  results.push(r);
  log(`### RESULT ${id} ${r.status} [${label}] ${desc} :: ${JSON.stringify(detail).slice(0, 1200)}`);
  console.log(`${r.status} ${id} [${label}] ${desc}`);
}
const sleep = ms => new Promise(r => setTimeout(r, ms));
const sha256 = b => crypto.createHash('sha256').update(b).digest('hex');
const EXCLUDED = /^\/(hddt|pdf|tp|baogia|mst|k|ms)(\/|$)/i;

// ---------- local HTTPS fixture (exact Web docs) ----------
const sockets = new Set();
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.ico': 'image/x-icon', '.woff2': 'font/woff2', '.wasm': 'application/wasm', '.txt': 'text/plain' };
const served = [];
function handler(req, res) {
  const u = new URL(req.url, ORIGIN);
  if (EXCLUDED.test(u.pathname)) { served.push({ t: Date.now(), path: u.pathname, status: 451 }); res.writeHead(451).end('excluded by owner'); return; }
  let p = path.normalize(path.join(WEB, decodeURIComponent(u.pathname)));
  if (!p.startsWith(path.normalize(WEB))) { res.writeHead(403).end(); return; }
  try { if (fs.statSync(p).isDirectory()) p = path.join(p, 'index.html'); } catch { /* 404 below */ }
  fs.readFile(p, (err, data) => {
    served.push({ t: Date.now(), path: u.pathname, status: err ? 404 : 200 });
    if (err) { res.writeHead(404, { 'Content-Type': 'text/plain' }).end('not found'); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(p).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-cache' });
    res.end(data);
  });
}
let server;
const startServer = () => new Promise(resolve => {
  server = https.createServer({ key: fs.readFileSync(path.join(__dirname, 'local-test.key')),
    cert: fs.readFileSync(path.join(__dirname, 'local-test.crt')) }, handler);
  server.on('connection', s => { sockets.add(s); s.on('close', () => sockets.delete(s)); });
  server.listen(8443, '127.0.0.1', resolve);
});
const stopServer = () => new Promise(resolve => { for (const s of sockets) s.destroy(); server.close(() => resolve()); });

// ---------- Chromium ----------
let launchNo = 0, CURRENT = null;
async function launch() {
  launchNo += 1;
  const ctx = await chromium.launchPersistentContext(PROFILE, {
    headless: false, ignoreHTTPSErrors: true, viewport: { width: 1280, height: 800 },
    args: [`--disable-extensions-except=${ADDON}`, `--load-extension=${ADDON}`,
      '--host-resolver-rules=MAP tracuuhoadon.top 127.0.0.1:8443,MAP * ~NOTFOUND,EXCLUDE 127.0.0.1,EXCLUDE localhost',
      `--log-net-log=${path.join(OUT, `netlog-${launchNo}.json`)}`, '--net-log-capture-mode=Default',
      '--ignore-certificate-errors-spki-list=2c8FwAEmssGxAtJkvpbzqYOEoc2YbbISs+h2Nutl7XM=', '--no-first-run', '--no-default-browser-check'],
  });
  ctx.on('request', r => net.write(JSON.stringify({ launch: launchNo, ev: 'request', url: r.url().slice(0, 300), type: r.resourceType() }) + '\n'));
  ctx.on('requestfailed', r => net.write(JSON.stringify({ launch: launchNo, ev: 'failed', url: r.url().slice(0, 300), err: r.failure()?.errorText }) + '\n'));
  ctx.on('console', m => log(`console[${m.type()}] ${m.text().slice(0, 400)}`));
  CURRENT = ctx;
  return ctx;
}
async function extWorker(ctx, timeout = 15000) {
  const pick = () => ctx.serviceWorkers().find(w => w.url() === `chrome-extension://${EXPECTED_ID}/background.js`);
  const t0 = Date.now();
  while (Date.now() - t0 < timeout) { const w = pick(); if (w) return w; await sleep(100); }
  return ctx.waitForEvent('serviceworker', { predicate: w => w.url().endsWith('/background.js'), timeout: 5000 });
}
const panels = sw => sw.evaluate(async () => (await chrome.runtime.getContexts({ contextTypes: ['SIDE_PANEL'] }))
  .map(c => ({ documentId: c.documentId, windowId: c.windowId, tabId: c.tabId, url: c.documentUrl })));
const cfg = sw => sw.evaluate(async () => ({ o: await chrome.sidePanel.getOptions({}), b: await chrome.sidePanel.getPanelBehavior() }));

// CDP into a side panel document (by documentId order of targets; we pick the n-th index.html target)
async function panelInfo(page, name) {
  const cdp = await page.context().newCDPSession(page);
  const { targetInfos } = await cdp.send('Target.getTargets');
  const ts = targetInfos.filter(x => x.url.startsWith(`chrome-extension://${EXPECTED_ID}/index.html`));
  const out = [];
  for (const t of ts) {
    const { sessionId } = await cdp.send('Target.attachToTarget', { targetId: t.targetId, flatten: false });
    let n = 0; const pending = new Map();
    const h = ev => { if (ev.sessionId !== sessionId) return; const m = JSON.parse(ev.message); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
    cdp.on('Target.receivedMessageFromTarget', h);
    const send = (method, params = {}) => new Promise(res => { const id = ++n; pending.set(id, res);
      cdp.send('Target.sendMessageToTarget', { sessionId, message: JSON.stringify({ id, method, params }) }); });
    const info = (await send('Runtime.evaluate', { expression: 'chrome.windows.getCurrent().then(w=>({windowId:w.id,ready:document.readyState,origin:performance.timeOrigin,href:location.href,bodyLen:document.body?.innerText.length||0}))', returnByValue: true, awaitPromise: true })).result?.result?.value;
    if (name) { const r = await send('Page.captureScreenshot', { format: 'png' }); if (r.result?.data) fs.writeFileSync(path.join(shots, `${name}-${out.length}.png`), Buffer.from(r.result.data, 'base64')); }
    cdp.off('Target.receivedMessageFromTarget', h);
    await cdp.send('Target.detachFromTarget', { sessionId }).catch(() => {});
    out.push({ targetId: t.targetId, ...info });
  }
  await cdp.detach().catch(() => {});
  return out;
}

// Web page (exact /signin/) with a real button that calls the Add-on through externally_connectable.
async function webTab(ctx, reuse) {
  const pg = reuse || await ctx.newPage();
  await pg.goto(ORIGIN + '/signin/', { waitUntil: 'load' });
  await sleep(800);
  return pg;
}
async function bridgeOpen(pg, type = 'autotax-issuer-external-panel') {
  await pg.bringToFront();
  await pg.evaluate(([id, type]) => {
    document.getElementById('cc1-bridge')?.remove();
    const b = document.createElement('button'); b.id = 'cc1-bridge'; b.textContent = 'CC1 bridge open';
    b.style.cssText = 'position:fixed;top:8px;left:8px;z-index:2147483647;padding:14px';
    window.__cc1Reply = undefined;
    b.onclick = () => { try { chrome.runtime.sendMessage(id, { type }, r => { window.__cc1Reply = r || { lastError: chrome.runtime.lastError?.message || 'no-reply' }; }); }
      catch (e) { window.__cc1Reply = { thrown: String(e) }; } };
    document.body.append(b);
  }, [EXPECTED_ID, type]);
  await pg.click('#cc1-bridge');
  await pg.waitForFunction(() => window.__cc1Reply !== undefined, null, { timeout: 15000 }).catch(() => {});
  return { reply: await pg.evaluate(() => window.__cc1Reply) };
}
async function tabWindow(sw, url) {
  return sw.evaluate(async u => (await chrome.tabs.query({})).filter(t => (t.url || t.pendingUrl || '').startsWith(u)).map(t => ({ id: t.id, windowId: t.windowId, active: t.active })), url);
}
function profileStamp(dir) {
  try { const s = fs.statSync(dir); return { exists: true, mtime: s.mtimeMs, entries: fs.readdirSync(dir).length }; } catch { return { exists: false }; }
}
async function stopExtensionWorker(ctx, page) {
  // CDP ServiceWorker domain: track runningStatus of the extension worker, stopWorker, wait for STOPPED.
  // (Playwright keeps one Worker object across Chrome 159 extension SW restarts, so its 'close' event is not evidence.)
  const cdp = await ctx.newCDPSession(page);
  const statuses = [];
  let version = null;
  cdp.on('ServiceWorker.workerVersionUpdated', e => { for (const v of e.versions) if (v.scriptURL === `chrome-extension://${EXPECTED_ID}/background.js`) { version = v.versionId; statuses.push({ t: Date.now(), s: v.runningStatus }); } });
  await cdp.send('ServiceWorker.enable'); await sleep(1500);
  const t0 = Date.now();
  if (version !== null) await cdp.send('ServiceWorker.stopWorker', { versionId: version }).catch(e => log(`stopWorker ${version}: ${e}`));
  while (Date.now() - t0 < 10000 && statuses.at(-1)?.s !== 'stopped') await sleep(100);
  const stopped = statuses.at(-1)?.s === 'stopped';
  await sleep(1000);
  const stayed = statuses.at(-1)?.s === 'stopped';
  return { stopped, stayed, version, statuses, done: async () => { await cdp.send('ServiceWorker.disable').catch(() => {}); await cdp.detach().catch(() => {}); } };
}

(async () => {
  const ownerBefore = profileStamp(OWNER_PROFILE);
  log(`addon=${ADDON} web=${WEB} profile=${PROFILE} owner-stamp=${JSON.stringify(ownerBefore)}`);
  await startServer();
  let ctx = await launch();
  let sw = await extWorker(ctx);
  const ver = (await (await ctx.newCDPSession(ctx.pages()[0] || await ctx.newPage())).send('Browser.getVersion')).product;
  record('E1', `${ver} loads the exact Add-on MV3 service worker; Extension ID ${EXPECTED_ID}`, new URL(sw.url()).host === EXPECTED_ID, { sw: sw.url(), ver });
  const files = [];
  (function walk(d) { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); e.isDirectory() ? walk(p) : files.push(path.relative(ADDON, p).split(path.sep).join('/')); } })(ADDON);
  const disk = Object.fromEntries(files.map(f => [f, sha256(fs.readFileSync(path.join(ADDON, f)))]));
  const loaded = await sw.evaluate(async list => { const out = {};
    for (const f of list) { const b = await (await fetch(chrome.runtime.getURL(f))).arrayBuffer();
      out[f] = [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x => x.toString(16).padStart(2, '0')).join(''); }
    return { out, m: chrome.runtime.getManifest() }; }, files);
  const diff = files.filter(f => loaded.out[f] !== disk[f]);
  fs.writeFileSync(path.join(OUT, 'addon-served-sha256.json'), JSON.stringify(disk, null, 1));
  record('E2', `all ${files.length} Add-on files served by Chromium are byte-identical (SHA256) to the a9b5c020 tree on disk`, diff.length === 0, { files: files.length, diff });
  const bgDisk = disk['background.js'];
  record('E3', 'runtime manifest MV3 1.3.0.28, side_panel index.html, externally_connectable tracuuhoadon.top; background.js is the A8-intended R2 file (not the stale R1 223c4997)',
    loaded.m.manifest_version === 3 && loaded.m.version === '1.3.0.28' && loaded.m.side_panel?.default_path === 'index.html' &&
    JSON.stringify(loaded.m.externally_connectable?.matches) === JSON.stringify(['https://tracuuhoadon.top/*']) && !bgDisk.startsWith('223c4997'),
    { v: loaded.m.version, bg: bgDisk, ext: loaded.m.externally_connectable });
  const c0 = await cfg(sw);
  record('E4', 'first install: onInstalled configures the global panel (index.html enabled, openPanelOnActionClick)', c0.o.path === 'index.html' && c0.o.enabled === true && c0.b.openPanelOnActionClick === true, c0);

  // ---------- S1/S2: open through the real Web bridge ----------
  const w1 = await webTab(ctx, ctx.pages()[0]);
  const ping = await w1.evaluate(id => new Promise(r => chrome.runtime.sendMessage(id, { type: 'autotax-issuer-external-ping' }, x => r(x || chrome.runtime.lastError?.message))), EXPECTED_ID);
  record('S0', 'Web /signin/ (exact 1822ccd3) reaches the Add-on via externally_connectable ping; logged-out TEST profile reports authenticated=false', ping?.ok === true && ping?.installed === true && ping?.authenticated === false, ping);
  const o1 = await bridgeOpen(w1);
  await sleep(2000);
  const tw1 = (await tabWindow(sw, ORIGIN))[0];
  let p1 = await panels(sw);
  const i1 = await panelInfo(w1, 'S2-panel-open');
  record('S1', 'real click on the Web page -> bridge opens the Side Panel (ui=sidepanel, no fallback tab), exactly one panel, scoped to the sender WINDOW (no tabId)',
    o1.reply?.ui === 'sidepanel' && o1.reply?.opened === true && p1.length === 1 && (p1[0].tabId == null || p1[0].tabId < 0) && i1.length === 1 && i1[0].windowId === tw1.windowId,
    { reply: o1.reply, p1, i1, tab: tw1, note: 'Chrome 159 getContexts reports windowId -1 for a window-scoped panel; window read from the panel document' });
  record('S2', 'panel document live and rendered (CDP attach + screenshot)', i1.length === 1 && i1[0].ready === 'complete' && i1[0].bodyLen > 0, i1);
  const tabs = await sw.evaluate(async () => (await chrome.tabs.query({})).map(t => (t.url || t.pendingUrl || '').slice(0, 80)));
  record('S2b', 'bridge never opened the fallback Add-on tab or the invoice viewer', !tabs.some(u => u.startsWith(`chrome-extension://${EXPECTED_ID}/`)), tabs);

  // ---------- S3: tab switches in the same window ----------
  const t2 = await ctx.newPage(); await t2.goto(ORIGIN + '/lite/', { waitUntil: 'load' }).catch(() => {});
  const t3 = await ctx.newPage(); await t3.goto('about:blank');
  const t4 = await ctx.newPage(); await t4.goto(ORIGIN + '/signin/', { waitUntil: 'load' }).catch(() => {});
  const seq = [t2, w1, t3, t4, t2, t3, w1, t4];
  const seen = [];
  for (const t of seq) { await t.bringToFront(); await sleep(600); seen.push((await panels(sw)).map(x => x.documentId)); }
  const i3 = await panelInfo(w1, 'S3-after-tab-switches');
  record('S3', `window-scoped panel stays open with the same document across ${seq.length} tab activations (Web, Lite, blank, second Web tab)`,
    seen.every(s => s.length === 1 && s[0] === p1[0].documentId) && i3[0]?.origin === i1[0]?.origin, { documentId: p1[0].documentId, seen, timeOrigin: [i1[0]?.origin, i3[0]?.origin] });

  // ---------- S4: second window ----------
  const newPage = ctx.waitForEvent('page', { timeout: 15000 });
  const created = await sw.evaluate(async u => { const w = await chrome.windows.create({ url: u, focused: true }); return w.id; }, ORIGIN + '/signin/');
  const w2 = await newPage;
  await w2.waitForLoadState('load').catch(() => {});
  await sleep(2500);
  const pA = await panels(sw);
  const iA = await panelInfo(w1);
  record('S4a', 'a new window does not inherit the first window\'s panel; window 1 panel unchanged', pA.length === 1 && pA[0].documentId === p1[0].documentId && iA.every(x => x.windowId === tw1.windowId), { created, pA, iA, w2url: w2?.url() });
  const o2 = await bridgeOpen(w2);
  await sleep(2000);
  const pB = await panels(sw);
  const iB = await panelInfo(w2, 'S4b-two-windows');
  const allTabs = await sw.evaluate(async () => (await chrome.tabs.query({})).map(t => ({ id: t.id, w: t.windowId, u: (t.url || t.pendingUrl || '').slice(0, 60) })));
  record('S4b', 'bridge in window 2 opens a second panel in window 2 only; window 1 panel keeps its document',
    o2.reply?.ui === 'sidepanel' && pB.length === 2 && pB.some(x => x.documentId === p1[0].documentId) && iB.some(x => x.windowId === created) && iB.some(x => x.windowId === tw1.windowId),
    { reply: o2.reply, pB, iB, created, allTabs });
  for (const p of [w1, w2, t3, w2, w1]) { await p.bringToFront(); await sleep(500); }
  const pC = await panels(sw);
  record('S4c', 'switching focus between the two windows keeps both panels (same documentIds)', JSON.stringify(pC.map(x => x.documentId).sort()) === JSON.stringify(pB.map(x => x.documentId).sort()), pC);

  // ---------- S5: close and reopen ----------
  const closeRes = await sw.evaluate(async win => { try { await chrome.sidePanel.close({ windowId: win }); return 'ok'; } catch (e) { return String(e.message || e); } }, tw1.windowId);
  await sleep(1500);
  const pD = await panels(sw);
  const iD = await panelInfo(w1);
  record('S5a', 'panel in window 1 closes (chrome.sidePanel.close windowId); window 2 panel untouched', closeRes === 'ok' && pD.length === 1 && iD.length === 1 && iD[0].windowId === created, { closeRes, pD, iD });
  const o3 = await bridgeOpen(w1);
  await sleep(2000);
  const pE = await panels(sw);
  const i5 = await panelInfo(w1, 'S5b-reopened');
  record('S5b', 'reopen via the Web bridge after close: new panel document in window 1, rendered', o3.reply?.ui === 'sidepanel' && pE.length === 2 && !pE.some(x => x.documentId === p1[0].documentId) && i5.some(x => x.windowId === tw1.windowId && x.ready === 'complete'), { reply: o3.reply, pE, i5 });
  await w2.close().catch(() => {});
  await sleep(800);

  // ---------- R: MV3 service worker stop -> wake (delta: background.js no longer reconfigures the panel on wake) ----------
  const swOrigin0 = await sw.evaluate(() => performance.timeOrigin);
  await sw.evaluate(async () => { self.__cc1Instance = 'before-stop'; await chrome.storage.session.set({ cc1_s: 'p1-session' }); await chrome.storage.local.set({ cc1_l: 'p1-local' }); });
  const before = await panels(sw);
  const stop1 = await stopExtensionWorker(ctx, t3);
  // wake by the real user path: Web bridge message while the worker is stopped (user gesture must survive the wake)
  const o4 = await bridgeOpen(w1, 'autotax-issuer-external-panel');
  await sleep(1500);
  const sw2 = await extWorker(ctx);
  const st1 = stop1.statuses.map(x => x.s); await stop1.done();
  log(`R stop1 ${JSON.stringify(stop1)}`);
  const after = await sw2.evaluate(async () => ({ inst: self.__cc1Instance || null, origin: performance.timeOrigin, s: await chrome.storage.session.get('cc1_s'), l: await chrome.storage.local.get('cc1_l'),
    o: await chrome.sidePanel.getOptions({}), b: await chrome.sidePanel.getPanelBehavior(), p: (await chrome.runtime.getContexts({ contextTypes: ['SIDE_PANEL'] })).map(c => c.documentId) }));
  record('R1', 'SW really stopped (CDP runningStatus RUNNING -> STOPPED, stays stopped) and the Web bridge message wakes a FRESH instance (global marker gone, new SW timeOrigin)',
    stop1.stopped && stop1.stayed && st1.lastIndexOf('running') > st1.indexOf('stopped') && after.inst === null && after.origin !== swOrigin0,
    { statuses: st1, inst: after.inst, swTimeOrigin: [swOrigin0, after.origin] });
  record('R2', 'after wake without configureGlobalSidePanel(): global options/behaviour intact (index.html, enabled, openPanelOnActionClick), session+local storage intact',
    after.o.path === 'index.html' && after.o.enabled === true && after.b.openPanelOnActionClick === true && after.s.cc1_s === 'p1-session' && after.l.cc1_l === 'p1-local', after);
  record('R3', 'open panel survives the SW stop/wake (same documentId); bridge call that woke the worker replies ui=sidepanel (gesture kept, no fallback tab)',
    JSON.stringify(after.p) === JSON.stringify(before.map(x => x.documentId)) && o4.reply?.ui === 'sidepanel', { before: before.map(x => x.documentId), after: after.p, reply: o4.reply });
  sw = sw2;
  // close then reopen while worker stopped again (cold path: panel must be created by the woken worker)
  await sw.evaluate(async win => chrome.sidePanel.close({ windowId: win }), tw1.windowId).catch(e => log('close: ' + e));
  await sleep(1000);
  const stop2 = await stopExtensionWorker(ctx, t3);
  const o5 = await bridgeOpen(w1);
  await sleep(2000);
  const sw3 = await extWorker(ctx);
  const st2 = stop2.statuses.map(x => x.s); await stop2.done();
  const pF = await panels(sw3);
  const i6 = await panelInfo(w1, 'R4-cold-open-after-wake');
  record('R4', 'cold open: panel closed + SW stopped, a Web click wakes the worker and opens a new rendered panel in the sender window',
    stop2.stopped && stop2.stayed && st2.lastIndexOf('running') > st2.indexOf('stopped') && o5.reply?.ui === 'sidepanel' && pF.length === 1 && i6.length === 1 && i6[0].windowId === tw1.windowId && i6[0].ready === 'complete',
    { statuses: st2, reply: o5.reply, pF, i6 });
  sw = sw3;

  // ---------- B1: graceful browser restart ----------
  await sw.evaluate(() => chrome.storage.local.set({ cc1_g: 'p1-graceful' }));
  await ctx.close();
  ctx = await launch();
  sw = await extWorker(ctx);
  const g = await sw.evaluate(async () => ({ id: chrome.runtime.id, l: await chrome.storage.local.get(['cc1_l', 'cc1_g']), s: await chrome.storage.session.get('cc1_s'),
    o: await chrome.sidePanel.getOptions({}), b: await chrome.sidePanel.getPanelBehavior() }));
  record('B1', 'graceful restart (same TEST profile): same ID, local kept, session cleared, panel configured (onStartup)',
    g.id === EXPECTED_ID && g.l.cc1_l === 'p1-local' && g.l.cc1_g === 'p1-graceful' && !g.s.cc1_s && g.o.path === 'index.html' && g.b.openPanelOnActionClick === true, g);
  let wb = await webTab(ctx, ctx.pages()[0]);
  const o6 = await bridgeOpen(wb); await sleep(2000);
  const i7 = await panelInfo(wb, 'B2-open-after-restart');
  record('B2', 'after restart the Web bridge opens a rendered window-scoped panel', o6.reply?.ui === 'sidepanel' && i7.length === 1 && i7[0].ready === 'complete', { reply: o6.reply, i7 });

  // ---------- B3: crash (hard kill) and relaunch ----------
  await sw.evaluate(() => chrome.storage.local.set({ cc1_c: 'p1-crash' }));
  await sleep(3000);
  const prof = PROFILE.replace(/'/g, "''");
  const pids = execFileSync('powershell', ['-NoProfile', '-Command',
    `Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*${prof}*' -and $_.CommandLine -notlike '*--type=*' } | ForEach-Object { $_.ProcessId }`], { encoding: 'utf8' }).split(/\s+/).filter(Boolean);
  log(`crash: killing ${pids}`);
  for (const pid of pids) { try { execFileSync('taskkill', ['/F', '/T', '/PID', pid]); } catch (e) { log(`taskkill ${pid}: ${e.message}`); } }
  await sleep(2000);
  await ctx.close().catch(() => {});
  ctx = await launch();
  sw = await extWorker(ctx);
  const cr = await sw.evaluate(async () => ({ id: chrome.runtime.id, l: await chrome.storage.local.get(['cc1_l', 'cc1_g', 'cc1_c']), o: await chrome.sidePanel.getOptions({}), b: await chrome.sidePanel.getPanelBehavior() }));
  record('B3', 'hard kill of the browser process tree then relaunch: same ID, prior local state intact, panel configured',
    pids.length > 0 && cr.id === EXPECTED_ID && cr.l.cc1_l === 'p1-local' && cr.l.cc1_g === 'p1-graceful' && cr.o.path === 'index.html' && cr.b.openPanelOnActionClick === true, { pids, ...cr });
  wb = await webTab(ctx, ctx.pages()[0]);
  const o7 = await bridgeOpen(wb); await sleep(2000);
  const i8 = await panelInfo(wb, 'B4-open-after-crash');
  record('B4', 'after crash relaunch the Web bridge opens a rendered panel', o7.reply?.ui === 'sidepanel' && i8.length === 1 && i8[0].ready === 'complete', { reply: o7.reply, i8 });
  await ctx.close();
  await stopServer();

  // ---------- network + owner profile ----------
  const tcp = [];
  const loop = a => /^(127\.0\.0\.1|\[::1\]):/.test(a);
  for (let i = 1; i <= launchNo; i++) {
    const f = path.join(OUT, `netlog-${i}.json`);
    if (!fs.existsSync(f)) continue;
    const txt = fs.readFileSync(f, 'utf8');
    const k = txt.indexOf('"events": [');
    const C = JSON.parse(txt.slice(0, k).replace(/,\s*$/, '') + '}').constants;
    const ET = Object.fromEntries(Object.entries(C.logEventTypes).map(([a, b]) => [b, a]));
    const STy = Object.fromEntries(Object.entries(C.logSourceType).map(([a, b]) => [b, a]));
    for (const line of txt.slice(k + 11).split('\n')) {
      let e; try { e = JSON.parse(line.trim().replace(/,$/, '')); } catch { continue; }
      const t = ET[e.type], st = STy[e.source?.type], a = e.params?.address;
      if ((t === 'TCP_CONNECT_ATTEMPT' || (t === 'SOCKET_CONNECT' && st === 'TCP_CLIENT_SOCKET')) && a && !loop(a)) tcp.push({ launch: i, a });
    }
  }
  record('N1', 'no TCP connection to any non-loopback address in any net-log (production/Supabase unreachable)', tcp.length === 0, { tcp: tcp.slice(0, 20), served: served.length });
  const excl = served.filter(s => EXCLUDED.test(s.path));
  record('N2', 'no excluded route (/hddt /pdf /tp /baogia /mst /k /ms) was requested from the fixture', excl.length === 0, excl.slice(0, 20));
  const ownerAfter = profileStamp(OWNER_PROFILE);
  record('P1', 'Owner profile directory not touched (mtime and entry count unchanged)', JSON.stringify(ownerBefore) === JSON.stringify(ownerAfter), { ownerBefore, ownerAfter });
  fs.writeFileSync(path.join(OUT, 'served.json'), JSON.stringify(served, null, 1));
  const pw = JSON.parse(fs.readFileSync(path.join(path.dirname(require.resolve('playwright')), 'package.json'), 'utf8')).version;
  fs.writeFileSync(path.join(OUT, 'results.json'), JSON.stringify({ chromium: ver, playwright: pw, node: process.version, results }, null, 1));
  const n = results.filter(r => r.status === 'PASS').length;
  console.log(`TOTAL ${n}/${results.length} PASS`); log(`TOTAL ${n}/${results.length} PASS`);
  logf.end(); net.end();
})().catch(async e => {
  record('QX', 'QA run completed without harness error', false, String(e.stack || e).slice(0, 1500));
  fs.writeFileSync(path.join(OUT, 'results.json'), JSON.stringify({ results }, null, 1)); logf.end(); process.exitCode = 1;
  try { await CURRENT?.close(); } catch { /* */ } try { await stopServer(); } catch { /* */ }
});
