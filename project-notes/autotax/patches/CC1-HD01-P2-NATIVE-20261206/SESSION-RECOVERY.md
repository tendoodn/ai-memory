# SESSION RECOVERY · CC1 HD01 + P2 native · 2026-12-06

1. Parent evidence commit is `db187095`. The package is `CC1-HD01-P2-NATIVE-20261206`.
2. Rebuild the CW1 candidates:
   - Clone the Owner exact bases (Web `1a478569`, Add-on `4211cbd3`).
   - Web: fetch the bundles in this order: `web-private.bundle` (90494fcd), ai-memory `382a6ac7:.../web-legal08-review.bundle` (eee32741), `Web-CW1-next.bundle` (34db38b8, tree 0105b4fd).
   - Add-on: fetch `Add-on-CW1-next.bundle` (e2906445, tree aecffa9f).
   - Check the bundle SHA values in `INPUTS-SHA256.txt`.
3. The A8 ticket ZIP is frozen `4211cbd3` plus the 9 files in `delta/ticket-vs-frozen.diff`. CW1 does not touch any of those files. The combined trial tree is `af9d2a52`.
4. Calendar test: `python -X utf8 -I tools/calendar-native.py <chrome> <out> label=<addon dir>`. It uses a fresh profile and NOTFOUND DNS.
5. Tax print test (MOCK): `python -X utf8 -I tools/taxprint-allowlist.py <chrome> <out> frozen=<dir> ticket=<dir>`.
6. Live tests are still BLOCKED and need the Owner:
   - The Owner logs in to the Tax portal themselves (CAPTCHA included) and to a Tendoo TEST account in a TEST profile.
   - Real devices are needed.
   - The Cloudflare sandbox needs approval.
   - A4 needs the QA-SQL archive `d7317fdc`.
