# Visualization Modalities, Evidence-First Tufte Polish & Low-Priority `Sculta-Web` Plan

**Status:** Active turnover specification *(Stage 1.5.4 provisionally closed; **Stage 2 `Sculta-2D` is Primary Next Track**, Stage 1.6 Tufte polish is optional follow-up)*  
**Purpose:** Capture canonical scope, data contracts, sequencing, and fresh-agent pickup boundaries for (1) optional Stage 1.6 Tufte polish in `Sculta-Doc` and `site/`, (2) suite-wide evidence-first visualization lints and `.sculta-meta.json` `figure_contract`, (3) expanded scientific and interactive web charting in Stage 3C `Sculta-Viz`, and (4) low-priority Stage 3E `Sculta-Web`.

> **Attribution Note:** References to Edward Tufte's books govern **analytical reasoning and visual integrity** (proportional scales, data-to-geometry fidelity, explicit context, *smallest effective difference*, non-dogmatic data-ink reduction, integrated words/numbers/pictures, and specific arrow semantics). Modern engineering prescriptions in this document—`.sculta-meta.json` schemas, `DiagnosticCode` strings, SVG `<title>`/`<desc>`, WAI-ARIA widgets, `tnum`, Unicode minus `−` checks, `.woff2` subsetting, `prefers-reduced-motion`, and dual-gate automated oracles—are **suite engineering rules**, not claims about Tufte's books.

---

## Executive Priority & Sequencing Contract

High-moat stages where frontier LLMs still fail severely (`Sculta-2D`, `Sculta-EDA`, `Sculta-Motion`, `Sculta-Stage`) keep top priority. Nothing in this plan delays Stage 2 or duplicates work across crates:

| Sequence | Stage / Slice | Status | Core Deliverable | Why Here |
| :---: | :--- | :---: | :--- | :--- |
| **Done** | **Docs Turnover (`08`)** | Done | Locked contracts across `docs/00`–`04`, `08`, `README.md`, and `AGENTS.md` | Preserves design decisions cleanly before Stage 2 begins; zero code risk |
| **Optional Now** | **Stage 1.6 (`Sculta-Doc` + `site/`)** | Planned / Optional | Fix `#bar-chart` integrity, add 4 pure-Typst Tufte micro-visuals to `@sculta/doc`, and apply targeted `site/` Tufte polish | Small, bounded polish on provisionally closed Stage 1.5.4 deliverables; zero new Rust dependencies |
| **Primary Next** | **Stage 2 (`Sculta-2D`)** | Ready to Start | `sculta-scene2d` + `sculta-route` + 5 domain packs; add lightweight arrow-semantics, exact inventory-parity, `rstar` repulsion, and grayscale/CVD hooks | Builds shared rendering, collision, and repulsion primitives consumed by Stage 3C |
| **Stage 3B** | **`Sculta-Motion`** | Planned | Shared deterministic `renderAt(t)` timeline + fixed-axis continuity + static small-multiples companion sheet | Keeps animated charts and videos synchronized from one time-to-scene contract |
| **Stage 3C** | **`Sculta-Viz` + `sculta-slice`** | Planned | Tier 1 Vega-Lite + Tier 2 scientific packs (`stat`, `field`, `multi`, `geo`) + Tufte lints + **dual static SVG/PDF & interactive web export** | Delivers rich scientific and interactive web charting *without* waiting for `Sculta-Web` |
| **Stage 3E** | **`Sculta-Web`** | Low Priority / Appendix | Thin `sculta-core` wrapper over pure-Rust HTML/CSS layout + strict 2-step anti-DSL-tax validation ladder | Reuses ~70% of shared infrastructure built organically by Stages 2–3D; never drags flagships |

---

## 1. Stage 1.6 — Optional Tufte Polish (`Sculta-Doc` & `site/`)

**Maturity:** Planned / Optional post-Stage 1.5 (does not block Stage 2).

### 1.1 Observed Gaps in `@sculta/doc` (`#bar-chart`)

Current `#bar-chart` in [`sculta-doc/stdlib/sculta-doc.typ`](../sculta-doc/stdlib/sculta-doc.typ) (lines 1308–1402 at committed `f366883`):

1. **Non-zero rendering of exact zero values:** Line 1358 computes `calc.max(0.02, calc.min(1.0, if "pct" in it { float(it.pct) } else { val / denom }))`, which draws a **2% non-zero bar** when `val == 0`.
   - *Fix:* Render exact `0` at `0%` width with an explicit zero tick/label; apply a tiny disclosed minimum visibility sliver *only* to strictly positive values (`val > 0`) whose scaled width falls below the hairline threshold.
2. **Unchecked manual `"pct"` override:** Supplying `"pct"` separately from `val / denom` allows geometry to disagree silently with printed labels.
   - *Fix:* Deprecate or reject unverified `"pct"` overrides; lint divergence outside lie-factor `[0.95, 1.05]` via `SCALE_INTEGRITY`.
3. **Missing analytical context & typographic polish:** Add optional structured slots (`unit`, `denominator`/`n`, `source`, `reference` line, `0 → max` extent rail), enable tabular numerals (`features: ("tnum": 1)`), normalize ASCII `-` to Unicode minus `−` (`U+2212`) on negative numeric labels, and offer an open top-ruled Tufte visual style alongside the existing card frame.

### 1.2 Four Pure-Typst Tufte Micro-Visual Primitives (`@sculta/doc`)

All four run purely in Typst with **zero new Rust dependencies** and remain directly lintable by the existing Frame-tree walker:

| Primitive | Analytical Task | Required Parameters & Guardrails |
| :--- | :--- | :--- |
| **`#dot-interval`** | Compare estimates with spread/uncertainty (e.g., p50/p95, means with CI) | Aligned horizontal dot + asymmetric whisker (`lo`, `hi`, `interval_label`, `n`, optional `ref_line`); never forces a bar when position encodes magnitude better than length |
| **`#sparkline`** | Compact history beside a metric or table row | Inline polyline with shaded reference band, start/end dots, min/max markers, `unit`, and `span`; embeddable inside `#metric` and `#table-clean`; refuses unlabelled free-floating miniatures |
| **`#slopegraph`** | Two-point before/after comparison (e.g., `v1.0 → v1.5` across providers) | Shared vertical axis + collision-checked direct end labels; flags overlapping endpoint labels through the Frame-tree linter |
| **`#small-multiples`** | Repeated comparisons across panels | Locks a shared scale domain across child charts by default; differing scales require `independent_scale: true` and emit a visible disclosure badge |

### 1.3 `#table-clean` & `#metric` Context Upgrades

- Default `tnum` (`features: ("tnum": 1)`) and right-aligned numeric columns in `#table-clean`.
- Inline sparkline and micro-bar column support inside `#table-clean` cells.
- Optional `denominator`, `source`, and `context` footer slots on `#metric` and `#bar-chart`.

### 1.4 Targeted `site/` Tufte Polish (Ready for Optional Stage 1.6 Follow-Up)

Optional follow-up on top of committed `site @ e27dcff`:

- Overlay spread indicators (p50–p95 range whiskers or per-provider dots) onto benchmark plates where bars currently show only means or medians.
- Add a compact `v1.0 → v1.5` slopegraph comparing provider pass rate, retry count, or blind visual quality across revisions.
- Disclose the `3px` minimum visibility sliver on ultra-fast bars (e.g., `5.42 ms` vs. `894.22 ms` in the Stage 1.5.4 systems baseline) directly in the plate axis note.
- Label `FIG 1` workflow arrows with explicit action verbs (`compile + lint`, `rollback on 1/3`, `write + sidecar`) instead of bare directional connectors.

---

## 2. Suite-Wide Evidence-First Tufte Contracts (`sculta-core` & Stages 2–3)

**Maturity:** Planned (contract locked here; code added across `sculta-core`, Stage 2, and Stage 3C).

### 2.1 Core Design Guardrail

- **Accuracy, context, and legibility outrank minimalism.** A printed label never excuses distorted geometry.
- **Smallest effective difference:** Visual distinctions (hairlines, ticks, reference bands, annotations) must remain subtle yet clearly perceptible at final delivery size—never operating at the threshold of visibility.
- **Non-dogmatic data-ink:** Remove distracting decoration and redundant scaffolding while keeping necessary axes, tick marks, reference lines, uncertainty intervals, and provenance notes.

### 2.2 Four New Canonical `DiagnosticCode`s (`sculta-core/crates/sculta-lint`)

| Code | Severity | Deterministic Conditions |
| :--- | :---: | :--- |
| **`SCALE_INTEGRITY`** | Error / Warning | Non-zero baseline on bar/area marks (error); non-zero bar width rendered for exact `0` (error); geometry-vs-data lie-factor check outside `[0.95, 1.05]` recomputed independently of printed labels (error); invalid log-domain values (`<= 0`, `NaN`, `inf`) rejected rather than silently dropped (error); area-encoding radius scaling check ($\propto \sqrt{v}$, error); dual-axis distortion warning; Web Mercator thematic-map area warning |
| **`EVIDENCE_COMPLETENESS`** | Warning / Error | Missing `units` on quantitative axes; missing `denominators`/`n` on rates or percentages; unnamed uncertainty definitions (must state SD, SE, 95% CI, IQR, etc.); silent linear interpolation across missing time intervals; unflagged differing scales inside `#small-multiples` / trellis panels; unconserved flow diagrams (`sum(in) != sum(out)` when `conserves: true`) |
| **`PERCEPTUAL_ENCODING`** | Error / Warning | Pairwise $\Delta E_{2000}$ distinctness under grayscale plus simulated protanopia, deuteranopia, and tritanopia (forbids color-only categorical encoding); continuous colormap luminance monotonicity check (flags rainbow/jet); *smallest effective difference* stroke/contrast floor at final placement size; ASCII `-` vs. Unicode minus `−` (`U+2212`) on negative numeric labels; missing `tnum` on numeric table columns |
| **`DATA_INK_HYGIENE`** | Warning | Non-dogmatic quality hints: decorative 3D/perspective on 2D quantitative data, clipped interval caps, redundant legends when collision-free direct end-labeling fits, heavy box/grid clutter obscuring data marks |

### 2.3 Optional `figure_contract` Block in `.sculta-meta.json` (`sculta-meta`)

Optional extension inside `schema_version: "1.0"` sidecars (backward-compatible; producers populate when emitting quantitative charts or analytical diagrams so provenance travels automatically into `Sculta-Doc`, `Sculta-Motion`, and `Sculta-Web`):

```json
{
  "figure_contract": {
    "units": "ms",
    "denominators": { "n_tasks": 20, "warm_runs_per_task": 5 },
    "scale_type": "linear_zero_base",
    "uncertainty_def": "p50_p95_empirical_quantiles",
    "missing_policy": "break_gap_and_flag",
    "source_data_sha256": "9f86d081...",
    "vector_layers": ["axes", "grid", "annotations", "intervals"],
    "raster_layers": [],
    "alt_text": "Dot-interval plot comparing warm median and p95 render latency across tools (n=20 tasks).",
    "qa_gates": {
      "data_geometry": "PASS",
      "visual": "PASS",
      "formats": "PASS"
    }
  }
}
```

Valid `qa_gates` values: `"PASS" | "FAIL" | "NOT_VERIFIED"` (never report `"PASS"` without opening/checking the rendered output).

### 2.4 Stage 2 (`Sculta-2D`) & Stage 3B (`Sculta-Motion`) Hooks

- **Stage 2 (`Sculta-2D` / `sculta-scene2d`):**
  - **Arrow-semantics linting:** Flag generic unlabeled connectors in `figure`/`arch` when causal/flow semantics are expected (*Links & Causal Arrows*: prefer specific action verbs; never emit decorative reciprocal arrows).
  - **Exact inventory parity:** Compare rendered node IDs and directed `(source_id, target_id)` edge pairs—not merely total node/edge counts—against the declared spec.
  - **Shared visualization helpers in `sculta-scene2d`:** Expose `rstar` point/beeswarm/callout repulsion (`ggrepel`-equivalent in `<5 ms`) and grayscale/CVD luminance simulation hooks for reuse by Stage 3C `Sculta-Viz`.
  - **Bounded `wire` pack:** Keep `wire` strictly low-fi structural wireframes; styled responsive web pages belong to low-priority Stage 3E `Sculta-Web`.
- **Stage 3B (`Sculta-Motion`):**
  - **Shared `renderAt(t)` contract:** Pure deterministic time-to-scene function shared with `Sculta-Viz` interactive web charts (identical geometry for the same `t` regardless of prior calls).
  - **Temporal integrity:** Lock comparable axes/units/ordering across time unless an explicit scale transition is labeled; sample abrupt transitions densely; break interpolation across missing observations; emit an automatic static small-multiples companion sheet for `prefers-reduced-motion` and print review.

---

## 3. Expanded `Sculta-Viz` Architecture (Stage 3C — Scientific Charting + Interactive Web)

**Maturity:** Planned / Notional (enters after Gate 2 delivers `sculta-scene2d` + `sculta-route`).

### 3.1 Language Strategy: Zero DSL Tax + Scientific Modality Packs

Keep **Tier 1 pretrained Vega-Lite JSON** for standard charts so agents pay zero new syntax cost. Layer **Tier 2 Scientific Modality Packs** for chart families where raw Vega-Lite becomes verbose or brittle—all lowering cleanly into `sculta-scene2d`'s typed 2D Semantic Scene IR:

| Pack | Scientific Chart Types | Deterministic Value-Add |
| :--- | :--- | :--- |
| **`stat`** *(Distributions & Inference)* | Raincloud (half-KDE + jittered raw points + median/IQR), beeswarm (`rstar`), ECDF & Kaplan-Meier (censored ticks + asymmetric CI bands), forest / dot-interval plots, Bland-Altman, Q-Q & residual decomposition, volcano / Manhattan | Preserves raw observations and tails instead of hiding subgroups behind averages; verifies asymmetric bounds; runs `rstar` label repulsion on dense top-hit callouts |
| **`field`** *(Continuous & Signal)* | Annotated clustered heatmaps + dendrograms (via `sculta-route`), contour / isoline maps, vector / quiver fields, log-log PSD & spectrograms (shared with `Sculta-Audio`) | Enforces perceptually uniform colormaps (Viridis / Cividis / Batlow / diverging), explicit missing/`NaN` hatching (never silent zero), valid log/symlog domain guards |
| **`multi`** *(Comparison & Flow)* | Aligned small multiples (trellis with locked shared scales), slopegraphs, contextual inline sparklines, alluvial / Sankey flows | Enforces shared scales across panels (or requires explicit `"Independent scale"` disclosure badge); verifies flow conservation (`sum(in) == sum(out)`) when declared |
| **`geo`** *(Cartography)* | Thematic choropleths, proportional symbol maps, cartograms | Enforces area-proportional symbols ($\propto \sqrt{v}$ radius), flags Web Mercator area distortion on thematic maps |

### 3.2 High-N Hybrid Vector/Raster Rendering

For dense scientific datasets (`10k–1M` points or continuous fields):

- Keep axes, ticks, reference lines, labels, and callout annotations **pure vector SVG**.
- Optionally rasterize only the interior data cloud or apply extremum-preserving decimation (M4 / LTTB).
- Disclose exact split in `.sculta-meta.json` `figure_contract.vector_layers` vs. `raster_layers` so downstream tools never mistake a raster cloud for vector geometry.

### 3.3 Dual-Target "One Source of Truth" Export (Static + Progressive-Enhancement Interactive Web)

From one verified spec + frozen data snapshot (`sculta-slice`), `Sculta-Viz` emits **both**:

1. **Static deliverable:** `.svg` / `.pdf` / `.png` + `.sculta-meta.json` (used directly by `Sculta-Doc`, print, and the no-JS / `prefers-reduced-motion` fallback).
2. **Standalone interactive web widget:** Embeds the **exact same static SVG** + accessible HTML `<table>` fallback + inline source JSON + `< 8 KB` zero-dependency ES module runtime—delivering interactive web charts *long before* `Sculta-Web` exists.

Five bounded, keyboard-accessible, deterministically linted interactions:

1. **Crosshair & exact data readout:** Hover or arrow-key focus displays exact value, `units`, `n`, and `[lo, hi]` interval from source data.
2. **Linked small-multiple & table brushing:** Selecting or focusing an entity highlights the matching series across sibling panels and companion tables.
3. **Evidence-preserving view toggles:** Linear ↔ log scale switch (explicitly relabeling axes and handling `<= 0`), raw-observation overlay toggle, cohort/provider filters, and deterministic sort order.
4. **Deterministic `renderAt(t)` time-scrubbing:** Shared with `Sculta-Motion`; elapsed-time playback, pause/resume/restart/scrub, fixed comparable axes, separate observation-time vs. playback-time labels, and automatic static small-multiples fallback under `prefers-reduced-motion`.
5. **Semantic pan/zoom + export:** Crisp rescaled axes/labels with `rstar` collision suppression, `Reset view`, and `Download CSV / SVG`.

### 3.4 Independent Dual-Gate Chart Oracle (`sculta-bench`)

- **Gate A — Numerical / Structural:** Recompute expected mark positions, totals, extrema, intervals, and missing-value flags independently from source CSV/JSON; assert against parsed SVG/PDF vector geometry (and exact node IDs + directed edge pairs for diagrams).
- **Gate B — Visual:** Rasterize at intended delivery size plus grayscale and simulated CVD views; check for clipped text, label overlaps, hidden zero-valued marks/endpoints, stroke/contrast survival, and (for interactive web widgets) Playwright exercise of keyboard/focus, brushing, toggles, `renderAt(t)`, and `prefers-reduced-motion`.

---

## 4. Low-Priority `Sculta-Web` Plan (Stage 3E / Optional Appendix)

**Maturity:** Low-priority / Notional appendix (parked behind Stage 3D so it never slows down flagship stages).

### 4.1 Barometer: Measured Requirements of `site/`

Auditing the current org website (`site/index.html`, `site/styles.css`, `site/app.js`, `scripts/sync_site_data.py` — ~4,846 LOC total, plus `DESIGN.md`) establishes the exact technical ceiling for a closed-world static site:

1. **Multi-plane styling & enforceable aesthetic laws:** Distinct surface polarities on the same page (`blueprint` `#0d2d53` with procedural `24px`/`96px` CSS drafting grids vs. `vellum` `#eef4f8`/`#f7fafc`), plane-aware focus/selection rings, `<= 2px` radius & zero-shadow allowlist ceilings, pseudo-element registration ticks, 3 self-hosted `.woff2` font faces with `unicode-range` subsetting and `tnum`, plus `@media (prefers-reduced-motion)` and `@media print`.
2. **Multi-breakpoint responsive reflow:** 5 explicit breakpoints (`1180px`, `960px`, `720px`, `640px`, `1440px` max shell), fluid `clamp()` gutters/sizing, nav reflow (`display: contents` + `order`), horizontal table scroll detection, and desktop/mobile SVG variant swaps.
3. **Finite-state client interactivity & WAI-ARIA:** All `app.js` interactions are closed-world and enumerable—6-state interactive SVG explorer with `aria-live` readout, 4-tab ARIA switcher with roving `tabindex` and arrow keys, master-detail Variant Binder (4 filters, 10-item vertical tablist, `Expand All`, `#variant=<id>` hash sync, cross-section roadmap jumps), native `<dialog>` lightbox, clipboard copy buttons, and scroll-edge inset indicator.
4. **Build-time data hydration without drift:** Ingest benchmark JSONs + Git submodule SHAs with fallback cascades (`v1.5 full` → `v1.5 canary` → `v1.0`) while keeping static pre-rendered HTML identical to `data/status.json`.
5. **Embedded figures, quantitative plates & specimens:** Interactive desktop/mobile diagrams, zero-based Tufte plates with paired accessible HTML tables, and `Sculta-Doc` PNG proof specimens with provenance.
6. **Multi-file static bundle output:** `index.html`, `styles.css`, `app.js`, `favicon.svg`, `fonts/*.woff2`, `assets/*`, `data/*.json`, `.nojekyll`, Open Graph `<meta>`, and font `<link rel="preload">` tags.

### 4.2 Explicit Scope Amputations

- No open-world SPAs, arbitrary imperative client JavaScript, runtime remote APIs, auth, or session state.
- No lossless import or round-tripping of arbitrary legacy human HTML/CSS websites.
- No interactive WYSIWYG canvas GUI.

### 4.3 Efficiency / Zero-Drag Reuse Rule

Parking `Sculta-Web` at Stage 3E lets Stages 2–3D build ~70% of its plumbing organically:

- **`Sculta-2D` (`sculta-scene2d` + `sculta-route`):** Text shaping, R-tree spatial checks, SVG/PNG rasterization, and diagram `semantic_anchors`.
- **`Sculta-Viz` / `Sculta-Img` / `Sculta-Doc`:** Interactive web charts, `figure_contract` sidecars, prepared media, and specimen proofs.
- **`Sculta-Stage` + `sculta-core` + `sculta-bench`:** Multi-viewport `Location` tagging (`viewport`, `ui_state`, `route`/`selector`), multi-viewport `sculta-proof` strips, zero-Rust `ingest` adapter protocol, and headless Playwright oracle.

When Stage 3E begins, wrap an **off-the-shelf pure-Rust HTML/CSS subset layout engine** (`blitz-dom`/`stylo` + `taffy` + `parley` + `tiny-skia`) rather than authoring a custom CSS engine.

### 4.4 Anti-DSL-Tax 2-Step Validation Ladder

Frontier LLMs already write expressive HTML/CSS well (Chrome HTML scored **4.39/5** blind visual quality in Gate 1 v1.0). Replacing HTML/CSS with a custom Tier 3 syntax risks a severe DSL tax. Validate incrementally:

| Step | Tier & Surface | What Is Added | Gate Criteria |
| :---: | :--- | :--- | :--- |
| **Step 1** | **Tier 1.5 — Zero New Authoring Syntax** | Standard HTML + CSS + small `sculta-web.json` (or `DESIGN.md` frontmatter) declaring `viewports` (`1440`/`960`/`390px`), `planes`, `policy` ceilings, and finite `states`. Pure-Rust multi-viewport layout + proof strip + multi-file bundle `.sculta-meta.json` + lints: `A11Y_VIOLATION`, `DESIGN_TOKEN_DRIFT`, `BROKEN_REF`, `BUNDLE_BUDGET`, stateful two-plane `CONTRAST`. Dogfoods `site/` directly as fixture #1. | High defect-detection parity with Playwright + `axe-core` oracle; `>= 20×` faster inner-loop proof than Playwright; zero drop in blind visual quality |
| **Step 2** *(gated on Step 1)* | **Tier 2 — Optional Additive Compile-Away HTML Custom Elements** | Only if Step 1 reveals recurring token/ARIA/sync pain: `<sc-tabs>`, `<sc-binder>`, `<sc-dialog>`, `<sc-copy-code>`, `<sc-diagram>`, `<sc-viz>`/`<sc-bar-plate>`, and `<sc-data>` compiling away to pre-rendered semantic HTML5 + scoped CSS + minimal vanilla ES `app.js` (zero fallback drift). | `>= 2.0×` completion-token reduction & measurable ARIA/state defect reduction relative to raw HTML/CSS, with no blind visual regression |

---

## 5. Fresh-Agent Pickup & Handoff Index

| Work Slice | Prerequisite Gate | Primary Files / Crates Touched | Independent Verification Oracle | Explicit Non-Goals |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 1.6** *(Optional Tufte Polish)* | Stage 1.5.4 closed — ready now, optional | `sculta-doc/stdlib/sculta-doc.typ`, `sculta-doc/src/lint.rs`, `sculta-bench/suites/`, optional `site/` follow-up | `sculta-bench/oracles/pdf_oracle.py` + exact zero/lie-factor assertions + delivery-size visual review | No new Rust crates/deps; no web layout engine |
| **Stage 2** *(Tufte & Viz Hooks inside `Sculta-2D`)* | Stage 1.5.4 provisionally closed — **PRIMARY NEXT TRACK**, ready to start | `sculta-core/crates/sculta-lint`, `sculta-scene2d`, `sculta-route`, `sculta-2d` (`figure`, `arch`, `wire`) | `Sculta-2D` SVG oracle (raster pixel overlap + exact node/edge ID inventory parity) | No styled responsive web pages in `wire`; no full charting engine |
| **Stage 3B** *(Shared Timeline Hooks inside `Sculta-Motion`)* | Gate 2 passed | `sculta-motion`, `sculta-core/crates/sculta-meta` (`figure_contract`) | Keyframe/transition oracle + static small-multiples companion check + `prefers-reduced-motion` | No multi-cam live footage NLE or 3D rigging |
| **Stage 3C** *(`Sculta-Viz` + `sculta-slice`)* | Gate 2 passed | `sculta-viz` (Tier 1 Vega-Lite + `stat`/`field`/`multi`/`geo` packs + dual static/web export), `sculta-slice`, `sculta-core/crates/sculta-lint` & `sculta-meta` | Dual-gate chart oracle (Gate A source-to-vector math; Gate B delivery-size/grayscale/CVD + Playwright interactive check) | No bespoke artistic infographics (`Sculta-2D`); no live BI dashboard server |
| **Stage 3E** *(`Sculta-Web` Step 1 → Step 2)* | Stages 2–3D complete (and Step 1 passed before Step 2) | `sculta-web` (`blitz`/`taffy` wrapper + optional `<sc-*>` compiler), `sculta-core` (`Location` viewport/state, multi-viewport proofs, bundle `.sculta-meta.json`), `sculta-bench/oracles/web_oracle.py` | Headless Playwright + `axe-core` multi-viewport/multi-state parity, zero-network, and console-clean check | No custom CSS engine; no SPAs/imperative JS/runtime APIs; no legacy HTML/CSS site round-tripping |
