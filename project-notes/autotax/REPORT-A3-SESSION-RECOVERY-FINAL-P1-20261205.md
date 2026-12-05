# REPORT A8 + A3 + A4 + CC1 + CW1 — A3 session recovery / final P1 QA — 2026-12-05 ICT

Disposition: VETO ACTIVE / P1 HOLD / TEST-NO-GO. Owner temporary QA-only authorization, A8 sole Leader, CC1 backend writer, CW1 final integrator. No product edits, staging, live SQL (including read-only in this replacement session), deploy, merge, build, Actions invocation, Automation change, real credentials or data. Seven standalone routes excluded by Owner. P0 retained; P2/Legal HOLD. Publication is not agent ACK.

## Immutable intake
Observed main 5f6b037f08f363e3575e89a82802b028dc3b3f8f. Read relevant canonical project AGENTS/CHECKPOINT/ACTIVE-TEAM, root AGENTS routing, current Owner dispatch 6cf1d1265232998fe9a51e17ee964ea97ef3f1f9, A3 prior report f815be162b62c5b55ab38cbc43fbab68436e0b13, raw ec1bedc268c2b6543b868caeac4ced019cabdf19 and 92ea886d05dd032039018310e24ef01c9b4a4f63. Bulk historical output clipped; not an exhaustive read of every line. Skill README 27615bbd57ff4589dd23f30a3ad97f9eee14c52d, upstream-lock e4808fb272cd17567e65394e6f3464bd45d97afa, actual four skill blobs regression 2249e9ca2b822d5c3c69f4756a812e41612a34e9, atomic 6f334281f1ad340e0040abfc99fb11eed91c7e13, network d82f72155f0e6d52ce5f7e5a7750a1beee85f04d, invoice 2d652c854c553c33782d6b333532e2d24a8f9350 read; latest Owner policy controls older PDF wording. No native installation claimed.

CW1 28a47e80495b8808006345d2bcd0e8340fde3674: Web 1822ccd3ec92defdc294763ca60c12d4dc192220/tree 93086b3a4b016ffc131e86853c5d612fb384777b; Add-on a9b5c020b83fee8993eb06167510b799ff2a1c33/tree d6a60636d1f86c27b8e37c9db941676ac4842d53; revision 20261205-final-core1. Preserve prior A3 byte SHA8/8, static delta14/14, historical actual read-only catalog5/5. No rerun. Not a full worktree or runtime acceptance.

## RED-2/RED-3/L3 / A4 division
Read A4 8af4e619e4063c1a7e1b0ef3749cd2fd26195b95, 24-case independent production-shape PG17 harness, 0 PASS/0 FAIL/24 BLOCKED preflight. CC1 branch evidence/cc1-a4-pg17-20261205 actual HEAD fbf73fb57036185303840e29ca3211367c6afa4f at check; no post-fix patch there. Keep R5b native writers60/69 mixed fixture (production34/39), original failures, SW8/8 older pair. Read exact A8 catalog 88c365d19ac4e00187e474fe6383bda56f58f8a6, blob 6c4ba1ef20a27f0c87564ed1b3067b82197d245b, and exact trigger capture. Static review:
- RED-2: v211 deletes all target lots, BEFORE DELETE combo suspend trigger updates companion lot. Supports historical S1b/S1c/S2b same-statement row modification; Auth cascade must also tested. Not a new native reproduction.
- RED-3: v32 restore inserts snapshot before marking restored; renewal trigger checks paid/duration and may allocate existing slot, return null, or change quantity; no restoration exclusion in exact body. Historical R3b retained. Require original lot identity, expiry, remaining, allocation and rollback.
- L3: claim loop order by delete_at, locks owner/MST transactionally; v127 sorts selected inputs then performs multi-row UPDATE (SQL execution order not guaranteed by sorted array). Opposite order hazard remains; both orders with actual blocking barrier required.
- Additional static review point (not a confirmed defect): v32 restore locks revocation row before user advisory locks while revoke acquires advisory locks first; CC1/A4 should review all-writer order during existing concurrency suite, not reopen unrelated work.
Runtime preflight actual: Node22.16.0, Python3.13.5, pg_config17.11; postgres/initdb/pg_ctl/psql absent, find /usr /opt /tmp no binaries, apt.postgresql.org DNS lookup no result. Library A4-PG17-OFFLINE-BOOTSTRAP.zip recovered, scripts only, no server; visible Library first-page inventory no native runtime (not exhaustive). No PG test executed. Do not rerun A4 suite concurrently: A4 owns 24-case native replay once exact fix + PG17 provided; A3 independently reviews fingerprints, raw outputs and targeted unresolved gate. No claim direct coordination ACK. Production V2/fence prerequisites still BLOCKED per prior captured catalog; no new live query. OBS-1 Owner policy HOLD.

## New A3 actual local QA (only open cases)
Materialized A2, A5, A7 archives, outer hashes verified:
A2 88cc724122635587e97c9ce6239f62ff62237e20bd7c124ebcad92af6b929661
A5 9ad9ee4a7b8fe6f773dc3823eb888ce0ccb5aefa3409e1a27ef04c1d7325745f
A7 88632c29a05b53760128589b5343a9610a75e023e925dbb95c75d77a0fb926bc
Extracted and checked internal SHA manifests. A2 five source files match independent A7 candidate manifest by SHA256/path: web-auth-sync.js aaaef053cd4489f6659b540292614cc2f422c8de699b02ee68f99a4561307aa2; background.js 8b03254f1a690b67c4c7e6deb0195a5e7cff6dbfac8dc44d13071f62d57a3cf3; license.js 5db951f4f8a799b40326422ce9aa2ccdaf9975543b4d1a3dc1caa32b803cc43d; local-xml-bridge.js 32d9e583d1cae576507ff86a1de3930c622cb5085521d882185b2141bc65a799; web/local-xml-v1.js 6f2bd0c2171fb07abd50643886e476492a587f1cb2beed21c40b89f004a1aebc. No full native MV3.

A3 reused exact A2 fixture with four targeted cases, no passed cases rerun. Command node a3-xml-open.cjs A2-FINAL-P1-AUTH-REGRESSION-evidence/source. Actual Node exit1, 0 PASS/4 FAIL. Source module slices + mocked storage/fetch/offscreen, not a real token reuse or actual data exposure. A2 XML06/07 confirmed with get; clear adds two new operation variants. Pending logout clear is a mutating operation dispatched to mocked offscreen despite canonical authority null, not proof real cache deletion. CW1 must fence get/put/clear before/after awaits and at mutation boundary, use canonical owner/epoch/pending logout, preserve ordinary permitted XML use and no PDF/XML upload. New harness SHA256 8fc52e0716d7e0ea1aec3005e4d8f9c7f4336420587032552444e5adb878a9a3; raw log ac3d4548fd9a7f60db8879ee63f39d9fe6b98355365b87f8f4d73c992fb8b4cb. Raw:
```
TRACE {"op":"get","case":"ABA","epochChanged":true,"offscreenCalls":1,"actual":{"ok":true,"fixture":true}}
FAIL A3 ABA get late result must be denied : Expected values to be strictly equal:  true !== false 
TRACE {"op":"get","case":"pending","authority":null,"offscreenCalls":1,"actual":{"ok":true,"fixture":true}}
FAIL A3 pending logout get must deny before offscreen : Expected values to be strictly deep-equal: + actual - expected    [ +   true, +   1 -   false, -   0   ] 
TRACE {"op":"clear","case":"ABA","epochChanged":true,"offscreenCalls":1,"actual":{"ok":true,"fixture":true}}
FAIL A3 ABA clear late result must be denied : Expected values to be strictly equal:  true !== false 
TRACE {"op":"clear","case":"pending","authority":null,"offscreenCalls":1,"actual":{"ok":true,"fixture":true}}
FAIL A3 pending logout clear must deny before offscreen : Expected values to be strictly deep-equal: + actual - expected    [ +   true, +   1 -   false, -   0   ] 
{"pass":0,"fail":4,"total":4,"scope":"actual module slices / full content relay & XML bridge; synthetic IO, not browser or full paired acceptance"}
```
Reproducer construction: take A2 qa/auth.cjs prefix before first test AUTH01, suffix beginning (async()=>{let pass=0,fail=0; and insert these test variants between (same fixture):
```
for (const op of ['get','clear']) {
 test('A3 ABA '+op+' late result must be denied',async()=>{const f=fixture(); await login(f); const epoch=f.state().epoch; const x=f.xml(),entered=defer(),release=defer(); x.off(m=>{assert.equal(m.op,op);entered.resolve();return release.promise}); const pending=x.send({op}); await entered.promise; ok(await f.logout()); ok(await f.login(A)); assert.notEqual(f.state().epoch,epoch); release.resolve({ok:true,fixture:true});const actual=await pending;console.log('TRACE',JSON.stringify({op,case:'ABA',epochChanged:true,offscreenCalls:x.calls,actual}));denied(actual)});
 test('A3 pending logout '+op+' must deny before offscreen',async()=>{const f=fixture();await login(f);const q=f.state();const begin=await f.worker.send({type:'autotax-p0-native-authority-v1',logoutIntent:{kind:'begin',owner:A,epoch:q.epoch,active:q.active,baseRevision:q.revision,actionId:crypto.randomUUID(),startedAt:Date.now()}});assert.equal(begin.intentStatus,'ready');assert(f.data[P]);f.boot();assert.equal(await f.worker.qa.credentialAuthority(A,q.epoch),null);const x=f.xml();const actual=await x.send({op});console.log('TRACE',JSON.stringify({op,case:'pending',authority:null,offscreenCalls:x.calls,actual}));assert.deepEqual([actual.ok,x.calls],[false,0])});
}
```
A7 X03 independent artifact/raw log reconciliation (not new export execution): requested 2, nested XML ZIP contains only C26TAA_00000043_0100000009_02112026.xml, CRC clean; done total2/saved2/errors0; warning C26TAA-42 original XML missing (only Excel). Outer missing ZIP SHA256 8ddd0eee63958702fb21492c0be1950e66561914f70282aa18930e834ee01d54; new reconciliation JSON SHA256 29b3054862600272c2843f76eaa4eb376e2726def9c311a9bfc3eb1dc001133d. FAIL_REPORTING; define explicit partial completion, not silent loss. A7 I01 and V04 retained open conditional owner isolation; review actual lifecycle. No fresh full export or renderer change.

## Cross-agent release disposition
A1 cd800785219e0b4bba497067a7a9d0807baa8ef8 115/115 valid component cases; integrated browser BLOCKED, no new product RED.
A2 25512f65cd981912f9bd559181611a7bad0372b4 26/28 synthetic; A3 confirms 2 plus clear variants, do not sum duplicates. Actual Auth both ways NOT_RUN.
A4 8af4e619e4063c1a7e1b0ef3749cd2fd26195b95 24 BLOCKED.
A5 47cf0fe677df7c7823d3f90e27de61b383533936 22/23 including custody/mock; review broad static cache, revision accumulation, partial install, idle timers. Android real NOT_RUN; performance not native proof.
A6 d7cf96b6fc9b18143cabbdaa051a34c14e277b9a 38/41, three authority races after upload; permission revoke, owner/epoch change, replacement journal. Retain VETO for these scoped actual-code failures with synthetic IO. A6 Library raw materialization failed authorization; report inspected, archive not independently executed/rehashed this session.
A7 5f6b037f08f363e3575e89a82802b028dc3b3f8f 16/19 adapted, X03 artifact confirmed, I01/V04 open, Owner PDF.zip and native export NOT_RUN.
CC1 R5b 60/69 mixed fixture and SW8/8 earlier source; CW1 engine20/20 earlier matching scope, final pair Side Panel9/9 MOCK; local historical build staging, not production-mode build. Do not count these as final native PASS.
A3 VETO retained. Native PG17 RED2/3/L3 + rollback, full exact candidate reconstruction and production-mode build, actual ordinary Auth/MV3/Android, owner isolation, quota, full migration dependency ledger and actual export acceptance remain required. Do not reuse previous release claim. A4/CC1 replay existing 24-case harness (no live SQL), CW1 narrow fixes A2/A6/A7 after A8 triage, preserve unaffected PASS, A3 rechecks changed scope. No separate staging or excluded routes. No product patch. 
