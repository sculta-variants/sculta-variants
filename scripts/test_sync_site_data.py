#!/usr/bin/env python3
"""Unit tests for scripts/sync_site_data.py (stdlib only)."""

from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sync_site_data as ssd  # noqa: E402

GATE2_REPORT_PATH = ssd.ROOT / "sculta-bench" / "results" / "gate2_2d_25_report.json"


def _iter_strings(obj: object) -> list[str]:
    found: list[str] = []
    if isinstance(obj, str):
        found.append(obj)
    elif isinstance(obj, list):
        for item in obj:
            found.extend(_iter_strings(item))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str):
                found.append(k)
            found.extend(_iter_strings(v))
    return found


def _stage_by_id(stages: list[dict], stage_id: str) -> dict:
    for stage in stages:
        if stage["id"] == stage_id:
            return stage
    raise KeyError(stage_id)


def _variant_by_id(variants: list[dict], variant_id: str) -> dict:
    for variant in variants:
        if variant["id"] == variant_id:
            return variant
    raise KeyError(variant_id)


def _reject_constant(token: str) -> object:
    raise ValueError(f"Forbidden JSON constant: {token}")


def _patch_gate2_report(report_obj: object):
    real_read_json = ssd._read_json

    def fake_read_json(path: Path):
        if path.name == "gate2_2d_25_report.json":
            return report_obj
        return real_read_json(path)

    return mock.patch.object(ssd, "_read_json", side_effect=fake_read_json)


_PACK_SPECS: tuple[tuple[str, bool, bool, bool], ...] = (
    # (pack, d2_applicable, dot_applicable, ezdxf_applicable)
    ("figure", True, True, False),
    ("arch", True, True, False),
    ("plan", False, False, False),
    ("cad2d", False, False, True),
    ("wire", True, False, False),
)


def _make_gate2_report(root: Path | None = None) -> dict:
    """Build a deterministic self-contained 25-task Gate 2 report matching the real schema."""
    root_str = str(root if root is not None else ssd.ROOT)
    font_path = (
        f'(PangoCairoFcFont) "IBM Plex Sans, Regular" '
        f"{root_str}/sculta-bench/fonts/IBMPlexSans-Regular.otf"
    )
    tasks: list[dict] = []
    by_pack: dict[str, dict] = {}
    for pack, d2_app, dot_app, ezdxf_app in _PACK_SPECS:
        pack_ids = [tid for tid, tpack in ssd.GATE2_CANONICAL_TASK_PACKS.items() if tpack == pack]
        count = len(pack_ids)
        for tid in pack_ids:
            tasks.append(
                {
                    "id": tid,
                    "pack": pack,
                    "category": f"{pack} pack",
                    "theme": "clean-light",
                    "sculta_2d": {
                        "internal_ok": True,
                        "oracle_ok": True,
                        "oracle_errors": [],
                        "dxf_applicable": ezdxf_app,
                        "dxf_oracle_ok": True,
                        "dxf_oracle_errors": [],
                        "sidecar_ok": True,
                        "sidecar_error": None,
                        "sidecar_failures": [],
                        "warm_errors": [],
                        "cold_errors": [],
                        "warm_samples_ms": [5.8, 6.0, 6.1, 6.2, 6.4],
                        "cold_samples_ms": [14.5, 15.3, 16.0],
                        "warm_p50_ms": 6.1,
                        "warm_p95_ms": 6.4,
                        "cold_p50_ms": 15.3,
                        "peak_rss_mb": 17.0,
                        "source_tokens": 375,
                    },
                    "raw_svg": {
                        "oracle_ok": True,
                        "oracle_errors": [],
                        "samples_ms": [50.0, 52.0, 54.0],
                        "render_p50_ms": 52.0,
                        "peak_rss_mb": 11.5,
                        "source_tokens": 1988,
                    },
                    "d2": (
                        {
                            "oracle_ok": True,
                            "oracle_errors": [],
                            "svg_samples_ms": [26.0, 27.5, 29.0],
                            "svg_plus_png_samples_ms": [85.0, 88.4, 91.0],
                            "svg_p50_ms": 27.5,
                            "svg_plus_png_p50_ms": 88.4,
                            "peak_rss_mb": 37.0,
                            "source_tokens": 193,
                        }
                        if d2_app
                        else None
                    ),
                    "dot": (
                        {
                            "oracle_ok": True,
                            "oracle_errors": [],
                            "svg_samples_ms": [40.0, 41.3, 43.0],
                            "svg_plus_png_samples_ms": [86.0, 89.0, 92.0],
                            "svg_p50_ms": 41.3,
                            "svg_plus_png_p50_ms": 89.0,
                            "peak_rss_mb": 19.2,
                            "source_tokens": 564,
                        }
                        if dot_app
                        else None
                    ),
                    "python_ezdxf": (
                        {
                            "oracle_ok": True,
                            "oracle_errors": [],
                            "samples_ms": [430.0, 436.0, 442.0],
                            "p50_ms": 436.0,
                            "peak_rss_mb": 219.0,
                            "source_tokens": 1702,
                        }
                        if ezdxf_app
                        else None
                    ),
                }
            )
        by_pack[pack] = {
            "tasks": count,
            "sculta_2d_oracle_ok": count,
            "sculta_2d_dxf_ok": count if ezdxf_app else 0,
            "sculta_2d_dxf_total": count if ezdxf_app else 0,
            "sculta_2d_sidecar_ok": count,
            "raw_svg_oracle_ok": count,
            "d2_applicable": count if d2_app else 0,
            "d2_oracle_ok": count if d2_app else 0,
            "dot_applicable": count if dot_app else 0,
            "dot_oracle_ok": count if dot_app else 0,
            "python_ezdxf_applicable": count if ezdxf_app else 0,
            "python_ezdxf_oracle_ok": count if ezdxf_app else 0,
        }

    tool_versions = {
        "sculta_2d": "sculta-2d 0.1.0",
        "resvg": "0.51.0",
        "usvg": "0.51.0",
        "d2": "v0.9.0",
        "graphviz_dot": "dot - graphviz version 15.1.1 (0)",
        "graphviz_dot_resolved_font": font_path,
        "python": "3.13.18",
        "ezdxf": "1.4.4",
    }
    return {
        "suite": "gate2_2d_25",
        "version": "1.0.0",
        "tool_versions": copy.deepcopy(tool_versions),
        "environment": {
            "system": "Darwin",
            "machine": "arm64",
            "python": "3.13.18",
            "sculta_bin": f"{root_str}/sculta-2d/target/release/sculta-2d",
            "fixtures_root": f"{root_str}/sculta-bench/fixtures/gate2",
            "warm_runs_per_task": 5,
            "baseline_runs_per_task": 3,
            "timeout_sec": 60.0,
        },
        "summary": {
            "tasks_total": 25,
            "tool_versions": copy.deepcopy(tool_versions),
            "mcp_schema_tokens": 515,
            "sculta_2d_dxf_passed": 4,
            "sculta_2d_dxf_total": 4,
            "sculta_2d_sidecar_passed": 25,
            "sculta_2d": {
                "tasks_applicable": 25,
                "internal_passed": 25,
                "warm_failed_runs": 0,
                "cold_failed_runs": 0,
                "oracle_passed": 25,
                "oracle_pass_rate_pct": 100.0,
                "dxf_passed": 4,
                "dxf_total": 4,
                "sidecar_passed": 25,
                "warm_p50_ms": 6.1,
                "warm_p95_ms": 25.34,
                "cold_p50_ms": 15.32,
                "cold_p95_ms": 34.96,
                "median_peak_rss_mb": 17.02,
                "max_peak_rss_mb": 25.45,
                "disk_mb": 6.57,
                "mean_source_tokens": 375.8,
            },
            "ratios": {
                "warm_speedup_vs_raw_svg_png": 8.52,
                "warm_speedup_vs_d2_svg_plus_png": 15.05,
                "warm_speedup_vs_dot_svg_plus_png": 15.37,
                "warm_speedup_vs_python_ezdxf": 23.73,
            },
            "by_pack": by_pack,
        },
        "tasks": tasks,
    }


def _assert_not_pass_everywhere(tc: unittest.TestCase, benchmarks: dict) -> None:
    g2 = benchmarks["gate2_systems"]
    tc.assertIsNotNone(g2)
    tc.assertNotEqual(g2["systems_gate_status"], "PASS")
    stage2 = _stage_by_id(ssd._build_stages(benchmarks), "stage-2")
    tc.assertNotIn("PASS", stage2["status"])
    tc.assertNotIn("PASS", stage2["detail"])
    var2d = _variant_by_id(ssd._build_variants(benchmarks), "sculta-2d")
    tc.assertNotIn("PASS", var2d["status"])
    tc.assertNotIn("PASS", var2d["in_progress_note"])
    tc.assertNotIn("PASS", var2d["summary"])
    tc.assertNotIn("PASS", var2d["gate_threshold"])


def _assert_pass_with_sanitized_paths(tc: unittest.TestCase, benchmarks: dict) -> None:
    g2 = benchmarks["gate2_systems"]
    tc.assertIsNotNone(g2)
    tc.assertEqual(g2["systems_gate_status"], "PASS")
    tc.assertEqual(g2["live_agent_panel_status"], "PENDING — Quota-Gated")

    for deferral in (
        benchmarks["gate2_live_panel_deferral"],
        g2["live_agent_panel_deferral"],
    ):
        tc.assertEqual(deferral["decision_id"], "D-012")
        tc.assertEqual(deferral["snapshot_utc"], "2026-12-22T04:46:41Z")
        tc.assertEqual(deferral["status"], "PENDING — Quota-Gated")
        tc.assertIn("GATE2_CERTIFICATION.md", deferral["runbook_url"])
        for v in deferral.values():
            tc.assertIsInstance(v, str)

    tc.assertNotIn("sculta_bin", g2["environment"])
    tc.assertNotIn("fixtures_root", g2["environment"])

    forbidden_prefixes = (str(ssd.ROOT), "/Users/", "/home/", "/private/")
    for text in _iter_strings(g2):
        for prefix in forbidden_prefixes:
            tc.assertNotIn(prefix, text, msg=f"Leaked workstation path {prefix!r} in {text!r}")

    tc.assertIn(
        "sculta-bench/fonts/IBMPlexSans-Regular.otf",
        g2["tool_versions"]["graphviz_dot_resolved_font"],
    )
    tc.assertIn(
        "sculta-bench/fonts/IBMPlexSans-Regular.otf",
        g2["summary"]["tool_versions"]["graphviz_dot_resolved_font"],
    )

    tc.assertIsNotNone(g2["slowest_task"])
    tc.assertIsInstance(g2["slowest_task"]["id"], str)
    tc.assertGreater(g2["slowest_task"]["warm_p50_ms"], 0.0)

    stage2 = _stage_by_id(ssd._build_stages(benchmarks), "stage-2")
    tc.assertIn("PASS", stage2["status"])
    tc.assertIn("Panel Pending", stage2["status"])
    tc.assertIn("Dec 22, 2026", stage2["detail"])
    tc.assertIn("quota", stage2["detail"])
    tc.assertNotIn("D-012", stage2["detail"])
    tc.assertRegex(stage2["detail"], r"\d+\.\d+×–\d+\.\d+×")

    var2d = _variant_by_id(ssd._build_variants(benchmarks), "sculta-2d")
    tc.assertIn("PASS", var2d["status"])
    tc.assertIn("PENDING — Quota-Gated", var2d["in_progress_note"])
    tc.assertIn("Dec 22, 2026", var2d["in_progress_note"])
    tc.assertNotIn("D-012", var2d["in_progress_note"])


class TestSyncSiteDataGate2(unittest.TestCase):
    def _fresh_report(self) -> dict:
        return _make_gate2_report()

    def test_fixture_report_passes_with_deferral_and_no_workstation_paths(self) -> None:
        with _patch_gate2_report(self._fresh_report()):
            benchmarks = ssd._build_benchmarks()
        _assert_pass_with_sanitized_paths(self, benchmarks)

    def test_optional_local_live_report_passes_when_present(self) -> None:
        # Local-only smoke verification: plain `if` (no skipTest) so clean checkouts report 0 skips.
        if GATE2_REPORT_PATH.is_file():
            benchmarks = ssd._build_benchmarks()
            _assert_pass_with_sanitized_paths(self, benchmarks)

    def test_canonical_task_packs_match_local_suite_when_present(self) -> None:
        # Local-only parity check: plain `if` (no skipTest) so clean checkouts report 0 skips.
        suite_path = ssd.ROOT / "sculta-bench" / "suites" / "gate2_2d_25.json"
        if suite_path.is_file():
            suite_data = json.loads(suite_path.read_text(encoding="utf-8"))
            suite_task_packs = {t["id"]: t["pack"] for t in suite_data["tasks"]}
            self.assertEqual(len(suite_task_packs), 25)
            self.assertEqual(ssd.GATE2_CANONICAL_TASK_PACKS, suite_task_packs)

    def test_synthetic_second_checkout_root_is_stripped(self) -> None:
        fake_root = "/srv/workstation/alt-sculta-checkout"
        report = self._fresh_report()
        report["environment"]["sculta_bin"] = f"{fake_root}/sculta-2d/target/release/sculta-2d"
        report["environment"]["fixtures_root"] = f"{fake_root}/sculta-bench/fixtures/gate2"
        report["environment"]["extra_path"] = "/Users/someone/secret/file.txt"
        report["tool_versions"]["graphviz_dot_resolved_font"] = (
            f'(PangoCairoFcFont) "IBM Plex Sans, Regular" {fake_root}/sculta-bench/fonts/IBMPlexSans-Regular.otf'
        )
        report["summary"]["tool_versions"]["graphviz_dot_resolved_font"] = (
            f'(PangoCairoFcFont) "IBM Plex Sans, Regular" {fake_root}/sculta-bench/fonts/IBMPlexSans-Regular.otf'
        )

        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()

        g2 = benchmarks["gate2_systems"]
        self.assertIsNotNone(g2)
        self.assertNotIn("sculta_bin", g2["environment"])
        self.assertNotIn("fixtures_root", g2["environment"])
        self.assertNotIn("extra_path", g2["environment"])
        for text in _iter_strings(g2):
            self.assertNotIn(fake_root, text)
            self.assertNotIn("/Users/", text)
            self.assertNotIn("/home/", text)
            self.assertNotIn("/private/", text)
        self.assertEqual(
            g2["tool_versions"]["graphviz_dot_resolved_font"],
            '(PangoCairoFcFont) "IBM Plex Sans, Regular" sculta-bench/fonts/IBMPlexSans-Regular.otf',
        )

    def test_failing_25_task_report_is_fail_everywhere(self) -> None:
        report = self._fresh_report()
        report["summary"]["sculta_2d"]["oracle_passed"] = 0
        report["summary"]["sculta_2d"]["oracle_pass_rate_pct"] = 0.0
        report["summary"]["sculta_2d"]["warm_p50_ms"] = 170.0
        for pack in report["summary"]["by_pack"].values():
            pack["sculta_2d_oracle_ok"] = 0

        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        stage2 = _stage_by_id(ssd._build_stages(benchmarks), "stage-2")
        self.assertIn("FAIL", stage2["status"])
        self.assertNotIn("PASS", stage2["status"])
        self.assertNotIn("PASS", stage2["detail"])

        var2d = _variant_by_id(ssd._build_variants(benchmarks), "sculta-2d")
        self.assertIn("FAIL", var2d["status"])
        self.assertNotIn("PASS", var2d["status"])
        self.assertNotIn("PASS", var2d["in_progress_note"])
        self.assertNotIn("PASS", var2d["gate_threshold"])

    def test_by_pack_failure_cannot_hide_behind_summary(self) -> None:
        report = self._fresh_report()
        report["summary"]["by_pack"]["figure"]["sculta_2d_oracle_ok"] = 0

        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_by_pack_sum_mismatch_cannot_pass(self) -> None:
        # Pack task sum != 25 even when summary says 25/25
        r_tasks = self._fresh_report()
        r_tasks["summary"]["by_pack"]["figure"]["tasks"] = 5
        r_tasks["summary"]["by_pack"]["figure"]["sculta_2d_oracle_ok"] = 5
        with _patch_gate2_report(r_tasks):
            benchmarks = ssd._build_benchmarks()
        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        _assert_not_pass_everywhere(self, benchmarks)

        # Oracle ok sum != summary.sculta_2d.oracle_passed
        r_ok = self._fresh_report()
        r_ok["summary"]["by_pack"]["wire"]["sculta_2d_oracle_ok"] = 3
        with _patch_gate2_report(r_ok):
            benchmarks = ssd._build_benchmarks()
        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_truncated_tasks_list_cannot_pass(self) -> None:
        report = self._fresh_report()
        report["tasks"] = report["tasks"][:5]

        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "INCOMPLETE")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_duplicate_task_ids_cannot_pass(self) -> None:
        report = self._fresh_report()
        report["tasks"][1]["id"] = report["tasks"][0]["id"]

        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_missing_task_id_cannot_pass(self) -> None:
        report = self._fresh_report()
        report["tasks"][0]["id"] = "   "

        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "INCOMPLETE")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_wrong_suite_identifier_cannot_pass(self) -> None:
        report = self._fresh_report()
        report["suite"] = "gate2_2d_smoke"

        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "INCOMPLETE")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_tasks_applicable_mismatch_cannot_pass(self) -> None:
        report = self._fresh_report()
        report["summary"]["sculta_2d"]["tasks_applicable"] = 5

        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "INCOMPLETE")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_task_oracle_ok_mismatch_cannot_pass(self) -> None:
        report = self._fresh_report()
        report["tasks"][0]["sculta_2d"]["oracle_ok"] = False

        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_by_pack_sidecar_and_dxf_decrement_fail(self) -> None:
        for pack, field in (
            ("figure", "sculta_2d_sidecar_ok"),
            ("cad2d", "sculta_2d_dxf_ok"),
        ):
            with self.subTest(pack=pack, field=field):
                report = self._fresh_report()
                report["summary"]["by_pack"][pack][field] -= 1
                with _patch_gate2_report(report):
                    benchmarks = ssd._build_benchmarks()
                self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
                _assert_not_pass_everywhere(self, benchmarks)

    def test_task_sidecar_internal_and_cad_dxf_false_fail(self) -> None:
        cases = (
            ("fig_01_memory_hierarchy", "sidecar_ok"),
            ("fig_01_memory_hierarchy", "internal_ok"),
            ("cad_01_mounting_bracket", "dxf_oracle_ok"),
        )
        for task_id, field in cases:
            with self.subTest(task_id=task_id, field=field):
                report = self._fresh_report()
                target = next(t for t in report["tasks"] if t["id"] == task_id)
                target["sculta_2d"][field] = False
                with _patch_gate2_report(report):
                    benchmarks = ssd._build_benchmarks()
                self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
                _assert_not_pass_everywhere(self, benchmarks)

        # Flipping dxf_applicable to disagree with pack == "cad2d" also fails.
        r_dxf_flag = self._fresh_report()
        cad_task = next(t for t in r_dxf_flag["tasks"] if t["id"] == "cad_01_mounting_bracket")
        cad_task["sculta_2d"]["dxf_applicable"] = False
        with _patch_gate2_report(r_dxf_flag):
            benchmarks = ssd._build_benchmarks()
        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        _assert_not_pass_everywhere(self, benchmarks)

        # Missing required task booleans fail closed as INCOMPLETE.
        for task_id, field in (
            ("fig_01_memory_hierarchy", "oracle_ok"),
            ("fig_01_memory_hierarchy", "sidecar_ok"),
            ("fig_01_memory_hierarchy", "internal_ok"),
            ("fig_01_memory_hierarchy", "dxf_applicable"),
            ("cad_01_mounting_bracket", "dxf_oracle_ok"),
        ):
            with self.subTest(missing_bool=f"{task_id}.{field}"):
                report = self._fresh_report()
                target = next(t for t in report["tasks"] if t["id"] == task_id)
                del target["sculta_2d"][field]
                with _patch_gate2_report(report):
                    benchmarks = ssd._build_benchmarks()
                self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "INCOMPLETE")
                _assert_not_pass_everywhere(self, benchmarks)

    def test_unrelated_task_id_and_pack_mismatch_fail(self) -> None:
        r_unrelated = self._fresh_report()
        r_unrelated["tasks"][0]["id"] = "unrelated_99_not_in_suite"
        with _patch_gate2_report(r_unrelated):
            benchmarks = ssd._build_benchmarks()
        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        _assert_not_pass_everywhere(self, benchmarks)

        r_pack = self._fresh_report()
        r_pack["tasks"][0]["pack"] = "arch"
        with _patch_gate2_report(r_pack):
            benchmarks = ssd._build_benchmarks()
        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_missing_summary_by_pack_is_incomplete(self) -> None:
        for mode in ("delete", "empty", "missing_field"):
            with self.subTest(mode=mode):
                report = self._fresh_report()
                if mode == "delete":
                    del report["summary"]["by_pack"]
                elif mode == "empty":
                    report["summary"]["by_pack"] = {}
                else:
                    del report["summary"]["by_pack"]["cad2d"]["sculta_2d_dxf_ok"]
                with _patch_gate2_report(report):
                    benchmarks = ssd._build_benchmarks()
                self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "INCOMPLETE")
                _assert_not_pass_everywhere(self, benchmarks)

    def test_oracle_pass_rate_inconsistency_fails(self) -> None:
        report = self._fresh_report()
        report["summary"]["sculta_2d"]["oracle_pass_rate_pct"] = 96.0
        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()
        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_missing_or_null_oracle_pass_rate_is_incomplete(self) -> None:
        for mode in ("delete", "null"):
            with self.subTest(mode=mode):
                report = self._fresh_report()
                if mode == "delete":
                    del report["summary"]["sculta_2d"]["oracle_pass_rate_pct"]
                else:
                    report["summary"]["sculta_2d"]["oracle_pass_rate_pct"] = None
                with _patch_gate2_report(report):
                    benchmarks = ssd._build_benchmarks()
                self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "INCOMPLETE")
                _assert_not_pass_everywhere(self, benchmarks)

    def test_specimens_inventory_and_local_proofs_exist(self) -> None:
        specimens = ssd._build_specimens()
        self.assertEqual(len(specimens), 8)
        ids = [s["id"] for s in specimens]
        self.assertEqual(len(set(ids)), 8)
        site_dir = ssd.ROOT / "site"
        for spec in specimens:
            src = spec["src"]
            self.assertTrue(src.startswith("./assets/proofs/") and src.endswith(".png"), src)
            if site_dir.is_dir():
                self.assertTrue((site_dir / src[2:]).is_file(), f"Missing proof asset: {src}")

    def test_partial_report_is_incomplete(self) -> None:
        report = self._fresh_report()
        report["summary"]["tasks_total"] = 10

        with _patch_gate2_report(report):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "INCOMPLETE")
        _assert_not_pass_everywhere(self, benchmarks)

    def test_exact_boundary_defects_and_latency_fail(self) -> None:
        # 23/25 (8% >= 5% defect rate)
        r_defect_8 = self._fresh_report()
        r_defect_8["summary"]["sculta_2d"]["oracle_passed"] = 23
        r_defect_8["summary"]["sculta_2d"]["oracle_pass_rate_pct"] = 92.0
        with _patch_gate2_report(r_defect_8):
            self.assertEqual(ssd._build_benchmarks()["gate2_systems"]["systems_gate_status"], "FAIL")

        # 24/25 (4%, still fails exact 25/25 requirement)
        r_defect_4 = self._fresh_report()
        r_defect_4["summary"]["sculta_2d"]["oracle_passed"] = 24
        r_defect_4["summary"]["sculta_2d"]["oracle_pass_rate_pct"] = 96.0
        with _patch_gate2_report(r_defect_4):
            self.assertEqual(ssd._build_benchmarks()["gate2_systems"]["systems_gate_status"], "FAIL")

        # Consistent 24/25 across tasks, by_pack, and summary still fails exact 25/25
        r_consistent_24 = self._fresh_report()
        r_consistent_24["tasks"][0]["sculta_2d"]["oracle_ok"] = False
        r_consistent_24["summary"]["by_pack"]["figure"]["sculta_2d_oracle_ok"] = 5
        r_consistent_24["summary"]["sculta_2d"]["oracle_passed"] = 24
        r_consistent_24["summary"]["sculta_2d"]["oracle_pass_rate_pct"] = 96.0
        with _patch_gate2_report(r_consistent_24):
            benchmarks = ssd._build_benchmarks()
        self.assertEqual(benchmarks["gate2_systems"]["systems_gate_status"], "FAIL")
        _assert_not_pass_everywhere(self, benchmarks)

        # Exact 50.0 ms warm p50 boundary
        r_lat_50 = self._fresh_report()
        r_lat_50["summary"]["sculta_2d"]["warm_p50_ms"] = 50.0
        with _patch_gate2_report(r_lat_50):
            self.assertEqual(ssd._build_benchmarks()["gate2_systems"]["systems_gate_status"], "FAIL")

        # Bool or zero warm p50 must not pass
        for bad_lat in (True, 0.0, -1.0):
            r_bad = self._fresh_report()
            r_bad["summary"]["sculta_2d"]["warm_p50_ms"] = bad_lat
            with _patch_gate2_report(r_bad):
                self.assertEqual(
                    ssd._build_benchmarks()["gate2_systems"]["systems_gate_status"],
                    "FAIL",
                    msg=f"warm_p50_ms={bad_lat!r} must not PASS",
                )

        # Missing required integer count -> INCOMPLETE
        r_missing_int = self._fresh_report()
        del r_missing_int["summary"]["sculta_2d"]["sidecar_passed"]
        with _patch_gate2_report(r_missing_int):
            self.assertEqual(
                ssd._build_benchmarks()["gate2_systems"]["systems_gate_status"],
                "INCOMPLETE",
            )

    def test_malformed_nested_shapes_yield_none_without_crash(self) -> None:
        cases = []

        r1 = self._fresh_report()
        r1["summary"] = []
        cases.append(("summary_list", r1))

        r2 = self._fresh_report()
        r2["tasks"] = None
        cases.append(("tasks_none", r2))

        r3 = self._fresh_report()
        r3["summary"]["sculta_2d"] = None
        cases.append(("sculta_2d_none", r3))

        r4 = self._fresh_report()
        r4["summary"]["by_pack"]["figure"] = "not-a-dict"
        cases.append(("pack_info_non_dict", r4))

        r5 = self._fresh_report()
        r5["tasks"][0] = "not-a-dict"
        cases.append(("task_non_dict", r5))

        r6 = self._fresh_report()
        r6["tasks"][0]["sculta_2d"] = "not-a-dict"
        cases.append(("task_sculta_2d_non_dict", r6))

        r7 = self._fresh_report()
        r7["tool_versions"] = []
        cases.append(("tool_versions_list", r7))

        r8 = self._fresh_report()
        r8["environment"] = "bad"
        cases.append(("environment_str", r8))

        for label, bad_report in cases:
            with self.subTest(case=label):
                stderr = io.StringIO()
                with _patch_gate2_report(bad_report), contextlib.redirect_stderr(stderr):
                    benchmarks = ssd._build_benchmarks()
                self.assertIsNone(benchmarks["gate2_systems"])
                self.assertTrue(stderr.getvalue().strip())

    def test_nan_in_report_json_rejected_and_status_is_strict_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            nan_file = tmp_path / "gate2_2d_25_report.json"
            nan_file.write_text('{"suite": "gate2_2d_25", "val": NaN}\n', encoding="utf-8")

            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                parsed = ssd._read_json(nan_file)
            self.assertIsNone(parsed)
            self.assertIn("Non-finite JSON constant", stderr.getvalue())

            inf_file = tmp_path / "inf.json"
            inf_file.write_text('{"val": Infinity}\n', encoding="utf-8")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertIsNone(ssd._read_json(inf_file))

            out_path = tmp_path / "status.json"
            with (
                _patch_gate2_report(self._fresh_report()),
                mock.patch.object(sys, "argv", ["sync_site_data.py", "--out", str(out_path)]),
            ):
                rc = ssd.main()
            self.assertEqual(rc, 0)
            raw = out_path.read_text(encoding="utf-8")
            reloaded = json.loads(raw, parse_constant=_reject_constant)
            self.assertEqual(reloaded["benchmarks"]["gate2_systems"]["systems_gate_status"], "PASS")

    def test_clean_checkout_simulation_runs_without_gate2_file(self) -> None:
        real_is_file = Path.is_file

        def fake_is_file(path_self: Path) -> bool:
            if path_self.name == "gate2_2d_25_report.json" and path_self.parent.name == "results":
                return False
            return real_is_file(path_self)

        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "status.json"
            with (
                mock.patch.object(Path, "is_file", fake_is_file),
                mock.patch.object(sys, "argv", ["sync_site_data.py", "--out", str(out_path)]),
            ):
                rc = ssd.main()
            self.assertEqual(rc, 0)
            reloaded = json.loads(out_path.read_text(encoding="utf-8"), parse_constant=_reject_constant)
            self.assertIsNone(reloaded["benchmarks"]["gate2_systems"])
            stage2 = _stage_by_id(reloaded["stages"], "stage-2")
            self.assertNotIn("PASS", stage2["status"])
            self.assertIn("Dec 22, 2026", stage2["detail"])
            self.assertIn("quota", stage2["detail"])
            var2d = _variant_by_id(reloaded["variants"], "sculta-2d")
            self.assertNotIn("PASS", var2d["status"])
            self.assertIn("Dec 22, 2026", var2d["in_progress_note"])
            self.assertIn("quota", var2d["in_progress_note"])

    def test_absent_report_uses_non_passing_fallback_and_keeps_deferral(self) -> None:
        with _patch_gate2_report(None):
            benchmarks = ssd._build_benchmarks()

        self.assertIsNone(benchmarks["gate2_systems"])
        deferral = benchmarks["gate2_live_panel_deferral"]
        self.assertEqual(deferral["decision_id"], "D-012")
        self.assertEqual(deferral["snapshot_utc"], "2026-12-22T04:46:41Z")
        self.assertEqual(deferral["status"], "PENDING — Quota-Gated")

        stage2 = _stage_by_id(ssd._build_stages(benchmarks), "stage-2")
        self.assertNotIn("PASS", stage2["status"])
        self.assertNotIn("PASS", stage2["detail"])
        self.assertIn("Dec 22, 2026", stage2["detail"])
        self.assertIn("quota", stage2["detail"])

        var2d = _variant_by_id(ssd._build_variants(benchmarks), "sculta-2d")
        self.assertNotIn("PASS", var2d["status"])
        self.assertNotIn("PASS", var2d["in_progress_note"])
        self.assertNotIn("PASS", var2d["summary"])
        self.assertNotIn("PASS", var2d["gate_threshold"])
        self.assertIn("Dec 22, 2026", var2d["in_progress_note"])
        self.assertIn("quota", var2d["in_progress_note"])

    def test_gate1_v171_full_72_run_summary_iterate_and_go(self) -> None:
        base_summary = {
            "overall_gate1_status": "ITERATE",
            "completion_token_reduction": {"vs_chrome-html": 2.69, "vs_python-pptx": 6.51},
            "tools": {
                "sculta-doc": {
                    "runs": 24,
                    "verified_passes": 24,
                    "timed_out_runs": 0,
                    "mean_blind_score": 4.29,
                },
                "chrome-html": {"verified_passes": 16, "mean_blind_score": 4.39},
                "python-pptx": {"verified_passes": 6, "mean_blind_score": 3.16},
            },
        }
        real_read_json = ssd._read_json

        def make_reader(payload: dict):
            def fake_read(path: Path):
                if path.name == "gate1_panel_v1_7_1_s8_flagship_summary.json":
                    return payload
                return real_read_json(path)

            return fake_read

        with mock.patch.object(ssd, "_read_json", side_effect=make_reader(base_summary)):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(
            benchmarks["gate1_live_panel_v1_5_source"],
            "gate1_panel_v1_7_1_s8_flagship_summary.json",
        )
        self.assertEqual(benchmarks["gate1_live_panel_v1_5_status"], "complete")
        stages = ssd._build_stages(benchmarks)
        stage1 = _stage_by_id(stages, "stage-1")
        stage15 = _stage_by_id(stages, "stage-1-5")
        sdoc = _variant_by_id(ssd._build_variants(benchmarks), "sculta-doc")
        self.assertEqual(stage1["status"], "Built · Baseline")
        self.assertEqual(stage1["state"], "iterate")
        self.assertEqual(stage15["status"], "Built · Tuning")
        self.assertEqual(stage15["state"], "iterate")
        self.assertEqual(sdoc["status"], "Built · Tuning")
        self.assertEqual(sdoc["state"], "iterate")
        for needle in ("v1.7.1 flagship", "24/24", "2.69×", "6.51×", "4.29/5", "4.39/5", "87/87"):
            self.assertIn(needle, stage15["detail"])

        go_summary = copy.deepcopy(base_summary)
        go_summary["overall_gate1_status"] = "GO"
        go_summary["blind_gate_basis"] = "mean_oracle_gated_blind_score"
        go_summary["tools"]["sculta-doc"]["mean_oracle_gated_blind_score"] = 4.29
        go_summary["tools"]["chrome-html"]["mean_oracle_gated_blind_score"] = 3.06
        go_summary["tools"]["python-pptx"]["mean_oracle_gated_blind_score"] = 0.82
        with mock.patch.object(ssd, "_read_json", side_effect=make_reader(go_summary)):
            go_benchmarks = ssd._build_benchmarks()
        self.assertIn("48 Headless Chrome", go_benchmarks["gate1_live_panel_v1_5_reuse_note"])
        go_stages = ssd._build_stages(go_benchmarks)
        go_s1 = _stage_by_id(go_stages, "stage-1")
        go_s15 = _stage_by_id(go_stages, "stage-1-5")
        go_sdoc = _variant_by_id(ssd._build_variants(go_benchmarks), "sculta-doc")
        self.assertEqual(go_s1["status"], "Built · Closed via 1.7.1")
        self.assertEqual(go_s1["state"], "done")
        self.assertEqual(go_s15["status"], "Built · GO")
        self.assertEqual(go_s15["state"], "done")
        self.assertEqual(go_sdoc["status"], "Built · Gate 1 GO")
        self.assertEqual(go_sdoc["state"], "done")
        for needle in ("4.29/5", "3.06/5", "4.39/5", "v2 Gate 1"):
            self.assertIn(needle, go_s15["detail"])

    def test_gate1_v162_full_72_run_summary_updates_stage15(self) -> None:
        mock_v162 = {
            "overall_gate1_status": "ITERATE",
            "completion_token_reduction": {"vs_chrome-html": 2.77, "vs_python-pptx": 6.71},
            "tools": {
                "sculta-doc": {
                    "runs": 24,
                    "verified_passes": 24,
                    "timed_out_runs": 0,
                    "mean_blind_score": 4.31,
                },
                "chrome-html": {"verified_passes": 16, "mean_blind_score": 4.4},
                "python-pptx": {"verified_passes": 6, "mean_blind_score": 3.16},
            },
        }
        real_read_json = ssd._read_json

        def fake_read(path: Path):
            if path.name == "gate1_panel_v1_7_1_s8_flagship_summary.json":
                return None
            if path.name == "gate1_panel_v1_6_2_s8_flagship_summary.json":
                return mock_v162
            return real_read_json(path)

        with mock.patch.object(ssd, "_read_json", side_effect=fake_read):
            benchmarks = ssd._build_benchmarks()

        self.assertEqual(
            benchmarks["gate1_live_panel_v1_5_source"],
            "gate1_panel_v1_6_2_s8_flagship_summary.json",
        )
        self.assertEqual(benchmarks["gate1_live_panel_v1_5_status"], "complete")
        stage15 = _stage_by_id(ssd._build_stages(benchmarks), "stage-1-5")
        self.assertEqual(stage15["status"], "Built · Tuning")
        self.assertEqual(stage15["state"], "iterate")
        for needle in ("v1.6.2 flagship", "24/24", "2.77×", "6.71×", "4.31/5", "4.40/5", "87/87"):
            self.assertIn(needle, stage15["detail"])


if __name__ == "__main__":
    unittest.main()
