#!/usr/bin/env python3
"""Generate site/data/status.json from live Git metadata, canonical briefs, and benchmark JSONs.

Zero external dependencies (Python 3 stdlib only). Re-run via `make sync-site`.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ORG_URL = "https://github.com/sculta-variants"
SITE_URL = "https://sculta-variants.github.io/"

GATE2_LIVE_PANEL_DEFERRAL: dict[str, str] = {
    "status": "PENDING — Quota-Gated",
    "decision_id": "D-012",
    "snapshot_utc": "2026-12-22T04:46:41Z",
    "reason": "antigravity Gemini pool YELLOW (34% weekly left, -10.9% pace); 3P pool RED [EXHAUSTED]",
    "runbook_url": f"{ORG_URL}/sculta-bench/blob/main/GATE2_CERTIFICATION.md",
}

GATE2_CANONICAL_TASK_PACKS: dict[str, str] = {
    "fig_01_memory_hierarchy": "figure",
    "fig_02_fsm_protocol": "figure",
    "fig_03_optical_ray_path": "figure",
    "fig_04_neural_transformer_block": "figure",
    "fig_05_free_body_diagram": "figure",
    "fig_06_signal_dsp_chain": "figure",
    "arch_01_multiregion_vpc": "arch",
    "arch_02_event_ingestion_pipeline": "arch",
    "arch_03_zero_trust_auth": "arch",
    "arch_04_microservice_mesh": "arch",
    "arch_05_cicd_supply_chain": "arch",
    "arch_06_multi_tenant_saas": "arch",
    "plan_01_two_bed_apartment": "plan",
    "plan_02_maker_workshop_egress": "plan",
    "plan_03_server_room_aisles": "plan",
    "plan_04_conference_booth": "plan",
    "plan_05_wet_lab_suite": "plan",
    "cad_01_mounting_bracket": "cad2d",
    "cad_02_enclosure_panel_cutouts": "cad2d",
    "cad_03_exploded_3d_proj": "cad2d",
    "cad_04_flange_bolt_circle": "cad2d",
    "wire_01_saas_onboarding_modal": "wire",
    "wire_02_settings_split_pane": "wire",
    "wire_03_mobile_checkout": "wire",
    "wire_04_observability_dashboard": "wire",
}
_GATE2_CANONICAL_PACK_COUNTS: dict[str, int] = {
    pack: sum(1 for p in GATE2_CANONICAL_TASK_PACKS.values() if p == pack)
    for pack in ("figure", "arch", "plan", "cad2d", "wire")
}

_ENVIRONMENT_DROP_KEYS = frozenset({"sculta_bin", "fixtures_root"})
_ABS_PATH_RE = re.compile(r'(?:(?<=^)|(?<=[\s"\'=(]))(/[A-Za-z0-9._-]+(?:/[^\s"\'`),;]*)*)')
_REPO_SUBPATH_RE = re.compile(r"/(sculta-(?:bench|2d|doc|core)|docs|site)/(.+)$")


def _reject_json_constant(value: str) -> Any:
    raise ValueError(f"Non-finite JSON constant not allowed: {value}")


def _is_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _is_nonneg_int(val: Any) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and val >= 0


def _sanitize_public_string(value: str) -> str:
    if value.startswith(("https://", "http://")):
        return value
    root_str = str(ROOT)
    if root_str in value:
        value = value.replace(root_str + "/", "").replace(root_str, "")

    def _replace_abs(match: re.Match[str]) -> str:
        raw_path = match.group(1)
        sub = _REPO_SUBPATH_RE.search(raw_path)
        if sub:
            return f"{sub.group(1)}/{sub.group(2)}"
        return ""

    cleaned = _ABS_PATH_RE.sub(_replace_abs, value)
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def _sanitize_public_data(obj: Any) -> Any:
    if isinstance(obj, str):
        return _sanitize_public_string(obj)
    if isinstance(obj, list):
        return [_sanitize_public_data(item) for item in obj]
    if isinstance(obj, dict):
        cleaned: dict[str, Any] = {}
        for k, v in obj.items():
            if isinstance(v, str):
                sanitized = _sanitize_public_string(v)
                if v and not sanitized:
                    continue
                cleaned[k] = sanitized
            else:
                cleaned[k] = _sanitize_public_data(v)
        return cleaned
    return obj


def _evaluate_gate2_systems_status(report: dict[str, Any], g2s: dict[str, Any]) -> str:
    if report.get("suite") != "gate2_2d_25":
        return "INCOMPLETE"
    s2d = g2s.get("sculta_2d")
    if not isinstance(s2d, dict):
        return "INCOMPLETE"

    by_pack = g2s.get("by_pack")
    if not isinstance(by_pack, dict) or not by_pack:
        return "INCOMPLETE"

    tasks_total = g2s.get("tasks_total")
    tasks_applicable = s2d.get("tasks_applicable")
    oracle_passed = s2d.get("oracle_passed")
    dxf_passed = s2d.get("dxf_passed")
    dxf_total = s2d.get("dxf_total")
    sidecar_passed = s2d.get("sidecar_passed")
    internal_passed = s2d.get("internal_passed")
    warm_failed_runs = s2d.get("warm_failed_runs")
    cold_failed_runs = s2d.get("cold_failed_runs")
    warm_p50_ms = s2d.get("warm_p50_ms")

    req_ints = (
        tasks_total,
        tasks_applicable,
        oracle_passed,
        dxf_passed,
        dxf_total,
        sidecar_passed,
        internal_passed,
        warm_failed_runs,
        cold_failed_runs,
    )
    if not all(_is_nonneg_int(v) for v in req_ints):
        return "INCOMPLETE"

    tasks = report.get("tasks")
    if not isinstance(tasks, list) or len(tasks) < 25:
        return "INCOMPLETE"
    if tasks_total < 25 or tasks_applicable < 25:
        return "INCOMPLETE"
    if len(tasks) != 25 or tasks_total != 25 or tasks_applicable != 25:
        return "FAIL"

    seen_task_packs: dict[str, str] = {}
    task_oracle_ok = 0
    task_sidecar_ok = 0
    task_internal_ok = 0
    task_dxf_total = 0
    task_dxf_ok = 0
    task_counts_by_pack: dict[str, int] = {}
    task_ok_by_pack: dict[str, int] = {}
    task_sidecar_ok_by_pack: dict[str, int] = {}
    task_dxf_total_by_pack: dict[str, int] = {}
    task_dxf_ok_by_pack: dict[str, int] = {}
    for task in tasks:
        if not isinstance(task, dict):
            return "INCOMPLETE"
        tid = task.get("id")
        pack = task.get("pack")
        sc = task.get("sculta_2d")
        if (
            not isinstance(tid, str)
            or not tid.strip()
            or not isinstance(pack, str)
            or not pack.strip()
            or not isinstance(sc, dict)
        ):
            return "INCOMPLETE"
        if tid != tid.strip() or tid in seen_task_packs:
            return "FAIL"
        if GATE2_CANONICAL_TASK_PACKS.get(tid) != pack:
            return "FAIL"
        oracle_ok = sc.get("oracle_ok")
        sidecar_ok = sc.get("sidecar_ok")
        internal_ok = sc.get("internal_ok")
        dxf_applicable = sc.get("dxf_applicable")
        if not (
            isinstance(oracle_ok, bool)
            and isinstance(sidecar_ok, bool)
            and isinstance(internal_ok, bool)
            and isinstance(dxf_applicable, bool)
        ):
            return "INCOMPLETE"
        if dxf_applicable != (pack == "cad2d"):
            return "FAIL"
        if dxf_applicable:
            dxf_oracle_ok = sc.get("dxf_oracle_ok")
            if not isinstance(dxf_oracle_ok, bool):
                return "INCOMPLETE"
            task_dxf_total += 1
            task_dxf_total_by_pack[pack] = task_dxf_total_by_pack.get(pack, 0) + 1
            if dxf_oracle_ok:
                task_dxf_ok += 1
                task_dxf_ok_by_pack[pack] = task_dxf_ok_by_pack.get(pack, 0) + 1

        seen_task_packs[tid] = pack
        task_counts_by_pack[pack] = task_counts_by_pack.get(pack, 0) + 1
        if oracle_ok:
            task_oracle_ok += 1
            task_ok_by_pack[pack] = task_ok_by_pack.get(pack, 0) + 1
        if sidecar_ok:
            task_sidecar_ok += 1
            task_sidecar_ok_by_pack[pack] = task_sidecar_ok_by_pack.get(pack, 0) + 1
        if internal_ok:
            task_internal_ok += 1

    if seen_task_packs != GATE2_CANONICAL_TASK_PACKS:
        return "FAIL"

    rate_pct = s2d.get("oracle_pass_rate_pct")
    if rate_pct is None:
        return "INCOMPLETE"
    expected_rate = (oracle_passed / 25.0) * 100.0
    if not _is_finite_number(rate_pct) or abs(float(rate_pct) - expected_rate) > 0.1:
        return "FAIL"

    if set(by_pack.keys()) != set(_GATE2_CANONICAL_PACK_COUNTS.keys()):
        return "FAIL"

    pack_tasks_sum = 0
    pack_ok_sum = 0
    pack_sidecar_sum = 0
    pack_dxf_ok_sum = 0
    pack_dxf_total_sum = 0
    for pack_name, pack_info in by_pack.items():
        if not isinstance(pack_name, str) or not isinstance(pack_info, dict):
            return "FAIL"
        p_tasks = pack_info.get("tasks")
        p_ok = pack_info.get("sculta_2d_oracle_ok")
        p_sidecar = pack_info.get("sculta_2d_sidecar_ok")
        p_dxf_ok = pack_info.get("sculta_2d_dxf_ok")
        p_dxf_total = pack_info.get("sculta_2d_dxf_total")
        if not all(
            _is_nonneg_int(v) for v in (p_tasks, p_ok, p_sidecar, p_dxf_ok, p_dxf_total)
        ):
            return "INCOMPLETE"
        if p_tasks != _GATE2_CANONICAL_PACK_COUNTS[pack_name]:
            return "FAIL"
        if p_tasks != task_counts_by_pack.get(pack_name, 0):
            return "FAIL"
        if p_ok != task_ok_by_pack.get(pack_name, 0):
            return "FAIL"
        if p_sidecar != task_sidecar_ok_by_pack.get(pack_name, 0):
            return "FAIL"
        if p_dxf_total != task_dxf_total_by_pack.get(pack_name, 0):
            return "FAIL"
        if p_dxf_ok != task_dxf_ok_by_pack.get(pack_name, 0):
            return "FAIL"
        pack_tasks_sum += p_tasks
        pack_ok_sum += p_ok
        pack_sidecar_sum += p_sidecar
        pack_dxf_ok_sum += p_dxf_ok
        pack_dxf_total_sum += p_dxf_total

    if (
        pack_tasks_sum != tasks_total
        or pack_tasks_sum != 25
        or pack_ok_sum != oracle_passed
        or pack_sidecar_sum != sidecar_passed
        or pack_dxf_total_sum != dxf_total
        or pack_dxf_ok_sum != dxf_passed
    ):
        return "FAIL"
    if (
        task_oracle_ok != oracle_passed
        or task_sidecar_ok != sidecar_passed
        or task_internal_ok != internal_passed
        or task_dxf_total != dxf_total
        or task_dxf_ok != dxf_passed
    ):
        return "FAIL"

    if (
        tasks_total == 25
        and tasks_applicable == 25
        and oracle_passed == 25
        and dxf_total == 4
        and dxf_passed == dxf_total
        and sidecar_passed == 25
        and internal_passed == 25
        and warm_failed_runs == 0
        and cold_failed_runs == 0
        and _is_finite_number(warm_p50_ms)
        and 0.0 < float(warm_p50_ms) < 50.0
    ):
        return "PASS"
    return "FAIL"


def _build_gate2_systems(gate2_report: dict[str, Any] | None, path_label: str) -> dict[str, Any] | None:
    if gate2_report is None:
        return None
    if not isinstance(gate2_report, dict):
        print(f"warning: malformed {path_label}: top-level value is not an object", file=sys.stderr)
        return None

    suite = gate2_report.get("suite")
    version = gate2_report.get("version")
    tool_versions = gate2_report.get("tool_versions")
    environment = gate2_report.get("environment")
    g2s = gate2_report.get("summary")
    g2_tasks = gate2_report.get("tasks")

    if suite is not None and not isinstance(suite, str):
        print(f"warning: malformed {path_label}: 'suite' must be a string", file=sys.stderr)
        return None
    if version is not None and not isinstance(version, str):
        print(f"warning: malformed {path_label}: 'version' must be a string", file=sys.stderr)
        return None
    if tool_versions is not None and not isinstance(tool_versions, dict):
        print(f"warning: malformed {path_label}: 'tool_versions' must be an object", file=sys.stderr)
        return None
    if environment is not None and not isinstance(environment, dict):
        print(f"warning: malformed {path_label}: 'environment' must be an object", file=sys.stderr)
        return None
    if not isinstance(g2s, dict):
        print(f"warning: malformed {path_label}: 'summary' must be an object", file=sys.stderr)
        return None
    if not isinstance(g2s.get("sculta_2d"), dict):
        print(f"warning: malformed {path_label}: 'summary.sculta_2d' must be an object", file=sys.stderr)
        return None
    summary_tv = g2s.get("tool_versions")
    if summary_tv is not None and not isinstance(summary_tv, dict):
        print(f"warning: malformed {path_label}: 'summary.tool_versions' must be an object", file=sys.stderr)
        return None
    if not isinstance(g2_tasks, list):
        print(f"warning: malformed {path_label}: 'tasks' must be a list", file=sys.stderr)
        return None

    by_pack = g2s.get("by_pack")
    if by_pack is not None and not isinstance(by_pack, dict):
        print(f"warning: malformed {path_label}: 'summary.by_pack' must be an object", file=sys.stderr)
        return None

    for idx, task in enumerate(g2_tasks):
        if not isinstance(task, dict):
            print(f"warning: malformed {path_label}: tasks[{idx}] must be an object", file=sys.stderr)
            return None
        sc = task.get("sculta_2d")
        if sc is not None:
            if not isinstance(sc, dict):
                print(f"warning: malformed {path_label}: tasks[{idx}].sculta_2d must be an object", file=sys.stderr)
                return None
            for sample_key in ("warm_samples_ms", "cold_samples_ms"):
                samples = sc.get(sample_key)
                if samples is not None and (
                    not isinstance(samples, list) or not all(_is_finite_number(x) for x in samples)
                ):
                    print(
                        f"warning: malformed {path_label}: tasks[{idx}].sculta_2d.{sample_key} must be finite numbers",
                        file=sys.stderr,
                    )
                    return None
            src_tok = sc.get("source_tokens")
            if src_tok is not None and not _is_finite_number(src_tok):
                print(
                    f"warning: malformed {path_label}: tasks[{idx}].sculta_2d.source_tokens must be a finite number",
                    file=sys.stderr,
                )
                return None

    def _nr_p50(vals: list[float]) -> float | None:
        if not vals:
            return None
        sv = sorted(vals)
        return round(sv[round(0.5 * (len(sv) - 1))], 2)

    per_pack = []
    for pack_name, pack_info in (by_pack or {}).items():
        if not isinstance(pack_name, str) or not isinstance(pack_info, dict):
            print(f"warning: malformed {path_label}: summary.by_pack entries must be objects", file=sys.stderr)
            return None
        pts = [t for t in g2_tasks if t.get("pack") == pack_name]
        sc_warm = [
            float(x)
            for t in pts
            for x in ((t.get("sculta_2d") or {}).get("warm_samples_ms") or [])
        ]
        sc_cold = [
            float(x)
            for t in pts
            for x in ((t.get("sculta_2d") or {}).get("cold_samples_ms") or [])
        ]
        sc_toks = [
            float(t["sculta_2d"]["source_tokens"])
            for t in pts
            if isinstance(t.get("sculta_2d"), dict) and t["sculta_2d"].get("source_tokens") is not None
        ]
        per_pack.append(
            {
                "pack": pack_name,
                "tasks": pack_info.get("tasks", len(pts)),
                "sculta_2d_oracle_ok": pack_info.get("sculta_2d_oracle_ok"),
                "sculta_2d_dxf_ok": pack_info.get("sculta_2d_dxf_ok"),
                "sculta_2d_dxf_total": pack_info.get("sculta_2d_dxf_total"),
                "sculta_2d_sidecar_ok": pack_info.get("sculta_2d_sidecar_ok"),
                "sculta_warm_med_ms": _nr_p50(sc_warm),
                "sculta_cold_med_ms": _nr_p50(sc_cold),
                "sculta_mean_source_tokens": round(sum(sc_toks) / len(sc_toks), 1) if sc_toks else None,
                "raw_svg_oracle_ok": pack_info.get("raw_svg_oracle_ok"),
                "d2_oracle_ok": pack_info.get("d2_oracle_ok"),
                "d2_applicable": pack_info.get("d2_applicable"),
                "dot_oracle_ok": pack_info.get("dot_oracle_ok"),
                "dot_applicable": pack_info.get("dot_applicable"),
                "python_ezdxf_oracle_ok": pack_info.get("python_ezdxf_oracle_ok"),
                "python_ezdxf_applicable": pack_info.get("python_ezdxf_applicable"),
            }
        )

    systems_gate_status = _evaluate_gate2_systems_status(gate2_report, g2s)
    safe_env = {k: v for k, v in (environment or {}).items() if k not in _ENVIRONMENT_DROP_KEYS}

    raw_block = {
        "suite": suite,
        "version": version,
        "systems_gate_status": systems_gate_status,
        "live_agent_panel_status": GATE2_LIVE_PANEL_DEFERRAL["status"],
        "live_agent_panel_deferral": dict(GATE2_LIVE_PANEL_DEFERRAL),
        "tool_versions": tool_versions or {},
        "environment": safe_env,
        "summary": g2s,
        "per_pack": per_pack,
    }
    return _sanitize_public_data(raw_block)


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
        data = json.loads(
            path.read_text(encoding="utf-8"),
            parse_constant=_reject_json_constant,
        )
        if not isinstance(data, dict):
            print(f"warning: expected JSON object in {path}", file=sys.stderr)
            return None
        return data
    except Exception as exc:
        print(f"warning: failed to read JSON {path}: {exc}", file=sys.stderr)
        return None


def _build_repos() -> list[dict[str, str]]:
    specs = [
        ("sculta-variants", ROOT, "Umbrella repo with design charter, module briefs, and benchmark reports"),
        ("sculta-core", ROOT / "sculta-core", "Shared Rust core (undo history, layout checks, metadata files, server)"),
        ("sculta-doc", ROOT / "sculta-doc", "Document builder for decks, briefs, and posters (CLI and agent server)"),
        ("sculta-2d", ROOT / "sculta-2d", "2D constraint layout, orthogonal router, and diagram builder (5 packs, DXF; CLI and agent server)"),
        ("sculta-bench", ROOT / "sculta-bench", "Independent PDF, PPTX, SVG, and DXF verification oracles and Gate 1–2 benchmarks"),
        ("sculta-variants.github.io", ROOT / "site", "Public website with benchmarks, examples, and roadmap"),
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
    panel_canary_path = results_dir / "gate1_panel_v1_5_canary_summary.json"
    panel_canary_v150_path = results_dir / "gate1_panel_v1_5_0_canary_summary.json"
    panel_v15_candidates = (
        ("gate1_panel_v1_7_1_s8_flagship_summary.json", "v1.7.1 flagship"),
        ("gate1_panel_v1_6_2_s8_flagship_summary.json", "v1.6.2 flagship"),
        ("gate1_panel_v1_5_summary.json", "v1.5"),
    )
    panel_v15: dict[str, Any] | None = None
    panel_v15_source = ""
    panel_v15_label = "v1.5"
    for fname, label in panel_v15_candidates:
        candidate = _read_json(results_dir / fname)
        if candidate is not None:
            panel_v15 = candidate
            panel_v15_source = fname
            panel_v15_label = label
            break
    canary_candidates = [
        ("gate1_panel_v1_6_2_canary_summary.json", "v1.6.2 flagship canary"),
        ("gate1_panel_v1_6_1_canary_summary.json", "v1.6.1 flagship canary"),
        ("gate1_panel_v1_5_4_canary_summary.json", "v1.5.4 flagship canary"),
        ("gate1_panel_v1_5_3_canary_summary.json", "v1.5.3 flagship canary"),
        ("gate1_panel_v1_5_2_canary_summary.json", "v1.5.2 flagship canary"),
        ("gate1_panel_v1_5_canary_summary.json", "v1.5.1 canary"),
    ]
    panel_canary: dict[str, Any] | None = None
    canary_label = "v1.5.0 canary"
    canary_source = "gate1_panel_v1_5_canary_summary.json"
    for fname, label in canary_candidates:
        candidate = _read_json(results_dir / fname)
        if candidate is not None:
            panel_canary = candidate
            canary_label = label
            canary_source = fname
            if fname == "gate1_panel_v1_5_canary_summary.json" and panel_canary_v150_path.is_file():
                if (results_dir / fname).read_bytes() == panel_canary_v150_path.read_bytes():
                    canary_label = "v1.5.0 canary"
            break

    fast_candidates = [
        ("gate1_panel_v1_5_4_fast_canary_summary.json", "v1.5.4 fast canary"),
        ("gate1_panel_v1_5_3_fast_canary_summary.json", "v1.5.3 fast canary"),
        ("gate1_panel_v1_5_2_fast_canary_summary.json", "v1.5.2 fast canary"),
    ]
    panel_fast_canary: dict[str, Any] | None = None
    fast_canary_label = ""
    fast_canary_source = ""
    for fname, label in fast_candidates:
        candidate = _read_json(results_dir / fname)
        if candidate is not None:
            panel_fast_canary = candidate
            fast_canary_label = label
            fast_canary_source = fname
            break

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

    gate1_v1_systems_note = {
        "warm_p50_ms": 4.19,
        "chrome_pdf_plus_png_p50_ms": 898.83,
        "speedup_vs_chrome_pdf_plus_png": 214.53,
        "mcp_schema_tokens": 591,
        "note": "Recorded before Stage 1.5 added labeled SVG diagrams, dark assets, and updated page defaults.",
    }

    gate2_report_path = results_dir / "gate2_2d_25_report.json"
    gate2_report = _read_json(gate2_report_path)
    gate2_systems = _build_gate2_systems(gate2_report, gate2_report_path.name)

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
        "gate2_systems": gate2_systems,
        "gate2_live_panel_deferral": dict(GATE2_LIVE_PANEL_DEFERRAL),
        "gate1_live_panel_v1_0": panel_v1,
        "gate1_live_panel_v1_5_canary": panel_canary,
        "gate1_live_panel_v1_5_canary_label": canary_label,
        "gate1_live_panel_v1_5_canary_source": canary_source,
        "gate1_live_panel_v1_5_fast_canary": panel_fast_canary,
        "gate1_live_panel_v1_5_fast_canary_label": fast_canary_label,
        "gate1_live_panel_v1_5_fast_canary_source": fast_canary_source,
        "gate1_live_panel_v1_5": panel_v15,
        "gate1_live_panel_v1_5_source": panel_v15_source,
        "gate1_live_panel_v1_5_label": panel_v15_label,
        "gate1_live_panel_v1_5_status": (
            "complete"
            if panel_v15
            else ("canary_complete" if panel_canary else "in_progress")
        ),
    }


def _build_specimens() -> list[dict[str, Any]]:
    # Deterministic showcase specimens: every PNG is rebuilt from checked-in sources in
    # scripts/specimens/ by render_specimens.py, which fails closed unless strict lint and
    # the independent sculta-bench oracles pass. None of these are live agent canary outputs.
    return [
        {
            "id": "agent-chart-slide",
            "tag": "SPECIMEN 01 · SCULTA-DOC · 16:9 TUFTE ANALYTICS",
            "title": "Tufte Analytics Slide",
            "badge": "1 page · 0 lint · PDF oracle PASS",
            "badge_tone": "done",
            "src": "./assets/proofs/agent-chart-slide.png",
            "alt": "16:9 light slide for a fictional freight company titled On-time delivery up 4.1 pts as hub dwell narrows. Left: a dark hero KPI card (96.4% on-time, 48.2k of 50.0k loads) and three Tufte KPI cards with sparklines (3.2 h median hub dwell, 0.42% damage claims, $1.84 cost per mile) above a warning callout. Middle: a dot-interval chart of hub dwell with 95% confidence intervals and a 4-hour reference rule, above a bar chart of late loads by cause. Right: a slopegraph of on-time percentage by lane from routing model v1.0 to v1.6, above 2-by-2 small multiples of Q2 versus Q3 loads on a shared scale.",
            "caption": "Deterministic showcase specimen with synthetic sample data, rendered from a checked-in source. Four KPI cards (1 hero, 3 Tufte with sparklines, deltas, and a denominator), a dot-interval with 95% CIs and a reference rule, a Tufte bar chart, a v1.0 → v1.6 slopegraph, and 2×2 small multiples on one 16:9 page.",
            "provenance": "scripts/specimens/01_chart_slide.typ compiled by sculta-doc eval --strict --expected-pages 1 (slate-light) with 0 lint errors and 0 warnings, including WCAG AA contrast lints. Passed the independent Poppler PDF oracle (exit 0: exact page count, required terms, pixel contrast). Showcase specimen, not a live agent canary output.",
        },
        {
            "id": "agent-rfc-brief",
            "tag": "SPECIMEN 02 · CROSS-TOOL · 2-PAGE TECHNICAL BRIEF",
            "title": "Sculta-2D → Sculta-Doc Handoff Brief",
            "badge": "2 live 2D embeds · sidecars verified",
            "badge_tone": "done",
            "src": "./assets/proofs/agent-rfc-brief.png",
            "alt": "Two Letter pages side by side. Page 1: an RFC header titled Sculta-2D to Sculta-Doc sidecar handoff, a Decision callout, an embedded Sculta-2D diagram of Producer, Handoff, and Consumer zones (Pipe Source, Strict Export, SVG, Sidecar, figure-ref, Letter PDF), and a pack-verification table listing figure (OoO CPU), arch (Fleet + HSM), plan (Courtyard Loft), cad2d (Valve Manifold), and wire (Approval Flow) specimens with anchor counts, oracle exit codes, median CLI times, run sparklines, and PASS badges. Page 2: an embedded Sculta-2D CAD drawing of the bracket elevation imported from 3D with 50.0 and 100.0 dimensions, an Option B versus Option A comparison, a four-step timeline, and a dark sign-off callout.",
            "caption": "A live cross-tool sidecar handoff brief. Two Sculta-2D SVGs exported in the same build are embedded with #figure-ref, which re-verifies each .sculta-meta.json sidecar at compile time. The verification table is generated from that build's real oracle verdicts, sidecar anchor counts, and CLI wall-clock timings.",
            "provenance": "Built by scripts/specimens/render_specimens.py: 02a_handoff_flow.pipe (figure pack) and 02b_bracket_detail.pipe (cad2d, imported 3D sculta projection) exported with sidecars and passed the independent SVG oracle (exit 0); 02_rfc_brief.typ then compiled strictly to exactly 2 Letter pages (editorial-light, 0 errors, 0 warnings) and passed the Poppler PDF oracle (exit 0). Deterministic showcase specimen, not a live agent canary output.",
        },
        {
            "id": "dark-kpi-dashboard",
            "tag": "SPECIMEN 03 · SCULTA-DOC · DARK COMMAND SHEET",
            "title": "Dark Release-Gate Command Sheet",
            "badge": "midnight-dark · WCAG AA · 0 lint",
            "badge_tone": "done",
            "src": "./assets/proofs/dark-kpi-dashboard.png",
            "alt": "Dark 16:9 command sheet for a fictional platform titled v4.2 rollout holds: 5 of 6 services inside SLO. Four KPI cards with sparklines (99.94% availability, 212 ms p99 latency, 71% error budget left, 14 deploys) above a Gate: PROCEED to 50% callout; 2-by-2 small multiples of requests per second by region on a shared scale above a p99 latency dot-interval chart against a 250 ms SLA reference; a six-service SLO table with trend sparklines and PASS, HOLD, and WATCH badges above an error-budget bar chart.",
            "caption": "Deterministic showcase specimen with synthetic data for a fictional platform: four dark KPI cards with sparklines, a release-gate callout, 2×2 small multiples, a p99 dot-interval against a 250 ms SLA line, a 6-service SLO table with sparklines and status badges, and an error-budget chart.",
            "provenance": "scripts/specimens/03_dark_kpi_dashboard.typ compiled by sculta-doc eval --strict --expected-pages 1 (midnight-dark) with 0 lint errors and 0 warnings; every text span passed the WCAG 2.1 AA contrast lint. Passed the independent Poppler PDF oracle with pixel contrast checks (exit 0). Showcase specimen, not a live agent canary output.",
        },
        {
            "id": "sculta-2d-layered-dag",
            "tag": "SPECIMEN 04 · SCULTA-2D · FIGURE PACK",
            "title": "Out-of-Order Superscalar CPU Microarchitecture",
            "badge": "16 anchors · 20 edges · SVG oracle PASS",
            "badge_tone": "done",
            "src": "./assets/proofs/sculta-2d-layered-dag.png",
            "alt": "Light Sculta-2D microarchitecture diagram with four dashed stage zones: Front-End (Fetch, Decode, Rename), OoO Core (Issue Queue, Reorder Buffer, Arch Reg File), Execution Lanes (ALU, FPU, Load/Store), and Memory / Commit (Commit / Retire, L1D Cache), plus a Speculative window callout on the right. Twenty labeled arrows connect the stages, including parallel multi-lane buses, 1-to-3 fan-out, 3-to-1 reconvergence, and dashed forwarding and branch-flush feedback loops.",
            "caption": "Stress-test figure specimen compiled from a checked-in .pipe source using only relative constraints. Exercises distributed multi-lane port terminals, header-ink-aware Hanan A* routing, frame-border label avoidance, and feedback loops across four nested zones.",
            "provenance": "scripts/specimens/04_layered_dag.pipe compiled by sculta-2d eval --strict with 0 errors and 11 CROSSING warnings (clean-light, 14.0 ms median CLI across 6 runs, 16 sidecar anchors). Passed the independent usvg/resvg SVG oracle (--pack figure, exit 0, data-*-stripped parity verified: 20 connectors, 17 crossings, minimum contrast 6.92:1).",
        },
        {
            "id": "sculta-2d-arch-vpc",
            "tag": "SPECIMEN 05 · SCULTA-2D · ARCH PACK",
            "title": "Multi-Plane Fleet Control, Data & HSM Security",
            "badge": "26 anchors · 22 encrypted flows · SVG PASS",
            "badge_tone": "done",
            "src": "./assets/proofs/sculta-2d-arch-vpc.png",
            "alt": "Dark Sculta-2D architecture diagram with three external actors (Edge Fleet, Ops Console, Partner API) connecting into five trust zones: Control Plane (Fleet API, Cert Authority, OTA Controller, Signed Bundle Registry), Regional Data Plane with two nested groups (Ingest & Scoring: MQTT/gRPC Gateway, Kafka Broker, Anomaly Scorer; State & Ledger: Command Queue, Timeseries DB, Primary Postgres), HSM Security Enclave (HSM Signing Service, WORM Audit Log), Observability (OTel Collector, Metrics TSDB), and DR Standby VPC (Replica Postgres, Standby API). Twenty-two labeled encrypted flows cross the zones, including TLS 1.3, mTLS, CSR sign, CDC, HSM sign, WORM audit, OTLP, WAL, and failover.",
            "caption": "Stress-test architecture specimen spanning 3 external actors, 5 trust zones, 2 nested service groups, HA replicas, encrypted stores, and 22 labeled flows. Validates encrypted cross-zone policy, cycle detection, distributed port terminals, and frame-safe edge-label placement.",
            "provenance": "scripts/specimens/05_arch_vpc.pipe compiled by sculta-2d eval --strict with 0 errors, 15 CROSSING warnings, and 1 expected EVIDENCE_COMPLETENESS cycle warning (clean-dark, 17.4 ms median CLI, 26 sidecar anchors). Passed the independent usvg/resvg SVG oracle (--pack arch, exit 0, data-*-stripped parity verified: 22 connectors, 22 crossings, minimum contrast 9.85:1).",
        },
        {
            "id": "sculta-2d-plan-apartment",
            "tag": "SPECIMEN 06 · SCULTA-2D · PLAN PACK",
            "title": "Asymmetric L-Shaped Courtyard Maker Loft",
            "badge": "9 spaces · 0 lint · egress BFS PASS",
            "badge_tone": "done",
            "src": "./assets/proofs/sculta-2d-plan-apartment.png",
            "alt": "Blueprint floor plan in meters wrapping around an empty recessed southwest courtyard. Nine spaces connect through two flush L-shaped corridors (Entry Foyer and Gallery Hall) with outward-swinging exterior exits: Tool / Darkroom Alcove, Maker Studio, Primary Bedroom, Walk-In Closet, En-Suite Bath, Living Room, and Open Kitchen / Dining. Fourteen fixtures, nine doors (including sliding, hinged in, in_right, and out), six windows, and twelve outward horizontal and vertical dimension strings are drawn cleanly around the perimeter.",
            "caption": "Stress-test floor-plan specimen featuring an asymmetric L-shaped footprint, recessed courtyard, 9 spaces, 14 fixtures, mixed sliding and hinged doors, 6 windows, and 12 outward horizontal and vertical dimension strings. Passes strict wall clearance, room-title occlusion, door-swing, and swept-path egress checks with zero warnings.",
            "provenance": "scripts/specimens/06_plan_lab_suite.pipe compiled by sculta-2d eval --strict with 0 lint errors and 0 warnings (blueprint, meters, 13.0 ms median CLI, 23 sidecar anchors). Passed the independent usvg/resvg SVG oracle (--pack plan, exit 0, data-*-stripped parity verified: 9 rooms, 9 doors, minimum contrast 10.46:1).",
        },
        {
            "id": "sculta-2d-cad-bracket-3d",
            "tag": "SPECIMEN 07 · SCULTA-2D · CAD2D + 3D BRIDGE",
            "title": "Non-Convex Valve Manifold & Dual 3D Views",
            "badge": "14 dims · DXF AC1024 · 2 oracles PASS",
            "badge_tone": "done",
            "src": "./assets/proofs/sculta-2d-cad-bracket-3d.png",
            "alt": "Blueprint A3 CAD sheet in millimeters. Upper left: a 10-vertex non-convex machined manifold profile with five convex and re-entrant fillets, ANSI31 hatching, four circular bores with centerlines, and a composite obround SLOT cutout clear of hatch lines, dimensioned 148, 92, 94, 37, 33, 94.6 diagonal, R9, R6.5, R6, and R5 mm. Lower left: a cross-hatched stepped insert section with a bore dimensioned R7 mm. Right: imported plan (148 mm) and elevation (41 mm) orthographic projections generated from a 3D sculta manifold model.",
            "caption": "Stress-test mechanical CAD sheet combining a filleted non-convex profile, degree-2 composite cutout subtraction, exact analytic arc/line scanline hatching, a cross-hatched stepped insert, 14 oriented dimensions, and two sandboxed import_proj() views from a real 3D sculta manifold.",
            "provenance": "scripts/specimens/07_cad_bracket_3d.pipe (with assets/manifold.sculta, manifold_plan.svg, and manifold_elevation.svg) compiled by sculta-2d eval --strict with 0 lint errors and 0 warnings (blueprint, A3 1:1 mm, 8.9 ms median CLI). Passed both the independent usvg/resvg SVG oracle (--pack cad2d, exit 0, data-*-stripped parity verified, contrast 12.63:1) and ezdxf DXF oracle (exit 0: AC1024, $INSUNITS 4, 8 closed contours, 0 dangling endpoints, 14 DIMENSION entities incl. 148, 94, 94.641429, and 41 mm, 0/0 audit and round-trip audit).",
        },
        {
            "id": "sculta-2d-wire-console",
            "tag": "SPECIMEN 08 · SCULTA-2D · WIRE PACK",
            "title": "Branching Multi-Device Incident Approval Flow",
            "badge": "31 anchors · ≥44 px · 0 lint · SVG PASS",
            "badge_tone": "done",
            "src": "./assets/proofs/sculta-2d-wire-console.png",
            "alt": "Dark wireframe of a branching multi-device incident approval workflow. Left: Desktop / Incident workspace with a horizontal nav bar (Queue, Incidents, Approvals, Audit) and three panes (Queues, Search and filters, Incident inspector) showing primary, secondary, danger, and disabled button treatments, required-field asterisks, and form fields. Center: a dismissible Approval / Escalate INC-418 modal with a close X button, note field, Cancel approval, and Approve action. Right: branching arrows (Approval accepted, Conflicting update) lead to a Mobile / Pager confirmation screen and a Tablet / Conflict recovery screen with Reload decision and danger Discard draft buttons.",
            "caption": "Stress-test wireframe specimen spanning desktop, dismissible modal, mobile, and tablet frames with semantic button variants, disabled states, horizontal nav items, required markers, pane-grouped focus ordering, ≥44 px targets, and frame-clear branching flow_link labels.",
            "provenance": "scripts/specimens/08_wire_console.pipe compiled by sculta-2d eval --strict with 0 lint errors and 0 warnings (clean-dark, px, 11.5 ms median CLI, 31 sidecar anchors). Passed the independent usvg/resvg SVG oracle (--pack wire --min-target-px 44, exit 0, unscoped with data-*-stripped parity verified, minimum contrast 6.97:1).",
        },
    ]


def _build_stages(benchmarks: dict[str, Any]) -> list[dict[str, Any]]:
    panel_v15 = benchmarks.get("gate1_live_panel_v1_5")
    panel_canary = benchmarks.get("gate1_live_panel_v1_5_canary")
    s15_verdict = (
        str(panel_v15.get("overall_gate1_status") or panel_v15.get("gate_status") or "COMPLETE")
        if panel_v15
        else ""
    )
    if panel_v15:
        s15_status = "Built · GO" if s15_verdict == "GO" else "Built · Tuning"
        s15_state = "done" if s15_verdict == "GO" else "iterate"
        p_label = str(benchmarks.get("gate1_live_panel_v1_5_label") or "v1.5")
        sc = (panel_v15.get("tools") or {}).get("sculta-doc") or {}
        ch = (panel_v15.get("tools") or {}).get("chrome-html") or {}
        px = (panel_v15.get("tools") or {}).get("python-pptx") or {}
        tok_red = panel_v15.get("completion_token_reduction") or {}
        v_ok = sc.get("verified_passes")
        v_runs = sc.get("runs")
        v_to = sc.get("timed_out_runs")
        sc_blind = sc.get("mean_blind_score")
        ch_blind = ch.get("mean_blind_score")
        sc_og = sc.get("mean_oracle_gated_blind_score")
        ch_og = ch.get("mean_oracle_gated_blind_score")
        vs_ch = tok_red.get("vs_chrome-html")
        vs_px = tok_red.get("vs_python-pptx")
        if (
            _is_nonneg_int(v_ok)
            and _is_nonneg_int(v_runs)
            and _is_nonneg_int(v_to)
            and _is_finite_number(sc_blind)
            and _is_finite_number(ch_blind)
            and _is_finite_number(vs_ch)
            and _is_finite_number(vs_px)
        ):
            ch_pass = ch.get("verified_passes")
            px_pass = px.get("verified_passes")
            pass_cmp = (
                f" vs {ch_pass}/{v_runs} Chrome and {px_pass}/{v_runs} PPTX"
                if (_is_nonneg_int(ch_pass) and _is_nonneg_int(px_pass))
                else ""
            )
            if _is_finite_number(sc_og) and _is_finite_number(ch_og):
                visual_clause = (
                    f"oracle-gated visual {float(sc_og):.2f}/5 vs {float(ch_og):.2f}/5 Chrome "
                    f"(v2 Gate 1 scoring; raw unconditional {float(sc_blind):.2f}/5 vs {float(ch_blind):.2f}/5)"
                )
            else:
                visual_clause = (
                    f"blind visual {float(sc_blind):.2f}/5 vs {float(ch_blind):.2f}/5 Chrome"
                )
            s15_detail = (
                f"Full 72-run {p_label} stratified-8 test finished ({s15_verdict}; 48/48 non-author blind judgements, 0 errors): "
                f"{v_ok}/{v_runs} verified pass ({v_to} timeouts){pass_cmp}, "
                f"{float(vs_ch):.2f}× fewer tokens/pass than Chrome ({float(vs_px):.2f}× vs PPTX), "
                f"{visual_clause}. "
                "Stage 1.6 Tufte visuals and Stage 1.7.1 executive craft polish are shipped (87/87 tests, 595 MCP tokens)."
            )
        else:
            s15_detail = (
                f"Full 72-run {p_label} test finished ({s15_verdict}). All themes, layout helpers, "
                "starter examples, and light/dark diagrams are built and verified."
            )
    elif panel_canary:
        c_status = str(panel_canary.get("overall_gate1_status") or panel_canary.get("gate_status") or "COMPLETE")
        s15_status = "Built · GO" if c_status == "GO" else "Built · Provisional"
        s15_state = "done" if c_status == "GO" else ("iterate" if c_status == "ITERATE" else "active")
        sc = (panel_canary.get("tools") or {}).get("sculta-doc") or {}
        ch = (panel_canary.get("tools") or {}).get("chrome-html") or {}
        pass_pct = sc.get("pass_rate_pct")
        verified = sc.get("verified_passes")
        runs = sc.get("runs")
        timeouts = sc.get("timed_out_runs")
        blind = sc.get("mean_blind_score")
        sc_tok = sc.get("tokens_per_passing_artifact")
        ch_tok = ch.get("tokens_per_passing_artifact")
        tok_ratio = (ch_tok / sc_tok) if (sc_tok and ch_tok) else None
        flag_bits = []
        if tok_ratio is not None:
            flag_bits.append(f"{tok_ratio:.2f}× fewer tokens")
        if blind is not None:
            flag_bits.append(f"{blind:.2f}/5 visual")
        flag_summary = ", ".join(flag_bits)
        panel_fast = benchmarks.get("gate1_live_panel_v1_5_fast_canary")
        if isinstance(panel_fast, dict):
            f_sc = (panel_fast.get("tools") or {}).get("sculta-doc") or {}
            f_ch = (panel_fast.get("tools") or {}).get("chrome-html") or {}
            f_tok = f_sc.get("tokens_per_passing_artifact")
            f_ch_tok = f_ch.get("tokens_per_passing_artifact")
            f_ratio = (f_ch_tok / f_tok) if (f_tok and f_ch_tok) else None
            f_cost = f_sc.get("cost_per_passing_artifact_usd")
            f_blind = f_sc.get("mean_blind_score")
            f_bits = []
            if f_ratio is not None:
                f_bits.append(f"{f_ratio:.2f}× fewer tokens")
            if f_cost is not None:
                f_bits.append(f"${f_cost:.2f}/valid doc")
            if f_blind is not None:
                f_bits.append(f"{f_blind:.2f}/5 visual")
            fast_summary = f" and Fast ({', '.join(f_bits)})" if f_bits else ""
            pass_clause = (
                f"{pass_pct:.0f}% verified pass ({verified}/{runs}, {timeouts} timeouts)"
                if (pass_pct is not None and verified is not None and runs is not None and timeouts is not None)
                else f"{c_status}"
            )
            label_short = benchmarks.get("gate1_live_panel_v1_5_canary_label", "v1.5 canary").replace(" flagship canary", "")
            s15_detail = (
                f"Provisionally closed on {label_short} smoke-3 canaries: {pass_clause} "
                f"on both Flagship ({flag_summary}){fast_summary}. "
                "Stage 1.6 Tufte polish is also shipped: pure-Typst #dot-interval, #sparkline, #slopegraph, "
                "#small-multiples, exact-zero #bar-chart, and SCALE_INTEGRITY guards (59/59 tests, 595 MCP tokens). "
                "Full 72-run stratified-8 certification is deferred to a batched fail-fast run."
            )
        else:
            parts = []
            if pass_pct is not None:
                parts.append(f"{pass_pct:.0f}% verified pass")
            if sc.get("mean_repair_turns") is not None:
                parts.append(f"{sc['mean_repair_turns']:.2f} fix retries")
            if blind is not None:
                parts.append(f"{blind:.2f}/5 visual")
            summary_tail = f" ({', '.join(parts)})" if parts else ""
            s15_detail = (
                f"{benchmarks.get('gate1_live_panel_v1_5_canary_label', 'v1.5.0 canary')} scored {c_status}{summary_tail}. "
                "Full 72-run stratified-8 certification is deferred to a batched fail-fast run."
            )
    else:
        s15_status = "Built · Testing"
        s15_state = "active"
        s15_detail = (
            "All Stage 1.5 features are built (page ownership checks, four contrast-safe themes, "
            "starter recipes, and labeled light/dark diagrams). Live agent tests are in progress."
        )

    g2 = benchmarks.get("gate2_systems")
    g2_def = benchmarks.get("gate2_live_panel_deferral") or GATE2_LIVE_PANEL_DEFERRAL
    g2_def_note = (
        f"Live Multi-Provider Agent Panel is {g2_def.get('status', 'PENDING — Quota-Gated')} "
        f"({g2_def.get('decision_id', 'D-012')}, {g2_def.get('snapshot_utc', '2026-12-22T04:46:41Z')})."
    )
    g2_status = g2.get("systems_gate_status") if isinstance(g2, dict) else None
    g2_summary = (g2.get("summary") or {}) if isinstance(g2, dict) else {}
    g2_s2d = g2_summary.get("sculta_2d") if isinstance(g2_summary.get("sculta_2d"), dict) else {}
    g2_total = g2_summary.get("tasks_total")
    g2_oracle = g2_s2d.get("oracle_passed")
    g2_dxf = g2_s2d.get("dxf_passed")
    g2_dxf_total = g2_s2d.get("dxf_total")
    g2_sidecar = g2_s2d.get("sidecar_passed")
    g2_warm = g2_s2d.get("warm_p50_ms")
    g2_ratios = g2_summary.get("ratios") if isinstance(g2_summary.get("ratios"), dict) else {}
    g2_warm_txt = f"{float(g2_warm):.2f} ms" if _is_finite_number(g2_warm) else "unavailable"
    g2_defect_txt = (
        f"{((g2_total - g2_oracle) / g2_total) * 100.0:.1f}%"
        if (_is_nonneg_int(g2_total) and g2_total > 0 and _is_nonneg_int(g2_oracle))
        else "unavailable"
    )
    speedup_vals = [
        float(g2_ratios[k])
        for k in (
            "warm_speedup_vs_raw_svg_png",
            "warm_speedup_vs_d2_svg_plus_png",
            "warm_speedup_vs_dot_svg_plus_png",
            "warm_speedup_vs_python_ezdxf",
        )
        if _is_finite_number(g2_ratios.get(k))
    ]
    speedup_clause = (
        f", {min(speedup_vals):.2f}x–{max(speedup_vals):.2f}x matched warm speedups"
        if speedup_vals
        else ""
    )
    if g2_status == "PASS":
        s2_status = "Systems PASS · Panel Pending"
        s2_state = "active"
        s2_detail = (
            "Phases 2.1–2.4 built and verified: Sub-Turing Sculta-Pipe v0.2 parser, QuickXplain solver, "
            "Hanan A* router with bus bundling, Sugiyama seeder, rstar labeler, all 5 domain packs "
            "(figure, arch, plan, cad2d, wire), R2010 AC1024 DXF export, 515-token MCP server, and "
            f"live Sculta-Doc handoff. Gate 2 Systems Benchmark PASS ({g2_oracle}/{g2_total} SVG, "
            f"{g2_dxf}/{g2_dxf_total} DXF, {g2_sidecar}/{g2_total} sidecars, "
            f"{g2_defect_txt} structural defects, {g2_warm_txt} warm p50{speedup_clause}). "
            f"{g2_def_note}"
        )
    elif g2_status == "FAIL":
        s2_status = "Systems FAIL · Panel Pending"
        s2_state = "iterate"
        s2_detail = (
            "Phases 2.1–2.4 built: Sub-Turing Sculta-Pipe v0.2 parser, QuickXplain solver, "
            "Hanan A* router with bus bundling, Sugiyama seeder, rstar labeler, all 5 domain packs, "
            f"R2010 AC1024 DXF export, and MCP server. Gate 2 Systems Benchmark FAIL ({g2_oracle}/{g2_total} SVG, "
            f"{g2_dxf}/{g2_dxf_total} DXF, {g2_sidecar}/{g2_total} sidecars, "
            f"{g2_defect_txt} structural defects, {g2_warm_txt} warm p50). "
            f"{g2_def_note}"
        )
    elif g2_status == "INCOMPLETE":
        s2_status = "Systems Incomplete · Panel Pending"
        s2_state = "active"
        s2_detail = (
            "Phases 2.1–2.4 built: Sub-Turing Sculta-Pipe v0.2 parser, QuickXplain solver, "
            "Hanan A* router with bus bundling, Sugiyama seeder, rstar labeler, all 5 domain packs, "
            f"R2010 AC1024 DXF export, and MCP server. Gate 2 Systems Benchmark INCOMPLETE "
            f"(tasks_total={g2_total if g2_total is not None else 'missing'}, {g2_warm_txt} warm p50). "
            f"{g2_def_note}"
        )
    else:
        s2_status = "Built · Report Unavailable"
        s2_state = "active"
        s2_detail = (
            "Phases 2.1–2.4 built: Sub-Turing Sculta-Pipe v0.2 parser, QuickXplain solver, "
            "Hanan A* router with bus bundling, Sugiyama seeder, rstar labeler, all 5 domain packs, "
            "R2010 AC1024 DXF export, and MCP server. Gate 2 Systems Benchmark report is unavailable "
            f"or failed validation. {g2_def_note}"
        )

    return [
        {
            "id": "stage-0",
            "label": "Stage 0",
            "title": "Shared Foundation & Checks",
            "modules": ["sculta-core", "sculta-bench"],
            "status": "Built",
            "state": "done",
            "maturity": "built",
            "detail": (
                "Six Rust crates shared by every tool: safe undo history, layout checks, metadata sidecars, "
                "PNG contact sheets, and a compact 4-command agent server. Independent PDF and PowerPoint "
                "checkers verify every benchmark output."
            ),
        },
        {
            "id": "stage-1",
            "label": "Stage 1",
            "title": "Sculta-Doc First Release",
            "modules": ["sculta-doc"],
            "status": "Built · Closed via 1.7.1" if s15_verdict == "GO" else "Built · Baseline",
            "state": "done" if s15_verdict == "GO" else "iterate",
            "maturity": "built",
            "detail": (
                lambda p1: (
                    "Passed 20/20 independent PDF checks in milliseconds and hit "
                    f"{p1['pass_pct']:.1f}% pass rate with zero timeouts in a 72-run live agent trial "
                    f"(using {p1['ch_ratio']:.1f}×–{p1['px_ratio']:.1f}× fewer tokens per valid document than Chrome "
                    f"and python-pptx). Visual polish ({p1['sc_blind']:.2f} vs Chrome {p1['ch_blind']:.2f}) and fix retries "
                    + ("closed with Gate 1 GO in v1.7.1." if s15_verdict == "GO" else "stayed open.")
                )
            )(
                (
                    lambda tools: {
                        "pass_pct": tools.get("sculta-doc", {}).get("pass_rate_pct", 95.8),
                        "ch_ratio": (
                            tools["chrome-html"]["tokens_per_passing_artifact"]
                            / tools["sculta-doc"]["tokens_per_passing_artifact"]
                            if tools.get("sculta-doc", {}).get("tokens_per_passing_artifact")
                            and tools.get("chrome-html", {}).get("tokens_per_passing_artifact")
                            else 2.1
                        ),
                        "px_ratio": (
                            tools["python-pptx"]["tokens_per_passing_artifact"]
                            / tools["sculta-doc"]["tokens_per_passing_artifact"]
                            if tools.get("sculta-doc", {}).get("tokens_per_passing_artifact")
                            and tools.get("python-pptx", {}).get("tokens_per_passing_artifact")
                            else 4.4
                        ),
                        "sc_blind": tools.get("sculta-doc", {}).get("mean_blind_score", 3.74),
                        "ch_blind": tools.get("chrome-html", {}).get("mean_blind_score", 4.39),
                    }
                )((benchmarks.get("gate1_live_panel_v1_0") or {}).get("tools") or {})
            ),
        },
        {
            "id": "stage-1-5",
            "label": "Stage 1.5",
            "title": (
                "Polish, Tufte Visuals & Gate 1 GO (v1.5–1.7.1)"
                if s15_verdict == "GO"
                else "Polish, Tufte Visuals & Craft (v1.5–1.7.1)"
            ),
            "modules": ["sculta-doc", "sculta-bench"],
            "status": s15_status,
            "state": s15_state,
            "maturity": "built",
            "detail": s15_detail,
        },
        {
            "id": "stage-2",
            "label": "Stage 2",
            "title": "Sculta-2D & Five Diagram Packs",
            "modules": ["sculta-2d", "sculta-bench"],
            "status": s2_status,
            "state": s2_state,
            "maturity": "built",
            "detail": s2_detail,
        },
        {
            "id": "stage-3",
            "label": "Stage 3",
            "title": "Eight Expansion Concepts",
            "modules": [
                "sculta-eda",
                "sculta-motion",
                "sculta-viz",
                "sculta-img",
                "sculta-audio",
                "sculta-stage",
                "sculta-slice",
                "sculta-web",
            ],
            "status": "Notional · Concept",
            "state": "planned",
            "maturity": "notional",
            "detail": (
                "Design briefs only. None of these eight tools are prototyped, built, or benchmarked yet. "
                "Each outlines how the same 4-command loop and automatic checks could extend to circuit boards, "
                "video, scientific charts, images, audio, 3D scene framing, local data slices, and low-priority static sites."
            ),
        },
    ]


def _build_variants(benchmarks: dict[str, Any]) -> list[dict[str, Any]]:
    doc_base = f"{ORG_URL}/sculta-variants/blob/main/docs"
    g2 = benchmarks.get("gate2_systems")
    g2_def = benchmarks.get("gate2_live_panel_deferral") or GATE2_LIVE_PANEL_DEFERRAL
    g2_def_tag = (
        f"{g2_def.get('status', 'PENDING — Quota-Gated')} "
        f"({g2_def.get('decision_id', 'D-012')}, {g2_def.get('snapshot_utc', '2026-12-22T04:46:41Z')})"
    )
    g2_status = g2.get("systems_gate_status") if isinstance(g2, dict) else None
    g2_summary = (g2.get("summary") or {}) if isinstance(g2, dict) else {}
    g2_s2d = g2_summary.get("sculta_2d") if isinstance(g2_summary.get("sculta_2d"), dict) else {}
    g2_total = g2_summary.get("tasks_total")
    g2_oracle = g2_s2d.get("oracle_passed")
    g2_dxf = g2_s2d.get("dxf_passed")
    g2_dxf_total = g2_s2d.get("dxf_total")
    g2_sidecar = g2_s2d.get("sidecar_passed")
    g2_warm = g2_s2d.get("warm_p50_ms")
    g2_warm_txt = f"{float(g2_warm):.2f} ms" if _is_finite_number(g2_warm) else "unavailable"
    g2_defect_txt = (
        f"{((g2_total - g2_oracle) / g2_total) * 100.0:.1f}%"
        if (_is_nonneg_int(g2_total) and g2_total > 0 and _is_nonneg_int(g2_oracle))
        else "unavailable"
    )
    if g2_status == "PASS":
        s2d_status = "Built · Systems PASS"
        s2d_state = "active"
        s2d_note = (
            "Phases 2.1–2.4 systems gate PASS across all 5 packs (figure, arch, plan, cad2d, wire): "
            f"{g2_oracle}/{g2_total} independent usvg/resvg SVG oracle, {g2_dxf}/{g2_dxf_total} ezdxf DXF oracle, "
            f"{g2_sidecar}/{g2_total} sidecars, {g2_defect_txt} structural defects, and {g2_warm_txt} warm p50. "
            f"Live multi-provider Gate 2 agent panel is {g2_def_tag}."
        )
        s2d_summary_gate = (
            f"Gate 2 systems {g2_oracle}/{g2_total} SVG & {g2_dxf}/{g2_dxf_total} DXF at {g2_warm_txt} warm p50"
        )
        s2d_threshold = (
            f"Systems gate PASS ({g2_defect_txt} defects across {g2_total} tasks, {g2_warm_txt} warm p50). "
            f"Live agent panel (≥3× fewer retries vs raw SVG, beats d2 blind rubric) {g2_def_tag}."
        )
    elif g2_status == "FAIL":
        s2d_status = "Built · Systems FAIL"
        s2d_state = "iterate"
        s2d_note = (
            "Phases 2.1–2.4 systems gate FAIL: "
            f"{g2_oracle}/{g2_total} independent usvg/resvg SVG oracle, {g2_dxf}/{g2_dxf_total} ezdxf DXF oracle, "
            f"{g2_sidecar}/{g2_total} sidecars, {g2_defect_txt} structural defects, and {g2_warm_txt} warm p50. "
            f"Live multi-provider Gate 2 agent panel is {g2_def_tag}."
        )
        s2d_summary_gate = (
            f"Gate 2 systems FAIL ({g2_oracle}/{g2_total} SVG & {g2_dxf}/{g2_dxf_total} DXF at {g2_warm_txt} warm p50)"
        )
        s2d_threshold = (
            f"Systems gate FAIL ({g2_defect_txt} defects across {g2_total} tasks, {g2_warm_txt} warm p50). "
            f"Live agent panel (≥3× fewer retries vs raw SVG, beats d2 blind rubric) {g2_def_tag}."
        )
    elif g2_status == "INCOMPLETE":
        s2d_status = "Built · Systems Incomplete"
        s2d_state = "active"
        s2d_note = (
            f"Phases 2.1–2.4 systems gate INCOMPLETE (tasks_total={g2_total if g2_total is not None else 'missing'}, "
            f"{g2_warm_txt} warm p50). Live multi-provider Gate 2 agent panel is {g2_def_tag}."
        )
        s2d_summary_gate = (
            f"Gate 2 systems INCOMPLETE (tasks_total={g2_total if g2_total is not None else 'missing'})"
        )
        s2d_threshold = (
            f"Systems gate INCOMPLETE (tasks_total={g2_total if g2_total is not None else 'missing'}). "
            f"Live agent panel (≥3× fewer retries vs raw SVG, beats d2 blind rubric) {g2_def_tag}."
        )
    else:
        s2d_status = "Built · Report Unavailable"
        s2d_state = "active"
        s2d_note = (
            "Phases 2.1–2.4 built across all 5 packs (figure, arch, plan, cad2d, wire); "
            f"Gate 2 systems report is unavailable or failed validation. Live multi-provider Gate 2 agent panel is {g2_def_tag}."
        )
        s2d_summary_gate = "Gate 2 systems report unavailable"
        s2d_threshold = (
            "Systems gate report unavailable or invalid. "
            f"Live agent panel (≥3× fewer retries vs raw SVG, beats d2 blind rubric) {g2_def_tag}."
        )
    panel_v15 = benchmarks.get("gate1_live_panel_v1_5")
    s15_verdict = (
        str(panel_v15.get("overall_gate1_status") or panel_v15.get("gate_status") or "COMPLETE")
        if isinstance(panel_v15, dict)
        else ""
    )
    if s15_verdict == "GO":
        sdoc_status = "Built · Gate 1 GO"
        sdoc_state = "done"
    elif panel_v15:
        sdoc_status = "Built · Tuning"
        sdoc_state = "iterate"
    else:
        sdoc_status = "Built · Provisional"
        sdoc_state = "iterate"
    return [
        {
            "id": "sculta-core",
            "name": "sculta-core",
            "stage": "Stage 0",
            "status": "Built · Shipped",
            "state": "done",
            "maturity": "built",
            "role": "Shared Rust engine used by every tool in the suite",
            "replaces": "Custom one-off agent servers, inconsistent errors, and unverified outputs",
            "tier": "Foundation",
            "language_stack": "Rust workspace (6 WASM-clean crates: history, checks, metadata, proofs, server, core)",
            "summary": (
                "Gives every tool in this organization the same four commands (eval, inspect, tx, export), "
                "automatic rollback when an edit breaks checks, fast PNG preview grids, Day-1 WASM host seams "
                "(AssetStore, Clock), 25 canonical diagnostic codes (including Tufte scale/encoding checks), and "
                "companion .sculta-meta.json files that share bounds and colors across tools."
            ),
            "how_it_works": (
                "Every tool plugs into the same small engine instead of inventing its own interface. "
                "Upfront instructions sent to an AI agent stay under 1,000 tokens, and extra docs load only when asked. "
                "When a build fails a rule, the engine restores the last working snapshot in milliseconds, so bad edits never stick."
            ),
            "use_cases": [
                "Give any new sculta tool automatic undo and rollback on broken edits with minimal extra code.",
                "Keep upfront AI agent tool prompts compact, pulling syntax guides only when needed via inspect.",
                "Render multi-page PNG contact sheets on the CPU with no browser or graphics card required.",
                "Pass exact dimensions, color palettes, and version locks from one tool to the next using sidecar files.",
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
            "killer_lints": ["Box overlap checks", "Text contrast math (WCAG 2.1)", "File hash lock checks"],
            "handoffs": "Defines .sculta-meta.json and .sculta-lock.json files read and written across the whole suite.",
            "amputations": ["Does not render any specific file format itself", "Does not call external websites or services"],
            "gate_threshold": "100% tests passing, zero linter warnings, and under 1,000 prompt tokens enforced in CI.",
            "repo_url": f"{ORG_URL}/sculta-core",
            "doc_url": f"{doc_base}/00-suite-charter.md",
        },
        {
            "id": "sculta-doc",
            "name": "Sculta-Doc",
            "stage": "Stage 1 / 1.5–1.7.1",
            "status": sdoc_status,
            "state": sdoc_state,
            "maturity": "built",
            "role": "Slide decks, technical briefs, RFCs, and A1 conference posters",
            "replaces": "Fragile python-pptx pixel math, verbose LaTeX, and slow headless Chrome PDF runs",
            "tier": "Tier 2 · Typst + built-in @sculta/doc helpers",
            "language_stack": "Pure-Rust Typst 0.15.1 + bundled open fonts (IBM Plex, JetBrains Mono) + layout checker + Stage 1.6 Tufte & Stage 1.7 craft",
            "summary": (
                "Turns concise text files into polished PDF, SVG, and PNG documents in a few milliseconds "
                "(87/87 tests, 595 MCP tokens). Stage 1.6 adds exact-zero #bar-chart, #dot-interval, #sparkline, "
                "#slopegraph, #small-multiples, and SCALE_INTEGRITY guards; Stage 1.7.1 adds executive cover KPI strips, "
                "connected milestone tracks, borderless numbered rule cards, hero poster headers, and refined dark-theme contrast. "
                "Before returning a file, it measures the exact position, size, and contrast of every text line, image, and box "
                "so broken slides are caught immediately."
            ),
            "how_it_works": (
                "AI models already know how to write Typst, so Sculta-Doc layers simple helpers (#cover-slide, #metric, "
                "#bar-chart, #card) on top and runs Typst right inside Rust without launching Chrome. "
                "After layout, it walks the finished page geometry directly to flag text spillover, overlaps, unreadable contrast, "
                "and tiny fonts, then sends back a compact PNG grid so the agent can verify the result at a glance."
            ),
            "use_cases": [
                "Create 16:9 or 4:3 pitch, launch, and status decks with clean cover cards, bar charts, timelines, and page footers.",
                "Write 2-page technical briefs, incident reports, and hardware lists on Letter or A4 paper with crisp tables and code labels.",
                "Lay out single-sheet A1 conference posters that enforce large readable fonts and fail if content spills onto page 2.",
                "Lock finished one-pagers to a specific version number, date, and file fingerprint for repeatable rebuilds.",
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
            "killer_lints": ["Page & slide spillover", "Text/line overlaps", "Readable contrast (light & dark)", "Font floors & literal \\$ typos", "Alignment jitter", "Image sharpness & missing files", "Version lock drift"],
            "handoffs": "Imports charts and diagrams with their .sculta-meta.json files; exports PDF, SVG, PNG, and matching sidecars.",
            "amputations": ["No lossless .pptx, .docx, or InDesign import/export (use sculta-doc-migrate skill to re-author legacy decks)", "No internet package downloads", "No slide animations (planned for Sculta-Motion)"],
            "gate_threshold": "At least 50× faster than Chrome PDF+PNG, half the tokens, 95%+ independent PDF pass, and oracle-gated blind visual quality matching Chrome (v2 Gate 1: 0 credit on oracle fail/timeout).",
            "repo_url": f"{ORG_URL}/sculta-doc",
            "doc_url": f"{doc_base}/01-sculta-doc-brief.md",
            "extra_links": [
                {
                    "label": "Legacy Migration Skill",
                    "url": f"{ORG_URL}/sculta-doc/blob/main/skills/sculta-doc-migrate/SKILL.md",
                }
            ],
        },
        {
            "id": "sculta-2d",
            "name": "Sculta-2D",
            "stage": "Stage 2 (Phases 2.1–2.4)",
            "status": s2d_status,
            "state": s2d_state,
            "maturity": "built",
            "in_progress_note": s2d_note,
            "role": "Clean technical diagrams, system maps, floor plans, 2D CAD, and wireframes",
            "replaces": "Guessing raw SVG coordinates, cramped Mermaid graphs, and fragile drawing scripts",
            "tier": "Tier 3 · Short directional layout language",
            "language_stack": "Pure-Rust 3-crate WASM-clean workspace (sculta-scene2d, sculta-route, sculta-2d): cosmic-text glyph sizing, kasuari QuickXplain solver, Hanan A* router, rstar labeler, 5 domain packs, R2010 AC1024 DXF writer",
            "summary": (
                "Lets an agent describe relationships (or opt into layout(\"layered\", dir=\"lr\") auto-arrangement) "
                "instead of guessing x/y numbers, then computes sized boxes, obstacle-avoiding bus-bundled arrows, "
                "and non-overlapping labels (339/339 default, 316/316 no-default, 9/9 release tests; 515 MCP tokens; "
                f"182 raw / 227 JSON grammar tokens; {s2d_summary_gate}; WASM_TREE_CLEAN)."
            ),
            "how_it_works": (
                "Models struggle with exact 2D coordinates because they cannot see text widths while writing code. "
                "The tool measures every label first with cosmic-text, seeds optional hierarchical ranks via Sugiyama, "
                "solves relative placement constraints with deterministic dyadic strengths and QuickXplain conflict reporting, "
                "routes orthogonal connectors around obstacles with parallel bus bundling (Hanan A*), places labels "
                "through an rstar multi-slot solver, and verifies collisions and contrast before export across all 5 packs."
            ),
            "use_cases": [
                "Technical diagrams (figure pack): state machines, layered DAGs, grouped signal paths, and callouts with clean labels.",
                "System maps (arch pack): cloud networks, trust zones, and queues checked for unencrypted crossings or single points of failure.",
                "Floor plans (plan pack): rooms, workshops, and server racks checked for door swings, walkway widths, and BFS egress.",
                "2D CAD & wireframes (cad2d/wire packs): flat machined brackets (R2010 ASCII DXF + import_proj() 3D bridge) and UI wireframes with large tap targets.",
            ],
            "example_snippet": (
                'pack("figure")\n'
                'units("px")\n'
                'theme("clean-light")\n'
                'layout("layered", dir="lr")\n'
                '\n'
                'client = node("Client", sublabel="Web / CLI")\n'
                'api = box("API Gateway", sublabel="REST + gRPC")\n'
                'worker = box("Job Worker", sublabel="async")\n'
                'db = box("Primary DB", sublabel="pg17")\n'
                '\n'
                'arrow(client -> api, role="flow", label="request")\n'
                'arrow(client -> api, role="flow", label="telemetry")\n'
                'arrow(api -> worker, role="flow", label="enqueue")\n'
                'arrow(api -> db, role="flow", label="read")\n'
                'arrow(worker -> db, role="flow", label="write")'
            ),
            "killer_lints": ["QuickXplain conflict attribution", "Overlapping boxes & near gaps", "Unconnected ports", "Line crossings", "WCAG contrast & parity", "Blocked exits & open DXF"],
            "handoffs": "Live Sculta-2D -> Sculta-Doc .sculta-meta.json handoff verified (6 assets + 2 negative controls in check-handoff CI); exports SVG, PNG, R2010 ASCII DXF, and sidecars, plus sandboxed import_proj() 3D bridge.",
            "amputations": ["No artistic or character illustration", "No .dwg, .ai, or .fig round-tripping", "No interactive drawing window"],
            "gate_threshold": s2d_threshold,
            "repo_url": f"{ORG_URL}/sculta-2d",
            "doc_url": f"{doc_base}/02-sculta-2d-brief.md",
            "extra_links": [
                {
                    "label": "Phase 2.3 Spec",
                    "url": f"{doc_base}/15-sculta-2d-phase23-spec.md",
                },
                {
                    "label": "Phase 2.4 Spec",
                    "url": f"{doc_base}/16-sculta-2d-phase24-spec.md",
                },
                {
                    "label": "Gate 2 Report",
                    "url": f"{doc_base}/17-gate2-benchmark-report.md",
                },
            ],
        },
        {
            "id": "sculta-eda",
            "name": "Sculta-EDA",
            "stage": "Stage 3",
            "status": "Notional · Concept",
            "state": "planned",
            "maturity": "notional",
            "role": "Headless circuit schematics and PCB layout generation",
            "replaces": "Hand-editing fragile KiCad coordinate files and clicking through PCB menus",
            "tier": "Tier 3 · Symbolic pin-to-net language",
            "language_stack": "Planned single-package 4-stage compiler: typed part catalog, Semantic Netlist IR, sculta-route (schematics only), pluggable Pathfinder/Specctra PCB routing, Board IR physics-proxy lints",
            "summary": (
                "One package organized into four compiler stages over two internal IRs (Semantic Netlist IR and 2.5D Placed/Routed Board IR). "
                "Lets an agent wire electronic parts by pin name, validate electrical rules and physics-proxy hazards, "
                "and export deterministic-UUID KiCad and factory board files."
            ),
            "how_it_works": (
                "Stage 1 resolves a closed-world typed part catalog into Semantic Netlist IR for ERC and projects readable schematics via sculta-route + sculta-scene2d. "
                "Stage 2 runs 2.5D placement with bidirectional 3D keepouts exchanged with 3D sculta. "
                "Stage 3 pairs physics-critical pre-routing with pluggable general routing (pure-Rust Pathfinder or Specctra DSN/SES) and 2.5D copper pours. "
                "Stage 4 audits DRC and physics-proxy rules identically on internal or externally routed .kicad_pcb files paired with .sculta-meta.json."
            ),
            "use_cases": [
                "Wire microcontrollers, USB-C ports, and power regulators against a typed part catalog with automatic voltage-domain checks.",
                "State decoupling, differential-pair, hot-loop, and Kelvin sense rules directly in the DSL.",
                "Exchange bidirectional keepouts_3d and board_outline constraints with 3D sculta for matching enclosures.",
                "Audit externally or manually routed .kicad_pcb boards via Stage 4 DRC and physics-proxy checks.",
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
            "killer_lints": ["ERC shorts, floating pins & domains", "DRC clearance & unrouted nets", "Return-path splits & hot-loop area", "Decoupling impedance & diff-pair skew", "Crosstalk run, Kelvin & via ampacity"],
            "handoffs": "Planned to export .kicad_sch, deterministic-UUID .kicad_pcb, Specctra .dsn/.ses, Gerber/Excellon, SPICE, and bidirectional keepouts_3d/board_outline with 3D sculta.",
            "amputations": ["No full analog SPICE or RF EM field simulation", "No proprietary Altium or OrCAD import", "No fragile GUI-to-DSL decompilation (uses layout.lock.json instead)"],
            "gate_threshold": "100% kicad-cli ERC/DRC pass, zero Layer 1 physics-proxy violations, and blind EE review across 15 reference boards.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#1-sculta-eda--schematics--pcb-layouts-high-moat-vertical",
            "extra_links": [
                {
                    "label": "EDA Architecture Notes",
                    "url": f"{doc_base}/12-sculta-eda-architecture-notes.md",
                }
            ],
        },
        {
            "id": "sculta-motion",
            "name": "Sculta-Motion",
            "stage": "Stage 3",
            "status": "Notional · Concept",
            "state": "planned",
            "maturity": "notional",
            "role": "Short technical explainer videos, algorithm demos, and animated charts",
            "replaces": "Slow Python Manim renders, browser-heavy Remotion, and After Effects scripts",
            "tier": "Tier 3 · Timeline animation language",
            "language_stack": "Planned reuse of sculta-core + Sculta-2D shapes + fast parallel CPU frame rendering",
            "summary": (
                "Designed to animate shapes from Sculta-2D, charts, or images on a clean timeline, "
                "catching unreadable flashing captions and overlapping objects before rendering video."
            ),
            "how_it_works": (
                "Video tools usually force you to wait seconds or minutes just to spot a label flashing too fast. "
                "By checking every frame mathematically in Rust, we expect to flag collisions, sudden jumps, and text that "
                "stays on screen too briefly for humans to read, returning a quick storyboard strip before encoding MP4."
            ),
            "use_cases": [
                "Turn a system diagram from Sculta-2D into a short narrated walkthrough highlighting each data step.",
                "Line up visual cuts and caption timings directly to beat cues from Sculta-Audio.",
                "Catch text that disappears faster than 180 words per minute or loses contrast mid-fade.",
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
            "killer_lints": ["Reading-speed timing checks", "Overlaps across animation frames", "Contrast checks during fades"],
            "handoffs": "Planned to read actors from Sculta-2D/Viz/Img and timing cues from Audio; export MP4, WebM, GIF, or web animation JSON.",
            "amputations": ["No 3D character rigging or movie VFX", "No multi-camera live footage editing"],
            "gate_threshold": "20× faster storyboard proofs than Manim or Remotion with zero timing defects across 15 explainers.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#2-sculta-motion--technical-explainers--data-video-high-moat-vertical",
        },
        {
            "id": "sculta-viz",
            "name": "Sculta-Viz",
            "stage": "Stage 3",
            "status": "Notional · Concept",
            "state": "planned",
            "maturity": "notional",
            "role": "Scientific charts, Tufte integrity lints, and interactive web widgets",
            "replaces": "Trial-and-error Matplotlib scripts with clipped legends, deceptive axes, and colliding labels",
            "tier": "Tier 1 + Tier 2 · Vega-Lite + scientific packs",
            "language_stack": "Planned Vega-Lite wrapper + stat/field/multi/geo packs over sculta-scene2d",
            "summary": (
                "Reuses pretrained Vega-Lite JSON for standard charts and adds four scientific packs "
                "(stat, field, multi, geo) with Tufte scale/evidence lints, figure_contract sidecars, "
                "and dual static + interactive web export."
            ),
            "how_it_works": (
                "Rather than inventing a charting DSL from scratch, Sculta-Viz wraps Vega-Lite and layers "
                "scientific modalities (raincloud, volcano, clustered heatmaps, small multiples, choropleths) "
                "onto sculta-scene2d. It enforces zero-based bars, grayscale/CVD separation, and figure_contract "
                "provenance, then emits the exact same SVG for print/decks and a tiny progressive-enhancement web widget."
            ),
            "use_cases": [
                "Plot distributions, volcano/Manhattan hits, clustered heatmaps with dendrograms, and aligned small multiples.",
                "Enforce exact-zero baselines, lie-factor bounds, Unicode minus, tnum alignment, and CVD luminance survival.",
                "Export static SVG/PDF/PNG plus a progressive-enhancement interactive HTML widget sharing the exact same SVG.",
                "Attach figure_contract provenance (units, denominators, uncertainty, missing policy) to Sculta-Doc and Motion.",
            ],
            "example_snippet": (
                '{\n'
                '  "pack": "stat",\n'
                '  "mark": "dot_interval",\n'
                '  "unit": "ms",\n'
                '  "missing": "gap",\n'
                '  "export": ["svg", "web_widget"]\n'
                '}'
            ),
            "killer_lints": ["Scale & zero-baseline integrity", "Evidence completeness", "Grayscale/CVD perceptual encoding", "Occlusion & label repulsion", "Data-ink hygiene (warning)"],
            "handoffs": "Planned to consume slices from sculta-slice and export SVG, PDF, PNG, interactive chart bundles, and figure_contract sidecars.",
            "amputations": ["No bespoke illustrated infographics (owned by Sculta-2D)", "No live BI dashboard server"],
            "gate_threshold": "Dual-gate oracle (Gate A math parity; Gate B visual/CVD + Playwright interactive check) and <2% occlusion across 25 datasets.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#3-sculta-viz--scientific-visualization-tufte-lints--interactive-web-charts-stage-3c",
        },
        {
            "id": "sculta-img",
            "name": "Sculta-Img",
            "stage": "Stage 3",
            "status": "Notional · Concept",
            "state": "planned",
            "maturity": "notional",
            "role": "Repeatable image processing, device mockups, and 3D texture maps",
            "replaces": "Brittle ImageMagick/Python scripts and manual Photoshop batch actions",
            "tier": "Tier 3 · Step-by-step image pipeline language",
            "language_stack": "Planned pure-Rust image, text, and pixel-level contrast checker",
            "summary": (
                "Takes existing photos or artwork and applies deterministic steps "
                "(cropping, device framing, sprite packing, texture maps) while checking seams and text legibility."
            ),
            "how_it_works": (
                "Image scripts often ship subtle flaws like jagged seams on tileable textures or unreadable white badges "
                "over bright corners of a screenshot. Because every step runs in a repeatable pipeline, the checker can "
                "inspect actual pixels under labels, test edge seams mathematically, and flag frayed transparent edges."
            ),
            "use_cases": [
                "Turn flat materials into seamless tileable texture packs ready for 3D sculta scenes.",
                "Place app screenshots inside clean device frames with contrast-checked release badges.",
                "Pack game or UI sprite sheets with guaranteed spacing between icons so edges never bleed.",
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
            "killer_lints": ["Visible tile seams", "Transparent edge halos", "Text contrast over photos", "3D normal-map orientation checks"],
            "handoffs": "Planned to export PNG, WebP, high-dynamic-range, and GPU textures plus metadata describing safe crop regions.",
            "amputations": ["No subjective photo retouching, object removal, or AI image generation"],
            "gate_threshold": "100% seam, texture, and contrast pass with 10× faster runs than ImageMagick or browser pipelines.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#4-sculta-img--deterministic-image-pipelines-mockups--pbr-textures-pipeline-stage",
        },
        {
            "id": "sculta-audio",
            "name": "Sculta-Audio",
            "stage": "Stage 3",
            "status": "Notional · Concept",
            "state": "planned",
            "maturity": "notional",
            "role": "Headless sound effects, voice cleanup, and loudness mastering",
            "replaces": "Heavy desktop audio apps and cryptic FFmpeg command strings",
            "tier": "Tier 3 · Left-to-right signal-chain language",
            "language_stack": "Planned pure-Rust audio processing + standard loudness meter + waveform preview",
            "summary": (
                "Designed to generate crisp sound effects and balance voice with background music, "
                "catching distortion, volume drift, clicks, and muddiness automatically."
            ),
            "how_it_works": (
                "Agents cannot listen to audio directly, so errors hide inside long FFmpeg command lines. "
                "A readable left-to-right audio chain lets the tool measure loudness (LUFS), peak distortion, "
                "mono playback issues, and speech clarity directly, returning a waveform picture plus beat timestamps for video sync."
            ),
            "use_cases": [
                "Master voiceover plus background music to standard web (-14 LUFS) or podcast (-16 LUFS) loudness.",
                "Create clean interface clicks, chimes, and explainer sound effects without opening an audio workstation.",
                "Export exact beat and voice timestamps so Sculta-Motion cuts visuals right on cue.",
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
            "killer_lints": ["Peak clipping & distortion", "Standard loudness targets", "Mono compatibility", "Splice clicks & speech masking"],
            "handoffs": "Planned to export 24-bit WAV, FLAC, OGG, and MIDI plus beat timing metadata for Sculta-Motion.",
            "amputations": ["No live instrument or microphone recording", "No external audio plugin hosting in v1"],
            "gate_threshold": "Zero clipping, click, or loudness defects across 15 mixing tasks with verified video timing sync.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#5-sculta-audio--headless-dsp-sound-design--mastering-pipeline-stage--vertical",
        },
        {
            "id": "sculta-stage",
            "name": "Sculta-Stage",
            "stage": "Stage 3 · 3D",
            "status": "Notional · Concept",
            "state": "planned",
            "maturity": "notional",
            "role": "Automatic 3D camera framing, cutaways, and non-overlapping callout labels",
            "replaces": "Guessing 3D camera coordinates and slow headless-browser screenshot loops",
            "tier": "Tier 2 · JSON manifest + simple adapter hook",
            "language_stack": "Planned manifest reader + fast CPU depth renderer + Sculta-2D label routing",
            "summary": (
                "Picks clear camera angles, cutaways, and clean 2D callout labels for static "
                "3D mechanical assemblies or educational anatomy atlases without forcing apps to rewrite in Rust."
            ),
            "how_it_works": (
                "Choosing a clear camera angle by guessing x/y/z coordinates is slow in headless browsers. "
                "By checking which parts hide behind others on the CPU, the tool could pick angles where key parts stay visible, "
                "keep labels from overlapping or clipping on both wide and phone screens, and send simple camera JSON back to any existing viewer."
            ),
            "use_cases": [
                "Mechanical assemblies: frame exploded 3D sculta product models cleanly for both desktop and mobile viewports.",
                "Educational atlases: compose non-clinical anatomy views with cutaways and tidy pointer labels.",
                "Easy adoption: describe scenes with a plain JSON file or a tiny ~60-line adapter script in Python or Node.",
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
            "killer_lints": ["Cut-off framing on any screen", "Hidden target parts (occlusion)", "Crossing callout lines", "Surface-gap & contrast checks"],
            "handoffs": "Planned to export contact sheets, camera JSON presets, and 2D anchor files for Sculta-Doc and Motion.",
            "amputations": ["Educational only (no medical diagnosis or clinical hospital imaging)", "No 3D modeling or ML segmentation", "No built-in WebGL viewer"],
            "gate_threshold": "95%+ pass rate compared against a headless browser check across 15 scenes, 25× faster proofs.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#6-sculta-stage--headless-3d-staging-framing--domain-atlas-choreography-stage-3d",
        },
        {
            "id": "sculta-slice",
            "name": "sculta-slice",
            "stage": "Stage 3 (Appendix)",
            "status": "Notional · Concept",
            "state": "planned",
            "maturity": "notional",
            "role": "Read-only local data slicer feeding Sculta-Viz and Sculta-Doc",
            "replaces": "Dumping huge raw tables into agent prompts and ad-hoc notebook scripts",
            "tier": "Tier 1 · Wraps DuckDB and SQLite SQL",
            "language_stack": "Planned read-only SQL runner + empty/null/row-cap checks + metadata export",
            "summary": (
                "Lets an agent explore frozen local data files (.duckdb, .sqlite, .parquet) "
                "using small schema summaries and safe SQL queries, outputting tidy slices ready for charts and tables."
            ),
            "how_it_works": (
                "Passing giant tables into an AI prompt wastes tokens and causes mistakes. "
                "By keeping queries strictly read-only against local snapshot files and checking for empty results, missing keys, "
                "and runaway row counts, it would hand clean, labeled summaries straight to Sculta-Viz and Sculta-Doc."
            ),
            "use_cases": [
                "Inspect large local benchmark or log files without overloading an agent's context window.",
                "Save named intermediate query steps with clear history across multi-step analyses.",
                "Feed clean CSV or Parquet summaries directly into Sculta-Viz charts or Sculta-Doc tables.",
            ],
            "example_snippet": "SELECT tool, median(warm_ms) AS p50_ms\nFROM runs\nGROUP BY tool\nORDER BY p50_ms ASC LIMIT 10;",
            "killer_lints": ["Missing or broken key checks", "Empty-result guard", "Maximum row-count guard"],
            "handoffs": "Planned to export CSV or Parquet slices with schema notes straight into Sculta-Viz and Sculta-Doc.",
            "amputations": ["Local snapshot files only: no live databases or web scraping"],
            "gate_threshold": "Optional helper verified end-to-end feeding Sculta-Viz charts and Sculta-Doc tables.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#appendix-a-optional-closed-snapshot-data-slicer-sculta-slice-connector",
        },
        {
            "id": "sculta-web",
            "name": "Sculta-Web",
            "stage": "Stage 3E (Appendix)",
            "status": "Notional · Low Priority",
            "state": "planned",
            "maturity": "notional",
            "role": "Closed-world static sites with multi-viewport layout and token verification",
            "replaces": "Unchecked static HTML/CSS edits and slow browser-only layout verification loops",
            "tier": "Tier 1.5 → Tier 2 · HTML/CSS + policy",
            "language_stack": "Planned pure-Rust blitz-dom/stylo + taffy + parley wrapper; optional compile-away <sc-*>",
            "summary": (
                "Low-priority Stage 3E appendix parked behind Stage 3D. Wraps an off-the-shelf Rust HTML/CSS "
                "layout subset with a policy manifest to verify multi-viewport layout, accessibility, design tokens, "
                "broken refs, and two-plane contrast before serving zero-build static bundles."
            ),
            "how_it_works": (
                "Models already write strong HTML/CSS, so Step 1 (Tier 1.5) adds zero new authoring syntax — just "
                "a compact sculta-web.json / DESIGN.md policy manifest declaring breakpoints, planes, and finite UI states. "
                "Step 2 (optional Tier 2 <sc-*> compile-away elements) unlocks only if Step 1 reveals recurring ARIA or token drift."
            ),
            "use_cases": [
                "Verify responsive breakpoints (1440 / 960 / 390 px) and horizontal overflow in milliseconds without launching Chrome.",
                "Catch off-palette colors, broken #fragment anchors, missing assets/fonts, and bundle weight bloat deterministically.",
                "Audit stateful two-plane contrast, focus rings, ARIA wiring, and table equivalents for charts (dogfooding site/).",
            ],
            "example_snippet": (
                '{\n'
                '  "viewports": [1440, 960, 390],\n'
                '  "planes": ["blueprint", "vellum"],\n'
                '  "policy": "DESIGN.md",\n'
                '  "oracle": "playwright+axe"\n'
                '}'
            ),
            "killer_lints": ["A11Y violations", "Design token drift", "Broken refs & anchors", "Bundle weight budgets", "Two-plane contrast"],
            "handoffs": "Planned to consume SVG/meta from Sculta-2D/Viz/Img/Doc and emit multi-file static web bundles with SHA-256 manifests.",
            "amputations": ["No open-world SPAs, arbitrary JS, or live auth/APIs", "No custom CSS layout engine", "No legacy HTML/CSS round-tripping"],
            "gate_threshold": "Parked behind Stage 3D. Step 1: >=20× faster proofs vs Playwright + axe-core parity; Step 2 gated on Step 1 evidence.",
            "repo_url": f"{ORG_URL}/sculta-variants",
            "doc_url": f"{doc_base}/03-stage3-portfolio-briefs.md#appendix-b-optional-low-priority-sculta-web-stage-3e--closed-world-static-sites",
        },
    ]


def _build_language_map() -> dict[str, Any]:
    path = ROOT / "docs" / "language-map.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    languages = raw.get("languages", [])
    langs_by_id = {entry["id"]: entry for entry in languages}
    lowerings_raw = raw.get("lowerings", [])
    narrow_waists = raw.get("narrow_waists", [])
    boundaries = raw.get("ecosystem_boundaries", [])

    enriched_lowerings: list[dict[str, Any]] = []
    sculta_count = 0
    baseline_count = 0
    for lw in lowerings_raw:
        if lw.get("status") == "baseline":
            baseline_count += 1
        else:
            sculta_count += 1
        src = langs_by_id.get(lw.get("from", ""), {})
        target_names = [langs_by_id.get(tid, {}).get("name", tid) for tid in lw.get("to", [])]
        enriched = dict(lw)
        enriched["from_name"] = src.get("name", lw.get("from", ""))
        enriched["from_syntax"] = src.get("syntax_class", "")
        enriched["from_semantics"] = src.get("semantics_class", "")
        enriched["from_exposure"] = src.get("pretraining_exposure", "")
        enriched["from_containment"] = list(src.get("containment", []))
        enriched["target_names"] = target_names
        enriched_lowerings.append(enriched)

    return {
        "schema_version": raw.get("schema_version", "1.0"),
        "source_url": f"{ORG_URL}/sculta-variants/blob/main/docs/language-map.json",
        "summary": {
            "languages_total": len(languages),
            "sculta_lowerings": sculta_count,
            "baseline_lowerings": baseline_count,
            "narrow_waists_count": len(narrow_waists),
            "boundaries_count": len(boundaries),
        },
        "lowerings": enriched_lowerings,
        "narrow_waists": narrow_waists,
        "ecosystem_boundaries": boundaries,
    }


def _build_protocol() -> dict[str, Any]:
    return {
        "mechanisms": [
            {"title": "Compact 4-command setup", "detail": "Every tool exposes just four verbs (under 1,000 prompt tokens total). Syntax guides load only when asked."},
            {"title": "Named targets, not pixels", "detail": "Agents refer to logical names like card_metrics or east_of instead of guessing raw coordinates or IDs."},
            {"title": "Automatic rollback on failure", "detail": "Strict mode restores the last working snapshot in milliseconds whenever syntax or layout checks fail."},
            {"title": "Fast, deterministic rules", "detail": "Clear math checks catch spillover, overlaps, and contrast flaws. Clean builds reply with minimal output."},
            {"title": "Instant preview sheets", "detail": "Compact PNG contact sheets let agents check the real look on the CPU without starting a browser."},
            {"title": "Narrow scope by design", "detail": "Skipping messy legacy file round-trips and GUI editors keeps outputs predictable and small."},
        ],
        "verbs": [
            {"name": "eval", "role": "Build the file against your current draft, run automatic checks, and optionally render a preview grid."},
            {"name": "inspect", "role": "Read page sizes, errors, named targets, or starter guides without changing your draft."},
            {"name": "tx", "role": "Save checkpoints, undo bad edits, restore a prior snapshot, or lock a finished version."},
            {"name": "export", "role": "Write the verified final file (.pdf, .svg, .png, .dxf) alongside a matching .sculta-meta.json record."},
        ],
        "exit_codes": [
            {"code": "0", "meaning": "Success (warnings allowed)", "effect": "Saved"},
            {"code": "1", "meaning": "Syntax or build failure", "effect": "Undone (strict mode)"},
            {"code": "2", "meaning": "Bad command, missing file, or disk error", "effect": "Unchanged"},
            {"code": "3", "meaning": "Layout or quality check failed", "effect": "Undone (strict mode)"},
        ],
        "tiers": [
            {"tier": "Tier 1", "strategy": "Wrap pretrained declarative DSL (zero new syntax)", "examples": "Sculta-Viz (Vega-Lite), sculta-slice (SQL)"},
            {"tier": "Tier 1.5", "strategy": "Pretrained syntax + policy manifest & finite states", "examples": "Sculta-Web Step 1 (HTML/CSS + DESIGN.md)"},
            {"tier": "Tier 2", "strategy": "Pretrained host or manifest + semantic stdlib/packs", "examples": "Sculta-Doc (Typst), Sculta-Stage, Sculta-Viz packs, Sculta-Web Step 2"},
            {"tier": "Tier 3", "strategy": "Sub-Turing custom Sculta-Pipe DSL (unambiguous CFG)", "examples": "Sculta-2D, EDA, Motion, Img, Audio, upstream 3D sculta"},
        ],
        "quality_layers": [
            {"layer": "Layer 1", "role": "Hard structural invariants", "enforcement": "error · exit 3 · CoW rollback", "examples": "OVERFLOW, COLLISION, WCAG CONTRAST, ERC/DRC, SCALE_INTEGRITY"},
            {"layer": "Layer 2", "role": "Declared policy & soft hygiene", "enforcement": "error if declared; warning only otherwise", "examples": "PAGE_COUNT_MISMATCH, DESIGN_TOKEN_DRIFT, ALIGNMENT jitter, DATA_INK_HYGIENE"},
            {"layer": "Layer 3", "role": "Encoded aesthetic floor", "enforcement": "Baked into defaults (zero rollback churn)", "examples": "Themes, fonts, high-craft stdlib, solver weights, inspect recipes"},
            {"layer": "Layer 4", "role": "Holistic visual & communication quality", "enforcement": "Out-of-loop blind rubric + inline PNG proof (Goodhart guardrail -> Layer 3)", "examples": "Non-author cross-provider review, delivery-size proof inspection"},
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
        "specimens": _build_specimens(),
        "stages": _build_stages(benchmarks),
        "protocol": _build_protocol(),
        "language_map": _build_language_map(),
        "whitepaper": {
            "status": "draft",
            "title": "Transactional DSL Interfaces for Closed-World Agent Synthesis",
            "doc_path": "docs/10-research-whitepaper.md",
            "url": f"{ORG_URL}/sculta-variants/blob/main/docs/10-research-whitepaper.md",
            "plan_url": f"{ORG_URL}/sculta-variants/blob/main/docs/09-methodology-formalism-and-whitepaper-plan.md",
            "language_map_url": f"{ORG_URL}/sculta-variants/blob/main/docs/language-map.json",
            "note": "Cross-provider audited working draft covering the four-verb transactional DSL paradigm, Sub-Turing expressiveness budgets, four-layer quality separation, and Stage 1 empirical evaluation.",
        },
        "benchmarks": benchmarks,
        "variants": _build_variants(benchmarks),
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Wrote {args.out} ({len(payload['variants'])} variants, {len(payload['stages'])} stages, {len(payload['specimens'])} specimens)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
