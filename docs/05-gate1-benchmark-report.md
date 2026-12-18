# Gate 1 Empirical Benchmark Report — `Sculta-Doc` (Stage 1 Week 4)

**Status:** Empirical Systems & Independent External Oracle Gates **PASSED** · Live 3-Provider LLM Panel **PENDING (Quota-Deferred)**  
**Suite:** [`sculta-bench/suites/gate1_doc_20.json`](../sculta-bench/suites/gate1_doc_20.json) (`v1.0.0`, 20 tasks across 4 categories)  
**Harness:** [`sculta-bench/runners/gate1_bench.py`](../sculta-bench/runners/gate1_bench.py) & [`sculta-doc bench`](../sculta-doc/src/bench.rs)

---

## 1. Host & Toolchain Environment

Measured inside the pinned Nix devShell on a local developer workstation (single-host comparison; no cloud VMs or mocked runtimes):

| Component | Exact Version / Hardware |
| :--- | :--- |
| **Host OS / CPU** | macOS `27.2.1` (`Darwin arm64`), `Apple M3 Max` |
| **Rust Toolchain** | `rustc 1.99.1 (58cf8f9c3 2026-10-13)`, `cargo 1.99.0 (5f94df478 2026-08-27)` |
| **Sculta-Doc Binary** | `sculta-doc v0.1.0` (`--release`, `44.17 MB`, `591` MCP schema tokens across 4 tools) |
| **Headless Browser Baseline** | `Google Chrome 159.0.8154.112` (`--headless=new --print-to-pdf`) + Poppler `pdftoppm -r 96` (`26.11.0`) |
| **Programmatic Deck Baseline** | `Python 3.13.18` + `python-pptx 1.0.2` (virtual environment via `uv`) |
| **PDF External Oracle** | [`sculta-bench/oracles/pdf_oracle.py`](../sculta-bench/oracles/pdf_oracle.py) (`pdftotext -bbox-layout` `26.11.0` + `pdftoppm -r 96` pure-Python pixel WCAG grading) |
| **PPTX External Oracle** | [`sculta-bench/oracles/pptx_oracle.py`](../sculta-bench/oracles/pptx_oracle.py) (pure-Python OOXML `zipfile` + `ElementTree` structural & contrast parser) |

---

## 2. Anti-Gaming & Independent Oracle Methodology

Following [docs/04-benchmark-methodology.md](./04-benchmark-methodology.md), **neither `Sculta-Doc` nor either baseline grades its own output**:

1. **Matched Task Specifications (`20` tasks):** Every task in [`gate1_doc_20.json`](../sculta-bench/suites/gate1_doc_20.json) is materialized into matched Typst (`sculta`), HTML+CSS (`chrome`), and `python-pptx` (`.py`) sources by [`fixtures/gate1/build_fixtures.py`](../sculta-bench/fixtures/gate1/build_fixtures.py), including shared cross-tool SVG+PNG+`.sculta-meta.json` assets generated deterministically (`assets/chart_throughput.svg`, `assets/pipeline_diagram.svg`, `assets/system_topology.svg`).
2. **External PDF Verification (`pdf_oracle.py`):** Evaluates exported `Sculta-Doc` and Chrome PDFs identically via `poppler` (`pdftotext -bbox-layout` and `pdftoppm -png -r 96`), enforcing `EMPTY_DOCUMENT`, `EMPTY_PAGE`, `MIN_PAGES`, `MISSING_TERM`, `OVERFLOW` (page trim margin), `COLLISION` (non-baseline bounding-box intersections), `FONT_SIZE_FLOOR`, and rendered `CONTRAST` (`>= 4.5:1` normal / `>= 3.0:1` large against local background luminance).
3. **External OOXML Verification (`pptx_oracle.py`):** Parses raw `.pptx` ZIP/XML slides (`ppt/slides/slide*.xml` + theme schemes) directly to check `EMPTY_DOCUMENT`, `MIN_PAGES`, `MISSING_TERM`, `OVERFLOW` (slide trim + wrapped text box overflow), `COLLISION`, `FONT_SIZE_FLOOR`, and `CONTRAST`.
4. **Honest Measurement Boundaries:**
   - **Warm MCP (`Sculta-Doc`):** Persistent `sculta-doc mcp --root fixtures/gate1/sculta` session; 1 warmup + `N = 5` measured calls per task (`eval` + Frame-tree structural lint + inline 1200px PNG contact-sheet grid + `.pdf` + `.sculta-meta.json` export).
   - **Cold CLI (`Sculta-Doc`):** Fresh process per run (`N = 3` per task) timed via `/usr/bin/time -l` for true wall time and Peak RSS.
   - **Headless Chrome (`chrome_html_pdf`):** Reports both PDF-only (`--print-to-pdf`) and PDF + 96 DPI PNG proof (`pdftoppm`) latencies over `N = 3` runs per task using a pre-warmed profile directory (Chrome requires rasterizing exported PDF pages via `pdftoppm` to match `Sculta-Doc`'s visual proof output).
   - **`python-pptx`:** Timed generating `.pptx` XML only over `N = 3` runs per task (no LibreOffice slide rasterizer installed on host, so latency excludes proof image rendering).

---

## 3. Empirical Systems & Independent Oracle Results (`gate1_doc_20.json`)

Measured across all **20 tasks** (`100` warm MCP runs and `60` cold CLI / Chrome / `python-pptx` runs per candidate) via [`gate1_bench.py`](../sculta-bench/runners/gate1_bench.py):

### 3.1 Overall Comparative Summary

| Metric | `Sculta-Doc` (Warm MCP) | `Sculta-Doc` (Cold CLI) | Chrome HTML→PDF | Chrome PDF + PNG Proof | `python-pptx` (`.pptx` only) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Independent Oracle Pass Rate** | **20 / 20 (100.0%)** | **20 / 20 (100.0%)** | 20 / 20 (100.0%) | 20 / 20 (100.0%) | 20 / 20 (100.0%) |
| **Latency `p50` (ms)** | **4.19 ms** | **18.96 ms** | 753.75 ms | 898.83 ms | 112.84 ms |
| **Latency `p95` (ms)** | **5.59 ms** | **21.08 ms** | 775.20 ms | 1,103.37 ms | 132.87 ms |
| **Speedup (`Sculta-Doc` Warm `p50`)** | `1.0x` | — | **179.90x faster** | **214.53x faster** | **26.93x faster** |
| **Speedup (`Sculta-Doc` Cold `p50`)** | — | `1.0x` | **39.75x faster** | **47.40x faster** | **5.95x faster** |
| **Peak RSS (Median / Max)** | — | **30.97 MB / 35.39 MB** | — | 199.17 MB / 208.05 MB | 41.03 MB / 43.27 MB |
| **Tool Binary / Runtime Disk** | **44.17 MB** (single binary) | **44.17 MB** | — | 1,502.11 MB (`Chrome.app`) | 34.97 MB (`.pptx` venv only) |
| **Mean Source Tokens (Matched Fixture)** | **493.1 tok** | **493.1 tok** | — | 1,636.8 tok (**3.32x** more) | 5,075.2 tok (**10.29x** more) |
| **MCP Schema Overhead** | **591 tok** (4 tools) | N/A | N/A | N/A | N/A |

- **Zero Internal Warnings (`sculta-doc bench`):** Standalone [`sculta-doc bench`](../sculta-doc/src/bench.rs) over `gate1_doc_20.json` (`N = 5` warm iterations/task) recorded **3.85 ms `p50`** (`4.97 ms p95`), median task `p50` **3.86 ms**, **20 / 20 (`100.0%`)** internal pass rate with **0 errors and 0 warnings**, and **20 / 20 (`100.0%`)** external Poppler oracle pass rate.
- **Starter Smoke Suite (`gate1_doc_smoke.json`):** `sculta-doc bench suites/gate1_doc_smoke.json` passed **3 / 3 (`100.0%`)** internal (`0` errors, `0` warnings) and external oracle checks at **3.86 ms `p50`** (`4.13 ms p95`).

### 3.2 Per-Category Breakdown

| Category (Tasks) | Formats | Oracle Pass (`Sculta / Chrome / PPTX`) | `Sculta-Doc` Warm Med (ms) | Chrome PDF+PNG Med (ms) | `python-pptx` Med (ms) | Mean Tokens (`Sculta / HTML / PPTX`) | Token Reduction (`vs HTML / vs PPTX`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Executive / Pitch Slides** (6) | `deck-16x9` | `6/6` · `6/6` · `6/6` | **4.81** | 963.69 (**200.4x**) | 117.92 (**24.5x**) | `576.3 / 1,786.3 / 5,224.2` | **3.10x** / **9.07x** |
| **Data & Comparison Decks** (5) | `deck-16x9`, `deck-4x3` | `5/5` · `5/5` · `5/5` | **3.34** | 872.69 (**261.3x**) | 109.67 (**32.8x**) | `298.6 / 1,402.6 / 4,912.4` | **4.70x** / **16.45x** |
| **Technical Briefs & Specs** (5) | `letter`, `a4` | `5/5` · `5/5` · `5/5` | **4.37** | 901.46 (**206.3x**) | 109.12 (**25.0x**) | `665.8 / 1,841.0 / 5,425.2` | **2.77x** / **8.15x** |
| **Posters & One-Pagers** (4) | `poster-a1`, `letter`, `deck-16x9`, `a4` | `4/4` · `4/4` · `4/4` | **4.13** | 838.95 (**203.1x**) | 113.23 (**27.4x**) | `395.8 / 1,449.8 / 4,617.8` | **3.66x** / **11.67x** |

---

## 4. Gate 1 Go / Pending Determination

Evaluating against the funding-gate criteria in [docs/04-benchmark-methodology.md](./04-benchmark-methodology.md) and [docs/01-sculta-doc-brief.md](./01-sculta-doc-brief.md):

| Gate 1 Criterion | Threshold (`Go`) | Empirical Measurement | Status |
| :--- | :--- | :--- | :---: |
| **Compile + Proof Speedup vs. Chrome** | `>= 50x` faster | **214.53x** vs. Chrome PDF+PNG (**179.90x** vs. PDF-only) | **PASS** |
| **MCP Schema Overhead** | `<= 950` tokens (`< 1,000`) | **591** tokens across `eval`, `inspect`, `tx`, `export` | **PASS** |
| **Source Token Footprint Reduction** | `>= 2.0x` fewer tokens | **3.32x** fewer than HTML+CSS; **10.29x** fewer than `python-pptx` | **PASS** |
| **Independent Structural Oracle Pass Rate** | `>= 95%` clean (0 overflow/collision/contrast) | **100.0%** (`20/20` on `pdf_oracle.py`, `0` internal errors/warnings) | **PASS** |
| **3-Provider Live Agent Transcripts & Blind Visual Score** | Repair turns, total completion tokens (`>= 2.0x`), blind visual `>= baseline` across 3 model families | Resumable driver, `/tmp` sandbox harness, and cross-provider blind judge (`init`/`run`/`judge`/`score`, default `stratified-8` = 72 runs; also `full-20` = 180) implemented and smoke-verified live on Claude + Codex (`6/6` oracle passes, `2` blind judge verdicts); waiting on Gemini (`agy`) quota reset for final 3-provider sign-off | **PENDING** |

### Why Chrome & `python-pptx` Matched 20/20 in Reference Fixtures (Baseline Integrity Note)

Every reference fixture generated by `build_fixtures.py` was tuned until all three candidates compiled without synthetic bugs (for example, forcing Chromium away from `-apple-system` SF-Pro em-box overlaps onto `Helvetica Neue` with `1.72` line-height and increasing `python-pptx` summary container heights to eliminate text overflow). This deliberately measures **clean baseline ceilings** rather than sabotaging baselines on latency/token metrics. Under real cold-start agent authoring without structural feedback (measured next by the live 3-provider panel), LLMs must write raw pixel coordinates (`python-pptx`) and ad-hoc CSS margins (`Chrome`) without `Sculta-Doc`'s deterministic Frame-tree diagnostics or inline grid PNG proof.

---

## 5. Reproducibility & Completing the Pending Live Panel

Run the reproducible Gate 1 systems benchmark locally inside the Nix devShell:

```bash
cd /path/to/sculta-variants
nix develop --command make bench-gate1
```

To run the remaining **live 3-provider LLM transcript & blind visual evaluation** (`Dimensions 3–7`) once provider quota has reset (defaults to `--subset stratified-8` = 72 runs: 2 tasks per category × 3 providers × 3 tools; pass `--subset full-20` for all 180 runs, or filter `--provider claude codex` for partial/resumable execution):

```bash
cd /path/to/sculta-variants/sculta-bench

# 1. Initialize resumable manifest (`stratified-8` = 72 runs default; or `--subset full-20`)
nix develop --command python3 runners/gate1_agent_panel.py init \
  --subset stratified-8 \
  --out runs/gate1_panel/manifest.json

# 2. Execute agents inside isolated /tmp sandboxes (resumable; skips completed runs)
nix develop --command python3 runners/gate1_agent_panel.py run \
  --manifest runs/gate1_panel/manifest.json

# 3. Render unlabeled A/B/C contact sheets and run cross-provider non-author blind judging
nix develop --command python3 runners/gate1_agent_panel.py judge \
  --manifest runs/gate1_panel/manifest.json \
  --judge-mode cross-provider

# 4. Aggregate Dimensions 3–7 with external systems metrics -> combined Gate 1 GO/ITERATE/KILL
nix develop --command python3 runners/gate1_agent_panel.py score \
  --manifest runs/gate1_panel/manifest.json \
  --systems-report results/gate1_doc_20_report.json \
  --out results/gate1_panel_summary.json
```
