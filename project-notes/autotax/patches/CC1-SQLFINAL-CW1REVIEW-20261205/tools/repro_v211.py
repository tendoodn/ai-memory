"""CC1 RED repro: staging ACL lets anon run autotax_admin_hard_delete_v211 with a caller-chosen p_actor.

Isolated PG17 only, catalog-faithful staging/production fixtures (EXACT md5 b16b8756... definition and
captured ACL). Synthetic UUIDs/emails. Also replays the review-only ACL fix and shows it closes the path.

usage: repro_v211.py <pg_bin> <fixture_dir> <out_dir> [fix_sql]
"""
import os
import shutil
import subprocess
import sys

PG_BIN, FIXTURE, OUT = sys.argv[1:4]
FIX = sys.argv[4] if len(sys.argv) > 4 else None
for k in list(os.environ):
    if k.startswith("PG"):
        del os.environ[k]
os.makedirs(OUT, exist_ok=True)
log = open(os.path.join(OUT, "repro-v211.log"), "w", encoding="utf-8")
ADMIN, VICTIM = "ad000000-0000-4000-8000-000000000001", "5c000000-0000-4000-8000-000000000002"
EMAIL = "victim@example.invalid"
results = []


def psql(port, db, sql):
    p = subprocess.run([os.path.join(PG_BIN, "psql"), "-h", "127.0.0.1", "-p", str(port), "-U", "postgres", "-d", db,
                        "-X", "-q", "-At", "-v", "ON_ERROR_STOP=1"], input=sql, capture_output=True, text=True,
                       encoding="utf-8")
    out = (p.stdout + p.stderr).strip()
    log.write(f"$ psql <<SQL\n{sql.strip()}\nSQL -> exit {p.returncode}\n{out}\n")
    log.flush()
    return p.returncode, out


def record(cid, desc, ok, detail):
    results.append((cid, ok))
    line = f"{'PASS' if ok else 'FAIL'} {cid} {desc} :: {detail[:200]}"
    log.write("### " + line + "\n")
    print(line)


def scenario(target, port, apply_fix):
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
    try:
        tag = f"{target}{'-fixed' if apply_fix else ''}"
        psql(port, "postgres", "create database r;")
        code, out = psql(port, "r", open(os.path.join(FIXTURE, f"{target}-fixture.sql"), encoding="utf-8").read())
        if code:
            record(f"{tag}-0", "fixture loads", False, out[-300:])
            return
        code, out = psql(port, "r", open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                       "repro-v211-stubs.sql"), encoding="utf-8").read())
        record(f"{tag}-S", "repro-only ADAPTED stubs load", code == 0, out)
        code, out = psql(port, "r", f"""
set session_replication_role = replica;
insert into auth.users(id,email) values ('{ADMIN}','admin@example.invalid'),('{VICTIM}','{EMAIL}');
insert into public.addon_admins(user_id) values ('{ADMIN}');
insert into public.addon_profiles(user_id,email) values ('{VICTIM}','{EMAIL}');
reset session_replication_role;""")
        record(f"{tag}-1", "synthetic admin + victim seeded", code == 0, out)
        if apply_fix:
            code, out = psql(port, "r", open(FIX, encoding="utf-8").read())
            record(f"{tag}-F", "review-only ACL fix applies", code == 0, out)
        _, acl = psql(port, "r", "select coalesce(proacl::text,'default') from pg_proc where proname='autotax_admin_hard_delete_v211';")
        log.write(f"ACL {tag}: {acl}\n")
        call = (f"select public.autotax_admin_hard_delete_v211('{ADMIN}','{VICTIM}','{EMAIL}',"
                f"'XOA VINH VIEN:{EMAIL}',true);")
        for role in ("anon", "authenticated"):
            code, out = psql(port, "r", f"begin; set local role {role}; {call} rollback;")
            reachable = code == 0 or "permission denied" not in out
            if target == "staging" and not apply_fix:
                # Expected RED evidence: anon/authenticated can reach the body with a forged p_actor.
                record(f"{tag}-{role}", f"{role} reaches hard-delete body with forged p_actor (RED evidence)",
                       reachable, out)
            else:
                record(f"{tag}-{role}", f"{role} is denied EXECUTE", "permission denied" in out, out)
        if target == "staging" and not apply_fix:
            code, out = psql(port, "r", f"set role anon; {call}")
            _, n = psql(port, "r", f"select count(*) from auth.users where id='{VICTIM}';")
            record(f"{tag}-erase", "anon with forged p_actor permanently erases the victim (RED evidence)",
                   code == 0 and n.strip() == "0", f"{out} | remaining={n}")
        code, out = psql(port, "r", f"begin; set local role service_role; select public.autotax_admin_hard_delete_v211('{ADMIN}','{VICTIM}','{EMAIL}','',false)->>'preview'; rollback;")
        if not (target == "staging" and not apply_fix):
            record(f"{tag}-svc", "service_role (Edge admin path) still runs preview", code == 0 and "true" in out, out)
    finally:
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", data, "-m", "fast", "-w", "stop"], capture_output=True)
        shutil.rmtree(d, ignore_errors=True)


scenario("staging", 55731, False)
scenario("production", 55732, False)
if FIX:
    scenario("staging", 55733, True)
print(f"{sum(1 for _, ok in results if ok)}/{len(results)} expectations met")
