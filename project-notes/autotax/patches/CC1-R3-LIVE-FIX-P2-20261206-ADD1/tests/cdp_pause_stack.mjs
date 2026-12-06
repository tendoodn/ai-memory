// Diagnosis only: interrupt a hung page with Debugger.pause, print the top call frames (script URL tail + function + line),
// then resume and detach. usage: node cdp_pause_stack.mjs <targetIdPrefix>
const [prefix] = process.argv.slice(2);
const t = (await (await fetch('http://127.0.0.1:9333/json/list')).json()).find(x => x.id.startsWith(prefix));
const ws = new WebSocket(t.webSocketDebuggerUrl); let n = 0; const pend = new Map(); const scripts = new Map(); let paused = null;
const send = (method, params = {}, ms = 8000) => new Promise(r => { const id = ++n; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); setTimeout(() => r({ timeout: method }), ms); });
ws.onmessage = e => { const m = JSON.parse(e.data);
  if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); }
  else if (m.method === 'Debugger.scriptParsed') scripts.set(m.params.scriptId, m.params.url);
  else if (m.method === 'Debugger.paused') paused = m.params; };
await new Promise(r => ws.onopen = r);
console.log('enable', JSON.stringify(await send('Debugger.enable', {}, 10000)).slice(0, 60));
for (let k = 0; k < 3; k++) {
  paused = null; console.log('pause', JSON.stringify(await send('Debugger.pause')).slice(0, 60));
  for (let i = 0; i < 20 && !paused; i++) await new Promise(r => setTimeout(r, 250));
  if (!paused) { console.log('no pause event'); break; }
  console.log('reason', paused.reason);
  for (const f of paused.callFrames.slice(0, 10)) {
    const u = scripts.get(f.location.scriptId) || f.url || '';
    console.log(' ', (f.functionName || '(anon)').slice(0, 40), '@', u.replace(/^.*\//, '').slice(0, 50), (u.startsWith('chrome-extension://') ? '[EXT]' : ''), 'L' + (f.location.lineNumber + 1) + ':' + f.location.columnNumber);
  }
  await send('Debugger.resume'); await new Promise(r => setTimeout(r, 400));
}
await send('Debugger.disable'); process.exit(0);
