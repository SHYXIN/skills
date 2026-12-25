#!/usr/bin/env python3
"""Regression baseline for learn-kit: build/verify the example spec, poster, zip, and a negative case.

Uses only the bundled example spec and local placeholder files; no network, no WPS/Excel COM.
Run after changing build_pack.py, verify_pack.py, or package_zip.py.
Prints LEARNKIT_REGRESSION_PASS on success.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
SPEC_PATH = SKILL_DIR / "examples" / "excel-pack.json"
BUILD_PACK = SCRIPT_DIR / "build_pack.py"
VERIFY_PACK = SCRIPT_DIR / "verify_pack.py"
PACKAGE_ZIP = SCRIPT_DIR / "package_zip.py"

# 1x1 transparent PNG; avoids depending on Pillow to create the poster fixture.
TINY_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl2nNAAAAAASUVORK5CYII="
)

GOLDEN_BASE = {
    "sheets": 14,
    "charts": 8,
    "formulas": 298,
    "hyperlinks": 69,
    "internal": 38,
    "external": 15,
    "local": 4,
    "validation_ranges": 6,
    "attachments": 12,
    "local_offline": 0,
    "url_only": 12,
}
GOLDEN_POSTER = {**GOLDEN_BASE, "sheets": 15, "hyperlinks": 71, "internal": 40}


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        check=False,
    )


def parse_metrics(verify_out: str) -> dict[str, int]:
    m = re.search(
        r"sheets=(\d+) charts=(\d+) hyperlinks=(\d+) "
        r"\(internal=(\d+), external=(\d+), local=(\d+)\) "
        r"formulas=(\d+) validation_ranges=(\d+)",
        verify_out,
    )
    if not m:
        raise RuntimeError("could not parse the verify_pack.py summary line")
    keys = ["sheets", "charts", "hyperlinks", "internal", "external", "local", "formulas", "validation_ranges"]
    metrics = dict(zip(keys, (int(x) for x in m.groups())))
    m2 = re.search(r"attachments=(\d+) \(local_offline=(\d+), url_only=(\d+)\)", verify_out)
    if not m2:
        raise RuntimeError("could not parse attachment counts from verify_pack.py")
    metrics.update(dict(zip(["attachments", "local_offline", "url_only"], (int(x) for x in m2.groups()))))
    return metrics


def prepare_case(out_dir: Path, local_targets: list[str], with_poster: bool, poster_name: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for target in local_targets:
        p = out_dir / target
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("<!-- learn-kit regression placeholder -->\n", encoding="utf-8")
    if with_poster:
        (out_dir / poster_name).write_bytes(base64.b64decode(TINY_PNG_B64))


def check_metrics(metrics: dict[str, int], expected: dict[str, int]) -> None:
    bad = []
    for key, want in expected.items():
        got = metrics.get(key)
        if got != want:
            bad.append(f"{key}: expected {want}, got {got}")
    if bad:
        raise RuntimeError("golden metric mismatch: " + "; ".join(bad))


def format_metrics(metrics: dict[str, int]) -> str:
    return (
        "sheets={sheets} charts={charts} formulas={formulas} hyperlinks={hyperlinks} "
        "(internal={internal}, external={external}, local={local}) "
        "validation_ranges={validation_ranges} attachments={attachments}"
    ).format(**metrics)


def main() -> int:
    if not SPEC_PATH.is_file():
        print(f"LEARNKIT_REGRESSION_FAILED: example spec not found: {SPEC_PATH}")
        return 2
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    local_targets = []
    for item in spec.get("local_links") or []:
        if isinstance(item, (list, tuple)) and len(item) >= 2 and item[1]:
            local_targets.append(str(item[1]))
    poster_name = str((spec.get("poster") or {}).get("file") or "一页看懂.png")

    tmp_dir = Path(tempfile.mkdtemp(prefix="learnkit-regression-"))
    try:
        results: dict[str, tuple[Path, Path, dict[str, int]]] = {}
        cases = [
            ("base", False, GOLDEN_BASE, "poster_sheet=no (optional)"),
            ("poster", True, GOLDEN_POSTER, "poster_sheet=yes images=1"),
        ]
        for case_name, with_poster, expected, poster_marker in cases:
            out_dir = tmp_dir / case_name
            prepare_case(out_dir, local_targets, with_poster, poster_name)
            xlsx = out_dir / "regression.xlsx"

            build = run([sys.executable, str(BUILD_PACK), str(SPEC_PATH), "--out", str(out_dir), "--name", xlsx.name])
            if build.returncode != 0 or not xlsx.is_file():
                raise RuntimeError(
                    f"[{case_name}] build_pack.py failed (exit {build.returncode})\n"
                    f"--- build stdout ---\n{build.stdout}\n--- build stderr ---\n{build.stderr}"
                )

            verify = run([sys.executable, str(VERIFY_PACK), str(xlsx)])
            if verify.returncode != 0 or "VERIFY_PASS" not in verify.stdout or "PROBLEMS:" in verify.stdout:
                raise RuntimeError(
                    f"[{case_name}] verify_pack.py failed (exit {verify.returncode})\n"
                    f"--- verify stdout ---\n{verify.stdout}\n--- verify stderr ---\n{verify.stderr}"
                )

            metrics = parse_metrics(verify.stdout)
            check_metrics(metrics, expected)
            if poster_marker not in verify.stdout:
                raise RuntimeError(f"[{case_name}] expected verify marker missing: {poster_marker}")
            html_path = out_dir / "regression.html"
            if not html_path.is_file():
                raise RuntimeError(f"[{case_name}] interactive HTML not generated: {html_path}")
            html_text = html_path.read_text(encoding="utf-8")
            if "__BLUEPRINT__" in html_text or "<script src=" in html_text or "<link" in html_text:
                raise RuntimeError(f"[{case_name}] interactive HTML is not self-contained")
            results[case_name] = (out_dir, xlsx, metrics)
            print(f"[regression] {case_name}: {format_metrics(metrics)} + interactive HTML")

        # Zip packaging on the poster case (includes xlsx + poster PNG + local-link placeholders).
        poster_dir, _poster_xlsx, _metrics = results["poster"]
        zip_path = tmp_dir / "learnkit-regression.zip"
        pkg = run([
            sys.executable,
            str(PACKAGE_ZIP),
            str(poster_dir),
            "--out",
            str(zip_path),
            "--folder-name",
            "learnkit-regression",
        ])
        if pkg.returncode != 0 or "ZIP_PASS" not in pkg.stdout or not zip_path.is_file():
            raise RuntimeError(
                f"package_zip.py failed (exit {pkg.returncode})\n"
                f"--- stdout ---\n{pkg.stdout}\n--- stderr ---\n{pkg.stderr}"
            )
        with zipfile.ZipFile(zip_path) as zf:
            names = set(zf.namelist())
        required = {
            "learnkit-regression/regression.xlsx",
            f"learnkit-regression/{poster_name}",
        }
        missing = sorted(required - names)
        if missing:
            raise RuntimeError("zip missing expected entries: " + ", ".join(missing))
        print("[regression] zip: ZIP_PASS")

        # Negative case: removing a local-link target must make verify_pack.py fail.
        base_dir, base_xlsx, _base_metrics = results["base"]
        if not local_targets:
            raise RuntimeError("example spec has no local_links; cannot run the negative case")
        victim = base_dir / local_targets[0]
        victim.unlink()
        negative = run([sys.executable, str(VERIFY_PACK), str(base_xlsx)])
        if negative.returncode == 0 or ("local link target missing" not in negative.stdout and "PROBLEMS:" not in negative.stdout):
            raise RuntimeError(
                "negative case did not fail as expected\n"
                f"--- verify stdout ---\n{negative.stdout}\n--- stderr ---\n{negative.stderr}"
            )
        print("[regression] negative: missing local link correctly rejected")

        print("[ok] LEARNKIT_REGRESSION_PASS")
        return 0
    except Exception as exc:  # noqa: BLE001 - report a single clear failure line
        print(f"LEARNKIT_REGRESSION_FAILED: {exc}")
        return 1
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
