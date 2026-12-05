"""CC1 r5: Trial09 against the EXACT live bodies A8 captured read-only (ai-memory 2ad13741 live-catalog-readonly.json).
Proves the fingerprint chain on PG17 from captured bytes (no hash edited, no gate removed):
  live body -> md5 == live fingerprint -> A4 trial/<env>/forward.sql gate -> cc1/09 gate (staging only) -> postimage.
Production Trial is never modified by cc1/09 (09 refuses there).
usage: r5_trial09.py <pg_bin> <bundle_r5> <fixture_dir> <web_unused> <out_dir> <catalog_json>
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG = sys.argv[6]
sys.argv = sys.argv[:6]
src = open(os.path.join(HERE, "ceremony_tests.py"), encoding="utf-8").read()
exec(compile(src[:src.index("\ndef contract(")], "ceremony_tests.py", "exec"))
logf.close()
logf = open(os.path.join(OUT, "r5-trial09.log"), "w", encoding="utf-8")
cat = json.load(open(CATALOG, encoding="utf-8"))
SIG = "public.addon_start_dual_trial()"
MD5 = f"select md5(pg_get_functiondef(to_regprocedure('{SIG}')));"
PRE = {"production": ["production/02-v2-and-fence-atomic.sql", "production/03-broker-acl-review.sql"],
       "staging": ["staging/01-v129.sql", "upstream/20261203190000_autotax_vault_v2_writer_fence.sql",
                   "staging/03-broker-acl-review.sql"]}
POST_A4 = {"production": "e5388b8dedd16a22bc2d6b60025ae594", "staging": "3d10432018228ecd91d798f385d18214"}


def live(env):
    row = next(r for r in cat[env] if r["sig"] == SIG)
    return row["source"], row["fingerprint"]


def chain(env, port):
    scn = f"{env}-r5-trial09-live-bytes"
    c = C(scn, port)
    try:
        subprocess.run(c.argv("postgres") + ["-c", "create database t;"], check=True, capture_output=True)
        c.file(os.path.join(FIXTURE, f"{env}-fixture.sql"))
        for rel in PRE[env]:
            c.file(rel)
        fixture_md5 = c.must(MD5)
        body, fp = live(env)
        c.must(body.rstrip("\n") + ";")
        got = c.must(MD5)
        record(scn, "T1", f"captured live {env} body loaded verbatim on PG17 reproduces the live fingerprint {fp}",
               got == fp, f"fixture {fixture_md5} live-bytes {got}")
        record(scn, "T2", "catalog fixture body was already byte-equivalent to the live body (r4 fixture faithful)",
               fixture_md5 == fp, fixture_md5)
        code, out = c.file(f"trial/{env}/forward.sql", ok=False)
        record(scn, "T3", f"A4 trial/{env}/forward.sql preimage gate accepts the live bytes and yields {POST_A4[env]}",
               code == 0 and c.must(MD5) == POST_A4[env], out[-200:])
        code, out = c.file("cc1/09-staging-trial-eligibility-align.sql", ok=False)
        if env == "staging":
            md5 = c.must(MD5)
            record(scn, "T4", "cc1/09 gate accepts the post-A4 staging body; postimage equals the production Trial postimage",
                   code == 0 and md5 == POST_A4["production"], md5)
            code2, out2 = c.file("cc1/09-staging-trial-eligibility-align-rollback.sql", ok=False)
            record(scn, "T5", "cc1/09 rollback restores the exact post-A4 staging body", code2 == 0 and c.must(MD5) == POST_A4["staging"], out2[-160:])
        else:
            record(scn, "T4", "cc1/09 refuses production (staging-only; production Trial unchanged)",
                   code != 0 and "unexpected public.addon_start_dual_trial() definition" in out and c.must(MD5) == POST_A4["production"], out[-200:])
        # 09 applied directly on the untouched live preimage must refuse (sequence: A4 forward first).
        c.must(body.rstrip("\n") + ";")
        code, out = c.file("cc1/09-staging-trial-eligibility-align.sql", ok=False)
        record(scn, "T6", "cc1/09 refuses the raw live preimage (A4 trial forward must run first; no gate bypass)",
               code != 0 and c.must(MD5) == fp, out[-160:])
    except Exception as e:
        record(scn, "TX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


import subprocess  # noqa: E402  (used inside chain)
prod_body, _ = live("production")
stg_body, _ = live("staging")
diff = [(a, b) for a, b in zip(prod_body.split("\n"), stg_body.split("\n")) if a != b]
record("live-bodies", "T0", "live production and staging Trial bodies differ only in the eligibility condition line",
       len(prod_body.split("\n")) == len(stg_body.split("\n")) and len(diff) == 1 and "first_user_id=u" in diff[0][0], diff)
chain("production", 55851)
chain("staging", 55853)
json.dump(results, open(os.path.join(OUT, "r5-trial09-results.json"), "w"), indent=1)
n = sum(1 for r in results if r["status"] == "PASS")
print(f"TOTAL {n}/{len(results)} PASS")
log(f"TOTAL {n}/{len(results)} PASS")
