"""CC1 r5 RED-1: all-writer check of the admin grant v127 (A8 live catalog 2ad13741), isolated PG17, synthetic data.

Loads the EXACT captured live bodies (v127 577f1f4b, addon_is_admin d1d72be9) and the v32 body from its Git source
(tax@8ef1a1a6 docs/migration-supabase/005_functions_batch_01.sql, fingerprint ca4a72c9) on top of the production
catalog fixture + production forward chain + cc1/07, then proves:
  role gate, validation, unlinked MST, capacity overflow rolls back the v32 lot, success write-set (row-level probe
  triggers on every table), TENDOO365 path, consent interaction, lock order vs v128(cc1/07)/v129, stress, and a static
  writer matrix for addon_mst_assignments / Vault tables.
ADAPTED: tables absent from the fixture (addon_admins, catalog columns, tendoo plans/entitlements) are synthetic stubs;
lot trigger bodies and autotax_cloud_private.track_mst_grace were not captured (fixture stubs) -> their transitive
writes are NOT covered here.
usage: r5_admin.py <pg_bin> <bundle_r5> <fixture_dir> <v32_source_sql> <out_dir> <catalog_json>
"""
import json
import os
import random
import re
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG = sys.argv[6]
V32_SRC = sys.argv[4]
sys.argv = sys.argv[:6]
src = open(os.path.join(HERE, "ceremony_tests.py"), encoding="utf-8").read()
exec(compile(src[:src.index("\ndef contract(")], "ceremony_tests.py", "exec"))
logf.close()
logf = open(os.path.join(OUT, "r5-admin.log"), "w", encoding="utf-8")
cat = json.load(open(CATALOG, encoding="utf-8"))

ADM, CUST, OTH, NON = ("ad000000-0000-4000-8000-0000000000ad", "c0000000-0000-4000-8000-0000000000c1",
                       "c0000000-0000-4000-8000-0000000000c2", "c0000000-0000-4000-8000-0000000000c3")
M1, M2, M3, M9 = "0100000001", "0100000002", "0100000003", "0100000009"
SIG127 = "public.autotax_admin_grant_selected_msts_v127(uuid,text,text[])"
SIG32 = "public.addon_admin_grant_package_v32(uuid,text)"
SIGADM = "public.addon_is_admin()"
VAULT_RE = re.compile(r"^(public\.addon_mst_password_v118|autotax_private\..*)$")


def live(sig):
    row = next(r for r in cat["production"] if r["sig"] == sig)
    return row["source"], row["fingerprint"]


def v32_text():
    data = open(V32_SRC, encoding="utf-8").read()
    m = re.search(r"create\s+or\s+replace\s+function\s+public\.addon_admin_grant_package_v32\s*\(.*?(\$([A-Za-z_]*)\$).*?\1\s*;",
                  data, re.I | re.S)
    return m.group(0)


def fp(c, sig):
    return c.must(f"select md5(pg_get_functiondef(to_regprocedure('{sig}')));")


STUBS = f"""
-- ADAPTED synthetic stubs (shapes taken from the referencing function bodies; not in the catalog fixture)
create table if not exists public.addon_admins(user_id uuid primary key references auth.users(id) on delete cascade);
alter table public.addon_package_catalog add column if not exists family text, add column if not exists quantity int,
 add column if not exists validity_days int, add column if not exists active boolean default true;
create table if not exists public.autotax_tendoo_plans_v125(code text primary key, active boolean, validity_days int);
create table if not exists public.autotax_tendoo_entitlements_v125(id uuid primary key default gen_random_uuid(),
 user_id uuid not null references auth.users(id) on delete cascade, mst text not null, package_code text not null,
 starts_at timestamptz not null, ends_at timestamptz not null, status text not null, issued_by text, paid_order_id uuid);
insert into public.addon_package_catalog(code,family,quantity,validity_days,active) values
 ('MST1','mst',1,365,true),('MST3','mst',3,365,true),('T100','invoice',100,null,true),('OLDMST','mst',1,365,false),
 ('STOR','storage',1,null,true) on conflict (code) do update set family=excluded.family,quantity=excluded.quantity,
 validity_days=excluded.validity_days,active=excluded.active;
insert into public.autotax_tendoo_plans_v125 values ('TENDOO365',true,365);
insert into auth.users(id,email) values ('{ADM}','adm@example.invalid'),('{CUST}','cust@example.invalid'),
 ('{OTH}','oth@example.invalid'),('{NON}','non@example.invalid');
insert into public.addon_admins values ('{ADM}');
-- Supabase default privileges (ADAPTED: live ACL of v127 was not captured)
grant execute on function {SIG127} to anon, authenticated, service_role;
grant execute on function {SIG32} to anon, authenticated, service_role;
-- row-level write probe on every base table (instrumentation only)
create schema cc1_probe;
create table cc1_probe.w(seq bigserial, tbl text, op text);
create function cc1_probe.log() returns trigger language plpgsql security definer set search_path='' as $p$
begin insert into cc1_probe.w(tbl,op) values (tg_table_schema||'.'||tg_table_name, tg_op); return null; end $p$;
do $p$ declare r record; begin
 for r in select c.oid::regclass t from pg_class c join pg_namespace n on n.oid=c.relnamespace
  where c.relkind in ('r','p') and n.nspname in ('public','auth','autotax_private','autotax_cloud_private') loop
  execute format('create trigger zzz_cc1_probe after insert or update or delete on %s for each row execute function cc1_probe.log()', r.t);
  execute format('create trigger zzz_cc1_probe_t after truncate on %s for each statement execute function cc1_probe.log()', r.t);
 end loop; end $p$;
create function cc1_probe.reset() returns void language sql as $r$
 delete from public.addon_package_lots; delete from public.addon_audit_logs; delete from public.autotax_tendoo_entitlements_v125;
 delete from public.autotax_mst_consent_v128; delete from public.addon_mst_assignments where user_id in ('{CUST}','{OTH}');
 insert into public.addon_mst_assignments(user_id,mst,mst_allowed) values ('{CUST}','{M1}',false),('{CUST}','{M2}',false),
  ('{CUST}','{M3}',false),('{OTH}','{M9}',false);
 update public.autotax_tendoo_plans_v125 set active=true; delete from cc1_probe.w; $r$;
select cc1_probe.reset();
"""


def as_(c, actor, expr, role="authenticated"):
    claims = "" if actor is None else f"set request.jwt.claims='{{\"sub\":\"{actor}\"}}';"
    code, out = c.sql(f"{claims} set role {role}; select {expr};")
    return code, out


def grant(c, pkg, msts, actor=ADM, user=CUST, role="authenticated"):
    arr = "array[" + ",".join(f"'{m}'" for m in msts) + "]::text[]"
    return as_(c, actor, f"public.autotax_admin_grant_selected_msts_v127('{user}','{pkg}',{arr})", role)


def state(c):
    return json.loads(c.must(f"""select json_build_object(
 'lots',(select coalesce(json_agg(json_build_object('code',package_code,'family',family,'kind',grant_kind,'q',quantity) order by created_at),'[]') from public.addon_package_lots),
 'audit',(select coalesce(json_agg(action order by id),'[]') from public.addon_audit_logs),
 'allowed',(select coalesce(json_agg(mst order by mst),'[]') from public.addon_mst_assignments where user_id='{CUST}' and mst_allowed),
 'ent',(select count(*) from public.autotax_tendoo_entitlements_v125),
 'writes',(select coalesce(json_agg(distinct tbl||':'||op),'[]') from cc1_probe.w));"""))


def reset(c):
    c.must("select cc1_probe.reset();")


def gift(c, user, qty=1):
    c.must(f"""insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,expires_at,grant_kind)
 values ('{user}','MST1','mst',{qty},{qty},0,now(),now()+interval '365 days','gift'); delete from cc1_probe.w;""")


def build_db(c):
    subprocess.run(c.argv("postgres") + ["-c", "create database t;"], check=True, capture_output=True)
    c.file(os.path.join(os.path.abspath(FIXTURE), "production-fixture.sql"))
    for rel in FORWARD["production"] + ["cc1/07-v128-owner-lock.sql"]:
        c.file(rel)
    out = {}
    c.must("create table if not exists public.addon_admins(user_id uuid primary key references auth.users(id) on delete cascade);")
    body, want = live(SIGADM)
    c.must(body.rstrip("\n") + ";")
    out["is_admin"] = (fp(c, SIGADM), want)
    c.must(v32_text())
    out["v32"] = (fp(c, SIG32), live(SIG32)[1])
    body, want = live(SIG127)
    c.must(body.rstrip("\n") + ";")
    out["v127"] = (fp(c, SIG127), want)
    c.must(STUBS)
    return out


def functional(port):
    scn = "production-r5-admin-v127"
    c = C(scn, port)
    try:
        fps = build_db(c)
        for k, (got, want) in fps.items():
            record(scn, f"A0-{k}", f"{k} loaded from captured/source bytes reproduces the live fingerprint {want[:8]}",
                   got == want, f"got {got}")
        # A1/A2 role gate
        code, out = grant(c, "MST1", [M1], actor=NON)
        s = state(c)
        record(scn, "A1", "non-admin authenticated caller is refused admin_required; nothing written",
               code and "admin_required" in out and not s["lots"] and not s["audit"] and not s["allowed"], out[-160:])
        code, out = grant(c, "MST1", [M1], actor=None, role="anon")
        record(scn, "A2", "anon (no JWT sub) is refused admin_required even with default EXECUTE", code and "admin_required" in out, out[-160:])
        code, out = grant(c, "MST1", [M1], actor=None, role="service_role")
        record(scn, "A2b", "service_role without an admin JWT is refused admin_required (no service bypass)",
               code and "admin_required" in out, out[-160:])
        code, out = as_(c, NON, f"public.addon_admin_grant_package_v32('{CUST}','MST1')")
        record(scn, "A2c", "direct v32 call by non-admin is refused admin_required (no gate bypass via inner function)",
               code and "admin_required" in out and not state(c)["lots"], out[-160:])
        # A3 unlinked MST / other user's MST
        for cid, msts in (("A3", [M9]), ("A3b", ["0399999999"])):
            code, out = grant(c, "MST1", msts)
            s = state(c)
            record(scn, cid, f"MST not linked to the customer ({msts[0]}) -> mst_not_linked_to_user; no lot, no flag, no audit",
                   code and "mst_not_linked_to_user" in out and not s["lots"] and not s["audit"] and not s["allowed"], out[-160:])
        # A4 capacity overflow rolls back the v32 lot
        c.must(f"update public.addon_mst_assignments set mst_allowed=true where user_id='{CUST}' and mst in ('{M1}','{M2}');")
        code, out = grant(c, "MST1", [M3])
        s = state(c)
        record(scn, "A4", "capacity overflow -> mst_capacity_reached and the v32 gift lot + audit are rolled back atomically",
               code and "mst_capacity_reached" in out and not s["lots"] and not s["audit"] and s["allowed"] == [M1, M2], s)
        reset(c)
        # A5 success write-set
        code, out = grant(c, "MST1", [M1])
        s = state(c)
        exp = {"public.addon_package_lots:INSERT", "public.addon_audit_logs:INSERT", "public.addon_mst_assignments:UPDATE"}
        vault = [w for w in s["writes"] if VAULT_RE.match(w.split(":")[0])]
        record(scn, "A5", "MST grant: gift lot + mst_allowed(M1) + v32/v127 audit; write-set exactly {lots INSERT, audit INSERT, assignments UPDATE}",
               code == 0 and s["allowed"] == [M1] and [l["kind"] for l in s["lots"]] == ["gift"]
               and s["audit"] == ["admin_package_granted_v32", "admin_package_mst_selected_v127"] and set(s["writes"]) == exp, s)
        record(scn, "A5b", "no Vault table (addon_mst_password_v118, autotax_private.*) written by v127/v32 (row probe)",
               code == 0 and not vault, s["writes"])
        code, out = grant(c, "MST1", [M1])
        s = state(c)
        record(scn, "A5c", "re-grant of an already-allowed MST adds a lot but does not re-UPDATE the flag (IS DISTINCT FROM guard)",
               code == 0 and len(s["lots"]) == 2 and s["allowed"] == [M1], s)
        reset(c)
        # A6 validation
        cases = [("A6a", "MST1", [M1, M2], "mst_selection_exceeds_package"), ("A6b", "MST1", [], "mst_selection_exceeds_package"),
                 ("A6c", "T100", [M1], "mst_selection_only_for_mst_packages"), ("A6d", "OLDMST", [M1], "package_unavailable"),
                 ("A6e", "MST1", ["12345"], "invalid_mst_selection"), ("A6f", "mst1", [M1], "invalid_package"),
                 ("A6g", "NOPE", [], "package_unavailable")]
        for cid, pkg, msts, err in cases:
            code, out = grant(c, pkg, msts)
            s = state(c)
            record(scn, cid, f"{pkg} {msts} -> {err}; nothing written", code and err in out and not s["lots"] and not s["audit"], out[-160:])
        code, out = grant(c, "MST1", [M1], user="c0000000-0000-4000-8000-0000000000ff")
        record(scn, "A6h", "unknown customer -> customer_not_found", code and "customer_not_found" in out, out[-160:])
        code, out = grant(c, "MST1", [M1] * 3)
        s = state(c)
        record(scn, "A6i", "duplicate MST entries are de-duplicated (counted once)", code == 0 and s["allowed"] == [M1] and len(s["lots"]) == 1, s)
        reset(c)
        code, out = grant(c, "T100", [])
        s = state(c)
        record(scn, "A6j", "invoice package: lot only, no MST flag change, write-set {lots, audit}",
               code == 0 and not s["allowed"] and set(s["writes"]) == {"public.addon_package_lots:INSERT", "public.addon_audit_logs:INSERT"}, s)
        reset(c)
        # A7 TENDOO365
        for cid, msts in (("A7a", []), ("A7b", [M1, M2])):
            code, out = grant(c, "TENDOO365", msts)
            record(scn, cid, f"TENDOO365 with {len(msts)} MST -> one_mst_required", code and "one_mst_required" in out, out[-160:])
        c.must("update public.autotax_tendoo_plans_v125 set active=false;")
        code, out = grant(c, "TENDOO365", [M1])
        record(scn, "A7c", "inactive TENDOO365 plan -> package_unavailable", code and "package_unavailable" in out, out[-160:])
        c.must("update public.autotax_tendoo_plans_v125 set active=true; delete from cc1_probe.w;")
        code, out = grant(c, "TENDOO365", [M1])
        s = state(c)
        record(scn, "A7d", "TENDOO365 grant writes only an entitlement + audit; no lot, no mst_allowed, no Vault",
               code == 0 and s["ent"] == 1 and not s["lots"] and not s["allowed"]
               and set(s["writes"]) == {"public.autotax_tendoo_entitlements_v125:INSERT", "public.addon_audit_logs:INSERT"}, s)
        code, out = grant(c, "TENDOO365", [M1])
        stack = c.must("select bool_and(x) from (select starts_at = lag(ends_at) over (order by starts_at) x from public.autotax_tendoo_entitlements_v125) s where x is not null;")
        record(scn, "A7e", "second TENDOO365 grant stacks from the previous end (no overlap)", code == 0 and stack == "t", stack)
        reset(c)
        # A8 consent interaction (observation for A8 policy)
        gift(c, CUST)
        c.must(f"update public.addon_mst_assignments set mst_allowed=true where user_id='{CUST}' and mst='{M1}';")
        code1, out1 = as_(c, CUST, f"public.autotax_mst_permission_set_v129('{M1}',false)")
        code2, out2 = grant(c, "MST1", [M1])
        consent = c.must(f"select coalesce((select choice::text from public.autotax_mst_consent_v128 where user_id='{CUST}' and mst='{M1}'),'none');")
        code3, out3 = as_(c, CUST, f"public.autotax_mst_consent_status_v128('{M1}')")
        st = json.loads(out3.splitlines()[-1]) if code3 == 0 else {}
        record(scn, "A8", "OBSERVATION: owner revoked M1 via v129 (choice=false); admin v127 re-sets mst_allowed=true without touching the consent row; v128 status then reports allowed=true",
               code1 == 0 and code2 == 0 and consent == "false" and st.get("allowed") is True,
               {"consent_row": consent, "status": st, "v127": out2[-120:]})
        reset(c)
        return c
    except Exception as e:
        record(scn, "AX", "functional scenario completed without harness error", False, e)
        c.stop()
        return None



def run_bg(c, script):
    p = subprocess.Popen(c.argv(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    t0 = time.time()
    box = {}

    def go():
        o, e = p.communicate(script, timeout=60)
        box.update(code=p.returncode, out=(o + e).strip(), dt=time.time() - t0)
    th = threading.Thread(target=go)
    th.start()
    return th, box


def waiting(c):
    return int(c.must("select count(*) from pg_locks where locktype='advisory' and not granted;"))


def lock_order(c):
    scn = "production-r5-admin-v127-locks"
    claims = lambda u: f"set request.jwt.claims='{{\"sub\":\"{u}\"}}'; set role authenticated;"
    try:
        gift(c, CUST, 3)
        c.must(f"update public.addon_mst_assignments set mst_allowed=true where user_id='{CUST}' and mst='{M1}';")
        # L1 owner (v129 revoke, consent->owner locks) first, admin v127 second
        t1, b1 = run_bg(c, f"begin; {claims(CUST)} select public.autotax_mst_permission_set_v129('{M1}',false); select pg_sleep(2); commit;")
        time.sleep(0.6)
        t2, b2 = run_bg(c, f"begin; {claims(ADM)} select public.autotax_admin_grant_selected_msts_v127('{CUST}','MST1',array['{M1}']); commit;")
        time.sleep(0.6)
        w = waiting(c)
        t1.join()
        t2.join()
        fin = c.must(f"select mst_allowed from public.addon_mst_assignments where user_id='{CUST}' and mst='{M1}';")
        record(scn, "L1", "owner v129 holds consent+owner locks; admin v127 waits on the owner lock, then commits (no deadlock); last writer wins (allowed=t)",
               b1["code"] == 0 and b2["code"] == 0 and w >= 1 and b2["dt"] > 1.0 and fin == "t",
               {"waiting": w, "admin_dt": round(b2["dt"], 2), "final": fin, "o1": b1["out"][-120:], "o2": b2["out"][-120:]})
        # L2 admin first (owner lock held), owner v128 (cc1/07: consent->owner) second on another MST
        t2, b2 = run_bg(c, f"begin; {claims(ADM)} select public.autotax_admin_grant_selected_msts_v127('{CUST}','MST1',array['{M2}']); select pg_sleep(2); commit;")
        time.sleep(0.6)
        t1, b1 = run_bg(c, f"begin; {claims(CUST)} select public.autotax_mst_consent_decide_v128('{M3}',false); commit;")
        time.sleep(0.6)
        w = waiting(c)
        t2.join()
        t1.join()
        record(scn, "L2", "admin v127 holds the owner lock; owner v128 (cc1/07) takes consent then waits on owner; both commit, no deadlock",
               b1["code"] == 0 and b2["code"] == 0 and w >= 1 and b1["dt"] > 1.0,
               {"waiting": w, "owner_dt": round(b1["dt"], 2), "o1": b1["out"][-120:], "o2": b2["out"][-120:]})
        # L3 same MST: admin holding, owner v129 on the same MST
        t2, b2 = run_bg(c, f"begin; {claims(ADM)} select public.autotax_admin_grant_selected_msts_v127('{CUST}','MST1',array['{M1}']); select pg_sleep(2); commit;")
        time.sleep(0.6)
        t1, b1 = run_bg(c, f"begin; {claims(CUST)} select public.autotax_mst_permission_set_v129('{M1}',false); commit;")
        t2.join()
        t1.join()
        fin = c.must(f"select mst_allowed from public.addon_mst_assignments where user_id='{CUST}' and mst='{M1}';")
        record(scn, "L3", "admin first / owner revoke second on the same MST: serialized, owner revoke wins (allowed=f)",
               b1["code"] == 0 and b2["code"] == 0 and fin == "f" and b1["dt"] > 1.0, {"final": fin, "owner_dt": round(b1["dt"], 2)})
        # L4 stress: random interleavings, no deadlock, capacity invariant
        reset(c)
        gift(c, CUST, 1)
        errs, lock = [], threading.Lock()
        rnd = random.Random(20261205)
        plan = []
        for i in range(36):
            m = rnd.choice([M1, M2, M3])
            k = rnd.choice(["admin", "v129t", "v129f", "v128"])
            if k == "admin":
                plan.append(f"{claims(ADM)} select public.autotax_admin_grant_selected_msts_v127('{CUST}','MST1',array['{m}']);")
            elif k == "v128":
                plan.append(f"{claims(CUST)} select public.autotax_mst_consent_decide_v128('{m}',{rnd.choice(['true','false'])});")
            else:
                plan.append(f"{claims(CUST)} select public.autotax_mst_permission_set_v129('{m}',{'true' if k == 'v129t' else 'false'});")

        def worker(items):
            for s in items:
                p = subprocess.run(c.argv(), input=f"begin; {s} select pg_sleep(0.05); commit;", capture_output=True, text=True, encoding="utf-8")
                with lock:
                    errs.append((p.returncode, (p.stdout + p.stderr).strip()[-900:]))
        ths = [threading.Thread(target=worker, args=(plan[i::4],)) for i in range(4)]
        [t.start() for t in ths]
        [t.join() for t in ths]
        bad = [e for e in errs if e[0] and not re.search(r"mst_capacity_reached|mst_grant_failed|trial_mst_already_used", e[1])]
        inv = c.must(f"""select (select count(*) from public.addon_mst_assignments where user_id='{CUST}' and mst_allowed)
 <= (select coalesce(sum(quantity),0) from public.addon_package_lots where user_id='{CUST}' and family='mst' and expires_at>now());""")
        dead = any("deadlock" in e[1] for e in errs)
        record(scn, "L4", f"stress {len(plan)} interleaved v127/v128/v129 txns x4 workers: no deadlock, only business refusals, allowed <= capacity",
               not dead and not bad and inv == "t", {"n": len(errs), "refused": sum(1 for e in errs if e[0]), "bad": bad[:3], "invariant": inv})
    except Exception as e:
        record(scn, "LX", "lock-order scenario completed without harness error", False, e)


def matrix():
    """Static writer matrix over every function body in the production fixture + captured bodies + bundle production SQL."""
    texts = [("fixture", open(os.path.join(FIXTURE, "production-fixture.sql"), encoding="utf-8").read()),
             ("live-v127", live(SIG127)[0]), ("tax@8ef1a1a6", v32_text())]
    for rel in FORWARD["production"] + ["cc1/07-v128-owner-lock.sql", "cc1/05-vault-ceremony-store.sql",
                                        "cc1/08-legal-consent-backend.sql"]:
        texts.append((rel, open(os.path.join(BUNDLE, *rel.split("/")), encoding="utf-8").read()))
    fn_re = re.compile(r"create\s+(?:or\s+replace\s+)?function\s+([a-z0-9_.\"]+)\s*\((.*?)\$([A-Za-z_0-9]*)\$(.*?)\$\3\$", re.I | re.S)
    tgt = {"assignments": r"(insert\s+into|update|delete\s+from)\s+public\.addon_mst_assignments",
           "vault_rows": r"(insert\s+into|update|delete\s+from)\s+public\.addon_mst_password_v118",
           "vault_private": r"(insert\s+into|update|delete\s+from)\s+autotax_private\.mst_vault_\w+"}
    rows = {}
    for lab, t in texts:
        for m in fn_re.finditer(t):
            name, body = m.group(1).replace('"', ''), m.group(4)
            low = body.lower()
            hit = {k: [x.start() for x in re.finditer(v, low)] for k, v in tgt.items()}
            if not any(hit.values()):
                continue
            locks = [(x.start(), x.group(1)) for x in re.finditer(r"advisory_xact_lock\((?:pg_catalog\.)?hashtextextended\(([^;]*?)\)\s*\)", low)]
            first = min(p for v in hit.values() for p in v)
            owner = [p for p, k in locks if re.fullmatch(r"\s*(u|v_user|target|p_user_id|p_user|v_owner)::text\s*,\s*0\s*", k)]
            rows[f"{name}@{lab}"] = {"writes": {k: len(v) for k, v in hit.items() if v}, "locks": [k.strip() for _, k in locks],
                          "owner_lock_before_first_write": bool(owner and min(owner) < first),
                          "calls_v115": "addon_set_allowed_msts_v115" in low}
    return rows


r = functional(55881)
if r:
    lock_order(r)
    r.stop()
mx = matrix()
json.dump(mx, open(os.path.join(OUT, "r5-admin-writer-matrix.json"), "w"), indent=1, sort_keys=True)
a127 = mx.get("public.autotax_admin_grant_selected_msts_v127@live-v127", {})
record("static", "W1", "v127 is a writer of addon_mst_assignments only (no Vault rows / autotax_private), owner lock before first write",
       a127.get("writes") == {"assignments": 1} and a127.get("owner_lock_before_first_write") is True, a127)
gaps = {k: v for k, v in mx.items() if "assignments" in v["writes"] and not v["owner_lock_before_first_write"]}
record("static", "W2", "INFO: addon_mst_assignments writers without a direct owner lock before their first write (see matrix)",
       True, sorted(gaps))
json.dump(results, open(os.path.join(OUT, "r5-admin-results.json"), "w"), indent=1)
n = sum(1 for x in results if x["status"] == "PASS")
print(f"TOTAL {n}/{len(results)} PASS")
log(f"TOTAL {n}/{len(results)} PASS")
