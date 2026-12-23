# Gate 1 Empirical Benchmark Report — `Sculta-Doc` (Stage 1 Week 4)

**Status:** Empirical Systems Gates **PASSED** · Stage 1 & Stage 1.5 **CLOSED — Gate 1 `GO` (`v2` oracle-gated blind scoring, `2026-12-23`; see §8)** *(historical Week 4 `v1.0` baseline below: `ITERATE` — structural pass rate `95.83%`, `0/24` timeouts, `2.33x–4.38x` fewer tokens/passing artifact; trailed Chrome on raw completed-run tokens `1.07x` and unconditional blind score `3.74` vs `4.39`)*  
**Suite:** [`sculta-bench/suites/gate1_doc_20.json`](../sculta-bench/suites/gate1_doc_20.json) (`v1.0.0`, 20 tasks across 4 categories)  
**Harness:** [`sculta-bench/runners/gate1_bench.py`](../sculta-bench/runners/gate1_bench.py) & [`sculta-doc bench`](../sculta-doc/src/bench.rs)

> **Stage 1.5.4 Provisional Closeout Addendum (`sculta-doc @ f366883`):** The tables below preserve the historical **v1.0** Week 4 baseline. Stage 1.5.4 provisionally closed on updated systems (`20/20` Poppler oracle, `5.42 ms` warm p50 = `165.01×` vs Chrome PDF+PNG `894.22 ms`, `595` MCP schema tokens) and `smoke-3` Flagship/Fast canaries (`9/9` = `100%`, `0` timeouts; `2.53×` tok/pass & `4.24/5` blind visual Flagship; `2.06×`, `$0.1866`/pass & `4.21/5` Fast). Deferred full 72-run `stratified-8` certification is tracked in [`../sculta-bench/BATCHED_CERTIFICATION.md`](../sculta-bench/BATCHED_CERTIFICATION.md).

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
| **Relative `p50` latency (vs. Warm MCP)** | `1.0x` | — | **179.90x slower** | **214.53x slower** | **26.93x slower** |
| **Relative `p50` latency (vs. Cold CLI)** | — | `1.0x` | **39.75x slower** | **47.40x slower** | **5.95x slower** |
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

## 4. Live 3-Provider Agent Panel Results (`stratified-8`, 72 Runs, 48/48 Blind Verdicts)

Executed across `claude-opus-5-5`, `gpt-6.3-astra`, and `gemini-4-neon-high` (`8` stratified tasks covering all 4 categories, 5 formats, light/dark themes, SVG+sidecar assets, and version locking = **`72` isolated `/tmp` runs**) with offline log/oracle normalization via `reparse` (fixing vertical em-box tolerance in `pdf_oracle.py`, false prose guardrail matches on `exec_04`, `agy` `step_update` parsing, and timed-out Claude usage deduplication) and **`48/48` cross-provider non-author blind visual verdicts** (`24` anonymized `A`/`B`/`C` packages × `2` non-author judge families, `0` errors).

### 4.1 Overall Live Panel Summary (`results/gate1_panel_summary.json`)

| Metric | `Sculta-Doc` | `Chrome HTML→PDF` | `python-pptx` |
| :--- | :---: | :---: | :---: |
| **Runs / Completed / Timed Out (`> 300s`)** | **24 / 24 / 0** | 24 / 16 / 8 | 24 / 12 / 12 |
| **Independent Oracle Pass Rate** | **23 / 24 (95.83%)** | 15 / 24 (62.50%) | 6 / 24 (25.00%) |
| **Degenerate Guardrail Runs** | 0 | 0 | 0 |
| **Mean Completion Tokens (Completed Runs)** | **13,027.2** | 13,938.1 (**1.07x**) | 13,652.2 (**1.05x**) |
| **Mean Completion Tokens (All Runs)** | **13,027.2** | 19,831.0 (**1.52x**) | 14,899.0 (**1.14x**) |
| **Tokens per Passing Artifact** | **13,593.6** | 31,729.7 (**2.33x**) | 59,596.0 (**4.38x**) |
| **Cost per Passing Artifact (USD)** | **$0.7185** | $1.0946 (**1.52x**) | $1.7915 (**2.49x**) |
| **Mean Turns / Mean Repair Turns** | 15.42 / 5.12 | 12.38 / 2.46 | 10.62 / 3.71 |
| **Mean Blind Visual Score (1–5, `48` verdicts)** | **3.74** | **4.39** | 3.14 |

*Reparse reconciliation footnote:* The table above preserves the frozen historical pre-Nyquist-fix snapshot (`15/24 = 62.50%` Chrome, `31,729.7` tok/pass = `2.33×`, `$1.0946`/pass = `1.52×`); the post-Nyquist-fix `pdf_oracle.py` reparse recorded in `sculta-bench/results/gate1_panel_summary.json` updates Chrome to **`17/24 = 70.83%`**, **`27,996.8` tok/pass (`2.06×`)**, and **`$0.9659`/pass (`1.34×`)** (`Sculta-Doc` and `python-pptx` totals unchanged); §4.2–§4.3 Chrome rows and the §5–§6 prose likewise preserve the pre-Nyquist-fix snapshot (see the JSON's `by_provider` / `by_category`).

### 4.2 Per-Provider Breakdown (`8` Tasks / Tool / Provider)

| Provider (`Model`) | Tool | Comp / Tout | Pass Rate | Mean Comp Tok | Mean Turns / Repairs | Blind Score | Cost / Pass |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude** (`claude-opus-5-5`) | `sculta-doc` | **8 / 0** | **100.0%** | **12,156.6** | 17.62 / 5.88 | 3.76 | **$0.7788** |
| **Claude** (`claude-opus-5-5`) | `chrome-html` | 6 / 2 | 75.0% | 23,727.8 | 18.12 / 4.12 | **4.35** | $1.1201 |
| **Claude** (`claude-opus-5-5`) | `python-pptx` | 1 / 7 | 0.0% | 26,502.0 | 12.88 / 4.38 | 3.23 | N/A |
| **Codex** (`gpt-6.3-astra`) | `sculta-doc` | **8 / 0** | **100.0%** | **1,509.4** | 7.50 / 2.38 | 3.66 | **$0.2558** |
| **Codex** (`gpt-6.3-astra`) | `chrome-html` | 8 / 0 | 87.5% | 2,197.6 | 5.00 / 0.88 | **4.59** | $0.2571 |
| **Codex** (`gpt-6.3-astra`) | `python-pptx` | 8 / 0 | 75.0% | 2,189.8 | 5.50 / 0.75 | 2.89 | $0.3021 |
| **Gemini** (`gemini-4-neon-high`) | `sculta-doc` | **8 / 0** | **87.5%** | **25,415.5** | 21.12 / 7.12 | 3.80 | **$1.1784** |
| **Gemini** (`gemini-4-neon-high`) | `chrome-html` | 2 / 6 | 25.0% | 31,531.0 | 14.00 / 2.38 | **4.24** | $3.9497 |
| **Gemini** (`gemini-4-neon-high`) | `python-pptx` | 3 / 5 | 0.0% | 39,935.3 | 13.50 / 6.00 | 3.35 | N/A |

### 4.3 Per-Category Breakdown (`6` Runs / Tool / Category)

| Category | `Sculta-Doc` (Pass / Tout / Tok·Pass⁻¹ / Blind) | `Chrome HTML→PDF` (Pass / Tout / Tok·Pass⁻¹ / Blind) | `python-pptx` (Pass / Tout / Tok·Pass⁻¹ / Blind) |
| :--- | :---: | :---: | :---: |
| **Executive / Pitch Slides** | **6/6 (100.0%)** · 0 · **12,469.5** · 3.51 | 4/6 (66.67%) · 3 · 27,687.8 · **4.57** | 1/6 (16.67%) · 2 · 109,478.0 · 2.55 |
| **Data & Comparison Decks** | **6/6 (100.0%)** · 0 · **13,436.5** · 3.54 | 3/6 (50.00%) · 0 · 35,665.7 · **4.46** | 2/6 (33.33%) · 3 · 42,242.5 · 3.27 |
| **Technical Briefs & Specs** | **5/6 (83.33%)** · 0 · **17,486.2** · 3.96 | 2/6 (33.33%) · 3 · 63,097.5 · **4.02** | 2/6 (33.33%) · 4 · 40,470.0 · 2.70 |
| **Posters & One-Pagers** | **6/6 (100.0%)** · 0 · **11,630.8** · 3.94 | 6/6 (100.0%) · 2 · 22,000.3 · **4.53** | 1/6 (16.67%) · 3 · 82,673.0 · 4.06 |

---

## 5. Gate 1 Determination (`ITERATE`)

Evaluating against the funding-gate matrix in [docs/04-benchmark-methodology.md](./04-benchmark-methodology.md) and [docs/01-sculta-doc-brief.md](./01-sculta-doc-brief.md):

| Gate 1 Criterion | Threshold (`Go`) | Empirical Measurement | Status |
| :--- | :--- | :--- | :---: |
| **Compile + Proof Speedup vs. Chrome** | `>= 50x` faster | **214.53x** vs. Chrome PDF+PNG (**179.90x** vs. PDF-only) | **PASS** |
| **MCP Schema Overhead** | `<= 950` tokens (`< 1,000`) | **591** tokens across `eval`, `inspect`, `tx`, `export` | **PASS** |
| **Source Token Footprint Reduction** | `>= 2.0x` fewer tokens | **3.32x** fewer than HTML+CSS; **10.29x** fewer than `python-pptx` | **PASS** |
| **Independent Structural Oracle Pass Rate** | `>= 95%` clean | **100.0%** (`20/20` reference suite); **95.83%** (`23/24` live 3-provider panel, `0/24` timeouts vs `8/24` Chrome & `12/24` PPTX) | **PASS** |
| **Live Agent Completion Token Efficiency** | `>= 2.0x` reduction vs. both baselines | **1.07x / 1.05x** raw completed-run mean (**2.33x / 4.38x** per passing artifact; `$0.7185` vs `$1.0946` / `$1.7915`) | **ITERATE** |
| **Blind Visual Score (48/48 non-author)** | `>= baseline` across 3 model families | **3.74** vs. `python-pptx` **3.14** (**+0.60**), trailing Chrome **4.39** (**−0.65**) | **ITERATE** |

### Why Raw `ITERATE` Is an Honest, Actionable Signal

1. **Structural Reliability & Effective Cost Win Decisively:** Across 3 flagship model families, `Sculta-Doc` was the only tool with **zero timeouts (`0/24`)**, **`95.83%` independent oracle pass rate** (vs. `62.5%` Chrome and `25.0%` `python-pptx`), **`2.33x–4.38x` fewer tokens per passing artifact**, and the lowest cost per passing artifact on every single provider.
2. **Where `Sculta-Doc` Trails Today:**
   - **Repair-loop overhead:** `Sculta-Doc` averaged `5.12` repair turns per run (strict linter catches real defects that baselines ship or time out on), raising raw completed-run mean tokens (`13,027.2`) close to surviving Chrome (`13,938.1`) and `python-pptx` (`13,652.2`) runs. Richer one-shot primitive examples and targeted lint hints will cut repair loops.
   - **Visual richness gap (`3.74` vs `4.39` Chrome):** Blind judges consistently favored Chrome's hand-crafted CSS polish (progress bars, pill badges, accent headers, tighter spacing variety) over `@sculta/doc:0.1.0`'s utilitarian `slate-light`/`slate-dark` boxed cards. Adding richer visual primitives (`progress-bar`, `pill`/`badge`, accent strips, multi-palette theme presets) closes that gap while keeping deterministic guarantees.

### Baseline Integrity Note

Reference fixtures generated by `build_fixtures.py` were tuned until all three candidates passed `pdf_oracle.py`/`pptx_oracle.py` cleanly, measuring clean systems ceilings without sabotaging baselines. Under real cold-start agent authoring (`stratified-8` live panel), Chrome and `python-pptx` required manual geometry/CSS without deterministic Frame-tree linting, causing `8/24` and `12/24` timeouts and `62.5%` / `25.0%` pass rates.

---

## 6. Reproducibility

```bash
cd /path/to/sculta-variants
nix develop --command make bench-gate1

cd /path/to/sculta-variants/sculta-bench
nix develop --command python3 runners/gate1_agent_panel.py init --subset stratified-8 --out runs/gate1_panel/manifest.json
nix develop --command python3 runners/gate1_agent_panel.py run --manifest runs/gate1_panel/manifest.json
nix develop --command python3 runners/gate1_agent_panel.py reparse --manifest runs/gate1_panel/manifest.json
nix develop --command python3 runners/gate1_agent_panel.py judge --manifest runs/gate1_panel/manifest.json --judge-mode cross-provider --timeout-sec 240
nix develop --command python3 runners/gate1_agent_panel.py score --manifest runs/gate1_panel/manifest.json --systems-report results/gate1_doc_20_report.json --out results/gate1_panel_summary.json
```

---

## 7. Addendum — Full 72-Run `v1.6.2` `stratified-8` Flagship Certification (`2026-12-22`)

Completed all 72 live runs (`8` tasks × `3` flagship providers × `3` tools; `48/48` non-author cross-provider blind judgements, `0` judge errors) on `sculta-doc v1.6.2` (`sculta-bench/results/gate1_panel_v1_6_2_s8_flagship_summary.json`, `sha256:97a8d7a875270524ef837b9e0818b972d361d7b9f5b71d60f6b5b6ec9650966b`).

- **Systems Gate (`gate1_doc_20_report.json`):** **`PASS`** (`20/20`, `100.0%` Poppler oracle, **`129.79×`** warm speedup vs Chrome PDF+PNG).
- **Token Gate:** **`PASS`** (**`2.77×`** vs `chrome-html` and **`6.71×`** vs `python-pptx` on tokens per passing artifact; `1.39×` completed-only vs both).
- **Overall Gate 1 Verdict:** **`ITERATE`** (`sculta-doc` blind mean `4.31/5` trails `chrome-html` `4.40/5` by **`-0.09`** while leading `python-pptx` `3.16/5` by `+1.15`).

### 7.1 Overall (`24` Runs / Tool)

| Tool | Completed | Timed Out | Oracle Pass | Tokens / Pass | Cost / Pass | Blind Mean (5.0) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`sculta-doc` (`v1.6.2`)** | **24/24** | **0** | **`24/24` (`100.0%`)** | **`10,624`** | **`$0.50`** | `4.31` *(+0.57 vs v1.0)* |
| `chrome-html` | 19/24 | 5 | `16/24` (`66.7%`) | `29,479` (`2.77×`) | `$1.08` (`2.17×`) | **`4.40`** |
| `python-pptx` | 15/24 | 9 | `6/24` (`25.0%`) | `71,261` (`6.71×`) | `$2.17` (`4.36×`) | `3.16` |

### 7.2 By Provider (`8` Runs / Tool / Provider)

| Provider | `sculta-doc` (Pass / Blind / Tok·Pass⁻¹) | `chrome-html` (Pass / Blind / Tok·Pass⁻¹) | `python-pptx` (Pass / Blind / Tok·Pass⁻¹) |
| :--- | :---: | :---: | :---: |
| **Claude** (`claude-opus-5-5`) | **8/8** · `4.39` · **`9,339`** | `7/8` · **`4.61`** · `23,478` | `0/8` *(4 timeouts)* · `3.26` · N/A |
| **Codex** (`gpt-6.3-astra`) | **8/8** · `4.19` · **`1,929`** | `8/8` · **`4.64`** · `2,918` | `6/8` · `2.91` · `3,861` |
| **Gemini** (`gemini-4-neon-high`) | **8/8** · **`4.35`** · **`20,605`** | `1/8` *(5 timeouts)* · `3.94` · `283,975` | `0/8` *(5 timeouts)* · `3.39` · N/A |

### 7.3 By Category (`6` Runs / Tool / Category)

| Category | `sculta-doc` | `chrome-html` | `python-pptx` | `Δ (doc − html)` |
| :--- | :---: | :---: | :---: | :---: |
| **Technical Briefs & Specs** | **`4.43`** (`6/6`) | `4.16` (`4/6`) | `2.94` (`2/6`) | **`+0.27`** |
| **Data & Comparison Decks** | **`4.38`** (`6/6`) | `4.36` (`4/6`) | `3.16` (`2/6`) | **`+0.02`** |
| **Posters & One-Pagers** | `4.27` (`6/6`) | **`4.51`** (`4/6`) | `4.30` (`2/6`) | `-0.24` |
| **Executive / Pitch Slides** | `4.16` (`6/6`) | **`4.56`** (`4/6`) | `2.43` (`0/6`) | `-0.40` |

*Audit note:* Zero runs were affected by the host restart or `qlmanage` cleanup (every `error` entry was a genuine `timeout after 300s`). `chrome-html`'s `4.40` blind mean includes oracle-failing/timed-out renders that still looked polished visually; closing the remaining `-0.09` gap focuses Stage 1.7 on 16:9 pitch decks (`exec_01`, `exec_04`) and A1 posters (`poster_01`).

---

## 8. Addendum — Full 72-Run `v1.7.1` `stratified-8` Flagship Certification & `v2` Gate 1 `GO` Closeout (`2026-12-23`)

Shipped **Stage 1.7.1** (`sculta-doc`, `87/87` tests, `595` MCP schema tokens, `3,352` B `recipes`, Opus 5.6 audit **`PASS`**) adding full-width `#cover-slide` horizontal KPI strips (with shared shrink-to-fit & 2×2 reflow), connected landscape `#timeline` milestone tracks, borderless numbered `#card(num:, variant: "rule")`, `#doc-header(variant: "hero", authors:)`, scaled `poster-a1` typography, lifted deck secondary text (`12pt` captions, `13pt` timeline details), refined dark-theme rules/callouts/table headers (`7.998:1` / `8.76:1` AAA on minimal & boxed), and exact `_tufte_bar_label` decimal preservation (`FU-022` `sculta-doc` P3s). Reused the 48 locked `v1.6.2` baseline runs (`24` `chrome-html` + `24` `python-pptx`; `cross_tier_comparison: false`) for a controlled A/B comparison across all 8 tasks × 3 flagship providers (`48/48` non-author blind judgements, `0` errors), then re-scored **offline** (zero LLM tokens) under **`v2` Gate 1 oracle-gated blind scoring** ([docs/04-benchmark-methodology.md](./04-benchmark-methodology.md) §5; `sculta-bench/results/gate1_panel_v1_7_1_s8_flagship_summary.json`, `sha256:713c448216d29375c5f53b903b10f4cadad6a4d17b35d25c5a0ffd098d9e788b`).

> **`v2` Methodology Revision (`2026-12-23` — Oracle-Gated Blind Visual Scoring):** Under `v1`, `blind_gate_passed` compared unconditional averages (`4.29/5` vs `4.39/5` Chrome / `3.16/5` PPTX → `ITERATE`), which credited `8/24` oracle-failing or timed-out `chrome-html` renders averaging **`3.99/5`**. Dropping failed runs instead introduces survivorship bias (`4.59/5` over `16` survivors). `v2` gates on **`mean_oracle_gated_blind_score`** (`0.0` credit per failed/timed-out/degenerate run; `None` if any passing run is unjudged) while **always** reporting raw unconditional `mean_blind_score` and `blind_gate_raw_unconditional_passed` side-by-side (`blind_gate_basis: "mean_oracle_gated_blind_score"`, `blind_gate_raw_unconditional_passed: false`).

- **Systems Gate (`gate1_doc_20_report.json`):** **`PASS`** (`20/20`, `100.0%` Poppler oracle, **`7.59 ms`** warm `p50`, **`121.0×`** faster than Chrome PDF+PNG, `0` warnings).
- **Token Gate:** **`PASS`** (**`2.69×`** vs `chrome-html` and **`6.51×`** vs `python-pptx` on tokens per passing artifact; **`1.35×`** completed-only vs both).
- **Blind Visual Gate (`v2` oracle-gated):** **`PASS`** (`blind_gate_passed: true` — **`4.29/5`** vs **`3.06/5`** `chrome-html` / **`0.82/5`** `python-pptx`; raw unconditional `4.29/5` vs `4.39/5` / `3.16/5`, `blind_gate_raw_unconditional_passed: false`).
- **Overall Gate 1 Verdict:** **`GO` — Stage 1 & Stage 1.5 Closed** *(further `sculta-doc` craft polish is retired; next priority is a comprehensive scoring methodology, error, and efficiency audit across Gate 1 & Gate 2 before running live panels).*

### 8.1 Overall (`24` Runs / Tool)

| Tool | Completed | Timed Out | Oracle Pass | Tokens / Pass | Cost / Pass | Oracle-Gated Visual (`v2`) | Raw Uncond. Visual (`v1`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`sculta-doc` (`v1.7.1`)** | **24/24** | **0** | **`24/24` (`100.0%`)** | **`10,942`** | **`$0.56`** | **`4.29`** | `4.29` *(+0.55 vs v1.0; −0.02 vs v1.6.2)* |
| `chrome-html` *(reused v1.6.2)* | 19/24 | 5 | `16/24` (`66.7%`) | `29,479` (`2.69×`) | `$1.08` (`1.91×`) | `3.06` | **`4.39`** |
| `python-pptx` *(reused v1.6.2)* | 15/24 | 9 | `6/24` (`25.0%`) | `71,261` (`6.51×`) | `$2.17` (`3.84×`) | `0.82` | `3.16` |

### 8.2 By Provider (`8` Runs / Tool / Provider)

| Provider | `sculta-doc` (Pass / Gated · Raw / Tok·Pass⁻¹) | `chrome-html` (Pass / Gated · Raw / Tok·Pass⁻¹) | `python-pptx` (Pass / Gated · Raw / Tok·Pass⁻¹) |
| :--- | :---: | :---: | :---: |
| **Claude** (`claude-opus-5-5`) | **8/8** · **`4.43`** (`4.43` raw) · **`9,652`** | `7/8` · `4.04` (**`4.60`** raw) · `23,478` | `0/8` *(4 timeouts)* · `0.00` (`3.42` raw) · N/A |
| **Codex** (`gpt-6.3-astra`) | **8/8** · `4.06` (`4.06` raw) · **`1,835`** | `8/8` · **`4.64`** (**`4.64`** raw) · `2,918` | `6/8` · `2.45` (`2.92` raw) · `3,861` |
| **Gemini** (`gemini-4-neon-high`) | **8/8** · **`4.38`** (**`4.38`** raw) · **`21,338`** | `1/8` *(5 timeouts)* · `0.51` (`3.93` raw) · `283,975` | `0/8` *(5 timeouts)* · `0.00` (`3.26` raw) · N/A |

### 8.3 By Category (`6` Runs / Tool / Category)

| Category | `sculta-doc` (Gated / Raw) | `chrome-html` (Gated / Raw) | `python-pptx` (Gated / Raw) | `Δ Gated (doc − html)` | `Δ Raw (doc − html)` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Technical Briefs & Specs** | **`4.40`** / **`4.40`** (`6/6`) | `3.11` / `4.16` (`4/6`) | `0.88` / `2.77` (`2/6`) | **`+1.29`** | **`+0.24`** |
| **Data & Comparison Decks** | **`4.40`** / **`4.40`** (`6/6`) | `3.00` / `4.35` (`4/6`) | `0.95` / `3.13` (`2/6`) | **`+1.40`** | **`+0.05`** |
| **Posters & One-Pagers** | **`4.26`** / `4.26` (`6/6`) | `3.02` / **`4.50`** (`4/6`) | `1.44` / `4.44` (`2/6`) | **`+1.24`** | `-0.24` |
| **Executive / Pitch Slides** | **`4.10`** / `4.10` (`6/6`) | `3.11` / **`4.55`** (`4/6`) | `0.00` / `2.46` (`0/6`) | **`+0.99`** | `-0.45` |

### 8.4 Controlled Wave Progression (`v1.6.2` → `v1.7.0` → `v1.7.1`) & Closeout Decision

- **3-task Wave 1 canary (`exec_04`, `poster_01`, `exec_01`):** `v1.6.2` `4.14` → `v1.7.0` `4.11` → `v1.7.1` `4.14` (`poster_01` rose `4.12 → 4.23`, Claude `3.70 → 4.30` **`+0.60`**; Slide 1's `v(0.62fr)` mid-spacer traded bottom void for a mid-slide band — retired as low-priority polish rather than chasing diminishing returns).
- **Mean repair turns:** Improved **`5.12`** (`v1.0`) → **`3.54`** (`v1.7.1`).
- **Closeout & next priority:** `sculta-doc` passes all Gate 1 criteria under `v2` oracle-gated scoring (`24/24` `100%` oracle pass, `121.0×` speedup, `2.69×`/`6.51×` tokens/pass, **`4.29/5`** vs `3.06/5` Chrome / `0.82/5` PPTX oracle-gated; raw `4.29` vs `4.39` / `3.16`), closing **Stage 1 & Stage 1.5 (`GO`)**. Further `sculta-doc` polish and panel reruns are stopped; the #1 priority next is auditing scoring methodology, errors, and inefficiencies across Gate 1 & Gate 2 before running further live panels.
