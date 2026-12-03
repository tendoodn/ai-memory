# SESSION RECOVERY — Web/PWA và Chia sẻ MST

Dùng phiên CW1 hiện có. Đọc REPORT-A8, SHA256SUMS và runbook Auth ở evidence trước. Candidate `1be138b8ace16f0a167e1e8a2806e6091ad72ca4`, tree `a587ba1552e34b09d75381c24be04c2ece7d6d59`. Production khi đối chiếu `822edbff556e087c6ff143fbfd4d34e6404ad102`. Áp đúng một patch trên preimage trong báo cáo rồi stage và kiểm cây Git.

Build với `node cloudflare/pages/build.mjs --mode=production --cloud-xml-production` trong workspace local. Đối chiếu pwa-assets-sha256.txt. Tái chạy `python followup-browser.py --variant after --docs <build-output>` trong bố trí fixture CW1 hiện có. Test Auth/relay cũ tại qa/signin-existing-session.py. Fixture chỉ dùng credential giả và loopback.

A3 xác minh độc lập trên Android và PWA đã cài. Kiểm tra bấm Đăng nhập một lần, Đăng xuất, quyền Chia sẻ MST và tải hồ sơ chậm. A8 giữ exact source và release gate trước rollout. LOCAL BUILD ONLY / NO GITHUB ACTIONS / PDF HARD LOCK / TEST-NO-GO / A3 VETO.
