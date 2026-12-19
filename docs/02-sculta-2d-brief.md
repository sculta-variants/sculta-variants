# Stage 2 Brief: `Sculta-2D` (Flagship — Constraint-Driven Figures, Plans & Diagrams)

- **Stage:** Stage 2 (Flagship Larger Win — unlocks the core spatial/routing engine for the rest of the suite)
- **Role:** Greenfield replacement for raw LLM SVG/TikZ hallucination, rigid Mermaid/Graphviz layouts, and heavyweight GUI CAD/Illustrator scripting
- **Language Strategy:** **Tier 3** — Minimal `Sculta-Pipe` 2D constraint + routing DSL with lazy topic disclosure via `inspect(topic=...)`
- **Timeline Estimate:** 8–12 weeks across phased kernel milestones + Gate 2 benchmark report

---

## 1. Mission & "One Kernel, Five Domain Packs"

LLMs fail systematically at raw SVG, TikZ, and coordinate-based drawing because predicting absolute `(x, y)` coordinates, text string widths, connector waypoints, and obstacle clearance in a single forward pass causes colliding labels, floating arrows, overlaps, and clipped edges. Meanwhile, auto-layout graph engines (Mermaid, Graphviz) fail as soon as the task needs exact spatial zones, dimensional blueprints, mechanical callouts, or custom figures.

`Sculta-2D` introduces a single pure-Rust **constraint + routing + glyph-aware labeling + spatial lint kernel** with pluggable domain lint packs serving **five high-value verticals**:

| Domain Pack | Target Artifacts | Key Pack Primitives | Pack-Specific Lints |
| :--- | :--- | :--- | :--- |
| **`figure`** | Technical & scientific figures, state machines, block schematics | `box`, `node`, `group`, `callout`, `arrow`, `curve`, `brace` | `COLLISION`, `CROSSING`, `CLIPPING`, `LEGIBILITY` |
| **`arch`** | System, cloud, and software architecture diagrams | `zone` (trust boundary), `service`, `store`, `queue`, `flow(protocol:, encrypted:)` | SPOF detection, unencrypted cross-boundary `flow`, cyclic dependencies, port saturation |
| **`plan`** | Architectural floor plans, room/campus/rack/booth layouts | `room`, `wall`, `door(swing:)`, `window`, `corridor`, `fixture`, `dim()` | BFS egress reachability, minimum corridor/doorway width (`CLEARANCE`), door-swing occlusion, area targets |
| **`cad2d`** | 2D mechanical drawings, laser/CNC profiles, exploded callout sheets (paired with 3D `sculta`) | `poly`, `arc`, `fillet`, `hole`, `centerline`, `hatch`, `dim_linear`, `dim_rad`, `import_proj()` | Closed profile / non-self-intersection, dimension closure/redundancy, clearance tolerance, standard sheet scale fit |
| **`wire`** | Low/mid-fi UI wireframes & responsive flow screens *(low-fi structural wireframes only; styled responsive web pages belong to optional Stage 3E `Sculta-Web`)* | `screen`, `header`, `nav`, `form_field`, `btn`, `modal`, `flow_link` | Minimum tap/click target bounds (`44x44pt` equivalent), truncation, focus-flow order, viewport clip |

---

## 2. Explicit Scope Amputations (Do Not Build)

- **No expressive, organic, or artistic vector illustration:** Character art, painterly strokes, hand-drawn brushwork, and bespoke branding logos belong to human/VLM illustration tools.
- **No lossless round-tripping of legacy `.dwg`, `.ai`, or `.fig` files:** Code/spec is the source of truth; read-only import is limited to clean SVG/projection geometry (e.g., from 3D `sculta`).
- **No 3D solid modeling or CSG:** Handled natively by 3D `sculta`; `Sculta-2D` consumes orthographic/section SVGs + `.sculta-meta.json` from 3D `sculta`.
- **No interactive canvas GUI:** Headless CLI + 4-tool MCP server (`eval`, `inspect`, `tx`, `export`) + instant CPU PNG proof only.

---

## 3. Semantic Constraint & Pipe DSL Sketch

Agents declare *relationships and invariants*, never manual pixel math. Text widths are measured dynamically before solving geometry so boxes size cleanly to their labels:

```text
pack("arch")
units("px")
theme("clean-light")

# Declarative zones and nodes (boxes auto-fit text unless fixed)
net = zone("Private VPC", trust="internal", pad=24) {
  api = service("Ingress API", ports=[west, east, south])
  q   = queue("Job Queue") | east_of(api, gap=64) | align_y(api)
  db  = store("Primary DB") | south_of(q, gap=56) | align_x(q)
}

client = actor("Web Client") | west_of(net, gap=72) | align_y(api)

# Semantic port-to-port routing avoids obstacles automatically
route(client.east -> api.west, label="HTTPS", encrypted=true)
route(api.east -> q.west, label="Enqueue")
route(q.south -> db.north, style="dashed", label="Persist")

# Cross-boundary check triggers lint warning/error if encrypted=false
```

For `plan` or `cad2d` packs, the same semantic model expresses physical constraints without manual arithmetic:

```text
pack("plan")
units("m")

hall = corridor("Main Hall", w=1.8, h=8.0)
lab  = room("Wet Lab", w=4.5, h=4.0) | east_of(hall, flush=true) | align_top(hall)
door(between=(hall, lab), at=center, width=1.0, swing="into:hall")
dim(lab.north_wall, label="4.50 m")
```

### 3.1 Formal Language Budget & Stratified Single-Pass Pipeline

Conforming to [docs/00-suite-charter.md](./00-suite-charter.md) §3.1, `Sculta-2D` keeps its custom Tier 3 DSL strictly Sub-Turing:

- **Surface syntax (Type 2):** Unambiguous CFG (LL(1)/Pratt parser; `< 250` tokens of EBNF disclosed lazily via `inspect(topic="grammar")`).
- **Evaluation computability (`total_bounded`):** No `while`, no unbounded recursion, no mutable reassignment, and **no conditional branching on solved coordinates**.
- **Day-1 provenance seam:** Carry `SourceProvenance { span, instance_path: Option<String> }` on every entity and constraint entering Cassowary, `sculta-route`, and `sculta-scene2d` so solver conflicts and future unrolled instances trace back to exact authoring lines.
- **Flat-first v1.0 repetition decision:** Lock the Sub-Turing ceiling and provenance seam now, while **deferring** bounded `for` / non-recursive `template` syntax until Phase 2.1 prototyping and Gate 2 fixtures show whether 5–20 entity diagrams suffer repetition bloat (or favor domain helpers like `grid(...)` / `row(...)`; see Open Question 3 in §8).

```text
CFG Parse -> [Opt. Future Static Unroll] -> Static Type/Port/Unit Check (Type 1) -> Glyph Measure -> Linear Solve -> Route -> Label Place -> Concrete sculta-scene2d IR -> Layer 1/2 Lint -> Export + Meta
```

---

## 4. Core Engine Architecture (Pure Rust)

1. **Glyph-First Measurement (`cosmic-text`):**
   - Measure every node label, edge caption, and dimension callout *before* running layout solving so node minimums reflect true rendered text bounding boxes at the configured font and padding.
2. **Deterministic 2D Constraint Solver (`cassowary` / linear-relational solver + topological layering):**
   - Translates `east_of`, `south_of`, `align_x`, `align_y`, `inside`, `flush`, `grid`, and fixed dimensions into linear constraints.
   - **Exact Conflict Attribution:** When an agent creates an unsatisfiable or over-constrained specification (`OVERCONSTRAINED`), the solver reports the exact conflicting constraint lines/variables (never silent garbage coordinates).
3. **Obstacle-Avoiding Orthogonal & Octilinear Router:**
   - Operates on a hierarchical visibility/Hanan grid built from obstacle margins, channel tracks, and port anchors.
   - Uses weighted A* with explicit penalties: path length, bend count (turns), channel crowding, obstacle clearance violations, and edge crossings—plus parallel bus-bundling for multi-line schematics/architectures.
4. **Collision-Free Label Placement:**
   - Generates candidate anchor slots (midpoint-above, midpoint-below, shifted-tangent, callout-leader) for every edge label and dimension text, scoring candidates against an `rstar` R-tree of all placed nodes, segments, and existing labels to pick the zero-overlap winner.
5. **Spatial Index & Vector/Raster Pipeline (`rstar`, `usvg`, `resvg`, `tiny-skia`, `dxf`):**
   - Runs O(n log n) spatial overlap/near-gap queries directly on the solved scene graph, then emits deterministic SVG, DXF, PDF, CPU-rendered inline PNG proof, and `.sculta-meta.json`.

**Workspace Crate Split (Stage 3 Reuse Boundary):** Stage 2 organizes the engine into three crates rather than one monolith: **`sculta-scene2d`** (typed 2D Semantic Scene IR, `cosmic-text` glyph measurement, `rstar` label-collision solver + point/beeswarm/callout repulsion and grayscale/CVD luminance hooks reused by Stage 3C `Sculta-Viz`, universal 2D spatial/contrast lints, SVG/PNG/`.sculta-meta.json` emitters—consumed across `Sculta-2D`, `Sculta-EDA` *(schematics & board proof renders)*, `Sculta-Viz`, `Sculta-Motion`, and `Sculta-Stage`), **`sculta-route`** (Hanan/visibility A* orthogonal router + optional Sugiyama hierarchical rank seeder—reused by `Sculta-EDA` *(schematics only; multi-layer PCB routing lives in a separate Stage 3 PCB router seam)*, `Sculta-Viz` dendrograms, and `Sculta-Stage` leaders), and **`sculta-2d`** (the linear constraint solver, pipe DSL, and five domain packs).

---

## 5. Universal & Pack-Specific Deterministic Lints

All diagnostics conform to [docs/00-suite-charter.md](./00-suite-charter.md)'s envelope and exit codes (`0/1/2/3`):

- **Universal Geometry & Readability Lints:**
  - `OVERCONSTRAINED` (error): Contradictory relative/fixed constraints with exact conflicting statements named.
  - `COLLISION` (error): Text-on-node, text-on-text, text-on-edge, or unintended node-on-node intersection.
  - `NEAR_GAP` (warning; Layer 2 soft hygiene): Elements within `0.1..6.0px` (or tolerance threshold)—neither flush/snapped nor cleanly separated.
  - `UNCONNECTED` (error): Dangling route endpoint, invalid port reference, or orphan component when strict topology is required.
  - `CLIPPING` (error): Geometry or label outside explicit artboard/sheet margins.
  - `CONTRAST` / `LEGIBILITY` (error/warning): WCAG contrast check and minimum font/stroke readability floor.
  - `CROSSING` (warning/metric): Reports exact edge-crossing count and offending pairs when crossing minimization fails to reach zero.
  - `EVIDENCE_COMPLETENESS` (planned Tufte hook): Enforces arrow-semantics labeling (preferring specific action verbs over generic unlabeled connectors where flow/causal roles are declared, without decorative reciprocal arrows) and exact node-ID + directed `(source_id, target_id)` edge-pair inventory parity (not just counts). See [docs/08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md).
- **Pack-Specific Lints:**
  - **`arch`:** Unencrypted cross-trust-boundary flow (when security boundaries are declared), single points of failure (`spof=false` requirement), orphan zones, port fan-out overload.
  - **`plan`:** BFS/A* reachability from named egress/entrance to every room (radius = wheelchair/person clearance), corridor/doorway minimum width (`CLEARANCE`), door swing collisions with fixtures/opposite doors.
  - **`cad2d`:** Open contour where closed profile required, self-intersecting loops, conflicting/unclosed dimension chains, standard sheet scale fit.

**Four-Layer Mapping & Day-1 Craft Floor:** Under [docs/00-suite-charter.md](./00-suite-charter.md) §4.3.1, **Layer 1** (`error`, exit `3` rollback) owns `OVERCONSTRAINED`, `COLLISION`, `UNCONNECTED`, `CLIPPING`, WCAG `CONTRAST`, and pack-hard invariants (egress reachability, open/self-intersecting `cad2d` contours, unencrypted cross-boundary `arch` flows when declared), while **Layer 2** holds declared `EVIDENCE_COMPLETENESS` parity checks (`error` when declared) and soft hygiene (`NEAR_GAP`, `CROSSING`, `LEGIBILITY` `warning`s). To avoid repeating `Sculta-Doc` v1.0's `3.74` boxed-card gap, **Layer 3** ships a Day-1 craft floor: bundled `IBM Plex` typography, curated multi-palette drafting themes, tuned bus-bundling and bend/crossing objective weights in `sculta-route`, proportional padding rhythms, and `inspect(topic="recipes")`. **Layer 4** evaluates holistic figure clarity via Flagship + Fast blind panels (routing shortfalls back into Layer 3, never Layer 1).

---

## 6. Cross-Tool Integration

- **Upstream from 3D `sculta`:** `import_proj("part_ortho.svg", role="elevation")` reads 3D `sculta`'s exported SVG + `.sculta-meta.json` (`semantic_anchors` like bore centers, outer bounds, section planes) so `Sculta-2D` attaches clean extension lines, datum callouts, and dimension chains without re-guessing coordinates.
- **Downstream into `Sculta-Doc` & `Sculta-Motion`:** Exports `.svg` + `.sculta-meta.json` exposing `bounds`, `semantic_anchors` (every named node/zone bbox and ports), `palette_tokens`, and `safe_zones` so `Sculta-Doc` embeds crisp plates and `Sculta-Motion` animates individual semantic nodes smoothly by name.

---

## 7. Phased Build Plan (8–12 Weeks) & Gate 2 Criteria

| Phase | Weeks | Deliverable |
| :--- | :---: | :--- |
| **Phase 2.1: Core Scene Graph & Constraint Solver** | 1–3 | `sculta-core` integration, glyph measurement (`cosmic-text`), linear constraint solver with conflict attribution, `figure` pack basics, SVG/PNG export. |
| **Phase 2.2: Orthogonal Router & Label Solver** | 4–6 | Hanan/visibility A* router with crossings/bend minimization, `rstar` label placement solver, universal collision/near-gap/contrast lints. |
| **Phase 2.3: Domain Packs & 3D Bridge** | 7–9 | `arch`, `plan` (BFS egress + clearance + door swings), `cad2d` (DXF + `import_proj()` from 3D `sculta`), `wire` pack, `.sculta-meta.json` emitter. |
| **Phase 2.4: Hardening & Gate 2 Benchmarks** | 10–12 | Performance tuning (`<50 ms` warm render+lint), `inspect(topic=...)` concise docs, execute 25-task Gate 2 benchmark suite. |

**Gate 2 Funding Threshold (Must Pass to Unlock Stage 3):**
- `< 5%` structural defect rate (collisions, text-over-line, clipped labels, dangling ports, egress/clearance errors) across the 25-task suite vs. raw LLM SVG, Mermaid/D2, and TikZ baselines.
- `>= 3.0x` fewer repair turns to clean pass vs. raw LLM SVG.
- `< 50 ms` p50 warm `eval` + lint + PNG proof.

---

## 8. Technical Risks & Open Questions for Detailed Design

- **Over-constrained solver UX:** Standard Cassowary errors are cryptic; detailed design must preserve symbolic source provenance on every variable/constraint so conflict messages map back to exact user/agent statements.
- **Dense crossing routing performance:** A* across high-density diagrams (>80 nodes) can spike latency; mitigation is hierarchical zone-first routing (route inter-zone trunks first, then intra-zone edges) and bounded search budgets with clean fallback diagnostics.
- **Open Question 1 (Constraint vs. Force-Directed Hybrid):** Should `figure` / `arch` allow an optional `auto_arrange()` Sugiyama/hierarchical seed *before* constraint tightening for completely unpositioned graphs? *(Recommended yes—living in `sculta-route` as an explicit opt-in pass feeding fixed initial ranks into the deterministic solver, reused by `Sculta-EDA` schematics and making optional Graphviz `.dot` / Mermaid flowchart `ingest` adapters straightforward without turning DOT/Mermaid into the suite's core rendering DSL.)*
- **Open Question 2 (DXF Entity Subset):** Which exact DXF version and entity subset (`LINE`, `LWPOLYLINE`, `ARC`, `CIRCLE`, `TEXT`/`MTEXT`, `DIMENSION`, layers) are needed for clean CAD interoperability without chasing full AutoCAD parity? *(Recommended R2010 ASCII DXF restricted to those 7 clean entities.)*
- **Open Question 3 (Repetition Syntax Trigger):** Locked **flat-first** for v1.0: ship Phase 2.1 with `SourceProvenance { span, instance_path: Option<String> }` and no loop/template syntax; revisit bounded static `for` / non-recursive `template` unrolling (or domain helpers like `grid(...)` / `row(...)`) only if Phase 2.1 prototyping or Gate 2 fixtures demonstrate repetition bloat on 5–20 entity diagrams.
