"""Build a catalog-faithful, synthetic-only PostgreSQL 17 fixture from an A4 catalog JSON.

Usage: build_fixture.py <catalog.json> <target> <out.sql> <selfcheck.sql>

Faithful (from read-only catalog): roles + membership, schema ACLs, table columns/defaults/
NOT NULL, constraints, triggers, RLS flags, policies, table ACLs, the captured function
definitions (exact pg_get_functiondef text) and their ACLs.
Adapted (not in catalog; clearly stubbed): auth.users/auth.oauth_clients/addon_orders/
addon_package_catalog minimal tables, auth.uid()/auth.jwt()/auth.role() (Supabase public
definitions), trigger functions and helpers without captured definitions, auth.aal_level enum.
No live connection strings, no customer data.
"""
import json
import re
import sys

cat_path, target, out_path, check_path = sys.argv[1:5]
cat = json.load(open(cat_path, encoding="utf-8"))
inv = cat["inventory"]

TABLE_PRIV = {"a": "INSERT", "r": "SELECT", "w": "UPDATE", "d": "DELETE", "D": "TRUNCATE",
              "x": "REFERENCES", "t": "TRIGGER", "m": "MAINTAIN"}
FUNC_PRIV = {"X": "EXECUTE"}
SCHEMA_PRIV = {"U": "USAGE", "C": "CREATE"}


def qi(name):
    return '"' + name.replace('"', '""') + '"'


def parse_acl(acl):
    """'{a=rw*/o,=X/o}' -> list of (grantee, [(priv_letter, grant_option)], grantor)."""
    if not acl:
        return []
    items = acl.strip("{}")
    out = []
    for item in re.findall(r'(?:"[^"]*"|[^,])+', items):
        item = item.strip('"')
        grantee, rest = item.split("=", 1)
        privs, grantor = rest.split("/", 1)
        parsed = []
        i = 0
        while i < len(privs):
            letter = privs[i]
            go = i + 1 < len(privs) and privs[i + 1] == "*"
            parsed.append((letter, go))
            i += 2 if go else 1
        out.append((grantee, parsed, grantor))
    return out


def acl_roles(acl):
    roles = set()
    for grantee, _, grantor in parse_acl(acl):
        if grantee:
            roles.add(grantee)
        roles.add(grantor)
    return roles


def grant_sql(kind, obj, acl, owner):
    mapping = {"table": TABLE_PRIV, "function": FUNC_PRIV, "schema": SCHEMA_PRIV}[kind]
    keyword = {"table": "TABLE", "function": "FUNCTION", "schema": "SCHEMA"}[kind]
    lines = [f"REVOKE ALL ON {keyword} {obj} FROM PUBLIC;"]
    if acl is None:
        return []  # default ACL retained exactly
    owner_seen = False
    for grantee, privs, grantor in parse_acl(acl):
        who = "PUBLIC" if grantee == "" else qi(grantee)
        if grantee == owner:
            owner_seen = True
        plain = [mapping[p] for p, go in privs if not go]
        withgo = [mapping[p] for p, go in privs if go]
        pre = "" if grantor == owner else f"SET ROLE {qi(grantor)}; "
        post = "" if grantor == owner else " RESET ROLE;"
        if plain:
            lines.append(f"{pre}GRANT {', '.join(plain)} ON {keyword} {obj} TO {who};{post}")
        if withgo:
            lines.append(f"{pre}GRANT {', '.join(withgo)} ON {keyword} {obj} TO {who} WITH GRANT OPTION;{post}")
    if not owner_seen:
        lines.append(f"REVOKE ALL ON {keyword} {obj} FROM {qi(owner)};")
    return lines


sql = []
emit = sql.append
emit(f"-- CC1 catalog-faithful synthetic fixture, target={target}, catalog server_version={inv['version']}")
emit("\\set ON_ERROR_STOP on")
emit("SET check_function_bodies = off;")
emit("SET client_min_messages = warning;")

# ---- roles ----------------------------------------------------------------
role_attrs = {r["name"]: r for r in inv["roles"]}
needed = set(role_attrs)
for s in inv["schema_acl"]:
    needed |= acl_roles(s["acl"])
for t in inv["tables"]:
    needed |= acl_roles(t["acl"]) | {t["owner"]}
for f in cat["definitions"]:
    needed |= acl_roles(f["acl"]) | {f["owner"]}
needed |= {"supabase_admin", "supabase_auth_admin", "pg_database_owner"}
for name in sorted(needed):
    if name in ("postgres", "pg_database_owner"):
        continue
    r = role_attrs.get(name, {"login": False, "inherit": True, "bypass": False, "create_role": False})
    opts = ["LOGIN" if r["login"] else "NOLOGIN", "INHERIT" if r["inherit"] else "NOINHERIT",
            "BYPASSRLS" if r["bypass"] else "NOBYPASSRLS", "CREATEROLE" if r["create_role"] else "NOCREATEROLE"]
    emit(f"DO $r$BEGIN IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname={name!r}) THEN "
         f"CREATE ROLE {qi(name)} {' '.join(opts)}; END IF; END$r$;")
    emit(f"ALTER ROLE {qi(name)} {' '.join(opts)};")
for m in inv["membership"]:
    emit(f"GRANT {qi(m['role'])} TO {qi(m['member'])} WITH INHERIT {str(m['inherit']).upper()}, "
         f"SET {str(m['set']).upper()}, ADMIN {str(m['admin']).upper()};")

# ---- schemas ----------------------------------------------------------------
# gen_random_uuid() is core in PG13+; no extension objects are created in public (matches catalog public_exec)
schema_owner = {}
for s in inv["schema_acl"]:
    name = s["name"]
    owner = "postgres"
    if s["acl"]:
        uc = [g for g, privs, _ in parse_acl(s["acl"]) if any(p == "C" for p, _ in privs)]
        grantor = parse_acl(s["acl"])[0][2]
        owner = grantor
    schema_owner[name] = owner
    if name != "public":
        emit(f"CREATE SCHEMA IF NOT EXISTS {qi(name)} AUTHORIZATION {qi(owner) if owner != 'pg_database_owner' else 'postgres'};")
for s in inv["schema_acl"]:
    if s["name"] == "public":
        continue  # PG15+ default public ACL is pg_database_owner/PUBLIC USAGE; grants below add API roles
    for line in grant_sql("schema", qi(s["name"]), s["acl"], schema_owner[s["name"]]):
        emit(line)
pub = next((s for s in inv["schema_acl"] if s["name"] == "public"), None)
if pub:
    for grantee, privs, _ in parse_acl(pub["acl"]):
        if grantee and grantee != "pg_database_owner":
            emit(f"GRANT {', '.join(SCHEMA_PRIV[p] for p, _ in privs)} ON SCHEMA public TO {qi(grantee)};")

# ---- adapted Supabase auth surface ------------------------------------------
emit("-- ADAPTED: Supabase auth surface (public upstream definitions; not captured by catalog)")
emit("DO $t$BEGIN IF to_regtype('auth.aal_level') IS NULL THEN CREATE TYPE auth.aal_level AS ENUM ('aal1','aal2','aal3'); END IF; END$t$;")
emit("""CREATE TABLE IF NOT EXISTS auth.users (id uuid PRIMARY KEY, email text, email_confirmed_at timestamptz,
  created_at timestamptz DEFAULT now(), updated_at timestamptz DEFAULT now(), last_sign_in_at timestamptz,
  raw_app_meta_data jsonb DEFAULT '{}'::jsonb, raw_user_meta_data jsonb DEFAULT '{}'::jsonb,
  is_anonymous boolean NOT NULL DEFAULT false, is_sso_user boolean NOT NULL DEFAULT false,
  banned_until timestamptz, deleted_at timestamptz, phone text);""")
emit("CREATE TABLE IF NOT EXISTS auth.oauth_clients (id uuid PRIMARY KEY);")
emit("ALTER TABLE auth.users OWNER TO supabase_auth_admin; ALTER TABLE auth.oauth_clients OWNER TO supabase_auth_admin;")
emit("""CREATE OR REPLACE FUNCTION auth.uid() RETURNS uuid LANGUAGE sql STABLE AS $f$
  select coalesce(nullif(current_setting('request.jwt.claim.sub', true), ''),
    (nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'sub'))::uuid $f$;""")
emit("""CREATE OR REPLACE FUNCTION auth.role() RETURNS text LANGUAGE sql STABLE AS $f$
  select coalesce(nullif(current_setting('request.jwt.claim.role', true), ''),
    (nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'role'))::text $f$;""")
emit("""CREATE OR REPLACE FUNCTION auth.jwt() RETURNS jsonb LANGUAGE sql STABLE AS $f$
  select coalesce(nullif(current_setting('request.jwt.claim', true), ''),
    nullif(current_setting('request.jwt.claims', true), ''))::jsonb $f$;""")
emit("GRANT EXECUTE ON FUNCTION auth.uid(), auth.role(), auth.jwt() TO anon, authenticated, service_role;")
emit("CREATE TABLE IF NOT EXISTS public.addon_orders (id uuid PRIMARY KEY DEFAULT gen_random_uuid());")
emit("CREATE TABLE IF NOT EXISTS public.addon_package_catalog (code text PRIMARY KEY);")
emit("CREATE OR REPLACE FUNCTION public.addon_is_admin() RETURNS boolean LANGUAGE sql STABLE SECURITY DEFINER "
     "SET search_path TO '' AS $f$ select coalesce((auth.jwt() -> 'app_metadata' ->> 'autotax_admin')::boolean, false) $f$;")
emit("REVOKE ALL ON FUNCTION public.addon_is_admin() FROM PUBLIC; GRANT EXECUTE ON FUNCTION public.addon_is_admin() TO authenticated, service_role;")
# ADAPTED (run2 finding): tables outside the A4 catalog scope that captured routines and the
# staging rollback guard reference. Columns are only those the captured bodies use; no grants.
_captured = {t["schema"] + "." + t["name"] for t in inv["tables"]}
_stubs = {
    "public.addon_audit_logs": "id bigint GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY, actor_id uuid, "
                               "target_user_id uuid, action text NOT NULL, details jsonb, created_at timestamptz NOT NULL DEFAULT now()",
    "public.autotax_share_groups_v1": "id uuid PRIMARY KEY DEFAULT gen_random_uuid(), owner_id uuid NOT NULL",
    "public.autotax_share_members_v1": "group_id uuid NOT NULL REFERENCES public.autotax_share_groups_v1(id) ON DELETE CASCADE, "
                                       "user_id uuid NOT NULL, status text NOT NULL, shared_msts text[] NOT NULL DEFAULT '{}', "
                                       "PRIMARY KEY (group_id, user_id)",
    "public.addon_package_lots": "id bigint GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY, user_id uuid NOT NULL, family text NOT NULL, "
                                 "quantity integer NOT NULL, expires_at timestamptz",
}
for _n, _cols in _stubs.items():
    if _n not in _captured:
        emit(f"CREATE TABLE IF NOT EXISTS {_n} ({_cols});")
        emit(f"REVOKE ALL ON TABLE {_n} FROM PUBLIC;")

# ---- tables -----------------------------------------------------------------
trigger_fns = set()
for t in inv["tables"]:
    for g in t["triggers"] or []:
        m = re.search(r"EXECUTE FUNCTION ([\w.]+)\(", g["definition"])
        trigger_fns.add(m.group(1) if "." in m.group(1) else "public." + m.group(1))
captured = {f"{f['schema']}.{f['name']}" for f in cat["definitions"]}
for fn in sorted(trigger_fns - captured):
    emit(f"-- ADAPTED stub trigger function (definition not captured): {fn}")
    emit(f"CREATE OR REPLACE FUNCTION {fn}() RETURNS trigger LANGUAGE plpgsql AS $f$BEGIN RETURN COALESCE(NEW, OLD); END$f$;")
    emit(f"REVOKE ALL ON FUNCTION {fn}() FROM PUBLIC;")

fk_later = []
for t in inv["tables"]:
    fq = f"{qi(t['schema'])}.{qi(t['name'])}"
    if t["schema"] == "auth" and t["name"] == "sessions":
        pass
    cols = []
    for c in t["columns"]:
        col = f"{qi(c['name'])} {c['type']}"
        if c["default"] is not None:
            col += f" DEFAULT {c['default']}"
        elif c["not_null"] and c["name"] == "id" and c["type"] == "bigint":
            col += " GENERATED BY DEFAULT AS IDENTITY"  # ADAPTED: identity default not exported by catalog query
        if c["not_null"]:
            col += " NOT NULL"
        cols.append(col)
    emit(f"CREATE TABLE {fq} (\n  " + ",\n  ".join(cols) + "\n);")
    emit(f"ALTER TABLE {fq} OWNER TO {qi(t['owner'])};")
    for k in sorted(t["constraints"] or [], key=lambda k: ("FOREIGN KEY" in k["definition"], k["name"])):
        stmt = f"ALTER TABLE {fq} ADD CONSTRAINT {qi(k['name'])} {k['definition']};"
        (fk_later if "FOREIGN KEY" in k["definition"] else sql).append(stmt)
for stmt in fk_later:
    emit("SET search_path TO public; " + stmt + " RESET search_path;")

# ---- captured function definitions (exact), before triggers that call them -----
for f in cat["definitions"]:
    emit(f"-- EXACT definition {f['schema']}.{f['name']}({f['args']}) md5={f['md5']}")
    emit(f["definition"].rstrip() + ";")
    sig = f"{qi(f['schema'])}.{qi(f['name'])}({f['args']})"
    emit(f"ALTER FUNCTION {sig} OWNER TO {qi(f['owner'])};")
    for line in grant_sql("function", sig, f["acl"], f["owner"]):
        emit(line)

for t in inv["tables"]:
    fq = f"{qi(t['schema'])}.{qi(t['name'])}"
    for g in t["triggers"] or []:
        emit("SET search_path TO public; " + g["definition"] + "; RESET search_path;")
        if g["enabled"] != "O":
            emit(f"-- NOTE trigger enabled state {g['enabled']} not replicated")
    if t["rls"]:
        emit(f"ALTER TABLE {fq} ENABLE ROW LEVEL SECURITY;")
    if t["force_rls"]:
        emit(f"ALTER TABLE {fq} FORCE ROW LEVEL SECURITY;")
    for line in grant_sql("table", fq, t["acl"], t["owner"]):
        emit(line)
for p in inv["policies"]:
    fq = f"{qi(p['schemaname'])}.{qi(p['tablename'])}"
    stmt = f"CREATE POLICY {qi(p['policyname'])} ON {fq} AS {p['permissive']} FOR {p['cmd']} TO {', '.join(qi(r) for r in p['roles'])}"
    if p["qual"]:
        stmt += f" USING ({p['qual']})"
    if p["with_check"]:
        stmt += f" WITH CHECK ({p['with_check']})"
    emit("SET search_path TO public; " + stmt + "; RESET search_path;")

emit("RESET check_function_bodies;")
open(out_path, "w", encoding="utf-8", newline="\n").write("\n".join(sql) + "\n")

# ---- self check -------------------------------------------------------------------
chk = ["-- CC1 fixture self-check: compare fixture catalog with captured catalog",
       "\\pset footer off", "\\pset format unaligned", "\\pset tuples_only on"]
def sorted_acl_sql(expr):
    return f"(select array_agg(x::text order by x::text) from unnest({expr}) x)"


def lit_acl(acl):
    return sorted_acl_sql(f"'{acl}'::aclitem[]") if acl else "null"


chk.append("create temp view cc1_fn as select p.oid, n.nspname||'.'||p.proname||'('||pg_get_function_identity_arguments(p.oid)||')' sig from pg_proc p join pg_namespace n on n.oid=p.pronamespace;")
for f in cat["definitions"]:
    sig = f"{f['schema']}.{f['name']}({f['args']})".replace("'", "''")
    chk.append(
        f"select 'fn_md5|{sig}|' || coalesce((select case when md5(pg_get_functiondef(oid))='{f['md5']}' then 'PASS' else 'FAIL '||md5(pg_get_functiondef(oid)) end from cc1_fn where sig='{sig}'),'FAIL absent');")
    chk.append(
        f"select 'fn_acl|{sig}|' || coalesce((select case when {sorted_acl_sql('proacl')} is not distinct from {lit_acl(f['acl'])} then 'PASS' else 'FAIL '||coalesce(proacl::text,'null') end from pg_proc where oid=(select oid from cc1_fn where sig='{sig}')),'FAIL absent');")
for t in inv["tables"]:
    rel = f"{t['schema']}.{t['name']}"
    chk.append(
        "select 'tbl_acl|{r}|' || case when (select {s} from pg_class where oid='{r}'::regclass) is not distinct from {a} then 'PASS' else 'FAIL '||coalesce((select relacl::text from pg_class where oid='{r}'::regclass),'null') end;".format(
            r=rel, s=sorted_acl_sql("relacl"), a=lit_acl(t["acl"])))
    cols = [c["name"] for c in t["columns"]]
    chk.append(
        "select 'tbl_cols|{r}|' || case when (select array_agg(attname::text order by attnum) from pg_attribute where attrelid='{r}'::regclass and attnum>0 and not attisdropped) = array[{c}]::text[] then 'PASS' else 'FAIL' end;".format(
            r=rel, c=",".join("'" + c + "'" for c in cols)))
    for k in t["constraints"] or []:
        chk.append(
            "select 'con|{r}.{n}|' || case when exists(select 1 from pg_constraint where conrelid='{r}'::regclass and conname='{n}' and pg_get_constraintdef(oid)={d}) then 'PASS' else 'FAIL' end;".format(
                r=rel, n=k["name"], d="'" + k["definition"].replace("'", "''") + "'"))
for s in inv["schema_acl"]:
    chk.append(
        "select 'schema_acl|{n}|' || case when (select {s} from pg_namespace where nspname='{n}') is not distinct from {a} then 'PASS' else 'FAIL '||coalesce((select nspacl::text from pg_namespace where nspname='{n}'),'null') end;".format(
            n=s["name"], s=sorted_acl_sql("nspacl"), a=lit_acl(s["acl"])))
for p in inv["policies"]:
    chk.append(
        "select 'policy|{t}.{n}|' || case when exists(select 1 from pg_policies where schemaname='{s}' and tablename='{t}' and policyname={pn} and qual is not distinct from {q} and with_check is not distinct from {w} and cmd='{c}') then 'PASS' else 'FAIL' end;".format(
            s=p["schemaname"], t=p["tablename"], n=p["policyname"], pn="'" + p["policyname"].replace("'", "''") + "'",
            q=("'" + p["qual"].replace("'", "''") + "'") if p["qual"] else "null",
            w=("'" + p["with_check"].replace("'", "''") + "'") if p["with_check"] else "null", c=p["cmd"]))
expected_pe = sorted(f"{p['schema']}.{p['name']}({p['args']})" for p in (inv["public_exec"] or []))
chk.append(
    "select 'public_exec|set|' || case when coalesce((select array_agg(sig order by sig) from cc1_fn f join pg_proc p on p.oid=f.oid "
    "join pg_namespace n on n.oid=p.pronamespace cross join lateral aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a "
    "where p.prokind='f' and n.nspname in ('public','autotax_private') and a.grantee=0 and a.privilege_type='EXECUTE'),'{}') = "
    + ("array[" + ",".join("'" + s.replace("'", "''") + "'" for s in expected_pe) + "]::text[]" if expected_pe else "'{}'::text[]")
    + " then 'PASS' else 'FAIL '||(select string_agg(sig,';') from cc1_fn f join pg_proc p on p.oid=f.oid join pg_namespace n on n.oid=p.pronamespace "
    "cross join lateral aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a where p.prokind='f' and n.nspname in ('public','autotax_private') and a.grantee=0 and a.privilege_type='EXECUTE') end;")
open(check_path, "w", encoding="utf-8", newline="\n").write("\n".join(chk) + "\n")
print(f"fixture statements={len(sql)} checks={len(chk) - 4}")
