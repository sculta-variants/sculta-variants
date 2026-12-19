# Methodology Formalism, Queryable Lowering Map & Research White Paper Plan

**Status:** Archived Turnover Plan *(WS1–WS4 shipped; working draft landed at [10-research-whitepaper.md](./10-research-whitepaper.md))*  
**Purpose:** Capture canonical planning decisions, schemas, formal-language contracts, site integration specs, review cleanup items from `63a768f` / `e27dcff`, and human-in-the-loop white-paper co-authoring checkpoints before implementation begins.

> **Scope Boundary:** This document is a pure plan. Planned future artifacts (`docs/language-map.json`, `scripts/query_language_map.py`, `scripts/test_language_map.py`, `docs/10-research-whitepaper.md`) are named strictly as inline code paths until implemented in dedicated `t3-teamwork` sessions and committed to `main`.

---

## 1. Executive Summary & Execution Cadence

Stage 1 / 1.5.4 closed provisionally (`sculta-doc @ f366883`, `site @ e27dcff`) and [08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md) captured the Tufte, expanded `Sculta-Viz`, and low-priority `Sculta-Web` roadmap updates. This plan locks the next **cross-suite methodology increment** distilled from Stage 1.0 → 1.5.4 empirical work and [07-sculta-doc-correctness-review.md](./07-sculta-doc-correctness-review.md):

1. **Queryable Compiler-Tower Lowering Map** — make the distinction between *pretraining exposure* and *solver burden* inspectable and machine-audited (`docs/language-map.json`, `scripts/query_language_map.py`, `scripts/test_language_map.py`, `Makefile` `check-map`).
2. **Formal Language Budgets & Four-Layer Quality Separation** — tighten [00-suite-charter.md](./00-suite-charter.md), [02-sculta-2d-brief.md](./02-sculta-2d-brief.md), and [04-benchmark-methodology.md](./04-benchmark-methodology.md) before Stage 2 code begins.
3. **Review Cleanup & `site/` Integration (`Sheet 04B`)** — reconcile minor drift identified in `63a768f` / `e27dcff` and expose the lowering map, 11th variant (`Sculta-Web`), and white-paper pointer on `site/`.
4. **Co-Authored AI-Research White Paper** — draft `docs/10-research-whitepaper.md` collaboratively with direct user involvement on new research framing, formal claims, empirical interpretation, and falsifiable Stage 2/3 hypotheses.

**Priority Contract:** Stage 2 (`Sculta-2D`) remains the **#1 flagship engineering track**. Implementation of Workstreams 1–4 executes via collaborative `t3-teamwork` sessions cleanly ahead of or in parallel with Stage 2 bootstrap without blocking Phase 2.1 engineering.

---

## 2. Persona-Aligned Documentation Ecosystem

Separating documents by reader prevents any single file from bloating across incompatible registers:

| Persona | Primary Question | Canonical Home | Tone & Content Boundary |
| :--- | :--- | :--- | :--- |
| **Jane (Practitioner / Evaluator)** | *"Should I give this to my agents, how does it compare, and how do I run it?"* | `README.md` + `site/` (`sculta-variants.github.io`, incl. planned `Sheet 04B`) | Plain English, live agent outcomes, proof specimens, verified quickstarts, explicit Built vs. Notional stamps |
| **Ailish (Engineer / Architect / Implementer Agent)** | *"What are the exact contracts, crate seams, exit codes, IR schemas, and scope amputations?"* | Compact normative [00-suite-charter.md](./00-suite-charter.md), planned `docs/language-map.json`, stage briefs ([01](./01-sculta-doc-brief.md)–[03](./03-stage3-portfolio-briefs.md), [06](./06-sculta-doc-field-test-plan.md)–[08](./08-viz-tufte-and-web-plan.md)), and benchmarks ([04](./04-benchmark-methodology.md)–[05](./05-gate1-benchmark-report.md)) | Prescriptive, compact, machine-checkable; split out a dedicated Engineer Architecture Reference if the Charter ever grows heavy during Stage 2 |
| **AI / PLT / Systems Researcher** | *"Why does this paradigm work, where are its formal limits, what did Stage 1 show, and what hypotheses remain?"* | Planned `docs/10-research-whitepaper.md` (with optional future dogfooded `Sculta-Doc` PDF edition) | Formal framing, related-work positioning, honest empirical analysis, falsifiable hypotheses; minimal Cargo/CLI minutiae |

---

## 3. Workstream 1 — Queryable Compiler-Tower Lowering Map

**Planned artifacts:** `docs/language-map.json`, `scripts/query_language_map.py`, `scripts/test_language_map.py`, `Makefile` (`check-map` wired into `check` and `check-local`).

### 3.1 Rationale: Pretraining Exposure ≠ Synthesis Reliability

- **Assembly / target-level formats** (`SVG`, `OOXML`, `KiCad S-expressions`, `PDF` operators) are widely represented in LLM pretraining data yet fail single-pass autoregressive generation because they materialize absolute coordinates, Bezier waypoints, text-wrap boxes, and manual UUIDs.
- **Intent-level solver languages** (`Typst`, `HTML+CSS`, `Vega-Lite`, `SQL`) delegate global layout or query planning to an embedded solver. Replacing them incurs pure *DSL tax*.
- Maintaining an explicit compiler-tower lowering registry clarifies *where* a custom DSL supplies a missing solver, exposes shared **narrow-waist IRs** preventing $N \times M$ translators, tracks compile-to-language paths (`Sculta-EDA → kicad_sexpr → gerber_excellon`; optional `Sculta-Web Step 2 <sc-*> → raw_html_css → static_web_bundle`), and gives orchestrators one structured lookup instead of reading six briefs.

### 3.2 Format & Schema Specification (`schema_version: "1.0"`)

- **Why JSON (not YAML):** Matches [sync_site_data.py](../scripts/sync_site_data.py)'s zero-dependency Python 3 stdlib convention (works identically on Nix `python313` and local Python), parses cleanly in Rust (`serde_json`), `jq`, and browser JS, and stays **outside** per-tool `<1,000`-token MCP schemas.
- **Four top-level collections:**
  1. `languages`: Authoring/intent languages, policy manifests, optional/legacy baselines, semantic/solved IRs, and target interchange/binary formats. Fields: `id`, `name`, `role` (`intent_authoring | policy_manifest | semantic_ir | solved_ir | target_interchange | binary_render | host_domain`), `pretraining_exposure` (`high | medium | low | none`), `syntax_class` (`regular | cfg | cfg_extended | turing_complete_syntax | binary`), `semantics_class` (`ground_data | declarative_relational | total_bounded | turing_complete_contained | turing_complete`), `needs_global_solver` (bool), `owner`, `status` (`built | planned | external`), plus optional `containment` (list of strings) and `why_agents_fail_direct`.
  2. `lowerings`: Directed edges covering every built/planned Sculta module (all 11 suite variants + upstream 3D `sculta`) plus key legacy baselines (`chrome_html_to_pdf`, `python_pptx_baseline`, `raw_llm_svg_baseline`, `raw_kicad_sexpr_baseline`, `mermaid_dot_baseline`, `tikz_tex_baseline`, `matplotlib_baseline`, `manim_remotion_baseline`, `imagemagick_ffmpeg_baseline`, `blender_bpy_baseline`). Fields: `id`, `label`, `from`, `through_irs`, `to`, `tool`, `tier` (`tier_1 | tier_1_5 | tier_2 | tier_3 | baseline_legacy`), `status` (`built | planned | baseline`), `solver_value_add`, `lints_attached_at`, `sidecar`, `external_oracle` (`{ "target": "<lang_id>", "verifier": "..." }` or `null` for legacy baselines), `replaces_baselines`.
  3. `narrow_waists`: Shared convergence IRs (`typst_frame_ir`, `sculta_scene2d`, `sculta_route_graph`, `canonical_3d_scene_ir`, `sculta_meta_v1`) with `id`, `name`, `kind`, `description`, `fan_in`, `fan_out`, and `lint_layers`.
  4. `ecosystem_boundaries`: Explicit non-Sculta handoffs (`ArtCraft` for legacy proprietary round-tripping, `betterwright` for open-world live browsers/SaaS, VLM/diffusion editors for purely subjective retouching/art, upstream Python / `sculta-slice` SQL for arbitrary general-purpose computation, and upstream 3D `sculta` for constructive 3D solid modeling/CSG).

### 3.3 Query & Audit CLI Contract (`scripts/query_language_map.py`)

Python 3.11+ stdlib only, exposing importable pure functions (`load_map`, `audit_map`, `find_paths`, `compute_narrow_waists`, `check_proposal`) and five subcommands:

- `audit-power [--json]` — exits `0` when clean, `1` on violations:
  1. Schema & referential integrity (unique IDs; all `from`, `through_irs`, `to`, `lints_attached_at`, `sidecar`, `external_oracle.target`, and `narrow_waists[].id` exist in `languages`).
  2. **Tier 3 Formal Budget:** Every `tier_3` Sculta lowering source satisfies `syntax_class in {"regular", "cfg"}` AND `semantics_class in {"ground_data", "declarative_relational", "total_bounded"}`.
  3. **Type 0 Containment:** No Sculta lowering uses uncontained `turing_complete`; every `turing_complete_contained` host declares `containment` covering sandbox/root-jail, fuel/iteration cap, and post-eval concrete IR.
  4. **Anti-Self-Grading:** Every Sculta lowering declares `lints_attached_at` (pointing to a `semantic_ir` or `solved_ir`) AND a non-null `external_oracle` whose `target` is in `to`.
- `path --from <lang_id> [--to <lang_id>] [--json]` — BFS lowering paths (Sculta vs. baseline, up to depth 4; note that `sculta_pipe_eda -> gerber_excellon` legitimately surfaces both the 1-hop `sculta-eda` path and a 2-hop path through `kicad_sexpr`).
- `narrow-waists [--json]` — compares declared vs. observed fan-in/fan-out across `lowerings`.
- `check-proposal --from <lang_id> --to <lang_id> [--json]` — anti-DSL-tax check flagging high-exposure intent-level alternatives and recommending existing narrow-waist IRs.
- `summary` — compact formatted table of all Sculta lowerings.

Unit tests (`scripts/test_language_map.py`, stdlib `unittest`) must cover the canonical map passing plus negative mutation tests for every audit rule above. Wire `check-map` into `Makefile` (`check` and `check-local`).

---

## 4. Workstream 2 — Formal Language Budgets, Four-Layer Quality Split & Stage 2 Lock

Concise, enforceable normative updates across three existing docs (keeping [00-suite-charter.md](./00-suite-charter.md) compact and moving deep theory into `docs/10-research-whitepaper.md`):

### 4.1 Suite Charter ([00-suite-charter.md](./00-suite-charter.md))

- **Planned §3.1 — Formal Language Budget (Syntax Class × Computability Class):**
  - Separate Chomsky surface parsing (Axis A: Type 3 Regular / Type 2 unambiguous CFG; Type 1 context-sensitive rules kept in static semantic checking outside the parser) from evaluation computability (Axis B: `ground_data`, `declarative_relational`, `total_bounded`, `turing_complete_contained`, excluded uncontained `turing_complete`).
  - Lock the **Rule of the Sub-Turing Custom DSL**: (1) never invent a Type 0 Tier 3 DSL; (2) cap custom Tier 3 DSLs at unambiguous CFG + separate static semantic pass + `total_bounded` evaluation (no `while`, unbounded recursion, mutable globals, or branching on solved coordinates); (3) require three containment controls on wrapped pretrained Type 0 hosts (sandbox/root-jail, deterministic fuel/iteration cap, post-eval concrete IR linting with semantic scope markers — informed by Typst lessons in [07-sculta-doc-correctness-review.md](./07-sculta-doc-correctness-review.md)); (4) audit declared language-power metadata mechanically via `scripts/query_language_map.py audit-power` (validates declared syntax/semantics classes, containment keywords, lint IR seam, and external-oracle entries; runtime host containment remains covered by tests and external oracles).
- **Planned §4.3.1 — Four-Layer Quality Separation:**
  - **Layer 1 (Hard Structural Invariants):** Mathematically decidable defects (`OVERFLOW`, `COLLISION`, WCAG `CONTRAST`, `ERC`/`DRC`, semantic page ownership, `SCALE_INTEGRITY` bar zero/lie factor) → `severity: "error"`, exit `3`, atomic CoW rollback; requires concrete failing counterexample + valid neighbor before admission.
  - **Layer 2 (Declared Policy & Soft Hygiene):** (a) author-declared specs (`--expected-pages`, `DESIGN_TOKEN_DRIFT`, declared `EVIDENCE_COMPLETENESS`) error only when declared; (b) soft craft heuristics (`ALIGNMENT` 1–5pt jitter, whitespace density, `DATA_INK_HYGIENE`) remain `warning` only (never auto-rollback).
  - **Layer 3 (Encoded Aesthetic Floor):** Typography pairings, themes, high-craft stdlib primitives, solver objective weights, concise `inspect(topic=...)` recipes — primary engineering lever for lifting quality across both Flagship and Fast models.
  - **Layer 4 (Holistic Visual & Communication Quality):** Out-of-loop non-author blind rubrics + human review, and in-loop post-lint inline PNG proof. **Goodhart's Law guardrail:** route blind rubric shortfalls into **Layer 3**, never into Layer 1 rollback errors.

### 4.2 Stage 2 Brief ([02-sculta-2d-brief.md](./02-sculta-2d-brief.md))

- **Planned §3.1 — Formal Language Budget & Stratified Single-Pass Pipeline:**
  - Unambiguous Type 2 CFG (LL(1)/Pratt, `< 250` tokens EBNF in `inspect(topic="grammar")`).
  - Strictly `total_bounded` / Sub-Turing: no `while`, no unbounded recursion, no mutable reassignment, **no conditional branching on solved coordinates**.
  - **Ground-IR provenance seam (Phase 2.1 required):** carry `SourceProvenance { span, instance_path: Option<String> }` on every entity and constraint entering Cassowary, `sculta-route`, and `sculta-scene2d`.
  - **Flat-first v1.0 repetition decision (Open Question 3):** lock the Sub-Turing ceiling and provenance seam **now**, but **defer** bounded `for` / non-recursive `template` syntax until Phase 2.1 prototyping and Gate 2 fixtures show whether 5–20 entity diagrams actually suffer repetition bloat (or favor domain helpers like `grid(...)` / `row(...)`).
  - Single-pass acyclic pipeline: `CFG Parse -> [Opt. Future Static Unroll] -> Static Type/Port/Unit Check (Type 1) -> Glyph Measure -> Linear Solve -> Route -> Label Place -> Concrete sculta-scene2d IR -> Layer 1/2 Lint -> Export + Meta`.
- **Day-1 Layer 3 Craft Floor:** Ship bundled `IBM Plex` typography, curated multi-palette drafting themes, tuned bus-bundling and bend/crossing objective weights in `sculta-route`, proportional padding rhythms, and `inspect(topic="recipes")` on Day 1 to avoid repeating `Sculta-Doc` v1.0's `3.74` boxed-card gap.

### 4.3 Benchmark Methodology ([04-benchmark-methodology.md](./04-benchmark-methodology.md))

- Clarify Metric 3 `tokens_per_passing_artifact` (all-run tokens incl. failures/timeouts ÷ verified passes) alongside completed-run means to eliminate timeout survivorship bias.
- Bind Metric 5 to Layer 1 (+ declared Layer 2) and Metric 6 to Layer 4 with the Goodhart guardrail.
- Note that multi-tier testing (Flagship + Fast) directly measures whether Layer 3 craft defaults raise the aesthetic floor across model capability tiers.

---

## 5. Workstream 3 — Review Cleanup (`63a768f` / `e27dcff`) & `site/` Integration

Review of `63a768f` and `site @ e27dcff` surfaced concrete drift items to resolve alongside `Sheet 04B` when implementing:

1. **[PRODUCT.md](../PRODUCT.md) drift:** Still cites Stage `1.5.1` (`4.47 ms`, `206.95×`) and `v1.5.0` canary (`4.15/5`), lists `10 variants`, omits [08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md) and Persona 3 (AI / Systems Researcher). Update to current Stage `1.5.4` provisional closeout metrics from `sculta-bench/results/*.json`, `11 variants` (`2 Built · 9 Notional`), and the 3-persona doc map.
2. **[sync_site_data.py](../scripts/sync_site_data.py) broken anchors & schema lag:**
   - Fix two broken GitHub heading anchors in `_build_variants()` caused by `63a768f` heading renames in [03-stage3-portfolio-briefs.md](./03-stage3-portfolio-briefs.md) (`sculta-viz` and `sculta-slice`).
   - Update `Sculta-Viz` metadata for Tier 2 scientific packs (`stat`/`field`/`multi`/`geo`), Tufte lints, `figure_contract`, and dual static + interactive web export.
   - Add 11th variant `Sculta-Web` (Stage 3E / Appendix B, `Notional · Low Priority`, snippet lines `<= 38` chars).
   - Update Stage 3 summary (`Eight Expansion Concepts`, incl. `sculta-web`), add Tier 1.5 and `quality_layers` to `_build_protocol()`, and add `_build_language_map()` + `whitepaper` metadata.
3. **`site/` UI integration (`index.html`, `app.js`, `styles.css`):**
   - Update hardcoded counts (`10 Variants` → `11 Variants`, `2 built · 8 notional` → `2 built · 9 notional`, `Concept (7)` → `Concept (8)`, `7 expansion briefs` → `8 expansion briefs`).
   - Add `Four-Layer Quality Separation` table and `Language Insertion Ladder` under `#panel-protocol`.
   - Add **Sheet 04B: Compiler Lowering Map & Formal Budgets (`#lowering-map`)** following [DESIGN.md](../DESIGN.md) strictly (`sheet-section alt` alternating cleanly with `#repos` as `sheet-section`, `0px` corners, zero drop shadows, calibrated `#9a4708` amber, keyboard-accessible row selection + detail panel, filter chips, narrow-waist IRs, ecosystem boundaries, white-paper/JSON callout, `1440×900` + `390×844` zero-overflow check).
   - **Pre-existing `impeccable` finding noted:** `site/index.html` triggers `repeated-container-text` on `aside.schematic-frame` (`FIG 1`) because `eval`, `inspect`, and `export` each exist in the desktop SVG (hidden `<= 640px`), the compact mobile SVG (hidden `> 640px`), and the `.flow-controls` button bar (only 2 visible per viewport). Handle via targeted `.impeccable/config.json` `ignore-value` entry scoped to `site/index.html` when editing `site/` (with `codex-grid-background` remaining an intentional blueprint-grid advisory).
4. **Benchmark cross-reference reconciliation:** `sculta-bench/results/gate1_panel_summary.json` reflects the post-Nyquist-fix `pdf_oracle.py` reparse (`17/24 = 70.83%` Chrome, `27,996.8` tok/pass = `2.06×`, `$0.9659`/pass), whereas historical frozen prose in [05-gate1-benchmark-report.md](./05-gate1-benchmark-report.md) preserves the pre-Nyquist-fix snapshot (`15/24 = 62.50%`, `31,729.7` tok/pass = `2.33×`, `$1.0946`/pass = `1.52×`; post-fix cost `$0.9659`/pass = `1.34×`). Cite exact current JSON values and note the reparse delta explicitly inside the white paper (and optionally add a reconciliation footnote to `05` if desired).

---

## 6. Workstream 4 — Co-Authored AI-Research White Paper (`docs/10-research-whitepaper.md`)

**Target audience:** AI, PLT, and agent-systems researchers.  
**Execution model:** Collaborative `t3-teamwork` session with **direct user involvement** at four research checkpoints before finalizing prose.

### 6.1 Proposed 9-Section Outline

1. **Abstract & Core Thesis** — Solver-Gap Thesis anchored by 3D `sculta` and Stage 1 / 1.5.4 `Sculta-Doc`.
2. **Solver-Gap Hypothesis vs. Pretraining Exposure & Related Work** — intent-level solver languages vs. assembly/target formats; contrast with grammar-constrained decoding, VLM pixel-repair loops, and general-purpose imperative scripting.
3. **The Closed-World Boundary** — Greenfield Replacements vs. Deterministic Pipeline Stages vs. Excluded open-world/subjective/legacy-roundtrip domains.
4. **Compiler-Tower Lowering, Narrow-Waist IRs & Avoiding the DSL Tax** — Tier 1 / 1.5 / 2 / 3 insertion ladder, compile-to-language paths, five narrow-waist IRs, and machine-audited lowering registry.
5. **Formal Language Budgets (Chomsky Syntax × Evaluation Computability)** — unambiguous CFG + separate Type 1 static checks + `total_bounded` single-pass lowering; Rice's theorem and the three containment controls learned from Typst in [07-sculta-doc-correctness-review.md](./07-sculta-doc-correctness-review.md).
6. **The Four-Layer Quality Architecture & Evidence-First Visual Integrity** — Layers 1–4, Goodhart's Law guardrail, and clean placement of [08-viz-tufte-and-web-plan.md](./08-viz-tufte-and-web-plan.md)'s Tufte analytical contracts vs. suite engineering rules.
7. **Context-Window Economics & Anti-Gaming Verification Methodology** — `<1,000`-token 4-tool cap, lazy `inspect(topic=...)`, silent-when-clean envelopes, atomic CoW `0/1/2/3`, decoupled external oracles, degenerate-pass rejection, cross-provider non-author blind judging, and `tokens_per_passing_artifact`.
8. **Empirical Case Study: Stage 1.0 → Stage 1.5.4** — Grounded verbatim in `sculta-bench/results/*.json` (disclosing `smoke-3` locked baseline reuse of 18 Chrome/`python-pptx` runs, the Nyquist-fix reparse delta, honest `ITERATE` verdicts, `v1.5.2` Fast's `KILL_OR_PIVOT` canary signal, `v1.5.3` Fast's `4.30` vs. `4.27` craft-floor crossover, `v1.5.4` provisional closeout, and explicit Threats to Validity).
9. **Pre-Registered Falsifiable Hypotheses for Stages 2 & 3** — `H1` (`Sculta-2D` solver gain vs. DSL tax), `H2` (`Sculta-2D` flat-first vs. bounded repetition trigger), `H3` (`Sculta-Viz` dual static/interactive single source of truth), `H4` (`Sculta-Web` 2-step Tier 1.5 → Tier 2 ladder); note optional dogfooded `Sculta-Doc` PDF edition once Stage 1.6 Tufte helpers land.

### 6.2 Human-in-the-Loop Co-Authoring Checkpoints (for `t3-teamwork`)

| Checkpoint | User Collaboration Focus | Decision Unlocked |
| :--- | :--- | :--- |
| **CP1 · Framing & Claims** | Primary theoretical claims, related-work citations/positioning, whether deep architecture specs split into a separate engineer-facing doc | Locks white-paper thesis & section boundaries before drafting |
| **CP2 · Formalism & Language Theory** | Chomsky syntax × computability definitions, Sub-Turing Custom DSL rule, Stage 1 Typst containment framing | Locks formal definitions & notation matching `docs/language-map.json` |
| **CP3 · Empirical Interpretation** | Stage 1.0 → 1.5.4 tables, honest `ITERATE` diagnosis, Fast-tier craft-floor claim strength, threats to validity | Locks exact claims supported by `n=72` vs. `n=27` canary data |
| **CP4 · Hypotheses & Publication** | Review `H1`–`H4`, final prose tone, and whether to queue a dogfooded `Sculta-Doc` PDF build post-Stage 1.6 | Approves commit to `main` (and optional PDF track) |

---

## 7. Fresh-Agent & `t3-teamwork` Pickup Index

| Workstream | Mode | Human Gate | Target Files (planned, not yet created) | Verification Gate | Explicit Non-Goals |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **WS1 · Lowering Map & Audit** | `t3-teamwork` (bounded slice) | Quick schema sign-off | `docs/language-map.json`, `scripts/query_language_map.py`, `scripts/test_language_map.py`, `Makefile` | `audit-power` exit `0`, unit tests incl. negative mutations, `nix develop --command make check` | No YAML/external Python deps; never bloat per-tool MCP schemas |
| **WS2 · Normative Updates** | `t3-teamwork` (bounded slice) | Review Stage 2 lock | [00-suite-charter.md](./00-suite-charter.md), [02-sculta-2d-brief.md](./02-sculta-2d-brief.md), [04-benchmark-methodology.md](./04-benchmark-methodology.md) | Clean diff, zero dangling links, concise Charter footprint | No Rust crate edits; no `for`/`template` syntax committed yet |
| **WS3 · Review Cleanup & `site/` Sheet 04B** | `t3-teamwork` (after WS1) | Visual review of `Sheet 04B` | [PRODUCT.md](../PRODUCT.md), [sync_site_data.py](../scripts/sync_site_data.py), `site/` (`index.html`, `app.js`, `styles.css`, `data/status.json`), `.impeccable/config.json` | `make sync-site`, `node --check`, heading-anchor + `<= 38`-char check, `impeccable detect`, headless `1440px`/`390px` zero-overflow check | No drop shadows/rounded pills; no unverified future metrics |
| **WS4 · Research White Paper** | Collaborative `t3-teamwork` | **CP1–CP4 required** | `docs/10-research-whitepaper.md` (optional later PDF) | Every cited metric reconciled against `sculta-bench/results/*.json`; cross-provider critical review | No fabricated future benchmarks; no conflating Stage 2/3 hypotheses with shipped proof |
