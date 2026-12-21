# Stage 2, Phase 2.3 Implementation Spec — `Sculta-2D` Domain Packs (`arch`, `plan`, `cad2d`, `wire`), DXF Export & 3D Bridge

- **Status:** Locked (Step 0 baseline on `main`; ready for `M1`–`M4` execution)
- **Umbrella Spec Refs:** [`docs/00-suite-charter.md`](./00-suite-charter.md), [`docs/02-sculta-2d-brief.md`](./02-sculta-2d-brief.md), [`docs/13-sculta-2d-phase21-spec.md`](./13-sculta-2d-phase21-spec.md), [`docs/14-sculta-2d-phase22-spec.md`](./14-sculta-2d-phase22-spec.md)
- **Integrity Mode:** `development`
- **Repository Target:** `sculta-variants/sculta-2d` (`AGPL-3.0-only`, submodule `sculta-2d/`). Zero edits to `sculta-core/` or `sculta-doc/`. Zero new external crates (`--locked`, `WASM_TREE_CLEAN`).

---

## 1. Goal & Scope Boundaries

Extend the shipped Phase 2.2 `Sculta-2D` engine (`sculta-2d @ 368b850`, `figure` pack, Hanan A\* router + parallel bus bundling, hierarchical Sugiyama layered seeder, `rstar` multi-slot labeler) with the remaining **four domain packs** (`arch`, `plan`, `cad2d`, `wire`), a **zero-dependency pure-Rust R2010 (`AC1024`) ASCII DXF writer**, the sandboxed **`import_proj()` 3D `sculta` bridge** via `sculta_core::host::AssetStore`, **pack-scoped lazy topics** solving `FU-012 P3-F` (`< 250` grammar lexical tokens), the **`solver.rs:3112` `usize::MAX` saturating rank guard**, and an automated **`Sculta-2D -> Sculta-Doc` handoff integration test** (`FU-012 P3-1`).

### Explicit Non-Goals (Deferred)

- 25-task Gate 2 benchmark suite and independent external `usvg`/`resvg` SVG oracle → **Phase 2.4**.
- Flipping `sculta_2d` from `"planned"` to `"built"` in [`docs/language-map.json`](./language-map.json) and `query_language_map.py` polish (`FU-007`) → **Phase 2.4**.
- `sculta-core` edits (`FU-009` `figure_contract`/`QaGates` on `ScultaMeta`, `FU-010` `sculta-mcp` `-32600` / non-Unix `FsAssetStore`) → next coordinated `sculta-core` release.
- Browser WASM JS/Worker bridge and `Sculta-Doc` WASM backport (`FU-002`) → post-Gate 2.
- Remaining low-risk `FU-012` Phase 2.2 P3s (`FU-008` cross-axis tall-child overlap, `P3-R`/`P3-S`/`P3-T`/`P3-O′`/`P3-C′`/`P3-B`/`P3-H`/`P3-2`) and `FU-011` owner-only ACLs/umask → remain deferred unless encountered directly during pack integration.
- Artistic/character illustration, legacy `.dwg`/`.ai`/`.fig` round-tripping, interactive GUI canvases, and styled responsive web pages (Stage 3E `Sculta-Web`).

---

## 2. Locked Architectural Contracts

### 2.1 Generalized LL(1) Sub-Turing Grammar (`Sculta-Pipe` v0.2, `< 250` Lexical Tokens)

Unifying declarations, bare pack items, and edge verbs eliminates per-pack grammar growth so `inspect(topic="grammar")` stays strictly `< 250` lexical tokens across all 5 packs (both raw EBNF and full serialized JSON):

```ebnf
program = stmt* EOF
stmt = directive | decl | edge | item
directive = (pack|units|theme|canvas|layout)(args?)
decl = ID = expr pipe* ({ stmt* })?
item = expr pipe*
pipe = | ID(args?)
edge = (route|arrow|flow|flow_link)(endpoint -> endpoint (, named)*)
expr = ID(args?)
endpoint = ID(.ID)?
args = arg (, arg)* ,?
arg = (ID=)? val
named = ID=val
val = STR | NUM | BOOL | endpoint | [(val (, val)* ,?)?]
# comment: #..EOL; escapes: \" \n \t \\ (no \r); no trailing comma in edge
# rejected: for while if else fn def let mut return
```

- **Lexical/AST notes:** Reuses `[a, b]` list syntax (no tuple syntax), supports `Value::PortRef(node_id, port)` (`endpoint` inside `val`, e.g., `dim(lab.north_wall, label="4.50 m")` and `dim_linear(from=p.bore_a, to=p.bore_b)`), and supports negative numeric literals (`-12.5`). Any statement head matching `pack|units|theme|canvas|layout` parses as a directive; `route|arrow|flow|flow_link` parses as an edge statement; `ID = ...` parses as a declaration (with optional `{ stmt* }` container body checked statically by pack semantics); any other `ID(...) pipe*` parses as a bare `Stmt::Item` (subsuming bare `callout(...)` while remaining backward-compatible with `figure` pack syntax).
- **Pack-scoped lazy topics:** `AVAILABLE_TOPICS = ["grammar", "recipes", "primitives", "themes", "lints", "sidecars", "pack:figure", "pack:arch", "pack:plan", "pack:cad2d", "pack:wire"]`. MCP `inspect.topic` enum updates accordingly while keeping total MCP schema tokens strictly `<= 950` (`~536` target).
- **Pack-scoped verbs:** `flow(...)` is valid in `arch` (and rejected with a helpful hint in other packs); `flow_link(...)` is valid in `wire`; `route(...)` and `arrow(...)` remain valid in `figure`, `arch`, and `wire`.

### 2.2 World Units vs. Render Space (`Scene2D.unit_scale`)

- **Supported units:**
  - `"px"` → `unit_scale = 1.0`
  - `"pt"` → `unit_scale = 1.0` (SVG `pt` units)
  - `"mm"` → `unit_scale = (96.0 / 25.4) * sheet_scale` (`"1:1"` = `3.779527559 px/mm`, `"1:2"` = `1.88976378`, `"1:5"` = `0.75590551`, `"2:1"` = `7.55905512`)
  - `"m"` → `unit_scale = 80.0` px/m drafting scale
  - `"in"` → `unit_scale = 96.0` px/in
- **Single internal coordinate space:** Every rectangle, port, edge polyline, label box, and `SceneGraphic` stored inside `Scene2D` lives in **render space (`px`/`pt`)** so `cosmic-text`, `HananAStarRouter`, `rstar` label placement, universal `lint_scene`, and `usvg`/`tiny-skia` PNG proofs work uniformly with zero Phase 2.1/2.2 regression (`"px"`/`"pt"` at `unit_scale = 1.0` stay bit-identical).
- **Physical projections:** Pack physical lints (`plan` clearances/BFS/door swings, `cad2d` wall thickness/sheet fit), `build_sculta_meta` (`bounds`, `safe_zones`, and `semantic_anchors` `bbox`/`center`/`ports` in declared `scene.units`), and `render_dxf` divide render coordinates by `scene.world_scale()`.
- **SVG units:** Emit `width="Wpx" height="Hpx" viewBox="0 0 W H"` for `"px" | "mm" | "m" | "in"` (attaching `data-sculta-units="..."` and `data-sculta-unit-scale="..."` for physical units `"mm" | "m" | "in"`), and `width="Wpt" height="Hpt"` for `"pt"`. Keep `"px"` and `"pt"` SVG output 100% byte-identical to Phase 2.2.

### 2.3 Extended `Scene2D` IR & `SceneGraphic` Primitives (`sculta-scene2d`)

- **`NodeKind`:** existing `Box`, `Node`, `Group`, `Zone`, `Callout` plus:
  - `arch`: `Service`, `Store`, `Queue`, `Actor`
  - `plan`: `Room`, `Corridor`, `Wall`, `Fixture`
  - `wire`: `Screen`, `Header`, `Nav`, `FormField`, `Btn`, `Modal`
  - `cad2d`: `Projection`
  - `NodeKind::is_container()` returns `true` for `Group | Zone | Room | Corridor | Screen | Modal`.
- **`SceneGraphic`:** `Line`, `Polyline`, `Arc`, `Circle`, `Dimension { kind: Linear | Radial, ... }`, and `Text` — all carrying `id`, `layer`, stroke/fill/dash style, and `SourceProvenance`.
- **Layer 3 silhouettes (`render.rs`):** cylinder cap accent for `Store`, double vertical end-bars for `Queue`, top badge bar for `Actor`, dashed trust-boundary border for `Zone`, crisp architectural walls for `Room`/`Corridor`, solid dark wall fill for `Wall`, dashed subtle footprint for `Fixture`, clean wireframe window frame + title bar for `Screen`/`Modal`, crisp wireframe controls for `Header`/`Nav`/`FormField`/`Btn`, and clean borderless anchor container for `Projection`.
- **`sculta-layer-graphics`:** Rendered deterministically (sorted by `id`) between edges/nodes and labels.

### 2.4 Zero-Dep Pure-Rust R2010 (`AC1024`) ASCII DXF Writer (`sculta-scene2d/src/dxf.rs`)

- Zero new external crates; 100% WASM-clean.
- Sections: `HEADER` (`$ACADVER = AC1024`, `$INSUNITS`: `mm -> 4`, `m -> 6`, `in -> 1`, `px|pt -> 0`), `TABLES` (`LAYER` table listing all used layers in sorted order), `ENTITIES`, `EOF`.
- Exact 7 supported brief entities: `LINE`, `LWPOLYLINE`, `ARC`, `CIRCLE`, `TEXT`/`MTEXT`, `DIMENSION`, and declared `LAYER` entries.
- Render-space Y-down `(x, y)` maps to physical Y-up world coordinates `(x / s, (scene.height - y) / s)`, converting arc angles to CCW Y-up degrees `[0, 360)`.
- Deterministic sequential hex handles starting at `100`, finite-coordinate validation returning `Err(RenderError::InvalidScene(...))`, and a pure-Rust `parse_dxf_summary(&str) -> Result<DxfSummary, String>` validator for structural round-trip tests.
- Wired into `session.rs` (`ExportFormat::Dxf`), CLI `--out *.dxf`, and MCP `eval`/`export` alongside `<artifact>.dxf.sculta-meta.json`.

### 2.5 Sandboxed `import_proj()` 3D Bridge (`AssetStore`)

- Wire `Box<dyn AssetStore>` into `SceneSession` (default empty `MemoryAssetStore`; native CLI/MCP `--root <dir>` and `SCULTA_2D_ROOT` construct `FsAssetStore` using `sculta-core`'s hardened `openat`/`O_NOFOLLOW` jail — matching `sculta-doc`).
- `import_proj("part.svg", role="elevation"|"plan"|"section", x=NUM, y=NUM)` loads the SVG and optional `part.svg.sculta-meta.json` strictly through `AssetStore`, parses the SVG safely via `usvg::Tree::from_data` (zero raw XML passthrough; flattens geometry into `SceneGraphic::Polyline`/`Line` on layer `PROJECTION`), and exposes sidecar `semantic_anchors` as addressable ports (`part.<anchor>` plus `north`/`south`/`east`/`west`/`center`).
- Missing, escaped (`..`/drive/symlink), invalid-UTF8, or malformed SVG/sidecar assets emit Layer 1 `DiagnosticCode::AssetIntegrity` error (exit `3`).

---

## 3. Domain Pack Specifications (Layer 1 vs. Layer 2)

All diagnostics map strictly onto the existing 25 canonical `sculta-core` `DiagnosticCode`s (`sculta-core @ 5d025df` untouched).

| Pack | Primitives & Key Arguments | Layer 1 Errors (`exit 3`, CoW Rollback) | Layer 2 Warnings (Soft Hygiene) |
| :--- | :--- | :--- | :--- |
| **`arch`** | `zone(trust=...)`, `service(replicas=, ha=, spof=)`, `store`, `queue`, `actor`, `flow(src -> dst, protocol=, encrypted=, label=, role=)` | Cross-trust-boundary `flow` with `encrypted=false` or undeclared (`EvidenceCompleteness`); declared `spof=false`/`ha=true` with `replicas <= 1` (`EvidenceCompleteness`); universal `OVERCONSTRAINED`/`COLLISION`/`UNCONNECTED`/`CLIPPING`/`CONTRAST` | Cyclic service dependency (`EvidenceCompleteness`); port fan-out `> 4` (`Clearance`); orphan empty `zone` (`DataInkHygiene`); unlabeled flow (`EvidenceCompleteness`) |
| **`wire`** | `screen(device="desktop"\|"tablet"\|"mobile", w=, h=)`, `modal`, `header`, `nav`, `form_field`, `btn(focus_order=)`, `flow_link(src -> dst, label=)` | Interactive target (`btn`/`form_field`) `< 44×44 px` / `33×33 pt` (`Clearance`); text truncation (`Overflow`); child outside `screen`/`modal` (`Clipping`); sibling overlap (`Collision`); WCAG `Contrast` | `focus_order` reading-order inversion (`Alignment`); adjacent interactive target gap `< 8 px` (`NearGap`) |
| **`plan`** | `room(min_area=, max_area=, target_area=)`, `corridor(min_width=)`, `wall`, `fixture`, `door(between=[a,b]\|on=a, side=, at=, width=, swing=, egress=)`, `window(on=, side=, at=, width=)`, `dim(...)` | Non-adjacent or undersized shared wall for `door` (`Unconnected`); `door` `< 0.81 m` or `corridor` `< min_width` (default `0.91 m`) (`Clearance`); quarter-circle hinged door-swing occlusion against fixtures or opposing swings (`Collision`); inflated-radius (`0.38 m` radius, `0.10 m` grid) BFS egress reachability from `egress=true` doors (`Unconnected`/`Clearance`); declared `min_area`/`max_area` breach (`EvidenceCompleteness`) | Missing `egress=true` exterior door (`EvidenceCompleteness`); soft `target_area` drift `> 10%` (`EvidenceCompleteness`) |
| **`cad2d`** | `canvas(sheet="A4"\|"A3"\|"Letter", scale="1:1"\|"1:2"\|"1:5"\|"2:1")`, `poly(points=, closed=, fillet=, layer=)`, `arc`, `hole(cx=, cy=, d=\|r=, min_wall=)`, `fillet`, `centerline`, `hatch(target=, pattern="ansi31"\|"cross", spacing=)`, `dim_linear`, `dim_rad`, `import_proj` | Open contour when `closed=true` (`Unconnected`); self-intersecting profile (`Collision`); hole outside profile or `< min_wall` (default `1.5 mm`) (`Clipping`/`Clearance`); invalid/escaped/malformed `import_proj` (`AssetIntegrity`); sheet margin overflow (`Clipping`); contradictory explicit dimension value (`EvidenceCompleteness`); fillet radius `> 0.5 × min adjacent edge` (`Overconstrained`/`Clearance`) | Duplicate redundant dimension (`DataInkHygiene`); circular `hole` lacking `centerline` (`EvidenceCompleteness`) |

---

## 4. Ordered Milestones, Verification & Effort

| Milestone | Deliverable | Key Gate Checks |
| :--- | :--- | :--- |
| **Step 0** | Commit `docs/15-sculta-2d-phase23-spec.md` locally; initialize `.t3/teamwork/stage2-phase23/` | Signed `-s` commit on `main`, clean tree |
| **`M1A`** | `sculta-scene2d`: extended `NodeKind`, `SceneGraphic`, `unit_scale`/`world_scale()`, Layer 3 silhouettes, SVG `data-sculta-units`, scaled `build_sculta_meta`, zero-dep `dxf.rs` + `parse_dxf_summary` | `fmt`, default + `wasm32` `clippy -D warnings`, workspace default + `--no-default-features` tests, `WASM_TREE_CLEAN` |
| **`M1B`** | `sculta-2d`: generalized LL(1) grammar (`Sculta-Pipe` v0.2, `Value::PortRef`, negative numbers), `pack` dispatch, `AssetStore` (`--root`/`SCULTA_2D_ROOT`) + `ExportFormat::Dxf`, pack-scoped lazy topics (`< 250` grammar tok, `<= 950` MCP tok), `solver.rs:3112` `usize::MAX` saturating rank guard | All `M1A` checks + `cli` feature clippy + budget assertions + independent **Critic (`codex`) + Challenger (`claudeAgent`)** audit |
| **`M2`** | Parallel **`arch`** (`crates/sculta-2d/src/arch.rs`) + **`wire`** (`crates/sculta-2d/src/wire.rs`) packs + tests + recipes | Clean & failing lint tests per pack, SVG/PNG proofs + independent **Critic + Challenger** audit |
| **`M3`** | Parallel **`plan`** (`crates/sculta-2d/src/plan.rs`: BFS egress, clearance, door swings) + **`cad2d`** (`crates/sculta-2d/src/cad2d.rs`: contours, holes, fillets, hatch, dims, `import_proj()`, DXF) + tests + recipes | Physical unit math, BFS/door-swing/DXF structural round-trips, `import_proj` traversal rejection + independent **Critic + Challenger** audit |
| **`M4`** | End-to-end hardening: `< 50 ms` warm release perf across all 5 packs, automated `Sculta-2D -> Sculta-Doc` (`FU-012 P3-1`) and 3D `sculta`-style projection -> `cad2d` tests, `WASM_TREE_CLEAN`, fresh **Final Critic (`codex`) + Final Challenger (`claudeAgent`)**, umbrella integration (`make check && make check-local`) | All checks exit `0`, unanimous `PASS`, local signed `-s` commits (no push) |

### Follow-Up Triage

| ID | Disposition | Target / Reason |
| :--- | :--- | :--- |
| `FU-012` (`P3-F`, `solver.rs:3112`, `P3-1`) | **Incorporate** | `M1B` (generalized LL(1) grammar `< 250` tok + `saturating_add` rank guard) & `M4` (automated `Sculta-2D -> Sculta-Doc` test) |
| `FU-012` (remaining P3s) | **Defer** | Low-risk polish outside Phase 2.3 scope |
| `FU-009` / `FU-010` | **Defer** | Keep `sculta-core @ 5d025df` untouched in Phase 2.3 |
| `FU-007` | **Defer** | Flip `sculta_2d` in `docs/language-map.json` at Phase 2.4 Gate 2 |
| `FU-002` / `FU-005` / `FU-006` / `FU-011` / `FU-013` | **Defer** | Unrelated milestones / later stages |

### Calibrated Effort (`147` Local `sculta-variants` Sessions)

- **Tier & Parallelism:** `XL` (`M1A -> M1B` foundation, then parallel `M2` and `M3` workers on `antigravity / gemini-helium` escalating to `gemini-4-neon`, plus native `claudeAgent / claude-opus-5-5` and `codex / gpt-6.3-astra` gates; Google 3P pool excluded while `RED`).
- **Active Agent Time (`P50–P85`) + Waits:** `95–175m` active wall time (`+5–10m` CI/builds, `+review/push`).
- **Turns & Context Budget:** `~320–580` total LLM calls across threads; `< 200k` peak ctx/worker via sharding.
- **Token Range (`P50–P85`) & Variance Drivers:** Output+think `600k–1.35M`, Fresh `9–22M`, Cache `70–165M` *(drivers: `plan` BFS/door-swing geometry and `cad2d` fillet/contour/DXF edge cases)*.

### Re-Plan Triggers

- `inspect(topic="grammar")` raw EBNF or full serialized JSON reaches `>= 250` lexical tokens.
- `sculta-2d` MCP schema exceeds `950` tokens.
- `usvg::Tree::from_data` flattening cannot preserve needed projection lines cleanly without external dependencies.
- Dense fixtures in any of the 5 packs exceed `50 ms` warm release render+lint.
- Three failed audit refine cycles, `BLOCKED` verdict, or provider quota exhaustion blocking non-author review.
