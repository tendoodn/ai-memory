# REPORT A8 + CC1 — CW1 P1 production-target candidate

05/12/2026 ICT · P1 HOLD / TEST-NO-GO · P0 retained · P2 and Legal checkout HOLD.

**Exact pair** Web `b071ea6763269f31dbcf7e4908945cd8a7970866`, tree `64f40b24a5f9ecf56ebf59ea048637d0143bdb7c`. Add-on remains `a9b5c020b83fee8993eb06167510b799ff2a1c33`, tree `d6a60636d1f86c27b8e37c9db941676ac4842d53`. Baseline intake `28a47e80495b8808006345d2bcd0e8340fde3674`, A8 dispatch `6cf1d1265232998fe9a51e17ee964ea97ef3f1f9`.

CW1 ran the local build with the previously approved `--mode=production --cloud-xml-production` profile. The baseline production profile built but the compiled ledger URL retained an older revision even though its content contributed to the Cloud revision. Root Service Worker also precached the old revisions. The incremental patch updates only `cloudflare/pages/build.mjs`. It aligns Root HTML script references and the production Root precache for the five public Cloud XML scripts to the content revision. Lite retains its existing feature profile. The change leaves UI, Auth P0, Vault V2, protected XML/PDF/Excel/Tendoo, Logo V13, manifest/key, and release route source unchanged. P2, Cloud XML checkout opt-in and new Legal checkout activation are absent from this local profile. No excluded standalone route was tested.

| Check | Status |
|---|---|
| Production Web build and reproducibility | **PASS**. Two builds of the same patched source yield an identical 348-file SHA256 manifest including generated files. Manifest SHA256 `4ab49c21ad020c0e8091b77df3d14ba9c43788aed713468c84bc200f3c199e9c`. |
| Production Cloud asset graph | **FAIL before / PASS after**. Root references and precaches all five Cloud scripts using `cloud-xml-7c24af1a4803`. Raw baseline assertion failure is included. |
| Add-on source package contract | **PASS 134/134** with the approved packager in check mode. Manifest V3 1.3.0.28 / 1.3.0.4.18, ID `mkiaplokedmdchiblhfgjgopbfnibhij`, pack-list SHA256 `71149adbc39324cfa3aa912c3a7c15a33be6319c72f0a4fbffe8b40520a41773`. No extension ZIP or signed artifact. |
| Root/Lite static asset cache | **10/10 PASS** with actual built SW code in a Node VM and simulated CacheStorage. Checks exact offline bytes, cleanup scope, fresh navigation and API bypass. |
| Root/Lite native SW | **2/2 PASS** on local Chromium 156.0.8078.79 over ordinary loopback. Root returns exact hashes for 9 assets and Lite for 4, while offline, on real service workers. Navigation returns the intended offline fallback. This uses a local probe page with no accounts. |
| Cloud XML integrity and local/Cloud/Tax fallback | **6/6 PASS** selected production-relevant Node fixtures on exact source. No live Worker calls. |
| A8 SQL preimage and independent A3 read-only evidence | **5/5 PASS** for matching archived production fingerprints and relevant ACL. A3 source-delta **14/14** applies to original pair `1822ccd3` / `a9b5c020`. Its review of new Web build delta remains open. |
| CC1 RED-2, RED-3, L3 | **NOT_RUN for a fixed delta**. Latest observed CC1 evidence still R5b `fbf73fb57036185303840e29ca3211367c6afa4f`. Preserve historical R5b findings. No SQL delta integrated. |
| Final paired account runtime, Windows Add-on MV3 and Android | **NOT_RUN in this session**. Root/Lite local Chromium cache evidence is separate. A8/A3 gate remains open. |

A8 has `PRODUCTION-ORDER-ROLLBACK.md` for the isolated production dependency order and recovery decisions. CC1 retains the SQL writer and exact Windows MV3 validation. A4 and CW1 review a real post-fix delta when it arrives. No live environment, billing, deployments, merges or GitHub Actions were changed.
