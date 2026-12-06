"""Run production-shape suites only. Existing CC1 harness with a synthetic auth and commerce fixture."""
from hashlib import sha256
from pathlib import Path
import sys

suite, pg, fixture, bundle, logs, template = sys.argv[1:]
assert sha256((Path(bundle)/'cc1/08-legal-consent-backend.sql').read_bytes()).hexdigest() == '999ce8956cf67c19c8186c51d4cff413cca7cf4fa89087ab75b44e2eb4ed8010'
sys.argv = [suite, pg, fixture, bundle, logs, "unused"]
__file__ = suite
r5 = Path(suite).read_text()
exec(compile(r5[:r5.index("\ncross_client()")], suite, "exec"))
cc1 = Path(suite).with_name("legal_tests.py").read_text()
body = cc1[cc1.index("\ndef forward_suite("):cc1.index("\nv = subprocess.run(")]
exec(compile(body, "legal_tests.py", "exec"))
cross_client()
forward_suite()
def run_template(c, **values):
    cmd = c.args() + ['-f', template]
    for name, val in values.items():
        cmd += ['-v', f'{name}={val}']
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return result.returncode, result.stdout + result.stderr

def isolated_transactions():
    c = fresh("rollback-and-template", 55846)
    scn = "local-hashes"
    try:
        pre = c.must(DIGEST)
        assert c.file(FWD)[0] == 0
        assert c.file(RB)[0] == 0
        record(scn, "R1", "rollback restores schema/ACL/trigger digest; exact forward re-applies", c.must(DIGEST) == pre and c.file(FWD)[0] == 0)
        vals = dict(policy_version='CW1-QA-001', terms_sha256='a'*64, privacy_sha256='b'*64, payment_sha256='c'*64)
        rc, out = run_template(c, **dict(vals, policy_version='DRAFT-001'))
        record(scn, "P1", "activation template refuses draft and remains inert", rc!=0 and 'draft/test versions' in out and c.must("select count(*) from autotax_legal_private.policy_versions;") == "0", out)
        rc, out = run_template(c, **vals)
        record(scn, "P2", "template pins all three hashes; exact replay succeeds", rc==0 and run_template(c, **vals)[0]==0, out)
        rc, out = run_template(c, **dict(vals, payment_sha256='d'*64))
        policy = json.loads(c.must("select public.autotax_legal_policy_current_v1();"))
        record(scn, "P3", "changed payment hash under same version rejected; enabled state preserved", rc!=0 and policy.get('payment_sha256')=='c'*64, out)
    finally:
        c.stop()
isolated_transactions()
json.dump(results, open(Path(OUT)/"results.json", "w"), indent=2)
print(f"TOTAL {sum(row['status']=='PASS' for row in results)}/{len(results)} PASS")
assert all(row["status"]=="PASS" for row in results)
