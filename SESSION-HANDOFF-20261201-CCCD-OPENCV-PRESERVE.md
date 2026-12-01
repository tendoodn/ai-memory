# CCCD OpenCV recovery — 2026-12-01

Owner requested preserve stable OpenCV flow, add image/PDF per-side selection, apply to /pdf and /tp, then approved production push.

- Prior stable source: hddv 707267b0ce9c6df086f632e8c9022d52453299e0; regression release a6b59aaf78a90e65589357d3c272513d4ef200c4.
- Candidate fix/cccd-opencv-preserve-20261201 @4e1b988d564be7f71d31a66e3ad094ec871fd450.
- Production main moved via non-force expected-head update from 08dad7132b889d462664831127af6b73cdaad76e to fd78f2c7a1708fb6558c8dc8a4ce9448a5c521b5; tree 140a815d3489c551230df0ff65bb7a1db4c78dd2. Preserved concurrent /mst changes; only nine candidate paths changed. No GitHub Actions, no DB mutation.
- OpenCV autoCropDocument, legacy export, manual adjustment, undo, QR path preserved. Multi-card adapter chooses requested slot before legacy crop; ordinary single image returns original File without mandatory classification. Unknown/ambiguous face refuses guessing. PDF nhanh embedded generator and public /pdf transform validated; TP customer docs and MySign wired.
- 27/27 mocked logic checks (JS harness, not native browser tests), generated public/embedded JS parse and legacy crop code equality verified. Real CCCD image/browser tests and full local production build were not run; do not assert acceptance.
- Cloudflare tracuuhoadon project latest deployment c0ae568e-674c-4670-ab4e-758005814e9c for fd78f2c7 was queued/idle when inspected; canonical live remained 08dad7132b889d462664831127af6b73cdaad76e. Verify deployment success and actual browser behavior before marking live accepted.

## Recovery prompt
Read this handoff, inspect actual HEAD and Cloudflare canonical deployment. Preserve stable OpenCV and scope; test single front/back image, two faces reversed horizontally/vertically, two-page PDFs in reversed order, QR protection, manual/undo, cancellation, no sibling overwrite, customer draft/replace and MySign, public and embedded PDF. Never replace legacy crop or require OCR for single images. NO GITHUB ACTIONS. Do not modify CHECKPOINT or unrelated agent work. Record real test evidence and deployment SHA.
