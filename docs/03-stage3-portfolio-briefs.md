# Stage 3 Portfolio Briefs: Compounding Verticals & Pipeline Stages

Once `sculta-core` (Stage 1) and `Sculta-2D`'s spatial/routing kernel (Stage 2) pass Gate 1 and Gate 2, Stage 3 expands into high-moat verticals and deterministic pipeline stages that share crates and coordinate via `.sculta-meta.json`.

---

## 1. `Sculta-EDA` — Schematics & PCB Layouts (High-Moat Vertical)

- **Role:** Greenfield replacement for raw KiCad S-expression editing (`.kicad_sch` / `.kicad_pcb` manual UUIDs + coordinates) and fragile GUI EDA scripting.
- **Language Strategy:** **Tier 3** (`Sculta-Pipe` symbolic netlist + constraint layout DSL).
- **Semantic Primitives:**
  - `part(refdes, footprint, lib)` / `block("power_buck") { ... }`
  - Symbolic pin-to-net pipe chains: `mcu.TX -> shift.A1 | pullup(10k, rail="3V3")`
  - Constraint placement & differential pairs: `decouple(cap=100nF, pin=mcu.VDD, max_dist=3mm)`, `diff_pair(usb.DP, usb.DM, z0=90ohm)`, `keepout(zone="antenna", layers="all")`
- **Killer Deterministic Lints (Zero-ML):**
  - **`ERC_ERROR`:** Floating input pins, two output pins shorted, unconnected power flags, voltage-domain mismatches (e.g., 5V output wired directly to 3.3V-max input), missing decoupling caps exceeding pin distance limits.
  - **`DRC_ERROR`:** Trace-to-trace / pad-to-pad clearance, trace width below current-carrying ampacity rule, unrouted nets (`UNCONNECTED`), silkscreen-over-exposed-pad overlap, keepout violations, drill-to-edge minimum margin.
- **Crates Reused from Stages 1–2:** `sculta-core` (MCP/CoW `tx`/lint/PNG), `Sculta-2D`'s `rstar` spatial clearance engine, A* grid/octilinear router (adapted for multi-layer PCB tracks + vias), and glyph measurement for readable silkscreen/schematic labels.
- **Handoffs & Exports:**
  - Exports `.kicad_sch`, `.kicad_pcb`, SPICE netlist, Gerber/Excellon fabrication zips, schematic `.svg`/`.pdf`, and layered top/bottom PNG proofs.
  - Emits `.sculta-meta.json` populated with `keepouts_3d` (board outline + tall components + connector port rects) so **3D `sculta`** cuts matching enclosure apertures automatically.
- **Explicit Amputations:** No full SPICE analog transient/RF EM field simulation, no importing/round-tripping messy legacy proprietary Altium/OrCAD binaries.
- **Entry / Exit Criteria:**
  - *Entry:* Stage 2 Gate passed (`Sculta-2D` router + clearance kernel verified).
  - *Exit:* 100% ERC/DRC pass validated independently by headless `kicad-cli` across 15 reference boards (power, MCU+USB-C, sensor breakout, 4-layer mixed-signal).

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
  - **`TIMING` (Discontinuity / Teleport Check):** Flags sudden position/scale discontinuities across adjacent frames outside explicit cuts.
  - **`CONTRAST`:** WCAG contrast check across animated background transitions.
- **Crates Reused from Stages 1–2:** `sculta-core`, `Sculta-2D` scene graph + `cosmic-text` text bounds + `tiny-skia`/`resvg` CPU frame rasterizer (multi-threaded Rayon frame pipeline).
- **Handoffs & Exports:**
  - Consumes `Sculta-2D`/`Sculta-Viz`/`Sculta-Img` `.svg`/`.png` + `.sculta-meta.json`, plus `Sculta-Audio` `.wav` + `timing_cues`.
  - Inline proof is a **millisecond filmstrip contact-sheet PNG** showing key timestamps + transition midpoints.
  - Exports `.mp4` (H.264/H.265), `.webm`, `.gif`, and vector Lottie JSON (`.json`).
- **Explicit Amputations:** No 3D character rigging/VFX compositing, no green-screen roto, no NLE timeline scrubbing of raw multi-cam camera footage.
- **Entry / Exit Criteria:**
  - *Entry:* Stage 2 Gate passed (`Sculta-2D` scene graph & CPU rasterizer ready).
  - *Exit:* >20x faster storyboard+filmstrip verification vs. Manim/Remotion, 0 spatio-temporal overlap/clipping/reading-speed defects across a 15-video technical explainer suite.

---

## 3. `Sculta-Viz` — Linted Data Visualization & Cartography (Quick Stage Accelerator)

- **Role:** Greenfield chart synthesis engine replacing trial-and-error Matplotlib/Seaborn scripts where agents ship colliding tick labels, truncated legends, and deceptive axes.
- **Language Strategy:** **Tier 1** — Wraps pretrained **Vega-Lite JSON** directly (zero new chart syntax) + small semantic annotation overlay (`annotate(peak(series), "Launch")`).
- **Semantic Primitives:** Standard Vega-Lite encodings + semantic callout anchors (`peak`, `min`, `threshold`, `outlier`) + palette tokens matched to `Sculta-Doc` themes.
- **Killer Deterministic Lints (Zero-ML):**
  - **`OCCLUSION`:** Tick-label overlap, bar/point label overlap, overplotting density score (points overlapping > threshold), truncated legend text.
  - **`CLIPPING`:** Labels/annotations clipped outside SVG canvas bounds.
  - **`CONTRAST` & Colorblind Safety:** Computes pairwise perceptual distance ($\Delta E_{2000}$) of categorical series colors under simulated deuteranopia/protanopia—flagging indistinguishable series.
  - **Statistical Honesty Warnings:** Bar charts with non-zero baseline axes, dual-axis scale distortion warnings, missing axis units/titles.
- **Crates Reused from Stages 1–2:** `sculta-core` + `Sculta-2D`'s `rstar` label-collision solver + `usvg`/`resvg`/`tiny-skia`.
- **Handoffs & Exports:** Exports `.svg`, `.png`, standalone interactive `.html`, and `.sculta-meta.json` (with `semantic_anchors` per data series/callout) for embedding into `Sculta-Doc` or animating inside `Sculta-Motion`.
- **Explicit Amputations:** No bespoke custom artistic infographics (use `Sculta-2D`), no full BI dashboard server.
- **Entry / Exit Criteria:**
  - *Entry:* Stage 1 Gate passed (`sculta-core` + R-tree overlap utilities ready).
  - *Exit:* <2% label/legend occlusion or clipping across 25 messy real-world chart tasks vs. baseline Matplotlib/raw Vega-Lite.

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

## Appendix: Optional Closed-Snapshot Data Slicer (`sculta-slice` Connector)

Structured websites, databases, and connected atlases are open-world *only* when queried live over the network; a **frozen local snapshot** (`.duckdb`, `.sqlite`, `.parquet`, or static crawled JSON-LD graph) is **closed-world**. Rather than inventing a new query DSL (which triggers the DSL tax against SQL), an optional lightweight read-only connector pairs cleanly with `Sculta-Viz` and `Sculta-Doc`:

- **Language Strategy:** **Tier 1** — Native **DuckDB / SQLite SQL** (zero custom DSL).
- **Sculta-Inspired Safeguards:**
  1. `inspect` returns compressed schema skeletons, inferred foreign-key join paths, cardinality profiles, null/orphan lints, and token-bounded row previews (never raw table dumps).
  2. `eval` runs read-only analytical SQL (`strict=true` enforces non-empty outputs, non-null key invariants, and explicit row caps).
  3. `tx` manages named working sets/breadcrumbs so an agent tracks explored slices cleanly without losing provenance.
  4. `export` writes tidy CSV/Parquet slices + `.sculta-meta.json` schema metadata directly into **`Sculta-Viz`** or **`Sculta-Doc`** tables.
