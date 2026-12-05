# SESSION RECOVERY — CW1 P1 production target

`TREES.tsv` ghim chính xác preimage, commit và tree của Web/Add-on. Hai Git bundle là incremental. Phục hồi trên parent được liệt kê, đối chiếu kết quả `git rev-parse HEAD^{tree}` và manifest. Với workspace chưa có parent, lấy chuỗi bundle/patch ở các receipt `28a47e80495b8808006345d2bcd0e8340fde3674` và `0f9e33dac42b38dc4d15b1016ccc38fca64dff64`. Patch đã qua kiểm tra đi và về đúng tree bằng index cô lập.

`QA-EVIDENCE.tar.gz` gồm harness, fixture tổng hợp, production SQL ngoài product repo, manifest SQL, raw logs và kết quả có cấu trúc. Khôi phục bộ PG17 từ A4 hoặc dùng PostgreSQL 17 Linux amd64 tương thích, fixture R5 từ receipt `2b0a56e87708ab5a85cb77dc71e4953f56e21d49`, catalog đúng SHA từ CC1 `5335f13c` và các receipt được trỏ trong report CC1. SQL chạy qua Unix socket, dữ liệu giả lập. `p1_backend.py` có hướng dẫn tham số ở đầu tệp. Đọc `PRODUCTION-ORDER-ROLLBACK.md` để lấy thứ tự đã kiểm và gate còn mở.

QA ứng dụng dùng Node 24.22.3, TypeScript 5.9.3 cho phép trích function trong A6, Python 3.12 với PyMuPDF và openpyxl để kiểm output A7. Chromium 156.0.8078.79 và Playwright dùng Chromium sandbox, loopback. Chép `qa/` từ evidence cạnh hai checkout `web/` và `addon/`. `qa/a7/qa-node.cjs` tạo output tổng hợp, tiếp theo chạy `qa/a7/extract-pdf.py`, `qa/a7/qa-viewer-real.cjs` rồi `qa/a7/verify.py`. Verifier cần manifest hiện hành ở `handoff/ADDON-SHA256SUMS`. A6 dùng `node qa/a6/regression.cjs "$PWD/addon" "$PWD/logs/a6"`, A2 dùng `node qa/xml-auth.cjs "$PWD/addon"`. Playwright cần `NODE_PATH` trỏ dependency đã duyệt nếu không cài cùng thư mục. Chạy `qa/chromium-xml-opfs.mjs` với fixture A7, `qa/chromium-cache.mjs` với build Web.

```sh
(cd web && env -u AUTOTAX_CLOUD_XML_PRODUCTION -u AUTOTAX_CLOUD_XML_CHECKOUT \
 -u AUTOTAX_CLOUD_XML_CHECKOUT_STAGING -u AUTOTAX_CLOUD_XML_STAGING_PUBLISHABLE_KEY \
 -u TP_R2_ENABLED -u TP_SUPABASE_PUBLISHABLE_KEY \
 node cloudflare/pages/build.mjs --mode=production --cloud-xml-production)
node --test qa/cache-contract.mjs
```

A3 dùng đúng cặp nguồn này để chốt QA delta. A8 khóa candidate và giao đóng gói theo release gate. Phiên này kết thúc ở TEST-NO-GO.

[Baseline CW1](https://github.com/tendoodn/ai-memory/commit/0f9e33dac42b38dc4d15b1016ccc38fca64dff64) · [CC1](https://github.com/tendoodn/ai-memory/commit/5335f13c1122e6eef62841c49ffdd31a061d7421)
