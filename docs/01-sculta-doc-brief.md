# Stage 1 Brief: `Sculta-Doc` (Quick Win — Decks, Technical Briefs & Posters)

- **Stage:** Stage 1 (Quick Win — validates `sculta` methodology outside 3D CAD and builds `sculta-core`)
- **Role:** Greenfield replacement for `python-pptx`, LaTeX boilerplate, Marp, and headless-Chromium HTML→PDF
- **Language Strategy:** **Tier 2** — Embeds pure-Rust **Typst** directly + compact `@sculta/doc` semantic stdlib
- **Timeline Estimate:** 2–4 weeks to v1.0 + Gate 1 benchmark report

---

## 1. Mission & Explicit Scope Amputations

Coding and research agents routinely burn 10+ turns and tens of thousands of tokens generating slide decks or technical reports whose text overflows cards, titles collide with charts, margins clip, and contrast fails—because `python-pptx` cannot inspect rendered geometry and headless Chrome costs seconds per edit. `Sculta-Doc` gives agents a pure-Rust, sub-30 ms authoring and verification loop where layout, overflow, collision, and WCAG contrast bugs are caught deterministically before the agent ever inspects pixels.

**Explicitly Amputated in v1.0 (Do Not Build):**
- Lossless round-trip import/editing of existing `.pptx`, `.docx`, or `.indd` templates (code is source of truth; use clean-room office tools for legacy human files).
- Bespoke editorial magazine art direction or arbitrary asymmetric freeform canvas painting.
- Per-element timeline animations, speaker video sync, or slide transitions (those belong to `Sculta-Motion`).
- Full web CSS flexbox/grid parity (Typst layout semantics are the layout engine).

---

## 2. Language Strategy: Zero DSL Tax (`Typst` + `@sculta/doc`)

LLMs already write clean Typst out of the box. Inventing a new document markup language would waste pretraining coverage. Instead, `Sculta-Doc` embeds the `typst` compiler directly and auto-imports `@sculta/doc`, a ~20-primitive semantic stdlib that encodes layout containers with metadata tags the Frame-tree linter can read cleanly:

```typst
#import "@sculta/doc:0.1": *

#doc-setup(format: "deck-16x9", theme: "slate-light", min_font: 11pt)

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
```

**Core `@sculta/doc` Primitives:**
- **Page / Format Presets:** `doc-setup(format: "deck-16x9" | "deck-4x3" | "letter" | "a4" | "poster-a1", theme:, min_font:, safe_margin:)`
- **Semantic Containers (tagged for linter attribution):** `slide`, `section-page`, `cols`, `grid`, `card`, `metric`, `callout`, `comparison`, `table-clean`, `figure-ref`
- **Asset & Sidecar Bridge:** `figure-ref(path, caption:, fit:)` automatically reads `<path>.sculta-meta.json` when present to verify aspect ratio, natural pixel density, and palette coherence against the document's theme.

---

## 3. 4-Tool MCP Interface Spec (`<950` Total Schema Tokens)

Conforms strictly to [docs/00-suite-charter.md](./00-suite-charter.md):

| Tool | Inputs | Behavior |
| :--- | :--- | :--- |
| `eval` | `code`, `strict=true`, `lint=true`, `out[]`, `pages` (e.g. `"1,3-4"` or `"grid"`), `size=1200` | Compiles Typst in memory, runs the Frame-tree linter, auto-rolls back CoW snapshot on exit code `1` or `3`. If `out` includes `.png`, returns inline PNG (single page or multi-slide contact-sheet `grid`). |
| `inspect` | `lint=true`, `page` (optional int), `target` (optional element tag), `topic` (`"primitives" \| "themes" \| "layouts" \| "lints" \| "sidecars"`) | Returns page count, per-page whitespace ratio, container utilization %, font inventory, embedded asset resolutions, full lint diagnostics, or concise stdlib docs for `topic`. |
| `tx` | `action` (`checkpoint \| rollback \| undo \| reset`), `tag` | Instant CoW snapshot stack over active Typst document source + resolved asset manifest. |
| `export` | `path` / `paths[]`, `pages`, `size`, `emit_meta=true` | Exports `.pdf`, `.svg` (per-page template `slide_{n}.svg`), or `.png` (per-page or `grid` contact sheet) + `<out>.sculta-meta.json`. |

---

## 4. Core Algorithm: Deterministic Typst Frame-Tree Linter

Instead of rendering pixels and running OCR/heuristics, `Sculta-Doc` traverses Typst's compiled `typst::model::Document` (`Vec<Page> -> Frame -> FrameItem`) directly in Rust in **<5 ms**:

1. **Frame Walking & Semantic Tagging:**
   - `@sculta/doc` containers inject lightweight metadata labels (`#metadata((sculta_id: "...", role: "card"|"slide"|"figure"))`) that appear deterministically inside the compiled `Frame` hierarchy alongside exact `Point` / `Size` / `Transform` matrices.
   - The walker flattens every leaf (`TextItem`, `ShapeItem`, `ImageItem`) into page-space axis-aligned bounding boxes `(x0, y0, x1, y1)` carrying its owning `sculta_id`, style fill/stroke, and parent container bounds.

2. **Six Zero-ML Deterministic Checks:**
   - **`OVERFLOW` (error):** Any child text/shape/image bbox extends outside its tagged semantic container (`card`, `callout`, `slide` safe margin) or outside page trim bounds by `> 0.5pt`.
   - **`COLLISION` (error):** Two non-ancestor sibling leaf items (`TextItem` vs `TextItem`, `TextItem` vs `ImageItem`, `TextItem` vs stroked boundary) intersect with area `> 1.0 pt²` (excluding intentional background fills behind text).
   - **`CONTRAST` (error/warning):** For every `TextItem`, sample the topmost background `ShapeItem`/`Page` fill directly behind its bbox (or average sampled raster pixels when placed over an `ImageItem`) and compute WCAG 2.1 luminance contrast ratio: error if `< 3.0:1` (or `< 4.5:1` for text `< 18pt` normal / `< 14pt` bold, configurable to warning for muted metadata).
   - **`TYPOGRAPHY` (warning/error):** Minimum readable font floor check (e.g., `< 11pt` on `deck-16x9`, `< 8.5pt` on `letter`), empty/near-empty trailing page check (orphan page `< 8%` area), and whitespace density check (flag overcrowded slides `< 18%` whitespace).
   - **`ALIGNMENT` (warning):** Detect near-miss alignment drift within the same `slide`/`section`—items whose left/top edges differ by `1.0pt..5.0pt` (obvious visual jitter).
   - **`ASSET_INTEGRITY` (error/warning):** Unresolved image path, non-uniform aspect ratio distortion (`> 2%`), or raster image placed below minimum effective DPI (`< 144 DPI` on print/report, `< 96 DPI` on deck).

---

## 5. Exports & Open Decision on `.pptx`

- **v1.0 Mandatory Exports:** `.pdf` (`typst-pdf`), `.svg` (`typst-svg`), `.png` + multi-page `grid` contact-sheet (`typst-render` / `tiny-skia`), plus `.sculta-meta.json`.
- **`.pptx` Strategy (Explicit Design Decision Needed Before v1.1):**
  - *Option A (PDF/PNG-First v1.0, Deferred `.pptx` v1.1):* Keep Stage 1 strictly within 2–4 weeks by proving superiority over both `python-pptx` and HTML→PDF on visual quality, speed, and token efficiency using PDF/PNG outputs.
  - *Option B (Deterministic Frame→OpenXML Emitter in v1.1):* Because Typst's `Frame` tree already resolves exact text runs, coordinates, vector shapes, and images, a ~500-line Rust emitter (`zip` + XML) can serialize every `Frame` into clean, editable PowerPoint slides (`.pptx`) with zero coordinate guessing—unlike `python-pptx`—once Gate 1 validates the core engine.
  - *Recommendation:* Ship **Option A** to hit Gate 1 fast; trigger **Option B** only if stakeholder feedback requires editable `.pptx` handoff to human presenters.

---

## 6. Pure-Rust Technical Stack & Performance Budgets

- **Core Crates:** `typst`, `typst-library`, `typst-kit` (embedded standard fonts + package loader), `typst-pdf`, `typst-svg`, `typst-render`, `tiny-skia`, `resvg`, `rstar` (R-tree overlap queries), `sculta-core`.
- **Binary Footprint:** `< 18 MB` single native binary (embedded open fonts like Inter/IBM Plex/JetBrains Mono included cleanly).
- **Warm Latency Target (`eval` + Frame lint + inline 4-up grid PNG):** `< 30 ms` p50, `< 75 ms` p95.
- **Peak RSS Target:** `< 45 MB`.
- **Schema Budget:** `< 950` tokens total across all 4 MCP tool definitions.

---

## 7. Implementation Plan (2–4 Weeks) & Gate 1 Exit Criteria

| Week | Milestone | Key Deliverable |
| :---: | :--- | :--- |
| **Week 1** | `sculta-core` workspace + Typst host | `sculta-mcp`, `sculta-tx`, `sculta-lint`, `sculta-proof`, `sculta-meta`; minimal `sculta-doc` compiling Typst to PDF/PNG with CoW `tx` and CLI exit codes `0/1/2/3`. |
| **Week 2** | Frame-tree walker + `@sculta/doc` v0.1 | Semantic tag extraction, `OVERFLOW`, `COLLISION`, `CONTRAST`, `TYPOGRAPHY`, `ALIGNMENT`, and `ASSET_INTEGRITY` checks + silent-when-clean JSON envelope. |
| **Week 3** | Contact-sheet proof + `.sculta-meta.json` + polish | Multi-slide `grid` PNG renderer, `inspect(topic=...)` concise docs, sidecar reading inside `#figure-ref`, token-budget audit (`<950` tokens). |
| **Week 4** | Gate 1 benchmark suite & report | Execute 20-task benchmark vs. `python-pptx` and headless Chrome HTML→PDF using independent verifier (see [docs/04-benchmark-methodology.md](./04-benchmark-methodology.md)). |

**Gate 1 Funding Threshold (Must Pass to Unlock Stage 2):**
- `>= 50x` speedup on compile+lint+proof vs. headless Chrome HTML→PDF.
- `>= 2.0x` reduction in LLM completion tokens vs. both baselines.
- `>= 95%` independent structural pass rate (zero overflow/collision/contrast failures) across the 20-task suite.

---

## 8. Risks & Open Questions for Detailed Design

- **Font determinism:** Embedded open-source fonts (`Inter`, `IBM Plex Sans/Mono`, `Source Serif`) must ship inside the binary or embedded bundle so renders never vary across host machines.
- **Complex table / nested background contrast:** Resolving background color behind text inside shaded/striped cells requires strict z-order stacking during Frame-tree flattening—straightforward if the walker paints an ordered bbox/z-index stack per page.
- **Open Question:** Should `Sculta-Doc` v1 support reading live `Sculta-2D`/`Sculta-Viz` files via inline compile or strictly pre-exported `.svg`/`.png` + `.sculta-meta.json`? *(Default recommendation: read pre-exported artifacts + `.sculta-meta.json` in v1 to preserve clean tool isolation and sub-30 ms incremental compiles.)*
