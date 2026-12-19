# Transactional DSL Interfaces for Closed-World Agent Synthesis

**Status:** Working Draft (Pre-Publication Review)  
**Date:** 2026-12-19  
**Companion Artifacts:** [`language-map.json`](./language-map.json) · [`00-suite-charter.md`](./00-suite-charter.md) · [`04-benchmark-methodology.md`](./04-benchmark-methodology.md) · [`05-gate1-benchmark-report.md`](./05-gate1-benchmark-report.md) · [`07-sculta-doc-correctness-review.md`](./07-sculta-doc-correctness-review.md)  
**License:** AGPL-3.0-only

> **Draft Notice:** This paper is an active working draft under review and revision. Measurements reflect Stage 1 (`Sculta-Doc`) runs as of 2026-12-19; wording, citations, and follow-up evaluations (Section 8 and Appendix B.2) remain subject to change prior to external publication.

---

## Abstract

Large language model (LLM) agents increasingly build structured artifacts—documents, diagrams, schematics, charts, and mechanical solids—through external tools exposed over APIs or the Model Context Protocol (MCP), an open protocol connecting language models to external tools. Current tool designs cluster at two poles: wide sets of atomic JSON or REST endpoints that bloat prompt context and force fragile turn-by-turn mutation, and unconstrained imperative scripts (such as *CodeAct* or *Code Mode*) that compress schemas yet leave layout math and structural verification to probabilistic token prediction.

Building directly on the open-source 3D modeling engine [`wrong-nebula/sculta`](https://github.com/wrong-nebula/sculta), this paper generalizes, formalizes, and evaluates a four-verb transactional domain-specific language (DSL) interface across closed-world artifact synthesis. We make four contributions: a language-insertion ladder with shared intermediate representations, an expressiveness budget pairing Sub-Turing custom DSLs with contained Turing-complete hosts, a four-layer quality architecture with an anti-Goodhart rule, and an independent-oracle evaluation methodology centered on `tokens_per_passing_artifact`.

In our first non-3D instantiation (`Sculta-Doc` v1.5.4, wrapping Typst behind a `595`-token MCP surface), independent Poppler grading yields `20/20` oracle passes at `5.42 ms` warm median latency (`165.01×` faster than headless Chrome PDF plus PNG rasterization at `894.22 ms`). Across a `72`-run live panel spanning three frontier model families, `Sculta-Doc` (v1.0) achieved a `95.83%` independent pass rate with `0/24` timeouts, versus `70.83%` for HTML/CSS via Chrome (`2.06×` more tokens per passing artifact) and `25.00%` for imperative `python-pptx` scripting (`4.38×` more). On the three-task `smoke-3` subset, craft-floor improvements between v1.0 and v1.5.4 lifted flagship `Sculta-Doc` blind visual scores from `3.52/5` to `4.24/5` under two-judge flagship juries—bringing the gap relative to Chrome from `−0.66` (vs. v1.0 Chrome `4.18/5`) to `−0.20` (vs. locked v1.5.1 Chrome `4.44/5`, different Chrome artifact sets)—while leaving the formal gate verdict at `ITERATE`. Stage 2 diagrams and Stage 3 engineering and media tools remain pre-registered future work.

---

## 1. Introduction

When an AI agent generates a technical deck, schematic, or annotated figure, the interface between model and renderer governs reliability and cost as strongly as reasoning quality. Two interface styles dominate today. Wide collections of REST endpoints or MCP tool schemas expose dozens or hundreds of GUI-derived actions (`add_box`, `move_text`, `set_fill`), forcing agents to track mutable object handles across sequential round-trips while paying substantial upfront schema overhead. Executable-code interfaces—including `CodeAct` (Wang et al., 2024), Cloudflare's *Code Mode* (Varda & Pai, 2025), and Anthropic's *Code execution with MCP* (Jones & Kelly, 2025)—compress those schemas by letting models emit sandboxed Python or JavaScript programs. For *spatial and structural artifact synthesis*, however, imperative scripting still leaves coordinates, line wrapping, z-order, and state rollback to the model.

This paper develops a third option: **transactional DSL interfaces backed by a deterministic solver and a concrete intermediate representation (IR)**—an internal snapshot of the fully laid-out artifact after compilation and before final export. Rather than exposing fifty editing endpoints or an unconstrained scripting SDK, each tool exposes four fixed verbs (`eval`, `inspect`, `tx`, `export`) over a declarative, intent-level language. Candidate edits execute in memory on **copy-on-write (CoW)** state (cloning only modified data instead of mutating the last accepted revision), pass through fast mathematical checks on the concrete IR, and roll back automatically if a structural invariant fails.

### 1.1 Lineage and Attribution: Borrowing From `wrong-nebula/sculta`

This interface pattern originates in the open-source 3D CAD engine [`wrong-nebula/sculta`](https://github.com/wrong-nebula/sculta). Comparing against headless Blender 5.3 (`bpy`) scripting, `sculta`'s self-reported benchmarks list roughly `80×` faster cold evaluation, `16–36×` lower peak RAM, `3.49×` fewer completion tokens, and `+16.4` percentage points higher Pass@3 (`95.5%` vs. `79.1%`, with up to `100%` reported in subsequent re-tests under a separate protocol; see [`wrong-nebula/sculta`](https://github.com/wrong-nebula/sculta), also summarized in [`00-suite-charter.md`](./00-suite-charter.md)). Without per-mechanism ablations, we extract six architectural mechanisms to which `sculta` attributes those gains:

1. **A compact four-verb MCP surface** (`eval`, `inspect`, `tx`, `export`) under `1,000` schema tokens, with reference docs fetched lazily on demand.
2. **Semantic addressing** (`top_rim`, `vertical`, `on(base)`) replacing brittle numeric vertex or edge indices.
3. **Pure-state CoW transactions** (`tx` plus strict rollback) so failed mutations preserve the prior valid revision.
4. **Zero-ML deterministic structural linting** (watertightness, Euler genus, wall thickness, contact checks) running in milliseconds before vision tokens are spent.
5. **Millisecond CPU proof rendering** returning compact inline PNG views inside the tool loop.
6. **Aggressive scope discipline** targeting constructive geometry while excluding sculpting, rigging, shaders, and interactive viewports.

Constructive 3D CAD simplifies two problems that sharpen once we move to documents, diagrams, charts, and schematics. First, no high-exposure declarative 3D intent language existed in pretraining data, so introducing a compact pipe DSL carried little friction. Second, physical validity in solid modeling is largely binary (watertight or not), whereas visual communication spans hard geometric defects through subjective editorial taste.

### 1.2 Generalized Contributions

Generalizing `sculta`'s six mechanisms beyond 3D surfaces four problems addressed here:

| Area | Inherited From `sculta` / Prior Art | Contribution of This Paper |
| :--- | :--- | :--- |
| **Interface paradigm** | Four-verb `<1k`-token MCP surface, semantic addressing, CoW rollback, inline proofs (`wrong-nebula/sculta`); schema compression (`CodeAct`, *Code Mode*) | Formulates transactional solved-IR DSLs as a distinct interface tier with cross-tool `.sculta-meta.json` sidecars and five shared **narrow-waist IRs**—small convergence formats decoupling many upstream front-ends from downstream back-ends ([`language-map.json`](./language-map.json)). |
| **Language choice & expressiveness** | Custom pipe DSL for 3D CAD (`wrong-nebula/sculta`); Chomsky syntax and total programming theory | Separates *pretraining exposure* from *solver burden* via a four-tier insertion ladder (avoiding unnecessary "DSL tax"), caps custom DSLs at terminating Sub-Turing evaluation, and defines a three-control containment contract for wrapped Turing-complete hosts. |
| **Quality & anti-gaming architecture** | Binary geometric checks (`wrong-nebula/sculta`); Goodhart's Law caution | Separates four quality layers—hard invariants, declared policy/warnings, encoded craft floor, and blind rubrics—keeping rubric taste out of rollback checks. |
| **Evaluation methodology** | Comparative benchmarking against heavyweight stacks (`wrong-nebula/sculta`) | Defines a reusable protocol combining independent external oracles, `tokens_per_passing_artifact` (exposing timeout survivorship bias), flagship/fast panels, and pre-registered `GO / ITERATE / KILL_OR_PIVOT` gates—instantiated on `Sculta-Doc`. |

The theoretical framing is implementation-agnostic. Our reference stack uses Rust for predictable latency and compact binaries, but nothing in Sections 1–8 depends on Rust; Appendix B documents the concrete runtime stack and data availability separately.

---

## 2. Related Work and Positioning

### 2.1 Wide MCP/REST Tool Surfaces and Context Overhead

Recent MCP benchmarks quantify how poorly flat tool directories scale. `MCP-Bench` (Wang et al., 2025) evaluates multi-step workflows across live MCP servers and reports compounding errors when agents navigate large, unfamiliar tool spaces. `MCP-Universe` (Luo et al., 2025) examines long-horizon tasks across real-world servers and highlights both context bloat and tool-discovery friction. `MCPToolBench++` (Fan et al., 2025) scales evaluation to thousands of community servers, noting that verbose JSON parameter descriptions directly bottleneck how many tools fit within an LLM context window.

Deferred loading and retrieval-based selection shrink upfront prompt tokens, yet they preserve the same imperative action model: sequential API calls against opaque mutable state, with no atomic rollback or global structural check over the finished artifact.

### 2.2 Executable Code as an Agent Action Space

`CodeAct` (Wang et al., 2024) demonstrated across 17 models that Python actions outperform flat JSON tool calls through native composition, loops, local variables, and traceback-driven debugging. Cloudflare's *Code Mode* (Varda & Pai, 2025) and Anthropic's *Code execution with MCP* (Jones & Kelly, 2025) apply that idea directly to MCP overhead; Anthropic reports multi-server workflows shrinking from roughly `150,000` tokens under direct tool calling to about `2,000` tokens by exposing servers as sandboxed code APIs and keeping intermediate payloads in runtime memory.

We share the schema-compression goal of code execution while changing the **target language**. Running unconstrained Python or JavaScript against an imperative artifact library solves API routing, not spatial layout, text wrapping, or rollback. As Section 6.4 shows, imperative `python-pptx` scripting—effectively a `CodeAct`-style interface over PowerPoint's object model—timed out on `12/24` live multi-provider runs and passed independent verification on `25.00%`.

### 2.3 Programmatic Visual Synthesis and Multimodal Critique Loops

A parallel line of research compiles visual artifacts from code inside iterative multimodal loops. `PPTAgent` (Zheng et al., 2025) edits reference slide schemas in a two-stage pipeline paired with multimodal evaluation. `Paper2Poster` (Pang et al., 2025) pairs a parser–planner–painter loop with a vision-language model (VLM) commenter inspecting rendered posters for overflows and imbalances. `DeTikZify` (Belouadi et al., 2024) synthesizes LaTeX TikZ graphics programs via Monte Carlo tree search over rendered candidates. `ChartMimic` (Yang et al., 2024) evaluates cross-modal chart-to-code synthesis using libraries such as Matplotlib.

These systems confirm that compiling text into visual outputs outperforms direct pixel synthesis, yet they rely primarily on **probabilistic VLM critics** or tree search to catch geometric flaws. Our framework pushes decidable structural defects into deterministic checks over a concrete IR, reserving multimodal review for communication and aesthetics.

### 2.4 Solver-Aided DSLs, Formal Guardrails, and Transactional Agent State

Three programming-languages and agent-systems results anchor our design. *Rosette* (Torlak & Bodík, 2013) popularized solver-aided DSLs, letting authors state intent while an embedded solver computes valid assignments or counterexamples. `AgentLTL` (Elkoussy & Perez, 2026) replaces subjective LLM judges with deterministic trace verification in first-order linear temporal logic to block unsafe tool calls online. `ALAS` (Geng & Chang, 2025) introduces versioned logs, validator isolation, and localized transactional repair for multi-agent planning.

Transactional solved-IR DSLs combine these ideas for single-artifact synthesis: solver-backed lowering eliminates manual coordinate math, deterministic predicates inspect the *compiled artifact* rather than only the call trace, and CoW snapshots yield exact rollback without compensating actions against external services.

| Dimension | Wide JSON / MCP APIs | Imperative Code-Mode / `CodeAct` | Visual DSL + VLM-Critic Loops | Transactional Solved-IR DSL |
| :--- | :--- | :--- | :--- | :--- |
| **Schema footprint** | Large (tens of thousands to `150k` tokens across wide workflows; Jones & Kelly, 2025) | Small (`~2k` tokens in sandboxed SDK pattern; Jones & Kelly, 2025) | Task/prompt specific | Small (`<1,000` tokens across 4 fixed verbs) |
| **Global solving** | Manual handle & coordinate edits | Mostly manual SDK math | Delegated partly to renderer | Delegated to deterministic solver / engine |
| **Pre-delivery checks** | Runtime API errors | Exception tracebacks | Probabilistic VLM pixel critique | Zero-ML checks on concrete IR |
| **Failure handling** | Partial external mutation | Partial script / file state | Retry / tree search | Atomic CoW rollback (`strict=true`) |

---

## 3. The Transactional Lowering-Tower Interface

### 3.1 The Four-Verb Protocol and Closed-World State

Every tool in the protocol exposes four fixed verbs—`eval`, `inspect`, `tx`, and `export`—within `<1,000` combined schema tokens (`595` tokens in `Sculta-Doc`). Detailed grammar and primitive tables stay out of the base prompt and load lazily via `inspect(topic=...)`, keeping fixed per-turn context overhead flat as libraries grow.

These verbs operate on a **closed-world state**: a self-contained representation owned by the tool, where declarative source text is the sole source of truth and outputs are deterministic projections. Three contracts make iteration reliable:

1. **Exit codes and atomic rollback.** Process execution distinguishes `0` (clean success), `1` (syntax, eval, or kernel error), `2` (usage or I/O error), and `3` (strict lint failure). Under `strict=true` (default), exits `1` and `3` roll back the CoW snapshot atomically; `tx` exposes explicit `checkpoint`, `rollback`, `undo`, and `reset` actions.
2. **Silent-when-clean diagnostics.** Zero errors and zero warnings emit a minimal clean envelope. Failures return canonical diagnostic codes (`OVERFLOW`, `COLLISION`, `CONTRAST`, and domain equivalents) attributed to semantic targets for focused repair.
3. **Inline proofs and cross-tool sidecars.** `eval` and `export` can emit compact PNG proofs directly inside the tool loop. Exports write companion `<artifact>.sculta-meta.json` sidecars (`schema_version: "1.0"`) carrying units, bounding geometry, anchor IDs, and hashes for deterministic handoffs between tools.

### 3.2 Pretraining Exposure vs. Solver Burden: Avoiding the "DSL Tax"

Custom languages do not automatically beat standard formats. Two orthogonal axes govern synthesis reliability:

- **Pretraining exposure:** How familiar is the syntax to the model from training corpora?
- **Solver burden:** Must the model predict coupled global coordinates, wrap heights, port routes, or cross-element UUIDs in a single left-to-right pass?

Target and assembly formats (raw SVG paths, Office Open XML, KiCad S-expressions, PDF operators) have high pretraining exposure yet still trip autoregressive decoding because they demand manual geometry solving. Intent-level solver languages (Typst, HTML+CSS, Vega-Lite, SQL) carry both high exposure and built-in global planning. Replacing them with a bespoke language adds pure **DSL tax**—forcing the model to unlearn fluent idioms without gaining solver power. Each domain therefore adopts the lowest-friction tier on a four-level **language insertion ladder**:

| Tier | Strategy | When to Use | Suite Examples |
| :--- | :--- | :--- | :--- |
| **Tier 1: Wrap** | Embed a pretrained declarative language verbatim; add CoW `tx`, lints, and proofs. | Existing standard delegates global planning cleanly. | `Sculta-Viz` (base Vega-Lite), `Sculta-Slice` (DuckDB/SQLite SQL) |
| **Tier 1.5: Gate** | Add deterministic checks and rollback ahead of a browser/engine oracle. | Standard is ubiquitous, but direct validation is slow. | `Sculta-Web` Step 1 (raw HTML/CSS pre-Playwright gate; low priority) |
| **Tier 2: Augment** | Keep host grammar intact; supply a compact semantic stdlib or manifest. | Host solves layout/queries, but raw usage causes boilerplate or drift. | `Sculta-Doc` (Typst + `@sculta/doc`), `Sculta-Stage` (`sculta-stage.json`), `Sculta-Viz` scientific packs, `Sculta-Web` Step 2 (`<sc-*>`) |
| **Tier 3: Custom DSL** | Introduce a compact pipe/constraint DSL with lazy grammar disclosure. | No pretrained standard removes manual coordinates, routing, or UUID wiring. | Upstream 3D `sculta`, `Sculta-2D`, `Sculta-EDA`, `Sculta-Motion`, `Sculta-Img`, `Sculta-Audio` |

### 3.3 Compiler-Tower Lowering and Narrow-Waist IRs

Modeling the suite as a compiler tower keeps languages, solvers, linters, interchange formats, and independent oracles explicit without `N × M` pairwise translators. [`language-map.json`](./language-map.json) encodes **`48` languages**, **`13` Sculta lowerings** (`2` built—`sculta_doc` and upstream `sculta_3d`—plus `11` planned), **`10` legacy baselines**, **`5` narrow-waist IRs**, and **`5` ecosystem boundaries**.

```text
  Intent Authoring              Solver / Engine             Narrow-Waist IR           Interchange + Oracle
  ────────────────              ───────────────             ───────────────           ────────────────────
  Tier 1 / 1.5 / 2              Embedded layout /           typst_frame_ir   (1→3)    PDF / SVG / PNG
  (Vega-Lite, SQL,     ───────► query / typographic  ─────► canonical_3d_    (1→2)    + Poppler / WebGL /
   Typst, HTML+CSS)             engine                      scene_ir                  Playwright oracle
                                                                      │
  Tier 3 Custom DSL             Constraint solver &         sculta_scene2d   (6→11)   SVG / DXF / KiCad /
  (Sculta-Pipe 2D,     ───────► obstacle-avoiding    ─────► sculta_route_    (4→9)    MP4 / WAV / STEP
   EDA, Motion, Img,            router / DSP graph          graph                     + usvg / kicad-cli
   Audio, 3D)                                               polyhedral_brep_ (built)
                                                            ir (3D sculta)
                                                                      │
                                      [zero-ML deterministic lints] ──┴──► sculta_meta_v1 (13→0 sidecar)
```

*Figure 1 (simplified topology):* Tier 1/2 lowerings `sculta_viz_*` and `sculta_stage` also feed `sculta_scene2d`, and planned `sculta_web_*` lowers via `blitz_taffy_layout_ir` (omitted above for readability; see [`language-map.json`](./language-map.json) for full edges).

Five narrow-waist IRs concentrate verification logic (declared and observed `fan_in → fan_out`):

- **`typst_frame_ir` (`1 → 3`):** Concrete positioned glyphs, boxes, and images from Typst (`Sculta-Doc`), exporting PDF, SVG, and PNG.
- **`sculta_scene2d` (`6 → 11`):** Planned shared 2D scene IR serving `Sculta-2D`, `EDA`, `Motion`, `Viz`, `Stage` projected labels, and `Img` overlays.
- **`sculta_route_graph` (`4 → 9`):** Planned obstacle-avoiding routing graph shared by `Sculta-2D` arrows, `EDA` nets, `Stage` callout leaders, and `sculta_viz_scientific` dendrograms.
- **`canonical_3d_scene_ir` (`1 → 2`):** Planned 3D staging IR owned by `Sculta-Stage` for camera framing and occlusion checks (kept distinct from upstream `sculta_3d`, which runs on its own built **`polyhedral_brep_ir`** so built lowerings never depend on planned IRs).
- **`sculta_meta_v1` (`13 → 0`, out-of-band):** Universal cross-tool sidecar emitted by all `13` lowerings.

The registry also records multi-hop compile-to-language chains explicitly (e.g., `Sculta-EDA` → KiCad S-expressions → Gerber/Excellon manufacturing files, and optional `Sculta-Web` Step 2 `<sc-*>` → raw HTML+CSS), letting contributors check whether a proposed format supplies real solver value or duplicates an existing path.

---

## 4. Expressiveness Budgets: Sub-Turing Custom DSLs and Contained Hosts

### 4.1 Surface Syntax vs. Evaluation Computability

Formal-language theory (Chomsky, 1956) classifies grammars by **surface syntax**—which strings are well-formed. Regular grammars cover linear pipelines; **context-free grammars (CFGs)** capture nested tree structures; extended syntaxes add macros or context-sensitive rules.

Surface syntax does not bound **evaluation computability**—what a program can *compute* at runtime. JSON has a context-free grammar yet computes nothing; the untyped lambda calculus has a three-rule CFG yet is **Turing-complete** (able to express arbitrary computation, including non-terminating loops). Separating those axes produces four operational cells:

| Surface Syntax (Axis A) | Evaluation Computability (Axis B) | Typical Suite Role | Termination & Lint Tractability |
| :--- | :--- | :--- | :--- |
| Regular / unambiguous CFG | `ground_data` | Policy manifests, `.sculta-meta.json` sidecars, frozen snapshots | Always terminates; direct schema validation |
| Unambiguous CFG | `declarative_relational` | Tier 1/2 query & chart specs (SQL, Vega-Lite, `Sculta-Stage` manifest) | Decidable planning over finite schemas/data |
| Regular / unambiguous CFG *(static checks outside parser)* | `total_bounded` (**Sub-Turing**) | Custom Tier 3 `Sculta-Pipe` DSLs (`Sculta-2D`, `EDA`, `Motion`, `Img`, `Audio`, `sculta`) | Guaranteed termination, exact provenance, decidable linting on finite ground IR |
| Extended CFG / host syntax | `turing_complete_contained` *(uncontained Turing-complete excluded)* | Wrapped pretrained Turing-complete hosts (`Typst` in `Sculta-Doc`) | Requires containment controls and post-eval concrete IR linting |

### 4.2 The Sub-Turing Rule for Custom Tier 3 DSLs

Following *total functional programming*—programs structurally guaranteed to halt (Turner, 2004)—any newly invented Tier 3 DSL stays inside three bounds:

1. **No Turing-complete custom DSLs.** Closed-world diagrams, schematics, timelines, and DSP filter chains do not need unbounded computation.
2. **Unambiguous syntax with separate static checking.** Parsing stays regular or unambiguous CFG (keeping errors localized), while cross-reference, port-compatibility, and unit rules live in a separate static semantic pass.
3. **`total_bounded` evaluation with zero branching on solved coordinates.** Custom DSLs forbid `while` loops, unbounded recursion, and mutable globals, and source code cannot branch on coordinates computed later by the solver—avoiding feedback loops where layout shifts alter control flow.

In planned Stage 2 (`Sculta-2D`), this produces an acyclic single-pass pipeline: parse → optional future bounded static unroll → static type/port/unit checks → glyph measurement → linear constraint solve → obstacle-avoiding routing → label placement → concrete `sculta_scene2d` IR → deterministic linting → export. Every lowered node carries a source-provenance record (source span and optional instance path) from day one so diagnostics map back to authored lines even if bounded repetition helpers (`for` or non-recursive templates) are added later. Version 1.0 stays flat-first until benchmarks show repetition bloat.

### 4.3 Containing Wrapped Turing-Complete Hosts and Ensuring Delivery Integrity

Wrapping a high-exposure Turing-complete host such as Typst creates a real tension: discarding Typst imposes heavy DSL tax, yet trusting arbitrary Typst scripts forfeits termination and static predictability. **Rice's theorem** (Rice, 1953) explains why static inspection of Turing-complete source code cannot resolve this: *any non-trivial semantic property of arbitrary programs (such as "every slide fits within page margins") is undecidable in general*.

Bounding execution and inspecting the **finite materialized IR** sidesteps that barrier through a three-control containment contract:

1. **Sandbox / root-jail:** Confine filesystem access to the project root and disable network package fetches.
2. **Deterministic fuel / iteration cap:** Bound evaluation steps and recursion depth so runaway loops exit `1` rather than hanging.
3. **Post-evaluation concrete IR linting with semantic scope markers:** Run geometric, contrast, and ownership checks solely on the finite output IR (`typst_frame_ir` in `Sculta-Doc`), attributing violations back to logical slides or containers.

Alongside host containment sits a distinct **delivery-integrity** requirement: ensuring the exact revision validated is the revision delivered. Five observations documented in [`07-sculta-doc-correctness-review.md`](./07-sculta-doc-correctness-review.md) (one field-test semantic-scope failure and four focused delivery-integrity probes) exposed concrete gaps in the initial `Sculta-Doc` release: (1) a `#slide` spilling onto a second physical page escaped whole-document page counts (a semantic-scope linting gap, related to control 3 above); (2) standalone CLI `export` enforced strict linting while session-backed MCP `export` could reuse an unvalidated working state; (3) editing an included file left a validated cache stale; (4) single-page SVG/PNG exports paired page 2 geometry with page 1 sidecar coordinates; and (5) multi-output requests with an unsupported second format (`eval --out first.pdf --out second.unsupported`) wrote `first.pdf` before exiting `2`. Items (2)–(5) govern delivery integrity directly. While `07-sculta-doc-correctness-review.md` records the original baseline and design proposals, all five paths were subsequently hardened and covered by regression tests in [`sculta-doc/tests/strict_delivery.rs`](https://github.com/sculta-variants/sculta-doc/blob/f366883/tests/strict_delivery.rs) (`sculta-doc @ f366883`).

### 4.4 Static Auditing and Trust-Boundary Scope

Repository checks run `scripts/query_language_map.py audit-power` (`0` violations across `48` languages and `13` Sculta lowerings). Two limits define what that audit proves:

- **Declared-metadata audit, not runtime proof.** `audit-power` checks declared taxonomy fields, valid IR/oracle links, built-versus-planned status consistency, and three *distinct* containment entries matching sandbox/root-jail, fuel/iteration cap, and post-eval concrete IR keywords. It cannot verify runtime sandbox enforcement or detect negated phrasing (e.g., `"no_sandbox"`). Runtime containment relies on unit and integration tests and adversarial probes.
- **Perimeter ingest adapters.** Planned `Sculta-Stage` accepts host scene JSON via an external stdin/stdout `adapter.ingest` hook so domain pipelines can integrate without modifying the core engine. Because that adapter executes host-owned code, it sits *outside* the closed-world Sub-Turing trust boundary.

---

## 5. Four-Layer Quality Separation and the Anti-Goodhart Rule

Once verification moves from binary mesh topology to documents, diagrams, and charts, **Goodhart's Law** (Goodhart, 1975)—summarized by Strathern (1997) as *"when a measure becomes a target, it ceases to be a good measure"*—becomes a practical hazard. Turning editorial preferences into strict exit-`3` rollback errors pushes agents to game the metric (stuffing boxes or shrinking fonts to dodge collisions) while churning repair turns on subjective taste.

We separate quality into four layers with distinct enforcement rules:

| Layer | Contents | Enforcement | Admission Requirement |
| :--- | :--- | :--- | :--- |
| **Layer 1: Hard Structural Invariants** | Decidable defects: `OVERFLOW`, `COLLISION`, WCAG `CONTRAST`, electrical `ERC`/`DRC`, semantic page ownership, analytical scale integrity (exact-zero bar baselines / anti-lie-factor checks after Tufte, 1983) | `severity: "error"`, exit `3`, **atomic CoW rollback** | Failing counterexample *and* nearby valid neighbor |
| **Layer 2: Declared Policy & Soft Hygiene** | (a) Opt-in caller contracts (`--expected-pages`, declared token drift); (b) soft craft heuristics (1–5 pt alignment jitter, whitespace density, data-ink hygiene) | (a) Errors *only when declared*; (b) **`warning` only** (no rollback) | Explicit declaration (a) or diagnostic clarity without false-rollback churn (b) |
| **Layer 3: Encoded Aesthetic Floor** | Typography pairings, multi-palette themes, high-craft stdlib primitives, solver/router weights, concise `inspect(topic=...)` recipes | Zero runtime friction; improves the default output emitted by every agent | Uplift on Layer 4 blind evaluations across model tiers |
| **Layer 4: Holistic Visual & Communication Quality** | In-loop post-lint PNG proof; out-of-loop anonymized non-author blind rubrics and human review | Diagnostic / gate evaluation (never auto-rollback) | Multi-provider or human judges blinded to tool identity |

**The Anti-Goodhart Rule:** When Layer 4 blind judging finds a visual or communicative gap (such as austere cards trailing richer layouts), remediation goes into **Layer 3**—better default typography, themes, primitives, or recipes—rather than new Layer 1 rollback errors. Layer 1 caps the *defect ceiling*; Layer 3 raises the *aesthetic floor*.

---

## 6. Experimental Methodology and Empirical Instantiation #1 (`Sculta-Doc`)

This section separates our generalizable evaluation protocol (§6.1) from its first non-3D instantiation (`Sculta-Doc`, §§6.2–6.5), keeping claims strictly tied to measured evidence.

### 6.1 Generalizable Anti-Gaming Evaluation Protocol

A linter can trivially certify its own bugs as `100%` clean. Credible evaluation of transactional DSL interfaces uses four domain-independent controls ([`04-benchmark-methodology.md`](./04-benchmark-methodology.md)):

1. **Independent external oracles (no self-grading).** Final exported artifacts are graded by external readers independent of internal IRs: Poppler glyph/raster analysis for PDFs and OOXML ZIP/XML parsing for `.pptx` (and, for planned stages, `usvg` flattened paths for 2D SVGs, stock `kicad-cli` ERC/DRC for schematics, independent source-data recomputation plus grayscale/CVD checks for charts, and headless browser checks for web outputs).
2. **`tokens_per_passing_artifact` to remove survivorship bias.** Averaging tokens over *completed runs only* flatters brittle tools: expensive timed-out attempts disappear from the denominator. Defining
   $$\text{tokens\_per\_passing\_artifact} = \frac{\sum_{\text{all runs (incl. failures \& timeouts)}} \text{completion tokens}}{\text{verified oracle passes}}$$
   charges aborted runs against the cost of producing one verified deliverable. We report completed-run means alongside it so the bias stays visible.
3. **Multi-provider panels with explicit jury reporting.** Running identical prompts across three model families tests architectural effects rather than single-model prompt tuning. Visual quality is scored on a 1–5 rubric over anonymized contact sheets by non-author judge families, rejecting degenerate shortcuts (e.g., microscopic fonts dodging overflow). Jury size and judge model tier must be reported per panel; scores from different juries are never equated directly.
4. **Pre-registered decision gates.** Thresholds for `GO`, `ITERATE`, and `KILL_OR_PIVOT` are fixed before running panels (Gate 1: `≥ 50×` compile+proof speedup vs. Chrome, `≥ 2.0×` token reduction vs. both baselines, `≥ 95%` independent oracle pass rate, and blind visual score `≥` baselines).

### 6.2 Instantiation #1 Setup: `Sculta-Doc`

`Sculta-Doc` wraps Typst with the `@sculta/doc:0.1.0` semantic stdlib across a `20`-task suite (`gate1_doc_20.json`): executive/pitch slides (`6`, 16:9), data & comparison decks (`5`, 16:9 and 4:3), technical briefs & specs (`5`, Letter/A4), and posters/one-pagers (`4`, A1/Letter/16:9/A4). Two baselines span the adjacent points of Section 1's spectrum: declarative **HTML+CSS via headless Chrome** (high exposure + layout solver, no transactional rollback/linting) and imperative **`python-pptx`** (`CodeAct`-style Python over an object model, no layout solver). A wide `50`-endpoint MCP document API is positioned via Section 2.1's literature rather than benchmarked directly in Gate 1 (Section 7.2).

Note on binary versions: Table 1 measures the **Stage 1.5.4** systems release (`gate1_doc_20_report.json`), Table 2 measures the **v1.0** live `72`-run panel (`gate1_panel_summary.json`), and Table 3 measures **v1.5.4** `smoke-3` canaries.

### 6.3 Systems Envelope (Reference Fixtures, `n = 20` Tasks, v1.5.4)

Matched fixtures were tuned so all three candidates pass `100%` of external oracle checks, isolating runtime and schema economics (hardware and data-availability details in Appendix B):

| Metric | `Sculta-Doc` (Warm MCP) | `Sculta-Doc` (Cold CLI) | Chrome HTML→PDF | Chrome PDF + PNG Proof | `python-pptx` (`.pptx` only)* |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Independent oracle pass** | `20/20 (100.0%)` | `20/20 (100.0%)` | `20/20 (100.0%)` | `20/20 (100.0%)` | `20/20 (100.0%)` |
| **Latency `p50` / `p95` (ms)** | **`5.42` / `8.20`** | `23.54` / `27.80` | `747.52` / `790.52` | `894.22` / `1,168.83` | `114.52` / `141.22` |
| **Warm `p50` speedup** | `1.0×` | — | **`137.94×` faster** | **`165.01×` faster** | **`21.13×` faster** |
| **Median / max peak RSS (MB)** | — | **`30.80` / `45.05`** | — | `199.76` / `207.89` (`6.49×` med.) | `41.03` / `43.66` |
| **Binary / runtime disk (MB)** | **`44.26`** | **`44.26`** | — | `1,502.11` (`33.9×`) | `35.97` (venv only) |
| **Mean source tokens (fixture)** | **`495.6`** | **`495.6`** | — | `1,636.8` (`3.30×`) | `5,151.2` (`10.39×`) |
| **MCP schema tokens (4 tools)** | **`595`** | N/A | N/A | N/A | N/A |

*\*No headless LibreOffice rasterizer was installed, so `python-pptx` timings exclude visual proof rendering.*

Keeping the MCP schema at `595` tokens keeps fixed schema overhead small, semantic primitives shrink fixture source by `3.30×` over HTML+CSS and `10.39×` over `python-pptx`, and `5.42 ms` warm evaluation makes linting and rollback inexpensive relative to `~0.9 s` browser render-and-rasterize cycles.

### 6.4 Live Multi-Provider Authoring (`stratified-8`, `n = 72` Runs, v1.0)

Table 2 reports cold-start authoring across three flagship models (`claude-opus-5-5`, `gpt-6.3-astra`, `gemini-4-neon-high`) over `8` stratified tasks (`24` runs/tool), scored under the post-Nyquist-fix `pdf_oracle.py` reparse (`gate1_panel_summary.json`). Blind visual judging used **2 flagship non-author judges per run**.

| Metric | `Sculta-Doc` (v1.0) | `Chrome HTML→PDF` | `python-pptx` |
| :--- | :---: | :---: | :---: |
| **Runs / completed / timed out (`>300 s`)** | **`24 / 24 / 0`** | `24 / 16 / 8` | `24 / 12 / 12` |
| **Independent oracle pass rate** | **`23/24 (95.83%)`** | `17/24 (70.83%)`ᵃ | `6/24 (25.00%)` |
| **Degenerate guardrail runs** | `0` | `0` | `0` |
| **Completed-run mean tokens** | `13,027.2` | `13,938.1` (`1.07×`) | `13,652.2` (`1.05×`) |
| **All-run mean tokens (incl. timeouts)** | `13,027.2` | `19,831.0` (`1.52×`) | `14,899.0` (`1.14×`) |
| **`tokens_per_passing_artifact`** | **`13,593.6`** | `27,996.8` (**`2.06×`**) | `59,596.0` (**`4.38×`**) |
| **Cost per passing artifact (USD)** | **`$0.7185`** | `$0.9659` (`1.34×`) | `$1.7915` (`2.49×`) |
| **Mean turns / repair turns** | `15.42 / 5.12` | `12.38 / 2.46` | `10.62 / 3.71` |
| **Blind visual score (1–5, 2 flagship judges/run)**ᵇ | `3.74` | **`4.39`** | `3.14` |

*ᵃChrome denominator & snapshot reconciliation:* Post-Nyquist-fix reparse yields `13` completed passes + `4` timed-out runs that left passing PDFs on disk (`17/24`). Crediting `4 of 8` timed-out Chrome runs as passes favors Chrome, making the `Sculta-Doc` comparison conservative. The frozen historical prose in [`05-gate1-benchmark-report.md`](./05-gate1-benchmark-report.md) retains the pre-Nyquist-fix snapshot (`11` completed + `4` timed-out = `15/24`, `31,729.7` tok/pass = `2.33×`, `$1.0946`/pass = `1.52×`); `Sculta-Doc` and `python-pptx` totals are unchanged.  
*ᵇScored-run coverage (survivorship bias):* Blind visual averages cover only runs producing a renderable artifact: `24/24` (`48` scores) for `Sculta-Doc`, `24/24` (`48` scores) for Chrome, and **`19/24` (`38` scores)** for `python-pptx`. Omitting `5` artifact-less failures biases `python-pptx`'s visual mean upward.

Three findings follow directly:

1. **Imperative scripting fails spatial synthesis.** Despite high Python pretraining exposure, `python-pptx` timed out on `12/24` runs and passed only `6/24` (`25.00%`), costing `4.38×` more tokens per verified deliverable.
2. **Survivorship bias is substantial.** Completed-run means make `Sculta-Doc` appear nearly tied (`1.07×` vs. Chrome, `1.05×` vs. `python-pptx`) by dropping `20` timed-out runs across the two baselines; `tokens_per_passing_artifact` restores the real ratios (`2.06×` and `4.38×`).
3. **Structural reliability alone lags on visual polish.** `Sculta-Doc` v1.0 reached `95.83%` pass rate with zero timeouts yet trailed Chrome by `−0.65` (`3.74` vs. `4.39`) because its initial library defaulted to austere boxed cards. Under the pre-registered gate, that triggered **`ITERATE`**.

### 6.5 Layer 3 Craft-Floor Intervention (`smoke-3` Canaries, v1.5.4)

Stage 1.5 addressed the visual gap in Layer 3 (richer typography, multi-palette themes, badges/progress strips, layout recipes) alongside targeted lint fixes rather than adding taste-based Layer 1 rollbacks. Table 3 summarizes the v1.5.4 `smoke-3` canaries (`3` tasks: `brief_01_rfc_protocol`, `data_02_svg_chart_report`, `exec_01_seed_pitch`; `n = 27` runs/tier). Each canary ran `9` fresh `Sculta-Doc` tasks against `18` locked baseline runs (disclosure in Section 7.2). **Jury composition difference:** the flagship canary used **2 flagship judges per run**, while the fast canary used **1 fast-tier judge per run**; visual scores are therefore compared *within* each tier rather than directly across tiers.

| Panel / Metric | `Sculta-Doc` (v1.5.4) | `Chrome HTML→PDF` (locked) | `python-pptx` (locked) |
| :--- | :---: | :---: | :---: |
| **Flagship** (`claude-opus-5-5`, `gpt-6.3-astra`, `gemini-4-neon-high`; 2 flagship judges/run) | | | |
| Runs / completed / timed out | **`9 / 9 / 0`** | `9 / 6 / 3` | `9 / 4 / 5` |
| Oracle pass rate | **`9/9 (100.0%)`** | `6/9 (66.67%)` | `2/9 (22.22%)` |
| Completed-run mean tok *(ratio)* | `9,594.0` | `12,012.3` (`1.25×`) | `6,866.5` (`0.72×`)* |
| `tokens_per_passing_artifact` | **`9,594.0`** | `24,315.5` (**`2.53×`**) | `74,751.0` (**`7.79×`**) |
| Cost / passing artifact (USD) | **`$0.5784`** | `$1.0595` (`1.83×`) | `$2.5261` (`4.37×`) |
| Mean turns / repair turns | `13.22 / 3.33` | `15.44 / 3.22` | `10.89 / 4.22` |
| Blind visual score (`ITERATE`)ᵃ | `4.24` | **`4.44`** | `2.74` |
| **Fast** (`claude-sonnet-5-5`, `gpt-6.2-sol`, `gemini-helium-high`; 1 fast judge/run) | | | |
| Runs / completed / timed out | **`9 / 9 / 0`** | `9 / 9 / 0` | `9 / 9 / 0` |
| Oracle pass rate | **`9/9 (100.0%)`** | `8/9 (88.89%)` | `2/9 (22.22%)` |
| Completed-run mean tok *(ratio)* | `9,777.4` | `17,910.6` (`1.83×`) | `17,975.3` (`1.84×`) |
| `tokens_per_passing_artifact` | **`9,777.4`** | `20,149.4` (**`2.06×`**) | `80,889.0` (**`8.27×`**) |
| Cost / passing artifact (USD) | **`$0.1866`** | `$0.2739` (`1.47×`) | `$1.0699` (`5.73×`) |
| Mean turns / repair turns | `12.44 / 2.67` | `14.00 / 1.67` | `12.78 / 3.11` |
| Blind visual score (`ITERATE`)ᵃ | `4.21` | **`4.30`** | `2.64` |

*\*Inverse survivorship bias:* In the flagship canary, `python-pptx`'s `4` completed runs were its shortest attempts (`6,866.5` tokens vs. `9,594.0` for `Sculta-Doc`, appearing better at `0.72×`), whereas its `5` timeouts raised true `tokens_per_passing_artifact` to `74,751.0` (`7.79×`).  
*ᵃScored-run coverage:* Flagship: `Sculta-Doc` `9/9` (`18` scores), Chrome `9/9` (`18`), `python-pptx` **`6/9` (`12`)** (upward bias from `3` unscored failures). Fast: `9/9` (`9` scores) per tool.

Three diagnostic observations clarify what these canaries do—and do not—establish:

- **Matched `smoke-3` flagship lift (`3.52 → 4.24`):** On the exact same three tasks under two-judge flagship juries, v1.0 `Sculta-Doc` scored `3.52/5` (`18` scores, `9/9` runs; Chrome `4.18/5`, `9/9`; `python-pptx` `2.82/5`, `7/9`). Moving richer primitives into Layer 3 therefore produced a `+0.72` matched-subset lift on flagship models, leaving the gap relative to Chrome at `−0.20` against the locked v1.5.1 Chrome baseline (`4.44/5`) versus `−0.66` against v1.0 Chrome (`4.18/5`; note the two Chrome comparisons use different artifact sets). (On fast models, judge-independent pass rate matched flagship at `9/9` for `$0.1866` vs. `$0.5784`/pass—`3.10×` lower cost—while trailing its own fast-jury Chrome baseline by `−0.09`.)
- **Measured judge spread on locked baselines:** Re-judging *unchanged* locked baseline artifacts across canary rounds moved fast-tier Chrome across `4.36` (v1.5.2), `4.27` (v1.5.3), and `4.30` (v1.5.4) (`0.09` spread), flagship Chrome across `4.51` (v1.5.1), `4.44` (v1.5.2), `4.43` (v1.5.3), and `4.44` (v1.5.4) (`0.08` spread), and fast `python-pptx` from `2.72` to `2.64`. Both the v1.5.4 fast gap (`−0.09`) and the v1.5.3 fast canary's nominal edge over Chrome (`4.30` vs. `4.27` at `1.91×` `tokens_per_passing_artifact`, `gate1_panel_v1_5_3_fast_canary_summary.json`) are **no larger than the measured re-judge spread**.
- **Mechanical gate flagging:** In `v1.5.2`, the fast canary (`gate1_panel_v1_5_2_fast_canary_summary.json`) returned `7/9 (77.78%)`—two failures from one provider (`gemini-helium-high`, `COLLISION` on `data_02_svg_chart_report` and `COLLISION` + `FONT_SIZE_FLOOR` on `brief_01_rfc_protocol`)—triggering the runner's mechanical `KILL_OR_PIVOT` flag before clearing back to `9/9` in v1.5.3. While [`04-benchmark-methodology.md`](./04-benchmark-methodology.md) reserves `KILL` for `< 80%` *after* prompt/stdlib tuning, the run shows the harness flags candidate dips rather than rubber-stamping them; on `n = 9`, `7/9` vs. `9/9` remains directional rather than statistically conclusive.

Because `Sculta-Doc` trails Chrome on flagship blind score (`−0.20`) and `smoke-3` covers only `9` fresh runs per tier, Stage 1.5.4 stays **`ITERATE` / provisionally closed** pending full `72`-run certification.

---

## 7. Scope Boundaries and Limitations

### 7.1 Hard Domain Boundaries

Transactional DSL interfaces belong strictly to closed-world state ([`language-map.json`](./language-map.json) lists five explicit ecosystem handoffs):

1. **Open-world external runtime control** (live browsers, OS desktops, authenticated SaaS APIs), where external side effects preclude in-memory CoW rollback (`ALAS`-style compensation or dedicated browser automation belongs here).
2. **Purely subjective or expressive media** (portrait retouching, painterly illustration, open-ended art direction), lacking decidable structural truth.
3. **Lossless round-tripping of arbitrary legacy proprietary files** (`.pptx`, `.dwg`, `.psd`, `.aep`, `.docx`, `.indd`), which reintroduces GUI-derived complexity.

One partial middle ground exists: **deterministic pipeline stages**, where subjective upstream assets (photos, recordings, illustrations) enter a closed-world spine responsible solely for sizing, color management, loudness mastering, compositing, and verified export.

### 7.2 Threats to Validity and Explicit Non-Claims

- **Breadth of built evidence.** Beyond upstream 3D `sculta`, `Sculta-Doc` is the only non-3D domain built and measured. Stage 2 (`Sculta-2D`) and all Stage 3 tools remain unbuilt specifications; Sub-Turing Tier 3 DSLs and shared narrow-waist reuse outside 3D/documents are hypotheses awaiting empirical gates.
- **Canary power, baseline reuse, and jury mismatch.** Each v1.5.4 `smoke-3` canary runs only `9` fresh `Sculta-Doc` tasks and reuses `18` locked baselines (`v1.5.1` flagship; `v1.5.2` fast). As Section 6.5 reports, re-judging identical locked baselines yields a `0.08–0.09` re-judge spread, so small visual gaps reflect **judge spread and `n = 9` sample size** (whereas endpoint drift applies only when comparing fresh `Sculta-Doc` runs across dates against older locked baselines). Flagship (`2` flagship judges/run) and fast (`1` fast judge/run) visual scores are not directly comparable across tiers.
- **Artifact-on-disk timeout counting & missing wide-MCP control.** As noted in Table 2, crediting `4` timed-out Chrome runs as passes makes the `Sculta-Doc` comparison conservative. Gate 1 does not yet include a live `~50`-endpoint MCP document server; our critique of wide schemas relies on Section 2.1's literature.
- **Unpublished raw runs, metadata audit scope, and VLM judges.** Raw `sculta-bench/runs/` and `results/` are gitignored by convention (hashes and scratch `reparse` verification appear in Appendix B). As Section 4.4 notes, `audit-power` checks declared metadata rather than runtime containment. Blind visual scores come from non-author VLM panels rather than recruited human graphic designers.

We do **not** claim that transactional DSLs replace general-purpose code execution, that Sub-Turing DSLs fit every creative task, or that `Sculta-Doc` has achieved visual parity with hand-crafted HTML/CSS.

---

## 8. Future Work and Open Questions

### 8.1 Pre-Registered Instantiations and Near-Term Evaluations

- **Near-term Gate 1 follow-ups:** (a) Run full `72`-run Stage 1.5.4 `stratified-8` certification; (b) **re-judge both flagship and fast outputs under one fixed multi-judge jury** so cross-tier visual equivalence can actually be tested; (c) add a direct **wide-schema MCP document API** control (`~40–60` atomic endpoints) to measure all three interface paradigms head-to-head; and (d) calibrate VLM blind judges against blinded human designers. (An optional Stage 1.6 polish adds pure-Typst analytical micro-visuals and could support a dogfooded `Sculta-Doc` PDF edition.)
- **`H1` — `Sculta-2D` Solver Gain vs. DSL Tax:** A custom Tier 3 constraint/routing DSL (`sculta_pipe_2d`) cuts structural defects below `5%` and reduces repair turns by `≥ 3.0×` over raw LLM SVG across `25` tasks (`figure`, `arch`, `plan`, `cad2d`, `wire`), beating Mermaid/D2 on custom technical figures. *Falsified if* DSL friction outweighs coordinate elimination.
- **`H2` — Flat-First vs. Bounded Repetition:** Starting `Sculta-2D` without `for`/template constructs keeps grammar under `250` EBNF tokens without inflating completion tokens on `5–20` entity diagrams. *Falsified if* fixture authoring shows systematic repetition bloat.
- **`H3` — `Sculta-Viz` Dual-Gate Single Source of Truth:** Extending Vega-Lite with scientific packs (`stat`, `field`, `multi`, `geo`), Tufte scale checks, and a dual-gate oracle (recomputing positions from source CSV/JSON plus grayscale/CVD raster checks) hits `≥ 95%` numerical and visual parity across static and interactive outputs.
- **`H4` — `Sculta-Web` Two-Step Validation Ladder (Low Priority):** Wrapping a native HTML/CSS layout engine as a pre-Playwright Tier 1.5 gate yields `≥ 20×` inner-loop speedup with high defect parity against real Chromium + `axe-core` before evaluating optional Tier 2 compile-away `<sc-*>` elements (`≥ 2.0×` token and ARIA defect reduction).

### 8.2 Open Methodological Questions

1. **Closing the static-to-runtime containment gap.** Can capability-based runtimes (such as WebAssembly sandboxes with explicit fuel metering and zero ambient filesystem/network authority) turn Section 4.3's three containment controls into enforced runtime guarantees?
2. **Stress-testing the Sub-Turing ceiling.** Where does strictly acyclic `total_bounded` lowering break down—for example in dense floor plans, tight PCB routing, or multi-column posters—and what minimal bounded fixpoint construct preserves decidable linting and clear provenance?
3. **Formalizing hybrid ingest boundaries.** What minimal schema-and-provenance contract lets downstream closed-world checks remain trustworthy when external adapters (like `Sculta-Stage`'s `adapter.ingest`) preprocess scene inputs outside the core solver?

---

## Appendix A: Formal Sketches

### A.1 Termination and Decidability for `total_bounded` Tier 3 Lowering

Let Tier 3 language $L$ have regular or unambiguous context-free grammar $G_L$, static well-formedness predicate $\mathsf{WF}(p)$, and lowering map
$$I = \mathsf{L}(p) = (\mathsf{Place} \circ \mathsf{Route} \circ \mathsf{Solve} \circ \mathsf{Measure} \circ \mathsf{Check})(p),$$
followed by diagnostic evaluation $\mathsf{Lint}(I)$. If every construct yields a finite AST of size $|p|$ with no unbounded iteration, general recursion, or branching on outputs of $\mathsf{Solve}$, $\mathsf{Route}$, or $\mathsf{Place}$, then:

1. **Finite grounding:** Static expansion yields a finite ground constraint system bounded by a computable function $f(|p|)$ (linear in $|p|$ in flat v1.0 `Sculta-2D`, or bounded by constant trip counts if bounded unrolling is added).
2. **Termination:** Given terminating deterministic implementations of $\mathsf{Measure}$, $\mathsf{Solve}$, $\mathsf{Route}$, and $\mathsf{Place}$, every well-formed $p$ lowers in finite time to a finite concrete IR $I$ (or a structured infeasibility diagnostic).
3. **Decidable Layer 1 checking:** Because $I$ contains finitely many positioned shapes, polylines, glyph boxes, and colors, Layer 1 checks (`OVERFLOW`, `COLLISION`, WCAG `CONTRAST`, `ERC`/`DRC`) reduce to finite quantifier checks—decidable in polynomial time and typically near-linear with R-tree indexing (output-sensitive in the number of overlaps; quadratic in degenerate all-overlap cases).

### A.2 Rice's-Theorem Motivation for Post-Eval Containment

For a Turing-complete host $H$ and non-trivial semantic property $\mathcal{P}$ (e.g., *"every emitted `#slide` fits on one physical page without overflow"*), Rice's theorem (Rice, 1953) implies no general static analyzer decides $\mathcal{P}$ for all $h \in H$. Running a fuel-bounded evaluator $\mathsf{Eval}_k(h)$ returns either $\bot_{\text{fuel}}$ (exit `1`, atomic rollback) or a concrete finite IR $I_h$ on which $\mathsf{Lint}(I_h)$ checks $\mathcal{P}$ for that specific artifact and inputs. This guarantees *soundness on delivered outputs* (no violating artifact passes strict delivery) **under the assumption that `Lint` faithfully implements $\mathcal{P}$**—precisely why Section 6.1 pairs internal linting with independent external oracles. Completeness is intentionally sacrificed (valid scripts exceeding fuel $k$ are rejected).

### A.3 Static Invariants Checked by `audit-power`

[`scripts/query_language_map.py`](../scripts/query_language_map.py) organizes its `audit_map()` routine into five rule groups (numbered internally as Checks `1`, `1b`, `2`, `3`, and `4`; scope limits in Section 4.4):

1. **Check `1` — Schema, referential integrity, and baseline consistency:** Unique IDs; valid enums; all `from`, `through_irs`, `to`, `lints_attached_at`, `sidecar`, `external_oracle.target`, `replaces_baselines`, and `narrow_waists[].id` references resolve; and `(tier == "baseline_legacy") ⇔ (status == "baseline")`.
2. **Check `1b` — Built status integrity (`StatusIntegrity`):** No `status: "built"` lowering may reference a `status: "planned"` language in `from`, `through_irs`, `to`, `lints_attached_at`, or `sidecar`.
3. **Check `2` — Tier 3 formal budget (`Tier3Budget`):** Every `tier_3` Sculta lowering source satisfies `syntax_class ∈ {regular, cfg}` and `semantics_class ∈ {ground_data, declarative_relational, total_bounded}`.
4. **Check `3` — Turing-complete host containment (`Type0Containment`; identifier uses `"Type0"` informally for Turing-complete evaluation power, not Chomsky's grammar class):** Rejects uncontained `turing_complete` sources and requires `turing_complete_contained` sources to declare three *distinct* entries matching sandbox/root-jail, fuel/iteration cap, and post-eval concrete IR keywords via delimited-token bipartite matching.
5. **Check `4` — Anti-self-grading seam (`AntiSelfGrading`):** Requires `lints_attached_at` to reference a `semantic_ir` or `solved_ir` inside `through_irs` and distinct from `sidecar`, plus a non-null `external_oracle` whose `target` belongs to `to`.

---

## Appendix B: Reference Instantiation Notes and Data Availability

### B.1 Runtime Stack (Decoupled From Theory)

Sections 1–8 depend on immutable/CoW snapshots, deterministic execution, and compact serialization—not on a specific implementation language. Our reference suite uses **pure Rust** for predictable low latency without garbage-collection pauses, static checking, and single-binary distribution:

- **Host environment:** macOS `arm64` (Apple M3 Max), pinned Nix flake (`python 3.13.18` harness).
- **`Sculta-Doc` (Stage 1.5.4):** In-process Typst (`0.15.1`) host with bundled OFL fonts (`44.26 MB` single binary, `30.80 MB` median RSS, `5.42 ms` warm MCP `p50` incl. lint and contact-sheet PNG proof).
- **Baselines:** Local `Google Chrome` (`--headless=new --print-to-pdf`, `1,502.11 MB` bundle, `199.76 MB` median RSS) plus Poppler `pdftoppm -r 96` (`894.22 ms` combined `p50`); `python-pptx` in an isolated `uv` venv (`35.97 MB`, `41.03 MB` median RSS, `114.52 ms` `p50` excluding rasterization).
- **External oracles:** Poppler (`pdftotext -bbox-layout` + `pdftoppm -r 96` pixel WCAG grading) for PDFs, and pure-Python OOXML ZIP/XML parsing for `.pptx`.

### B.2 Data Availability and Reproducibility

Per repository convention (`sculta-bench/.gitignore`), `sculta-bench/results/` and `sculta-bench/runs/` are gitignored rather than committed to `main`. The cited summary JSON SHA-256 prefixes (local workstation archive as of 2026-12-19) are:

| File (`sculta-bench/results/`) | SHA-256 Prefix (16 hex) | Role |
| :--- | :--- | :--- |
| `gate1_doc_20_report.json` | `e1cc92e5876bbfe8` | Table 1 (v1.5.4 systems, `n = 20`) |
| `gate1_panel_summary.json` | `d26ef47bb5cf2f51` | Table 2 (v1.0 live panel, `n = 72`, post-Nyquist-fix) |
| `gate1_panel_v1_5_4_canary_summary.json` | `bab2c8987416f3c5` | Table 3 Flagship (`n = 27`, locked `v1.5.1` baselines) |
| `gate1_panel_v1_5_4_fast_canary_summary.json` | `09e7ee88173831db` | Table 3 Fast (`n = 27`, locked `v1.5.2` baselines) |
| `gate1_panel_v1_5_3_fast_canary_summary.json` | `a3a1fa747c8a45af` | v1.5.3 fast diagnostic canary |
| `gate1_panel_v1_5_2_fast_canary_summary.json` | `599c1ece9d525a99` | v1.5.2 fast `KILL_OR_PIVOT` diagnostic canary |

Because the on-disk `runs/gate1_panel/manifest.json` (`9d896d07470b20f9…`) retains pre-fix grading (`15` Chrome passes), we verified reproducibility by running `gate1_agent_panel.py reparse` + `score` on an isolated scratch copy symlinked to the saved logs and artifacts (leaving the original manifest byte-for-byte unchanged). That replay reproduced every per-tool metric in `gate1_panel_summary.json` identically (the current runner emits a newer top-level schema): `Sculta-Doc` `23/24` (`13,593.6`, `$0.7185`, `3.74`), Chrome `17/24` (`13` completed + `4` timed-out passes, `27,996.8`, `$0.9659`, `4.39`), and `python-pptx` `6/24` (`59,596.0`, `$1.7915`, `3.14`). A frozen public evidence bundle will accompany any external publication of this paper.

---

## References

- Belouadi, J., Ponzetto, S. P., & Eger, S. (2024). *DeTikZify: Synthesizing Graphics Programs for Scientific Figures and Sketches with TikZ*. arXiv:2405.15306.
- Chomsky, N. (1956). Three models for the description of language. *IRE Transactions on Information Theory*, 2(3), 113–124.
- Elkoussy, L., & Perez, J. (2026). *AgentLTL: A Trace-Verification Framework for Measuring, Enforcing, and Training Procedural Compliance in Tool-Using LLM Agents*. arXiv:2607.02599.
- Fan, S., Ding, X., Zhang, L., & Mo, L. (2025). *MCPToolBench++: A Large Scale AI Agent Model Context Protocol MCP Tool Use Benchmark*. arXiv:2508.07575.
- Geng, L., & Chang, E. Y. (2025). *ALAS: Transactional and Dynamic Multi-Agent LLM Planning*. arXiv:2511.03094.
- Goodhart, C. A. E. (1975). Problems of monetary management: The U.K. experience. *Papers in Monetary Economics*, Reserve Bank of Australia.
- Jones, A., & Kelly, C. (2025, November 4). *Code execution with MCP: building more efficient AI agents*. Anthropic Engineering Blog.
- Luo, Z., Shen, Z., Yang, W., Zhao, Z., Jwalapuram, P., Saha, A., Sahoo, D., Savarese, S., Xiong, C., & Li, J. (2025). *MCP-Universe: Benchmarking Large Language Models with Real-World Model Context Protocol Servers*. arXiv:2508.14704.
- Pang, W., Lin, K. Q., Jian, X., He, X., & Torr, P. (2025). *Paper2Poster: Towards Multimodal Poster Automation from Scientific Papers*. arXiv:2505.21497.
- Rice, H. G. (1953). Classes of recursively enumerable sets and their decision problems. *Transactions of the American Mathematical Society*, 74(2), 358–366.
- Strathern, M. (1997). "Improving ratings": audit in the British University system. *European Review*, 5(3), 305–321.
- Torlak, E., & Bodík, R. (2013). Growing solver-aided languages with Rosette. *ACM SIGPLAN Symposium on New Ideas, New Paradigms, and Reflections on Programming and Software (Onward!)*.
- Tufte, E. R. (1983). *The Visual Display of Quantitative Information*. Graphics Press.
- Turner, D. A. (2004). Total functional programming. *Journal of Universal Computer Science*, 10(7), 751–768.
- Varda, K., & Pai, S. (2025, September 26). *Code Mode: the better way to use MCP*. Cloudflare Blog.
- Wang, X., Chen, Y., Yuan, L., Zhang, Y., Li, Y., Peng, H., & Ji, H. (2024). Executable code actions elicit better LLM agents. *Proceedings of the 41st International Conference on Machine Learning (ICML 2024)*.
- Wang, Z., Chang, Q., Patel, H., Biju, S., Wu, C.-E., Liu, Q., Ding, A., Rezazadeh, A., Shah, A., Bao, Y., & Siow, E. (2025). *MCP-Bench: Benchmarking Tool-Using LLM Agents with Complex Real-World Tasks via MCP Servers*. arXiv:2508.20453.
- `wrong-nebula/sculta` (open-source project). *Sculta: Pure-Rust Headless 3D Polyhedral Modeling Engine for AI Agents*. `https://github.com/wrong-nebula/sculta`.
- Yang, C., Shi, C., Liu, Y., Shui, B., Wang, J., Jing, M., Xu, L., Zhu, X., Li, S., Zhang, Y., Liu, G., Nie, X., Cai, D., & Yang, Y. (2024). *ChartMimic: Evaluating LMM's Cross-Modal Reasoning Capability via Chart-to-Code Generation*. arXiv:2406.09961.
- Zheng, H., Guan, X., Kong, H., Zhang, W., Zheng, J., Zhou, W., Lin, H., Lu, Y., He, B., Han, X., & Sun, L. (2025). PPTAgent: Generating and evaluating presentations beyond text-to-slides. *Proceedings of the 2025 Conference on Empirical Methods in Natural Language Processing (EMNLP 2025)*, 2025.emnlp-main.728.
