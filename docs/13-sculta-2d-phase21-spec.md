# Stage 2, Phase 2.1 Implementation Spec — `Sculta-2D` Vertical-Slice Foundation

- **Status:** Locked (Step 0 baseline on `main`; ready for `M1`–`M4` execution)
- **Umbrella Spec Refs:** [`docs/00-suite-charter.md`](./00-suite-charter.md), [`docs/02-sculta-2d-brief.md`](./02-sculta-2d-brief.md), [`docs/08-viz-tufte-and-web-plan.md`](./08-viz-tufte-and-web-plan.md) §2.4 & §5, [`docs/11-wasm-browser-target-plan.md`](./11-wasm-browser-target-plan.md)
- **Integrity Mode:** `development`
- **Repository Target:** Independent repo `sculta-variants/sculta-2d` (`AGPL-3.0-only`), attached as submodule `sculta-2d/` alongside updated `sculta-core/`

---

## 1. Goal & Scope Boundaries

Deliver the first vertically verifiable `Sculta-2D` slice: a pure-Rust, WASM-ready, Sub-Turing `Sculta-Pipe` 2D figure compiler backed by the shared narrow-waist crates (`sculta-scene2d`, `sculta-route`), a linear constraint solver (`kasuari`) with exact deletion-based Minimal Unsatisfiable Subset (`MUS`) conflict attribution, a Day-1 Layer 3 craft floor, universal and Tufte structural lints, atomic CoW `tx` rollback, a 4-tool MCP server (`< 1,000` schema tokens), a uniform CLI (`exit 0/1/2/3`), and verified `.sculta-meta.json` handoff into `sculta-doc`.

### In Scope (Phase 2.1)

- **`M1` (`sculta-core`):** Pure-memory default vs. default-on `native` feature split (`sculta-mcp`, `sculta-meta`, `sculta-core`), `AssetStore` + `Clock` traits (`MemoryAssetStore`, `FsAssetStore`, `FixedClock`, `SystemClock`), 4 planned Tufte `DiagnosticCode` variants (`SCALE_INTEGRITY`, `EVIDENCE_COMPLETENESS`, `PERCEPTUAL_ENCODING`, `DATA_INK_HYGIENE`), pure-math CVD/grayscale simulation helpers, and standalone `FigureContract`/`QaGates` types.
- **`M2` (`sculta-2d` workspace bootstrap + narrow waist):** 3-crate Cargo workspace (`crates/sculta-scene2d`, `crates/sculta-route`, `crates/sculta-2d`), typed `Scene2D` IR with `SourceProvenance`, `cosmic-text` measurement strictly from injected OFL font slices (IBM Plex Sans + JetBrains Mono subset), Day-1 Layer 3 themes (`clean-light`, `clean-dark`, `blueprint`), `rstar` collision/clipping/repulsion, CVD contrast checks, deterministic SVG + `tiny-skia` PNG proof + `.sculta-meta.json` emitters, and `sculta-route` trait boundary + `OrthogonalStubRouter`.
- **`M3` (`Sculta-Pipe` compiler & `figure` pack basics):** Unambiguous LL(1) CFG lexer/parser, separate static Type-1 semantic pass (`total_bounded`, flat-first v1.0), `kasuari` linear constraint solver with exact deletion-based MUS `OVERCONSTRAINED` conflict attribution, `figure` pack primitives (`box`, `node`, `group`, `zone`, `callout`, `arrow`/`route`), and `EVIDENCE_COMPLETENESS` exact node-ID + directed `(source_id, target_id)` inventory parity + arrow-semantics warnings.
- **`M4` (CLI/MCP shell, tests & umbrella wiring):** Feature-gated `native`/`cli`/`bundled-fonts` split, 4-tool MCP server (`<= 950` schema tokens), uniform CLI (`eval`, `inspect`, `export`, `mcp`), lazy `inspect(topic=...)` (`grammar` `< 250` lexical tokens, `recipes`, `primitives`, `themes`, `lints`, `sidecars`), integration tests, live `sculta-2d -> sculta-doc` `.sculta-meta.json` handoff check, submodule attachment, and `Makefile` `check-local` updates.

### Explicit Non-Goals (Deferred)

- Hanan/visibility A* obstacle-avoiding orthogonal router, Sugiyama hierarchical rank seeder implementation, bus bundling, and `rstar` multi-slot label-anchor solver → **Phase 2.2**.
- `arch`, `plan` (BFS egress/clearance/door swings), `cad2d` (R2010 ASCII DXF + 3D `sculta` `import_proj()`), and `wire` domain packs → **Phase 2.3**.
- 25-task Gate 2 benchmark suite and independent SVG oracle → **Phase 2.4**.
- `sculta-2d-wasm` `wasm-bindgen`/Web Worker JS bridge and `Sculta-Doc` WASM backport (`bundled-fonts`, `svg-lint-only`, `rayon` fallback) → **post-Gate 2** ([`docs/11-wasm-browser-target-plan.md`](./11-wasm-browser-target-plan.md) §5).
- Adding a `figure_contract` field directly onto `ScultaMeta` struct → deferred until the next coordinated `sculta-core` release push to preserve backward compatibility with `sculta-doc` struct literals.
- Bounded `for` / non-recursive `template` unrolling syntax → deferred flat-first per [`docs/02-sculta-2d-brief.md`](./02-sculta-2d-brief.md) §8 Open Question 3.

---

## 2. Locked `Sculta-Pipe` 2D v0.1 Grammar (Unambiguous LL(1) CFG)

Surface syntax is strictly Type 2 (unambiguous LL(1) recursive descent) with evaluation computability `total_bounded` (zero loops, recursion, mutable reassignment, or branching on solved coordinates). Type-1 checks (ID uniqueness, port validity, cycle detection, positive dimensions, pack/theme allowlists) live in the separate static semantic pass (`sema.rs`).

```ebnf
program      := stmt* EOF
stmt         := directive | decl | edge_stmt | callout_stmt
directive    := ('pack' | 'units' | 'theme' | 'canvas') '(' arg_list? ')'
decl         := IDENT '=' expr pipe_chain*
              | IDENT '=' ('zone' | 'group') '(' arg_list? ')' pipe_chain* '{' stmt* '}'
pipe_chain   := '|' IDENT '(' arg_list? ')'
edge_stmt    := ('route' | 'arrow') '(' endpoint '->' endpoint (',' named_arg)* ')'
callout_stmt := 'callout' '(' arg_list? ')' pipe_chain*
expr         := IDENT '(' arg_list? ')'
endpoint     := IDENT ('.' IDENT)?
arg_list     := arg (',' arg)* ','?
arg          := (IDENT '=')? value
named_arg    := IDENT '=' value
value        := STRING | NUMBER | BOOL | IDENT | '[' (value (',' value)* ','?)? ']'
```

- **Lexical rules:** `#` starts a line comment; `STRING` uses double quotes with `\"`, `\n`, `\t`, `\\` escapes; `NUMBER` accepts optional leading `-`, digits, and optional `.digits`; `BOOL` is `true` or `false`; reserved control-flow words (`for`, `while`, `if`, `else`, `fn`, `def`, `let`, `mut`, `return`) are rejected explicitly with a Sub-Turing diagnostic message.
- **Grammar disclosure budget:** `inspect(topic="grammar")` stays strictly `< 250` lexical tokens.

### Supported `figure` Pack Primitives & Constraints (Phase 2.1)

- **Directives:** `pack("figure")`, `units("px" | "pt")`, `theme("clean-light" | "clean-dark" | "blueprint")`, `canvas(w=..., h=..., pad=...)`.
- **Entities:** `box`, `node`, `group`, `zone`, `callout` (all accept positional or named `label`, optional `sublabel`, `w`, `h`, `pad`, `ports`, `dashed`). Future packs (`arch`, `plan`, `cad2d`, `wire`) emit a clear Phase 2.3 diagnostic.
- **Named ports:** `north`, `south`, `east`, `west`, `center`.
- **Pipe constraints:** `east_of`, `west_of`, `north_of`, `south_of` (optional `gap`, `flush=bool`), `align_x`, `align_y`, `align_left`, `align_right`, `align_top`, `align_bottom`, `flush(target)`, `inside(target, pad=...)`.
- **Edges:** `route(src -> dst, ...)` and `arrow(src -> dst, ...)` with optional `id`, `label`, `role="assoc"|"flow"|"causal"`, `style="solid"|"dashed"|"dotted"`, `bidirectional=bool`.

---

## 3. Locked `sculta-core` (`M1`) API Contract

1. **Feature split (`default = ["native"]`):**
   - `sculta-mcp`: gate `std::io` imports and `serve_stdio` behind `#[cfg(feature = "native")]`. Keep `handle_jsonrpc_value`, `McpBackend`, `ToolDef`, `ToolCallResult`, `ExitCode`, `estimate_schema_tokens`, `validate_tool_suite` unconditional.
   - `sculta-meta`: gate `std::fs`, `MetaError::Io`, `From<std::io::Error>`, `read_from_path`, `write_to_path`, and `write_for_artifact` behind `#[cfg(feature = "native")]`. Add pure-memory `from_json_str` / `to_json_string` on `ScultaMeta` and `VersionLockFile`.
   - `sculta-core`: `default = ["native"]`, `native = ["sculta-mcp/native", "sculta-meta/native"]`, referencing `sculta-mcp` and `sculta-meta` with `default-features = false`.
2. **Host abstraction (`sculta_core::host`):**
   - `AssetError { NotFound(String), OutsideRoot(String), Io(String) }`.
   - `AssetStore` trait: `read_bytes(&self, rel_path: &str) -> Result<Vec<u8>, AssetError>`, default `read_sidecar_json(&self, artifact_rel_path: &str) -> Result<Option<String>, AssetError>`, default `list_paths(&self) -> Vec<String>`.
   - Implementations: `MemoryAssetStore` (traversal/absolute rejection via `OutsideRoot`) and `#[cfg(feature = "native")] FsAssetStore` (canonicalized root-jail check against `..` and symlink escape).
   - `Clock` trait: `utc_date(&self) -> String` (`YYYY-MM-DD`), `elapsed_ms(&self) -> Option<u64>`.
   - Implementations: `FixedClock` (deterministic) and `#[cfg(feature = "native")] SystemClock` (Howard Hinnant civil-from-days UTC conversion, zero extra crates).
3. **Diagnostic codes (`sculta-lint`):**
   - Append `ScaleIntegrity` (`"SCALE_INTEGRITY"`), `EvidenceCompleteness` (`"EVIDENCE_COMPLETENESS"`), `PerceptualEncoding` (`"PERCEPTUAL_ENCODING"`), `DataInkHygiene` (`"DATA_INK_HYGIENE"`), keeping all 21 prior variants intact (25 total).
   - Add `CvdKind::{Grayscale, Protanopia, Deuteranopia, Tritanopia}`, `simulate_cvd_rgb`, and `min_cvd_contrast_ratio` using standard Viénot linear-RGB 3×3 matrices and WCAG relative luminance.
4. **Standalone `FigureContract` (`sculta-meta`):**
   - Add `QaGateStatus` (`"PASS" | "FAIL" | "NOT_VERIFIED"`), `QaGates { data_geometry, visual, formats }`, and `FigureContract` matching [`docs/08-viz-tufte-and-web-plan.md`](./08-viz-tufte-and-web-plan.md) §2.3 with `validate()`.
   - Preserve existing `ScultaMeta` struct fields verbatim so `sculta-doc` struct literals compile under both `make check` and `make check-local`.

---

## 4. Workspace Architecture & Pinned Dependencies (`sculta-2d`)

| Crate | Role | Default Features | Key Pinned Dependencies |
| :--- | :--- | :--- | :--- |
| `sculta-scene2d` | Narrow-waist typed 2D Semantic Scene IR, `SourceProvenance`, Day-1 Layer 3 themes (`clean-light`, `clean-dark`, `blueprint`), `cosmic-text` measurement, `rstar` lints + `repel_points_rstar`, CVD contrast check, SVG / PNG / `.sculta-meta.json` emitters | `["bundled-fonts"]` | `sculta-core` (`default-features = false`), `cosmic-text 0.19` (`default-features = false, features = ["swash", "no_std"]`), `usvg 0.47` & `resvg 0.47` (`default-features = false, features = ["text"]`), `tiny-skia 0.12`, `rstar 0.12` |
| `sculta-route` | Narrow-waist port/obstacle/route IR, `EdgeRouter` & `SugiyamaSeeder` traits, tunable `RouteConfig` weights, `OrthogonalStubRouter` (Phase 2.1 Z/L port-stub router + exact segment crossing counter) | none | `sculta-core` (`default-features = false`), `serde`, `serde_json` |
| `sculta-2d` | `Sculta-Pipe` lexer/AST/parser/sema, `kasuari` linear solver w/ deletion-based MUS `OVERCONSTRAINED` conflict attribution, `figure` pack compiler, pack lints, `SceneSession` CoW `tx`, 4-tool MCP (`<= 950` tok), CLI (`0/1/2/3`) | `["native", "cli", "bundled-fonts"]` | `sculta-scene2d`, `sculta-route`, `sculta-core`, `kasuari 0.4.13`, `clap 4` (optional, behind `cli`) |

- **Bundled OFL Font Subset (`crates/sculta-scene2d/assets/fonts/`):** `IBMPlexSans-{Regular,Medium,SemiBold,Bold}.otf`, `JetBrainsMono-Regular.ttf`, `OFL.txt` (zero system font discovery; `FontRegistry::from_slices` works identically on `wasm32-unknown-unknown`).
- **Four-Layer Quality Mapping:**
  - **Layer 1 (`error`, exit `3` rollback):** `OVERCONSTRAINED` (exact MUS lines), `COLLISION` (sibling node-on-node, label-on-label, label-on-unrelated-node), `CLIPPING`, `OVERFLOW` (fixed `w`/`h` smaller than measured glyph bounds), `UNCONNECTED`, WCAG `CONTRAST` (`< 4.5:1` normal / `< 3.0:1` large), `EVIDENCE_COMPLETENESS` exact node-ID + directed `(source_id, target_id)` inventory parity.
  - **Layer 2 (`warning`, no rollback):** `NEAR_GAP` (`0.1..6.0`), `CROSSING` (non-zero edge crossings), `LEGIBILITY` (font `< 9.0px`), `PERCEPTUAL_ENCODING` (CVD min contrast `< 3.0:1`), `EVIDENCE_COMPLETENESS` arrow-semantics (unlabeled `flow`/`causal` connectors or decorative `bidirectional=true` on `flow`/`causal`).
  - **Layer 3 (Day-1 craft floor):** Bundled `IBM Plex Sans` + `JetBrains Mono`, 3 WCAG-verified themes (`clean-light`, `clean-dark`, `blueprint`), proportional padding/radius rhythms, `inspect(topic="recipes")`.
  - **Layer 4:** Non-author blind visual review (deferred to Phase 2.4 Gate 2 panel).

---

## 5. Verification Matrix & Follow-Up Triage

### Acceptance Criteria

1. `make check` and `make check-local` pass with `0` warnings and `0` failures (`check-map` `AUDIT OK: 0 violations`).
2. `cargo check --workspace --target wasm32-unknown-unknown --no-default-features` passes on both `sculta-core` and `sculta-2d`.
3. `sculta-2d` MCP `validate_tool_suite(&tools, 950)` passes (`4` exact tools: `eval`, `inspect`, `tx`, `export`); `inspect(topic="grammar")` stays `< 250` lexical tokens.
4. Exact MUS `OVERCONSTRAINED` conflict attribution names only irreducible conflicting lines; strict CoW rollback writes zero partial files on exit `1`/`2`/`3`.
5. Live `sculta-2d export --out arch.svg` → `sculta-doc eval --root ... --out deck.pdf --json` handoff exits `0` with `0` errors and `0` warnings.
6. All commits are signed Conventional Commits; no remote pushes occur during execution.

### Follow-Up Triage

| ID | Summary | Disposition | Target / Trigger |
| :--- | :--- | :--- | :--- |
| `FU-002` | Triage browser WASM seams (`docs/11`) at Stage 2 kickoff | **Incorporate** | `M1`–`M4` (`native`/`cli`/`bundled-fonts` splits, `AssetStore`, `Clock`, `wasm32` check); `Sculta-Doc` WASM backport & JS Worker shell stay deferred per `docs/11` §5 |
| `FU-005` | Prepare `docs/10-research-whitepaper.md` for external publication | **Defer** | Revisit when preparing external submission or after Stage 1.6 + full Gate 1 `stratified-8` |
| `FU-006` | EDA follow-on note ("layer stack manager") | **Defer** | Revisit at Stage 3A `Sculta-EDA` kickoff ([`docs/12-sculta-eda-architecture-notes.md`](./12-sculta-eda-architecture-notes.md)) |
| `FU-007` | Polish `query_language_map.py` edge cases and negative tests | **Defer** | Revisit when updating `docs/language-map.json` statuses (`sculta-2d`/`scene2d`/`route` -> `built`) |

### Calibrated Effort Summary (`sculta-variants`, `n=128`)

- **Tier & Parallelism:** `L` decomposed into 4 `M`-sized milestones (`M1`–`M4`), 2 parallel workers per wave where disjoint, fresh cross-provider Critic + Challenger after each milestone.
- **Active Agent Time (`P50–P85`) vs. Waits:** `45–85m` active wall time + `5–15m` external waits (crate fetch, first compile, repo setup).
- **Turn & Context Budget:** `120–210` total LLM calls (`20–45` per thread; `80k–210k` peak ctx/thread).
- **Token Range (`P50–P85`):** `140k–290k` output+thinking tokens; `0.9M–2.2M` fresh input; `10M–24M` cache reads (~20% review overhead). *Main variance drivers:* `cosmic-text`/`usvg`/`resvg` feature hygiene on `wasm32-unknown-unknown` and MUS conflict-attribution ergonomics.

### Re-Plan Triggers

- Unexpected transitive OS dependency blocking `wasm32-unknown-unknown --no-default-features` in `cosmic-text` or `usvg`/`resvg`.
- Numerical instability/non-determinism in `kasuari 0.4.13` center alignment or shrink-wrap constraints.
- Local unpushed `sculta-2d` submodule breaking `make check`, `git status`, or `scripts/sync_site_data.py`.
- Three failed audit refine cycles or `BLOCKED` verdict on any milestone, or provider auth drop.
