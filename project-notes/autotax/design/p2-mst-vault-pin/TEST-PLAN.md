# Planned technical acceptance — NOT RUN except prototype UI

| ID | Test | Expected |
|---|---|---|
| U01 | A device1 save, A device2 valid recovered login, both orders Web/Add-on | Encrypted sync without PIN; correct rows, no duplicate. |
| U02 | Relay only/OTP/no proof/legacy missing key | No false recovery; retain fallback and ciphertext, no overwrite. |
| U03 | Locked list 1/10/100/1000 rows, search/pagination | Zero PIN network/decrypt; normal actions intact. |
| U04 | Correct/wrong PIN, first enrollment, cancel | No implicit prompt; only valid approved scope; unlock decrypts zero. |
| U05 | One reveal/copy/hide/change row, search/page, mobile/dark | Only target row data; fields cleared on hide; explicit clipboard; no overflow. |
| U06 | Logout/owner switch/ABA/epoch/token revision during await | Reject late response, clear secret, no B leakage. |
| U07 | Close/background/expiry/resume/worker suspension | Lock per approved policy; server TTL authoritative; no stale display. |
| U08 | Member normal use and reveal own row, same numeric MST with different owner | Shared allowed operation only, own row matched by composite identity. |
| S01 | Direct legacy shared RPC, alternate REST, inspect DOM/network/storage/content script | No leader password or decryptable key in member boundary; current source blocker. |
| S02 | Forged owner/group/credential ID, cross-device/session grant | Denied server-side, not merely hidden UI. |
| S03 | Role/PUBLIC/inherited grants, service role/custom broker/RLS | No generic read/decrypt; purpose-bound API least privilege. |
| S04 | AAL2 missing/forged, wrong Device Proof/recipient/origin | Fail closed; no downgrade to PIN or email alone. |
| S05 | PIN guessing across tabs/devices, distributed retry, DB stolen | Atomic owner limits/cooldown, KDF+pepper, no offline verifier route. |
| S06 | Forgot PIN invalid/unverified email, replay, expiry, cross-owner reset, race | Generic response; verified email plus independent proof; consume once and revoke all old scopes. |
| S07 | Reset with legacy encrypted rows, KEK unavailable | Verifier only change; no erase/rotate key by PIN reset; fail closed reveal. |
| S08 | Revoked membership during shared use and queued job | Recheck authority; no plaintext or new unauthorized results. |
| S09 | Mixed old/new assets and old extension API/bridge | Fence old secret path, no legacy bypass; ordinary safe use retained. |
| S10 | Concurrent reveal/rekey/password update/owner switch, POST unknown | Existing serialization/CAS respected; no old ciphertext overwrite; one row only. |
| S11 | XSS/log/telemetry/error/clipboard, crash/restart | No new raw secrets in persistence/log; disclose unavoidable compromised runtime/clipboard risk. |
| S12 | Forward/rollback before and after use, legacy migration | Keep encrypted data, fence and all read keys; feature off no insecure downgrade. |
| P01 | Baseline vs candidate login/normal use/list/idle | Zero extra PIN RPC, background polling or recurring timer; normal regression pass. |
| P02 | 100 reveal/close/logout cycles, low RAM | No accumulating listeners, DOM plaintext or cached grants; measure retained heap/p95. |
| P03 | Edge CPU/quota, legitimate step-up/email delivery, rate-limit outage | FREE ONLY verified on real authorized target; fail closed reveal, normal use remains. |
| P04 | Web/Lite/PWA PC/mobile, Add-on installed/popup/side/floating/Mini | Paired cache/load compatibility, actual device matrix and existing rights/Excel regression. |

Testing order: CC1/CW1 exact source review + all-writer inventory; isolated SQL and RPC/broker contract; independent real authorized issuer/transport and browser security; performance regression; A8 source lock and separately authorized TEST; Owner ordinary UI and normal-use acceptance. No live SQL or Owner technical burden. Never aggregate mock results with actual security acceptance. `test-results.json` documents offline Chromium fixture 24/24; no network or real auth/crypto, not proof S01–S12.
