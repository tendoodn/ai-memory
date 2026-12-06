// RAW follow-up in a tab THIS tool created: click Tendoo's native sidebar toggle once (user-equivalent re-expand), confirm the
// add-on does not collapse it again on the same page, then navigate to import-book and confirm it is untouched.
const [prefix] = process.argv.slice(2);
const t = (await (await fetch('http://127.0.0.1:9333/json/list')).json()).find(x => x.id.startsWith(prefix));
const ws = new WebSocket(t.webSocketDebuggerUrl); let n = 0; const pend = new Map();
const send = (method, params = {}, ms = 3000) => new Promise(r => { const id = ++n; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); setTimeout(() => r({ timeout: true }), ms); });
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } };
await new Promise(r => ws.onopen = r);
const ev = async x => (await send('Runtime.evaluate', { expression: x, returnByValue: true })).result?.result?.value;
const W = "JSON.stringify([location.pathname,Math.round(document.querySelector('aside.ant-layout-sider')?.getBoundingClientRect().width??-1)])";
console.log('before', await ev(W));
await ev("document.querySelector('button.sidebar-toggle-btn-floating').click()");
for (const s of [1, 3, 6]) { await new Promise(r => setTimeout(r, s === 1 ? 1000 : (s === 3 ? 2000 : 3000))); console.log('after manual +' + s + 's', await ev(W)); }
await send('Page.navigate', { url: 'https://seller-v3.tendoo.vn/goods/inventory/import-book' });
await new Promise(r => setTimeout(r, 7000)); console.log('import-book', await ev(W));
process.exit(0);
