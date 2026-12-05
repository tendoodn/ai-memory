// CC1 native: Add-on update old -> new on one fresh TEST profile; data preserved; rollback new -> old.
// usage: node qa-addon-update.cjs <old_addon> <new_addon> <out> <fresh_profile>
'use strict';
const fs = require('fs'); const path = require('path'); const crypto = require('crypto');
const { chromium } = require('playwright');
const [OLD, NEW, OUT, PROFILE] = process.argv.slice(2);
const ID = 'mkiaplokedmdchiblhfgjgopbfnibhij';
if (fs.existsSync(PROFILE) && fs.readdirSync(PROFILE).length) throw Error('profile not fresh');
fs.mkdirSync(OUT, { recursive: true });
const results = []; const logf = fs.createWriteStream(path.join(OUT, 'qa-addon-update.log'));
const record = (id, desc, ok, detail) => { results.push({ id, label: 'RAW', desc, status: ok ? 'PASS' : 'FAIL', detail });
  logf.write(`### RESULT ${id} ${ok ? 'PASS' : 'FAIL'} ${desc} :: ${JSON.stringify(detail).slice(0, 1500)}\n`); console.log(`${ok ? 'PASS' : 'FAIL'} ${id} ${desc}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const sha = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
async function launch(dir) {
  const ctx = await chromium.launchPersistentContext(PROFILE, { headless: false, args: [`--disable-extensions-except=${dir}`, `--load-extension=${dir}`,
    '--host-resolver-rules=MAP * ~NOTFOUND,EXCLUDE 127.0.0.1,EXCLUDE localhost', '--no-first-run', '--no-default-browser-check'] });
  let sw = ctx.serviceWorkers().find(w => w.url().startsWith(`chrome-extension://${ID}/`));
  if (!sw) sw = await ctx.waitForEvent('serviceworker', { predicate: w => w.url().startsWith(`chrome-extension://${ID}/`), timeout: 15000 });
  return { ctx, sw };
}
const probe = sw => sw.evaluate(async () => {
  const b = await (await fetch(chrome.runtime.getURL('background.js'))).arrayBuffer();
  const h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x => x.toString(16).padStart(2, '0')).join('');
  return { id: chrome.runtime.id, v: chrome.runtime.getManifest().version, bg: h, local: await chrome.storage.local.get(null),
    panel: await chrome.sidePanel.getOptions({}), beh: await chrome.sidePanel.getPanelBehavior() };
});
(async () => {
  const oldBg = sha(path.join(OLD, 'background.js')), newBg = sha(path.join(NEW, 'background.js'));
  let { ctx, sw } = await launch(OLD);
  // synthetic TEST data only (no real identity): markers shaped like the keys the Add-on keeps
  const seed = { cc1_upd_marker: 'old-version-data', cc1_upd_history: [{ k: 'TEST-INV-1' }], cc1_upd_profile: { mst: '0000000000-TEST' } };
  await sw.evaluate(s => chrome.storage.local.set(s), seed);
  const before = await probe(sw);
  record('U0', 'old Add-on loads on the fresh TEST profile with synthetic data seeded', before.id === ID && before.bg === oldBg, { v: before.v, bg: before.bg, keys: Object.keys(before.local) });
  await ctx.close(); await sleep(1000);
  ({ ctx, sw } = await launch(NEW));
  const after = await probe(sw);
  const keep = k => JSON.stringify(after.local[k]) === JSON.stringify(seed[k]);
  record('U1', 'update to the exact candidate: same Extension ID, new background.js bytes active', after.id === ID && after.bg === newBg && oldBg !== newBg, { v: after.v, bg: after.bg, oldBg });
  record('U2', 'update preserves all seeded storage.local entries and every pre-existing key', Object.keys(seed).every(keep) && Object.keys(before.local).every(k => k in after.local), { lost: Object.keys(before.local).filter(k => !(k in after.local)) });
  record('U3', 'panel configured after update (index.html, openPanelOnActionClick)', after.panel.path === 'index.html' && after.beh.openPanelOnActionClick === true, { panel: after.panel, beh: after.beh });
  await sw.evaluate(() => chrome.storage.local.set({ cc1_upd_new: 'written-by-new' }));
  await ctx.close(); await sleep(1000);
  ({ ctx, sw } = await launch(OLD));
  const rb = await probe(sw);
  record('U4', 'rollback to the previous Add-on keeps the ID and all data (old + written by new)', rb.id === ID && rb.bg === oldBg && Object.keys(seed).every(k => JSON.stringify(rb.local[k]) === JSON.stringify(seed[k])) && rb.local.cc1_upd_new === 'written-by-new', { v: rb.v, bg: rb.bg });
  await ctx.close();
  fs.writeFileSync(path.join(OUT, 'results.json'), JSON.stringify({ old: OLD, new: NEW, results }, null, 1));
  console.log(`TOTAL ${results.filter(r => r.status === 'PASS').length}/${results.length} PASS`); logf.end();
})().catch(e => { record('UX', 'harness completed', false, String(e.stack || e)); logf.end(); process.exitCode = 1; });
