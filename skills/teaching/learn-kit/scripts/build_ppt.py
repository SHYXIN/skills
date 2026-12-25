#!/usr/bin/env python3
"""Build a native PowerPoint learning deck (.pptx) from a learn-kit spec via OfficeCLI.

A fuller 20-slide course deck derived from the same 学习包配置.json used by the
Excel pack and Word handbook: cover, learning loop, module roadmap, one slide
per module, concept flows/quadrants, charts, practice tasks, quick reference,
resources, two quiz pages, review plan and closing. Editable native slides,
shapes and charts; no openpyxl.

Usage:
  python build_ppt.py 学习包配置.json --out <dir> [--name <标题>-汇报.pptx]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OFFICECLI = shutil.which("officecli") or "officecli"

FONT = "Microsoft YaHei"
BG_DARK = "0B1220"
BG_LIGHT = "F7F9FC"
WHITE = "FFFFFF"
INK = "0F172A"
MUTED = "5B6778"
LINE = "D9E2EC"
TEAL = "0F766E"
TEAL_BRIGHT = "14B8A6"
AMBER = "D97706"
BLUE = "2563EB"
SOFT_TEAL = "E6F4F1"
SOFT_AMBER = "FEF3C7"
SOFT_BLUE = "EAF2FF"
DARK_CARD = "142033"
DARK_LINE = "243347"
LIGHT_TEXT = "E2E8F0"
DIM_TEXT = "94A3B8"
CARD_LINE = "E2E8F0"
ACCENTS = [TEAL_BRIGHT, AMBER, BLUE]


def cm(v) -> str:
    return f"{float(v):.2f}cm"


def clip(text, n=64) -> str:
    s = " ".join(str(text or "").split())
    return s if len(s) <= n else s[: max(1, n - 1)] + "…"


def _shape(slide: int, *, text=None, x, y, w, h, fill="none", line="none",
           geometry="rect", size=14, color=INK, bold=False, align="left",
           valign="center", margin="0.03cm", name=None) -> dict:
    props = {
        "x": cm(x), "y": cm(y), "width": cm(w), "height": cm(h),
        "geometry": geometry, "fill": fill, "line": line, "font": FONT,
        "size": f"{size}pt", "color": color, "align": align,
        "valign": valign, "margin": margin,
    }
    if bold:
        props["bold"] = "true"
    if text is not None:
        props["text"] = str(text)
    if name:
        props["name"] = name
    return {"command": "add", "parent": f"/slide[{slide}]", "type": "shape", "props": props}


def _slide(bg: str) -> dict:
    return {"command": "add", "parent": "/", "type": "slide", "props": {"background": bg}}


def _header(ops: list[dict], slide: int, title: str, subtitle: str | None = None) -> None:
    ops.append(_shape(slide, x=1.45, y=1.10, w=0.20, h=0.95, fill=TEAL))
    ops.append(_shape(slide, text=clip(title, 30), x=1.95, y=0.78, w=30.2, h=1.50,
                      size=27, bold=True, color=INK, fill="none"))
    if subtitle:
        ops.append(_shape(slide, text=clip(subtitle, 88), x=1.98, y=2.05, w=30.0, h=0.75,
                          size=11, color=MUTED, fill="none"))


def _footer(ops: list[dict], slide: int, title: str, n: int) -> None:
    ops.append(_shape(slide, text=f"{title} · 学习汇报", x=1.55, y=17.82, w=20.0, h=0.55,
                      size=9, color=MUTED, fill="none"))
    ops.append(_shape(slide, text=f"{n:02d}", x=30.2, y=17.82, w=1.8, h=0.55,
                      size=9, color=MUTED, align="right", fill="none"))


def _card(ops: list[dict], slide: int, *, x, y, w, h, fill=WHITE, line=CARD_LINE,
          accent=None, geometry="roundRect") -> None:
    ops.append(_shape(slide, x=x, y=y, w=w, h=h, fill=fill, line=line, geometry=geometry))
    if accent:
        ops.append(_shape(slide, x=x, y=y, w=0.20, h=h, fill=accent))


def _spread(n: int, k: int) -> list[int]:
    if n <= 0:
        return []
    if n <= k:
        return list(range(n))
    return sorted({round(i * (n - 1) / (k - 1)) for i in range(k)})


def _flow_cards(ops: list[dict], slide: int, steps: list[dict], *, title: str,
                subtitle: str, callout: str | None = None) -> None:
    _header(ops, slide, title, subtitle)
    steps = steps[:6]
    n = len(steps)
    gap = 0.45
    margin = 1.35
    w = (33.8 - 2 * margin - (n - 1) * gap) / max(1, n)
    for i, st in enumerate(steps):
        x = margin + i * (w + gap)
        y, h = 4.45, 8.15
        accent = ACCENTS[i % 3]
        _card(ops, slide, x=x, y=y, w=w, h=h, fill=WHITE, line=LINE)
        ops.append(_shape(slide, x=x + 0.26, y=y + 0.28, w=0.55, h=0.55, fill=accent, geometry="ellipse"))
        ops.append(_shape(slide, text=f"{i+1:02d}", x=x + 0.33, y=y + 0.35, w=0.46, h=0.48,
                          size=8, bold=True, color=WHITE, align="center", fill="none"))
        ops.append(_shape(slide, text=clip(st.get("title", ""), 14), x=x + 0.26, y=y + 1.08, w=w - 0.48, h=1.25,
                          size=14, bold=True, color=INK, valign="top", fill="none"))
        ops.append(_shape(slide, text=clip(st.get("desc", ""), 54), x=x + 0.26, y=y + 2.55, w=w - 0.48, h=4.9,
                          size=10.5, color=MUTED, valign="top", fill="none"))
    if callout:
        ops.append(_shape(slide, x=1.4, y=13.55, w=31.0, h=1.7, fill=SOFT_TEAL, line=LINE, geometry="roundRect"))
        ops.append(_shape(slide, text=clip(callout, 68), x=1.7, y=13.78, w=30.4, h=1.25,
                          size=14, bold=True, color=TEAL, align="center", fill="none"))


def _module_slide(ops: list[dict], slide: int, m: dict, idx: int, total: int) -> None:
    title = f"{m.get('id', f'M{idx+1}')} · {m.get('name', '')}"
    goal = m.get("goal", "")
    subtitle = f"学完能做到：{clip(goal, 66)} · {m.get('minutes', '')} 分钟"
    _header(ops, slide, title, subtitle)
    topics = (m.get("topics") or [])[:6]
    for j, topic in enumerate(topics):
        col, row = j % 2, j // 2
        x = 1.45 + col * 15.75
        y = 4.35 + row * 2.85
        w, h = 15.0, 2.55
        _card(ops, slide, x=x, y=y, w=w, h=h, fill=WHITE, line=LINE)
        ops.append(_shape(slide, x=x + 0.38, y=y + 0.52, w=0.22, h=0.22,
                          fill=ACCENTS[(idx + j) % 3], geometry="ellipse"))
        ops.append(_shape(slide, text=clip(topic, 46), x=x + 0.82, y=y + 0.18, w=w - 1.15, h=2.15,
                          size=12, color=INK, valign="center", fill="none"))
    _card(ops, slide, x=1.45, y=13.55, w=30.75, h=2.15, fill=SOFT_TEAL, line=LINE)
    ops.append(_shape(slide, text="动手任务", x=1.85, y=13.78, w=6.0, h=0.55,
                      size=10, bold=True, color=TEAL, fill="none"))
    ops.append(_shape(slide, text=clip(m.get("practice", ""), 88), x=1.85, y=14.35, w=29.9, h=1.15,
                      size=11.5, color=INK, fill="none"))


def _chart_slide(ops: list[dict], slide: int, title: str, chart: dict, chart_type: str) -> None:
    _header(ops, slide, title, "先看极值，再看差距；图比表格更快暴露差异。")
    rows = chart.get("rows") or []
    headers = chart.get("headers") or ["类别", "数值"]
    pairs = [(str(r[0]), r[1]) for r in rows if isinstance(r, (list, tuple)) and len(r) >= 2]
    if pairs:
        try:
            hi = max(pairs, key=lambda p: float(p[1]))
            lo = min(pairs, key=lambda p: float(p[1]))
        except Exception:
            hi, lo = pairs[0], pairs[-1]
        facts = [
            ("对比对象", f"{len(pairs)} 个"),
            ("最高", f"{hi[0]} · {hi[1]}"),
            ("最低", f"{lo[0]} · {lo[1]}"),
            ("读图提示", "先找极值，再看差距"),
        ]
        for i, (label, value) in enumerate(facts):
            y = 4.65 + i * 2.75
            _card(ops, slide, x=1.45, y=y, w=9.65, h=2.25, fill=WHITE, line=LINE)
            ops.append(_shape(slide, text=label, x=1.75, y=y + 0.28, w=8.8, h=0.55,
                              size=9.5, color=MUTED, fill="none"))
            ops.append(_shape(slide, text=clip(value, 20), x=1.75, y=y + 0.85, w=8.8, h=1.0,
                              size=15, bold=True, color=INK, fill="none"))
    series = headers[1] if len(headers) > 1 else "数值"
    data = series + ":" + ",".join(str(v) for _, v in pairs)
    cats = ",".join(name for name, _ in pairs)
    props = {
        "chartType": chart_type, "data": data, "categories": cats,
        "title": clip(chart.get("title", title), 24),
        "x": cm(12.25), "y": cm(4.45), "width": cm(19.65), "height": cm(12.0),
    }
    if chart_type == "pie":
        props.update({"colors": "14B8A6,F59E0B,3B82F6,8B5CF6,D97706,0EA5E9",
                      "legend": "right", "dataLabels": "percent"})
    else:
        props.update({"colors": TEAL_BRIGHT, "legend": "none", "dataLabels": "value", "gapwidth": "80"})
    ops.append({"command": "add", "parent": f"/slide[{slide}]", "type": "chart", "props": props})


def _task_slide(ops: list[dict], slide: int, practice: dict, practice_title: str) -> None:
    dataset = practice.get("dataset_name", "练习数据")
    rows = practice.get("rows") or []
    cols = practice.get("columns") or []
    tasks = (practice.get("tasks") or [])[:6]
    _header(ops, slide, f"实战练习：{practice_title}",
            f"{dataset} · {len(rows)} 行 × {len(cols)} 列 · {len(practice.get('tasks') or [])} 个任务")
    for i, t in enumerate(tasks):
        col, row = i % 2, i // 2
        x = 1.45 + col * 15.75
        y = 4.35 + row * 3.15
        w, h = 15.0, 2.85
        _card(ops, slide, x=x, y=y, w=w, h=h, fill=WHITE, line=LINE, accent=ACCENTS[i % 3])
        ops.append(_shape(slide, text=t.get("id", f"T{i+1}"), x=x + 0.55, y=y + 0.22, w=2.3, h=0.55,
                          size=10, bold=True, color=ACCENTS[i % 3], fill="none"))
        ops.append(_shape(slide, text=clip(t.get("task", ""), 34), x=x + 0.55, y=y + 0.78, w=w - 0.85, h=1.1,
                          size=12.5, bold=True, color=INK, fill="none"))
        ops.append(_shape(slide, text=clip(t.get("hint", ""), 42), x=x + 0.55, y=y + 1.9, w=w - 0.85, h=0.72,
                          size=9.5, color=MUTED, fill="none"))
    _card(ops, slide, x=1.45, y=14.35, w=30.75, h=1.8, fill=SOFT_TEAL, line=LINE)
    ops.append(_shape(slide, text="完整数据表、自动判定与答案见 Word 学习手册 / Excel 学习包；先独立完成，再核对答案。",
                      x=1.85, y=14.62, w=29.9, h=1.25, size=12, color=TEAL, align="center", fill="none"))


def _quickref_slide(ops: list[dict], slide: int, formulas: list[dict], quickref_title: str) -> None:
    items = formulas[:6]
    _header(ops, slide, f"速查：{quickref_title}", f"先记住量和换算，再回到操作；共 {len(formulas)} 条，这里挑最常用的 6 条。")
    for i, f in enumerate(items):
        col, row = i % 2, i // 2
        x = 1.45 + col * 15.75
        y = 4.35 + row * 3.15
        w, h = 15.0, 2.85
        _card(ops, slide, x=x, y=y, w=w, h=h, fill=WHITE, line=LINE)
        ops.append(_shape(slide, text=clip(f.get("name", ""), 18), x=x + 0.5, y=y + 0.22, w=w - 0.8, h=0.85,
                          size=13.5, bold=True, color=INK, fill="none"))
        ops.append(_shape(slide, text=clip(f.get("usage", ""), 22), x=x + 0.5, y=y + 1.05, w=w - 0.8, h=0.55,
                          size=9.5, color=TEAL, bold=True, fill="none"))
        syntax = clip(f.get("syntax", ""), 46)
        ops.append(_shape(slide, text=syntax, x=x + 0.5, y=y + 1.62, w=w - 0.8, h=1.0,
                          size=10.5, color=MUTED, valign="top", fill="none"))
    _card(ops, slide, x=1.45, y=14.35, w=30.75, h=1.8, fill=SOFT_AMBER, line=LINE)
    ops.append(_shape(slide, text=f"完整 {len(formulas)} 条速查见 Word 学习手册与 Excel 速查表。",
                      x=1.85, y=14.62, w=29.9, h=1.25, size=12, color=AMBER, align="center", fill="none"))


def _resources_slide(ops: list[dict], slide: int, resources: list[dict]) -> None:
    items = resources[:8]
    _header(ops, slide, f"资源链接（共 {len(resources)} 条）", "先读官方文档，再用教程与练习巩固；完整清单见 Word 手册 / Excel 资源表。")
    for i, r in enumerate(items):
        col, row = i % 2, i // 2
        x = 1.45 + col * 15.75
        y = 4.30 + row * 3.05
        w, h = 15.0, 2.72
        _card(ops, slide, x=x, y=y, w=w, h=h, fill=WHITE, line=LINE)
        ops.append(_shape(slide, text=clip(r.get("module", ""), 16), x=x + 0.45, y=y + 0.12, w=w - 0.75, h=0.55,
                          size=8.5, color=TEAL, bold=True, fill="none"))
        ops.append(_shape(slide, text=clip(r.get("name", ""), 32), x=x + 0.45, y=y + 0.65, w=w - 0.75, h=0.65,
                          size=10.5, bold=True, color=INK, fill="none"))
        meta = f"{clip(r.get('type', ''), 12)} · {clip(r.get('use', ''), 26)}"
        ops.append(_shape(slide, text=clip(meta, 42), x=x + 0.45, y=y + 1.35, w=w - 0.75, h=0.55,
                          size=9, color=MUTED, fill="none"))
        ops.append(_shape(slide, text=clip(r.get("url", ""), 60), x=x + 0.45, y=y + 1.90, w=w - 0.75, h=0.55,
                          size=8, color=BLUE, fill="none"))


def _quiz_slide(ops: list[dict], slide: int, pre: list[dict], picks: list[int], page: int, total_pages: int) -> None:
    _header(ops, slide, f"课堂小测 {page}：{len(picks)} 个问题", "先独立作答，再翻到手册或答案页核对。")
    for i, idx in enumerate(picks):
        q = pre[idx]
        y = 4.65 + i * 4.15
        _card(ops, slide, x=1.45, y=y, w=31.0, h=3.55, fill=WHITE, line=LINE)
        ops.append(_shape(slide, x=1.75, y=y + 0.45, w=1.15, h=1.15, fill=SOFT_TEAL,
                          line=TEAL, geometry="ellipse"))
        ops.append(_shape(slide, text=q.get("id", f"Q{idx+1}"), x=1.82, y=y + 0.70, w=1.0, h=0.6,
                          size=10, bold=True, color=TEAL, align="center", fill="none"))
        ops.append(_shape(slide, text=clip(q.get("question", ""), 54), x=3.15, y=y + 0.30, w=25.8, h=1.25,
                          size=14, bold=True, color=INK, fill="none"))
        opts = q.get("options") or {}
        opt_line = "   ".join(f"{k}. {clip(v, 24)}" for k, v in sorted(opts.items()))
        ops.append(_shape(slide, text=clip(opt_line, 120), x=3.15, y=y + 1.55, w=26.0, h=1.45,
                          size=10.5, color=MUTED, valign="top", fill="none"))
        ops.append(_shape(slide, text=f"答案：{q.get('answer', '')}", x=29.35, y=y + 0.45, w=2.5, h=0.8,
                          size=10, bold=True, color=AMBER, align="right", fill="none"))


def build_ops(spec: dict) -> tuple[list[dict], list[dict]]:
    title = spec.get("title", "学习汇报")
    subtitle = spec.get("subtitle", "")
    desc = spec.get("description", "")
    modules = spec.get("modules") or []
    pre = spec.get("pretest") or []
    post = spec.get("posttest") or []
    concepts = spec.get("concept_diagrams") or []
    charts = (spec.get("chart_lab") or {}).get("charts") or []
    practice = spec.get("practice") or {}
    formulas = spec.get("formulas") or []
    resources = spec.get("resources") or []
    practice_title = practice.get("title", "任务清单")
    quickref_title = spec.get("quickref_title", "公式速查")

    slides = [_slide(BG_DARK)] + [_slide(BG_LIGHT) for _ in range(18)] + [_slide(BG_DARK)]
    by_slide: list[list[dict]] = [[] for _ in range(len(slides) + 1)]

    # 1. Cover
    s = by_slide[1]
    s.append(_shape(1, x=1.8, y=2.1, w=0.16, h=1.15, fill=TEAL_BRIGHT))
    s.append(_shape(1, text="LEARN-KIT · 学习汇报", x=2.25, y=2.15, w=14, h=0.8,
                    size=12, bold=True, color=TEAL_BRIGHT, fill="none"))
    s.append(_shape(1, text=title, x=1.75, y=4.0, w=30.2, h=2.8, size=42, bold=True,
                    color=WHITE, fill="none"))
    s.append(_shape(1, text=clip(subtitle, 70), x=1.8, y=7.55, w=29.8, h=2.0,
                    size=16, color="CBD5E1", valign="top", fill="none"))
    if desc:
        s.append(_shape(1, text=clip(desc, 100), x=1.8, y=9.2, w=29.5, h=1.5,
                        size=11, color=DIM_TEXT, valign="top", fill="none"))
    chips = [f"{len(modules)} 个模块", f"{len(pre)} 题前测 / {len(post)} 题后测", "轻量速通"]
    xs = [1.8, 11.9, 24.4]
    ws = [9.0, 11.3, 7.3]
    for i, (x, w) in enumerate(zip(xs, ws)):
        s.append(_shape(1, x=x, y=11.2, w=w, h=1.75, fill=DARK_CARD, line=DARK_LINE, geometry="roundRect"))
        s.append(_shape(1, text=chips[i], x=x + 0.25, y=11.45, w=w - 0.5, h=1.2,
                        size=12, bold=True, color=LIGHT_TEXT, align="center", fill="none"))
    s.append(_shape(1, text="先测 → 看盲区 → 按路线学 → 实战 → 后测 → 复盘",
                    x=1.8, y=14.2, w=29.0, h=0.8, size=12, color=DIM_TEXT, fill="none"))
    s.append(_shape(1, x=1.8, y=15.55, w=3.0, h=0.08, fill=TEAL_BRIGHT))
    s.append(_shape(1, text="Learn-Kit · OfficeCLI 生成", x=1.8, y=16.75, w=18, h=0.6,
                    size=9, color="64748B", fill="none"))

    # 2. Learning loop
    loop = next((c for c in concepts if c.get("kind") == "flow" and "学习闭环" in str(c.get("title", ""))), None)
    if loop:
        _flow_cards(by_slide[2], 2, loop.get("steps") or [], title="学习闭环：先测再学",
                    subtitle="每一步都留下书面记录，学完再回看前测与复盘。",
                    callout="先测定位盲区，再按路线补齐；实战、后测与复盘让进步可见。")
        _footer(by_slide[2], 2, title, 2)
    else:
        _header(by_slide[2], 2, "学习闭环", "先测 → 看盲区 → 按路线学 → 实战 → 后测 → 复盘")
        _footer(by_slide[2], 2, title, 2)

    # 3. Roadmap
    s = by_slide[3]
    _header(s, 3, f"学习路线：{len(modules)} 个模块", "按顺序补齐短板，每个模块都配了动手任务。")
    for i, m in enumerate(modules[:6]):
        col, row = i % 3, i // 3
        x = 1.35 + col * 10.75
        y = 4.45 + row * 6.35
        w, h = 10.0, 5.85
        accent = ACCENTS[i % 3]
        _card(s, 3, x=x, y=y, w=w, h=h, accent=accent)
        s.append(_shape(3, text=m.get("id", f"M{i+1}"), x=x + 0.55, y=y + 0.20, w=2.2, h=0.68,
                        size=11, bold=True, color=accent, fill="none"))
        s.append(_shape(3, text=clip(m.get("name", ""), 18), x=x + 0.55, y=y + 0.85, w=w - 0.85, h=1.05,
                        size=15, bold=True, color=INK, fill="none"))
        s.append(_shape(3, text=clip(m.get("goal", ""), 68), x=x + 0.55, y=y + 1.98, w=w - 0.85, h=3.1,
                        size=10.5, color=MUTED, valign="top", fill="none"))
        s.append(_shape(3, text=f"{m.get('minutes', '')} 分钟", x=x + 0.55, y=y + 5.0, w=w - 0.85, h=0.62,
                        size=9, color=MUTED, fill="none"))
    _footer(s, 3, title, 3)

    # 4-9. Module deep dives
    for i, m in enumerate(modules[:6]):
        n = 4 + i
        _module_slide(by_slide[n], n, m, i, len(modules))
        _footer(by_slide[n], n, title, n)

    # 10. Concept flow (non-learning-loop)
    flows = [c for c in concepts if c.get("kind") == "flow" and "学习闭环" not in str(c.get("title", ""))]
    concept = (flows or [c for c in concepts if c.get("kind") == "flow"] or concepts or [{}])[0]
    _flow_cards(by_slide[10], 10, concept.get("steps") or [],
                title=f"关键概念：{concept.get('title', '核心概念')}",
                subtitle="把抽象概念拆成可讲清楚的步骤，顺着路径理解每一环。",
                callout="顺着这条路径，就能判断瓶颈在算力、显存还是带宽。")
    _footer(by_slide[10], 10, title, 10)

    # 11. Concept quadrants
    s = by_slide[11]
    quad = next((c for c in concepts if c.get("kind") == "quadrants"), None)
    if quad:
        _header(s, 11, f"关键概念：{quad.get('title', '四象限')}", "四个问题快速筛选：先容量，再带宽，再看算力。")
        items = (quad.get("items") or [])[:4]
        for i, it in enumerate(items):
            col, row = i % 2, i // 2
            x = 1.45 + col * 15.75
            y = 4.30 + row * 5.7
            w, h = 15.0, 5.05
            accent = ACCENTS[i % 3]
            _card(s, 11, x=x, y=y, w=w, h=h, accent=accent)
            s.append(_shape(11, text=f"0{i+1}", x=x + 0.55, y=y + 0.32, w=2.0, h=0.7,
                            size=13, bold=True, color=accent, fill="none"))
            s.append(_shape(11, text=clip(it.get("name", ""), 18), x=x + 0.55, y=y + 1.12, w=w - 0.9, h=1.2,
                            size=20, bold=True, color=INK, fill="none"))
            s.append(_shape(11, text=clip(it.get("desc", ""), 52), x=x + 0.55, y=y + 2.5, w=w - 0.9, h=2.0,
                            size=12, color=MUTED, valign="top", fill="none"))
    else:
        _header(s, 11, "关键概念", "先建立整体框架，再进入细节。")
    _footer(s, 11, title, 11)

    # 12. Column chart
    col_charts = [c for c in charts if c.get("kind") == "column"]
    chart = (col_charts or charts or [{}])[0]
    if chart:
        _chart_slide(by_slide[12], 12, clip(chart.get("title", "数据一眼看懂"), 28), chart, "column")
    else:
        _header(by_slide[12], 12, "数据一眼看懂", "把数据放在图上，差异一眼可见。")
    _footer(by_slide[12], 12, title, 12)

    # 13. Pie chart
    pie_charts = [c for c in charts if c.get("kind") == "pie"]
    pie = pie_charts[0] if pie_charts else (charts[1] if len(charts) > 1 else chart)
    if pie:
        _chart_slide(by_slide[13], 13, clip(pie.get("title", "整体构成"), 28), pie,
                     "pie" if pie is not chart or pie.get("kind") == "pie" else "column")
    else:
        _header(by_slide[13], 13, "整体构成", "看类别占比与结构。")
    _footer(by_slide[13], 13, title, 13)

    # 14. Practice tasks
    _task_slide(by_slide[14], 14, practice, practice_title)
    _footer(by_slide[14], 14, title, 14)

    # 15. Quick reference
    _quickref_slide(by_slide[15], 15, formulas, quickref_title)
    _footer(by_slide[15], 15, title, 15)

    # 16. Resources
    _resources_slide(by_slide[16], 16, resources)
    _footer(by_slide[16], 16, title, 16)

    # 17-18. Quiz pages
    six = _spread(len(pre), 6)
    for page, start in enumerate((0, 3), 1):
        picks = six[start:start + 3]
        n = 16 + page
        if not picks:
            picks = list(range(min(3, len(pre))))
        _quiz_slide(by_slide[n], n, pre, picks, page, 2)
        _footer(by_slide[n], n, title, n)

    # 19. Review plan
    s = by_slide[19]
    _header(s, 19, "把学习变成闭环", "用间隔复习把「看懂」变成「记住」和「会用」。")
    reviews = [
        ("Day 1", "学完当天", "回看前测错题 + 速查表"),
        ("Day 3", "3 天后", "重做实战任务 + 错题复盘"),
        ("Day 7", "7 天后", "后测错题 + 概念图解"),
        ("Day 14", "14 天后", "速查与资源快速回顾"),
    ]
    for i, (day, when, body) in enumerate(reviews):
        x = 1.4 + i * 7.95
        y, w, h = 4.65, 7.35, 8.1
        accent = ACCENTS[i % 3]
        _card(s, 19, x=x, y=y, w=w, h=h, fill=WHITE, line=LINE)
        s.append(_shape(19, x=x, y=y, w=w, h=0.16, fill=accent))
        s.append(_shape(19, text=day, x=x + 0.45, y=y + 0.50, w=w - 0.9, h=1.15,
                        size=22, bold=True, color=INK, fill="none"))
        s.append(_shape(19, text=when, x=x + 0.45, y=y + 1.75, w=w - 0.9, h=0.6,
                        size=10, color=MUTED, fill="none"))
        s.append(_shape(19, text=body, x=x + 0.45, y=y + 2.75, w=w - 0.9, h=3.9,
                        size=12, color=INK, valign="top", fill="none"))
    s.append(_shape(19, x=1.4, y=13.55, w=31.0, h=1.7, fill=SOFT_TEAL, line=LINE, geometry="roundRect"))
    s.append(_shape(19, text=f"现在开始：先做 {len(pre)} 题前测 → 按路线学习 → 用实战与复盘验证",
                    x=1.7, y=13.78, w=30.4, h=1.25, size=14, bold=True, color=TEAL, align="center", fill="none"))
    _footer(s, 19, title, 19)

    # 20. Closing
    s = by_slide[20]
    s.append(_shape(20, x=1.8, y=2.2, w=0.16, h=1.15, fill=TEAL_BRIGHT))
    s.append(_shape(20, text="开始你的第一轮学习循环", x=2.2, y=2.25, w=16, h=0.8,
                    size=12, bold=True, color=TEAL_BRIGHT, fill="none"))
    s.append(_shape(20, text="从一次自测开始", x=1.75, y=4.6, w=30.0, h=2.4, size=40, bold=True,
                    color=WHITE, fill="none"))
    s.append(_shape(20, text="先测 → 看盲区 → 按路线学 → 实战 → 后测 → 复盘",
                    x=1.8, y=7.8, w=30.0, h=1.2, size=17, color="CBD5E1", fill="none"))
    for label, x, w in [(f"{len(modules)} 个模块", 1.8, 8.2),
                        (f"{len(pre)} 题前测", 10.5, 8.2),
                        (f"{len(post)} 题后测", 19.2, 8.2)]:
        s.append(_shape(20, x=x, y=10.9, w=w, h=1.75, fill=DARK_CARD, line=DARK_LINE, geometry="roundRect"))
        s.append(_shape(20, text=label, x=x + 0.25, y=11.2, w=w - 0.5, h=1.15,
                        size=13, bold=True, color=LIGHT_TEXT, align="center", fill="none"))
    s.append(_shape(20, x=1.8, y=15.5, w=3.0, h=0.08, fill=TEAL_BRIGHT))
    s.append(_shape(20, text="Learn-Kit · OfficeCLI 生成", x=1.8, y=16.7, w=20, h=0.6,
                    size=9, color="64748B", fill="none"))
    return slides, by_slide


def _run(args: list[str], check=True):
    res = subprocess.run([OFFICECLI, *args], capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    if check and res.returncode != 0:
        raise RuntimeError(
            "officecli failed: officecli " + " ".join(args) +
            f"\n--- stdout ---\n{res.stdout}\n--- stderr ---\n{res.stderr}"
        )
    return res


def _batch(out_path: Path, ops: list[dict]):
    if not ops:
        return
    fd, name = tempfile.mkstemp(prefix="learnkit_ppt_", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(ops, f, ensure_ascii=False)
        _run(["batch", str(out_path), "--input", name, "--json"])
    finally:
        try:
            os.unlink(name)
        except OSError:
            pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build a PowerPoint learning deck from a learn-kit spec")
    ap.add_argument("spec", help="path to pack JSON")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--name", default=None, help="output pptx filename")
    args = ap.parse_args(argv)
    spec = json.loads(Path(args.spec).expanduser().read_text(encoding="utf-8"))
    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs = spec.get("outputs") or {}
    name = args.name or outputs.get("pptx") or f"{spec.get('title', '学习汇报')}-汇报.pptx"
    out_path = out_dir / name
    slides, by_slide = build_ops(spec)

    _run(["close", str(out_path)], check=False)
    try:
        if out_path.exists():
            out_path.unlink()
    except OSError:
        pass
    _run(["create", str(out_path)])
    _batch(out_path, slides)
    for i in range(1, len(slides) + 1):
        _batch(out_path, by_slide[i])
    _run(["close", str(out_path)])

    print(f"[ok] built {out_path} ({out_path.stat().st_size / 1024:.0f} KB)")
    val = _run(["validate", str(out_path)], check=False)
    print(val.stdout.strip().splitlines()[0] if val.stdout.strip() else "")
    issues = _run(["view", str(out_path), "issues"], check=False)
    lines = issues.stdout.strip().splitlines()
    print(lines[0] if lines else "")
    return 0 if val.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
