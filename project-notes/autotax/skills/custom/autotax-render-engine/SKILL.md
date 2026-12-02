---
name: autotax-render-engine
description: "Optimize AutoTax rendering, table updates, animation and layout responsiveness while preserving approved visual and business behavior."
---
# autotax-render-engine

## Procedure
- Inspect the actual approved candidate and existing renderer, CSS, event wiring, page size and animation contracts. Use the PE-02/05 roadmap and relevant A5/CW1 receipts; do not add a second renderer. A5 owns Web/Lite UI; CW1 only an isolated invoice prototype, A2 owns Add-on UI.
- Profile render, style, layout, paint and composite costs before changing code. Batch DOM reads and writes, coalesce visual updates using requestAnimationFrame, diff only changed visible rows; avoid rebuilding the whole data map, totals or filter on every flush. Retain 10/20/30 pagination, canonical identity, row selection and totals. PA1/PA2/PA3 selection remains benchmark-gated; only authorized results may appear.
- Prefer compositor-friendly transform/opacity when visually equivalent; avoid blanket will-change, extra GPU layers or removal of glass effects/hover/transitions. Trial content-visibility/containment only on isolated offscreen noninteractive regions; test focus, accessibility, sticky cells, popup clipping, print and scroll anchoring. Respect prefers-reduced-motion. Never delay visible logout or permission rejection.
- Measure interaction latency, frame intervals/dropped frames, layout/paint, DOM count and long tasks on the same workload/device, cold/warm. Target near display refresh rate (60 FPS on 60 Hz), not universal guarantee. Check calendar/theme, Settings, scroll, filter, select and keyboard/mobile/PWA. Return exact source/patch, traces, screenshots when supported, regression tests and rollback. If browser blocked, label real metrics NOT_RUN.

## Scope and evidence guard
Read current AGENTS.md, CHECKPOINT.md, ACTIVE-TEAM, PE roadmap and latest A8 dispatch. This is an extension of autotax-performance-engine, not a new runtime module, writer, session or approval. Use only the applicable techniques after feature detection and measurement. Preserve all accepted evidence, A3 VETO, exact source locks, PDF/Excel/XML, protected routes and user data. FREE ONLY / NO GITHUB ACTIONS / LOCAL BUILD ONLY in authorized isolated workspace / TEST-NO-GO. No live DB/API mutations, merge/deploy, packaging/signing or paid tools. REPORT A8 and SESSION RECOVERY with exact source, patch/log SHA256 and actual blockers.
