"""CC1 tests for cc1/08 legal-consent backend migration on isolated PG17 (A6 synthetic checkout fixture).

Fixture: A6 setup.sql + production-body-fixture.sql (+ CC1 pgcrypto shim already in that copy) + A6 read-only
production-rpc-snapshot.sql. CC1 ADAPTED fixture line: auth.sessions gains Supabase's not_after column.
Runs A6's own production-body-tests.sql RAW against the CC1 migration, then CC1 L* cases (inert default, legacy
compatibility, roles, expired session, concurrent confirm, immutability, account deletion, rollback/disable).
usage: legal_tests.py <pg_bin> <a6_src_dir> <bundle_dir> <out_dir>
"""
import json
import os
import shutil
import subprocess
import sys
import time

PG_BIN, A6, BUNDLE, OUT = sys.argv[1:5]
for k in list(os.environ):
    if k.startswith("PG"):
        del os.environ[k]
os.makedirs(OUT, exist_ok=True)
logf = open(os.path.join(OUT, "legal-tests.log"), "w", encoding="utf-8", newline="\n")
results = []
FWD = os.path.join(BUNDLE, "cc1", "08-legal-consent-backend.sql")
RB = os.path.join(BUNDLE, "cc1", "08-legal-consent-backend-rollback-before-use.sql")
DIS = os.path.join(BUNDLE, "cc1", "08-legal-consent-backend-disable.sql")
U1, U2 = "00000000-0000-4000-8000-0000000000c1", "00000000-0000-4000-8000-0000000000c2"
S1, S1X, S2 = "10000000-0000-4000-8000-0000000000c1", "10000000-0000-4000-8000-0000000000cf", "10000000-0000-4000-8000-0000000000c2"
DIGEST = """select md5(string_agg(x,E'\\n' order by x)) from (
 select 'fn '||n.nspname||'.'||p.proname||'('||pg_get_function_identity_arguments(p.oid)||') '||md5(pg_get_functiondef(p.oid))||' '||coalesce(p.proacl::text,'default') x
 from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname not in ('pg_catalog','information_schema') and n.nspname not like 'pg_toast%'
 union all select 'rel '||c.oid::regclass||' '||c.relkind::text||' '||coalesce(c.relacl::text,'default') from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname not in ('pg_catalog','information_schema') and n.nspname not like 'pg_toast%'
 union all select 'nsp '||nspname||' '||coalesce(nspacl::text,'') from pg_namespace where nspname not like 'pg_%' and nspname<>'information_schema'
 union all select 'trg '||tgrelid::regclass||'.'||tgname from pg_trigger where not tgisinternal
) s;"""
LEGACY_FP = """select string_agg(p.oid::regprocedure||' '||md5(pg_get_functiondef(p.oid))||' '||coalesce(p.proacl::text,'default'),';' order by 1)
 from pg_proc p where p.proname in ('autotax_create_package_order_v200','autotax_create_cloud_order_v1','autotax_tendoo_checkout_v127','autotax_tendoo_checkout_v126');"""


def log(m):
    logf.write(m.rstrip("\n") + "\n")
    logf.flush()


def record(scn, cid, desc, ok, detail=""):
    results.append({"scenario": scn, "id": cid, "desc": desc, "status": "PASS" if ok else "FAIL", "detail": str(detail)[:600]})
    log(f"### RESULT {scn} {cid} {'PASS' if ok else 'FAIL'} :: {desc} :: {str(detail)[:400]}")
    print(f"{'PASS' if ok else 'FAIL'} {scn} {cid} {desc}")


class Cl:
    def __init__(self, name, port):
        self.port = port
        self.dir = os.path.join(OUT, "lab", f"{name}-{port}")
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        self.data = os.path.join(self.dir, "db")
        subprocess.run([os.path.join(PG_BIN, "initdb"), "-D", self.data, "-U", "postgres", "-A", "trust", "--no-locale", "-E", "UTF8"],
                       check=True, capture_output=True)
        with open(os.path.join(self.data, "pg_hba.conf"), "w") as h:
            h.write("host all all 127.0.0.1/32 trust\n")
        with open(os.path.join(self.data, "postgresql.auto.conf"), "a") as h:
            h.write(f"listen_addresses = '127.0.0.1'\nport = {port}\nmax_connections = 30\n")
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.data, "-l", os.path.join(self.dir, "server.log"), "-w", "start"],
                       check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)

    def stop(self):
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.data, "-m", "fast", "-w", "stop"], capture_output=True)
        shutil.rmtree(self.dir, ignore_errors=True)

    def args(self):
        return [os.path.join(PG_BIN, "psql"), "-h", "127.0.0.1", "-p", str(self.port), "-U", "postgres", "-d", "postgres",
                "-X", "-q", "-v", "ON_ERROR_STOP=1", "-At"]

    def file(self, path):
        p = subprocess.run(self.args() + ["-f", path], capture_output=True, text=True, encoding="utf-8")
        log(f"$ psql -f {os.path.basename(path)} -> exit {p.returncode}\n{p.stdout}{p.stderr}")
        return p.returncode, (p.stdout + p.stderr).replace("\r\n", "\n")

    def sql(self, text, timeout=60):
        p = subprocess.run(self.args(), input=text, capture_output=True, text=True, encoding="utf-8", timeout=timeout)
        log(f"$ psql <<SQL\n{text.strip()}\nSQL -> exit {p.returncode}\n{p.stdout}{p.stderr}")
        return p.returncode, (p.stdout + p.stderr).replace("\r\n", "\n").strip()

    def must(self, q):
        code, out = self.sql(q)
        if code != 0 or "ERROR" in out:
            raise RuntimeError(f"evidence query failed: {out[-300:]}")
        return out

    def as_user(self, uid, sid, body, role="authenticated"):
        pre = (f"begin;\nset local role {role};\nselect set_config('test.uid','{uid or ''}',true);\n"
               f"select set_config('test.sid','{sid or ''}',true);\n")
        return self.sql(pre + body + "\ncommit;\n")


def fresh(name, port):
    c = Cl(name, port)
    for f in ("setup.sql", "production-body-fixture.sql"):
        code, out = c.file(os.path.join(A6, f))
        if code:
            raise RuntimeError(f"{f}: {out[-300:]}")
    # CC1 ADAPTED: Supabase auth.sessions has not_after (expiry); A6's synthetic table omits it.
    c.must("alter table auth.sessions add column not_after timestamptz;")
    code, out = c.file(os.path.join(A6, "production-rpc-snapshot.sql"))
    if code:
        raise RuntimeError(f"snapshot: {out[-300:]}")
    # Synthetic API-role grants needed for authenticated to reach legacy/public objects in this fixture.
    c.must("grant usage on schema auth, public to anon, authenticated, service_role;"
           "grant execute on all functions in schema auth to anon, authenticated, service_role;")
    return c


def err_is(res, needle):
    code, out = res
    return code != 0 and needle in out


def seed(c):
    c.must(f"""insert into auth.users(id,raw_user_meta_data) values('{U1}','{{}}'),('{U2}','{{}}');
insert into auth.sessions(id,user_id,not_after) values('{S1}','{U1}',null),('{S1X}','{U1}',now()-interval '1 minute'),('{S2}','{U2}',null);
insert into public.addon_package_catalog values('MST30','mst',15000,1,30,true,null);
insert into public.autotax_tendoo_plans_v125 values('TENDOO365',90000,365,'tendoo_import_stock',true);
insert into public.addon_usage_modes values('{U1}','mst');
insert into public.addon_mst_assignments values('{U1}','0000000000');
select 1;""")


def forward_suite():
    scn = "legal-forward"
    c = fresh(scn, 55841)
    try:
        pre_legacy = c.must(LEGACY_FP)
        code, out = c.file(FWD)
        record(scn, "L1", "cc1/08 forward applies in one transaction", code == 0, out[-200:])
        if code:
            return
        code, out = c.file(FWD)
        record(scn, "L2", "duplicate apply refused by preimage gate", code != 0 and "already present" in out, out[-160:])
        record(scn, "L3", "legacy checkout RPC bodies + ACL unchanged by forward", c.must(LEGACY_FP) == pre_legacy)
        # A6's own cases first: they insert their own synthetic rows inside a transaction that is rolled back.
        code, out = c.file(os.path.join(A6, "production-body-tests.sql"))
        record(scn, "L9", "A6 production-body-tests.sql RAW against the CC1 migration (15 grouped cases)",
               code == 0 and "15 grouped production-body cases passed" in out, out[-200:])
        seed(c)
        r_anon = c.as_user(None, None, "select coalesce(public.autotax_legal_policy_current_v1()::text,'NULL');", role="anon")
        r_auth = c.as_user(U1, S1, "select coalesce(public.autotax_legal_policy_current_v1()::text,'NULL');")
        record(scn, "L4", "inert default: status RPC returns null for anon and authenticated (no policy enabled)",
               r_anon[0] == 0 and r_anon[1].splitlines()[-1] == "NULL" and r_auth[1].splitlines()[-1] == "NULL",
               f"{r_anon[1][-40:]} | {r_auth[1][-40:]}")
        record(scn, "L5", "inert default: quote refused legal_policy_not_current (nothing confirmable against a draft)",
               err_is(c.as_user(U1, S1, "select public.autotax_legal_quote_v1('package','MST30',null,null,null,'capacity','DRAFT');"),
                      "legal_policy_not_current"))
        r = c.as_user(U1, S1, "select public.autotax_tendoo_checkout_v127('0000000000',null,null)->>'success';")
        record(scn, "L6", "old-client compatibility: legacy Tendoo checkout v127 still creates an order as authenticated",
               r[0] == 0 and r[1].splitlines()[-1] == "true", r[1][-160:])
        r = c.as_user(U1, S1, "select public.autotax_create_package_order_v200('MST30',null,null,'capacity')->>'success';")
        record(scn, "L7", "old-client compatibility: legacy package order v200 still creates an order as authenticated",
               r[0] == 0 and r[1].splitlines()[-1] == "true", r[1][-160:])
        roles = c.must("""select has_function_privilege('anon','public.autotax_legal_quote_v1(text,text,text,text,uuid,text,text)','EXECUTE')
 ||','||has_function_privilege('anon','public.autotax_legal_confirm_v1(uuid,text,boolean)','EXECUTE')
 ||','||has_function_privilege('service_role','public.autotax_legal_confirm_v1(uuid,text,boolean)','EXECUTE')
 ||','||has_function_privilege('authenticated','autotax_legal_private.record_checkout(text,text,uuid,jsonb,boolean)','EXECUTE')
 ||','||has_schema_privilege('authenticated','autotax_legal_private','USAGE')
 ||','||has_table_privilege('authenticated','autotax_legal_private.receipts','SELECT')
 ||','||has_table_privilege('service_role','autotax_legal_private.receipts','INSERT');""")
        record(scn, "L8", "role isolation: anon/service_role cannot quote/confirm; no API role reaches legal tables/record_checkout",
               roles == "false,false,false,false,false,false,false", roles)
        # Enable a synthetic policy (test-only row, committed) for the remaining behaviour.
        c.must("insert into autotax_legal_private.policy_versions(version,terms_sha256,privacy_sha256,payment_sha256,enabled) "
               "values('CC1-SYNTH-1',repeat('c',64),repeat('d',64),repeat('e',64),true); select 1;")
        r = c.as_user(U1, S1, "select public.autotax_legal_policy_current_v1()->>'version';")
        record(scn, "L10", "status RPC exposes only the enabled version + hashes", r[1].splitlines()[-1:] == ["CC1-SYNTH-1"], r[1][-80:])
        record(scn, "L11", "CC1 hardening: expired Auth session (not_after in the past) cannot quote",
               err_is(c.as_user(U1, S1X, "select public.autotax_legal_quote_v1('package','MST30',null,null,null,'capacity','CC1-SYNTH-1');"),
                      "legal_session_required"))
        q = c.as_user(U1, S1, "select public.autotax_legal_quote_v1('package','MST30',null,null,null,'capacity','CC1-SYNTH-1')->>'quote_id';")
        qid = q[1].splitlines()[-1]
        n0 = c.must("select count(*) from public.addon_orders;")
        procs = []
        for _ in range(2):
            pre = (f"begin;\nset local role authenticated;\nselect set_config('test.uid','{U1}',true);\n"
                   f"select set_config('test.sid','{S1}',true);\nselect pg_sleep(0.3);\n"
                   f"select public.autotax_legal_confirm_v1('{qid}','CC1-SYNTH-1',true)->>'receipt_id';\ncommit;\n")
            procs.append(subprocess.Popen(c.args(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                          text=True, encoding="utf-8"))
            procs[-1].stdin.write(pre)
            procs[-1].stdin.close()
        outs = [p.communicate(timeout=60) for p in procs]
        log(f"concurrent confirm outputs: {outs}")
        rids = [o[0].strip().splitlines()[-1] if o[0].strip() else "" for o in outs]
        n1 = c.must("select count(*) from public.addon_orders;")
        nr = c.must(f"select count(*) from autotax_legal_private.receipts where id='{rids[0]}';")
        record(scn, "L12", "two concurrent confirms of one quote: one order, one receipt, both callers get the same receipt",
               all(p.returncode == 0 for p in procs) and rids[0] == rids[1] and rids[0] and int(n1) == int(n0) + 1 and nr == "1",
               f"rids={rids} orders {n0}->{n1}")
        record(scn, "L13", "policy registry immutable (hash rewrite refused)",
               err_is(c.sql("update autotax_legal_private.policy_versions set terms_sha256=repeat('e',64) where version='CC1-SYNTH-1';"),
                      "legal_version_immutable"))
        record(scn, "L14", "only one enabled policy at a time",
               err_is(c.sql("insert into autotax_legal_private.policy_versions values('CC1-SYNTH-2',repeat('c',64),repeat('d',64),repeat('e',64),true);"),
                      "legal_one_active_policy"))
        record(scn, "L15", "rollback-before-use refuses once receipts exist (data-preserving)",
               err_is(c.file(RB), "already used"))
        # Account deletion: receipts/quotes of the deleted account cascade; other accounts untouched.
        c.as_user(U2, S2, "select 1;")
        before_other = c.must(f"select count(*) from autotax_legal_private.receipts where owner_id<>'{U1}';")
        code, out = c.sql(f"delete from public.addon_orders where user_id='{U1}'; delete from auth.users where id='{U1}';")
        left = c.must(f"select (select count(*) from autotax_legal_private.receipts where owner_id='{U1}')"
                      f"+(select count(*) from autotax_legal_private.quotes where owner_id='{U1}');")
        record(scn, "L16", "legitimate account deletion cascades the account's receipts/quotes; others untouched",
               code == 0 and left == "0" and c.must(f"select count(*) from autotax_legal_private.receipts where owner_id<>'{U1}';") == before_other,
               f"exit={code} left={left} {out[-120:]}")
        nrec = c.must("select count(*) from autotax_legal_private.receipts;")
        code, out = c.file(DIS)
        r = c.as_user(U2, S2, "select coalesce(public.autotax_legal_policy_current_v1()::text,'NULL');")
        record(scn, "L17", "disable (after use): status null, receipts kept, authenticated loses quote/confirm",
               code == 0 and r[1].splitlines()[-1] == "NULL" and c.must("select count(*) from autotax_legal_private.receipts;") == nrec
               and err_is(c.as_user(U2, S2, "select public.autotax_legal_quote_v1('package','MST30',null,null,null,'capacity','CC1-SYNTH-1');"),
                          "permission denied"), out[-160:])
        c.must("insert into public.addon_mst_assignments values('" + U2 + "','0000000001'); insert into public.addon_usage_modes values('" + U2 + "','mst'); select 1;")
        r = c.as_user(U2, S2, "select public.autotax_tendoo_checkout_v127('0000000001',null,null)->>'success';")
        record(scn, "L18", "after disable the legacy checkout path still works (clients fall back)", r[0] == 0 and r[1].splitlines()[-1] == "true", r[1][-120:])
        record(scn, "L19", "legacy checkout RPC bodies + ACL unchanged after disable", c.must(LEGACY_FP) == pre_legacy)
    finally:
        c.stop()


def rollback_suite():
    scn = "legal-rollback"
    c = fresh(scn, 55843)
    try:
        pre = c.must(DIGEST)
        code, out = c.file(FWD)
        if code:
            record(scn, "R0", "forward", False, out[-200:])
            return
        code, out = c.file(RB)
        record(scn, "R1", "rollback-before-use applies", code == 0, out[-200:])
        record(scn, "R2", "rollback restores the exact pre-forward schema/ACL/trigger digest", c.must(DIGEST) == pre)
        code, out = c.file(RB)
        record(scn, "R3", "second rollback refused by its preimage gate", code != 0 and "not present" in out, out[-120:])
        code, out = c.file(FWD)
        record(scn, "R4", "forward re-applies cleanly after rollback", code == 0, out[-200:])
        c2 = fresh(scn + "-drift", 55845)
        try:
            # Drifted target: legacy v127 replaced by tax@650c4fde body (pre-A6 snapshot) -> forward must refuse.
            code, out = c2.file(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "writer-audit-r2", "src",
                                             "tax-650c4fde-tendoo_checkout_v127.sql"))
            code, out = c2.file(FWD)
            record(scn, "R5", "forward refuses a target whose legacy checkout body differs from the reviewed snapshot",
                   code != 0 and "does not match the reviewed snapshot" in out, out[-200:])
        finally:
            c2.stop()
    finally:
        c.stop()


v = subprocess.run([os.path.join(PG_BIN, "postgres"), "--version"], capture_output=True, text=True).stdout.strip()
log(f"runtime {v}; started {time.strftime('%Y-%m-%dT%H:%M:%S%z')}")
for fn in (forward_suite, rollback_suite):
    try:
        fn()
    except Exception as e:  # noqa: BLE001
        record(fn.__name__, "ERR", "suite crashed", False, repr(e))
json.dump({"runtime": v, "results": results}, open(os.path.join(OUT, "legal-results.json"), "w", encoding="utf-8"), indent=1)
p = sum(r["status"] == "PASS" for r in results)
print(f"TOTAL PASS={p} FAIL={len(results) - p}")
log(f"TOTAL PASS={p} FAIL={len(results) - p}")
shutil.rmtree(os.path.join(OUT, "lab"), ignore_errors=True)
