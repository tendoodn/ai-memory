// Read-only: open a Tendoo AI-import ticket page in a tab THIS tool creates and record the HTTP status of every
// API response whose URL contains the ticket id (host + path + status only; no headers, bodies or tokens). Closes its tab.
// For the ai-vouchers/<id> response it also reads ONLY status-shaped fields and booleans (see below).
// usage: node cdp_ticket_status.mjs <ticketId> [<ticketId>...]
const ids = process.argv.slice(2);
const bws = new WebSocket((await (await fetch('http://127.0.0.1:9333/json/version')).json()).webSocketDebuggerUrl);
let n = 0; const pend = new Map(); const resp = [];
const mk = w => (method, params = {}, ms = 8000) => new Promise(r => { const id = ++n; pend.set(id, r); w.send(JSON.stringify({ id, method, params })); setTimeout(() => r({ timeout: true }), ms); });
const onmsg = e => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id); }
  if (m.method === 'Network.responseReceived') { const u = new URL(m.params.response.url);
    if (ids.some(i => u.pathname.includes(i) || u.search.includes(i)) && u.hostname !== 'seller-v3.tendoo.vn') resp.push({ host: u.hostname, path: u.pathname, status: m.params.response.status, type: m.params.type, rid: m.params.requestId }); } };
bws.onmessage = onmsg; await new Promise(r => bws.onopen = r);
const bsend = mk(bws);
const { result: { targetId } } = await bsend('Target.createTarget', { url: 'about:blank', background: true });
await new Promise(r => setTimeout(r, 500));
const t = (await (await fetch('http://127.0.0.1:9333/json/list')).json()).find(x => x.id === targetId);
const ws = new WebSocket(t.webSocketDebuggerUrl); ws.onmessage = onmsg; await new Promise(r => ws.onopen = r);
const send = mk(ws); await send('Network.enable', { maxResourceBufferSize: 5e6, maxTotalBufferSize: 2e7 });
const out = {};
for (const T of ids) {
  resp.length = 0;
  await send('Page.navigate', { url: 'https://seller-v3.tendoo.vn/ai-import-stock/ticket/' + T });
  await new Promise(r => setTimeout(r, 12000));
  const v = (await send('Runtime.evaluate', { returnByValue: true, expression: "document.body.innerText.match(/KẾT QUẢ TRÍCH XUẤT \((\d+)\)/)?.[1]??null" })).result?.result?.value;
  const vr = resp.find(x => /ai-vouchers\/\d+$/.test(x.path) && (x.type === 'XHR' || x.type === 'Fetch')); let fields = null;
  if (vr) { const b = await send('Network.getResponseBody', { requestId: vr.rid });
    const raw = b.result?.base64Encoded ? Buffer.from(b.result.body, 'base64').toString('utf8') : (b.result?.body || '');
    out['_' + T] = { bodyLen: raw.length, b64: !!b.result?.base64Encoded, err: b.error?.message || (b.timeout ? 'timeout' : null) };
    try { const j = JSON.parse(raw || 'null'); const v = j?.data?.voucherId != null ? j.data : j;
      // Only status-shaped fields and booleans leave this process: no names, items, MST, store or user ids.
      fields = { voucherIdMatch: String(v?.voucherId) === T, status: v?.status ?? null, voucherStatus: v?.voucherStatus ?? null,
        hasPurchaseOrderId: !!(v?.purchaseOrderId || v?.poId), hasAppVoucherCode: !!v?.appVoucherCode,
        isDeleted: v?.isDeleted ?? v?.deleted ?? null, keys: Object.keys(v || {}).filter(k => /status|delet|cancel|state/i.test(k)),
        envelope: j && typeof j === 'object' ? Object.fromEntries(Object.entries(j).map(([k, x]) => [k, x === null || typeof x !== 'object' ? (typeof x === 'string' ? x.slice(0, 60) : x) : (Array.isArray(x) ? 'array:' + x.length : 'object')])) : typeof j,
        dataKeys: j?.data && typeof j.data === 'object' && !Array.isArray(j.data) ? Object.keys(j.data).slice(0, 40) : null };
    } catch { fields = 'unparsed'; } }
  out[T] = { fields, extractedRows: v, api: resp.filter(x => x.type === 'XHR' || x.type === 'Fetch').map(x => `${x.status} ${x.host}${x.path}`) };
}
await bsend('Target.closeTarget', { targetId });
console.log(JSON.stringify(out, null, 1)); process.exit(0);
