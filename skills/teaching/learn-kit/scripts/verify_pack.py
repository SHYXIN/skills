#!/usr/bin/env python3
"""Verify a learn-kit workbook via OfficeCLI: structure, charts, links, validations, attachments."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

OFFICECLI = shutil.which("officecli") or "officecli"

CORE_SHEETS = [
    "00 开始", "01 学习路线", "02 诊断自测", "03 盲区地图", "04 公式速查",
    "05 实战练习", "06 图表实验室", "07 概念图解", "08 资源链接", "附件目录",
    "09 后测", "10 复盘", "11 仪表盘", "_答案",
]
ERROR_VALUES = {"#DIV/0!", "#N/A", "#VALUE!", "#NAME?", "#REF!", "#NUM!", "#SPILL!", "#CALC!"}


def _run(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([OFFICECLI, *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def _json(args: list[str]) -> dict:
    res = _run(args)
    if res.returncode != 0:
        raise RuntimeError(
            "officecli failed: officecli " + " ".join(args) +
            f"\n--- stdout ---\n{res.stdout}\n--- stderr ---\n{res.stderr}"
        )
    try:
        return json.loads(res.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"cannot parse officecli JSON output for {' '.join(args)}: {exc}\n{res.stdout[:1000]}")


def _walk(node, out):
    if not isinstance(node, dict):
        return
    if node.get("type") == "cell":
        out.append(node)
    for child in node.get("children") or []:
        _walk(child, out)


def _sheet_nodes(path: Path) -> list[dict]:
    root = _json(["get", str(path), "/", "--depth", "1", "--json"])
    results = root.get("data", {}).get("results", [])
    if not results:
        return []
    return results[0].get("children") or []


def _stats(path: Path) -> dict:
    res = _run(["view", str(path), "stats"])
    text = res.stdout or ""
    def num(label, default=0):
        m = re.search(rf"{re.escape(label)}:\s*(\d+)", text)
        return int(m.group(1)) if m else default
    return {
        "sheets": num("Sheets"),
        "formula_cells": num("Formula Cells"),
        "error_cells": num("Error Cells"),
    }


def _count_query(path: Path, selector: str) -> int:
    data = _json(["query", str(path), selector, "--json"]).get("data", {})
    results = data.get("results") or []
    matches = data.get("matches")
    try:
        return int(matches) if matches is not None else len(results)
    except (TypeError, ValueError):
        return len(results)


def _cell_coord(node_path: str):
    rel = node_path[1:] if node_path.startswith("/") else node_path
    if "/" not in rel:
        return None, None
    sheet, coord = rel.rsplit("/", 1)
    return sheet, coord


def inspect_workbook(path: Path, no_local_check: bool = False) -> dict:
    path = Path(path)
    problems: list[str] = []
    sheet_nodes = _sheet_nodes(path)
    sheet_names = []
    for node in sheet_nodes:
        name = node.get("preview") or (node.get("path") or "").lstrip("/")
        sheet_names.append(name)
    for name in CORE_SHEETS:
        if name not in sheet_names:
            problems.append(f"missing sheet: {name}")

    stats = _stats(path)
    formulas = stats["formula_cells"]

    charts = _count_query(path, "chart")
    validations = _count_query(path, "validation")

    links_data = _json(["query", str(path), "cell[link]", "--json"]).get("data", {})
    link_nodes = links_data.get("results") or []
    hyperlinks = len(link_nodes)
    internal_links = 0
    external_urls = []
    local_links = []
    for node in link_nodes:
        sheet, coord = _cell_coord(node.get("path") or "")
        fmt = node.get("format") or {}
        target = str(fmt.get("link") or "")
        if target.startswith("#"):
            internal_links += 1
        elif target.startswith(("http://", "https://")):
            if target not in external_urls:
                external_urls.append(target)
        elif target.startswith("mailto:"):
            continue
        elif target:
            local_links.append((sheet or "", coord or "", target))

    if "_答案" in sheet_names:
        ans = _json(["get", str(path), "/_答案", "--json"]).get("data", {}).get("results", [])
        if ans:
            fmt = ans[0].get("format") or {}
            hidden = bool(fmt.get("hidden")) or fmt.get("visibility") == "hidden"
            if not hidden:
                problems.append("_答案 sheet should be hidden")

    base = path.parent
    if not no_local_check:
        for sheet, coord, target in local_links:
            if not (base / target).exists():
                problems.append(f"local link target missing: {sheet}!{coord} -> {target}")

    attachment_total = attachment_offline = attachment_url_only = 0
    if "附件目录" in sheet_names:
        aws = _json(["get", str(path), "/附件目录", "--depth", "3", "--json"])
        sheet_result = (aws.get("data", {}).get("results") or [{}])[0]
        cells = []
        _walk(sheet_result, cells)
        by_coord = {}
        for node in cells:
            sh, coord = _cell_coord(node.get("path") or "")
            if sh == "附件目录" and coord:
                by_coord[coord] = node
        rows = sorted({int(m.group(2)) for coord in by_coord
                       if (m := re.fullmatch(r"([A-Z]+)(\d+)", coord))})
        for r in rows:
            if r < 5:
                continue
            c_node = by_coord.get(f"C{r}")
            if not c_node or not (c_node.get("text") or "").strip():
                continue
            attachment_total += 1
            e_node = by_coord.get(f"E{r}")
            f_node = by_coord.get(f"F{r}")
            e_link = str(((e_node or {}).get("format") or {}).get("link") or "")
            f_link = str(((f_node or {}).get("format") or {}).get("link") or "")
            local_ok = False
            if e_link and not e_link.startswith(("#", "http://", "https://")):
                fp = base / e_link
                local_ok = fp.is_file() and fp.stat().st_size > 0
                if not local_ok:
                    problems.append(f"attachment file missing/empty: 附件目录!E{r} -> {e_link}")
            if local_ok:
                attachment_offline += 1
            else:
                attachment_url_only += 1
                if not f_link.startswith(("http://", "https://")):
                    problems.append(f"attachment row {r} has neither a local file nor a source URL")

    poster_images = 0
    poster_present = "一页看懂" in sheet_names
    if poster_present:
        pics = _json(["query", str(path), "picture", "--json"]).get("data", {}).get("results") or []
        for node in pics:
            sh, _ = _cell_coord(node.get("path") or "")
            if sh == "一页看懂":
                poster_images += 1
        if poster_images == 0:
            problems.append("一页看懂 sheet has no embedded image")

    val = _run(["validate", str(path)])
    if val.returncode != 0 or "no errors" not in (val.stdout or "").lower():
        problems.append("officecli validate failed: " + ((val.stdout or "") + (val.stderr or "")).strip()[:500])

    return {
        "file": str(path),
        "sheets": sheet_names,
        "charts": charts,
        "hyperlinks": hyperlinks,
        "internal": internal_links,
        "external": len(external_urls),
        "local": len(local_links),
        "formulas": formulas,
        "validation_ranges": validations,
        "poster_sheet": poster_present,
        "poster_images": poster_images,
        "attachments": attachment_total,
        "local_offline": attachment_offline,
        "url_only": attachment_url_only,
        "local_links": local_links,
        "external_urls": external_urls,
        "problems": problems,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Verify a learn-kit xlsx via OfficeCLI")
    ap.add_argument("xlsx")
    ap.add_argument("--no-local-check", action="store_true", help="skip local relative link existence check")
    args = ap.parse_args(argv)
    path = Path(args.xlsx).expanduser().resolve()
    if not path.is_file():
        print(f"[error] not found: {path}")
        return 2
    try:
        m = inspect_workbook(path, no_local_check=args.no_local_check)
    except Exception as exc:  # noqa: BLE001
        print(f"VERIFY_FAILED: {exc}")
        return 1
    print(f"file: {m['file']}")
    print(f"sheets={len(m['sheets'])} charts={m['charts']} hyperlinks={m['hyperlinks']} "
          f"(internal={m['internal']}, external={m['external']}, local={m['local']}) "
          f"formulas={m['formulas']} validation_ranges={m['validation_ranges']}")
    if m["poster_sheet"]:
        print(f"poster_sheet=yes images={m['poster_images']}")
    else:
        print("poster_sheet=no (optional)")
    print(f"attachments={m['attachments']} (local_offline={m['local_offline']}, url_only={m['url_only']})")
    if m["local_links"]:
        print("local links:")
        for sheet, coord, target in sorted(set(m["local_links"])):
            exists = (path.parent / target).exists()
            print(f"  [{'ok' if exists else 'missing'}] {sheet}!{coord} -> {target}")
    if m["external_urls"]:
        print(f"external URLs ({len(m['external_urls'])}): verify separately with curl/web_fetch and record the date")
    if m["problems"]:
        print("PROBLEMS:")
        for p in m["problems"]:
            print("  -", p)
        return 1
    print("VERIFY_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
