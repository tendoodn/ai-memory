"""CC1 isolated PostgreSQL 17 replay of the A4 FINAL SQL bundle on catalog-faithful synthetic fixtures.

Each scenario gets its own throwaway cluster (initdb, loopback-only TCP on a private port, trust
auth limited to 127.0.0.1/32) so cluster-wide objects such as the broker role never leak between
scenarios. No target connection variables are read; PG* environment is cleared.

usage: run_a4.py <pg_bin> <bundle_dir> <fixture_dir> <out_dir> [scenario ...]
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

PG_BIN, BUNDLE, FIXTURE, OUT = sys.argv[1:5]
ONLY = set(sys.argv[5:])
for k in list(os.environ):
    if k.startswith("PG"):
        del os.environ[k]

A = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
B = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
C = "cccccccc-cccc-4ccc-8ccc-cccccccccccc"
IV = "QUFBQUFBQUFBQUFB"            # 16 chars, synthetic
CT = "Q0lQSEVSVEVYVF9GSVhUVVJFXzAx"  # 28 chars, synthetic
CT2 = "Q0lQSEVSVEVYVF9GSVhUVVJFXzAy"

results = []
logf = None
port_seq = [55600]


def log(msg):
    logf.write(msg.rstrip("\n") + "\n")
    logf.flush()


def record(scn, cid, desc, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    results.append({"scenario": scn, "id": cid, "desc": desc, "status": status, "detail": detail[:600]})
    log(f"### RESULT {scn} {cid} {status} :: {desc} :: {detail[:300]}")
    print(f"{status} {scn} {cid} {desc}")


class Cluster:
    def __init__(self, name):
        port_seq[0] += 1
        self.port = port_seq[0]
        # Not tempfile.mkdtemp: on Windows Python 3.13+ it applies an owner-only ACL that initdb's
        # restricted token cannot write to.
        self.dir = os.path.join(OUT, "lab", f"cc1-{name}-{self.port}")
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        data = os.path.join(self.dir, "db")
        subprocess.run([os.path.join(PG_BIN, "initdb"), "-D", data, "-U", "postgres", "-A", "trust",
                        "--no-locale", "-E", "UTF8"], check=True, capture_output=True)
        with open(os.path.join(data, "pg_hba.conf"), "w") as h:
            h.write("host all all 127.0.0.1/32 trust\n")
        with open(os.path.join(data, "postgresql.auto.conf"), "a") as h:
            h.write(f"listen_addresses = '127.0.0.1'\nport = {self.port}\nmax_connections = 40\n"
                    "deadlock_timeout = '200ms'\n")
        # DEVNULL, not a pipe: the postmaster inherits the handles and would keep a pipe open forever.
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", data, "-l", os.path.join(self.dir, "server.log"),
                        "-w", "start"], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=60)
        self.data = data

    def stop(self):
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.data, "-m", "fast", "-w", "stop"],
                       capture_output=True)
        shutil.rmtree(self.dir, ignore_errors=True)

    def args(self, db="postgres"):
        return [os.path.join(PG_BIN, "psql"), "-h", "127.0.0.1", "-p", str(self.port), "-U", "postgres",
                "-d", db, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-At"]

    def run_file(self, db, path):
        p = subprocess.run(self.args(db) + ["-f", path], capture_output=True, text=True, encoding="utf-8")
        log(f"$ psql -f {os.path.relpath(path, OUT) if path.startswith(OUT) else path} -> exit {p.returncode}")
        if p.stdout.strip():
            log(p.stdout)
        if p.stderr.strip():
            log(p.stderr)
        return p.returncode, p.stdout + p.stderr

    def sql(self, db, text, timeout=60):
        p = subprocess.run(self.args(db), input=text, capture_output=True, text=True, encoding="utf-8",
                           timeout=timeout)
        log(f"$ psql <<SQL\n{text.strip()}\nSQL -> exit {p.returncode}")
        if p.stdout.strip():
            log(p.stdout)
        if p.stderr.strip():
            log(p.stderr)
        return p.returncode, (p.stdout + p.stderr).strip()

    def as_user(self, db, uid, body, role="authenticated", timeout=30):
        claims = json.dumps({"sub": uid, "role": role}) if uid else ""
        pre = (f"\\set ON_ERROR_STOP on\nset statement_timeout = '8s';\nbegin;\nset local role {role};\n"
               f"select set_config('request.jwt.claims', '{claims}', true);\n")
        return self.sql(db, pre + body + "\ncommit;\n", timeout=timeout)


def bpath(*p):
    return os.path.join(BUNDLE, *p)


def seed_sql(target):
    v118 = (f"insert into public.addon_mst_password_v118(user_id,mst,iv,ciphertext) values "
            f"('{A}','1234567890','{IV}','{CT}'),('{A}','1234567893','{IV}','{CT}'),"
            f"('{B}','1234567890','{IV}','{CT}'),('{C}','1234567896','{IV}','{CT}');")
    s = [
        "set session_replication_role = replica;  -- seed only: bypass user triggers for synthetic rows",
        f"insert into auth.users(id,email,email_confirmed_at) values ('{A}','fixture-a@example.invalid',now()),"
        f"('{B}','fixture-b@example.invalid',now()),('{C}','fixture-c@example.invalid',now());",
        f"insert into public.addon_profiles(user_id,email) values ('{A}','fixture-a@example.invalid'),"
        f"('{B}','fixture-b@example.invalid'),('{C}','fixture-c@example.invalid');",
        f"insert into public.addon_mst_assignments(user_id,mst,mst_allowed) values ('{A}','1234567890',true),"
        f"('{A}','1234567893',true),('{B}','1234567890',true),('{C}','1234567896',true);",
        v118,
        f"insert into public.autotax_mst_consent_v128(user_id,mst,choice) values ('{A}','1234567890',true);",
        f"insert into public.addon_usage_modes(user_id,mode) values ('{A}','invoice');",
    ]
    if target == "production":
        s.append(f"insert into public.autotax_tendoo_identity_v1(user_id,mst,iv,ciphertext) values "
                 f"('{A}','1234567890','{IV}','{CT}');")
    s.append("reset session_replication_role;")
    return "\n".join(s) + "\n"


LEGACY_DIGEST = {
    "production": """select md5(coalesce((select string_agg(concat_ws('|',user_id,mst,iv,ciphertext,key_version,updated_at),';' order by user_id,mst) from public.addon_mst_password_v118),''))
 ||'/'||md5(coalesce((select string_agg(concat_ws('|',user_id,mst,iv,ciphertext,key_version,updated_at),';' order by user_id,mst) from public.autotax_tendoo_identity_v1),''))
 ||'/'||md5(coalesce((select string_agg(concat_ws('|',user_id,email,display_name,created_at),';' order by user_id) from public.addon_profiles),''))
 ||'/'||md5(coalesce((select string_agg(concat_ws('|',id,user_id,mst,mst_allowed),';' order by id) from public.addon_mst_assignments),''))
 ||'/'||md5(coalesce((select string_agg(concat_ws('|',user_id,mst,choice),';' order by user_id,mst) from public.autotax_mst_consent_v128),''));""",
    "staging": """select md5(coalesce((select string_agg(concat_ws('|',user_id,mst,iv,ciphertext,key_version,updated_at,identity_iv,identity_ciphertext),';' order by user_id,mst) from public.addon_mst_password_v118),''))
 ||'/'||md5(coalesce((select string_agg(concat_ws('|',user_id,email,display_name,created_at,mst_vault_epoch),';' order by user_id) from public.addon_profiles),''))
 ||'/'||md5(coalesce((select string_agg(concat_ws('|',id,user_id,mst,mst_allowed),';' order by id) from public.addon_mst_assignments),''))
 ||'/'||md5(coalesce((select string_agg(concat_ws('|',user_id,mst,choice),';' order by user_id,mst) from public.autotax_mst_consent_v128),''));""",
}

SCHEMA_DIGEST = """select md5(string_agg(x,E'\\n' order by x)) from (
 select 'fn '||n.nspname||'.'||p.proname||'('||pg_get_function_identity_arguments(p.oid)||') '||md5(pg_get_functiondef(p.oid))||' '||coalesce((select string_agg(a::text,',' order by a::text) from unnest(p.proacl) a),'default') x
 from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname in ('public','autotax_private') and p.prokind='f'
 union all select 'col '||c.oid::regclass||'.'||a.attname||' '||format_type(a.atttypid,a.atttypmod)||' '||a.attnotnull||' '||coalesce(pg_get_expr(d.adbin,d.adrelid),'')
 from pg_attribute a join pg_class c on c.oid=a.attrelid join pg_namespace n on n.oid=c.relnamespace left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum
 where n.nspname in ('public','autotax_private') and c.relkind='r' and a.attnum>0 and not a.attisdropped
 union all select 'con '||conrelid::regclass||'.'||conname||' '||pg_get_constraintdef(oid) from pg_constraint where connamespace in ('public'::regnamespace,'autotax_private'::regnamespace)
 union all select 'trg '||tgrelid::regclass||'.'||tgname||' '||tgenabled::text from pg_trigger where not tgisinternal
 union all select 'pol '||schemaname||'.'||tablename||'.'||policyname||' '||coalesce(qual,'')||' '||coalesce(with_check,'') from pg_policies
 union all select 'rel '||c.oid::regclass||' '||coalesce((select string_agg(a::text,',' order by a::text) from unnest(c.relacl) a),'default') from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname in ('public','autotax_private') and c.relkind='r'
 union all select 'role '||rolname from pg_roles where rolname like 'autotax%'
) s;"""

SCHEMA_LIST = SCHEMA_DIGEST.replace("select md5(string_agg(x,E'\\n' order by x)) from (", "select x from (").replace(") s;", ") s order by x;")


def fresh(scn, target):
    c = Cluster(scn)
    db = f"cc1_{target}"
    c.sql("postgres", f"create database {db};")
    code, out = c.run_file(db, os.path.join(FIXTURE, f"{target}-fixture.sql"))
    if code != 0:
        raise RuntimeError(f"fixture load failed: {out[-400:]}")
    code, out = c.sql(db, seed_sql(target))
    if code != 0:
        raise RuntimeError(f"seed failed: {out[-400:]}")
    return c, db


def must(c, db, q):
    # Evidence queries must never silently compare error text: abort the scenario instead.
    code, out = c.sql(db, q)
    if code != 0 or "ERROR" in out:
        raise RuntimeError(f"evidence query failed: {out[-300:]}")
    return out


def digest(c, db, target):
    return must(c, db, LEGACY_DIGEST[target]), must(c, db, SCHEMA_DIGEST)


def expect_fail_unchanged(scn, c, db, target, cid, rel, before):
    code, out = c.run_file(db, bpath(*rel.split("/")))
    after = digest(c, db, target)
    err = next((l for l in out.splitlines() if "ERROR" in l), out[-200:])
    record(scn, cid, f"{rel} refused on {target} and state unchanged", code != 0 and after == before, f"exit={code} {err}")


def expect_ok(scn, c, db, cid, rel):
    code, out = c.run_file(db, bpath(*rel.split("/")))
    err = next((l for l in out.splitlines() if "ERROR" in l), "")
    record(scn, cid, f"{rel} applies", code == 0, f"exit={code} {err}")
    return code == 0


def expect_refused(scn, c, db, cid, rel, why):
    code, out = c.run_file(db, bpath(*rel.split("/")))
    err = next((l for l in out.splitlines() if "ERROR" in l), out[-200:])
    record(scn, cid, f"{rel} refused ({why})", code != 0, f"exit={code} {err}")


def check_err(scn, cid, desc, res, needle):
    code, out = res
    ok = code != 0 and needle in out
    record(scn, cid, desc, ok, f"exit={code} " + next((l for l in out.splitlines() if "ERROR" in l), out[-200:]))


# ------------------------------------------------------------------------------------------------
FORWARD = {
    "production": ["production/02-v2-and-fence-atomic.sql", "production/03-broker-acl-review.sql",
                   "trial/production/forward.sql"],
    "staging": ["staging/01-v129.sql", "upstream/20261203190000_autotax_vault_v2_writer_fence.sql",
                "staging/03-broker-acl-review.sql", "trial/staging/forward.sql"],
}
FOREIGN = {
    "production": ["staging/01-v129.sql", "upstream/20261203190000_autotax_vault_v2_writer_fence.sql",
                   "staging/03-broker-acl-review.sql", "trial/staging/forward.sql",
                   "rollback/staging-before-use-review.sql"],
    "staging": ["production/01-v2-prerequisite.sql", "production/02-v2-and-fence-atomic.sql",
                "production/03-broker-acl-review.sql", "trial/production/forward.sql",
                "rollback/production-before-use-review.sql"],
}


def scenario_forward(target):
    scn = f"{target}-forward"
    c, db = fresh(scn, target)
    try:
        before = digest(c, db, target)
        log(f"pre legacy/schema digest {before}")
        for i, rel in enumerate(FOREIGN[target], 1):
            expect_fail_unchanged(scn, c, db, target, f"X{i}", rel, before)
        for i, rel in enumerate(FORWARD[target], 1):
            if not expect_ok(scn, c, db, f"F{i}", rel):
                return c
            expect_refused(scn, c, db, f"D{i}", rel, "duplicate apply")
        if target == "production":
            expect_refused(scn, c, db, "D9", "production/01-v2-prerequisite.sql", "01 after atomic 02")
            expect_refused(scn, c, db, "D10", "upstream/20261203190000_autotax_vault_v2_writer_fence.sql",
                           "upstream fence must not be stacked on 02")
        after_legacy = c.sql(db, LEGACY_DIGEST[target])[1]
        record(scn, "L1", "legacy row bytes preserved across forward (original columns)",
               after_legacy == before[0], f"before={before[0]} after={after_legacy}")
        code, out = c.run_file(db, bpath("checks", "broker-effective-acl.sql"))
        record(scn, "ACL1", "checks/broker-effective-acl.sql (ACL-delta applied) passes", code == 0,
               f"exit={code} " + next((l for l in out.splitlines() if "ERROR" in l), ""))
        fps = c.sql(db, "select p.oid::regprocedure||' '||md5(pg_get_functiondef(p.oid)) from pg_proc p join pg_namespace n on n.oid=p.pronamespace "
                        "where n.nspname in ('public','autotax_private') and p.proname ~ '^(autotax_vault|lock_mst|guard_mst|autotax_mst_permission_set_v129|addon_start_dual_trial|auto_dual_trial_v121)' order by 1;")[1]
        log("POST FINGERPRINTS\n" + fps)
        with open(os.path.join(OUT, f"{target}-post-fingerprints.txt"), "w", encoding="utf-8", newline="\n") as h:
            h.write(fps + "\n")
        behaviour(scn, c, db, target)
    finally:
        c.stop()


def behaviour(scn, c, db, target):
    snap_a = c.as_user(db, A, "select public.autotax_vault_snapshot_v2();")
    exp_legacy = 1 if target == "production" else 0
    try:
        s = json.loads(snap_a[1].splitlines()[-1])
        ok = snap_a[0] == 0 and s["epoch"] == 1 and len(s["rows"]) == 2 and len(s["legacy"]) == exp_legacy
    except Exception as e:  # noqa: BLE001
        ok, s = False, str(e)
    record(scn, "B1", "owner A snapshot: epoch 1, own 2 rows, legacy identity rows visible", ok, str(s)[:300])
    snap_b = c.as_user(db, B, "select public.autotax_vault_snapshot_v2();")
    record(scn, "B2", "owner B snapshot contains only B rows (no cross-owner leak)",
           snap_b[0] == 0 and A not in snap_b[1] and '"1234567893"' not in snap_b[1], snap_b[1][-200:])
    r = c.as_user(db, None, "select public.autotax_vault_snapshot_v2();", role="anon")
    check_err(scn, "B3", "anon cannot execute snapshot", r, "permission denied")
    r = c.as_user(db, A, f"update public.addon_mst_password_v118 set ciphertext='{CT2}' where user_id='{B}' returning 1;")
    record(scn, "B4", "A direct UPDATE of B row affects 0 rows (RLS)", r[0] == 0 and "1" not in r[1].splitlines()[-1:], r[1][-120:])
    r = c.as_user(db, A, f"insert into public.addon_mst_password_v118(user_id,mst,iv,ciphertext) values ('{A}','1234567899','{IV}','{CT}');")
    record(scn, "B5", "pre-upgrade legacy client write (key_version 1) still allowed for owner", r[0] == 0, r[1][-160:])
    r = c.as_user(db, A, f"insert into public.addon_mst_password_v118(user_id,mst,iv,ciphertext,identity_iv,identity_ciphertext) values ('{A}','1234567802','{IV}','{CT}','{IV}','{CT}');")
    check_err(scn, "B6", "legacy direct write of V2 identity fields refused", r, "vault_v2_rpc_required")
    r = c.as_user(db, A, "select public.autotax_vault_replace_v2('{\"epoch\":1,\"rows\":[],\"legacy\":[]}'::jsonb,'[]'::jsonb,false);")
    check_err(scn, "B7", "replace_v2 with stale expected snapshot refused", r, "MST_VAULT_SNAPSHOT_CHANGED")
    if target == "production":
        r = c.as_user(db, A, f"""select public.autotax_vault_replace_v2(s, jsonb_build_array(
            jsonb_build_object('mst','1234567890','iv','{IV}','ciphertext','{CT2}'),
            jsonb_build_object('mst','1234567893','iv','{IV}','ciphertext','{CT2}'),
            jsonb_build_object('mst','1234567899','iv','{IV}','ciphertext','{CT2}')), false) from (select public.autotax_vault_snapshot_v2() s) x;""")
        check_err(scn, "B8", "first upgrade that drops legacy identity refused", r, "legacy_identity_not_preserved")
    r = c.as_user(db, B, f"""select public.autotax_vault_replace_v2(s, jsonb_build_array(
        jsonb_build_object('mst','1234567893','iv','{IV}','ciphertext','{CT2}')), false) from (select public.autotax_vault_snapshot_v2() s) x;""")
    check_err(scn, "B9", "B cannot write a password for an MST it does not own", r, "mst_profile_not_saved")
    ident = f",'identity_iv','{IV}','identity_ciphertext','{CT2}'" if target == "production" else ""
    r = c.as_user(db, A, f"""select (public.autotax_vault_replace_v2(s, jsonb_build_array(
        jsonb_build_object('mst','1234567890','iv','{IV}','ciphertext','{CT2}'{ident}),
        jsonb_build_object('mst','1234567893','iv','{IV}','ciphertext','{CT2}'),
        jsonb_build_object('mst','1234567899','iv','{IV}','ciphertext','{CT2}')), false))->>'epoch' from (select public.autotax_vault_snapshot_v2() s) x;""")
    record(scn, "B10", "owner first V2 upgrade succeeds, epoch 1->2", r[0] == 0 and r[1].splitlines()[-1:] == ["2"], r[1][-160:])
    r = c.sql(db, f"select sealed from autotax_private.mst_vault_writer_fence_v1 where user_id='{A}';")
    record(scn, "B11", "fence sealed after V2 replace", r[1].strip() == "t", r[1])
    r = c.as_user(db, A, f"update public.addon_mst_password_v118 set ciphertext='{CT}' where user_id='{A}' and mst='1234567893';")
    record(scn, "B12", "sealed owner: legacy client UPDATE refused",
           r[0] != 0 and ("MST_VAULT_CLIENT_UPDATE_REQUIRED" in r[1] or "vault_client_upgrade_required" in r[1]), r[1][-200:])
    r = c.as_user(db, None, f"update public.addon_mst_password_v118 set ciphertext='{CT}' where user_id='{A}' and mst='1234567893';", role="service_role")
    check_err(scn, "B13", "sealed owner: service_role direct UPDATE refused by fence", r, "MST_VAULT_CLIENT_UPDATE_REQUIRED")
    if target == "production":
        r = c.as_user(db, None, f"update public.autotax_tendoo_identity_v1 set ciphertext='{CT}' where user_id='{A}';", role="service_role")
        check_err(scn, "B14", "sealed owner: legacy tendoo identity write refused by fence", r, "MST_VAULT_CLIENT_UPDATE_REQUIRED")
    r = c.as_user(db, None, f"update public.addon_mst_password_v118 set user_id='{B}' where user_id='{C}';", role="service_role")
    check_err(scn, "B15", "owner change of a vault row refused", r, "MST_VAULT_OWNER_IMMUTABLE")
    r = c.sql(db, f"begin; delete from auth.users where id='{C}'; select count(*) from public.addon_mst_password_v118 where user_id='{C}'; rollback;")
    record(scn, "B16", "account deletion FK cascade still works through fence", r[0] == 0 and r[1].splitlines()[-1:] == ["0"], r[1][-120:])
    # Residual privileged-writer gaps reported by A4 (observed, not fixed here)
    r = c.as_user(db, None, "truncate public.addon_mst_password_v118;", role="service_role")
    record(scn, "G1", "OPEN GAP observed: service_role TRUNCATE bypasses row fence (A4 residual)", r[0] == 0,
           "TRUNCATE allowed (rolled back? no: committed inside as_user txn)" if r[0] == 0 else r[1][-200:])


def scenario_concurrency(target):
    scn = f"{target}-concurrency"
    c, db = fresh(scn, target)
    try:
        for rel in FORWARD[target]:
            if not expect_ok(scn, c, db, "F", rel):
                return
        holder = subprocess.Popen(c.args(db), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8")
        claims = json.dumps({"sub": A, "role": "authenticated"})
        holder.stdin.write(f"begin;\nset local role authenticated;\nselect set_config('request.jwt.claims','{claims}',true);\n"
                           "select public.autotax_vault_snapshot_v2() is not null;\n")
        holder.stdin.flush()
        held = False
        for _ in range(50):
            r = c.sql(db, f"select count(*) from pg_locks where locktype='advisory' and granted and objid=(hashtextextended('mst-vault:{A}',0) & 4294967295)::oid;")
            if r[1].strip() not in ("", "0"):
                held = True
                break
            time.sleep(0.1)
        record(scn, "C0", "session 1 holds owner A vault lock (snapshot in open txn)", held, "")
        t0 = time.time()
        r = c.as_user(db, A, f"update public.addon_mst_password_v118 set ciphertext='{CT2}' where user_id='{A}' and mst='1234567893';")
        dt = time.time() - t0
        record(scn, "C1", "concurrent legacy write fails fast with MST_VAULT_WRITE_CONFLICT (no blind overwrite)",
               r[0] != 0 and "MST_VAULT_WRITE_CONFLICT" in r[1] and dt < 5, f"{dt:.2f}s " + r[1][-160:])
        t0 = time.time()
        r = c.as_user(db, A, "select public.autotax_vault_replace_v2(public.autotax_vault_snapshot_v2(),'[]'::jsonb,false);")
        dt = time.time() - t0
        record(scn, "C2", "concurrent second V2 writer does not proceed while lock held",
               r[0] != 0 and dt < 9.5, f"{dt:.2f}s " + r[1][-160:])
        r = c.as_user(db, B, f"update public.addon_mst_password_v118 set ciphertext='{CT2}' where user_id='{B}' and mst='1234567890';")
        record(scn, "C3", "other owner B unaffected by A lock", r[0] == 0, r[1][-160:])
        holder.stdin.write("rollback;\n\\q\n")
        holder.stdin.flush()
        holder.wait(timeout=10)
        r = c.as_user(db, A, f"update public.addon_mst_password_v118 set ciphertext='{CT2}' where user_id='{A}' and mst='1234567893';")
        record(scn, "C4", "after release, owner A legacy write proceeds (pre-upgrade)", r[0] == 0, r[1][-160:])
    finally:
        c.stop()


ROLLBACK = {
    "production": ["trial/production/rollback.sql", "rollback/production-before-use-review.sql"],
    "staging": ["trial/staging/rollback.sql", "rollback/staging-before-use-review.sql"],
}


def scenario_rollback(target):
    scn = f"{target}-rollback"
    c, db = fresh(scn, target)
    try:
        pre_list = must(c, db, SCHEMA_LIST).splitlines()
        pre_legacy = must(c, db, LEGACY_DIGEST[target])
        if len(pre_list) < 50:
            raise RuntimeError(f"schema inventory implausibly small: {len(pre_list)}")
        for rel in FORWARD[target]:
            if not expect_ok(scn, c, db, "F", rel):
                return
        for i, rel in enumerate(ROLLBACK[target], 1):
            expect_ok(scn, c, db, f"R{i}", rel)
        post_list = must(c, db, SCHEMA_LIST).splitlines()
        post_legacy = must(c, db, LEGACY_DIGEST[target])
        missing = sorted(set(pre_list) - set(post_list))
        extra = sorted(set(post_list) - set(pre_list))
        with open(os.path.join(OUT, f"{target}-rollback-schema-diff.txt"), "w", encoding="utf-8", newline="\n") as h:
            h.write("# present before forward, absent after rollback\n" + "\n".join(missing) +
                    "\n# present after rollback, absent before forward\n" + "\n".join(extra) + "\n")
        record(scn, "R9", "legacy row bytes identical after forward+rollback-before-use", post_legacy == pre_legacy,
               f"pre={pre_legacy} post={post_legacy}")
        # Classify every delta. Allowed residuals only: same function body (md5) whose ACL after
        # rollback is a strict subset of the preimage ACL (A4 README line 8 hardening is retained),
        # and the cluster-wide broker role. Anything else is unexpected.
        def split_fn(line):
            head, _, acl = line.rpartition(" ")
            return head, set(acl.split(",")) if acl != "default" else {"<default>"}
        pre_fn = {split_fn(x)[0]: split_fn(x)[1] for x in missing if x.startswith("fn ")}
        post_fn = {split_fn(x)[0]: split_fn(x)[1] for x in extra if x.startswith("fn ")}
        narrowed = sorted(k for k in pre_fn if k in post_fn and post_fn[k] < pre_fn[k])
        unexpected = [x for x in missing + extra
                      if not (x.startswith("fn ") and split_fn(x)[0] in narrowed)
                      and x != "role autotax_vault_broker"]
        with open(os.path.join(OUT, f"{target}-rollback-schema-diff.txt"), "a", encoding="utf-8", newline="\n") as h:
            h.write("# classification\n" + "".join(
                f"acl_narrowed_retained {k} removed={sorted(pre_fn[k] - post_fn[k])}\n" for k in narrowed)
                + ("role_retained autotax_vault_broker\n" if "role autotax_vault_broker" in extra else "")
                + "".join(f"UNEXPECTED {x}\n" for x in unexpected))
        record(scn, "R10", "schema after rollback equals preimage except classified residuals (ACL narrowing retained, broker role retained)",
               not unexpected, f"missing={len(missing)} extra={len(extra)} acl_narrowed={len(narrowed)} unexpected={len(unexpected)}")
        code, out = c.sql(db, """select r.rolcanlogin, r.rolinherit,
 (select count(*) from pg_namespace n, aclexplode(n.nspacl) a where a.grantee=r.oid),
 (select count(*) from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname in ('public','autotax_private')
    and has_function_privilege(r.oid,p.oid,'EXECUTE') and has_schema_privilege(r.oid,n.oid,'USAGE')),
 (select count(*) from pg_auth_members m where m.member=r.oid or m.roleid=r.oid)
 from pg_roles r where r.rolname='autotax_vault_broker';""")
        record(scn, "R11", "retained broker role is inert after rollback (NOLOGIN, no direct schema grant, no reachable EXECUTE, no membership)",
               code == 0 and (out.strip() == "" or out.strip().startswith("f|f|0|0|0")), out.strip() or "role dropped")
        # Re-deploy after a before-use rollback must be possible (the documented recovery path).
        ok, first_err = True, ""
        for rel in FORWARD[target]:
            code, out = c.run_file(db, bpath(*rel.split("/")))
            if code != 0:
                ok, first_err = False, f"{rel}: " + next((l for l in out.splitlines() if "ERROR" in l), out[-160:])
                break
        record(scn, "R12", "forward re-applies cleanly after before-use rollback", ok, first_err)
    finally:
        c.stop()


def scenario_after_use(target):
    scn = f"{target}-after-use"
    c, db = fresh(scn, target)
    try:
        for rel in FORWARD[target]:
            if not expect_ok(scn, c, db, "F", rel):
                return
        ident = f",'identity_iv','{IV}','identity_ciphertext','{CT2}'" if target == "production" else ""
        r = c.as_user(db, A, f"""select (public.autotax_vault_replace_v2(s, jsonb_build_array(
            jsonb_build_object('mst','1234567890','iv','{IV}','ciphertext','{CT2}'{ident}),
            jsonb_build_object('mst','1234567893','iv','{IV}','ciphertext','{CT2}')), false))->>'epoch' from (select public.autotax_vault_snapshot_v2() s) x;""")
        record(scn, "U1", "V2 used (owner A upgraded)", r[0] == 0, r[1][-80:])
        code, out = c.run_file(db, bpath(*ROLLBACK[target][1].split("/")))
        record(scn, "U2", f"{ROLLBACK[target][1]} refuses after V2 use", code != 0,
               f"exit={code} " + next((l for l in out.splitlines() if "ERROR" in l), ""))
        code, out = c.run_file(db, bpath("rollback", "operational-stop.sql"))
        record(scn, "U3", "rollback/operational-stop.sql applies after use", code == 0,
               f"exit={code} " + next((l for l in out.splitlines() if "ERROR" in l), ""))
        r = c.as_user(db, A, "select (public.autotax_vault_snapshot_v2())->>'epoch';")
        record(scn, "U4", "after operational stop, ciphertext + epoch retained and readable by owner",
               r[0] == 0 and r[1].splitlines()[-1:] == ["2"], r[1][-80:])
    finally:
        c.stop()


SA2, SA2B, SA1, SAX, SB2 = (f"5e5510{n}-0000-4000-8000-000000000000" for n in ("a2", "ab", "a1", "ae", "b2"))
PUBKEY = "M" * 400                                   # synthetic, length within 300..800
NONCE = "a" * 64
NONCE2 = "b" * 64
ENV1, ENV2, ENV3 = (f"cfk1.v{v}." + "E" * 80 for v in (1, 2, 3))


def broker(c, db, op, owner, session, epoch, data):
    body = (f"select public.autotax_vault_broker_v1('{op}','{owner}','{session}',{epoch},"
            f"'{json.dumps(data)}'::jsonb);")
    return c.as_user(db, None, body, role="autotax_vault_broker")


def scenario_broker(target):
    """Functional checks of the A4 broker RPC as the broker role (synthetic auth.sessions)."""
    scn = f"{target}-broker"
    c, db = fresh(scn, target)
    try:
        for rel in FORWARD[target]:
            if not expect_ok(scn, c, db, "F", rel):
                return
        code, out = c.sql(db, f"""insert into auth.sessions(id,user_id,aal,not_after) values
 ('{SA2}','{A}','aal2',null),('{SA2B}','{A}','aal2',now()+interval '1 hour'),('{SA1}','{A}','aal1',null),
 ('{SAX}','{A}','aal2',now()-interval '1 minute'),('{SB2}','{B}','aal2',null);""")
        record(scn, "K0", "synthetic auth.sessions seeded (aal2, aal1, expired, other owner)", code == 0, out[-120:])
        check_err(scn, "K1", "aal1 session refused", broker(c, db, "check", A, SA1, 1, {}), "MST_DEVICE_SESSION_REQUIRED")
        check_err(scn, "K2", "expired aal2 session refused", broker(c, db, "check", A, SAX, 1, {}), "MST_DEVICE_SESSION_REQUIRED")
        check_err(scn, "K3", "session of owner B used for owner A refused", broker(c, db, "check", A, SB2, 1, {}), "MST_DEVICE_SESSION_REQUIRED")
        check_err(scn, "K4", "wrong epoch refused (PT409)", broker(c, db, "check", A, SA2, 2, {}), "MST_DEVICE_EPOCH_CHANGED")
        r = broker(c, db, "check", A, SA2, 1, {})
        record(scn, "K5", "valid aal2 session + current epoch: check ok", r[0] == 0 and r[1].splitlines()[-1:] == ["{}"], r[1][-80:])
        check_err(scn, "K6", "issue recover without enrolled envelope refused (PT404)",
                  broker(c, db, "issue", A, SA2, 1, {"id": "c0000000-0000-4000-8000-000000000001", "purpose": "recover",
                                                       "public_key": PUBKEY, "nonce_hash": NONCE}), "MST_RECOVERY_NOT_ENROLLED")
        ch1 = "c0000000-0000-4000-8000-000000000002"
        r = broker(c, db, "issue", A, SA2, 1, {"id": ch1, "purpose": "enroll", "public_key": PUBKEY, "nonce_hash": NONCE})
        record(scn, "K7", "issue enroll challenge", r[0] == 0, r[1][-80:])
        check_err(scn, "K8", "consume with wrong nonce refused",
                  broker(c, db, "consume", A, SA2, 1, {"id": ch1, "nonce_hash": NONCE2}), "MST_DEVICE_PROOF_REJECTED")
        check_err(scn, "K9", "consume from a different aal2 session of the same owner refused",
                  broker(c, db, "consume", A, SA2B, 1, {"id": ch1, "nonce_hash": NONCE}), "MST_DEVICE_PROOF_REJECTED")
        check_err(scn, "K10", "consume by owner B (own valid session) refused",
                  broker(c, db, "consume", B, SB2, 1, {"id": ch1, "nonce_hash": NONCE}), "MST_DEVICE_PROOF_REJECTED")
        r = broker(c, db, "consume", A, SA2, 1, {"id": ch1, "nonce_hash": NONCE})
        record(scn, "K11", "consume with exact session/epoch/nonce returns enroll purpose",
               r[0] == 0 and '"purpose": "enroll"' in r[1], r[1][-160:])
        check_err(scn, "K12", "replay of a consumed challenge refused",
                  broker(c, db, "consume", A, SA2, 1, {"id": ch1, "nonce_hash": NONCE}), "MST_DEVICE_PROOF_REJECTED")
        ch2 = "c0000000-0000-4000-8000-000000000003"
        broker(c, db, "issue", A, SA2, 1, {"id": ch2, "purpose": "enroll", "public_key": PUBKEY, "nonce_hash": NONCE})
        c.sql(db, f"update autotax_private.mst_vault_challenges_v1 set expires_at=now()-interval '1 second' where challenge_id='{ch2}';")
        check_err(scn, "K13", "expired challenge cannot be consumed",
                  broker(c, db, "consume", A, SA2, 1, {"id": ch2, "nonce_hash": NONCE}), "MST_DEVICE_PROOF_REJECTED")
        oks = 0
        for i in range(8):
            oks += broker(c, db, "issue", A, SA2, 1, {"id": f"d0000000-0000-4000-8000-00000000000{i}", "purpose": "enroll",
                                                       "public_key": PUBKEY, "nonce_hash": NONCE})[0] == 0
        r = broker(c, db, "issue", A, SA2, 1, {"id": "d0000000-0000-4000-8000-000000000009", "purpose": "enroll",
                                                "public_key": PUBKEY, "nonce_hash": NONCE})
        record(scn, "K14", "8 live challenges allowed (expired one purged), 9th refused PT429",
               oks == 8 and r[0] != 0 and "MST_DEVICE_CHALLENGE_LIMIT" in r[1], f"issued={oks} " + r[1][-100:])
        c.sql(db, "delete from autotax_private.mst_vault_challenges_v1;")
        check_err(scn, "K15", "save with malformed envelope refused by table check",
                  broker(c, db, "save", A, SA2, 1, {"envelope": "not-an-envelope"}), "violates check constraint")
        r1 = broker(c, db, "save", A, SA2, 1, {"envelope": ENV1})
        r2 = broker(c, db, "save", A, SA2, 1, {"envelope": ENV2})
        _, env = c.sql(db, f"select envelope from autotax_private.mst_vault_envelopes_v1 where user_id='{A}' and epoch=1;")
        record(scn, "K16", "save is first-writer-wins per (owner, epoch)", r1[0] == 0 and r2[0] == 0 and env == ENV1, env[:12])
        ch3 = "c0000000-0000-4000-8000-000000000004"
        broker(c, db, "issue", A, SA2, 1, {"id": ch3, "purpose": "recover", "public_key": PUBKEY, "nonce_hash": NONCE})
        r = broker(c, db, "consume", A, SA2, 1, {"id": ch3, "nonce_hash": NONCE})
        record(scn, "K17", "recover consume returns the owner's envelope", r[0] == 0 and ENV1 in r[1], r[1][-60:])
        r = broker(c, db, "rewrap", A, SA2, 1, {"expected": ENV1, "envelope": ENV3})
        _, env = c.sql(db, f"select envelope from autotax_private.mst_vault_envelopes_v1 where user_id='{A}' and epoch=1;")
        record(scn, "K18", "rewrap CAS v1->v3 applies", r[0] == 0 and env == ENV3, env[:12])
        r = broker(c, db, "rewrap", A, SA2, 1, {"expected": ENV1, "envelope": ENV2})
        _, env = c.sql(db, f"select envelope from autotax_private.mst_vault_envelopes_v1 where user_id='{A}' and epoch=1;")
        record(scn, "K19", "stale rewrap (expected v1) leaves newer v3 in place", r[0] == 0 and env == ENV3, env[:12])
        check_err(scn, "K20", "rewrap that does not increase version refused",
                  broker(c, db, "rewrap", A, SA2, 1, {"expected": ENV3, "envelope": ENV2}), "MST_DEVICE_INVALID_OPERATION")
        check_err(scn, "K21", "unknown op refused", broker(c, db, "drop", A, SA2, 1, {}), "MST_DEVICE_INVALID_OPERATION")
        for cid, role in (("K22", "authenticated"), ("K23", "service_role"), ("K24", "anon")):
            r = c.as_user(db, A if role == "authenticated" else None,
                          f"select public.autotax_vault_broker_v1('check','{A}','{SA2}',1,'{{}}'::jsonb);", role=role)
            check_err(scn, cid, f"{role} cannot execute broker RPC", r, "permission denied")
        r = c.as_user(db, None, "select count(*) from autotax_private.mst_vault_envelopes_v1;", role="autotax_vault_broker")
        check_err(scn, "K25", "broker role cannot read private envelope table directly", r, "permission denied")
        r = c.as_user(db, None, "select public.autotax_vault_snapshot_v2();", role="autotax_vault_broker")
        check_err(scn, "K26", "broker role cannot call owner V2 RPCs", r, "permission denied")
        # Epoch rotation: owner upgrades V2 (epoch 1->2); a challenge issued under epoch 1 dies.
        ch4 = "c0000000-0000-4000-8000-000000000005"
        broker(c, db, "issue", A, SA2, 1, {"id": ch4, "purpose": "enroll", "public_key": PUBKEY, "nonce_hash": NONCE})
        ident = f",'identity_iv','{IV}','identity_ciphertext','{CT2}'" if target == "production" else ""
        r = c.as_user(db, A, f"""select (public.autotax_vault_replace_v2(s, jsonb_build_array(
            jsonb_build_object('mst','1234567890','iv','{IV}','ciphertext','{CT2}'{ident}),
            jsonb_build_object('mst','1234567893','iv','{IV}','ciphertext','{CT2}')), false))->>'epoch' from (select public.autotax_vault_snapshot_v2() s) x;""")
        record(scn, "K27", "owner V2 upgrade rotates epoch to 2", r[0] == 0 and r[1].splitlines()[-1:] == ["2"], r[1][-60:])
        check_err(scn, "K28", "challenge from epoch 1 cannot be consumed after rotation",
                  broker(c, db, "consume", A, SA2, 1, {"id": ch4, "nonce_hash": NONCE}), "MST_DEVICE_EPOCH_CHANGED")
        # Session revocation between issue and consume.
        ch5 = "c0000000-0000-4000-8000-000000000006"
        broker(c, db, "issue", A, SA2, 2, {"id": ch5, "purpose": "enroll", "public_key": PUBKEY, "nonce_hash": NONCE})
        c.sql(db, f"delete from auth.sessions where id='{SA2}';")
        check_err(scn, "K29", "consume after session revocation refused",
                  broker(c, db, "consume", A, SA2, 2, {"id": ch5, "nonce_hash": NONCE}), "MST_DEVICE_SESSION_REQUIRED")
        # Account deletion cascades private broker rows.
        c.sql(db, f"delete from auth.users where id='{A}';")
        _, n = c.sql(db, f"select (select count(*) from autotax_private.mst_vault_envelopes_v1 where user_id='{A}')"
                         f"+(select count(*) from autotax_private.mst_vault_challenges_v1 where user_id='{A}');")
        record(scn, "K30", "account deletion cascades envelopes and challenges", n == "0", n)
    finally:
        c.stop()


def scenario_broker_lock(target):
    """Broker waits on the same per-owner advisory lock as the V2 writer (no interleaving)."""
    scn = f"{target}-broker-lock"
    c, db = fresh(scn, target)
    try:
        for rel in FORWARD[target]:
            if not expect_ok(scn, c, db, "F", rel):
                return
        c.sql(db, f"insert into auth.sessions(id,user_id,aal) values ('{SA2}','{A}','aal2');")
        holder = subprocess.Popen(c.args(db), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True, encoding="utf-8")
        holder.stdin.write(f"begin; select pg_advisory_xact_lock(hashtextextended('mst-vault:{A}',0)); select pg_sleep(6); commit;\n")
        holder.stdin.flush()
        time.sleep(1.5)
        t0 = time.time()
        r = c.as_user(db, None, f"set local lock_timeout='2s'; select public.autotax_vault_broker_v1('check','{A}','{SA2}',1,'{{}}'::jsonb);",
                      role="autotax_vault_broker")
        dt = time.time() - t0
        record(scn, "K31", "broker blocks on owner lock held by a V2 writer (lock_timeout fires)",
               r[0] != 0 and "lock timeout" in r[1] and dt >= 1.8, f"{dt:.2f}s " + r[1][-100:])
        holder.communicate(timeout=30)
        r = broker(c, db, "check", A, SA2, 1, {})
        record(scn, "K32", "broker proceeds after the writer commits", r[0] == 0, r[1][-60:])
    finally:
        c.stop()


GUARD_FWD, GUARD_RB = "cc1/04-truncate-epoch-guard.sql", "cc1/04-truncate-epoch-guard-rollback.sql"
D = "dddddddd-dddd-4ddd-8ddd-dddddddddddd"


def v2_replace(c, db, target, rotate=False):
    ident = f",'identity_iv','{IV}','identity_ciphertext','{CT2}'" if target == "production" else ""
    return c.as_user(db, A, f"""select (public.autotax_vault_replace_v2(s, jsonb_build_array(
        jsonb_build_object('mst','1234567890','iv','{IV}','ciphertext','{CT2}'{ident}),
        jsonb_build_object('mst','1234567893','iv','{IV}','ciphertext','{CT2}')), {str(rotate).lower()}))->>'epoch'
        from (select public.autotax_vault_snapshot_v2() s) x;""")


def scenario_guard(target):
    """CC1 proposal cc1/04: TRUNCATE and direct epoch guard. Adversarial checks with legitimate controls."""
    scn = f"{target}-cc1-guard"
    if not os.path.exists(bpath(*GUARD_FWD.split("/"))):
        record(scn, "T", "cc1/04 guard not in this bundle", False, "NOT_RUN")
        return
    c, db = fresh(scn, target)
    counts = ("select (select count(*) from public.addon_mst_password_v118)||'/'||(select count(*) from public.addon_profiles)"
              "||'/'||(select count(*) from auth.users);")
    try:
        for rel in FORWARD[target]:
            if not expect_ok(scn, c, db, "F", rel):
                return
        pre_list = must(c, db, SCHEMA_LIST).splitlines()
        r = c.as_user(db, None, f"update public.addon_profiles set mst_vault_epoch=5 where user_id='{A}' returning mst_vault_epoch;\nrollback;",
                      role="service_role")
        record(scn, "T0", "baseline without guard: service_role can rewrite epoch (rolled back; proves the gap)",
               r[0] == 0 and "5" in r[1].splitlines(), r[1][-80:])
        if not expect_ok(scn, c, db, "T1", GUARD_FWD):
            return
        expect_refused(scn, c, db, "T2", GUARD_FWD, "duplicate apply")
        base = must(c, db, counts)
        check_err(scn, "T3", "service_role TRUNCATE addon_mst_password_v118 refused",
                  c.as_user(db, None, "truncate public.addon_mst_password_v118;", role="service_role"), "MST_VAULT_TRUNCATE_FORBIDDEN")
        check_err(scn, "T4", "service_role TRUNCATE addon_profiles ... CASCADE refused",
                  c.as_user(db, None, "truncate public.addon_profiles cascade;", role="service_role"), "MST_VAULT_TRUNCATE_FORBIDDEN")
        if target == "production":
            check_err(scn, "T5", "service_role TRUNCATE autotax_tendoo_identity_v1 refused",
                      c.as_user(db, None, "truncate public.autotax_tendoo_identity_v1;", role="service_role"),
                      "MST_VAULT_TRUNCATE_FORBIDDEN")
        check_err(scn, "T6", "owner-level TRUNCATE auth.users CASCADE refused when it reaches vault tables",
                  c.sql(db, "truncate auth.users cascade;"), "MST_VAULT_TRUNCATE_FORBIDDEN")
        after = must(c, db, counts)
        record(scn, "T7", "row counts unchanged after refused TRUNCATEs", after == base, f"{base} -> {after}")
        check_err(scn, "T8", "service_role cannot pre-raise epoch 1->5 (would seal owner / forge broker epoch)",
                  c.as_user(db, None, f"update public.addon_profiles set mst_vault_epoch=5 where user_id='{A}';", role="service_role"),
                  "MST_VAULT_EPOCH_IMMUTABLE")
        r = v2_replace(c, db, target)
        record(scn, "T9", "legitimate owner V2 upgrade still raises epoch 1->2", r[0] == 0 and r[1].splitlines()[-1:] == ["2"], r[1][-80:])
        check_err(scn, "T10", "service_role cannot lower epoch 2->1 (would unseal legacy writers / revive epoch-1 envelopes)",
                  c.as_user(db, None, f"update public.addon_profiles set mst_vault_epoch=1 where user_id='{A}';", role="service_role"),
                  "MST_VAULT_EPOCH_IMMUTABLE")
        check_err(scn, "T11", "service_role cannot delete the profile of a live upgraded account (epoch reset)",
                  c.as_user(db, None, f"delete from public.addon_profiles where user_id='{A}';", role="service_role"),
                  "MST_VAULT_EPOCH_IMMUTABLE")
        check_err(scn, "T12", "service_role cannot move an upgraded profile to another user_id",
                  c.as_user(db, None, f"update public.addon_profiles set user_id='{C}' where user_id='{A}';", role="service_role"),
                  "MST_VAULT_OWNER_IMMUTABLE")
        c.sql(db, f"insert into auth.users(id,email,email_confirmed_at) values ('{D}','fixture-d@example.invalid',now());")
        check_err(scn, "T13", "new profile with forged epoch 3 refused",
                  c.as_user(db, None, f"insert into public.addon_profiles(user_id,email,mst_vault_epoch) values ('{D}','fixture-d@example.invalid',3);",
                            role="service_role"), "MST_VAULT_EPOCH_IMMUTABLE")
        r = c.as_user(db, None, f"insert into public.addon_profiles(user_id,email) values ('{D}','fixture-d@example.invalid');", role="service_role")
        record(scn, "T14", "control: new profile at default epoch 1 allowed", r[0] == 0, r[1][-120:])
        r = c.as_user(db, None, f"update public.addon_profiles set email='fixture-a2@example.invalid' where user_id='{A}' returning mst_vault_epoch;",
                      role="service_role")
        record(scn, "T15", "control: non-epoch profile update of an upgraded account allowed", r[0] == 0 and r[1].splitlines()[-1:] == ["2"], r[1][-80:])
        r = c.as_user(db, None, f"delete from public.addon_profiles where user_id='{D}' returning 1;", role="service_role")
        record(scn, "T16", "control: deleting an epoch-1 unsealed profile still allowed", r[0] == 0, r[1][-80:])
        r = v2_replace(c, db, target, rotate=True)
        record(scn, "T17", "legitimate rotation still raises epoch 2->3", r[0] == 0 and r[1].splitlines()[-1:] == ["3"], r[1][-80:])
        r = c.as_user(db, B, f"insert into public.addon_mst_password_v118(user_id,mst,iv,ciphertext) values ('{B}','1234567891','{IV}','{CT}');")
        record(scn, "T18", "control: pre-upgrade legacy client write of another owner still allowed", r[0] == 0, r[1][-120:])
        code, out = c.sql(db, f"delete from auth.users where id='{A}';")
        _, left = c.sql(db, f"select (select count(*) from public.addon_profiles where user_id='{A}')"
                            f"+(select count(*) from public.addon_mst_password_v118 where user_id='{A}');")
        record(scn, "T19", "account deletion still cascades profile and vault rows through both guards",
               code == 0 and left == "0", f"exit={code} left={left} " + out[-120:])
        if not expect_ok(scn, c, db, "T20", GUARD_RB):
            return
        post_list = must(c, db, SCHEMA_LIST).splitlines()
        missing, extra = sorted(set(pre_list) - set(post_list)), sorted(set(post_list) - set(pre_list))
        record(scn, "T21", "guard rollback restores the exact pre-guard schema inventory", not missing and not extra,
               f"missing={missing[:3]} extra={extra[:3]}")
        r = c.as_user(db, None, "truncate public.addon_mst_password_v118;", role="service_role")
        record(scn, "T22", "after guard rollback the TRUNCATE gap reappears (proves the guard is what blocked it)",
               r[0] == 0, r[1][-120:])
    finally:
        c.stop()


V128_SIG = "public.autotax_mst_consent_decide_v128(text,boolean)"


def scenario_v128_lock(target):
    """A4 review-only v128 owner-lock delta: guarded forward, serialization with v115/v129 owner lock, exact rollback."""
    scn = f"{target}-v128-lock"
    c, db = fresh(scn, target)
    md5q = f"select md5(pg_get_functiondef(to_regprocedure('{V128_SIG}')));"
    try:
        for rel in FORWARD[target]:
            if not expect_ok(scn, c, db, "F", rel):
                return
        pre = must(c, db, md5q)
        record(scn, "V0", "v128 preimage fingerprint equals A4 guard fd05b501...", pre == "fd05b5018fb98cb405320f762ad9d1e8", pre)
        if not expect_ok(scn, c, db, "V1", "review-only/v128-owner-lock-forward.sql"):
            return
        expect_refused(scn, c, db, "V2", "review-only/v128-owner-lock-forward.sql", "duplicate apply")
        holder = subprocess.Popen(c.args(db), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  text=True, encoding="utf-8")
        holder.stdin.write(f"begin; select pg_advisory_xact_lock(hashtextextended('{A}',0)); select pg_sleep(6); commit;\n")
        holder.stdin.flush()
        time.sleep(1.5)
        t0 = time.time()
        r = c.as_user(db, A, "set local lock_timeout='2s'; select public.autotax_mst_consent_decide_v128('1234567891', false);")
        dt = time.time() - t0
        record(scn, "V3", "v128 decide waits on the per-owner lock used by v115/v129 (lock_timeout fires)",
               r[0] != 0 and "lock timeout" in r[1] and dt >= 1.8, f"{dt:.2f}s " + r[1][-100:])
        holder.communicate(timeout=30)
        r = c.as_user(db, A, "select public.autotax_mst_consent_decide_v128('1234567891', false);")
        record(scn, "V4", "v128 decide (deny) succeeds after the lock is released", r[0] == 0 and '"allowed": false' in r[1], r[1][-120:])
        if not expect_ok(scn, c, db, "V5", "review-only/v128-owner-lock-rollback.sql"):
            return
        post = must(c, db, md5q)
        record(scn, "V6", "v128 rollback restores the exact preimage fingerprint", post == pre, post)
    finally:
        c.stop()


def main():
    global logf
    os.makedirs(os.path.join(OUT, "lab"), exist_ok=True)
    logf = open(os.path.join(OUT, "raw-run.log"), "w", encoding="utf-8", newline="\n")
    v = subprocess.run([os.path.join(PG_BIN, "postgres"), "--version"], capture_output=True, text=True).stdout.strip()
    log(f"runtime: {v}; bundle={BUNDLE}; fixture={FIXTURE}; started {time.strftime('%Y-%m-%dT%H:%M:%S%z')}")
    plan = []
    for t in ("production", "staging"):
        plan += [(f"{t}-forward", scenario_forward, t), (f"{t}-concurrency", scenario_concurrency, t),
                 (f"{t}-rollback", scenario_rollback, t), (f"{t}-after-use", scenario_after_use, t),
                 (f"{t}-broker", scenario_broker, t), (f"{t}-broker-lock", scenario_broker_lock, t),
                 (f"{t}-v128-lock", scenario_v128_lock, t), (f"{t}-cc1-guard", scenario_guard, t)]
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


main()
