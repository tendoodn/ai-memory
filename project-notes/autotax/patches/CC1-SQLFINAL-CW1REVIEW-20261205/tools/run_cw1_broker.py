"""CC1 Windows port of CW1 qa/vault broker-cloudflare.mjs (13 cases) on isolated PostgreSQL 17.

The CW1 harness, A2 adapter, broker fixture and seed are used byte-identical (SHA256 recorded).
Three database preimages are exercised, each on its own throwaway loopback-only cluster:

  cw1-upstream : CW1 stage-fixture.sql + CW1 upstream fence + broker migrations (RAW reproduction of
                 CW1's own run-exact.sh broker mode, adapted only for Windows paths/TCP).
  cc1-production / cc1-staging : CC1 catalog-faithful fixture + CC1 candidate FORWARD + cc1/04 guard.
                 ADAPTED: auth.uid() is redefined to read CW1's fixture.owner GUC first (the CW1
                 harness sets it) and then the Supabase JWT claim; auth.sessions rows are inserted
                 into the catalog table instead of CW1's create-table fixture.

usage: run_cw1_broker.py <pg_bin> <bundle_dir> <fixture_dir> <harness_root> <out_dir> [preimage ...]
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

PG_BIN, BUNDLE, FIXTURE, HARNESS, OUT = sys.argv[1:6]
ONLY = set(sys.argv[6:])
for k in list(os.environ):
    if k.startswith("PG"):
        del os.environ[k]
VAULT = os.path.join(HARNESS, "qa", "vault")
os.makedirs(OUT, exist_ok=True)
logf = open(os.path.join(OUT, "cw1-broker-port.log"), "w", encoding="utf-8")
summary = []


def log(m):
    logf.write(m.rstrip("\n") + "\n")
    logf.flush()


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


FORWARD = {
    "production": ["production/02-v2-and-fence-atomic.sql", "production/03-broker-acl-review.sql",
                   "trial/production/forward.sql", "cc1/04-truncate-epoch-guard.sql"],
    "staging": ["staging/01-v129.sql", "upstream/20261203190000_autotax_vault_v2_writer_fence.sql",
                "staging/03-broker-acl-review.sql", "trial/staging/forward.sql",
                "cc1/04-truncate-epoch-guard.sql"],
}
AUTH_UID_ADAPT = """create or replace function auth.uid() returns uuid language sql stable as $f$
 select coalesce(nullif(current_setting('fixture.owner', true), ''),
   nullif(current_setting('request.jwt.claim.sub', true), ''),
   (nullif(current_setting('request.jwt.claims', true), '')::jsonb ->> 'sub'))::uuid $f$;"""
SESSIONS = """insert into auth.sessions(id,user_id,aal,not_after) values
 ('11111111-1111-4111-8111-111111111111','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','aal2',null),
 ('22222222-2222-4222-8222-222222222222','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','aal2',null),
 ('33333333-3333-4333-8333-333333333333','bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb','aal2',null),
 ('44444444-4444-4444-8444-444444444444','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','aal1',null);"""


class Cluster:
    def __init__(self, name, port):
        self.port = port
        self.dir = os.path.join(OUT, "lab", f"{name}-{port}")
        shutil.rmtree(self.dir, ignore_errors=True)
        os.makedirs(self.dir)
        self.data = os.path.join(self.dir, "db")
        subprocess.run([os.path.join(PG_BIN, "initdb"), "-D", self.data, "-U", "postgres", "-A", "trust",
                        "--no-locale", "-E", "UTF8"], check=True, capture_output=True)
        with open(os.path.join(self.data, "pg_hba.conf"), "w") as h:
            h.write("host all all 127.0.0.1/32 trust\n")
        with open(os.path.join(self.data, "postgresql.auto.conf"), "a") as h:
            h.write(f"listen_addresses = '127.0.0.1'\nport = {port}\nmax_connections = 40\n")
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.data, "-l", os.path.join(self.dir, "server.log"),
                        "-w", "start"], check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=60)

    def stop(self):
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.data, "-m", "fast", "-w", "stop"],
                       capture_output=True)
        shutil.rmtree(self.dir, ignore_errors=True)

    def psql(self, db, extra, inp=None):
        p = subprocess.run([os.path.join(PG_BIN, "psql"), "-h", "127.0.0.1", "-p", str(self.port), "-U",
                            "postgres", "-d", db, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-At"] + extra,
                           input=inp, capture_output=True, text=True, encoding="utf-8")
        log(f"$ psql {' '.join(extra) if extra else '<<SQL'} -> exit {p.returncode}")
        if inp:
            log(inp.strip()[:2000])
        if (p.stdout + p.stderr).strip():
            log((p.stdout + p.stderr).strip())
        if p.returncode:
            raise RuntimeError(f"psql failed: {(p.stdout + p.stderr).strip()[-600:]}")
        return p.stdout.strip()


def build(name, port):
    c = Cluster(name, port)
    try:
        return load(c, name)
    except Exception:
        c.stop()
        raise


def load(c, name):
    db = "cw1_exact_vault_synthetic"
    c.psql("postgres", ["-c", f"create database {db};"])
    log(f"## preimage {name}")
    if name == "cw1-upstream":
        c.psql(db, ["-f", os.path.join(VAULT, "exact-rpc", "stage-fixture.sql")])
        c.psql(db, ["-f", os.path.join(BUNDLE, "upstream", "20261203190000_autotax_vault_v2_writer_fence.sql")])
        c.psql(db, ["-f", os.path.join(VAULT, "exact-rpc", "seed.sql")])
        c.psql(db, ["-f", os.path.join(VAULT, "broker-fixture.sql")])
        c.psql(db, ["-c", "create role authenticator noinherit;"])
        c.psql(db, ["-f", os.path.join(BUNDLE, "upstream", "20261204143000_autotax_vault_broker_v1.sql")])
    else:
        target = name.split("-", 1)[1]
        c.psql(db, ["-f", os.path.join(FIXTURE, f"{target}-fixture.sql")])
        for rel in FORWARD[target]:
            c.psql(db, ["-f", os.path.join(BUNDLE, *rel.split("/"))])
        c.psql(db, [], AUTH_UID_ADAPT)
        c.psql(db, ["-f", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cw1-seed-cc1-adapted.sql")])
        c.psql(db, [], SESSIONS)
    fp = c.psql(db, ["-c", "select p.oid::regprocedure||' '||md5(pg_get_functiondef(p.oid)) from pg_proc p "
                     "where proname in ('autotax_vault_broker_v1','autotax_vault_snapshot_v2','autotax_vault_replace_v2',"
                     "'autotax_vault_write_fence_v1') order by 1;"])
    log("fingerprints:\n" + fp)
    return c, db, fp


def run(name, port):
    c = None
    try:
        c, db, fp = build(name, port)
        env = dict(os.environ, PGHOST="127.0.0.1", PGPORT=str(port), PGUSER="postgres", PGDATABASE=db,
                   PATH=PG_BIN + os.pathsep + os.environ["PATH"])
        here = os.path.dirname(os.path.abspath(__file__))
        shims = []
        for s in ["crlf-shim.mjs"] + (["vm-abort-shim.mjs"] if os.environ.get("CC1_VM_ABORT_SHIM") == "1" else []):
            shims += ["--import", "file:///" + os.path.join(here, s).replace("\\", "/")]
        log(f"node shims: {shims}")
        p = subprocess.run(["node"] + shims + ["broker-cloudflare.mjs"], cwd=VAULT, env=env, capture_output=True,
                           text=True, encoding="utf-8", timeout=600)
        out = p.stdout + p.stderr
        with open(os.path.join(OUT, f"cw1-broker-{name}.log"), "w", encoding="utf-8") as h:
            h.write(f"preimage={name} exit={p.returncode}\nfingerprints:\n{fp}\n\n{out}")
        log(f"node exit {p.returncode}\n{out}")
        passed = out.count('"status": "PASS"')
        summary.append({"preimage": name, "exit": p.returncode, "pass": passed, "of": 13})
        print(f"{name}: exit={p.returncode} pass={passed}/13")
        if p.returncode:
            print(out[-1500:])
    except Exception as e:  # recorded, never converted into PASS
        summary.append({"preimage": name, "exit": "ERROR", "pass": 0, "of": 13, "error": str(e)[:600]})
        print(f"{name}: ERROR {e}")
    finally:
        if c:
            c.stop()


files = {rel: sha(os.path.join(HARNESS, rel)) for rel in [
    "qa/vault/broker-cloudflare.mjs", "qa/vault/broker-fixture.sql", "qa/vault/exact-rpc/seed.sql",
    "qa/vault/exact-rpc/stage-fixture.sql", "a2/device-proof-adapter.mjs"]}
log("harness sha256 " + json.dumps(files, indent=1))
for i, name in enumerate(["cw1-upstream", "cc1-production", "cc1-staging"]):
    if not ONLY or name in ONLY:
        run(name, 55710 + i)
json.dump({"harness": files, "summary": summary}, open(os.path.join(OUT, "cw1-broker-summary.json"), "w"), indent=1)
print(json.dumps(summary))
