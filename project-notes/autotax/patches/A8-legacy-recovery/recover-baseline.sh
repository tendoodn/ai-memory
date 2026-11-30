#!/usr/bin/env bash
# Run in an isolated authorized Vercel Sandbox (local build only).
# Network allowlist codeload.github.com, raw.githubusercontent.com for recovery only.
# No deploy, CI, product writes or secrets. Use a NEW directory.
set -euo pipefail
WORK="${1:?provide new scratch directory}"
mkdir "$WORK"
cd "$WORK"
BASE_TAX=81e775b03172e8a09bf5ca0b85ab60339a2a728d
BASE_WEB=bcce8d96230339c79bdb331b2159a11cdb21eea6
TREE_TAX=f1d7b71c0237604af6e6171ba8702ba45a2abf0b
TREE_WEB=f0473aaef19787c88b167af04e640dd62af821f8
FINAL_TAX=5a9b9305dcb3f5817b2f2c9a2871c197103dcff9
FINAL_WEB=e321ca35378550a0cab27b96f6f7a2d3560ce47f
B=https://raw.githubusercontent.com/tendoodn/ai-memory/8c8ce3f76d2bd35d0e756816f97b36494f5d20a3/project-notes/autotax/patches
get() { curl -fsSL --max-time 60 "$1" -o "$2"; }
get "https://codeload.github.com/tendoodn/tax/tar.gz/$BASE_TAX" tax.tar.gz
mkdir tax; tar -xzf tax.tar.gz --strip-components=1 -C tax
get "https://codeload.github.com/tendoodn/hddv/tar.gz/$BASE_WEB" web.tar.gz
mkdir web; tar -xzf web.tar.gz --strip-components=1 -C web
for d in tax web; do (cd "$d"; git init -q; git add -f .; printf '%s %s %s\n' "$d" "$(git ls-files | wc -l)" "$(git write-tree)"); done
test "$(git -C tax write-tree)" = "$TREE_TAX"
test "$(git -C web write-tree)" = "$TREE_WEB"
get "$B/A2-single-account-mst/recovery/A2-recovery-cumulative.patch.gz" a2.gz
get "$B/A2-single-account-mst/recovery/phase3-evidence.tar.gz" phase3.tar.gz
get "$B/A5-single-account-recovery/A5-recovery-DRAFT2-cumulative.patch" web.patch
printf '%s\n' 'ba1e79ec6a8430e7400f464ae62915dced11f95c9149e76e5131a4d884519500  a2.gz' '1cb9ace2b8f2fd753af8c9427c4176a7545a30cf634c3a3f9c9e49886c41157f  phase3.tar.gz' '00284de15c86a5b68ff597f9b555afbc624f35c83b1c4b12234dc78df58c2f13  web.patch' | sha256sum -c -
gzip -dc a2.gz > a2.patch
mkdir phase3; tar -xzf phase3.tar.gz -C phase3
(cd phase3; sha256sum -c phase3-SHA256SUMS.txt)
printf '%s\n' '31b73bdb5c18f6e3f66742d734b7b8320835fc5b1d02747540b74d4bed650de2  a2.patch' '2f5b99e2b11d097afefc7c036a72f3b55d37acf6c6806d1b4cc310a6fb67dee8  phase3/A2-recovery-phase3.patch' | sha256sum -c -
(cd tax
git apply --check --index ../a2.patch
git apply --index ../a2.patch
git apply --check --index ../phase3/A2-recovery-phase3.patch
git apply --index ../phase3/A2-recovery-phase3.patch
test "$(git write-tree)" = "$FINAL_TAX"
git diff --cached --check "$TREE_TAX"
git diff --exit-code
test "$(git hash-object official/background.js)" = 29b05e1803f552566aff63f0bdd0a5c3177a5a4e
printf 'tax final %s %s\n' "$(git ls-files | wc -l)" "$(git write-tree)"
)
(cd web
git apply --check --index ../web.patch
git apply --index ../web.patch
test "$(git write-tree)" = "$FINAL_WEB"
git diff --cached --check "$TREE_WEB"
git diff --exit-code
printf 'web final %s %s\n' "$(git ls-files | wc -l)" "$(git write-tree)"
)
node --version
echo 'EXACT BASELINE RECOVERY PASS'
# Before running tests, set sandbox network policy deny-all via authorized connector.
# Use the frozen tree as explicit baseline for incremental diff; no HEAD exists.
