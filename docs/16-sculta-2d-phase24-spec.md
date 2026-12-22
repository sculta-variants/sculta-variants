# Stage 2, Phase 2.4 Implementation Spec — Gate 2 Independent Oracles, 25-Task Benchmark & Language-Map Promotion

- **Status:** Locked (Step 0 baseline on `main`; ready for `M1`–`M4` execution)
- **Umbrella Spec Refs:** [`docs/00-suite-charter.md`](./00-suite-charter.md), [`docs/02-sculta-2d-brief.md`](./02-sculta-2d-brief.md), [`docs/04-benchmark-methodology.md`](./04-benchmark-methodology.md), [`docs/13-sculta-2d-phase21-spec.md`](./13-sculta-2d-phase21-spec.md), [`docs/14-sculta-2d-phase22-spec.md`](./14-sculta-2d-phase22-spec.md), [`docs/15-sculta-2d-phase23-spec.md`](./15-sculta-2d-phase23-spec.md)
- **Integrity Mode:** `benchmark` (strict **No Self-Grading**: external oracles never call `sculta-2d` and never rely on `data-sculta-*` shortcuts to bypass geometry/pixel/DXF checks)
- **Repository Targets:** `sculta-variants/sculta-bench` (`AGPL-3.0-only`) and umbrella (`flake.nix`, `docs/`, `scripts/`, `Makefile`, `.github/workflows/ci.yml`, `AGENTS.md`, `README.md`, `scripts/sync_site_data.py`). Zero edits to `sculta-core/` (`@ 5d025df`) or `sculta-doc/` (`@ 1fd1b32`). `sculta-2d/` (`@ 75609d9`) stays **read-only** unless M3's live 25-task benchmark exposes a genuine defect or `>= 50 ms` warm latency regression.
- **Authorized External Dependencies (pinned `flake.lock`, nixpkgs `1e69be93f90631933f1b6cb823bc985c152d2575`):** `resvg 0.51.0` (includes `usvg 0.51.0`; distinct from `sculta-2d`'s locked `0.47` crate dependency), `ezdxf 1.4.4`, `d2 v0.9.0`, `graphviz 15.1.1` (plus existing Python 3.13 stdlib and `poppler-utils`).

---

## 1. Goal & Explicit Scope Boundaries

Build and verify the **independent Gate 2 certification harness** for `Sculta-2D` across all 5 built domain packs (`figure`, `arch`, `plan`, `cad2d`, `wire`), promote `sculta_2d` and its built IRs/DSL in [`docs/language-map.json`](./language-map.json) alongside `FU-007` audit-script polish, execute a comparative 25-task systems benchmark (`sculta-2d` vs. `raw-svg`, `d2`, `dot`, and `python-ezdxf`), build a multi-provider live agent panel driver (`gate2_agent_panel.py`) with a quota-guarded `smoke-5` fast canary, and publish [`docs/17-gate2-benchmark-report.md`](./17-gate2-benchmark-report.md).

### Explicit Non-Goals (Deferred)

- Editing `sculta-core/` (`FU-009` `figure_contract`/`QaGates` on `ScultaMeta`, `FU-010` `sculta-mcp` `-32600` / non-Unix `FsAssetStore`).
- Editing `sculta-doc/` (`FU-013` Stage 1.6 Typst micro-visual P3s).
- Modifying `sculta-2d/` (`FU-011`, `FU-012`, `FU-014`) unless M3 uncovers a real defect or `>= 50 ms` warm latency regression.
- Full 72-run Gate 1 `stratified-8` certification (`sculta-bench/BATCHED_CERTIFICATION.md`) or full 75+ run Gate 2 `full-25` live flagship panel (documented in `sculta-bench/GATE2_CERTIFICATION.md`).
- Browser WASM playground (`FU-002`), whitepaper external submission (`FU-005`), and Stage 3A `Sculta-EDA` (`FU-006`).
- Adding new external Rust crates or legacy proprietary importers (`.dwg`/`.ai`/`.fig`).

---

## 2. Milestones & Technical Specifications

### M1 — Nix Toolchains, `docs/language-map.json` Flip & `FU-007` Polish
- **`flake.nix` & `sculta-bench/flake.nix`:** Add `resvg`, `d2`, `graphviz`, and `pythonEnv = pkgs.python313.withPackages (ps: [ ps.ezdxf ]);` (`export UV_PYTHON="${pythonEnv}/bin/python3"`).
- **`docs/language-map.json`:**
  - Flip `status` from `"planned"` to `"built"` on languages `sculta_pipe_2d`, `sculta_scene2d`, `sculta_route_graph`, and lowering `sculta_2d`.
  - Set `sculta_2d.to` to `["svg", "dxf", "png"]` (verified: narrow-waist `sculta_scene2d` `fan_out=11` and `sculta_route_graph` `fan_out=9` remain exact because `sculta_eda` still emits `"pdf"`).
  - Update `sculta_2d.solver_value_add` to reflect Phase 2.3 capabilities (5 packs, R2010 `AC1024` DXF, sandboxed `usvg::roxmltree` `import_proj()` 3D bridge, `kasuari` QuickXplain MUS, Hanan A\* + bus bundling, `rstar` labeler).
  - Update `sculta_2d.external_oracle.verifier` to `"sculta-bench/oracles/svg_oracle.py (usvg/resvg geometry, pixel contrast, crossings & plan BFS) + sculta-bench/oracles/dxf_oracle.py (ezdxf audit)"`.
- **`scripts/query_language_map.py` & `scripts/test_language_map.py` (`FU-007`):**
  - Reject containment entries containing negation tokens (`no`, `not`, `without`, `disabled`, `none`, `never`, or `un`-prefixed control negations such as `unsandboxed`/`unbounded`/`unlimited`/`uncontained`/`unrestricted`).
  - Require `_matches_post_eval_ir` to match (`("post"` and `"eval"`) or `"concrete"`) **and** (`ir` | `frame` | `scene`), rejecting `post_processing_scene`.
  - Catch `OSError` (exit `2`) and `json.JSONDecodeError` (exit `1`) in `audit-power` / `load_json` with structured JSON envelopes under `--json`.
  - Update `audit_map()` docstring from `"Run all 4 formal audit-power checks"` to `"Run all 5 formal audit-power checks (1, 1b, 2, 3, 4)"`.
  - Add unit tests for the 4 previously untested enum mutations (`pretraining_exposure`, `semantics_class`, language `status`, lowering `status`), negated containment + `post_processing_scene`, malformed JSON (`exit 1`) and missing file (`exit 2`), and `test_sculta_2d_and_irs_are_built`.

### M2 — Independent External SVG & DXF Oracles (`sculta-bench/oracles/`)
- **`oracles/svg_oracle.py` + `tests/test_svg_oracle.py`:**
  - Uses `usvg 0.51.0` for path/transform simplification and `resvg 0.51.0` for `--query-all` exact bounding boxes and PNG rasterization (reusing `decode_png_rgb`, `relative_luminance`, `contrast_ratio` from `oracles/pdf_oracle.py`). Auto-loads sibling bundled OFL fonts alongside system fonts when present (never `--skip-system-fonts`).
  - Standardized CLI exit codes: `0` (clean), `2` (CLI/IO/missing `usvg`/`resvg`), `3` (structural defect).
  - Tool-agnostic universal checks (no `data-sculta-*` shortcuts): `EMPTY_DOCUMENT` / `INVALID_SVG`, `MISSING_TERM`, `CLIPPING`, `TEXT_OVERLAP`, `TEXT_ON_LINE` (with painter's-order opaque backdrop/halo masking awareness), `NODE_OVERLAP` (non-nested peer solid boxes), `FONT_SIZE_FLOOR`, `CONTRAST` (rendered halo vs glyph ink WCAG 2.1 `>= 4.0:1` normal / `>= 3.0:1` large), `UNCONNECTED` (floating connector endpoints `> 12 px` on `figure`/`arch`/`wire`).
  - Pack-specific checks: `arch` (`CROSSING_BUDGET`, `ZONE_ENCLOSURE`), `plan` (`EGRESS_BLOCKED` independent 2D grid BFS over flattened obstacles & doorway gaps + `DOOR_CLEARANCE`), `wire` (`TARGET_SIZE` `>= min_target_px` + zero clipped controls), `cad2d` (dimension/label non-overlap + non-empty profile).
- **`oracles/dxf_oracle.py` + `tests/test_dxf_oracle.py`:**
  - Uses stock `ezdxf 1.4.4`; exit codes `0`/`2`/`3`.
  - Checks: `INVALID_DXF` / `EMPTY_DXF`, `DXF_VERSION` (`>= AC1024`), `DXF_AUDIT_ERROR` / `DXF_AUDIT_FIX` (`0/0` initial and after save-and-reopen roundtrip), `INSUNITS_MISMATCH`, `EXTENTS_MISMATCH`, `OPEN_CONTOUR` (`LWPOLYLINE` closed or stitched `LINE`/`ARC` loop within `1e-3` when `require_closed_contour=True`), `DIMENSION_INTEGRITY` (valid `*D*` block, finite positive `get_measurement()`, expected measurement tolerance), `MISSING_TERM`.

### M3 — 25-Task Gate 2 Suite, Matched Fixtures & Systems Benchmark (`gate2_bench.py`)
- **`suites/gate2_2d_25.json`** (25 tasks matching [`docs/04-benchmark-methodology.md`](./04-benchmark-methodology.md) §3.2):
  - **`figure` (6):** `fig_01_memory_hierarchy`, `fig_02_fsm_protocol`, `fig_03_optical_ray_path`, `fig_04_neural_transformer_block`, `fig_05_free_body_diagram`, `fig_06_signal_dsp_chain`
  - **`arch` (6):** `arch_01_multiregion_vpc`, `arch_02_event_ingestion_pipeline`, `arch_03_zero_trust_auth`, `arch_04_microservice_mesh`, `arch_05_cicd_supply_chain`, `arch_06_multi_tenant_saas`
  - **`plan` (5):** `plan_01_two_bed_apartment`, `plan_02_maker_workshop_egress`, `plan_03_server_room_aisles`, `plan_04_conference_booth`, `plan_05_wet_lab_suite`
  - **`cad2d` (4):** `cad_01_mounting_bracket`, `cad_02_enclosure_panel_cutouts`, `cad_03_exploded_3d_proj` (shared 3D `sculta` `part_bracket_ortho.svg` + sidecar asset via `import_proj()`), `cad_04_flange_bolt_circle`
  - **`wire` (4):** `wire_01_saas_onboarding_modal`, `wire_02_settings_split_pane`, `wire_03_mobile_checkout`, `wire_04_observability_dashboard`
- **`suites/gate2_2d_smoke.json` (5 tasks, 1 per pack):** `fig_01_memory_hierarchy`, `arch_01_multiregion_vpc`, `plan_01_two_bed_apartment`, `cad_01_mounting_bracket`, `wire_03_mobile_checkout`.
- **`fixtures/gate2/build_fixtures.py`:** Deterministic generator emitting:
  - `assets/part_bracket_ortho.svg` + `.sculta-meta.json` (mock-free orthographic projection SVG + schema v1.0 sidecar with bore/outline anchors)
  - `sculta/*.pipe` (25 tasks — all passing `sculta-2d eval --strict` `0/0`, `svg_oracle.py`, and `dxf_oracle.py` for all 4 `cad2d` tasks)
  - `raw_svg/*.svg` (25 tasks passing `svg_oracle.py`)
  - `d2/*.d2` (16 diagram tasks: `figure` 6 + `arch` 6 + `wire` 4)
  - `dot/*.dot` (12 graph tasks: `figure` 6 + `arch` 6)
  - `ezdxf/*.py` (4 `cad2d` DXF scripts)
- **`runners/gate2_bench.py` + `tests/test_gate2_suite.py`:** Warm persistent MCP (`N=5` after 1 warmup), cold CLI (`/usr/bin/time -l/-v`, `N=3`), MCP schema & `grammar` topic token counts, binary/runtime disk MB, comparative timing/RSS for `raw-svg` (`resvg`), `d2` (`d2` + `resvg`), `dot` (`dot -Tsvg` + `resvg`), and `python-ezdxf`, and independent oracle grading on every candidate output into `results/gate2_2d_25_report.json`.

### M4 — Live Agent Panel Driver, Quota-Guarded `smoke-5` Canary, Report & CI Integration
- **`runners/gate2_agent_panel.py` + `GATE2_CERTIFICATION.md` + `tests/test_gate2_panel_driver.py`:** Mirrors `gate1_agent_panel.py` (`init` / `run` / `judge` / `score`, `smoke-5`, `stratified-10`, `full-25`), reusing `panel_providers.py` & `panel_media.py` without breaking any Gate 1 test. Tools: `sculta-2d`, `raw-svg`, `d2` (on `figure`/`arch`/`wire`). Strict `/tmp` sandbox isolation (only `assets/part_bracket_ortho.svg` + sidecar copied for `cad_03`), zero-leakage prompts, uniform `resvg` PNG contact sheets, non-author cross-provider blind vision judging, and Gate 2 Go/Iterate/Kill scorer.
- **Quota-guarded live `smoke-5` `--tier fast` canary:** Run only if all 3 native providers (`antigravity`, `claudeAgent`, `codex`) remain `GREEN` (`sculta-2d` Wave A fail-fast first, then `raw-svg`/`d2` Wave B + 1-judge fast blind review).
- **Report & Umbrella Integration:** Publish [`docs/17-gate2-benchmark-report.md`](./17-gate2-benchmark-report.md), add `bench-gate2` / `bench-gate2-panel-init` to `Makefile`, install `ezdxf==1.4.4`, `graphviz`, and cached `resvg`/`usvg 0.51.0` in `.github/workflows/ci.yml` (`bench-oracles` job — matching the pinned `flake.lock` devShells; `gate2_bench.py` records exact measured tool versions into `results/gate2_2d_25_report.json`), sync `scripts/sync_site_data.py` (if warranted without overstating unrun full-25 panels), update `AGENTS.md` / `README.md`, and pass `make check && make check-local`.

---

## 3. Gate 2 Funding Thresholds ([`docs/04-benchmark-methodology.md`](./04-benchmark-methodology.md) §4)

| Criterion | **GO** | **ITERATE** | **KILL / PIVOT** |
| :--- | :--- | :--- | :--- |
| Structural defect rate (25-task external oracles) | `< 5%` | `5–12%` | Severe unfixable defect rate / DSL cannot express layouts |
| Repair turns to clean pass vs. `raw-svg` | `>= 3.0×` fewer | `1.5–2.9×` fewer | `< 1.5×` / DSL tax outweighs coordinate elimination |
| Warm `eval` + lint + PNG proof `p50` | `< 50 ms` | `50–150 ms` | `> 150 ms` |
| Blind visual rubric (1–5 non-author) | Beats `d2` on custom figures | Trails with clear Layer 3 craft gap | Unacceptable legibility |

---

## 4. Follow-Up Triage (`.agents/FOLLOWUPS.md`)

| ID | Disposition | Target / Revisit Trigger |
| :--- | :--- | :--- |
| `FU-007` | **Incorporate** | **M1** — `query_language_map.py` negation/JSON/docstring polish & negative tests alongside `docs/language-map.json` flip |
| `FU-009` | Defer | Next coordinated `sculta-core` release / Stage 3C (`figure_contract`/`QaGates` on `ScultaMeta`) |
| `FU-010` | Defer | Next `sculta-core` release (`sculta-mcp` `-32600` & non-Unix `FsAssetStore`) |
| `FU-011` | Defer | Next `sculta-2d` OS hardening pass (ACL/setgid/umask) |
| `FU-012` | Defer | Only if a Gate 2 task exposes a residual Phase 2.2 P3 |
| `FU-013` | Defer | Next `sculta-doc` release (Stage 1.6 Typst micro-visual P3s) |
| `FU-014` | Defer | Only if Gate 2 surfaces a Phase 2.3 defect or post-Gate 2 hardening |
| `FU-002` | Defer | Post-Gate 2 browser WASM playground kickoff |
| `FU-005` | Defer | After Gate 2 & full Gate 1 `stratified-8` for whitepaper publication |
| `FU-006` | Defer | Stage 3A `Sculta-EDA` kickoff (layer stack manager) |

---

## 5. Risks & Re-Plan Triggers

- If M3 reveals a real defect or `>= 50 ms` warm latency regression in `sculta-2d/`, pause and re-plan before touching `sculta-2d/`.
- If two consecutive audit rounds fail on the same oracle/heuristic surface, stop patching and reframe (library adoption, structural change, or explicit frozen boundary in `DECISIONS.md`).
- If `smoke-5` hits `KILL_OR_PIVOT` (`< 80%` pass rate or systematic DSL failure) or a provider CLI breaks, halt baselines immediately and diagnose root cause.
