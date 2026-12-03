from pathlib import Path
import base64,hashlib,json,subprocess
r=Path(__file__).resolve().parent
owner=Path('/workspace/cw1-auth-hotfix/owner-baseline')
addon=r/'addon'
def digest(data):
 return hashlib.sha256(data).hexdigest()
def sha(p):return digest(p.read_bytes()) if p.exists() else None
def git(obj,name=None):
 cmd=['git','-C',str(addon),'show',obj+':'+name] if name else ['git','-C',str(addon),'rev-parse',obj]
 return subprocess.check_output(cmd)
lock=json.loads((r/'a3-evidence/provenance.json').read_text())
for row in lock:
 n=row['path']
 assert sha(owner/n)==row['owner_sha256'],n
 assert sha(Path('/workspace/cw1-p1-final/addon-baseline')/n)==row['ui_sha256'],n
 assert digest(git('9b3a151',n))==row['bc_sha256'],n
 if row['ui_sha256'] and n in {'background.js','license.js','web-auth-sync.js'}:
  assert digest(git('84252cd',n))==row['ui_sha256'],n
 row['integrated_sha256']=sha(addon/n)
 assert (row['integrated_sha256']!=row['bc_sha256'])==(n in {'web/report.js','web/workbook-fast-v120.js'}),n
def authority(s):
 return s[s.index(b'const SESSION_STORE='):s.index(b'function commitWebMst(')]
owner_slice=authority((owner/'background.js').read_bytes())
r15_slice=authority(git('84252cd','background.js'))
integrated_slice=authority((addon/'background.js').read_bytes())
assert r15_slice==integrated_slice
beg=r15_slice.index(b'async function tendooWorkerAuthority(){')
end=r15_slice.index(b'const webCredentialSender=')
native_start=owner_slice.index(b'const nativeCredentialSender=')
native_end=owner_slice.index(b'const webCredentialSender=')
assert owner_slice[native_start:native_end] in r15_slice[beg:end]
assert r15_slice[:beg]+r15_slice[end:]==owner_slice[:native_start]+owner_slice[native_end:]
m=json.loads((addon/'manifest.json').read_text())
owner_m=json.loads((owner/'manifest.json').read_text())
key=base64.b64decode(m['key'],validate=True)
ext=''.join(chr(97+int(x,16)) for x in digest(key)[:32])
assert ext=='mkiaplokedmdchiblhfgjgopbfnibhij'
assert m['key']==owner_m['key']
assert 'default_popup' not in m['action'] and m['side_panel']['default_path']=='index.html'
assert 'https://tracuuhoadon.top/*' in m['externally_connectable']['matches']
assert m['version']=='1.3.0.28' and m['version_name']=='1.3.0.4.18'
print(json.dumps({'files':lock,'worker_authority_sha256':digest(integrated_slice),
 'owner_worker_without_tendoo_addition_matches_r15':True,
 'native_sender_guard_moved_byte_identical':True,
 'owner_worker_authority_sha256':digest(owner_slice),
 'extension_id':ext,'manifest_version':m['version'],'display_version':m['version_name'],
 'toolbar':m['side_panel'],'separate_popup_declared':False},indent=2))
