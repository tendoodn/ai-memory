#!/bin/bash
# Package CC1 R3 LIVE FIX + P2 evidence. Aborts (non-zero) on any private-pattern hit; never commits private data.
set -euo pipefail
W=/g/AutoTax/work; R=$W/cc1-r3; P2=$W/cc1-p2; L=$W/cc1-final/runs/live
D=/g/AutoTax/ai-memory/project-notes/autotax/patches/CC1-R3-LIVE-FIX-P2-20261206
[ -e "$D" ] && { echo "exists: $D"; exit 2; }
mkdir -p "$D"/{patches,tests,logs/r3b,p2/tools,p2/logs,live}
cp "$R/REPORT-R3-LIVE-P2-A8-A3-CW1.md" "$R/SESSION-RECOVERY.md" "$R/pack_r3_live.sh" "$D/"
cp "$R/patches/CC1-R3-addon-on-cw1-r3.v2.patch" "$R/patches/CC1-R3b-addon-delta-on-14f655c.patch" "$R/patches/CC1-R3-web-on-cw1-r3.patch" "$D/patches/"
for t in sidebar_collapse_test.py tendoo_r3_probe.py tendoo_ncc_check.py tendoo_watch.py tendoo_supplier_count.py pdf_table_totals.py rasterpages.py ext_reload.py; do cp "$R/tests/$t" "$D/tests/"; done
cp "$R/tests/r3b/"*.log "$D/logs/r3b/"
cp "$P2/tools/r3p2/"* "$D/p2/tools/"
cp "$P2/r3p2/a4run/qa/ceremony_tests.py" "$D/p2/tools/ceremony_tests.cc1-adapted.py"
cp "$P2/r3p2/logs/"*.log "$D/p2/logs/"
cp "$P2/r3p2/a4run/out/trial-expiry-results.json" "$D/p2/logs/a4-trial-expiry-results.json"
cp "$P2/r3p2/a6-history-r3/a6-history-results.json" "$D/p2/logs/a6-history-r3-results.json"
cp "$P2/r3p2/a6-history-r3/a6-history.log" "$D/p2/logs/a6-history-r3.log"
cp "$L/R3C-metrics.jsonl" "$D/live/"
# custody: input/archive hashes and private outputs (contents never committed)
{ cd "$P2/in"; sha256sum A5-P2-LEGAL-CANONICAL-20261206.zip A7-SUPPORT-LEGAL-TRANSACTIONAL-V2-20261206.zip AutoTax-CW1-THREE-RED-QA-SQL.tar.gz
  cd "$L/private/out"; sha256sum R3C-*.zip
  cd "$R/r3-addon"; echo "addon_head $(git rev-parse HEAD) tree $(git rev-parse HEAD^{tree})"; sha256sum panel.js tendoo-ai-agent.js tendoo-direct-api.js; } > "$D/INPUTS-SHA256.txt"
# guards
if find "$D" -type f \( -name '*.zip' -o -name '*.png' -o -name '*.jpg' -o -name '*.pem' -o -name '*.key' -o -name '*.pfx' -o -name '*.bundle' \) | grep -q .; then echo 'forbidden file type'; exit 3; fi
PAT=$L/private/pack-guard-patterns.txt
if grep -rFil -f <(grep -v '^$' "$PAT" | tr -d '\r') "$D"; then echo 'PRIVATE PATTERN HIT - abort'; exit 4; fi
if grep -rEl 'gdtToken"[[:space:]]*:|Bearer ey|"MaTraCuu"|qrcodeContent" value="[^"]' "$D" --exclude=pack_r3_live.sh; then echo 'TOKEN/PRIVATE HIT - abort'; exit 5; fi
(cd "$D" && find . -type f ! -name SHA256SUMS | sed 's|^\./||' | LC_ALL=C sort | xargs sha256sum > SHA256SUMS)
echo "files=$(find "$D" -type f | wc -l) bytes=$(du -sb "$D" | cut -f1)"
