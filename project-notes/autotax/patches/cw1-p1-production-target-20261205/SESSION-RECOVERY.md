# SESSION RECOVERY — CW1 P1 production-target

Use `TREES.tsv`, `SHA256SUMS` and the local raw evidence archive. CW1 Web changes since `1822ccd3ec92defdc294763ca60c12d4dc192220` are one build-script patch. Apply the incremental bundle or patch onto that exact preimage. The complete preceding Web/Add-on evidence is at `28a47e80495b8808006345d2bcd0e8340fde3674`. The Add-on bundle needs `408e9ef474043d51cfeddf3ecd3d5cfc8ccd9474`, and reproduces `a9b5c020b83fee8993eb06167510b799ff2a1c33`.

For a repeat run, create `web` and `addon` disposable worktrees at the exact trees, extract the `qa` folder from the evidence archive and copy `ADDON-SHA256SUMS` to `input/addon-p1-manifest-sha256.txt`. Restore `input/red2-red3-l3-catalog-readonly.json` and `input/a3-production-readonly.json` from the two archived catalog receipts. Toolchain Node 24.22.3 and Python 3.12.14. Native Chromium QA used 156.0.8078.79 with installed Playwright and Sandbox on standard loopback. Use the approved packager at `f6c58e4951ca32b0108e9a80bcc878e3f0b8398a` with `--mode check`.

```bash
(cd web && env -u AUTOTAX_CLOUD_XML_PRODUCTION -u AUTOTAX_CLOUD_XML_CHECKOUT \
 -u AUTOTAX_CLOUD_XML_CHECKOUT_STAGING -u AUTOTAX_CLOUD_XML_STAGING_PUBLISHABLE_KEY \
 -u TP_R2_ENABLED -u TP_SUPABASE_PUBLISHABLE_KEY \
 node cloudflare/pages/build.mjs --mode=production --cloud-xml-production)
python3 -I qa/verify-production.py
python3 -I "$PACKAGER" --source "$PWD/addon" --out "$PWD/logs/addon-check" --mode check
node --test qa/cache-contract.mjs
NODE_PATH="$PLAYWRIGHT_NODE_MODULES" node qa/chromium-cache.mjs
```

Prior baseline failure of compiled profile URL checks is retained. The new output manifest has 348 files including generated output. This is a local production-target check. Keep Windows MV3, real account Auth and A3 post-delta review distinct. On recovery read latest CC1 evidence and A8 dispatch before applying any SQL delta. No staging-specific QA, live tests, deployment, merges or GitHub Actions are part of this handoff.
