"""CC1 r4: staging Trial eligibility drift (staging accepts a second Trial when the account already has a Trial
claim / registry row under another email; production refuses). Builds cc1/09 from the exact post-forward
staging definition (single-condition replacement copied from the production forward), then tests RAW repro,
fix, controls and exact rollback on the staging catalog fixture.
usage: trial_align.py <pg_bin> <bundle_dir> <fixture_dir> <out_dir>
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "trial_tests.py"), encoding="utf-8").read()
cut = src.index("\ndef forward_tests(")
exec(compile(src[:cut], "trial_tests.py", "exec"))  # C, build, U, record, log, FORWARD, POST (argv-driven)

FWD = os.path.join(BUNDLE, "cc1", "09-staging-trial-eligibility-align.sql")
RB = os.path.join(BUNDLE, "cc1", "09-staging-trial-eligibility-align-rollback.sql")
OLD = " if exists(select 1 from public.addon_trial_email_registry where email_normalized=e)\n then raise exception 'trial_email_already_used'; end if;"
NEW = (" if exists(select 1 from public.addon_trial_email_registry where email_normalized=e or first_user_id=u)"
       " or exists(select 1 from public.addon_trial_claims where email_normalized=e or user_id=u)\n"
       " then raise exception 'trial_email_already_used'; end if;")
PROD_LINE = NEW.split("\n")[0]
SIG = "public.addon_start_dual_trial()"


def gate(md5, label):
    return (f"do $cc1_{label}$\nbegin\n  if md5(pg_get_functiondef(to_regprocedure('{SIG}'))) is distinct from '{md5}' then\n"
            f"    raise exception 'CC1 09 {label}: unexpected {SIG} definition';\n  end if;\nend\n$cc1_{label}$;\n")


def build_files():
    c = C("trial-align-build", 55871)
    try:
        build(c, "staging")
        old_def = c.must(f"select pg_get_functiondef(to_regprocedure('{SIG}'));").replace("\r\n", "\n")
        old_md5 = c.must(f"select md5(pg_get_functiondef(to_regprocedure('{SIG}')));")
        assert old_md5 == POST["staging"]["addon_start_dual_trial"], old_md5
        prod = open(os.path.join(BUNDLE, "trial", "production", "forward.sql"), encoding="utf-8").read()
        assert prod.count(PROD_LINE) == 1, "production condition not found verbatim"
        assert old_def.count(OLD) == 1, "staging condition not found verbatim"
        new_def = old_def.replace(OLD, NEW)
        c.must(new_def + ";")
        new_md5 = c.must(f"select md5(pg_get_functiondef(to_regprocedure('{SIG}')));")
    finally:
        c.stop()
    head = ("-- CC1 PROPOSAL (TEST-NO-GO), STAGING ONLY: align Trial eligibility with production.\n"
            "-- Drift: staging refuses a second Trial only by email; production also refuses when the account already has a\n"
            "-- Trial registry row (first_user_id) or a Trial claim under any email. The single condition is copied verbatim\n"
            "-- from trial/production/forward.sql. Everything else in the staging body is unchanged (exact pg_get_functiondef).\n"
            "-- Apply after trial/staging/forward.sql. Grants are preserved by CREATE OR REPLACE.\n")
    with open(FWD, "w", encoding="utf-8", newline="\n") as h:
        h.write(head + "begin;\nset local lock_timeout = '5s';\n" + gate(old_md5, "preimage") + new_def.rstrip("\n") + ";\n"
                + gate(new_md5, "postimage") + "notify pgrst, 'reload schema';\ncommit;\n")
    with open(RB, "w", encoding="utf-8", newline="\n") as h:
        h.write("-- CC1 PROPOSAL (TEST-NO-GO), STAGING ONLY: exact rollback of cc1/09 (restores the reviewed staging Trial body).\n"
                "begin;\nset local lock_timeout = '5s';\n" + gate(new_md5, "rollback_preimage") + old_def.rstrip("\n") + ";\n"
                + gate(old_md5, "rollback_postimage") + "notify pgrst, 'reload schema';\ncommit;\n")
    return old_md5, new_md5


def tests(old_md5, new_md5):
    scn = "staging-trial-align"
    c = C(scn, 55873)
    try:
        build(c, "staging")
        # U(13): registry row as first_user_id under an OLD email (account email changed since its first Trial).
        c.must(f"insert into public.addon_trial_email_registry(email_normalized,first_user_id) values ('old-auto2@example.invalid','{U(13)}');")
        code, out = c.as_user(U(10), "select public.addon_start_dual_trial();\nrollback;")
        record(scn, "TA0", "RAW staging: account with a Trial claim under another email gets a second Trial (drift reproduced)",
               code == 0 and "ERROR" not in out, out[-120:])
        code, out = c.as_user(U(13), "select public.addon_start_dual_trial();\nrollback;")
        record(scn, "TA1", "RAW staging: account already first_user_id in the registry (old email) gets a second Trial",
               code == 0 and "ERROR" not in out, out[-120:])
        c.file(FWD)
        record(scn, "TA2", "cc1/09 applies; postimage md5 gate passed", True, new_md5)
        code, out = c.as_user(U(10), "select public.addon_start_dual_trial();")
        record(scn, "TA3", "after cc1/09: claim under another email refused (trial_email_already_used, as production)",
               code != 0 and "trial_email_already_used" in out, out[-120:])
        code, out = c.as_user(U(13), "select public.addon_start_dual_trial();")
        record(scn, "TA4", "after cc1/09: registry first_user_id under another email refused", code != 0 and "trial_email_already_used" in out, out[-120:])
        code, out = c.as_user(U(1), "select public.addon_start_dual_trial()->>'success';")
        record(scn, "TA5", "control: brand-new account still gets the Trial", code == 0 and out.splitlines()[-1:] in (["true"], ["t"]), out[-160:])
        lots = c.must(f"select string_agg(package_code||':'||quantity||':'||grant_kind,',' order by package_code) from public.addon_package_lots where user_id='{U(1)}';")
        record(scn, "TA6", "control: Trial grant unchanged (1 MST + 100 invoices, trial)", lots == "MST1:1:trial,T100:100:trial", lots)
        code, out = c.as_user(U(1), "select public.addon_start_dual_trial();")
        record(scn, "TA7", "control: same account second attempt refused", code != 0, out[-120:])
        acl = c.must("select string_agg(r||':'||has_function_privilege(r,'public.addon_start_dual_trial()','execute'),',') "
                     "from unnest(array['anon','authenticated','service_role']) r;")
        record(scn, "TA8", "ACL preserved (anon false, authenticated/service_role true)", acl == "anon:false,authenticated:true,service_role:true", acl)
        c.file(RB)
        md5 = c.must(f"select md5(pg_get_functiondef(to_regprocedure('{SIG}')));")
        record(scn, "TA9", "rollback restores the exact reviewed staging Trial md5", md5 == old_md5, md5)
        code, out = c.sql("\\i " + RB.replace("\\", "/"))
        record(scn, "TA10", "second rollback refused by its preimage gate", code != 0, out[-120:])
    finally:
        c.stop()


old_md5, new_md5 = build_files()
log(f"cc1/09 built: preimage {old_md5} postimage {new_md5}")
tests(old_md5, new_md5)
json.dump(results, open(os.path.join(OUT, "trial-align-results.json"), "w"), indent=1)
n = sum(r["status"] == "PASS" for r in results)
print(f"TOTAL {n}/{len(results)} PASS; preimage {old_md5} postimage {new_md5}")
log(f"TOTAL {n}/{len(results)} PASS")
