// Read-only: hash the extension content scripts actually loaded in a tab (Debugger.getScriptSource). usage: node cdp_script_src.mjs <idPrefix>
import crypto from 'crypto';
const [prefix] = process.argv.slice(2);
const t = (await (await fetch('http://127.0.0.1:9333/json/list')).json()).find(x => x.id.startsWith(prefix));
const ws = new WebSocket(t.webSocketDebuggerUrl); let n = 0; const pend = new Map(); const scripts = [];
const send = (method, params = {}, ms = 6000) => new Promise(r => { const id = ++n; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); setTimeout(() => r({ timeout: method }), ms); });
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } else if (m.method === 'Debugger.scriptParsed' && m.params.url.startsWith('chrome-extension://')) scripts.push(m.params); };
await new Promise(r => ws.onopen = r); await send('Debugger.enable'); await new Promise(r => setTimeout(r, 800));
for (const s of scripts) { const r = await send('Debugger.getScriptSource', { scriptId: s.scriptId }); const src = r.result?.scriptSource || '';
  console.log(s.url.replace(/^.*\//, ''), crypto.createHash('sha256').update(src, 'utf8').digest('hex').slice(0, 16), src.length, /SPA not rendered yet/.test(src) ? 'R3c' : /Owner R3: collapse/.test(src) ? 'R3b' : 'pre-R3b'); }
await send('Debugger.disable'); process.exit(0);
