# REPORT A8 + A3 + CW1 — OWNER runtime acceptance receipt — 05/12/2026 ICT

Owner submitted the following eight explicit PASS statements in the A2 conversation. Preserve verbatim as Owner-reported actual-use evidence, not an agent-executed test or inferred source approval.

[PASS] Cài Add-on TEST trên Chrome thật, bằng profile thử nghiệm riêng.
[PASS] Đăng nhập Web trước, kiểm tra Add-on tự đồng bộ.
[PASS] Đăng nhập Add-on trước, kiểm tra Web tự đồng bộ.
[PASS] Thiết bị mới có chứng thực hợp lệ tự khôi phục kho MST, không nhập lại mật khẩu Vault.
[PASS] Đăng xuất đồng bộ, không giữ quyền phục hồi từ phiên cũ.
[PASS] Đổi mật khẩu trên tài khoản thử nghiệm, kiểm tra rekey và bảo toàn dữ liệu.
[PASS] Kiểm tra kho MST legacy và dữ liệu sau nâng cấp.
[PASS] Kiểm tra Web/Lite/PWA trên điện thoại thật.

## Provenance and disposition
OWNER_REPORTED_RUNTIME_PASS 8/8. Exact installed TEST ZIP SHA256, Web deployed revision/commit, Add-on source tree, environment and raw runtime trace were not supplied with this receipt; do not silently attribute these results to a particular candidate. A8 should correlate the actual tested artifact/version with existing release custody; do not require Owner to repeat successful tests without an affected delta or provenance need. Intake main 7736152ab1849c65a6bc26160f595f4e9aa852f4, latest ACTIVE-TEAM sections read. Current common candidate reported there: Web b071ea6763269f31dbcf7e4908945cd8a7970866, Add-on a9b5c020b83fee8993eb06167510b799ff2a1c33, CW1 0f9e33dac42b38dc4d15b1016ccc38fca64dff64. Earlier A2 scoped QA 25512f65cd981912f9bd559181611a7bad0372b4 remains 26/28 fixture PASS, XML06 same-owner/same-token epoch ABA and XML07 pending logout FAIL; this normal-use Owner receipt does not independently reproduce or close those negative controls. A3 VETO 51d247f5 and current A8 gates remain unless explicitly superseded. Auto recovery item 4 is recorded exactly as reported, including Owner's successful actual-use claim; current P2 activation HOLD means this is not permission to enable P2 or infer that real issuer/AAL2/nonce/scoped JWT backend acceptance is proven for the current candidate. A8/CW1 correlate scope and provenance. No downgrade of security, no source edit, no build, no deployment, no live SQL, no Automation change. PUBLISHED_FOR_A8_A3_CW1, no direct recipient ACK claimed. TEST-NO-GO remains until authorized release disposition.
