#!/usr/bin/env python3
"""W1 offline verification and patch application. No commit/push/deploy/CI."""
from pathlib import Path
import subprocess, sys, tempfile
BASE='bcce8d96230339c79bdb331b2159a11cdb21eea6'
FILES={
'docs/auth-extension-bridge.js':('29cb0a53a72828d17bd883c4a13d435f3ddcb0de','4c32df22c4f6b1c33540a9c4ff9d123a3bb0de63'),
'docs/index.html':('47148f6a9fd5010631b021ab2330bf2a7cfdaf8e','1f19fdc9740ccbb9e721221cf81f18cf42fb6dd4'),
'docs/lite/index.html':('b7dd88595363acd326eb62870bc4e9389fdef0b3','d738a18181cad8cbc351b1a20a95e6390234bf22'),
'docs/login/index.html':('84156ae58f7ba11571264c793e239c47f84a2728','c6030d98dbd854e346d1e6bf0f7846b8d322c3c6'),
'docs/signin/index.html':('8eac15f7b1b09e0e4fe6229546f3111327fa0a20','f0f5e1a6dfd9c9ca712b24defcefca32f584886b'),
'docs/web/account-embedded.html':('21fb3e934a94ad4466b43e301aa5c759eda67e12','df9dc7388278278656a1df4b4b5ed960333650bc'),
'docs/sw.js':('f36bed28c98ebcbe8c2e3835fd387496f4348ae3','bcca715637c71d35adffe791a72c2899b61ef162'),
'docs/lite/sw.js':('0cb2de94aebdcbb95f49f6e8c8bdd240d2f315a1','bcddac5ab42f5d92caf06f40f535f8bddefc7686'),
}
HERE=Path(__file__).resolve().parent
if len(sys.argv)!=2:sys.exit('Usage: python apply-w1.py <isolated local hddv checkout>')
repo=Path(sys.argv[1]).resolve()
def run(*args):return subprocess.check_output(args,cwd=repo,text=True).strip()
def require(ok,msg):
 if not ok:sys.exit('STOP: '+msg)
require(run('git','rev-parse','HEAD')==BASE,'HEAD changed. Re-read and port against the newer commit; never reset.')
require(not run('git','status','--porcelain'),'dirty worktree')
require(run('node','-v').startswith('v22.'),'Node 22 required')
for p,(before,after) in FILES.items():require(run('git','hash-object','--no-filters',p)==before,'base blob mismatch: '+p)
patch=str(HERE/'W1-auth-mst-p0.patch')
run('git','apply','--check','--unidiff-zero',patch)
# Preserve a local baseline copy outside the repository for the VM harness.
with tempfile.TemporaryDirectory(prefix='w1-test-') as tmp:
 baseline=Path(tmp)/'bridge-before.js';baseline.write_bytes((repo/'docs/auth-extension-bridge.js').read_bytes())
 run('git','apply','--unidiff-zero',patch)
 require(set(run('git','diff','--name-only').splitlines())==set(FILES),'scope mismatch; inspect/rollback locally')
 for p,(before,after) in FILES.items():
  require(run('git','hash-object','--no-filters',p)==after,'output blob mismatch: '+p)
  print('PASS exact blob',p,after)
 for p in ['docs/auth-extension-bridge.js','docs/sw.js','docs/lite/sw.js']:run('node','--check',p)
 run('git','diff','--check')
 print(run('node',str(HERE/'test-w1.mjs'),str(baseline),'docs/auth-extension-bridge.js'))
print('PATCH APPLIED LOCALLY ONLY. TEST/NO-GO. Actual W2/QA3 and full local tests still required. No commit/push.')
