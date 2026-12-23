# Funding-Gate Benchmark & Verification Methodology (`sculta-bench`)

Every stage in this roadmap is gated by an **empirical, reproducible benchmark** modeled directly on `sculta` vs. headless Blender 5.3 (`bpy`)—testing both **system efficiency** and **end-to-end LLM agent reliability**. No tool moves from prototype to next-stage funding on subjective impressions alone.

---

## 1. Standardized Metric Matrix

Every gate measures the exact same seven dimensions under controlled hardware and model settings:

| Dimension | Metric | Collection Method |
| :--- | :--- | :--- |
| **1. Speed** | Cold-start & warm `eval + lint + proof` latency (p50 / p95 ms) | Automated wall-clock harness (`sculta-bench`) over N=5 runs/task |
| **2. Footprint** | Binary size on disk (MB) & peak resident memory RSS (MB) | `hyperfine` / `/usr/bin/time -l` (macOS) / `/usr/bin/time -v` (Linux) |
| **3. Token Efficiency** | Total LLM completion tokens + total tool-call turn count to clean pass, plus **`tokens_per_passing_artifact`** (all-run tokens incl. failures/timeouts ÷ verified passes) reported alongside completed-run means to avoid timeout survivorship bias | Recorded directly from agent harness transcripts across matched prompts |
| **4. Turn Efficiency** | Mean repair turns required after initial generation | Transcript count of post-draft fix iterations |
| **5. Independent Structural Pass Rate** | % of tasks passing **every** external geometric/typographic/rule check with zero errors | Graded by an **external, independent oracle verifier** (never self-graded!) |
| **6. Blind Aesthetic / Rubric Score** | 1–5 human or multi-provider blind rubric score on layout, legibility, and hierarchy — **Gate 1 `v2` (`2026-12-23`):** gated on **`mean_oracle_gated_blind_score`** (`0.0` credit on oracle fail/timeout/degenerate), with raw unconditional `mean_blind_score` always reported alongside | Prevents "degenerate pass" gaming (e.g., tiny unreadable 4pt text inside a huge box to pass overflow checks) without rewarding broken/timed-out renders |
| **7. Cost per Passing Artifact** | Estimated inference + compute cost per verified pass ($) | Calculated from token ledger + runtime wall time |

---

## 2. Anti-Gaming & Fairness Controls

A deterministic linter can trivially grade its own output as 100% clean if its checks match its bugs. To guarantee credible funding-gate evidence:

1. **Independent External Oracle (No Self-Grading):**
   - **`Sculta-Doc` Gate 1 Oracle:** Renders both `Sculta-Doc` PDFs and baseline `python-pptx`/Chrome PDFs to high-res images + extracts exact PDF glyph/shape bounding boxes via `pdfium`/`poppler` (`pdftotext -bbox-layout` + pixel collision/contrast verification) to verify overflow, overlap, clipping, and WCAG contrast uniformly across *all* tools.
   - **`Sculta-2D` Gate 2 Oracle:** Parses final exported `.svg` files independently (via `usvg` flattened paths + rasterized pixel analysis + `tesseract`/glyph mask overlap checks) to verify text-over-line collisions, node-on-node overlaps, disconnected arrow endpoints, and canvas clipping regardless of which tool generated the SVG.
   - **`Sculta-EDA` Gate 3 Oracle:** Runs stock headless `kicad-cli sch erc` and `kicad-cli pcb drc` independently on exported KiCad files.
   - **`Sculta-Stage` Gate 3D Oracle:** Renders solved scenes independently in a headless WebGL viewer (e.g., Playwright + Three.js or the host atlas viewer) across wide and compact viewports to verify projected screen-space teaching bounds, visibility, label overlap, and clipping.
   - **`Sculta-Viz` Gate 3C Dual-Gate Oracle:** (A) **Numerical / structural:** recomputes expected mark positions, totals, extrema, intervals, and missing-value flags from source CSV/JSON independently of printed labels and asserts parity against parsed SVG/PDF vector geometry (plus node/edge ID inventory parity for diagrams); (B) **Visual:** rasterizes at intended delivery size plus grayscale and simulated CVD views to check clipping, overlaps, hidden zeros/endpoints, and contrast/stroke survival—plus Playwright exercise of interactive web widget controls, brushing, `renderAt(t)`, and `prefers-reduced-motion`.
   - **`Sculta-Web` Stage 3E Oracle *(optional appendix)*:** Drives headless Playwright + `axe-core` across declared viewports and finite UI states to verify real-browser layout/overflow parity, computed stateful contrast, ARIA/keyboard flows, console cleanliness, and zero external network requests.
2. **Multi-Model Agent Panel:** Run every task across **3 distinct model tiers/families** (e.g., Flagship + Fast/mid-tier coding models across providers) so benchmarks measure architectural leverage rather than single-model prompt tuning—and directly test whether Layer 3 craft defaults raise the aesthetic floor across capability tiers.
3. **Four-Layer Metric Binding & Goodhart Guardrail:** Per [docs/00-suite-charter.md](./00-suite-charter.md) §4.3.1, **Metric 5** binds strictly to **Layer 1** hard structural invariants (plus explicitly declared **Layer 2** policy specs), as independently re-verified by the external oracle (§2.1), while **Metric 6** measures **Layer 4** holistic visual/communication quality. Blind rubric shortfalls feed back into **Layer 3** defaults (themes, primitives, solver weights, recipes)—never into Layer 1 rollback errors.
4. **Matched Prompts, Caps & Clean Environment:**
   - Identical natural-language task specification given to the candidate tool and each baseline.
   - Fixed turn budget (e.g., max 6 agent turns per task) and identical starting clean directory.
   - **Degenerate-Solution Rejection:** Any output that passes structural checks by collapsing font size below task requirements, dropping requested content, or hiding elements off-canvas is automatically marked **FAIL** by the rubric check.

---

## 3. Concrete Starter Benchmark Suites

### 3.1 Gate 1 Suite — `Sculta-Doc` vs. `python-pptx` & Headless Chrome HTML→PDF (20 Tasks)

| Category | Count | Task Examples | Independent Oracle Checks |
| :--- | :---: | :--- | :--- |
| **Executive / Pitch Slides (16:9)** | 6 | 6-slide seed pitch; quarterly metric review; architecture tradeoff deck; product launch summary | Zero text overflow beyond card/slide bounds, zero sibling box/text overlap, WCAG contrast `>= 4.5:1`, whitespace `18–60%`, all requested sections present |
| **Data & Comparison Decks** | 5 | 2-column benchmark deck; multi-chart embedded SVG report deck; dense pricing/tier matrix | Embedded SVG sharpness/non-clipping, table header alignment, zero cell text wrapping truncation, min font `>= 11pt` |
| **Technical Briefs & Specs (Letter/A4)** | 5 | 2-page RFC; hardware BOM + assembly brief; incident postmortem; API reference sheet | Zero orphan headings at page bottom, margin integrity, callout contrast, clean pagination without 1-line trailing pages |
| **Posters & One-Pagers** | 4 | Conference poster (A1); 1-page architecture cheat sheet; dense KPI dashboard summary | Multi-column gutter integrity, min font legibility scaled to sheet, balanced density without overflow |

### 3.2 Gate 2 Suite — `Sculta-2D` vs. Raw LLM SVG, Mermaid/D2 & TikZ (25 Tasks)

| Pack | Count | Task Examples | Independent Oracle Checks |
| :--- | :---: | :--- | :--- |
| **`figure` (Technical & Scientific)** | 6 | Memory-hierarchy diagram; FSM state diagram; optical ray/lens path; neural block diagram; mechanical free-body diagram | Zero label-on-line or label-on-node pixel overlap, zero disconnected arrows, all labels legible inside canvas |
| **`arch` (System & Cloud Architecture)** | 6 | Multi-region VPC failover; event-driven ingestion pipeline; zero-trust auth flow; microservice mesh with trust boundaries | All cross-boundary edges labeled, zero dangling ports, crossing count bounded, trust zones enclose children properly |
| **`plan` (Architectural Floor Plans)** | 5 | 2-bedroom apartment; maker workshop + egress; server room rack/aisle layout; conference booth | Independent raster/graph BFS reachability from entrance to all rooms, minimum doorway/aisle clearances met, zero fixture/door-swing overlaps |
| **`cad2d` (Mechanical 2D & Callouts)** | 4 | Dimensioned mounting bracket elevation; laser-cut enclosure panel with cutouts; exploded assembly callout sheet (from 3D `sculta` SVG) | Closed profile verification, DXF entity integrity, non-overlapping dimension text and extension lines |
| **`wire` (UI Wireframes)** | 4 | SaaS onboarding modal; settings split-pane; mobile checkout flow; observability dashboard wireframe | Minimum interactive target sizing, zero clipped controls, valid hierarchical containment |

---

## 4. Funding-Gate Decision Matrix (Go / Iterate / Kill)

| Gate | Target Tool | **GO (Fund Next Stage)** | **ITERATE (Fix Gaps Before Moving On)** | **KILL / PIVOT** |
| :--- | :--- | :--- | :--- | :--- |
| **Gate 1** | **`Sculta-Doc`** | `>= 50x` faster compile+proof vs Chrome; `>= 2.0x` token reduction vs `python-pptx`/Chrome; `>= 95%` independent pass rate; **`v2` (`2026-12-23`) oracle-gated blind visual score** (`mean_oracle_gated_blind_score`) `>= baseline` *(raw unconditional `mean_blind_score` always reported alongside)* | Pass rate `85–94%` or token reduction `1.4–1.9x` with clear fixable linter misses | Pass rate `< 80%` after prompt/stdlib tuning, or Typst ceiling fails core deck layouts |
| **Gate 2** | **`Sculta-2D`** | `< 5%` structural defect rate across 25 tasks; `>= 3.0x` fewer repair turns vs raw SVG; `< 50 ms` warm eval+lint+PNG; blind score beats Mermaid/D2 on custom figures | Defect rate `5–12%` (usually router crossing/label heuristics) or latency `50–150 ms` | Agents still cannot express complex layouts cleanly in DSL (DSL tax outweighs coordinate elimination) |
| **Gate 3** | **`Sculta-EDA` / `Motion` / `Viz` / `Img` / `Audio` / `Stage`** | Domain-specific external oracle (`kicad-cli`, keyframe verifier, dual-gate numerical+visual+interactive chart oracle for `Sculta-Viz`, LUFS/peak meter, headless WebGL oracle) hits `>= 95%` pass rate + verified `.sculta-meta.json` (`figure_contract` for charts) handoff end-to-end | Pass rate `85–94%` or manual handoff glue still required between tools | Ecosystem alternative already solves 90%+ natively with comparable speed/token cost |
| **Stage 3E** *(optional appendix)* | **`Sculta-Web`** *(2-step; see [08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md))* | **Step 1 (Tier 1.5):** High defect parity with Playwright + `axe-core`, `>= 20x` inner-loop speedup, zero visual regression. **Step 2 (Tier 2):** `>= 2.0x` completion-token & ARIA/state defect reduction without blind visual regression | Step 1 parity gap or `< 20x` speedup; Step 2 `< 2.0x` token savings | Pure-Rust CSS subset diverges too far from Chromium, or `<sc-*>` adds DSL tax / hurts visual quality |

---

## 5. Gate 1 `v2` Methodology Revision (`2026-12-23`) — Oracle-Gated Blind Visual Scoring

In `v1` Gate 1 scoring (`gate1_agent_panel.py`), Metric 6 (`blind_gate_passed`) compared the **unconditional** mean of all judged renders (`mean_blind_score`), regardless of whether a run passed the independent external oracle or timed out:

- **Why `v1` unconditional averaging was flawed:** On `v1.7.1` `stratified-8`, `8/24` oracle-failing or timed-out `chrome-html` renders still averaged **`3.99/5`** visually (pulling Chrome's unconditional mean to `4.39/5` despite a `66.7%` pass rate and `5` timeouts), rewarding non-compliant/incomplete runs.
- **Why pass-only filtering is also flawed:** Dropping failed runs produces severe survivorship bias (`chrome-html` jumps to **`4.59/5`** over its `16` surviving runs, ignoring `33%` failure).
- **`v2` formula (`mean_oracle_gated_blind_score`):** Over all `N` attempted runs in a group, each run contributes its mean non-author blind score if `verified_pass == true` (`oracle_passed == true` and `degenerate == false`), or **`0.0`** if it failed the independent oracle, timed out, or was marked degenerate. If any passing run lacks blind judgements (`blind_scores` empty), the metric returns `None` rather than fabricating `0.0`.
- **Transparency invariant:** `gate1_agent_panel.py` **always** emits and reports raw unconditional `mean_blind_score` and `blind_gate_raw_unconditional_passed` alongside `mean_oracle_gated_blind_score` and `blind_gate_basis: "mean_oracle_gated_blind_score"`. Both figures appear side-by-side in benchmark reports and on the public site.
