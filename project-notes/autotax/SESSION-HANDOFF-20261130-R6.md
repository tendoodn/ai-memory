# SESSION-HANDOFF-20261130-R6 — TEST / NO-GO

R6, 30/11/2026. PARTIAL, không nghiệm thu toàn bộ. NO GITHUB ACTIONS / LOCAL BUILD ONLY. Không chỉnh CHECKPOINT.md.

## SHA và phạm vi
- Baseline ai-memory f1be4abc368307fb8229c9ba5abab98b6bf64144; đăng ký WORK-SCOPE-20261130-R6.md tại 0e96ae7a87c7aebf07dbf8ab317808e445e6cf94, non-force expected-parent.
- hddv main bcce8d96230339c79bdb331b2159a11cdb21eea6, paired fix/pdf-receipt-parity-20261129 346de5e3af530a48598fe2cc8361133d2b5f9e50; read-only, không deploy. A dec3f7e1d9a163e8f8ce3af4cbe83dbb118b8113, B ec5693799036110f52bcd0b10dac7b816c6086f6 quan sát đầu phiên; R6 không ghi A/B.
- tax fix/unified-addon-excel46-20261129: 7aa7d0b3c1fcac23d0dd28f9ed0b0aaf1ad68ff7 -> b9ec40cc9e507673d926141c98ad90091ac20986 (fastboot-coalescing-v145) -> 5036b6af2f03cbdd2db9b43b79efa48f2443cb2a (addon-console-signup-mst-v133) -> 798e13a0ec24bb34213806044908960a513d139c (thay đổi concurrent của agent khác, không thuộc R6) -> 81e775b03172e8a09bf5ca0b85ab60339a2a728d (web-grant-results-performance-v136). Readback cuối phiên xác nhận HEAD này. Ba commit R6 đều [skip ci] [CF-Pages-Skip], non-force expected-parent. Mốc rollback: revert riêng ba commit R6, không reset branch hoặc bỏ commit concurrent.
- Ba file R6 (tests/v32/) và blob readback: fastboot-coalescing-v145.test.mjs 508c2632203cbcb9b6967586767e72dac823bf15; addon-console-signup-mst-v133.test.mjs 53722dc2773ff98443146cb43dc72bb8f6cc4fc5; web-grant-results-performance-v136.test.mjs a1404c2fc90c2c99cfcd6d2f1bed17102c524429. Mỗi commit chỉ đổi một test. Toàn diff unified có thêm web-lazy-export-v130.test.mjs do concurrent agent; không sửa file đó. official subtree readback 8775712cb02cb0dd7e68af2a34ca4ea14c493aec, không đổi từ baseline. Không sửa bất kỳ app code, PDF, Excel, Tendoo, Cloud, cache ID, TP Office hoặc manifest.

## Bằng chứng local (Node v22.16.0)
Terminal: `git ls-remote https://github.com/tendoodn/ai-memory.git HEAD` exit 128 `Could not resolve host: github.com`. API GitHub đọc/ghi source được. Không có full checkout trong local runtime; trích đoạn source từ đúng SHA qua API, đối chiếu FNV-1a trên code point và độ dài, chạy VM local bằng fixture giả. FNV chỉ là kiểm tra chuyển text, không thay thế xác minh Git blob của toàn file. Không chạy nguyên 5 file test, không chạy full 72-suite; baseline 52/72 là số lịch sử từ handoff, không phải kết quả phiên này. Không build/package/deploy, không CI. AGENTS, CHECKPOINT, root .cursorrules, hai handoff mới nhất và các WORK-SCOPE/AB-ACTIVE-SCOPE có trong cây ai-memory đã đọc; WORK-SPLIT-10-AGENTS-20261130.md trả 404 ở root và project-notes/autotax; dùng phân công owner trong chat. Không có R4 acceptance receipt để đối chiếu.

1. `node /mnt/data/r6-local/native-harness.mjs` — 5/5 PASS. Source `official/native-auth.js` blob 8559e819417b671618e9993d9d6290c4efadc892, hàm selectMst FNV 1443440450, 4222 ký tự. Log:
```
PASS parallel reads / synced credential wins
PASS device recovery after Cloud rejection
PASS Web recovery if local and Cloud absent
PASS manual input not overwritten
PASS stale account response discarded
```
Thay đúng một regex ép destructuring 2 biến bằng VM kiểm tra 3 nguồn mật khẩu thực sự bắt đầu trước khi nguồn nào hoàn tất; không gọi auto-login trong fixture; local/Web recovery, guard account cũ, input thủ công. Đây là mật khẩu MST, KHÔNG phải thứ tự XML local -> authorized Cloud -> Thuế; không thay thứ tự nghiệp vụ XML. Giữ nguyên các assertion độc lập khác; chưa chạy cả file.

2. `node --input-type=module` với version/version_name/key lấy từ manifest blob c83ddb3a2f2c6635c6bf3ad5e2f9ab89ae0d215c: SHA-256 DER, lấy 32 hex đầu, ánh xạ a-p. Exit 0, `Chrome ID: mkiaplokedmdchiblhfgjgopbfnibhij`. Thay 1.2.0 thành 1.3.0.28, thêm version_name 1.3.0.4.18 và kiểm tra ID từ key; không sửa manifest. Chưa chạy nguyên signup/Console/paging test.

3. `node /mnt/data/r6-local/web-harness.mjs` — 5/5 PASS. Paired Web docs/web/web.js blob 3a5e3a767bd31e9f360c34d2351dbf88d7aee1ce, đoạn từ shareProfilesFromEntitlementsOrFetch qua guard epoch sau shared rows FNV 1503367005, 4014 ký tự. Log:
```
PASS single-flight + concurrent entitlement/profile/tier/reset + reuse
PASS empty authorized snapshot does not trigger fallback
PASS legacy/missing snapshot calls fallback once
PASS failed entitlement calls fallback once
PASS stale epoch does not trigger shared RPC or observe data
```
Chỉ kiểm tra pha fetch và guard, chèn điểm quan sát trước phần render, không nghiệm thu UI hoặc phần core sau guard. Test thay regex destructuring cũ bằng VM trên Web thật qua AUTOTAX_WEB_ROOT. Các assertion UI/legacy độc lập giữ nguyên, còn đọc tax/docs lịch sử; chưa chứng minh tương thích toàn bộ với hddv mới. Không coi kết quả fixture là kiểm thử toàn file.

## Hai file giữ nguyên / tồn đọng
- recent-mst-fastboot-v144.test.mjs: lỗi nghiệp vụ nghi ngờ có chứng cứ source, không đổi assertion. Paired hddv 346de5e3 docs/web/web.js blob 3a5e3a76: dòng 927 gọi rememberSearch(mst) ngay sau getSessionInfo, TRƯỚC lấy danh sách và XML; dòng 1020 gọi lại ở cuối; scanCompleted=true dòng 1003 dù result.skipped có thể khác rỗng. Nếu scan sau dòng 927 lỗi, MST vẫn được ghi; trái kỳ vọng "last completed search only". tax/docs lịch sử cũng có hai lời gọi (779/849). P8 cần xác minh policy owner về failed/partial/cache scans, thêm VM end-to-end thất bại/dừng/đổi account, không sửa Web trước QA3 P0 gate. Không đưa kết luận runtime PASS.
- portal-username-fast-login-v136.test.mjs: đọc thấy paired account-modal blob d74d3f30, đóng dialog dòng 179 trước unlock 186/refresh 194, guard có thêm logoutSubmitting dòng 377. URL script trong tax/docs đã đổi; Web hiện tại không có docs/user/index.html tại 346de5e3 (404, tree cũng không có). Không chỉ thay literal phiên bản để PASS; cần xác định route User hiện hành, test login handler bằng deferred mock (close trước unlock/refresh, no duplicate SIGNED_IN), quyền username immutable và cache loader. Giữ nguyên toàn test.
- P8: docs/customer.js paired blob ed675001 bắt đầu entitlement RPC trước await getUser, kiểm tra identity trước render (195-209), chưa chạy VM; tax/docs customer.js b08d485c có loadMstAssignments cũ, cập nhật canDeleteMstProfiles/mstWebCount trước getSession (542-546), cần đánh giá stale cross-account nếu còn luồng tương ứng trong Web hiện hành. Không tự sửa. Paired Web profileRefreshInterval 120000 ms PWA / 45000 ms browser, không buộc literal 45000 cho tất cả. Chưa kiểm tra Realtime/interval runtime. Không sửa P8 trước QA3.
- Full local checkout/Node test suite, independent stale version regex, local -> Cloud -> Thuế XML, P0 browser, owner acceptance: chưa chạy/chưa nghiệm thu. Không đổi test thật sự lỗi thành PASS. Không cập nhật A/B hoặc CHECKPOINT; điều phối viên tích hợp ba test-only commit sau review.

## Prompt agent kế tiếp
Đọc AGENTS, root .cursorrules, CHECKPOINT, hai handoff 30/11, WORK-SCOPE R6 và file này; kiểm tra HEAD thật. Giữ các commit concurrent; dùng unified 81e775b0 hoặc descendant, paired hddv 346de5e3 hoặc descendant đã được điều phối viên xác nhận. Recover checkout đầy đủ, Node 22, AUTOTAX_WEB_ROOT=/path/to/verified/hddv; chạy baseline và toàn bộ năm file R6 cùng full 72 suite, lưu TAP/log, ghi số PASS/FAIL thật. Kiểm tra các assertion cũ còn lại, giữ nguyên độc lập; nếu sai nghiệp vụ giữ FAIL. Xác minh rememberSearch partial/failure, User route và immutable username; chuyển phát hiện Web/P1 cho P8 chỉ sửa khi QA3 xác nhận P0. A/B và official nguồn phát hành không thay nếu chưa được điều phối. NO GITHUB ACTIONS, không ZIP/CRX/deploy/ghi DB/đổi PDF Excel Tendoo, không sửa CHECKPOINT. Scope R6 của phiên này đóng với trạng thái PARTIAL / TEST-NO-GO.
