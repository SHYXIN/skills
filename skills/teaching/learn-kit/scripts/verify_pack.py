#!/usr/bin/env python3
"""Verify a learn-kit workbook: structure, charts, hyperlinks, validations, local links."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from openpyxl import load_workbook

CORE_SHEETS = [
    "00 开始", "01 学习路线", "02 诊断自测", "03 盲区地图", "04 公式速查",
    "05 实战练习", "06 图表实验室", "07 概念图解", "08 资源链接", "附件目录",
    "09 后测", "10 复盘", "11 仪表盘", "_答案",
]
ERROR_VALUES = {"#DIV/0!", "#N/A", "#VALUE!", "#NAME?", "#REF!", "#NUM!", "#SPILL!", "#CALC!"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Verify a learn-kit xlsx")
    ap.add_argument("xlsx")
    ap.add_argument("--no-local-check", action="store_true", help="skip local relative link existence check")
    args = ap.parse_args(argv)
    path = Path(args.xlsx).expanduser().resolve()
    if not path.is_file():
        print(f"[error] not found: {path}")
        return 2
    wb = load_workbook(path, data_only=False)
    problems = []
    for name in CORE_SHEETS:
        if name not in wb.sheetnames:
            problems.append(f"missing sheet: {name}")
    charts = sum(len(ws._charts) for ws in wb.worksheets)
    hyperlinks = 0
    formulas = 0
    validations = 0
    internal_links = 0
    external_urls = []
    local_links = []
    for ws in wb.worksheets:
        validations += len(ws.data_validations.dataValidation)
        for row in ws.iter_rows():
            for c in row:
                if c.data_type == "f":
                    formulas += 1
                if c.hyperlink is not None:
                    hyperlinks += 1
                    target = c.hyperlink.target or ""
                    location = c.hyperlink.location or ""
                    if location or target.startswith("#"):
                        internal_links += 1
                    elif target.startswith(("http://", "https://")):
                        if target not in external_urls:
                            external_urls.append(target)
                    elif target and not target.startswith("mailto:"):
                        local_links.append((ws.title, c.coordinate, target))
    if "_答案" in wb.sheetnames and wb["_答案"].sheet_state != "hidden":
        problems.append("_答案 sheet should be hidden")
    base = path.parent
    if not args.no_local_check:
        for sheet, coord, target in local_links:
            if not (base / target).exists():
                problems.append(f"local link target missing: {sheet}!{coord} -> {target}")
    attachment_total = attachment_offline = attachment_url_only = 0
    if "附件目录" in wb.sheetnames:
        aws = wb["附件目录"]
        for r in range(5, aws.max_row + 1):
            if not aws.cell(r, 3).value:
                continue
            attachment_total += 1
            e = aws.cell(r, 5)
            f = aws.cell(r, 6)
            file_target = (e.hyperlink.target or "") if e.hyperlink is not None else ""
            url_target = (f.hyperlink.target or "") if f.hyperlink is not None else ""
            local_ok = False
            if file_target and not file_target.startswith(("#", "http://", "https://")):
                fp = base / file_target
                local_ok = fp.is_file() and fp.stat().st_size > 0
                if not local_ok:
                    problems.append(f"attachment file missing/empty: {aws.title}!E{r} -> {file_target}")
            if local_ok:
                attachment_offline += 1
            else:
                attachment_url_only += 1
                if not url_target.startswith(("http://", "https://")):
                    problems.append(f"attachment row {r} has neither a local file nor a source URL")
    print(f"file: {path}")
    print(f"sheets={len(wb.sheetnames)} charts={charts} hyperlinks={hyperlinks} "
          f"(internal={internal_links}, external={len(external_urls)}, local={len(local_links)}) "
          f"formulas={formulas} validation_ranges={validations}")
    if "一页看懂" in wb.sheetnames:
        imgs = len(wb["一页看懂"]._images)
        print(f"poster_sheet=yes images={imgs}")
        if imgs == 0:
            problems.append("一页看懂 sheet has no embedded image")
    else:
        print("poster_sheet=no (optional)")
    print(f"attachments={attachment_total} (local_offline={attachment_offline}, url_only={attachment_url_only})")
    if local_links:
        print("local links:")
        for sheet, coord, target in sorted(set(local_links)):
            exists = (path.parent / target).exists()
            print(f"  [{'ok' if exists else 'missing'}] {sheet}!{coord} -> {target}")
    if external_urls:
        print(f"external URLs ({len(external_urls)}): verify separately with curl/web_fetch and record the date")
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  -", p)
        wb.close()
        return 1
    print("VERIFY_PASS")
    wb.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
