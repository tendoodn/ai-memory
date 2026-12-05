"""CC1 r4: operational TRUNCATE restriction (cc1/06) and v128 stale-list race + owner-lock fix (cc1/07).

Reuses run_a4.py helpers verbatim (exec of its source without the trailing main() call), same catalog-faithful
synthetic fixtures, one throwaway PG17 cluster per scenario.
usage: run_r4.py <pg_bin> <bundle_dir> <fixture_dir> <out_dir> [scenario ...]
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "run_a4.py"), encoding="utf-8").read()
assert src.rstrip().endswith("main()")
exec(compile(src.rstrip()[: -len("main()")], "run_a4.py", "exec"))  # defines Cluster, fresh, record, ... (argv-driven)
port_seq[0] = 55700

OPS, OPS_RB = "cc1/06-vault-truncate-restriction.sql", "cc1/06-vault-truncate-restriction-rollback.sql"
LOCK, LOCK_RB = "cc1/07-v128-owner-lock.sql", "cc1/07-v128-owner-lock-rollback.sql"
VAULT = {"production": ["public.addon_profiles", "public.addon_mst_password_v118", "public.autotax_tendoo_identity_v1"],
         "staging": ["public.addon_profiles", "public.addon_mst_password_v118"]}
COUNTS = ("select (select count(*) from public.addon_mst_password_v118)||'/'||(select count(*) from public.addon_profiles)"
          "||'/'||(select count(*) from auth.users);")


def svc(c, db, body):
    return c.as_user(db, None, body, role="service_role")


def scenario_ops(target):
    """cc1/06 on the CURRENT (pre-A4) catalog, as A8 read it on 05-12: service_role TRUNCATE=true, no guard."""
    scn = f"{target}-truncate-ops"
    c, db = fresh(scn, target)
    try:
        pre_list = must(c, db, SCHEMA_LIST).splitlines()
        priv = must(c, db, "select string_agg(has_table_privilege('service_role',t,'TRUNCATE')::text,',') from unnest(array"
                    f"{VAULT[target]!r}::text[]) t;".replace('"', "'"))
        record(scn, "O0", "preimage matches A8 live read: service_role holds TRUNCATE on every vault table",
               set(priv.split(",")) == {"true"}, priv)
        r = svc(c, db, "truncate public.addon_mst_password_v118;\nrollback;")
        record(scn, "O0b", "preimage gap: service_role TRUNCATE of v118 succeeds today (rolled back)", r[0] == 0, r[1][-80:])
        ctl_pre = svc(c, db, f"delete from public.addon_mst_password_v118 where user_id='{C}' returning 1;\nrollback;")
        if not expect_ok(scn, c, db, "O1", OPS):
            return
        expect_refused(scn, c, db, "O2", OPS, "duplicate apply")
        base = must(c, db, COUNTS)
        check_err(scn, "O3", "service_role TRUNCATE addon_mst_password_v118 refused (privilege layer)",
                  svc(c, db, "truncate public.addon_mst_password_v118;"), "permission denied")
        check_err(scn, "O4", "service_role TRUNCATE addon_profiles CASCADE refused (privilege layer)",
                  svc(c, db, "truncate public.addon_profiles cascade;"), "permission denied")
        if target == "production":
            check_err(scn, "O5", "service_role TRUNCATE autotax_tendoo_identity_v1 refused",
                      svc(c, db, "truncate public.autotax_tendoo_identity_v1;"), "permission denied")
        check_err(scn, "O6", "table owner TRUNCATE v118 refused (trigger layer)",
                  c.sql(db, "truncate public.addon_mst_password_v118;"), "MST_VAULT_TRUNCATE_FORBIDDEN")
        check_err(scn, "O7", "owner TRUNCATE auth.users CASCADE refused when it reaches vault tables",
                  c.sql(db, "truncate auth.users cascade;"), "MST_VAULT_TRUNCATE_FORBIDDEN")
        record(scn, "O8", "row counts unchanged after refused TRUNCATEs", must(c, db, COUNTS) == base, base)
        check_err(scn, "O9", "service_role cannot SET session_replication_role=replica (no trigger bypass)",
                  svc(c, db, "set session_replication_role = replica;"), "permission denied")
        check_err(scn, "O10", "service_role cannot DISABLE the guard trigger (not table owner)",
                  svc(c, db, "alter table public.addon_mst_password_v118 disable trigger autotax_mst_vault_truncate_ops_guard_v1;"),
                  "must be owner")
        ctl_post = svc(c, db, f"delete from public.addon_mst_password_v118 where user_id='{C}' returning 1;\nrollback;")
        record(scn, "O11", "row-level semantics unchanged: same service_role row DELETE outcome before/after (rolled back)",
               (ctl_pre[0] == 0) == (ctl_post[0] == 0), f"pre={ctl_pre[0]} post={ctl_post[0]}")
        code, out = c.sql(db, f"delete from auth.users where id='{A}';")
        left = must(c, db, f"select (select count(*) from public.addon_profiles where user_id='{A}')"
                           f"+(select count(*) from public.addon_mst_password_v118 where user_id='{A}');")
        record(scn, "O12", "legitimate account deletion (auth.users row DELETE) still cascades profile + vault rows",
               code == 0 and left == "0", f"exit={code} left={left} {out[-100:]}")
        if not expect_ok(scn, c, db, "O13", OPS_RB):
            return
        check_err(scn, "O14", "after rollback service_role TRUNCATE stays refused (narrowed ACL retained, F3)",
                  svc(c, db, "truncate public.addon_mst_password_v118;"), "permission denied")
        r = c.sql(db, "begin; truncate public.addon_mst_password_v118; rollback;")
        record(scn, "O15", "after rollback owner TRUNCATE works again (proves the trigger was the owner-level control)",
               r[0] == 0, r[1][-80:])
        post_list = must(c, db, SCHEMA_LIST).splitlines()
        missing, extra = sorted(set(pre_list) - set(post_list)), sorted(set(post_list) - set(pre_list))
        vault_rel = tuple(f"rel {t.split('.')[1]} " for t in VAULT[target]) + tuple(f"rel {t} " for t in VAULT[target])
        only_acl = all(x.startswith(vault_rel) for x in missing + extra)
        record(scn, "O16", "rollback inventory = preimage except the intentionally narrowed vault-table ACL lines",
               only_acl and len(missing) == len(extra) == len(VAULT[target]), f"missing={missing} extra={extra}")
        expect_ok(scn, c, db, "O17", OPS)
    finally:
        c.stop()


def scenario_ops_chain(target):
    """Order independence with the A4 V2 bundle + cc1/04: 06 first, then forward + 04; then rollbacks interleaved."""
    scn = f"{target}-truncate-ops-chain"
    c, db = fresh(scn, target)
    try:
        if not expect_ok(scn, c, db, "K1", OPS):
            return
        for rel in FORWARD[target] + [GUARD_FWD]:
            if not expect_ok(scn, c, db, "K2", rel):
                return
        r = v2_replace(c, db, target)
        record(scn, "K3", "V2 owner upgrade works with both guards present (epoch 1->2)", r[0] == 0 and r[1].splitlines()[-1:] == ["2"], r[1][-80:])
        check_err(scn, "K4", "service_role TRUNCATE refused with both layers", svc(c, db, "truncate public.addon_mst_password_v118;"),
                  "permission denied")
        if not expect_ok(scn, c, db, "K5", GUARD_RB):
            return
        check_err(scn, "K6", "cc1/04 rollback leaves cc1/06 enforcing (owner TRUNCATE still refused)",
                  c.sql(db, "truncate public.addon_mst_password_v118;"), "MST_VAULT_TRUNCATE_FORBIDDEN")
        if not expect_ok(scn, c, db, "K7", OPS_RB):
            return
        expect_ok(scn, c, db, "K8", GUARD_FWD)
        code, out = c.sql(db, f"delete from auth.users where id='{A}';")
        record(scn, "K9", "account deletion of an upgraded account still cascades", code == 0, out[-120:])
    finally:
        c.stop()


def scenario_ops_sequence(target):
    """Documented production order when cc1/06 is live before the A4 bundle: A4 production/02 refuses any extra
    trigger on v118/tendoo identity, so remove only 06's trigger layer (ACL stays narrowed), run A4 + cc1/04,
    then re-apply 06. Checks that the narrowed TRUNCATE ACL trips no later A4/CC1 gate."""
    scn = f"{target}-truncate-ops-sequence"
    c, db = fresh(scn, target)
    try:
        for cid, rel in [("Q1", OPS), ("Q2", OPS_RB)] + [("Q3", r) for r in FORWARD[target]] + [("Q4", GUARD_FWD), ("Q5", OPS)]:
            if not expect_ok(scn, c, db, cid, rel):
                return
        r = v2_replace(c, db, target)
        record(scn, "Q6", "V2 owner upgrade works after the sequence (epoch 1->2)", r[0] == 0 and r[1].splitlines()[-1:] == ["2"], r[1][-80:])
        check_err(scn, "Q7", "service_role TRUNCATE refused", svc(c, db, "truncate public.addon_mst_password_v118;"), "permission denied")
        check_err(scn, "Q8", "owner TRUNCATE refused", c.sql(db, "truncate public.addon_profiles cascade;"), "MST_VAULT_TRUNCATE_FORBIDDEN")
        code, out = c.sql(db, f"delete from auth.users where id='{A}';")
        record(scn, "Q9", "account deletion still cascades", code == 0, out[-120:])
    finally:
        c.stop()


def seed_lots(c, db):
    must(c, db, "set session_replication_role = replica;"
         f"insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,grant_kind) "
         f"values ('{A}','MST5','mst',5,5,0,'paid');"
         f"delete from public.autotax_mst_consent_v128 where user_id='{A}'; select 1;")


def race(c, db):
    """S1 holds A's owner lock, then revokes 1234567893 via v129; S2 meanwhile grants 1234567891 via v128."""
    claims = '{"sub":"%s","role":"authenticated"}' % A
    s1 = subprocess.Popen(c.args(db), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    s1.stdin.write(f"begin; set local role authenticated; select set_config('request.jwt.claims','{claims}',true);"
                   f" select pg_advisory_xact_lock(hashtextextended('{A}',0)); select pg_sleep(3);"
                   f" select public.autotax_mst_permission_set_v129('1234567893', false)->>'allowed'; commit;\n")
    s1.stdin.close()
    time.sleep(1.0)
    r2 = c.as_user(db, A, "select public.autotax_mst_consent_decide_v128('1234567891', true)->>'allowed';", timeout=40)
    o1 = s1.communicate(timeout=40)
    log(f"S1 exit={s1.returncode} {o1}")
    state = must(c, db, f"select string_agg(mst||'='||mst_allowed,',' order by mst) from public.addon_mst_assignments where user_id='{A}';")
    return s1.returncode, r2, state


def reset_race(c, db):
    must(c, db, "set session_replication_role = replica;"
         f"delete from public.addon_mst_assignments where user_id='{A}' and mst='1234567891';"
         f"update public.addon_mst_assignments set mst_allowed=true where user_id='{A}';"
         f"delete from public.autotax_mst_consent_v128 where user_id='{A}'; select 1;")


def scenario_v128_race(target):
    scn = f"{target}-v128-race"
    c, db = fresh(scn, target)
    try:
        for rel in FORWARD[target]:
            if not expect_ok(scn, c, db, "F", rel):
                return
        seed_lots(c, db)
        rc1, r2, state = race(c, db)
        bad = "1234567893=true" in state
        record(scn, "R0", "RAW original v128: concurrent v129 revoke of 1234567893 is silently re-granted (stale-list RED reproduced)",
               rc1 == 0 and r2[0] == 0 and bad and "1234567891=true" in state, f"state={state} v128={r2[1][-60:]}")
        reset_race(c, db)
        if not expect_ok(scn, c, db, "R1", LOCK):
            return
        rc1, r2, state = race(c, db)
        record(scn, "R2", "with cc1/07 owner-lock: revoke preserved (1234567893=false) and the new grant applied",
               rc1 == 0 and r2[0] == 0 and "1234567893=false" in state and "1234567891=true" in state,
               f"state={state} v128={r2[1][-60:]}")
        r = c.as_user(db, B, "select public.autotax_mst_consent_decide_v128('1234567890', true)->>'allowed';")
        record(scn, "R3", "account isolation: B's decision unaffected by A's lock/state", r[0] == 0, r[1][-80:])
        if not expect_ok(scn, c, db, "R4", LOCK_RB):
            return
        post = must(c, db, f"select md5(pg_get_functiondef(to_regprocedure('{V128_SIG}')));")
        record(scn, "R5", "cc1/07 rollback restores the exact v128 preimage fingerprint fd05b501", post == "fd05b5018fb98cb405320f762ad9d1e8", post)
    finally:
        c.stop()


def main_r4():
    global logf
    os.makedirs(os.path.join(OUT, "lab"), exist_ok=True)
    logf = open(os.path.join(OUT, "raw-run.log"), "w", encoding="utf-8", newline="\n")
    globals()["logf"] = logf
    v = subprocess.run([os.path.join(PG_BIN, "postgres"), "--version"], capture_output=True, text=True).stdout.strip()
    log(f"runtime: {v}; bundle={BUNDLE}; fixture={FIXTURE}; started {time.strftime('%Y-%m-%dT%H:%M:%S%z')}")
    plan = []
    for t in ("production", "staging"):
        plan += [(f"{t}-truncate-ops", scenario_ops, t), (f"{t}-truncate-ops-chain", scenario_ops_chain, t),
                 (f"{t}-truncate-ops-sequence", scenario_ops_sequence, t), (f"{t}-v128-race", scenario_v128_race, t)]
    for name, fn, t in plan:
        if ONLY and name not in ONLY:
            continue
        log(f"\n================ SCENARIO {name} ================")
        try:
            fn(t)
        except Exception as e:  # noqa: BLE001
            record(name, "ERR", "scenario crashed", False, repr(e))
    with open(os.path.join(OUT, "results.json"), "w", encoding="utf-8", newline="\n") as h:
        json.dump({"runtime": v, "results": results}, h, indent=1)
    p = sum(r["status"] == "PASS" for r in results)
    print(f"TOTAL PASS={p} FAIL={len(results) - p}")
    log(f"TOTAL PASS={p} FAIL={len(results) - p}")


main_r4()
