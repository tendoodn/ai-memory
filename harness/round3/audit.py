"""Local static/self tests only. Does NOT launch Chromium or exercise product paths."""
import json, pathlib, re, subprocess, tempfile
from collections import Counter
import run, prepare
P=pathlib.Path

def main():
    base=json.loads(P('inputs.baseline.plan.json').read_text());patch=json.loads(P('inputs.patch.plan.json').read_text());b=run.plan(base);a=run.plan(patch);d=run.plan(patch,True)
    assert len(run.CASES)==len(set(run.CASES))==11
    assert len(b)==44 and len({(r['web'],r['addon'],r['case']) for r in b})==44
    assert len(a)==99 and Counter(r['group'] for r in a)=={'baseline':44,'patch':55}
    assert len(d)==171 and sum(r['case'] in run.DIAGNOSTICS for r in d)==72
    assert all(r['status']=='NOT_RUN' for r in d)
    assert all(run.session(i)['user']['email'].endswith('@example.invalid') and run.session(i)['access_token'].startswith('A3-FAKE-') for i in (0,1))
    fixture=run.FIXTURE.replace('__TOKENS__',json.dumps([run.session(0),run.session(1)]))
    js=re.search(r'<script>(.*?)</script>',fixture,re.S).group(1)
    with tempfile.TemporaryDirectory() as t:
        path=P(t)/'fixture.js';path.write_text(js);subprocess.run(['node','--check',str(path)],check=True)
        # Check local recovery verifies bytes, rejects modified/missing files and traversal; only synthetic data.
        root=P(t)/'root'; root.mkdir();f=root/'fixture.txt';f.write_bytes(b'test\n');expect=prepare.blob(f.read_bytes());lock={'repo':'test','files':[['fixture.txt','100644',expect,5]]}
        assert prepare.gitblob(f)==expect and not prepare.recover(lock,root,False)
        f.write_bytes(b'wrong');assert prepare.recover(lock,root,False)==[['fixture.txt','hash/size mismatch']]
        f.unlink();assert prepare.recover(lock,root,False)==[['fixture.txt','missing']]
        try:prepare.safe(root,'../escape');raise AssertionError('traversal accepted')
        except ValueError:pass
    print('STATIC PASS: 44 unique baseline, 55 additional patch, 72 diagnostics (27 original +45 added); no browser assertions executed')
    print('STATIC PASS: fake session IDs, fixture JavaScript syntax, Git blob parity and negative hash/path tests')
if __name__=='__main__':main()
