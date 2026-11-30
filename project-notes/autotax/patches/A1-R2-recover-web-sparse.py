#!/usr/bin/env python3
"""Restore the exact Git tree metadata and the eight A1 blobs. No network, no push.
A missing-blob sparse workspace is NOT a complete checkout.
"""
import base64, hashlib, json, pathlib, subprocess, sys, os, collections
from datetime import datetime, timezone
from itertools import product
src, root = map(pathlib.Path, sys.argv[1:3]); root.mkdir(parents=True,exist_ok=False)
records=[json.loads(x) for x in src.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
meta=records[0]; assert meta['type']=='tree'
expected={e['path']:e for e in meta['entries']}; loaded={}
def git(*args,data=None):
 return subprocess.check_output(['git','-C',str(root),*args],input=data).decode().strip()
git('init','-q'); git('config','core.autocrlf','false'); git('config','core.filemode','true');git('config','user.name','AutoTax A1 Local');git('config','user.email','a1@localhost')
for rec in records[1:]:
 e=expected[rec['path']]; assert rec['type']=='blob' and rec['sha']==e['sha'] and rec['mode']==e['mode']
 raw=base64.b64decode(rec['base64'],validate=True); assert len(raw)==e['size']; assert git('hash-object','--no-filters','-w','--stdin',data=raw)==e['sha']
 p=root/rec['path']; p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(0o755 if e['mode']=='100755' else 0o644)
 loaded[rec['path']]=e['sha'];print('PASS local blob',rec['path'],e['sha'],len(raw))
# All directories, including those whose child blob data is still missing.
children=collections.defaultdict(list)
for e in meta['entries']:
 parent,_,name=e['path'].rpartition('/');children[parent].append((name,e))
for directory in sorted(children,key=lambda x:(x.count('/')+(bool(x))),reverse=True):
 payload=b''.join(f"{e['mode']} {e['type']} {e['sha']}\t{name}".encode()+b'\0' for name,e in children[directory])
 actual=git('mktree','--missing','-z',data=payload);want=expected[directory]['sha'] if directory else meta['tree'];assert actual==want,(directory,actual,want)
print('PASS verified all',len(children),'Git tree objects, root',meta['tree'])
# Base commit reconstructed from API metadata. Search timezone offsets, verify
# exact commit SHA rather than assigning a synthetic HEAD the upstream name.
assert meta['commit']=='bcce8d96230339c79bdb331b2159a11cdb21eea6'
base='bcce8d96230339c79bdb331b2159a11cdb21eea6'
# The actual author identity is supplied in a separate local metadata file.
commit=json.loads(pathlib.Path(sys.argv[3]).read_text())
assert commit['sha']==base and commit['tree']['sha']==meta['tree']
def epoch(s):return int(datetime.fromisoformat(s.replace('Z','+00:00')).timestamp())
zs=['+0000','+0700','+0800','-0000']+[f'{"+" if m>=0 else "-"}{abs(m)//60:02d}{abs(m)%60:02d}' for m in range(-720,841,15)]
raw=None
for z1,z2 in product(dict.fromkeys(zs),repeat=2):
 a,c=commit['author'],commit['committer'];
 s=f"tree {meta['tree']}\n"+''.join('parent '+p['sha']+'\n' for p in commit['parents'])+f"author {a['name']} <{a['email']}> {epoch(a['date'])} {z1}\ncommitter {c['name']} <{c['email']}> {epoch(c['date'])} {z2}\n\n{commit['message']}"
 for end in ('\n',''):
  b=(s+end).encode();h=hashlib.sha1(f'commit {len(b)}\0'.encode()+b).hexdigest()
  if h==base:raw=b;break
 if raw:break
assert raw,'could not reconstruct exact original commit object';assert git('hash-object','-t','commit','-w','--stdin',data=raw)==base
# Mark missing paths sparse so ordinary status/diff only checks 8 actual files.
# Use a shallow boundary to avoid walking missing historical parents.
(root/'.git/shallow').write_text(base+'\n');git('update-ref','HEAD',base);git('read-tree',meta['tree'])
missing=[e['path'] for e in meta['entries'] if e['type']=='blob' and e['path'] not in loaded]
if missing:git('update-index','--skip-worktree','-z','--stdin',data=b'\0'.join(x.encode() for x in missing)+b'\0')
assert git('rev-parse','HEAD')==base;assert not git('status','--porcelain');assert git('write-tree','--missing-ok')==meta['tree']
print('PASS HEAD exact',base,'; clean sparse index; base tree',meta['tree'])
print('PARTIAL CHECKOUT',len(loaded),'verified blobs /',len(loaded)+len(missing),'total;',len(missing),'blobs absent')
