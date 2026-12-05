"""CC1 P1 backend: exact reproduction + repair of RED-2 / RED-3 / L3 on production-shape PG17 (production target only).

Loads the EXACT live bodies (trigger catalog e2df6c21, grace 2f1e1d3c, routine catalog 88c365d1: adjust v32, v211,
claim/fence/mark v2) on the production fixture + production forward chain + cc1/07, then:
  PRE   reproduce RED-2 (admin + Auth cascade), RED-3, L3 with the live bodies (expected FAIL = reproduced)
  GATE  forward refuses on a drifted preimage and changes nothing
  FWD   apply bundle cc1/10 forward; postimage fingerprints; ACL/triggers/ownership preserved
  POST  same suite must pass + new cases (Auth path with prior revoke/suspension rows, v211 negative gates,
        L3 skip-then-claim, ordinary revoke/restore, quota/consent/capacity, Vault untouched)
  RB    rollback restores exact live md5s and drops helper/FKs; forward re-applies; double forward refused
usage: p1_backend.py <pg_bin> <bundle_p1> <fixture_dir> <web_root> <out> <trigger_json> <grace_json> <live_json>
                     <tax_root> <routine_json_88c365d1>
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROUT_JSON = sys.argv[10]
sys.argv = sys.argv[:10]
_src = open(os.path.join(HERE, "r5_writers.py"), encoding="utf-8").read()
exec(compile(_src[:_src.index("\nfor target, port in")], "r5_writers.py", "exec"))
logf.close()
logf = open(os.path.join(OUT, "p1-backend.log"), "w", encoding="utf-8")
ROUT = {r["name"]: r for r in json.load(open(ROUT_JSON, encoding="utf-8-sig"))["targets"]["production"]["rows"]}
FWD, RB = "cc1/10-p1-backend-red2-red3-l3.sql", "cc1/10-p1-backend-red2-red3-l3-rollback.sql"
SIGS = {"suspend": "public.autotax_combo_suspend_companion_v118()", "renewal": "public.autotax_allocate_mst_renewal_v120()",
        "v211": "public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)", "claim": "public.autotax_cloud_claim_purges_v2(integer)",
        "grace_lock": "autotax_cloud_private.grace_lock(uuid,text)", "grace_try_lock": "autotax_cloud_private.grace_try_lock(uuid,text)",
        "adjust": "public.addon_admin_adjust_package_lot_v32(uuid,text,text)"}


def md5s(c):
    out = {}
    for k, sig in SIGS.items():
        out[k] = c.must(f"select coalesce(md5(pg_get_functiondef(to_regprocedure('{sig}'))),'absent');").splitlines()[-1]
    out["fks"] = c.must("select coalesce(string_agg(conname,',' order by conname),'-') from pg_constraint where conname like 'cc1_p1_%';").splitlines()[-1].strip('-')
    return out


def build_exact(c):
    fps, acl = build(c, "production")  # r5_writers build (live trigger bodies, source claim/adjust)
    for name in ("addon_admin_adjust_package_lot_v32", "autotax_cloud_claim_purges_v2", "autotax_cloud_fence_purge_v2",
                 "autotax_cloud_mark_purged_v2", "autotax_admin_hard_delete_v211"):
        r = ROUT[name]
        c.must(r["body"].rstrip("\n") + ";")
        sig = apply_acl(c, r["schema"], name, r["acl"])
        fps[f"{r['schema']}.{name}"] = (c.must(f"select md5(pg_get_functiondef('{sig}'::regprocedure));").splitlines()[-1], r["md5"])
        acl[sig] = {"anon_execute": r["anon_execute"], "authenticated_execute": r["authenticated_execute"], "service_role_execute": r["service_execute"]}
    return fps, acl


def repro_red2_auth_prior(c, scn):
    """Auth cascade for a user with an earlier admin revoke of a combo (revocation + suspension rows exist)."""
    reset(c)
    c.must(f"""insert into public.addon_package_lots(id,user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind)
 values ('2b000000-0000-4000-8000-0000000000b1','{OTH}','COMBO1','mst',1,1,0,now(),'gift');""")
    code1, o1 = as_(c, ADM, "public.addon_admin_adjust_package_lot_v32('2b000000-0000-4000-8000-0000000000b1','revoke','cc1 p1 prior revoke')")
    c.must(f"""insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind)
 values ('{OTH}','COMBO1','mst',1,1,0,now(),'gift');""")
    code, out = c.sql(f"delete from auth.users where id='{OTH}';")
    left = residual(c, OTH)
    core = [x for x in left if not x.startswith("public.addon_audit_logs.")]
    record(scn, "S2c", "Auth cascade delete of a user with a live combo lot AND an earlier admin-revoked combo (revocation + suspension rows): completes, no residual row outside the admin audit log",
           code1 == 0 and code == 0 and not core, {"revoke": o1[-120:], "out": out[-300:], "residual": left})
    if code == 0:
        record(scn, "S2d", "OBSERVATION (policy, A8/Owner): Auth-path deletion keeps admin audit rows that name the user UUID (v211 deletes them explicitly; no FK on addon_audit_logs)",
               True, {"audit_residual": [x for x in left if x.startswith("public.addon_audit_logs.")]}, )
    c.must(f"insert into auth.users(id,email) values ('{OTH}','oth@example.invalid') on conflict do nothing;")
    reset(c)


def v211_negative(c, scn):
    reset(c)
    c.must(f"""insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind)
 values ('{CUST}','COMBO1','mst',1,1,0,now(),'gift');""")
    call = lambda actor, email, conf, exe: c.sql(f"set role service_role; select public.autotax_admin_hard_delete_v211('{actor}','{CUST}','{email}','{conf}',{exe});")
    a = call(NON, "cust@example.invalid", "XOA VINH VIEN:cust@example.invalid", "true")
    b = call(ADM, "other@example.invalid", "XOA VINH VIEN:other@example.invalid", "true")
    p = call(ADM, "cust@example.invalid", "", "false")
    d = call(ADM, "cust@example.invalid", "wrong", "true")
    n = c.must(f"select count(*) from public.addon_package_lots where user_id='{CUST}';").splitlines()[-1]
    acl = [c.sql(f"set role {r}; select public.autotax_admin_hard_delete_v211('{ADM}','{CUST}','cust@example.invalid','XOA VINH VIEN:cust@example.invalid',true);")[0] != 0
           for r in ("anon", "authenticated")]
    record(scn, "V211-neg", "v211 gates unchanged: non-admin actor, email mismatch, missing confirmation refused; preview deletes nothing; anon/authenticated cannot execute",
           a[0] and "admin_or_target_not_allowed" in a[1] and b[0] and "email_confirmation_mismatch" in b[1] and p[0] == 0 and '"preview": true' in p[1]
           and d[0] and "explicit_permanent_delete_confirmation_required" in d[1] and n == "2" and all(acl),
           {"nonadmin": a[1][-90:], "mismatch": b[1][-90:], "preview": p[1][-160:], "noconfirm": d[1][-90:], "lots_kept": n, "acl_refused": acl})
    reset(c)


def l3_skip(c, scn):
    reset(c)
    c.must(f"""insert into autotax_cloud_private.mst_grace(user_id,mst,revoked_at,delete_at,reason) values
 ('{CUST}','{M1}',now()-interval '9 days',now()-interval '2 days','grant_revoked'),('{CUST}','{M2}',now()-interval '9 days',now()-interval '1 day','grant_revoked');""")
    th, bx = run_bg(c, f"begin; select autotax_cloud_private.grace_lock('{CUST}','{M1}'); select pg_sleep(2); commit;")
    time.sleep(0.5)
    t0 = time.time()
    first = c.must("set role service_role; select coalesce(string_agg(mst,','),'-') from public.autotax_cloud_claim_purges_v2(10);").splitlines()[-1].strip('-')
    dt = time.time() - t0
    th.join()
    second = c.must("set role service_role; select coalesce(string_agg(mst,','),'-') from public.autotax_cloud_claim_purges_v2(10);").splitlines()[-1].strip('-')
    record(scn, "L3c", "claim with try-lock: a busy row is skipped without waiting (only the free row claimed), and the next run claims it",
           first == M2 and dt < 1.0 and second == M1, {"first": first, "first_s": round(dt, 2), "second": second})
    reset(c)


c = C("production-p1", 55901)
try:
    fps, acl = build_exact(c)
    for k, (got, want) in sorted(fps.items()):
        record("pre", f"T0-{k}", f"[RAW-BODY] {k} reproduces live md5 {want[:8]}", got == want, f"got {got}")
    live = md5s(c)
    # PRE: exact reproduction with live bodies
    common(c, "pre", "production", {}, acl)
    admin_grace(c, "pre")
    locks(c, "pre")
    repro_red2_auth_prior(c, "pre")
    # GATE: drifted preimage -> forward refused, nothing changed
    ren = next(r for r in TRIG["production"]["routines"] if r["name"] == "autotax_allocate_mst_renewal_v120")["definition"]
    c.must(ren.rstrip("\n").replace("begin\n if pg_trigger_depth()", "begin\n -- drift\n if pg_trigger_depth()") + ";")
    code, out = c.file(FWD, ok=False)
    after = md5s(c)
    record("gate", "G1", "forward refuses on a drifted preimage (CC1_P1_PREIMAGE_MISMATCH) and changes nothing (single transaction)",
           code != 0 and "CC1_P1_PREIMAGE_MISMATCH" in out and after["grace_try_lock"] == "absent" and after["fks"] == ""
           and after["suspend"] == live["suspend"] and after["v211"] == live["v211"], {"out": out[-200:], "after": after})
    c.must(ren.rstrip("\n") + ";")
    # FWD
    code, out = c.file(FWD, ok=False)
    post = md5s(c)
    json.dump(post, open(os.path.join(OUT, "postimage-md5.json"), "w"), indent=1)
    record("fwd", "F1", "forward applies on the exact live preimage; replaces suspend/renewal/claim/v211, adds grace_try_lock + 2 NOT VALID FKs; adjust v32 / grace_lock untouched",
           code == 0 and post["grace_try_lock"] != "absent" and post["fks"] == "cc1_p1_revocations_user_fk,cc1_p1_suspensions_user_fk"
           and all(post[k] != live[k] for k in ("suspend", "renewal", "claim", "v211")) and post["adjust"] == live["adjust"]
           and post["grace_lock"] == live["grace_lock"], {"out": out[-300:], "live": live, "post": post})
    own = c.must("""select string_agg(p.proname||':'||pg_get_userbyid(p.proowner)||':'||p.prosecdef||':'||coalesce(array_to_string(p.proconfig,','),''),' ' order by p.proname)
 from pg_proc p where p.proname in ('autotax_combo_suspend_companion_v118','autotax_allocate_mst_renewal_v120','autotax_cloud_claim_purges_v2',
 'autotax_admin_hard_delete_v211','grace_try_lock');""").splitlines()[-1]
    tl = c.sql(f"set request.jwt.claims='{{\"sub\":\"{CUST}\"}}'; set role authenticated; select autotax_cloud_private.grace_try_lock('{CUST}','{M1}');")
    record("fwd", "F2", "owner postgres, SECURITY DEFINER and search_path='' preserved on replaced functions; grace_try_lock not callable by authenticated",
           own.count(":postgres:") == 5 and "grace_try_lock:postgres:false:search_path=\"\"" in own and tl[0] != 0, {"own": own, "try_lock_auth": tl[1][-120:]})
    # POST
    EXPECT_V211 = post["v211"]
    CLAIM_WAITS = False
    common(c, "post", "production", {}, acl)
    admin_grace(c, "post")
    locks(c, "post")
    repro_red2_auth_prior(c, "post")
    v211_negative(c, "post")
    l3_skip(c, "post")
    vault_guard(c, "post")
    # RB
    code, out = c.file(RB, ok=False)
    rb = md5s(c)
    record("rb", "RB1", "rollback restores the exact live md5 of all replaced functions, drops grace_try_lock and both FKs",
           code == 0 and all(rb[k] == live[k] for k in ("suspend", "renewal", "claim", "v211", "grace_lock", "adjust")) and rb["grace_try_lock"] == "absent" and rb["fks"] == "",
           {"out": out[-200:], "rb": rb})
    code, out = c.file(FWD, ok=False)
    re = md5s(c)
    code2, out2 = c.file(FWD, ok=False)
    re2 = md5s(c)
    record("rb", "RB2", "forward re-applies after rollback to the identical postimage; a second forward is refused and changes nothing",
           code == 0 and re == post and code2 != 0 and re2 == post, {"reapply": out[-120:], "second": out2[-200:]})
except Exception as e:
    record("x", "X", "P1 backend run completed without harness error", False, str(e)[-900:])
finally:
    c.stop()

json.dump(results, open(os.path.join(OUT, "p1-backend-results.json"), "w"), indent=1)
for ph in ("pre", "gate", "fwd", "post", "rb", "x"):
    rs = [x for x in results if x["scenario"] == ph]
    if rs:
        print(f"{ph}: {sum(1 for x in rs if x['status'] == 'PASS')}/{len(rs)} PASS; FAIL: {[x['id'] for x in rs if x['status'] != 'PASS']}")
log("done")
