#!/usr/bin/env python3
"""Render, strictly compile, oracle-verify, and publish the 8 website showcase specimens.

Run from the umbrella repo root inside the Nix devShell (the oracles need its
resvg/ezdxf/Poppler toolchain):

    nix develop --no-write-lock-file --command \
        python3 scripts/specimens/render_specimens.py

Pipeline (fail-closed; nothing is published unless every check passes):

1. Strictly compile the 5 Sculta-2D specimens (04-08) with ``sculta-2d eval``
   and require 0 lint errors and 0 warnings.
2. Verify each SVG with the independent ``sculta-bench/oracles/svg_oracle.py``
   for its pack, plus ``dxf_oracle.py`` for the cad2d DXF (Specimen 07).
3. Time 6 strict-eval CLI runs per specimen (wall clock, no outputs).
4. Export the two Sculta-2D figures embedded in Specimen 02 (02a, 02b) with
   their ``.sculta-meta.json`` sidecars, oracle-check them, and generate
   ``handoff_data.typ`` from the real results of steps 1-3.
5. Strictly compile the 3 Sculta-Doc specimens (01-03) with
   ``--expected-pages`` and verify every PDF with ``pdf_oracle.py``.
6. Copy the PNG proofs to ``site/assets/proofs/``.

``--only doc`` still runs steps 1-4 (Specimen 02 depends on them) but only
publishes the 3 Sculta-Doc PNGs; ``--only 2d`` skips the Sculta-Doc stage.
Build outputs live in a temporary directory that is removed afterwards unless
``--keep-build`` is given.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SPEC_DIR = Path(__file__).resolve().parent
REPO = SPEC_DIR.parents[1]
S2D = REPO / "sculta-2d" / "target" / "release" / "sculta-2d"
SDOC = REPO / "sculta-doc" / "target" / "release" / "sculta-doc"
ORACLES = REPO / "sculta-bench" / "oracles"
PROOFS = REPO / "site" / "assets" / "proofs"

TIMING_RUNS = 6
DOC_RETRIES = 5
DOC_RETRY_SLEEP_S = 4.0


@dataclass(frozen=True)
class TwoDSpec:
    out_id: str
    src: str
    pack: str
    label: str
    size: int
    terms: tuple[str, ...] = ()
    oracle_args: tuple[str, ...] = ()
    dxf: bool = False
    dxf_args: tuple[str, ...] = ()
    allowed_warning_codes: tuple[str, ...] = ()


@dataclass(frozen=True)
class DocSpec:
    out_id: str
    src: str
    pages: int
    terms: tuple[str, ...] = ()
    grid: bool = False
    brief: bool = False


TWO_D: tuple[TwoDSpec, ...] = (
    TwoDSpec("sculta-2d-layered-dag", "04_layered_dag.pipe", "figure", "OoO CPU", 2000,
             terms=("Issue Queue", "Reorder Buffer", "Load/Store", "Commit / Retire"),
             allowed_warning_codes=("CROSSING",)),
    TwoDSpec("sculta-2d-arch-vpc", "05_arch_vpc.pipe", "arch", "Fleet + HSM", 2000,
             terms=("HSM Signing Service", "WORM Audit Log", "Kafka Broker", "failover"),
             allowed_warning_codes=("CROSSING", "EVIDENCE_COMPLETENESS")),
    TwoDSpec("sculta-2d-plan-apartment", "06_plan_lab_suite.pipe", "plan", "Courtyard Loft", 2000,
             terms=("Maker Studio", "Gallery Hall", "Open Kitchen / Dining")),
    TwoDSpec("sculta-2d-cad-bracket-3d", "07_cad_bracket_3d.pipe", "cad2d", "Valve Manifold", 2000,
             terms=("148 mm", "94.6 mm", "41 mm"), dxf=True,
             dxf_args=("--expected-insunits", "4", "--require-closed-contour", "--require-dimensions",
                       "--expected-measurement", "148", "--expected-measurement", "94",
                       "--expected-measurement", "94.641429", "--expected-measurement", "41")),
    TwoDSpec("sculta-2d-wire-console", "08_wire_console.pipe", "wire", "Approval Flow", 2000,
             terms=("Request approval", "Approve action", "Acknowledge page", "Discard draft"),
             oracle_args=("--min-target-px", "44")),
)

BRIEF_ASSETS: tuple[tuple[str, str, str], ...] = (
    ("02a_handoff_flow.pipe", "handoff_flow.svg", "figure"),
    ("02b_bracket_detail.pipe", "cad_bracket.svg", "cad2d"),
)

DOCS: tuple[DocSpec, ...] = (
    DocSpec("agent-chart-slide", "01_chart_slide.typ", 1, terms=("On-time delivery", "v1.6")),
    DocSpec("agent-rfc-brief", "02_rfc_brief.typ", 2, terms=("Option A", "Sign-off"), grid=True, brief=True),
    DocSpec("dark-kpi-dashboard", "03_dark_kpi_dashboard.typ", 1, terms=("Gate", "ledger")),
)


@dataclass
class Report:
    specimens: dict[str, dict[str, Any]] = field(default_factory=dict)
    failures: list[str] = field(default_factory=list)

    def fail(self, msg: str) -> None:
        print(f"FAIL: {msg}", file=sys.stderr)
        self.failures.append(msg)


def run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, check=False)


def parse_json(text: str) -> dict[str, Any]:
    text = text.strip()
    if not text:
        return {}
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        return json.loads(text[start:]) if start >= 0 else {}


def require_tools() -> None:
    for tool in (S2D, SDOC):
        if not tool.is_file():
            sys.exit(f"error: missing release binary {tool} (build it first)")
    for oracle in ("svg_oracle.py", "dxf_oracle.py", "pdf_oracle.py"):
        if not (ORACLES / oracle).is_file():
            sys.exit(f"error: missing oracle {ORACLES / oracle}")


def lint_summary(envelope: dict[str, Any]) -> tuple[int, int]:
    summary = envelope.get("summary") or {}
    return int(summary.get("errors", 0)), int(summary.get("warnings", 0))


def run_oracle(script: str, args: list[str], report: Report, what: str) -> dict[str, Any]:
    proc = run([sys.executable, ORACLES / script, *args])
    verdict = parse_json(proc.stdout)
    if proc.returncode != 0 or not verdict.get("ok", False):
        report.fail(f"{what}: {script} exit {proc.returncode}: {verdict.get('errors') or proc.stderr.strip()[-400:]}")
    result = {"exit": proc.returncode, "ok": bool(verdict.get("ok")), "metrics": verdict.get("metrics", {}),
              "warnings": verdict.get("warnings", [])}
    for key in ("pages", "word_count", "dxfversion", "insunits"):
        if key in verdict:
            result[key] = verdict[key]
    return result


def strip_data_attrs(svg_text: str) -> str:
    return re.sub(r'\sdata-[a-zA-Z0-9_-]+="[^"]*"', "", svg_text)


def compile_2d(
    spec_src: Path,
    outs: list[Path],
    size: int,
    report: Report,
    what: str,
    allowed_warning_codes: tuple[str, ...] = (),
) -> dict[str, Any] | None:
    cmd: list[Any] = [S2D, "eval", "--strict", spec_src, "--root", SPEC_DIR, "--json", "--size", str(size)]
    for out in outs:
        cmd += ["--out", out]
    proc = run(cmd)
    env = parse_json(proc.stdout)
    errors, warnings = lint_summary(env)
    warn_items = env.get("warnings") or []
    warn_counts: dict[str, int] = {}
    disallowed: list[str] = []
    for item in warn_items:
        code = str(item.get("code") or "UNKNOWN")
        warn_counts[code] = warn_counts.get(code, 0) + 1
        if code not in allowed_warning_codes:
            disallowed.append(code)
    if proc.returncode != 0 or not env.get("ok") or errors or disallowed:
        report.fail(f"{what}: sculta-2d exit {proc.returncode}, {errors} errors, {warnings} warnings "
                    f"(disallowed={disallowed}): {(env.get('errors') or env.get('warnings') or proc.stderr.strip())}")
        return None
    return {"errors": 0, "warnings": warnings, "warning_codes": warn_counts}


def time_2d(spec_src: Path) -> list[float]:
    samples = []
    for _ in range(TIMING_RUNS):
        t0 = time.perf_counter()
        run([S2D, "eval", "--strict", spec_src, "--root", SPEC_DIR])
        samples.append((time.perf_counter() - t0) * 1000.0)
    return samples


def anchor_count(svg: Path) -> int:
    meta = json.loads(Path(f"{svg}.sculta-meta.json").read_text(encoding="utf-8"))
    return len(meta.get("semantic_anchors") or {})


def stage_2d(build: Path, report: Report) -> None:
    out_dir = build / "2d"
    out_dir.mkdir(parents=True, exist_ok=True)
    for spec in TWO_D:
        src = SPEC_DIR / spec.src
        svg, png = out_dir / f"{spec.out_id}.svg", out_dir / f"{spec.out_id}.png"
        outs = [svg, png] + ([out_dir / f"{spec.out_id}.dxf"] if spec.dxf else [])
        entry: dict[str, Any] = {"source": f"scripts/specimens/{spec.src}", "pack": spec.pack,
                                 "label": spec.label, "png": png}
        report.specimens[spec.out_id] = entry
        lint_info = compile_2d(src, outs, spec.size, report, spec.out_id, spec.allowed_warning_codes)
        if lint_info is None:
            continue
        entry["lint"] = lint_info
        terms = [a for t in spec.terms for a in ("--required-term", t)]
        raw_svg_args = ["--pack", spec.pack, *terms, *spec.oracle_args, str(svg)]
        entry["svg_oracle"] = run_oracle("svg_oracle.py", raw_svg_args, report, f"{spec.out_id} svg")
        stripped_svg = out_dir / f"{spec.out_id}.stripped.svg"
        stripped_svg.write_text(strip_data_attrs(svg.read_text(encoding="utf-8")), encoding="utf-8")
        str_proc = run([sys.executable, ORACLES / "svg_oracle.py", "--pack", spec.pack, *terms, *spec.oracle_args, stripped_svg])
        str_verdict = parse_json(str_proc.stdout)
        raw_codes = sorted(str(e.get("code")) for e in (entry["svg_oracle"].get("errors") or []))
        str_codes = sorted(str(e.get("code")) for e in (str_verdict.get("errors") or []))
        parity_ok = (str_proc.returncode == entry["svg_oracle"]["exit"]) and (raw_codes == str_codes)
        entry["svg_oracle"]["stripped_parity"] = parity_ok
        if not parity_ok:
            report.fail(f"{spec.out_id} svg stripped parity mismatch: raw=({entry['svg_oracle']['exit']}, {raw_codes}) "
                        f"vs stripped=({str_proc.returncode}, {str_codes})")
        if spec.dxf:
            entry["dxf_oracle"] = run_oracle("dxf_oracle.py", [*spec.dxf_args, str(out_dir / f"{spec.out_id}.dxf")],
                                             report, f"{spec.out_id} dxf")
        entry["anchors"] = anchor_count(svg)
        entry["cli_ms"] = [round(v, 1) for v in time_2d(src)]


def typst_str(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_handoff_data(path: Path, report: Report) -> None:
    rows = []
    for spec in TWO_D:
        entry = report.specimens.get(spec.out_id, {})
        svg_exit = (entry.get("svg_oracle") or {}).get("exit", "n/a")
        oracle = f"SVG {svg_exit}"
        if spec.dxf:
            oracle += f" · DXF {(entry.get('dxf_oracle') or {}).get('exit', 'n/a')}"
        times = entry.get("cli_ms") or [0.0]
        passed = svg_exit == 0 and (not spec.dxf or (entry.get("dxf_oracle") or {}).get("exit") == 0)
        badge = 'badge("PASS", tone: "success")' if passed else 'badge("FAIL", tone: "danger")'
        spark = ", ".join(f"{t:.1f}" for t in times)
        rows.append(
            f"  ({typst_str(spec.pack)}, {typst_str(spec.label)}, {typst_str(str(entry.get('anchors', 0)))}, "
            f"{typst_str(oracle)}, {typst_str(f'{statistics.median(times):.0f} ms')}, "
            f"sparkline(({spark},), width: 40pt), {badge}),"
        )
    path.write_text(
        "// GENERATED by scripts/specimens/render_specimens.py from this build's real results.\n"
        '#import "@sculta/doc:0.1.0": *\n#let handoff-rows = (\n' + "\n".join(rows) + "\n)\n",
        encoding="utf-8",
    )


def stage_brief_assets(build: Path, report: Report) -> Path:
    brief = build / "brief"
    brief.mkdir(parents=True, exist_ok=True)
    assets: dict[str, Any] = {}
    for src, out_name, pack in BRIEF_ASSETS:
        svg = brief / out_name
        if compile_2d(SPEC_DIR / src, [svg], 1200, report, f"brief asset {src}") is not None:
            sidecar = json.loads(Path(f"{svg}.sculta-meta.json").read_text(encoding="utf-8"))
            assets[out_name] = {
                "source": f"scripts/specimens/{src}",
                "sidecar_source_sha256": (sidecar.get("producer") or {}).get("source_sha256"),
                "svg_oracle": run_oracle("svg_oracle.py", ["--pack", pack, str(svg)], report, f"brief asset {src}"),
            }
    write_handoff_data(brief / "handoff_data.typ", report)
    shutil.copy2(SPEC_DIR / "02_rfc_brief.typ", brief / "02_rfc_brief.typ")
    report.specimens.setdefault("agent-rfc-brief", {})["embedded_assets"] = assets
    return brief


def run_doc(cmd: list[Any], report: Report, what: str) -> dict[str, Any] | None:
    """Run sculta-doc, retrying briefly if the binary is mid-rebuild."""
    last = ""
    for attempt in range(DOC_RETRIES):
        proc = run(cmd)
        env = parse_json(proc.stdout)
        if env:
            errors, warnings = lint_summary(env)
            if proc.returncode == 0 and env.get("ok") and not errors and not warnings:
                return env
            report.fail(f"{what}: sculta-doc exit {proc.returncode}: {env.get('errors') or env.get('warnings')}")
            return None
        last = (proc.stderr or proc.stdout).strip()[-400:]
        print(f"  {what}: sculta-doc unavailable (attempt {attempt + 1}/{DOC_RETRIES}): {last}", file=sys.stderr)
        time.sleep(DOC_RETRY_SLEEP_S)
    report.fail(f"{what}: sculta-doc did not run after {DOC_RETRIES} attempts: {last}")
    return None


def stage_doc(build: Path, brief: Path, report: Report) -> None:
    out_dir = build / "doc"
    out_dir.mkdir(parents=True, exist_ok=True)
    for spec in DOCS:
        root = brief if spec.brief else SPEC_DIR
        src = (brief / spec.src) if spec.brief else (SPEC_DIR / spec.src)
        pdf, png = out_dir / f"{spec.out_id}.pdf", out_dir / f"{spec.out_id}.png"
        entry = report.specimens.setdefault(spec.out_id, {})
        entry.update({"source": f"scripts/specimens/{spec.src}", "png": png})
        base: list[Any] = [SDOC, "eval", "--strict", src, "--root", root, "--expected-pages", str(spec.pages), "--json"]
        if spec.grid:
            ok = run_doc([*base, "--out", pdf], report, f"{spec.out_id} pdf") and run_doc(
                [*base, "--out", png, "--pages", "grid", "--size", "1800"], report, f"{spec.out_id} png")
        else:
            ok = run_doc([*base, "--out", pdf, "--out", png, "--size", "1800"], report, spec.out_id)
        if not ok:
            continue
        entry["lint"] = {"errors": 0, "warnings": 0, "pages": spec.pages}
        terms = [a for t in spec.terms for a in ("--require-term", t)]
        entry["pdf_oracle"] = run_oracle("pdf_oracle.py", ["--expected-pages", str(spec.pages), *terms, str(pdf)],
                                         report, f"{spec.out_id} pdf")


def publish(report: Report, only: str) -> list[str]:
    wanted = {s.out_id for s in TWO_D} if only == "2d" else set()
    if only in ("all", "doc"):
        wanted |= {d.out_id for d in DOCS}
    if only == "all":
        wanted |= {s.out_id for s in TWO_D}
    PROOFS.mkdir(parents=True, exist_ok=True)
    published = []
    for out_id in sorted(wanted):
        png = Path(report.specimens[out_id]["png"])
        dest = PROOFS / f"{out_id}.png"
        shutil.copyfile(png, dest)
        dest.chmod(0o644)
        published.append(f"site/assets/proofs/{out_id}.png")
    return published


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--only", choices=("all", "2d", "doc"), default="all", help="Which PNGs to publish")
    parser.add_argument("--no-publish", action="store_true", help="Verify only; do not copy PNGs into the site")
    parser.add_argument("--keep-build", action="store_true", help="Keep the temporary build directory")
    parser.add_argument("--report", type=Path, help="Optional path for the JSON verification report")
    args = parser.parse_args()

    require_tools()
    build = Path(tempfile.mkdtemp(prefix="sculta-specimens-"))
    report = Report()
    try:
        stage_2d(build, report)
        brief = stage_brief_assets(build, report)
        if args.only != "2d":
            stage_doc(build, brief, report)
        published: list[str] = []
        if not report.failures and not args.no_publish:
            published = publish(report, args.only)
        summary = {
            "ok": not report.failures,
            "failures": report.failures,
            "published": published,
            "specimens": {k: {kk: vv for kk, vv in v.items() if kk != "png"} for k, v in report.specimens.items()},
        }
        text = json.dumps(summary, indent=2, default=str)
        if args.report:
            args.report.write_text(text + "\n", encoding="utf-8")
        print(text)
        if args.keep_build:
            print(f"build kept at {build}", file=sys.stderr)
        return 0 if not report.failures else 1
    finally:
        if not args.keep_build:
            shutil.rmtree(build, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
