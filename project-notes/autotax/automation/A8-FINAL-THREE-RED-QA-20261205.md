# A8 — final three RED independent replay receipt
Status: HOLD / TEST-NO-GO. Owner requests continued acceptance. A8 actual independent execution of CW1's exact supplied harnesses and custody checks, not an A3 VETO disposition or independent new test implementation. Latest observed CW1 evidence 578d828e583c94ea52ef24e7b99b62fbfc7281eb, main eb3c60c82aa5cab6bf4be4bee5aa05330f0e9e1c. No newer agent acceptance ref observed in branch listing. CW1 sole writer, A3 VETO retained.

## Actual byte custody and scope
Downloaded 4 archives from private Drive into isolated local runtime and calculated SHA256:
- exact source fd58ffedd4e1fef75c54b28d61233cc4a71716203ac21e1e4e57bece7143c2b6 (22229082 bytes)
- QA/SQL d7317fdc4815410774a7179ac42ad94ef04257dc8c98faab22de4e416fe7a22f (175352)
- Web production 4963c7ceb702805357c8464d0e4dfae90edb90496b1f4e6e6e1aaa968d196591 (20528761)
- PG17 runtime 091ac832c9d71e6239ece076a8d03e8a222d713933ccbad87efc07d30260a157 (31731713).
4/4 match receipt. Reconstructed Git tree and original commit object from actual snapshot: Web 68d86e1617162dd001b8155c398f687cdfb4f334 / 9f1de8973d2d10192b3289b76d7b23347095e097; Add-on f071ed25827cc46ea8bad2317b271d837084a606 / edfd32ab0f699f83747a036e903feb5df88a3bfe. Packager five original blobs PASS; 348/348 built Web and 134/134 Add-on payload hashes PASS; local packager check 134 files MV3 1.3.0.28 ID mkiaplokedmdchiblhfgjgopbfnibhij PASS, no ZIP build in check mode. 17/17 SQL manifest entries PASS. SQL11 forward 2edf45752b4c2aa558182dd2467acea78b421f66d535af2e97029b73dafd51a5 and rollback 13f5337690740c371aa9fe000ea0c068d2e7e5219277487a6b2fa836d5c23215 verified. No fresh Web production build; verified delivered exact bytes.

## Actual test reruns
- Trial native PostgreSQL 17.12, nonroot private Unix socket, listen_addresses empty, synthetic production-shaped schema with captured exact routine bodies and modeled related dependencies: 12/12 PASS. F01,T01,T02,T03,T07,T04,T05,P01,P02,P03,T06,R01. Covers 7-day expiry, duplicate, entitlement/debit and replay, expired debit refusal, paid semantics/Combo/renewal/restore, ACL, malformed input, rollback and reforward. PG stopped after test. Not live DB. Raw result SHA256 9012fe89a71b065747b927712d98d60707e88997c22845baa6eb7437322b3228 matches writer JSON.
- L03 Node 22.16.0 actual source module slices with mock Chrome/storage/RPC: 9/9 L01-L09 PASS. Raw SHA256 5b489d2d2d8558bc9a1fd630f7d14e367d441685a08f2a32cfa0cebd4319f6b0 matches writer log. No installed MV3 runtime claim.
- Mixed Chromium: attempted exact supplied harness with available Playwright-core 1.57.0 beta and Chromium 144.0.7559.96 (different versions from CW1), nonroot and sandbox enabled, ordinary loopback. First page.goto blocked net::ERR_BLOCKED_BY_ADMINISTRATOR. 0/14 independent browser cases executed. Preserve BLOCKED, do not circumvent policy. Writer 14/14 on Chromium 156 remains author scope only. Need A1/A5/A3 independent actual transition replay in authorized runtime. No new product FAIL in executed tests.
- No need to repeat unaffected P0/P1 checks. A3 must inspect exact evidence, verify changed scope and retain veto pending clearance. A2/A4 review A8 replay and their prior reproducers, do not claim new agent ACK. Windows actual MV3 and Android/PWA remain distinct runtime gates; CC1 narrow contingency only if authorized CW1/Owner/QA runtime cannot cover. Historical Trial data plan separate Owner decision, no backfill.

## Evidence
Local QA evidence ZIP 14621 bytes, 9 entries CRC PASS, 8/8 manifest SHA256 verified. SHA256 6d884932489d0a980e404c7fb3334c5de89fbb86571d6163db3a8a9a2bdc6937. Conversation file file_000000001b20821199db49a02b4e29d1; not uploaded to Drive in this turn. Raw log hashes:
52e97cf5fe43f1e6ed3fb45a269f27e8242d5a17112173b92b7ba18a6d436b58 mixed-chromium-replay.log
dd07e9f5cd97f194040756a81bdedde48437110047ac490ddc257e3a523b3f37 packager.log
5b489d2d2d8558bc9a1fd630f7d14e367d441685a08f2a32cfa0cebd4319f6b0 profile-replay.log
6d68ff4d23d5d33a62f4b51e3fce97f52fbdfbda2406a3ad26a349557e03cec8 source-lock.log
880b2cc942561144406c86a8db562ecb549c8ad47ccbea5d4b03ae5c40872eac sql-hashes.log
9012fe89a71b065747b927712d98d60707e88997c22845baa6eb7437322b3228 trial-expiry-results.json
f5f35d9c4a5977297a070665d9f25a1a8a81d22354f8c116bf597fa5056c3606 trial-postgresql-raw.log
867eec4a620d2e180b3780321c1d6a035ec95b8ae853bb0746595edb00611899 trial-replay.log

PRODUCTION ONLY / NO STAGING / NO GITHUB ACTIONS / AUTOMATION OFF mandate / FREE ONLY. No product edit, new release ZIP, live SQL, merge, deploy, automation change or agent launch. Publish evidence on existing A8 non-main evidence branch to avoid main push CI triggers, no PR. A8 final packaging and Owner cutover approval not yet reached.