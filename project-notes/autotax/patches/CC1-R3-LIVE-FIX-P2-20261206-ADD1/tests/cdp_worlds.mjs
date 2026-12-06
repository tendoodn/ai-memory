// Read-only: list execution contexts of a tab and evaluate a few reads in each isolated world. usage: node cdp_worlds.mjs <idPrefix>
const [prefix] = process.argv.slice(2);
const t = (await (await fetch('http://127.0.0.1:9333/json/list')).json()).find(x => x.id.startsWith(prefix));
const ws = new WebSocket(t.webSocketDebuggerUrl); let n = 0; const pend = new Map(); const ctxs = [];
const send = (method, params = {}, ms = 4000) => new Promise(r => { const id = ++n; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); setTimeout(() => r({ timeout: method }), ms); });
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } else if (m.method === 'Runtime.executionContextCreated') ctxs.push(m.params.context); };
await new Promise(r => ws.onopen = r); await send('Runtime.enable'); await new Promise(r => setTimeout(r, 500));
for (const c of ctxs) {
  const row = { id: c.id, name: c.name.slice(0, 30), type: c.auxData?.type, frame: c.auxData?.isDefault, origin: c.origin.slice(0, 50) };
  if (c.auxData?.type === 'isolated') {
    const r = await send('Runtime.evaluate', { contextId: c.id, returnByValue: true, expression:
      "({agent:!!window.__AutoTaxAiAgent,ext:typeof chrome!=='undefined'&&chrome.runtime?chrome.runtime.id:null,sider:Math.round(document.querySelector('aside.ant-layout-sider')?.getBoundingClientRect().width??-1),trig:[...document.querySelectorAll('button.sidebar-toggle-btn-floating')].map(b=>[b.disabled,b.getClientRects().length])})" });
    row.v = r.result?.result?.value ?? r.result?.exceptionDetails?.text ?? r;
  }
  console.log(JSON.stringify(row));
}
process.exit(0);
