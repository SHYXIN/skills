#!/usr/bin/env python3
"""Smoke test for Excel prerequisites (openpyxl / pandas / xlsxwriter / markitdown / pillow).

Creates a tiny workbook with a formula, data validation and a chart, reloads it,
then prints EXCEL_SMOKE_PASS. No Excel/LibreOffice needed.
"""
from __future__ import annotations

import importlib.util
import tempfile
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.worksheet.datavalidation import DataValidation


def check_imports():
    ok = True
    for name in ("openpyxl", "pandas", "xlsxwriter", "markitdown", "PIL"):
        found = importlib.util.find_spec(name) is not None
        print(f"[{'ok' if found else 'missing'}] import {name}")
        ok = ok and found
    return ok


def main() -> int:
    if not check_imports():
        print("[error] EXCEL_SMOKE_FAIL: missing Python packages")
        return 1
    tmp = Path(tempfile.mkdtemp(prefix="excel-smoke-"))
    path = tmp / "smoke.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Smoke"
    ws["A1"] = "Item"
    ws["B1"] = "Value"
    for i, (name, value) in enumerate([("A", 10), ("B", 25), ("C", 15)], start=2):
        ws.cell(i, 1, name)
        ws.cell(i, 2, value)
    ws["A5"] = "Total"
    ws["B5"] = "=SUM(B2:B4)"
    dv = DataValidation(type="list", formula1='"yes,no"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("C2:C4")
    chart = BarChart()
    chart.title = "Smoke chart"
    chart.add_data(Reference(ws, min_col=2, min_row=1, max_row=4), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=4))
    ws.add_chart(chart, "D2")
    wb.save(path)

    wb2 = load_workbook(path, data_only=False)
    ws2 = wb2["Smoke"]
    ok = (
        ws2["B5"].value == "=SUM(B2:B4)"
        and len(ws2._charts) == 1
        and len(ws2.data_validations.dataValidation) == 1
        and ws2["B2"].value == 10
    )
    wb2.close()
    try:
        path.unlink()
        tmp.rmdir()
    except OSError:
        pass
    if not ok:
        print("[error] EXCEL_SMOKE_FAIL: reload check failed")
        return 1
    print("[ok] EXCEL_SMOKE_PASS (openpyxl formula + validation + chart)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
