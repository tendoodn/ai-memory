#!/bin/bash
# Package CC1 R3 LIVE FIX addendum 1 (R3c + RAW results). Aborts (non-zero) on any private-pattern hit.
set -euo pipefail
W=/g/AutoTax/work; R=$W/cc1-r3; L=$W/cc1-final/runs/live
D=/g/AutoTax/ai-memory/project-notes/autotax/patches/CC1-R3-LIVE-FIX-P2-20261206-ADD1
[ -e "$D" ] && { echo "exists: $D"; exit 2; }
mkdir -p "$D"/{patches,tests,logs/r3b,tools}
cp "$R/REPORT-R3-LIVE-P2-A8-A3-CW1.md" "$R/SESSION-RECOVERY.md" "$R/pack_r3_live_add1.sh" "$D/"
cp "$R/patches/CC1-R3-addon-on-cw1-r3.v3.patch" "$R/patches/CC1-R3bc-addon-delta-on-14f655c.patch" "$D/patches/"
for t in sidebar_race_test.py sidebar_raw.py sidebar_collapse_test.py agent_world_probe.py ext_hash.py tendoo_ncc_check.py \
         cdp_close.mjs cdp_hang_trace.mjs cdp_manual_expand.mjs cdp_panel_watch.mjs cdp_pause_stack.mjs cdp_peek.mjs \
         cdp_script_src.mjs cdp_sidebar_raw.mjs cdp_worlds.mjs cdp_ticket_gone.mjs cdp_ticket_status.mjs; do cp "$R/tests/$t" "$D/tests/"; done
cp "$R/tests/r3b/"*.log "$D/logs/r3b/"
cp "$W/cc1-final/tools/guard.py" "$D/tools/guard.py"
{ cd "$R/r3-addon"; echo "addon_head $(git rev-parse HEAD) tree $(git rev-parse HEAD^{tree})"; sha256sum panel.js tendoo-ai-agent.js tendoo-direct-api.js
  cd "$W/cc1-final/ext/addon"; echo "TEST ext/addon:"; sha256sum panel.js tendoo-ai-agent.js tendoo-direct-api.js; } > "$D/INPUTS-SHA256.txt"
if find "$D" -type f \( -name '*.zip' -o -name '*.png' -o -name '*.jpg' -o -name '*.jsonl' -o -name '*.pem' -o -name '*.key' -o -name '*.pfx' -o -name '*.bundle' \) | grep -q .; then echo 'forbidden file type'; exit 3; fi
PAT=$L/private/pack-guard-patterns.txt
if grep -rFil -f <(grep -v '^$' "$PAT" | tr -d '\r') "$D"; then echo 'PRIVATE PATTERN HIT - abort'; exit 4; fi
if grep -rEl 'gdtToken"[[:space:]]*:|Bearer ey|"MaTraCuu"|qrcodeContent" value="[^"]|#NH-AI' "$D" --exclude=pack_r3_live_add1.sh; then echo 'TOKEN/PRIVATE HIT - abort'; exit 5; fi
(cd "$D" && find . -type f ! -name SHA256SUMS | sed 's|^\./||' | LC_ALL=C sort | xargs sha256sum > SHA256SUMS)
echo "files=$(find "$D" -type f | wc -l) bytes=$(du -sb "$D" | cut -f1)"
