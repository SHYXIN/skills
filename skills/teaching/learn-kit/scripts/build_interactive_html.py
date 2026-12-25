#!/usr/bin/env python3
"""Build the interactive learning HTML from a classic learn-kit spec.

The classic 学习包配置.json is first converted to a Learning Blueprint via
blueprint/adapters/legacy_pack.py, then rendered by blueprint/build_html.py.
This is automatically called by scripts/build_pack.py unless --no-html.

Usage:
  python build_interactive_html.py 学习包配置.json --out <dir> [--name <主题>-交互学习.html]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPTS_DIR.parent
BLUEPRINT_DIR = SKILL_DIR / "blueprint"
if str(BLUEPRINT_DIR) not in sys.path:
    sys.path.insert(0, str(BLUEPRINT_DIR))

from adapters.legacy_pack import adapt  # noqa: E402
import build_html  # noqa: E402


def build_interactive_html(spec_path: str | Path, out_dir: str | Path, name: str | None = None) -> Path:
    spec_file = Path(spec_path).expanduser().resolve()
    spec = json.loads(spec_file.read_text(encoding="utf-8"))
    bp = adapt(spec)
    html = build_html.render_html(bp)
    target_dir = Path(out_dir).expanduser().resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    if name:
        out = target_dir / name
    else:
        xlsx_name = (
            (spec.get("outputs") or {}).get("xlsx")
            or spec.get("output_name")
            or "learning-pack.xlsx"
        )
        out = target_dir / (Path(str(xlsx_name)).stem + ".html")
    out.write_text(html, encoding="utf-8")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build interactive learning HTML from a classic learn-kit spec")
    ap.add_argument("spec", help="path to classic 学习包配置.json")
    ap.add_argument("--out", default=".", help="output directory")
    ap.add_argument("--name", default=None, help="output HTML filename")
    args = ap.parse_args(argv)
    out = build_interactive_html(args.spec, args.out, args.name)
    size = out.stat().st_size / 1024
    print(f"[ok] interactive HTML {out} ({size:.0f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
