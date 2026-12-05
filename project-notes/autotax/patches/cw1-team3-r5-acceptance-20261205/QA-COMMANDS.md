# Local exact R5 replay commands

The raw output is in `r5-qa-evidence.tar.gz`. Recreate the SQL and receipt input paths from SESSION RECOVERY. The optional legal helper proposal is included in the archive. A6 fixture files live in the prior CW1 handoff. Prepare the product worktree in `web`. Dependency versions are listed in DEPENDENCIES.

```bash
export LD_LIBRARY_PATH="$PG17_LIBS"
python3 qa/prepare-r5.py
python3 -I qa/r5_ceremony.py "$PG17_BIN" "$PWD/input/bundle" "$CC1_FIXTURES" "$PWD/web" "$PWD/logs/ceremony" "$R4_BUNDLE"
python3 -I qa/r5_legal.py "$PG17_BIN" "$A6_FIXTURES" "$PWD/input/bundle" "$PWD/logs/legal" "$PWD/input/r5/runs/r5-legal-fp/hddv-0c73ee86-cloud-checkout.staging.sql"
python3 -I qa/r5_trial09.py "$PG17_BIN" "$PWD/input/bundle" "$CC1_FIXTURES" - "$PWD/logs/trial" "$PWD/input/receipts/live-catalog-readonly.json"
python3 qa/verify-p1.py "$PG17_BIN" "$PWD/input/bundle" "$CC1_FIXTURES" "$PWD/logs/p1" "$ADDON_CORE"
python3 qa/verify-catalog.py
python3 qa/grace-trigger.py "$PG17_BIN" "$PWD/input/bundle" "$CC1_FIXTURES" "$PWD/logs/grace"
python3 qa/checkout-client-r5.py "$PG17_BIN" "$A6_FIXTURES" "$PWD/input/bundle" "$PWD/logs/checkout-client"
node --test web/cloudflare/vault-key-service/test/*.test.mjs

# With the isolated issuer proposal checked out in web, and a supported local Chromium.
export NODE_PATH="$PLAYWRIGHT_NODE_MODULES"
export CW1_TARGET_SQL_SHA256='d1944ba1639146870f72d0ee90d9146114188cc5cfc88d6a8c24a46a0d5ff333 50abf85085cf1b97bc1a480a2efab0537288cbf899d189652954f08f5673bd54 ab81f235aa13cc0cb0efc84b26a2fd45d91c9652a386187b253337ed70a53652'
sql="$PWD/input/bundle/cc1"
python3 -u qa/run-lifecycle.py "$PG17_BIN" "$PWD/input/bundle" "$CC1_FIXTURES" "$PWD/logs/lifecycle" next \
 "$sql/05-vault-ceremony-store.sql" "$sql/05-vault-ceremony-store-operational-stop.sql" "$sql/05-vault-ceremony-store-reforward.sql"
```

Use an isolated workspace below `/workspace` with short Unix socket paths and synthetic data. The harness intentionally omits the historical unpatched R4 expiry demonstration. Raw SQL is unmodified, fixture and runner scope are documented in REPORT A8 + CC1.
