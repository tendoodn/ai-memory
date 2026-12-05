"""CC1 r5 delta tests for cc1/05 r3 (isolated PG17, catalog fixtures, synthetic data only).

Builds 05-...-reforward.sql with the exact r3 function fingerprint gate, then runs ONLY the changed contracts:
  D*  binding-scoped atomic discard (replaces r2 owner-only burn)
  E*  expiry decided after the owner-lock wait (RAW repro on the r4 05, fix on r3)
  S*  operational stop / re-forward preserves credential + envelope + counter; double-apply/drift refusals
  RB* destructive rollback is before-use only (refuses with credentials) and restores the exact digest
  IT* CW1 exact issuer (Web 4c1d279a, store.discard wired) over the r3 SQL store
usage: r5_ceremony.py <pg_bin> <bundle_r5> <fixture_dir> <web_4c1d_worktree> <out_dir> <bundle_r4>
"""
import json
import os
import subprocess
import sys
import threading
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLE_R4 = sys.argv[6]
sys.argv = sys.argv[:6]
src = open(os.path.join(HERE, "ceremony_tests.py"), encoding="utf-8").read()
exec(compile(src[:src.index("\ndef contract(")], "ceremony_tests.py", "exec"))
logf.close()
logf = open(os.path.join(OUT, "r5-ceremony.log"), "w", encoding="utf-8")

STOP = "cc1/05-vault-ceremony-store-operational-stop.sql"
REFWD = "cc1/05-vault-ceremony-store-reforward.sql"
RBU = "cc1/05-vault-ceremony-store-rollback-before-use.sql"
SIG = "public.autotax_vault_ceremony_v1(text,jsonb)"
FP = f"select md5(pg_get_functiondef(to_regprocedure('{SIG}')));"
CRED_FP = "select coalesce(md5(string_agg(row_to_json(c)::text, '|' order by credential_id)),'none') from autotax_private.mst_vault_device_credentials_v1 c;"
ENV_FP = "select coalesce(md5(string_agg(row_to_json(e)::text, '|' order by row_to_json(e)::text)),'none') from autotax_private.mst_vault_envelopes_v1 e;"


def build_reforward():
    c = C("r5-fp", 55801)
    try:
        build(c, "production")
        fp = c.must(FP)
    finally:
        c.stop()
    body = f"""-- CC1 candidate (TEST-NO-GO, review-only): RE-FORWARD after 05-vault-ceremony-store-operational-stop.sql.
-- Re-enables exactly the reviewed r3 store (function fingerprint gate {fp}); refuses if the store is running,
-- missing, or its body drifted while stopped. Credential registrations and envelopes are untouched.
begin;
set local lock_timeout = '5s';
do $pre$
begin
  if to_regprocedure('{SIG}') is null
     or to_regclass('autotax_private.mst_vault_device_credentials_v1') is null
     or to_regclass('autotax_private.mst_vault_ceremony_tickets_v1') is null
     or not exists (select from pg_roles where rolname = 'autotax_vault_ceremony') then
    raise exception 'CC1_CEREMONY_REFORWARD_PREIMAGE: ceremony store not present';
  end if;
  if has_function_privilege('autotax_vault_ceremony', '{SIG}', 'execute') then
    raise exception 'CC1_CEREMONY_REFORWARD_PREIMAGE: store is not stopped';
  end if;
  if md5(pg_get_functiondef(to_regprocedure('{SIG}'))) is distinct from '{fp}' then
    raise exception 'CC1_CEREMONY_REFORWARD_PREIMAGE: unexpected store body';
  end if;
  if not exists (select from pg_auth_members m where m.roleid = 'autotax_vault_ceremony'::regrole
                 and m.member = 'authenticator'::regrole and not m.inherit_option and m.set_option) then
    raise exception 'CC1_CEREMONY_REFORWARD_PREIMAGE: unexpected role membership';
  end if;
end
$pre$;
grant execute on function public.autotax_vault_ceremony_v1(text, jsonb) to autotax_vault_ceremony;
do $post$
declare f constant text := '{SIG}';
begin
  if has_function_privilege('anon', f, 'execute') or has_function_privilege('authenticated', f, 'execute')
     or has_function_privilege('service_role', f, 'execute')
     or has_function_privilege('autotax_vault_broker', f, 'execute')
     or not has_function_privilege('autotax_vault_ceremony', f, 'execute')
     or exists (select from unnest(array['anon','authenticated','service_role','autotax_vault_broker','autotax_vault_ceremony']) r,
                unnest(array['autotax_private.mst_vault_device_credentials_v1','autotax_private.mst_vault_ceremony_tickets_v1']) t,
                unnest(array['SELECT','INSERT','UPDATE','DELETE','TRUNCATE']) p
                where has_table_privilege(r, t, p)) then
    raise exception 'CC1_CEREMONY_REFORWARD_POSTIMAGE: privilege check failed';
  end if;
end
$post$;
notify pgrst, 'reload schema';
commit;
"""
    open(os.path.join(BUNDLE, *REFWD.split("/")), "w", encoding="utf-8", newline="\n").write(body)
    return fp


def tickets(c, t):
    return c.must(f"select count(*) from autotax_private.mst_vault_ceremony_tickets_v1 where ticket_id='{t}';")


def env_row(c, owner):
    c.must(f"insert into autotax_private.mst_vault_envelopes_v1(user_id,epoch,envelope) values "
           f"('{owner}',1,'cfk1.v1.'||substr(translate(encode(sha256(random()::text::bytea)||sha256(random()::text::bytea),'base64'),E'\\n=',''),1,80));")


def discard(target, port):
    scn = f"{target}-r5-discard"
    c = C(scn, port)
    try:
        build(c, target)
        env_row(c, A)
        cred(c, A, "credD")
        b = challenge(c, A, SA, purpose="recover")
        t, ok = issue(c, b, [{"id": "credD", "revision": 1}])
        b2 = challenge(c, A, SA, purpose="recover")
        t2, ok2 = issue(c, b2, [{"id": "credD", "revision": 1}])
        r = c.cer("burn", t, A)
        record(scn, "D0", "r2 owner-only op burn no longer exists (rejected, ticket kept)",
               isinstance(r, tuple) and "MST_DEVICE_INVALID_OPERATION" in r[1] and tickets(c, t) == "1", r)
        wrong = {k: v for k, v in [("owner", B), ("session", SA2), ("epoch", 2), ("purpose", "enroll"),
                                   ("challenge", b2["challenge"]), ("publicKeyHash", b2["publicKeyHash"])]}
        outs = {k: c.cer("discard", {"ticket": t, "binding": dict(b, **{k: v})}) for k, v in wrong.items()}
        record(scn, "D1", "discard with any one binding field different returns false; ticket survives (6/6 fields)",
               ok is True and all(v is False for v in outs.values()) and tickets(c, t) == "1", outs)
        before_c, before_n = c.must(CRED_FP), c.must("select counter||':'||revision from autotax_private.mst_vault_device_credentials_v1 where credential_id='credD';")
        r1, r2 = c.cer("discard", {"ticket": t, "binding": b}), c.cer("discard", {"ticket": t, "binding": b})
        record(scn, "D2", "exact binding discards once: true then false (idempotent); read null; consume refused",
               r1 is True and r2 is False and c.cer("read", t) is None and consume(c, t, b, "credD") is False, f"{r1} {r2}")
        record(scn, "D3", "discard never mutates the credential row/counter/revision",
               c.must(CRED_FP) == before_c and c.must("select counter||':'||revision from autotax_private.mst_vault_device_credentials_v1 where credential_id='credD';") == before_n,
               before_n)
        record(scn, "D4", "another live ticket of the same owner is untouched", ok2 is True and tickets(c, t2) == "1", ok2)
        # Concurrency: two discards of the same live ticket; first holds its transaction open.
        b3 = challenge(c, A, SA, purpose="recover")  # own challenge: a second ticket on b2 would supersede t2 by design
        t3, ok3 = issue(c, b3, [{"id": "credD", "revision": 1}])
        arg = json.dumps([{"ticket": t3, "binding": b3}]).replace("'", "''")
        bodies = [f"begin; set local role autotax_vault_ceremony; select public.autotax_vault_ceremony_v1('discard','{arg}'::jsonb); select pg_sleep(0.6); commit;",
                  f"set role autotax_vault_ceremony; select public.autotax_vault_ceremony_v1('discard','{arg}'::jsonb);"]
        procs = []
        for body in bodies:
            p = subprocess.Popen(c.argv(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
            p.stdin.write(body)
            p.stdin.close()
            procs.append(p)
            time.sleep(0.15)
        outs = [p.communicate(timeout=60) for p in procs]
        vals = sorted((o.strip().splitlines() or [e.strip()])[0] for o, e in outs)
        record(scn, "D5", "two concurrent discards of one ticket: exactly one true, one false; ticket gone; counter unchanged",
               ok3 is True and vals == ["false", "true"] and tickets(c, t3) == "0"
               and c.must("select counter from autotax_private.mst_vault_device_credentials_v1 where credential_id='credD';") == before_n.split(":")[0], vals)
        # Expired ticket: removed but reported false (never claims a live discard).
        b4 = challenge(c, A, SA, purpose="recover")
        t4, ok4 = issue(c, b4, [{"id": "credD", "revision": 1}], ttl=1200)
        time.sleep(1.5)
        r4 = c.cer("discard", {"ticket": t4, "binding": b4})
        record(scn, "D6", "expired ticket: discard returns false and removes the stale row", ok4 is True and r4 is False and tickets(c, t4) == "0", r4)
        bad = [c.cer("discard", {"ticket": "x", "binding": b2}), c.cer("discard", {"binding": b2}), c.cer("discard", {"ticket": t2}),
               c.cer("discard", {"ticket": t2, "binding": dict(b2, epoch="1")})]
        multi = c.cer("discard", {"ticket": t2, "binding": b2}, {"ticket": t2, "binding": b2})
        record(scn, "D7", "malformed discard args return false/invalid without side effects",
               bad == [False] * 4 and isinstance(multi, tuple) and tickets(c, t2) == "1", f"{bad} {multi}")
        roles = [c.cer("discard", {"ticket": t2, "binding": b2}, role=r) for r in ("anon", "authenticated", "service_role", "autotax_vault_broker")]
        record(scn, "D8", "discard not callable by anon/authenticated/service_role/broker; ticket survives",
               all(isinstance(x, tuple) and "permission denied" in x[1] for x in roles) and tickets(c, t2) == "1", roles)
        # Discard does not need live Auth (logout must still allow cleanup) but stays owner/binding scoped.
        c.must(f"delete from auth.sessions where id='{SA}';")
        r9 = c.cer("discard", {"ticket": t2, "binding": b2})
        record(scn, "D9", "after logout the exact binding can still clean up its own ticket", r9 is True and tickets(c, t2) == "0", r9)
    except Exception as e:
        record(scn, "DX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


def expiry(target, port, bundle, label):
    """Queued pendingBinding across session expiry (CW1 'session-expiry-after-lock')."""
    scn = f"{target}-r5-expiry-{label}"
    c = C(scn, port)
    try:
        subprocess.run(c.argv("postgres") + ["-c", "create database t;"], check=True, capture_output=True)
        c.file(os.path.join(FIXTURE, f"{target}-fixture.sql"))
        for rel in FORWARD[target]:
            c.file(rel)
        c.file(os.path.join(bundle, *CER.split("/")))
        c.must(f"""insert into auth.users(id,email) values ('{A}','ce-a@example.invalid');
insert into public.addon_profiles(user_id,email) values ('{A}','ce-a@example.invalid');
insert into auth.sessions(id,user_id,aal,not_after) values ('{SA}','{A}','aal2',null);""")
        env_row(c, A)
        b = challenge(c, A, SA, purpose="recover")
        pb = c.cer("pendingBinding", b)
        lock = f"pg_catalog.hashtextextended('mst-vault:' || '{A}'::text,0)"
        holder = subprocess.Popen(c.argv(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
        holder.stdin.write(f"set application_name='cc1_holder'; begin; select pg_advisory_xact_lock({lock}); select pg_sleep(2.5); commit;")
        holder.stdin.close()
        for _ in range(80):
            if c.must("select count(*) from pg_stat_activity where application_name='cc1_holder' and wait_event='PgSleep';") == "1":
                break
            time.sleep(0.05)
        c.must(f"update auth.sessions set not_after=clock_timestamp()+interval '1 second' where id='{SA}';")
        arg = json.dumps([b]).replace("'", "''")
        reader = subprocess.Popen(c.argv(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
        reader.stdin.write(f"set application_name='cc1_reader'; set role autotax_vault_ceremony; select public.autotax_vault_ceremony_v1('pendingBinding','{arg}'::jsonb);")
        reader.stdin.close()
        queued = False
        for _ in range(80):
            if c.must("select count(*) from pg_stat_activity where application_name='cc1_reader' and wait_event='advisory';") == "1":
                queued = True
                break
            time.sleep(0.05)
        still_valid = c.must(f"select not_after>clock_timestamp() from auth.sessions where id='{SA}';")
        holder.communicate(timeout=30)
        out, err = reader.communicate(timeout=30)
        expired = c.must(f"select not_after<clock_timestamp() from auth.sessions where id='{SA}';")
        res = json.loads(out.strip().splitlines()[-1]) if out.strip() else ("ERR", err)
        if label == "r4-raw":
            record(scn, "E0", "RAW r4 05: call queued before expiry returns STALE binding metadata after expiry (CW1 finding reproduced)",
                   isinstance(pb, dict) and queued and still_valid == "t" and expired == "t" and isinstance(res, dict), res)
        else:
            record(scn, "E1", "r3 05: call queued before expiry decides with the post-lock clock and returns null",
                   isinstance(pb, dict) and queued and still_valid == "t" and expired == "t" and res is None, res)
    except Exception as e:
        record(scn, "EX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


def envelope_seed(c):
    cols = c.must("select string_agg(attname||':'||format_type(atttypid,atttypmod)||':'||attnotnull, ',' order by attnum) "
                  "from pg_attribute where attrelid='autotax_private.mst_vault_envelopes_v1'::regclass and attnum>0 and not attisdropped;")
    log("envelope columns: " + cols)
    return cols


def stop_reforward(target, port, fp):
    scn = f"{target}-r5-stop-reforward"
    c = C(scn, port)
    try:
        build(c, target)
        cols = envelope_seed(c)
        cred(c, A, "credS", counter=5)
        # Synthetic envelope row (ADAPTED seed as postgres: real envelopes come from broker complete).
        c.must(f"insert into autotax_private.mst_vault_envelopes_v1(user_id,epoch,envelope) values "
               f"('{A}',1,'cfk1.v1.'||substr(translate(encode(sha256(random()::text::bytea)||sha256(random()::text::bytea),'base64'),E'\\n=',''),1,80));")
        b = challenge(c, A, SA, purpose="recover")
        t, ok = issue(c, b, [{"id": "credS", "revision": 1}])
        orig = (c.must(CRED_FP), c.must(ENV_FP), c.must("select count(*) from autotax_private.mst_vault_envelopes_v1;"))
        c.file(STOP)
        denied = c.cer("read", t)
        priv = c.must(f"select has_function_privilege('autotax_vault_ceremony','{SIG}','execute');")
        record(scn, "S1", "operational stop: ceremony role cannot execute the store; outstanding ticket cleared",
               ok is True and isinstance(denied, tuple) and "permission denied" in denied[1] and priv == "f"
               and c.must("select count(*) from autotax_private.mst_vault_ceremony_tickets_v1;") == "0", denied)
        record(scn, "S2", "stop preserves credential registration (row md5 incl. counter/revision) and envelope bytes",
               (c.must(CRED_FP), c.must(ENV_FP)) == orig[:2] and orig[2] == "1", orig)
        code, out = c.file(STOP, ok=False)
        record(scn, "S3", "second stop refused (already stopped)", code != 0 and "already stopped" in out, out[-160:])
        code, out = c.file(REFWD, ok=False)
        record(scn, "S4", "re-forward applies with the exact r3 fingerprint gate", code == 0 and c.must(FP) == fp, out[-160:])
        record(scn, "S5", "after re-forward the same credential and envelope remain byte-identical",
               (c.must(CRED_FP), c.must(ENV_FP)) == orig[:2], orig[:2])
        b2 = challenge(c, A, SA, purpose="recover")
        t2, ok2 = issue(c, b2, [{"id": "credS", "revision": 1}])
        r = consume(c, t2, b2, "credS", prev=5, new=6)
        record(scn, "S6", "after re-forward the same credential completes a new ceremony (counter 5 -> 6)",
               ok2 is True and r is True and c.must("select counter from autotax_private.mst_vault_device_credentials_v1 where credential_id='credS';") == "6", r)
        code, out = c.file(REFWD, ok=False)
        record(scn, "S7", "re-forward refused while running", code != 0 and "not stopped" in out, out[-160:])
        c.file(STOP)
        c.must("alter function public.autotax_vault_ceremony_v1(text,jsonb) set statement_timeout = '1s';")
        code, out = c.file(REFWD, ok=False)
        record(scn, "S8", "re-forward refuses a store whose body drifted while stopped (fingerprint gate kept)",
               code != 0 and "unexpected store body" in out
               and c.must(f"select has_function_privilege('autotax_vault_ceremony','{SIG}','execute');") == "f", out[-160:])
        c.must("alter function public.autotax_vault_ceremony_v1(text,jsonb) reset statement_timeout;")
        code, out = c.file(RBU, ok=False)
        record(scn, "S9", "destructive rollback refused while credentials exist (stop is the after-use path)",
               code != 0 and "REFUSED_IN_USE" in out and c.must(CRED_FP) != "none", out[-160:])
        c.must(f"delete from auth.users where id='{A}';")
        left = c.must(f"select (select count(*) from autotax_private.mst_vault_device_credentials_v1)+(select count(*) from autotax_private.mst_vault_envelopes_v1 where user_id='{A}');")
        record(scn, "S10", "legitimate account deletion still cascades the owner's credentials/envelopes while stopped", left == "0", left)
    except Exception as e:
        record(scn, "SX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


def rollback_before_use(target, port):
    scn = f"{target}-r5-rollback-before-use"
    c = C(scn, port)
    try:
        pre = build(c, target)
        b = challenge(c, A, SA)
        cred(c, A, "credTmp")
        issue(c, b, [{"id": "credTmp", "revision": 1}])
        c.must("delete from autotax_private.mst_vault_device_credentials_v1;")  # never used: no registration remains
        c.file(RBU)
        c.must(f"delete from auth.sessions where user_id='{A}'; delete from public.addon_profiles where user_id in ('{A}','{B}');"
               f" delete from autotax_private.mst_vault_challenges_v1; delete from auth.users where id in ('{A}','{B}');")
        post = c.must(DIGEST)
        record(scn, "RB1", "before-use rollback restores the exact pre-ceremony schema/ACL/role digest", post == pre, f"{pre} {post}")
        code, out = c.file(RBU, ok=False)
        record(scn, "RB2", "second rollback refused by its preimage guard", code != 0, out[-160:])
        code, out = c.file(CER, ok=False)
        record(scn, "RB3", "forward re-applies cleanly after rollback", code == 0, out[-160:])
    except Exception as e:
        record(scn, "RBX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


def integration(target, port):
    scn = f"{target}-r5-issuer-it"
    c = C(scn, port)
    try:
        build(c, target)
        env = dict(os.environ, PGHOST="127.0.0.1", PGPORT=str(port), PGUSER="postgres", PGDATABASE="t",
                   PATH=PG_BIN + os.pathsep + os.environ["PATH"],
                   CC1_ISSUER=os.path.join(WEB, "cloudflare", "vault-key-service", "issuer", "trusted-grant-issuer.mjs"),
                   CC1_A=A, CC1_SA=SA, CC1_SB=SB, CC1_B=B)
        p = subprocess.run(["node", os.path.join(HERE, "ceremony-issuer-it-r5.mjs")], env=env, capture_output=True,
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


fp = build_reforward()
log(f"r3 store fingerprint {fp}")
print("r3 store fingerprint", fp)
for tgt, base in (("production", 55803), ("staging", 55823)):
    discard(tgt, base)
    expiry(tgt, base + 2, BUNDLE_R4, "r4-raw")
    expiry(tgt, base + 4, BUNDLE, "r3")
    stop_reforward(tgt, base + 6, fp)
    rollback_before_use(tgt, base + 8)
    integration(tgt, base + 10)
json.dump(results, open(os.path.join(OUT, "r5-ceremony-results.json"), "w"), indent=1)
n = sum(1 for r in results if r["status"] == "PASS")
print(f"TOTAL {n}/{len(results)} PASS")
log(f"TOTAL {n}/{len(results)} PASS")
