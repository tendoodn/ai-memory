# CC1: resolve the 4 A6-on-cd2870ca cherry-pick conflicts by intent (not mechanically).
# Rule: every conflict hunk takes the CW1 (HEAD) side, then A6's intent is re-applied as explicit token edits:
#   - signin-auth-v1.js / account-modal.js cache-busters -> 20261205-a6legal1 (A6 changed those files)
#   - legal-checkout-v1.js prepended to the SW precache lists (A6 added that file)
#   - SW cache names bumped above CW1's (v319->v320 root, v311->v312 lite) so clients drop CW1's caches
import re, sys, pathlib
root = pathlib.Path(sys.argv[1])
HUNK = re.compile(r'^<<<<<<< [^\n]*\n(.*?)^=======\n.*?^>>>>>>> [^\n]*\n', re.S | re.M)
LEGAL = "'/web/legal-checkout-v1.js?v=20261205-a6legal1',"
EDITS = {
  'docs/login/index.html': [('/signin/signin-auth-v1.js?v=20261204-p1p2-final1', '/signin/signin-auth-v1.js?v=20261205-a6legal1', 1)],
  'docs/signin/index.html': [('/signin/signin-auth-v1.js?v=20261204-p1p2-final1', '/signin/signin-auth-v1.js?v=20261205-a6legal1', 1)],
  'docs/sw.js': [
    ("const CACHE='autotax-root-static-v319-20261205-auto-vault1';", "const CACHE='autotax-root-static-v320-20261205-a6legal1';", 1),
    ("const STATIC=['", "const STATIC=[" + LEGAL + "'", 1),
    ("'/web/account-modal.js?v=20261203-auth-simple6'", "'/web/account-modal.js?v=20261205-a6legal1'", 1),
    ("'/signin/signin-auth-v1.js?v=20261204-p1p2-final1'", "'/signin/signin-auth-v1.js?v=20261205-a6legal1'", 1)],
  'docs/lite/sw.js': [
    ("const STATIC_CACHE='autotax-lite-static-v311-20261205-auto-vault1';", "const STATIC_CACHE='autotax-lite-static-v312-20261205-a6legal1';", 1),
    ("const STATIC_ASSETS=['", "const STATIC_ASSETS=[" + LEGAL + "'", 1),
    ("'/signin/signin-auth-v1.js?v=20261204-p1p2-final1'", "'/signin/signin-auth-v1.js?v=20261205-a6legal1'", 1)],
}
for rel, edits in EDITS.items():
    p = root / rel
    raw = p.read_bytes()
    crlf = b'\r\n' in raw
    text = raw.decode('utf-8').replace('\r\n', '\n')
    text, n = HUNK.subn(lambda m: m.group(1), text)
    assert n >= 1, (rel, 'no conflict hunk')
    for old, new, cnt in edits:
        c = text.count(old)
        assert c == cnt, (rel, old, c)
        text = text.replace(old, new)
    assert not re.search(r'^(<<<<<<<|=======|>>>>>>>)', text, re.M), rel
    if crlf: text = text.replace('\n', '\r\n')
    p.write_bytes(text.encode('utf-8'))
    print(f'{rel}: hunks={n} edits={len(edits)} crlf={crlf}')
