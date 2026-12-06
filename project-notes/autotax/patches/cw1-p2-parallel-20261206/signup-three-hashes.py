"""Local-only acceptance of the previously delivered CC1 signup receipt trigger."""
from pathlib import Path
import json
import sys

fixture, *args = sys.argv[1:]
src = Path(fixture).read_text()
sys.argv = [fixture, *args]
exec(compile(src[:src.index("\ndef forward_suite(")], fixture, "exec"))
scn = "signup-trigger"
c = fresh("signup", 55883)
try:
    code, out = c.file(FWD)
    assert code == 0, out
    version = "CW1-SYNTHETIC"
    c.must(f"insert into autotax_legal_private.policy_versions(version,terms_sha256,privacy_sha256,payment_sha256,enabled) values('{version}',repeat('a',64),repeat('b',64),repeat('c',64),true);")
    receipt_count = "select count(*) from autotax_legal_private.receipts;"
    def signup(n, metadata):
        uid = f"00000000-0000-4000-8000-{n:012d}"
        c.must(f"insert into auth.users(id,raw_user_meta_data) values('{uid}','{json.dumps(metadata)}');")
        return uid
    accepted = {"terms_accepted": True, "terms_version": version,
                "terms_sha256": "a"*64, "privacy_sha256": "b"*64, "payment_sha256": "c"*64, "accepted_at": "2000-01-01T00:00:00Z"}
    signup(1, accepted)
    record(scn, "S1", "Legal08 baseline is inert until the actual trigger is attached", c.must(receipt_count) == "0")
    c.must("create trigger autotax_legal_capture_signup after insert on auth.users for each row execute function autotax_legal_private.capture_signup();")
    correct = signup(2, accepted)
    result = c.must(f"select purpose,policy_version,terms_sha256,privacy_sha256,payment_sha256,accepted_at>now()-interval '1 minute' from autotax_legal_private.receipts where owner_id='{correct}';")
    record(scn, "S2", "receipt uses server version, hashes and time",
           result == f"signup|{version}|{'a'*64}|{'b'*64}|{'c'*64}|t", result)
    uid = signup(3, {})
    signup(4, {"terms_accepted": True, "terms_version": "stale"})
    signup(5, {"terms_accepted": "true", "terms_version": version})
    record(scn, "S3", "legacy signup, stale policy and string true create accounts without invented receipts",
           c.must("select count(*) from auth.users;") == "5" and c.must(receipt_count) == "1")
    c.must(f"update auth.users set raw_user_meta_data='{json.dumps(accepted)}' where id='{uid}';")
    record(scn, "S4", "later metadata edits cannot fabricate a signup receipt", c.must(receipt_count) == "1")
    c.must("drop trigger autotax_legal_capture_signup on auth.users;")
    signup(6, accepted)
    record(scn, "S5", "removing trigger preserves existing receipt and legacy signup", c.must(receipt_count) == "1")
finally:
    c.stop()
json.dump(results, open(Path(OUT) / "results.json", "w"), indent=2)
assert all(row["status"] == "PASS" for row in results)
