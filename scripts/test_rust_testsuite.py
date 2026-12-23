#!/usr/bin/env python3
"""Unit tests for scripts/rust_testsuite.py (mocked cargo, no live test runs)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import rust_testsuite as rt  # noqa: E402


def _sample_metadata() -> dict[str, dict[str, object]]:
    return {
        "sculta-core": {
            "packages": [
                {
                    "name": "sculta-lint",
                    "targets": [
                        {
                            "name": "sculta_lint",
                            "kind": ["lib"],
                            "test": True,
                            "doctest": True,
                            "required-features": [],
                        }
                    ],
                }
            ]
        },
        "sculta-doc": {
            "packages": [
                {
                    "name": "sculta-doc",
                    "targets": [
                        {
                            "name": "sculta_doc",
                            "kind": ["lib"],
                            "test": True,
                            "doctest": False,
                            "required-features": [],
                        },
                        {
                            "name": "sculta-doc",
                            "kind": ["bin"],
                            "test": True,
                            "doctest": False,
                            "required-features": [],
                        },
                        {
                            "name": "week1_pipeline",
                            "kind": ["test"],
                            "test": True,
                            "doctest": False,
                            "required-features": [],
                        },
                    ],
                }
            ]
        },
        "sculta-2d": {
            "packages": [
                {
                    "name": "sculta-2d",
                    "targets": [
                        {
                            "name": "sculta_2d",
                            "kind": ["lib"],
                            "test": True,
                            "doctest": True,
                            "required-features": [],
                        },
                        {
                            "name": "sculta-2d",
                            "kind": ["bin"],
                            "test": True,
                            "doctest": False,
                            "required-features": ["cli"],
                        },
                        {
                            "name": "phase23_packs",
                            "kind": ["test"],
                            "test": True,
                            "doctest": False,
                            "required-features": [],
                        },
                        {
                            "name": "cli_only_test",
                            "kind": ["test"],
                            "test": True,
                            "doctest": False,
                            "required-features": ["cli"],
                        },
                    ],
                }
            ]
        },
    }


class TestRustTestsuite(unittest.TestCase):
    def test_discover_atoms_sorted_and_respects_required_features(self) -> None:
        atoms = rt.discover_atoms(
            repo_root=Path("/repo"),
            metadata_by_submodule=_sample_metadata(),
        )
        self.assertEqual(
            atoms,
            [
                "sculta-core/default/sculta-lint/unit",
                "sculta-core/no-default/sculta-lint/unit",
                "sculta-doc/default/sculta-doc/unit",
                "sculta-doc/default/sculta-doc/test/week1_pipeline",
                "sculta-2d/default/sculta-2d/unit",
                "sculta-2d/default/sculta-2d/test/cli_only_test",
                "sculta-2d/default/sculta-2d/test/phase23_packs",
                "sculta-2d/no-default/sculta-2d/unit",
                "sculta-2d/no-default/sculta-2d/test/phase23_packs",
            ],
        )

    def test_run_emits_valid_junit_with_matching_file_attribute(self) -> None:
        calls: list[tuple[list[str], Path]] = []

        def fake_run(cmd: list[str], cwd: Path, **_: object) -> subprocess.CompletedProcess[str]:
            calls.append((cmd, cwd))
            if "--lib" in cmd:
                return subprocess.CompletedProcess(
                    cmd,
                    0,
                    stdout=(
                        "running 2 tests\n"
                        "test mod_a::passes ... ok\n"
                        "test mod_a::skipped_case ... ignored\n"
                        "test result: ok. 1 passed; 0 failed; 1 ignored; 0 measured\n"
                    ),
                    stderr="",
                )
            if "--bin" in cmd:
                return subprocess.CompletedProcess(
                    cmd,
                    0,
                    stdout=(
                        "running 1 test\n"
                        "test cli_flag ... ok\n"
                        "test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured\n"
                    ),
                    stderr="",
                )
            if "--doc" in cmd:
                return subprocess.CompletedProcess(
                    cmd,
                    0,
                    stdout="running 0 tests\ntest result: ok. 0 passed; 0 failed; 0 ignored\n",
                    stderr="",
                )
            raise AssertionError(f"Unexpected cmd: {cmd}")

        with (
            tempfile.TemporaryDirectory() as tmpdir,
            mock.patch.object(rt.subprocess, "run", side_effect=fake_run),
            mock.patch.object(rt, "_resolve_cargo", return_value="cargo"),
        ):
            junit = Path(tmpdir) / "nested" / "results.xml"
            rc = rt.run_atoms(
                [
                    "sculta-2d/default/sculta-2d/unit sculta-2d/no-default/sculta-2d/unit"
                ],
                junit,
                repo_root=Path("/repo"),
                metadata_by_submodule=_sample_metadata(),
            )
            self.assertEqual(rc, 0)
            tree = ET.parse(junit)

        # Default runs --lib, --bin sculta-2d, --doc; no-default skips --bin sculta-2d (requires cli).
        self.assertEqual(
            [c[0] for c in calls],
            [
                ["cargo", "test", "--locked", "-p", "sculta-2d", "--lib"],
                ["cargo", "test", "--locked", "-p", "sculta-2d", "--bin", "sculta-2d"],
                ["cargo", "test", "--locked", "-p", "sculta-2d", "--doc"],
                [
                    "cargo",
                    "test",
                    "--locked",
                    "-p",
                    "sculta-2d",
                    "--no-default-features",
                    "--lib",
                ],
                [
                    "cargo",
                    "test",
                    "--locked",
                    "-p",
                    "sculta-2d",
                    "--no-default-features",
                    "--doc",
                ],
            ],
        )
        suites = tree.getroot().findall("testsuite")
        self.assertEqual(len(suites), 2)
        self.assertEqual(suites[0].attrib["name"], "sculta-2d/default/sculta-2d/unit")
        self.assertEqual(suites[0].attrib["tests"], "3")
        self.assertEqual(suites[0].attrib["skipped"], "1")
        for tc in suites[0].findall("testcase"):
            self.assertEqual(tc.attrib["file"], "sculta-2d/default/sculta-2d/unit")
            self.assertEqual(tc.attrib["classname"], "sculta-2d/default/sculta-2d/unit")

    def test_run_records_failed_case_stdout_and_strips_xml_control_chars(self) -> None:
        def fake_run(cmd: list[str], cwd: Path, **_: object) -> subprocess.CompletedProcess[str]:
            return subprocess.CompletedProcess(
                cmd,
                101,
                stdout=(
                    "running 2 tests\n"
                    "test alpha ... ok\n"
                    "test beta ... FAILED\n"
                    "\n"
                    "failures:\n"
                    "\n"
                    "---- beta stdout ----\n"
                    "panic\x00\x07 details here\n"
                    "\n"
                    "failures:\n"
                    "    beta\n"
                    "\n"
                    "test result: FAILED. 1 passed; 1 failed; 0 ignored\n"
                ),
                stderr="",
            )

        with (
            tempfile.TemporaryDirectory() as tmpdir,
            mock.patch.object(rt.subprocess, "run", side_effect=fake_run),
            mock.patch.object(rt, "_resolve_cargo", return_value="cargo"),
        ):
            junit = Path(tmpdir) / "fail.xml"
            rc = rt.run_atoms(
                ["sculta-doc/default/sculta-doc/test/week1_pipeline"],
                junit,
                repo_root=Path("/repo"),
                metadata_by_submodule=_sample_metadata(),
            )
            self.assertEqual(rc, 1)
            xml_text = junit.read_text(encoding="utf-8")
            self.assertNotIn("\x00", xml_text)
            self.assertNotIn("\x07", xml_text)
            root = ET.fromstring(xml_text)

        self.assertEqual(root.attrib["failures"], "1")
        tc = root.find(".//testcase[@name='beta']")
        self.assertIsNotNone(tc)
        fail = tc.find("failure")  # type: ignore[union-attr]
        self.assertIsNotNone(fail)
        self.assertIn("panic details here", fail.text or "")  # type: ignore[union-attr]

    def test_run_records_synthetic_failure_on_compile_error(self) -> None:
        def fake_run(cmd: list[str], cwd: Path, **_: object) -> subprocess.CompletedProcess[str]:
            return subprocess.CompletedProcess(
                cmd,
                101,
                stdout="",
                stderr="error[E0425]: cannot find value `missing` in this scope\n",
            )

        with (
            tempfile.TemporaryDirectory() as tmpdir,
            mock.patch.object(rt.subprocess, "run", side_effect=fake_run),
            mock.patch.object(rt, "_resolve_cargo", return_value="cargo"),
        ):
            junit = Path(tmpdir) / "compile_err.xml"
            rc = rt.run_atoms(
                ["sculta-doc/default/sculta-doc/test/week1_pipeline"],
                junit,
                repo_root=Path("/repo"),
                metadata_by_submodule=_sample_metadata(),
            )
            self.assertEqual(rc, 1)
            root = ET.parse(junit).getroot()

        self.assertEqual(root.attrib["failures"], "1")
        tc = root.find(".//testcase[@name='__cargo_failure__']")
        self.assertIsNotNone(tc)
        self.assertEqual(
            tc.attrib["file"],  # type: ignore[union-attr]
            "sculta-doc/default/sculta-doc/test/week1_pipeline",
        )
        self.assertIn(
            "cannot find value",
            tc.find("failure").text or "",  # type: ignore[union-attr]
        )

    def test_invalid_or_unknown_atoms_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            junit = Path(tmpdir) / "unused.xml"
            self.assertEqual(
                rt.run_atoms(
                    ["not/a/valid/atom"],
                    junit,
                    repo_root=Path("/repo"),
                    metadata_by_submodule=_sample_metadata(),
                ),
                2,
            )
            self.assertEqual(
                rt.run_atoms(
                    ["sculta-doc/default/sculta-doc/test/does_not_exist"],
                    junit,
                    repo_root=Path("/repo"),
                    metadata_by_submodule=_sample_metadata(),
                ),
                2,
            )


if __name__ == "__main__":
    unittest.main()
