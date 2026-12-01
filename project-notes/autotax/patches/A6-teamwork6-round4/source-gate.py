#!/usr/bin/env python3
"""A6 intake check: verify existing authorized mounted transport bytes, not a downloader.
No product edits, no code execution from recovered sources, no network.
Use original A8 recover.py (pinned SHA256 below) in parent working directory.
"""
from pathlib import Path
import json,base64,hashlib,sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from recover import verify,load_manifest
ROOT=Path('/mnt/data'); WORK=Path(__file__).resolve().parent.parent
EXPECTED_TREE='2d66f1d865ada83313aa24d5890cd58ddcce2136'
assert hashlib.sha256((WORK/'recover.py').read_bytes()).hexdigest()=='fa14691b115cc48267446f8dbdc2d1fcccfd5264975112e5aefa764b133fcac3'
cache=WORK/'blobs';cache.mkdir(exist_ok=True)
manifest_path=WORK/'r85-tree.json'
r85=json.loads((ROOT/'A6-R3 private temporary recovery transport.txt').read_text(encoding='utf-8-sig'))
manifest_path.write_text(json.dumps(r85['manifest'],ensure_ascii=False,indent=2)+'\n')
files=load_manifest(manifest_path,EXPECTED_TREE,691)
seen={};rows=0
for p in sorted(ROOT.glob('A6*')):
 if not p.is_file() or p.suffix not in ('.txt','.json'):continue
 doc=json.loads(p.read_text(encoding='utf-8-sig'))
 seq=doc['batch'] if isinstance(doc,dict) else doc
 for r in seq:
  s=r.get('content_b64',r.get('b64'))
  if s is None:continue
  b=base64.b64decode(''.join(s.split()),validate=True);sha=r['sha'];verify(b,sha,r.get('size',len(b)))
  if 'sha256' in r:assert hashlib.sha256(b).hexdigest()==r['sha256']
  if sha in seen:assert seen[sha]==b
  else:seen[sha]=b
  rows+=1
for sha in {x['sha'] for x in files.values()} & set(seen):
 p=cache/sha
 if p.exists():assert p.read_bytes()==seen[sha]
 else:p.write_bytes(seen[sha])
print('Mounted rows',rows,'unique verified blobs',len(seen))
print('Manifest paths',len(files),'unique blobs',len({x['sha'] for x in files.values()}))
print('Available R85 paths',sum(x['sha'] in seen for x in files.values()))
print('Available R85 unique',len({x['sha'] for x in files.values()} & set(seen)))
print('Missing R85 unique',len({x['sha'] for x in files.values()}-set(seen)))
expected={
'R4':'8934adef539a9ddb9a7f5f0f4ff3efdc8b454eda2f36f1213de031a43cf2374a',
'corrective':'67a20273e91f44c15af9f31f99c8cfb469f2a16092c3df80aaad3e2b7e95a693',
'revocation':'36ea6307ceab2f579a805d699592eec31bd759ef857b6f9e7c6132c9bb640f72',
'UI':'7c4a386114525adffe720b3210cea24f49aa7ceed1763e0485e4a42107456177',
'A2 historical handoff':'7d87a970ef664179d373fced5d7f47f4a89802ca034646bb334e4ab326e55423',
'recover.py':'fa14691b115cc48267446f8dbdc2d1fcccfd5264975112e5aefa764b133fcac3'}
actual={hashlib.sha256(b).hexdigest():sha for sha,b in seen.items()}
for n,h in expected.items():
 print('HISTORICAL ARTIFACT',n,'PASS' if h in actual else 'NOT_MOUNTED',h,actual.get(h,''))
 assert h in actual
print('Source gate: verified available inputs only; candidate rebase NOT_RUN')
