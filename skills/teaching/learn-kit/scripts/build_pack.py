#!/usr/bin/env python3
"""Build a learn-kit workbook (xlsx) from a JSON pack spec.

The layout is shared by every learn-kit pack:
  00 开始 / 01 学习路线 / 02 诊断自测 / 03 盲区地图 / 04 公式速查
  05 实战练习 / 06 图表实验室 / 07 概念图解 / 08 资源链接 / 附件目录
  09 后测 / 10 复盘 / 11 仪表盘 / _答案(hidden)
  optional: 一页看懂 (when poster file exists)

Requires: openpyxl (pip install openpyxl).
Usage:
  python build_pack.py 学习包配置.json --out <dir> [--name <主题>-学习包.xlsx]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.chart import (
    BarChart, DoughnutChart, LineChart, PieChart, RadarChart, Reference,
    ScatterChart, Series,
)
from openpyxl.chart.label import DataLabelList
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.hyperlink import Hyperlink

try:
    from openpyxl.drawing.image import Image as XLImage
except Exception:  # Pillow missing: poster sheet is optional and will be skipped
    XLImage = None

# ---------- palette / fonts ----------
INK = "1F3D34"
INK_SOFT = "5B6B64"
PAPER = "FBF9F4"
WHITE = "FFFFFF"
GREEN = "E4F0E9"
GREEN_MID = "CBE3D7"
BLUE = "DCE8F0"
AMBER = "F6E4C8"
AMBER_DEEP = "C97B2D"
RED = "F5D9D4"
RED_DEEP = "B23A2B"
GRAY = "ECEAE3"
GRAY_MID = "D9D5CA"
LINE = "D7D1C4"
INPUT = "FFF3C4"
ROW_ALT = "F7F4EC"

FONT_NAME = "Microsoft YaHei"
THIN = Side(style="thin", color=LINE)
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
LEFT_TOP = Alignment(horizontal="left", vertical="top", wrap_text=True)


def fill(color: str) -> PatternFill:
    return PatternFill("solid", fgColor=color)


def font(size=10, bold=False, color=INK, italic=False, underline=None) -> Font:
    return Font(name=FONT_NAME, size=size, bold=bold, color=color, italic=italic,
                underline=underline)


def disp_len(value) -> int:
    s = str(value or "")
    return sum(2 if ord(ch) > 127 else 1 for ch in s)


def fit_height(cells, line=14.5, pad=8.0, min_h=22.0, max_h=200.0) -> float:
    """cells: iterable of (text, width_in_excel_chars)."""
    lines = 1
    for text, width in cells:
        if text is None:
            continue
        usable = max(4.0, width * 1.02)
        n = 0
        for part in str(text).split("\n"):
            n += max(1, math.ceil(disp_len(part) / usable))
        lines = max(lines, n)
    return min(max_h, max(min_h, lines * line + pad))


def set_widths(ws, widths: dict):
    for col, w in widths.items():
        ws.column_dimensions[col].width = w


def style_range(ws, r1, c1, r2, c2, *, fill_color=None, font_obj=None,
                align=None, border_obj=BORDER):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            cell = ws.cell(r, c)
            if fill_color:
                cell.fill = fill(fill_color)
            if font_obj:
                cell.font = font_obj
            if align:
                cell.alignment = align
            if border_obj:
                cell.border = border_obj


def merge_write(ws, r1, c1, r2, c2, value, *, font_obj=None, fill_color=None,
                align=None, border_obj=BORDER):
    if (r1, c1) != (r2, c2):
        ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    cell = ws.cell(r1, c1, value=value)
    style_range(ws, r1, c1, r2, c2, fill_color=fill_color, font_obj=font_obj,
                align=align, border_obj=border_obj)
    return cell


def internal_link(cell, sheet_name: str, ref: str = "A1"):
    # Proper internal hyperlink: location (no '#') is written as SubAddress,
    # which both Excel and WPS recognize. A target starting with '#' is treated
    # by WPS as an external file path and fails with "cannot open the file".
    display = cell.value if isinstance(cell.value, str) else None
    cell.hyperlink = Hyperlink(
        ref=cell.coordinate,
        location=f"'{sheet_name}'!{ref}",
        display=display,
    )


def style_link(cell, color="1F6B56", size=10, bold=True):
    cell.font = Font(name=FONT_NAME, size=size, bold=bold, color=color, underline="single")


def link_write(ws, row, col, label, *, sheet_name=None, ref="A1", url=None,
               color="1F6B56", size=10, bold=True, fill_color=None, align=LEFT,
               border_obj=None, font_obj=None):
    cell = ws.cell(row, col, label)
    if sheet_name is not None:
        internal_link(cell, sheet_name, ref)
    elif url is not None:
        cell.hyperlink = url
    style_link(cell, color=color, size=size, bold=bold)
    cell.alignment = align
    if fill_color:
        cell.fill = fill(fill_color)
    if border_obj:
        cell.border = border_obj
    if font_obj:
        cell.font = font_obj
    return cell


def sheet_top(ws, title, subtitle, last_col, *, home=True):
    ws.sheet_view.showGridLines = False
    merge_write(ws, 1, 1, 1, last_col, title, font_obj=font(17, True, WHITE),
                fill_color=INK, align=LEFT)
    ws.row_dimensions[1].height = 34
    if home:
        c = ws.cell(2, 1, "← 目录")
        internal_link(c, "00 开始")
        style_link(c, color="8A4B12", size=9, bold=True)
        c.alignment = CENTER
        c.fill = fill(PAPER)
        c.border = BORDER
        merge_write(ws, 2, 2, 2, last_col, subtitle, font_obj=font(9, False, INK_SOFT),
                    fill_color=PAPER, align=LEFT)
    else:
        merge_write(ws, 2, 1, 2, last_col, subtitle, font_obj=font(9, False, INK_SOFT),
                    fill_color=PAPER, align=LEFT)
    ws.row_dimensions[2].height = 28


def write_header_row(ws, row, headers, *, start_col=1):
    for i, h in enumerate(headers):
        c = ws.cell(row, start_col + i, h)
        c.font = font(10, True, WHITE)
        c.fill = fill(INK)
        c.alignment = CENTER
        c.border = BORDER
    ws.row_dimensions[row].height = 30


def add_list_validation(ws, rng, options, *, prompt=None, prompt_title="选择"):
    dv = DataValidation(type="list", formula1='"' + ",".join(options) + '"',
                        allow_blank=True)
    dv.showErrorMessage = True
    dv.error = "请从下拉列表中选择"
    dv.errorTitle = "输入无效"
    if prompt:
        dv.prompt = prompt
        dv.promptTitle = prompt_title
        dv.showInputMessage = True
    ws.add_data_validation(dv)
    dv.add(rng)
    return dv


def add_cond_equals(ws, rng, value, *, bg, fg="1F3D34", bold=True):
    ws.conditional_formatting.add(
        rng,
        CellIsRule(operator="equal", formula=[f'"{value}"'], fill=fill(bg),
                   font=font(10, bold, fg)),
    )


def set_row(ws, row, height):
    ws.row_dimensions[row].height = height


# ---------- charts helpers ----------
CHART_COLORS = ["1F6B56", "C97B2D", "4E7C8A", "8C6B9E", "B23A2B", "6B8E23"]


def _color_series(chart, *, area=True):
    for i, s in enumerate(chart.series):
        color = CHART_COLORS[i % len(CHART_COLORS)]
        if area:
            s.graphicalProperties.solidFill = color
        else:
            s.graphicalProperties.line.solidFill = color
            s.graphicalProperties.line.width = 28000


def add_chart_from_spec(ws, ch: dict, *, header_row: int, first_row: int,
                        last_row: int, anchor: str):
    kind = ch["kind"]
    title = ch.get("title", "")
    headers = ch["headers"]
    ncols = len(headers)
    if kind in ("column", "bar"):
        chart = BarChart()
        chart.type = "col" if kind == "column" else "bar"
        if kind == "bar":
            chart.type = "bar"
        data = Reference(ws, min_col=2, min_row=header_row, max_row=last_row)
        cats = Reference(ws, min_col=1, min_row=first_row, max_row=last_row)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        _color_series(chart, area=True)
    elif kind == "line":
        chart = LineChart()
        data = Reference(ws, min_col=2, min_row=header_row, max_row=last_row)
        cats = Reference(ws, min_col=1, min_row=first_row, max_row=last_row)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        _color_series(chart, area=False)
    elif kind in ("pie", "doughnut"):
        chart = DoughnutChart() if kind == "doughnut" else PieChart()
        data = Reference(ws, min_col=2, min_row=header_row, max_row=last_row)
        cats = Reference(ws, min_col=1, min_row=first_row, max_row=last_row)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        chart.dataLabels = DataLabelList()
        chart.dataLabels.showPercent = True
        chart.legend.position = "r"
    elif kind == "scatter":
        chart = ScatterChart()
        chart.style = 13
        xvalues = Reference(ws, min_col=1, min_row=first_row, max_row=last_row)
        yvalues = Reference(ws, min_col=2, min_row=header_row, max_row=last_row)
        series = Series(yvalues, xvalues, title_from_data=True)
        series.graphicalProperties.line.solidFill = CHART_COLORS[0]
        chart.series.append(series)
    elif kind == "radar":
        chart = RadarChart()
        chart.type = "marker"
        chart.style = 10
        data = Reference(ws, min_col=2, max_col=max(2, ncols),
                         min_row=header_row, max_row=last_row)
        cats = Reference(ws, min_col=1, min_row=first_row, max_row=last_row)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        chart.y_axis.scaling.min = 0
        chart.y_axis.scaling.max = ch.get("max_value", 5)
        _color_series(chart, area=False)
    else:
        raise ValueError(f"unsupported chart kind: {kind}")

    chart.title = title
    if ch.get("x_title"):
        chart.x_axis.title = ch["x_title"]
    if ch.get("y_title"):
        chart.y_axis.title = ch["y_title"]
    chart.height = ch.get("height", 8)
    chart.width = ch.get("width", 16)
    if kind in ("column", "bar", "line", "radar") and chart.legend is not None:
        if len(chart.series) == 1:
            chart.legend = None
    ws.add_chart(chart, anchor)
    return chart


# ---------- sheets ----------

def sheet_cover(ws, spec, poster=None):
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = AMBER_DEEP
    set_widths(ws, {"A": 3, "B": 26, "C": 22, "D": 22, "E": 22, "F": 22,
                    "G": 22, "H": 22})
    merge_write(ws, 2, 2, 2, 8, spec["title"], font_obj=font(26, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    set_row(ws, 2, 44)
    sub = spec["subtitle"] + (" · " + spec["duration"] if spec.get("duration") else "")
    merge_write(ws, 3, 2, 3, 8, sub, font_obj=font(13, False, INK_SOFT),
                fill_color=None, align=LEFT, border_obj=None)
    set_row(ws, 3, 26)
    merge_write(ws, 5, 2, 5, 8, "先测 → 看盲区 → 按路线学 → 实战 → 后测 → 复盘",
                font_obj=font(12, True, "8A4B12"), fill_color=AMBER, align=CENTER)
    set_row(ws, 5, 30)
    merge_write(ws, 7, 2, 7, 8, spec.get("description", ""),
                font_obj=font(10.5, False, INK), fill_color=None, align=LEFT_TOP,
                border_obj=None)
    set_row(ws, 7, fit_height([(spec.get("description", ""), 132)], min_h=32))

    row = 9
    merge_write(ws, row, 2, row, 8, "怎么用", font_obj=font(13, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    row += 1
    how_to = spec.get("how_to") or [
        "先做「02 诊断自测」：黄色单元格填 A/B/C/D，填完自动判分并显示解析。",
        "去「03 盲区地图」看哪些模块是盲区 / 模糊，再按「01 学习路线」逐模块学。",
        "用「05 实战练习」动手算，用「06 图表实验室」「07 概念图解」帮助理解。",
        "想延伸阅读时点「08 资源链接」或「附件目录」（agent 收集的真实资料 / 离线快照）；学完做「09 后测」，在「10 复盘」记下错题，看「11 仪表盘」的变化。",
    ]
    for line in how_to:
        merge_write(ws, row, 2, row, 8, line, font_obj=font(10, False, INK),
                    fill_color=None, align=LEFT, border_obj=None)
        set_row(ws, row, fit_height([(line, 138)], min_h=20))
        row += 1

    row += 1
    merge_write(ws, row, 2, row, 8, "快速跳转", font_obj=font(13, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    row += 1
    nav = spec.get("nav") or [
        ("01 学习路线", "6 个模块：目标、核心要点、实战任务、完成状态"),
        ("02 诊断自测", "15 道诊断题：先测再学，自动判分 + 解析"),
        ("03 盲区地图", "把前测结果汇总成已会 / 模糊 / 盲区，告诉你先学什么"),
        ("04 公式速查", "常用函数与写法，一页看完"),
        ("05 实战练习", "销售明细：6 个任务自动判定 + 原始数据带公式"),
        ("06 图表实验室", "5 种图表的适用场景、示例与读图提示"),
        ("07 概念图解", "引用、透视表、查找函数、错误码的直观图解"),
        ("08 资源链接", "官方文档 / 教程 / 搜索入口 / 本地思维导图（可点击）"),
        ("附件目录", "agent 收集的真实资料：本地离线快照 / 来源 URL（可点击）"),
        ("09 后测", "15 道后测题：检验学习效果并与前测对比"),
        ("10 复盘", "错题与卡点记录，形成下一次复习清单"),
        ("11 仪表盘", "进度、前后测对比、模块正确率图表"),
    ]
    nav = list(nav)
    if poster and not any(n[0] == "一页看懂" for n in nav):
        nav.insert(0, ("一页看懂", poster.get("caption") or "一页看懂：视觉总览海报（Sheet 导出）"))
    for name, desc in nav:
        link_write(ws, row, 2, name, sheet_name=name, ref="A1", size=11,
                   fill_color=GREEN, align=LEFT, border_obj=BORDER)
        merge_write(ws, row, 3, row, 8, desc, font_obj=font(9.5, False, INK_SOFT),
                    fill_color=PAPER, align=LEFT, border_obj=BORDER)
        set_row(ws, row, 22)
        row += 1

    row += 1
    merge_write(ws, row, 2, row, 8, "本地资料（与工作簿保持同目录）",
                font_obj=font(13, True, INK), fill_color=None, align=LEFT,
                border_obj=None)
    row += 1
    local_links = spec.get("local_links") or []
    for item in local_links:
        if isinstance(item, (list, tuple)):
            label, target, desc = (list(item) + ["", "", ""])[:3]
        else:
            label, target, desc = item.get("label", ""), item.get("target", ""), item.get("desc", "")
        link_write(ws, row, 2, label, url=target, size=10.5,
                   fill_color=GREEN, align=LEFT, border_obj=BORDER)
        merge_write(ws, row, 3, row, 8, desc,
                    font_obj=font(9.5, False, INK_SOFT), fill_color=PAPER,
                    align=LEFT, border_obj=BORDER)
        set_row(ws, row, 22)
        row += 1
    if not local_links:
        merge_write(ws, row, 2, row, 8, "（没有额外本地链接）",
                    font_obj=font(9.5, False, INK_SOFT), fill_color=None,
                    align=LEFT, border_obj=None)
        row += 1

    row += 1
    merge_write(ws, row, 2, row, 8, "约定", font_obj=font(13, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    row += 1
    notes = [
        "黄色单元格 = 你来填写；绿色单元格 = 自动判定 / 自动统计；不要删除公式列。",
        "隐藏工作表「_答案」保存答案与解析；做完前测 / 后测后如需查看，右键任意工作表标签 → 取消隐藏。",
        "外链指向公开资料（来源与核对日期见「08 资源链接」）；本地链接使用相对路径，整个文件夹可以一起拷走。",
        "公式在 Excel 打开时会自动重算；首次打开若数字为空，按 Ctrl+Alt+F9 或 F9 重算。",
    ]
    for line in notes:
        merge_write(ws, row, 2, row, 8, "· " + line, font_obj=font(9.5, False, INK_SOFT),
                    fill_color=None, align=LEFT, border_obj=None)
        set_row(ws, row, fit_height([(line, 136)], min_h=20))
        row += 1
    row += 1
    merge_write(ws, row, 2, row, 8,
                f"learn-kit v{spec.get('version', '1.0')} · {spec.get('generated', datetime.now().strftime('%Y-%m-%d'))}",
                font_obj=font(9, False, INK_SOFT), fill_color=None, align=LEFT,
                border_obj=None)


def sheet_poster(ws, poster, poster_path: Path):
    """Optional one-page visual poster designed in Sheet and exported as PNG."""
    sheet_top(ws, "一页看懂",
              poster.get("caption") or "学习包视觉总览海报（由 Sheet 设计导出；离线 PNG，可随文件夹一起移动）",
              last_col=12)
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = "C97B2D"
    set_widths(ws, {"A": 2, **{chr(ord("B") + i): 14 for i in range(0, 11)}})
    if XLImage is None:
        raise RuntimeError("Pillow not installed; install pillow or remove poster from spec")
    img = XLImage(str(poster_path))
    target_w = int(poster.get("display_width", 1100))
    try:
        ratio = img.height / img.width
    except Exception:
        ratio = 0.7
    img.width = target_w
    img.height = int(target_w * ratio)
    ws.add_image(img, poster.get("anchor", "B4"))
    set_row(ws, 4, 24)


def sheet_roadmap(ws, spec):
    modules = spec["modules"]
    last_col = 9
    sheet_top(ws, "01 学习路线", "按模块推进；把「状态」改成 未开始 / 学习中 / 已完成，仪表盘会自动更新。", last_col)
    widths = {"A": 12, "B": 22, "C": 30, "D": 52, "E": 30, "F": 8, "G": 11, "H": 8, "I": 13}
    set_widths(ws, widths)
    ws.sheet_properties.tabColor = "4E7C8A"
    headers = ["编号", "模块", "学习目标", "核心知识点", "实战任务", "时长\n(分钟)", "状态", "自评\n(1-5)", "延伸"]
    write_header_row(ws, 4, headers)
    for i, m in enumerate(modules):
        r = 5 + i
        topics = "、".join(m.get("topics", []))
        values = [m.get("id", f"M{i+1}"), m["name"], m.get("goal", ""), topics,
                  m.get("practice", ""), m.get("minutes", ""), "未开始", "", "资源 →"]
        for j, v in enumerate(values, start=1):
            c = ws.cell(r, j, v)
            c.border = BORDER
            c.font = font(10, bold=(j == 2), color=INK)
            c.alignment = CENTER if j in (1, 6, 7, 8, 9) else LEFT
            c.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        ws.cell(r, 7).fill = fill(INPUT)
        link_write(ws, r, 9, "资源 →", sheet_name="08 资源链接", ref="A1",
                   size=9.5, fill_color=WHITE if i % 2 == 0 else ROW_ALT,
                   align=CENTER, border_obj=BORDER)
        set_row(ws, r, fit_height([(m["name"], 22), (m.get("goal", ""), 30),
                                   (topics, 52), (m.get("practice", ""), 30)],
                                  min_h=36))
    data_end = 4 + len(modules)
    add_list_validation(ws, f"G5:G{data_end}", ["未开始", "学习中", "已完成"])
    add_list_validation(ws, f"H5:H{data_end}", ["1", "2", "3", "4", "5"])
    add_cond_equals(ws, f"G5:G{data_end}", "已完成", bg=GREEN_MID, fg="1F6B56")
    add_cond_equals(ws, f"G5:G{data_end}", "学习中", bg=AMBER, fg="8A4B12")
    ws.freeze_panes = "A5"
    sr = data_end + 2
    merge_write(ws, sr, 2, sr, 3, "完成进度", font_obj=font(10, True, INK),
                fill_color=GREEN, align=CENTER)
    c = ws.cell(sr, 4, f'=IFERROR(COUNTIF(G5:G{data_end},"已完成")/COUNTA(G5:G{data_end}),0)')
    c.number_format = "0%"
    c.font = font(14, True, "1F6B56")
    c.alignment = CENTER
    c.fill = fill(GREEN)
    c.border = BORDER
    merge_write(ws, sr, 5, sr, 6,
                "先看「03 盲区地图」确定顺序；每个模块学完把状态改为「已完成」。",
                font_obj=font(9.5, False, INK_SOFT), fill_color=PAPER, align=LEFT)
    set_row(ws, sr, 26)


def sheet_test(ws, spec, *, kind: str):
    """kind: 'pre' or 'post'."""
    if kind == "pre":
        title = "02 诊断自测"
        subtitle = "15 道题摸清盲区：黄色格填 A/B/C/D，自动判分；答完才显示正确答案与解析。"
        qs = spec["pretest"]
        ans_start_row = 2
        ws.sheet_properties.tabColor = "C97B2D"
    else:
        title = "09 后测"
        subtitle = "15 道后测题：学完再来，看自己从「不知道」到「会」的变化。"
        qs = spec["posttest"]
        ans_start_row = 2 + len(spec["pretest"])
        ws.sheet_properties.tabColor = "8C6B9E"
    last_col = 11
    sheet_top(ws, title, subtitle + " 隐藏工作表「_答案」保存答案与解析。", last_col)
    widths = {"A": 7, "B": 20, "C": 46, "D": 21, "E": 21, "F": 21, "G": 21,
              "H": 10, "I": 8, "J": 8, "K": 46}
    set_widths(ws, widths)

    headers = ["题号", "模块", "题目", "选项 A", "选项 B", "选项 C", "选项 D",
               "我的答案", "判定", "正确答案", "解析"]
    write_header_row(ws, 4, headers)
    qstart = 5
    for i, q in enumerate(qs):
        r = qstart + i
        ans_row = ans_start_row + i
        opts = q["options"]
        vals = [q.get("id", f"Q{i+1}"), q["module"], q["question"],
                opts.get("A", ""), opts.get("B", ""), opts.get("C", ""), opts.get("D", ""),
                None, None, None, None]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(r, j, v)
            if j <= 7 and isinstance(v, str):
                c.data_type = "s"  # spec text such as "=A2*B2" is content, not a formula
            c.border = BORDER
            c.font = font(9.5, bold=(j == 1), color=INK)
            c.alignment = CENTER if j in (1, 2, 8, 9, 10) else LEFT
            c.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        ws.cell(r, 8).fill = fill(INPUT)
        ws.cell(r, 8).alignment = CENTER
        ws.cell(r, 8).font = font(11, True, INK)
        ws.cell(r, 9).value = f'=IF($H{r}="","",IF(UPPER(TRIM($H{r}))=$J{r},"✓","✗"))'
        ws.cell(r, 10).value = f'=IF($H{r}="","",_答案!C{ans_row})'
        ws.cell(r, 11).value = f'=IF($H{r}="","",_答案!D{ans_row})'
        for j in (9, 10, 11):
            ws.cell(r, j).border = BORDER
            ws.cell(r, j).alignment = CENTER if j in (9, 10) else LEFT
            ws.cell(r, j).font = font(9.5, False, INK)
            ws.cell(r, j).fill = fill(GREEN)
        set_row(ws, r, fit_height([
            (q["question"], 46), (opts.get("A", ""), 21), (opts.get("B", ""), 21),
            (opts.get("C", ""), 21), (opts.get("D", ""), 21),
            (q.get("explain", ""), 46),
        ], min_h=38))
    qend = 4 + len(qs)
    add_list_validation(ws, f"H{qstart}:H{qend}", ["A", "B", "C", "D"],
                        prompt="填 A / B / C / D")
    add_cond_equals(ws, f"I{qstart}:I{qend}", "✓", bg=GREEN_MID, fg="1F6B56")
    add_cond_equals(ws, f"I{qstart}:I{qend}", "✗", bg=RED, fg=RED_DEEP)
    ws.freeze_panes = f"C{qstart}"

    sr = qend + 2
    merge_write(ws, sr, 3, sr, 3, "已完成", font_obj=font(10, True, INK),
                fill_color=GREEN, align=CENTER)
    c = ws.cell(sr, 4, f'=COUNTA($H${qstart}:$H${qend})&" / "&COUNTA($B${qstart}:$B${qend})')
    c.font = font(11, True, INK); c.alignment = CENTER; c.border = BORDER; c.fill = fill(GREEN)
    merge_write(ws, sr, 6, sr, 6, "得分", font_obj=font(10, True, INK),
                fill_color=AMBER, align=CENTER)
    c = ws.cell(sr, 7, f'=COUNTIF($I${qstart}:$I${qend},"✓")')
    c.font = font(12, True, "8A4B12"); c.alignment = CENTER; c.border = BORDER; c.fill = fill(AMBER)
    merge_write(ws, sr, 10, sr, 10, "正确率", font_obj=font(10, True, INK),
                fill_color=GREEN, align=CENTER)
    c = ws.cell(sr, 11,
                f'=IFERROR(COUNTIF($I${qstart}:$I${qend},"✓")/COUNTA($B${qstart}:$B${qend}),0)')
    c.number_format = "0%"; c.font = font(11, True, INK); c.alignment = CENTER
    c.border = BORDER; c.fill = fill(GREEN)
    set_row(ws, sr, 26)

    nr = sr + 1
    merge_write(ws, nr, 3, nr, 3, "下一步", font_obj=font(10, True, INK),
                fill_color=PAPER, align=CENTER)
    if kind == "pre":
        link_write(ws, nr, 4, "去「03 盲区地图」看盲区 →", sheet_name="03 盲区地图",
                   ref="A1", size=10, fill_color=PAPER, align=LEFT, border_obj=BORDER)
    else:
        merge_write(ws, nr, 4, nr, 6,
                    "去「11 仪表盘」看前后测对比，去「10 复盘」记录薄弱点。",
                    font_obj=font(9.5, False, INK_SOFT), fill_color=PAPER, align=LEFT)


def sheet_blindmap(ws, spec):
    modules = spec["modules"]
    n_pre = len(spec["pretest"])
    last_col = 7
    sheet_top(ws, "03 盲区地图",
              "自动读取「02 诊断自测」：先知道哪里不会，再把时间花在刀刃上。", last_col)
    set_widths(ws, {"A": 22, "B": 11, "C": 8, "D": 10, "E": 10, "F": 32, "G": 13})
    ws.sheet_properties.tabColor = "B23A2B"

    merge_write(ws, 4, 1, 4, 7, "模块诊断", font_obj=font(12, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    write_header_row(ws, 5, ["模块", "前测答对", "题数", "正确率", "状态", "建议动作", "学习入口"])
    pre_end = 4 + n_pre
    for i, m in enumerate(modules):
        r = 6 + i
        name = m["name"]
        vals = [name,
                f'=COUNTIFS(\'02 诊断自测\'!$B$5:$B${pre_end},$A{r},\'02 诊断自测\'!$I$5:$I${pre_end},"✓")',
                f'=COUNTIF(\'02 诊断自测\'!$B$5:$B${pre_end},$A{r})',
                f'=IF(C{r}=0,"",B{r}/C{r})',
                f'=IF(COUNTIFS(\'02 诊断自测\'!$B$5:$B${pre_end},$A{r},\'02 诊断自测\'!$H$5:$H${pre_end},"<>")=0,"待测",IF(D{r}>=0.8,"已会",IF(D{r}>=0.5,"模糊","盲区")))',
                f'=IF($E{r}="待测","先完成诊断自测",IF($E{r}="盲区","优先学 + 做实战练习",IF($E{r}="模糊","重点看要点，做练习","快速浏览，直接做后测")))',
                "去学习 →"]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(r, j, v)
            c.border = BORDER
            c.font = font(9.5, bold=(j == 1), color=INK)
            c.alignment = CENTER if j in (2, 3, 4, 5, 7) else LEFT
            c.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        ws.cell(r, 4).number_format = "0%"
        link_write(ws, r, 7, "去学习 →", sheet_name="01 学习路线", ref=f"A{5+i}",
                   size=9.5, fill_color=WHITE if i % 2 == 0 else ROW_ALT,
                   align=CENTER, border_obj=BORDER)
        set_row(ws, r, 28)
    end_mod = 5 + len(modules)
    add_cond_equals(ws, f"E6:E{end_mod}", "盲区", bg=RED, fg=RED_DEEP)
    add_cond_equals(ws, f"E6:E{end_mod}", "模糊", bg=AMBER, fg="8A4B12")
    add_cond_equals(ws, f"E6:E{end_mod}", "已会", bg=GREEN_MID, fg="1F6B56")
    add_cond_equals(ws, f"E6:E{end_mod}", "待测", bg=GRAY, fg=INK_SOFT)

    merge_write(ws, end_mod + 2, 1, end_mod + 2, 7,
                "判断规则：正确率 ≥80% = 已会 ｜ 50%–79% = 模糊 ｜ <50% = 盲区 ｜ 未作答 = 待测",
                font_obj=font(9.5, False, INK_SOFT), fill_color=PAPER, align=LEFT)
    set_row(ws, end_mod + 2, 22)

    title_row = end_mod + 4
    merge_write(ws, title_row, 1, title_row, 7,
                "逐题清单（填完诊断自测后显示你的答案、判定和解析）",
                font_obj=font(12, True, INK), fill_color=None, align=LEFT, border_obj=None)
    header_row = title_row + 1
    write_header_row(ws, header_row, ["题号", "模块", "题目", "我的答案", "判定", "解析"])
    for i in range(n_pre):
        r = header_row + 1 + i
        pre_r = 5 + i
        q = spec["pretest"][i]
        vals = [f"='02 诊断自测'!A{pre_r}", f"='02 诊断自测'!B{pre_r}",
                f"='02 诊断自测'!C{pre_r}",
                f'=IF(\'02 诊断自测\'!H{pre_r}="","",\'02 诊断自测\'!H{pre_r})',
                f'=IF(\'02 诊断自测\'!I{pre_r}="","",\'02 诊断自测\'!I{pre_r})',
                f"='02 诊断自测'!K{pre_r}"]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(r, j, v)
            c.border = BORDER
            c.font = font(9.5, color=INK)
            c.alignment = CENTER if j in (1, 2, 4, 5) else LEFT
            c.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        set_row(ws, r, fit_height([(q.get("question", ""), 46), (q.get("explain", ""), 46),
                                   (q.get("module", ""), 20)], min_h=26))
    add_cond_equals(ws, f"E{header_row+1}:E{header_row+n_pre}", "✓", bg=GREEN_MID, fg="1F6B56")
    add_cond_equals(ws, f"E{header_row+1}:E{header_row+n_pre}", "✗", bg=RED, fg=RED_DEEP)
    ws.freeze_panes = "A5"


def sheet_quickref(ws, spec):
    rows = spec["formulas"]
    last_col = 5
    qr_title = spec.get("quickref_title", "公式速查")
    sheet_top(ws, f"04 {qr_title}",
              "按用途记：先想「我要算什么」，再选函数；示例可直接复制到自己的表里试。", last_col)
    set_widths(ws, {"A": 17, "B": 24, "C": 34, "D": 42, "E": 46})
    ws.sheet_properties.tabColor = "4E7C8A"
    write_header_row(ws, 4, ["函数 / 能力", "用途", "语法 / 写法", "示例", "小贴士 / 常见坑"])
    for i, row in enumerate(rows):
        r = 5 + i
        vals = [row.get("name", ""), row.get("usage", ""), row.get("syntax", ""),
                row.get("example", ""), row.get("tip", "")]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(r, j, v)
            if isinstance(v, str):
                c.data_type = "s"  # syntax examples are documentation text, not live formulas
            c.border = BORDER
            c.font = font(9.5, bold=(j == 1), color=INK)
            c.alignment = LEFT
            c.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        set_row(ws, r, fit_height([(row.get(k, ""), w) for k, w in
                                   [("name", 17), ("usage", 24), ("syntax", 34),
                                    ("example", 42), ("tip", 46)]], min_h=26))
    ws.freeze_panes = "A5"


def sheet_practice(ws, spec):
    practice = spec["practice"]
    tasks = practice["tasks"]
    cols = practice["columns"]
    rows = practice["rows"]
    n_cols = len(cols)
    last_col = max(n_cols, 8)
    sheet_top(ws, "05 实战练习",
              "黄色单元格填答案，绿色自动判定；数据表里的公式列已经写好，可直接看/改。", last_col)
    # sensible widths; fall back to spec
    default_widths = {"A": 11, "B": 8, "C": 10, "D": 16, "E": 10, "F": 8, "G": 10,
                      "H": 12, "I": 10, "J": 12, "K": 12}
    widths = {}
    for i, col in enumerate(cols):
        widths[chr(ord("A") + i)] = col.get("width", default_widths.get(chr(ord("A") + i), 12))
    # enough room for the task table (merged B:D, E:F)
    for letter in "ABCDEFGHIJK":
        widths.setdefault(letter, default_widths.get(letter, 10))
    set_widths(ws, widths)
    ws.sheet_properties.tabColor = "4E7C8A"

    ans_task_start = 34  # must match answers sheet construction
    merge_write(ws, 4, 1, 4, last_col,
                practice.get("title", "任务清单") + "（黄色单元格填答案；判定自动比较预期值）",
                font_obj=font(12, True, INK), fill_color=None, align=LEFT, border_obj=None)
    # task header row (A=序号, B:D=任务, E:F=提示, G=我的答案, H=判定)
    hr = 5
    merge_write(ws, hr, 1, hr, 1, "序号", font_obj=font(10, True, WHITE), fill_color=INK, align=CENTER)
    merge_write(ws, hr, 2, hr, 4, "任务", font_obj=font(10, True, WHITE), fill_color=INK, align=CENTER)
    merge_write(ws, hr, 5, hr, 6, "提示", font_obj=font(10, True, WHITE), fill_color=INK, align=CENTER)
    merge_write(ws, hr, 7, hr, 7, "我的答案", font_obj=font(10, True, WHITE), fill_color=INK, align=CENTER)
    merge_write(ws, hr, 8, hr, 8, "判定", font_obj=font(10, True, WHITE), fill_color=INK, align=CENTER)
    set_row(ws, hr, 28)
    for i, task in enumerate(tasks):
        r = 6 + i
        ans_row = ans_task_start + i
        merge_write(ws, r, 1, r, 1, task.get("id", i + 1),
                    font_obj=font(10, True, INK), fill_color=WHITE, align=CENTER)
        merge_write(ws, r, 2, r, 4, task["task"], font_obj=font(9.5, False, INK),
                    fill_color=WHITE, align=LEFT)
        merge_write(ws, r, 5, r, 6, task.get("hint", ""),
                    font_obj=font(9, False, INK_SOFT), fill_color=PAPER, align=LEFT)
        c = ws.cell(r, 7)
        c.fill = fill(INPUT)
        c.border = BORDER
        c.font = font(10.5, True, INK)
        c.alignment = CENTER
        if task.get("number_format"):
            c.number_format = task["number_format"]
        kind = task.get("type", "number")
        if kind == "text":
            formula = (f'=IF(G{r}="","",IF(EXACT(TRIM(G{r}),_答案!$F${ans_row}),"✓ 正确","✗ 再试"))')
        else:
            formula = (f'=IF(G{r}="","",IFERROR(IF(ABS(G{r}-_答案!$F${ans_row})<=_答案!$G${ans_row},'
                       f'"✓ 正确","✗ 再试"),"✗ 再试"))')
        jc = ws.cell(r, 8, formula)
        jc.font = font(9.5, True, INK)
        jc.alignment = CENTER
        jc.border = BORDER
        jc.fill = fill(GREEN)
        set_row(ws, r, fit_height([(task["task"], widths["B"] + widths["C"] + widths["D"]),
                                   (task.get("hint", ""), widths["E"] + widths["F"])], min_h=26))
    add_cond_equals(ws, f"H6:H{5+len(tasks)}", "✓ 正确", bg=GREEN_MID, fg="1F6B56")
    add_cond_equals(ws, f"H6:H{5+len(tasks)}", "✗ 再试", bg=RED, fg=RED_DEEP)

    data_title_row = 6 + len(tasks) + 1
    merge_write(ws, data_title_row, 1, data_title_row, last_col,
                "原始数据 · " + practice.get("dataset_name", "数据"),
                font_obj=font(12, True, INK), fill_color=None, align=LEFT, border_obj=None)
    header_row = data_title_row + 1
    for j, col in enumerate(cols, start=1):
        c = ws.cell(header_row, j, col["name"])
        c.font = font(10, True, WHITE)
        c.fill = fill(INK)
        c.alignment = CENTER
        c.border = BORDER
    set_row(ws, header_row, 28)
    first_row = header_row + 1
    for i, data in enumerate(rows):
        r = first_row + i
        for j, col in enumerate(cols, start=1):
            key = col["key"]
            c = ws.cell(r, j)
            if col.get("formula"):
                c.value = col["formula"].replace("{r}", str(r))
            else:
                c.value = data.get(key)
            c.border = BORDER
            c.font = font(9.5, color=INK)
            c.alignment = CENTER if j not in (1, 2, 4, 5) or col.get("align") == "center" else LEFT
            c.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
            if col.get("format"):
                c.number_format = col["format"]
    last_row = first_row + len(rows) - 1
    try:
        from openpyxl.worksheet.table import Table, TableStyleInfo
        table = Table(displayName=practice.get("table_name", "PracticeData"),
                      ref=f"A{header_row}:{chr(ord('A') + n_cols - 1)}{last_row}")
        table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium4", showRowStripes=True,
                                              showColumnStripes=False)
        ws.add_table(table)
    except Exception as exc:  # table styling is optional
        print(f"[warn] table style skipped: {exc}")
    ws.freeze_panes = f"A{first_row}"
    sr = last_row + 2
    merge_write(ws, sr, 1, sr, last_col,
                practice.get("footer", "提示：先自己写公式，再看判定结果；错题记到「10 复盘」。"),
                font_obj=font(9.5, False, INK_SOFT), fill_color=PAPER, align=LEFT)


def sheet_chart_lab(ws, spec):
    lab = spec["chart_lab"]
    sheet_top(ws, "06 图表实验室",
              "同一份示例数据，看懂 5 种常用图：先看「何时用」，再看图，再动手改数据看变化。", 4)
    set_widths(ws, {"A": 18, "B": 40, "C": 40, "D": 36})
    ws.sheet_properties.tabColor = "8C6B9E"
    merge_write(ws, 4, 1, 4, 4, "选图指南", font_obj=font(12, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    write_header_row(ws, 5, ["图表类型", "最适合表达", "不适合", "示例场景"])
    guide = lab.get("guide", [])
    for i, g in enumerate(guide):
        r = 6 + i
        vals = [g.get("type", ""), g.get("fit", ""), g.get("avoid", ""), g.get("example", "")]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(r, j, v)
            c.border = BORDER
            c.font = font(9.5, bold=(j == 1), color=INK)
            c.alignment = LEFT
            c.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        set_row(ws, r, fit_height([(g.get("fit", ""), 40), (g.get("avoid", ""), 40),
                                   (g.get("example", ""), 36), (g.get("type", ""), 18)],
                                  min_h=26))
    row = 6 + len(guide) + 1
    for idx, ch in enumerate(lab.get("charts", []), start=1):
        headers = ch["headers"]
        data_rows = ch["rows"]
        merge_write(ws, row, 1, row, 3, f"{idx}. {ch.get('label', ch['title'])}",
                    font_obj=font(12, True, INK), fill_color=None, align=LEFT,
                    border_obj=None)
        hr = row + 1
        for j, h in enumerate(headers, start=1):
            c = ws.cell(hr, j, h)
            c.font = font(9.5, True, WHITE)
            c.fill = fill(INK)
            c.alignment = CENTER
            c.border = BORDER
        set_row(ws, hr, 24)
        for k, dr in enumerate(data_rows):
            rr = hr + 1 + k
            for j, v in enumerate(dr, start=1):
                c = ws.cell(rr, j, v)
                c.border = BORDER
                c.font = font(9.5, color=INK)
                c.alignment = CENTER if j > 1 else LEFT
                c.fill = fill(WHITE if k % 2 == 0 else ROW_ALT)
        first = hr + 1
        last = hr + len(data_rows)
        add_chart_from_spec(ws, ch, header_row=hr, first_row=first, last_row=last,
                            anchor=f"D{hr}")
        note = ch.get("note", "")
        if note:
            nr = last + 2
            merge_write(ws, nr, 1, nr, 3, note, font_obj=font(9, False, INK_SOFT),
                        fill_color=PAPER, align=LEFT)
            set_row(ws, nr, fit_height([(note, 98)], min_h=24))
        row += max(19, len(data_rows) + 8)


def _draw_flow(ws, r, item):
    steps = item.get("steps", [])
    merge_write(ws, r, 2, r, 8, item.get("title", ""), font_obj=font(12, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    cur = r + 1
    for i, step in enumerate(steps):
        if isinstance(step, dict):
            text = f"{i+1}. {step.get('title', '')}" + (f" — {step.get('desc', '')}" if step.get("desc") else "")
        else:
            text = f"{i+1}. {step}"
        bg = GREEN if i % 2 == 0 else AMBER
        merge_write(ws, cur, 2, cur, 8, text, font_obj=font(10, False, INK),
                    fill_color=bg, align=LEFT)
        set_row(ws, cur, 26)
        cur += 1
        if i < len(steps) - 1:
            merge_write(ws, cur, 2, cur, 2, "↓", font_obj=font(12, True, INK_SOFT),
                        fill_color=None, align=CENTER, border_obj=None)
            set_row(ws, cur, 16)
            cur += 1
    return cur + 1


def _draw_compare(ws, r, item):
    merge_write(ws, r, 2, r, 8, item.get("title", ""), font_obj=font(12, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    headers = item.get("headers", [])
    hr = r + 1
    for j, h in enumerate(headers, start=2):
        c = ws.cell(hr, j, h)
        c.font = font(9.5, True, WHITE)
        c.fill = fill(INK)
        c.alignment = CENTER
        c.border = BORDER
    set_row(ws, hr, 26)
    for k, row in enumerate(item.get("rows", [])):
        rr = hr + 1 + k
        for j, v in enumerate(row, start=2):
            c = ws.cell(rr, j, v)
            c.border = BORDER
            c.font = font(9.5, bold=(j == 2), color=INK)
            c.alignment = LEFT
            c.fill = fill(WHITE if k % 2 == 0 else ROW_ALT)
        set_row(ws, rr, fit_height([(str(v), 18) for v in row], min_h=24))
    return hr + 1 + len(item.get("rows", [])) + 1


def _draw_quadrants(ws, r, item):
    merge_write(ws, r, 2, r, 8, item.get("title", ""), font_obj=font(12, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    items = item.get("items", [])
    fills = [GREEN, AMBER, BLUE, RED]
    for i, box in enumerate(items[:4]):
        top = r + 1 + (i // 2) * 3
        left = 2 if i % 2 == 0 else 6
        right = 4 if i % 2 == 0 else 8
        text = box.get("name", "") + ("\n" + box.get("desc", "") if box.get("desc") else "")
        merge_write(ws, top, left, top + 2, right, text, font_obj=font(10, True, INK),
                    fill_color=fills[i % len(fills)], align=CENTER)
    return r + 7


def _draw_errors(ws, r, item):
    merge_write(ws, r, 2, r, 8, item.get("title", ""), font_obj=font(12, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    hr = r + 1
    for j, h in enumerate(["错误码", "常见原因", "怎么修"], start=2):
        c = ws.cell(hr, j, h)
        c.font = font(9.5, True, WHITE)
        c.fill = fill(INK)
        c.alignment = CENTER
        c.border = BORDER
    set_row(ws, hr, 24)
    for k, err in enumerate(item.get("items", [])):
        rr = hr + 1 + k
        for j, v in enumerate([err.get("code", ""), err.get("cause", ""), err.get("fix", "")], start=2):
            c = ws.cell(rr, j, v)
            c.border = BORDER
            c.font = font(9.5, bold=(j == 2), color=INK)
            c.alignment = CENTER if j == 2 else LEFT
            c.fill = fill(WHITE if k % 2 == 0 else ROW_ALT)
        set_row(ws, rr, fit_height([(err.get("cause", ""), 18), (err.get("fix", ""), 36)], min_h=22))
    return hr + 1 + len(item.get("items", [])) + 1


def sheet_concepts(ws, spec):
    sheet_top(ws, "07 概念图解",
              "把抽象的东西画成格子：引用、透视表、查找函数、错误码，看图比记文字快。", 8)
    set_widths(ws, {"A": 3, "B": 18, "C": 16, "D": 16, "E": 16, "F": 16, "G": 16, "H": 16})
    ws.sheet_properties.tabColor = "2F6B5E"
    r = 4
    for item in spec.get("concept_diagrams", []):
        kind = item.get("kind")
        if kind == "flow":
            r = _draw_flow(ws, r, item)
        elif kind == "compare":
            r = _draw_compare(ws, r, item)
        elif kind == "quadrants":
            r = _draw_quadrants(ws, r, item)
        elif kind == "errors":
            r = _draw_errors(ws, r, item)
        else:
            merge_write(ws, r, 2, r, 8, item.get("title", ""), font_obj=font(12, True, INK),
                        fill_color=None, align=LEFT, border_obj=None)
            r += 2
    r += 1
    merge_write(ws, r, 2, r, 8,
                "想练手？回到「05 实战练习」自己写一遍公式；卡住时回这里对照。",
                font_obj=font(9.5, False, INK_SOFT), fill_color=PAPER, align=LEFT)


def sheet_resources(ws, spec):
    resources = spec.get("resources", [])
    sheet_top(ws, "08 资源链接",
              "点击资料名打开；本地文件链接用相对路径，整个文件夹一起移动仍然有效。", 6)
    set_widths(ws, {"A": 20, "B": 38, "C": 12, "D": 46, "E": 34, "F": 44})
    ws.sheet_properties.tabColor = "C97B2D"
    write_header_row(ws, 4, ["模块", "资料名（点击打开）", "类型", "链接地址", "用途 / 什么时候看", "离线要点"])
    for i, res in enumerate(resources):
        r = 5 + i
        url = res["url"]
        is_local = not (url.startswith("http://") or url.startswith("https://"))
        bg = GREEN if is_local else (WHITE if i % 2 == 0 else ROW_ALT)
        vals = [res.get("module", ""), res["name"], res.get("type", ""), url,
                res.get("use", ""), res.get("offline", "")]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(r, j, v)
            c.border = BORDER
            c.font = font(9.5, bold=(j == 2), color=INK)
            c.alignment = LEFT
            c.fill = fill(bg)
        link_write(ws, r, 2, res["name"], url=url, size=9.5,
                   color="1F6B56" if is_local else "1F4E8C", fill_color=bg,
                   align=LEFT, border_obj=BORDER)
        set_row(ws, r, fit_height([(res.get("use", ""), 34), (res.get("offline", ""), 44),
                                   (res["name"], 38), (url, 46)], min_h=28))
    ws.freeze_panes = "A5"
    nr = 5 + len(resources) + 1
    merge_write(ws, nr, 1, nr, 6,
                spec.get("resources_note",
                         "外链为公开页面，核对日期见说明；如打不开，把资料名当关键词搜索即可。本地链接需要资源与工作簿同目录。"),
                font_obj=font(9, False, INK_SOFT), fill_color=PAPER, align=LEFT)
    link_write(ws, nr + 1, 1, "→ 打开本地附件目录（离线快照 / 来源 URL）",
               sheet_name="附件目录", ref="A1", size=10, fill_color=GREEN,
               align=LEFT, border_obj=BORDER)


def human_size(n) -> str:
    try:
        n = int(n)
    except (TypeError, ValueError):
        return ""
    if n >= 1024 * 1024:
        return f"{n / 1024 / 1024:.1f} MB"
    if n >= 1024:
        return f"{n / 1024:.0f} KB"
    return f"{n} B"


def sheet_attachments(ws, spec, base_dir: Path):
    attachments = spec.get("attachments", [])
    last_col = 10
    sheet_top(ws, "附件目录",
              "agent 收集的真实资料：本地文件可点击打开；只保留 URL 的条目也给真实来源，不虚构离线文件。", last_col)
    set_widths(ws, {"A": 7, "B": 20, "C": 34, "D": 14, "E": 38, "F": 46, "G": 34, "H": 12, "I": 10, "J": 16})
    ws.sheet_properties.tabColor = "2F6B5E"
    write_header_row(ws, 4, ["编号", "模块", "标题", "类型", "本地文件（点击打开）",
                             "来源 URL（点击打开）", "用途 / 什么时候看", "获取日期", "大小", "状态"])
    offline = online = missing = 0
    for i, att in enumerate(attachments):
        r = 5 + i
        file_rel = att.get("file") or ""
        url = att.get("url") or ""
        file_abs = (base_dir / file_rel) if file_rel else None
        exists = bool(file_abs and file_abs.is_file() and file_abs.stat().st_size > 0)
        size = human_size(file_abs.stat().st_size) if exists else ""
        status = att.get("status") or ("离线可用" if exists else ("文件缺失" if file_rel else ("仅在线" if url else "待补充")))
        if exists and status == "仅在线":
            status = "离线可用"
        if exists:
            offline += 1
        elif file_rel:
            missing += 1
        elif url:
            online += 1
        bg = WHITE if i % 2 == 0 else ROW_ALT
        vals = [att.get("id", f"A{i+1}"), att.get("module", ""), att.get("title", ""),
                att.get("type", ""), "", "", att.get("use", ""), att.get("date", ""), size, status]
        for j, v in enumerate(vals, start=1):
            if j in (5, 6):
                continue
            c = ws.cell(r, j, v)
            c.border = BORDER
            c.font = font(9.5, bold=(j == 3), color=INK)
            c.alignment = CENTER if j in (1, 8, 9, 10) else LEFT
            c.fill = fill(bg)
            if j == 3 and isinstance(v, str):
                c.data_type = "s"
        if file_rel:
            if exists:
                link_write(ws, r, 5, file_rel, url=file_rel, size=9,
                           color="1F6B56", fill_color=bg, align=LEFT, border_obj=BORDER)
            else:
                c = ws.cell(r, 5, file_rel + "（缺失）")
                c.border = BORDER; c.font = font(9, False, RED_DEEP); c.fill = fill(RED); c.alignment = LEFT
        else:
            c = ws.cell(r, 5, "—")
            c.border = BORDER; c.font = font(9.5, color=INK_SOFT); c.fill = fill(bg); c.alignment = CENTER
        if url:
            link_write(ws, r, 6, url, url=url, size=8.5, color="1F4E8C",
                       fill_color=bg, align=LEFT, border_obj=BORDER)
        else:
            c = ws.cell(r, 6, "用户提供" if file_rel else "—")
            c.border = BORDER; c.font = font(9.5, color=INK_SOFT); c.fill = fill(bg); c.alignment = CENTER
        set_row(ws, r, fit_height([(att.get("title", ""), 34), (att.get("use", ""), 34),
                                   (url, 46), (file_rel, 38)], min_h=28))
    if not attachments:
        merge_write(ws, 5, 1, 5, 10, "暂无附件。可由 agent 按模块探索收集真实资料后填入 attachments（见 SKILL.md）。",
                    font_obj=font(10, False, INK_SOFT), fill_color=PAPER, align=LEFT)
        end_row = 5
    else:
        end_row = 4 + len(attachments)
        add_cond_equals(ws, f"J5:J{end_row}", "离线可用", bg=GREEN_MID, fg="1F6B56")
        add_cond_equals(ws, f"J5:J{end_row}", "仅在线", bg=AMBER, fg="8A4B12")
        add_cond_equals(ws, f"J5:J{end_row}", "文件缺失", bg=RED, fg=RED_DEEP)
    sr = end_row + 2
    merge_write(ws, sr, 1, sr, 10,
                f"统计：共 {len(attachments)} 条 ｜ 离线可用 {offline} ｜ 仅在线 {online} ｜ 文件缺失 {missing}。"
                "每条都记录来源 URL 与获取日期；‘仅在线’表示未保存本地快照，可点来源 URL。",
                font_obj=font(9.5, False, INK_SOFT), fill_color=PAPER, align=LEFT)
    ws.freeze_panes = "A5"


def sheet_review(ws, spec):
    sheet_top(ws, "10 复盘",
              "错题不是丢人，是下一次不踩坑的地图；每做完一轮就把卡点记在这里。", 8)
    set_widths(ws, {"A": 12, "B": 10, "C": 18, "D": 32, "E": 14, "F": 36, "G": 30, "H": 12})
    ws.sheet_properties.tabColor = "8C6B9E"
    write_header_row(ws, 4, ["日期", "来源", "模块", "错题 / 卡点", "原因", "正确理解", "下次怎么避免", "复习日期"])
    for i in range(12):
        r = 5 + i
        for j in range(1, 9):
            c = ws.cell(r, j)
            c.border = BORDER
            c.font = font(9.5, color=INK)
            c.alignment = LEFT
            c.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        set_row(ws, r, 28)
    add_list_validation(ws, "B5:B16", ["前测", "后测", "实战", "图表", "其他"])
    add_list_validation(ws, "E5:E16", ["概念不清", "操作不熟", "粗心", "没看懂", "其他"])
    nr = 18
    merge_write(ws, nr, 1, nr, 8, "复盘三问", font_obj=font(12, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    prompts = [
        "1. 我是哪一步卡住的：不知道概念、不会写公式，还是没看清题目要求？",
        "2. 正确的理解是什么？能不能用自己的话给一个例子？",
        "3. 下次遇到类似情况，我的第一步动作是什么？",
    ]
    for i, p in enumerate(prompts):
        merge_write(ws, nr + 1 + i, 1, nr + 1 + i, 8, p,
                    font_obj=font(10, False, INK), fill_color=PAPER, align=LEFT)
        set_row(ws, nr + 1 + i, 24)


def sheet_dashboard(ws, spec):
    modules = [m["name"] for m in spec["modules"]]
    last_col = 16
    sheet_top(ws, "11 仪表盘",
              "自动汇总「01 学习路线」「02 诊断自测」「03 盲区地图」「09 后测」：先完成前测/后测，数字才有意义。", last_col)
    set_widths(ws, {"A": 2, **{chr(ord("B") + i): 8.5 for i in range(0, 15)}})
    ws.sheet_properties.tabColor = "1F6B56"

    n_pre = len(spec["pretest"])
    pre_end = 4 + n_pre
    # KPI cards: 4 cards in B:C / E:F / H:I / K:L
    cards = [
        ("学习进度", "=IFERROR(COUNTIF('01 学习路线'!$G$5:$G$10,\"已完成\")/COUNTA('01 学习路线'!$G$5:$G$10),0)", "0%", GREEN, "1F6B56"),
        ("前测正确率", f'=IFERROR(COUNTIF(\'02 诊断自测\'!$I$5:$I${pre_end},"✓")/COUNTA(\'02 诊断自测\'!$B$5:$B${pre_end}),0)', "0%", AMBER, "8A4B12"),
        ("后测正确率", f'=IFERROR(COUNTIF(\'09 后测\'!$I$5:$I${pre_end},"✓")/COUNTA(\'09 后测\'!$B$5:$B${pre_end}),0)', "0%", GREEN, "1F6B56"),
        ("提升", f'=IF(COUNTIF(\'09 后测\'!$H$5:$H${pre_end},"<>")=0,"—",COUNTIF(\'09 后测\'!$I$5:$I${pre_end},"✓")/COUNTA(\'09 后测\'!$B$5:$B${pre_end})-COUNTIF(\'02 诊断自测\'!$I$5:$I${pre_end},"✓")/COUNTA(\'02 诊断自测\'!$B$5:$B${pre_end}))', "+0%;-0%;0%", BLUE, "1F4E8C"),
    ]
    for idx, (label, formula, fmt, bg, fg) in enumerate(cards):
        c0 = 2 + idx * 3
        merge_write(ws, 4, c0, 4, c0 + 1, label, font_obj=font(9.5, True, fg), fill_color=bg, align=CENTER)
        merge_write(ws, 5, c0, 6, c0 + 1, formula, font_obj=font(18, True, fg), fill_color=bg, align=CENTER)
        ws.cell(5, c0).number_format = fmt
        set_row(ws, 4, 20); set_row(ws, 5, 26); set_row(ws, 6, 22)

    merge_write(ws, 8, 2, 8, 16, "下一步建议", font_obj=font(11, True, WHITE), fill_color=INK, align=LEFT)
    suggestion = (
        f'=IF(COUNTA(\'02 诊断自测\'!$H$5:$H${pre_end})=0,"先做「02 诊断自测」：15 道题摸清盲区。",'
        f'IF(COUNTIF(\'03 盲区地图\'!$E$6:$E${5+len(modules)},"盲区")>0,'
        f'"优先补「03 盲区地图」标红的模块，再去「01 学习路线」学习。",'
        f'IF(COUNTIF(\'01 学习路线\'!$G$5:$G$10,"已完成")<{len(modules)},'
        f'"按「01 学习路线」继续学习并完成「05 实战练习」。",'
        f'IF(COUNTIF(\'09 后测\'!$H$5:$H${pre_end},"<>")=0,"去做「09 后测」检验效果。",'
        f'"看「03 盲区地图」和「10 复盘」，针对性二刷薄弱点。"))))'
    )
    merge_write(ws, 9, 2, 10, 16, suggestion, font_obj=font(10.5, False, INK),
                fill_color=GREEN, align=LEFT)
    set_row(ws, 9, 24); set_row(ws, 10, 24)

    merge_write(ws, 12, 2, 12, 4, "模块正确率（前测 vs 后测）",
                font_obj=font(10, True, INK), fill_color=None, align=LEFT, border_obj=None)
    merge_write(ws, 12, 6, 12, 7, "学习状态", font_obj=font(10, True, INK),
                fill_color=None, align=LEFT, border_obj=None)
    write_header_row(ws, 13, ["模块", "前测", "后测"], start_col=2)
    for i, name in enumerate(modules):
        r = 14 + i
        c = ws.cell(r, 2, name)
        c.font = font(9.5, True, INK); c.border = BORDER; c.alignment = LEFT
        c.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        pre_f = (f'=IFERROR(COUNTIFS(\'02 诊断自测\'!$B$5:$B${pre_end},$B{r},'
                 f'\'02 诊断自测\'!$I$5:$I${pre_end},"✓")/COUNTIF(\'02 诊断自测\'!$B$5:$B${pre_end},$B{r}),0)')
        post_f = (f'=IFERROR(COUNTIFS(\'09 后测\'!$B$5:$B${pre_end},$B{r},'
                  f'\'09 后测\'!$I$5:$I${pre_end},"✓")/COUNTIF(\'09 后测\'!$B$5:$B${pre_end},$B{r}),0)')
        for j, f in ((3, pre_f), (4, post_f)):
            cc = ws.cell(r, j, f)
            cc.number_format = "0%"; cc.font = font(9.5, color=INK)
            cc.alignment = CENTER; cc.border = BORDER
            cc.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        set_row(ws, r, 22)
    ws.conditional_formatting.add(f"C14:D{13+len(modules)}",
                                  CellIsRule(operator="greaterThanOrEqual", formula=["0.8"],
                                             fill=fill(GREEN_MID)))
    ws.conditional_formatting.add(f"C14:D{13+len(modules)}",
                                  CellIsRule(operator="lessThan", formula=["0.5"],
                                             fill=fill(RED)))

    for j, h in enumerate(["状态", "数量"], start=6):
        c = ws.cell(13, j, h); c.font = font(10, True, WHITE); c.fill = fill(INK)
        c.alignment = CENTER; c.border = BORDER
    for i, status in enumerate(["已完成", "学习中", "未开始"]):
        r = 14 + i
        c = ws.cell(r, 6, status); c.font = font(9.5, color=INK); c.border = BORDER
        c.alignment = LEFT; c.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        c2 = ws.cell(r, 7, f"=COUNTIF('01 学习路线'!$G$5:$G$10,F{r})")
        c2.font = font(9.5, True, INK); c2.border = BORDER; c2.alignment = CENTER
        c2.fill = fill(WHITE if i % 2 == 0 else ROW_ALT)
        set_row(ws, r, 22)
    c = ws.cell(17, 6, "盲区模块"); c.font = font(9.5, color=INK); c.border = BORDER
    c.alignment = LEFT; c.fill = fill(PAPER)
    c2 = ws.cell(17, 7, f'=COUNTIF(\'03 盲区地图\'!$E$6:$E${5+len(modules)},"盲区")')
    c2.font = font(9.5, True, RED_DEEP); c2.border = BORDER; c2.alignment = CENTER
    c2.fill = fill(PAPER)

    # Bar: pre vs post by module
    bar = BarChart()
    bar.type = "col"
    bar.style = 10
    bar.title = "前测 vs 后测：模块正确率"
    bar.y_axis.title = "正确率"
    bar.y_axis.numFmt = "0%"
    bar.y_axis.scaling.min = 0
    bar.y_axis.scaling.max = 1
    data = Reference(ws, min_col=3, max_col=4, min_row=13, max_row=13 + len(modules))
    cats = Reference(ws, min_col=2, min_row=14, max_row=13 + len(modules))
    bar.add_data(data, titles_from_data=True)
    bar.set_categories(cats)
    _color_series(bar, area=True)
    bar.height = 8.5
    bar.width = 16
    ws.add_chart(bar, "B22")

    # Radar: post-test accuracy
    radar = RadarChart()
    radar.type = "marker"
    radar.style = 10
    radar.title = "后测：模块正确率雷达"
    rdata = Reference(ws, min_col=4, min_row=13, max_row=13 + len(modules))
    rcats = Reference(ws, min_col=2, min_row=14, max_row=13 + len(modules))
    radar.add_data(rdata, titles_from_data=True)
    radar.set_categories(rcats)
    radar.y_axis.scaling.min = 0
    radar.y_axis.scaling.max = 1
    _color_series(radar, area=False)
    radar.height = 8.5
    radar.width = 14
    ws.add_chart(radar, "N22")

    # Doughnut: module status
    dough = DoughnutChart()
    dough.title = "学习状态分布（模块数）"
    ddata = Reference(ws, min_col=7, min_row=13, max_row=16)
    dcats = Reference(ws, min_col=6, min_row=14, max_row=16)
    dough.add_data(ddata, titles_from_data=True)
    dough.set_categories(dcats)
    dough.dataLabels = DataLabelList()
    dough.dataLabels.showPercent = True
    dough.legend.position = "r"
    dough.height = 7
    dough.width = 12
    ws.add_chart(dough, "B40")

    merge_write(ws, 52, 2, 52, 16,
                "口径：前测/后测各 15 题；正确率 = ✓ 的题数 ÷ 题目总数；学习进度 = 状态为「已完成」的模块数 ÷ 模块总数。",
                font_obj=font(9, False, INK_SOFT), fill_color=PAPER, align=LEFT)
    set_row(ws, 52, 22)


def sheet_answers(ws, spec):
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = "666666"
    write_header_row(ws, 1, ["题号", "模块", "答案", "解析", "类型", "预期值", "容差", "备注"])
    row = 2
    for q in spec["pretest"]:
        vals = [q.get("id", ""), q.get("module", ""), q.get("answer", ""),
                q.get("explain", ""), "pre", None, None, ""]
        for j, v in enumerate(vals, start=1):
            ws.cell(row, j, v)
        row += 1
    for q in spec["posttest"]:
        vals = [q.get("id", ""), q.get("module", ""), q.get("answer", ""),
                q.get("explain", ""), "post", None, None, ""]
        for j, v in enumerate(vals, start=1):
            ws.cell(row, j, v)
        row += 1
    # row currently = 1 + n_pre + n_post + 1 = 32 for 15+15; header at 33, tasks at 34
    assert row == 32, f"unexpected answers layout row={row}"
    write_header_row(ws, 33, ["任务编号", "", "", "说明", "类型", "预期值", "容差", "格式"])
    for i, task in enumerate(spec["practice"]["tasks"]):
        r = 34 + i
        vals = [task.get("id", i + 1), "", "", task.get("hint", ""), task.get("type", "number"),
                task.get("expected"), task.get("tolerance", 0), task.get("number_format", "")]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(r, j, v)
            c.font = font(9.5, color=INK)
            c.alignment = LEFT
            c.border = BORDER
        if isinstance(task.get("expected"), (int, float)):
            ws.cell(r, 6).number_format = task.get("number_format", "General")
    for col, w in {"A": 10, "B": 22, "C": 8, "D": 60, "E": 8, "F": 16, "G": 8, "H": 14}.items():
        ws.column_dimensions[col].width = w
    ws.sheet_state = "hidden"


def build(spec: dict, out_path: Path) -> Path:
    wb = Workbook()
    ws_cover = wb.active
    ws_cover.title = "00 开始"

    poster = spec.get("poster") or {}
    poster_path = None
    poster_ok = False
    if poster.get("file") and XLImage is not None:
        p = out_path.parent / poster["file"]
        if p.is_file():
            poster_ok = True
            poster_path = p
        else:
            print(f"[warn] poster file not found, skipping 一页看懂 sheet: {p}")
    elif poster.get("file") and XLImage is None:
        print("[warn] Pillow not installed, skipping optional poster sheet")
    ws_poster = wb.create_sheet("一页看懂") if poster_ok else None

    ws_road = wb.create_sheet("01 学习路线")
    ws_pre = wb.create_sheet("02 诊断自测")
    ws_blind = wb.create_sheet("03 盲区地图")
    ws_ref = wb.create_sheet("04 公式速查")
    ws_prac = wb.create_sheet("05 实战练习")
    ws_lab = wb.create_sheet("06 图表实验室")
    ws_con = wb.create_sheet("07 概念图解")
    ws_res = wb.create_sheet("08 资源链接")
    ws_att = wb.create_sheet("附件目录")
    ws_post = wb.create_sheet("09 后测")
    ws_review = wb.create_sheet("10 复盘")
    ws_dash = wb.create_sheet("11 仪表盘")
    ws_ans = wb.create_sheet("_答案")

    sheet_cover(ws_cover, spec, poster=poster if poster_ok else None)
    if poster_ok:
        sheet_poster(ws_poster, poster, poster_path)
    sheet_roadmap(ws_road, spec)
    sheet_test(ws_pre, spec, kind="pre")
    sheet_blindmap(ws_blind, spec)
    sheet_quickref(ws_ref, spec)
    sheet_practice(ws_prac, spec)
    sheet_chart_lab(ws_lab, spec)
    sheet_concepts(ws_con, spec)
    sheet_resources(ws_res, spec)
    sheet_attachments(ws_att, spec, out_path.parent)
    sheet_test(ws_post, spec, kind="post")
    sheet_review(ws_review, spec)
    sheet_dashboard(ws_dash, spec)
    sheet_answers(ws_ans, spec)

    wb.active = 0
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out_path)
    return out_path


def verify(out_path: Path):
    wb = load_workbook(out_path, data_only=False)
    sheets = wb.sheetnames
    charts = sum(len(ws._charts) for ws in wb.worksheets)
    hyperlinks = 0
    formulas = 0
    validations = 0
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.hyperlink is not None:
                    hyperlinks += 1
                if c.data_type == "f":
                    formulas += 1
        validations += len(ws.data_validations.dataValidation)
    print(f"[verify] sheets={len(sheets)} charts={charts} cell_hyperlinks={hyperlinks} "
          f"formulas={formulas} validations={validations}")
    print("[verify] " + " | ".join(sheets))
    return {"sheets": sheets, "charts": charts, "hyperlinks": hyperlinks,
            "formulas": formulas, "validations": validations}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build a learn-kit workbook from a JSON pack spec")
    ap.add_argument("spec", help="path to pack JSON")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--name", default=None, help="output xlsx filename")
    ap.add_argument("--verify", action="store_true", help="re-open and print verification counts")
    args = ap.parse_args(argv)
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    out_dir = Path(args.out)
    name = args.name or spec.get("output_name") or "learning-pack.xlsx"
    out_path = out_dir / name
    build(spec, out_path)
    size = out_path.stat().st_size / 1024
    print(f"[ok] built {out_path} ({size:.0f} KB)")
    if args.verify:
        verify(out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
