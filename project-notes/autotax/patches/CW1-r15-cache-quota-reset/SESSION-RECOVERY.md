# SESSION RECOVERY · CW1 R15

Tiếp tục tại phiên gốc, đọc main và REPORT-A8. CW1 sole writer, A5 sole perimeter, A3 QA/VETO, A8 Leader. P2–P5 dừng. Không đổi Automation.
- Web R15 local bbca8db9eb5f1c15fb25c88024da064d0fd41586 tree 05309182363f2991c592fadc8bc8e54f62aee7c6. Preimage Web R14 tree 4c9312f98babbaf1bab3236148a6af21dfcc5e5e. Chỉ áp CW1-Web-R15.patch một lần, SHA-256 56e0f0f9ca79d2b2ca58a6a0d9359b6fca53640791f9642a1ce30f065d801e6c. Add-on R13 tree 6801dc8eed28154ed19039503be3ce115f00df66 giữ nguyên.
- Rollback thử nghiệm riêng CW1-R14-compatible-rollback-SW.patch áp lên đúng Web R14, không áp lên R15. Dùng output R14 cùng hai worker đó cho browser-cache.mjs; dùng version-map.json và giữ bytes verified.
- A5 dependencies/launcher chính thức: đối chiếu receipt aad772e và Drive file 1aMaMCv1FHiyP2gaDIHxRxOYmy51VbBZI SHA-256 deb3bd2eff8f0a65ed9bb4db3c24743ef038f0f21d81565884b3ed2f73906c84. Build default với --mode=staging, pilot thêm --cloud-xml-staging và key giả, chặn mạng.
- Tiếp theo A5 verify R15 artifact, A3 replay, A4 bàn giao SQL/ACK/reset_at, CW1 xử lý raw theo kết quả thực. Giữ hai log raw R14/R15 tách biệt. LOCAL BUILD ONLY · TEST/NO-GO · A3 VETO · PDF HARD LOCK.
