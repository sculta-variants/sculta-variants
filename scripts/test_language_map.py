#!/usr/bin/env python3
"""Unit tests for docs/language-map.json and scripts/query_language_map.py (stdlib only)."""

from __future__ import annotations

import contextlib
import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import query_language_map as qlm  # noqa: E402


def _lang_by_id(data: dict, lang_id: str) -> dict:
    for lang in data["languages"]:
        if lang["id"] == lang_id:
            return lang
    raise KeyError(lang_id)


def _lowering_by_id(data: dict, lowering_id: str) -> dict:
    for lw in data["lowerings"]:
        if lw["id"] == lowering_id:
            return lw
    raise KeyError(lowering_id)


class TestLanguageMapCanonical(unittest.TestCase):
    def setUp(self) -> None:
        self.data = qlm.load_map()

    def test_canonical_map_passes_audit(self) -> None:
        violations = qlm.audit_map(self.data)
        self.assertEqual(violations, [], msg=f"Unexpected violations: {violations}")

    def test_typst_sculta_doc_containment(self) -> None:
        lang = _lang_by_id(self.data, "typst_sculta_doc")
        self.assertEqual(lang["syntax_class"], "cfg_extended")
        self.assertEqual(lang["semantics_class"], "turing_complete_contained")
        joined = " ".join(lang.get("containment", []))
        for marker in (
            "root_jail_world",
            "typst_iteration_fuel",
            "post_eval_frame_ir",
            "semantic_scope_markers",
        ):
            self.assertIn(marker, joined)

    def test_all_five_narrow_waists_match_observed(self) -> None:
        rows = qlm.compute_narrow_waists(self.data)
        expected = {
            "typst_frame_ir",
            "sculta_scene2d",
            "sculta_route_graph",
            "canonical_3d_scene_ir",
            "sculta_meta_v1",
        }
        self.assertEqual({r["id"] for r in rows}, expected)
        for row in rows:
            self.assertTrue(
                row["fan_in_match"],
                msg=f"{row['id']} fan_in mismatch: {row['declared_fan_in']} != {row['observed_fan_in']} ({row['producers']})",
            )
            self.assertTrue(
                row["fan_out_match"],
                msg=f"{row['id']} fan_out mismatch: {row['declared_fan_out']} != {row['observed_fan_out']} ({row['consumers']})",
            )

    def test_find_paths_sculta_pipe_2d_to_svg(self) -> None:
        paths = qlm.find_paths(self.data, "sculta_pipe_2d", "svg")
        self.assertTrue(paths)
        first = paths[0]
        self.assertEqual(first["hops"], 1)
        self.assertEqual(first["kind"], "sculta")
        self.assertEqual(first["steps"][0]["lowering_id"], "sculta_2d")

    def test_find_paths_typst_sculta_doc_to_pdf(self) -> None:
        paths = qlm.find_paths(self.data, "typst_sculta_doc", "pdf")
        self.assertTrue(paths)
        first = paths[0]
        self.assertEqual(first["hops"], 1)
        self.assertEqual(first["kind"], "sculta")
        self.assertEqual(first["steps"][0]["lowering_id"], "sculta_doc")
        self.assertIn("typst_frame_ir", first["steps"][0]["through_irs"])

    def test_find_paths_eda_to_gerber_direct_and_two_hop(self) -> None:
        paths = qlm.find_paths(self.data, "sculta_pipe_eda", "gerber_excellon")
        direct = [
            p for p in paths if p["hops"] == 1 and p["kind"] == "sculta"
        ]
        two_hop = [
            p
            for p in paths
            if p["hops"] == 2 and p["nodes"] == ["sculta_pipe_eda", "kicad_sexpr", "gerber_excellon"]
        ]
        self.assertEqual(len(direct), 1, msg=f"Expected 1-hop sculta path, got: {paths}")
        self.assertEqual(direct[0]["steps"][0]["lowering_id"], "sculta_eda")
        self.assertEqual(len(two_hop), 1, msg=f"Expected 2-hop via kicad_sexpr, got: {paths}")

    def test_find_paths_sculta_web_step2_compile_away(self) -> None:
        paths = qlm.find_paths(self.data, "sculta_web_elements", "static_web_bundle")
        self.assertTrue(paths)
        step = paths[0]["steps"][0]
        self.assertEqual(step["lowering_id"], "sculta_web_step2")
        self.assertEqual(step["through_irs"], ["raw_html_css", "blitz_taffy_layout_ir"])

    def test_check_proposal_already_covered(self) -> None:
        res = qlm.check_proposal(self.data, "typst_sculta_doc", "pdf")
        self.assertEqual(res["status"], "ALREADY_COVERED")
        self.assertIn("typst_frame_ir", res["recommended_narrow_waists"])

    def test_check_proposal_warn_dsl_tax(self) -> None:
        res = qlm.check_proposal(self.data, "tikz_tex", "pdf")
        self.assertEqual(res["status"], "WARN_DSL_TAX")
        alt_ids = {a["lowering_id"] for a in res["high_exposure_alternatives"]}
        self.assertIn("sculta_doc", alt_ids)

    def test_vega_lite_semantics_class(self) -> None:
        lang = _lang_by_id(self.data, "vega_lite_json")
        self.assertEqual(lang["semantics_class"], "declarative_relational")

    def test_sculta_3d_uses_built_polyhedral_brep_ir(self) -> None:
        lw = _lowering_by_id(self.data, "sculta_3d")
        self.assertEqual(lw["through_irs"], ["polyhedral_brep_ir"])
        self.assertEqual(lw["lints_attached_at"], "polyhedral_brep_ir")
        ir = _lang_by_id(self.data, "polyhedral_brep_ir")
        self.assertEqual(ir["status"], "built")
        self.assertEqual(ir["owner"], "sculta")
        canon = _lang_by_id(self.data, "canonical_3d_scene_ir")
        self.assertEqual(canon["status"], "planned")
        self.assertEqual(canon["owner"], "sculta-stage")

    def test_sculta_eda_uses_netlist_and_board_irs(self) -> None:
        lw = _lowering_by_id(self.data, "sculta_eda")
        self.assertEqual(
            lw["through_irs"],
            ["sculta_eda_netlist_ir", "sculta_route_graph", "sculta_scene2d", "sculta_eda_board_ir"],
        )
        self.assertEqual(lw["lints_attached_at"], "sculta_eda_board_ir")
        netlist_ir = _lang_by_id(self.data, "sculta_eda_netlist_ir")
        self.assertEqual(netlist_ir["role"], "semantic_ir")
        self.assertEqual(netlist_ir["status"], "planned")
        self.assertEqual(netlist_ir["owner"], "sculta-eda")
        board_ir = _lang_by_id(self.data, "sculta_eda_board_ir")
        self.assertEqual(board_ir["role"], "solved_ir")
        self.assertEqual(board_ir["status"], "planned")
        self.assertEqual(board_ir["owner"], "sculta-eda")
        scene2d_waist = next(
            nw for nw in self.data["narrow_waists"] if nw["id"] == "sculta_scene2d"
        )
        self.assertNotIn("ERC_ERROR", scene2d_waist["lint_layers"])
        self.assertNotIn("DRC_ERROR", scene2d_waist["lint_layers"])

    def test_cli_audit_power_exit_codes(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(qlm.main(["audit-power"]), 0)
        mutated = copy.deepcopy(self.data)
        _lowering_by_id(mutated, "sculta_2d")["external_oracle"] = None
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
            json.dump(mutated, tf)
            tmp_path = Path(tf.name)
        try:
            err_buf = io.StringIO()
            with contextlib.redirect_stdout(err_buf):
                self.assertEqual(qlm.main(["--map", str(tmp_path), "audit-power", "--json"]), 1)
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_cli_audit_power_non_object_root_returns_structured_json(self) -> None:
        script_path = SCRIPTS_DIR / "query_language_map.py"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
            json.dump([], tf)
            tmp_path = Path(tf.name)
        try:
            proc = subprocess.run(
                [sys.executable, str(script_path), "--map", str(tmp_path), "audit-power", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1, msg=f"stderr: {proc.stderr}")
            payload = json.loads(proc.stdout)
            self.assertEqual(
                payload,
                {
                    "ok": False,
                    "violation_count": 1,
                    "violations": ["Schema: root document must be a JSON object."],
                },
            )
        finally:
            tmp_path.unlink(missing_ok=True)


class TestAuditPowerMutations(unittest.TestCase):
    def setUp(self) -> None:
        self.base = qlm.load_map()

    def test_rejects_tier3_turing_complete_semantics(self) -> None:
        data = copy.deepcopy(self.base)
        _lang_by_id(data, "sculta_pipe_2d")["semantics_class"] = "turing_complete"
        violations = qlm.audit_map(data)
        self.assertTrue(any("Tier3Budget" in v and "semantics_class" in v for v in violations))

    def test_rejects_tier3_turing_complete_syntax(self) -> None:
        data = copy.deepcopy(self.base)
        _lang_by_id(data, "sculta_pipe_2d")["syntax_class"] = "turing_complete_syntax"
        violations = qlm.audit_map(data)
        self.assertTrue(any("Tier3Budget" in v and "syntax_class" in v for v in violations))

    def test_rejects_uncontained_turing_complete_host(self) -> None:
        data = copy.deepcopy(self.base)
        _lang_by_id(data, "typst_sculta_doc")["semantics_class"] = "turing_complete"
        violations = qlm.audit_map(data)
        self.assertTrue(any("Type0Containment" in v and "uncontained" in v for v in violations))

    def test_rejects_missing_containment_controls(self) -> None:
        data_empty = copy.deepcopy(self.base)
        _lang_by_id(data_empty, "typst_sculta_doc")["containment"] = []
        v_empty = qlm.audit_map(data_empty)
        self.assertTrue(any("Type0Containment" in v and "non-empty" in v for v in v_empty))

        data_partial = copy.deepcopy(self.base)
        _lang_by_id(data_partial, "typst_sculta_doc")["containment"] = [
            "root_jail_world sandbox",
            "post_eval_frame_ir concrete",
        ]
        v_partial = qlm.audit_map(data_partial)
        self.assertTrue(any("fuel/iteration cap" in v for v in v_partial))

    def test_rejects_missing_external_oracle(self) -> None:
        data = copy.deepcopy(self.base)
        _lowering_by_id(data, "sculta_doc")["external_oracle"] = None
        violations = qlm.audit_map(data)
        self.assertTrue(any("AntiSelfGrading" in v and "external_oracle" in v for v in violations))

    def test_rejects_external_oracle_target_not_in_to(self) -> None:
        data = copy.deepcopy(self.base)
        _lowering_by_id(data, "sculta_doc")["external_oracle"]["target"] = "pptx"
        violations = qlm.audit_map(data)
        self.assertTrue(any("AntiSelfGrading" in v and "not in lowering 'to'" in v for v in violations))

    def test_rejects_dangling_through_irs_ref(self) -> None:
        data = copy.deepcopy(self.base)
        _lowering_by_id(data, "sculta_2d")["through_irs"].append("ghost_ir")
        violations = qlm.audit_map(data)
        self.assertTrue(any("Integrity" in v and "ghost_ir" in v for v in violations))

    def test_rejects_dangling_lints_attached_at_ref(self) -> None:
        data = copy.deepcopy(self.base)
        _lowering_by_id(data, "sculta_2d")["lints_attached_at"] = "nonexistent_ir"
        violations = qlm.audit_map(data)
        self.assertTrue(any("Integrity" in v and "nonexistent_ir" in v for v in violations))

    def test_rejects_lints_attached_at_non_ir_target(self) -> None:
        data = copy.deepcopy(self.base)
        _lowering_by_id(data, "sculta_2d")["lints_attached_at"] = "svg"
        violations = qlm.audit_map(data)
        self.assertTrue(any("AntiSelfGrading" in v and "semantic_ir or solved_ir" in v for v in violations))

    def test_rejects_lints_attached_at_outside_through_irs(self) -> None:
        data = copy.deepcopy(self.base)
        _lowering_by_id(data, "sculta_2d")["lints_attached_at"] = "typst_frame_ir"
        violations = qlm.audit_map(data)
        self.assertTrue(any("through_irs" in v and "typst_frame_ir" in v for v in violations))

    def test_rejects_lints_attached_at_sidecar(self) -> None:
        data = copy.deepcopy(self.base)
        _lowering_by_id(data, "sculta_2d")["lints_attached_at"] = "sculta_meta_v1"
        violations = qlm.audit_map(data)
        self.assertTrue(any("sidecar" in v and "sculta_meta_v1" in v for v in violations))

    def test_rejects_baseline_tier_status_mismatches(self) -> None:
        data_status = copy.deepcopy(self.base)
        lw_status = _lowering_by_id(data_status, "sculta_doc")
        lw_status["status"] = "baseline"
        lw_status["external_oracle"] = None
        v_status = qlm.audit_map(data_status)
        self.assertTrue(
            any("inconsistent baseline classification" in v and "sculta_doc" in v for v in v_status)
        )
        self.assertTrue(
            any("AntiSelfGrading" in v and "external_oracle" in v for v in v_status)
        )
        paths = qlm.find_paths(data_status, "typst_sculta_doc", "pdf")
        self.assertTrue(paths)
        self.assertEqual(paths[0]["kind"], "sculta")

        data_tier = copy.deepcopy(self.base)
        lw_tier = _lowering_by_id(data_tier, "sculta_doc")
        lw_tier["tier"] = "baseline_legacy"
        lw_tier["external_oracle"] = None
        v_tier = qlm.audit_map(data_tier)
        self.assertTrue(
            any("inconsistent baseline classification" in v and "sculta_doc" in v for v in v_tier)
        )
        self.assertTrue(
            any("AntiSelfGrading" in v and "external_oracle" in v for v in v_tier)
        )

    def test_rejects_substring_spoofed_and_combined_containment_controls(self) -> None:
        cases = (
            ("escape", ["root_jail_world", "post_eval_frame_ir", "escape"]),
            ("landscape", ["root_jail_world", "post_eval_frame_ir", "landscape"]),
            ("single_combined_entry", ["root_jail_fuel_post_eval_frame_ir"]),
        )
        for name, containment in cases:
            with self.subTest(case=name):
                data = copy.deepcopy(self.base)
                _lang_by_id(data, "typst_sculta_doc")["containment"] = containment
                violations = qlm.audit_map(data)
                self.assertTrue(
                    any("Type0Containment" in v for v in violations),
                    msg=f"Expected Type0Containment violation for {name}, got: {violations}",
                )

    def test_handles_unhashable_field_values_without_type_error(self) -> None:
        data_role = copy.deepcopy(self.base)
        data_role["languages"][0]["role"] = []
        v_role = qlm.audit_map(data_role)
        self.assertTrue(any("invalid role" in v for v in v_role))

        data_rep = copy.deepcopy(self.base)
        data_rep["lowerings"][0]["replaces_baselines"] = [{}]
        v_rep = qlm.audit_map(data_rep)
        self.assertTrue(any("replaces_baselines" in v for v in v_rep))

    def test_rejects_built_lowering_referencing_planned_language(self) -> None:
        data = copy.deepcopy(self.base)
        _lang_by_id(data, "polyhedral_brep_ir")["status"] = "planned"
        violations = qlm.audit_map(data)
        self.assertTrue(
            any(
                "StatusIntegrity" in v and "sculta_3d" in v and "polyhedral_brep_ir" in v
                for v in violations
            )
        )

    def test_rule1_schema_and_referential_integrity_mutations(self) -> None:
        def _dup_lang(d: dict) -> None:
            d["languages"].append(copy.deepcopy(d["languages"][0]))

        def _dup_lowering(d: dict) -> None:
            d["lowerings"].append(copy.deepcopy(d["lowerings"][0]))

        def _dup_waist(d: dict) -> None:
            d["narrow_waists"].append(copy.deepcopy(d["narrow_waists"][0]))

        def _bad_role(d: dict) -> None:
            d["languages"][0]["role"] = "bogus_role"

        def _bad_syntax(d: dict) -> None:
            d["languages"][0]["syntax_class"] = "bogus_syntax"

        def _bad_tier(d: dict) -> None:
            d["lowerings"][0]["tier"] = "tier_99"

        def _bad_from(d: dict) -> None:
            _lowering_by_id(d, "sculta_2d")["from"] = "ghost_from"

        def _bad_to(d: dict) -> None:
            _lowering_by_id(d, "sculta_2d")["to"].append("ghost_to")

        def _bad_sidecar(d: dict) -> None:
            _lowering_by_id(d, "sculta_2d")["sidecar"] = "ghost_sidecar"

        def _bad_oracle_target(d: dict) -> None:
            _lowering_by_id(d, "sculta_2d")["external_oracle"]["target"] = "ghost_oracle"

        def _bad_waist_id(d: dict) -> None:
            d["narrow_waists"][0]["id"] = "ghost_waist"

        def _bad_schema_version(d: dict) -> None:
            d["schema_version"] = "2.0"

        def _missing_top_key(d: dict) -> None:
            d.pop("ecosystem_boundaries")

        def _null_lints_attached_at(d: dict) -> None:
            _lowering_by_id(d, "sculta_2d")["lints_attached_at"] = None

        cases = (
            ("duplicate_language_id", _dup_lang, "duplicate language id"),
            ("duplicate_lowering_id", _dup_lowering, "duplicate lowering id"),
            ("duplicate_narrow_waist_id", _dup_waist, "duplicate narrow_waist id"),
            ("invalid_role", _bad_role, "invalid role"),
            ("invalid_syntax_class", _bad_syntax, "invalid syntax_class"),
            ("invalid_tier", _bad_tier, "invalid tier"),
            ("unknown_from", _bad_from, "unknown 'from'"),
            ("unknown_to", _bad_to, "ghost_to"),
            ("unknown_sidecar", _bad_sidecar, "ghost_sidecar"),
            ("unknown_oracle_target", _bad_oracle_target, "ghost_oracle"),
            ("unknown_narrow_waist_id", _bad_waist_id, "ghost_waist"),
            ("wrong_schema_version", _bad_schema_version, "schema_version"),
            ("missing_top_level_key", _missing_top_key, "missing top-level key"),
            ("sculta_null_lints_attached_at", _null_lints_attached_at, "lints_attached_at"),
        )
        for name, mutate, needle in cases:
            with self.subTest(case=name):
                data = copy.deepcopy(self.base)
                mutate(data)
                violations = qlm.audit_map(data)
                self.assertTrue(
                    any(needle in v for v in violations),
                    msg=f"Expected violation containing {needle!r} for {name}, got: {violations}",
                )


if __name__ == "__main__":
    unittest.main()
