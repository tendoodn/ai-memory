// RAW observation over plain CDP (no Playwright): navigate a tab THIS tool created to a Tendoo path, then sample the
// sidebar width each second and list isolated worlds (content scripts) present. No clicks, no injection beyond reads.
// usage: node cdp_sidebar_raw.mjs <targetIdPrefix> <path> [seconds]
const [prefix, path, secs = '12'] = process.argv.slice(2);
const list = await (await fetch('http://127.0.0.1:9333/json/list')).json();
const t = list.find(x => x.id.startsWith(prefix) && x.type === 'page');
if (!t) { console.log('no target'); process.exit(2); }
const ws = new WebSocket(t.webSocketDebuggerUrl); let n = 0; const pend = new Map(); const ctxs = [];
const send = (method, params = {}) => new Promise(r => { const id = ++n; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); }
  if (m.method === 'Runtime.executionContextCreated') ctxs.push(m.params.context);
  if (m.method === 'Runtime.executionContextsCleared') ctxs.length = 0; };
await new Promise(r => ws.onopen = r);
await send('Runtime.enable'); await send('Page.enable');
await send('Page.navigate', { url: 'https://seller-v3.tendoo.vn' + path });
const W = "(()=>{const s=document.querySelector('aside.ant-layout-sider');return JSON.stringify(s?[Math.round(s.getBoundingClientRect().width),/ant-layout-sider-collapsed/.test(s.className)]:null)})()";
const series = [];
for (let i = 0; i < +secs; i++) { await new Promise(r => setTimeout(r, 1000));
  const r = await send('Runtime.evaluate', { expression: W, returnByValue: true }); series.push(JSON.parse(r.result?.result?.value ?? 'null')); }
const worlds = [];
for (const c of ctxs.filter(c => c.auxData?.type === 'isolated')) {
  const r = await send('Runtime.evaluate', { contextId: c.id, returnByValue: true, expression: '({agent:!!window.__AutoTaxAiAgent,path:location.pathname})' });
  worlds.push({ name: c.name.slice(0, 40), origin: c.origin.slice(0, 50), v: r.result?.result?.value ?? r.error?.message });
}
console.log(JSON.stringify({ path, series, worlds }));
ws.close(); process.exit(0);
