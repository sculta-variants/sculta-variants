# `sculta-variants` Umbrella Repository Instructions

Closed-world agent synthesis suite extending `sculta`'s 4-tool, copy-on-write, zero-ML deterministic-lint architecture across independent module repositories under [`sculta-variants`](https://github.com/sculta-variants) (`AGPL-3.0-only`). Detailed shipped metrics and the 21-doc index live in [docs/AGENT_REFERENCE.md](./docs/AGENT_REFERENCE.md).

## Ordered Next-Work Queue *(pick from top unless asked otherwise)*

1. **Stage 2 — `Sculta-2D` Phase 2.4 Live Agent Panel (deferred, quota-gated):** Gate 2 Oracles + 25-Task Systems Benchmark **`PASS`** (`0%` defects, **`8.10 ms`** pooled warm `p50`, **`14.10 ms`** max single-task `blueprint` `p50`, **`d2 16/16`**, **`dot 12/12`**, **`raw-svg 25/25`**, **`DXF 4/4`**, **`ezdxf 4/4`**; [`docs/17-gate2-benchmark-report.md`](./docs/17-gate2-benchmark-report.md), [`docs/16-sculta-2d-phase24-spec.md`](./docs/16-sculta-2d-phase24-spec.md)). Live multi-provider agent panel (`smoke-5` / `stratified-10` / `full-25`) is **`PENDING — Quota-Gated`** until all 3 native providers are `GREEN` ([`sculta-bench/GATE2_CERTIFICATION.md`](./sculta-bench/GATE2_CERTIFICATION.md)).
2. **Stage 1.7.2 Cover-Band & Gate 1 Rubric Fairness Follow-Up (from 72-run `v1.7.1` `ITERATE`):** Stage 1.7.1 shipped (`87/87` tests, `3,352` B `recipes`, Opus 5.6 `PASS`) with full 72-run `v1.7.1` `stratified-8` certification (`48/48` blind judgements, `0` errors; reusing 48 locked `v1.6.2` baselines): **`24/24` `100%` oracle pass**, **`2.69×`** vs `chrome-html` / **`6.51×`** vs `python-pptx` tokens/pass, **`121.0×`** warm speedup (`7.59 ms` `p50`), **`4.29/5`** vs `4.39/5` `chrome-html` blind visual (`ITERATE`; Briefs `+0.24`, Data Decks `+0.05`, `poster_01` Claude `+0.60`; [`docs/05-gate1-benchmark-report.md`](./docs/05-gate1-benchmark-report.md)). Remaining `-0.10` gap centers on Slide 1's mid-band cover spacing (`v(0.62fr)`) and oracle-failing Chrome renders earning `4.01/5` visual credit (`8/24` failed/timed-out runs).
3. **Methodology Formalism & White Paper (WS1–WS4 shipped, draft ready for review):** [`docs/10-research-whitepaper.md`](./docs/10-research-whitepaper.md) (ready to fold in the completed 72-run Gate 1 `v1.6.2` & `v1.7.1` numbers).
4. **Stage 3 Compounding Suite (queued behind Gate 2 live panel):** `3A Sculta-EDA`, `3B Sculta-Motion`, `3C Sculta-Viz`, `3D Sculta-Stage`, `Sculta-Img`, `Sculta-Audio` ([`docs/03-stage3-portfolio-briefs.md`](./docs/03-stage3-portfolio-briefs.md), [`docs/08-viz-tufte-and-web-plan.md`](./docs/08-viz-tufte-and-web-plan.md)).
5. **Stage 3E — `Sculta-Web` (low priority / parked behind 3D):** [`docs/08-viz-tufte-and-web-plan.md`](./docs/08-viz-tufte-and-web-plan.md) §4.

*Maintenance invariant:* Update `Ordered Next-Work Queue` here and `README.md` whenever a milestone closes or priorities change.

## Non-Negotiable Suite Invariants

- **4-Tool MCP Budget:** Every tool exposes only `eval`, `inspect`, `tx`, and `export` with `<1,000` total schema tokens per tool (`<= 950` for `sculta-doc`). Disclose grammar/topic reference lazily via `inspect(topic=...)`.
- **Sub-Turing DSL Budget & Four-Layer Quality Split:** Custom Tier 3 DSLs must stay unambiguous CFG + separate static semantic pass + `total_bounded` (zero branching on solved coordinates); wrapped Type 0 hosts require sandbox/root-jail, fuel cap, and post-eval concrete IR linting (`python3 scripts/query_language_map.py audit-power` under `make check`). Separate Layer 1 hard invariants (exit `3` rollback) from Layer 2 warnings, Layer 3 craft defaults, and Layer 4 blind rubrics.
- **Exit Codes & CoW Guard:** `0` = success, `1` = eval/syntax/kernel failure, `2` = CLI/I/O error, `3` = strict lint failure. When `strict=true` (default), exit `1` and `3` roll back atomically.
- **Silent-When-Clean Envelope & Sidecars:** Clean runs emit the minimal envelope; violations use canonical `DiagnosticCode` strings. Exports write `<artifact>.sculta-meta.json` (`schema_version: "1.0"`).
- **Strict Scope & No Self-Grading:** Exclude out-of-scope legacy formats (`.pptx`/`.dwg`/`.psd` round-tripping, interactive GUI canvases). Gate benchmarks must use independent external oracles in `sculta-bench/`.
- **Independent Module Boundary:** Keep this umbrella repo free of a root `Cargo.toml` workspace; each `sculta-*` module is a Git submodule. Use [`.cargo/local-patch.toml`](./.cargo/local-patch.toml) (`make check-local`) for cross-submodule dev.

## Submodule Map & Docs

- `sculta-core/` — Shared protocol workspace (`sculta-tx`, `sculta-lint`, `sculta-meta`, `sculta-proof`, `sculta-mcp`; `37/37` tests)
- `sculta-doc/` — Stage 1 / 1.5.4 + 1.6.2 + 1.7.1 Typst host, `@sculta/doc:0.1.0` stdlib, CLI, MCP (`87/87` tests, `595` tok; 72-run Gate 1 `v1.7.1` `stratified-8`: `24/24` `100%` oracle pass, `2.69×`/`6.51×` tok/pass, `4.29/5` vs `4.39/5` blind)
- `sculta-2d/` — Stage 2 Phases 2.1–2.4 (`Sculta-Pipe` v0.2, solver, router, 5 packs, DXF writer, optimized blueprint proofs, compact `inspect`, CLI, MCP; `418/395` tests)
- `sculta-bench/` — External oracles (`pdf_oracle.py`, `pptx_oracle.py`, `svg_oracle.py`, `dxf_oracle.py`), Gate 1–2 suites (`BATCHED_CERTIFICATION.md`, `GATE2_CERTIFICATION.md`), `238/238` zero-skip tests
- `site/` — Public GitHub Pages org hub (`make sync-site`)
- Start from [`docs/00-suite-charter.md`](./docs/00-suite-charter.md) and [`docs/AGENT_REFERENCE.md`](./docs/AGENT_REFERENCE.md) for full shipped status and doc index.

## Environment, Verification & Git

```bash
direnv allow                                # interactive shells
nix develop --command make check            # required gate across submodules
```
- All repos are `AGPL-3.0-only`. Use Conventional Commits (`docs:`, `feat:`, `fix:`, `chore:`, `bench:`, `ci:`).
- Commits are signed (`commit.gpgsign = true`, `format.signoff = true`); never bypass signing. Keep `sculta-bench/runs/` and `sculta-bench/results/` untracked.
