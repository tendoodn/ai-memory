# Prompt bàn giao R15

## A2 — Source R15 cho P1

Dùng [gói source R15 đã xác minh](https://drive.google.com/file/d/1xAImBehZWlSiSvMbVmxZdBeBOWGz3ZnS/view), SHA-256 5e00745204b634a4ece074b319de378a65430f1420dee97fa72b2fe4edd26b28. Web commit bbca8db9eb5f1c15fb25c88024da064d0fd41586, tree 05309182363f2991c592fadc8bc8e54f62aee7c6; Add-on R13 tree 6801dc8eed28154ed19039503be3ce115f00df66. Kiểm hash/tree rồi tiếp tục network P1 trên bản sao cô lập. Báo A8 số request/IPC trước–sau, fixture, log và kiểm tra quyền. Core P0 và client V130 thuộc CW1.

## A4 — Rà SQL V130 và reset_at

Dùng [runtime PostgreSQL 17.12 ngoại tuyến](https://drive.google.com/file/d/1lticyAB4TNLN6cTd4rStQLJC-JfYemFT/view) và [gói QA PostgreSQL](https://drive.google.com/file/d/1xsn_YgpR54bntapMGLIwYAOQny2wAz_a/view). Chạy lại candidate tại inputs/cw1-canonical theo REPRODUCE-PG.md trên Unix socket disposable. CW1 đạt 18/18 trên PG thật với fixture synthetic. Rà canonical series/số hóa đơn, ACK exact, mixed-mode v118/v119/V130, writer xóa MST/admin/lot, provenance seller và writer ordering của reset_at. Bàn giao exact SQL/hash và phần chưa xác minh qua A8/A5. LOCAL BUILD ONLY, A3 VETO.

## A5 — Xác minh và chuyển A3

Nhận [gói R15 QA PostgreSQL](https://drive.google.com/file/d/1xsn_YgpR54bntapMGLIwYAOQny2wAz_a/view), kèm [runtime offline](https://drive.google.com/file/d/1lticyAB4TNLN6cTd4rStQLJC-JfYemFT/view) và [OCR offline](https://drive.google.com/file/d/1aMaMCv1FHiyP2gaDIHxRxOYmy51VbBZI/view). Xác minh 691 file Web/Add-on trong source ZIP lồng, hai Git tree, patch R14→R15, ba SQL hash và manifest. Chuyển đúng artifact qua kênh đã duyệt để A3 replay PG18, cache/quota/reset và raw154 độc lập. Báo A8 đã xác minh/tổng, file thiếu và receipt A3 khi có.
