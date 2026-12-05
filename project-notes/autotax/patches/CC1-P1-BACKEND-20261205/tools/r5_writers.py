"""CC1 R5b: transitive all-writer audit with the EXACT live trigger bodies (A8 catalog e2df6c21 + grace-lock 2f1e1d3c).

Isolated PG17, synthetic data only. Replaces the fixture's stub trigger functions with the captured live bodies
(fingerprint-checked), replicates their live ACLs, and tests indirect writes through the lot triggers
(validity / combo companion / combo suspend / renewal) and the MST grace trigger (grace_lock), capacity + combo,
grace/claim lock order, admin revoke/restore, and valid account deletion cascades.

Labels:
  RAW-BODY   live bodies byte-loaded from A8 captures, md5 reproduced
  SRC-DDL    table shapes from tax staging baseline 20261115 (001/002/004/005/006) and hddv migrations
             20261127170000 / 20261128090000 / cloud-paid-entitlement.sql (columns kept nullable where noted)
  SRC-BODY   not live-captured: purge claim/fence/mark v2 (hddv migration 20261128090000) and
             addon_admin_adjust_package_lot_v32 (tax staging baseline batch_01) -> ADAPTED
  STUB       tendoo plan/entitlement tables and v211 side tables (no rows) -> ADAPTED

usage: r5_writers.py <pg_bin> <bundle_r5> <fixture_dir> <web_root> <out> <trigger_catalog_json> <grace_catalog_json>
                     <live_catalog_json(2ad13741)> <tax_root>
"""
import json
import os
import re
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TRIG_JSON, GRACE_JSON, LIVE_JSON, TAX = sys.argv[6:10]
sys.argv = sys.argv[:6]
src = open(os.path.join(HERE, "ceremony_tests.py"), encoding="utf-8").read()
exec(compile(src[:src.index("\ndef contract(")], "ceremony_tests.py", "exec"))
logf.close()
logf = open(os.path.join(OUT, "r5-writers.log"), "w", encoding="utf-8")
TRIG = json.load(open(TRIG_JSON, encoding="utf-8-sig"))["targets"]
GRACE = json.load(open(GRACE_JSON, encoding="utf-8-sig"))["targets"]
LIVE = json.load(open(LIVE_JSON, encoding="utf-8"))

ADM, CUST, OTH, NON = ("ad000000-0000-4000-8000-0000000000ad", "c0000000-0000-4000-8000-0000000000c1",
                       "c0000000-0000-4000-8000-0000000000c2", "c0000000-0000-4000-8000-0000000000c3")
M1, M2, M3, M9 = "0100000001", "0100000002", "0100000003", "0100000009"
EXPECT_V211 = "b16b8756"
CLAIM_WAITS = True  # live claim blocks on grace_lock; after CC1 P1 L3 fix it try-locks and skips
VAULT_RE = re.compile(r"^(public\.addon_mst_password_v118|autotax_private\.mst_vault_.*)$")

SRC_DDL = """
-- SRC-DDL: tax docs/security/staging-baseline-20261115 (001 tables, 002 keys, 004 defaults, 005 checks, 006 FKs)
alter table public.addon_orders add column if not exists user_id uuid references auth.users(id) on delete cascade,
 add column if not exists status text, add column if not exists qr_expires_at timestamptz,
 add column if not exists package_code text, add column if not exists package_quantity_snapshot integer,
 add column if not exists package_validity_days_snapshot integer, add column if not exists autotax_combo_invoice_qty_snapshot integer,
 add column if not exists autotax_combo_invoice_days_snapshot integer, add column if not exists mst_purchase_mode text,
 add column if not exists amount_vnd bigint default 0, add column if not exists created_at timestamptz default now();
alter table public.addon_package_catalog add column if not exists family text, add column if not exists quantity int,
 add column if not exists validity_days int, add column if not exists active boolean default true;
create table if not exists public.addon_package_revocations (lot_id uuid primary key, user_id uuid not null, order_id uuid,
 package_code text not null, lot_snapshot jsonb not null, revoked_at timestamptz not null, revoked_by uuid not null,
 revoke_reason text not null, restored_at timestamptz, restored_by uuid, restore_reason text);
create table if not exists public.autotax_combo_catalog_v118 (package_code text primary key references public.addon_package_catalog(code) on delete cascade,
 invoice_quantity integer not null check (invoice_quantity >= 1 and invoice_quantity <= 10000000),
 invoice_validity_days integer check (invoice_validity_days >= 1 and invoice_validity_days <= 3650),
 created_at timestamptz not null default now(), updated_at timestamptz not null default now());
create table if not exists public.autotax_combo_lot_links_v118 (primary_lot_id uuid primary key references public.addon_package_lots(id) on delete cascade,
 companion_lot_id uuid not null unique references public.addon_package_lots(id) on delete cascade,
 order_id uuid unique references public.addon_orders(id) on delete set null, created_at timestamptz not null default now());
create table if not exists public.autotax_combo_suspensions_v118 (primary_lot_id uuid primary key, companion_lot_id uuid not null,
 user_id uuid not null, package_code text not null, quantity integer not null, remaining integer not null, price_snapshot bigint not null,
 starts_at timestamptz not null, expires_at timestamptz, grant_kind text not null, suspended_at timestamptz not null default now(),
 restored_at timestamptz);
create table if not exists public.autotax_mst_renewal_allocations_v120 (id bigint generated always as identity primary key,
 order_id uuid not null references public.addon_orders(id) on delete cascade, user_id uuid not null references auth.users(id) on delete cascade,
 lot_id uuid references public.addon_package_lots(id) on delete set null, quantity integer not null check (quantity > 0),
 old_expiry timestamptz not null, new_expiry timestamptz not null, created_at timestamptz not null default now(),
 constraint renewal_positive_interval check (new_expiry > old_expiry));
-- SRC-DDL: hddv cloud-paid-entitlement.sql + supabase/migrations/20261127170000 (+ 20261128090000 claim columns)
create table if not exists autotax_cloud_private.paid_entitlements (user_id uuid not null references auth.users(id) on delete cascade,
 mst text not null check (mst ~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$'), expires_at timestamptz not null,
 version integer not null check (version > 0), active boolean not null default true, primary key (user_id, mst));
create table if not exists autotax_cloud_private.mst_grace (user_id uuid not null references auth.users(id) on delete cascade,
 mst text not null check (mst ~ '^([0-9]{10}|[0-9]{12}|[0-9]{13})$'), revoked_at timestamptz not null default now(),
 delete_at timestamptz not null, reason text not null check (reason in ('grant_revoked','profile_deleted')), purged_at timestamptz,
 primary key (user_id, mst));
alter table autotax_cloud_private.mst_grace add column if not exists claim_id uuid, add column if not exists claimed_at timestamptz,
 add column if not exists fenced_at timestamptz;
alter table autotax_cloud_private.mst_grace enable row level security;
alter table autotax_cloud_private.paid_entitlements enable row level security;
revoke all on autotax_cloud_private.mst_grace, autotax_cloud_private.paid_entitlements from public, anon, authenticated;
-- STUB (shape from v127 body; not captured)
create table if not exists public.addon_admins(user_id uuid primary key references auth.users(id) on delete cascade);
create table if not exists public.autotax_tendoo_plans_v125(code text primary key, active boolean, validity_days int);
create table if not exists public.autotax_tendoo_entitlements_v125(id uuid primary key default gen_random_uuid(),
 user_id uuid not null references auth.users(id) on delete cascade, mst text not null, package_code text not null,
 starts_at timestamptz not null, ends_at timestamptz not null, status text not null, issued_by text, paid_order_id uuid);
"""

SEED = f"""
insert into public.addon_package_catalog(code,family,quantity,validity_days,active) values
 ('MST1','mst',1,365,true),('MST3','mst',3,365,true),('T100','invoice',100,null,true),('COMBO1','mst',1,365,true),
 ('MSTDUR','mst',1,365,true)
 on conflict (code) do update set family=excluded.family,quantity=excluded.quantity,validity_days=excluded.validity_days,active=excluded.active;
insert into public.autotax_combo_catalog_v118(package_code,invoice_quantity,invoice_validity_days) values ('COMBO1',50,30)
 on conflict do nothing;
insert into public.autotax_tendoo_plans_v125 values ('TENDOO365',true,365) on conflict do nothing;
insert into auth.users(id,email) values ('{ADM}','adm@example.invalid'),('{CUST}','cust@example.invalid'),
 ('{OTH}','oth@example.invalid'),('{NON}','non@example.invalid') on conflict do nothing;
insert into public.addon_admins values ('{ADM}') on conflict do nothing;
"""

PROBE = f"""
create schema cc1_probe;
create table cc1_probe.w(seq bigserial, tbl text, op text);
create function cc1_probe.log() returns trigger language plpgsql security definer set search_path='' as $p$
begin insert into cc1_probe.w(tbl,op) values (tg_table_schema||'.'||tg_table_name, tg_op); return null; end $p$;
do $p$ declare r record; begin
 for r in select c.oid::regclass t from pg_class c join pg_namespace n on n.oid=c.relnamespace
  where c.relkind in ('r','p') and n.nspname in ('public','auth','autotax_private','autotax_cloud_private','storage') loop
  execute format('create trigger zzz_cc1_probe after insert or update or delete on %s for each row execute function cc1_probe.log()', r.t);
 end loop; end $p$;
-- reset runs with triggers/FK actions off (replica) so instrumentation never fires the triggers under test
create function cc1_probe.reset() returns void language plpgsql set session_replication_role='replica' as $r$
begin
 delete from public.autotax_combo_lot_links_v118; delete from public.autotax_combo_suspensions_v118;
 delete from public.autotax_mst_renewal_allocations_v120; delete from public.addon_package_revocations;
 delete from autotax_cloud_private.mst_grace; delete from autotax_cloud_private.paid_entitlements;
 delete from public.addon_package_lots; delete from public.addon_orders; delete from public.addon_audit_logs;
 delete from public.autotax_tendoo_entitlements_v125;
 if to_regclass('public.autotax_mst_consent_v128') is not null then execute 'delete from public.autotax_mst_consent_v128'; end if;
 delete from public.addon_mst_assignments where user_id in ('{CUST}','{OTH}');
 insert into public.addon_mst_assignments(user_id,mst,mst_allowed) values ('{CUST}','{M1}',false),('{CUST}','{M2}',false),
  ('{CUST}','{M3}',false),('{OTH}','{M9}',false);
 insert into autotax_cloud_private.paid_entitlements(user_id,mst,expires_at,version) values
  ('{CUST}','{M1}',now()+interval '365 days',1),('{OTH}','{M9}',now()+interval '365 days',1);
 delete from cc1_probe.w;
end $r$;
select cc1_probe.reset();
"""


def routine_sig(c, schema, name):
    return c.must(f"""select p.oid::regprocedure::text from pg_proc p join pg_namespace n on n.oid=p.pronamespace
 where n.nspname='{schema}' and p.proname='{name}';""").splitlines()[-1]


def apply_acl(c, schema, name, acl):
    sig = routine_sig(c, schema, name)
    stmts = [f"revoke all on function {sig} from public, anon, authenticated, service_role;"]
    if acl is None:
        stmts.append(f"grant execute on function {sig} to public;")
    else:
        for ent in acl.strip("{}").split(","):
            role = ent.split("=")[0]
            if role and role != "postgres":
                stmts.append(f"grant execute on function {sig} to {role};")
    c.must("\n".join(stmts))
    return sig


def src_claim():
    t = open(os.path.join(WEB, "supabase", "migrations", "20261128090000_autotax_cloud_purge_claim_v2.sql"), encoding="utf-8").read()
    return t[t.index("-- Claim due rows"):t.index("-- v1 read-only list")]


def src_adjust():
    t = open(os.path.join(TAX, "docs", "security", "staging-baseline-20261115",
                          "20261115073603_autotax_staging_003_functions_batch_01.sql"), encoding="utf-8").read()
    m = re.search(r"CREATE OR REPLACE FUNCTION public\.addon_admin_adjust_package_lot_v32\(.*?\nend \$function\$;", t, re.S)
    return m.group(0)


def build(c, target):
    subprocess.run(c.argv("postgres") + ["-c", "create database t;"], check=True, capture_output=True)
    c.file(os.path.join(os.path.abspath(FIXTURE), f"{target}-fixture.sql"))
    for rel in FORWARD[target] + (["cc1/07-v128-owner-lock.sql"] if target == "production" else []):
        c.file(rel)
    c.must(SRC_DDL)
    c.file(os.path.join(HERE, "repro-v211-stubs.sql"))
    fps = {}
    if True:  # addon_is_admin captured on both targets (2ad13741, same md5)
        row = next(r for r in LIVE[target] if r["sig"] == "public.addon_is_admin()")
        c.must(row["source"].rstrip("\n") + ";")
        fps["public.addon_is_admin"] = (c.must("select md5(pg_get_functiondef('public.addon_is_admin()'::regprocedure));").splitlines()[-1], row["fingerprint"])
    acl = {}
    for r in TRIG[target]["routines"]:
        c.must(r["definition"].rstrip("\n") + ";")
        sig = apply_acl(c, r["schema"], r["name"], r["acl"])
        fps[f"{r['schema']}.{r['name']}"] = (c.must(f"select md5(pg_get_functiondef('{sig}'::regprocedure));").splitlines()[-1], r["md5"])
        acl[sig] = r
    for r in GRACE[target]["rows"]:
        if r["name"] == "grace_lock":
            c.must(r["body"].rstrip("\n") + ";")
            sig = apply_acl(c, r["schema"], r["name"], r["acl"])
            fps["autotax_cloud_private.grace_lock"] = (c.must(f"select md5(pg_get_functiondef('{sig}'::regprocedure));").splitlines()[-1], r["md5"])
            acl[sig] = r
    c.must(src_claim())
    c.must(src_adjust() + "\nrevoke all on function public.addon_admin_adjust_package_lot_v32(uuid,text,text) from public, anon;"
           "\ngrant execute on function public.addon_admin_adjust_package_lot_v32(uuid,text,text) to authenticated, service_role;")
    c.must(SEED)
    c.must(PROBE)
    return fps, acl


def as_(c, actor, expr, role="authenticated"):
    claims = "" if actor is None else f"set request.jwt.claims='{{\"sub\":\"{actor}\"}}';"
    return c.sql(f"{claims} set role {role}; select {expr};")


def v127(c, pkg, msts, actor=ADM, user=CUST):
    arr = "array[" + ",".join(f"'{m}'" for m in msts) + "]::text[]"
    return as_(c, actor, f"public.autotax_admin_grant_selected_msts_v127('{user}','{pkg}',{arr})")


def js(c, sql):
    return json.loads(c.must(sql).splitlines()[-1])


def state(c, user=CUST):
    return js(c, f"""select json_build_object(
 'lots',(select coalesce(json_agg(json_build_object('id',id,'code',package_code,'family',family,'kind',grant_kind,'q',quantity,'rem',remaining,
   'days',round(extract(epoch from (expires_at-starts_at))/86400),'exp',expires_at,'order',order_id) order by family desc, created_at),'[]')
   from public.addon_package_lots where user_id='{user}'),
 'links',(select count(*) from public.autotax_combo_lot_links_v118),
 'susp',(select coalesce(json_agg(json_build_object('primary',primary_lot_id,'restored',restored_at is not null)),'[]') from public.autotax_combo_suspensions_v118),
 'alloc',(select count(*) from public.autotax_mst_renewal_allocations_v120),
 'grace',(select coalesce(json_agg(json_build_object('mst',mst,'reason',reason,'claimed',claim_id is not null) order by mst),'[]') from autotax_cloud_private.mst_grace),
 'audit',(select coalesce(json_agg(action order by id),'[]') from public.addon_audit_logs),
 'allowed',(select coalesce(json_agg(mst order by mst),'[]') from public.addon_mst_assignments where user_id='{user}' and mst_allowed),
 'writes',(select coalesce(json_agg(distinct tbl||':'||op),'[]') from cc1_probe.w));""")


def reset(c):
    c.must("select cc1_probe.reset();")


def clear_w(c):
    c.must("delete from cc1_probe.w;")


def run_bg(c, script):
    p = subprocess.Popen(c.argv(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    t0 = time.time()
    box = {}

    def go():
        o, e = p.communicate(script, timeout=90)
        box.update(code=p.returncode, out=(o + e).strip(), dt=time.time() - t0)
    th = threading.Thread(target=go)
    th.start()
    return th, box


def residual(c, uid):
    cols = c.must("""select table_schema||'|'||table_name||'|'||column_name from information_schema.columns
 where data_type='uuid' and table_schema in ('public','auth','autotax_private','autotax_cloud_private','storage')
 and table_name in (select table_name from information_schema.tables where table_type='BASE TABLE');""").splitlines()
    parts = [f"select '{s}.{t}.{col}' q where exists(select 1 from {s}.{t} where {col}='{uid}')"
             for s, t, col in (x.split("|") for x in cols if x.count("|") == 2)]
    out = c.must("select coalesce(string_agg(q, ','), '') from (" + " union all ".join(parts) + ") z;").splitlines()
    return [x for x in (out[-1] if out else "").split(",") if x]


CLAIMS = lambda u: f"set request.jwt.claims='{{\"sub\":\"{u}\"}}'; set role authenticated;"


def common(c, scn, target, fps, acl):
    """Fingerprints, ACL replication, revoke/restore through the lot triggers, account deletion cascades."""
    for k, (got, want) in sorted(fps.items()):
        record(scn, f"T0-{k}", f"[RAW-BODY] {k} loaded from A8 capture reproduces live md5 {want[:8]}", got == want, f"got {got}")
    trg = js(c, """select json_agg(json_build_object('name',t.tgname,'def',pg_get_triggerdef(t.oid),'en',t.tgenabled))
 from pg_trigger t where not t.tgisinternal and t.tgname not like 'zzz_cc1_probe%' and t.tgname in
 ('autotax_cloud_mst_grace','autotax_apply_package_validity_v118','autotax_combo_companion_lot_v118',
  'autotax_combo_suspend_companion_v118','zz_autotax_allocate_mst_renewal_v120');""")
    have = {t["name"]: (t["def"], t["en"]) for t in trg}
    want = {t["name"]: (t["definition"], t["enabled"]) for t in TRIG[target]["triggers"]}
    record(scn, "T0-triggers", "[RAW-BODY] all 5 live trigger definitions + enabled state reproduced exactly on the fixture",
           have == want, {k: (have.get(k) == v) for k, v in want.items()})
    eff = {}
    for sig, r in acl.items():
        got = js(c, f"""select json_build_object('anon',has_function_privilege('anon','{sig}','EXECUTE'),
 'authenticated',has_function_privilege('authenticated','{sig}','EXECUTE'),'service_role',has_function_privilege('service_role','{sig}','EXECUTE'));""")
        exp = {"anon": r["anon_execute"], "authenticated": r["authenticated_execute"]}
        if "service_role_execute" in r:
            exp["service_role"] = r["service_role_execute"]
        eff[sig] = got == {**got, **exp}
    record(scn, "T1a", "[RAW-BODY] effective EXECUTE for anon/authenticated/service_role equals the live catalog for every captured routine",
           all(eff.values()), eff)
    code, out = as_(c, CUST, f"autotax_cloud_private.grace_lock('{CUST}','{M1}')")
    record(scn, "T1b", "authenticated cannot call autotax_cloud_private.grace_lock (live ACL postgres-only)",
           code and "permission denied" in out, out[-160:])
    code, out = as_(c, None, "autotax_cloud_private.track_mst_grace()", "anon")
    record(scn, "T1c", "anon: track_mst_grace not reachable (no USAGE on autotax_cloud_private) despite default EXECUTE",
           code and "permission denied for schema" in out, out[-160:])
    code, out = as_(c, CUST, "autotax_cloud_private.track_mst_grace()")
    record(scn, "T1d", "authenticated has schema USAGE + default EXECUTE but track_mst_grace is trigger-only (not RPC-callable)",
           code and "trigger functions can only be called as triggers" in out, out[-160:])
    bad = []
    for fn in ("autotax_apply_package_validity_v118", "autotax_combo_companion_lot_v118", "autotax_combo_suspend_companion_v118",
               "autotax_allocate_mst_renewal_v120"):
        for role, actor in (("anon", None), ("authenticated", CUST)):
            code, out = as_(c, actor, f"public.{fn}()", role)
            if not (code and "permission denied" in out):
                bad.append((fn, role, out[-80:]))
    record(scn, "T1e", "lot trigger functions: anon and authenticated get permission denied (live ACL postgres/service_role)", not bad, bad)
    for fn, args in (("autotax_cloud_claim_purges_v2", "10"), ("autotax_cloud_fence_purge_v2", f"'{CUST}','{M1}',gen_random_uuid()"),
                     ("autotax_cloud_mark_purged_v2", f"'{CUST}','{M1}',gen_random_uuid()")):
        res = [as_(c, a, f"public.{fn}({args})", r)[0] != 0 for r, a in (("anon", None), ("authenticated", CUST))]
        record(scn, f"T1f-{fn}", f"[SRC-BODY] {fn}: anon/authenticated refused, service_role only", all(res), res)

    # R: admin revoke/restore through the real lot triggers (adjust v32 = SRC-BODY)
    reset(c)
    c.must(f"""insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,expires_at,grant_kind)
 values ('{CUST}','COMBO1','mst',1,1,0,now(),null,'gift');""")
    s0 = state(c)
    prim = next(l for l in s0["lots"] if l["family"] == "mst")
    comp = next(l for l in s0["lots"] if l["family"] == "invoice")
    record(scn, "R0", "[RAW-BODY] COMBO1 lot insert: validity trigger sets 365 d, companion trigger adds invoice lot (50, 30 d, same grant_kind) + link",
           prim["days"] == 365 and comp["q"] == 50 and comp["days"] == 30 and comp["kind"] == "gift" and s0["links"] == 1, s0)
    clear_w(c)
    code, out = as_(c, ADM, f"public.addon_admin_adjust_package_lot_v32('{prim['id']}','revoke','cc1 r5 revoke test')")
    s1 = state(c)
    comp1 = next((l for l in s1["lots"] if l["family"] == "invoice"), {})
    record(scn, "R1", "[SRC-BODY] admin revoke of a combo primary: revocation row, primary deleted, link cascaded, companion suspended (rem 0, expired), suspension row",
           code == 0 and not any(l["family"] == "mst" for l in s1["lots"]) and s1["links"] == 0 and comp1.get("rem") == 0
           and len(s1["susp"]) == 1 and not s1["susp"][0]["restored"], {"out": out[-160:], **s1})
    clear_w(c)
    code, out = as_(c, ADM, f"public.addon_admin_adjust_package_lot_v32('{prim['id']}','restore','cc1 r5 restore test')")
    s2 = state(c)
    p2 = next((l for l in s2["lots"] if l["family"] == "mst"), {})
    c2 = next((l for l in s2["lots"] if l["family"] == "invoice"), {})
    record(scn, "R2", "[SRC-BODY] restore: same primary id + original expiry (validity skip), companion remaining/expiry restored, link recreated, suspension marked restored",
           code == 0 and p2.get("id") == prim["id"] and p2.get("exp") == prim["exp"] and c2.get("rem") == 50 and c2.get("exp") == comp["exp"]
           and s2["links"] == 1 and s2["susp"] and s2["susp"][0]["restored"], {"out": out[-160:], **s2})
    # R3 paid duration renewal lot revoke + restore must not renew twice
    reset(c)
    c.must(f"""insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,expires_at,grant_kind)
 values ('{CUST}','MST1','mst',1,1,100,now()-interval '1 day',now()+interval '100 days','paid');
insert into public.addon_orders(id,user_id,status,package_code,package_validity_days_snapshot,mst_purchase_mode)
 values ('0d000000-0000-4000-8000-0000000000d1','{CUST}','paid','MSTDUR',365,'duration');
update public.addon_package_catalog set quantity=2 where code='MSTDUR';
insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind,order_id)
 values ('{CUST}','MSTDUR','mst',2,2,200,now(),'paid','0d000000-0000-4000-8000-0000000000d1');""")
    s0 = state(c)
    base = min((l for l in s0["lots"]), key=lambda l: l["exp"] if l["order"] is None else "z")
    rem = next((l for l in s0["lots"] if l["order"]), None)
    record(scn, "R3a", "[RAW-BODY] paid duration order (qty 2): renewal trigger extends the existing lot by 365 d (1 allocation) and inserts the 1-unit remainder",
           s0["alloc"] == 1 and rem is not None and rem["q"] == 1 and len(s0["lots"]) == 2, s0)
    if rem:
        exp_before = base["exp"]
        clear_w(c)
        o1 = as_(c, ADM, f"public.addon_admin_adjust_package_lot_v32('{rem['id']}','revoke','cc1 r5 revoke duration')")
        o2 = as_(c, ADM, f"public.addon_admin_adjust_package_lot_v32('{rem['id']}','restore','cc1 r5 restore duration')")
        s3 = state(c)
        b3 = next((l for l in s3["lots"] if l["id"] == base["id"]), {})
        back = next((l for l in s3["lots"] if l["id"] == rem["id"]), None)
        record(scn, "R3b", "revoke + restore of the paid duration remainder lot restores that lot and does NOT renew again (allocations stay 1, base expiry unchanged)",
               o1[0] == 0 and o2[0] == 0 and back is not None and s3["alloc"] == 1 and b3.get("exp") == exp_before,
               {"revoke": o1[1][-120:], "restore": o2[1][-160:], "base_expiry_before": exp_before, "base_expiry_after": b3.get("exp"),
                "restored_lot_present": back is not None, **{k: s3[k] for k in ("alloc", "lots", "writes")}})
    c.must("update public.addon_package_catalog set quantity=1 where code='MSTDUR';")

    # S: valid account deletion through the real grace + combo triggers (v211 body is the EXACT fixture capture)
    v211 = c.must("select md5(pg_get_functiondef('public.autotax_admin_hard_delete_v211(uuid,uuid,text,text,boolean)'::regprocedure));").splitlines()[-1]
    record(scn, "S0", f"v211 hard delete md5 is the expected {EXPECT_V211[:8]} (live capture b16b8756 unless patched)", v211.startswith(EXPECT_V211), v211)
    lots_plain = "('{u}','MST1','mst',1,1,0,now(),'gift')"
    lots_combo = "('{u}','COMBO1','mst',1,1,0,now(),'gift')"
    cases = [
        ("S1a", "v211", CUST, "cust@example.invalid", [M1, M2], True, [lots_plain], True,
         "v211 of an enrolled Cloud user with allowed MSTs + plain MST lot + pending grace row (no combo)"),
        ("S1b", "v211", CUST, "cust@example.invalid", [], False, [lots_combo], False,
         "v211 of a user owning one combo MST lot (companion + link), nothing else"),
        ("S1c", "v211", CUST, "cust@example.invalid", [M1, M2], True, [lots_combo, lots_plain], True,
         "v211 of an enrolled user with allowed MSTs + combo lot + plain lot + pending grace"),
        ("S2a", "auth", OTH, "oth@example.invalid", [M9], True, [lots_plain], False,
         "plain auth.users delete (Auth admin path) of an enrolled user with an allowed MST + plain lot"),
        ("S2b", "auth", OTH, "oth@example.invalid", [M9], True, [lots_combo], False,
         "plain auth.users delete of an enrolled user with an allowed MST + combo lot"),
    ]
    for cid, via, uid, email, allowed, enrolled, lots, grace, desc in cases:
        reset(c)
        if not enrolled:
            c.must(f"delete from autotax_cloud_private.paid_entitlements where user_id='{uid}';")
        if allowed:
            c.must("update public.addon_mst_assignments set mst_allowed=true where user_id='%s' and mst in (%s);"
                   % (uid, ",".join(f"'{m}'" for m in allowed)))
        c.must("insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind) values "
               + ",".join(l.format(u=uid) for l in lots) + ";")
        if grace:
            c.must(f"insert into autotax_cloud_private.mst_grace(user_id,mst,delete_at,reason) values ('{uid}','{M3}',now()+interval '3 days','grant_revoked');")
        clear_w(c)
        if via == "v211":
            code, out = c.sql(f"set role service_role; select public.autotax_admin_hard_delete_v211('{ADM}','{uid}','{email}','XOA VINH VIEN:{email}',true);")
        else:
            code, out = c.sql(f"delete from auth.users where id='{uid}';")
        left = residual(c, uid)
        gone = c.must(f"select count(*) from auth.users where id='{uid}';").splitlines()[-1]
        record(scn, cid, f"{desc}: deletion completes and no row with the user id remains",
               code == 0 and gone == "0" and not left, {"out": out[-420:], "residual": left})
        c.must(f"insert into auth.users(id,email) values ('{uid}','{email}') on conflict do nothing;")
    reset(c)


def admin_grace(c, scn):
    """v127 through the real triggers (production only: v127 is absent on staging)."""
    reset(c)
    code, out = v127(c, "MST1", [M1])
    s = state(c)
    record(scn, "W1", "[RAW-BODY] v127 MST1: validity trigger keeps 365 d, no renewal/combo side writes; write-set {lots INSERT, audit INSERT, assignments UPDATE}",
           code == 0 and s["lots"][0]["days"] == 365 and s["alloc"] == 0 and s["links"] == 0
           and set(s["writes"]) == {"public.addon_package_lots:INSERT", "public.addon_audit_logs:INSERT", "public.addon_mst_assignments:UPDATE"}, s)
    reset(c)
    code, out = v127(c, "COMBO1", [M1])
    s = state(c)
    fam = sorted(l["family"] for l in s["lots"])
    record(scn, "W2", "[RAW-BODY] v127 COMBO1: indirect companion invoice lot (gift, 50, 30 d) + link via trigger; capacity counts mst only; write-set adds links INSERT",
           code == 0 and fam == ["invoice", "mst"] and s["links"] == 1 and s["allowed"] == [M1]
           and set(s["writes"]) == {"public.addon_package_lots:INSERT", "public.addon_audit_logs:INSERT", "public.addon_mst_assignments:UPDATE",
                                    "public.autotax_combo_lot_links_v118:INSERT"}, s)
    reset(c)
    c.must(f"update public.addon_mst_assignments set mst_allowed=true where user_id='{CUST}' and mst in ('{M1}','{M2}'); delete from cc1_probe.w;")
    code, out = v127(c, "COMBO1", [M3])
    s = state(c)
    record(scn, "W3", "capacity overflow on a combo grant rolls back primary + trigger-created companion + link + audit atomically",
           code and "mst_capacity_reached" in out and not s["lots"] and s["links"] == 0 and not s["audit"], {"out": out[-120:], **s})
    reset(c)
    c.must(f"""insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind)
 values ('{CUST}','MST1','mst',1,1,0,now(),'gift'); update public.addon_mst_assignments set mst_allowed=true where user_id='{CUST}' and mst='{M1}';
 delete from cc1_probe.w;""")
    c1 = as_(c, CUST, f"public.autotax_mst_permission_set_v129('{M1}',false)")
    sa = state(c)
    c2 = v127(c, "MST1", [M1])
    sb = state(c)
    consent = c.must(f"select coalesce((select choice::text from public.autotax_mst_consent_v128 where user_id='{CUST}' and mst='{M1}'),'none');").splitlines()[-1]
    record(scn, "W4", "OBSERVATION (OBS-1b): owner v129 refusal schedules Cloud deletion (mst_grace grant_revoked); admin v127 re-grant silently deletes that schedule while consent stays false",
           c1[0] == 0 and c2[0] == 0 and [g["reason"] for g in sa["grace"]] == ["grant_revoked"] and not sb["grace"] and consent == "false"
           and sb["allowed"] == [M1], {"after_owner_refusal": sa["grace"], "after_admin": sb["grace"], "consent": consent})
    c.must(f"update public.addon_mst_assignments set mst_allowed=false where user_id='{CUST}' and mst='{M1}';"
           f"update autotax_cloud_private.mst_grace set delete_at=now()-interval '1 minute';")
    claim = c.must("set role service_role; select count(*) from public.autotax_cloud_claim_purges_v2(10);").splitlines()[-1]
    c3 = v127(c, "MST1", [M1])
    sc = state(c)
    record(scn, "W5", "after the purge claim (due), an admin re-grant no longer cancels deletion (claimed row kept, v2 race rule); MST allowed again",
           claim == "1" and c3[0] == 0 and sc["grace"] == [{"mst": M1, "reason": "grant_revoked", "claimed": True}] and sc["allowed"] == [M1],
           {"claimed": claim, "grace": sc["grace"], "allowed": sc["allowed"]})
    reset(c)


def locks(c, scn):
    def setup_grace(order):
        reset(c)
        c.must(f"""insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind)
 values ('{CUST}','MST3','mst',3,3,0,now(),'gift');
insert into autotax_cloud_private.mst_grace(user_id,mst,revoked_at,delete_at,reason) values
 ('{CUST}','{order[0]}',now()-interval '9 days',now()-interval '2 days','grant_revoked'),
 ('{CUST}','{order[1]}',now()-interval '9 days',now()-interval '1 day','grant_revoked');""")
    # L1/L2 single MST, both orders
    setup_grace([M1, M2])
    t1, b1 = run_bg(c, f"begin; {CLAIMS(ADM)} select public.autotax_admin_grant_selected_msts_v127('{CUST}','MST1',array['{M1}']); select pg_sleep(2); commit;")
    time.sleep(0.7)
    t2, b2 = run_bg(c, "begin; set role service_role; select count(*) from public.autotax_cloud_claim_purges_v2(10); commit;")
    t1.join(); t2.join()
    s = state(c)
    record(scn, "L1", "v127 re-grant holds owner + grace(M1); purge claim waits on grace(M1) then skips the re-granted MST (only M2 claimed); no deadlock",
           b1["code"] == 0 and b2["code"] == 0 and ((b2["dt"] > 1.0) if CLAIM_WAITS else (b2["dt"] < 1.0)) and [g["mst"] for g in s["grace"]] == [M2] and s["grace"][0]["claimed"],
           {"claim_dt": round(b2["dt"], 2), "grace": s["grace"], "o2": b2["out"][-120:]})
    setup_grace([M1, M2])
    t2, b2 = run_bg(c, "begin; set role service_role; select count(*) from public.autotax_cloud_claim_purges_v2(10); select pg_sleep(2); commit;")
    time.sleep(0.7)
    t1, b1 = run_bg(c, f"begin; {CLAIMS(ADM)} select public.autotax_admin_grant_selected_msts_v127('{CUST}','MST1',array['{M1}']); commit;")
    t1.join(); t2.join()
    s = state(c)
    record(scn, "L2", "claim first then v127 re-grant on M1: grant waits on grace(M1), commits, claimed rows are kept (deletion proceeds by v2 rule); no deadlock",
           b1["code"] == 0 and b2["code"] == 0 and b1["dt"] > 1.0 and all(g["claimed"] for g in s["grace"]) and len(s["grace"]) == 2 and M1 in s["allowed"],
           {"grant_dt": round(b1["dt"], 2), "grace": s["grace"], "allowed": s["allowed"]})
    # L3 multi-MST grant vs claim in opposite order (timing pinned by pre-taking the claim's first grace lock)
    dl = []
    for first, second in ((M2, M1), (M1, M2)):
        setup_grace([first, second])
        pin = f"select autotax_cloud_private.grace_lock('{CUST}','{first}');"
        t2, b2 = run_bg(c, f"begin; {pin} select pg_sleep(1.5); set role service_role; select count(*) from public.autotax_cloud_claim_purges_v2(10); commit;")
        time.sleep(0.5)
        t1, b1 = run_bg(c, f"begin; {CLAIMS(ADM)} select public.autotax_admin_grant_selected_msts_v127('{CUST}','MST3',array['{M1}','{M2}']); commit;")
        t1.join(); t2.join()
        dl.append({"claim_first_lock": first, "grant": (b1["code"], b1["out"][-200:]), "claim": (b2["code"], b2["out"][-200:]),
                   "deadlock": "deadlock detected" in b1["out"] + b2["out"]})
    record(scn, "L3", "[ADAPTED timing pin] v127 multi-MST re-grant (grace locks in row order) vs purge claim (grace locks in delete_at order): no deadlock in either order",
           not any(d["deadlock"] for d in dl), dl)
    # L4 admin revoke (774219 -> owner) vs v127 (owner): serialised, no deadlock
    reset(c)
    c.must(f"""insert into public.addon_package_lots(id,user_id,package_code,family,quantity,remaining,price_snapshot,starts_at,grant_kind)
 values ('1a000000-0000-4000-8000-0000000000a1','{CUST}','MST1','mst',1,1,0,now(),'gift');""")
    t1, b1 = run_bg(c, f"begin; {CLAIMS(ADM)} select public.addon_admin_adjust_package_lot_v32('1a000000-0000-4000-8000-0000000000a1','revoke','cc1 lock test'); select pg_sleep(2); commit;")
    time.sleep(0.6)
    t2, b2 = run_bg(c, f"begin; {CLAIMS(ADM)} select public.autotax_admin_grant_selected_msts_v127('{CUST}','MST1',array['{M1}']); commit;")
    t1.join(); t2.join()
    record(scn, "L4", "[SRC-BODY] admin revoke (lock 774219 then owner) vs v127 (owner): v127 waits, both commit, no deadlock",
           b1["code"] == 0 and b2["code"] == 0 and b2["dt"] > 1.0, {"grant_dt": round(b2["dt"], 2), "o1": b1["out"][-120:], "o2": b2["out"][-120:]})
    reset(c)


def vault_guard(c, scn):
    w = js(c, "select coalesce(json_agg(distinct tbl),'[]') from cc1_probe.w;")
    record(scn, "V1", "no Vault table written in the final probe window", not [x for x in w if VAULT_RE.match(x)], w)


for target, port in (("production", 55891), ("staging", 55893)):
    scn = f"{target}-r5-writers"
    c = C(scn, port)
    try:
        fps, acl = build(c, target)
        if target == "staging":
            record(scn, "T0-v127-absent", "staging: v127 absent (matches A8 catalog)",
                   c.must("select to_regprocedure('public.autotax_admin_grant_selected_msts_v127(uuid,text,text[])') is null;").splitlines()[-1] == "t", "")
        common(c, scn, target, fps, acl)
        if target == "production":
            admin_grace(c, scn)
            locks(c, scn)
        vault_guard(c, scn)
    except Exception as e:
        record(scn, "X", "scenario completed without harness error", False, str(e)[-900:])
    finally:
        c.stop()

json.dump(results, open(os.path.join(OUT, "r5-writers-results.json"), "w"), indent=1)
n = sum(1 for x in results if x["status"] == "PASS")
print(f"TOTAL {n}/{len(results)} PASS")
log(f"TOTAL {n}/{len(results)} PASS")
