// Summarise Chromium net-logs without copying them (they hold this machine's own public address on local sockets).
// Output: per file sha256, event count, non-loopback TCP connect targets, UDP connect targets, UDP payload bytes.
// usage: node netlog-summary.cjs <run_dir>
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const dir = process.argv[2];
const out = [];
for (const f of fs.readdirSync(dir).filter(x => /^netlog-\d+\.json$/.test(x)).sort()) {
  const buf = fs.readFileSync(path.join(dir, f));
  const txt = buf.toString('utf8');
  const k = txt.indexOf('"events": [');
  const C = JSON.parse(txt.slice(0, k).replace(/,\s*$/, '') + '}').constants;
  const ET = Object.fromEntries(Object.entries(C.logEventTypes).map(([a, b]) => [b, a]));
  const ST = Object.fromEntries(Object.entries(C.logSourceType).map(([a, b]) => [b, a]));
  const loop = a => /^(127\.0\.0\.1|\[::1\]):/.test(a);
  let events = 0, udpBytes = 0; const tcp = new Set(), tcpAll = new Set(), udp = new Set(), udpSrc = new Set(), hosts = new Set();
  for (const line of txt.slice(k + 11).split('\n')) {
    let e; try { e = JSON.parse(line.trim().replace(/,$/, '')); } catch { continue; }
    events++;
    const t = ET[e.type], st = ST[e.source?.type], a = e.params?.address;
    if ((t === 'TCP_CONNECT_ATTEMPT' || (t === 'SOCKET_CONNECT' && st === 'TCP_CLIENT_SOCKET')) && a) { tcpAll.add(a); if (!loop(a)) tcp.add(a); }
    if (t === 'UDP_CONNECT' && a && !loop(a)) { udp.add(a); udpSrc.add(e.source.id); }
    if (t === 'UDP_BYTES_SENT' && udpSrc.has(e.source?.id)) udpBytes += e.params?.byte_count || 0;
    if (t === 'HOST_RESOLVER_MANAGER_REQUEST' || t === 'HOST_RESOLVER_DNS_TASK') { const h = e.params?.host; if (h) hosts.add(String(h).replace(/^https?:\/\//, '').split(':')[0]); }
  }
  out.push({ file: f, sha256: crypto.createHash('sha256').update(buf).digest('hex'), bytes: buf.length, events,
    tcpConnectTargets: [...tcpAll], nonLoopbackTcp: [...tcp], udpConnectTargets: [...udp], udpPayloadBytesToThoseTargets: udpBytes,
    hostsResolvedOrRefused: [...hosts].sort() });
}
fs.writeFileSync(path.join(dir, 'netlog-summary.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out.map(x => ({ f: x.file, events: x.events, tcp: x.tcpConnectTargets, nonLoopbackTcp: x.nonLoopbackTcp, udp: x.udpConnectTargets, udpBytes: x.udpPayloadBytesToThoseTargets, hosts: x.hostsResolvedOrRefused.length }))));
