#!/usr/bin/env python3
"""Generate site/data/status.json from live Git metadata, canonical briefs, and benchmark JSONs.

Zero external dependencies (Python 3 stdlib only). Re-run via `make sync-site`.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ORG_URL = "https://github.com/sculta-variants"
SITE_URL = "https://sculta-variants.github.io/"


def _git_meta(repo_path: Path) -> dict[str, str]:
    if not repo_path.exists():
        return {"sha": "", "short_sha": "", "date": "", "subject": ""}
    try:
        out = subprocess.check_output(
            ["git", "-C", str(repo_path), "log", "-1", "--format=%H%x1f%h%x1f%cs%x1f%s"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        sha, short_sha, date, subject = out.split("\x1f", 3)
        return {"sha": sha, "short_sha": short_sha, "date": date, "subject": subject}
    except Exception:
        return {"sha": "", "short_sha": "", "date": "", "subject": ""}


def _read_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def _build_repos() -> list[dict[str, str]]:
    specs = [
        ("sculta-variants", ROOT, "Umbrella repo, architecture charter, stage briefs & benchmark reports"),
        ("sculta-core", ROOT / "sculta-core", "Shared Rust protocol crates (tx, lint, meta, proof, mcp)"),
        ("sculta-doc", ROOT / "sculta-doc", "Stage 1 Typst host, @sculta/doc:0.1.0 stdlib, CLI & MCP server"),
        ("sculta-bench", ROOT / "sculta-bench", "Independent Poppler/OOXML oracles & Gate benchmark harnesses"),
        ("sculta-variants.github.io", ROOT / "site", "Zero-build public status, benchmarks & variant showcase site"),
    ]
    repos = []
    for name, path, role in specs:
        meta = _git_meta(path)
        repos.append(
            {
                "name": name,
                "url": f"{ORG_URL}/{name}",
                "role": role,
                **meta,
            }
        )
    return repos


def _build_benchmarks() -> dict[str, Any]:
    results_dir = ROOT / "sculta-bench" / "results"
    sys_report = _read_json(results_dir / "gate1_doc_20_report.json")
    doc_bench = _read_json(results_dir / "sculta_doc_bench.json")
    panel_v1 = _read_json(results_dir / "gate1_panel_summary.json")
    panel_canary = _read_json(results_dir / "gate1_panel_v1_5_canary_summary.json")
    panel_v15 = _read_json(results_dir / "gate1_panel_v1_5_summary.json")

    systems_block: dict[str, Any] | None = None
    if sys_report and "summary" in sys_report:
        s = sys_report["summary"]
        categories: dict[str, list[dict[str, Any]]] = {}
        for task in sys_report.get("tasks", []):
            categories.setdefault(task["category"], []).append(task)
        per_category = []
        for cat, items in categories.items():
            sc_p50 = sorted(t["sculta_doc"]["warm_p50_ms"] for t in items)
            ch_p50 = sorted(t["chrome_html_pdf"]["pdf_plus_png_p50_ms"] for t in items)
            mid = len(items) // 2
            per_category.append(
                {
                    "category": cat,
                    "tasks": len(items),
                    "sculta_warm_med_ms": round(sc_p50[mid], 2),
                    "chrome_pdf_png_med_ms": round(ch_p50[mid], 2),
                    "sculta_oracle_passed": sum(1 for t in items if t["sculta_doc"]["oracle_ok"]),
                    "chrome_oracle_passed": sum(
                        1 for t in items if t["chrome_html_pdf"]["oracle_ok"]
                    ),
                    "pptx_oracle_passed": sum(1 for t in items if t["python_pptx"]["oracle_ok"]),
                }
            )
        systems_block = {
            "suite": sys_report.get("suite"),
            "version": sys_report.get("version"),
            "environment": sys_report.get("environment", {}),
            "summary": s,
            "sculta_doc_bench": {
                "warm_p50_ms": doc_bench.get("warm_p50_ms"),
                "warm_p95_ms": doc_bench.get("warm_p95_ms"),
                "internal_passed": doc_bench.get("internal_passed"),
                "oracle_passed": doc_bench.get("oracle_passed"),
                "tasks_total": doc_bench.get("tasks_total"),
            }
            if doc_bench
            else None,
            "per_category": per_category,
        }

    # Historical Gate 1 v1.0 systems snapshot recorded in docs/05-gate1-benchmark-report.md
    gate1_v1_systems_note = {
        "warm_p50_ms": 4.19,
        "chrome_pdf_plus_png_p50_ms": 898.83,
        "speedup_vs_chrome_pdf_plus_png": 214.53,
        "mcp_schema_tokens": 591,
        "note": "Recorded before Stage 1.5 labeled SVG/dark assets & upgraded @sculta/doc defaults.",
    }

    return {
        "original_sculta_vs_blender": {
            "source_url": "https://github.com/wrong-nebula/sculta",
            "baseline": "Headless Blender 5.3 (bpy)",
            "scope": "12 recent models across 9 labs (67 paired trials + 8-model cold eval suite)",
            "cold_eval_ms": {"sculta": 15.3, "baseline": 1306.8, "ratio": 85.4},
            "pass_rate_pct": {"sculta_low": 95.5, "sculta_high": 100.0, "baseline": 79.1, "delta_pp": 16.4},
            "completion_tokens_ratio": 3.49,
            "peak_rss_mb": {"sculta_low": 6.1, "sculta_high": 13.5, "baseline": 223.0},
            "binary_mb": {"sculta": 1.7, "baseline": 953.0},
            "mcp_schema_tokens": 900,
        },
        "gate1_v1_systems_snapshot": gate1_v1_systems_note,
        "gate1_systems": systems_block,
        "gate1_live_panel_v1_0": panel_v1,
        "gate1_live_panel_v1_5_canary": panel_canary,
        "gate1_live_panel_v1_5": panel_v15,
        "gate1_live_panel_v1_5_status": (
            "complete"
            if panel_v15
            else ("canary_complete" if panel_canary else "in_progress")
        ),
    }


def _build_stages(benchmarks: dict[str, Any]) -> list[dict[str, Any]]:
    panel_v15 = benchmarks.get("gate1_live_panel_v1_5")
    panel_canary = benchmarks.get("gate1_live_panel_v1_5_canary")
    if panel_v15:
        s15_status = str(panel_v15.get("overall_gate1_status") or panel_v15.get("gate_status") or "COMPLETE")
        s15_state = "done" if s15_status == "GO" else "iterate"
        s15_detail = (
            f"72-run v1.5 re-benchmark complete ({s15_status}); "
            "correctness contracts, 4 WCAG-AA themes, recipes, and labeled assets shipped."
        )
    elif panel_canary:
        c_status = str(panel_canary.get("overall_gate1_status") or panel_canary.get("gate_status") or "COMPLETE")
        s15_status = f"Canary {c_status}"
        s15_state = "done" if c_status == "GO" else ("iterate" if c_status == "ITERATE" else "active")
        sc = (panel_canary.get("tools") or {}).get("sculta-doc") or {}
        pass_pct = sc.get("pass_rate_pct")
        repair = sc.get("mean_repair_turns")
        blind = sc.get("mean_blind_score")
        parts = []
        if pass_pct is not None:
            parts.append(f"{pass_pct:.2f}% oracle pass")
        if repair is not None:
            parts.append(f"{repair:.2f} repair turns")
        if blind is not None:
            parts.append(f"blind {blind:.2f}/5")
        summary_tail = f" ({', '.join(parts)})" if parts else ""
        s15_detail = (
            f"smoke-3 canary finished ({c_status}){summary_tail}; evaluating GO-trajectory "
            "thresholds before the 72-run panel."
        )
    else:
        s15_status = "Canary running"
        s15_state = "active"
        s15_detail = (
            "All Stage 1.5 engineering shipped (semantic page ownership, strict export parity, "
            "4 WCAG-AA themes, new primitives, recipes, labeled light/dark assets). "
            "smoke-3 live canary (27 runs + 18 blind verdicts) is currently running."
        )

    return [
        {
            "id": "stage-0",
            "label": "Stage 0",
            "title": "Shared Protocol Foundation",
            "modules": ["sculta-core", "sculta-bench"],
            "status": "Complete",
            "state": "done",
            "detail": (
                "6-crate Rust foundation (tx, lint, meta, proof, mcp, core), standardized exit codes "
                "(0/1/2/3), silent-when-clean lint envelope, and Poppler/OOXML external oracles."
            ),
        },
        {
            "id": "stage-1",
            "label": "Stage 1",
            "title": "Sculta-Doc v1.0 & Gate 1",
            "modules": ["sculta-doc"],
            "status": "Systems PASS · Panel ITERATE",
            "state": "iterate",
            "detail": (
                "v1.0 systems snapshot passed 20/20 at 4.19 ms warm MCP (214.5x vs Chrome PDF+PNG); "
                "later v1.5 systems run with labeled SVG/dark assets measured 4.75 ms (200.3x). "
                "72-run live 3-provider panel hit 95.83% oracle pass with 0/24 timeouts and "
                "2.33x–4.38x fewer tokens per passing artifact, but flagged raw repair turns (1.07x) "
                "and blind aesthetics (3.74 vs Chrome 4.39)."
            ),
        },
        {
            "id": "stage-1-5",
            "label": "Stage 1.5",
            "title": "Correctness, Craft & Ergonomics",
            "modules": ["sculta-doc", "sculta-bench"],
            "status": s15_status,
            "state": s15_state,
            "detail": s15_detail,
        },
        {
            "id": "stage-2",
            "label": "Stage 2",
            "title": "Sculta-2D & Shared 2D Crates",
            "modules": ["sculta-2d"],
            "status": "Queued (behind Gate 1 GO)",
            "state": "queued",
            "detail": (
                "Flagship pure-Rust constraint solver, orthogonal router (sculta-route), glyph-aware "
                "Scene IR (sculta-scene2d), and 5 domain packs (figure, arch, plan, cad2d, wire)."
            ),
        },
        {
            "id": "stage-3",
            "label": "Stage 3",
            "title": "Compounding Verticals & Pipeline Stages",
            "modules": [
                "sculta-eda",
                "sculta-motion",
                "sculta-viz",
                "sculta-img",
                "sculta-audio",
                "sculta-stage",
                "sculta-slice",
            ],
            "status": "Specified",
            "state": "planned",
            "detail": (
                "Portfolio briefs complete for EDA, Motion, Viz, Img, Audio, 3D Staging (Stage 3D), "
                "and closed-snapshot SQL slicing — reusing sculta-core, sculta-scene2d, and sculta-route."
            ),
        },
    ]


def _build_variants() -> list[dict[str, Any]]:
    doc_base = f"{ORG_URL}/sculta-variants/blob/main/docs"
    return [
        {
            "id": "sculta-core",
            "name": "sculta-core",
            "stage": "Stage 0",
            "status": "Shipped",
            "state": "done",
            "role": "Shared Rust protocol workspace powering every variant",
            "replaces": "Ad-hoc per-tool MCP servers, inconsistent errors, and unverified outputs",
            "tier": "Foundation",
            "language_stack": "Rust workspace (6 crates: sculta-tx, sculta-lint, sculta-meta, sculta-proof, sculta-mcp, sculta-core)",
            "summary": (
                "Defines the uniform 4-tool MCP loop (eval, inspect, tx, export), copy-on-write "
                "rollback stack, canonical DiagnosticCode registry, silent-when-clean lint envelope, "
                "CPU PNG contact-sheet compositor, and .sculta-meta.json / .sculta-lock.json schemas."
            ),
            "use_cases": [
                "Give any new Sculta-* tool atomic rollback on exit codes 1 and 3 with zero boilerplate.",
                "Keep initial MCP tool schemas strictly under 1,000 tokens with lazy inspect(topic=...) docs.",
                "Compose multi-page or multi-view inline PNG proof contact sheets on CPU without GPUs.",
                "Exchange bounds, semantic anchors, palette tokens, and version locks across tools via sidecars.",
            ],
            "example_snippet": (
                '{\n'
                '  "ok": true,\n'
                '  "strict_failed": false,\n'
                '  "summary": {\n'
                '    "errors": 0,\n'
                '    "warnings": 0\n'
                '  }\n'
                '}'
            ),
            "killer_lints": ["R-tree overlap queries", "WCAG 2.1 luminance contrast math", "SHA-256 version lock drift"],
            "handoffs": "Owns .sculta-meta.json (schema_version 1.0) and .sculta-lock.json consumed suite-wide.",
            "amputations": ["No domain-specific rendering kernels", "No network/runtime side-effect orchestration"],
            "gate_threshold": "100% unit tests + clippy clean + <1,000 MCP schema tokens enforced in CI.",
            "repo_url": f"{ORG_URL}/sculta-core",
            "doc_url": f"{doc_base}/00-suite-charter.md",
        },
        {
            "id": "sculta-doc",
            "name": "Sculta-Doc",
            "stage": "Stage 1 / 1.5",
            "status": "Active · Re-benchmarking",
            "state": "active",
            "role": "Decks, technical briefs, RFCs & A1 conference posters",
            "replaces": "python-pptx pixel math, LaTeX boilerplate, Marp & headless Chrome HTML→PDF",
            "tier": "Tier 2 · Typst + @sculta/doc:0.1.0",
            "language_stack": "Pure-Rust Typst 0.15.1 + bundled OFL fonts (IBM Plex Sans/Serif, JetBrains Mono) + Frame-tree linter",
            "summary": (
                "Compiles native Typst in memory in ~4–5 ms warm MCP, traversing resolved Frame trees "
                "directly to catch overflow, collisions, slide spills, WCAG contrast defects, DPI/aspect "
                "issues, and version-lock drift before rendering an inline PNG proof grid."
            ),
            "use_cases": [
                "Generate 16:9 or 4:3 pitch, launch, and lab-update decks with #cover-slide, #bar-chart, #timeline, and bottom-pinned footers.",
                "Author 2-page RFCs, incident postmortems, and hardware BOM specs in Letter/A4 with zero orphan headings or raw-code collisions.",
                "Produce single-sheet A1 conference posters enforcing 14pt typography floors and single_sheet page ownership.",
                "Finalize immutable release one-pagers locked to a pinned UTC date and SHA-256 asset digest via sculta-doc finalize.",
            ],
            "example_snippet": (
                '#import "@sculta/doc:0.1.0": *\n'
                '#doc-setup(\n'
                '  format: "deck-16x9",\n'
                '  theme: "slate-light",\n'
                ')[\n'
                '  #cover-slide(title: "Gate 1")\n'
                '  #slide(title: "Latency")[\n'
                '    #bar-chart(items: (\n'
                '      (\n'
                '        label: "Sculta-Doc",\n'
                '        value: 4.8,\n'
                '        display: "4.8 ms",\n'
                '        tone: "success",\n'
                '      ),\n'
                '    ))\n'
                '  ]\n'
                ']'
            ),
            "killer_lints": ["OVERFLOW (+ slide/poster spill)", "COLLISION", "CONTRAST (hybrid vector + p10 raster)", "TYPOGRAPHY (+ literal \\$ warning)", "ALIGNMENT", "ASSET_INTEGRITY", "REPRODUCIBILITY"],
            "handoffs": "Consumes upstream .svg/.png + .sculta-meta.json via #figure-ref; exports deterministic .pdf/.svg/.png + sidecars.",
            "amputations": ["No lossless .pptx/.docx/.indd round-tripping", "No network @preview/* fetching", "No slide animations (owned by Sculta-Motion)"],
            "gate_threshold": ">= 50x vs Chrome PDF+PNG, >= 2.0x fewer tokens, >= 95% independent oracle pass, blind score >= baseline.",
            "repo_url": f"{ORG_URL}/sculta-doc",
            "doc_url": f"{doc_base}/01-sculta-doc-brief.md",
        },
        {
            "id": "sculta-2d",
            "name": "Sculta-2D",
            "stage": "Stage 2",
            "status": "Queued (Gate 1 GO)",
            "state": "queued",
            "role": "Constraint-driven technical figures, architecture, plans, 2D CAD & wireframes",
            "replaces": "Raw LLM SVG/TikZ coordinate guessing, rigid Mermaid/Graphviz & GUI CAD scripting",
            "tier": "Tier 3 · Minimal Sculta-Pipe 2D DSL",
            "language_stack": "Pure Rust split into sculta-scene2d, sculta-route (Sugiyama + Hanan A*), and sculta-2d (5 packs)",
            "summary": (
                "Measures glyph bounds with cosmic-text before solving linear relational constraints, "
                "routes obstacle-avoiding orthogonal connectors, and places collision-free labels via "
                "rstar across one shared kernel serving five vertical packs."
            ),
            "use_cases": [
                "figure: FSMs, memory hierarchies, optical ray paths, and scientific block schematics with zero line-over-label collisions.",
                "arch: Cloud VPCs, trust boundaries, queues, and auth flows checked for unencrypted cross-boundary edges and SPOFs.",
                "plan: Floor plans, maker workshops, and server rooms verified by BFS egress reachability, door swings, and aisle clearance.",
                "cad2d & wire: Dimensioned R2010 DXF brackets (importing 3D sculta projections) and responsive UI wireframes with >=44pt targets.",
            ],
            "example_snippet": (
                'pack("arch")\n'
                'net = zone("VPC", trust="internal") {\n'
                '  api = service("Ingress API")\n'
                '  q = queue("Job Queue")\n'
                '    | east_of(api, gap=64)\n'
                '}\n'
                'route(\n'
                '  api.east -> q.west,\n'
                '  label="Enqueue",\n'
                ')'
            ),
            "killer_lints": ["OVERCONSTRAINED (line-attributed)", "COLLISION & NEAR_GAP", "UNCONNECTED", "CROSSING", "CLEARANCE & BFS egress", "DXF closure"],
            "handoffs": "Consumes orthographic SVGs + anchors from 3D sculta; exports .svg/.dxf/.pdf/.png + .sculta-meta.json for Doc & Motion.",
            "amputations": ["No expressive character/artistic illustration", "No legacy .dwg/.ai/.fig round-tripping", "No interactive canvas GUI"],
            "gate_threshold": "< 5% structural defect rate across 25 tasks, >= 3.0x fewer repair turns vs raw SVG, < 50 ms warm p50.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/02-sculta-2d-brief.md",
        },
        {
            "id": "sculta-eda",
            "name": "Sculta-EDA",
            "stage": "Stage 3",
            "status": "Specified",
            "state": "planned",
            "role": "Headless schematics & PCB layout synthesis",
            "replaces": "Raw KiCad S-expression UUID/coordinate editing & fragile GUI EDA scripting",
            "tier": "Tier 3 · Symbolic Netlist + Constraint DSL",
            "language_stack": "Reuses sculta-core, sculta-scene2d & sculta-route; verified by stock kicad-cli",
            "summary": (
                "Replaces manual pin coordinates and UUID plumbing with symbolic pin-to-net chains, "
                "decoupling constraints, differential pairs, and deterministic ERC/DRC checks exported "
                "directly to native KiCad and Gerber/Excellon fabrication files."
            ),
            "use_cases": [
                "Wire MCU, USB-C, and buck-regulator schematics with automatic voltage-domain and pullup checks.",
                "Enforce decoupling capacitor pin-distance budgets and 90-ohm USB differential pairs declaratively.",
                "Export keepouts_3d sidecars so 3D sculta cuts matching enclosure apertures automatically.",
            ],
            "example_snippet": (
                'mcu.TX -> shift.A1\n'
                '  | pullup(10k, rail="3V3")\n'
                'decouple(\n'
                '  cap=100nF, pin=mcu.VDD,\n'
                '  max_dist=3mm,\n'
                ')\n'
                'diff_pair(usb.DP, usb.DM, z0=90ohm)'
            ),
            "killer_lints": ["ERC_ERROR (shorts, floating inputs, 5V->3.3V)", "DRC_ERROR (clearance, ampacity, keepouts)", "UNCONNECTED nets"],
            "handoffs": "Exports .kicad_sch/.kicad_pcb, Gerbers, SPICE netlist, and .sculta-meta.json keepouts_3d to 3D sculta.",
            "amputations": ["No SPICE transient or RF EM field simulation", "No proprietary Altium/OrCAD binary import"],
            "gate_threshold": "100% ERC/DRC pass validated independently by kicad-cli across 15 reference boards.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#1-sculta-eda--schematics--pcb-layouts-high-moat-vertical",
        },
        {
            "id": "sculta-motion",
            "name": "Sculta-Motion",
            "stage": "Stage 3",
            "status": "Specified",
            "state": "planned",
            "role": "Technical explainers, algorithm animations & data video",
            "replaces": "Slow Python/LaTeX Manim renders, Chromium Remotion & After Effects scripts",
            "tier": "Tier 3 · Scene-Graph + Timeline Pipe DSL",
            "language_stack": "Reuses sculta-core + sculta-scene2d + multi-threaded Rayon tiny-skia/resvg frame pipeline",
            "summary": (
                "Animates semantic actors imported from Sculta-2D/Viz/Img across declarative timelines, "
                "linting spatio-temporal collisions, reading-speed dwell times, and contrast across "
                "every transition while returning millisecond filmstrip PNG proofs."
            ),
            "use_cases": [
                "Turn an architecture SVG from Sculta-2D into a narrated explainer highlighting each request path.",
                "Sync visual cuts and caption dwell cues to timing_cues emitted by Sculta-Audio.",
                "Catch unreadable flashing text (< 180 WPM dwell) and teleporting elements before rendering MP4.",
            ],
            "example_snippet": (
                'scene = import("arch.svg")\n'
                'scene.ingress_gateway\n'
                '  | enter(0s..0.4s, ease="cubic_out")\n'
                'caption(\n'
                '  "Encrypted in transit",\n'
                '  dwell_at=beat("beat_02"),\n'
                ')'
            ),
            "killer_lints": ["TIMING (reading-speed dwell & teleports)", "COLLISION / CLIPPING across t", "CONTRAST across fades"],
            "handoffs": "Consumes 2D/Viz/Img .sculta-meta.json actors & Audio timing_cues; exports .mp4/.webm/.gif/Lottie JSON.",
            "amputations": ["No 3D character rigging or VFX compositing", "No NLE editing of raw multi-cam footage"],
            "gate_threshold": "> 20x faster filmstrip proof vs Manim/Remotion, 0 spatio-temporal defects across 15 explainers.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#2-sculta-motion--technical-explainers--data-video-high-moat-vertical",
        },
        {
            "id": "sculta-viz",
            "name": "Sculta-Viz",
            "stage": "Stage 3",
            "status": "Specified",
            "state": "planned",
            "role": "Linted data visualization & statistical graphics",
            "replaces": "Trial-and-error Matplotlib/Seaborn scripts with colliding ticks & truncated legends",
            "tier": "Tier 1 · Wraps Vega-Lite JSON directly",
            "language_stack": "Vega-Lite JSON + semantic callout overlay + sculta-scene2d rstar/SVG/PNG pipeline",
            "summary": (
                "Adds zero new chart syntax — wraps pretrained Vega-Lite directly with millisecond "
                "tick-overlap checks, colorblind Delta-E2000 safety audits, and statistical honesty "
                "warnings (non-zero bar baselines, dual-axis distortion, missing units)."
            ),
            "use_cases": [
                "Produce publication-clean benchmark plots directly from sculta-slice CSV/Parquet outputs.",
                "Verify categorical palettes remain distinguishable under simulated deuteranopia/protanopia.",
                "Export semantic_anchors per series and peak callout for Sculta-Doc plates and Sculta-Motion.",
            ],
            "example_snippet": (
                '{\n'
                '  "mark": "bar",\n'
                '  "encoding": {\n'
                '    "x": { "field": "tool" },\n'
                '    "y": { "field": "ms" }\n'
                '  }\n'
                '}\n'
                '// + annotate(peak(s), "Baseline")'
            ),
            "killer_lints": ["OCCLUSION (tick/label/overplot)", "CLIPPING", "CONTRAST & colorblind ΔE2000", "Statistical honesty warnings"],
            "handoffs": "Consumes tidy tables from sculta-slice; exports .svg/.png/.html + .sculta-meta.json to Doc & Motion.",
            "amputations": ["No bespoke custom infographics (use Sculta-2D)", "No live BI dashboard server"],
            "gate_threshold": "< 2% label/legend occlusion or clipping across 25 messy chart tasks.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#3-sculta-viz--linted-data-visualization--cartography-quick-stage-accelerator",
        },
        {
            "id": "sculta-img",
            "name": "Sculta-Img",
            "stage": "Stage 3",
            "status": "Specified",
            "state": "planned",
            "role": "Deterministic image pipelines, device mockups & PBR textures",
            "replaces": "Brittle ImageMagick/PIL scripts & Photoshop batch actions",
            "tier": "Tier 3 · Linear/DAG Image Pipe DSL",
            "language_stack": "Pure Rust (sculta-core + image + tiny-skia + cosmic-text + WCAG patch sampler)",
            "summary": (
                "Deterministic post-stage for upstream photos or generated art: crops, frames device "
                "mockups, packs sprite atlases, derives normal/ORM maps, and verifies tile seams, "
                "alpha fringing, and pixel-level overlay WCAG contrast."
            ),
            "use_cases": [
                "Generate seamless tileable PBR texture packs (albedo, normal, ORM) for 3D sculta scenes.",
                "Batch-render launch screenshots inside framed devices with contrast-checked text badges.",
                "Pack game/UI sprite atlases with bleed padding verification and safe-zone metadata.",
            ],
            "example_snippet": (
                'load("hero.png")\n'
                '  | crop(aspect="16:9",\n'
                '         focus="center")\n'
                '  | frame(device="laptop",\n'
                '          theme="dark")\n'
                '  | badge("v1.5",\n'
                '          anchor="top_right")'
            ),
            "killer_lints": ["SEAM_DISCONTINUITY", "CLIPPING & alpha halo", "CONTRAST under badges", "Normal-map unit-norm & OpenGL/DX Y-flip"],
            "handoffs": "Exports .png/.webp/.exr/.ktx2 + atlas JSON + .sculta-meta.json safe_zones/PBR metadata.",
            "amputations": ["No subjective photo retouching, object removal, or generative inpainting"],
            "gate_threshold": "100% seam/normal/contrast pass + 10x speedup vs ImageMagick/headless-browser pipelines.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#4-sculta-img--deterministic-image-pipelines-mockups--pbr-textures-pipeline-stage",
        },
        {
            "id": "sculta-audio",
            "name": "Sculta-Audio",
            "stage": "Stage 3",
            "status": "Specified",
            "state": "planned",
            "role": "Headless DSP synthesis, sound design & loudness mastering",
            "replaces": "Heavyweight DAWs & cryptic FFmpeg filter_complex strings",
            "tier": "Tier 3 · Left-to-Right DSP Signal-Chain DSL",
            "language_stack": "Pure Rust DSP + ITU-R BS.1770 metering + inline waveform/spectrogram PNG proof",
            "summary": (
                "Synthesizes SFX and masters narration/music stems deterministically, catching "
                "inter-sample peaks, LUFS drift, mono phase cancellation, splice clicks, and "
                "1–4 kHz speech masking before writing delivery WAV/FLAC files."
            ),
            "use_cases": [
                "Master recorded narration + ducked music beds to -14 LUFS web / -16 LUFS podcast specs.",
                "Synthesize clean procedural UI clicks, alerts, and explainer SFX without DAW licenses.",
                "Emit beat and ducking onset timing_cues so Sculta-Motion locks animations cleanly to audio.",
            ],
            "example_snippet": (
                'stem("voice", path="raw_vo.wav")\n'
                '  | highpass(80Hz) | deess()\n'
                '  | comp(ratio=3.0)\n'
                '  | duck(bed="music", by=-6dB)\n'
                '  | master(\n'
                '      target=-14LUFS,\n'
                '      ceiling=-1.0dBTP,\n'
                '    )'
            ),
            "killer_lints": ["CLIPPING (> -1.0 dBTP)", "LOUDNESS (ITU-R BS.1770 LUFS)", "PHASE (mono fold-down)", "TIMING (splice clicks & masking)"],
            "handoffs": "Exports 24-bit/48kHz .wav/.flac/.ogg/.midi + .sculta-meta.json timing_cues for Sculta-Motion.",
            "amputations": ["No live MIDI performance recording", "No third-party VST3/AU plugin hosting in v1"],
            "gate_threshold": "0 clipping/DC/splice/LUFS defects across 15 mixing/synth tasks + verified Motion sync.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#5-sculta-audio--headless-dsp-sound-design--mastering-pipeline-stage--vertical",
        },
        {
            "id": "sculta-stage",
            "name": "Sculta-Stage",
            "stage": "Stage 3D",
            "status": "Specified",
            "state": "planned",
            "role": "Headless 3D staging, semantic framing & atlas choreography",
            "replaces": "Manual (x,y,z) camera/marker guesswork & slow headless-WebGL authoring loops",
            "tier": "Tier 2 · Manifest + Zero-Rust Adapter Ladder",
            "language_stack": "sculta-stage.json + optional stdin/stdout ingest hook + CPU z-buffer rasterizer + sculta-scene2d/route",
            "summary": (
                "Solves teaching camera poses, cutaways, surface-snapped markers, and projected 2D "
                "callout labels over static 3D CAD or anatomical atlas scenes without forcing host "
                "repos to abandon their YAML/JSON schemas or write Rust."
            ),
            "use_cases": [
                "cad: Frame exploded product assemblies from 3D sculta .glb exports across wide and compact viewports.",
                "anatomy: Stage non-diagnostic neuroscience atlases (RAS/LPS, midsagittal cutaways, tractography endpoints).",
                "Zero-Rust adoption: Start with sculta-stage.json (Tier 0) or plug in a ~60-LOC Node/Python/Go ingest hook (Tier 1).",
            ],
            "example_snippet": (
                'frame(\n'
                '  teaching=["hippocampus", "fornix"],\n'
                '  context=["cortex"],\n'
                '  view="oblique-posterior",\n'
                '  margin=0.12,\n'
                '  viewports=["wide", "compact"],\n'
                ')'
            ),
            "killer_lints": ["CLIPPING (multi-viewport)", "OCCLUSION (CPU z-buffer)", "COLLISION & CROSSING (2D labels)", "NEAR_GAP / surface snap", "UNCONNECTED bundles", "CONTRAST & TIMING"],
            "handoffs": "Exports contact sheets, static plates, suggested_fix camera JSON, and projected 2D anchors to 2D/Doc/Motion.",
            "amputations": ["Strictly non-diagnostic (no clinical DICOM/PACS)", "No ML segmentation or CSG modeling", "No WebGL runtime (host viewer stays oracle)"],
            "gate_threshold": ">= 95% pass rate vs headless WebGL/Playwright oracle across 15 scenes, > 25x faster proof.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#6-sculta-stage--headless-3d-staging-framing--domain-atlas-choreography-stage-3d",
        },
        {
            "id": "sculta-slice",
            "name": "sculta-slice",
            "stage": "Stage 3 (Appendix)",
            "status": "Specified",
            "state": "planned",
            "role": "Read-only closed-snapshot data slicer for Viz & Doc",
            "replaces": "Unbounded raw table dumps & ad-hoc notebook slicing scripts",
            "tier": "Tier 1 · Wraps DuckDB / SQLite SQL directly",
            "language_stack": "DuckDB / SQLite read-only SQL + schema/null/orphan lints + .sculta-meta.json",
            "summary": (
                "Treats frozen local snapshots (.duckdb, .sqlite, .parquet, static JSON-LD) as "
                "closed-world sources: inspect returns compressed schema skeletons and join paths, "
                "while strict eval enforces non-empty outputs, non-null keys, and row caps."
            ),
            "use_cases": [
                "Explore large local benchmark or telemetry Parquet snapshots without blowing agent context.",
                "Track reproducible named working sets across multi-step analytical queries with tx breadcrumbs.",
                "Pipe tidy CSV/Parquet slices + schema metadata straight into Sculta-Viz charts or Sculta-Doc tables.",
            ],
            "example_snippet": "SELECT tool, median(warm_ms) AS p50_ms\nFROM runs\nGROUP BY tool\nORDER BY p50_ms ASC LIMIT 10;",
            "killer_lints": ["Null/orphan FK profile", "Empty-result strict guard", "Explicit row-cap guard"],
            "handoffs": "Exports CSV/Parquet slices + .sculta-meta.json schema metadata directly into Sculta-Viz & Sculta-Doc.",
            "amputations": ["Closed local snapshots only (no live networked databases or open-world scraping)"],
            "gate_threshold": "Optional connector verified end-to-end feeding Sculta-Viz and Sculta-Doc tables.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#appendix-optional-closed-snapshot-data-slicer-sculta-slice-connector",
        },
    ]


def _build_protocol() -> dict[str, Any]:
    return {
        "mechanisms": [
            {"title": "Tiny MCP surface", "detail": "4 flat verbs (<1,000 schema tokens total); docs load lazily via inspect(topic=...)."},
            {"title": "Semantic addressing", "detail": "Targets intrinsic roles (top_rim, card_metrics, east_of) instead of raw coordinates or UUIDs."},
            {"title": "CoW transactions", "detail": "strict=true rolls back state atomically in milliseconds on syntax or lint errors."},
            {"title": "Zero-ML structural lint", "detail": "Mathematically decidable checks run in milliseconds; clean runs emit minimal tokens."},
            {"title": "CPU PNG proof grids", "detail": "Inline contact sheets verify layout without launching a browser or GPU window."},
            {"title": "80/20 scope amputation", "detail": "Refuses legacy round-tripping, GUIs, and subjective retouching to protect determinism."},
        ],
        "verbs": [
            {"name": "eval", "role": "Compile source against CoW state, lint, optionally export + inline PNG proof."},
            {"name": "inspect", "role": "Read metrics, lint diagnostics, anchors, or lazy topic docs without mutating state."},
            {"name": "tx", "role": "checkpoint | rollback | undo | reset | finalize immutable version locks."},
            {"name": "export", "role": "Emit verified artifacts (.pdf/.svg/.png/.wav/.step) + .sculta-meta.json sidecar."},
        ],
        "exit_codes": [
            {"code": "0", "meaning": "Success (clean; warnings allowed)", "effect": "Committed"},
            {"code": "1", "meaning": "Syntax, eval, or domain kernel failure", "effect": "Rolled back (strict)"},
            {"code": "2", "meaning": "CLI usage, missing file, or I/O error", "effect": "No state change"},
            {"code": "3", "meaning": "Strict deterministic lint failure", "effect": "Rolled back (strict)"},
        ],
        "tiers": [
            {"tier": "Tier 1", "strategy": "Wrap pretrained DSL", "examples": "Sculta-Viz (Vega-Lite), sculta-slice (DuckDB SQL)"},
            {"tier": "Tier 2", "strategy": "Pretrained DSL + semantic stdlib", "examples": "Sculta-Doc (Typst + @sculta/doc), Sculta-Stage (manifest + adapter)"},
            {"tier": "Tier 3", "strategy": "Minimal Sculta-Pipe DSL", "examples": "Sculta-2D, Sculta-EDA, Sculta-Motion, Sculta-Img, Sculta-Audio"},
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync sculta-variants GitHub Pages data JSON")
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "site" / "data" / "status.json",
        help="Output path for generated status.json",
    )
    args = parser.parse_args()

    benchmarks = _build_benchmarks()
    payload = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "org_name": "sculta-variants",
        "org_url": ORG_URL,
        "site_url": SITE_URL,
        "license": "AGPL-3.0-only",
        "repos": _build_repos(),
        "stages": _build_stages(benchmarks),
        "protocol": _build_protocol(),
        "benchmarks": benchmarks,
        "variants": _build_variants(),
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.out} ({len(payload['variants'])} variants, {len(payload['stages'])} stages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
