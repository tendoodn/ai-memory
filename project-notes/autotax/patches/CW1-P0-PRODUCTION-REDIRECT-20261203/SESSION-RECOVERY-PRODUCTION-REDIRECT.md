# SESSION RECOVERY — CW1 / live redirect và màn hình trắng

Ở lại phiên CW1 hiện có. Workspace `/workspace/cw1-auth-hotfix/web-production-recovery`; local branch `cw1/production-auth-redirect-20261203`. Exact Git commit/tree và patch SHA trong REPORT và log `production-redirect-tree.log`. Áp patch lên đúng main `7b57ce3f1fc5700f6f0ea3d94105dab78af2f8f6`. Tạo checkout reference cùng SHA trong `web-prod-7b57ce3f` cạnh `web-production-recovery`. Giữ các candidate systemwide trước độc lập.

Đặt harness `production-redirect-browser.py` trong `qa/` cùng cấp thư mục với hai checkout. Dùng SDK UMD `deps/supabase-2.76.1.js` đúng SHA256 `947e9ef844df4cf7127af3562e9b55e70441391e184279649f21ab39a5e865de`, Chromium 156.0.8078.79, Playwright 1.62.0. Auth đích loopback giả lập; fixture chặn mạng bên ngoài.

```sh
python qa/production-redirect-browser.py --variant before
python qa/production-redirect-browser.py --variant after
cd web-production-recovery
node cloudflare/pages/build.mjs --mode=staging
```

Before exit 1 với bốn đối chứng đỏ, after exit 0 với bảy ca PASS. A3 kiểm tra code và thử một tài khoản QA được phép với production Auth, chưa tự deploy candidate. A8 điều phối kiểm tra server ngay sau password 200 và quyết định rollout. TEST/NO-GO / A3 VETO.
