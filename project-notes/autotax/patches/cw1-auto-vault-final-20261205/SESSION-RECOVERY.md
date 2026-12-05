# SESSION RECOVERY · CW1 Auto Vault Unlock

Resume using parent pair from AI Memory `234874143005bf433dffa050c8f388574dd80e9b`. Read `TREES.tsv`, run `sha256sum -c SHA256SUMS` in the evidence directory, then choose one reconstruction method per repo.

- In each repository that already has the parent commit, verify and fetch its increment bundle. Web ref is `refs/heads/cw1/final-auto-vault-web`. Add-on ref is `refs/heads/cw1/final-auto-vault-addon`.
- Alternatively apply the corresponding patch to a clean worktree at its parent. Confirm the exact result with `git write-tree` after staging. Both methods were checked against the listed trees.

Extract `qa-evidence.tar.gz` next to the `web` and `addon` worktrees. Re-run only affected checks.

- Install the pinned issuer dependencies locally if needed with `npm ci --ignore-scripts` in `web/cloudflare/vault-key-service`. The verification used previously available offline dependencies.
- Run `node --test qa/transport.test.cjs` and `node qa/browser-recovery.mjs` from the parent directory. Browser check uses the installed Chromium and Playwright, with all browser requests intercepted as a fixture. Set `CW1_CHROMIUM` to an authorized installed binary if the default path differs. Managed policies remain in force.
- Run `node --test cloudflare/vault-key-service/test/*.test.mjs` and `node cloudflare/pages/build.mjs --mode=production` in `web` for local verification. Use the approved parent packager in `--mode check` only.
- For source rollback, restore both listed parent trees and their previous Root/Lite asset namespaces. Keep encrypted client records and existing recovery envelopes. CC1 owns target SQL rollback and retention of valid KEK versions. A8 release approval is a separate gate.

Keep the approved 167/167 and 75/75 historical reports, prior RED/VETO, and tests for the exact new pair separate. No merge, deployment, live SQL, GitHub Actions or release ZIP is authorized by this handoff.
