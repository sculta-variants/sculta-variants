#!/usr/bin/env python3
"""Cross-repo Sculta-2D -> Sculta-Doc handoff verification harness.

Exports all 5 Sculta-2D domain packs (`figure`, `arch`, `wire`, `plan`, `cad2d`)
plus a realistic 3D `sculta`-style `import_proj` CAD drawing with adjacent
`.sculta-meta.json` sidecars, embeds all 6 into a strict `Sculta-Doc` Typst
brief (`poster-a1`, `slate-light`), verifies `eval --strict` and `inspect`
sidecar/anchor/bounds associations, and runs 2 corrupt-sidecar negative
controls asserting exit 3 `ASSET_INTEGRITY`.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

REALISTIC_PROJECTION_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 40">
  <defs>
    <circle id="bore_shape" cx="0" cy="0" r="4" fill="none" stroke="#1e293b" stroke-width="0.6"/>
  </defs>
  <g transform="translate(10, 5)">
    <rect x="-10" y="-5" width="80" height="40" fill="none" stroke="#0f172a" stroke-width="0.8"/>
    <use href="#bore_shape" transform="translate(10, 10)"/>
  </g>
  <circle cx="60" cy="15" r="4" fill="none" stroke="#1e293b" stroke-width="0.6"/>
  <path d="M 10 30 C 25 8, 55 8, 70 30" fill="none" stroke="#334155" stroke-width="0.7"/>
</svg>
"""

REALISTIC_PROJECTION_META = json.dumps(
    {
        "schema_version": "1.0",
        "producer": {
            "tool": "sculta",
            "version": "0.1.0",
            "source_sha256": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
        },
        "artifact_path": "bracket.svg",
        "format": "svg",
        "units": "mm",
        "bounds": {"width": 80.0, "height": 40.0},
        "semantic_anchors": {
            "bore_a": {"bbox": [16.0, 11.0, 24.0, 19.0], "center": [20.0, 15.0]},
            "bore_b": {"bbox": [56.0, 11.0, 64.0, 19.0], "center": [60.0, 15.0]},
        },
        "safe_zones": [],
    },
    indent=2,
)

PROJ_SOURCE = """pack("cad2d")
units("mm")
theme("blueprint")
canvas(sheet="A4", scale="1:1")

p = import_proj("parts/bracket.svg", role="elevation", x=10, y=10)
dim_linear(from=p.bore_a, to=p.bore_b, offset=-12, label="40.0")
"""

EXPECTED_ASSETS = ("figure", "arch", "wire", "plan", "cad2d", "proj")


def require_executable(path_str: str, flag: str) -> Path:
    path = Path(path_str)
    if not path.is_file() or not os.access(path, os.X_OK):
        print(
            f"error: {flag} binary not found or not executable: {path}",
            file=sys.stderr,
        )
        sys.exit(2)
    return path


def run_json_cmd(
    args: list[str], *, input_text: str | None = None
) -> tuple[int, dict[str, Any], str, str]:
    proc = subprocess.run(
        args,
        input=input_text,
        text=True,
        capture_output=True,
        check=False,
    )
    payload_raw = proc.stdout.strip() or proc.stderr.strip()
    try:
        parsed = json.loads(payload_raw) if payload_raw else {}
    except json.JSONDecodeError:
        parsed = {}
    return proc.returncode, parsed, proc.stdout, proc.stderr


def extract_pack_recipe(sculta_2d: Path, pack: str) -> str:
    rc, data, stdout, stderr = run_json_cmd(
        [str(sculta_2d), "inspect", "--topic", f"pack:{pack}", "--json"]
    )
    if rc != 0:
        raise RuntimeError(
            f"sculta-2d inspect pack:{pack} exited {rc}: stdout={stdout} stderr={stderr}"
        )
    recipe = data.get("recipe")
    if not isinstance(recipe, str) or not recipe.strip():
        raise RuntimeError(f"pack:{pack} missing recipe string: {data}")
    return recipe


def export_2d_asset(
    sculta_2d: Path, root: Path, name: str, source: str
) -> tuple[Path, Path]:
    svg_path = root / f"{name}.svg"
    meta_path = root / f"{name}.svg.sculta-meta.json"
    rc, data, stdout, stderr = run_json_cmd(
        [
            str(sculta_2d),
            "eval",
            "-",
            "--root",
            str(root),
            "--out",
            str(svg_path),
            "--json",
        ],
        input_text=source,
    )
    summary = data.get("summary") or {}
    if (
        rc != 0
        or data.get("ok") is not True
        or summary.get("errors", -1) != 0
        or summary.get("warnings", -1) != 0
    ):
        raise RuntimeError(
            f"sculta-2d export `{name}` failed (rc={rc}): stdout={stdout} stderr={stderr}"
        )
    if not svg_path.is_file() or not meta_path.is_file():
        raise RuntimeError(
            f"sculta-2d export `{name}` missing SVG or adjacent sidecar"
        )
    return svg_path, meta_path


def find_loaded_sidecars(inspect_json: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Collect sidecar metadata records from `sculta-doc inspect` `page_details[].assets[]`."""
    found: dict[str, dict[str, Any]] = {}
    for page in inspect_json.get("page_details") or []:
        if not isinstance(page, dict):
            continue
        for asset in page.get("assets") or []:
            if not isinstance(asset, dict):
                continue
            ref = asset.get("asset_path")
            sidecar = asset.get("sidecar")
            if isinstance(ref, str) and ref.endswith(".svg") and isinstance(sidecar, dict):
                found[Path(ref).name] = sidecar
    return found


def assert_corrupt_sidecar_fails(
    sculta_doc: Path, root: Path, brief_path: Path, asset_name: str
) -> None:
    meta_path = root / f"{asset_name}.svg.sculta-meta.json"
    backup = meta_path.read_text(encoding="utf-8")
    try:
        meta_path.write_text("{", encoding="utf-8")
        rc, data, stdout, stderr = run_json_cmd(
            [
                str(sculta_doc),
                "eval",
                "--strict",
                "--json",
                "--root",
                str(root),
                str(brief_path),
            ]
        )
        errors = data.get("errors") or []
        has_asset_integrity = any(
            isinstance(d, dict) and d.get("code") == "ASSET_INTEGRITY" for d in errors
        )
        if rc != 3 or not has_asset_integrity:
            raise RuntimeError(
                f"corrupt sidecar `{asset_name}` must exit 3 with ASSET_INTEGRITY "
                f"(got rc={rc}): stdout={stdout} stderr={stderr}"
            )
    finally:
        meta_path.write_text(backup, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify cross-repo Sculta-2D -> Sculta-Doc SVG + sidecar handoff."
    )
    parser.add_argument(
        "--sculta-2d-bin",
        default="sculta-2d/target/debug/sculta-2d",
        help="Path to built sculta-2d CLI binary.",
    )
    parser.add_argument(
        "--sculta-doc-bin",
        default="sculta-doc/target/debug/sculta-doc",
        help="Path to built sculta-doc CLI binary.",
    )
    args = parser.parse_args()

    sculta_2d = require_executable(args.sculta_2d_bin, "--sculta-2d-bin")
    sculta_doc = require_executable(args.sculta_doc_bin, "--sculta-doc-bin")

    with tempfile.TemporaryDirectory(prefix="sculta-handoff-") as tmp:
        root = Path(tmp)
        parts_dir = root / "parts"
        parts_dir.mkdir(parents=True, exist_ok=True)
        (parts_dir / "bracket.svg").write_text(
            REALISTIC_PROJECTION_SVG, encoding="utf-8"
        )
        (parts_dir / "bracket.svg.sculta-meta.json").write_text(
            REALISTIC_PROJECTION_META, encoding="utf-8"
        )

        # Export all 5 unmodified canonical pack recipes plus the realistic 3D
        # projection CAD sheet (using each recipe's own default theme).
        for pack in ("figure", "arch", "wire", "plan", "cad2d"):
            recipe = extract_pack_recipe(sculta_2d, pack)
            export_2d_asset(sculta_2d, root, pack, recipe)
        export_2d_asset(sculta_2d, root, "proj", PROJ_SOURCE)

        # Pair each unmodified exported SVG onto a theme-matched poster-a1 brief sized
        # so every embedded label clears Sculta-Doc's 9.8 pt poster-a1 legibility floor.
        briefs = [
            (
                "light_fig_arch.typ",
                "slate-light",
                [("figure", "1100pt"), ("arch", "1100pt")],
                ["figure", "arch"],
            ),
            (
                "light_wire.typ",
                "slate-light",
                [("wire", "1000pt")],
                ["wire"],
            ),
            (
                "dark_plan.typ",
                "slate-dark",
                [("plan", "1100pt")],
                ["plan"],
            ),
            (
                "dark_cad_proj.typ",
                "slate-dark",
                [("cad2d", "1150pt"), ("proj", "1150pt")],
                ["cad2d", "proj"],
            ),
        ]

        loaded: dict[str, dict[str, Any]] = {}
        brief_paths: dict[str, Path] = {}
        for filename, theme, figs, names in briefs:
            body = "\n  #v(24pt)\n".join(
                f'  #figure-ref("{n}.svg", width: {w}, id: "{n}_fig")'
                for n, w in figs
            )
            bp = root / filename
            bp.write_text(
                f"""#import "@sculta/doc:0.1.0": *
#doc-setup(format: "poster-a1", theme: "{theme}")[
  = Sculta-2D Handoff Verification ({filename})
{body}
]
""",
                encoding="utf-8",
            )
            brief_paths[filename] = bp

            # 1. Strict consumer evaluation.
            rc, eval_json, stdout, stderr = run_json_cmd(
                [
                    str(sculta_doc),
                    "eval",
                    "--strict",
                    "--json",
                    "--root",
                    str(root),
                    str(bp),
                ]
            )
            summary = eval_json.get("summary") or {}
            if (
                rc != 0
                or eval_json.get("ok") is not True
                or summary.get("errors", -1) != 0
                or summary.get("warnings", -1) != 0
            ):
                raise RuntimeError(
                    f"sculta-doc eval --strict failed on {filename} (rc={rc}): "
                    f"stdout={stdout} stderr={stderr}"
                )

            # 2. Sidecar loading & semantic anchor/bounds associations via `sculta-doc inspect`.
            rc, inspect_json, stdout, stderr = run_json_cmd(
                [str(sculta_doc), "inspect", "--json", "--root", str(root), str(bp)]
            )
            if rc != 0:
                raise RuntimeError(
                    f"sculta-doc inspect failed on {filename} (rc={rc}): "
                    f"stdout={stdout} stderr={stderr}"
                )
            sheet_loaded = find_loaded_sidecars(inspect_json)
            missing_sheet = [f"{n}.svg" for n in names if f"{n}.svg" not in sheet_loaded]
            if missing_sheet:
                raise RuntimeError(
                    f"sculta-doc inspect ({filename}) did not load sidecars for {missing_sheet}; "
                    f"found={sorted(sheet_loaded.keys())}; raw={json.dumps(inspect_json)[:1200]}"
                )
            loaded.update(sheet_loaded)

        missing = [f"{name}.svg" for name in EXPECTED_ASSETS if f"{name}.svg" not in loaded]
        if missing:
            raise RuntimeError(
                f"sculta-doc inspect missing sidecars for {missing}; found={sorted(loaded.keys())}"
            )

        for name in EXPECTED_ASSETS:
            meta = loaded[f"{name}.svg"]
            producer = meta.get("producer") or {}
            if producer.get("tool") != "sculta-2d":
                raise RuntimeError(
                    f"asset `{name}.svg` producer mismatch: {producer}"
                )

        arch_anchors = loaded["arch.svg"].get("anchors") or []
        if len(arch_anchors) < 6 or "gw" not in arch_anchors:
            raise RuntimeError(
                f"arch.svg expected >=6 anchors including 'gw', got: {arch_anchors}"
            )

        cad_bounds = loaded["cad2d.svg"].get("bounds") or {}
        if (
            abs(float(cad_bounds.get("width", 0.0)) - 297.0) > 0.1
            or abs(float(cad_bounds.get("height", 0.0)) - 210.0) > 0.1
        ):
            raise RuntimeError(f"cad2d.svg expected A4 297x210 bounds, got: {cad_bounds}")

        # 3. Corrupt-sidecar negative controls.
        assert_corrupt_sidecar_fails(
            sculta_doc, root, brief_paths["light_fig_arch.typ"], "arch"
        )
        assert_corrupt_sidecar_fails(
            sculta_doc, root, brief_paths["dark_cad_proj.typ"], "cad2d"
        )

    print(
        "HANDOFF_OK: 6/6 assets verified via sculta-doc eval --strict & inspect; "
        "2/2 corrupt-sidecar negative controls rejected with exit 3 ASSET_INTEGRITY"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
