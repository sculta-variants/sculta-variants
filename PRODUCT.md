# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Zero-build static HTML/CSS/JS + structured JSON data file (`site/data/status.json` synced from repo docs and benchmark results), deployed via GitHub Pages at `https://sculta-variants.github.io/` (org-root repo `sculta-variants/sculta-variants.github.io` attached as git submodule `site/`).

## Users

- **Primary:** Open-source AI and agent engineers evaluating `sculta-*` headless synthesis tools, deterministic linters, MCP token budgets, and independent benchmark evidence.
- **Secondary:** Contributors, maintainers, and collaborators tracking stage-gated progress, shipped modules, and open milestones across the `sculta-variants` organization.

## Product Purpose

Public organization hub and living engineering ledger for `sculta-variants`. It explains the closed-world synthesis thesis, tracks what has actually shipped versus what is queued or specified, presents honest empirical performance comparisons against heavyweight baselines (headless Chrome HTML→PDF, `python-pptx`, and Blender 5.3 `bpy`), and gives concrete use-case writeups and example snippets for every module in the suite.

## Positioning

A suite of pure-Rust, closed-world headless artifact synthesis tools sharing one uniform 4-tool MCP protocol (`eval`, `inspect`, `tx`, `export`, `<1,000` schema tokens), atomic copy-on-write strict rollback (`exit 0/1/2/3`), zero-ML deterministic structural linting, millisecond CPU proof rendering, `.sculta-meta.json` cross-tool sidecars, and independent external oracle verification (never self-graded).

## Operating Context

- GitHub organization: `https://github.com/sculta-variants` (`AGPL-3.0-only` across all repositories).
- Umbrella repo attaches independent module repos as submodules: `sculta-core/`, `sculta-doc/`, `sculta-bench/`, and `site/` (`sculta-variants.github.io`).
- Toolchains live in Nix flake devShells; `make sync-site` regenerates `site/data/status.json` from canonical markdown docs, submodule Git metadata, and `sculta-bench/results/*.json`.

## Capabilities and Constraints

- Zero build step for the published site (native HTML, CSS, ES modules, inline/static SVG, `data/status.json`).
- **Evidence discipline:** Never fabricate future benchmark numbers or hide `ITERATE` verdicts. Clearly separate shipped Stage 0–1.5 modules from queued Stage 2 (`Sculta-2D`) and specified Stage 3 (`Sculta-EDA`, `Sculta-Motion`, `Sculta-Viz`, `Sculta-Img`, `Sculta-Audio`, `Sculta-Stage`, `sculta-slice`).
- **Figure integrity:** Quantitative charts follow `tufte` principles — aligned zero-based scales for bars, explicit units/denominators/sample sizes, non-color redundant labeling, and accessible HTML table/text equivalents alongside every graphic.
- **Explicit amputations:** Show each variant's excluded scope beside its use cases (e.g., no legacy `.pptx`/`.dwg`/`.psd` round-tripping, no interactive canvas GUI, no subjective retouching, no diagnostic clinical DICOM).

## Brand Commitments

- Organization name: `sculta-variants` (extending `sculta` by `wrong-nebula/sculta`).
- Licensing: `AGPL-3.0-only` across the umbrella repo, modules, and site.
- Tone: Direct, engineering-grade, transparent about measured ceilings and open gaps.

## Evidence on Hand

- Canonical architecture & portfolio briefs: `docs/00-suite-charter.md`, `docs/01-sculta-doc-brief.md`, `docs/02-sculta-2d-brief.md`, `docs/03-stage3-portfolio-briefs.md`, `docs/04-benchmark-methodology.md`, `docs/05-gate1-benchmark-report.md`, `docs/06-sculta-doc-field-test-plan.md`, `docs/07-sculta-doc-correctness-review.md`.
- Measured Gate 1 systems report: `sculta-bench/results/gate1_doc_20_report.json` (`20/20` independent oracle pass, `4.75 ms` warm MCP p50 = `200.31×` faster than Chrome PDF+PNG, `595` MCP schema tokens — Stage 1.5 binary/fixtures).
- Measured `sculta-doc bench` report: `sculta-bench/results/sculta_doc_bench.json` (`3.95 ms` warm p50, `20/20` internal 0 errors / 0 warnings, `20/20` Poppler oracle pass).
- Measured Gate 1 v1.0 live 3-provider agent panel: `sculta-bench/results/gate1_panel_summary.json` (`72` runs, `48/48` non-author blind verdicts, **`ITERATE`**: `95.83%` oracle pass / `0` timeouts / `2.33×–4.38×` fewer tokens per passing artifact, vs. `1.07×` raw completed-run tokens and `3.74` vs `4.39` Chrome blind visual score).
- Published original `sculta` vs. headless Blender 5.3 (`bpy`) anchor metrics (`github.com/wrong-nebula/sculta`, cited in `docs/00-suite-charter.md`).
- **Absences (do not invent):** Stage 1.5 `smoke-3` canary and full `stratified-8` re-benchmark summaries are still running/pending; Stage 2 and Stage 3 tools have no code or benchmark measurements yet.

## Product Principles

1. **Evidence before claims:** Every benchmark chart and KPI displays baseline identity, sample size, denominator, and honest Go/Iterate status.
2. **Single-source living data:** Progress ledgers, commit SHAs, and benchmark figures regenerate via `make sync-site` from canonical JSON and Git metadata.
3. **Honest scope boundaries:** Document what each tool refuses to build alongside what it accelerates.
4. **Protocol consistency:** Visually reinforce the shared 4-tool MCP loop, exit codes, and `.sculta-meta.json` handoff graph across all variants.

## Accessibility & Inclusion

- WCAG 2.1 AA contrast (`>= 4.5:1` body text, `>= 3.0:1` large text/UI controls).
- Keyboard-accessible stage filters, variant detail drawers/selectors, and tabs with visible focus states.
- Respect `prefers-reduced-motion` on all transitions and SVG/CSS reveals.
- Semantic `<title>`, `<desc>`, `role="img"`, and HTML data-table equivalents for every quantitative figure.
