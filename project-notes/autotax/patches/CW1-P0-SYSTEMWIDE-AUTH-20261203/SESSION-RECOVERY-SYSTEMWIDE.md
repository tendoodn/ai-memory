# SESSION RECOVERY — CW1 / P0 Auth toàn hệ thống

Owner dispatch `39d2e1ba2d23151c6202e1acbbdb0003d927eb86`, checkpoint `0cdaf8b62915ba21b212896a039eac71acac7094`. Dùng phiên CW1 hiện tại. Workspace `/workspace/cw1-auth-hotfix`. Web local branch `cw1/auth-systemwide-20261203`, exact source `e2f47d460ab40a6561b75fc9b1b4194951e1abed`, tree `befc7ab51d73714ed359eba6fb5d1e7e0bb19aaf`. Add-on từ ZIP Owner SHA256 `6af4aaa534544612cfa1e250a61b91ccf9bfc9b7970b420fa555245c02189a51`, thả vào `owner-exact/` theo wrapper. Ứng viên trong `owner-candidate/`, tree `ebf9eaabb437ca82bc557aa07c7f8705490cee85`, commit local `a5818cbba1f62ca24bc02ff5328739679a293dcf` ở `qa/owner-addon-source.git`.

Thay thế source từ exact preimage với hai patch trong evidence manifest. Dùng `git apply --reverse` trên đúng candidate để rollback và so exact tree. Duy trì `web-production-reference` từ `485f5380020d711b4a4b1b9ababd24e907cad73f` cho test SW cũ. Đặt harness vào `qa/`. SDK UMD Supabase 2.76.1 có SHA256 `947e9ef844df4cf7127af3562e9b55e70441391e184279649f21ab39a5e865de` tại `deps/supabase-2.76.1.js`.

```sh
node qa/canonical-worker.mjs
node qa/payment-callers.mjs
python qa/addon-exact-tree.py
python qa/systemwide-browser.py
cd web
node cloudflare/pages/build.mjs --mode=staging
node --test cloudflare/pages/android-runtime.test.mjs cloudflare/pages/ui-auth-mobile-v19.test.mjs cloudflare/pages/payment-polling.test.mjs
```

Browser harness dùng GUI display đã được phép và script local Xvfb nếu có; Chrome fixture không truy cập production và chỉ remap loopback. Chế độ `--mv3` là dành cho môi trường đã được phép chạy unpacked; phiên CW1 hiện tại có policy chặn, ghi BLOCKED và dừng thử extension tại đây. Bước đầu A3 là kiểm tra thật cặp Web/MV3 exact candidate, rồi chạy APK trên thiết bị và xác nhận release. TEST/NO-GO / FREE ONLY / NO GITHUB ACTIONS / LOCAL BUILD ONLY / A3 VETO.
