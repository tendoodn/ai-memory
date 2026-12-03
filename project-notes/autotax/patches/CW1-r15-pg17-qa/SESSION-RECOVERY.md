# SESSION RECOVERY · CW1 R15 PostgreSQL

Giữ phiên gốc và đọc REPORT-A8 cùng main mới. Web R15 tree 05309182363f2991c592fadc8bc8e54f62aee7c6 giữ nguyên. Add-on R13 tree 6801dc8eed28154ed19039503be3ce115f00df66 giữ nguyên. SQL độc lập, chưa tích hợp client.
- Gói R15 PostgreSQL chứa nguyên ZIP source R15 SHA 5e00745204b634a4ece074b319de378a65430f1420dee97fa72b2fe4edd26b28, SQL A4 gốc và canonical sửa của CW1, patch và 18-case log.
- PG17.12 runtime đã có gói ngoại tuyến. Chạy readback/manifest và hướng dẫn REPRODUCE-PG. Chỉ chạy socket private và DB disposable mới.
- A4/A8 đóng provenance/graph writer/rollout/reset_at; A5 xác minh byte và giao A3 QA. Sau đó CW1 chốt client. Raw vẫn 139/154. TEST/NO-GO · A3 VETO.
