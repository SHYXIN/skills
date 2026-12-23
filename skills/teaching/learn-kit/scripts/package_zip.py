#!/usr/bin/env python3
"""Package a finished learn-kit output folder into a shareable zip (optional final step).

Includes xlsx, mindmap HTML, poster PNG, attachments, README, spec, plan, etc.
Excludes temp lock files (~$*.xlsx), __pycache__, previous zip files and .bak files.

Usage:
  python package_zip.py <pack_dir> [--out <zip_path>] [--folder-name <top-level folder name>]
Default output: <pack_dir.parent>/<folder-name or pack_dir.name>.zip
"""
from __future__ import annotations

import argparse
import zipfile
from pathlib import Path


def should_skip(rel: Path) -> bool:
    name = rel.name
    if any(p == "__pycache__" for p in rel.parts):
        return True
    if name.startswith("~$") or name in ("Thumbs.db", ".DS_Store"):
        return True
    if rel.suffix.lower() == ".zip":
        return True
    if ".bak" in name:
        return True
    return False


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Zip a learn-kit output folder for sharing")
    ap.add_argument("pack_dir", help="learn-kit output folder")
    ap.add_argument("--out", help="zip file path (default: sibling of pack_dir)")
    ap.add_argument("--folder-name", help="top-level folder name inside the zip (default: pack_dir name)")
    args = ap.parse_args(argv)
    src = Path(args.pack_dir).expanduser().resolve()
    if not src.is_dir():
        print(f"[error] not a directory: {src}")
        return 2
    folder = args.folder_name or src.name
    out = Path(args.out).expanduser().resolve() if args.out else src.parent / f"{folder}.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    files = []
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(src)
        if should_skip(rel):
            print(f"[skip] {rel.as_posix()}")
            continue
        files.append((p, rel))
    if not files:
        print("[error] nothing to zip")
        return 1
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p, rel in files:
            arc = (Path(folder) / rel).as_posix()
            zf.write(p, arc)
    # verify archive
    with zipfile.ZipFile(out) as zf:
        bad = zf.testzip()
        names = zf.namelist()
    if bad:
        print(f"[error] zip integrity check failed at {bad}")
        return 1
    size_kb = out.stat().st_size / 1024
    names = [n for n in names if not n.endswith("/")]
    print(f"[ok] zipped {len(files)} files -> {out} ({size_kb:.1f} KB)")
    print(f"[ok] top-level folder in zip: {folder}/")
    print("ZIP_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
