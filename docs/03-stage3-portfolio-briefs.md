# Stage 3 Portfolio Briefs: Compounding Verticals & Pipeline Stages

Once `sculta-core` (Stage 1) and `Sculta-2D`'s shared backend crates (`sculta-scene2d` and `sculta-route`, Stage 2) pass Gate 1 and Gate 2, Stage 3 expands into high-moat verticals and deterministic pipeline stages that share crates and coordinate via `.sculta-meta.json`.

---

## 1. `Sculta-EDA` — Schematics & PCB Layouts (High-Moat Vertical)

- **Role:** Greenfield replacement for raw KiCad S-expression editing (`.kicad_sch` / `.kicad_pcb` manual UUIDs + coordinates) and fragile GUI EDA scripting. Ships as **one package** (`sculta-eda` repo, binary, and 4-tool MCP shell) structured internally as **four progressive-lowering compiler stages** across two internal IRs (`Semantic Netlist IR` and `2.5D Placed & Routed Board IR`) so stages can be swapped, audited independently, or split into standalone products later without a rewrite. See [docs/12-sculta-eda-architecture-notes.md](./12-sculta-eda-architecture-notes.md).
- **Language Strategy:** **Tier 3** (`Sculta-Pipe` Sub-Turing symbolic netlist + constraint layout DSL) paired with a closed-world **typed part/pinout catalog** ingested from KiCad `.kicad_sym` / `.kicad_mod` (electrical pin types, voltage limits, 3D heights) and queried lazily via `inspect(topic="part:...")` so agents never guess pin numbers.
- **Semantic Primitives:**
  - `part(refdes, footprint, lib)` / `block("power_buck") { ... }` (hierarchy + left-to-right / rails-up hints keep projected schematics readable)
  - Symbolic pin-to-net pipe chains: `mcu.TX -> shift.A1 | pullup(10k, rail="3V3")`
  - Placement & physics-intent rules: `decouple(cap=100nF, pin=mcu.VDD, max_dist=3mm)`, `diff_pair(usb.DP, usb.DM, z0=90ohm)`, `hot_loop(...)`, `kelvin_sense(...)`, `keepout(zone="antenna", layers="all")`
- **Internal Stages & IR Seam:**
  1. **Electrical Frontend (`Semantic Netlist IR`):** Typed part resolution, voltage domains, BOM, and `ERC_ERROR`; projects readable schematics via `sculta-route` + `sculta-scene2d`.
  2. **2.5D Placement Solver (`Placed Board IR`):** Block partitioning, courtyard non-overlap, mechanical edge pins, proximity budgets, optional declarative `layout.lock.json` overrides, bidirectional `keepouts_3d` ↔ `board_outline` exchange with 3D `sculta`, and deterministic-UUID unrouted `.kicad_pcb` export (`hash("power_buck.C1")`).
  3. **Pluggable Routing & Pours:** (3a) physics-critical pre-router (hot loops, decoupling stubs, crystals, diff pairs — locked); (3b) general signal router (pluggable: pure-Rust Pathfinder, Specctra `.dsn`/`.ses` / Freerouting, or manual KiCad); (3c) 2.5D polygon copper zone pours and stitching vias.
  4. **Physical & Physics-Proxy Audit (`Routed Board IR`):** Runs stock DRC + deterministic physics-proxy lints identically over internal builds **or** externally/human-routed `.kicad_pcb` files paired with `.sculta-meta.json` electrical intent.
- **Killer Deterministic Lints (Zero-ML, Attached at True Mathematical IR):**
  - **`ERC_ERROR` (`Semantic Netlist IR`):** Floating input pins, two output pins shorted, unconnected power flags, voltage-domain mismatches (e.g., 5V output wired directly to 3.3V-max input), missing decoupling declarations.
  - **`DRC_ERROR` (`Routed Board IR`):** Trace-to-trace / pad-to-pad clearance, trace width below current-carrying ampacity rule, unrouted nets (`UNCONNECTED`), silkscreen-over-exposed-pad overlap, keepout violations, drill-to-edge minimum margin, and courtyard/3D-fit violations on `Placed Board IR`.
  - **Physics-Proxy Subcodes (`Routed Board IR`, beyond stock DRC):** `RETURN_PATH_SPLIT` (trace crosses reference-plane split or layer-changes without a stitching via), `HOT_LOOP_AREA` (enclosed 2D area of declared switching loops), `DECOUPLING_IMPEDANCE` (actual copper trace length + via count), `DIFF_PAIR_SKEW` / `UNCOUPLED_LEN`, `CROSSTALK_RUN` (parallel aggressor/victim run length), `KELVIN_TOPOLOGY` (sense trace taps target pad rather than high-current trunk), and `VIA_AMPACITY`.
- **Crates Reused from Stages 1–2:** `sculta-core` (MCP/CoW `tx`/lint/PNG), `sculta-scene2d` (`rstar` spatial clearance, `cosmic-text` silkscreen/schematic label measurement, schematic and top/bottom board PNG proofs), and `sculta-route` (**schematics only** — Sugiyama + orthogonal routing; multi-layer PCB routing lives in a separate Stage 3 pluggable PCB router crate, never stretched onto `sculta-route`).
- **Handoffs & Exports:**
  - Exports `.kicad_sch`, deterministic-UUID `.kicad_pcb`, Specctra `.dsn`/`.ses`, SPICE netlist, Gerber/Excellon fabrication zips, schematic `.svg`/`.pdf`, and layered top/bottom PNG proofs.
  - Accepts optional declarative `layout.lock.json` placement overrides and emits/consumes bidirectional `.sculta-meta.json` (`keepouts_3d` out to **3D `sculta`** for enclosure apertures, optional enclosure-driven `board_outline`/port constraints in from **3D `sculta`**, and electrical-intent metadata for external-route auditing).
- **Explicit Amputations:** No full SPICE analog transient/RF EM field simulation, no importing/round-tripping messy legacy proprietary Altium/OrCAD binaries, and **no fragile bi-directional decompilation** of arbitrary manual GUI `.kicad_pcb` edits back into DSL source.
- **Phased Delivery (`3A.1` → `3A.2`):**
  - **`3A.1` (v1):** Stages `1 + 2 + 4` + Specctra `.dsn`/`.ses` & deterministic-UUID KiCad export (full electrical semantics, typed part catalog, ERC, schematic projection, 2.5D placement, bidirectional 3D `sculta` loop, and physics-proxy auditing over routed boards).
  - **`3A.2` (v2):** Stage `3` pure-Rust physics-critical pre-router, Pathfinder general PCB router, and 2.5D copper pour engine (completing zero-install browser WASM synthesis).
- **Entry / Exit Criteria:**
  - *Entry:* Stage 2 Gate passed (`Sculta-2D` schematic router + `sculta-scene2d` clearance kernel verified).
  - *Exit:* `100%` ERC/DRC pass validated independently by headless `kicad-cli` + zero Layer 1 physics-proxy violations + passing Layer 4 blind EE placement/return-path/schematic-readability review across 15 reference boards (power, MCU+USB-C, sensor breakout, 4-layer mixed-signal).

---

## 2. `Sculta-Motion` — Technical Explainers & Data Video (High-Moat Vertical)

- **Role:** Greenfield replacement for slow Python/LaTeX Manim renders, headless-Chromium Remotion pipelines, and After Effects scripting for technical explainers, algorithm visualizations, and data-driven motion graphics.
- **Language Strategy:** **Tier 3** (scene-graph + declarative timeline pipe DSL).
- **Semantic Primitives:**
  - Imports semantic actors from `Sculta-2D` / `Sculta-Viz` / `Sculta-Img` via `.sculta-meta.json` (`scene = import("arch.svg")` exposes `scene.ingress_gateway`, `scene.worker_pool`).
  - Timeline & transition pipes: `scene.ingress_gateway | enter(0s..0.4s, ease="cubic_out") | highlight(1.2s..2.5s)`, `camera.frame([scene.q, scene.db], pad=12%, at=2.0s..2.8s)`, `caption("Data encrypted in transit", dwell_at=beat("beat_02"))`.
- **Killer Deterministic Lints (Zero-ML Spatio-Temporal Checks):**
  - Sampled across keyframes and high-velocity midpoints (`dt` adaptive sampling):
  - **`COLLISION` / `CLIPPING`:** Any non-nested actors colliding or exiting viewport safe zone at any sampled time $t$.
  - **`TIMING` (Reading-Speed Dwell Check):** Computes rendered word count of on-screen captions/callouts vs. visible duration above opacity threshold; flags frames where required reading time exceeds dwell duration (e.g., `< 180 WPM` equivalent).
  - **`TIMING` (Discontinuity / Teleport Check):** Flags sudden position/scale discontinuities across adjacent frames outside explicit cuts, and enforces adaptive denser sampling across abrupt transitions.
  - **`CONTRAST`:** WCAG contrast check across animated background transitions.
  - **Shared Deterministic Playback Contract (`renderAt(t)`):** Exposes a pure `renderAt(t)` time-to-scene function shared with `Sculta-Viz` interactive web charts (identical geometry for the same `t`, fixed comparable axes across frames, broken interpolation across missing observations, and automatic static small-multiples companion sheet for `prefers-reduced-motion` and print review; see [docs/08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md)).
- **Crates Reused from Stages 1–2:** `sculta-core` + `sculta-scene2d` (typed 2D Semantic Scene IR, `cosmic-text` text bounds, `rstar` label/collision checks, and `tiny-skia`/`resvg` CPU frame rasterizer in a multi-threaded Rayon frame pipeline).
- **Handoffs & Exports:**
  - Consumes `Sculta-2D`/`Sculta-Viz`/`Sculta-Img` `.svg`/`.png` + `.sculta-meta.json`, plus `Sculta-Audio` `.wav` + `timing_cues`.
  - Inline proof is a **millisecond filmstrip contact-sheet PNG** showing key timestamps + transition midpoints.
  - Exports `.mp4` (H.264/H.265), `.webm`, `.gif`, and vector Lottie JSON (`.json`).
- **Explicit Amputations:** No 3D character rigging/VFX compositing, no green-screen roto, no NLE timeline scrubbing of raw multi-cam camera footage.
- **Entry / Exit Criteria:**
  - *Entry:* Stage 2 Gate passed (`Sculta-2D` scene graph & CPU rasterizer ready).
  - *Exit:* >20x faster storyboard+filmstrip verification vs. Manim/Remotion, 0 spatio-temporal overlap/clipping/reading-speed defects across a 15-video technical explainer suite.

---

## 3. `Sculta-Viz` — Scientific Visualization, Tufte Lints & Interactive Web Charts (`Stage 3C`)

- **Role:** Greenfield chart synthesis engine replacing trial-and-error Matplotlib/Seaborn scripts where agents ship colliding tick labels, truncated legends, deceptive axes, and unverified plots—covering both static print/deck figures and progressive-enhancement interactive web charts without waiting for `Sculta-Web`. See [docs/08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md) for the full modality and turnover spec.
- **Language Strategy:** **Tier 1 + Tier 2 Modality Packs** — Wraps pretrained **Vega-Lite JSON** directly (zero new syntax for standard charts) plus four **Tier 2 Scientific Modality Packs** lowering into `sculta-scene2d` Semantic Scene IR:
  - **`stat`:** Raincloud (half-KDE + jittered raw points + median/IQR), beeswarm (`rstar`), ECDF & Kaplan-Meier (censored ticks + asymmetric CI bands), forest / dot-interval plots, Bland-Altman, Q-Q & residual decomposition, volcano / Manhattan (with `rstar` top-hit callout repulsion).
  - **`field`:** Clustered annotated heatmaps + dendrograms (`sculta-route`), contour / isoline maps, vector / quiver fields, log-log PSD & spectrograms (shared with `Sculta-Audio`), perceptually uniform colormaps, explicit missing/`NaN` hatching.
  - **`multi`:** Aligned small multiples (locked shared scales or explicit `"Independent scale"` disclosure badge), slopegraphs, contextual inline sparklines, alluvial / Sankey flows (with flow-conservation checks).
  - **`geo`:** Thematic choropleths, area-proportional symbol maps ($\propto \sqrt{v}$ radius), cartograms, and Web Mercator area warnings.
- **High-N Hybrid Rendering:** For dense datasets (`10k–1M` points), keeps axes, ticks, reference lines, and annotations pure vector SVG while optionally rasterizing only the interior data cloud or applying extremum-preserving decimation (M4 / LTTB)—recording exact `vector_layers` vs. `raster_layers` in `figure_contract`.
- **Semantic Primitives:** Standard Vega-Lite encodings + semantic callout anchors (`peak`, `min`, `threshold`, `outlier`) + analytical context slots (`unit`, `denominator`/`n`, `uncertainty_def`, `missing_policy`, `source`) + palette tokens matched to `Sculta-Doc` themes.
- **Killer Deterministic Lints (Zero-ML):**
  - **`OCCLUSION` & `CLIPPING`:** Tick/bar/point label overlap, overplotting density score, truncated legend text, and canvas clipping.
  - **`SCALE_INTEGRITY`:** Zero-baseline enforcement on bars/areas, exact-`0` bar width check, geometry-vs-data lie factor `[0.95, 1.05]` recomputed independently of printed labels, invalid log-domain (`<= 0`/`NaN`) rejection, area-vs-radius scaling check, and dual-axis / Web Mercator area warnings.
  - **`EVIDENCE_COMPLETENESS`:** Missing units, missing denominators/`n` on rates, unnamed uncertainty definitions, silent interpolation across missing time gaps, unflagged differing scales inside small multiples, and unconserved declared flows.
  - **`PERCEPTUAL_ENCODING` & `CONTRAST`:** Pairwise perceptual distance ($\Delta E_{2000}$) under grayscale plus protanopia/deuteranopia/tritanopia (forbidding color-only encoding), continuous colormap luminance monotonicity (flagging rainbow/jet), *smallest effective difference* floor, Unicode minus `−`, and `tnum` on numeric tables.
  - **`DATA_INK_HYGIENE` (warning, non-dogmatic):** Decorative 3D/perspective on 2D data, clipped interval caps, redundant legends when direct end-labeling fits, and heavy clutter obscuring marks.
- **Crates Reused from Stages 1–2:** `sculta-core` + `sculta-scene2d` (typed 2D Semantic Scene IR, `rstar` label/beeswarm/callout repulsion solver, grayscale/CVD luminance hooks, and `usvg`/`resvg`/`tiny-skia` SVG/PNG emitters) + `sculta-route` (dendrograms).
- **Handoffs & Dual-Target Exports:**
  - **Static:** `.svg`, `.pdf`, `.png`, and `.sculta-meta.json` (with `semantic_anchors` + optional `figure_contract`) for embedding into `Sculta-Doc` or animating inside `Sculta-Motion`.
  - **Progressive-enhancement interactive web widget:** Embeds the **exact same static SVG** + accessible HTML `<table>` fallback + inline source JSON + `< 8 KB` zero-dependency ES runtime supporting 5 closed-world, keyboard-accessible interactions: (1) hover/arrow-key crosshair exact readout, (2) linked small-multiple & table brushing, (3) linear↔log / raw-point / cohort / sort toggles, (4) deterministic `renderAt(t)` time-scrubbing with `prefers-reduced-motion` static small-multiples fallback, and (5) semantic pan/zoom + CSV/SVG export.
- **Explicit Amputations:** No bespoke custom artistic infographics (use `Sculta-2D`), no full BI dashboard server, no imperative charting framework lock-in.
- **Entry / Exit Criteria:**
  - *Entry:* Stage 2 Gate passed (`sculta-core` + `sculta-scene2d`/`sculta-route` ready).
  - *Exit:* **Dual-gate independent oracle** pass (Gate A numerical source-to-vector geometry parity + Gate B delivery-size/grayscale/CVD visual inspection and Playwright interactive-state checks), `< 2%` label/legend occlusion or clipping across 25 messy real-world + scientific chart tasks, and verified `figure_contract` handoff into `Sculta-Doc` / `Sculta-Motion`.

---

## 4. `Sculta-Img` — Deterministic Image Pipelines, Mockups & PBR Textures (Pipeline Stage)

- **Role:** **Deterministic pipeline stage** replacing brittle ImageMagick/Python PIL scripts and Photoshop batch actions for device mockups, social/docs asset prep, sprite atlases, and tileable PBR texture maps. Subjective photography or generative AI art enters *upstream*; `Sculta-Img` cleans, composites, verifies, and packages it deterministically.
- **Language Strategy:** **Tier 3** (`Sculta-Pipe` linear/DAG image processing pipe DSL).
- **Semantic Primitives:**
  - `load(path)` -> `crop(aspect="16:9", focus="center"|"face_bbox")` -> `frame(device="laptop", theme="dark")` -> `badge(text, anchor="top_right", safe_pad=24)`
  - PBR texture ops: `make_tileable(blend=0.15)`, `derive_normal(strength=2.0)`, `pack_orm(ao, rough, metal)`, `atlas_pack(sprites, pad=4)`
- **Killer Deterministic Lints (Zero-ML):**
  - **`SEAM_DISCONTINUITY`:** Measures opposing-edge RGB/height delta across wrapped seams on tileable textures.
  - **`CLIPPING`:** Highlight/shadow channel clipping percentage and unpremultiplied alpha fringing/halo detection around cutouts.
  - **`CONTRAST`:** WCAG contrast ratio sampled directly against the pixel patch underneath every composited badge/text overlay.
  - **PBR & Atlas Invariants:** Normal-map unit vector norm deviation, Z-up / OpenGL vs DirectX green-channel consistency check, sprite atlas bleed/padding verification, safe-zone clip checks.
- **Crates Reused from Stages 1–2:** `sculta-core`, `image`, `tiny-skia`, `cosmic-text`, WCAG sampling from `Sculta-Doc`.
- **Handoffs & Exports:** Exports `.png`, `.webp`, `.exr`, `.ktx2`, sprite atlas JSON, and `.sculta-meta.json` (including `safe_zones` for downstream text placement in `Sculta-Doc` or PBR metadata for **3D `sculta`**).
- **Explicit Amputations:** **Strictly no subjective photo retouching** (object removal, hair masking, portrait relighting, painterly generation).
- **Entry / Exit Criteria:**
  - *Entry:* Stage 1 Gate passed (`sculta-core` ready).
  - *Exit:* 100% pass on tile seam tolerance, normal-map validity, overlay contrast, and 10x speedup over multi-step ImageMagick/headless-browser asset pipelines.

---

## 5. `Sculta-Audio` — Headless DSP, Sound Design & Mastering (Pipeline Stage & Vertical)

- **Role:** Greenfield synthesis/SFX engine and **deterministic mastering/assembly stage** replacing heavyweight DAWs and cryptic FFmpeg `filter_complex` strings for procedural sound design, narration mastering, and rhythmic bed mixing.
- **Language Strategy:** **Tier 3** (`Sculta-Pipe` DSP signal-chain + declarative timeline DSL — DSP chains naturally match left-to-right pipes).
- **Semantic Primitives:**
  - Synthesis & effects chains: `osc("saw", 110Hz) | env(a=5ms, d=120ms, s=0.3, r=80ms) | lpf(cutoff=900Hz)`
  - Mixing & mastering chains: `stem("voice", path="raw_vo.wav") | highpass(80Hz) | deess() | comp(ratio=3.0) | duck(bed="music", by=-6dB) | master(target=-14LUFS, ceiling=-1.0dBTP)`
- **Killer Deterministic Lints (Zero-ML):**
  - **`CLIPPING`:** Sample peak / inter-sample true peak `> -1.0 dBTP` or DC offset bias.
  - **`LOUDNESS`:** Integrated LUFS (ITU-R BS.1770) outside target band (e.g., `-14 ± 1.0 LUFS` web, `-16 LUFS` podcast).
  - **`PHASE`:** Negative stereo correlation (`< 0.0`) or mono fold-down attenuation collapse (> 6 dB drop).
  - **`TIMING`:** Non-zero-crossing splice clicks (instantaneous sample delta spike), unintended dead silence exceeding threshold, stem frequency-masking overlap between narration and music bed in the `1–4 kHz` intelligibility band.
- **Crates Reused from Stages 1–2:** `sculta-core`, `sculta-proof` (renders combined waveform + spectrogram + LUFS timeline PNG inline).
- **Handoffs & Exports:** Exports `.wav` (24-bit/48kHz), `.flac`, `.ogg`, `.midi`, and `.sculta-meta.json` containing `timing_cues` (beat timestamps, ducking envelopes, section onset markers) consumed directly by **`Sculta-Motion`** to lock visual cuts to audio beats.
- **Explicit Amputations:** No interactive MIDI performance recording, no third-party VST3/AU plugin hosting in v1, no subjective music composition critique.
- **Entry / Exit Criteria:**
  - *Entry:* Stage 1 Gate passed (`sculta-core` ready).
  - *Exit:* 0 clipping/DC/splice-click/LUFS failures across 15 mixing & synth tasks + verified audio-to-video sync round-trip with `Sculta-Motion`.

---

## 6. `Sculta-Stage` — Headless 3D Staging, Framing & Domain Atlas Choreography (`Stage 3D`)

- **Role:** Headless 3D staging, semantic camera solving, spatial annotation/label linting, and multi-viewport CPU proof rendering over static 3D scenes and reference atlases—replacing manual `(x, y, z)` camera/marker guesswork and slow headless-browser WebGL authoring loops.
- **Language Strategy:** **Tier 2 + Zero-Rust Adapter Protocol** (`sculta-stage.json` manifest + semantic framing helpers + stdin/stdout `ingest` adapter hook preserving host-owned YAML/JSON schemas without forcing downstream projects to abandon custom formats or write Rust tooling).
- **One Kernel, Domain Packs:**

| Domain Pack | Target Artifacts | Pack Capabilities & Semantics |
| :--- | :--- | :--- |
| **`cad` / `showcase`** | Product tours, exploded CAD assemblies (paired with upstream 3D `sculta` `.glb` exports), architectural/robotic walkthroughs | `Y-up`/`Z-up` coordinate frames, component visibility sets, section/cutaway planes, exploded-view framing, and multi-viewport callout placement |
| **`anatomy` / `medical`** | Non-diagnostic anatomical & neuroscience atlases (e.g., `brain-atlas`), surgical/biomechanical reference plates | `RAS`/`LPS` coordinate frames, canonical views (`axial`, `coronal`, `sagittal`, `ventral`, `oblique-*`), bilateral `L`/`R` hemisphere parity & midsagittal cutaway clipping, tractography/polyline streamlines (`.tck`/`.trk`/JSON) + endpoint-connectedness checks, sulcus/lesion surface snapping, and optional pre-segmented surface/labelmap inputs |

- **Zero-Rust Host Adoption Protocol (Progressive Ladder):**
  - **Tier 0 — Manifest Only (`sculta-stage.json`, zero code):** Declaratively binds `pack`, `coord_system`, `units`, multi-viewport profiles (e.g., `wide` + `compact` lesson shells), entity-to-mesh/polyline patterns, and lint thresholds. Ships as a prebuilt static binary (`nix` / `brew` / `npx` / `uvx` / GitHub Releases) with `sculta-stage init` asset discovery and starter manifest scaffolding.
  - **Tier 1 — Native `adapter.ingest` Hook (~50–80 LOC in host's own language):** Configured as a stdin/stdout command (Node, Python, Go) in `sculta-stage.json` that invokes the host repository's existing schema/catalog parser, forwards host schema/catalog errors verbatim into `LintReport`, and projects domain scenes/cues into `Sculta-Stage`'s flat canonical Scene IR JSON. Custom binary geometry (e.g., compressed streamline buffers) plugs in via a one-line preprocess/export step to standard polyline JSON/binary.
  - **Read + Diagnose + Suggest (never mangle host YAML):** Rather than owning a YAML emitter that strips comments or domain formatting, `Sculta-Stage` returns structured remediation payloads (`suggested_fix` solved `camera` poses, surface-snapped `mni`/`pointsMni` coordinates) and `.sculta-meta.json` sidecars for the agent or host script to apply cleanly.
- **Semantic Primitives:**
  - `frame(teaching=[...], context=[...], view="oblique-posterior", margin=0.12, viewports=["wide", "compact"])`
  - `cutaway(plane=..., ratio=...)`, `snap_surface(target=...)` / `snap_between(a, b)` (for markers/curves), `label(target, text)`
- **Killer Deterministic Lints (Zero-ML):**
  - **`CLIPPING`:** Multi-viewport (`wide` + `compact`) teaching-geometry coverage, safe-margin clipping, and screen-space centering (excluding context shells unless explicitly targeted).
  - **`OCCLUSION`:** CPU z-buffer visibility fraction per teaching mesh and curve endpoint (catches buried targets and stacked bilateral symmetry).
  - **`COLLISION` & `CROSSING`:** Projected 2D label pill overlap and leader-line crossings checked via `rstar`.
  - **`NEAR_GAP` / `CLEARANCE`:** 3D marker spheres, pins, and sulcus curves verified for surface/curve contact rather than floating off-mesh.
  - **`UNCONNECTED`:** Visible curve/tract bundles checked against declared endpoint entities or active subset filters (zero dangling fibre bundles).
  - **`CONTRAST` & `TIMING`:** WCAG contrast sampled behind projected labels and active signal overlays (plus policy checks such as selection dimming active tracers or non-zero `turntable` on labeled scenes), alongside cue/cascade dwell and ordering checks.
- **Crates Reused from Stages 1–2:** `sculta-core` (`sculta-mcp`, `sculta-tx`, `sculta-lint`, `sculta-proof`, `sculta-meta`), `sculta-scene2d` (projected 2D overlay Scene IR, `rstar` label-collision solver, `cosmic-text` label measurement), `sculta-route` (leader-line routing), plus a pure-Rust static mesh/polyline loader (`gltf`) and CPU software rasterizer.
- **Handoffs & Exports:** Inline multi-viewport CPU PNG contact sheet (`wide` + `compact` + teaching-bbox debug overlay), static rendered `.png` plates, solved camera/marker JSON, and `.sculta-meta.json` populated with projected 2D `semantic_anchors` so `Sculta-2D` routes callouts onto 3D plates, `Sculta-Doc` embeds verified figures, and `Sculta-Motion` animates sequenced shots.
- **Explicit Amputations:** Strictly non-diagnostic reference atlases, education, and scientific visualization over pre-segmented static geometry—no clinical/diagnostic DICOM/PACS viewing or patient-specific diagnostic claims; no ML segmentation or volumetric raymarching in v1; no constructive 3D solid modeling/CSG (handled by upstream 3D `sculta`); no interactive WebGL viewer runtime (host web apps remain the runtime and external oracle).
- **Entry / Exit Criteria:**
  - *Entry:* Stage 2 Gate passed (`sculta-core` + `Sculta-2D` spatial/label primitives ready).
  - *Exit:* `>= 95%` pass rate verified independently by a headless WebGL/Playwright oracle across 15 reference scenes (CAD assemblies + anatomical atlas lessons such as `brain-atlas`), `> 25x` faster inner-loop proof than headless WebGL, and verified zero-Rust `ingest` adapter + `.sculta-meta.json` handoff into `Sculta-2D`/`Sculta-Doc`.

---

## Appendix A: Optional Closed-Snapshot Data Slicer (`sculta-slice` Connector)

Structured websites, databases, and connected atlases are open-world *only* when queried live over the network; a **frozen local snapshot** (`.duckdb`, `.sqlite`, `.parquet`, or static crawled JSON-LD graph) is **closed-world**. Rather than inventing a new query DSL (which triggers the DSL tax against SQL), an optional lightweight read-only connector pairs cleanly with `Sculta-Viz` and `Sculta-Doc`:

- **Language Strategy:** **Tier 1** — Native **DuckDB / SQLite SQL** (zero custom DSL).
- **Sculta-Inspired Safeguards:**
  1. `inspect` returns compressed schema skeletons, inferred foreign-key join paths, cardinality profiles, null/orphan lints, and token-bounded row previews (never raw table dumps).
  2. `eval` runs read-only analytical SQL (`strict=true` enforces non-empty outputs, non-null key invariants, and explicit row caps).
  3. `tx` manages named working sets/breadcrumbs so an agent tracks explored slices cleanly without losing provenance.
  4. `export` writes tidy CSV/Parquet slices + `.sculta-meta.json` schema metadata directly into **`Sculta-Viz`** or **`Sculta-Doc`** tables.

---

## Appendix B: Optional Low-Priority `Sculta-Web` (`Stage 3E` — Closed-World Static Sites)

Parked intentionally **after Stage 3D** so ~70% of its shared plumbing (`sculta-scene2d`, `sculta-route`, `Sculta-Viz` interactive charts, `Sculta-Stage` multi-viewport `Location`/proof strips, zero-Rust `ingest` adapters, and the Playwright oracle) already exists—preventing any drag on flagship stages. Full specification in [docs/08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md).

- **Role:** Thin `sculta-core` wrapper over an off-the-shelf pure-Rust HTML/CSS subset layout engine (`blitz-dom`/`stylo` + `taffy` + `parley` + `tiny-skia`) for verified, multi-plane, responsive, zero-build static sites (barometer: `site/` / `sculta-variants.github.io` + `DESIGN.md`).
- **Anti-DSL-Tax 2-Step Ladder:**
  - **Step 1 (Tier 1.5 — zero new authoring syntax):** Standard HTML + CSS + `sculta-web.json` / `DESIGN.md` frontmatter manifest (planes, breakpoints, policy ceilings, finite UI states). Lints `A11Y_VIOLATION`, `DESIGN_TOKEN_DRIFT`, `BROKEN_REF`, `BUNDLE_BUDGET`, and stateful two-plane `CONTRAST` against a headless Playwright + `axe-core` oracle (`>= 20×` inner-loop speedup, zero visual regression).
  - **Step 2 (Tier 2 — optional, gated on Step 1 evidence):** Additive compile-away HTML custom elements (`<sc-tabs>`, `<sc-binder>`, `<sc-dialog>`, `<sc-copy-code>`, `<sc-diagram>`, `<sc-viz>`/`<sc-bar-plate>`, `<sc-data>`) emitting pre-rendered semantic HTML5 + minimal vanilla ES `app.js` + CSS with zero fallback drift (`>= 2.0×` token/ARIA win without visual regression).
- **Explicit Amputations:** No open-world SPAs, arbitrary imperative JS, remote APIs/auth, custom hand-written CSS layout engine, or lossless import/round-tripping of arbitrary legacy HTML/CSS sites.
