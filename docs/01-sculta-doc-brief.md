# Stage 1 Brief: `Sculta-Doc` (Quick Win — Decks, Technical Briefs & Posters)

- **Stage:** Stage 1 (Quick Win — validates `sculta` methodology outside 3D CAD and builds `sculta-core`)
- **Role:** Greenfield replacement for `python-pptx`, LaTeX boilerplate, Marp, and headless-Chromium HTML→PDF
- **Language Strategy:** **Tier 2** — Embeds pure-Rust **Typst** directly + compact `@sculta/doc` semantic stdlib
- **Timeline Estimate:** 2–4 weeks to v1.0 + Gate 1 benchmark report

---

## 1. Mission & Explicit Scope Amputations

Coding and research agents routinely burn 10+ turns and tens of thousands of tokens generating slide decks or technical reports whose text overflows cards, titles collide with charts, margins clip, and contrast fails—because `python-pptx` cannot inspect rendered geometry and headless Chrome costs seconds per edit. `Sculta-Doc` gives agents a pure-Rust, sub-30 ms authoring and verification loop where layout, overflow, collision, and WCAG contrast bugs are caught deterministically before the agent ever inspects pixels.

**Explicitly Amputated in v1.0 (Do Not Build):**
- Lossless round-trip import/editing of existing `.pptx`, `.docx`, or `.indd` templates inside the `sculta-doc` binary/MCP (code is source of truth; use the companion [`sculta-doc-migrate` skill](../sculta-doc/skills/sculta-doc-migrate/SKILL.md) for agentic requirements interviews + re-authoring into native `@sculta/doc:0.1.0`, or clean-room office tools for legacy files).
- Bespoke editorial magazine art direction or arbitrary asymmetric freeform canvas painting.
- Per-element timeline animations, speaker video sync, or slide transitions (those belong to `Sculta-Motion`).
- Full web CSS flexbox/grid parity (Typst layout semantics are the layout engine).
- Network package fetching (`@preview/*` packages remain disabled in closed-world mode).

---

## 2. Language Strategy: Zero DSL Tax (`Typst` + `@sculta/doc:0.1.0`)

LLMs already write clean Typst out of the box. Inventing a new document markup language would waste pretraining coverage. Instead, `Sculta-Doc` embeds the `typst` (`0.15.1`) compiler directly and virtually serves `@sculta/doc:0.1.0`, a compact semantic stdlib that encodes layout containers with metadata tags the Frame-tree linter can read cleanly:

```typst
#import "@sculta/doc:0.1.0": *

#doc-setup(
  format: "deck-16x9",
  theme: "slate-light",
  min_font: 11pt,
  version: "0.1.0",
  status: "draft",
)[
  #slide(title: "Gate 1 Latency & Token Reduction", kicker: "Benchmarks")[
    #cols(gutter: 18pt, widths: (55%, 45%))[
      #figure-ref("assets/latency_chart.svg", caption: "Warm eval + lint + PNG proof (ms)")
    ][
      #stack(gap: 12pt)[
        #metric("58x", label: "Faster compile + visual proof vs Chrome")
        #metric("3.1x", label: "Fewer completion tokens to pass")
        #callout(tone: "info")[All bounds verified directly on Typst Frame trees in <4ms.]
      ]
    ]
  ]
]
```

**Core `@sculta/doc:0.1.0` Primitives:**
- **Page / Format & Version Lock:** `doc-setup(format: "deck-16x9" | "deck-4x3" | "letter" | "a4" | "poster-a1", theme: "slate-light" | "slate-dark" | "editorial-light" | "midnight-dark", min_font:, safe_margin:, font: auto, version:, status: "draft" | "final", date:)`
- **Semantic Containers & Primitives (17 exported functions including `doc-setup`; tagged for linter attribution):** `cover-slide`, `slide`, `section-page`, `doc-header`, `cols`, `grid`, `stack`, `card`, `metric`, `badge`, `callout`, `bar-chart`, `timeline`, `comparison`, `table-clean`, `figure-ref`
- **Cross-Tool Asset & Sidecar Bridge (Option A):** `figure-ref(path, caption:, fit:, width:, id:)` consumes pre-exported `.svg`/`.png` artifacts (and workspace `.typ` includes via opt-in `--root <DIR>` / `SCULTA_DOC_ROOT` root-jail), and automatically reads `<path>.sculta-meta.json` to verify bounds/aspect ratio, `bounds.intrinsic_px` effective DPI, internal palette contrast, and light/dark theme coherence against the document's theme.

---

## 3. 4-Tool MCP Interface Spec (`<= 950` Total Schema Tokens; `595` Measured at Stage 1.5.4; `591` at v1.0)

Conforms strictly to [docs/00-suite-charter.md](./00-suite-charter.md). Run `sculta-doc mcp --root <DIR>` (or set `SCULTA_DOC_ROOT`) to mount a root-jailed directory for local `.typ` includes, `#figure-ref` assets, and `<doc>.sculta-lock.json`:

| Tool | Inputs | Behavior |
| :--- | :--- | :--- |
| `eval` | `code`, `strict=true`, `lint=true`, `out[]`, `pages` (e.g. `"1,3-4"` or `"grid"`), `size=1200`, `date` | Compiles Typst in memory (resolving pinned lockfile/source dates cleanly), runs the Frame-tree + reproducibility linter, auto-rolls back CoW snapshot on exit code `1` or `3`. If `out` includes `.png`, returns inline PNG (single page or multi-slide contact-sheet `grid`). |
| `inspect` | `lint=true`, `page` (optional int), `target` (optional element tag), `topic` (`"recipes" \| "primitives" \| "themes" \| "layouts" \| "lints" \| "sidecars" \| "versioning"`) | Returns page count, per-page whitespace ratio, container utilization %, font inventory + bundled families, accessed local assets, `.sculta-meta.json` asset sidecar summaries, `document_version`, full lint diagnostics, or concise stdlib docs for `topic`. |
| `tx` | `action` (`checkpoint \| rollback \| undo \| reset \| finalize`), `tag`, `date` | Instant CoW snapshot stack over active Typst source, OR `finalize` locks clean `status: "final"` source + accessed asset hashes + pinned date into `.sculta-lock.json`. |
| `export` | `path` / `paths[]`, `pages`, `size`, `emit_meta=true` | Exports deterministic `.pdf` (`ident` + `creator` + UTC `timestamp` pinned), `.svg` (per-page template `slide_{n}.svg`), or `.png` (per-page or 2x2 / 3-up `grid` contact sheet) + `<out>.sculta-meta.json` (`document_version` included). |

---

## 4. Core Algorithm: Deterministic Typst Frame-Tree Linter

Instead of rendering pixels and running OCR/heuristics, `Sculta-Doc` traverses Typst's compiled `typst::model::Document` (`Vec<Page> -> Frame -> FrameItem`) directly in Rust in **<5 ms**:

1. **Frame Walking & Semantic Tagging:**
   - `@sculta/doc:0.1.0` containers inject lightweight metadata labels (`#metadata((sculta_container: true, sculta_id: "...", role: "...", asset_path: ...))`) that appear deterministically inside the compiled `Frame` hierarchy alongside exact `Point` / `Size` / `Transform` matrices.
   - The walker flattens every leaf (`TextItem`, `ShapeItem`, `ImageItem`) into page-space axis-aligned bounding boxes `(x0, y0, x1, y1)` carrying its owning `sculta_id`, style fill/stroke, gradient/tiling flags, and parent container bounds.

2. **Seven Zero-ML Deterministic Checks:**
   - **`OVERFLOW` (error):** Any child text/shape/image bbox extends outside its tagged semantic container (`card`, `callout`, `slide` safe margin) or outside page trim bounds by `> 0.5pt`.
   - **`COLLISION` (error):** Two non-ancestor sibling leaf items (`TextItem` vs `TextItem`, `TextItem` vs `ImageItem`, `TextItem` vs stroked boundary) intersect with area `> 1.0 pt²` (excluding intentional container fills/frames behind text).
   - **`CONTRAST` (error):** Hybrid two-tier WCAG 2.1 contrast check (`>= 4.5:1` normal, `>= 3.0:1` large `>= 18pt` or `>= 14pt` bold). Normal text over solid fills uses sub-millisecond z-ordered vector compositing; whenever text touches gradients/tiling paints, any raster/SVG/PDF image, or partial-coverage background shapes, only that page's text-stripped background is lazily rasterized via `typst_render` and checked at the **10th-percentile worst-case contrast** across the text box (catching bright patches and box overhangs cleanly without penalizing unrelated pages).
   - **`TYPOGRAPHY` (warning/error):** Minimum readable font floor check (`11pt` on `deck-16x9`/`deck-4x3`, `8.5pt` on `letter`/`a4`, `14pt` on `poster-a1`; hard error `< 6pt`), empty/near-empty trailing page check (`< 5%` occupied area), and whitespace density check (`< 18%` whitespace).
   - **`ALIGNMENT` (warning):** Detect near-miss alignment drift within sibling containers on the same page (`1.0pt..5.0pt` horizontal/vertical jitter).
   - **`ASSET_INTEGRITY` (error/warning):** Unresolved or escaped image paths, non-uniform aspect ratio distortion (`> 2%` against raw intrinsic or `.sculta-meta.json` bounds), sub-threshold effective DPI (`< 48 DPI` error; `< 144 DPI` print / `< 96 DPI` deck warning), malformed `.sculta-meta.json` sidecar, or light/dark theme luminance clash (`> 0.65`) against sidecar `palette_tokens`.
   - **`REPRODUCIBILITY` (error):** Validates `#doc-setup` `status` (`"draft"` | `"final"`) and ISO `YYYY-MM-DD` `date`; requires explicit `version` + pinned `date` when `status == "final"`; and enforces `<doc>.sculta-lock.json` immutability against source or accessed external asset/include SHA-256 drift until `version` is bumped back to `"draft"`.

---

## 5. Exports & Deferred `.pptx`

- **v1.0 Mandatory Exports:** Byte-deterministic `.pdf` (`typst-pdf` with pinned `ident`, `creator`, and UTC `timestamp`), `.svg` (`typst-svg`), `.png` + multi-page `grid` contact-sheet (`typst-render` / `sculta-proof`), plus `.sculta-meta.json` (`document_version` recorded).
- **`.pptx` Strategy (Locked Decision — Deferred past v1.0 / Gate 1):**
  - Keep Stage 1 focused on PDF/SVG/PNG proofs and `.sculta-meta.json` handoffs to prove Gate 1 latency, token efficiency, and pass-rate thresholds cleanly. A deterministic `Frame -> OpenXML` `.pptx` emitter can be revisited in v1.1+ only if stakeholder feedback explicitly demands editable `.pptx` slide handoff.

---

## 6. Pure-Rust Technical Stack & Performance Budgets

- **Core Crates:** `typst 0.15.1`, `typst-layout`, `typst-assets` (fallback fonts), `typst-pdf`, `typst-svg`, `typst-render`, `rstar` (R-tree overlap queries), `sculta-core`.
- **Bundled Static Open Fonts (`SIL OFL 1.1`, `2.2 MB` embedded):** `IBM Plex Sans` (`Regular`, `Italic`, `Medium`, `SemiBold`, `Bold`, `BoldItalic`), `IBM Plex Serif` (`Regular`, `Italic`, `Bold`, `BoldItalic`), and `JetBrains Mono` (`Regular`, `Italic`, `Bold`) alongside `typst-assets` fallback families (`Libertinus Serif`, `New Computer Modern`, `DejaVu Sans Mono`).
- **Binary Footprint:** `45 MB` single stripped release binary on macOS `aarch64` (Typst `0.15.1` compiler + ICU/PDF/SVG stack + `9.6 MB` `typst-assets` + `2.2 MB` bundled OFL static fonts; expanded beyond the initial `< 18 MB` pre-0.15 estimate due to Typst 0.15's embedded ICU/Krilla/Hayro engine, still self-contained with zero runtime dependencies).
- **Warm Latency Target (`eval` + Frame lint + inline 4-up grid PNG):** `< 30 ms` p50, `< 75 ms` p95 (benchmarked formally in Week 4).
- **Schema Budget:** `<= 950` tokens total across all 4 MCP tool definitions (`595` tokens measured at Stage 1.5.4; `591` at v1.0).

---

## 7. Implementation Plan (2–4 Weeks) & Gate 1 Exit Criteria

| Week | Milestone | Key Deliverable |
| :---: | :--- | :--- |
| **Week 1** | `sculta-core` workspace + Typst host | `sculta-mcp`, `sculta-tx`, `sculta-lint`, `sculta-proof`, `sculta-meta`; minimal `sculta-doc` compiling Typst to PDF/PNG with CoW `tx` and CLI exit codes `0/1/2/3`. |
| **Week 2** | Frame-tree walker + `@sculta/doc:0.1.0` | Semantic tag extraction, `OVERFLOW`, `COLLISION`, `CONTRAST`, `TYPOGRAPHY`, `ALIGNMENT`, and `ASSET_INTEGRITY` checks + silent-when-clean JSON envelope. |
| **Week 3** | Reproducibility, sidecars, contrast & polish | Bundled OFL fonts, MCP `--root` / `SCULTA_DOC_ROOT`, Option A `#figure-ref` `.sculta-meta.json` validation, lazy 10th-percentile complex-background contrast, Option 1 `.sculta-lock.json` versioned date lock (`finalize`), 3-col multi-slide `grid` PNG, legacy `SKILL.md`, `591`-token MCP audit. |
| **Week 4** | Gate 1 benchmark suite & report | Executed 20-task systems suite (`214.53x` faster than Chrome PDF+PNG, `3.32x`/`10.29x` fewer source tokens, `20/20` oracle pass) plus 72-run live 3-provider `stratified-8` panel (`48/48` blind verdicts): `Sculta-Doc` hit `23/24` (`95.83%`) oracle pass, `0/24` timeouts, and `2.33x`/`4.38x` fewer tokens/passing artifact vs Chrome (`62.5%`, `8` tout) & `python-pptx` (`25.0%`, `12` tout) *(post-Nyquist-fix reparse in `gate1_panel_summary.json` updates Chrome v1.0 to `17/24 = 70.83%`, `27,996.8` tok/pass = `2.06x`)*, but returned **`ITERATE`** on raw completed-run tokens (`1.07x`/`1.05x`) and blind aesthetics (`3.74` vs Chrome `4.39`, `python-pptx` `3.14`); see [docs/05-gate1-benchmark-report.md](./05-gate1-benchmark-report.md). |
| **Stage 1.5.4** | Provisional closeout (`sculta-doc @ f366883`) | `20/20` Poppler oracle, `5.42 ms` warm p50 (`165.01×` vs Chrome PDF+PNG `894.22 ms`), `595` MCP schema tokens; `9/9` (`100%`, `0` timeouts) on both Flagship (`9,594.0` tok/pass = `2.53×` vs Chrome, `4.24/5` blind visual) and Fast (`9,777.4` tok/pass = `2.06×`, `$0.1866`/pass, `4.21/5`) `smoke-3` canaries. Deferred full 72-run `stratified-8` certification runbook: [`../sculta-bench/BATCHED_CERTIFICATION.md`](../sculta-bench/BATCHED_CERTIFICATION.md). |

**Gate 1 Funding Threshold *(Provisionally Closed at Stage 1.5.4 — Stage 2 Unlocked; deferred full 72-run `stratified-8` certification runs via [`../sculta-bench/BATCHED_CERTIFICATION.md`](../sculta-bench/BATCHED_CERTIFICATION.md))*:**
- `>= 50x` speedup on compile+lint+proof vs. headless Chrome HTML→PDF.
- `>= 2.0x` reduction in LLM completion tokens vs. both baselines.
- `>= 95%` independent structural pass rate (zero overflow/collision/contrast failures) across the 20-task suite.

---

## 8. Locked Detailed Design Decisions

- **Font determinism:** Bundled static OFL-1.1 open fonts (`IBM Plex Sans`, `IBM Plex Serif`, `JetBrains Mono`) + `typst-assets` are compiled straight into the `sculta-doc` binary via `include_bytes!`; builds never depend on host system fonts.
- **Cross-tool imports (Option A):** `#figure-ref` consumes pre-exported `.svg`/`.png` + `<asset>.sculta-meta.json` sidecars inside a root-jailed workspace (`--root` / `SCULTA_DOC_ROOT`); cross-binary subprocess compilation and network `@preview/*` package fetches remain excluded.
- **Complex background & mixed-media contrast:** Hybrid fast solid-vector compositing plus lazy text-stripped `typst_render` page background rasterization evaluated at the 10th-percentile worst-case contrast across gradients, JPEG/WebP/SVG/PNG images, and partial overlaps.
- **Version-locked `datetime` determinism (Option 1):** Mutable `"draft"` builds resolve `--date` / UTC `today`, while `"final"` releases require a pinned `version` + `date` locked via `sculta-doc finalize` / `tx(action="finalize")` into `.sculta-lock.json`, ensuring byte-identical PDF/SVG/PNG rebuilds and blocking unbumped source or asset mutations via `REPRODUCIBILITY`.
- **Legacy onboarding boundary & `.pptx` deferral:** Legacy `.pptx`/`.docx`/`.indd`/`.md` migration uses an agentic interview + re-authoring workflow in [`sculta-doc-migrate/SKILL.md`](../sculta-doc/skills/sculta-doc-migrate/SKILL.md); editable `.pptx` export is deferred past Stage 1 Gate 1.
- **Optional Stage 1.6 Tufte polish (post-Gate 1 backlog):** Planned pure-Typst follow-up (zero new Rust deps) covering `#bar-chart` exact-zero/anti-lie-factor fixes (`SCALE_INTEGRITY`), four Tufte micro-visual helpers (`#dot-interval`, `#sparkline`, `#slopegraph`, `#small-multiples`), and `#table-clean`/`#metric` analytical context slots (`tnum`, `−`, denominators, sources). Does not block Stage 2; see [docs/08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md).
