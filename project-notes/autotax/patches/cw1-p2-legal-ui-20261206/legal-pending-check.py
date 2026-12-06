"""Replay scoped Legal08 pending receipt checks on isolated PostgreSQL, using CC1's fixture."""
import pathlib
import sys

mode, qa_dir, *args = sys.argv[1:]
assert mode in ("baseline", "delta")
qa_dir = pathlib.Path(qa_dir)
sys.argv = [str(qa_dir / "r5_legal.py"), *args, "unused"]
__file__ = sys.argv[0]
src = (qa_dir / "r5_legal.py").read_text()
exec(compile(src[:src.index("\ncross_client()")], __file__, "exec"))
scn = mode
c = fresh(mode, 55881)
try:
    legacy = c.must(LEGACY_FP)
    code, out = c.file(FWD)
    assert code == 0, out
    assert c.must(LEGACY_FP) == legacy
    setup(c)
    enable(c)
    initial = orders(c)
    qa, qb = quote(c, S1, "package", "MST30"), quote(c, S1B, "package", "MST30")
    ra, rb = confirm(c, S1, qa), confirm(c, S1B, qb)
    tid, rid = ra["transaction_id"], ra["receipt_id"]
    record(scn, "Q1", "two sessions have one pending order and receipt", rb["receipt_id"] == rid and orders(c) == initial + 1)
    pending_request = "select public.autotax_legal_checkout_pending_v1();"
    pending = val(c.as_user(U1, S1B, pending_request))
    other = val(c.as_user(U2, S2, pending_request))
    unauth = c.as_user(None, None, pending_request, role="anon")
    record(scn, "Q2", "pending list reports one receipt; another owner sees none; anon denied",
           len(pending) == 1 and pending[0]["receipt_id"] == rid and other == [] and err_is(unauth, "permission denied"))
    wrong_session = c.as_user(U1, S1, f"select public.autotax_legal_confirm_v1('{qb['quote_id']}','{POL}',true);")
    record(scn, "Q3", "original quote remains bound to issuing session", err_is(wrong_session, "legal_quote_missing"))
    c.must("update public.addon_package_catalog set price_vnd=price_vnd+1000 where code='MST30';")
    third = "10000000-0000-4000-8000-0000000000cc"
    c.must(f"insert into auth.sessions(id,user_id,not_after) values('{third}','{U1}',null);")
    mismatch = confirm(c, third, quote(c, third, "package", "MST30"))
    record(scn, "Q4", "changed quoted price cannot reuse prior receipt or create another order",
           isinstance(mismatch, tuple) and 'legal_pending_incompatible' in str(mismatch) and orders(c) == initial + 1, mismatch)
    c.must("update public.addon_package_catalog set price_vnd=price_vnd-1000 where code='MST30';")
    c.must(f"update public.addon_orders set qr_expires_at=now()-interval '1 second' where id='{tid}';")
    retry = confirm(c, S1B, qb)
    record(scn, "Q5", "retry of second quote after QR expiry returns first receipt without another order",
           isinstance(retry, dict) and retry.get("receipt_id") == rid and orders(c) == initial + 1, retry)
    if mode == "delta":
        c.must(f"update autotax_legal_private.quotes set expires_at=now()-interval '1 second' where id='{qb['quote_id']}';")
        old_quote_retry = confirm(c, S1B, qb)
        record(scn, "Q6", "linked receipt replay survives the original quote expiry within retention",
               isinstance(old_quote_retry, dict) and old_quote_retry.get("receipt_id") == rid and orders(c) == initial + 1)
        new_quote = confirm(c, S1, quote(c, S1, "package", "MST30"))
        record(scn, "Q7", "new quote after previous order expiry remains eligible",
               isinstance(new_quote, dict) and new_quote["transaction_id"] != tid and orders(c) == initial + 2)
        count = c.must("select count(*) from autotax_legal_private.receipts;")
        rc, _ = c.file(DIS)
        record(scn, "Q8", "disable revokes lookup and preserves receipts; legacy functions untouched",
               rc == 0 and err_is(c.as_user(U1, S1, pending_request), "permission denied")
               and c.must("select count(*) from autotax_legal_private.receipts;") == count and c.must(LEGACY_FP) == legacy)
finally:
    c.stop()
json.dump(results, open(pathlib.Path(OUT) / "results.json", "w"), indent=2)
failures = {r["id"] for r in results if r["status"] == "FAIL"}
assert failures == ({"Q4", "Q5"} if mode == "baseline" else set()), failures
if mode == "baseline":
    assert isinstance(retry, dict) and retry.get("receipt_id") != rid and retry.get("replayed") is False
