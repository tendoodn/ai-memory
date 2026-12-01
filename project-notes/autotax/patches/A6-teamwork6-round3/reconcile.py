from pathlib import Path
import hashlib,json,subprocess,shutil
from recover import verify,load_manifest
root=Path(__file__).resolve().parent
cache=root/'blobs'
e=root/'evidence'
e.mkdir(exist_ok=True)
files=['official/panel.js','official/tendoo-ai-core.js','official/tendoo-direct-api.js','official/tendoo-ai-agent.js','official/background.js']
old=dict(zip(files,['1853669cbcc979b463b59bec8ad6bcda638e1124','fad500837130036dbe6029c60db455bfac0e0e24','5423a57a2d79ea56bc4ccb104655037a4dc46784','fd9da283534c749662e31c56780bdf827a727de7','ecb5e82c65dde7ce32ac712a4f269c4949d139c1']))
new=dict(zip(files,['20076714d07fea485a00b2e702d75e31a991aade','d9a01ab529d86c627f7479b55a6e2ea6a1c01283','071b01fc8b3d4187dc12ec26b3cebd1bd757d785','4bbbc9ef2f18ae87a75399305e0cdb512abfeb83','a9efb8cad7aa89f44c9b8b2b564fc4d343ebb19b']))
manifest=load_manifest(root/'r85-tree.json','2d66f1d865ada83313aa24d5890cd58ddcce2136',691)
names=json.loads((root/'names.json').read_text())
def git(d,*args,check=True):return subprocess.run(['git','-C',str(d),*args],capture_output=True,text=True,check=check)
def checkout(name,sha):
 d=root/name
 assert not d.exists(),d
 d.mkdir();git(d,'init','-q')
 for f,s in sha.items():
  b=(cache/s).read_bytes();verify(b,s,len(b));p=d/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 git(d,'add','-f','official');git(d,'-c','user.name=A6','-c','user.email=a6@local','commit','-qm','sparse verified baseline');return d
locked=checkout('locked',old)
r85=checkout('r85',{f:manifest[f]['sha'] for f in files})
chain=[('A6-R4.patch','8934adef539a9ddb9a7f5f0f4ff3efdc8b454eda2f36f1213de031a43cf2374a'),('A6-R4-corrective.patch','67a20273e91f44c15af9f31f99c8cfb469f2a16092c3df80aaad3e2b7e95a693'),('A6-team6-revocation.patch','36ea6307ceab2f579a805d699592eec31bd759ef857b6f9e7c6132c9bb640f72'),('A6-team6-round2-skip.patch','7c4a386114525adffe720b3210cea24f49aa7ceed1763e0485e4a42107456177')]
for name,h in chain:
 p=cache/names[name]; assert hashlib.sha256(p.read_bytes()).hexdigest()==h
 git(locked,'apply','--check',str(p));git(locked,'apply',str(p)); print('CHAIN PASS',name,h)
for f,s in new.items():
 b=(locked/f).read_bytes();verify(b,s,len(b));print('LOCKED BLOB PASS',f,s)
for f in ['prepost.test.mjs','ticket-fence.test.mjs','late-revocation.test.mjs','skip-ui.test.mjs']:
 p=locked/'tests/tendoo-ticket-fence'/f;s=git(locked,'hash-object',str(p)).stdout.strip();print('LOCKED TEST BLOB',f,s)
print('R85 source untouched; per-path cumulative diff check; scratch only')
for f in files:
 p=root/(Path(f).name+'.cumulative.patch');p.write_text(git(locked,'diff','--',f).stdout)
 result=git(r85,'apply','--check','--verbose',str(p),check=False)
 print('PATH',f,'R85',manifest[f]['sha'],'apply-check',result.returncode)
 print(result.stderr.strip())
 # exact semantic three-way read-only merge diagnostic; never write candidate.
 base=cache/old[f];res=subprocess.run(['git','merge-file','-p','--diff3',str(r85/f),str(base),str(locked/f)],capture_output=True,text=True)
 print('3WAY_READONLY',res.returncode,'conflict markers',res.stdout.count('<<<<<<<'))
 (root/(Path(f).name+'.merge-preview.txt')).write_text(res.stdout)
 # list actual R85 changes vs historical base for analysis
 d=subprocess.run(['git','diff','--no-index','--',str(base),str(r85/f)],capture_output=True,text=True)
 (root/(Path(f).name+'.r85.diff')).write_text(d.stdout)
assert not git(r85,'status','--porcelain').stdout.strip()
assert hashlib.sha256((cache/names['A2-background-handoff.patch']).read_bytes()).hexdigest()=='7d87a970ef664179d373fced5d7f47f4a89802ca034646bb334e4ab326e55423'
print('R85 SPARSE READONLY PASS; full tree NOT_RUN; no product tests repeated')
