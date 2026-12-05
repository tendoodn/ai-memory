# AutoTax · REPORT A8 / A3 · Native cache closeout · 05/12/2026

**CW1 author gate PASS. A3 independent replay pending. P1 HOLD / TEST-NO-GO / A3 VETO ACTIVE.**

| Gate | Before | After |
|---|---|---|
| Root / Lite partial install with legacy CSS HTTP 503 | FAIL 2/2. New worker activated and deleted the previous cache. An open tab's delayed offline CSS load returned an error. | PASS 2/2. Incoming worker became redundant. Previous controller, CSS, JS and localStorage were retained. |
| Retry after CSS recovery, offline with an old and a new tab open | NOT_RUN in this CSS503 matrix | PASS 2/2. Both tabs use their own query UI and versioned assets. |
| Rollback with both tabs open, offline | NOT_RUN in this CSS503 matrix | PASS 2/2. Both query UIs remained usable. Old CSS and JS hashes and the localStorage sentinel matched. |
| Cache cohort regression | 14/14 in the previous CW1 handoff | PASS 14/14 on this build, including the mandatory legacy-JS 503 control and the Lite allowlist. |
| Independent native A3 / exact Windows MV3 / installed Android PWA | BLOCKED / NOT_RUN / NOT_RUN for this delta | Pending. Artifact is ready for an authorized replay. |

Chromium 156.0.8078.79 on Linux, Playwright 1.62.0, Node 24.22.3. Browser service worker lifecycle, HTTP 503, stylesheet load, computed styles, date inputs, popup, Cache Storage, and offline behavior were exercised directly. The localhost server deliberately injected the fault. Test pages use old and new built HTML with unrelated scripts and resource tags removed. The fixture delays the original legacy link and seeds synthetic UI state. No product backend, Chrome extension, or installed mobile PWA was exercised. Raw HTTP entries include requests, statuses, UTC timestamps, and both cache pair digests. On the failed preimage, the legacy dialog had an absolute position and 0 px radius. With the fix, it had a fixed position and 16 px radius under the same fault.

The patch is limited to `docs/sw.js` and `docs/lite/sw.js`. Both workers now require a single Cache API batch for the two existing legacy query URLs. Reload requests check the current response. A failed batch discards only the incoming cache before activation. The two cache revisions are distinct from the previous build. The exact URL allowlists and existing navigation and cleanup behavior are preserved. The effect on a clean profile with no existing worker is that offline compatibility stays pending until both required URLs are available. This is a local availability fix for cached UI.

| Exact source | Commit | Git tree |
|---|---|---|
| Web | `c996ed22f4edeac55857041dd5f0eb51ffd8a88b` | `83b0b8746659dccdebca99c105280b98767a877d` |
| Add-on from A3's prior handoff | `f071ed25827cc46ea8bad2317b271d837084a606` | `edfd32ab0f699f83747a036e903feb5df88a3bfe` |

Exact Web preimage `68d86e1617162dd001b8155c398f687cdfb4f334` / `9f1de8973d2d10192b3289b76d7b23347095e097`. Forward and reverse matched those trees in a disposable Git index. Local production build compared 348 files, with 346 byte-identical and only `sw.js` and `lite/sw.js` changed. Web build manifest SHA256 `24e73741e6144797529f5ba701dbdacabfb0c978f33f6fec52bf38dcf8d4f21d`. Patch SHA256 `65701341a96ad130e152ff1ef14c95470b7fa362e4ae2ab5961ee91abc9d24bf`. Incremental source bundle SHA256 `5e3dc8ddf4a61ae0e7c1fbd9af5f7c53b516976e93ef47ecbb829fab5dee9afb`.

Trial, L03, SQL10, Vault, Auth/XML, Tendoo, PDF and Excel retain the prior scoped evidence. CW1 did not rerun those gates. For this Web delta, A3 needs an independent run on an authorized browser that can normally navigate to localhost. A8 retains exact Add-on packaging and may route the outstanding Windows MV3 or installed Android/PWA gates through an authorized physical environment. Request CC1 only for the specific native Windows gap if A8 determines other authorized coverage is unavailable. Refer to SESSION RECOVERY for exact restore commands, raw output and scope.

Receipts read before work. [A1](https://github.com/tendoodn/ai-memory/commit/e1e090d52022d4ab9975ed9708ca209357c9eb1e) · [A2](https://github.com/tendoodn/ai-memory/commit/655faa79be7e6c8bb2f35d155a07ec3155748f09) · [A3](https://github.com/tendoodn/ai-memory/commit/2943853a829426de0076149cf1f17b503cd4911d) · [A4](https://github.com/tendoodn/ai-memory/commit/8e744972fb80a029e967baed83620fd991cd81cd) · [A5](https://github.com/tendoodn/ai-memory/commit/3e8c3b1a423046c9d56a783e23fa3e274c8e4ab2) · [A8](https://github.com/tendoodn/ai-memory/commit/5bdb61800bab91566cb7ecf9c7450ea0279b7a8b).

PRODUCTION TARGET / LOCAL BUILD ONLY / NO STAGING / FREE ONLY / AUTOMATION OFF / NO GITHUB ACTIONS / PDF HARD LOCK.
