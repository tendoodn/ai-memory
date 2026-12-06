// Read-only: in a tab THIS tool creates, open a Tendoo AI-import ticket URL and the AI ticket list, report whether the
// ticket id renders / appears (no clicks), plus the NH codes on the first import-book page. Closes its own tab.
// usage: node cdp_ticket_gone.mjs <ticketId>
const [T] = process.argv.slice(2);
const bv = (await (await fetch('http://127.0.0.1:9333/json/version')).json()).webSocketDebuggerUrl;
const bws = new WebSocket(bv); let n = 0; const pend = new Map();
const mk = w => (method, params = {}, ms = 8000) => new Promise(r => { const id = ++n; pend.set(id, r); w.send(JSON.stringify({ id, method, params })); setTimeout(() => r({ timeout: true }), ms); });
const onmsg = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); } };
bws.onmessage = onmsg; await new Promise(r => bws.onopen = r);
const bsend = mk(bws);
const { result: { targetId } } = await bsend('Target.createTarget', { url: 'about:blank', background: true });
await new Promise(r => setTimeout(r, 500));
const t = (await (await fetch('http://127.0.0.1:9333/json/list')).json()).find(x => x.id === targetId);
const ws = new WebSocket(t.webSocketDebuggerUrl); ws.onmessage = onmsg; await new Promise(r => ws.onopen = r);
const send = mk(ws);
const ev = async x => (await send('Runtime.evaluate', { expression: x, returnByValue: true })).result?.result?.value;
const go = async (path, wait) => { await send('Page.navigate', { url: 'https://seller-v3.tendoo.vn' + path }); await new Promise(r => setTimeout(r, wait)); };
const out = {};
await go('/ai-import-stock/ticket/' + T, 9000);
const body = await ev("document.body.innerText.replace(/\s+/g,' ')");
out.ticket = { body: body.slice(0,140), path: await ev('location.pathname'), mentionsId: body.includes(T), notFound: /không tìm thấy|không tồn tại|not found|404|đã bị xóa|đã xoá|đã xóa/i.test(body), len: body.length,
  hint: (body.match(/(không tìm thấy|không tồn tại|not found|404|đã bị xóa|đã xoá|đã xóa)[^.]{0,60}/i) || [''])[0] };
await go('/ai-import-stock', 8000);
const list = await ev("document.body.innerText.replace(/\s+/g,' ')");
out.list = { len: list.length, has16297: list.includes("16297"), head: list.slice(0,300).replace(/[A-ZĐ][^ ]* [A-ZĐ][^ ]* [A-ZĐ][^ ]*/g,"<n>"), mentionsId: list.includes(T), ids: [...new Set(list.match(/#?\b16[23]\d{3}\b/g) || [])].slice(0, 15) };
await go('/goods/inventory/import-book', 8000);
const ib = await ev("[...document.querySelectorAll('tbody tr, .ant-table-row')].map(r=>r.innerText.replace(/\s+/g,' '))");
out.importBook = (ib || []).map(r => (r.match(/\bNH\d+\b/) || [''])[0] + ' ' + ((r.match(/(Hoàn thành|Đã hủy|Chờ xác nhận)/) || [''])[0])).slice(0, 8);
await bsend('Target.closeTarget', { targetId });
console.log(JSON.stringify(out)); process.exit(0);
