#!/usr/bin/env python3
"""Regression baseline for learn-kit: build the example spec, verify it, assert golden metrics.

Uses only the bundled example spec and local placeholder files; no network, no WPS/Excel COM.
Run after changing build_pack.py or verify_pack.py. Prints LEARNKIT_REGRESSION_PASS on success.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
SPEC_PATH = SKILL_DIR / "examples" / "excel-pack.json"
BUILD_PACK = SCRIPT_DIR / "build_pack.py"
VERIFY_PACK = SCRIPT_DIR / "verify_pack.py"

GOLDEN = {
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


def main() -> int:
    if not SPEC_PATH.is_file():
        print(f"LEARNKIT_REGRESSION_FAILED: example spec not found: {SPEC_PATH}")
        return 2
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))

    tmp_dir = Path(tempfile.mkdtemp(prefix="learnkit-regression-"))
    # Build into tmp_dir; the example spec expects these local links next to the workbook.
    local_targets = []
    for item in spec.get("local_links") or []:
        if isinstance(item, (list, tuple)) and len(item) >= 2 and item[1]:
            local_targets.append(str(item[1]))
    for target in local_targets:
        p = tmp_dir / target
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("<!-- learn-kit regression placeholder -->\n", encoding="utf-8")

    name = "regression.xlsx"
    xlsx = tmp_dir / name
    try:
        build = run([sys.executable, str(BUILD_PACK), str(SPEC_PATH), "--out", str(tmp_dir), "--name", name, "--verify"])
        if build.returncode != 0:
            print("LEARNKIT_REGRESSION_FAILED: build_pack.py failed")
            print("--- build stdout ---")
            print(build.stdout)
            print("--- build stderr ---")
            print(build.stderr)
            return 1
        if not xlsx.is_file():
            print(f"LEARNKIT_REGRESSION_FAILED: workbook not created: {xlsx}")
            return 1

        verify = run([sys.executable, str(VERIFY_PACK), str(xlsx)])
        if verify.returncode != 0 or "VERIFY_PASS" not in verify.stdout:
            print("LEARNKIT_REGRESSION_FAILED: verify_pack.py failed")
            print("--- verify stdout ---")
            print(verify.stdout)
            print("--- verify stderr ---")
            print(verify.stderr)
            return 1

        if "PROBLEMS:" in verify.stdout:
            print("LEARNKIT_REGRESSION_FAILED: verify_pack.py reported problems")
            print(verify.stdout)
            return 1

        metrics = parse_metrics(verify.stdout)
        mismatches = []
        for key, expected in GOLDEN.items():
            actual = metrics.get(key)
            if actual != expected:
                mismatches.append(f"{key}: expected {expected}, got {actual}")
        if "poster_sheet=no (optional)" not in verify.stdout:
            mismatches.append("poster_sheet=no (optional) not reported")
        if mismatches:
            print("LEARNKIT_REGRESSION_FAILED: golden metric mismatch")
            for m in mismatches:
                print("  -", m)
            print("--- verify stdout ---")
            print(verify.stdout)
            return 1

        print(
            "[regression] sheets={sheets} charts={charts} formulas={formulas} hyperlinks={hyperlinks} "
            "(internal={internal}, external={external}, local={local}) "
            "validation_ranges={validation_ranges} attachments={attachments}".format(**metrics)
        )
        print("[ok] LEARNKIT_REGRESSION_PASS")
        return 0
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
