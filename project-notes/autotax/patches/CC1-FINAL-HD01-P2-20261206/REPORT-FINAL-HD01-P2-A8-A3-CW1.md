# CC1 — FINAL HD01 + P2 NATIVE QA (live TEST, 2026-12-06)

Dispatch: A8 `c63599d3` and `fad3673c`, CW1 `fde00057`.
Candidate (exact): Web `cfbc9f33` (tree `cdb2ccf8…`) / Add-on `bb49884d` (tree `f38c4bc1…`). Payload 138/138 matches `ADDON-PAYLOAD-SHA256SUMS`.

After the Tendoo tests, `panel.js` received **CC1-FIX-DATE-1**, which the Owner approved in chat: "bạn được phép sửa code k cần đợi cw". The served `panel.js` changed from `cd07d04a…` to `e7ff7a8e…`. Every result below comes from the exact build unless it is marked FIX.

Labels: RAW (live product, real data), ADAPTED (live product with CC1 instrumentation), MOCK, BLOCKED, NOT_RUN. No ACK is claimed.

## Scope and authority

- The Owner logged in to the Tax portal, AutoTax and Tendoo in the CC1 TEST profile (Chromium 159, unpacked `bb49884d`).
- Invoice range was 02/12/2026–04/12/2026 only. Quota: **0 deducted in every run**, since everything was a cached or free re-read.
- The logged-in Tendoo store is the Owner-confirmed **demo store** ("cửa hàng demo đó e").
- The Owner did the following personally:
  - Tendoo identity bind ("Cập nhật", first run).
  - Product creation and linking on ticket #16262.
  - Every Tax/AutoTax login.

## POLICY FINDING (disclose first): automatic CAPTCHA solving via gateway

- The product sends every Tax API call through the Supabase gateway `functions/v1/autotax-demo-gateway`, with body `{op:'captcha'}` or `{op:'get',url,…}`. Code: `native-auth.js` `WebTaxTransport`.
- MTT (sco-query) uses the built-in SvgCaptcha solver automatically.
- CC1's first guard matched only direct `hoadondientu.gdt.gov.vn/api/captcha|sco-query` URLs, so it missed the gateway path. **Run r1 most likely let the product auto-solve CAPTCHA for 6 MTT invoices**: 12 gateway POSTs fell inside the r1 window, and r1 listed MTT 2 + 4.
- From r2 onward, guard v2 (`tools/guard.py`) intercepted gateway POSTs.
  - It aborted on `op=='captcha'` or on any sco-query URL, and logged only the op and path, never the token.
  - **47 CAPTCHA requests were blocked, none passed.** MTT was therefore NOT_RUN from r2 on.
  - The panel reports a blocked MTT kind as "Không kết nối được tới cổng thuế – hãy kiểm tra mạng", which is misleading but expected under the guard.
- For A3/A8: AutoTax native login and the MTT scan auto-solve the GDT CAPTCHA (confidence ≥80). That is a product-policy decision, not a CC1 one.

## Results — Tax invoices 02–04/12/2026

The Owner expected 8–9 invoices. Found: 9 e-invoices purchase (= expected), 2 MTT purchase, 4 MTT sold.

| Run | Format | Wall | Result |
|---|---|---|---|
| r1 | XML + Excel | 42.1 s | **RAW PASS** — see r1 details below. |
| r2 | PDF (AutoTax rebuilt) | 50.9 s | **RAW PASS 9/9** — see r2 details below. |
| r3 | PDF Thuế (trống đồng) | 67.8 s | **RAW FAIL 7/9** (BUG-TAXQR-1). The 7 PDFs are valid. |
| r3b | PDF Thuế, repeat | 73.7 s | Deterministic: same 7/9, same per-PDF bytes. |
| r4 | PDF gốc (NCC → Thuế → dựng) | 71.5 s | **RAW PASS 9/9 delivered** — see r4 details below. |
| r5 | HTML | 64.8 s | RAW PASS. 9 × (invoice.html, details.js, 2 jpg, invoice.xml). |

**r1 (XML + Excel)**
- 15 invoices. ZIP CRC OK.
- XML 15/15 well-formed `HDon` with MCCQT and TTChung.
- 11 XML are signed. The 4 sold-MTT XML are unsigned, built from Tax JSON.
- Excel has 6 sheets.

**r2 (PDF, AutoTax rebuilt)**
- Identity: series and number found in the text layer.
- No PDF is blank or duplicated.
- All fonts are embedded with ToUnicode. Vietnamese text extracts correctly (279–500 diacritics per PDF). Zero replacement characters.
- PDF vs XML: 80/80 item names and 9/9 totals. One item wraps across a page break (OBS-PDF-ROWSPLIT).
- Totals: 13 pages, 9 files.

**r4 (PDF gốc)**
- NCC adapters are active 0/49, so `ISSUER_ORIGINAL_BYTES` is unavailable for all 9.
- 7 invoices fell to TAX_PDF and 2 fell to AUTOTAX_REBUILT.
- Every r4 PDF is byte-identical to its r3/r2 counterpart.
- The source manifest honestly states "adapter NCC chưa kích hoạt".

### BUG-TAXQR-1 (RAW, reproducible, root cause found) — CW1/A8

- Location: `web/tax-print-html.mjs:94`.
- The check `if(!qr||qr.length>230||!/^[\x20-\x7e]+$/.test(qr))throw Error('Unsupported QR data')` rejects an **empty** `#qrcodeContent`.
- In 2 of the 9 CQT HTMLs (index 0 and 3), the CQT HTML contains `<input type="hidden" id="qrcodeContent" value="">`.
- The portal's own script renders no QR in that case: `if (qrCodeContent !== '') { $("#qrcodeTable").qrcode(...) }`.
- Effect:
  - "PDF Thuế" has no fallback by design, so those 2 invoices end up FAILED.
  - "PDF gốc" falls back to the rebuilt PDF.
- Fix: when `qr===''`, leave `#qrcodeTable` empty exactly as CQT does. Keep the 230-char and ASCII checks for non-empty values.
- Evidence: ADAPTED trace `taxpdf-adapter-trace.jsonl` shows `convert ok:false err:"Unsupported QR data"` for i=0 and i=3, and ok for the other 7.

### OBS-TAXPDF-DRUM / PAGES (RAW) — decision for A8/Owner

The "PDF Thuế trống đồng" output has **no bronze-drum background**.
- Measured cream-tint pixels on the pages: 0.13–0.20%, against 42% in the drum image itself.
- Cause: CQT's own print CSS sets `@media print{.main-page{background:none;border:none}}`, and AutoTax faithfully applies the print rules.

Other properties of the output:
- The output is raster only: JPEG 1588×2246 per A4 page, with no text layer, so it cannot be searched or copied.
- It runs to 2–5 pages per invoice, against 1–2 pages for the rebuilt PDF. Page 1 often holds only the header; the last page is the signature block.
- All 24 pages are distinct, none blank (ink 0.73–4.67%).

Identity is checked in-product before rasterising, plus a 1/7 visual check by CC1. The name "trống đồng" does not match the content. A8/Owner should decide: either keep the screen background (do not apply the print `background:none`), or rename the output.

### Other observations

- **OBS-VER-1**: `zip-batch.js:138` hard-codes the label "AUTOTAX 1.2.30.1" in THONG_TIN_NGUON.txt, but the manifest is 1.3.1.0.
- **OBS-RETRY**: with MTT blocked, list time went from 18.2 s to about 36 s, because CAPTCHA was retried 4 times per MTT kind.
- **OBS-VAULT-404**: `rpc/autotax_vault_snapshot_v2` returned 404 15 times on production. The code handles PGRST202 with a 30 s back-off; the v2 SQL is not deployed in production.
- **PERF-NET-1**: idle RPC polling over about 21 minutes:

  | RPC | Calls |
  |---|---|
  | entitlements | 106 |
  | mst_assignments | 88 |
  | tracuu_access | 84 |
  | auth/user | 75 |
  | verify_session | 70 |
  | share_profiles | 64 |

- **Cloudflare FREE**: the Web tab polls `/api/cloud-xml` about 4.3 times per minute, roughly 6.2k requests per day per open tab.
- **Memory**: total Chromium working set peaked at 2020 MB during r4 and fell back to 1632 MB when idle. No leak.

| Run | CPU | Peak |
|---|---|---|
| r1 | 7.0 s | 1575 MB |
| r2 | 7.7 s | 1547 MB |
| r3 | 18.4 s | 1871 MB |
| r4 | 22.5 s | 2021 MB |
| r5 | 6.3 s | 1907 MB |

Full numbers are in `runs/public/run-metrics.jsonl`.

## HD01 vs AutoTax speed: NOT_RUN (live)

- The HD01 3.1.0.x path needs license removal, CAPTCHA solving and a forged origin, and all three are forbidden. Static analysis was done earlier in `aaa03f3f`.
- AutoTax reference for 9 e-invoices with a warm cache (r2–r5): about 51–74 s, with the list step taking about 36 s and the CQT detail step 7–26 s.

## Tendoo demo store (RAW)

| Check | Result |
|---|---|
| Missing link | PASS. Ticket #16262 opened, the panel shows "Thiếu liên kết", automation pauses, and nothing is committed. |
| "Bỏ qua" hidden while importing | PASS. Hidden in every intermediate state; visible again after cancel. |
| User links → Tạo phiếu nhập → automation resumes | PARTIAL / **BUG-TENDOO-SUPPLIER-500**. See below. |
| Unequal total → Lưu nháp | PASS. NH24 was then 254.988 vs invoice 255.000 (−12 đ) → "lệch tiền, sẽ lưu nháp", saved as Chờ xác nhận with the supplier filled. |
| Cancel (panel "Huỷ đơn") | PASS. Confirm "Hủy phiếu nhập NH24 trên Tendoo?" → NH24 became Đã hủy in Tendoo, the card shows "Nhập hàng" and "Bỏ qua" again, and the tab reads "Đơn hủy (1)". |
| Re-import after cancel | PASS. The linked product produced no pause. NH25 was created and auto-saved as a draft in about 13 s, with the same supplier and only one active PO. |

Details for **BUG-TENDOO-SUPPLIER-500**:
- After the Owner linked the product and pressed Tạo phiếu nhập, NH24 was created.
- The supplier creation call `POST /business/v2/contacts` returned HTTP 500. The job stayed in ORDER_READY with supplier not filled and neither import nor draft done.
- The card kept showing the stale "Không có nhà cung cấp trùng tên. Đang tạo mới trên Tendoo…" for more than 2 minutes, while the job diagnostic held the HTTP 500.
- A manual "Tiếp tục xử lý NH" completed the flow.
- This conflicts with the Owner rule: "sau khi bấm tạo nhập luôn điền tên nhà cung cấp và bấm nhập hàng hay lưu nháp tuỳ độ lệch tiền".
- Fix: retry the supplier step automatically (search by name first, then create; already idempotent), and show the error instead of the stale progress text.

Display issues:
- **OBS-UX-STALE**: after a cancel, the card still shows the previous "gửi LƯU NHÁP cho phiếu NH24…" line.
- **BUG-DATE-1** (FIX, CC1-FIX-DATE-1): the "Ngày lập" in the Tendoo list was one day early for all 9 invoices. For example, the XML NLap 04/12/2026 displayed as 03/12/2026.
  - Cause: `panel.js` sliced the UTC `tdlap` ISO string. `web/pdf.js:277` itself notes that "tdlap của cổng là giờ UTC".
  - The detail overlay showed the raw ISO string.
  - Fix: `invoiceDateVN()` in Asia/Ho_Chi_Minh, the same rule as `report.js dateVN`, used by the list, the sort key and the overlay.
  - Node unit test 9/9 in both local TZ and TZ=UTC.
  - **Live re-check PASS 9/9** on the FIX build, after the Owner's Tax re-login (scan from cache, quota 0). The list now shows 02/12 ×5, 03/12 ×1 and 04/12 ×3, equal to XML NLap. The overlay change is covered by the unit test only.
  - The PO date comes from Tendoo, so it is unaffected.
- Discount rule: per the Owner's latest notice ("loại chiết khấu là thông báo mới nhất"), discount lines are removed.
  - `native-runner.js:570` already filters out `Chiết khấu thương mại`, so that part conforms.
  - The earlier CC1 FAIL against fad3673c is withdrawn.
  - The `ensureDiscount` stop in `tendoo-ai-agent.js:969` must be re-reviewed by CW1 against that notice. Not run live.

NOT_RUN in this session:
- Equal total → Nhập hàng (Hoàn thành) live.
- The discount invoice live.
- Cancel from inside Tendoo plus the 404 contract.
- Duplicate-name supplier selection.
- Duplicate-supplier count after the HTTP 500. The Owner should check the suppliers list for the seller of the INV-A invoice.

## Harness notes (CC1, not product)

- Playwright `connect_over_cdp` clients without a `dialog` listener auto-dismiss `window.confirm`. The first "Huỷ đơn" was therefore dismissed and nothing was sent. The monitor and guard were restarted with no-op dialog listeners (`mon2`, `guard3`).
- Downloads land in Playwright artifact folders and are copied to the private directory by `tools/collect_dl.py`.
- `chrome.runtime.reload()` of the unpacked add-on in Chromium 159 left it Off until developer mode was enabled in the CC1 TEST profile. The Owner said this disappears once the add-on is on the Store.

## P2

- A4 TRIAL/Refund, A5 Privacy and A7 Support/SLA: **BLOCKED**. Missing-inputs ZIP `0ab73acf` (A4 QA-SQL `d7317fdc`, A5 `4aa7322c`, A7 `35608a9a`) is not in `cc1-p2/in` or on Drive.
- F-HIST-1 is still open; the proposal is in `db187095`.
- Vault: OBS-VAULT-404 above.
- WebAuthn: unchanged, see `db187095`.

## Privacy

Invoice files, supplier names, MST values, panel logs, screenshots and raster pages are kept private in `G:\AutoTax\work\cc1-final\runs\live\private` and are never committed.
