# Sculta Variants — Closed-World Agent Synthesis Suite

Extending `sculta`'s closed-world, 4-tool, deterministic-lint architecture to adjacent domains where agents currently waste tokens and turns fighting GUI wrappers, raw coordinates, and visual guesswork.

Each tool in this suite keeps a minimal MCP schema (`eval`, `inspect`, `tx`, `export`), semantic addressing, copy-on-write state rollback, zero-ML deterministic structural linting, and millisecond CPU proof rendering—splitting cleanly into **greenfield replacements** and **deterministic pipeline stages** without crossing into open-world runtime control or purely subjective art.

---

## Current Status & Next Work

**Provisionally Closed / Shipped:** Stage 0 (`sculta-core`, `sculta-bench`) is built and verified; **Stage 1 / 1.5.4 + Stage 1.6** (`sculta-doc @ 1fd1b32`, `site @ acf8a8c`) has Stage 1.5.4 provisionally closed (`20/20` Poppler oracle, `5.42 ms` warm p50 = `165.01×` vs Chrome PDF+PNG `894.22 ms`, `595` MCP schema tokens; `9/9` = `100%` pass & `0` timeouts on both Flagship and Fast v1.5.4 `smoke-3` canaries) and **Stage 1.6 Tufte Polish shipped** (pure-Typst `@sculta/doc` micro-visuals & `SCALE_INTEGRITY` guards, `59/59` tests, `<= 595` MCP schema tokens + `site/` spread whiskers, slopegraph, `FIG 1` action-verb arrow labels, Playwright desktop/mobile clean); **Stage 2, Phases 2.1–2.4** (`sculta-2d @ 1d05e40`, `sculta-core @ 5d025df`, `sculta-bench @ 00d5a8d`, `site @ acf8a8c`) has all 5 domain packs (`figure`/`arch`/`wire`/`plan`/`cad2d`), zero-dep R2010 `AC1024` DXF writer, sandboxed `usvg` `import_proj()` 3D bridge, `515` MCP tok, `182` raw / `227` full JSON grammar lex tok, `339/339` default / `316/316` `--no-default-features` / `9/9` `--release` tests, `WASM_TREE_CLEAN`, automated 6-asset `Sculta-2D -> Sculta-Doc` `check-handoff` CI gate, and **Gate 2 Systems Benchmark `PASS`** (`25/25` independent `usvg`/`resvg 0.51.0` SVG oracle with `25/25` `data-*`-stripped parity, `4/4` `ezdxf 1.4.4` DXF oracle, `25/25` sidecars, `0%` structural defects, `6.10 ms` warm `p50`; [`docs/17-gate2-benchmark-report.md`](./docs/17-gate2-benchmark-report.md)); live multi-provider Gate 2 agent panel is **`PENDING — Quota-Gated`** ([`sculta-bench/GATE2_CERTIFICATION.md`](./sculta-bench/GATE2_CERTIFICATION.md)).

### Start Here by Role

| Reader | Best Entry Points |
| :--- | :--- |
| **Evaluating / Using Sculta-Doc (Jane)** | [Public site (`sculta-variants.github.io`)](https://sculta-variants.github.io/), [`sculta-doc/README.md`](./sculta-doc/README.md), [`sculta-doc-migrate` skill](./sculta-doc/skills/sculta-doc-migrate/SKILL.md) |
| **Engineering / Architecture (Ailish)** | [`docs/00-suite-charter.md`](./docs/00-suite-charter.md), [`docs/language-map.json`](./docs/language-map.json), stage briefs (`docs/01`–`03`, `06`–`08`, `11`–`16`), benchmarks (`docs/04`–`05`, `17`) |
| **Research / Formal Methodology** | [`docs/10-research-whitepaper.md`](./docs/10-research-whitepaper.md), [`docs/language-map.json`](./docs/language-map.json), [`docs/04-benchmark-methodology.md`](./docs/04-benchmark-methodology.md), [`docs/05-gate1-benchmark-report.md`](./docs/05-gate1-benchmark-report.md), [`docs/17-gate2-benchmark-report.md`](./docs/17-gate2-benchmark-report.md) |

1. **#1 Deferred Quota-Gated Certification: Stage 2 — `Sculta-2D` Phase 2.4 Live Agent Panel** — Gate 2 Oracles + 25-Task Systems Benchmark **`PASS`** (`0%` defects, `6.10 ms` warm `p50`; [`docs/17-gate2-benchmark-report.md`](./docs/17-gate2-benchmark-report.md), [`docs/16-sculta-2d-phase24-spec.md`](./docs/16-sculta-2d-phase24-spec.md)). Live multi-provider agent panel (`smoke-5` / `stratified-10` / `full-25`) is **`PENDING — Quota-Gated`** until all 3 native providers return to `GREEN` ([`sculta-bench/GATE2_CERTIFICATION.md`](./sculta-bench/GATE2_CERTIFICATION.md)).
2. **#2 Collaborative Planning Follow-Through (WS1–WS4 Shipped — Draft Ready for Review): Methodology Formalism, Lowering Map, `site/` Sync & Research White Paper** — WS1 (`docs/language-map.json` + `check-map`), WS2 (Charter/Stage-2/benchmark updates + `docs/05` Nyquist footnote), WS3 (`PRODUCT.md` + `site/` `Sheet 04B`), and WS4 (cross-provider audited working draft [`docs/10-research-whitepaper.md`](./docs/10-research-whitepaper.md), wired into `site/`) are shipped; plan archived in [`docs/09-methodology-formalism-and-whitepaper-plan.md`](./docs/09-methodology-formalism-and-whitepaper-plan.md).
3. **#3 Deferred Quota-Gated Certification: Full 72-Run Gate 1 `stratified-8` Run** — Fail-fast batched waves (`--tier fast` first, or `flagship` at Codex weekly headroom `>= 35%`); independent of Stage 2 ([`sculta-bench/BATCHED_CERTIFICATION.md`](./sculta-bench/BATCHED_CERTIFICATION.md)).
4. **#4 Queued Behind Gate 2 Live Panel: Stage 3 Compounding Suite** — `3A Sculta-EDA`, `3B Sculta-Motion`, `3C Sculta-Viz` (scientific packs + Tufte lints + interactive web export), `Sculta-Img`, `Sculta-Audio`, `3D Sculta-Stage`, and Appendix A `sculta-slice` ([`docs/03-stage3-portfolio-briefs.md`](./docs/03-stage3-portfolio-briefs.md)).
5. **#5 Low Priority / Last (Parked Behind Stage 3D): Stage 3E — `Sculta-Web`** — Optional thin `sculta-core` wrapper over pure-Rust HTML/CSS layout + 2-step Tier 1.5 → Tier 2 validation ladder ([`docs/08-viz-tufte-and-web-plan.md`](./docs/08-viz-tufte-and-web-plan.md) §4).

---

## Organization & Independent Module Repositories (`sculta-variants`)

Each major variant and shared layer lives as an independent repository under [`github.com/sculta-variants`](https://github.com/sculta-variants), licensed under **AGPL-3.0-only**, and tracked here as a Git submodule:

| Module / Repo | Submodule Path | Status | Scope |
| :--- | :--- | :--- | :--- |
| [`sculta-variants/sculta-variants`](https://github.com/sculta-variants/sculta-variants) | `.` *(umbrella)* | Active | Suite charter, stage briefs, `.cargo/local-patch.toml` (`make check-local`), and module submodules |
| [`sculta-variants/sculta-core`](https://github.com/sculta-variants/sculta-core) | [`sculta-core/`](./sculta-core) | Stage 0 (Built) | Shared Rust protocol crates (`sculta-tx`, `sculta-lint`, `sculta-meta`, `sculta-proof`, `sculta-mcp`, `sculta-core`) |
| [`sculta-variants/sculta-doc`](https://github.com/sculta-variants/sculta-doc) | [`sculta-doc/`](./sculta-doc) | Stage 1.5.4 + 1.6 (Built · Provisional) | Pure-Rust Typst (`0.15.1`) host, bundled OFL fonts, `@sculta/doc:0.1.0` stdlib w/ Tufte micro-visuals (`#dot-interval`, `#sparkline`, `#slopegraph`, `#small-multiples`) & `SCALE_INTEGRITY` guards, Frame-tree walker + 7 deterministic lints, version lockfile, CLI `--root`/MCP (`595` tok), `59/59` tests, `bench` runner, `20/20` Poppler oracle & PDF/SVG/PNG/grid export |
| [`sculta-variants/sculta-bench`](https://github.com/sculta-variants/sculta-bench) | [`sculta-bench/`](./sculta-bench) | Stage 1.5.4 + Gate 2 Systems (Built) | Independent external oracles (`pdf_oracle.py`, `pptx_oracle.py`, `svg_oracle.py`, `dxf_oracle.py`), Gate 1–2 suites (`gate1_doc_20.json`, `gate2_2d_25.json`), runners (`gate1_bench.py`, `gate1_agent_panel.py`, `gate2_bench.py`, `gate2_agent_panel.py`), `169/169` zero-skip tests, and certification runbooks ([`BATCHED_CERTIFICATION.md`](./sculta-bench/BATCHED_CERTIFICATION.md), [`GATE2_CERTIFICATION.md`](./sculta-bench/GATE2_CERTIFICATION.md)) |
| [`sculta-variants/sculta-variants.github.io`](https://github.com/sculta-variants/sculta-variants.github.io) | [`site/`](./site) | Active (Stage 2.4) | Public Diazo Blueprint GitHub Pages org hub synced via `make sync-site`, w/ Stage 1.6 Tufte visuals, Stage 2 `Sculta-2D Gate 2 (n = 25)` tab + Quota-Gated panel status, `Sculta-2D` quickstart, and 8 verified proof plates (`3` `Sculta-Doc` + `5` `Sculta-2D`) |
| [`sculta-variants/sculta-2d`](https://github.com/sculta-variants/sculta-2d) | [`sculta-2d/`](./sculta-2d) | Stage 2, Phases 2.1–2.4 (Systems PASS · Panel Pending) | 3-crate WASM-clean workspace (`sculta-scene2d`, `sculta-route`, `sculta-2d`): generalized LL(1) `Sculta-Pipe` v0.2 parser (`layout()`), `kasuari` QuickXplain MUS solver + deterministic dyadic layered seeding, Hanan A\* router + bus bundling, hierarchical Sugiyama seeder, `rstar` multi-slot labeler, all 5 domain packs (`figure`, `arch`, `wire`, `plan`, `cad2d` + sandboxed `usvg::roxmltree` `import_proj()` 3D bridge), zero-dep R2010 `AC1024` DXF writer, 4-tool MCP (`515` tok), CLI (`0/1/2/3`), `182`-tok raw / `227`-tok JSON grammar topic (11 pack-scoped lazy topics), `339/339` default / `316/316` `--no-default-features` / `9/9` `--release` tests, Gate 2 systems `25/25` SVG & `4/4` DXF (`6.10 ms` warm `p50`), automated 6-asset `sculta-doc` `check-handoff` CI gate |
| `sculta-variants/sculta-eda` | — | Stage 3A (Planned) | Symbolic pin/net EDA schematic & PCB synthesis + `kicad-cli` oracle |
| `sculta-variants/sculta-motion` | — | Stage 3B (Planned) | Scene-graph + timeline motion graphics with spatio-temporal lints |
| `sculta-variants/sculta-viz` | — | Stage 3C (Planned) | Vega-Lite + scientific modality packs (`stat`, `field`, `multi`, `geo`), Tufte lints, and dual static/interactive web export |
| `sculta-variants/sculta-img` | — | Stage 3C (Planned) | Deterministic image, mockup, and PBR texture pipelines |
| `sculta-variants/sculta-audio` | — | Stage 3C (Planned) | Headless DSP, narration mastering, LUFS/phase lints, and beat cue handoffs |
| `sculta-variants/sculta-stage` | — | Stage 3D (Planned) | Headless 3D scene staging, semantic camera solver, occlusion/label/marker lints, domain packs (`cad`, `anatomy`) & zero-Rust JSON ingest adapter protocol |
| `sculta-variants/sculta-slice` | — | Appendix A (Planned) | Read-only DuckDB/SQLite frozen-snapshot data slicer |
| `sculta-variants/sculta-web` | — | Stage 3E / Appendix B (Low Priority, Planned) | Thin `sculta-core` wrapper over pure-Rust HTML/CSS layout + 2-step Tier 1.5 → Tier 2 validation for closed-world static sites |

Clone with all active modules:

```bash
git clone --recurse-submodules git@github.com:sculta-variants/sculta-variants.git
nix develop --command make check
```

---

## Documentation Index

| Document | Scope | Audience / Use |
| :--- | :--- | :--- |
| [docs/00-suite-charter.md](./docs/00-suite-charter.md) | Thesis, scope boundaries, 3-tier language strategy, shared `sculta-core` protocol, lint envelope, `.sculta-meta.json` handoff spec, and funding-gate architecture | Read first; canonical contract shared by all tools |
| [docs/01-sculta-doc-brief.md](./docs/01-sculta-doc-brief.md) | **Stage 1 / 1.5.4 (Provisionally Closed):** `Sculta-Doc` — pure-Rust Typst + Frame-tree structural linter for decks, technical briefs, and posters | Shipped baseline brief |
| [docs/02-sculta-2d-brief.md](./docs/02-sculta-2d-brief.md) | **Stage 2 (Flagship — Phases 2.1–2.4 Systems PASS; Live Panel Quota-Gated):** `Sculta-2D` — headless constraint solver, orthogonal router, auto-labeler, and 5 domain lint packs | Active Stage 2 implementation brief |
| [docs/03-stage3-portfolio-briefs.md](./docs/03-stage3-portfolio-briefs.md) | **Stage 3 (Compounding Suite):** Design briefs for `Sculta-EDA`, `Sculta-Motion`, `Sculta-Viz`, `Sculta-Img`, `Sculta-Audio`, `Sculta-Stage`, plus closed-snapshot data slicing | Portfolio specs for post-Gate 2 expansion |
| [docs/04-benchmark-methodology.md](./docs/04-benchmark-methodology.md) | Reproducible evaluation protocol, anti-gaming independent verifiers, starter task suites (20 + 25 tasks), and Go/Iterate/Kill thresholds | Funding-gate proof harness specification |
| [docs/05-gate1-benchmark-report.md](./docs/05-gate1-benchmark-report.md) | Empirical Gate 1 systems & external-oracle results, 72-run v1.0 live 3-provider baseline (`48/48` blind verdicts), and Stage 1.5.4 provisional closeout addendum | Gate 1 verification report |
| [docs/06-sculta-doc-field-test-plan.md](./docs/06-sculta-doc-field-test-plan.md) | Field-test plan covering the initial three-slide lab update, poster layout check, and remediation cases | Stage 1 field-test record |
| [docs/07-sculta-doc-correctness-review.md](./docs/07-sculta-doc-correctness-review.md) | Historical v0.1.0 correctness review of semantic slide ownership, strict export parity, cache invalidation, sidecar projection, and multi-output preflight (subsequently fixed in `sculta-doc/tests/strict_delivery.rs`) | Stage 1 correctness & delivery contracts |
| [sculta-bench/BATCHED_CERTIFICATION.md](./sculta-bench/BATCHED_CERTIFICATION.md) | Operational runbook for deferred fail-fast batched 72-run Gate 1 `stratified-8` certification (`--tier fast` / `flagship`) | Quota-gated Gate 1 certification runbook |
| [docs/08-viz-tufte-and-web-plan.md](./docs/08-viz-tufte-and-web-plan.md) | Turnover plan for optional Stage 1.6 Tufte polish, suite-wide Tufte lints/`figure_contract`, expanded Stage 3C `Sculta-Viz` (scientific packs + interactive web export), and low-priority Stage 3E `Sculta-Web` | Fresh-agent turnover & sequencing spec |
| [docs/09-methodology-formalism-and-whitepaper-plan.md](./docs/09-methodology-formalism-and-whitepaper-plan.md) | Turnover plan for queryable compiler-tower lowering map, formal language budgets, four-layer quality separation, `63a768f`/`e27dcff` cleanup + `site/` `Sheet 04B`, and research white paper ([docs/10-research-whitepaper.md](./docs/10-research-whitepaper.md)) | Archived execution plan |
| [docs/language-map.json](./docs/language-map.json) | Machine-audited queryable compiler-tower lowering map (`scripts/query_language_map.py`, audited by `make check` / `check-map`) | Formal language-budget & narrow-waist IR registry |
| [docs/10-research-whitepaper.md](./docs/10-research-whitepaper.md) | Research white paper (*Transactional DSL Interfaces for Closed-World Agent Synthesis*): four-verb paradigm extending `wrong-nebula/sculta`, Sub-Turing budgets, four-layer quality separation, Stage 1 empirical evidence, and pre-registered Stage 2–3 hypotheses | AI / PLT / systems researcher draft |
| [docs/11-wasm-browser-target-plan.md](./docs/11-wasm-browser-target-plan.md) | Parked `wasm32-unknown-unknown` target plan (`AssetStore`, `Clock`, `native`/`cli` split, injected fonts) for `Sculta-Doc`, `Sculta-2D`, `Sculta-EDA`, and `Sculta-Viz` | Browser WASM seams (triage at Stage 2 kickoff) |
| [docs/12-sculta-eda-architecture-notes.md](./docs/12-sculta-eda-architecture-notes.md) | Locked single-package, four-stage compiler architecture (`Semantic Netlist IR`, `Placed Board IR`, pluggable routing/pours, `Routed Board IR` DRC + physics-proxy audit) for Stage 3A `Sculta-EDA` | Stage 3A EDA architecture baseline |
| [docs/13-sculta-2d-phase21-spec.md](./docs/13-sculta-2d-phase21-spec.md) | Locked Stage 2, Phase 2.1 implementation spec (`sculta-core` Day-1 WASM + Tufte seams, `Sculta-Pipe` v0.1 LL(1) grammar, `sculta-scene2d`/`sculta-route`/`sculta-2d`, four-layer mapping) | Stage 2 Phase 2.1 spec |
| [docs/14-sculta-2d-phase22-spec.md](./docs/14-sculta-2d-phase22-spec.md) | Locked Stage 2, Phase 2.2 spec (Hanan A\* obstacle-avoiding router, parallel bus bundling, hierarchical Sugiyama seeder, `rstar` multi-slot labeler, `layout()` directive, `FU-008`/`FU-011`) | Stage 2 Phase 2.2 spec |
| [docs/15-sculta-2d-phase23-spec.md](./docs/15-sculta-2d-phase23-spec.md) | Locked Stage 2, Phase 2.3 spec (`arch`/`wire`/`plan`/`cad2d` domain packs, R2010 `AC1024` DXF writer, sandboxed `usvg` `import_proj()` 3D bridge, generalized LL(1) `Sculta-Pipe` v0.2 + 11 pack-scoped lazy topics, `check-handoff` CI gate) | Stage 2 Phase 2.3 spec |
| [docs/16-sculta-2d-phase24-spec.md](./docs/16-sculta-2d-phase24-spec.md) | Locked Stage 2, Phase 2.4 spec (Gate 2 independent `usvg`/`resvg` + `ezdxf` oracles, 25-task comparative suite, `docs/language-map.json` flip + `FU-007` polish, quota-guarded panel driver) | Stage 2 Phase 2.4 spec |
| [docs/17-gate2-benchmark-report.md](./docs/17-gate2-benchmark-report.md) | Empirical Gate 2 systems & external-oracle results (`25/25` SVG, `4/4` DXF, `0%` defects, `6.10 ms` warm `p50`; live multi-provider agent panel `PENDING — Quota-Gated`) | Gate 2 verification report |
| [sculta-bench/GATE2_CERTIFICATION.md](./sculta-bench/GATE2_CERTIFICATION.md) | Operational runbook for deferred Gate 2 live multi-provider agent panel (`smoke-5` / `stratified-10` / `full-25`) | Quota-gated Gate 2 certification runbook |

---

## Stage-Gated Roadmap

| Stage | Target Deliverable | Role | Language Strategy | Timeline | Funding Gate Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Stage 1 / 1.5 + 1.6** *(Provisionally Closed; 1.6 Shipped)* | `sculta-core` + **`Sculta-Doc`** | Greenfield replacement (`python-pptx`, LaTeX, Chrome HTML→PDF) | Wrap pretrained **Typst** + tiny `@sculta/doc` semantic stdlib | 2–4 weeks | **Gate 1 (Provisional v1.5.4):** `20/20` oracle, `5.42 ms` (`165.01×`), `9/9` `smoke-3` Flagship & Fast canaries; full 72-run `stratified-8` deferred to batched runbook |
| **Stage 2** *(Systems PASS · Live Panel Quota-Gated)* | **`Sculta-2D`** (5 domain packs) | Greenfield replacement (raw SVG/TikZ, Mermaid/Graphviz, bloated CAD scripts) | Minimal constraint + routing pipe DSL | 8–12 weeks | **Gate 2 Systems `PASS`:** `25/25` SVG (`0%` defects), `4/4` DXF, `6.10 ms` warm `p50` (`8.52×–23.73×` matched speedups); live multi-provider agent panel `PENDING — Quota-Gated` |
| **Stage 3A** | **`Sculta-EDA`** | Greenfield replacement (raw KiCad S-exprs, GUI EDA scripting) | Symbolic pin/net pipe DSL | 8–12 weeks | **Gate 3A:** 0 ERC/DRC errors, clean KiCad/Gerber output + 3D `sculta` keepout handoff |
| **Stage 3B** | **`Sculta-Motion`** | Greenfield replacement / stage (Manim, Remotion, AE scripts) | Scene-graph + timeline pipe DSL | 8–10 weeks | **Gate 3B:** 0 spatio-temporal overlap/clipping/dwell-time errors, sub-second filmstrip proof |
| **Stage 3C** | **`Sculta-Viz`**, **`Sculta-Img`**, **`Sculta-Audio`** | Greenfield chart engine (static + interactive web) + deterministic image/audio pipeline stages | Vega-Lite + scientific packs (`stat`/`field`/`multi`/`geo`); pipe DSLs for image/DSP graphs | 3–6 weeks each | **Gate 3C:** Dual-gate numerical+visual+interactive chart oracle; zero occlusion/clipping/LUFS/phase errors; verified `figure_contract` / `.sculta-meta.json` handoffs |
| **Stage 3D** | **`Sculta-Stage`** (`cad` & `anatomy` packs) | Greenfield / pipeline stage (manual 3D camera/annotation tuning, Playwright/WebGL authoring loops) | Tier 2: declarative manifest + semantic framing helpers + zero-Rust host YAML/JSON ingest adapter | 6–10 weeks | **Gate 3D:** ≥95% independent WebGL oracle pass rate across 15 CAD + anatomy scenes, >25x faster proof vs headless WebGL, verified zero-Rust adapter + `.sculta-meta.json` handoff |
| **Stage 3E** *(Appendix, Low Priority)* | **`Sculta-Web`** *(optional)* | Thin wrapper for verified closed-world static sites (after Stages 2–3D build shared pieces) | Step 1 Tier 1.5 (HTML/CSS + policy manifest) → Step 2 optional Tier 2 compile-away `<sc-*>` elements | Post-3D | **Stage 3E (2-step):** Step 1 Playwright + `axe-core` parity & `>= 20x` speedup; Step 2 `>= 2x` token/ARIA win without visual regression |

---

## How to Pick Up a Tool for Implementation

1. **Check Current Status & Next Work first:** Read **Current Status & Next Work** above (or in [AGENTS.md](./AGENTS.md)) when choosing or proposing work, then review [docs/00-suite-charter.md](./docs/00-suite-charter.md) for the mandatory 4-tool MCP schema budget (<1,000 tokens/tool), CLI exit codes (`0/1/2/3`), standardized lint envelope, and `.sculta-meta.json` sidecar schema.
2. **Select the target brief:** Open [docs/01-sculta-doc-brief.md](./docs/01-sculta-doc-brief.md) (Stage 1), [docs/02-sculta-2d-brief.md](./docs/02-sculta-2d-brief.md) (Stage 2), or the relevant entry in [docs/03-stage3-portfolio-briefs.md](./docs/03-stage3-portfolio-briefs.md).
3. **Lock scope amputations before coding:** Every brief names what is explicitly excluded (e.g., legacy proprietary round-tripping, artistic retouching). Do not admit excluded scope into v1.
4. **Build the independent benchmark harness in parallel:** Use [docs/04-benchmark-methodology.md](./docs/04-benchmark-methodology.md) so the linter is verified by an external oracle—never self-graded solely by the tool under test.
5. **Preserve cross-tool handoffs:** Ensure outputs emit `.sculta-meta.json` alongside `.pdf`/`.svg`/`.png`/`.wav`/`.step` so downstream tools (`Sculta-Doc`, `Sculta-2D`, `Sculta-Motion`, `Sculta-Stage`, 3D `sculta`) consume bounds, anchors, palette tokens, and timing cues deterministically.

---

## License

Licensed under [AGPL-3.0-only](./LICENSE) across the umbrella repository and every `sculta-variants` module repository.
