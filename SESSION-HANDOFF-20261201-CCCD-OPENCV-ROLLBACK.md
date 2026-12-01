# OpenCV rollback and deferred TP integration — 2026-12-01

Owner requests original working OpenCV restored now; preserve new per-slot image/PDF code for later, after owner connects correct TP Office Cloudflare. Do not deploy the new implementation on AutoTax.

- Stable baseline hddv 707267b0ce9c6df086f632e8c9022d52453299e0.
- Production source rollback commit 3c78ac985dbc59085e29df71310e5485fd9bb3f4; tree a8f219dcc6ff9ab21178e05b2bff7a86bbdb9d52. Restored all 12 modified /pdf and /tp files to exact baseline blob IDs, removed new CCCD side-import test. Compare against stable baseline verified zero differences outside unrelated docs/mst additions. No force push, no GitHub Actions, no DB changes.
- Archive branch archive/cccd-opencv-per-slot-20261201 @388a38419ceb156271a0bb2b634c72406c8afec8 (tree b158d5f7dd97d148cf597e39ef82ee0e88b75536) preserves full new implementation and proposed public runtime isolation. Prior candidate fd78f2c7a1708fb6558c8dc8a4ce9448a5c521b5.
- Actual Chromium production error reproduced on fd78f2c7: requested module '/tp/comparison.js?v=cccd-preserve1' does not provide export 'selectCccdInput'. /tp/* routes through independent TP gateway and origin Worker, not Pages assets. Static named import prevents whole OpenCV addon initialization, explaining missing button and base OCR fallback. Do not mistake Pages deployment success for TP standalone deployment.
- Rollback source verified, live OpenCV acceptance still requires actual deployment and browser test.

## Recovery prompt
Read this handoff. Owner must connect TP Office Cloudflare before further new implementation. Check main and both deployed architectures. Do not merge archive blindly; use current main as base, preserve old OpenCV crop and QR/manual/undo behavior. Test actual browser before publishing. Use correct TP standalone origin asset deployment preserving all bindings/private storage; no AutoTax new feature deployment until owner authorizes. NO GITHUB ACTIONS. Keep unrelated updates. Save logs, source/deploy SHA, and browser evidence.
