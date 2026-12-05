// CC1 R5b: measured MV3 service-worker lifecycle on the exact candidate (A8 criterion replacing "STOPPED for 3 s").
// Raw CDP over the browser endpoint; SW state is observed passively with Target.setDiscoverTargets (no attach while
// measuring, no polling navigation). Measures: genuine idle stop, absence of spontaneous wakes, which events wake the
// worker, fresh-instance recovery (global marker gone, storage + panel config intact), idle CPU/RAM per process,
// timers/alarms/offscreen at idle, and side-panel survival across SW stop/wake. Also tests the hypothesis that the
// R1b/R1d FAIL came from the harness reloading chrome://serviceworker-internals (tabs.onUpdated wakes the worker).
// usage: node qa-sw-idle.cjs <candidate_addon> <out_dir> <test_profile_dir>
'use strict';
const fs = require('fs');
const path = require('path');
const { spawn, execFileSync } = require('child_process');
const { chromium } = require('playwright');

const [ADDON, OUT, PROFILE] = process.argv.slice(2);
const ID = 'mkiaplokedmdchiblhfgjgopbfnibhij';
const SW_URL = `chrome-extension://${ID}/background.js`;
fs.mkdirSync(path.join(OUT, 'screenshots'), { recursive: true });
const logf = fs.createWriteStream(path.join(OUT, 'qa-sw-idle.log'));
const T0 = Date.now();
const t = () => Date.now() - T0;
const log = m => logf.write(`[${new Date().toISOString()} +${t()}ms] ${m}\n`);
const results = [];
const timeline = [];
function record(id, desc, ok, detail, label = 'RAW') {
  results.push({ id, label, desc, status: ok ? 'PASS' : 'FAIL', detail });
  log(`### RESULT ${id} ${ok ? 'PASS' : 'FAIL'} [${label}] ${desc} :: ${JSON.stringify(detail).slice(0, 1500)}`);
  console.log(`${ok ? 'PASS' : 'FAIL'} ${id} [${label}] ${desc}`);
}
const sleep = ms => new Promise(r => setTimeout(r, ms));

// ---- raw CDP ----
let ws, nextId = 1;
const pending = new Map();
const listeners = [];
function cdp(method, params = {}, sessionId) {
  const id = nextId++;
  const msg = { id, method, params };
  if (sessionId) msg.sessionId = sessionId;
  ws.send(JSON.stringify(msg));
  return new Promise((res, rej) => pending.set(id, { res, rej, method }));
}
function onEvent(fn) { listeners.push(fn); }

// ---- SW state from passive target discovery ----
const sw = { up: false, targetId: null, ups: [], downs: [] };
onEvent(m => {
  const ti = m.params?.targetInfo;
  if (m.method === 'Target.targetCreated' && ti?.type === 'service_worker' && ti.url === SW_URL) {
    sw.up = true; sw.targetId = ti.targetId; sw.ups.push({ t: t(), targetId: ti.targetId });
    timeline.push({ t: t(), ev: 'sw-up', targetId: ti.targetId }); log(`sw-up ${ti.targetId}`);
  }
  if (m.method === 'Target.targetDestroyed' && m.params.targetId === sw.targetId) {
    sw.up = false; sw.downs.push({ t: t(), targetId: sw.targetId });
    timeline.push({ t: t(), ev: 'sw-down', targetId: sw.targetId }); log(`sw-down ${sw.targetId}`);
  }
  if (m.method === 'Target.targetCreated' && ti && ti.type !== 'service_worker') timeline.push({ t: t(), ev: 'target+', type: ti.type, url: ti.url.slice(0, 80) });
});
async function waitFor(pred, ms, step = 100) {
  const end = Date.now() + ms;
  while (Date.now() < end) { if (pred()) return true; await sleep(step); }
  return pred();
}

// ---- process sampling (children of the spawned browser) ----
let BROWSER_PID;
function procs() {
  const ps = `$b=${BROWSER_PID}; $all=Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.ProcessId -eq $b -or $_.ParentProcessId -eq $b };
$all | ForEach-Object { $g = Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue; $ty = 'browser'; if ($_.CommandLine -match '--type=(\\S+)') { $ty = $matches[1] }
 [pscustomobject]@{ pid = $_.ProcessId; type = $ty; ext = ($_.CommandLine -match '--extension-process'); cpu = [math]::Round($g.TotalProcessorTime.TotalSeconds, 3); ws = $g.WorkingSet64 } } | ConvertTo-Json -Compress`;
  const out = execFileSync('powershell', ['-NoProfile', '-Command', ps], { encoding: 'utf8' }).trim();
  const j = out ? JSON.parse(out) : [];
  return Array.isArray(j) ? j : [j];
}
function delta(a, b) {
  const byPid = Object.fromEntries(a.map(p => [p.pid, p]));
  return b.map(p => ({ pid: p.pid, type: p.type, ext: p.ext, cpuDelta: byPid[p.pid] ? +(p.cpu - byPid[p.pid].cpu).toFixed(3) : null, wsMB: +(p.ws / 1048576).toFixed(1) }));
}

async function attachEval(targetId, expr) {
  const { sessionId } = await cdp('Target.attachToTarget', { targetId, flatten: true });
  try {
    const r = await cdp('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }, sessionId);
    return r.result?.value ?? r.exceptionDetails?.exception?.description ?? null;
  } finally { await cdp('Target.detachFromTarget', { sessionId }).catch(() => {}); }
}
const READ = `(async()=>({instance:self.__cc1Instance??null,s:(await chrome.storage.session.get('cc1_session_marker')).cc1_session_marker??null,
 l:(await chrome.storage.local.get('cc1_local_marker')).cc1_local_marker??null,o:await chrome.sidePanel.getOptions({}),b:await chrome.sidePanel.getPanelBehavior(),
 alarms:chrome.alarms?await chrome.alarms.getAll():'no-alarms-permission',offscreen:(await chrome.runtime.getContexts({contextTypes:['OFFSCREEN_DOCUMENT']})).length,
 panel:(await chrome.runtime.getContexts({contextTypes:['SIDE_PANEL']})).map(c=>c.documentId),tabs:(await chrome.runtime.getContexts({contextTypes:['TAB']})).length}))()`;

async function idleStop(label, maxMs = 120000) {
  const from = t();
  const n = sw.downs.length;
  const ok = await waitFor(() => sw.downs.length > n && !sw.up, maxMs, 200);
  const ms = ok ? sw.downs[sw.downs.length - 1].t - from : null;
  log(`idleStop ${label}: ${ok} after ${ms} ms`);
  return { ok, ms };
}
async function wakeBy(label, action) {
  const n = sw.ups.length;
  const t1 = t();
  await action();
  const woke = await waitFor(() => sw.ups.length > n, 5000, 25);
  const lat = woke ? sw.ups[sw.ups.length - 1].t - t1 : null;
  timeline.push({ t: t1, ev: `action:${label}`, woke, latencyMs: lat });
  log(`wake ${label}: woke=${woke} latency=${lat}`);
  return { woke, latencyMs: lat };
}

(async () => {
  const exe = chromium.executablePath();
  const args = [`--user-data-dir=${PROFILE}`, `--disable-extensions-except=${ADDON}`, `--load-extension=${ADDON}`,
    '--host-resolver-rules=MAP * ~NOTFOUND,EXCLUDE 127.0.0.1,EXCLUDE localhost', '--no-first-run', '--no-default-browser-check',
    '--remote-debugging-port=0', `--log-net-log=${path.join(OUT, 'netlog-1.json')}`, '--net-log-capture-mode=Default', 'about:blank'];
  const child = spawn(exe, args, { stdio: 'ignore' });
  BROWSER_PID = child.pid;
  log(`launched ${exe} pid=${BROWSER_PID}`);
  const portFile = path.join(PROFILE, 'DevToolsActivePort');
  await waitFor(() => fs.existsSync(portFile) && fs.readFileSync(portFile, 'utf8').includes('\n'), 20000);
  const [port, wsPath] = fs.readFileSync(portFile, 'utf8').trim().split('\n');
  ws = new WebSocket(`ws://127.0.0.1:${port}${wsPath}`);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(`${p.method}: ${m.error.message}`)) : p.res(m.result); }
    else listeners.forEach(f => f(m));
  };
  try {
    const ver = await cdp('Browser.getVersion');
    log(`browser ${ver.product}`);
    await cdp('Target.setDiscoverTargets', { discover: true });
    const tgs = (await cdp('Target.getTargets')).targetInfos;
    const s0 = tgs.find(x => x.type === 'service_worker' && x.url === SW_URL);
    if (s0 && !sw.up) { sw.up = true; sw.targetId = s0.targetId; sw.ups.push({ t: t(), targetId: s0.targetId }); }
    await waitFor(() => sw.up, 15000);
    record('R1e-0', 'candidate MV3 service worker registered and running after launch (passive discovery)', sw.up, { product: ver.product, targetId: sw.targetId });
    const blank = tgs.find(x => x.type === 'page');
    // static timers + markers (short attach, then detach before measuring)
    await sleep(2000);
    const init = await attachEval(sw.targetId, `(async()=>{self.__cc1Instance='r5b-'+crypto.randomUUID();await chrome.storage.session.set({cc1_session_marker:'r5b-session'});
 await chrome.storage.local.set({cc1_local_marker:'r5b-local'});return ${READ};})()`);
    log(`init ${JSON.stringify(init)}`);
    // P1 genuine idle stop (no clients except about:blank, no CDP attach)
    const p1a = procs();
    const stop1 = await idleStop('P1');
    const p1b = procs();
    record('R1e', 'genuine idle stop: with no extension clients, no events and no debugger attached, the worker stops on its own',
      stop1.ok, { idleStopMsAfterDetach: stop1.ms, chromeIdleRuleMs: 30000, init });
    // P2 quiet while stopped: spontaneous wakes, idle CPU/RAM
    const q0 = procs();
    const wakesBefore = sw.ups.length;
    await sleep(30000);
    const q1 = procs();
    const qd = delta(q0, q1);
    const extProc = qd.filter(p => p.ext);
    record('R1f', 'no spontaneous wake: worker stays stopped for 30 s without events (0 new instances)', sw.ups.length === wakesBefore && !sw.up,
      { newInstances: sw.ups.length - wakesBefore });
    const totalCpu = +qd.reduce((a, p) => a + (p.cpuDelta || 0), 0).toFixed(3);
    record('R1i', 'idle resources while stopped (30 s): extension renderer process gone or ~0 CPU; no alarms, no offscreen document, no keep-alive interval at idle',
      extProc.every(p => (p.cpuDelta ?? 0) < 0.1) && (init.alarms === 'no-alarms-permission' || init.alarms.length === 0) && init.offscreen === 0,
      { window_s: 30, perProcess: qd, totalCpuSeconds: totalCpu, extensionProcesses: extProc, idleRunningWindow: delta(p1a, p1b), alarms: init.alarms, offscreen: init.offscreen });
    // P3 wake events, one at a time
    const ev = {};
    ev.tabCreate = await wakeBy('Target.createTarget about:blank (tabs.onUpdated)', async () => { ev._tab = (await cdp('Target.createTarget', { url: 'about:blank' })).targetId; });
    await sleep(1500);
    const after1 = ev.tabCreate.woke ? await attachEval(sw.targetId, READ) : null;
    record('R1h', 'event wake gives a fresh instance (global marker gone) with chrome.storage.session/local markers and side-panel config intact',
      !!after1 && after1.instance === null && after1.s === 'r5b-session' && after1.l === 'r5b-local' && after1.o?.path === 'index.html'
      && after1.o?.enabled === true && after1.b?.openPanelOnActionClick === true, { after1 });
    ev.idle2 = await idleStop('after tabCreate');
    ev.activate = await wakeBy('Target.activateTarget other tab (tabs.onActivated)', () => cdp('Target.activateTarget', { targetId: blank.targetId }));
    ev.idle3 = await idleStop('after activate');
    ev.internalsReload = await wakeBy('open + reload chrome://serviceworker-internals (old R1b harness action)', async () => {
      ev._si = (await cdp('Target.createTarget', { url: 'chrome://serviceworker-internals/' })).targetId;
    });
    ev.idle4 = await idleStop('after internals open');
    const { sessionId: siS } = await cdp('Target.attachToTarget', { targetId: ev._si, flatten: true });
    await cdp('Page.enable', {}, siS);
    ev.internalsReload2 = await wakeBy('Page.reload chrome://serviceworker-internals', () => cdp('Page.reload', {}, siS));
    await sleep(800);
    const shot = await cdp('Page.captureScreenshot', { format: 'png' }, siS).catch(() => null);
    if (shot) fs.writeFileSync(path.join(OUT, 'screenshots', 'R1g-internals-after-reload.png'), Buffer.from(shot.data, 'base64'));
    ev.idle5 = await idleStop('after internals reload');
    await sleep(500);
    const quiet2 = sw.ups.length;
    await sleep(10000);
    ev.quietControl = { newInstances: sw.ups.length - quiet2 };
    record('R1g', 'wake events identified: tab create/update and tab activation wake the worker (top-level tabs.onUpdated/onActivated listeners); loading chrome://serviceworker-internals is itself such an event; quiet control wakes nothing; each wake idles out again',
      ev.tabCreate.woke && ev.idle2.ok && ev.idle3.ok && ev.idle4.ok && ev.idle5.ok && ev.quietControl.newInstances === 0,
      { tabCreate: ev.tabCreate, activate: ev.activate, internalsOpen: ev.internalsReload, internalsReload: ev.internalsReload2, quietControl: ev.quietControl,
        idleStopsMs: [ev.idle2.ms, ev.idle3.ms, ev.idle4.ms, ev.idle5.ms] });
    record('R1k', 'root cause of the original R1b/R1d FAIL: the harness itself reloaded chrome://serviceworker-internals, a tab update that wakes the worker (FAIL kept as recorded)',
      ev.internalsReload.woke || ev.internalsReload2.woke, { open: ev.internalsReload, reload: ev.internalsReload2 }, 'ANALYSIS');
    // P4 side panel open: worker still idles out, panel document survives stop + wake
    const vt = (await cdp('Target.createTarget', { url: `chrome-extension://${ID}/mini-pdf-viewer.html` })).targetId;
    const { sessionId: vs } = await cdp('Target.attachToTarget', { targetId: vt, flatten: true });
    await sleep(1500);
    await cdp('Runtime.evaluate', { awaitPromise: true, expression: `(async()=>{const tb=await chrome.tabs.getCurrent();window.__w=tb.windowId;const b=document.createElement('button');
 b.id='o';b.textContent='open';b.style='position:fixed;left:10px;top:10px;width:120px;height:40px;z-index:2147483647';
 b.onclick=()=>chrome.sidePanel.open({windowId:window.__w}).then(()=>{window.__ok='ok'},e=>{window.__ok=String(e)});document.body.append(b);})()` }, vs);
    for (const type of ['mousePressed', 'mouseReleased']) await cdp('Input.dispatchMouseEvent', { type, x: 60, y: 30, button: 'left', clickCount: 1 }, vs);
    await sleep(1500);
    const opened = (await cdp('Runtime.evaluate', { expression: 'window.__ok', returnByValue: true }, vs)).result.value;
    await cdp('Target.detachFromTarget', { sessionId: vs });
    const panelT = (await cdp('Target.getTargets')).targetInfos.filter(x => x.url.startsWith(`chrome-extension://${ID}/index.html`));
    const stop6 = await idleStop('side panel open', 120000);
    const pq0 = procs();
    await sleep(20000);
    const pq1 = procs();
    const panelAfterStop = (await cdp('Target.getTargets')).targetInfos.filter(x => x.url.startsWith(`chrome-extension://${ID}/index.html`));
    const w6 = await wakeBy('new tab with panel open (tabs.onUpdated)', () => cdp('Target.createTarget', { url: 'about:blank' }));
    await sleep(1000);
    const afterP = w6.woke ? await attachEval(sw.targetId, READ) : null;
    const panelAfterWake = (await cdp('Target.getTargets')).targetInfos.filter(x => x.url.startsWith(`chrome-extension://${ID}/index.html`));
    record('R1j', 'side panel open: worker still idles out on its own; the panel document (same target) survives the SW stop and the event wake; fresh instance sees one SIDE_PANEL context',
      opened === 'ok' && panelT.length === 1 && stop6.ok && panelAfterStop.length === 1 && panelAfterStop[0].targetId === panelT[0].targetId
      && w6.woke && panelAfterWake[0]?.targetId === panelT[0].targetId && afterP?.instance === null && afterP?.panel?.length === 1,
      { opened, panelTarget: panelT[0]?.targetId, panelAfterStop: panelAfterStop.map(x => x.targetId), panelAfterWake: panelAfterWake.map(x => x.targetId), idleStopMsWithPanel: stop6.ms, wake: w6, afterP, panelIdleCpu: delta(pq0, pq1) });
    fs.writeFileSync(path.join(OUT, 'timeline.json'), JSON.stringify({ sw, timeline }, null, 1));
    await cdp('Browser.close').catch(() => {});
  } catch (e) {
    record('R1X', 'measured SW lifecycle run completed without harness error', false, String(e.stack || e).slice(0, 1500));
    try { await cdp('Browser.close'); } catch { child.kill(); }
  } finally {
    await sleep(2000);
    fs.writeFileSync(path.join(OUT, 'results.json'), JSON.stringify({ results }, null, 1));
    logf.end();
    process.exit(0);
  }
})();
