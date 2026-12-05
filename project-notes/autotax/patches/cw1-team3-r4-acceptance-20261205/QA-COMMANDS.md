# Reproduce isolated patch QA

Extract `r4-qa-evidence.tar.gz` into a short isolated workspace. Restore `web` to the delta. Prepare `input/r4`, `input/bundle-r4`, `input/receipts/live-catalog-readonly.json`, the reviewed CC1 staging and production SQL fixtures, and the A6 paired client overlay as documented in SESSION RECOVERY. The commands consume only local files and run isolated PG17/Worker fixtures.

```bash
export LD_LIBRARY_PATH="$PG17_LIBS"
node --test web/cloudflare/vault-key-service/test/*.test.mjs
node --test qa/staging-trust-preflight.test.mjs
ESBUILD="$ESBUILD_PATH" WORKERD_NPM_ROOT="$WORKERD_NODE_MODULES" bash qa/workerd/run.sh
python3 qa/prepare-r4-replay.py
python3 qa/run-r4-unix.py "$PG17_BIN" "$PWD/input/bundle-r4" "$CC1_FIXTURES" "$PWD/logs/r4"
python3 qa/ceremony-r4-unix.py "$PG17_BIN" "$PWD/input/bundle-r4" "$CC1_FIXTURES" "$PWD/web" "$PWD/logs/ceremony"
python3 qa/legal-r4-unix.py "$PG17_BIN" "$A6_LEGAL/web" "$PWD/input/bundle-r4" "$PWD/logs/legal"
python3 qa/checkout-r4.py "$PG17_BIN" "$A6_LEGAL/web" "$PWD/input/bundle-r4" "$PWD/logs/checkout"
python3 qa/trial-r4.py "$PG17_BIN" "$PWD/input/bundle-r4" "$CC1_FIXTURES" "$PWD/logs/trial"
python3 qa/catalog-check.py
```

The R4 chain preserves the known production K2 FAIL as evidence and passes the documented Q sequence. Read individual JSON statuses as the archived R4 runner does not exit nonzero for ledger FAIL. The original two v128 harness exceptions and four legal fixture exceptions have separate raw logs. The hardened harness files are included for replay.
