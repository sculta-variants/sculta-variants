# `bench/` — `sculta-bench` Harness & Gate Verification

This directory houses the reproducible funding-gate benchmark suites and independent external oracle verifiers defined in [docs/04-benchmark-methodology.md](../docs/04-benchmark-methodology.md).

## Planned Directory Layout

- `bench/suites/` — Gate task specifications (20-task Gate 1 suite for `Sculta-Doc`, 25-task Gate 2 suite for `Sculta-2D`, and Stage 3 suites).
- `bench/oracles/` — Independent external verifier scripts (e.g., `poppler`/`pdftotext` PDF layout + WCAG contrast checks, `usvg`/pixel checks, `kicad-cli` ERC/DRC checks) that grade all baselines uniformly without self-grading.
- `bench/runs/` *(gitignored)* — Ephemeral per-run transcripts, rendered proofs, and scratch outputs.
- `bench/results/` *(gitignored)* — Ephemeral raw latency, RSS, token-count, and rubric artifacts generated during local runs.
