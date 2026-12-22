# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Zero-build static HTML/CSS/JS + structured JSON data file (`site/data/status.json` synced from repo docs and benchmark results), deployed via GitHub Pages at `https://sculta-variants.github.io/` (org-root repo `sculta-variants/sculta-variants.github.io` attached as git submodule `site/`).

## Users

- **Jane (primary evaluator & user):** Wants to try tools like `sculta` so her AI agents can create and update non-3D documents (slide decks, technical briefs, posters, and planned diagrams) faster, more accurately, and with higher visual quality.
- **Ailish (software engineer & architect):** Wants to understand how `sculta` was extended beyond 3D — the shared protocol, design tradeoffs, independent verification discipline, and honest roadmap separating built code from notional concepts.
- **AI / Systems Researcher:** Wants formal language budgets, compiler-tower lowering paths, four-layer quality separation, honest Stage 1.0–1.5.4 empirical analysis, and falsifiable Stage 2/3 hypotheses without wading through CLI minutiae.

### 3-Persona Documentation Split

- **Jane** → `README.md` + `site/` (`sculta-variants.github.io`, including `Sheet 04B` Lowering Map)
- **Ailish** → tight Charter (`docs/00-suite-charter.md`) + `docs/language-map.json` + stage briefs (`docs/01`–`03`, `06`–`08`, `11`–`16`) + benchmarks (`docs/04`–`05`, `17`)
- **AI / Systems Researcher** → `docs/10-research-whitepaper.md` (*Transactional DSL Interfaces for Closed-World Agent Synthesis*, cross-provider audited working draft; originally planned in `docs/09-methodology-formalism-and-whitepaper-plan.md`)

## Product Purpose

Public organization hub and living engineering ledger for `sculta-variants`. It explains the closed-world synthesis thesis, tracks what has actually shipped versus what is queued or specified, presents honest empirical performance comparisons against heavyweight baselines (headless Chrome HTML→PDF, `python-pptx`, and Blender 5.3 `bpy`), and gives concrete use-case writeups and example snippets for every module in the suite.

## Positioning

A suite of pure-Rust, closed-world headless artifact synthesis tools sharing one uniform 4-tool MCP protocol (`eval`, `inspect`, `tx`, `export`, `<1,000` schema tokens), atomic copy-on-write strict rollback (`exit 0/1/2/3`), zero-ML deterministic structural linting, millisecond CPU proof rendering, `.sculta-meta.json` cross-tool sidecars, and independent external oracle verification (never self-graded).

## Operating Context

- GitHub organization: `https://github.com/sculta-variants` (`AGPL-3.0-only` across all repositories).
- Umbrella repo attaches independent module repos as submodules: `sculta-core/`, `sculta-doc/`, `sculta-2d/`, `sculta-bench/`, and `site/` (`sculta-variants.github.io`).
- Toolchains live in Nix flake devShells; `make sync-site` regenerates `site/data/status.json` from canonical markdown docs, submodule Git metadata, and `sculta-bench/results/*.json`.

## Capabilities and Constraints

- Zero build step for the published site (native HTML, CSS, ES modules, inline/static SVG, `data/status.json`).
- **Evidence discipline:** Never fabricate future benchmark numbers or hide `ITERATE` verdicts. Clearly label **Built** modules (`sculta-core`, `Sculta-Doc` Stage 1.5.4 + 1.6, `sculta-bench` w/ independent PDF/PPTX/SVG/DXF oracles, and Stage 2 Phases 2.1–2.4 `Sculta-2D` — all 5 packs `figure`/`arch`/`plan`/`cad2d`/`wire`, R2010 `AC1024` DXF, `import_proj()` 3D bridge, Gate 2 Systems Benchmark `PASS`; live multi-provider Gate 2 agent panel `PENDING — Quota-Gated`) versus **Notional (Unbuilt / Unvalidated)** concepts (all 8 Stage 3 modules, including low-priority Appendix B `Sculta-Web`).
- **Real-world proof first:** Lead with end-to-end live agent outcomes (*how fast after you ask, how accurate, what visual quality*) ahead of raw systems micro-benchmarks.
- **Native proof specimens:** Embed verified rendered `Sculta-Doc` and `Sculta-2D` output proofs as flat, hairline-bordered Diazo Blueprint specimen plates with keyboard-accessible lightbox inspection — no glossy mockups or drop shadows.
- **Equal billing + plain-language depth:** Give all 11 variants equal binder slots with unmistakable **Built** / **Active** vs. **Notional** markers (`3 Built (1 active) · 8 Notional`) and a plain-language *How & Why It Works* (or *How We Expect It to Work*) deep dive for each.
- **Plain, sharp writing:** Minimal software jargon; translate insider terms (`CoW`, `Tout`, `RSS`, `Amputations`, `funding gates`) into plain English while keeping exact command and file names (`eval`, `inspect`, `tx`, `export`, `.sculta-meta.json`) intact. Zero AI tells.
- **Verified quickstart:** Provide copyable CLI and MCP setup snippets using only real, verified commands and flags.
- **Figure integrity:** Quantitative charts follow `tufte` principles — aligned zero-based scales for bars, explicit units/denominators/sample sizes, non-color redundant labeling, and accessible HTML table/text equivalents alongside every graphic.
- **Explicit non-goals:** Show each variant's excluded scope beside its use cases (e.g., no legacy `.pptx`/`.dwg`/`.psd` round-tripping, no interactive canvas GUI, no subjective retouching, no diagnostic clinical DICOM).

## Brand Commitments

- Organization name: `sculta-variants` (extending `sculta` by `wrong-nebula/sculta`).
- Licensing: `AGPL-3.0-only` across the umbrella repo, modules, and site.
- Tone: Direct, engineering-grade, transparent about measured ceilings and open gaps.

## Evidence on Hand

- Canonical architecture, portfolio briefs, and plans: `docs/00-suite-charter.md`, `docs/01-sculta-doc-brief.md`, `docs/02-sculta-2d-brief.md`, `docs/03-stage3-portfolio-briefs.md`, `docs/04-benchmark-methodology.md`, `docs/05-gate1-benchmark-report.md`, `docs/06-sculta-doc-field-test-plan.md`, `docs/07-sculta-doc-correctness-review.md`, `docs/08-viz-tufte-and-web-plan.md`, `docs/09-methodology-formalism-and-whitepaper-plan.md`, `docs/10-research-whitepaper.md`, `docs/11-wasm-browser-target-plan.md`, `docs/12-sculta-eda-architecture-notes.md`, `docs/13-sculta-2d-phase21-spec.md`, `docs/14-sculta-2d-phase22-spec.md`, `docs/15-sculta-2d-phase23-spec.md`, `docs/16-sculta-2d-phase24-spec.md`, `docs/17-gate2-benchmark-report.md`, and `docs/language-map.json` (audited by `python3 scripts/query_language_map.py audit-power` for declared metadata/budgets and containment keywords — not runtime host containment; `sculta_pipe_2d` flipped to `"built"`).
- Shipped Stage 1.6 Tufte polish (`sculta-doc @ 1fd1b32`): pure-Typst `@sculta/doc` exact-zero/anti-lie-factor `#bar-chart`, `#dot-interval`, `#sparkline`, `#slopegraph`, `#small-multiples`, and `SCALE_INTEGRITY` guards (`59/59` tests, `<= 595` MCP schema tokens).
- Shipped Stage 2, Phases 2.1–2.4 (`sculta-2d @ 1d05e40`, `sculta-core @ 5d025df`, `sculta-bench @ 00d5a8d`, `site @ acf8a8c`): 3-crate WASM-clean workspace (`sculta-scene2d`, `sculta-route`, `sculta-2d`), generalized Sub-Turing LL(1) `Sculta-Pipe` v0.2 parser (`layout("manual"|"layered")`, `182` raw / `227` full JSON grammar topic lex tokens `< 250`, 11 pack-scoped lazy topics), `kasuari` QuickXplain MUS solver + deterministic dyadic layered seeding, Hanan A\* obstacle-avoiding orthogonal router + parallel bus bundling, `rstar` multi-slot edge-label solver, all 5 domain packs (`figure`, `arch`, `plan`, `cad2d`, `wire`), zero-dep R2010 `AC1024` DXF writer, sandboxed `usvg::roxmltree` `import_proj()` 3D bridge, `515` MCP schema tokens, `339/339` default / `316/316` `--no-default-features` / `9/9` `--release` tests, `WASM_TREE_CLEAN`, automated 6-asset `Sculta-2D -> Sculta-Doc` `check-handoff` CI gate, and `169/169` zero-skip `sculta-bench` tests.
- Measured Gate 2 systems report (`PASS`): `sculta-bench/results/gate2_2d_25_report.json` (`25/25` independent `usvg`/`resvg 0.51.0` SVG oracle with `25/25` `data-*`-stripped parity, `4/4` `ezdxf 1.4.4` R2010 DXF oracle, `25/25` `.sculta-meta.json` sidecars, `0.0%` structural defects, `6.10 ms` warm `p50` / `25.34 ms` `p95` / `15.32 ms` cold `p50`; matched warm speedups `8.52×` raw SVG, `15.05×` D2, `15.37×` Graphviz dot, `23.73×` `python-ezdxf`), surfaced on `site @ acf8a8c` (`Sculta-2D Gate 2 (n = 25)` tab + 8 proof plates + `Sculta-2D` quickstart).
- Measured Gate 1 systems report: `sculta-bench/results/gate1_doc_20_report.json` (`20/20` independent oracle pass, `5.42 ms` warm MCP p50 = `165.01×` faster than Chrome PDF+PNG `894.22 ms`, `595` MCP schema tokens — Stage 1.5.4 provisionally closed binary/fixtures).
- Measured `sculta-doc bench` report: `sculta-bench/results/sculta_doc_bench.json` (`5.00 ms` warm p50, `6.99 ms` warm p95, `20/20` internal 0 errors / 0 warnings, `20/20` Poppler oracle pass).
- Measured Gate 1 v1.0 live 3-provider agent panel (post-Nyquist-fix reparse): `sculta-bench/results/gate1_panel_summary.json` (`72` runs, `48/48` non-author blind verdicts, **`ITERATE`**: `23/24 = 95.83%` Sculta-Doc oracle pass / `0` timeouts / `13,593.6` tok/pass / `$0.7185`/pass vs. `17/24 = 70.83%` Chrome [`16` completed runs; timed-out runs left passing artifacts] / `27,996.8` tok/pass = `2.06×` / `$0.9659`/pass, `1.07×` completed-run mean tokens, and `3.74` vs. `4.39` Chrome blind visual score; `python-pptx` `6/24 = 25.0%` / `59,596.0` tok/pass = `4.38×`).
- Measured Gate 1 v1.5.4 Flagship 27-run `smoke-3` canary: `sculta-bench/results/gate1_panel_v1_5_4_canary_summary.json` (`9/9 = 100.0%` oracle pass / `0` timeouts vs. `6/9 = 66.67%` Chrome and `2/9 = 22.22%` `python-pptx`, `9,594.0` vs. `24,315.5` tok/pass = `2.53×` fewer tokens/pass, `$0.5784` vs. `$1.0595`/pass, `4.24/5` vs. `4.44/5` blind visual, `ITERATE`; `18` Chrome/`python-pptx` runs reused from locked v1.5.1 flagship baselines).
- Measured Gate 1 v1.5.4 Fast 27-run `smoke-3` canary: `sculta-bench/results/gate1_panel_v1_5_4_fast_canary_summary.json` (`9/9 = 100.0%` oracle pass / `0` timeouts vs. `8/9 = 88.89%` Chrome and `2/9 = 22.22%` `python-pptx`, `9,777.4` vs. `20,149.4` tok/pass = `2.06×` fewer tokens/pass, `$0.1866` vs. `$0.2739`/pass, `4.21/5` vs. `4.30/5` blind visual, `ITERATE`; `18` Chrome/`python-pptx` runs reused from locked `v1.5.2` fast baselines).
- Published original `sculta` vs. headless Blender 5.3 (`bpy`) anchor metrics (`github.com/wrong-nebula/sculta`, cited in `docs/00-suite-charter.md`).
- **Absences (do not invent):** Full 72-run Stage 1.5 `stratified-8` Gate 1 certification is deferred behind quota pre-flight (`sculta-bench/BATCHED_CERTIFICATION.md`); live multi-provider Gate 2 agent panel (`smoke-5` / `stratified-10` / `full-25`) is **`PENDING — Quota-Gated`** (`D-012`, `sculta-bench/GATE2_CERTIFICATION.md`); all 8 Stage 3 tools have no code or benchmark measurements yet.

## Product Principles

1. **Real-world evidence before claims:** Lead with end-to-end agent reliability, cost, and quality, showing baseline identity, sample size, denominator, and honest Go/Iterate status on every chart and KPI.
2. **Built vs. Notional clarity:** Give all 11 variants equal architectural visibility while marking every unbuilt, unvalidated concept unmistakably so readers never confuse briefs with shipped code.
3. **Plain engineering prose:** Write for Jane (trying the tool), Ailish (studying the extension), and AI / systems researchers (evaluating formal methodology and evidence) with crisp, jargon-light sentences and honest explanations of how and why each design works.
4. **Single-source living data:** Progress ledgers, commit SHAs, proof metadata, and benchmark figures regenerate via `make sync-site` from canonical JSON and Git metadata.

## Accessibility & Inclusion

- WCAG 2.1 AA contrast (`>= 4.5:1` body text, `>= 3.0:1` large text/UI controls).
- Keyboard-accessible stage filters, variant detail drawers/selectors, and tabs with visible focus states.
- Respect `prefers-reduced-motion` on all transitions and SVG/CSS reveals.
- Semantic `<title>`, `<desc>`, `role="img"`, and HTML data-table equivalents for every quantitative figure.
