# SESSION RECOVERY — Three REDs

Verify archive SHA256 and extract source, production output and QA into the same fresh parent. Confirm both exact Git trees and package bytes with `python -I qa/check-source-lock.py`. Use the checked-in packager source in `packager/tools/local-packager` with `--source ./addon --out ./packager-check --mode check`. A8 retains packaging and cutover.

For the browser matrix, point `web/.cloudflare-pages-dist` to `../web-production` in a fresh extraction, then run `node qa/mixed-chromium.mjs` from the extracted root with Playwright 1.62.0 and authorized Chromium. Real tests used Chromium 156.0.8078.79 on Linux. Run `node qa/profile-epoch.cjs "$PWD/addon"` for mock runtime. For local reproducibility, omit the symlink and build via `node cloudflare/pages/build.mjs --mode=production --cloud-xml-production` in web, using Node 24.22.3/npm 11.19.1, the exact offline npm cache, and unset Cloud checkout, legacy staging and TP experiment variables. Compare the exact output manifest.

After reviewed 02 → 03 → production Trial mode → CC1 04 → 06 → 07 → SQL10, apply only the exact **SQL11 Trial expiry** during authorized cutover. Review preimage, ACL, backup and lock window first. On rollback SQL11 restores the exact old trigger and leaves existing data intact. For code rollback use a Vault fence-compatible pair and preserve local state. The historical Trial plan is separate and requires Owner decision.

To replay the exact Trial QA, use the verified PostgreSQL 17.12 runtime. Extract separately, set pg_lib to the extracted usr/lib and run as a non-root system user. The legacy fixture directory name is source provenance only.

```sh
mkdir -p ./trial-logs
LD_LIBRARY_PATH="$pg_lib/x86_64-linux-gnu" \
 python -I qa/trial-expiry.py "$pg_lib/postgresql/17/bin" "$PWD/production-sql" \
 "$PWD/input/pg-fixture" "$PWD/web" "$PWD/trial-logs" \
 "$PWD/input/live-trigger-catalog-readonly.json" "$PWD/input/grace-lock-catalog-readonly.json" \
 "$PWD/input/live-catalog-readonly.json" "$PWD/input/tax-fixture" "$PWD/input/red2-red3-l3-catalog-readonly.json"
```

[Offline npm and PG17 receipts](https://github.com/tendoodn/ai-memory/blob/447688a3c353b88b7d800180bd5469f9930d1257/project-notes/autotax/patches/cw1-final-p1-candidate-lock-20261205/DRIVE-RECEIPT.tsv)
