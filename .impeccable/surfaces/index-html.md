---
version: 1
slug: "index-html"
primary_target: "site/index.html"
related_targets: ["site/styles.css", "site/app.js"]
---

# Surface Brief: `site/index.html`

- **Scope:** `site/index.html`, `site/styles.css`, `site/app.js`
- **Mode:** Persuade
- **Audience:** Open-source AI and agent engineers evaluating `sculta-*` synthesis tools and benchmarks; collaborators tracking stage-gated progress.
- **Job:** Demonstrate measured speed, token, and reliability advantages over heavyweight baselines (Chrome HTML→PDF, `python-pptx`, Blender 5.3 `bpy`), explain the 4-tool closed-world loop interactively, report status for every planned wave (`Stage 0`–`Stage 3`), and document use cases, killer lints, DSL examples, and explicit scope amputations for all 10 variants.
- **Proof:** `site/data/status.json` synced via `make sync-site` from `sculta-bench/results/gate1_doc_20_report.json`, `sculta-bench/results/gate1_panel_summary.json`, `docs/00`–`07`, and `wrong-nebula/sculta`.
- **Constraints:** Zero-build static GitHub Pages (`AGPL-3.0-only`), relative asset paths (`./fonts/`, `./data/status.json`), WCAG 2.1 AA (`>= 4.5:1` body, `#9a4708` for amber stamps on vellum), Tufte zero-based bars with HTML table equivalents, no fabricated future metrics or hidden `ITERATE` verdicts, no kickers/eyebrows above headings.

## Direction contract

- **THESIS:** Treats the org homepage as a signed Diazo engineering drawing sheet — Prussian blueprint upper field proving the 4-tool closed-world loop, stepping onto cool drafting vellum for zero-based Tufte performance plates, wave status ledger, and a 10-module spec binder; refuses the generic white SaaS card-grid developer portal.
- **OWN-WORLD:** Committed two-field drafting grammar: Prussian blueprint (`#0d2d53`, `#09203c`, `#eef6ff`, `#b5d0ea`, `#7dd3fc`, hairline `24px`/`96px` drafting grid) transitioning across a `2px` `#0b2545` seam onto cool drafting vellum (`#eef4f8`, `#f7fafc`, `#0b2545`, `#38516d`, `#b8c9da`), semantic stamp inks (`#0f766e` PASS, `#9a4708` ITERATE, `#1d4ed8` ACTIVE), sharp `0–2px` architectural geometry, `Archivo` display, `Barlow` body, `JetBrains Mono` strictly for data/code/coordinates.
- **STORY:** Visitor immediately sees the 200.3× / 85.4× speedups and clicks through the 4-tool MCP + rollback flow chart, inspects interactive Systems vs. Live Panel vs. Anchor benchmarks (including honest `ITERATE` status), scans every planned wave (`Stage 0`–`Stage 3`), and explores use cases, DSL snippets, killer lints, and amputations for all 10 variants before jumping to GitHub repos.
- **FIRST VIEWPORT:** Top drafting rail (`sculta-variants` SVG mark, navigation links without numeric prefixes, `AGPL-3.0-ONLY` stamp, GitHub link) over an asymmetric `1.08fr 0.92fr` Prussian blueprint hero — left holds the `Archivo` `<h1>` (no kicker/eyebrow above it), 2-sentence thesis, primary vellum CTA (`#cta-benchmarks` "Inspect Benchmarks"), ghost CTA ("Browse 10 Variants"), and 4 hairline-ruled headline figures; right holds the interactive SVG 4-tool closed-world TX flow chart with live verb/rollback inspector strip; bottom seam reveals the vellum Plate A (warm render bars), Plate B (wave progress summary), and Engineering Title Block.
- **FORM:** Diazo Blueprint, ordered-list position 4 of the grounded set, `seed:6247880c883e0db2`.
- **FINISH:** "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"
