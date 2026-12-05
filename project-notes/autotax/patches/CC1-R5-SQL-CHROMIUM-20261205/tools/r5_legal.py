"""CC1 r5 delta tests for cc1/08: cross-client checkout contract (X*) and the staging variant (G*).
Fixture = A6 synthetic checkout fixture (as legal_tests.py). Staging shape: the cloud order body is replaced by the
exact staging source (hddv 0c73ee86 cloud-checkout.staging.sql, fingerprint b689fcc4 = A8 live staging capture) and
Tendoo v127 + Tendoo plan/redemption tables are removed (absent on staging).
usage: r5_legal.py <pg_bin> <a6_src_dir> <bundle_r5> <out_dir> <staging_cloud_sql>
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STAGING_CLOUD = sys.argv[5]
sys.argv = sys.argv[:5]
src = open(os.path.join(HERE, "legal_tests.py"), encoding="utf-8").read()
exec(compile(src[:src.index("\ndef forward_suite(")], "legal_tests.py", "exec"))
logf.close()
logf = open(os.path.join(OUT, "r5-legal.log"), "w", encoding="utf-8", newline="\n")
FWD_S = os.path.join(BUNDLE, "cc1", "08-legal-consent-backend-staging.sql")
S1B = "10000000-0000-4000-8000-0000000000cb"  # same owner, second (Add-on) session
POL = "CC1-SYNTH-1"


def val(res):
    code, out = res
    if code != 0:
        return ("ERR", out[-240:])
    line = out.splitlines()[-1] if out else ""
    try:
        return json.loads(line)
    except ValueError:
        return line


def quote(c, sid, kind, pkg, mst="null", coupon="null", repl="null"):
    return val(c.as_user(U1, sid, f"select public.autotax_legal_quote_v1('{kind}','{pkg}',{mst},{coupon},{repl},'capacity','{POL}');"))


def confirm(c, sid, q):
    return val(c.as_user(U1, sid, f"select public.autotax_legal_confirm_v1('{q['quote_id']}','{POL}',true);"))


def enable(c):
    c.must(f"insert into autotax_legal_private.policy_versions(version,terms_sha256,privacy_sha256,enabled) "
           f"values('{POL}',repeat('c',64),repeat('d',64),true); select 1;")


def setup(c, staging=False):
    if staging:  # staging has no Tendoo plan table: seed() minus that row
        c.must(f"""insert into auth.users(id,raw_user_meta_data) values('{U1}','{{}}'),('{U2}','{{}}');
insert into auth.sessions(id,user_id,not_after) values('{S1}','{U1}',null),('{S1X}','{U1}',now()-interval '1 minute'),('{S2}','{U2}',null);
insert into public.addon_package_catalog values('MST30','mst',15000,1,30,true,null);
insert into public.addon_usage_modes values('{U1}','mst');
insert into public.addon_mst_assignments values('{U1}','0000000000');
select 1;""")
    else:
        seed(c)
    c.must(f"insert into auth.sessions(id,user_id,not_after) values('{S1B}','{U1}',null);"
           "insert into public.addon_package_catalog values('MST90','mst',40000,3,90,true,null); select 1;")


def orders(c, table="public.addon_orders"):
    return int(c.must(f"select count(*) from {table} where user_id='{U1}';"))


def cross_client():
    scn = "r5-legal-cross-client-production"
    c = fresh(scn, 55871)
    try:
        code, out = c.file(FWD)
        record(scn, "X0", "r5 production 08 applies (live production fingerprints 3/3)", code == 0, out[-160:])
        setup(c)
        r = val(c.as_user(U1, S1, "select public.autotax_legal_checkout_pending_v1();"))
        record(scn, "X1", "pending lookup is empty and inert before any policy/receipt", r == [], r)
        enable(c)
        n0 = orders(c)
        qa, qb = quote(c, S1, "package", "MST30"), quote(c, S1B, "package", "MST30")
        ra = confirm(c, S1, qa)
        rb = confirm(c, S1B, qb)
        record(scn, "X2", "Web and Add-on sessions confirm the same package scope: one order; the second gets the first receipt (pending_existing)",
               isinstance(ra, dict) and ra.get("replayed") is False and isinstance(rb, dict) and rb.get("pending_existing") is True
               and rb.get("receipt_id") == ra.get("receipt_id") and rb.get("transaction_id") == ra.get("transaction_id")
               and orders(c) == n0 + 1, f"{ra} | {rb}")
        pend = val(c.as_user(U1, S1B, "select public.autotax_legal_checkout_pending_v1();"))
        other = val(c.as_user(U2, S2, "select public.autotax_legal_checkout_pending_v1();"))
        anon = c.as_user(None, None, "select public.autotax_legal_checkout_pending_v1();", role="anon")
        expired = c.as_user(U1, S1X, "select public.autotax_legal_checkout_pending_v1();")
        record(scn, "X3", "pending lookup: owner sees the order from either session; other owner empty; anon denied; expired session refused",
               isinstance(pend, list) and len(pend) == 1 and pend[0]["transaction_id"] == ra["transaction_id"]
               and "bank" not in json.dumps(pend) and other == [] and err_is(anon, "permission denied")
               and err_is(expired, "legal_session_required"), f"{pend} | {other}")
        qc = quote(c, S1, "package", "MST90")
        rc = confirm(c, S1, qc)
        record(scn, "X4", "a different package scope is a separate purchase (new order)",
               isinstance(rc, dict) and rc.get("replayed") is False and orders(c) == n0 + 2, rc)
        # Pending order expires -> a new identical scope creates a new order.
        c.must(f"update public.addon_orders set qr_expires_at=now()-interval '1 second' where id='{ra['transaction_id']}';")
        rd = confirm(c, S1, quote(c, S1, "package", "MST30"))
        record(scn, "X5", "after the pending order's QR expired, the same scope creates a new order",
               isinstance(rd, dict) and rd.get("replayed") is False and orders(c) == n0 + 3, rd)
        # Concurrent confirms from two sessions of two quotes of the same scope.
        c.must(f"update public.addon_orders set qr_expires_at=now()-interval '1 second' where id='{rd['transaction_id']}';")
        q1, q2 = quote(c, S1, "package", "MST30"), quote(c, S1B, "package", "MST30")
        procs = []
        for sid, q in ((S1, q1), (S1B, q2)):
            body = (f"begin;\nset local role authenticated;\nselect set_config('test.uid','{U1}',true);\n"
                    f"select set_config('test.sid','{sid}',true);\nselect pg_sleep(0.2);\n"
                    f"select public.autotax_legal_confirm_v1('{q['quote_id']}','{POL}',true);\ncommit;\n")
            p = subprocess.Popen(c.args(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
            p.stdin.write(body)
            p.stdin.close()
            procs.append(p)
        outs = [p.communicate(timeout=60) for p in procs]
        log(f"concurrent: {outs}")
        res = [json.loads(o.strip().splitlines()[-1]) for o, _ in outs]
        record(scn, "X6", "two concurrent confirms of two quotes (two sessions, same scope): exactly one new order, both get one receipt",
               orders(c) == n0 + 4 and len({x["receipt_id"] for x in res}) == 1
               and sorted(bool(x.get("pending_existing")) for x in res) == [False, True], res)
        # Explicit replacement of the pending order still reaches the legacy replacement path.
        pend_id = res[0]["transaction_id"]
        rr = confirm(c, S1, quote(c, S1, "package", "MST30", repl=f"'{pend_id}'"))
        st = c.must(f"select status from public.addon_orders where id='{pend_id}';")
        record(scn, "X7", "explicit replacement quote (replace_order_id = pending order) is not short-circuited",
               isinstance(rr, dict) and rr.get("replayed") is False and rr.get("transaction_id") != pend_id, f"{rr} old={st}")
        # Tendoo: same MST from two sessions.
        nt = orders(c, "public.autotax_tendoo_orders_v125")
        ta = confirm(c, S1, quote(c, S1, "tendoo", "TENDOO365", mst="'0000000000'"))
        tb = confirm(c, S1B, quote(c, S1B, "tendoo", "TENDOO365", mst="'0000000000'"))
        record(scn, "X8", "Tendoo v127 (no pending limit) from two sessions: one Tendoo order; second gets pending_existing",
               isinstance(ta, dict) and ta.get("transaction_kind") == "tendoo_order" and isinstance(tb, dict)
               and tb.get("pending_existing") is True and orders(c, "public.autotax_tendoo_orders_v125") == nt + 1, f"{ta} | {tb}")
        r = c.as_user(U1, S1, "select public.autotax_create_package_order_v200('MST30',null,null,'capacity')->>'success';")
        record(scn, "X9", "old client: legacy v200 still works unchanged (legacy enforcement is a later separate step)",
               r[0] == 0 and r[1].splitlines()[-1] == "true", r[1][-120:])
        c.file(DIS)
        r = c.as_user(U1, S1, "select public.autotax_legal_checkout_pending_v1();")
        record(scn, "X10", "disable revokes the pending lookup together with quote/confirm; receipts kept",
               err_is(r, "permission denied") and int(c.must("select count(*) from autotax_legal_private.receipts;")) >= 4, r[1][-120:])
    except Exception as e:
        record(scn, "XX", "scenario completed without harness error", False, e)
    finally:
        c.stop()


def staging_shape(c):
    text = open(STAGING_CLOUD, encoding="utf-8").read()
    m = re.search(r"CREATE OR REPLACE FUNCTION public\.autotax_create_cloud_order_v1\(.*?\$order\$.*?\$order\$;", text, re.S)
    c.must(m.group(0))
    fp = c.must("select md5(pg_get_functiondef('public.autotax_create_cloud_order_v1(text,text)'::regprocedure));")
    c.must("drop function public.autotax_tendoo_checkout_v127(text,text,uuid);"
           "drop table if exists public.autotax_tendoo_coupon_redemptions_v127 cascade;"
           "drop table if exists public.autotax_tendoo_plans_v125 cascade; select 1;")
    return fp


def staging():
    scn = "r5-legal-staging-variant"
    c = fresh(scn, 55873)
    try:
        fp = staging_shape(c)
        record(scn, "G0", "staging cloud body from hddv 0c73ee86 reproduces the live staging fingerprint b689fcc4", fp == "b689fcc4143f5914914340602b61e7e6", fp)
        code, out = c.file(FWD)
        record(scn, "G1", "production 08 refuses the staging-shaped target (gate kept, not bypassed)",
               code != 0 and "CC1 08 preimage" in out, out[-160:])
        pre = c.must(LEGACY_FP)
        code, out = c.file(FWD_S)
        record(scn, "G2", "staging 08 applies on the staging shape; legacy bodies/ACL unchanged", code == 0 and c.must(LEGACY_FP) == pre, out[-160:])
        setup(c, staging=True)
        enable(c)
        n0 = orders(c)
        ra = confirm(c, S1, quote(c, S1, "package", "MST30"))
        rb = confirm(c, S1B, quote(c, S1B, "package", "MST30"))
        record(scn, "G3", "staging: package quote/confirm works and the cross-client guard gives one order",
               isinstance(ra, dict) and isinstance(rb, dict) and rb.get("pending_existing") is True and orders(c) == n0 + 1, f"{ra} | {rb}")
        t = quote(c, S1, "tendoo", "TENDOO365", mst="'0000000000'")
        record(scn, "G4", "staging: Tendoo through the legal path refused tendoo_sale_not_ready (v127 absent)",
               isinstance(t, tuple) and "tendoo_sale_not_ready" in t[1], t)
        pend = val(c.as_user(U1, S1B, "select public.autotax_legal_checkout_pending_v1();"))
        record(scn, "G5", "staging pending lookup works without any Tendoo table", isinstance(pend, list) and len(pend) == 1, pend)
    except Exception as e:
        record(scn, "GX", "scenario completed without harness error", False, e)
    finally:
        c.stop()
    scn = "r5-legal-staging-rollback"
    c = fresh(scn, 55875)
    try:
        staging_shape(c)
        pre = c.must(DIGEST)
        code, out = c.file(FWD_S)
        code2, out2 = c.file(RB)
        record(scn, "G6", "staging variant before-use rollback restores the exact pre-forward digest",
               code == 0 and code2 == 0 and c.must(DIGEST) == pre, out2[-160:])
        code, out = c.file(FWD_S)
        record(scn, "G7", "staging variant re-applies after rollback", code == 0, out[-160:])
    except Exception as e:
        record(scn, "GX2", "scenario completed without harness error", False, e)
    finally:
        c.stop()
    scn = "r5-legal-staging-on-production"
    c = fresh(scn, 55877)
    try:
        code, out = c.file(FWD_S)
        record(scn, "G8", "staging 08 refuses a production-shaped target (v127 present / cloud 7e0d1c52)",
               code != 0 and ("present: this is the staging variant" in out or "does not match" in out), out[-160:])
    except Exception as e:
        record(scn, "GX3", "scenario completed without harness error", False, e)
    finally:
        c.stop()


cross_client()
staging()
json.dump(results, open(os.path.join(OUT, "r5-legal-results.json"), "w"), indent=1)
n = sum(1 for r in results if r["status"] == "PASS")
print(f"TOTAL {n}/{len(results)} PASS")
log(f"TOTAL {n}/{len(results)} PASS")
