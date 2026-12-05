# SESSION RECOVERY · Parallel CC1 support

Verify `SHA256SUMS` and keep `bffdf1c197517e5a380b780ec481d9fba4ecfae6` as the accepted intake for this lane. `TREES.tsv` records the Web proposal's exact preimage and result. Restore it through `CW1-issuer-cancel.bundle` or the incremental patch. The actual Add-on remains `408e9ef474043d51cfeddf3ecd3d5cfc8ccd9474`.

Unpack `qa-support.tar.gz` beside the restored Web worktree in `web`. Node 24 and Playwright with permitted Chromium 156 were used. Run `node --test qa/cancel.test.mjs` and `node qa/native-cancel.mjs`. The Chromium fixture intercepts every browser request. Pinned issuer dependency is Web's `@simplewebauthn/server@13.3.0`.

Reconstruct the reviewed r2 SQL and catalog fixtures from `269222ff9564fbdb0622ff176df5046123f6a755`. The expiry baseline is the 05 script from `66f65e5fc8a650023777d20ba6d35ef6dbc49f82`. PG17 and library configuration match `dd94c26edeac9b64383a7910a45d3dd6666f679f`. The runner creates an empty private Unix-socket cluster, checks socket-only transport, and deletes its disposable cluster at exit. Use a short workspace path for UNIX path length limits. For a new CC1 handoff:

```text
CW1_TARGET_SQL_SHA256='<forward hash> <stop hash> <re-forward hash>' python3 -u qa/run-lifecycle.py <pg-bin> <r2-bundle> <cc1-fixture-dir> <output> next <forward.sql> <operational-stop.sql> <re-forward.sql>
```

Use the fresh CC1 manifest hashes in the given order. The tester seeds synthetic genuine WebAuthn credentials through its local fixture. Before completion it checks preservation, lease expiry while queued and actual SQL cleanup. Existing six-operation controls are `baseline-control <05.sql>`. The one-line isolated reference is `expiry-reference <path-to-reference-05.sql>` after checking both hashes. Existing baseline logs maintain FAIL for the stale metadata observation. The controlled REVOKE/GRANT was a test oracle, never a rollout procedure.

For legal testing, prepare local `input/legal/{web,addon}` from the two exact CC1 rebased diffs using separate temporary Git indexes on the product pair. Copy Web's `docs/web/legal-checkout-v1.js`, Add-on's `legal-checkout-v1.js` and `setup.sql`, `core.sql`, `production-body-fixture.sql`, `production-rpc-snapshot.sql`, `checkout.sql` from the disposable overlay `reports/legal-consent-prototype/`. The paired helper copies compare byte-for-byte. Run `python3 -u qa/run-legal.py <pg-bin> <input/legal> <input/legal> <output>` with the existing PG17 libraries. The legal adapter uses a private fixture socket and intercepted synthetic transport. Rotate or activate no real settings.

Read the outstanding gate list in REPORT. Publish new receipts incrementally and target only their changed contracts.
