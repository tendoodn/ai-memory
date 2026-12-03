#!/usr/bin/env python3
"""Read-only lexical reachability / source custody. No network, no extraction to product."""
import argparse, hashlib, json, pathlib, re, subprocess, zipfile
P=argparse.ArgumentParser(); P.add_argument('--zip'); P.add_argument('--repo');P.add_argument('--ref');P.add_argument('--prefix',default='');P.add_argument('--kind',choices=['web','addon'],required=True);P.add_argument('--expected-sha');P.add_argument('--expected-tree');a=P.parse_args()
def sha(b):return hashlib.sha256(b).hexdigest()
def obj(t,b):return hashlib.sha1(f'{t} {len(b)}\0'.encode()+b).hexdigest()
def tree(entries):
 top={}
 for p,m,h in entries:
  d=top; parts=p.split('/')
  for n in parts[:-1]:d=d.setdefault(n,{})
  assert parts[-1] not in d;d[parts[-1]]=(m,h)
 def calc(d):
  b=b''
  for n,v in sorted(d.items(),key=lambda x:(x[0]+('/' if isinstance(x[1],dict) else '')).encode()):
   m,h=('40000',calc(v)) if isinstance(v,dict) else v;b+=f'{m} {n}\0'.encode()+bytes.fromhex(h)
  return obj('tree',b)
 return calc(top)
entries={}; meta={}
if a.zip:
 p=pathlib.Path(a.zip);meta['zip_sha256']=sha(p.read_bytes());assert not a.expected_sha or meta['zip_sha256']==a.expected_sha
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  for i in z.infolist():
   if i.is_dir():continue
   assert i.filename.startswith(a.prefix)
   n=i.filename[len(a.prefix):];assert n and n not in entries and all(x not in ('','.','..') for x in n.split('/'))
   mode='100755' if (i.external_attr>>16)&0o111 else '100644';entries[n]=(mode,z.read(i))
else:
 assert a.repo and a.ref
 def g(*args):return subprocess.check_output(['git','-C',a.repo,*args])
 for e in g('ls-tree','-r','-z',a.ref).split(b'\0'):
  if not e:continue
  h,p=e.split(b'\t',1);m,t,b=h.decode().split();assert t=='blob';data=g('cat-file','blob',b);assert obj('blob',data)==b;entries[p.decode()]=(m,data)
meta['tree']=tree([(p,m,obj('blob',b)) for p,(m,b) in entries.items()]); assert not a.expected_tree or meta['tree']==a.expected_tree
meta['files']=len(entries)
mods=['docs/web/stock-cache.js','docs/web/tendoo-import.js'] if a.kind=='web' else ['stock-catalog-sync.js','web/tendoo-import.js']
pat=re.compile(r'(?i)\b(?:data365|data_365|data-365)\b|stock-cache\.js|tendoo-import\.js|stock-catalog-sync\.js|\bAutoTaxWebStockCache\b|\bTendooImport\b|\b(?:stockSkuData365|tendooData365\w*|data365Active)\b')
modulepat=re.compile(r'stock-cache\.js|tendoo-import\.js|stock-catalog-sync\.js|\bAutoTaxWebStockCache\b|\bTendooImport\b')
refs=[]
for p,(m,b) in sorted(entries.items()):
 if not re.search(r'\.(?:js|mjs|cjs|ts|html|css|json|jsonc|webmanifest|sh|java|gradle|xml|md)$',p):continue
 cls='module' if p in mods else 'historical/test' if re.search(r'(?:\.test\.|\.fixture\.|(?:^|/)(?:test|tests)/|\.md$)',p) else 'runtime/build candidate'
 for i,l in enumerate(b.decode('utf-8',errors='replace').splitlines(),1):
  matches=sorted(set(pat.findall(l)))
  if matches:refs.append(dict(path=p,line=i,classification=cls,git_blob=obj('blob',b),matches=matches,module_reference=bool(modulepat.search(l))))
meta['modules']={p:{'present':p in entries,**({'git_blob':obj('blob',entries[p][1]),'sha256':sha(entries[p][1])} if p in entries else {})} for p in mods}
meta['module_ref_lines']={c:sum(r['module_reference'] and r['classification']==c for r in refs) for c in ['module','historical/test','runtime/build candidate']}
meta['references']=refs
print(json.dumps(meta,indent=2,ensure_ascii=False))
