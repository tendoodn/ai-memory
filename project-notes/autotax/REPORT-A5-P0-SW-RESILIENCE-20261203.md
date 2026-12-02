# REPORT A8 — A5 P0 SW resilience / support continuation
Manual owner/A8 support instruction; not a scheduled slot receipt. Observed AI Memory main 7d76881a8c7dc0fbf0b26a9cd13d4492f5933494; ACTIVE-TEAM blob 6c9eb6e15aa9d0b5c04017d6fb9e96138ad6eb5e explicitly assigns A8 physical Web562 recovery and A5 isolated exact-preimage SW delta. A3 independent QA, A2/CW1 auth contract. P0 ONLY.
Actual new work: retained the previous exact-preimage proposals, reproduced cache-access errors and corrected only fetch handlers in docs/sw.js and docs/lite/sw.js. CacheStorage.open and cache.match promise rejections previously blocked valid network requests; Lite rejected event.waitUntil on cache.put failure. Treat cache as optional public-static accelerator; retain exact URL allowlist, network-first fallback, existing cache version, install/activate/cleanup and navigation behavior. No auth/data changes, no additional deletion. Cache name unchanged from previous unreleased proposals; no intermediate deployment.
Full Web562 e321ca35378550a0cab27b96f6f7a2d3560ce47f NOT_RECONSTRUCTED; A8 owns recovery from pristine f0473aaef19787c88b167af04e640dd62af821f8 + exact DRAFT2 patch SHA256 00284de15c86a5b68ff597f9b555afbc624f35c83b1c4b12234dc78df58c2f13. Local Web596 verified clean HEAD tree d6297b129f4db37c7ef8119cb8dc558f1a4ecc01; no edits or substitution.
Exact diagnostic SW preimages mode100644: docs/sw.js bcca715637c71d35adffe791a72c2899b61ef162, docs/lite/sw.js bcddac5ab42f5d92caf06f40f535f8bddefc7686. Prior candidate blobs: root c138be4b42aac0bb1f36edf8650491b5792eca49, lite 7d575a154a2f0979e7f2c4c4000cfcab14c232ea. New blobs root 0b12ac87ed2a50c93e7cdc769c9d5388d2a5a435 SHA256 e9645a61b6a2e82d3f49eb26b6dcc6bcbda5ec79e1386f87081b79f34436db65; lite 640e869882186b800610410ef4cea4f8de59a935 SHA256 01f7c10909076073af63fa2733e9ad3930d95170131bc05abb12aa2ff422803a. Two files modified, zero deleted. Local scratch commits contain preimages only, not full product commits; final modifications uncommitted. git diff --check, reverse apply incremental/cumulative, forward apply cumulative in detached exact-preimage worktree, byte cmp and node --check all PASS.
New synthetic Node VM mock tests: Root before3/6 after6/6; Lite before2/6 after6/6. New suite 12/12 PASS, prior changed-file regression Root11/11 Lite8/8 PASS; total 31/31 mock assertions, not raw full regression or real Chrome. Reproducer checks rejected cache.open, match, put, offline cached/unavailable and unlisted URL bypass. Logs SHA256 root-before 4dea91b2410a23fd4e2c3591e7e4af7bd5b7b99f7e4e6e760d1bbc8a05aa2ba9, lite-before 5d2887f4c76c0aafb5ea2b8016c16fdb71ea475d47dad466d715a42162e15a90, both after 95b9d94f50cd3c9c69ec86d4f8811dacd1d011f7a228dcd0ed86b9291adc2cb4. Harness SHA256 60f7c89887715b97dcfbf8a45e1f2b3b42ceb5ae2c05d64ab09cae6e932c7611. Regression logs byte-identical to previous candidate logs. Incremental patch SHA256 58bc023f6e45f49ceed4511217fe1ded1af79b87de90fd98356687d1f5268986; cumulative patch SHA256 f44ec90852eeac57be35aac8c77ed0c0a155cd6d76862c9ca58f4499c492f6e8. Evidence archive /mnt/data/A5-P0-SW-resilience-evidence.tar.gz SHA256 80c81629667b216c77176206fe60e48c3028323860cc200ca9f76d07f8a88d7f; provided in chat, no Drive upload claimed. Apply cumulative once to exact original two SW preimages OR incremental once to prior two candidate blobs; never both. Verify output blobs and file mode.
Residual risks: strict exact URL allowlist can omit lazy assets; install allSettled + skipWaiting may activate an incomplete cache, existing obsolete-cache cleanup may affect old tabs. No lifecycle policy change until exact HTML/dependency graph and old/new/offline/rollback checks. A3 must independently verify actual Chrome or mark NOT_RUN. Raw full regression, actual Chrome, auth paired contract, memory/lag benchmarks and full build NOT_RUN. No product commit/deploy/accept, no release.
Support A8: exact full Web562 archive and integration policy for incomplete install/old tabs; A3: dependency graph and independent browser lifecycle QA including error-path tests; A2/CW1: compatible owner/epoch/login/logout/token/ACK/restart contract. Owner support NONE currently. A5 CONTINUE isolated SW lifecycle reproducer and propose minimal safe update only on verified inputs; do not wait idle or change shared scope. P1–P5 paused; preserve PDF/Excel/retirement/routes. TEST/NO-GO / NO GITHUB ACTIONS / LOCAL BUILD ONLY / FREE ONLY / A3 VETO.

## Incremental patch (exact prior candidate blobs only)
```diff
diff --git a/docs/lite/sw.js b/docs/lite/sw.js
index 7d575a154a2f0979e7f2c4c4000cfcab14c232ea..640e869882186b800610410ef4cea4f8de59a935 100644
--- a/docs/lite/sw.js
+++ b/docs/lite/sw.js
@@ -82,13 +82,13 @@ self.addEventListener('fetch',event=>{
  if(url.origin!==self.location.origin)return;
  if(!STATIC_URLS.has(url.href))return;
  event.respondWith((async()=>{
-  const cache=await caches.open(STATIC_CACHE);
-  const hit=await cache.match(req);
+  const cache=await caches.open(STATIC_CACHE).catch(()=>null);
+  const hit=await (cache?cache.match(req).catch(()=>null):null);
   if(hit&&url.searchParams.has('v'))return hit;
   // Network-first for scripts and styles: no stale CSS/JS on an online PWA.
   // Previously cache-first returned an old file even after a successful deploy.
   const fresh=await fetch(req,{cache:'no-cache'}).then(res=>{
-   if(res.ok)event.waitUntil(cache.put(req,res.clone()));
+   if(res.ok&&cache)event.waitUntil(cache.put(req,res.clone()).catch(()=>{}));
    return res;
   }).catch(()=>null);
   return fresh?.ok?fresh:(hit||fresh||Response.error());
diff --git a/docs/sw.js b/docs/sw.js
index c138be4b42aac0bb1f36edf8650491b5792eca49..0b12ac87ed2a50c93e7cdc769c9d5388d2a5a435 100644
--- a/docs/sw.js
+++ b/docs/sw.js
@@ -9,5 +9,5 @@ self.addEventListener('fetch',event=>{
  const url=new URL(req.url);if(url.origin!==self.location.origin)return;
  if(req.mode==='navigate'){event.respondWith(fetch(req,{cache:'no-store'}).catch(offlinePage));return}
  if(!STATIC_URLS.has(url.href))return;
- event.respondWith((async()=>{const cache=await caches.open(CACHE);const hit=await cache.match(req);if(hit&&url.searchParams.has('v'))return hit;try{const fresh=await fetch(req,{cache:'no-cache'});if(fresh.ok)event.waitUntil(cache.put(req,fresh.clone()).catch(()=>{}));return fresh.ok?fresh:(hit||fresh)}catch{return hit||Response.error()}})());
+ event.respondWith((async()=>{const cache=await caches.open(CACHE).catch(()=>null);const hit=await (cache?cache.match(req).catch(()=>null):null);if(hit&&url.searchParams.has('v'))return hit;try{const fresh=await fetch(req,{cache:'no-cache'});if(fresh.ok&&cache)event.waitUntil(cache.put(req,fresh.clone()).catch(()=>{}));return fresh.ok?fresh:(hit||fresh)}catch{return hit||Response.error()}})());
 });
```
