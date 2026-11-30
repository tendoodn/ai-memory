# A8 — A5 regression red register — 30/11/2026
TEST/NO-GO; NO GITHUB ACTIONS / LOCAL BUILD ONLY. A5 reported 52 files, 79 cases, 61 PASS/18 FAIL before and after; A8 independently read parsed Library logs: both contain exactly the following 18 identical not-ok lines and matching totals (zero skipped/cancelled/todo). A8 raw materialization denied, so no independent raw SHA-256 verification, no rerun and no claim of full checkout. A5 reported before log SHA256 d0b03eb9d046fc667a0165c7ddb6fc18ad0ddc77de6303335e2580ff3309680c and after 16e3de04d1c2be70902785d7a6d22aa4b38177bf240eaa5739eae696e4c34f08.
| Failing test / assertion | Responsible review / blocker |
|---|---|
| addon-frontend-css-extraction.test.mjs | Owner CSS contract, R7 |
| Chrome Add-on has independent user-selected theme, not system-driven | Owner theme contract |
| source metadata does not claim published signed APK/CRX or proven PDF.zip | Owner metadata contract |
| addon-auth-console-mst-v134.test.mjs | A4 |
| addon-console-signup-mst-v133.test.mjs | A4 |
| addon-persistent-login-unified-mst-v135.test.mjs | A4 |
| captcha-lazy-v130.test.mjs | Owner CAPTCHA contract |
| fastboot-coalescing-v145.test.mjs | A4 |
| gdt-scan-throughput.test.mjs | Owner request/backoff contract |
| nov-admin-mst-pdf.test.mjs | A4 |
| portal-username-fast-login-v136.test.mjs | Owner current route contract |
| pwa-install-v132.test.mjs | Owner install contract |
| recent-mst-fastboot-v144.test.mjs | A5 Web fix candidate; residual Add-on regex outside A5, owner scope/persistence decision |
| speed-cache-stream-worker.test.mjs | Owner platform storage/worker contract |
| surface-parity-v131.test.mjs | Owner current route/column contract |
| team-mst-password-mode-v122.test.mjs | Owner permission/SQL fixture contract |
| ui-v1120a.test.mjs | A4 |
| web-export-layout.test.mjs | Owner naming/archive contract |
Reviewers are proposed routing, not scope grant or permission to edit. Do not delete/relax assertions merely to pass. File-level failure names do not identify every internal assertion. Existing decision ledger remains pending owner approval.