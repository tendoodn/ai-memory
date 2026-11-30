# A3 FINAL SAFETY DISPOSITION — TEST/NO-GO
## Decision
A8 disposition b33be28a8a91d61eb73a11c835b79c521150a05a read. Frozen candidate unchanged: tax 711 paths tree 5a9b9305dcb3f5817b2f2c9a2871c197103dcff9; Web562 tree e321ca35378550a0cab27b96f6f7a2d3560ce47f. Recovered exact pristine trees and three locked patches (same hashes as QA lock); final trees verified before/after, git diff worktree clean relative to index. Current product heads remain tax81e775b03172e8a09bf5ca0b85ab60339a2a728d and hddv bcce8d96230339c79bdb331b2159a11cdb21eea6. Node v24.22.3 scratch, network deny-all for execution. No product edit/merge/deploy/ZIP/API/DB/CHECKPOINT/CI. Original52 unchanged raw57/79,22 FAIL; A8's approved four dispositions retained; no rerun. Real Chrome NOT_RUN.
## Confirmed actual-source defect — legacy preactivation restart
Unchanged original gate rerun with name filter: 0/1, expected fake-access actual late. Independent new fixture executes actual old bundled docs/auth-extension-bridge.js TOKEN_REFRESHED producer, actual new official/web-auth-sync.js push branch, actual new official/background.js worker via native harness (mock SDK/transport/Chrome, no live credentials). Actual old producer generates delayed refresh at now-50 and same-current-token observation now-10; legacy durable AUTH_SYNC at now-100. Deliver observation first, no writes, then delayed frame. Without restart staleObservation rejects delayed frame and genuinely fresh subsequent refresh accepted: PASS. With restart while no P0_AUTHORITY, observation lost, actual ack {ok:true,applied:true}, actual late token, 1 write: FAIL. After actual native explicit login activates v1 and restart, same delayed legacy refresh returns upgrade_required, keeps fake-access, zero writes: PASS. New fixture 2/3. This is a reproducible supported legacy input path, not just retired MST assertion; delayed message ordering simulated, not proof of incident in real Chrome, no demonstrated cross-owner takeover. Root: background.js authObserved Map line406, commitAuthState lines510–580: identical token updates per source/explicit intent watermark in RAM only, compares durableAt and observation before write. Restart loses watermark. 
A8 scope request: A2 official/background.js only narrow legacy preactivation durable observation and migration handling, targeted tests/p0. Preserve no auth/session republish for same-token observation; bind non-secret ordering metadata to exact persisted auth identity/session generation/owner, source class and explicit intent, atomic/readback, invalidate on real session change/logout/activation, bounded storage. Do not relax explicit owner/epoch/fence checks; no blind promotion to canonical, no token duplication or raw secrets in metadata. Alternative refuse all legacy mutations only if owner explicitly changes compatibility contract; not authorized. A2 implement only after A8/Owner scope approval; A5 changes only if actual producer evidence requires approval. Acceptance original gate + actual producer 3/3 + same-source fresh refresh/control, legacy valid relogin and canonical safety, no peer MST mirror. 
## New supplementary results
native-safety initial 4/5: double lost logout ACK exact envelope + one durable signed-out write and peer warning PASS; double transport failure + auth rotation + explicit retry PASS; two real auth CAS conflicts then bounded retry PASS; initial authority read failure no logout send + actual retry button PASS; delayed old logout ACK cleanup case failed precondition (B panel instantiated before logout, not yet reconciled) actual owner undefined, not evidence of credential removal. Separate cleanup-context fixture changes only timing/new panel construction after confirmed canonical logout and flush: legitimate B login then late old ACK, old remembered login remove count0, B preserved PASS1/1. Preserve raw initial failure. 
Current Web ACK supplement 5/5: unknown action ID and malformed authority cannot settle pending actual refresh/advance mirror; identical retry then valid ACK stops; reload stale legacy/stale canonical blocked until correct handshake; unknown bootstrap bounded legacy seed; passive signed_out doesn't log Web out; late setSession cannot clear explicit logout fence (advance simulated scheduler before reading action). Payment supplement 4/4 exactly four original failing R2 assertions, only fixture supplied refresh_token and current valid correlated canonical logout context/true confirmation (not an actual worker round trip); no late QR or zero-value popup, resource cleanup. Raw R2 31/35 retained. Actual customer18 and producer9/bridge6 already separately PASS authoritative path. No summing overlapping suites.
## Assertion-by-assertion disposition register
Legend: O = exact retired requirement (raw FAIL retained, equivalent current behavior cited); E = relevant actual-code VM evidence PASS for current invariant, not a rerun of old assertion; P = partial equivalent evidence, residual NOT_RUN; F = actual defect reproduced; N = NOT_RUN. References C=prior core/safety35.log subtest ordinal; J=prior producer.log; P3=prior phase3.log; W=prior Web mst.log; B=prior Web bridge.log; L=prior Web customer.log; H=prior hydration.log; N1=prior native1.log; O52=raw original52; D=prior diagnostics.tar.gz; new=N logout focused archive, R cleanup/payment/web-ack archive, T ordering archive. All prior artifacts in patches/A3-single-account-acceptance @ad963d7ef611e2f5b6cf5553b5b38a31395a6828. Exact old raw logs in legacy.tar.gz. 
### Original52 (A8 already approved four classifications)
|Assertion|Disposition / evidence|
|---|---|
|addon-independent-mst-excel line12 expected remembered-or-synchronizedMst|O; C22–28/W1–7 no peer fallback/authorized remember, source native-auth profiles requested only remembered.|
|native-auth-account-switch line73 pending Web import|E D/account-switch-context original assertions preserved, owner/epoch/rights and matching MST mock supplied.|
|native-auth-async-guards userSession line201|E D/async-guards-context stale CAPTCHA/ABA assertions PASS, actual owner context seeded.|
|admin-ux-mst-consent line75 missing authorizedSelection|E D/consent-context 12 original mocked grant/deny/share/stale/failed cases PASS actual helpers included.|
|fastboot-coalescing-v145 historical changed first assertion fingerprint|P source now includes context and rights; C22–28, W2/5/7 and D async guard behavior support rights/owner safety, actual fastboot throughput/coalescing performance NOT_RUN; retain old RED.|
|recent-mst-fastboot-v144 historical changed first assertion atomic storage|E C23–27 W1–6 and prior old-mst22/22 validate immediate remember, no unauthorized restore; throughput NOT_RUN.|
Other 16 historical identities/signatures unchanged. No reclassification of raw totals.
### auth-idempotence (13/15)
|Old case|Disposition|
|---|---|
|9 implicit switch blocked, explicit direct switch allowed|O direct switch now refused; J4–6 C29–32 actual common-owner conflict. Confirm logout then B C30.|
|14 same MST later no-op, changed MST writes|O shared selected-MST writes removed, C33 and W1–7.|
### auth-revision-contract (4/11)
|Old case|Disposition|
|---|---|
|1 same MST permits one retry, duplicate silent|O selection-triggered credential retry removed; P3-3 explicit credential-only retry/dedup E.|
|2 new selection may retry, legacy/echo never retry|O selection as shared credential permit removed; C33 P3-3.|
|3 passive echo neither changes MST nor fences genuine selection|O cross-surface selection; C33/W2/7; real authorized selection local C23.|
|7 passive no-op cannot veto explicit login/logout|O direct B while A active expectation; C29–35/J2/4/5/9; supported preactivation same-source ordering F separate #10.|
|8 same MST late revision rejected next newer choice accepted|O mirror revision; C23–27 C33/W.|
|9 stale observation cannot cross account switch|O old direct switch+MST revision path; E C11/12/31/33 + D account-switch.|
|10 auth observed ordering survives worker restart|F original and actual producer preactivation T.|
|11 MST observed ordering survives worker restart (raw PASS)|O retired sync path, not proof old contract fixed, historical RED preserved.|
### durable-revision (4/16)
|Old case|Disposition|
|---|---|
|3 MST restart metadata-only action and stale revision|O C33, local persistence C23–27 W1–7.|
|4 two-tab CAS winner, conflict no restamp|O shared MST CAS; E C9 auth CAS + restart, J6 concurrent staged login.|
|5 actionId changed payload conflict, duplicate no writes|E C10 exact auth replay/altered token.|
|6 epoch rotates login/logout/switch/ABA|E C11 legitimate logout before B/A, native2 old held refresh ABA prior PASS.|
|7 invalid owner/stale logout/invalid origin/forged sender/echo|E C12, C2/C5–8 credential sender/rights; old selection-specific expectation O.|
|8 passive echo and legacy mutation cannot downgrade canonical|E C13/C34, T activated, R reload; preactivation F separately.|
|9 bounded replay ledger/no duplication|E C14 (32 entries and restart).|
|10 torn canonical fails closed|E C15.|
|11 credential epoch/revision/coalescing/retry/suppression|O selection revision permit; E C1–8 P3-1/2/3 new explicit credential path.|
|13 dispatch replay after restart rejected/new explicit selection retries|O old action-bound selection permit; P3-3 retry/coalesce, C14 auth restart, C3/C6 stale epoch guard. Same-epoch credential-only replay across restart NOT_RUN; not claim equivalent persistent credential dedup.|
|14 actual relay envelope ACK, metadata-only update no republish|O retired MST metadata; E J1/8/9 actual relay correlated auth, P3-2/3 credential epoch and no auth/MST writes.|
|15 current native legacy explicit logout works|O canonical v1 unversioned mutation deliberately blocked C13/C34; actual native canonical logout J2/P3-4. Preactivation legacy compatibility O52 auth fence PASS.|
Other raw passed cases include old epoch credential rejection and native stale same-owner refresh; retained unchanged. 
### logout-corrective (2/12)
|Old case|Disposition|
|---|---|
|1 same-epoch Web MST conflict early|O old MST action; E C18 real Web token rotation/restart early.|
|2 same-epoch Web MST conflict late|O; E C19 late.|
|4 cannot rebase onto other owner|O previous direct B transition; E C21/C35 legitimate shared logout then B, R cleanup.|
|5 double lost ACK after durable logout|E N1 exact envelope/no second write; peer warning correct P3-4, no false global claim.|
|6 double transport failure, retry|E N2 actual Web refresh rotation, no pending-view reopen, explicit retry.|
|7 two consecutive conflicts|E N3 real auth CAS twice, bounded retry then explicit completion.|
|8 legacy explicit login after activation|E C13/C34: account_conflict or upgrade_required both fail closed, no writes; T stale same-owner refresh activated.|
|10 failed initial authority read and retry click|E N4 actual button and no premature logout, peer warning.|
|11 superseded logout cannot clear remembered credentials|E R cleanup1/1 legitimate new owner after confirmed canonical logout; N5 initial fixture precondition FAIL retained.|
|12 bundled legacy preactivation relogin, activated downgrade|E original fence7/7 + C34 activated rejection and T activated stale; old exact combined explicit-login branch raw FAIL retained due expected status, not proof all legacy ordering safe; T preactivation F.|
### logout-persistence (6/8)
|Old case|Disposition|
|---|---|
|2 pending same epoch across restart/intervening MST|O MST revision; E C20 pending restart and two real auth revisions + N2/3; prior original persistence #1 exact retry envelope PASS.|
|4 B login invalidates pending|O B cannot login while A pending; E C21/C35, R cleanup after legitimate logout; no blind rebase.|
### Native verify-aba (9/11)
|Old case|Disposition|
|---|---|
|CAS conflict after Web MST, no restamp|O MST shared CAS; E C16 actual auth rotation.|
|early migration epoch change cancels pending native result|E C17 early authoritative Web login; no old native refresh send.|
### Old joint (1/11)
|Old case|Disposition|
|---|---|
|unknown bootstrap two lost sends then user selection activates|O selection activation; E R bootstrap and J1/J8 auth activation/ACK.|
|picker canonical revision same MST retry|O shared revision, C23/P3-3.|
|success suppression and genuine reselect watermark|O selection permit, P3-3 credential-only.|
|in-flight retry across tabs coalesces|P P3-3 explicit credential coalescing mock; real cross-tab Chrome NOT_RUN.|
|two actual pickers CAS|O shared selection CAS, J6/C9 auth; C23/W1 independent choices.|
|lost ACK replay/restart no write/read|E J8 exact auth retry, C9/10/14 restart; selection credential permit O, same-epoch credential-only restart gap noted durable13.|
|credential save start epoch no selection revision|E P3-1/2/3, W8/9.|
|delayed credential-save event before relogin|E C3/C6/P3-2 W9; exact old selected-event producer retired.|
|logout/same owner relogin rotates epoch old selection after restart|E C11/C33, P3-2.|
|TOKEN_REFRESHED capture, passive echo no extra revision|P prior native2 and C16/17; Web refresh ACK R; exact Web queued callback racing staged relogin NOT_RUN separately, do not waive.|
### Old protocol (5 PASS/7 FAIL then abort)
|Old case|Disposition|
|---|---|
|2 explicit selection CAS/passive no action|O C33/W1–3.|
|3 dropped ACK exact replay once|E R auth refresh exact envelope and N1 logout; J8 lost login ACK.|
|4 conflict ACK never restamps, canonical MST wins|O shared MST; E C9/16, N3.|
|5 applied ACK then new MST fresh action|O shared action; C23/W1.|
|6 unknown ACK cannot modify/settle|E R actual auth refresh, unknown action id ignored.|
|7 malformed ACK cannot settle|E R actual auth refresh malformed then valid ACK.|
|10 newer epoch may switch directly|O direct B switch prohibited; J4–6/C11/C29–32.|
|13 queued old token callback after explicit relogin (old run NOT_RUN)|P staged J1/J2, C16/17 native and prior ABA; exact queued Web callback across staged same-owner login NOT_RUN.|
|14 mirror reload rejects old legacy/no mutation before matching handshake (old NOT_RUN)|E R reload stale legacy+canonical then valid auth refresh base12.|
|15 canonical MST waits vault readiness (old NOT_RUN)|O cross-surface selection; W4/5 rights/restore.|
|16 late old pending MST discarded owner change (old NOT_RUN)|O retired peer selection; W6/C26/27.|
|17 explicit account change invalidates pending selection retry (old NOT_RUN)|O shared selection action; J4–6 and C11.|
|18 legacy frame after capability stops retries/no downgrade (old NOT_RUN)|P activated T rejects mutation, R reload; exact active pending Web refresh plus legacy frame retry timing NOT_RUN.|
|19 unknown canonical bootstrap bounded safe seed (old NOT_RUN)|E R exact assertion PASS.|
|20 passive signed_out no explicit logout (old NOT_RUN)|E R exact assertion PASS.|
|21 late setSession completion cannot clear fence (old NOT_RUN)|E R exact assertion PASS with scheduler advance.|
Old protocol case1/8/9/11/12 raw PASS retained. 
### A5 R2 (31/35)
|Old case|Disposition|
|---|---|
|payment explicit logout close path|E R payment1, valid ACK fixture + original assertion.|
|buy logout while purchase-mode RPC pending|E R payment2 original assertion.|
|zero-cost explicit logout during refresh|E R payment3 original assertion.|
|zero-cost explicit logout after popup|E R payment4 original assertion.|
All 4 valid ACK fixture adaptations 4/4; raw31/35 retained, no live payment. 
## Evidence and SHA256 verified
New artifacts directory patches/A3-final-safety-disposition. ordering.tar.gz @d6c63a04664345e18c46c9dbf73e6ee1aa269564 SHA256 9a8e4e746cbc5e2998a700d6b3afbfe123581903ae1cd5f66f8a510890f353df. focused.tar.gz @9a3580715be3ce44783cd44e769ca2b6f07c18ef SHA256 e5a5d3c8c62632886bd9ce51299ec069aee6dc69c771233376c55a2bd33df6f0. remaining.tar.gz @9c28c7e1626062e37c08ac419b5b4acbfe9d5a04 SHA256 07746cb7ffbb7e3dddca4240f2efb31c7bc356497c13930f288b7367fb8dbdb8. Each archive committed, raw remote downloaded before subsequent test stage, exact cmp plus all inner SHA256SUMS checked, logs/fixtures/commands/exits saved. source.log @2100a153fd97b57ea7311555e8f34ee45fb61495 SHA256 b54c2929f43510b23e220fe5d6b7c4916bc86b00ac54dbd090158c5260bb2026 Git blob5de1268a7dc8da9712db5f925b5b5e6f99fec3d2; verified Git blob after readback. Source log includes exact patch checks and prior archive inner manifests. Pinned prior baseline, candidate and package input remain intact; no new ZIP. Source log wasn't committed until after focused test work (source lock independently checked before tests); all new test archive full byte readbacks before next stage. 
## Final packaging decision and recovery
NO-GO normal TEST ZIP: real legacy preactivation auth ordering failure, plus residual P/NOT_RUN gates and matched Chrome acceptance. Only a separately approved diagnostic ZIP could be considered, not this task. Package input unchanged 132 official files, manifest1.3.0.28/1.3.0.4.18, ID mkiaplokedmdchiblhfgjgopbfnibhij, original manifest preserved; prior package-input archive SHA256 2f46cfbe8550b7173f44f7dc0a05474940490cf3e055b64891658732465852a4. Owner matched real Chrome still NOT_RUN. A8 coordinate narrow A2 scope approval; no product edit by A3. When approved repair lands, lock exact new patch and tree, rerun only affected gates + final regression comparison since source changed. Preserve original raw57/79 and all prior evidence. Recovery prompt: read this receipt and A8 disposition, verify pinned trees/patches and exact new artifact links; do not replay unchanged 52 tests; revalidate legacy actual producer before/after v1 and remaining uncovered safety conditions, no CI/deploy/merge/package/API/DB/CHECKPOINT. TEST/NO-GO.
