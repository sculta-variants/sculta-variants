# Stage 2, Phase 2.2 Implementation Spec — `Sculta-2D` Hanan A\* Router, Sugiyama Seeder & Multi-Slot Labeler

- **Status:** Locked (Step 0 baseline on `main`; ready for `M1`–`M3` execution)
- **Umbrella Spec Refs:** [`docs/00-suite-charter.md`](./00-suite-charter.md), [`docs/02-sculta-2d-brief.md`](./02-sculta-2d-brief.md), [`docs/13-sculta-2d-phase21-spec.md`](./13-sculta-2d-phase21-spec.md)
- **Integrity Mode:** `development`
- **Repository Target:** `sculta-variants/sculta-2d` (`AGPL-3.0-only`, submodule `sculta-2d/`). Zero edits to `sculta-core/` or `sculta-doc/`.

---

## 1. Goal & Scope Boundaries

Upgrade `Sculta-2D`'s Phase 2.1 vertical slice (`OrthogonalStubRouter` + 7-slot linear label placement) into a publication-grade 2D routing, layered auto-arrangement, and collision-free labeling engine while keeping the workspace 100% WASM-clean (`--no-default-features`), deterministic (`BTreeMap`/`BTreeSet` only), fast (`< 50 ms` warm render+lint on dense 20–40 node diagrams), and strictly within token budgets (`<= 950` MCP schema tokens, `< 250` lexical tokens for `inspect(topic="grammar")` full JSON).

### In Scope (Phase 2.2)

- **`M1` (`sculta-route`, `solver.rs`, `session.rs`):**
  - `HananAStarRouter` (`sculta-route/src/hanan.rs`): deterministic weighted directional orthogonal A\* over an obstacle-inflated Hanan/visibility grid with outer escape rails, corridor midpoints, clearance margins, bend/crossing/overlap/channel-crowding penalties, parallel bus bundling (lane fan-out spacing), bounded search budget (`max_expansions: 16_384`), and deterministic fallback to `OrthogonalStubRouter` only when no obstacle-free Hanan path exists. `OrthogonalStubRouter` remains intact and tested.
  - `LayeredSugiyamaSeeder` (`sculta-route/src/sugiyama.rs`): deterministic cycle breaking (DFS / greedy feedback-arc reversal in sorted node-ID order), longest-path topological rank assignment with source/sink span tightening, virtual dummy nodes for multi-rank edges, alternating barycenter crossing-reduction sweeps (`max_sweeps: 8`), emitting dense `(rank, order_in_rank)` `BTreeMap<String, (usize, usize)>`.
  - **`FU-008` (`solver.rs`):** Tree-chain peer-stagger awareness so perpendicularly pinned directional peers (e.g., two south-aligned peers beneath a hub plus a child chain beneath the first peer) stagger cleanly past the full directional descendant chain without collision or disturbing `STRENGTH_PREFERRED_GAP`.
  - **`FU-011` (`session.rs` & `docs/13`):** Preserve fail-closed macOS `ACL_ENTRY_FILE_INHERIT` and `0o600` privacy invariants verbatim, enrich the error message with an actionable hint (`ls -led`), document the rationale, and align `docs/13-sculta-2d-phase21-spec.md` QuickXplain wording.
- **`M2` (`sculta-scene2d::labeler` & `Sculta-Pipe` `layout(...)` directive):**
  - `sculta_scene2d::labeler` (`sculta-scene2d/src/labeler.rs`): `rstar::RTree`-backed multi-slot edge-label placement solver scoring stations along qualifying straight segments against node/container-header obstacles, routed segments of other edges, previously placed sibling labels, and optional explicit canvas bounds. `repel_points_rstar` and `SceneLabel` remain backward-compatible.
  - `layout(...)` directive (`ast.rs`, `parser.rs`, `sema.rs`, `topics.rs`): unambiguous LL(1) Sub-Turing directive `layout(mode="manual"|"layered", dir="lr"|"tb", rank_gap=NUM, node_gap=NUM)` (defaults `manual`, `lr`, `72.0`, `36.0`), keeping `inspect(topic="grammar")` full JSON strictly `< 250` lexical tokens, and aligning `topics.rs` `lints` QuickXplain wording.
- **`M3` (Integration, Perf, WASM & Cross-Tool Handoff):**
  - Switch `figure.rs` default router to `HananAStarRouter::default()` with node and container-header obstacles (keyed by container ID).
  - Run `LayeredSugiyamaSeeder::default()` hierarchically per parent scope when `layout.mode == LayoutMode::Layered`, feeding soft rank/order separation hints below `Strength::REQUIRED` and `STRENGTH_PREFERRED_GAP` so explicit user pipe constraints always win.
  - Replace the 7-slot linear label loop in `figure.rs` with `place_edge_labels`.
  - Add a 4th clean recipe (`layered-auto-arranged-dag`) in `topics.rs` and integration tests in `sculta-2d/tests/phase22_routing_labeling.rs` covering obstacle avoidance, parallel bus bundling, `layout("layered")` (`lr`/`tb`, cycles, zoned architectures, explicit override), `FU-008` end-to-end, dense 20/40-node `< 50 ms` warm timing, MCP/grammar budgets, and live `sculta-2d -> sculta-doc` `.sculta-meta.json` handoff.

### Explicit Non-Goals (Deferred)

- `arch`, `plan`, `cad2d`, `wire` domain packs → **Phase 2.3**.
- 25-task Gate 2 benchmark suite and independent SVG oracle → **Phase 2.4**.
- `ScultaMeta` `figure_contract` field attachment (`FU-009`) and `sculta-mcp` JSON-RPC `-32600` edge cases / non-Unix `FsAssetStore` portability (`FU-010`) → next coordinated `sculta-core` release.
- Browser WASM JS/Worker bridge and `Sculta-Doc` WASM backport (`FU-002`) → post-Gate 2.
- Setgid/sticky bit preservation and fresh-file umask reconsideration (`0600` vs `0644`) → remain out of scope; `0o600` stays intentional.

---

## 2. Locked Contracts & Budgets

- **Zero new external crates:** `rstar 0.12` is already a dependency of `sculta-scene2d`; `sculta-route` stays dependency-free beyond `sculta-core`, `serde`, `serde_json`. All builds pass `--locked`.
- **WASM Purity:** `cargo check --locked --workspace --target wasm32-unknown-unknown --no-default-features` passes and `cargo tree --locked --workspace --target wasm32-unknown-unknown --no-default-features -e features` contains zero `libc`, `clap`, or `bundled-fonts`.
- **Determinism:** Use `BTreeMap`/`BTreeSet`/sorted `Vec` across `sculta-route`, `labeler`, and `solver`; zero `HashMap`/`HashSet` iteration order dependence.
- **Token Budgets:** `sculta-2d` MCP `validate_tool_suite(&tools, 950)` passes (`516` tokens baseline); `inspect(topic="grammar")` EBNF and full serialized JSON both stay strictly `< 250` lexical tokens.
- **Performance:** Warm release render+lint `< 50 ms` on dense 20-node and 40-node diagrams.
- **Security:** `parent_has_file_inherit_acl` remains fail-closed on macOS; fresh staged files remain `0o600`.
- **Strict Lint Hygiene:** Workspace Clippy lints (`unwrap_used`, `panic_in_result_fn`, `redundant_clone`, `allow_attributes`, `allow_attributes_without_reason`, `undocumented_unsafe_blocks`, `multiple_unsafe_ops_per_block`, `string_add`, `wildcard_imports`) pass with `-D warnings`.

---

## 3. Follow-Up Triage

| ID | Summary | Disposition | Target / Trigger |
| :--- | :--- | :--- | :--- |
| `FU-008` | Tree-chain peer-stagger awareness in `solver.rs` | **Incorporate** | `M1` (`solver.rs` + unit tests) and `M3` (end-to-end integration test) |
| `FU-011` | `docs/13` QuickXplain wording, `ACL_ENTRY_FILE_INHERIT` actionable hint, `-s` signoff | **Incorporate (selective)** | Step 0 (`docs/13`), `M1` (`session.rs` hint + comments, security unchanged), `M2` (`topics.rs`), all commits `-s` |
| `FU-009` | Attach `figure_contract`/`QaGates` onto `ScultaMeta` | **Defer** | Next coordinated `sculta-core` + `sculta-doc` + `sculta-2d` release |
| `FU-010` | `sculta-mcp` JSON-RPC `-32600` edge cases & non-Unix `FsAssetStore` | **Defer** | Next `sculta-core` maintenance release |
| `FU-002` | Browser WASM JS/Worker bridge & `Sculta-Doc` WASM backport | **Defer** | Post-Gate 2 browser playground kickoff |
| `FU-005` | Prepare `docs/10-research-whitepaper.md` for external submission | **Defer** | Preprint submission or after Stage 1.6 + full Gate 1 `stratified-8` |
| `FU-006` | EDA layer stack manager note | **Defer** | Stage 3A `Sculta-EDA` kickoff |
| `FU-007` | Polish `query_language_map.py` edge cases & negative tests | **Defer** | Next `docs/language-map.json` status update |

---

## 4. Verification Matrix & Re-Plan Triggers

### Acceptance Criteria

1. `sculta-2d`: `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`, `cargo clippy --locked -p sculta-2d --no-default-features --features cli --all-targets -- -D warnings`, `cargo clippy --locked --workspace --target wasm32-unknown-unknown --no-default-features -- -D warnings`, `cargo test --locked --workspace`, `cargo test --locked --workspace --no-default-features` all exit `0`.
2. `wasm32` `cargo tree` contains zero `libc`, `clap`, or `bundled-fonts`.
3. `HananAStarRouter` routes around blocking nodes with clearance, fans out parallel buses into distinct non-overlapping lanes, and keeps dense 20/40-node warm release render+lint `< 50 ms`.
4. `LayeredSugiyamaSeeder` + `layout("layered")` handles `lr`/`tb`, cycles, zoned architectures, and explicit user constraint overrides with `0` collisions and zero spurious `OVERCONSTRAINED`.
5. `place_edge_labels` resolves crowded parallel bus labels and avoids unrelated nodes, headers, and crossing edges.
6. Live `sculta-2d export` -> `sculta-doc eval --root ... --out ... --json` handoff exits `0` with `0` errors and `0` warnings.
7. Umbrella `make check && make check-local` exits `0` (`AUDIT OK: 0 violations`).
8. Fresh independent cross-provider Critic + Challenger audits return `PASS`.

### Re-Plan Triggers

- Dense 40-node warm release render+lint exceeds `50 ms` without unacceptable route quality degradation.
- Soft `layout("layered")` seeding conflicts with container shrink-wrap or peer staggering, causing Phase 2.1 regressions or spurious `OVERCONSTRAINED`.
- `inspect(topic="grammar")` full JSON reaches `>= 250` lexical tokens.
- Three failed audit refine cycles, `BLOCKED` verdict, or provider outage blocking independent cross-provider verification.
