# `sculta-variants` Umbrella Repository Instructions

Closed-world agent synthesis suite extending `sculta`'s 4-tool, copy-on-write, zero-ML deterministic-lint architecture across independent module repositories under the [`sculta-variants`](https://github.com/sculta-variants) GitHub organization (`AGPL-3.0-only`).

## Current Status & Next Work (Read First When Proposing Work)

**Shipped / Provisionally Closed:**
- **Stage 0 (`sculta-core`, `sculta-bench`):** Built and verified.
- **Stage 1 / 1.5.4 + Stage 1.6 (`sculta-doc @ 1fd1b32`, `site @ 3ca28a3`):** Stage 1.5.4 provisionally closed (`20/20` Poppler oracle, `5.42 ms` warm p50 = `165.01×` vs Chrome PDF+PNG `894.22 ms`, `595` MCP schema tokens; v1.5.4 `smoke-3` canaries passed `9/9` = `100%` with `0` timeouts on both Flagship [`2.53×` fewer tok/pass, `4.24/5` blind visual] and Fast [`2.06×`, `$0.1866`/pass, `4.21/5`]); **Stage 1.6 Tufte Polish shipped** (pure-Typst `@sculta/doc` exact-zero/anti-lie-factor `#bar-chart`, `#dot-interval`, `#sparkline`, `#slopegraph`, `#small-multiples`, `SCALE_INTEGRITY` guards, `59/59` tests, `<= 595` MCP schema tokens + `site/` spread whiskers, `3px` sliver disclosure, `v1.0 → v1.5` slopegraph, `FIG 1` action-verb arrow labels, Playwright desktop/mobile clean).
- **Stage 2, Phases 2.1–2.3 (`sculta-2d`, `sculta-core @ 5d025df` — Built · Gated in `make check`):** 3-crate WASM-clean workspace (`sculta-scene2d`, `sculta-route`, `sculta-2d`), generalized Sub-Turing LL(1) `Sculta-Pipe` v0.2 parser (`layout("manual"|"layered")`, `182` raw / `227` full JSON grammar topic lex tok `< 250`, 11 pack-scoped lazy topics), `kasuari` QuickXplain MUS solver + deterministic dyadic layered seeding (`FU-008`), Hanan A\* obstacle-avoiding orthogonal router + parallel bus bundling, `rstar` multi-slot edge-label solver, all 5 domain packs (`figure`, `arch`, `wire`, `plan` fail-closed swept-segment BFS egress/clearance, `cad2d` contours/fillets/hatch/dims + sandboxed `usvg::roxmltree` `import_proj()` 3D bridge via `AssetStore`), zero-dep pure-Rust R2010 `AC1024` DXF writer (`ezdxf` `0/0` across all 5 packs + `1:2` projection), 4-tool MCP (`515` schema tok `<= 516`), CLI (`0/1/2/3`), `339/339` default / `316/316` `--no-default-features` / `9/9` `--release` `phase23_packs` tests (warm medians `2.70–4.73 ms < 50 ms`), `WASM_TREE_CLEAN`, and automated 6-asset `Sculta-2D -> Sculta-Doc` `.sculta-meta.json` handoff + 2 corrupt-sidecar negative controls gated in `make check-handoff` and CI.

**Ordered Next-Work Queue** *(when asked to propose or start work, pick from the top unless the user asks for another track)*:
1. **#1 Primary Next Track (Flagship — Ready to Start): Stage 2 — `Sculta-2D` Phase 2.4 (Gate 2 Independent External `usvg`/`resvg` + `ezdxf` Oracle & 25-Task Certification)** — Build the 25-task Gate 2 benchmark suite across all 5 packs, independent external `usvg`/`resvg` SVG and `ezdxf` DXF oracles in `sculta-bench/`, flip `sculta_2d` from `"planned"` to `"built"` in [`docs/language-map.json`](./docs/language-map.json) (+ `FU-007`), and run comparative Gate 2 verification. Briefs: [`docs/02-sculta-2d-brief.md`](./docs/02-sculta-2d-brief.md), [`docs/04-benchmark-methodology.md`](./docs/04-benchmark-methodology.md), [`docs/13-sculta-2d-phase21-spec.md`](./docs/13-sculta-2d-phase21-spec.md), [`docs/14-sculta-2d-phase22-spec.md`](./docs/14-sculta-2d-phase22-spec.md), and [`docs/15-sculta-2d-phase23-spec.md`](./docs/15-sculta-2d-phase23-spec.md).
2. **#2 Collaborative Planning Follow-Through (Completed — WS1–WS4 Shipped, Draft Ready for Review): Methodology Formalism, Lowering Map, `site/` Sync & Research White Paper** — WS1 (queryable lowering map + CI `check-map` audit), WS2 (normative Charter/Stage-2/benchmark updates + `docs/05` Nyquist footnote), WS3 (`PRODUCT.md` cleanup + `site/` `Sheet 04B`), and WS4 (cross-provider audited working draft [`docs/10-research-whitepaper.md`](./docs/10-research-whitepaper.md), wired into `site/`) are shipped; plan archived in [`docs/09-methodology-formalism-and-whitepaper-plan.md`](./docs/09-methodology-formalism-and-whitepaper-plan.md).
3. **#3 Deferred Quota-Gated Certification (Independent of Stage 2): Full 72-Run Gate 1 `stratified-8` Certification** — Run in fail-fast waves once provider quota pre-flight passes (`--tier fast` first, or `flagship` when Codex weekly headroom `>= 35%`). Runbook: [`sculta-bench/BATCHED_CERTIFICATION.md`](./sculta-bench/BATCHED_CERTIFICATION.md).
4. **#4 Queued Behind Gate 2 (`Sculta-2D`): Stage 3 Compounding Suite** — High-moat verticals (`3A Sculta-EDA`, `3B Sculta-Motion`, `3D Sculta-Stage`) + Publishing/Media accelerators (`3C Sculta-Viz` with scientific packs + Tufte lints + interactive web export, `Sculta-Img`, `Sculta-Audio`, Appendix A `sculta-slice`). Briefs: [`docs/03-stage3-portfolio-briefs.md`](./docs/03-stage3-portfolio-briefs.md) & [`docs/08-viz-tufte-and-web-plan.md`](./docs/08-viz-tufte-and-web-plan.md) §3.
5. **#5 Low Priority / Last (Appendix B, Parked Behind Stage 3D): Stage 3E — `Sculta-Web`** — Thin `sculta-core` wrapper over pure-Rust HTML/CSS layout + 2-step Tier 1.5 → Tier 2 validation ladder; do not pull ahead of Stages 2–3D. Spec: [`docs/08-viz-tufte-and-web-plan.md`](./docs/08-viz-tufte-and-web-plan.md) §4.

*Maintenance invariant:* Update `Current Status & Next Work` in `AGENTS.md` and `README.md` whenever a stage/milestone closes or queue priorities change so fresh agents always discover next work automatically.

## Canonical Documentation

Read the charter and target brief before modifying code or adding scope:

1. [README.md](./README.md) — Organization module map, stage-gated roadmap, and workflow index
2. [docs/00-suite-charter.md](./docs/00-suite-charter.md) — Core thesis, 3-tier language strategy, shared `sculta-core` protocol, lint envelope, and `.sculta-meta.json` sidecar spec
3. [docs/01-sculta-doc-brief.md](./docs/01-sculta-doc-brief.md) — Stage 1 (`Sculta-Doc`: Typst + `@sculta/doc:0.1.0` + Frame-tree linter)
4. [docs/02-sculta-2d-brief.md](./docs/02-sculta-2d-brief.md) — Stage 2 (`Sculta-2D`: constraint solver, orthogonal router, auto-labeler, 5 domain packs)
5. [docs/03-stage3-portfolio-briefs.md](./docs/03-stage3-portfolio-briefs.md) — Stage 3 (`Sculta-EDA`, `Sculta-Motion`, `Sculta-Viz`, `Sculta-Img`, `Sculta-Audio`, `Sculta-Stage`, `sculta-slice`, low-priority `Sculta-Web`)
6. [docs/04-benchmark-methodology.md](./docs/04-benchmark-methodology.md) — Independent oracle verification and Go/Iterate/Kill thresholds
7. [docs/05-gate1-benchmark-report.md](./docs/05-gate1-benchmark-report.md) — Empirical Gate 1 systems/oracle report, v1.0 72-run baseline, and Stage 1.5.4 closeout addendum
8. [docs/06-sculta-doc-field-test-plan.md](./docs/06-sculta-doc-field-test-plan.md) — Stage 1 field-test plan and remediation cases
9. [docs/07-sculta-doc-correctness-review.md](./docs/07-sculta-doc-correctness-review.md) — Historical v0.1.0 correctness review and delivery contracts (fixed in `sculta-doc/tests/strict_delivery.rs`)
10. [docs/08-viz-tufte-and-web-plan.md](./docs/08-viz-tufte-and-web-plan.md) — Optional Stage 1.6 Tufte polish, suite-wide Tufte lints/`figure_contract`, expanded Stage 3C `Sculta-Viz`, and low-priority Stage 3E `Sculta-Web` turnover plan
11. [docs/09-methodology-formalism-and-whitepaper-plan.md](./docs/09-methodology-formalism-and-whitepaper-plan.md) — Turnover plan for queryable compiler-tower lowering map, formal language budgets, four-layer quality separation, site integration (`Sheet 04B`), and research white paper ([docs/10-research-whitepaper.md](./docs/10-research-whitepaper.md))
12. [docs/language-map.json](./docs/language-map.json) — Machine-audited queryable compiler-tower lowering map (`scripts/query_language_map.py`, audited by `make check` / `check-map`)
13. [docs/10-research-whitepaper.md](./docs/10-research-whitepaper.md) — Research white paper (*Transactional DSL Interfaces for Closed-World Agent Synthesis*): four-verb paradigm extending `wrong-nebula/sculta`, Sub-Turing budgets, four-layer quality separation, Stage 1 empirical evidence, and pre-registered Stage 2–3 hypotheses
14. [docs/11-wasm-browser-target-plan.md](./docs/11-wasm-browser-target-plan.md) — Parked `wasm32-unknown-unknown` browser target seams (`AssetStore`, `Clock`, `native`/`cli` split, injected fonts) to triage at Stage 2 kickoff
15. [docs/12-sculta-eda-architecture-notes.md](./docs/12-sculta-eda-architecture-notes.md) — Locked Stage 3A `Sculta-EDA` four-stage compiler architecture and physics-proxy lint design note
16. [docs/13-sculta-2d-phase21-spec.md](./docs/13-sculta-2d-phase21-spec.md) — Locked Stage 2, Phase 2.1 spec (`sculta-core` Day-1 WASM + Tufte seams, `Sculta-Pipe` v0.1 LL(1) grammar, `sculta-scene2d`/`sculta-route`/`sculta-2d`, four-layer mapping)
17. [docs/14-sculta-2d-phase22-spec.md](./docs/14-sculta-2d-phase22-spec.md) — Locked Stage 2, Phase 2.2 spec (Hanan A\* obstacle-avoiding orthogonal router, parallel bus bundling, hierarchical Sugiyama layered seeder, `rstar` multi-slot edge-label solver, `layout()` directive, `FU-008`/`FU-011`)
18. [docs/15-sculta-2d-phase23-spec.md](./docs/15-sculta-2d-phase23-spec.md) — Locked Stage 2, Phase 2.3 spec (`arch`/`wire`/`plan`/`cad2d` domain packs, R2010 `AC1024` DXF writer, sandboxed `usvg` `import_proj()` 3D bridge, generalized LL(1) `Sculta-Pipe` v0.2 + 11 pack-scoped lazy topics, `check-handoff` CI gate)

## Non-Negotiable Suite Invariants

- **4-Tool MCP Budget:** Every tool exposes only `eval`, `inspect`, `tx`, and `export` with `<1,000` total schema tokens per tool (`<= 950` for `sculta-doc`). Disclose grammar/topic reference lazily via `inspect(topic=...)`.
- **Sub-Turing Custom DSL Budget & Four-Layer Quality Split:** Custom Tier 3 DSLs must stay unambiguous CFG + separate static semantic pass + `total_bounded` (zero branching on solved coordinates); wrapped Type 0 hosts require sandbox/root-jail, fuel cap, and post-eval concrete IR linting (declared-metadata audit: `python3 scripts/query_language_map.py audit-power` under `make check`). Separate Layer 1 hard invariants (exit `3` rollback) from Layer 2 policy/warnings, Layer 3 craft defaults, and Layer 4 blind rubrics (Goodhart guardrail: never encode rubric taste as Layer 1 errors).
- **Standardized Exit Codes:** `0` = success, `1` = eval/syntax/kernel failure, `2` = CLI usage or filesystem I/O error, `3` = strict lint failure.
- **CoW Transaction Guard:** When `strict=true` (default), exit codes `1` and `3` roll back state atomically.
- **Silent-When-Clean Lint Envelope:** Zero errors and zero warnings emit the minimal clean envelope; violations use canonical `DiagnosticCode` strings (`OVERFLOW`, `COLLISION`, `CONTRAST`, etc.).
- **Cross-Tool Sidecars:** Exports write `<artifact>.sculta-meta.json` (`schema_version: "1.0"`) alongside `.pdf`/`.svg`/`.png`/`.wav`/`.step` outputs.
- **Strict Scope Amputations:** Do not admit explicitly excluded scope (e.g., legacy `.pptx`/`.dwg`/`.psd` round-tripping, interactive GUI canvases, subjective retouching) into v1 crates.
- **No Self-Grading:** Gate benchmarks must be verified by an independent external oracle in `sculta-bench/` (e.g., `poppler` `pdftotext` + pixel contrast, `usvg`, `kicad-cli`), never solely by the tool's own linter.
- **Independent Module Boundary:** Each `sculta-*` module lives in its own repository under `github.com/sculta-variants` and is attached as a Git submodule here; keep this umbrella repository free of a root `Cargo.toml` workspace so Cargo never sees nested workspaces. Use [.cargo/local-patch.toml](./.cargo/local-patch.toml) (`make check-local`) for local cross-submodule co-development.

## Submodule & Directory Map

- `sculta-core/` (`sculta-variants/sculta-core`) — Shared protocol workspace (`sculta-tx`, `sculta-lint`, `sculta-meta`, `sculta-proof`, `sculta-mcp`, `sculta-core`)
- `sculta-doc/` (`sculta-variants/sculta-doc`) — Stage 1 / 1.5.4 + Stage 1.6 `sculta-doc` (`595` MCP tokens, `59/59` tests) Typst host, `@sculta/doc:0.1.0` stdlib w/ Tufte micro-visuals & scale-integrity guards, exports, CLI, and MCP server
- `sculta-2d/` (`sculta-variants/sculta-2d`) — Stage 2, Phases 2.1–2.3 `sculta-2d` (built, gated in `make check`, `515` MCP tokens, `182` raw / `227` full JSON grammar topic lex tokens, 11 pack-scoped lazy topics) 3-crate WASM-clean workspace (`sculta-scene2d`, `sculta-route`, `sculta-2d`): generalized LL(1) `Sculta-Pipe` v0.2 parser (`layout()`), `kasuari` QuickXplain MUS solver + deterministic dyadic layered seeding, Hanan A\* router + parallel bus bundling, `rstar` multi-slot labeler, all 5 domain packs (`figure`, `arch`, `wire`, `plan`, `cad2d` + sandboxed `usvg::roxmltree` `import_proj()` 3D bridge), zero-dep R2010 `AC1024` DXF writer, exports, CLI (`0/1/2/3`), MCP server, `339/339` default / `316/316` `--no-default-features` / `9/9` `--release` tests, and `check-handoff` CI gate
- `sculta-bench/` (`sculta-variants/sculta-bench`) — Independent external oracles (`oracles/pdf_oracle.py`, `oracles/pptx_oracle.py`), Gate benchmark suites (`suites/`), and [`BATCHED_CERTIFICATION.md`](./sculta-bench/BATCHED_CERTIFICATION.md)
- `site/` (`sculta-variants/sculta-variants.github.io`) — Public Diazo Blueprint GitHub Pages org hub, synced via `make sync-site`
- `docs/` — Architecture charter, stage briefs, and benchmark methodology

## Development Environment

Toolchains (`rustc`, `cargo`, `clippy`, `rustfmt`, `poppler-utils`, `python313`, `uv`, `hyperfine`) live in each repo's Nix flake devShell (`flake.nix` + `.envrc`).

```bash
direnv allow                                # interactive shells
nix develop --command <command>             # non-interactive / agent invocations
```

## Verification Gate

Run inside the Nix devShell across all submodules before committing:

```bash
nix develop --command make check
```

## Git & Licensing Conventions

- All repositories are licensed `AGPL-3.0-only` (`LICENSE` at root of umbrella and every module repo).
- Use Conventional Commits (`docs:`, `feat:`, `fix:`, `chore:`, `bench:`, `ci:`).
- Commits are signed (`commit.gpgsign = true`, `format.signoff = true` in user config); never bypass commit signing.
- Keep `sculta-bench/runs/` and `sculta-bench/results/` untracked.
