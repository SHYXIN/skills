#!/usr/bin/env python3
"""Small openpyxl-compatible writing layer backed by the OfficeCLI binary (xlsx only).

The learn-kit builder and sheet functions use a subset of the openpyxl API
(Workbook/Worksheet/Cell/style objects, DataValidation, CellIsRule, charts,
Hyperlink, Image).  This module implements just that subset, records the
operations and emits them to `officecli batch` when Workbook.save() is called.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

OFFICECLI = shutil.which("officecli") or "officecli"
CHART_COLORS = ["1F6B56", "C97B2D", "4E7C8A", "8C6B9E", "B23A2B", "6B8E23"]


# ---------- style/value objects ----------
class Side:
    def __init__(self, style=None, color=None, **kw):
        self.style = style
        self.color = color


class Border:
    def __init__(self, left=None, right=None, top=None, bottom=None, **kw):
        self.left = left
        self.right = right
        self.top = top
        self.bottom = bottom


class PatternFill:
    def __init__(self, patternType=None, fgColor=None, bgColor=None, **kw):
        self.patternType = patternType
        self.fgColor = fgColor
        self.bgColor = bgColor


class Font:
    def __init__(self, name=None, size=None, bold=False, color=None, italic=False,
                 underline=None, **kw):
        self.name = name
        self.size = size
        self.bold = bold
        self.color = color
        self.italic = italic
        self.underline = underline


class Alignment:
    def __init__(self, horizontal=None, vertical=None, wrap_text=False, **kw):
        self.horizontal = horizontal
        self.vertical = vertical
        self.wrap_text = wrap_text


class Hyperlink:
    def __init__(self, ref=None, location=None, display=None, url=None, target=None, **kw):
        self.ref = ref
        self.location = location
        self.display = display
        self.url = url
        self.target = target


class CellIsRule:
    def __init__(self, operator=None, formula=None, fill=None, font=None, **kw):
        self.operator = operator
        self.formula = list(formula or [])
        self.fill = fill
        self.font = font


class DataValidation:
    def __init__(self, type=None, formula1=None, allow_blank=True, **kw):
        self.type = type
        self.formula1 = formula1
        self.formula2 = kw.get("formula2")
        self.allow_blank = allow_blank
        self.showErrorMessage = True
        self.showInputMessage = False
        self.error = None
        self.errorTitle = None
        self.prompt = None
        self.promptTitle = None
        self.ranges = []

    def add(self, rng):
        self.ranges.append(str(rng))


class DataLabelList:
    def __init__(self, **kw):
        self.showPercent = False
        self.showVal = False
        self.showCatName = False
        self.showSerName = False
        for k, v in kw.items():
            setattr(self, k, v)


class Legend:
    def __init__(self, position="r", **kw):
        self.position = position


class Scaling:
    def __init__(self):
        self.min = None
        self.max = None


class Axis:
    def __init__(self):
        self.title = None
        self.scaling = Scaling()
        self.numFmt = None


class Reference:
    def __init__(self, ws, min_col=1, min_row=1, max_col=None, max_row=None, **kw):
        self.ws = ws
        self.min_col = int(min_col)
        self.min_row = int(min_row)
        self.max_col = int(max_col) if max_col is not None else self.min_col
        self.max_row = int(max_row) if max_row is not None else self.min_row


class _GraphProps:
    def __init__(self):
        self.solidFill = None
        self.line = type("_Line", (), {"solidFill": None, "width": None})()


class _SeriesStub:
    def __init__(self):
        self.graphicalProperties = _GraphProps()


class Series(_SeriesStub):
    def __init__(self, yvalues=None, xvalues=None, title_from_data=False, **kw):
        super().__init__()
        self.yvalues = yvalues
        self.xvalues = xvalues
        self.title_from_data = title_from_data


class _ChartBase:
    _kind = None

    def __init__(self):
        self.title = None
        self.style = None
        self.legend = Legend()
        self.dataLabels = None
        self.x_axis = Axis()
        self.y_axis = Axis()
        self.height = 7.5
        self.width = 15
        self.series = []
        self._data_ref = None
        self._cats_ref = None
        self.anchor = None
        self._ws = None

    def add_data(self, ref, titles_from_data=True):
        self._data_ref = ref
        ncols = (ref.max_col or ref.min_col) - ref.min_col + 1
        self.series = [_SeriesStub() for _ in range(max(1, ncols))]

    def set_categories(self, ref):
        self._cats_ref = ref


class BarChart(_ChartBase):
    _kind = "bar"

    def __init__(self):
        super().__init__()
        self.type = "col"


class LineChart(_ChartBase):
    _kind = "line"


class PieChart(_ChartBase):
    _kind = "pie"


class DoughnutChart(_ChartBase):
    _kind = "doughnut"


class RadarChart(_ChartBase):
    _kind = "radar"

    def __init__(self):
        super().__init__()
        self.type = "standard"


class ScatterChart(_ChartBase):
    _kind = "scatter"


class XLImage:
    """Poster image: dimensions come from Pillow if present, else a tiny PNG parser."""

    def __init__(self, path, **kw):
        self.path = Path(path)
        self.width, self.height = _image_size(self.path)
        self.anchor = "B4"


def _image_size(path: Path):
    try:
        from PIL import Image as _PILImage
        with _PILImage.open(path) as im:
            return im.size
    except Exception:
        pass
    try:
        data = path.read_bytes()[:24]
        if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
            w, h = struct.unpack(">II", data[16:24])
            if w > 0 and h > 0:
                return w, h
    except Exception:
        pass
    return (1, 1)


# ---------- worksheet / cell ----------
def _col_letter(n: int) -> str:
    s = ""
    while n:
        n, rem = divmod(n - 1, 26)
        s = chr(65 + rem) + s
    return s


def _cell_props(cell: "Cell") -> dict:
    props = {}
    v = cell.value
    if v is not None:
        if isinstance(v, bool):
            props["value"] = "TRUE" if v else "FALSE"
            props["type"] = "string"
        elif isinstance(v, (int, float)):
            if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                props["value"] = str(v)
                props["type"] = "string"
            else:
                props["value"] = f"{v:g}" if isinstance(v, float) else str(v)
                props["type"] = "number"
        elif isinstance(v, str):
            if v.startswith("=") and cell.data_type != "s":
                props["value"] = v
            else:
                props["value"] = v
                props["type"] = "string"
        else:
            props["value"] = str(v)
            props["type"] = "string"

    if cell.fill is not None and getattr(cell.fill, "fgColor", None):
        props["fill"] = str(cell.fill.fgColor)
    if cell.font is not None:
        f = cell.font
        if getattr(f, "name", None):
            props["font.name"] = str(f.name)
        if getattr(f, "size", None) is not None:
            sz = f.size
            props["font.size"] = f"{sz}pt" if isinstance(sz, (int, float)) else str(sz)
        if getattr(f, "bold", False):
            props["font.bold"] = "true"
        if getattr(f, "italic", False):
            props["font.italic"] = "true"
        if getattr(f, "color", None):
            props["font.color"] = str(f.color)
        if getattr(f, "underline", None):
            props["underline"] = str(f.underline) if isinstance(f.underline, str) else "single"
    if cell.alignment is not None:
        a = cell.alignment
        if getattr(a, "horizontal", None):
            props["alignment.horizontal"] = str(a.horizontal)
        if getattr(a, "vertical", None):
            props["alignment.vertical"] = str(a.vertical)
        if getattr(a, "wrap_text", False):
            props["alignment.wrapText"] = "true"
    if cell.border is not None:
        b = cell.border
        sides = [(b.left, "left"), (b.right, "right"), (b.top, "top"), (b.bottom, "bottom")]
        present = [(s, name) for s, name in sides if s is not None and getattr(s, "style", None)]
        if present:
            first_style = present[0][0].style
            first_color = getattr(present[0][0], "color", None)
            uniform = all(
                getattr(s, "style", None) == first_style and getattr(s, "color", None) == first_color
                for s, _ in present
            ) and len(present) == 4
            if uniform:
                props["border"] = str(first_style)
                if first_color:
                    props["border.color"] = str(first_color)
            else:
                for s, name in present:
                    props[f"border.{name}"] = str(s.style)
                    color = getattr(s, "color", None)
                    if color:
                        props[f"border.{name}.color"] = str(color)
    if cell.number_format is not None:
        props["numberformat"] = str(cell.number_format)
    h = cell.hyperlink
    if h is not None:
        if isinstance(h, Hyperlink):
            if h.location:
                loc = str(h.location)
                props["link"] = loc if loc.startswith("#") else "#" + loc
            elif h.url:
                props["link"] = str(h.url)
            elif h.target:
                props["link"] = str(h.target)
        else:
            props["link"] = str(h)
    return props


class Cell:
    def __init__(self, ws: "Worksheet", row: int, column: int):
        self.ws = ws
        self.row = int(row)
        self.column = int(column)
        self.value = None
        self.data_type = None
        self.fill = None
        self.font = None
        self.alignment = None
        self.border = None
        self.number_format = None
        self.hyperlink = None

    @property
    def coordinate(self) -> str:
        return f"{_col_letter(self.column)}{self.row}"


class _Dim:
    def __init__(self):
        self.width = None
        self.height = None


class _DimDict(dict):
    def __init__(self, kind):
        super().__init__()
        self.kind = kind

    def __missing__(self, key):
        v = _Dim()
        self[key] = v
        return v


class _SheetView:
    def __init__(self):
        self.showGridLines = True


class _SheetProperties:
    def __init__(self):
        self.tabColor = None


class _CondFormatting:
    def __init__(self, ws):
        self.ws = ws
        self.rules = []

    def add(self, rng, rule):
        self.rules.append((str(rng), rule))


class Worksheet:
    def __init__(self, workbook: "Workbook", title="Sheet"):
        self.workbook = workbook
        self.title = title
        self.cells = {}
        self.merges = []
        self.charts = []
        self.images = []
        self.validations = []
        self.conditional_formatting = _CondFormatting(self)
        self.column_dimensions = _DimDict("col")
        self.row_dimensions = _DimDict("row")
        self.sheet_view = _SheetView()
        self.sheet_properties = _SheetProperties()
        self.freeze_panes = None
        self.sheet_state = "visible"

    def cell(self, row=None, column=None, value=None):
        row = int(row if row is not None else 1)
        column = int(column if column is not None else 1)
        key = (row, column)
        c = self.cells.get(key)
        if c is None:
            c = Cell(self, row, column)
            self.cells[key] = c
        if value is not None:
            c.value = value
        return c

    def merge_cells(self, start_row=None, start_column=None, end_row=None, end_column=None, **kw):
        if start_row is not None:
            self.merges.append((int(start_row), int(start_column), int(end_row), int(end_column)))
        elif kw.get("start_row") is not None:
            self.merges.append((int(kw["start_row"]), int(kw["start_column"]),
                                int(kw["end_row"]), int(kw["end_column"])))

    def add_chart(self, chart, anchor=None):
        chart.anchor = anchor
        chart._ws = self
        self.charts.append(chart)

    def add_image(self, image, anchor=None):
        image.anchor = anchor
        self.images.append(image)

    def add_data_validation(self, dv):
        self.validations.append(dv)

    def add_table(self, table):
        # Optional table styling is not required for the learning-pack layout.
        return None


class Workbook:
    def __init__(self):
        self.sheets = []
        self._active = 0
        self.sheets.append(Worksheet(self, "Sheet"))

    @property
    def active(self):
        return self.sheets[self._active]

    @active.setter
    def active(self, idx):
        self._active = int(idx)

    def create_sheet(self, title=None):
        ws = Worksheet(self, title or f"Sheet{len(self.sheets) + 1}")
        self.sheets.append(ws)
        return ws

    def save(self, out_path):
        _write_workbook(self, Path(out_path))
        return out_path


# ---------- chart/sheet operation emission ----------
def _range_ref(ref: Reference) -> str:
    sheet = ref.ws.title
    c1 = _col_letter(ref.min_col)
    c2 = _col_letter(ref.max_col or ref.min_col)
    return f"'{sheet}'!{c1}{ref.min_row}:{c2}{ref.max_row}"


def _chart_props(chart: _ChartBase) -> dict:
    kind = chart._kind or "column"
    if kind == "bar":
        kind = "bar" if str(getattr(chart, "type", "col")).lower() == "bar" else "column"
    props = {"chartType": kind}
    data_ref = chart._data_ref
    cats_ref = chart._cats_ref
    if kind == "scatter" and chart.series:
        s = chart.series[0]
        data_ref = getattr(s, "yvalues", None) or data_ref
        cats_ref = getattr(s, "xvalues", None) or cats_ref
    if data_ref is not None:
        props["dataRange"] = _range_ref(data_ref)
    if cats_ref is not None:
        props["categories"] = _range_ref(cats_ref)
    if chart.title:
        props["title"] = str(chart.title)
    if getattr(chart.x_axis, "title", None):
        props["cattitle"] = str(chart.x_axis.title)
    if getattr(chart.y_axis, "title", None):
        props["axistitle"] = str(chart.y_axis.title)
    if getattr(chart.y_axis, "numFmt", None):
        props["axisnumfmt"] = str(chart.y_axis.numFmt)
    if getattr(chart.y_axis.scaling, "min", None) is not None:
        props["axismin"] = str(chart.y_axis.scaling.min)
    if getattr(chart.y_axis.scaling, "max", None) is not None:
        props["axismax"] = str(chart.y_axis.scaling.max)
    if chart.style is not None:
        props["style"] = str(chart.style)
    if chart.legend is None:
        props["legend"] = "none"
    else:
        pos = str(getattr(chart.legend, "position", "r")).lower()
        props["legend"] = {
            "r": "right", "l": "left", "t": "top", "b": "bottom", "tr": "topRight",
            "right": "right", "left": "left", "top": "top", "bottom": "bottom",
        }.get(pos, "right")
    if chart.dataLabels is not None and getattr(chart.dataLabels, "showPercent", False):
        props["dataLabels"] = "percent"
    props["colors"] = ",".join(CHART_COLORS)
    if chart.anchor:
        props["anchor"] = str(chart.anchor)
    return props


def _validation_props(dv: DataValidation) -> dict:
    ref = ",".join(dv.ranges) if dv.ranges else ""
    props = {"type": dv.type or "list", "ref": ref}
    f1 = dv.formula1
    if f1 is not None:
        s = str(f1)
        if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
            s = s[1:-1]
        props["formula1"] = s
    if dv.formula2 is not None:
        props["formula2"] = str(dv.formula2)
    props["allowBlank"] = "true" if dv.allow_blank else "false"
    if dv.showErrorMessage:
        props["errorTitle"] = dv.errorTitle or "输入无效"
        props["error"] = dv.error or "请从下拉列表中选择"
    if dv.prompt:
        props["promptTitle"] = dv.promptTitle or "提示"
        props["prompt"] = dv.prompt
        props["showInput"] = "true"
    props["showError"] = "true"
    return props


def _cf_ops(sheet_title: str, rng: str, rule: CellIsRule) -> list[dict]:
    op = lambda props: {"command": "add", "parent": f"/{sheet_title}",
                        "type": "conditionalformatting", "props": props}
    fill_color = None
    if rule.fill is not None:
        fill_color = getattr(rule.fill, "fgColor", None)
    if rule.operator == "equal" and rule.formula:
        raw = str(rule.formula[0]).strip()
        if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
            raw = raw[1:-1]
        props = {"type": "containsText", "ref": rng, "text": raw}
        if fill_color:
            props["fill"] = str(fill_color)
        return [op(props)]
    props = {"type": "cellIs", "ref": rng, "operator": rule.operator or "equal"}
    if rule.formula:
        props["value"] = str(rule.formula[0])
    if fill_color:
        props["fill"] = str(fill_color)
    return [op(props)]


def _run_oc(args: list[str], check=True):
    res = subprocess.run([OFFICECLI, *args], capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    if check and res.returncode != 0:
        raise RuntimeError(
            "officecli failed: officecli " + " ".join(str(a) for a in args) +
            f"\n--- stdout ---\n{res.stdout}\n--- stderr ---\n{res.stderr}"
        )
    return res


def _batch(path: Path, ops: list[dict], chunk_size=600):
    if not ops:
        return
    for start in range(0, len(ops), chunk_size):
        chunk = ops[start:start + chunk_size]
        fd, tmp_name = tempfile.mkstemp(prefix="learnkit_batch_", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(chunk, f, ensure_ascii=False)
            _run_oc(["batch", str(path), "--input", tmp_name, "--json"])
        finally:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass


def _sheet_ops(ws: Worksheet) -> list[dict]:
    title = ws.title
    ops = []
    sheet_props = {}
    if ws.sheet_view.showGridLines is False:
        sheet_props["gridlines"] = "false"
    if ws.sheet_properties.tabColor:
        sheet_props["tabColor"] = str(ws.sheet_properties.tabColor)
    if ws.freeze_panes:
        sheet_props["freeze"] = str(ws.freeze_panes)
    if ws.sheet_state == "hidden":
        sheet_props["hidden"] = "true"
    if sheet_props:
        ops.append({"command": "set", "path": f"/{title}", "props": sheet_props})
    for col, dim in sorted(ws.column_dimensions.items()):
        if dim.width is not None:
            ops.append({"command": "set", "path": f"/{title}/col[{col}]",
                        "props": {"width": str(dim.width)}})
    for r, dim in sorted(ws.row_dimensions.items()):
        if dim.height is not None:
            h = dim.height
            hs = f"{h:g}" if isinstance(h, float) else str(h)
            ops.append({"command": "set", "path": f"/{title}/row[{r}]",
                        "props": {"height": hs}})
    merges = {}
    covered = set()
    for r1, c1, r2, c2 in ws.merges:
        rng = f"{_col_letter(c1)}{r1}:{_col_letter(c2)}{r2}"
        merges[(r1, c1)] = rng
        for rr in range(r1, r2 + 1):
            for cc in range(c1, c2 + 1):
                if (rr, cc) != (r1, c1):
                    covered.add((rr, cc))
    for (r, c), cell in sorted(ws.cells.items()):
        if (r, c) in covered:
            continue
        props = _cell_props(cell)
        if (r, c) in merges:
            props["merge"] = merges[(r, c)]
        if props:
            ops.append({"command": "set", "path": f"/{title}/{cell.coordinate}",
                        "props": props})
    for dv in ws.validations:
        if dv.ranges:
            ops.append({"command": "add", "parent": f"/{title}", "type": "validation",
                        "props": _validation_props(dv)})
    for rng, rule in ws.conditional_formatting.rules:
        ops.extend(_cf_ops(title, rng, rule))
    return ops


def _write_workbook(wb: Workbook, out_path: Path):
    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    _run_oc(["close", str(out_path)], check=False)
    try:
        if out_path.exists():
            out_path.unlink()
    except OSError:
        pass
    _run_oc(["create", str(out_path)])

    sheets = wb.sheets
    # Rename the default sheet to the first sheet and add the rest in order.
    sheet_ops = [{"command": "set", "path": "/Sheet1",
                  "props": {"name": sheets[0].title}}]
    for ws in sheets[1:]:
        sheet_ops.append({"command": "add", "parent": "/", "type": "sheet",
                          "props": {"name": ws.title}})
    _batch(out_path, sheet_ops)

    for ws in sheets:
        _batch(out_path, _sheet_ops(ws))

    chart_ops = []
    for ws in sheets:
        for chart in ws.charts:
            chart_ops.append({"command": "add", "parent": f"/{ws.title}", "type": "chart",
                              "props": _chart_props(chart)})
    _batch(out_path, chart_ops)

    image_ops = []
    for ws in sheets:
        for img in ws.images:
            props = {"src": str(img.path)}
            if img.anchor:
                props["anchor"] = str(img.anchor)
            image_ops.append({"command": "add", "parent": f"/{ws.title}",
                              "type": "picture", "props": props})
    _batch(out_path, image_ops)
    _run_oc(["close", str(out_path)])
