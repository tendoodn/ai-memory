// Read-only panel watcher over plain CDP to the AutoTax extension page only (no auto-attach, so it can never stall other tabs).
// Every 2 s records: status line, tab counters, and per-card {label, receipt text, progress line} when anything changes.
// Also lists Tendoo page paths (from /json/list, no attach). Output: JSONL (private dir). Stops on <out>/STOP or after <secs>.
// usage: node cdp_panel_watch.mjs <outDir> <secs>
import fs from 'fs';
const [out, secs = '3600'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
const file = out + '/panel-watch.private.jsonl'; const T0 = Date.now();
const list = async () => (await (await fetch('http://127.0.0.1:9333/json/list')).json());
let ws, n = 0; const pend = new Map();
const connect = async () => {
  const t = (await list()).find(x => x.type === 'page' && /^chrome-extension:\/\/[a-p]{32}\/index\.html/.test(x.url));
  if (!t) return false;
  ws = new WebSocket(t.webSocketDebuggerUrl);
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } };
  ws.onclose = () => { ws = null; };
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; }); return true;
};
const send = (method, params = {}, ms = 3000) => new Promise(r => { const id = ++n; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); setTimeout(() => r({ timeout: true }), ms); });
const SNAP = `JSON.stringify({status:(document.getElementById('tendooImportStatus')?.innerText||'').slice(0,240),
 tabs:[...document.querySelectorAll('.autotax-import-tab')].map(b=>b.innerText.replace(/\\s+/g,' ')),
 cards:[...document.querySelectorAll('article.tendoo-import-card')].map(c=>({label:(c.textContent.match(/[A-Z0-9]{6,7} \\/ \\d+/)||[''])[0],
   group:c.dataset.importGroup||'',progress:c.querySelector('.tendoo-direct-progress')?.textContent||'',
   receipt:(c.querySelector('.tendoo-ai-receipt,.autotax-ai-receipt,[data-ai-state]')?.textContent||'').slice(0,120),
   text:c.textContent.replace(/\\s+/g,' ').slice(-160)}))})`;
let prev = '';
while (Date.now() - T0 < +secs * 1000 && !fs.existsSync(out + '/STOP')) {
  try {
    if (!ws && !(await connect())) { await new Promise(r => setTimeout(r, 2000)); continue; }
    const r = await send('Runtime.evaluate', { expression: SNAP, returnByValue: true });
    const v = r.result?.result?.value;
    const pages = (await list()).filter(x => x.type === 'page' && x.url.startsWith('https://seller-v3.tendoo.vn')).map(x => new URL(x.url).pathname + new URL(x.url).search.slice(0, 40));
    const rec = JSON.stringify({ panel: v ? JSON.parse(v) : (r.timeout ? 'TIMEOUT' : null), tendoo: pages });
    if (rec !== prev) { fs.appendFileSync(file, JSON.stringify({ t: +((Date.now() - T0) / 1000).toFixed(1), at: new Date().toISOString() }).slice(0, -1) + ',' + rec.slice(1) + '\n'); prev = rec; }
  } catch (e) { ws = null; }
  await new Promise(r => setTimeout(r, 2000));
}
process.exit(0);
