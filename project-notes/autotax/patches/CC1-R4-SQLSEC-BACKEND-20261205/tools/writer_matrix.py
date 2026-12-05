"""CC1 all-writer audit (dynamic part): effective write surface after the CC1 candidate FORWARD on PG17.

For each target: catalog-faithful fixture + FORWARD (incl. cc1/04), then read-only catalog queries:
table privileges per role/op, triggers (incl. TRUNCATE), write policies, and SECURITY DEFINER routines whose
body writes a vault table together with which API roles can execute them.

usage: writer_matrix.py <pg_bin> <bundle_dir> <fixture_dir> <out_dir>
"""
import os
import shutil
import subprocess
import sys

PG_BIN, BUNDLE, FIXTURE, OUT = sys.argv[1:5]
for k in list(os.environ):
    if k.startswith("PG"):
        del os.environ[k]
os.makedirs(OUT, exist_ok=True)
FORWARD = {
    "production": ["production/02-v2-and-fence-atomic.sql", "production/03-broker-acl-review.sql",
                   "trial/production/forward.sql", "cc1/04-truncate-epoch-guard.sql"],
    "staging": ["staging/01-v129.sql", "upstream/20261203190000_autotax_vault_v2_writer_fence.sql",
                "staging/03-broker-acl-review.sql", "trial/staging/forward.sql", "cc1/04-truncate-epoch-guard.sql"],
}
TABLES = "array['public.addon_mst_password_v118','public.autotax_tendoo_identity_v1','public.addon_profiles'," \
         "'public.addon_mst_assignments','public.autotax_mst_consent_v128','public.addon_usage_modes'," \
         "'public.addon_package_lots','autotax_private.mst_vault_writer_fence_v1'," \
         "'autotax_private.mst_vault_envelopes_v1','autotax_private.mst_vault_challenges_v1']"
ROLES = "array['anon','authenticated','service_role','autotax_vault_broker','authenticator']"
Q = {
    "privileges": f"""select t, r, string_agg(op, ',' order by op) from unnest({TABLES}) t cross join unnest({ROLES}) r
 cross join unnest(array['INSERT','UPDATE','DELETE','TRUNCATE']) op
 where to_regclass(t) is not null and exists(select 1 from pg_roles where rolname=r)
   and has_table_privilege(r, t, op) group by 1,2 order by 1,2;""",
    "column_update": f"""select t, r, string_agg(a.attname, ',' order by a.attname) from unnest({TABLES}) t
 cross join unnest({ROLES}) r join pg_attribute a on a.attrelid = to_regclass(t) and a.attnum > 0 and not a.attisdropped
 where exists(select 1 from pg_roles where rolname=r) and not has_table_privilege(r, t, 'UPDATE')
   and has_column_privilege(r, t, a.attname, 'UPDATE') group by 1,2 order by 1,2;""",
    "triggers": f"""select tgrelid::regclass, tgname, tgenabled,
 concat_ws('/', case when tgtype & 4 > 0 then 'INSERT' end, case when tgtype & 8 > 0 then 'DELETE' end,
   case when tgtype & 16 > 0 then 'UPDATE' end, case when tgtype & 32 > 0 then 'TRUNCATE' end),
 case when tgtype & 1 > 0 then 'ROW' else 'STATEMENT' end, tgfoid::regproc
 from pg_trigger where not tgisinternal and tgrelid in (select to_regclass(t) from unnest({TABLES}) t) order by 1,2;""",
    "write_policies": f"""select schemaname||'.'||tablename, policyname, cmd, roles::text, coalesce(with_check, qual)
 from pg_policies where (schemaname||'.'||tablename) = any({TABLES}) and cmd <> 'SELECT' order by 1,2;""",
    "definer_writers": """select p.oid::regprocedure,
 (select string_agg(r, ',' order by r) from unnest(array['anon','authenticated','service_role','autotax_vault_broker']) r
   where exists(select 1 from pg_roles where rolname=r) and has_function_privilege(r, p.oid, 'execute')),
 (select string_agg(distinct lower(m[2]), ',') from regexp_matches(p.prosrc,
   '(insert[[:space:]]+into|update|delete[[:space:]]+from|truncate)[[:space:]]+(?:public[.]|autotax_private[.])?(addon_mst_password_v118|autotax_tendoo_identity_v1|addon_profiles|addon_mst_assignments|autotax_mst_consent_v128|addon_usage_modes|addon_package_lots|mst_vault_writer_fence_v1|mst_vault_envelopes_v1|mst_vault_challenges_v1|users)', 'gi') m)
 from pg_proc p join pg_namespace n on n.oid = p.pronamespace
 where n.nspname in ('public','autotax_private') and p.prosecdef and p.prokind = 'f'
   and p.prosrc ~* '(insert[[:space:]]+into|update|delete[[:space:]]+from|truncate)[[:space:]]+(public[.]|autotax_private[.]|auth[.])?(addon_mst_password_v118|autotax_tendoo_identity_v1|addon_profiles|addon_mst_assignments|autotax_mst_consent_v128|addon_usage_modes|addon_package_lots|mst_vault_writer_fence_v1|mst_vault_envelopes_v1|mst_vault_challenges_v1|users)'
 order by 1;""",
    "fk_cascade_from_auth_users": """select conrelid::regclass, conname, confdeltype from pg_constraint
 where contype='f' and confrelid='auth.users'::regclass and conrelid in (select to_regclass(t) from unnest(""" + TABLES + """) t) order by 1;""",
}


def run(target, port):
    d = os.path.join(OUT, "lab", f"{target}-{port}")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    data = os.path.join(d, "db")
    subprocess.run([os.path.join(PG_BIN, "initdb"), "-D", data, "-U", "postgres", "-A", "trust", "--no-locale",
                    "-E", "UTF8"], check=True, capture_output=True)
    open(os.path.join(data, "pg_hba.conf"), "w").write("host all all 127.0.0.1/32 trust\n")
    open(os.path.join(data, "postgresql.auto.conf"), "a").write(f"listen_addresses='127.0.0.1'\nport={port}\n")
    subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", data, "-l", os.path.join(d, "server.log"), "-w", "start"],
                   check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = [os.path.join(PG_BIN, "psql"), "-h", "127.0.0.1", "-p", str(port), "-U", "postgres", "-X", "-q", "-At",
            "-v", "ON_ERROR_STOP=1"]
    md = [f"## {target} (fixture + CC1 FORWARD + cc1/04)", ""]
    try:
        subprocess.run(base + ["-d", "postgres", "-c", "create database m;"], check=True, capture_output=True)
        for f in [os.path.join(FIXTURE, f"{target}-fixture.sql")] + [os.path.join(BUNDLE, *r.split("/")) for r in FORWARD[target]]:
            p = subprocess.run(base + ["-d", "m", "-f", f], capture_output=True, text=True, encoding="utf-8")
            if p.returncode:
                raise RuntimeError(f"{f}: {p.stderr[-400:]}")
        for name, q in Q.items():
            p = subprocess.run(base + ["-d", "m", "-F", " | ", "-c", q], capture_output=True, text=True, encoding="utf-8")
            if p.returncode:
                raise RuntimeError(f"{name}: {p.stderr[-400:]}")
            md += [f"### {name}", "", "```"] + (p.stdout.strip().splitlines() or ["(none)"]) + ["```", ""]
    finally:
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", data, "-m", "fast", "-w", "stop"], capture_output=True)
        shutil.rmtree(d, ignore_errors=True)
    return md


md = ["# CC1 effective writer matrix after candidate FORWARD (isolated PG17, synthetic)", ""]
for i, t in enumerate(("production", "staging")):
    md += run(t, 55761 + 2 * i)
open(os.path.join(OUT, "writer-matrix.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
