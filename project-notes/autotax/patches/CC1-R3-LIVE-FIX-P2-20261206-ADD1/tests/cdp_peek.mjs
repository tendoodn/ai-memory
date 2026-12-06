// Read-only: screenshot + dialog/evaluate probe of one CDP page target, each with a timeout. usage: node cdp_peek.mjs <idPrefix> <png>
import fs from 'fs';
const [prefix, png] = process.argv.slice(2);
const t = (await (await fetch('http://127.0.0.1:9333/json/list')).json()).find(x => x.id.startsWith(prefix));
const ws = new WebSocket(t.webSocketDebuggerUrl); let n = 0; const pend = new Map(); const ev = [];
const send = (method, params = {}, ms = 6000) => new Promise(r => { const id = ++n; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); setTimeout(() => r({ timeout: method }), ms); });
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } else if (m.method) ev.push(m.method + ' ' + JSON.stringify(m.params).slice(0, 160)); };
await new Promise(r => ws.onopen = r);
console.log('page.enable', JSON.stringify(await send('Page.enable')).slice(0, 80));
const ev1 = await send('Runtime.evaluate', { expression: '1+1', returnByValue: true });
console.log('eval', JSON.stringify(ev1).slice(0, 120));
const s = await send('Page.captureScreenshot', { format: 'png' }, 10000);
if (s.result?.data) { fs.writeFileSync(png, Buffer.from(s.result.data, 'base64')); console.log('shot ok'); } else console.log('shot', JSON.stringify(s).slice(0, 120));
console.log('events', ev.filter(x => /Dialog|crash|Target/i.test(x)).slice(0, 5));
process.exit(0);
