"""CC1 tests for cc1/05 atomic Vault ceremony store on isolated PG17 (catalog fixture + CC1 FORWARD + cc1/04).

SQL-level contract tests (C*), concurrency, role isolation, cascade, rollback/re-forward, plus an integration
run of CW1's exact createTrustedGrantIssuer (Web cd2870ca) over the SQL store (IT*, node).

usage: ceremony_tests.py <pg_bin> <bundle_dir> <fixture_dir> <web_clone> <out_dir>
"""
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import uuid

PG_BIN, BUNDLE, FIXTURE, WEB, OUT = sys.argv[1:6]
for k in list(os.environ):
    if k.startswith("PG"):
        del os.environ[k]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
logf = open(os.path.join(OUT, "ceremony-tests.log"), "w", encoding="utf-8")
results = []
FORWARD = {
    "production": ["production/02-v2-and-fence-atomic.sql", "production/03-broker-acl-review.sql",
                   "trial/production/forward.sql", "cc1/04-truncate-epoch-guard.sql"],
    "staging": ["staging/01-v129.sql", "upstream/20261203190000_autotax_vault_v2_writer_fence.sql",
                "staging/03-broker-acl-review.sql", "trial/staging/forward.sql", "cc1/04-truncate-epoch-guard.sql"],
}
CER = "cc1/05-vault-ceremony-store.sql"
CER_RB = "cc1/05-vault-ceremony-store-rollback.sql"
A, B = "ce000000-0000-4000-8000-00000000000a", "ce000000-0000-4000-8000-00000000000b"
SA, SA1, SA2, SB = ("ce5e5510-0000-4000-8000-0000000000a2", "ce5e5510-0000-4000-8000-0000000000a1",
                    "ce5e5510-0000-4000-8000-0000000000a3", "ce5e5510-0000-4000-8000-0000000000b2")
DIGEST = """select md5(string_agg(x,E'\\n' order by x)) from (
 select 'fn '||n.nspname||'.'||p.proname||'('||pg_get_function_identity_arguments(p.oid)||') '||md5(pg_get_functiondef(p.oid))||' '||coalesce(p.proacl::text,'default') x
 from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname in ('public','autotax_private','auth')
 union all select 'rel '||c.oid::regclass||' '||coalesce(c.relacl::text,'default') from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname in ('public','autotax_private') and c.relkind in ('r','i')
 union all select 'con '||conrelid::regclass||'.'||conname||' '||pg_get_constraintdef(oid) from pg_constraint where connamespace in ('public'::regnamespace,'autotax_private'::regnamespace)
 union all select 'role '||rolname||' '||rolcanlogin||rolinherit||rolbypassrls from pg_roles where rolname like 'autotax%'
 union all select 'member '||roleid::regrole||'>'||member::regrole||' '||inherit_option||set_option from pg_auth_members where roleid::regrole::text like 'autotax%'
 union all select 'nsp '||nspname||' '||coalesce(nspacl::text,'') from pg_namespace where nspname in ('public','autotax_private')
) s;"""


def log(m):
    logf.write(m.rstrip("\n") + "\n")
    logf.flush()


def record(scn, cid, desc, ok, detail=""):
    results.append({"scenario": scn, "id": cid, "desc": desc, "status": "PASS" if ok else "FAIL",
                    "detail": str(detail)[:600]})
    log(f"### RESULT {scn} {cid} {'PASS' if ok else 'FAIL'} :: {desc} :: {str(detail)[:400]}")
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

    def sql(self, text):
        p = subprocess.run(self.argv(), input=text, capture_output=True, text=True, encoding="utf-8", timeout=60)
        out = (p.stdout + p.stderr).strip()
        log(f"$ psql <<SQL\n{text.strip()[:1800]}\nSQL -> exit {p.returncode}\n{out[:1800]}")
        return p.returncode, out

    def must(self, text):
        code, out = self.sql(text)
        if code:
            raise RuntimeError(out[-600:])
        return out

    def file(self, rel, ok=True):
        path = os.path.join(BUNDLE, *rel.split("/")) if not os.path.isabs(rel) else rel
        p = subprocess.run(self.argv() + ["-f", path], capture_output=True, text=True, encoding="utf-8")
        log(f"$ psql -f {rel} -> exit {p.returncode}\n{(p.stdout + p.stderr).strip()[-1500:]}")
        if ok and p.returncode:
            raise RuntimeError(f"{rel}: {p.stderr[-600:]}")
        return p.returncode, (p.stdout + p.stderr).strip()

    def cer(self, op, *args, role="autotax_vault_ceremony"):
        lit = json.dumps(list(args)).replace("'", "''")
        code, out = self.sql(f"set role {role}; select public.autotax_vault_ceremony_v1('{op}', '{lit}'::jsonb);")
        if code:
            return ("ERR", out)
        return json.loads(out.splitlines()[-1])

    def stop(self):
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.data, "-m", "fast", "-w", "stop"],
                       capture_output=True)
        shutil.rmtree(self.dir, ignore_errors=True)


def spki():
    raw = os.urandom(294)
    return base64.b64encode(raw).decode(), hashlib.sha256(raw).hexdigest()


def b64u(raw):
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def build(c, target, ceremony=True):
    subprocess.run(c.argv("postgres") + ["-c", "create database t;"], check=True, capture_output=True)
    c.file(os.path.join(FIXTURE, f"{target}-fixture.sql"))
    for rel in FORWARD[target]:
        c.file(rel)
    pre = c.must(DIGEST)
    if ceremony:
        c.file(CER)
    c.must(f"""insert into auth.users(id,email) values ('{A}','ce-a@example.invalid'),('{B}','ce-b@example.invalid');
insert into public.addon_profiles(user_id,email) values ('{A}','ce-a@example.invalid'),('{B}','ce-b@example.invalid');
insert into auth.sessions(id,user_id,aal,not_after) values ('{SA}','{A}','aal2',null),('{SA1}','{A}','aal1',null),
 ('{SA2}','{A}','aal2',null),('{SB}','{B}','aal2',null);""")
    return pre


def challenge(c, owner, session, purpose="enroll", epoch=1):
    pk, h = spki()
    cid = str(uuid.uuid4())
    data = json.dumps({"id": cid, "purpose": purpose, "public_key": pk, "nonce_hash": hashlib.sha256(os.urandom(8)).hexdigest()})
    c.must(f"set role autotax_vault_broker; select public.autotax_vault_broker_v1('issue','{owner}','{session}',{epoch},'{data}'::jsonb);")
    return {"challenge": cid, "owner": owner, "session": session, "epoch": epoch, "purpose": purpose, "publicKeyHash": h}


def cred(c, owner, cid, trust="independently-approved", dtype="singleDevice", backed=False, active=True, rev=1, counter=5):
    c.must(f"""insert into autotax_private.mst_vault_device_credentials_v1
 (user_id,credential_id,cose_public_key,user_handle,transports,enrollment_trust,device_type,backed_up,active,revision,counter)
 values ('{owner}','{cid}',decode('{os.urandom(77).hex()}','hex'),'{b64u(owner.encode()[:32])}','{{internal}}','{trust}',
 '{dtype}',{str(backed).lower()},{str(active).lower()},{rev},{counter});""")


def drop_ch(c, *bs):
    c.must("delete from autotax_private.mst_vault_challenges_v1 where challenge_id in (" + ",".join("'" + x["challenge"] + "'" for x in bs) + ");")


def now_ms():
    return int(time.time() * 1000)


def issue(c, b, creds, ttl=30000, ticket=None, challenge_b64=None):
    t = ticket or str(uuid.uuid4())
    r = c.cer("issue", {"ticket": t, "binding": b, "challenge": challenge_b64 or b64u(os.urandom(32)),
                        "expiresAt": now_ms() + ttl, "credentials": creds})
    return t, r


def consume(c, t, b, cid, rev=1, prev=5, new=6):
    return c.cer("consumeAuthorized", {"ticket": t, "binding": b, "credentialId": cid, "revision": rev,
                                       "previousCounter": prev, "newCounter": new})


def contract(target, port):
    scn = f"{target}-ceremony"
    c = C(scn, port)
    try:
        build(c, target)
        code, out = c.file(CER, ok=False)
        record(scn, "C0", "forward refuses a second apply (preimage guard)", code != 0 and "already present" in out, out[-200:])
        acl = c.must("select string_agg(r||':'||has_function_privilege(r,'public.autotax_vault_ceremony_v1(text,jsonb)','execute'),',') "
                     "from unnest(array['anon','authenticated','service_role','autotax_vault_broker','autotax_vault_ceremony']) r;")
        record(scn, "C1", "only autotax_vault_ceremony may execute the store RPC",
               acl == "anon:false,authenticated:false,service_role:false,autotax_vault_broker:false,autotax_vault_ceremony:true", acl)
        code, out = c.sql("set role autotax_vault_ceremony; select count(*) from autotax_private.mst_vault_ceremony_tickets_v1;")
        code2, out2 = c.sql("set role autotax_vault_ceremony; select public.autotax_vault_broker_v1('check',null,null,1,'{}');")
        record(scn, "C2", "ceremony role has no direct table access and cannot call the broker",
               code != 0 and "permission denied" in out and code2 != 0 and "permission denied" in out2, f"{out} | {out2}")
        who = c.must("set role authenticator; set role autotax_vault_ceremony; select current_user;")
        mem = c.must("select r.rolcanlogin||'|'||r.rolinherit||'|'||r.rolbypassrls||'|'||m.inherit_option||'|'||m.set_option "
                     "from pg_roles r join pg_auth_members m on m.roleid=r.oid and m.member='authenticator'::regrole where r.rolname='autotax_vault_ceremony';")
        record(scn, "C3", "authenticator can SET ROLE to the NOLOGIN/NOINHERIT ceremony role (no inherit)",
               who == "autotax_vault_ceremony" and mem == "false|false|false|false|true", f"{who} {mem}")

        b = challenge(c, A, SA)
        p = c.cer("pendingBinding", b)
        exp_ms = int(c.must(f"select floor(extract(epoch from expires_at)*1000)::bigint from autotax_private.mst_vault_challenges_v1 where challenge_id='{b['challenge']}';"))
        record(scn, "C4", "pendingBinding returns the exact tuple + broker challenge expiry (ms)",
               isinstance(p, dict) and {k: p[k] for k in b} == b and p["expiresAt"] == exp_ms, p)
        bad = [dict(b, publicKeyHash="0" * 64), dict(b, purpose="recover"), dict(b, session=SA2), dict(b, epoch=2),
               dict(b, owner=B), dict(b, challenge=str(uuid.uuid4())), dict(b, epoch="1"), dict(b, extra=1) | {"owner": "x"}]
        record(scn, "C5", "pendingBinding returns null for any mismatched/forged field",
               all(c.cer("pendingBinding", x) is None for x in bad), [c.cer("pendingBinding", x) for x in bad])
        c.must(f"insert into auth.sessions(id,user_id,aal,not_after) values ('ce5e5510-0000-4000-8000-0000000000f1','{A}','aal2',null);")
        bt = challenge(c, A, "ce5e5510-0000-4000-8000-0000000000f1")
        c.must("update auth.sessions set aal='aal1' where id='ce5e5510-0000-4000-8000-0000000000f1';")
        record(scn, "C6", "pendingBinding null once the session is no longer AAL2", c.cer("pendingBinding", bt) is None)

        cred(c, A, "credA1")
        cred(c, A, "credA2multi", dtype="multiDevice")
        cred(c, A, "credA3backed", backed=True)
        cred(c, A, "credA4inactive", active=False)
        cred(c, A, "credA5unapproved", trust="unapproved")
        cred(c, B, "credB1")
        tc = c.cer("trustedCredentials", A)
        record(scn, "C7", "trustedCredentials: owner's active rows only, full eligibility fields, no key material",
               sorted(x["id"] for x in tc) == ["credA1", "credA2multi", "credA3backed", "credA5unapproved"]
               and all(set(x) == {"id", "owner", "active", "enrollmentTrust", "deviceType", "backedUp", "revision", "counter"}
                       for x in tc), tc)
        cr = c.cer("credential", A, "credA1")
        raw = c.must("select encode(cose_public_key,'hex') from autotax_private.mst_vault_device_credentials_v1 where credential_id='credA1';")
        dec = base64.urlsafe_b64decode(cr["cosePublicKey"] + "=" * (-len(cr["cosePublicKey"]) % 4)).hex() if isinstance(cr, dict) else ""
        record(scn, "C8", "credential returns Base64url COSE key (round-trips) + userHandle; foreign id -> null",
               isinstance(cr, dict) and dec == raw and "=" not in cr["cosePublicKey"] and cr["userHandle"]
               and c.cer("credential", A, "credB1") is None and c.cer("credential", A, "no/such") is None, cr)

        ok1 = [{"id": "credA1", "revision": 1}]
        t1, r = issue(c, b, ok1)
        rd = c.cer("read", t1)
        record(scn, "C9", "issue binds a ticket; read returns binding/challenge/expiresAt/credentials",
               r is True and rd["binding"] == b and rd["credentials"] == ok1 and abs(rd["expiresAt"] - (now_ms() + 30000)) < 5000, rd)
        refusals = {
            "ttl>45s": issue(c, b, ok1, ttl=60000)[1],
            "past": issue(c, b, ok1, ttl=-1000)[1],
            "rev-mismatch": issue(c, b, [{"id": "credA1", "revision": 2}])[1],
            "multiDevice": issue(c, b, [{"id": "credA2multi", "revision": 1}])[1],
            "backedUp": issue(c, b, [{"id": "credA3backed", "revision": 1}])[1],
            "inactive": issue(c, b, [{"id": "credA4inactive", "revision": 1}])[1],
            "unapproved": issue(c, b, [{"id": "credA5unapproved", "revision": 1}])[1],
            "foreign-cred": issue(c, b, [{"id": "credB1", "revision": 1}])[1],
            "dup-cred": issue(c, b, ok1 + ok1)[1],
            "empty": issue(c, b, [])[1],
            "bad-challenge": issue(c, b, ok1, challenge_b64="short")[1],
            "wrong-session": issue(c, dict(b, session=SA2), ok1)[1],
            "wrong-epoch": issue(c, dict(b, epoch=2), ok1)[1],
            "wrong-hash": issue(c, dict(b, publicKeyHash="f" * 64), ok1)[1],
        }
        record(scn, "C10", "issue refuses every out-of-contract ticket (TTL, credential, binding)",
               all(v is False for v in refusals.values()), refusals)
        record(scn, "C11", "refused issues leave the earlier ticket intact", c.cer("read", t1) is not None)
        t1b, r = issue(c, b, ok1)
        record(scn, "C12", "re-issue for the same broker challenge supersedes the earlier ticket",
               r is True and c.cer("read", t1) is None and c.cer("read", t1b) is not None)
        b13 = challenge(c, A, SA)
        t_dup, r = issue(c, b13, ok1, ticket=t1b)
        record(scn, "C13", "duplicate ticket id on another challenge refused; original intact",
               r is False and c.cer("read", t1b)["binding"] == b, r)
        drop_ch(c, b13)
        extra = [challenge(c, A, SA) for _ in range(4)]
        outs = [issue(c, x, ok1)[1] for x in extra]
        record(scn, "C14", "outstanding ticket limit per owner (4)", outs == [True, True, True, False], outs)
        drop_ch(c, *extra)

        record(scn, "C15", "consume with mismatched binding refused and burns the ticket",
               consume(c, t1b, dict(b, purpose="recover"), "credA1") is False and c.cer("read", t1b) is None)
        t2, _ = issue(c, b, ok1)
        record(scn, "C16", "consume with credential outside the ticket refused",
               consume(c, t2, b, "credB1") is False)
        t3, _ = issue(c, b, ok1)
        record(scn, "C17", "consume with non-increasing counter refused; counter unchanged",
               consume(c, t3, b, "credA1", prev=5, new=5) is False
               and c.must("select counter from autotax_private.mst_vault_device_credentials_v1 where credential_id='credA1';") == "5")
        t4, _ = issue(c, b, ok1)
        record(scn, "C18", "consume with stale previousCounter (CAS) refused",
               consume(c, t4, b, "credA1", prev=4, new=6) is False)
        t5, _ = issue(c, b, ok1)
        ok = consume(c, t5, b, "credA1", prev=5, new=6)
        cnt = c.must("select counter from autotax_private.mst_vault_device_credentials_v1 where credential_id='credA1';")
        record(scn, "C19", "valid consume succeeds once, CAS-updates counter, ticket gone",
               ok is True and cnt == "6" and c.cer("read", t5) is None, f"{ok} {cnt}")
        record(scn, "C20", "replay of a consumed ticket refused", consume(c, t5, b, "credA1", prev=6, new=7) is False)
        t6, _ = issue(c, b, ok1)
        c.must("update autotax_private.mst_vault_device_credentials_v1 set revision=2 where credential_id='credA1';")
        record(scn, "C21", "credential revision change between issue and consume refused",
               consume(c, t6, b, "credA1", rev=1, prev=6, new=7) is False)
        c.must("update autotax_private.mst_vault_device_credentials_v1 set revision=1 where credential_id='credA1';")
        t7, _ = issue(c, b, ok1)
        c.must("update autotax_private.mst_vault_device_credentials_v1 set active=false where credential_id='credA1';")
        record(scn, "C22", "credential deactivated between issue and consume refused",
               consume(c, t7, b, "credA1", prev=6, new=7) is False)
        c.must("update autotax_private.mst_vault_device_credentials_v1 set active=true where credential_id='credA1';")

        # Logout after issue.
        c.must(f"insert into auth.sessions(id,user_id,aal,not_after) values ('ce5e5510-0000-4000-8000-0000000000f2','{A}','aal2',null);")
        bl = challenge(c, A, "ce5e5510-0000-4000-8000-0000000000f2")
        t8, r8 = issue(c, bl, ok1)
        c.must("delete from auth.sessions where id='ce5e5510-0000-4000-8000-0000000000f2';")
        record(scn, "C23", "logout (session deleted) after issue: consume refused", r8 is True
               and consume(c, t8, bl, "credA1", prev=6, new=7) is False)
        # Session expiry after issue.
        c.must(f"insert into auth.sessions(id,user_id,aal,not_after) values ('ce5e5510-0000-4000-8000-0000000000f3','{A}','aal2',null);")
        be = challenge(c, A, "ce5e5510-0000-4000-8000-0000000000f3")
        t9, r9 = issue(c, be, ok1)
        c.must("update auth.sessions set not_after=clock_timestamp()-interval '1 second' where id='ce5e5510-0000-4000-8000-0000000000f3';")
        record(scn, "C24", "session expiry after issue: consume refused", r9 is True
               and consume(c, t9, be, "credA1", prev=6, new=7) is False)
        # Broker challenge consumed/deleted after issue -> ticket cascades away.
        bc = challenge(c, A, SA)
        t10, r10 = issue(c, bc, ok1)
        c.must(f"delete from autotax_private.mst_vault_challenges_v1 where challenge_id='{bc['challenge']}';")
        record(scn, "C25", "broker challenge gone after issue: ticket cascades, consume refused",
               r10 is True and c.cer("read", t10) is None and consume(c, t10, bc, "credA1", prev=6, new=7) is False)
        # Ticket expiry (TTL 1.2 s).
        bx = challenge(c, A, SA)
        t11, r11 = issue(c, bx, ok1, ttl=1200)
        time.sleep(1.6)
        record(scn, "C26", "expired ticket: read null, consume refused", r11 is True and c.cer("read", t11) is None
               and consume(c, t11, bx, "credA1", prev=6, new=7) is False)
        # Epoch change (rekey) after issue. Test setup bypasses the epoch guard as superuser only.
        bk = challenge(c, A, SA)
        t12, r12 = issue(c, bk, ok1)
        c.must(f"set session_replication_role=replica; update public.addon_profiles set mst_vault_epoch=2 where user_id='{A}'; reset session_replication_role;")
        record(scn, "C27", "Vault epoch changed after issue: consume refused", r12 is True
               and consume(c, t12, bk, "credA1", prev=6, new=7) is False
               and c.cer("pendingBinding", bk) is None)
        c.must(f"set session_replication_role=replica; update public.addon_profiles set mst_vault_epoch=1 where user_id='{A}'; reset session_replication_role;")
        drop_ch(c, bt, bl, be, bx, bk)

        # Zero-counter authenticators (contract allows 0 -> 0); one-shot ticket still prevents replay.
        cred(c, A, "credZero", counter=0)
        bz = challenge(c, A, SA)
        tz, _ = issue(c, bz, [{"id": "credZero", "revision": 1}])
        record(scn, "C28", "zero-counter authenticator: 0->0 accepted once, ticket replay refused",
               consume(c, tz, bz, "credZero", prev=0, new=0) is True
               and consume(c, tz, bz, "credZero", prev=0, new=0) is False)

        # Concurrency: two consumers race on one ticket.
        bq = challenge(c, A, SA)
        tq, _ = issue(c, bq, ok1)
        arg = json.dumps([{"ticket": tq, "binding": bq, "credentialId": "credA1", "revision": 1,
                           "previousCounter": 6, "newCounter": 7}])
        body = (f"begin; set local role autotax_vault_ceremony; select public.autotax_vault_ceremony_v1('consumeAuthorized','{arg}'::jsonb);"
                " select pg_sleep(1); commit;")
        ps = [subprocess.Popen(c.argv(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, encoding="utf-8") for _ in range(2)]
        for p in ps:
            p.stdin.write(body)
            p.stdin.close()
        outs = [p.communicate(timeout=60) for p in ps]
        vals = sorted(o.strip().splitlines()[0] if o.strip() else e.strip() for o, e in outs)
        cnt = c.must("select counter from autotax_private.mst_vault_device_credentials_v1 where credential_id='credA1';")
        record(scn, "C29", "concurrent double consume: exactly one true, counter advanced once",
               vals == ["false", "true"] and cnt == "7", f"{vals} {cnt}")
        # Concurrency: issue vs broker consume of the same challenge serialise on the owner lock.
        locks = c.must(f"select count(*) from pg_proc where proname='autotax_vault_ceremony_v1' and prosrc like '%mst-vault:%';")
        record(scn, "C30", "store uses the shared per-owner advisory lock key", locks == "1", locks)

        # Bad op / malformed args.
        r1 = c.cer("drop", {})
        r2 = c.cer("issue", "x")
        record(scn, "C31", "unknown op / malformed args rejected without side effects",
               isinstance(r1, tuple) and "MST_DEVICE_INVALID_OPERATION" in r1[1] and isinstance(r2, tuple), f"{r1} {r2}")
        # Account deletion cascades credentials and tickets.
        bd = challenge(c, B, SB)
        td, rd_ = issue(c, bd, [{"id": "credB1", "revision": 1}])
        c.must(f"delete from auth.users where id='{B}';")
        left = c.must(f"select (select count(*) from autotax_private.mst_vault_device_credentials_v1 where user_id='{B}')"
                      f"+(select count(*) from autotax_private.mst_vault_ceremony_tickets_v1 where user_id='{B}');")
        record(scn, "C32", "account deletion cascades the owner's credentials and tickets", rd_ is True and left == "0", left)
        # r2: burn = failed-ticket consumption.
        cred(c, A, "credBurn")
        bb = challenge(c, A, SA)
        tb, rb = issue(c, bb, [{"id": "credBurn", "revision": 1}])
        r_other = c.cer("burn", tb, B)
        alive = c.cer("read", tb)
        record(scn, "C33", "burn by a different owner returns false and the ticket survives",
               rb is True and r_other is False and isinstance(alive, dict), f"{rb} {r_other} {type(alive)}")
        r_ok, r_again = c.cer("burn", tb, A), c.cer("burn", tb, A)
        r_read, r_cons = c.cer("read", tb), consume(c, tb, bb, "credBurn")
        record(scn, "C34", "owner burn consumes the ticket once (idempotent), read null, consumeAuthorized refused afterwards",
               r_ok is True and r_again is False and r_read is None and r_cons is False, f"{r_ok} {r_again} {r_read} {r_cons}")
        cnt = c.must("select counter from autotax_private.mst_vault_device_credentials_v1 where credential_id='credBurn';")
        record(scn, "C35", "burned ticket cannot advance the authenticator counter", cnt == "5", cnt)
        bad = [c.cer("burn", tb), c.cer("burn", "x", A), c.cer("burn", tb, "y"), c.cer("burn", {"t": tb}, A)]
        roles = [c.cer("burn", tb, A, role=r) for r in ("authenticated", "service_role", "autotax_vault_broker")]
        record(scn, "C36", "burn: malformed args -> false; not callable by authenticated/service_role/broker",
               bad == [False] * 4 and all(isinstance(x, tuple) and "permission denied" in x[1] for x in roles), f"{bad} {roles}")
    except Exception as e:
        record(scn, "CX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


def rollback(target, port):
    scn = f"{target}-ceremony-rollback"
    c = C(scn, port)
    try:
        pre = build(c, target)
        cred(c, A, "credRB")
        b = challenge(c, A, SA)
        issue(c, b, [{"id": "credRB", "revision": 1}])
        c.file(CER_RB)
        c.must(f"delete from auth.sessions where user_id='{A}'; delete from public.addon_profiles where user_id in ('{A}','{B}');"
               f" delete from autotax_private.mst_vault_challenges_v1; delete from auth.users where id in ('{A}','{B}');")
        post = c.must(DIGEST)
        record(scn, "RB1", "rollback (after use) restores the exact pre-ceremony schema/ACL/role digest", post == pre, f"{pre} {post}")
        role = c.must("select count(*) from pg_roles where rolname='autotax_vault_ceremony';")
        record(scn, "RB2", "ceremony role removed (no residual membership/USAGE)", role == "0", role)
        code, out = c.file(CER_RB, ok=False)
        record(scn, "RB3", "second rollback refused by its preimage guard", code != 0, out[-200:])
        code, out = c.file(CER, ok=False)
        record(scn, "RB4", "forward re-applies cleanly after rollback", code == 0, out[-200:])
    except Exception as e:
        record(scn, "RBX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


def integration(target, port):
    scn = f"{target}-ceremony-issuer-it"
    c = C(scn, port)
    try:
        build(c, target)
        env = dict(os.environ, PGHOST="127.0.0.1", PGPORT=str(port), PGUSER="postgres", PGDATABASE="t",
                   PATH=PG_BIN + os.pathsep + os.environ["PATH"],
                   CC1_ISSUER=os.path.join(WEB, "cloudflare", "vault-key-service", "issuer", "trusted-grant-issuer.mjs"),
                   CC1_A=A, CC1_SA=SA, CC1_SB=SB, CC1_B=B)
        p = subprocess.run(["node", os.path.join(HERE, "ceremony-issuer-it.mjs")], env=env, capture_output=True,
                           text=True, encoding="utf-8", timeout=300)
        log(f"node exit {p.returncode}\n{p.stdout}\n{p.stderr}")
        for line in p.stdout.splitlines():
            if line.startswith("IT "):
                _, cid, status, desc = line.split(" ", 3)
                record(scn, cid, desc, status == "PASS")
        record(scn, "ITZ", "issuer integration script exited 0", p.returncode == 0, p.stderr[-400:])
    except Exception as e:
        record(scn, "ITX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


contract("production", 55781)
contract("staging", 55783)
rollback("production", 55785)
rollback("staging", 55787)
integration("production", 55789)
integration("staging", 55791)
json.dump(results, open(os.path.join(OUT, "ceremony-results.json"), "w"), indent=1)
n = sum(1 for r in results if r["status"] == "PASS")
print(f"TOTAL {n}/{len(results)} PASS")
log(f"TOTAL {n}/{len(results)} PASS")
