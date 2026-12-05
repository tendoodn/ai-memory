"""CC1 real Trial behaviour tests on isolated PG17 (catalog-faithful fixture + CC1 candidate FORWARD).

Calls the EXACT forward Trial routines as the API roles would (authenticated with JWT claims; postgres for the
private auto path), checks every row they write, eligibility limits, atomicity, concurrency, ACL and the
Trial rollback. Synthetic users only.

usage: trial_tests.py <pg_bin> <bundle_dir> <fixture_dir> <out_dir>
"""
import json
import os
import shutil
import subprocess
import sys
import time

PG_BIN, BUNDLE, FIXTURE, OUT = sys.argv[1:5]
for k in list(os.environ):
    if k.startswith("PG"):
        del os.environ[k]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
logf = open(os.path.join(OUT, "trial-tests.log"), "w", encoding="utf-8")
results = []
FORWARD = {
    "production": ["production/02-v2-and-fence-atomic.sql", "production/03-broker-acl-review.sql",
                   "trial/production/forward.sql", "cc1/04-truncate-epoch-guard.sql"],
    "staging": ["staging/01-v129.sql", "upstream/20261203190000_autotax_vault_v2_writer_fence.sql",
                "staging/03-broker-acl-review.sql", "trial/staging/forward.sql", "cc1/04-truncate-epoch-guard.sql"],
}
PRE = {"production": {"addon_start_dual_trial": "f0640cc09f925b029db396c40719de6e",
                      "auto_dual_trial_v121": "40ddc0f9801905a1fa617d7e22b346cb"},
       "staging": {"addon_start_dual_trial": "652c2bb968db650cf4bfdd663b5856c2"}}
POST = {"production": {"addon_start_dual_trial": "e5388b8dedd16a22bc2d6b60025ae594",
                       "auto_dual_trial_v121": "1a761ab80c4de74d09edd95520d58f0f"},
        "staging": {"addon_start_dual_trial": "3d10432018228ecd91d798f385d18214"}}


def U(n):
    return f"7a000000-0000-4000-8000-{n:012d}"


def log(m):
    logf.write(m.rstrip("\n") + "\n")
    logf.flush()


def record(scn, cid, desc, ok, detail=""):
    results.append({"scenario": scn, "id": cid, "desc": desc, "status": "PASS" if ok else "FAIL",
                    "detail": str(detail)[:500]})
    log(f"### RESULT {scn} {cid} {'PASS' if ok else 'FAIL'} :: {desc} :: {str(detail)[:300]}")
    print(f"{'PASS' if ok else 'FAIL'} {scn} {cid} {desc}")


class C:
    def __init__(self, name, port):
        self.port = port
        self.dir = os.path.join(OUT, "lab", f"{name}-{port}")
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        self.data = os.path.join(self.dir, "db")
        subprocess.run([os.path.join(PG_BIN, "initdb"), "-D", self.data, "-U", "postgres", "-A", "trust",
                        "--no-locale", "-E", "UTF8"], check=True, capture_output=True)
        open(os.path.join(self.data, "pg_hba.conf"), "w").write("host all all 127.0.0.1/32 trust\n")
        open(os.path.join(self.data, "postgresql.auto.conf"), "a").write(
            f"listen_addresses='127.0.0.1'\nport={port}\nmax_connections=30\n")
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.data, "-l", os.path.join(self.dir, "server.log"),
                        "-w", "start"], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)

    def argv(self, db="t"):
        return [os.path.join(PG_BIN, "psql"), "-h", "127.0.0.1", "-p", str(self.port), "-U", "postgres", "-d", db,
                "-X", "-q", "-At", "-v", "ON_ERROR_STOP=1"]

    def sql(self, text, db="t"):
        p = subprocess.run(self.argv(db), input=text, capture_output=True, text=True, encoding="utf-8", timeout=60)
        out = (p.stdout + p.stderr).strip()
        log(f"$ psql <<SQL\n{text.strip()[:1500]}\nSQL -> exit {p.returncode}\n{out}")
        return p.returncode, out

    def must(self, text):
        code, out = self.sql(text)
        if code:
            raise RuntimeError(out[-500:])
        return out

    def file(self, path):
        p = subprocess.run(self.argv() + ["-f", path], capture_output=True, text=True, encoding="utf-8")
        log(f"$ psql -f {path} -> exit {p.returncode}\n{(p.stdout + p.stderr).strip()[-1500:]}")
        if p.returncode:
            raise RuntimeError(f"{path}: {p.stderr[-500:]}")

    def as_user(self, uid, body, role="authenticated"):
        claims = json.dumps({"sub": uid, "role": role}) if uid else ""
        return self.sql(f"begin;\nset local role {role};\nselect set_config('request.jwt.claims', '{claims}', true);\n"
                        f"{body}\ncommit;")

    def stop(self):
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.data, "-m", "fast", "-w", "stop"],
                       capture_output=True)
        shutil.rmtree(self.dir, ignore_errors=True)


def build(c, target, forward=True):
    subprocess.run(c.argv("postgres") + ["-c", "create database t;"], check=True, capture_output=True)
    c.file(os.path.join(FIXTURE, f"{target}-fixture.sql"))
    if forward:
        for rel in FORWARD[target]:
            c.file(os.path.join(BUNDLE, *rel.split("/")))
    c.file(os.path.join(HERE, "trial-stubs.sql"))
    users = ",".join(f"('{U(i)}','{e}')" for i, e in [
        (1, "new1@example.invalid"), (2, "  NEW2@Example.Invalid "), (3, "new2@example.invalid"),
        (4, "paid@example.invalid"), (5, "revoked@example.invalid"), (6, "mode@example.invalid"),
        (7, "auto@example.invalid"), (8, "admin@example.invalid"), (9, "race@example.invalid"),
        (10, "claimed@example.invalid"), (11, "catalog@example.invalid"), (13, "auto2@example.invalid")])
    c.must(f"insert into auth.users(id,email) values {users},('{U(12)}',null);")
    c.must(f"""set session_replication_role = replica;
insert into public.addon_package_lots(user_id,package_code,family,quantity,remaining,price_snapshot,grant_kind)
 values ('{U(4)}','PAID1','invoice',10,10,1000,'paid');
reset session_replication_role;
insert into public.addon_package_revocations(user_id) values ('{U(5)}');
insert into public.addon_usage_modes(user_id,mode) values ('{U(6)}','invoice');
insert into public.addon_admins(user_id) values ('{U(8)}');
insert into public.addon_trial_claims(user_id,email_normalized) values ('{U(10)}','old-claim@example.invalid');""")


def snapshot(c, uid):
    return c.must(f"""select json_build_object(
 'lots',(select json_agg(json_build_object('code',package_code,'family',family,'q',quantity,'r',remaining,
    'price',price_snapshot,'kind',grant_kind,'days',round(extract(epoch from expires_at-starts_at)/86400))
    order by package_code) from public.addon_package_lots where user_id='{uid}'),
 'registry',(select json_agg(email_normalized) from public.addon_trial_email_registry where first_user_id='{uid}'),
 'mode',(select mode from public.addon_usage_modes where user_id='{uid}'),
 'audit',(select json_agg(action order by id) from public.addon_audit_logs where target_user_id='{uid}'));""")


def forward_tests(target, port):
    scn = f"{target}-trial"
    c = C(scn, port)
    try:
        build(c, target)
        md5 = c.must("select string_agg(p.proname||'='||md5(pg_get_functiondef(p.oid)),',' order by p.proname) from pg_proc p "
                     "where p.proname in ('addon_start_dual_trial','auto_dual_trial_v121');")
        want = ",".join(f"{k}={v}" for k, v in sorted(POST[target].items()))
        record(scn, "TR0", "forward Trial definitions match reviewed postimage md5", md5 == want, md5)
        acl = c.must("select string_agg(r||':'||has_function_privilege(r,'public.addon_start_dual_trial()','execute'),',') "
                     "from unnest(array['anon','authenticated','service_role']) r;")
        record(scn, "TR1", "start_dual_trial executable by authenticated/service_role, not anon",
               acl == "anon:false,authenticated:true,service_role:true", acl)
        code, out = c.as_user(U(1), "select public.addon_start_dual_trial();")
        r = json.loads(out.splitlines()[-1]) if code == 0 else {}
        s = json.loads(snapshot(c, U(1)))
        ok = (code == 0 and r.get("success") is True and r.get("mst_limit") == 1 and r.get("invoice_limit") == 100
              and r.get("mode") == "mst" and r.get("days") == 7
              and s["lots"] == [{"code": "MST1", "family": "mst", "q": 1, "r": 1, "price": 0, "kind": "trial", "days": 7},
                                {"code": "T100", "family": "invoice", "q": 100, "r": 100, "price": 0, "kind": "trial", "days": 7}]
              and s["registry"] == ["new1@example.invalid"] and s["mode"] == "mst"
              and s["audit"] == ["trial_dual_started_v113"])
        record(scn, "TR2", "new user: MST1x1 + T100x100 trial lots (7d, price 0), registry, audit, mode=mst", ok,
               f"{out} | {s}")
        code, out = c.as_user(U(1), "select public.addon_start_dual_trial();")
        s2 = json.loads(snapshot(c, U(1)))
        record(scn, "TR3", "same user second call refused (trial_email_already_used), nothing added",
               code != 0 and "trial_email_already_used" in out and s2 == s, out)
        c.as_user(U(2), "select public.addon_start_dual_trial();")
        code, out = c.as_user(U(3), "select public.addon_start_dual_trial();")
        record(scn, "TR4", "second account with case/space-variant of a used email refused",
               code != 0 and "trial_email_already_used" in out and json.loads(snapshot(c, U(3)))["lots"] is None, out)
        code, out = c.as_user(U(4), "select public.addon_start_dual_trial();")
        record(scn, "TR5", "account with an existing paid lot is not eligible",
               code != 0 and "existing_package_account_not_eligible_for_trial" in out, out)
        code, out = c.as_user(U(5), "select public.addon_start_dual_trial();")
        record(scn, "TR6", "account with a package revocation is not eligible",
               code != 0 and "existing_package_account_not_eligible_for_trial" in out, out)
        code, out = c.as_user(U(6), "select public.addon_start_dual_trial();")
        s6 = json.loads(snapshot(c, U(6)))
        record(scn, "TR7", "existing usage mode is preserved (invoice stays invoice; reported mode=invoice)",
               code == 0 and json.loads(out.splitlines()[-1]).get("mode") == "invoice" and s6["mode"] == "invoice"
               and len(s6["lots"] or []) == 2, out)
        code, out = c.as_user(None, "select public.addon_start_dual_trial();", role="anon")
        record(scn, "TR8", "anon cannot call Trial", code != 0 and "permission denied" in out, out)
        code, out = c.as_user(U(99), "select public.addon_start_dual_trial();")
        record(scn, "TR9", "JWT for a user without email/row refused (email_required)",
               code != 0 and "email_required" in out, out)
        code, out = c.as_user(U(12), "select public.addon_start_dual_trial();")
        record(scn, "TR10", "user with null email refused (email_required)", code != 0 and "email_required" in out, out)
        # Production additionally refuses users with a prior claim; staging preimage does not (pre-existing drift).
        code, out = c.as_user(U(10), "select public.addon_start_dual_trial();")
        if target == "production":
            record(scn, "TR11", "production: user with a prior trial claim refused", code != 0 and "trial_email_already_used" in out, out)
        else:
            record(scn, "TR11", "staging: prior-claim user is NOT refused (pre-existing staging/production drift, recorded)",
                   code == 0, out)
        # Atomicity: catalog missing -> nothing written.
        c.must("update public.addon_package_catalog set family='storage' where code='T100';")
        code, out = c.as_user(U(11), "select public.addon_start_dual_trial();")
        s11 = json.loads(snapshot(c, U(11)))
        record(scn, "TR12", "catalog missing: refused and no registry/lot/mode/audit written (atomic)",
               code != 0 and "trial_catalog_package_missing" in out and s11 == {"lots": None, "registry": None,
                                                                               "mode": None, "audit": None}, f"{out} | {s11}")
        c.must("update public.addon_package_catalog set family='invoice' where code='T100';")
        # Concurrency: two sessions race on the same account; exactly one wins.
        claims = json.dumps({"sub": U(9), "role": "authenticated"})
        body = (f"begin; set local role authenticated; select set_config('request.jwt.claims','{claims}',true);"
                f" select public.addon_start_dual_trial(); select pg_sleep(1.5); commit;")
        ps = [subprocess.Popen(c.argv(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, encoding="utf-8") for _ in range(2)]
        outs = []
        for p in ps:
            p.stdin.write(body)
            p.stdin.close()
        for p in ps:
            o, e = p.communicate(timeout=60)
            outs.append((p.returncode, (o + e).strip()))
        log(f"race: {outs}")
        wins = sum(1 for code, _ in outs if code == 0)
        lots = c.must(f"select count(*) from public.addon_package_lots where user_id='{U(9)}';")
        record(scn, "TR13", "concurrent double-start on one account: exactly one succeeds, 2 lots total",
               wins == 1 and lots == "2" and any("trial_email_already_used" in o for _, o in outs), f"{outs} lots={lots}")
        if target == "production":
            acl = c.must("select string_agg(r||':'||has_function_privilege(r,'autotax_private.auto_dual_trial_v121(uuid,text)','execute'),',') "
                         "from unnest(array['anon','authenticated','service_role']) r;")
            record(scn, "TR14", "auto_dual_trial_v121 not executable by API roles", acl ==
                   "anon:false,authenticated:false,service_role:false", acl)
            out = c.must(f"select autotax_private.auto_dual_trial_v121('{U(7)}',' AUTO@example.invalid ');")
            s7 = json.loads(snapshot(c, U(7)))
            record(scn, "TR15", "auto path grants the same Trial, mode=mst, audit trial_dual_auto_started_v121",
                   out == "t" and len(s7["lots"] or []) == 2 and s7["mode"] == "mst"
                   and s7["audit"] == ["trial_dual_auto_started_v121"] and s7["registry"] == ["auto@example.invalid"], s7)
            out = c.must(f"select autotax_private.auto_dual_trial_v121('{U(7)}','auto@example.invalid');")
            record(scn, "TR16", "auto path is idempotent (second call false, nothing added)",
                   out == "f" and json.loads(snapshot(c, U(7))) == s7, out)
            out = c.must(f"select autotax_private.auto_dual_trial_v121('{U(8)}','admin@example.invalid');")
            record(scn, "TR17", "auto path never grants Trial to an admin", out == "f"
                   and json.loads(snapshot(c, U(8)))["lots"] is None, out)
            c.must(f"insert into public.addon_usage_modes(user_id,mode) values ('{U(13)}','invoice');")
            out = c.must(f"select autotax_private.auto_dual_trial_v121('{U(13)}','auto2@example.invalid');")
            record(scn, "TR18", "auto path preserves an existing usage mode",
                   out == "t" and json.loads(snapshot(c, U(13)))["mode"] == "invoice", out)
    except Exception as e:
        record(scn, "TRX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


def rollback_tests(target, port):
    scn = f"{target}-trial-rollback"
    c = C(scn, port)
    try:
        build(c, target)
        c.file(os.path.join(BUNDLE, "trial", target, "rollback.sql"))
        md5 = c.must("select string_agg(p.proname||'='||md5(pg_get_functiondef(p.oid)),',' order by p.proname) from pg_proc p "
                     "where p.proname in ('addon_start_dual_trial','auto_dual_trial_v121');")
        want = ",".join(f"{k}={v}" for k, v in sorted(PRE[target].items()))
        record(scn, "TB1", "Trial rollback restores exact preimage md5", md5 == want, md5)
        code, out = c.as_user(U(6), "select public.addon_start_dual_trial();")
        record(scn, "TB2", "after rollback the preimage behaviour returns (mode forced to invoice)",
               code == 0 and json.loads(out.splitlines()[-1]).get("mode") == "invoice", out)
        p = subprocess.run(c.argv() + ["-f", os.path.join(BUNDLE, "trial", target, "rollback.sql")], capture_output=True,
                           text=True, encoding="utf-8")
        record(scn, "TB3", "second rollback refused by its preimage guard (no blind re-apply)", p.returncode != 0,
               (p.stdout + p.stderr)[-300:])
        c.file(os.path.join(BUNDLE, "trial", target, "forward.sql"))
        md5 = c.must("select string_agg(p.proname||'='||md5(pg_get_functiondef(p.oid)),',' order by p.proname) from pg_proc p "
                     "where p.proname in ('addon_start_dual_trial','auto_dual_trial_v121');")
        record(scn, "TB4", "forward re-applies after rollback to the reviewed postimage",
               md5 == ",".join(f"{k}={v}" for k, v in sorted(POST[target].items())), md5)
    except Exception as e:
        record(scn, "TBX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


forward_tests("production", 55771)
forward_tests("staging", 55773)
rollback_tests("production", 55775)
rollback_tests("staging", 55777)
json.dump(results, open(os.path.join(OUT, "trial-results.json"), "w"), indent=1)
n = sum(1 for r in results if r["status"] == "PASS")
print(f"TOTAL {n}/{len(results)} PASS")
log(f"TOTAL {n}/{len(results)} PASS")
