# Sculta Variants — Closed-World Agent Synthesis Suite

Extending `sculta`'s closed-world, 4-tool, deterministic-lint architecture to adjacent domains where agents currently waste tokens and turns fighting GUI wrappers, raw coordinates, and visual guesswork.

Each tool in this suite keeps a minimal MCP schema (`eval`, `inspect`, `tx`, `export`), semantic addressing, copy-on-write state rollback, zero-ML deterministic structural linting, and millisecond CPU proof rendering—splitting cleanly into **greenfield replacements** and **deterministic pipeline stages** without crossing into open-world runtime control or purely subjective art.

---

## Organization & Independent Module Repositories (`sculta-variants`)

Each major variant and shared layer lives as an independent repository under [`github.com/sculta-variants`](https://github.com/sculta-variants), licensed under **AGPL-3.0-only**, and tracked here as a Git submodule:

| Module / Repo | Submodule Path | Status | Scope |
| :--- | :--- | :--- | :--- |
| [`sculta-variants/sculta-variants`](https://github.com/sculta-variants/sculta-variants) | `.` *(umbrella)* | Active | Suite charter, stage briefs, `.cargo/local-patch.toml` (`make check-local`), and module submodules |
| [`sculta-variants/sculta-core`](https://github.com/sculta-variants/sculta-core) | [`sculta-core/`](./sculta-core) | Stage 1 Week 3 | Shared Rust protocol crates (`sculta-tx`, `sculta-lint`, `sculta-meta`, `sculta-proof`, `sculta-mcp`, `sculta-core`) |
| [`sculta-variants/sculta-doc`](https://github.com/sculta-variants/sculta-doc) | [`sculta-doc/`](./sculta-doc) | Stage 1 Week 4 | Pure-Rust Typst (`0.15.1`) host, bundled OFL fonts, `@sculta/doc:0.1.0` stdlib, Frame-tree walker + 7 deterministic lints, version lockfile, CLI `--root`/MCP (`591` tok), `bench` runner & PDF/SVG/PNG/grid export |
| [`sculta-variants/sculta-bench`](https://github.com/sculta-variants/sculta-bench) | [`sculta-bench/`](./sculta-bench) | Stage 1 Week 4 | Independent external oracles (`pdf_oracle.py` w/ pixel contrast, `pptx_oracle.py`), 20-task Gate 1 suite & fixtures (`gate1_doc_20.json`), and comparative runners (`gate1_bench.py`, `gate1_agent_panel.py`) |
| `sculta-variants/sculta-2d` | — | Stage 2 (Planned) | Constraint solver, obstacle-avoiding orthogonal router, auto-labeler, 5 domain packs (`figure`, `arch`, `plan`, `cad2d`, `wire`); extracts reusable `sculta-scene2d` (2D Semantic Scene IR) & `sculta-route` crates for Stage 3 |
| `sculta-variants/sculta-eda` | — | Stage 3A (Planned) | Symbolic pin/net EDA schematic & PCB synthesis + `kicad-cli` oracle |
| `sculta-variants/sculta-motion` | — | Stage 3B (Planned) | Scene-graph + timeline motion graphics with spatio-temporal lints |
| `sculta-variants/sculta-viz` | — | Stage 3C (Planned) | Linted Vega-Lite chart & map synthesis |
| `sculta-variants/sculta-img` | — | Stage 3C (Planned) | Deterministic image, mockup, and PBR texture pipelines |
| `sculta-variants/sculta-audio` | — | Stage 3C (Planned) | Headless DSP, narration mastering, LUFS/phase lints, and beat cue handoffs |
| `sculta-variants/sculta-stage` | — | Stage 3D (Planned) | Headless 3D scene staging, semantic camera solver, occlusion/label/marker lints, domain packs (`cad`, `anatomy`) & zero-Rust JSON ingest adapter protocol |
| `sculta-variants/sculta-slice` | — | Appendix (Planned) | Read-only DuckDB/SQLite frozen-snapshot data slicer |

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
| [docs/01-sculta-doc-brief.md](./docs/01-sculta-doc-brief.md) | **Stage 1 (Quick Win):** `Sculta-Doc` — pure-Rust Typst + Frame-tree structural linter for decks, technical briefs, and posters | Active implementation brief |
| [docs/02-sculta-2d-brief.md](./docs/02-sculta-2d-brief.md) | **Stage 2 (Flagship):** `Sculta-2D` — headless constraint solver, orthogonal router, auto-labeler, and 5 domain lint packs | Phase 2 architecture & solver spec |
| [docs/03-stage3-portfolio-briefs.md](./docs/03-stage3-portfolio-briefs.md) | **Stage 3 (Compounding Suite):** Design briefs for `Sculta-EDA`, `Sculta-Motion`, `Sculta-Viz`, `Sculta-Img`, `Sculta-Audio`, `Sculta-Stage`, plus closed-snapshot data slicing | Portfolio specs for post-Gate 2 expansion |
| [docs/04-benchmark-methodology.md](./docs/04-benchmark-methodology.md) | Reproducible evaluation protocol, anti-gaming independent verifiers, starter task suites (20 + 25 tasks), and Go/Iterate/Kill thresholds | Funding-gate proof harness specification |
| [docs/05-gate1-benchmark-report.md](./docs/05-gate1-benchmark-report.md) | Stage 1 Week 4 empirical Gate 1 systems & external-oracle results (`Sculta-Doc` vs. Chrome HTML→PDF & `python-pptx`) and pending LLM panel scope | Gate 1 verification report |

---

## Stage-Gated Roadmap

| Stage | Target Deliverable | Role | Language Strategy | Timeline | Funding Gate Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Stage 1** | `sculta-core` + **`Sculta-Doc`** | Greenfield replacement (`python-pptx`, LaTeX, Chrome HTML→PDF) | Wrap pretrained **Typst** + tiny `@sculta/doc` semantic stdlib | 2–4 weeks | **Gate 1:** >50x faster compile+proof, 2–3x fewer tokens, ≥95% independent pass rate across 20 doc/deck tasks |
| **Stage 2** | **`Sculta-2D`** (5 domain packs) | Greenfield replacement (raw SVG/TikZ, Mermaid/Graphviz, bloated CAD scripts) | Minimal constraint + routing pipe DSL | 8–12 weeks | **Gate 2:** Near-0% collisions/unconnected ports, ≥3x fewer repair turns, <50 ms render+lint across 25 2D tasks |
| **Stage 3A** | **`Sculta-EDA`** | Greenfield replacement (raw KiCad S-exprs, GUI EDA scripting) | Symbolic pin/net pipe DSL | 8–12 weeks | **Gate 3A:** 0 ERC/DRC errors, clean KiCad/Gerber output + 3D `sculta` keepout handoff |
| **Stage 3B** | **`Sculta-Motion`** | Greenfield replacement / stage (Manim, Remotion, AE scripts) | Scene-graph + timeline pipe DSL | 8–10 weeks | **Gate 3B:** 0 spatio-temporal overlap/clipping/dwell-time errors, sub-second filmstrip proof |
| **Stage 3C** | **`Sculta-Viz`**, **`Sculta-Img`**, **`Sculta-Audio`** | Greenfield chart engine + deterministic image/audio pipeline stages | Wrap Vega-Lite; pipe DSLs for image/DSP graphs | 3–6 weeks each | **Gate 3C:** Zero occlusion/clipping/LUFS/phase errors; verified `.sculta-meta.json` handoffs into `Doc`/`Motion`/3D `sculta` |
| **Stage 3D** | **`Sculta-Stage`** (`cad` & `anatomy` packs) | Greenfield / pipeline stage (manual 3D camera/annotation tuning, Playwright/WebGL authoring loops) | Tier 2: declarative manifest + semantic framing helpers + zero-Rust host YAML/JSON ingest adapter | 6–10 weeks | **Gate 3D:** ≥95% independent WebGL oracle pass rate across 15 CAD + anatomy scenes, >25x faster proof vs headless WebGL, verified zero-Rust adapter + `.sculta-meta.json` handoff |

---

## How to Pick Up a Tool for Implementation

1. **Read the canonical contract first:** Review [docs/00-suite-charter.md](./docs/00-suite-charter.md) for the mandatory 4-tool MCP schema budget (<1,000 tokens/tool), CLI exit codes (`0/1/2/3`), standardized lint envelope, and `.sculta-meta.json` sidecar schema.
2. **Select the target brief:** Open [docs/01-sculta-doc-brief.md](./docs/01-sculta-doc-brief.md) (Stage 1), [docs/02-sculta-2d-brief.md](./docs/02-sculta-2d-brief.md) (Stage 2), or the relevant entry in [docs/03-stage3-portfolio-briefs.md](./docs/03-stage3-portfolio-briefs.md).
3. **Lock scope amputations before coding:** Every brief names what is explicitly excluded (e.g., legacy proprietary round-tripping, artistic retouching). Do not admit excluded scope into v1.
4. **Build the independent benchmark harness in parallel:** Use [docs/04-benchmark-methodology.md](./docs/04-benchmark-methodology.md) so the linter is verified by an external oracle—never self-graded solely by the tool under test.
5. **Preserve cross-tool handoffs:** Ensure outputs emit `.sculta-meta.json` alongside `.pdf`/`.svg`/`.png`/`.wav`/`.step` so downstream tools (`Sculta-Doc`, `Sculta-2D`, `Sculta-Motion`, `Sculta-Stage`, 3D `sculta`) consume bounds, anchors, palette tokens, and timing cues deterministically.

---

## License

Licensed under [AGPL-3.0-only](./LICENSE) across the umbrella repository and every `sculta-variants` module repository.
