// CC1 R5 focused re-test of R1 (MV3 service-worker stop -> event wake -> state recovery) on the exact candidate.
// Proof does not rely on Playwright Worker object identity: Chromium's own chrome://serviceworker-internals status
// (STOPPED / RUNNING) plus a marker on the SW global scope that a fresh instance cannot have.
// usage: node qa-sw-restart.cjs <candidate_addon> <out_dir> <test_profile_dir>
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const [ADDON, OUT, PROFILE] = process.argv.slice(2);
const ID = 'mkiaplokedmdchiblhfgjgopbfnibhij';
fs.mkdirSync(path.join(OUT, 'screenshots'), { recursive: true });
const logf = fs.createWriteStream(path.join(OUT, 'qa-sw-restart.log'));
const log = m => logf.write(`[${new Date().toISOString()}] ${m}\n`);
const results = [];
function record(id, desc, ok, detail, label = 'RAW') {
  results.push({ id, label, desc, status: ok ? 'PASS' : 'FAIL', detail });
  log(`### RESULT ${id} ${ok ? 'PASS' : 'FAIL'} [${label}] ${desc} :: ${JSON.stringify(detail).slice(0, 1200)}`);
  console.log(`${ok ? 'PASS' : 'FAIL'} ${id} [${label}] ${desc}`);
}
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const ctx = await chromium.launchPersistentContext(PROFILE, {
    headless: false, viewport: { width: 1280, height: 800 },
    args: [`--disable-extensions-except=${ADDON}`, `--load-extension=${ADDON}`,
      '--host-resolver-rules=MAP * ~NOTFOUND,EXCLUDE 127.0.0.1,EXCLUDE localhost', '--no-first-run', '--no-default-browser-check'],
  });
  try {
    const pick = () => ctx.serviceWorkers().find(w => w.url() === `chrome-extension://${ID}/background.js`);
    let sw = pick() || await ctx.waitForEvent('serviceworker', { timeout: 15000 });
    const tab = ctx.pages()[0] || await ctx.newPage();
    await tab.goto(`chrome-extension://${ID}/mini-pdf-viewer.html`);
    await tab.evaluate(async () => { const t = await chrome.tabs.getCurrent(); window.__w = t.windowId; const b = document.createElement('button'); b.id = 'o'; b.textContent = 'open';
      b.onclick = () => chrome.sidePanel.open({ windowId: window.__w }).then(() => { window.__ok = 'ok'; }, e => { window.__ok = String(e); }); document.body.append(b); });
    await tab.click('#o'); await tab.waitForFunction(() => window.__ok, null, { timeout: 10000 }); await sleep(2000);
    const before = await sw.evaluate(async () => {
      self.__cc1Instance = 'r5-' + crypto.randomUUID();
      await chrome.storage.session.set({ cc1_session_marker: 'r5-session' }); await chrome.storage.local.set({ cc1_local_marker: 'r5-local' });
      return { instance: self.__cc1Instance, panel: (await chrome.runtime.getContexts({ contextTypes: ['SIDE_PANEL'] })).map(c => c.documentId) };
    });
    const si = await ctx.newPage();
    const status = async () => {
      await si.goto('chrome://serviceworker-internals/'); await si.waitForFunction(id => document.body.innerText.includes('Scope: chrome-extension://' + id + '/') && /Running Status/.test(document.body.innerText), ID, { timeout: 5000 });
      const txt = await si.evaluate(() => document.body.innerText);
      const i = txt.indexOf(`Scope: chrome-extension://${ID}/`); const j = txt.indexOf('Scope:', i + 10);
      const block = txt.slice(i, j < 0 ? undefined : j);
      return { running: (block.match(/Running Status:\s*(\w+)/) || [])[1], version: (block.match(/Version ID:\s*(\d+)/) || [])[1] };
    };
    const s0 = await status();
    const cdp = await ctx.newCDPSession(tab);
    const versions = new Set();
    cdp.on('ServiceWorker.workerVersionUpdated', e => { for (const v of e.versions) if (v.scriptURL.includes(ID)) versions.add(v.versionId); });
    await cdp.send('ServiceWorker.enable'); await sleep(1500);
    for (const v of versions) await cdp.send('ServiceWorker.stopWorker', { versionId: v });
    const s1 = await status();
    await si.screenshot({ path: path.join(OUT, 'screenshots', 'R1b-internals-stopped.png') });
    await tab.bringToFront();
    const wake = await tab.evaluate(() => chrome.runtime.sendMessage({ type: 'cc1-wake-probe' }).then(r => ({ reply: r ?? null }), e => ({ error: String(e) })));
    await sleep(1500);
    const s2 = await status();
    await si.screenshot({ path: path.join(OUT, 'screenshots', 'R1b-internals-running-again.png') });
    let after = null;
    for (let i = 0; i < 20 && !after; i++) {
      const w = pick();
      try { after = await w.evaluate(async () => ({ instance: self.__cc1Instance ?? null, s: await chrome.storage.session.get('cc1_session_marker'),
        l: await chrome.storage.local.get('cc1_local_marker'), o: await chrome.sidePanel.getOptions({}), b: await chrome.sidePanel.getPanelBehavior(),
        panel: (await chrome.runtime.getContexts({ contextTypes: ['SIDE_PANEL'] })).map(c => c.documentId) })); } catch (e) { log(`eval retry: ${e}`); await sleep(500); }
    }
    record('R1b', 'extension SW really stops (chrome://serviceworker-internals: RUNNING -> STOPPED) and an event wakes a fresh instance (RUNNING, new global scope)',
      s0.running === 'RUNNING' && s1.running === 'STOPPED' && s2.running === 'RUNNING' && !!after && after.instance === null,
      { s0, s1, s2, versions: [...versions], wake, instanceBefore: before.instance, instanceAfter: after?.instance });
    record('R1c', 'after the restart: chrome.storage.session + local markers intact, global side panel options/behaviour intact, open side panel survived (same documentId)',
      !!after && after.s.cc1_session_marker === 'r5-session' && after.l.cc1_local_marker === 'r5-local' && after.o.path === 'index.html' && after.o.enabled === true
      && after.b.openPanelOnActionClick === true && after.panel.length === 1 && after.panel[0] === before.panel[0], { before, after });
    // R1d: no extension clients open -> stopped state is observable; wake from a newly opened extension page
    const w0 = pick();
    await w0.evaluate(async win => { if (chrome.sidePanel.close) await chrome.sidePanel.close({ windowId: win }); self.__cc1Instance = 'r5d-' + crypto.randomUUID(); }, await tab.evaluate(() => window.__w));
    await tab.close();
    await sleep(1000);
    const cdp2 = await ctx.newCDPSession(si);
    const versions2 = new Set();
    cdp2.on('ServiceWorker.workerVersionUpdated', e => { for (const v of e.versions) if (v.scriptURL.includes(ID)) versions2.add(v.versionId); });
    await cdp2.send('ServiceWorker.enable'); await sleep(1500);
    for (const v of versions2) await cdp2.send('ServiceWorker.stopWorker', { versionId: v }).catch(e => log(`stopWorker: ${e}`));
    log(`R1d stopWorker versions=${[...versions2]}`);
    const d1 = await status(); log('R1d d1 '+JSON.stringify(d1));
    await sleep(3000);
    const d2 = await status();
    await si.screenshot({ path: path.join(OUT, 'screenshots', 'R1d-internals-stopped-no-clients.png') });
    const t2 = await ctx.newPage();
    await t2.goto(`chrome-extension://${ID}/mini-pdf-viewer.html`);
    const wake2 = await t2.evaluate(() => chrome.runtime.sendMessage({ type: 'cc1-wake-probe' }).then(r => ({ reply: r ?? null }), e => ({ error: String(e) })));
    await sleep(1500);
    const d3 = await status();
    let aft = null;
    for (let i = 0; i < 20 && !aft; i++) {
      try { aft = await pick().evaluate(async () => ({ instance: self.__cc1Instance ?? null, s: await chrome.storage.session.get('cc1_session_marker'),
        l: await chrome.storage.local.get('cc1_local_marker'), o: await chrome.sidePanel.getOptions({}), b: await chrome.sidePanel.getPanelBehavior() })); } catch (e) { await sleep(500); }
    }
    record('R1d', 'no extension clients: SW stop observed as STOPPED (and stays stopped 3 s); an event from a new extension page wakes a fresh instance with storage/panel config intact',
      d1.running === 'STOPPED' && d2.running === 'STOPPED' && d3.running === 'RUNNING' && !!aft && aft.instance === null && aft.s.cc1_session_marker === 'r5-session'
      && aft.l.cc1_local_marker === 'r5-local' && aft.o.path === 'index.html' && aft.b.openPanelOnActionClick === true, { d1, d2, d3, wake2, aft });  } catch (e) {
    record('R1X', 'focused SW restart run completed without harness error', false, String(e.stack || e).slice(0, 1200));
  } finally {
    await ctx.close();
    fs.writeFileSync(path.join(OUT, 'results.json'), JSON.stringify({ results }, null, 1));
    logf.end();
  }
})();
