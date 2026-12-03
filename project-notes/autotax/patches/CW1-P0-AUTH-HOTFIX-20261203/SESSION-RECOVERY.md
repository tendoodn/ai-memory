# SESSION RECOVERY — CW1 / Auth hotfix

Tiếp tục ở phiên CW1 hiện tại. Web production preimage `485f5380020d711b4a4b1b9ababd24e907cad73f`, tree `de9acfd4a319cf100dc1e7a53ef6811dba9d049b`. Hotfix local `57d1e0b823f9068306b32c57e37a25713b27ebfa`, tree `309919ad775bd1eed3ed76252b6b1e28e3d3da05`. Workspace `/workspace/cw1-auth-hotfix`, checkout `web`, branch local `cw1/auth-hotfix-20261203`. Dùng manifest và `cw1-auth-hotfix.patch`. Reverse patch trên đúng candidate khôi phục tree gốc như `exact-tree.log`. Giữ R15 hiện hữu.

## Tái chạy

Dùng cấu trúc `web/`, `deps/`, `qa/` như workspace gốc. Checkout exact Web preimage, lấy bản bridge baseline bằng `git -C web show 485f538:docs/auth-extension-bridge.js > qa/bridge-before.js`. Áp bản vá vào checkout. Đặt harness trong `qa/` và tải UMD Supabase 2.76.1 từ CDN pin vào `deps/supabase-2.76.1.js`; đối chiếu SHA256 với `REPORT-A8.md`.

```sh
python qa/browser-auth.py --variant before
python qa/browser-auth.py --variant after
node qa/payment-callers.mjs
```

Baseline exit 1 với hai regression controls đỏ. Candidate exit 0. Chromium executable `/usr/bin/chromium` 156.0.8078.79, Playwright 1.62.0, Node 24.22.3. Fixture tắt auto-refresh timer để điều khiển lịch kiểm thử và chủ động tạo cạnh tranh bằng đường refreshSession của SDK. HTTP chỉ tới loopback, auth server và checkout giả lập. Nếu cần lặp đối chứng Claude, giải nén ZIP đã xác minh vào `claude/`, dùng `git apply` lần lượt batch 1/2 vào `claude/extracted` trống như evidence intake, rồi chạy `node qa/claude-controls.mjs`.

Bước tiếp theo là A3 độc lập xác nhận rollback và test exact cặp Web/Add-on, tương thích mixed-version và PWA cài đặt. Chờ quyết định A8 về tích hợp. FREE ONLY / LOCAL BUILD ONLY / NO GITHUB ACTIONS / TEST-NO-GO / A3 VETO.
