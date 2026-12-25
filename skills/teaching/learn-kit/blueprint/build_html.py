#!/usr/bin/env python3
"""Build a single-file interactive HTML learning homepage from a Learning Blueprint."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
DEFAULT_OUT = ROOT / "dist"


def render_html(bp: dict) -> str:
    template = (WEB / "template.html").read_text(encoding="utf-8")
    css = (WEB / "style.css").read_text(encoding="utf-8")
    engine = (WEB / "engine_core.js").read_text(encoding="utf-8")
    app = (WEB / "app.js").read_text(encoding="utf-8")
    data = json.dumps(bp, ensure_ascii=False).replace("</", "<\\/")
    html = template.replace("__CSS__", css)
    html = html.replace("__BLUEPRINT__", data)
    html = html.replace("__ENGINE__", engine)
    html = html.replace("__APP__", app)
    return html


def build_one(path: Path, out_dir: Path) -> Path:
    bp = json.loads(path.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{bp['id']}.html"
    out.write_text(render_html(bp), encoding="utf-8")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build learn-kit-blueprint single-file HTML learning homepage")
    ap.add_argument("blueprint", nargs="?", help="blueprint JSON path")
    ap.add_argument("--all", action="store_true", help="build every blueprint in blueprints/")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="output directory")
    args = ap.parse_args(argv)
    out_dir = Path(args.out).resolve()
    files: list[Path]
    if args.all:
        files = sorted((ROOT / "blueprints").glob("*.json"))
    elif args.blueprint:
        files = [Path(args.blueprint).resolve()]
    else:
        ap.error("provide a blueprint path or --all")
    if not files:
        print("no blueprints found")
        return 1
    for path in files:
        out = build_one(path, out_dir)
        print(f"[ok] {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
