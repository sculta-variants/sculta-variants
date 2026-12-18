# `sculta-variants` Umbrella Repository Instructions

Closed-world agent synthesis suite extending `sculta`'s 4-tool, copy-on-write, zero-ML deterministic-lint architecture across independent module repositories under the [`sculta-variants`](https://github.com/sculta-variants) GitHub organization (`AGPL-3.0-only`).

## Canonical Documentation

Read the charter and target brief before modifying code or adding scope:

1. [README.md](./README.md) — Organization module map, stage-gated roadmap, and workflow index
2. [docs/00-suite-charter.md](./docs/00-suite-charter.md) — Core thesis, 3-tier language strategy, shared `sculta-core` protocol, lint envelope, and `.sculta-meta.json` sidecar spec
3. [docs/01-sculta-doc-brief.md](./docs/01-sculta-doc-brief.md) — Stage 1 (`Sculta-Doc`: Typst + `@sculta/doc:0.1.0` + Frame-tree linter)
4. [docs/02-sculta-2d-brief.md](./docs/02-sculta-2d-brief.md) — Stage 2 (`Sculta-2D`: constraint solver, orthogonal router, auto-labeler, 5 domain packs)
5. [docs/03-stage3-portfolio-briefs.md](./docs/03-stage3-portfolio-briefs.md) — Stage 3 (`Sculta-EDA`, `Sculta-Motion`, `Sculta-Viz`, `Sculta-Img`, `Sculta-Audio`, `Sculta-Stage`, `sculta-slice`)
6. [docs/04-benchmark-methodology.md](./docs/04-benchmark-methodology.md) — Independent oracle verification and Go/Iterate/Kill thresholds

## Non-Negotiable Suite Invariants

- **4-Tool MCP Budget:** Every tool exposes only `eval`, `inspect`, `tx`, and `export` with `<1,000` total schema tokens per tool (`<= 950` for `sculta-doc`). Disclose grammar/topic reference lazily via `inspect(topic=...)`.
- **Standardized Exit Codes:** `0` = success, `1` = eval/syntax/kernel failure, `2` = CLI usage or filesystem I/O error, `3` = strict lint failure.
- **CoW Transaction Guard:** When `strict=true` (default), exit codes `1` and `3` roll back state atomically.
- **Silent-When-Clean Lint Envelope:** Zero errors and zero warnings emit the minimal clean envelope; violations use canonical `DiagnosticCode` strings (`OVERFLOW`, `COLLISION`, `CONTRAST`, etc.).
- **Cross-Tool Sidecars:** Exports write `<artifact>.sculta-meta.json` (`schema_version: "1.0"`) alongside `.pdf`/`.svg`/`.png`/`.wav`/`.step` outputs.
- **Strict Scope Amputations:** Do not admit explicitly excluded scope (e.g., legacy `.pptx`/`.dwg`/`.psd` round-tripping, interactive GUI canvases, subjective retouching) into v1 crates.
- **No Self-Grading:** Gate benchmarks must be verified by an independent external oracle in `sculta-bench/` (e.g., `poppler` `pdftotext` + pixel contrast, `usvg`, `kicad-cli`), never solely by the tool's own linter.
- **Independent Module Boundary:** Each `sculta-*` module lives in its own repository under `github.com/sculta-variants` and is attached as a Git submodule here; keep this umbrella repository free of a root `Cargo.toml` workspace so Cargo never sees nested workspaces. Use [.cargo/local-patch.toml](./.cargo/local-patch.toml) (`make check-local`) for local cross-submodule co-development.

## Submodule & Directory Map

- `sculta-core/` (`sculta-variants/sculta-core`) — Shared protocol workspace (`sculta-tx`, `sculta-lint`, `sculta-meta`, `sculta-proof`, `sculta-mcp`, `sculta-core`)
- `sculta-doc/` (`sculta-variants/sculta-doc`) — Stage 1 `sculta-doc` Typst host, `@sculta/doc:0.1.0` stdlib, exports, CLI, and MCP server
- `sculta-bench/` (`sculta-variants/sculta-bench`) — Independent external oracles (`oracles/pdf_oracle.py`) and Gate benchmark suites (`suites/`)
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
