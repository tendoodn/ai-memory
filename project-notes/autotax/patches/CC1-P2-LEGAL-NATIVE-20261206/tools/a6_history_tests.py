"""CC1 isolated PG17 test of A6 history-review.sql / history-rollback.sql (A6 evidence 54207491) on the exact Legal08
three-hash postimage 999ce895 (R5 cc1/08 + CW1 pending-fix 58834865 + A8 three-hash patch 2d6d601f, LF).
Follows A6 history-test-plan.md. Fixture = A6 synthetic legal fixture (CW1 three-hash seed adaptation); synthetic data only.
usage: a6_history_tests.py <legal_tests.py> <pg_bin> <a6_fixture_dir> <bundle_dir> <out_dir> <history_review.sql> <history_rollback.sql> <cc1_disable_history_proposal.sql>
"""
import json
import sys
from pathlib import Path

LT, PG, FX, BUNDLE, OUT, HIST, HRB, DIS_HIST = sys.argv[1:9]
sys.argv = [LT, PG, FX, BUNDLE, OUT]
src = Path(LT).read_text(encoding="utf-8")
exec(compile(src[:src.index("\ndef forward_suite(")], "legal_tests.py", "exec"))
logf.close()
logf = open(Path(OUT) / "a6-history.log", "w", encoding="utf-8", newline="\n")
U3 = "00000000-0000-4000-8000-0000000000c3"   # account deleted during test
S3 = "10000000-0000-4000-8000-0000000000c3"
SDEL = "10000000-0000-4000-8000-0000000000ce"  # deleted session of U1
H = lambda ch: ch * 64
POL_OLD, POL_NEW = "CC1-HIST-OLD", "CC1-HIST-NEW"
CALL = "select public.autotax_legal_receipt_history_v1({a},{b});"


def call(c, uid, sid, a="null", b="null", role="authenticated", fn="public.autotax_legal_receipt_history_v1"):
    code, out = c.as_user(uid, sid, f"select {fn}({a},{b});", role=role)
    if code != 0:
        return ("ERR", out[out.find("ERROR"):][:300] if "ERROR" in out else out[-300:])
    return json.loads(out.splitlines()[-1])


def lit(v):
    return "null" if v is None else f"'{v}'"


scn = "a6-history"
c = fresh("a6-history", 55861)
try:
    seed(c)
    assert c.file(FWD)[0] == 0, "Legal08 forward"
    # policy registry: an old (now disabled) version and the current one; synthetic hashes only
    c.must(f"""insert into autotax_legal_private.policy_versions(version,terms_sha256,privacy_sha256,payment_sha256,enabled)
values('{POL_OLD}','{H('1')}','{H('2')}','{H('3')}',false),('{POL_NEW}','{H('4')}','{H('5')}','{H('6')}',true);
insert into auth.users(id,raw_user_meta_data) values('{U3}','{{}}');
insert into auth.sessions(id,user_id,not_after) values('{S3}','{U3}',null),('{SDEL}','{U1}',null);""")
    # 23 receipts for U1: 5 share one timestamp; 3 for U2 at the same timestamp; 2 for U3. Old receipts keep old hashes.
    c.must(f"""insert into autotax_legal_private.receipts(owner_id,policy_version,terms_sha256,privacy_sha256,payment_sha256,accepted_at,purpose,transaction_kind,transaction_id,amount_vnd,offer)
select '{U1}', case when g<=10 then '{POL_OLD}' else '{POL_NEW}' end,
 case when g<=10 then '{H('1')}' else '{H('4')}' end, case when g<=10 then '{H('2')}' else '{H('5')}' end, case when g<=10 then '{H('3')}' else '{H('6')}' end,
 case when g between 8 and 12 then timestamptz '2026-12-01 10:00:00+07' else timestamptz '2026-11-01 00:00:00+07' + g*interval '1 hour' end,
 'checkout','package',gen_random_uuid(),15000*g,jsonb_build_object('package','MST30','owner_note','INTERNAL-'||g,'bank','SECRET-BANK-'||g)
from generate_series(1,23) g;
insert into autotax_legal_private.receipts(owner_id,policy_version,terms_sha256,privacy_sha256,payment_sha256,accepted_at,purpose,transaction_kind,transaction_id,amount_vnd,offer)
select '{U2}','{POL_NEW}','{H('4')}','{H('5')}','{H('6')}',timestamptz '2026-12-01 10:00:00+07','checkout','cloud',gen_random_uuid(),1000,'{{}}'::jsonb from generate_series(1,3);
insert into autotax_legal_private.receipts(owner_id,policy_version,terms_sha256,privacy_sha256,payment_sha256,purpose,transaction_kind,transaction_id)
values('{U3}','{POL_NEW}','{H('4')}','{H('5')}','{H('6')}','signup','signup','{U3}');""")
    truth = c.must(f"select string_agg(id::text,',' order by accepted_at desc,id desc) from autotax_legal_private.receipts where owner_id='{U1}';").split(",")
    pre_digest = c.must(DIGEST)
    receipts_before = c.must("select md5(string_agg(r::text,'|' order by id)) from autotax_legal_private.receipts r;")

    code, out = c.file(HIST)
    record(scn, "H0", "A6 history-review.sql applies unchanged on the Legal08 three-hash postimage (single transaction)", code == 0, out[-300:])
    acl = c.must("""select string_agg(p.oid::regprocedure||'|def='||p.prosecdef||'|cfg='||coalesce(array_to_string(p.proconfig,','),'')||'|acl='||coalesce(p.proacl::text,'-')
 ||'|auth='||has_function_privilege('authenticated',p.oid,'EXECUTE')||'|anon='||has_function_privilege('anon',p.oid,'EXECUTE')
 ||'|svc='||has_function_privilege('service_role',p.oid,'EXECUTE'),' ; ' order by p.proname desc)
 from pg_proc p where p.proname in ('receipt_history','autotax_legal_receipt_history_v1');""")
    parts = acl.split(" ; ")
    record(scn, "H1", "ACL: EXECUTE only authenticated (+owner), never PUBLIC/anon/service_role; private SECURITY DEFINER, public INVOKER; both search_path=''",
           len(parts) == 2 and all("|auth=true|anon=false|svc=false" in p and 'search_path=""' in p and "=X/" in p and "{=X" not in p and ",=X" not in p for p in parts)
           and "|def=true|" in parts[0] and "|def=false|" in parts[1], acl)

    p1 = call(c, U1, S1)
    ids1 = [r["receipt_id"] for r in p1] if isinstance(p1, list) else []
    record(scn, "H2", "page 1: exactly 20 newest receipts of the owner, ordered accepted_at desc, id desc (equal timestamps tie-broken by id)",
           ids1 == truth[:20], {"got": len(ids1)})
    last = p1[-1] if ids1 else {}
    p2 = call(c, U1, S1, lit(last.get("accepted_at")), lit(last.get("receipt_id")))
    ids2 = [r["receipt_id"] for r in p2] if isinstance(p2, list) else []
    record(scn, "H3", "page 2 (cursor = last row): returns the remaining 3, no duplicate, no gap; page 3 empty",
           ids2 == truth[20:] and not set(ids1) & set(ids2) and call(c, U1, S1, lit(p2[-1]["accepted_at"]), lit(p2[-1]["receipt_id"])) == [], {"p2": len(ids2)})
    # cursor inside the equal-timestamp group
    tie = [r for r in p1 if r["accepted_at"].startswith("2026-12-01")]
    mid = tie[1]
    pm = call(c, U1, S1, lit(mid["accepted_at"]), lit(mid["receipt_id"]))
    record(scn, "H4", "cursor inside a group of 5 equal timestamps continues exactly after that row (keyset on (accepted_at,id))",
           [r["receipt_id"] for r in pm] == truth[truth.index(mid["receipt_id"]) + 1:][:20], {"tie": len(tie)})
    half1 = call(c, U1, S1, lit(last["accepted_at"]), "null")
    half2 = call(c, U1, S1, "null", lit(last["receipt_id"]))
    record(scn, "H5", "half cursor (only time or only id) rejected legal_history_cursor_invalid",
           half1[0] == "ERR" and "legal_history_cursor_invalid" in half1[1] and half2[0] == "ERR" and "legal_history_cursor_invalid" in half2[1], [half1, half2])
    bad = call(c, U1, S1, lit(last["accepted_at"]), "'not-a-uuid'")
    record(scn, "H6", "malformed UUID cursor rejected by the argument parser", bad[0] == "ERR" and "uuid" in bad[1].lower(), bad)
    b_ids = c.must(f"select string_agg(id::text,',') from autotax_legal_private.receipts where owner_id='{U2}';").split(",")
    xb = call(c, U1, S1, "'2026-12-01 10:00:00+07'", lit(b_ids[0]))
    xb2 = call(c, U2, S2)
    record(scn, "H7", "cross-owner: B's receipt id as cursor never reveals B rows to A; B sees only its own 3",
           isinstance(xb, list) and all(r["receipt_id"] in truth for r in xb) and isinstance(xb2, list) and sorted(r["receipt_id"] for r in xb2) == sorted(b_ids), {"a_with_b_cursor": len(xb), "b": len(xb2)})
    old = [r for r in p1 + p2 if r["policy_version"] == POL_OLD]
    record(scn, "H8", "old receipts keep their original policy version and all three original hashes; server timestamps returned",
           len(old) == 10 and all(r["terms_sha256"] == H('1') and r["privacy_sha256"] == H('2') and r["payment_sha256"] == H('3') for r in old)
           and all(r.get("accepted_at") for r in p1), {"old": len(old)})
    keys = sorted(set().union(*[r.keys() for r in p1]))
    record(scn, "H9", "response fields limited to receipt_id/transaction_id/kind/purpose/policy+3 hashes/accepted_at/amount_vnd: no owner_id, offer, bank or credential data",
           keys == sorted(["receipt_id", "transaction_id", "transaction_kind", "purpose", "policy_version", "terms_sha256", "privacy_sha256", "payment_sha256", "accepted_at", "amount_vnd"])
           and "SECRET-BANK" not in json.dumps(p1) and "INTERNAL-" not in json.dumps(p1), keys)
    c.must(f"update auth.sessions set not_after=now()-interval '1 minute' where id='{S1X}'; delete from auth.sessions where id='{SDEL}';")
    deny = {"expired": call(c, U1, S1X), "deleted": call(c, U1, SDEL), "no_session": call(c, U1, None),
            "wrong_owner_session": call(c, U1, S2), "anon": call(c, None, None, role="anon")}
    record(scn, "H10", "expired, deleted, missing or other-owner session, and anon: all denied (legal_session_required / permission)",
           all(v[0] == "ERR" and "legal_session_required" in v[1] for k, v in deny.items() if k != "anon")
           and deny["anon"][0] == "ERR" and "permission denied" in deny["anon"][1], deny)
    svc = call(c, U1, S1, role="service_role")
    tbl = c.as_user(U1, S1, "select count(*) from autotax_legal_private.receipts;")
    record(scn, "H11", "service_role EXECUTE denied; authenticated direct read of the private receipts table denied",
           svc[0] == "ERR" and "permission denied" in svc[1] and tbl[0] != 0 and "permission denied" in tbl[1], [svc, tbl[1][-160:]])
    direct = call(c, U2, S2, fn="autotax_legal_api_private.receipt_history")
    record(scn, "H12", "private definer function called directly by the granted role still applies the session-owner predicate (B sees only B)",
           isinstance(direct, list) and sorted(r["receipt_id"] for r in direct) == sorted(b_ids), {"n": len(direct) if isinstance(direct, list) else direct})
    ro = c.as_user(U1, S1, "select public.autotax_legal_receipt_history_v1(null,null); select count(*) from pg_stat_xact_user_tables where n_tup_ins+n_tup_upd+n_tup_del>0;")
    record(scn, "H13", "read-only: the call writes no row (no tuple insert/update/delete in its transaction)", ro[0] == 0 and ro[1].splitlines()[-1] == "0", ro[1][-120:])
    n_before_dis = c.must("select count(*) from autotax_legal_private.receipts;")
    code, out = c.file(DIS)
    after_dis = call(c, U1, S1)
    record(scn, "H14a", "Legal08 disable (CC1 R5 file, RAW) after history: succeeds and keeps every receipt",
           code == 0 and c.must("select count(*) from autotax_legal_private.receipts;") == n_before_dis, {"dis": code, "receipts": n_before_dis})
    record(scn, "H14b", "after Legal08 disable the owner can still read own history (A6 plan: disable preserves owner history)",
           isinstance(after_dis, list) and len(after_dis) == 20, {"got": after_dis if not isinstance(after_dis, list) else len(after_dis)})
    c.must(f"delete from auth.users where id='{U3}';")
    record(scn, "H15", "legitimate account deletion cascades only that account's receipts",
           c.must(f"select count(*) from autotax_legal_private.receipts where owner_id='{U3}';") == "0"
           and c.must("select count(*) from autotax_legal_private.receipts;") == "26", "")
    receipts_mid = c.must("select md5(string_agg(r::text,'|' order by id)) from autotax_legal_private.receipts r;")
    code, out = c.file(HRB)
    gone = c.must("select count(*) from pg_proc where proname in ('receipt_history','autotax_legal_receipt_history_v1');")
    record(scn, "H16", "A6 history-rollback.sql removes only the two functions and preserves every receipt byte-for-byte",
           code == 0 and gone == "0" and c.must("select md5(string_agg(r::text,'|' order by id)) from autotax_legal_private.receipts r;") == receipts_mid, out[-200:])
    code2, out2 = c.file(HIST)
    record(scn, "H17", "forward re-applies after rollback; a second forward is refused (function already exists)",
           code2 == 0 and c.file(HIST)[0] != 0, out2[-200:])
finally:
    c.stop()

# Variant: same setup, Legal08 disable replaced by the CC1 P2 proposal (only change: keep schema USAGE when history exists).
scn = "a6-history-disable-proposal"
c = fresh("a6-hist-dis", 55862)
try:
    seed(c)
    assert c.file(FWD)[0] == 0
    c.must(f"""insert into autotax_legal_private.policy_versions(version,terms_sha256,privacy_sha256,payment_sha256,enabled)
values('{POL_NEW}','{H('4')}','{H('5')}','{H('6')}',true);
insert into autotax_legal_private.receipts(owner_id,policy_version,terms_sha256,privacy_sha256,payment_sha256,purpose,transaction_kind,transaction_id,amount_vnd,offer)
select u,'{POL_NEW}','{H('4')}','{H('5')}','{H('6')}','checkout','package',gen_random_uuid(),15000,'{{}}'::jsonb
from (values('{U1}'::uuid),('{U1}'),('{U2}')) v(u);""")
    assert c.file(HIST)[0] == 0
    code, out = c.file(DIS_HIST)
    priv = c.must("""select string_agg(p.oid::regprocedure||'='||has_function_privilege('authenticated',p.oid,'EXECUTE'),' ; ' order by 1)
 from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname in ('autotax_legal_api_private','public') and p.proname ~ '^(autotax_legal|issue_quote|confirm_quote|pending_checkouts|session_owner|receipt_history)';""")
    a, b = call(c, U1, S1), call(c, U2, S2)
    record(scn, "V1", "proposal disable applies (its own postimage guard passes): policy disabled, policy_current null",
           code == 0 and c.must("select count(*) from autotax_legal_private.policy_versions where enabled;") == "0"
           and c.must("select public.autotax_legal_policy_current_v1() is null;") == "t", out[-200:])
    record(scn, "V2", "after proposal disable: owner reads own history (A 2 rows, B 1 row), never the other owner's",
           isinstance(a, list) and len(a) == 2 and isinstance(b, list) and len(b) == 1, {"a": a if not isinstance(a, list) else len(a), "b": b if not isinstance(b, list) else len(b)})
    record(scn, "V3", "after proposal disable: authenticated has EXECUTE only on the two history functions (+policy_current); quote/confirm/pending/session_owner denied",
           all((v == "true") == (k.split("(")[0] in ("autotax_legal_api_private.receipt_history", "autotax_legal_receipt_history_v1", "autotax_legal_policy_current_v1"))
               for k, v in (x.rsplit("=", 1) for x in priv.split(" ; "))), priv)
    q = c.as_user(U1, S1, "select public.autotax_legal_quote_v1('package','MST30','0000000000',null,null,'mst','"+POL_NEW+"');")
    pend = c.as_user(U1, S1, "select public.autotax_legal_checkout_pending_v1();")
    record(scn, "V4", "negative control: quote and pending RPCs still denied after proposal disable", q[0] != 0 and "permission denied" in q[1] and pend[0] != 0 and "permission denied" in pend[1],
           [q[1][-120:], pend[1][-120:]])
    anon = call(c, None, None, role="anon"); exp = call(c, U1, S1X)
    record(scn, "V5", "negative control: anon and expired session still denied history after proposal disable",
           anon[0] == "ERR" and exp[0] == "ERR" and "legal_session_required" in exp[1], [anon, exp])
    code, out = c.file(HRB)
    record(scn, "V6", "history rollback after proposal disable removes the functions; receipts kept (3)",
           code == 0 and c.must("select count(*) from autotax_legal_private.receipts;") == "3"
           and c.must("select count(*) from pg_proc where proname in ('receipt_history','autotax_legal_receipt_history_v1');") == "0", out[-200:])
finally:
    c.stop()
json.dump(results, open(Path(OUT) / "a6-history-results.json", "w"), indent=2)
print(f"TOTAL {sum(r['status'] == 'PASS' for r in results)}/{len(results)} PASS")
