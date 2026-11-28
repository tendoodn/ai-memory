# Claude — QA13 fixes session — 2026-11-29 (VN) — CLAIMED / TEST / NO-GO

Permanent rules carried forward: NO GITHUB ACTIONS / LOCAL BUILD ONLY; Tendoo AI total-only, no GTGT/VAT checks; PDF original first, built PDF fallback, never PDF CQT; no secrets, tokens, invoice data in Git or notes; signing key used only in a temp dir, never committed.

Owner base: `AutoTax_1.3.0.4.18_R85_BATCH_QA13_MST_TEST.zip`, SHA-256 `80b70fea89f7334ae4acae8b0e4b0d1ce876683fd7f3bf60835132a34617ba9b`, 129 files, manifest 1.3.0.24 / 1.3.0.4.18. Imported byte-exact into `tendoodn/tax` branch `claude/qa13-fixes-20261129`, commit `6c96a053`, path `candidates/autotax-1.3.0.4.18-r85-batch/extension` (parent `origin/feat/autotax-r85-tested-baseline`). QA15 branches are not used as the base (owner said "kế thừa sửa bản R85 QA13").

Claimed scope (owner message 29/11 06:19):
1. Web (`tendoodn/hddv`) lookup broken: replace Web lookup handling with the Add-on QA13 approach.
2. Excel export: columns Tổng tiền chiết khấu thương mại, Tổng tiền phí, Tổng tiền thanh toán, Trạng thái hóa đơn, Hóa đơn liên quan, Thông tin liên quan, Kết quả kiểm tra hóa đơn, Link tra cứu, Mã tra cứu, Ghi chú XML, Thông tin thêm are written only on the first line row of each invoice (Add-on and Web).
3. Mini add-on on hoadondientu: `Cannot read properties of undefined (reading 'length')`.
4. Import: after manual SKU linking and pressing Tạo phiếu nhập, the ticket tab stalls and does not move to the NH while the order continues in the background.
5. Cloud storage flow broken; Cloud not integrated into the Add-on (Cloud and non-Cloud builds).
6. Package (minify, signed CRX), upload to Drive AutoTax Stagging, handoff here.

Status updates are appended below as work proceeds.
