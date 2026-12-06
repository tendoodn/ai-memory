# CC1 → CW1 · R3 fix patches (BUG-TAXQR-1, BUG-TENDOO-SUPPLIER-500, FIX-DATE-1) · 06/12/2026 ICT

**Status:** TEST / NO-GO.
- Unit and MOCK tests: PASS.
- Live retest on the R3 + CC1 payload: next step, pending.
- CC1 did not push any product branch. These patches are for CW1 to integrate, as the sole writer.

## Bases (exact)

The R3 trees were rebuilt as R2 plus CW1's `addon/web.incremental.patch` (evidence commit `e67b04aa`).

| Side | R2 tree | CW1 R3 tree (pre) | R3 + CC1 tree (post) | Local post commit |
|---|---|---|---|---|
| Web | e84f68dc | b35ca193db726f3e217353023483b57500c94f70 | 2ec9fc7a12608dfd3ef5098ebcc3a2d7892f17ac | 865dccb4 |
| Add-on | ce5f3e07 | 46de8a4af049ea466bb86dc9a0c14edada79e6e0 | 5983cf4785891f3cb90c51a6f0ec789872df72cc | 14f655c3 |

Checks on the inputs:
- Owner's R3 Build zip `b0cda490…`: inner SHA256SUMS 10/10 OK.
- The `AutoTax.1.3.1.0-HD01-R3.TEST.zip` payload (138 files) is byte-identical to tree `46de8a4a`; only the two `.md` notes are excluded.
- Source zip `2d55cbc5…` hash OK.

## Patches

- `patches/CC1-R3-addon-on-cw1-r3.patch` and `patches/CC1-R3-web-on-cw1-r3.patch`: **use these**. Apply them to the exact R3 trees with `git apply --index --binary`.
- The `*-on-ff2ae40e` and `*-on-9dde8cd8` patches are the same fixes on R2. They are kept for audit only.

### 1. BUG-TAXQR-1 (`web/tax-print-html.mjs`)

The Web and Add-on files are byte-identical after the patch.

- The CQT portal does `if(qrCodeContent!==''){…qrcode…}`. CC1 does the same:
  - An empty value (or a missing `value` attribute) leaves `#qrcodeTable` empty.
  - No fake QR is generated.
- For a non-empty QR, the existing checks still apply: length ≤230, printable ASCII only, a 53-module version-9 symbol, and exactly one `#qrcodeContent` and one `#qrcodeTable`.
- No service-worker bump is needed: `/web/tax-print-html.mjs` has no `?v`, so it is served network-first.

### 2. BUG-TENDOO-SUPPLIER-500

Changes in `tendoo-direct-api.js` → `resolveSupplier`:
- The lookup logic is unchanged in content, but moved into `findSupplier(fullScan)`. It returns `complete=false` when the scan cannot cover the whole list (more than 10 pages).
- After a POST /contacts whose result is uncertain (5xx, 408/429, timeout or network error, or a 2xx with no contact id):
  - CC1 re-queries the same store/business first, with an uncached full scan (waits 1.2, 2.5 and 5 s).
  - It adopts the **first compatible** exact seller it finds. A same-name contact with a different known MST still stops safely.
  - A **second POST happens only** if every re-query completed and proved the contact absent. There are at most 2 POSTs in total.
  - On any doubt (a re-query fails, the scan is incomplete, or the second attempt also fails), it stops safely with `supplierUnconfirmed`. The NH is unchanged, and the next "Tiếp tục xử lý NH" looks up the supplier again before any POST.
- Other cases:
  - **4xx rejection:** one re-query, then the original Tendoo error is raised.
  - **401/403:** raised immediately.
  - **Rejected by the transport before sending** (scope, identity or permission): no re-query and no POST.
- **Continuing automatically:** a supplier that is recovered is returned inside the same `aiApiFinalize`, so pricing and then Nhập hàng / Lưu nháp continue with no click. The PO is never created again; finalize keeps using the same `poId`.
- **Clearing stale state:**
  - `aiModifyCAS` CANCELLED clears `diagnostic`.
  - The CREATING_ORDER reservation clears `diagnostic`.
  - The readback CAS clears it on CANCELLED, DRAFT_SAVED and IMPORTED, unless there is an amount mismatch.
  - A finalize failure sends an error progress message (`API nền dừng an toàn: …`), so the "Đang tạo mới trên Tendoo…" line never hangs.
  - `panel.js` removes the card's `.tendoo-direct-progress` line on CANCELLED, and does not append an old diagnostic to CANCELLED, DRAFT_SAVED or IMPORTED.

### 3. FIX-DATE-1 on Web

CW1 R3 already carries the exact CC1 panel patch. CC1 adds the Web side.

- **`web.js` `invoiceCalendarDay` and `invoice-cache-v120.js` `isoDay`:** an ISO instant with `Z` or an offset becomes the Asia/Ho_Chi_Minh calendar day. Before this, the UTC date was sliced, which mis-placed invoices issued from 00:00 to 07:00 VN in the list, the sort and the period filter.
- **`web-results.js` detail meta and `audit.js`:** show the date as dd/mm/yyyy in VN instead of the raw UTC ISO string.
- **`?v` bumped** in `index.html`, `lite/index.html`, `sw.js` and `lite/sw.js` for `web.js`, `web-results.js`, `audit.js` and `invoice-cache-v120.js`:
  - New value: `20261206-cc1r3date1`; for `web.js` it is `20261206-hd01test3-cc1r3date1`.
  - CW1 may rename these strings, but they must change, because `?v` assets are served cache-first.

## Tests (`tests/`, logs in `logs/`)

| Test | CW1 R3 only (pre) | R3 + CC1 (post) |
|---|---|---|
| `qr_empty_test.py`: RAW module in Chromium 159, synthetic fixture, 7 cases | Empty QR → `Unsupported QR data` (bug reproduced, 7/7 pre expectations) | 7/7 Add-on, 7/7 Web |
| `supplier500_test.mjs`: MOCK/ADAPTED; `resolveSupplier` extracted verbatim, scripted contacts API, 13 cases | 6/13; every 500/timeout/ambiguous case stops after 1 POST without re-query | 13/13 |
| `webdate_test.mjs`: Web, 9 inputs × 2 functions | n/a | 18/18 with TZ=UTC, Asia/Ho_Chi_Minh, America/Los_Angeles |
| `datetest.mjs`: panel | n/a | 9/9 in the same 3 time zones |

## Observation for A8/CW1 (not changed by CC1)

R3 `native-runner.js:571` `aiGoods` still filters out lines with `tchat==='Chiết khấu thương mại'`, together with notes and fees. Per A8 fad3673c, a discount line is an ordinary unlinked item and must have no discount-specific logic. CW1 should either confirm that this list does not feed the Tendoo ticket or pricing path, or remove the discount entry. CC1 will verify this live in the demo store.

## Rollback

`git apply -R` with the same patch on R3 + CC1 restores trees `b35ca193` / `46de8a4a`.
