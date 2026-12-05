# Handoff recovery

Verify the outer archive SHA256 and extract the source, production output and support packs into the same parent. Relative paths are `web/`, `addon/`, `packager/`, `web-production/`, `manifest/`, `qa/` and `input/`. The source and production archives together are sufficient for exact verification and Add-on packaging preparation. Read `REPORT-A8.md` and `manifest/PRODUCTION-ORDER-ROLLBACK.md`.

```sh
python -I qa/check-source-lock.py
python -I packager/tools/local-packager/packager.py --source ./addon --out ./packager-check --mode check
python -I qa/check-mixed-assets.py
```

A8 may use the already-built `web-production/` after the release gate. If the exact production build needs to be recreated, extract the npm support archive and use the pinned Node 24.22.3/npm 11.19.1 toolchain. The OCR assets are an existing production build dependency. The build recipe sets only the established Cloud XML profile.

```sh
candidate_root="$PWD"
(cd web && env -u AUTOTAX_CLOUD_XML_PRODUCTION -u AUTOTAX_CLOUD_XML_CHECKOUT \
 -u AUTOTAX_CLOUD_XML_CHECKOUT_STAGING -u AUTOTAX_CLOUD_XML_STAGING_PUBLISHABLE_KEY \
 -u TP_R2_ENABLED -u TP_SUPABASE_PUBLISHABLE_KEY \
 npm_config_registry=https://registry.npmjs.org npm_config_offline=true \
 npm_config_cache="$candidate_root/dependencies/npm-cache" \
 node cloudflare/pages/build.mjs --mode=production --cloud-xml-production)
(cd web/.cloudflare-pages-dist && sha256sum -c "$candidate_root/manifest/WEB-PRODUCTION-SHA256SUMS")
```

The case L01–L06 lab needs Node, Python and the A4 PostgreSQL 17.12 Linux amd64 runtime. Validate and unpack the PG runtime in a separate directory, point `pg_lib` below at its `usr/lib`, and unpack `manifest/QA-EVIDENCE.tar.gz` in another separate directory. Point `sql_chain` to its `handoff/production-sql`. The historical tax DDL file path is a fixture provenance name. The harness runs the production-shaped target over a Unix socket. Run as an unprivileged OS user.

```sh
mkdir -p ./vault-logs
export LD_LIBRARY_PATH="$pg_lib/x86_64-linux-gnu"
python -I qa/run-legacy-vault.py "$pg_lib/postgresql/17/bin" "$sql_chain" \
 "$PWD/input/pg-fixture" "$PWD/web" "$PWD/vault-logs" \
 "$PWD/input/live-trigger-catalog-readonly.json" "$PWD/input/grace-lock-catalog-readonly.json" \
 "$PWD/input/live-catalog-readonly.json" "$PWD/input/tax-fixture"
```

Candidate frozen. Source preparation and delivery are TEST-NO-GO. A8 signs off on the production plan after independent QA.
