# Browser WASM Target Plan (`Sculta-Doc`, `Sculta-2D`, `Sculta-EDA`, `Sculta-Viz`)

**Status:** Draft / Parked Plan *(standalone doc — `README.md`, `AGENTS.md`, and `docs/00`–`09` intentionally untouched while concurrent doc work settles; `docs/10-research-whitepaper.md` remains reserved by [./09-methodology-formalism-and-whitepaper-plan.md](./09-methodology-formalism-and-whitepaper-plan.md))*  
**Purpose:** Record shared `wasm32-unknown-unknown` architectural seams and per-variant design notes for **`Sculta-Doc`**, **`Sculta-2D`**, **`Sculta-EDA`**, and **`Sculta-Viz`** so future Stage 2–3 work preserves browser compatibility without retrofitting OS coupling later.

---

## 1. Context & Upstream Baseline

Upstream 3D `sculta` (`wrong-nebula/sculta`, published on npm as `sculta-3d`) ships a **`~0.8 MB` `wasm32-unknown-unknown` module** (vs. `~1.7 MB` native) with Native = WASM parity and zero GPU/WebGL dependency. That single module powers both zero-install `npx -y -p sculta-3d sculta-mcp` usage and browser playgrounds executing deterministic geometry evaluation, linting, exports, and CPU PNG proofs inside JS/Web Workers.

Current `sculta-variants` readiness (inspected against `main` at `d604fe6`):

- **Not wired for WASM yet:** No `wasm-bindgen`/`cdylib` crate or `wasm32-unknown-unknown` target exists in `flake.nix` yet.
- **`sculta-core` — Trivially WASM-ready:** `cargo metadata --filter-platform wasm32-unknown-unknown` resolves the workspace (`sculta-tx`, `sculta-lint`, `sculta-proof`, `sculta-meta`, `sculta-mcp`, `sculta-core`) to **44 pure-Rust crates** (`serde`, `serde_json`, `sha2`, `png`, `rstar`, `flate2`/`miniz_oxide`, etc.) with zero C or OS-specific dependencies.
- **`sculta-doc` — Viable, needs seams & font externalization:** On `wasm32-unknown-unknown`, `sculta-doc` (`typst 0.15.1`) resolves to **316 crates**; native-only stack/C crates (`stacker`, `psm`, `cc`) drop out automatically, while `sculta-doc/src/render.rs` already provides pure-memory `export_pdf_with_options`, `export_svg`, `render_page_rgba`, and `render_png_proof`. Remaining blockers are `Instant::now()` / `SystemTime::now()` runtime panics, `std::fs` paths, `clap`/CLI coupling, and bundled fonts. (`rayon`, `wasmi`, `fontdb`, `memmap2`, `parking_lot`, `clap`, and `serde_yaml` still appear in the default resolved graph and need feature gating or single-threaded fallback verification when prototyping.)

---

## 2. Shared Suite Seams (Do Once in `sculta-core` + Stage 2 Crates)

Rather than maintaining ad-hoc WASM forks per tool, introduce four small seams once so every variant inherits `wasm32-unknown-unknown` cleanly:

1. **Pure-Memory Default Library vs. `native`/`cli` Feature Split**
   - Default library crates carry **zero** `std::fs`, `std::process`, `clap`, or `stdin`/`stdout` requirements.
   - Gate CLI binaries (`main.rs`), `bench.rs`, `sculta-mcp::serve_stdio` (`sculta-core/crates/sculta-mcp/src/lib.rs`), and `sculta-meta` disk helpers (`sculta-core/crates/sculta-meta/src/lib.rs`) behind `#[cfg(feature = "native")]` (or a matching `cli` feature on binaries).
   - Reuse the existing pure-memory `handle_jsonrpc_value` in `sculta-core/crates/sculta-mcp/src/lib.rs` so JS/Web Workers drive the exact same 4-verb (`eval`, `inspect`, `tx`, `export`) protocol as native stdio MCP, preserving Native = WASM parity.
2. **`AssetStore` + `Clock` Traits (Replacing OS Calls)**
   - **`AssetStore`:** Read-only virtual lookup (`read_bytes(rel_path)`, `read_sidecar(rel_path)`, optional listing) backed by a root-jailed directory on native and an in-memory `BTreeMap<String, Vec<u8>>` or OPFS bridge in the browser.
   - **`Clock`:** Injectable UTC calendar date (`YYYY-MM-DD`) and optional elapsed-ms provider so library crates never call `Instant::now()` or `SystemTime::now()` directly (both panic at runtime on `wasm32-unknown-unknown`).
3. **Externalized Font Injection (`FontRegistry`)**
   - Native binaries keep `include_bytes!` OFL fonts behind a default-on `bundled-fonts` feature for zero-runtime-dependency CLI ergonomics.
   - WASM builds disable `bundled-fonts` and accept `.otf`/`.ttf` byte slices pushed from JS (`fetch()` + IndexedDB/Cache Storage) so `.wasm` modules stay smaller and cacheable independently of fonts.
4. **Uniform Browser Runtime Wrapper & CI Guardrail**
   - Wrap each variant with a thin `wasm-bindgen` shell designed to execute inside a **Web Worker** (non-blocking UI, explicit byte outputs for `.svg`/`.png`/`.pdf`/`.dxf`/`.kicad_*` plus JSON lint and `.sculta-meta.json` envelopes), optionally packaged for zero-install `npx` WASM execution like `sculta-3d`.
   - Enforce `cargo check --target wasm32-unknown-unknown --no-default-features` in CI on core library crates so OS coupling cannot silently regress.

---

## 3. Per-Variant Plans

| Variant | Stage | Feasibility | Expected Brotli WASM (Excl. Fonts) | Primary Browser Role |
| :--- | :--- | :---: | :---: | :--- |
| **`Sculta-Doc`** | Stage 1 (retrofit) | High | ~5–10 MB | Client-side Typst/Frame-lint playground & PDF/SVG preview |
| **`Sculta-2D`** | Stage 2 (Day-1 clean) | Excellent | ~1–3 MB | First browser playground + `npx` WASM MCP; unlocks `EDA` & `Viz` |
| **`Sculta-EDA`** | Stage 3A (inherits Stage 2) | Excellent | ~1–3 MB + part bundles | Zero-install in-browser hardware loop (`EDA` → 3D `sculta`) |
| **`Sculta-Viz`** | Stage 3C (inherits Stage 2) | Excellent | ~1.5–3.5 MB authoring; **0 KB** viewing | Authoring/linting in WASM; published charts stay pure SVG + `< 8 KB` ES |

### 3.1 `Sculta-Doc` (Stage 1 Retrofit — [./01-sculta-doc-brief.md](./01-sculta-doc-brief.md))

- **Required Refactors:**
  - Thread `AssetStore` through `sculta-doc/src/world.rs` (project includes, asset bytes, accessed-file hashing), `sculta-doc/src/lint.rs` (`resolve_contained_path` and `ScultaMeta::read_from_path` sidecar checks around lines 1413–1435), and `sculta-doc/src/session.rs` (dependency hash re-checks and sidecar/lockfile reads around lines 179, 192, and 1104).
  - Replace or gate `SystemTime::now()` (`sculta-doc/src/world.rs:130`) and `Instant::now()` (`sculta-doc/src/world.rs:485`) via `Clock`.
  - Expose existing pure-memory exporters from `sculta-doc/src/render.rs` (`export_pdf_with_options`, `export_svg`, `render_png_proof`) directly to WASM bindings; gate atomic tempfile writes using `std::process::id()` (`sculta-doc/src/render.rs:558`) plus `clap`, `sculta-doc/src/main.rs`, and `sculta-doc/src/bench.rs` behind `native`/`cli`.
  - Gate `bundled-fonts` (`2.2 MB` OFL fonts + `9.6 MB` `typst-assets/fonts`; current native stripped release binary is `45 MB` per [./01-sculta-doc-brief.md](./01-sculta-doc-brief.md)).
- **Size & Trade-offs:** Because Typst `0.15.1` pulls ICU tables, Krilla, Hayro, and `wasmi`, expect roughly ~5–10 MB Brotli WASM even with fonts externalized (comparable to `typst.ts`) — well suited to a dedicated playground or client-side preview, not tiny page embeds.

### 3.2 `Sculta-2D` (Stage 2 Day-1 Clean — Highest Leverage — [./02-sculta-2d-brief.md](./02-sculta-2d-brief.md))

- **Why Start WASM Discipline Here:** Stage 2 builds the shared `sculta-scene2d` and `sculta-route` crates beneath `sculta-2d`. Keeping those crates pure-memory from Day 1 gives **`Sculta-2D`, `Sculta-EDA`, and `Sculta-Viz`** browser WASM support with minimal extra work.
- **Day-1 Design Rules:**
  - Pure-Rust stack (`cosmic-text`, Cassowary/linear solver, Hanan/A* router, `rstar`, `usvg`/`resvg`/`tiny-skia`, R2010 ASCII `dxf`) with zero C-sys dependencies.
  - Initialize `cosmic-text` strictly from injected font slices (never invoke system `fontdb` discovery on `wasm32`).
  - Route `import_proj("part_ortho.svg")` through `AssetStore` so **3D `sculta` WASM → `Sculta-2D` WASM** chains end-to-end inside a single browser tab.
  - Return all outputs (`.svg`, `.dxf`, `.pdf`, `.png`, `.sculta-meta.json`, `LintReport`, `SourceProvenance` conflict spans) strictly as in-memory bytes/JSON.
- **Target Payoff:** Closest footprint to original 3D `sculta` (~1–3 MB Brotli excluding fetched fonts), making `sculta-2d-wasm` the strongest candidate for the suite's **first browser playground** and `npx` zero-install WASM MCP package.

### 3.3 `Sculta-EDA` (Stage 3A — [./03-stage3-portfolio-briefs.md](./03-stage3-portfolio-briefs.md) · [./12-sculta-eda-architecture-notes.md](./12-sculta-eda-architecture-notes.md))

- **Stack Fit:** Inherits `sculta-scene2d` + `sculta-route` for **schematics and board proof renders**, keeping `sculta-route` clean of multi-layer PCB routing. Phase **`3A.1` (v1)**—typed part catalog resolution, `Semantic Netlist IR` ERC, 2.5D placement + bidirectional `keepouts_3d` with 3D `sculta`, Specctra `.dsn`/deterministic-UUID `.kicad_pcb` export, SPICE/SVG/PNG proofs, and Stage 4 DRC/physics-proxy auditing—is 100% pure Rust and WASM-ready from Day 1.
- **Phase `3A.2` & Key WASM Detail:** `3A.2` (v2) adds the dedicated pure-Rust physics-critical pre-router, Pathfinder general PCB router, and 2.5D pour engine for full zero-install browser routing. Package standard symbol/footprint libraries as compact read-only bundles fetched lazily into `AssetStore` rather than scanning local KiCad install paths. Keep optional external Specctra/Freerouting and the `kicad-cli` verification oracle native/CI-only.
- **Browser Payoff:** Enables a zero-install in-browser hardware loop where `Sculta-EDA` WASM runs ERC/DRC + physics-proxy checks and exchanges `keepouts_3d` ↔ `board_outline` straight with **3D `sculta` WASM** in the same tab to cut matching enclosure ports, then packages Gerbers + `.kicad_*` + `.step` for download.

### 3.4 `Sculta-Viz` (Stage 3C — Two-Layer Browser Model — [./08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md))

Keep authoring and published viewing strictly separated so readers never pay a WASM tax:

1. **Authoring / Live Re-Solving (WASM):** Compiles Tier 1 Vega-Lite JSON + Tier 2 scientific modality packs (`stat`, `field`, `multi`, `geo`) + deterministic Tufte lints (`SCALE_INTEGRITY`, `EVIDENCE_COMPLETENESS`, `PERCEPTUAL_ENCODING`, `DATA_INK_HYGIENE`) over in-memory CSV/JSON/Arrow slices via `AssetStore` (~1.5–3.5 MB Brotli excluding fonts).
2. **Published Interactive Web Widgets (Zero WASM):** Consistent with [./08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md) §3.3, exported interactive charts embed the exact static SVG + accessible HTML `<table>` + inline JSON + `< 8 KB` zero-dependency ES runtime.
- **Integration Boundaries:** Keep data ingestion at tidy CSV/JSON/Arrow slices so browser hosts bridge `duckdb-wasm` in JS rather than statically linking C++ DuckDB into Rust WASM. Run High-N hybrid vector/raster plots (`10k–1M` points) inside a Web Worker with explicit memory guards for 32-bit WASM address space.

---

## 4. Explicit Non-Goals & Deferred Scope

- No Rust/Nix code edits, `wasm-bindgen` crates, or WASM builds in this planning step.
- No static linking of C/C++ `duckdb` or `rusqlite` into Rust `wasm32-unknown-unknown` (`sculta-slice` stays a JS-side host bridge in browsers).
- No native `.mp4`/`.webm` video encoding inside WASM (if `Sculta-Motion` later targets browsers, prefer WebCodecs `VideoEncoder`).
- `Sculta-Motion`, `Sculta-Stage`, and `Sculta-Web` are outside this 4-variant outline and remain untouched in their existing briefs.
- No edits to `README.md`, `AGENTS.md`, or `docs/00`–`09` until concurrent doc work settles.

---

## 5. Suggested Phasing & Open Refinement Questions

| Phase | Trigger / Placement | Scope |
| :---: | :--- | :--- |
| **1. Index & Lock Rules** | After concurrent hot doc work settles (before Stage 2 code begins) | Link this doc from `README.md`, `AGENTS.md`, and [./00-suite-charter.md](./00-suite-charter.md); decide open questions below. |
| **2. Stage 2 Build Gate** | During `Sculta-2D` Phase 2.1 | Land `sculta-core` `native`/pure-memory split + `AssetStore`/`Clock` seams and add `cargo check --target wasm32-unknown-unknown --no-default-features` across `sculta-core`, `sculta-scene2d`, `sculta-route`, and `sculta-2d`. |
| **3. First WASM Ship** | Post-Gate 2 | Build `sculta-2d-wasm` + reusable Web Worker JS bridge (and optional `npx` WASM MCP wrapper), proving the shared contract on the smallest high-leverage crate first. |
| **4. Backport & Inherit** | Stage 2.x / Stage 3A & 3C | Backport `Sculta-Doc` to `AssetStore`/`Clock`/`bundled-fonts` for `sculta-doc-wasm`; `Sculta-EDA` and `Sculta-Viz` inherit `sculta-scene2d` + the shared Worker harness automatically. |

**Open Questions for Future Refinement:**

1. Should `Sculta-Doc` offer a lighter `svg-lint-only` WASM Cargo feature (omitting `typst-pdf`/`krilla` when only live SVG preview + Frame linting is needed)?
2. For `Sculta-Doc` (and dense `Sculta-Viz` plots), ship single-threaded `rayon` fallback (no COOP/COEP headers required) or add an optional `wasm-bindgen-rayon` build variant?
3. How should `AssetStore` handle `.sculta-lock.json` immutability checks and `REPRODUCIBILITY` diagnostics inside ephemeral browser sessions (read-only snapshot vs. IndexedDB/OPFS persistence)?
4. Which minimal KiCad symbol/footprint subset belongs in `Sculta-EDA`'s initial lazy-loaded browser bundle to stay compact?
