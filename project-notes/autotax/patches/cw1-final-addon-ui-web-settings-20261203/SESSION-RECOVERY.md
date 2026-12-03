# SESSION RECOVERY — CW1 Add-on UI và Web Settings

Đọc `REPORT-A8.md`, `SHA256SUMS`, AI Memory main `a4767c0efe255e63c920a1ad5ecc79fac63aad58` và ACTIVE-TEAM serial handoff. Giữ Auth đã nghiệm thu, PDF HARD LOCK, A3 VETO, LOCAL BUILD ONLY, NO GITHUB ACTIONS và TEST-NO-GO. Tiếp tục trong phiên gốc.

1. Xác minh `sha256sum -c SHA256SUMS`. Khôi phục Add-on bằng `git clone addon/AutoTax-Add-on-UI-source.bundle <worktree>` rồi `git -C <worktree> rev-parse HEAD HEAD^{tree}`. Kết quả phải khớp commit `e92a7495ef7543a3021f9dde8bd10a7c6e145899` và tree `4ab43b2c0ae2fc62af2ba8a1c5bf91f844083122`. Cây gốc R15 dùng patch cumulative. Cây đã có V13 `3eff1e0` dùng patch incremental. Không áp lại patch lịch A2.
2. Web từ `822edbff556e087c6ff143fbfd4d34e6404ad102`. Sau `git apply --check`, áp `web/web-account-ui.patch` trong checkout cách ly. Stage và dùng `git write-tree` đối chiếu `0397108222347572ec5450855ff6ee10a2c174ba`. Production giữ source cũ. Build profile production chỉ chạy local với hai cờ đã ghi.
3. A3 tiếp nhận hai candidate cho kiểm tra độc lập. Ưu tiên menu thiết lập trên máy thật, cache PWA đã có, retry với fixture, tương phản và Add-on cài thật. Dùng log đã lưu để khoanh vùng, không lặp phép thử nếu nguồn đứng yên và evidence đủ.
4. Sau QA, A8 mới khóa source cho A2 chạy packager local hiện hữu, lưu hash và evidence TEST. Nếu Chrome chặn unpacked, tiếp tục phần source QA có thể thực hiện, ghi REAL MV3 BLOCKED. Không nhân đôi writer hoặc chạy lại Auth đã nghiệm thu.
