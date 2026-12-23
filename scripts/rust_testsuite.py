#!/usr/bin/env python3
"""CircleCI Smarter Testing adapter for sculta-variants Rust submodules.

Discovers and runs cargo test targets across the exact submodule/feature matrix
checked in `.github/workflows/ci.yml` and `.circleci/config.yml`, emitting JUnit
XML whose `file` attribute matches each discovered test atom verbatim.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SUITE_MATRIX: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("sculta-core", ("default", "no-default")),
    ("sculta-doc", ("default",)),
    ("sculta-2d", ("default", "no-default")),
)
LIB_KINDS = frozenset({"lib", "rlib", "cdylib", "staticlib", "proc-macro"})
TEST_LINE_RE = re.compile(r"^test (.+?) \.\.\. (ok|FAILED|ignored)(?: .*)?$")
FAILURE_HEADER_RE = re.compile(r"^---- (.+?) stdout ----$")
XML_INVALID_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
ATOM_RE = re.compile(
    r"^(?P<submodule>sculta-core|sculta-doc|sculta-2d)"
    r"/(?P<profile>default|no-default)"
    r"/(?P<package>[A-Za-z0-9._-]+)"
    r"/(?P<kind>unit|test/(?P<target>[A-Za-z0-9._-]+))$"
)
MAX_FAILURE_CHARS = 8000


@dataclass(frozen=True)
class PackagePlan:
    submodule: str
    profile: str
    package: str
    has_lib: bool
    has_doctest: bool
    bin_targets: tuple[str, ...]
    test_targets: tuple[str, ...]


@dataclass(frozen=True)
class ParsedCase:
    name: str
    status: str  # "ok" | "FAILED" | "ignored"
    failure_output: str = ""


def _sanitize_xml(text: str) -> str:
    return XML_INVALID_RE.sub("", text)


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _build_cargo_env() -> dict[str, str]:
    """Preserve caller PATH across circleci-testsuite login-shell resets."""
    env = os.environ.copy()
    override_path = env.get("SCULTA_TESTSUITE_PATH", "").strip()
    if override_path:
        env["PATH"] = override_path
    cargo_home = Path(env.get("CARGO_HOME") or (Path.home() / ".cargo"))
    cargo_bin_dir = str(cargo_home / "bin")
    path_parts = env.get("PATH", "").split(os.pathsep) if env.get("PATH") else []
    if Path(cargo_bin_dir).is_dir() and cargo_bin_dir not in path_parts:
        env["PATH"] = os.pathsep.join([cargo_bin_dir, *path_parts])
    return env


def _resolve_cargo(env: dict[str, str]) -> str:
    explicit = env.get("CARGO", "").strip()
    if explicit and Path(explicit).is_file() and os.access(explicit, os.X_OK):
        return explicit
    found = shutil.which("cargo", path=env.get("PATH"))
    if found:
        return found
    cargo_home = Path(env.get("CARGO_HOME") or (Path.home() / ".cargo"))
    fallback = cargo_home / "bin" / "cargo"
    if fallback.is_file() and os.access(fallback, os.X_OK):
        return str(fallback)
    return "cargo"


def _load_metadata(repo_root: Path, submodule: str) -> dict[str, Any]:
    env = _build_cargo_env()
    cargo = _resolve_cargo(env)
    proc = subprocess.run(
        [cargo, "metadata", "--no-deps", "--format-version", "1"],
        cwd=repo_root / submodule,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object from cargo metadata in {submodule}")
    return data


def _build_package_plans(
    metadata_by_submodule: dict[str, dict[str, Any]],
) -> dict[tuple[str, str, str], PackagePlan]:
    plans: dict[tuple[str, str, str], PackagePlan] = {}
    for submodule, profiles in SUITE_MATRIX:
        meta = metadata_by_submodule.get(submodule)
        if meta is None:
            continue
        for profile in profiles:
            for pkg in meta.get("packages", []):
                pkg_name = str(pkg["name"])
                has_lib = False
                has_doctest = False
                bin_targets: list[str] = []
                test_targets: list[str] = []
                for target in pkg.get("targets", []):
                    kinds = set(target.get("kind") or ())
                    required_features = list(target.get("required-features") or ())
                    if kinds & LIB_KINDS:
                        if target.get("test", True):
                            has_lib = True
                        if target.get("doctest", False):
                            has_doctest = True
                    if "bin" in kinds and target.get("test", True):
                        if profile == "no-default" and required_features:
                            continue
                        bin_targets.append(str(target["name"]))
                    if "test" in kinds:
                        if profile == "no-default" and required_features:
                            continue
                        test_targets.append(str(target["name"]))
                plans[(submodule, profile, pkg_name)] = PackagePlan(
                    submodule=submodule,
                    profile=profile,
                    package=pkg_name,
                    has_lib=has_lib,
                    has_doctest=has_doctest,
                    bin_targets=tuple(sorted(set(bin_targets))),
                    test_targets=tuple(sorted(set(test_targets))),
                )
    return plans


def discover_atoms(
    repo_root: Path | None = None,
    metadata_by_submodule: dict[str, dict[str, Any]] | None = None,
) -> list[str]:
    root = repo_root or _repo_root()
    if metadata_by_submodule is None:
        metadata_by_submodule = {
            sub: _load_metadata(root, sub) for sub, _ in SUITE_MATRIX
        }
    plans = _build_package_plans(metadata_by_submodule)
    atoms: list[str] = []
    for submodule, profiles in SUITE_MATRIX:
        for profile in profiles:
            pkgs = sorted(
                pkg
                for (sub, prof, pkg) in plans
                if sub == submodule and prof == profile
            )
            for pkg in pkgs:
                plan = plans[(submodule, profile, pkg)]
                if plan.has_lib or plan.bin_targets:
                    atoms.append(f"{submodule}/{profile}/{pkg}/unit")
                for tname in plan.test_targets:
                    atoms.append(f"{submodule}/{profile}/{pkg}/test/{tname}")
    return atoms


def parse_cargo_test_output(output: str) -> list[ParsedCase]:
    raw_results: list[tuple[str, str]] = []
    failure_blocks: dict[str, list[str]] = {}
    current_failure: str | None = None

    for line in output.splitlines():
        header_match = FAILURE_HEADER_RE.match(line)
        if header_match:
            current_failure = header_match.group(1)
            failure_blocks.setdefault(current_failure, [])
            continue
        if current_failure is not None:
            if line.strip() == "failures:" or line.startswith("test result:"):
                current_failure = None
            else:
                failure_blocks[current_failure].append(line)
                continue

        test_match = TEST_LINE_RE.match(line)
        if test_match:
            raw_results.append((test_match.group(1), test_match.group(2)))

    cases: list[ParsedCase] = []
    for name, status in raw_results:
        detail = ""
        if status == "FAILED":
            detail = "\n".join(failure_blocks.get(name, ())).strip()
            if len(detail) > MAX_FAILURE_CHARS:
                detail = detail[-MAX_FAILURE_CHARS:]
        cases.append(ParsedCase(name=name, status=status, failure_output=detail))
    return cases


def _commands_for_atom(atom: str, plan: PackagePlan) -> list[tuple[str, list[str]]]:
    match = ATOM_RE.fullmatch(atom)
    if match is None:
        raise ValueError(f"Invalid test atom: {atom!r}")
    base = ["cargo", "test", "--locked", "-p", plan.package]
    if plan.profile == "no-default":
        base.append("--no-default-features")
    target = match.group("target")
    if target is None:
        cmds: list[tuple[str, list[str]]] = []
        if plan.has_lib:
            cmds.append(("lib", [*base, "--lib"]))
        for bname in plan.bin_targets:
            cmds.append((f"bin:{bname}", [*base, "--bin", bname]))
        if plan.has_doctest:
            cmds.append(("doc", [*base, "--doc"]))
        return cmds
    return [(f"test:{target}", [*base, "--test", target])]


def _flatten_atoms(raw_atoms: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for entry in raw_atoms:
        for tok in entry.split():
            if tok not in seen:
                seen.add(tok)
                result.append(tok)
    return result


def _write_junit(junit_path: Path, suites: list[ET.Element]) -> None:
    junit_path.parent.mkdir(parents=True, exist_ok=True)
    root = ET.Element("testsuites")
    total_tests = 0
    total_failures = 0
    total_skipped = 0
    total_time = 0.0
    for suite in suites:
        root.append(suite)
        total_tests += int(suite.attrib["tests"])
        total_failures += int(suite.attrib["failures"])
        total_skipped += int(suite.attrib["skipped"])
        total_time += float(suite.attrib["time"])
    root.attrib["tests"] = str(total_tests)
    root.attrib["failures"] = str(total_failures)
    root.attrib["errors"] = "0"
    root.attrib["skipped"] = str(total_skipped)
    root.attrib["time"] = f"{total_time:.3f}"
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(junit_path, encoding="utf-8", xml_declaration=True)


def run_atoms(
    raw_atoms: list[str],
    junit_path: Path,
    repo_root: Path | None = None,
    metadata_by_submodule: dict[str, dict[str, Any]] | None = None,
) -> int:
    root = repo_root or _repo_root()
    atoms = _flatten_atoms(raw_atoms)
    if not atoms:
        print("Error: no test atoms provided to run.", file=sys.stderr)
        return 2

    needed_submodules: list[str] = []
    parsed_atoms: list[tuple[str, str, str, str]] = []
    for atom in atoms:
        match = ATOM_RE.fullmatch(atom)
        if match is None:
            print(f"Error: invalid test atom format: {atom!r}", file=sys.stderr)
            return 2
        sub = match.group("submodule")
        prof = match.group("profile")
        pkg = match.group("package")
        if sub not in needed_submodules:
            needed_submodules.append(sub)
        parsed_atoms.append((atom, sub, prof, pkg))

    if metadata_by_submodule is None:
        metadata_by_submodule = {
            sub: _load_metadata(root, sub) for sub in needed_submodules
        }
    plans = _build_package_plans(metadata_by_submodule)
    known_atoms = set(discover_atoms(root, metadata_by_submodule))
    for atom, sub, prof, pkg in parsed_atoms:
        if atom not in known_atoms or (sub, prof, pkg) not in plans:
            print(f"Error: unknown test atom: {atom!r}", file=sys.stderr)
            return 2

    suites: list[ET.Element] = []
    any_failed = False
    cargo_env = _build_cargo_env()
    cargo_bin = _resolve_cargo(cargo_env)

    for atom, sub, prof, pkg in parsed_atoms:
        plan = plans[(sub, prof, pkg)]
        cmds = _commands_for_atom(atom, plan)
        atom_cases: list[ParsedCase] = []
        atom_elapsed = 0.0
        atom_failed = False

        print(f"==> {atom}", flush=True)
        for label, cmd in cmds:
            exec_cmd = [cargo_bin, *cmd[1:]] if cmd and cmd[0] == "cargo" else cmd
            start = time.monotonic()
            proc = subprocess.run(
                exec_cmd,
                cwd=root / sub,
                env=cargo_env,
                capture_output=True,
                text=True,
            )
            elapsed = time.monotonic() - start
            atom_elapsed += elapsed
            combined = "\n".join(part for part in (proc.stdout, proc.stderr) if part)
            cases = parse_cargo_test_output(combined)
            has_parsed_failure = any(c.status == "FAILED" for c in cases)

            if len(cmds) > 1:
                prefix = f"{label}::"
                cases = [
                    ParsedCase(
                        name=f"{prefix}{c.name}",
                        status=c.status,
                        failure_output=c.failure_output,
                    )
                    for c in cases
                ]

            atom_cases.extend(cases)
            summary_lines = [
                line for line in combined.splitlines() if line.startswith("test result:")
            ]
            if proc.returncode == 0:
                summary = summary_lines[-1] if summary_lines else "ok"
                print(f"  [{label}] {summary} ({elapsed:.2f}s)", flush=True)
            else:
                atom_failed = True
                any_failed = True
                print(f"  [{label}] FAILED (exit {proc.returncode}, {elapsed:.2f}s)", flush=True)
                if combined.strip():
                    print(combined.rstrip()[-MAX_FAILURE_CHARS:], flush=True)
                if not has_parsed_failure:
                    tail = combined.strip()[-MAX_FAILURE_CHARS:] or f"exit code {proc.returncode}"
                    atom_cases.append(
                        ParsedCase(
                            name=f"{label}::__cargo_failure__" if len(cmds) > 1 else "__cargo_failure__",
                            status="FAILED",
                            failure_output=f"Command failed ({' '.join(cmd)}, exit {proc.returncode}):\n{tail}",
                        )
                    )

        failures_count = sum(1 for c in atom_cases if c.status == "FAILED")
        skipped_count = sum(1 for c in atom_cases if c.status == "ignored")
        suite = ET.Element(
            "testsuite",
            attrib={
                "name": _sanitize_xml(atom),
                "tests": str(len(atom_cases)),
                "failures": str(failures_count),
                "errors": "0",
                "skipped": str(skipped_count),
                "time": f"{atom_elapsed:.3f}",
            },
        )
        for case in atom_cases:
            tc = ET.SubElement(
                suite,
                "testcase",
                attrib={
                    "classname": _sanitize_xml(atom),
                    "name": _sanitize_xml(case.name),
                    "file": _sanitize_xml(atom),
                    "time": "0.000",
                },
            )
            if case.status == "FAILED":
                fail = ET.SubElement(
                    tc,
                    "failure",
                    attrib={"message": "test failed"},
                )
                fail.text = _sanitize_xml(case.failure_output or "test failed")
            elif case.status == "ignored":
                ET.SubElement(tc, "skipped")
        if atom_failed and failures_count == 0:
            any_failed = True
        suites.append(suite)

    _write_junit(junit_path, suites)
    return 1 if any_failed else 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Discover and run sculta-variants Rust tests for CircleCI Smarter Testing."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("discover", help="Print one test atom per line.")
    run_parser = sub.add_parser("run", help="Run selected test atoms and emit JUnit XML.")
    run_parser.add_argument("--junit", required=True, help="Output JUnit XML path.")
    run_parser.add_argument("atoms", nargs="+", help="Test atoms to execute.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.command == "discover":
        for atom in discover_atoms():
            print(atom)
        return 0
    if args.command == "run":
        return run_atoms(args.atoms, Path(args.junit))
    print(f"Error: unknown command {args.command!r}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
