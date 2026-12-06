// Read-only hang trace: open a NEW tab at import-book, then navigate to a ticket path and ping the page every second
// with a 1.5 s-timeout evaluate; reports sidebar width while responsive. usage: node cdp_hang_trace.mjs <path> <secs>
const [path, secs = '15'] = process.argv.slice(2);
const t = await (await fetch('http://127.0.0.1:9333/json/new?https://seller-v3.tendoo.vn/goods/inventory/import-book', { method: 'PUT' })).json();
console.log('tab', t.id.slice(0, 8));
const ws = new WebSocket(t.webSocketDebuggerUrl); let n = 0; const pend = new Map();
const send = (method, params = {}, ms = 1500) => new Promise(r => { const id = ++n; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); setTimeout(() => r({ timeout: true }), ms); });
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } };
await new Promise(r => ws.onopen = r);
const W = "JSON.stringify([location.pathname,(()=>{const s=document.querySelector('aside.ant-layout-sider');return s?Math.round(s.getBoundingClientRect().width):null})()])";
const ping = async () => { const r = await send('Runtime.evaluate', { expression: W, returnByValue: true }); return r.timeout ? 'HUNG' : r.result?.result?.value; };
await new Promise(r => setTimeout(r, 6000)); console.log('book', await ping());
await send('Page.navigate', { url: 'https://seller-v3.tendoo.vn' + path }, 5000);
for (let i = 0; i < +secs; i++) { await new Promise(r => setTimeout(r, 1000)); console.log(i + 1, await ping()); }
console.log('TAB', t.id); process.exit(0);
