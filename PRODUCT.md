# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Zero-build static HTML/CSS/JS + structured JSON data file (`site/data/status.json` synced from repo docs and benchmark results), deployed via GitHub Pages at `https://sculta-variants.github.io/` (org-root repo `sculta-variants/sculta-variants.github.io` attached as git submodule `site/`).

## Users

- **Jane (primary evaluator & user):** Wants to try tools like `sculta` so her AI agents can create and update non-3D documents (slide decks, technical briefs, posters, and planned diagrams) faster, more accurately, and with higher visual quality.
- **Ailish (software engineer & architect):** Wants to understand how `sculta` was extended beyond 3D — the shared protocol, design tradeoffs, independent verification discipline, and honest roadmap separating built code from notional concepts.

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
- **Evidence discipline:** Never fabricate future benchmark numbers or hide `ITERATE` verdicts. Clearly label **Built** modules (`sculta-core`, `Sculta-Doc`, `sculta-bench`) versus **Notional (Unbuilt / Unvalidated)** concepts (Stage 2 `Sculta-2D` and all 7 Stage 3 modules).
- **Real-world proof first:** Lead with end-to-end live agent outcomes (*how fast after you ask, how accurate, what visual quality*) ahead of raw systems micro-benchmarks.
- **Native proof specimens:** Embed verified rendered `Sculta-Doc` output proofs as flat, hairline-bordered Diazo Blueprint specimen plates with keyboard-accessible lightbox inspection — no glossy mockups or drop shadows.
- **Equal billing + plain-language depth:** Give all 10 variants equal binder slots with unmistakable **Built** vs. **Notional** markers and a plain-language *How & Why It Works* (or *How We Expect It to Work*) deep dive for each.
- **Plain, sharp writing:** Minimal software jargon; translate insider terms (`CoW`, `Tout`, `RSS`, `Amputations`, `funding gates`) into plain English while keeping exact command and file names (`eval`, `inspect`, `tx`, `export`, `.sculta-meta.json`) intact. Zero AI tells.
- **Verified quickstart:** Provide copyable CLI and MCP setup snippets using only real, verified commands and flags.
- **Figure integrity:** Quantitative charts follow `tufte` principles — aligned zero-based scales for bars, explicit units/denominators/sample sizes, non-color redundant labeling, and accessible HTML table/text equivalents alongside every graphic.
- **Explicit non-goals:** Show each variant's excluded scope beside its use cases (e.g., no legacy `.pptx`/`.dwg`/`.psd` round-tripping, no interactive canvas GUI, no subjective retouching, no diagnostic clinical DICOM).

## Brand Commitments

- Organization name: `sculta-variants` (extending `sculta` by `wrong-nebula/sculta`).
- Licensing: `AGPL-3.0-only` across the umbrella repo, modules, and site.
- Tone: Direct, engineering-grade, transparent about measured ceilings and open gaps.

## Evidence on Hand

- Canonical architecture & portfolio briefs: `docs/00-suite-charter.md`, `docs/01-sculta-doc-brief.md`, `docs/02-sculta-2d-brief.md`, `docs/03-stage3-portfolio-briefs.md`, `docs/04-benchmark-methodology.md`, `docs/05-gate1-benchmark-report.md`, `docs/06-sculta-doc-field-test-plan.md`, `docs/07-sculta-doc-correctness-review.md`.
- Measured Gate 1 systems report: `sculta-bench/results/gate1_doc_20_report.json` (`20/20` independent oracle pass, `4.47 ms` warm MCP p50 = `206.95×` faster than Chrome PDF+PNG `925.54 ms`, `595` MCP schema tokens — Stage 1.5.1 binary/fixtures).
- Measured `sculta-doc bench` report: `sculta-bench/results/sculta_doc_bench.json` (`4.05 ms` warm p50, `20/20` internal 0 errors / 0 warnings, `20/20` Poppler oracle pass).
- Measured Gate 1 v1.0 live 3-provider agent panel: `sculta-bench/results/gate1_panel_summary.json` (`72` runs, `48/48` non-author blind verdicts, **`ITERATE`**: `95.83%` oracle pass / `0` timeouts / `2.33×–4.38×` fewer tokens per passing artifact, vs. `1.07×` raw completed-run tokens and `3.74` vs `4.39` Chrome blind visual score).
- Measured Gate 1 v1.5.0 27-run canary (published on the site): `sculta-bench/results/gate1_panel_v1_5_canary_summary.json` (`9/9` = `100%` oracle pass vs `4/9` Chrome and `3/9` python-pptx, `3.56×` fewer tokens per valid doc vs Chrome, `4.15/5` blind visual vs `4.36/5` Chrome, `ITERATE`).
- Published original `sculta` vs. headless Blender 5.3 (`bpy`) anchor metrics (`github.com/wrong-nebula/sculta`, cited in `docs/00-suite-charter.md`).
- **Absences (do not invent):** Stage 1.5.1 27-run canary and full 72-run Stage 1.5 re-benchmark summaries are still running/pending; Stage 2 and Stage 3 tools have no code or benchmark measurements yet.

## Product Principles

1. **Real-world evidence before claims:** Lead with end-to-end agent reliability, cost, and quality, showing baseline identity, sample size, denominator, and honest Go/Iterate status on every chart and KPI.
2. **Built vs. Notional clarity:** Give all 10 variants equal architectural visibility while marking every unbuilt, unvalidated concept unmistakably so readers never confuse briefs with shipped code.
3. **Plain engineering prose:** Write for both Jane (trying the tool) and Ailish (studying the extension) with crisp, jargon-light sentences and honest explanations of how and why each design works.
4. **Single-source living data:** Progress ledgers, commit SHAs, proof metadata, and benchmark figures regenerate via `make sync-site` from canonical JSON and Git metadata.

## Accessibility & Inclusion

- WCAG 2.1 AA contrast (`>= 4.5:1` body text, `>= 3.0:1` large text/UI controls).
- Keyboard-accessible stage filters, variant detail drawers/selectors, and tabs with visible focus states.
- Respect `prefers-reduced-motion` on all transitions and SVG/CSS reveals.
- Semantic `<title>`, `<desc>`, `role="img"`, and HTML data-table equivalents for every quantitative figure.
