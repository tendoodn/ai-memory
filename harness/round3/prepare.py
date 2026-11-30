"""Prepare isolated pinned inputs. Fetching is ONLINE preparation only; never run browser online."""
import argparse, base64, hashlib, json, os, pathlib, re, shutil, subprocess, urllib.request
P=pathlib.Path
HERE=P(__file__).resolve().parent
PINS={'web-main':'bcce8d96230339c79bdb331b2159a11cdb21eea6','web-p0':'346de5e3af530a48598fe2cc8361133d2b5f9e50','tax-main':'517bb0df5ccbec333bdb17c1c892dc2c6da50b4d','tax-unified':'81e775b03172e8a09bf5ca0b85ab60339a2a728d'}
LOCK_HASH={'web-main':'b9930e7b2fd6a24b07107297643be8914db4fd3b','web-p0':'80e5eaf8bbe546edf006d856721d218b1e0b1e35','tax-main':'44e945dde7e3a26539ed810f0f1624a3ea2807d0','tax-unified':'67c78977f58f2ebf8237aad70e0e36b04fc066a3','tax-unified-full':'f1e09c05707ca0d3d5926b7d3f013f1564acfd69','web-p0-full':'dbfe4a006e0091a0d7d2aa705794ea2121058122'}
PATCHES={'A1':('web-main','web-a1','A3-R2-A1-reference.patch','d68875792a07cbfe4011408d7095b0a2d545697de52b63cf16e5bbc415689831'),'A2':('tax-unified','tax-a2','A2-R2-auth-candidate.patch','11160ed1c95cbd2479a52e372b602bf1d74cbb1a23e7f8865a31cbbed02cab3e')}
A1_AFTER={'docs/auth-extension-bridge.js':'4c32df22c4f6b1c33540a9c4ff9d123a3bb0de63','docs/index.html':'1f19fdc9740ccbb9e721221cf81f18cf42fb6dd4','docs/lite/index.html':'d738a18181cad8cbc351b1a20a95e6390234bf22','docs/login/index.html':'c6030d98dbd854e346d1e6bf0f7846b8d322c3c6','docs/signin/index.html':'f0f5e1a6dfd9c9ca712b24defcefca32f584886b','docs/web/account-embedded.html':'df9dc7388278278656a1df4b4b5ed960333650bc','docs/sw.js':'bcca715637c71d35adffe791a72c2899b61ef162','docs/lite/sw.js':'bcddac5ab42f5d92caf06f40f535f8bddefc7686'}
A2_PATHS={'official/background.js','official/web-auth-sync.js','tests/p0/auth-idempotence.test.mjs','tests/p0/auth-revision-contract.test.mjs'}

def blob(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def gitblob(p): return subprocess.check_output(['git','hash-object','--no-filters',str(p)],text=True).strip()
def sha256(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def safe(root,name):
    if not name or '\\' in name or P(name).is_absolute() or '..' in P(name).parts: raise ValueError('unsafe path: '+name)
    p=root/name
    if not p.resolve().is_relative_to(root.resolve()) or any(x.is_symlink() for x in [p,*p.parents] if x.is_relative_to(root)): raise ValueError('symlink: '+name)
    return p

def api(endpoint):
    headers={'Accept':'application/vnd.github+json','User-Agent':'AutoTax-A3-offline-prep','X-GitHub-Api-Version':'2022-11-28'}
    if os.getenv('GITHUB_TOKEN'): headers['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    req=urllib.request.Request('https://api.github.com/'+endpoint,headers=headers)
    with urllib.request.urlopen(req,timeout=30) as response: return json.load(response)

def load_lock(folder,name):
    f=folder/(name+'.json'); raw=f.read_bytes()
    if blob(raw)!=LOCK_HASH[name]: raise ValueError('lock Git blob mismatch '+name)
    d=json.loads(raw); name=name.removesuffix('-full')
    if d['commit']!=PINS[name] or d['truncated'] or d['repo']!=('tendoodn/hddv' if name.startswith('web') else 'tendoodn/tax'): raise ValueError('invalid lock '+name)
    if len({x[0] for x in d['files']})!=len(d['files']): raise ValueError('duplicate path')
    return d

def recover(lock,root,fetch):
    root.mkdir(parents=True,exist_ok=True); bad=[]
    for path,mode,expected,size in lock['files']:
        p=safe(root,path)
        if mode not in ('100644','100755'): bad.append([path,'unsupported mode '+mode]);continue
        if not p.is_file() and fetch:
            d=api('repos/'+lock['repo']+'/git/blobs/'+expected)
            if d.get('sha')!=expected or d.get('encoding')!='base64': raise ValueError('unexpected API blob '+path)
            raw=base64.b64decode(d['content']);
            if len(raw)!=size or blob(raw)!=expected: raise ValueError('API bytes mismatch '+path)
            p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
            if os.name!='nt': p.chmod(int(mode[-3:],8))
        if not p.is_file(): bad.append([path,'missing']);continue
        if p.stat().st_size!=size or gitblob(p)!=expected: bad.append([path,'hash/size mismatch'])
        elif os.name!='nt' and bool(p.stat().st_mode&0o111)!=(mode=='100755'): bad.append([path,'mode mismatch'])
    if lock['repo']=='tendoodn/tax':
        actual={p.relative_to(root).as_posix() for p in (root/'official').rglob('*') if p.is_file()}
        expected={x[0] for x in lock['files'] if x[0].startswith('official/')}
        bad.extend([x,'unexpected official file'] for x in sorted(actual-expected))
    return bad

def patch_paths(p):
    paths=set()
    for ln in p.read_text(encoding='utf-8').splitlines():
        if ln.startswith('diff --git '):
            m=re.fullmatch(r'diff --git a/([^ ]+) b/([^ ]+)',ln)
            if not m or m[1]!=m[2]: raise ValueError('unexpected patch path')
            paths.add(m[1])
    return paths

def apply_patch(root,lock,patch,key,out):
    allowed=set(A1_AFTER) if key=='A1' else A2_PATHS
    if sha256(patch)!=PATCHES[key][3] or patch_paths(patch)!=allowed: raise ValueError('patch provenance/scope mismatch '+key)
    if out.exists(): raise ValueError('candidate output already exists: '+str(out))
    # Copy ONLY verified locked files, excluding existing .git or extras.
    for name,mode,sha,size in lock['files']:
        p=safe(out,name);p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(safe(root,name),p)
    subprocess.run(['git','apply','--check','--unidiff-zero',str(patch)],cwd=out,check=True)
    subprocess.run(['git','apply','--unidiff-zero',str(patch)],cwd=out,check=True)
    original={f[0]:f[2] for f in lock['files']}; after={p.relative_to(out).as_posix():gitblob(p) for p in out.rglob('*') if p.is_file()}
    changed={n for n in original.keys()|after.keys() if original.get(n)!=after.get(n)}
    if changed!=allowed: raise ValueError('wrong changed paths '+repr(changed))
    if key=='A1' and any(after[n]!=v for n,v in A1_AFTER.items()): raise ValueError('A1 after hash mismatch')
    if key=='A2':
        expected={'official/background.js':'e77d36283410414f871038b0f54637a29dc560b6','official/web-auth-sync.js':'de711ceaf59d3bcb9698fc2e780432f25790afd5','tests/p0/auth-idempotence.test.mjs':'97ca03ecb6a185c9a757b6ba2d297f4dc90d646b','tests/p0/auth-revision-contract.test.mjs':'e0d79d8f2a7d3619b08add88446b2e3a36357fba'}
        if any(after[n]!=h for n,h in expected.items()):raise ValueError('A2 after hash mismatch')
    return {'base':lock['commit'],'patchSHA256':sha256(patch),'changed':{n:after[n] for n in sorted(changed)},'allFiles':after}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--sources',type=P,required=True);ap.add_argument('--locks',type=P,default=HERE/'locks');ap.add_argument('--patch-dir',type=P);ap.add_argument('--fetch-api',action='store_true');ap.add_argument('--out',type=P,default=P('inputs.r2.json'));a=ap.parse_args()
    roots=a.sources.resolve(); report={}; locks={}; failures=False
    for name in PINS:
        lock=locks[name]=load_lock(a.locks,name);bad=recover(lock,roots/name,a.fetch_api);report[name]={'pin':lock['commit'],'required':len(lock['files']),'bad':bad,'verified':len(lock['files'])-sum(1 for x in bad if x[1]!='unexpected official file')};failures|=bool(bad);print(name,report[name]['verified'],'/',len(lock['files']),flush=True)
    a.out.parent.mkdir(parents=True,exist_ok=True); receipt=a.out.with_suffix('.prepare.json');receipt.write_text(json.dumps(report,indent=2))
    if failures: print('NOT_RUN: partial checkout; see '+str(receipt));return 2
    cfg={'web':{n.removeprefix('web-'):str(roots/n/'docs/auth-extension-bridge.js') for n in ('web-main','web-p0')},'addon':{n.removeprefix('tax-'):str(roots/n/'official') for n in ('tax-main','tax-unified')},'verified':{},'roots':{n:str(roots/n) for n in PINS},'lockDir':str(a.locks.resolve()),'patchDir':str(a.patch_dir.resolve()) if a.patch_dir else None}
    if a.patch_dir:
        for key,(src,dst,f,_) in PATCHES.items():
            record=apply_patch(roots/src,locks[src],(a.patch_dir/f).resolve(),key,roots/dst);report[dst]=record;cfg['roots'][dst]=str(roots/dst)
            if key=='A1': cfg['web']['a1']=str(roots/dst/'docs/auth-extension-bridge.js')
            else: cfg['addon']['a2']=str(roots/dst/'official')
    for n,p in cfg['web'].items():cfg['verified']['web:'+n]=gitblob(P(p))
    for n,p in cfg['addon'].items():cfg['verified']['addon:'+n]={q.relative_to(P(p)).as_posix():gitblob(q) for q in P(p).rglob('*') if q.is_file()}
    receipt.write_text(json.dumps(report,indent=2));a.out.write_text(json.dumps(cfg,indent=2));print('prepared pairs:',len(cfg['web'])*len(cfg['addon']),'-- browser NOT_RUN');return 0
if __name__=='__main__':raise SystemExit(main())
