# Sculta Variants — Closed-World Agent Synthesis Suite

Extending `sculta`'s closed-world, 4-tool, deterministic-lint architecture to adjacent domains where agents currently waste tokens and turns fighting GUI wrappers, raw coordinates, and visual guesswork.

Each tool in this suite keeps a minimal MCP schema (`eval`, `inspect`, `tx`, `export`), semantic addressing, copy-on-write state rollback, zero-ML deterministic structural linting, and millisecond CPU proof rendering—splitting cleanly into **greenfield replacements** and **deterministic pipeline stages** without crossing into open-world runtime control or purely subjective art.

---

## Documentation Index

| Document | Scope | Audience / Use |
| :--- | :--- | :--- |
| [docs/00-suite-charter.md](./docs/00-suite-charter.md) | Thesis, scope boundaries, 3-tier language strategy, shared `sculta-core` protocol, lint envelope, `.sculta-meta.json` handoff spec, and funding-gate architecture | Read first; canonical contract shared by all tools |
| [docs/01-sculta-doc-brief.md](./docs/01-sculta-doc-brief.md) | **Stage 1 (Quick Win):** `Sculta-Doc` — pure-Rust Typst + Frame-tree structural linter for decks, technical briefs, specs, and posters | Ready to pick up for detailed design & v1 build |
| [docs/02-sculta-2d-brief.md](./docs/02-sculta-2d-brief.md) | **Stage 2 (Flagship):** `Sculta-2D` — headless constraint solver, orthogonal router, auto-labeler, and 5 domain lint packs | Ready for Phase 2 architecture & solver design |
| [docs/03-stage3-portfolio-briefs.md](./docs/03-stage3-portfolio-briefs.md) | **Stage 3 (Compounding Suite):** Design briefs for `Sculta-EDA`, `Sculta-Motion`, `Sculta-Viz`, `Sculta-Img`, `Sculta-Audio`, plus closed-snapshot data slicing | Portfolio specs for post-Gate 2 expansion |
| [docs/04-benchmark-methodology.md](./docs/04-benchmark-methodology.md) | Reproducible evaluation protocol, anti-gaming independent verifiers, starter task suites (20 + 25 tasks), and Go/Iterate/Kill thresholds | Funding-gate proof harness specification |

---

## Stage-Gated Roadmap

| Stage | Target Deliverable | Role | Language Strategy | Timeline | Funding Gate Proof |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Stage 1** | `sculta-core` + **`Sculta-Doc`** | Greenfield replacement (`python-pptx`, LaTeX, Chrome HTML→PDF) | Wrap pretrained **Typst** + tiny `@sculta/doc` semantic stdlib | 2–4 weeks | **Gate 1:** >50x faster compile+proof, 2–3x fewer tokens, ≥95% independent pass rate across 20 doc/deck tasks |
| **Stage 2** | **`Sculta-2D`** (5 domain packs) | Greenfield replacement (raw SVG/TikZ, Mermaid/Graphviz, bloated CAD scripts) | Minimal constraint + routing pipe DSL | 8–12 weeks | **Gate 2:** Near-0% collisions/unconnected ports, ≥3x fewer repair turns, <50 ms render+lint across 25 2D tasks |
| **Stage 3A** | **`Sculta-EDA`** | Greenfield replacement (raw KiCad S-exprs, GUI EDA scripting) | Symbolic pin/net pipe DSL | 8–12 weeks | **Gate 3A:** 0 ERC/DRC errors, clean KiCad/Gerber output + 3D `sculta` keepout handoff |
| **Stage 3B** | **`Sculta-Motion`** | Greenfield replacement / stage (Manim, Remotion, AE scripts) | Scene-graph + timeline pipe DSL | 8–10 weeks | **Gate 3B:** 0 spatio-temporal overlap/clipping/dwell-time errors, sub-second filmstrip proof |
| **Stage 3C** | **`Sculta-Viz`**, **`Sculta-Img`**, **`Sculta-Audio`** | Greenfield chart engine + deterministic image/audio pipeline stages | Wrap Vega-Lite; pipe DSLs for image/DSP graphs | 3–6 weeks each | **Gate 3C:** Zero occlusion/clipping/LUFS/phase errors; verified `.sculta-meta.json` handoffs into `Doc`/`Motion`/3D `sculta` |

---

## How to Pick Up a Tool for Implementation

1. **Read the canonical contract first:** Review [docs/00-suite-charter.md](./docs/00-suite-charter.md) for the mandatory 4-tool MCP schema budget (<1,000 tokens/tool), CLI exit codes (`0/1/2/3`), standardized lint envelope, and `.sculta-meta.json` sidecar schema.
2. **Select the target brief:** Open [docs/01-sculta-doc-brief.md](./docs/01-sculta-doc-brief.md) (Stage 1), [docs/02-sculta-2d-brief.md](./docs/02-sculta-2d-brief.md) (Stage 2), or the relevant entry in [docs/03-stage3-portfolio-briefs.md](./docs/03-stage3-portfolio-briefs.md).
3. **Lock scope amputations before coding:** Every brief names what is explicitly excluded (e.g., legacy proprietary round-tripping, artistic retouching). Do not admit excluded scope into v1.
4. **Build the independent benchmark harness in parallel:** Use [docs/04-benchmark-methodology.md](./docs/04-benchmark-methodology.md) so the linter is verified by an external oracle—never self-graded solely by the tool under test.
5. **Preserve cross-tool handoffs:** Ensure outputs emit `.sculta-meta.json` alongside `.pdf`/`.svg`/`.png`/`.wav`/`.step` so downstream tools (`Sculta-Doc`, `Sculta-Motion`, 3D `sculta`) consume bounds, anchors, palette tokens, and timing cues deterministically.
