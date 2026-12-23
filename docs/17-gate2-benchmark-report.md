# Gate 2 Empirical Benchmark Report — `Sculta-2D` (Stage 2, Phase 2.4)

**Status:** Empirical Systems Gates **PASSED** (`25/25` SVG, `4/4` DXF, `25/25` multi-format sidecars, `0%` structural defect rate, `6.10 ms` warm `p50`) · Live Multi-Provider Agent Panel **`PENDING — Quota-Gated`** *(deferred cleanly per `D-012` at quota snapshot `2026-12-22T04:46:41Z`; no unrun live LLM panel is claimed passed)*  
**Suite:** [`sculta-bench/suites/gate2_2d_25.json`](../sculta-bench/suites/gate2_2d_25.json) (`v1.0.0`, 25 tasks across 5 domain packs)  
**Companion Runbook:** [`sculta-bench/GATE2_CERTIFICATION.md`](../sculta-bench/GATE2_CERTIFICATION.md)  
**Harness:** [`sculta-bench/runners/gate2_bench.py`](../sculta-bench/runners/gate2_bench.py), [`sculta-bench/oracles/svg_oracle.py`](../sculta-bench/oracles/svg_oracle.py), and [`sculta-bench/oracles/dxf_oracle.py`](../sculta-bench/oracles/dxf_oracle.py)  
**Verified Report Artifact:** `sculta-bench/results/gate2_2d_25_report.json` (`sha256:659cce21eddce5f01ea6f8a4236a0074dd81d8772ef65a5955a9f45f9fe955fa`)

---

## 1. Host & Pinned Toolchain Environment

Measured inside the pinned Nix devShell (`flake.lock` nixpkgs revision `1e69be93f90631933f1b6cb823bc985c152d2575`) on a single developer workstation with zero mocked runtimes. Runtime versions, footprints, font hash, host details, trial counts, and timeout below come from `tool_versions` and `environment` in `sculta-bench/results/gate2_2d_25_report.json`; the nixpkgs revision comes from `flake.lock`, and `sculta-2d`'s locked `resvg`/`usvg` `0.47.0` crate dependency comes from `sculta-2d/Cargo.lock`:

| Component | Exact Version / Identifier | Source |
| :--- | :--- | :--- |
| **Host OS / Architecture** | `Darwin arm64` | `environment` (`gate2_2d_25_report.json`) |
| **`flake.lock` nixpkgs rev** | `1e69be93f90631933f1b6cb823bc985c152d2575` | `flake.lock` |
| **`Sculta-2D` Binary** | `sculta-2d 0.1.0` (`--release`, `6.57 MB`, `515` MCP schema tokens across 4 tools, `182` raw / `227` JSON grammar topic tokens) | `tool_versions` / `environment` / `summary` (`gate2_2d_25_report.json`) |
| **`resvg` / `usvg` External Oracle** | `resvg 0.51.0` / `usvg 0.51.0` (`4.46 MB` `resvg` binary; distinct from `sculta-2d`'s locked `0.47.0` crate dependency) | `tool_versions` / `environment` (`gate2_2d_25_report.json`); `0.47.0` from `sculta-2d/Cargo.lock` |
| **`d2` Diagram Baseline** | `d2 v0.9.0` (`38.21 MB`) | `tool_versions` / `environment` (`gate2_2d_25_report.json`) |
| **`graphviz` Baseline** | `dot - graphviz version 15.1.1 (0)` (`0.03 MB` executable entry under `executable_plus_package_dir` mode) | `tool_versions` / `environment` (`gate2_2d_25_report.json`) |
| **Graphviz Resolved Font** | `(PangoCairoFcFont) "IBM Plex Sans, Regular" .../sculta-bench/fonts/IBMPlexSans-Regular.otf` | `tool_versions` (`gate2_2d_25_report.json`) |
| **Python / `ezdxf` Oracle & CAD Baseline** | `Python 3.13.18` (`0.05 MB` binary) + `ezdxf 1.4.4` (`17.87 MB` package dir; `17.92 MB` combined) | `tool_versions` / `environment` (`gate2_2d_25_report.json`) |
| **Bench-Owned Font Set Hash** | `f27adbf9dcafaac985a5916bebe66daea1b7e58bfc634d194d004007f98715d4` (`sculta-bench/fonts/`) | `tool_versions` (`gate2_2d_25_report.json`) |
| **Trial Counts & Timeout** | `warm_runs_per_task = 5` (after 1 warmup), `baseline_runs_per_task = 3`, `timeout_sec = 60.0` | `environment` (`gate2_2d_25_report.json`) |

> **Scope note (`D-006`):** `flake.lock` resolves `resvg/usvg 0.51.0`, `ezdxf 1.4.4`, `d2 v0.9.0`, and `graphviz 15.1.1` (superseding the initial draft versions listed in early planning text). `sculta-2d` remained strictly read-only throughout Phase 2.4 (`D-005`).

---

## 2. Anti-Gaming & Independent Oracle Methodology

Following [`docs/04-benchmark-methodology.md`](./04-benchmark-methodology.md) and [`docs/16-sculta-2d-phase24-spec.md`](./16-sculta-2d-phase24-spec.md), **neither `Sculta-2D` nor any baseline grades its own output**, and external oracles execute zero `data-sculta-*` shortcuts:

1. **Bench-Owned Pinned Fonts & 3× Supersampled Contrast (`D-007`):** Five OFL fonts plus `OFL.txt` are vendored inside `sculta-bench/fonts/` (zero coupling to `sculta-2d/`), hashed into `font_set_hash`, applied identically to every candidate alongside system fonts (failing closed exit `2` if missing/empty), and rendered for WCAG contrast checks at `zoom = min(3.0, 6000.0 / max(vp_w, vp_h, 1.0))`. Graphviz `dot` runs with a generated `FONTCONFIG_FILE` pointing at `sculta-bench/fonts/` and `PANGOCAIRO_BACKEND=fc`, pinning `IBM Plex Sans, Regular` (`D-011`).
2. **External SVG Verification (`oracles/svg_oracle.py`, `D-009`–`D-012`):** Uses `usvg 0.51.0` for path/transform simplification and `resvg 0.51.0` for exact `--query-all` geometry and pixel rasterization.
   - **Fail-closed masked/clipped/filtered `plan` BFS (`D-010`):** Unmasked, unclipped, and unfiltered `plan` door breaks evaluate identically under both `check_pixels=True` and `check_pixels=False`. Any break (or ancestor `<g>`) carrying `mask`, `clip-path`, or `filter` verifies visible paint across the full cross-section via an isolated `resvg 0.51.0` render (`<= 0.5` raster-pixel stepping), failing closed (`EGRESS_BLOCKED`) when pixel verification is unavailable.
   - **Glyph-occupancy `TEXT_ON_LINE` (`D-011`):** Under `check_pixels=True`, reports `TEXT_ON_LINE` iff `>= 2` pixels are simultaneously occupied by isolated glyph ink and altered by the connector in the A/B text-hidden render, eliminating bounding-box whitespace false positives uniformly across all tools.
   - **Forward arrowheads & frozen corridor boundary (`D-011`, `D-012`):** Recognizes small terminal arrowhead shapes contacting the shaft (`<= 3.0 px`) oriented forward along the shaft tangent and measures the terminal boundary to targets against `UNCONNECTED_SNAP_PX = 12.0`. Exterior silhouettes track `Subpath.has_curves` per contour and normalize vertices with `eps=1e-6` + collinear pruning; strictly concave (`abs(area) < 0.995 * convex_hull_area`) or non-parallelogram low-OBB-fill (`abs(area) < 0.65 * min_obb_area`) unlabeled corridor shapes (`<= 28 px`, `<= 400 px²`, `<= 16 px` from an endpoint) are demoted as markers. **Frozen boundary (`D-012`):** strictly convex parallelograms and strictly convex high-fill shapes (`>= 0.995 * convex_hull_area` and `>= 0.65 * min_obb_area`) above the `peer_boxes` floor remain eligible peer targets.
   - **`data-*`-stripped parity:** All **`25 / 25`** `Sculta-2D` SVGs produced identical pass results with `data-*` attributes stripped (zero metadata shortcuts).
3. **External DXF Verification (`oracles/dxf_oracle.py`, `D-008`):** Runs stock `ezdxf 1.4.4` to enforce `>= AC1024`, `0/0` audit errors/fixes initially and after save-and-reopen roundtrip, `INSUNITS`, two-sided finite `$EXTMIN`/`$EXTMAX` bounds (`ext_span <= max(1000.0, 20.0 * max(computed_span, 1.0))`), closed contours when required, dimension block integrity, and required terms.
4. **Authentic `cad_03` 3D Projection Provenance (`D-011`):** Freezes real `sculta 0.4.8-dev` source `fixtures/gate2/assets/part_bracket_3d.sculta`, its extracted `TOP (X-Y)` orthographic silhouette `part_bracket_ortho.svg`, and `part_bracket_ortho.svg.sculta-meta.json` (`schema_version: "1.0"`) hashing the 3D source with `outline`, `recess`, `bore_a`, and `bore_b` anchors.
5. **Task-ID-Matched Timing & Multi-Trial SHA-256 Integrity (`D-011`):** Every trial writes to a fresh output path and is graded by SHA-256 deduplication across all trials (`warm_failed_runs = 0`, `cold_failed_runs = 0`). Nearest-rank (round-half-even) pooled `p50`/`p95` latencies are computed over raw trial samples, and both **warm** and **cold** speedup ratios are computed strictly over **task-ID-matched** subsets (never dividing pooled `25`-task `sculta-2d` latency by a `4`-task `cad2d` baseline).
6. **Test Coverage:** `168 / 168` `sculta-bench` unit tests pass with zero skips (oracle suites, fixture checks, runner integrity, and panel driver tests); `build_fixtures.py --check` exits `0` under both normal and `-O` Python modes across 85 fixtures and 2 suites.

---

## 3. Comparative Systems Benchmark Results (`gate2_2d_25.json`)

Measured across all **25 tasks** (`125` warm MCP runs and `75` cold CLI / `raw-svg` runs, plus `48` `d2`, `36` `dot`, and `12` `python-ezdxf` runs) from `sculta-bench/results/gate2_2d_25_report.json`:

### 3.1 Overall Comparative Summary

| Metric | `Sculta-2D` (Warm MCP) | `Sculta-2D` (Cold CLI) | `raw-svg` (`resvg`) | `d2` (`d2` + `resvg`) | `dot` (`dot` + `resvg`) | `python-ezdxf` (DXF only) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Applicable Tasks** | 25 | 25 | 25 | 16 (`figure`/`arch`/`wire`) | 12 (`figure`/`arch`) | 4 (`cad2d`) |
| **Independent SVG Oracle Pass Rate** | **25 / 25 (100.0%)** | **25 / 25 (100.0%)** | 25 / 25 (100.0%) | 16 / 16 (100.0%) | 12 / 12 (100.0%) | N/A |
| **Independent DXF Oracle Pass Rate** | **4 / 4 (100.0%)** | **4 / 4 (100.0%)** | N/A | N/A | N/A | 4 / 4 (100.0%) |
| **Multi-Format Sidecar Pass Rate** | **25 / 25 (100.0%)** | **25 / 25 (100.0%)** | N/A | N/A | N/A | N/A |
| **Internal / Run Failures** | **0 / 125** (`25/25` internal) | **0 / 75** | 0 / 75 | 0 / 48 | 0 / 36 | 0 / 12 |
| **SVG-only Latency `p50` (ms)** | — | — | — | 27.58 ms | 41.30 ms | N/A |
| **Pooled Latency `p50` / `p95` (ms)** | **6.10 / 25.34 ms** | **15.32 / 34.96 ms** | 51.98 / 68.11 ms | 88.36 / 103.64 ms | 89.00 / 107.76 ms | 436.03 / 444.63 ms |
| **Matched Warm Speedup (`Sculta-2D` warm `p50`)** | `1.0×` | — | **8.52×** *(vs `6.10 ms`)* | **15.05×** *(vs `5.87 ms`)* | **15.37×** *(vs `5.79 ms`)* | **23.73×** *(vs `18.37 ms`)* |
| **Matched Cold Speedup (`Sculta-2D` cold `p50`)** | — | `1.0×` | **3.39×** *(vs `15.32 ms`)* | **6.07×** *(vs `14.56 ms`)* | **6.33×** *(vs `14.06 ms`)* | **16.32×** *(vs `26.72 ms`)* |
| **Peak RSS (Median / Max MB)** | — | **17.02 / 25.45 MB** | 11.47 / 14.67 MB | 36.98 / 37.86 MB | 19.15 / 19.33 MB | 219.09 / 220.27 MB |
| **Tool Binary / Package Disk (MB)** | **6.57 MB** | **6.57 MB** | 4.46 MB | 38.21 MB | 0.03 MB* | 17.92 MB |
| **Mean Source Tokens (tool / matched `Sculta-2D` ratio)** | **375.8 tok** (`1.0×`) | **375.8 tok** (`1.0×`) | 1,988.3 tok (**5.29×**) | 192.9 tok (**0.53×**†) | 563.9 tok (**1.55×**†) | 1,702.0 tok (**5.81×**†) |
| **MCP Schema / Grammar Topic Overhead** | **515 tok** (4 tools); `182` raw / `227` JSON grammar | N/A | N/A | N/A | N/A | N/A |

- *\*`graphviz_dot_bin_mb = 0.03 MB` measures only the `dot` executable entry under `executable_plus_package_dir` mode and excludes shared Pango/Cairo/Graphviz libraries.*
- *†Matched-subset `Sculta-2D` mean source tokens: `364.8` on the 16 `d2` tasks (`192.9 / 364.8 = 0.53×`), `363.2` on the 12 `dot` tasks (`563.9 / 363.2 = 1.55×`), and `292.8` on the 4 `cad2d` tasks (`1,702.0 / 292.8 = 5.81×`).*

### 3.2 Per-Pack Breakdown (Pooled Nearest-Rank `p50` & Mean Source Tokens)

Computed directly from per-trial raw samples in `sculta-bench/results/gate2_2d_25_report.json`:

| Pack (Tasks) | Themes | Oracle Pass (`Sculta / raw / d2 / dot / ezdxf`) | `Sculta-2D` Warm / Cold Med (ms) | `raw-svg` Med (ms) | `d2` SVG+PNG Med (ms) | `dot` SVG+PNG Med (ms) | `ezdxf` Med (ms) | Mean Source Tokens (`Sculta / raw / d2 / dot / ezdxf`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`figure`** (6) | `blueprint`, `clean-dark`, `clean-light` | `6/6` · `6/6` · `6/6` · `6/6` · `—` | **5.74** / **13.49** | 45.70 (**7.96×**) | 80.78 (**14.07×**) | 84.93 (**14.79×**) | — | `329.5 / 1,979.5 / 179.3 / 537.5 / —` |
| **`arch`** (6) | `clean-dark`, `clean-light` | `6/6` · `6/6` · `6/6` · `6/6` · `—` | **5.79** / **14.06** | 49.26 (**8.51×**) | 90.87 (**15.69×**) | 94.97 (**16.40×**) | — | `396.8 / 2,198.2 / 200.7 / 590.3 / —` |
| **`plan`** (5) | `blueprint`, `clean-light` | `5/5` · `5/5` · `—` · `—` · `—` | **23.13** / **32.56** | 51.14 (**2.21×**) | — | — | — | `477.2 / 1,653.0 / — / — / —` |
| **`cad2d`** (4) | `blueprint`, `clean-light` | `4/4` (`4/4` DXF) · `4/4` · `—` · `—` · `4/4` | **18.37*** / **26.72*** | 57.46 (**3.13×**) | — | — | 436.03 (**23.73×**) | `292.8 / 3,007.2 / — / — / 1,702.0` |
| **`wire`** (4) | `clean-dark`, `clean-light` | `4/4` · `4/4` · `4/4` · `—` · `—` | **6.11** / **15.87** | 53.57 (**8.77×**) | 87.97 (**14.40×**) | — | — | `369.8 / 1,086.8 / 201.5 / — / —` |

### 3.3 Honest Disclosures, Outliers & Read-Only Follow-Ups

1. **\*Bimodal `N = 4` `cad2d` Medians (`R1-F2`):** Because `cad2d` contains only 4 tasks split cleanly between two themes (`blueprint` vs. `clean-light`), pooled nearest-rank `p50` (`round(0.5 × 19) = 10` under round-half-even across 20 warm samples) selects the lowest sample of the slower cluster (`18.37 ms`) rather than the midpoint between clusters (median of the 4 task `p50`s is `12.13 ms` warm / `21.11 ms` cold). All 4 individual `cad2d` tasks:

   | Task ID | Theme | `Sculta-2D` Warm `p50` (ms) | `Sculta-2D` Cold `p50` (ms) | `python-ezdxf` `p50` (ms) | Source Tokens (`Sculta` / `ezdxf`) |
   | :--- | :--- | :---: | :---: | :---: | :---: |
   | `cad_01_mounting_bracket` | `blueprint` | 18.60 | 27.33 | 431.32 | 247 / 1,498 |
   | `cad_02_enclosure_panel_cutouts` | `clean-light` | 4.53 | 14.84 | 436.03 | 330 / 1,377 |
   | `cad_03_exploded_3d_proj` | `blueprint` | 19.25 | 30.52 | 434.59 | 259 / 2,375 |
   | `cad_04_flange_bolt_circle` | `clean-light` | 5.66 | 14.89 | 436.84 | 335 / 1,558 |

2. **Single-Task Warm Outlier (`plan_03_server_room_aisles`):** One `plan` task (`plan_03_server_room_aisles`, `blueprint` theme) recorded a warm **`p50 = 53.16 ms`** (`p95 = 53.88 ms`, cold `p50 = 61.18 ms`), slightly above the `50 ms` target for that single task while pooled `plan` warm median (`23.13 ms`) and global 25-task warm median (`6.10 ms`) remain well below `50 ms`. The remaining 4 `plan` tasks ran at `6.86–25.05 ms` warm (`plan_01 = 23.13 ms`, `plan_02 = 25.05 ms`, `plan_04 = 7.31 ms`, `plan_05 = 6.86 ms`).
3. **Output Parity Disclosure (`Sculta-2D` vs. `python-ezdxf`):** On `cad2d` tasks, `Sculta-2D` timings include **SVG + PNG + R2010 DXF exports plus 3 `.sculta-meta.json` sidecars**, whereas `python-ezdxf` emits **DXF only** (no SVG/PNG raster proof or sidecar).
4. **Domain Applicability & `d2` Source Token Conciseness:** `d2` applies to `16` diagram tasks (`figure`/`arch`/`wire`) and `dot` applies to `12` graph tasks (`figure`/`arch`); neither expresses `plan` architectural egress or `cad2d` DXF engineering tolerances. On the 16 diagram tasks where `d2` applies, **`d2` source files are more concise than `Sculta-2D` (`192.9` vs. `364.8` mean tokens, `0.53×`)**, trading deterministic spatial constraints, strict Layer 1 linting, and sidecar provenance for terser declarative graph syntax.
5. **Read-Only `sculta-2d` Follow-Ups Logged Under `D-005`:** Because `sculta-2d` was held read-only during Phase 2.4, three non-blocking items were recorded for a future `sculta-2d` pass:
   - **`F1`:** `sculta-2d/crates/sculta-scene2d/src/dxf.rs` (lines `865–878`) omits DXF group code `50` rotation angle on non-horizontal `AcDbAlignedDimension` linear dimensions.
   - **`F2`:** `sculta-2d/crates/sculta-scene2d/src/svg_import.rs` double-applies `<use transform="translate(...)">` offsets in imported projections.
   - **`plan_03` optimization:** Profile and reduce `plan_03_server_room_aisles` warm `p50` (`53.16 ms`) below `50 ms` (and inspect `blueprint` theme overhead observed across `plan_01–03` and `cad_01`/`cad_03`).

---

## 4. Quota-Gated Live Multi-Provider Agent Panel Deferral

Per [`docs/16-sculta-2d-phase24-spec.md`](./16-sculta-2d-phase24-spec.md) §2 M4 ("Run only if all 3 native providers remain `GREEN`") and decision `D-012` (recorded in the Phase 2.4 decision log), the optional live multi-provider LLM `smoke-5` canary was **deferred cleanly** at quota snapshot **`2026-12-22T04:46:41Z`**:

| Provider / Pool | Status at `2026-12-22T04:46:41Z` | Weekly Remaining / Pace |
| :--- | :---: | :--- |
| **`antigravity` `[Gemini pool]`** | **`YELLOW`** | `34%` remaining, pace `-10.9%` |
| **`antigravity` `[3P pool]`** | **`RED [EXHAUSTED]`** | Do not route Claude/Codex there |
| **`claudeAgent`** | `GREEN` | `42%` remaining |
| **`codex`** | `GREEN` | `79%` remaining |

No live LLM panel runs (`smoke-5`, `stratified-10`, or `full-25`) were executed during Phase 2.4, and **zero unrun live agent metrics are claimed passed**. Ready-to-run commands for `smoke-5`, `stratified-10`, and `full-25` once all three native providers return to `GREEN` are maintained in [`../sculta-bench/GATE2_CERTIFICATION.md`](../sculta-bench/GATE2_CERTIFICATION.md).

---

## 5. Gate 2 Determination Matrix ([`docs/16` §3](./16-sculta-2d-phase24-spec.md#3-gate-2-funding-thresholds-docs04-benchmark-methodologymd-4))

| Gate 2 Criterion | Threshold (`GO`) | Empirical Measurement | Status |
| :--- | :--- | :--- | :---: |
| **Structural defect rate (25-task external oracles)** | `< 5%` | **0.0%** (`25/25` SVG, `4/4` DXF, `25/25` sidecars; `25/25` `data-*`-stripped parity; `0/125` warm / `0/75` cold failures) | **PASS** *(Systems)* |
| **Warm `eval` + lint + PNG proof `p50`** | `< 50 ms` | **6.10 ms** pooled `p50` (**25.34 ms** `p95`; cold **15.32 ms**; matched speedups **8.52×** `raw-svg`, **15.05×** `d2`, **15.37×** `dot`, **23.73×** `python-ezdxf`) — single-task outlier `plan_03 = 53.16 ms` disclosed above | **PASS** *(Systems)* |
| **Repair turns to clean pass vs. `raw-svg`** (`repair_turns_ratio_vs_raw_svg`) | `>= 3.0×` fewer | Not yet measured (live LLM panel deferred per `D-012`) | **PENDING — Quota-Gated** |
| **Blind visual rubric vs. `d2` on custom figures** (`blind_vs_d2_figures`) | Beats `d2` (1–5 non-author) | Not yet measured (live LLM panel deferred per `D-012`) | **PENDING — Quota-Gated** |
| **Multi-provider live structural defect rate** | `< 5%` across 3 providers | Not yet measured (live LLM panel deferred per `D-012`) | **PENDING — Quota-Gated** |

---

## 6. Reproducibility

Run inside the pinned Nix devShell without mutating `flake.lock`:

```bash
cd /path/to/sculta-variants
nix develop --no-write-lock-file --command bash -c 'cd sculta-bench && python3 fixtures/gate2/build_fixtures.py --check'
nix develop --no-write-lock-file --command bash -c 'cd sculta-bench && SCULTA_BENCH_REQUIRE_TOOLS=1 python3 -m unittest discover -s tests -v'
nix develop --no-write-lock-file --command make bench-gate2
shasum -a 256 sculta-bench/results/gate2_2d_25_report.json

# Optional live multi-provider agent panel initialization (run only when all 3 native providers are GREEN)
nix develop --no-write-lock-file --command make bench-gate2-panel-init
```

For the live multi-provider agent panel, follow the single fail-fast `check-wave`-guarded workflow in [`../sculta-bench/GATE2_CERTIFICATION.md`](../sculta-bench/GATE2_CERTIFICATION.md) (`smoke-5` fast canary → `check-wave` + manual DSL-gap checkpoint → baselines → 1 fast non-author judge → score). Do not run unguarded baseline waves before the canary checkpoint passes.

---

## 7. Addendum — Post-Hardening Gate 2 Refresh (`2026-12-22`, `sculta-2d @ 3d7b47a`, `sculta-bench @ d0187db`)

Re-ran `make bench-gate2` (`sculta-bench/results/gate2_2d_25_report.json`, `sha256:82dfe3d2c8f9d65327e7ba5f81fe6004da8466c5d01cbe9e161db24da4e01eb1`) after resolving `FU-016` (`blueprint` proof optimization), `FU-017` (`elapsed_ms` + compact `inspect()`), `FU-020` (nested fan turn rails, butt-cap wall breaks, `d2 16/16`), and `FU-015` (panel sandbox/cancellation hardening).

- **100% Oracle Sweep:** `sculta-2d` **`25/25`** internal (`0` warm/cold failures), **`25/25`** SVG oracle, **`4/4`** DXF oracle, **`25/25`** sidecars; `raw-svg` **`25/25`**; **`d2` `16/16`** (restored from `13/16` via bold edge labels and clean checkout headings with zero oracle edits); `dot` **`12/12`**; `python-ezdxf` **`4/4`**.
- **Pooled Latency & Ratios:** `sculta-2d` warm `p50` **`8.10 ms`** (`p95` **`13.92 ms`**, down from `25.34 ms`), cold `p50` **`18.70 ms`** (`p95` **`23.29 ms`**, down from `34.96 ms`). Matched warm speedups: **`6.95×`** `raw-svg` (`56.31 ms`), **`12.89×`** `d2` (`99.96 ms`), **`12.83×`** `dot` (`96.20 ms`), **`42.41×`** `python-ezdxf` (`472.97 ms`).
- **Blueprint Outlier Eliminated (all 6 `blueprint` tasks `< 15 ms` warm `p50`):** `plan_01` `62.92 → 14.10 ms`, `plan_02` `26.47 → 13.98 ms`, `cad_03` `19.77 → 12.50 ms`, `cad_01` `19.78 → 11.54 ms`, `plan_03` `21.42 → 10.90 ms` *(was `53.16 ms` in Phase 2.4)*, `fig_03` `10.05 → 8.34 ms`.
- **Live Multi-Provider Agent Panel:** Still **`PENDING — Quota-Gated`** (`D-012`) until all 3 native providers (`antigravity`, `claudeAgent`, `codex`) return to `GREEN`.
