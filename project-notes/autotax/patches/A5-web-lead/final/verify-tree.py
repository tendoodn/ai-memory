import json,hashlib,pathlib,subprocess,sys
# Input: exact recursive API tree metadata, sparse verified base and candidate.
# Produces Git tree objects only; never fills missing blobs with fake contents.
metadata=json.load(open(sys.argv[1],encoding='utf-8-sig'))
base,work=map(pathlib.Path,sys.argv[2:4]);assert not metadata['truncated']
entries=metadata['entries'];groups={'' : []};original={'':metadata['root']}
for e in entries:
 p=pathlib.PurePosixPath(e['path']);parent=str(p.parent);parent='' if parent=='.' else parent
 groups.setdefault(parent,[]).append((p.name,e['mode'],e['type'],e['sha'],e['path']))
 if e['type']=='tree':groups.setdefault(e['path'],[]);original[e['path']]=e['sha']
blob=lambda data:hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
changes={};verified=0
for e in entries:
 if e['type']!='blob':continue
 b=base/e['path'];w=work/e['path']
 if not b.exists():continue
 assert blob(b.read_bytes())==e['sha'],('base mismatch',e['path']);verified+=1
 if w.exists() and blob(w.read_bytes())!=e['sha']:changes[e['path']]=blob(w.read_bytes())
assert set(changes)=={'docs/auth-extension-bridge.js','docs/customer.js','docs/index.html','docs/lite/index.html','docs/lite/sw.js','docs/login/index.html','docs/signin/index.html','docs/sw.js','docs/web/account-embedded.html','docs/web/vault.js','docs/web/web.js'},changes

def tree(path,modified):
 a=[]
 for n,mode,typ,sha,full in groups[path]:
  if typ=='tree':sha=tree(full,modified)
  elif modified:sha=changes.get(full,sha)
  a.append((n+('/' if typ=='tree' else ''),mode.lstrip('0'),n,sha))
 raw=b''.join(mode.encode()+b' '+name.encode()+b'\0'+bytes.fromhex(sha) for _,mode,name,sha in sorted(a,key=lambda v:v[0].encode()))
 actual=hashlib.sha1(b'tree '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 if not modified:assert actual==original[path],(path,actual,original[path])
 # Write metadata only, all available actual blobs remain verified separately.
 got=subprocess.check_output(['git','-C',str(work),'hash-object','-t','tree','-w','--stdin'],input=raw).decode().strip();assert actual==got
 return actual
print('base commit',metadata['commit']);print('verified tree objects',len(groups),'blob metadata',sum(x['type']=='blob' for x in entries),'local verified blobs',verified)
print('base full logical tree',tree('',False));print('candidate full logical tree',tree('',True))
for p,h in sorted(changes.items()):print('CHANGE',h,p)
print('sparse workspace: missing source blobs not materialized, NOT full checkout or build')
