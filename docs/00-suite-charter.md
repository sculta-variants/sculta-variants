# Sculta Variants Suite Charter (`sculta-core` Protocol & Architecture)

## 1. Core Thesis & Extracted `sculta` Mechanisms

`sculta` demonstrated against headless Blender 5.3 (`bpy`) that replacing a heavyweight GUI-derived stack with an agent-native headless Rust kernel delivers roughly **~80x faster cold evaluation** (~15 ms vs. ~1,307 ms), **~16–36x lower peak RAM**, **~3.5x fewer LLM completion tokens**, and **+16 percentage points higher task pass rate** (95.5–100% vs. ~79%).

Six specific architectural mechanisms produced that gain—not merely "writing it in Rust":

1. **Tiny, Flat MCP Tool Surface (<1,000 schema tokens):** Four verbs (`eval`, `inspect`, `tx`, `export`) replace hundreds of fine-grained GUI commands.
2. **Semantic Addressing Over Fragile Indexing:** Agents target intrinsic domain roles (`top_rim`, `vertical`, `between(a, b)`, `on(base)`) instead of raw vertex/edge indices or manually computed coordinates.
3. **Closed-World Pure-State CoW Transactions (`tx` + `strict=true`):** Mutations execute in memory over copy-on-write state. Failed operations roll back atomically in milliseconds with zero external side effects.
4. **Zero-ML Deterministic Structural Linting:** Mathematically decidable invariants (watertightness, Euler genus, minimum wall thickness, pairwise contact classification) execute in milliseconds *before* spending vision tokens. Clean builds return near-zero lint tokens.
5. **Millisecond CPU Proof Rendering:** Every `eval` or `export` can emit a compact inline PNG proof (quad view, thumbnail grid, filmstrip, spectrogram) directly in the tool loop without spinning up a browser or GPU window.
6. **Ruthless 80/20 Scope Amputation:** `sculta` targets the ~20% of 3D work that is constructive/parametric geometry and completely excludes character sculpting, rigging, shaders, Cycles raytracing, and interactive viewports.

This suite generalizes those six mechanisms **strictly across closed-world artifact synthesis and deterministic transformation pipelines**, while rejecting domains where formal invariants or CoW reversibility break down.

---

## 2. Hard Architectural Boundaries (In Scope vs. Out of Scope)

### Closed-World Restriction

Every tool in this suite operates **only** on a closed-world state owned by the tool where **code/spec is the source of truth** and exports are deterministic outputs. This separates candidates into three categories:

| Category | Definition | Treatment in This Suite |
| :--- | :--- | :--- |
| **Greenfield Replacement** | Closed-world synthesis where code generates the complete artifact from scratch and replaces slow, brittle legacy scripts (e.g., `python-pptx`, raw LLM SVG/TikZ, KiCad S-expressions, Manim/Remotion). | **Primary target.** Build standalone `Sculta-*` tools with full 4-tool MCP loop and deterministic exports. |
| **Deterministic Pipeline Stage** | The non-subjective structural spine inside hybrid workflows where subjective assets (camera photos, generated artwork, recorded dialogue) enter upstream and must be composited, mastered, verified, and formatted deterministically. | **Targeted accelerator.** Leaves upstream creative generation to humans/VLMs/diffusion/DAWs; replaces brittle ImageMagick/FFmpeg boilerplate with linted, transactional pipelines (`Sculta-Img`, `Sculta-Audio`). |
| **Excluded / Non-`sculta` Domains** | (1) Open-world external runtime control (browsers, OS desktops, live SaaS APIs) where CoW rollback fails; (2) Purely perceptual/subjective work (portrait retouching, expressive illustration); (3) Lossless round-tripping of arbitrary legacy proprietary human files (`.psd`, `.dwg`, `.aep`, `.pptx`). | **Explicitly out of scope.** Use complementary specialized tools: `betterwright` for live browser control, VLM/diffusion editors for subjective retouching, and full clean-room apps (e.g., the ArtCraft suite) for legacy proprietary document round-tripping. |

---

## 3. Three-Tier Language Strategy (Avoiding the "DSL Tax")

A custom DSL only improves LLM reliability when standard formats force agents into raw coordinate hallucination, brittle numeric indexing, or verbose boilerplate. Inventing a new language where LLMs already know a clean declarative standard *hurts* pass rates. Each `Sculta-*` variant therefore chooses the lowest-friction tier that preserves semantic addressing:

| Tier | Strategy | When to Choose | Suite Assignments |
| :--- | :--- | :--- | :--- |
| **Tier 1: Wrap Pretrained DSL** | Embed an existing deterministic language directly; add zero new syntax—deliver value via millisecond runtime, CoW `tx`, inline PNG proofs, and structural lints. | An LLM-pretrained, deterministic declarative language already exists and expresses semantics cleanly. | **`Sculta-Viz`** (base Vega-Lite; adds Tier 2 scientific packs in Stage 3C), Closed-Snapshot Data Slicer (DuckDB SQL) |
| **Tier 2: Augment Pretrained DSL with Semantic Stdlib** | Keep the host grammar untouched; bundle a ~15–25 primitive standard library solving layout boilerplate and exposing semantic roles to the linter. | Base language is well known, but raw usage causes recurring layout/theme/boilerplate errors. | **`Sculta-Doc`** (Typst + `@sculta/doc` slide/grid/callout stdlib), **`Sculta-Stage`** (`sculta-stage.json` manifest + semantic framing helpers + zero-Rust stdin/stdout `ingest` adapter preserving host-owned YAML/JSON schemas), **`Sculta-Viz`** *(scientific packs: `stat`, `field`, `multi`, `geo`)*, **`Sculta-Web`** *(low-priority Stage 3E: Step 1 Tier 1.5 over standard HTML/CSS → Step 2 optional Tier 2 compile-away `<sc-*>` custom elements)* |
| **Tier 3: Minimal `Sculta-Pipe` DSL** | Define a compact, line-oriented pipe/constraint DSL with lazy grammar lookup via `inspect(topic=...)`. | No existing standard avoids `(x, y)` coordinate guessing, UUID management, or imperative GUI scripting. | **`Sculta-2D`**, **`Sculta-EDA`**, **`Sculta-Motion`**, **`Sculta-Img`**, **`Sculta-Audio`** |

### 3.1 Formal Language Budget (Syntax Class × Computability Class)

Pretraining exposure and solver burden are orthogonal: target/assembly formats (`SVG`, `OOXML`, `KiCad S-expr`, `PDF` ops) have high pretraining exposure yet fail single-pass autoregressive synthesis because they force raw coordinate and UUID prediction, while intent-level solver languages (`Typst`, `HTML+CSS`, `Vega-Lite`, `SQL`) delegate global layout/query planning—replacing them incurs pure *DSL tax*. Surface parsing (Axis A, Chomsky hierarchy) must also stay separated from evaluation computability (Axis B):

| Axis A: Surface Syntax | Axis B: Evaluation Computability | Typical Suite Role | Termination & Lint Tractability |
| :--- | :--- | :--- | :--- |
| Type 3 Regular / Type 2 unambiguous CFG | `ground_data` | Policy manifests, `.sculta-meta.json` sidecars, frozen snapshots | Always terminates; direct static validation |
| Type 2 unambiguous CFG | `declarative_relational` | Tier 1/2 query & chart specs (SQL, Vega-Lite) | Decidable planning over finite schemas/data |
| Type 2 unambiguous CFG *(Type 1 checks outside parser)* | `total_bounded` *(Sub-Turing)* | Custom Tier 3 `Sculta-Pipe` DSLs (`Sculta-2D`, `EDA`, `Motion`, `Img`, `Audio`) | Guaranteed termination, exact provenance, decidable ground-IR linting |
| Extended CFG / host syntax | `turing_complete_contained` *(uncontained Type 0 excluded)* | Wrapped pretrained Type 0 hosts (`Typst` in `Sculta-Doc`) | Contained via sandbox, fuel cap, and post-eval concrete IR linting |

**Rule of the Sub-Turing Custom DSL:**
1. **Never invent a Type 0 Tier 3 DSL.** Custom synthesis languages must not require Turing-complete execution to express closed-world artifacts.
2. **Cap custom Tier 3 DSLs** at an unambiguous CFG + separate static semantic pass (Type 1 type/port/unit checks outside the parser) + `total_bounded` evaluation with **zero branching on solved coordinates** (no `while`, unbounded recursion, or mutable globals).
3. **Require 3 containment controls** on wrapped pretrained Type 0 hosts: (a) sandbox/root-jail (no network/arbitrary filesystem escape), (b) deterministic fuel/iteration cap, and (c) post-eval concrete IR linting with semantic scope markers (informed by Typst lessons in [docs/07-sculta-doc-correctness-review.md](./07-sculta-doc-correctness-review.md)).
4. **Audit declared budgets mechanically** via [docs/language-map.json](./language-map.json) and `python3 scripts/query_language_map.py audit-power` under `make check` (validates each language's declared syntax/semantics class, containment keywords, lint IR seam, and external-oracle entries; it does not prove host runtime behavior, which stays covered by crate tests and external oracles).

For deeper theoretical framing, literature positioning, and formal sketches, see the research white paper [docs/10-research-whitepaper.md](./10-research-whitepaper.md) (originally planned in [docs/09-methodology-formalism-and-whitepaper-plan.md](./09-methodology-formalism-and-whitepaper-plan.md)).

---

## 4. The Shared "Sculta Protocol" (`sculta-core`)

All tools in the suite share a single Rust foundation crate (`sculta-core`) so an agent trained on one tool immediately knows how to operate all of them.

### 4.1 Uniform 4-Tool MCP Interface (<1,000 Tokens/Tool Budget)

Every tool exposes **exactly four MCP tools** (plus matching CLI subcommands). Full reference tables, effect lists, and topic grammars are **never** dumped into the initial tool schema; agents fetch them on demand via `inspect(topic=...)`.

| Tool | Role & Core Contract | Standard Parameters |
| :--- | :--- | :--- |
| `eval` | Execute source code against current CoW state, run deterministic lints, optionally render inline proof or export artifacts. When `strict=true` (default), any syntax/runtime error **or** lint error (`severity: "error"`) automatically rolls back state to pre-call snapshot. | `code` (string, required), `strict` (bool, default `true`), `lint` (bool, default `true`), `out` (string[], optional export/PNG proof paths; `.png` returns inline image content), `view` / `page` / `range` (optional proof slice selector), `size` (int, proof pixel dimension) |
| `inspect` | Query current state invariants, extracted structural facts, full lint report, cross-item spatial/graph contacts, or lazy DSL reference topics. Never mutates state. | `lint` (bool), `target` / `part` (string, optional scoped entity ID), `topic` (enum string, lazy grammar/reference manual) |
| `tx` | Manage copy-on-write state snapshots across multi-step refinements. | `action` (`checkpoint \| rollback \| undo \| reset`, required), `tag` (string, optional checkpoint label) |
| `export` | Serialize current clean state to target interchange formats and/or generate inline PNG proofs + `.sculta-meta.json` sidecar without re-evaluating code. | `path` / `paths` (string or string[]), `target` / `part` (optional slice), `view` / `page` / `range`, `size` (int), `emit_meta` (bool, default `true`) |

### 4.2 Uniform CLI Contract & Exit Codes

Every binary ships as `<tool>-cli` (e.g., `sculta-doc`, `sculta-2d`) with identical top-level subcommands:

- `<tool> eval <file|-> [--no-strict] [--out <path>...] [--json]`
- `<tool> inspect <file|-> [--lint] [--target <id>] [--topic <name>] [--json]`
- `<tool> export <file|-> --out <path>... [--no-meta]` *(CLI emits `.sculta-meta.json` by default and `--no-meta` suppresses it; MCP `export` uses `emit_meta: bool`, default `true`)*
- `<tool> mcp [--stdio]`
- `<tool> bench <suite.json> [--out <report.json>]`

**Standardized Process Exit Codes (Mandatory Across All Binaries):**

| Exit Code | Meaning | State Effect (in session/MCP mode) |
| :---: | :--- | :--- |
| `0` | Success (evaluation + lints clean; warnings allowed) | Committed to working state |
| `1` | Syntax, type, evaluation, or domain kernel failure | Auto-rolled back when `strict=true` |
| `2` | CLI usage, missing input file, or filesystem I/O error | No state transition |
| `3` | Strict lint failure (compilation succeeded, deterministic structural invariant violated) | Auto-rolled back when `strict=true` |

### 4.3 Standardized Lint Envelope & Diagnostic Code Registry

**Silent-When-Clean Token Economy Rule:** When `errors` is empty and `warnings` is empty, `eval` returns only `{ "ok": true, "strict_failed": false, "summary": { "errors": 0, "warnings": 0 } }` plus optional requested `facts`/`metrics`—avoiding verbose confirmation prose that bloats agent context windows.

When violations or inspected facts exist, tools return the standardized JSON envelope:

```json
{
  "ok": false,
  "strict_failed": true,
  "tool": "sculta-doc",
  "summary": { "errors": 1, "warnings": 1, "elapsed_ms": 14 },
  "errors": [
    {
      "code": "OVERFLOW",
      "severity": "error",
      "target": "slide_03.card_metrics",
      "location": { "page": 3, "line": 42, "bbox": [72.0, 410.5, 340.0, 520.0] },
      "message": "Text frame overflows container bottom by 18.4pt.",
      "measured": 18.4,
      "limit": 0.0,
      "hint": "Reduce body lines by ~2, split into 2 slides, or lower padding/font via card(density=\"compact\")."
    }
  ],
  "warnings": [
    {
      "code": "CONTRAST",
      "severity": "warning",
      "target": "slide_03.caption",
      "location": { "page": 3, "line": 49 },
      "message": "WCAG contrast ratio 3.8:1 below AA normal-text floor 4.5:1.",
      "measured": 3.8,
      "limit": 4.5,
      "hint": "Darken text token to @ink_muted_dark or increase font >= 18pt."
    }
  ],
  "metrics": { "pages": 8, "whitespace_ratio": 0.34, "min_font_pt": 11.0 },
  "facts": { "anchors": ["slide_03.card_metrics"] }
}
```

**Canonical Diagnostic Code Registry** *(tools extend only with documented domain-specific subcodes)*:

| Code | Domain Scope | Deterministic Condition |
| :--- | :--- | :--- |
| `OVERFLOW` | `Doc`, `2D`, `Viz`, `Motion` | Rendered glyph/content bounds exceed container or artboard bounds |
| `COLLISION` | `Doc`, `2D`, `Viz`, `Motion`, `Stage` | Non-nested sibling elements intersect or occlude each other |
| `CONTRAST` | `Doc`, `2D`, `Viz`, `Motion`, `Img`, `Stage` | Foreground/background WCAG 2.1 luminance ratio below AA threshold (4.5:1 normal, 3.0:1 large/UI) |
| `CLEARANCE` | `2D`, `EDA`, `3D`, `Stage` | Physical/corridor/trace separation below minimum rule |
| `NEAR_GAP` | `2D`, `3D`, `Stage` | Elements within suspicious near-contact gap (neither snapped nor clearly separated) |
| `UNCONNECTED` | `2D`, `EDA`, `Stage` | Dangling port, broken connector, floating net, or unreachable architectural room |
| `ERC_ERROR` | `EDA` | Electrical rule failure (power short, floating input, voltage domain mismatch) |
| `DRC_ERROR` | `EDA` | Physical PCB design rule failure (trace width/ampacity, keepout violation, drill/pad clearance, and declared physics-proxy rules: return-path continuity, hot-loop area, decoupling impedance, diff-pair skew, crosstalk, Kelvin sense) |
| `CLIPPING` | `Img`, `Audio`, `Motion`, `Doc`, `Stage` | Out-of-gamut/peak sample clipping (`> -1.0 dBTP` audio or channel saturation) or viewport truncation |
| `TIMING` | `Motion`, `Audio`, `Stage` | Reading-speed dwell-time shortfall, keyframe teleport jump, or splice click discontinuity |
| `OCCLUSION` | `Viz`, `2D`, `Stage` | Marker/label occlusion density above threshold, buried 3D target, or unreadable axis ticks |
| `CROSSING` | `2D`, `Stage` | Non-zero edge or projected label leader-line crossings above budget |
| `PHASE` | `Audio` | Negative stereo correlation / mono fold-down cancellation |
| `LOUDNESS` | `Audio` | Integrated LUFS drift outside target delivery tolerance |
| `SEAM_DISCONTINUITY` | `Img` | Tileable texture edge wrap delta above perceptual/pixel threshold |
| `TYPOGRAPHY` | `Doc` | Font size below format legibility floor, overcrowded whitespace density, or near-empty trailing page |
| `PAGE_COUNT_MISMATCH` | `Doc` CLI | Total compiled pages differ from the explicit `eval --expected-pages` requirement |
| `ALIGNMENT` | `Doc` | Sibling containers exhibiting near-miss edge jitter (`1.0pt..5.0pt`) |
| `ASSET_INTEGRITY` | `Doc` | Distorted aspect ratio, sub-floor effective DPI, malformed `.sculta-meta.json`, theme clash, or root escape |
| `REPRODUCIBILITY` | `Doc`, Suite | Unpinned finalized date or unbumped mutation of source or accessed assets under `.sculta-lock.json` |
| `SCALE_INTEGRITY` | `Doc`, `Viz`, `Web` *(planned)* | Non-zero baseline on bar/area marks, non-zero bar width for exact `0`, geometry-vs-data lie factor outside `[0.95, 1.05]`, invalid log-domain values (`<= 0`/`NaN`), radius vs. area scaling mismatch, dual-axis or Web Mercator area warnings |
| `EVIDENCE_COMPLETENESS` | `Doc`, `Viz`, `2D`, `Motion` *(planned)* | Missing units, missing denominators/`n` on rates, unnamed uncertainty definitions, silent interpolation across missing time gaps, unflagged differing scales in small multiples, or unconserved declared flows |
| `PERCEPTUAL_ENCODING` | `Doc`, `Viz`, `2D`, `Web` *(planned)* | Grayscale/CVD pairwise `ΔE_2000` collisions (color-only encoding), non-monotonic continuous colormaps (e.g., rainbow/jet), *smallest effective difference* floor, ASCII `-` vs. `−`, or missing `tnum` on numeric columns |
| `DATA_INK_HYGIENE` | `Doc`, `Viz` *(planned, warning)* | Non-dogmatic warning for decorative 3D/perspective on 2D data, clipped interval caps, redundant legends where direct end-labeling fits, or heavy clutter obscuring marks |
| `A11Y_VIOLATION` | `Web` *(Stage 3E planned)* | Broken `aria-*` references, heading skips, missing `alt`/`<title>`/`<desc>`, undersized tap targets, missing focus rings, unguarded motion, or charts lacking table/text equivalents |
| `DESIGN_TOKEN_DRIFT` | `Web` *(Stage 3E planned)* | Violation of declared design-system policy (off-palette hex, radius ceiling, disallowed shadows, external CDN URLs, monospace prose, non-zero bar axes) |
| `BROKEN_REF` | `Web` *(Stage 3E planned)* | Dead `#fragment` / `#variant=<id>` targets, missing local assets/fonts, or static-HTML vs. hydrated-JSON drift |
| `BUNDLE_BUDGET` | `Web` *(Stage 3E planned)* | Static CSS/JS/font weight ceilings exceeded or unreferenced bundled font files |

*Location extension (Stage 3D/3E planned):* `sculta-lint`'s `Location` struct (currently `page`, `line`, `bbox`) gains optional `viewport`, `ui_state`, and `route`/`selector` fields for multi-viewport and finite-state checks.

#### 4.3.1 Four-Layer Quality Separation

To cap structural defects without turning subjective aesthetics into rollback churn, every suite quality mechanism belongs to one of four layers:

| Layer | Responsibility & Examples | Enforcement & Exit Behavior | Admission / Guardrail Rule |
| :--- | :--- | :--- | :--- |
| **Layer 1 · Hard Structural Invariants** | Mathematically decidable defects (`OVERFLOW`, `COLLISION`, WCAG `CONTRAST`, `ERC_ERROR`/`DRC_ERROR`, semantic page ownership, `SCALE_INTEGRITY` bar zero/lie factor) | `severity: "error"`, exit `3`, atomic CoW rollback | Must supply a concrete failing counterexample **and** a valid neighbor before admission |
| **Layer 2 · Declared Policy & Soft Hygiene** | (a) Author-declared specs (`PAGE_COUNT_MISMATCH`, `DESIGN_TOKEN_DRIFT`, declared `EVIDENCE_COMPLETENESS`); (b) soft heuristics (`ALIGNMENT` 1–5pt jitter, whitespace density, `DATA_INK_HYGIENE`) | (a) `error` only when explicitly declared; (b) `warning` only (never auto-rollback) | Never fail undeclared style preferences; avoid dogmatic aesthetic bans |
| **Layer 3 · Encoded Aesthetic Floor** | Typography pairings, curated themes, high-craft stdlib primitives, solver objective weights, concise `inspect(topic=...)` recipes | Baked into defaults and stdlibs (zero runtime rollback cost) | Primary lever for lifting quality across both Flagship and Fast capability tiers |
| **Layer 4 · Holistic Visual & Communication Quality** | Out-of-loop non-author blind rubrics + human review, and in-loop post-lint inline PNG proof | Diagnostic/gate signal (`sculta-bench`, visual inspection) | **Goodhart's Law guardrail:** route blind rubric shortfalls into **Layer 3**, never into Layer 1 rollback errors |

### 4.4 Cross-Tool Handoff Sidecar Spec (`.sculta-meta.json`)

Whenever a `Sculta-*` tool exports an artifact consumed downstream (for example, `Sculta-2D` exporting `architecture.svg` for `Sculta-Doc`, or `Sculta-Audio` exporting `narration.wav` for `Sculta-Motion`), `export` writes `<artifact>.sculta-meta.json` alongside it. Downstream tools inspect this sidecar to align anchors, verify contrast/DPI, or snap animations without re-parsing arbitrary SVG/WAV internals.

```json
{
  "schema_version": "1.0",
  "producer": { "tool": "sculta-2d", "version": "0.1.0", "source_sha256": "e3b0c442..." },
  "artifact_path": "architecture.svg",
  "format": "svg",
  "units": "pt",
  "bounds": { "width": 640.0, "height": 360.0 },
  "semantic_anchors": {
    "ingress_gateway": { "bbox": [40.0, 120.0, 180.0, 190.0], "center": [110.0, 155.0], "ports": { "east": [180.0, 155.0] } },
    "worker_pool": { "bbox": [260.0, 100.0, 420.0, 210.0], "center": [340.0, 155.0] }
  },
  "palette_tokens": {
    "background": "#FFFFFF",
    "primary_ink": "#111827",
    "accent": "#2563EB"
  },
  "safe_zones": [{ "name": "title_clear", "bbox": [16.0, 16.0, 624.0, 56.0] }],
  "timing_cues": [],
  "keepouts_3d": []
}
```

*Field population rules:*
- Visual producers (`Sculta-2D`, `Sculta-Viz`, `Sculta-Img`, `3D sculta` SVG projections) populate `bounds`, `semantic_anchors`, `palette_tokens`, and `safe_zones`.
- `bounds.intrinsic_px` records intrinsic raster dimensions for DPI checks. Sculta-Doc ignores it when checking the DPI of a vector placement. SVG viewport dimensions and preview PNG dimensions describe different quantities.
- Sculta-Doc contact-sheet PNG sidecars use `units: "px"`. The bounds cover the whole sheet, and each `page_N` anchor locates its rendered tile.
- `Sculta-Audio` populates `timing_cues` (`[{ "id": "beat_01", "t_sec": 2.40, "label": "Section transition", "rms_db": -16.2 }]`).
- `Sculta-EDA` populates bidirectional mechanical handoffs (`keepouts_3d` out to 3D `sculta`: `[{ "refdes": "USB_C1", "bbox_mm": [12.0, 0.0, 0.0, 21.0, 9.0, 3.2], "layer": "top" }]`, plus optional enclosure-driven `board_outline`/port constraints in from 3D `sculta`) alongside electrical-intent metadata enabling Stage 4 audit of externally routed `.kicad_pcb` files.
- `Sculta-Stage` populates `bounds`, 2D projected `semantic_anchors` (from visible 3D meshes/markers so `Sculta-2D`, `Sculta-Doc`, and `Sculta-Motion` can attach callouts directly to rendered 3D plates), `safe_zones`, and optional solved 3D camera/marker coordinates for downstream web viewers.
- Any versioned/finalized document may include optional `document_version` (`{ "version", "status", "date", "finalized" }`) paired with `<doc>.sculta-lock.json` for byte-identical deterministic rebuilds.
- Quantitative charts and analytical diagrams may include optional `figure_contract` (`units`, `denominators`, `scale_type`, `uncertainty_def`, `missing_policy`, `source_data_sha256`, `vector_layers`, `raster_layers`, `alt_text`, and `qa_gates: { data_geometry, visual, formats }`) so evidence metadata travels intact into `Sculta-Doc`, `Sculta-Motion`, and `Sculta-Web` (see [docs/08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md)).
- Stage 3E `Sculta-Web` exports extend `.sculta-meta.json` with an optional multi-file static bundle manifest (`routes[]`, `files[]` with SHA-256 hashes, per-viewport `bounds`, exported `design_tokens`, and upstream sidecar provenance).

### 4.5 Multi-Tool Coordination Pipelines

```mermaid
flowchart LR
  subgraph Hardware["Hardware Design Loop"]
    EDA["Sculta-EDA (Schematics and PCB)"] -->|"board + keepouts_3d (.sculta-meta.json)"| S3D["3D sculta (Enclosure and Mechanics)"]
    S3D -->|"orthographic projections (.svg + meta)"| S2D_HW["Sculta-2D (CAD Drawings and Callouts)"]
    EDA -->|"schematic figures (.svg + meta)"| DOC_HW["Sculta-Doc (Build and Assembly Spec)"]
    S2D_HW -->|"dimensioned plates (.svg + meta)"| DOC_HW
  end

  subgraph Publishing["Research, Data and Explainer Loop"]
    DATA["Closed Data Snapshot (DuckDB / SQLite)"] -->|"schema-linted slice"| VIZ["Sculta-Viz (Charts and Maps)"]
    IMG["Sculta-Img (Mockups and Asset Prep)"] -->|"cropped / contrast-checked assets"| DOC_PUB["Sculta-Doc (Decks and Reports)"]
    VIZ -->|"charts + anchors (.svg + meta)"| DOC_PUB
    S2D_PUB["Sculta-2D (System Diagrams and Figures)"] -->|"diagrams + anchors (.svg + meta)"| DOC_PUB
    VIZ -->|"chart layers + meta"| MOT["Sculta-Motion (Explainer Video)"]
    S2D_PUB -->|"diagram scenes + anchors"| MOT
    AUD["Sculta-Audio (Mastered Audio + Cues)"] -->|"WAV + timing_cues (.sculta-meta.json)"| MOT
    VIZ -->|"interactive web chart + figure_contract"| WEB["Sculta-Web (Stage 3E Low-Priority Static Web Sink)"]
    S2D_PUB -->|"diagrams + anchors (.svg + meta)"| WEB
    IMG -->|"web assets + safe_zones"| WEB
    DOC_PUB -->|"proof specimens + metadata"| WEB
  end

  subgraph Staging["3D Staging and Atlas Loop"]
    ATLAS["Static 3D Meshes and Atlases (.glb + host YAML or JSON ingest)"] -->|"Scene IR"| STAGE["Sculta-Stage (3D Framing and Atlas Choreography)"]
    S3D -->|"assembly .glb + meta"| STAGE
    STAGE -->|"rendered 3D plates + projected anchors (.png + meta)"| S2D_PUB
    STAGE -->|"verified 3D plates + safe_zones (.png + meta)"| DOC_PUB
    STAGE -->|"sequenced camera plates + anchors"| MOT
  end
```

### 4.6 Shared Rust Workspace (`sculta-core`)

Stage 1 creates the shared workspace under one Cargo workspace so Stage 2 and Stage 3 tools inherit the protocol for free:

| Crate | Responsibility |
| :--- | :--- |
| `sculta-mcp` | JSON-RPC / stdio MCP server, schema token-budget assertions (<1,000 tokens/tool), standard CLI runner + exit codes `0/1/2/3` |
| `sculta-tx` | Generic Copy-on-Write snapshot engine (`checkpoint`, `rollback`, `undo`, `reset`, `strict=true` transaction guard) |
| `sculta-lint` | Standard `LintReport` / `Diagnostic` types, silent-when-clean serializer, WCAG 2.1 luminance/contrast math, generic 2D `R-tree` spatial overlap utilities |
| `sculta-proof` | Fast CPU PNG encoding (`tiny-skia` / `png`), contact-sheet grid composer, inline MCP image attachment wrapper |
| `sculta-meta` | Read/write/validate `.sculta-meta.json` sidecars with SHA-256 source provenance and coordinate-unit conversion |

#### Stage 2 Shared 2D Backend Crates (`sculta-scene2d` & `sculta-route`)

Rather than standardizing on a Graphviz/DOT rendering DSL (which fits only graph-topology tools) or passing raw SVG internally (which erases semantic roles), Stage 2 extracts two shared internal crates beneath `Sculta-2D`'s constraint-solver frontend when Stage 2 is built—not prematurely in Stage 1:

| Crate | Responsibility | Downstream Consumers |
| :--- | :--- | :--- |
| `sculta-scene2d` | Typed **2D Semantic Scene IR** (the non-Typst equivalent of Typst's `Frame` tree: `sculta_id`, semantic role, bbox, z-order, paint), `cosmic-text` glyph measurement, `rstar` label-collision solver, universal 2D spatial/contrast lints, and deterministic SVG / `tiny-skia` PNG / `.sculta-meta.json` emitters | `Sculta-2D`, `Sculta-EDA` *(schematics & board proofs)*, `Sculta-Viz`, `Sculta-Motion`, `Sculta-Stage` *(2D label/callout overlays)* |
| `sculta-route` | Hanan/visibility A* orthogonal router + optional Sugiyama hierarchical rank seeder (Graphviz-style topology layout pass) | `Sculta-2D`, `Sculta-EDA` *(schematics only; multi-layer PCB routing stays separate)*, `Sculta-Stage` *(leader-line routing)* |

Because this shared layer sits *below* Graphviz/DOT and *above* raw SVG, every variant keeps its domain-native authoring format (zero universal Graphviz DSL tax) while sharing one semantic linting, labeling, and rendering backend—and optional Graphviz `.dot` or Mermaid flowchart `ingest` adapters can plug straight into `sculta-route` + `sculta-scene2d` later without becoming the core DSL.

---

## 5. Funding-Gated Staged Roadmap

Rather than building a large unproven platform upfront, work proceeds in **three capital-efficient stages**, each gated by an objective benchmark against the current industry baseline (detailed in [docs/04-benchmark-methodology.md](./04-benchmark-methodology.md)):

1. **Stage 1 — Quick Win (Weeks 1–4, plus Stage 1.5.4 + 1.6 — *Provisionally Closed / Shipped*): `sculta-core` + `Sculta-Doc`**
   - *Why first:* Typst is already pure Rust, compiles in ~10–30 ms, exposes a deterministic internal `Frame` tree for zero-ML spatial/contrast linting, and solves a universal daily agent pain (`python-pptx` / HTML→PDF).
   - *Funds Stage 2 by:* Proving the 4-tool + deterministic-lint loop generalizes outside 3D CAD and delivering the reusable `sculta-core` workspace. Provisionally closed at Stage 1.5.4 + Stage 1.6 Tufte polish (`sculta-doc @ 1fd1b32`), unlocking Stage 2 while deferred 72-run `stratified-8` certification runs via [`sculta-bench/BATCHED_CERTIFICATION.md`](../sculta-bench/BATCHED_CERTIFICATION.md).
2. **Stage 2 — Flagship Larger Win (Months 2–4 — *Phases 2.1–2.4 Built · Gate 2 Systems PASS · Live Panel Quota-Gated*): `Sculta-2D`**
   - *Why second:* Harder engineering (2D constraint solver + obstacle-avoiding orthogonal router + automatic label placement), 10x wider payoff—replacing raw LLM SVG/TikZ/Mermaid/CAD boilerplate across technical figures, architecture diagrams, floor plans, mechanical drawings, and wireframes.
   - *Funds Stage 3 by:* Delivering the shared `sculta-scene2d` (Semantic 2D Scene IR, label solver, universal 2D lints, SVG/PNG/DXF emitters, sandboxed `import_proj()` 3D bridge) and `sculta-route` (orthogonal router + Sugiyama seeder) crates and proving seamless `Sculta-2D` → `Sculta-Doc` handoffs (`check-handoff` CI gate). Gate 2 Systems Benchmark **`PASS`** (`25/25` SVG, `4/4` DXF, `0%` defects, `6.10 ms` warm `p50`; [`docs/17-gate2-benchmark-report.md`](./17-gate2-benchmark-report.md)); live multi-provider Gate 2 agent panel is **`PENDING — Quota-Gated`** ([`sculta-bench/GATE2_CERTIFICATION.md`](../sculta-bench/GATE2_CERTIFICATION.md)).
3. **Stage 3 — Compounding Verticals & Pipeline Stages (Month 5+): `Sculta-EDA`, `Sculta-Motion`, `Sculta-Viz`, `Sculta-Img`, `Sculta-Audio`, `Sculta-Stage`**
   - Built atop `sculta-core` and `Sculta-2D`'s spatial primitives to complete the **Hardware Loop**, the **Research/Explainer Publishing Loop**, and the **3D Staging & Atlas Loop**.
   - See [docs/08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md) for the optional **Stage 1.6** Tufte polish in `Sculta-Doc`/`site/`, expanded **Stage 3C `Sculta-Viz`** scientific modality packs and progressive-enhancement interactive web export, and low-priority **Stage 3E `Sculta-Web`** (optional appendix, validated via a 2-step Tier 1.5 → Tier 2 anti-DSL-tax ladder).
   - See [docs/11-wasm-browser-target-plan.md](./11-wasm-browser-target-plan.md) for the parked `wasm32-unknown-unknown` browser target seams (`AssetStore`, `Clock`, `native`/`cli` split, injected fonts) to triage at Stage 2 kickoff.
