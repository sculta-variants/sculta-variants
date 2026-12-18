# `sculta-variants` Repository Instructions

Closed-world agent synthesis suite extending `sculta`'s 4-tool, copy-on-write, zero-ML deterministic-lint architecture across documents, 2D figures/plans/CAD, EDA, motion, charts, deterministic image pipelines, and audio mastering.

## Canonical Documentation

Read the charter and target brief before modifying code or adding scope:

1. [README.md](./README.md) — Stage-gated roadmap and workflow index
2. [docs/00-suite-charter.md](./docs/00-suite-charter.md) — Core thesis, 3-tier language strategy, shared `sculta-core` protocol, lint envelope, and `.sculta-meta.json` sidecar spec
3. [docs/01-sculta-doc-brief.md](./docs/01-sculta-doc-brief.md) — Stage 1 (`Sculta-Doc`: Typst + `@sculta/doc` + Frame-tree linter)
4. [docs/02-sculta-2d-brief.md](./docs/02-sculta-2d-brief.md) — Stage 2 (`Sculta-2D`: constraint solver, orthogonal router, auto-labeler, 5 domain packs)
5. [docs/03-stage3-portfolio-briefs.md](./docs/03-stage3-portfolio-briefs.md) — Stage 3 (`Sculta-EDA`, `Sculta-Motion`, `Sculta-Viz`, `Sculta-Img`, `Sculta-Audio`, `sculta-slice`)
6. [docs/04-benchmark-methodology.md](./docs/04-benchmark-methodology.md) — Independent oracle verification and Go/Iterate/Kill thresholds

## Non-Negotiable Suite Invariants

- **4-Tool MCP Budget:** Every tool exposes only `eval`, `inspect`, `tx`, and `export` with `<1,000` total schema tokens per tool (`<950` for `sculta-doc`). Disclose grammar/topic reference lazily via `inspect(topic=...)`.
- **Standardized Exit Codes:** `0` = success, `1` = eval/syntax/kernel failure, `2` = CLI usage or filesystem I/O error, `3` = strict lint failure.
- **CoW Transaction Guard:** When `strict=true` (default), exit codes `1` and `3` roll back state atomically.
- **Silent-When-Clean Lint Envelope:** Zero errors and zero warnings emit the minimal clean envelope; violations use canonical `DiagnosticCode` strings (`OVERFLOW`, `COLLISION`, `CONTRAST`, etc.).
- **Cross-Tool Sidecars:** Exports write `<artifact>.sculta-meta.json` (`schema_version: "1.0"`) alongside `.pdf`/`.svg`/`.png`/`.wav`/`.step` outputs.
- **Strict Scope Amputations:** Do not admit explicitly excluded scope (e.g., legacy `.pptx`/`.dwg`/`.psd` round-tripping, interactive GUI canvases, subjective retouching) into v1 crates.
- **No Self-Grading:** Gate benchmarks must be verified by an independent external oracle in `bench/oracles/` (e.g., `poppler` `pdftotext` + pixel contrast, `usvg`, `kicad-cli`), never solely by the tool's own linter.

## Workspace Map

- `crates/sculta-mcp` — MCP JSON-RPC/stdio protocol, schema token-budget assertions, CLI runner, `ExitCode`
- `crates/sculta-tx` — Generic Copy-on-Write snapshot stack (`TxAction`)
- `crates/sculta-lint` — Standardized lint envelope, `DiagnosticCode`, WCAG luminance, 2D spatial overlap helpers
- `crates/sculta-proof` — CPU PNG proof encoder and contact-sheet grid composer
- `crates/sculta-meta` — `.sculta-meta.json` sidecar read/write/validation (`sidecar_path_for`)
- `crates/sculta-core` — Facade crate re-exporting the five core protocol modules
- `crates/sculta-doc` — Stage 1 `sculta-doc` library and CLI binary
- `bench/` — `sculta-bench` suites and independent oracle verifiers
- `docs/` — Architecture charter, stage briefs, and benchmark methodology

## Development Environment

`rustc` and `cargo` are provided by the Nix flake devShell (`flake.nix` + `.envrc`), alongside `clippy`, `rustfmt`, `rust-analyzer`, `cargo-nextest`, `hyperfine`, `poppler-utils`, `python313`, and `uv`.

```bash
direnv allow                                # interactive shells
nix develop --command <command>             # non-interactive / agent invocations
```

## Verification Gate

Run inside the Nix devShell before committing:

```bash
cargo fmt --all -- --check
cargo clippy --workspace --all-targets -- -D warnings
cargo test --workspace
```

## Git Conventions

- Use Conventional Commits (`docs:`, `feat:`, `fix:`, `chore:`, `bench:`, `ci:`).
- Commits are signed (`commit.gpgsign = true`, `format.signoff = true` in user config); never bypass commit signing.
- Keep `bench/runs/` and `bench/results/` untracked.
