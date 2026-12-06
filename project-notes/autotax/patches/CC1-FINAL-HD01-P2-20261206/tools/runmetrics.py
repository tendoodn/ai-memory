"""Per-run metrics from the passive monitor: request counts by host/status/failure and Chromium CPU-seconds / peak
working set inside each run window. Window = [end - wall, end], end = mtime of <label>.private.json.
usage: runmetrics.py <mon_dir> <private_dir> <T0_epoch> label..."""
import json, sys, os, collections
from pathlib import Path
MON, PRIV, T0 = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
reqs = [json.loads(l) for l in (MON / 'requests.jsonl').open(encoding='utf-8') if l.strip()]
res = [json.loads(l) for l in (MON / 'resources.jsonl').open(encoding='utf-8') if l.strip() and 'cpu_s' in l]
out = []
for label in sys.argv[4:]:
    f = PRIV / f'{label}.private.json'; d = json.loads(f.read_text(encoding='utf-8'))
    end = os.path.getmtime(f) - T0; start = end - d['wall_s']
    win = [r for r in reqs if start - 1 <= r['t'] <= end + 1 and r.get('ev') in ('req', 'done', 'fail')]
    rq = [r for r in win if r['ev'] == 'req']; fails = [r for r in win if r['ev'] == 'fail']
    st = collections.Counter(r['status'] for r in win if r['ev'] == 'done')
    hosts = collections.Counter(r['host'] for r in rq)
    gw = [r for r in rq if 'autotax-demo-gateway' in (r['path'] or '')]
    rs = [r for r in res if start - 1 <= r['t'] <= end + 1]
    o = {'label': label, 'wall_s': d['wall_s'], 'requests': len(rq), 'gateway_posts': len(gw), 'by_host': dict(hosts.most_common(6)),
         'status': {str(k): v for k, v in st.items()}, 'failed': len(fails), 'fail_reasons': dict(collections.Counter(r['err'] for r in fails)),
         'cpu_s': round(rs[-1]['cpu_s'] - rs[0]['cpu_s'], 1) if len(rs) > 1 else None, 'peak_ws_mb': max((r['ws_mb'] for r in rs), default=None),
         'base_ws_mb': rs[0]['ws_mb'] if rs else None, 'samples': len(rs)}
    out.append(o); print(json.dumps(o, ensure_ascii=False))
