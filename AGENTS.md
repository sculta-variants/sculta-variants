# `sculta-variants` Umbrella Repository Instructions

Closed-world agent synthesis suite extending `sculta`'s 4-tool, copy-on-write, zero-ML deterministic-lint architecture across independent module repositories under [`sculta-variants`](https://github.com/sculta-variants) (`AGPL-3.0-only`). Detailed shipped metrics and the 21-doc index live in [docs/AGENT_REFERENCE.md](./docs/AGENT_REFERENCE.md).

## ONE-TIME PRE-WORK GATE: Structural Audit & Ratchet Setup *(remove this section once complete)*

> **Before proceeding with new feature work** (unless the user explicitly asks to skip/defer this gate for an urgent task), run this one-time structural audit and guardrail setup covering `sculta-2d/` and `sculta-bench/`:
>
> 1. **Read-only structural audit (`docs/plans/structural-audit.md`):** Consult `~/.agents/knowledge/skills/vendor/community/codebase-design/SKILL.md` and produce a concise architecture map ranking hotspots by `LOC × churn`, separating:
>    - **Pass A (mechanical / zero-semantics):** Extracting giant inline `#[cfg(test)]` blocks out of production files (`sculta-2d`: `crates/sculta-scene2d/src/lib.rs` 5.5kL / 99% tests, `crates/sculta-route/src/hanan.rs` 5.3kL / 81% tests, `crates/sculta-2d/src/solver.rs` 7.3kL / 50% tests, `crates/sculta-2d/src/cad2d.rs` 8.3kL / 33% tests) and splitting/deduplicating oversized test/fixture files (`sculta-bench`: `fixtures/gate2/build_fixtures.py` 3.8kL, `tests/test_gate2_panel_driver.py` 3.6kL, `tests/test_svg_oracle.py` 3.0kL).
>    - **Pass B (production seams, 1 hotspot per slice):** Proposed deep-module splits for high-churn production monoliths (`sculta-2d`: `cad2d.rs` 5.6kL prod, `plan.rs` 4.6kL prod, `sema.rs` 3.7kL prod, `solver.rs` 3.7kL prod, `session.rs` 3.1kL; `sculta-bench`: `oracles/svg_oracle.py` 8.1kL, `runners/gate2_agent_panel.py` 5.1kL).
>    - **Test consolidation / deletion:** Flag overfitted (internal-pinned) or redundant tests to merge or delete.
> 2. **Zero-Day-1-error size ratchet:** Add a lightweight ratchet baseline (e.g., `.size-ratchet.json` + check wired into `make check` / submodule CI) enforcing `new files <= 800 LOC` and `existing allowlisted files cannot grow past recorded LOC` (ratcheting down automatically as files shrink).
> 3. **Confirm scope & execute cleanly:** Present the audit map and proposed Pass A / Pass B slices to the user for go-ahead (never mix structural refactors with feature work).
> 4. **Self-removal (mandatory):** Once the audit map and ratchet baseline are committed to `main` (and any approved one-time cleanup passes are finished or scheduled as follow-ups), **delete this entire `## ONE-TIME PRE-WORK GATE` section** from `AGENTS.md` in the completion commit.

## Ordered Next-Work Queue *(pick from top unless asked otherwise)*

1. **Scoring Methodology & Efficiency Audit (Gate 1 & Gate 2):** First priority next — take stock of oracle checks, blind rubric / scoring formulas (incl. `v2` oracle-gated scoring), error modes, and token/runtime inefficiencies across Gate 1 & Gate 2 before running any further live panels (`FU-023`). *(Stage 1 & Stage 1.5 are **CLOSED — Gate 1 `GO`** under `v2` oracle-gated scoring: `4.29/5` vs `3.06/5` Chrome / `0.82/5` PPTX; raw `4.29` vs `4.39` / `3.16`; [`docs/04-benchmark-methodology.md`](./docs/04-benchmark-methodology.md) §5, [`docs/05-gate1-benchmark-report.md`](./docs/05-gate1-benchmark-report.md) §8.)*
2. **Stage 2 — `Sculta-2D` Phase 2.4 Live Agent Panel (deferred, gated behind #1 & `antigravity` quota reset):** Gate 2 Oracles + 25-Task Systems Benchmark **`PASS`** (`0%` defects, **`8.10 ms`** pooled warm `p50`, **`14.10 ms`** max single-task `blueprint` `p50`, **`d2 16/16`**, **`dot 12/12`**, **`raw-svg 25/25`**, **`DXF 4/4`**, **`ezdxf 4/4`**; [`docs/17-gate2-benchmark-report.md`](./docs/17-gate2-benchmark-report.md), [`docs/16-sculta-2d-phase24-spec.md`](./docs/16-sculta-2d-phase24-spec.md)). Live multi-provider agent panel (`smoke-5` / `stratified-10` / `full-25`) is **`PENDING — Quota-Gated`** until #1 completes and all 3 native providers are `GREEN` ([`sculta-bench/GATE2_CERTIFICATION.md`](./sculta-bench/GATE2_CERTIFICATION.md)).
3. **Methodology Formalism & White Paper (WS1–WS4 shipped, draft ready for review):** [`docs/10-research-whitepaper.md`](./docs/10-research-whitepaper.md) (ready to fold in the completed 72-run Gate 1 `v1.6.2` & `v1.7.1` `GO` numbers).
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
- `sculta-doc/` — Stage 1 / 1.5 (`v1.7.1`) **CLOSED — Gate 1 `GO` (`v2` oracle-gated)**: Typst host, `@sculta/doc:0.1.0` stdlib, CLI, MCP (`87/87` tests, `595` tok; `24/24` `100%` oracle pass, `2.69×`/`6.51×` tok/pass, `4.29/5` vs `3.06/5` Chrome / `0.82/5` PPTX oracle-gated; raw `4.29` vs `4.39` / `3.16`)
- `sculta-2d/` — Stage 2 Phases 2.1–2.4 (`Sculta-Pipe` v0.2, solver, router, 5 packs, DXF writer, optimized blueprint proofs, compact `inspect`, CLI, MCP; `418/395` tests)
- `sculta-bench/` — External oracles (`pdf_oracle.py`, `pptx_oracle.py`, `svg_oracle.py`, `dxf_oracle.py`), Gate 1 `v2` oracle-gated scorer & Gate 2 suites (`BATCHED_CERTIFICATION.md`, `GATE2_CERTIFICATION.md`), `239/239` zero-skip tests
- `site/` — Public GitHub Pages org hub (`make sync-site`)
- Start from [`docs/00-suite-charter.md`](./docs/00-suite-charter.md) and [`docs/AGENT_REFERENCE.md`](./docs/AGENT_REFERENCE.md) for full shipped status and doc index.

## Environment, Verification & Git

```bash
direnv allow                                # interactive shells
nix develop --command make check            # required gate across submodules
```
- All repos are `AGPL-3.0-only`. Use Conventional Commits (`docs:`, `feat:`, `fix:`, `chore:`, `bench:`, `ci:`).
- Commits are signed (`commit.gpgsign = true`, `format.signoff = true`); never bypass signing. Keep `sculta-bench/runs/` and `sculta-bench/results/` untracked.
