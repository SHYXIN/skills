#!/usr/bin/env python3
"""Render a Learning Blueprint as an editable PowerPoint lecture deck via OfficeCLI.

Usage: python renderers/render_ppt.py blueprints/01-gpu-memory.json --out dist [--name x.pptx]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OFFICECLI = shutil.which("officecli") or "officecli"
FONT = "Microsoft YaHei"
BG_DARK = "0B1220"
BG_LIGHT = "F7F9FC"
WHITE = "FFFFFF"
INK = "0F172A"
MUTED = "5B6778"
LINE = "D9E2EC"
CARD_LINE = "E2E8F0"
TEAL = "0F766E"
TEAL_BRIGHT = "14B8A6"
AMBER = "D97706"
BLUE = "2563EB"
SOFT_TEAL = "E6F4F1"
SOFT_AMBER = "FEF3C7"
DARK_CARD = "142033"
DARK_LINE = "243347"
LIGHT_TEXT = "E2E8F0"
DIM_TEXT = "94A3B8"
ACCENTS = [TEAL_BRIGHT, AMBER, BLUE]
PATTERN = {"concept": "概念理解", "procedure": "程序操作", "language": "语言表达",
           "problem_solving": "问题解决", "project": "项目实践", "mixed": "混合策略"}
PHASE = {"diagnostic": "诊断", "practice": "练习", "posttest": "后测", "transfer": "迁移"}
ACT = {"worked_example": "示例建模", "guided_practice": "引导练习", "independent_practice": "独立练习",
       "retrieval_practice": "提取练习", "explain_back": "讲给别人", "error_analysis": "错误分析",
       "performance_task": "表现任务", "reflection": "自省复盘", "project": "项目实践"}
KIND = {"single_choice": "单选", "multi_choice": "多选", "numeric": "数值", "short_answer": "简答",
        "structured": "结构化", "code": "代码", "rubric_task": "Rubric"}


def cm(v):
    return f"{float(v):.2f}cm"


def clip(text, n=72):
    s = " ".join(str(text or "").split())
    return s if len(s) <= n else s[: max(1, n - 1)] + "…"


def shape(slide, *, text=None, x, y, w, h, fill="none", line="none", geometry="rect",
          size=14, color=INK, bold=False, align="left", valign="center", margin="0.03cm"):
    props = {"x": cm(x), "y": cm(y), "width": cm(w), "height": cm(h), "geometry": geometry,
             "fill": fill, "line": line, "font": FONT, "size": f"{size}pt", "color": color,
             "align": align, "valign": valign, "margin": margin}
    if bold:
        props["bold"] = "true"
    if text is not None:
        props["text"] = str(text)
    return {"command": "add", "parent": f"/slide[{slide}]", "type": "shape", "props": props}


def slide(bg):
    return {"command": "add", "parent": "/", "type": "slide", "props": {"background": bg}}


def header(ops, slide_no, title, subtitle=None):
    ops.append(shape(slide_no, x=1.45, y=1.1, w=0.2, h=0.95, fill=TEAL))
    ops.append(shape(slide_no, text=clip(title, 30), x=1.95, y=0.78, w=30.2, h=1.5, size=27, bold=True))
    if subtitle:
        ops.append(shape(slide_no, text=clip(subtitle, 92), x=1.98, y=2.05, w=30.0, h=0.75,
                          size=11, color=MUTED))


def footer(ops, slide_no, title, n):
    ops.append(shape(slide_no, text=f"{title} · 学习蓝图", x=1.55, y=17.82, w=22, h=0.55,
                      size=9, color=MUTED))
    ops.append(shape(slide_no, text=f"{n:02d}", x=30.2, y=17.82, w=1.8, h=0.55, size=9,
                      color=MUTED, align="right"))


def card(ops, slide_no, *, x, y, w, h, fill=WHITE, line=CARD_LINE, accent=None):
    ops.append(shape(slide_no, x=x, y=y, w=w, h=h, fill=fill, line=line, geometry="roundRect"))
    if accent:
        ops.append(shape(slide_no, x=x, y=y, w=0.2, h=h, fill=accent))


def build_ops(bp):
    title = bp.get("title", "学习蓝图")
    summary = bp.get("summary", "")
    nodes = bp.get("nodes", [])
    items = bp.get("items", [])
    activities = bp.get("activities", [])
    sources = bp.get("sources", [])
    n_nodes = len(nodes)
    slides = [slide(BG_DARK)] + [slide(BG_LIGHT) for _ in range(n_nodes + 4)] + [slide(BG_DARK)]
    by = [[] for _ in range(len(slides) + 1)]

    # 1 cover
    s = by[1]
    s.append(shape(1, x=1.8, y=2.1, w=0.16, h=1.15, fill=TEAL_BRIGHT))
    s.append(shape(1, text="LEARN KIT · 学习蓝图 · 学习蓝图", x=2.25, y=2.15, w=16, h=0.8,
                   size=12, bold=True, color=TEAL_BRIGHT))
    s.append(shape(1, text=title, x=1.75, y=4.0, w=30.2, h=2.8, size=40, bold=True, color=WHITE))
    s.append(shape(1, text=clip(summary, 82), x=1.8, y=7.55, w=29.8, h=2.2, size=15,
                   color="CBD5E1", valign="top"))
    chips = [f"{n_nodes} 个能力节点", f"{len(items)} 套评估题", f"{len(activities)} 个学习活动"]
    for i, (x, w) in enumerate(zip([1.8, 12.2, 23.0], [9.5, 9.6, 8.0])):
        s.append(shape(1, x=x, y=11.4, w=w, h=1.75, fill=DARK_CARD, line=DARK_LINE, geometry="roundRect"))
        s.append(shape(1, text=chips[i], x=x + 0.2, y=11.7, w=w - 0.4, h=1.15, size=12, bold=True,
                       color=LIGHT_TEXT, align="center"))
    s.append(shape(1, text=f"{PATTERN.get(bp.get('primary_pattern'), bp.get('primary_pattern'))} · 先诊断 → 学习 → 学后证据 → 复习",
                   x=1.8, y=14.4, w=29, h=0.8, size=12, color=DIM_TEXT))
    s.append(shape(1, x=1.8, y=15.6, w=3.0, h=0.08, fill=TEAL_BRIGHT))
    s.append(shape(1, text="Learn-Kit · 学习蓝图 · OfficeCLI 生成", x=1.8, y=16.7, w=20, h=0.6, size=9, color="64748B"))

    # 2 roadmap
    s = by[2]
    header(s, 2, f"学习路线：{n_nodes} 个能力节点", "按前置依赖组织；先定位盲区，再按路线补齐。")
    cols = 2 if n_nodes <= 4 else 3
    rows = max(1, (min(n_nodes, 6) + cols - 1) // cols)
    cw = (31.0 - (cols - 1) * 0.45) / cols
    ch = (11.0 - (rows - 1) * 0.4) / rows
    for i, n in enumerate(nodes[:6]):
        c, r = i % cols, i // cols
        x = 1.4 + c * (cw + 0.45)
        y = 4.35 + r * (ch + 0.4)
        accent = ACCENTS[i % 3]
        card(s, 2, x=x, y=y, w=cw, h=ch, accent=accent)
        s.append(shape(2, text=n.get("id", ""), x=x + 0.5, y=y + 0.25, w=2.5, h=0.65, size=11, bold=True, color=accent))
        s.append(shape(2, text=clip(n.get("title", ""), 22), x=x + 0.5, y=y + 0.95, w=cw - 0.8, h=1.05,
                       size=16 if cols == 2 else 13, bold=True))
        s.append(shape(2, text=clip(n.get("objective", ""), 74), x=x + 0.5, y=y + 2.05, w=cw - 0.8, h=ch - 2.55,
                       size=10.5, color=MUTED, valign="top"))
    footer(s, 2, title, 2)

    # node slides
    for idx, n in enumerate(nodes):
        sn = 3 + idx
        s = by[sn]
        header(s, sn, f"{n.get('id')} · {n.get('title', '')}", f"目标：{n.get('objective', '')}")
        # left: evidence + misconceptions
        card(s, sn, x=1.4, y=4.35, w=15.2, h=11.35)
        s.append(shape(sn, x=1.75, y=4.6, w=0.7, h=0.14, fill=TEAL_BRIGHT))
        s.append(shape(sn, text="学完的证据", x=1.75, y=4.82, w=13.8, h=0.7, size=13, bold=True))
        ev = "\n".join("• " + clip(e, 58) for e in (n.get("evidence") or [])[:4])
        s.append(shape(sn, text=ev, x=1.75, y=5.62, w=14.4, h=4.2, size=11, color=INK, valign="top"))
        s.append(shape(sn, text="常见误解", x=1.75, y=10.15, w=13.8, h=0.65, size=13, bold=True, color=AMBER))
        mis = "\n".join("× " + clip(m, 58) for m in (n.get("misconceptions") or [])[:4]) or "（暂无记录）"
        s.append(shape(sn, text=mis, x=1.75, y=10.95, w=14.4, h=3.9, size=11, color=MUTED, valign="top"))
        # right top: activities
        acts = [a for a in activities if n.get("id") in (a.get("nodes") or [])]
        card(s, sn, x=17.0, y=4.35, w=15.3, h=6.4, fill=SOFT_TEAL, line=LINE)
        s.append(shape(sn, text="动手活动", x=17.35, y=4.6, w=8, h=0.65, size=13, bold=True, color=TEAL))
        if acts:
            a_lines = []
            for a in acts[:2]:
                a_lines.append(f"▸ {clip(a.get('title',''), 32)}  ·  {ACT.get(a.get('pattern'), a.get('pattern'))} / {a.get('duration_min')} 分钟")
                a_lines.append(f"  {clip(a.get('instructions',''), 76)}")
            s.append(shape(sn, text="\n".join(a_lines), x=17.35, y=5.45, w=14.55, h=4.95,
                           size=10.5, color=INK, valign="top"))
        else:
            s.append(shape(sn, text="暂无活动", x=17.35, y=5.45, w=14.5, h=1.0, size=11, color=MUTED))
        # right bottom: items
        node_items = [it for it in items if it.get("node") == n.get("id")]
        card(s, sn, x=17.0, y=11.0, w=15.3, h=4.7)
        s.append(shape(sn, text="本节点题目", x=17.35, y=11.22, w=8, h=0.65, size=13, bold=True))
        if node_items:
            lines = [f"{it.get('id')} · {PHASE.get(it.get('phase'), it.get('phase'))} · {KIND.get(it.get('kind'), it.get('kind'))}  {clip(it.get('prompt',''), 36)}"
                     for it in node_items[:5]]
            s.append(shape(sn, text="\n".join(lines), x=17.35, y=12.05, w=14.5, h=3.25,
                           size=10.5, color=INK, valign="top"))
        else:
            s.append(shape(sn, text="暂无题目", x=17.35, y=12.05, w=14.5, h=0.8, size=11, color=MUTED))
        footer(s, sn, title, sn)

    # assessment preview
    sn = 3 + n_nodes
    s = by[sn]
    diag = [it for it in items if it.get("phase") == "diagnostic"]
    post = [it for it in items if it.get("phase") in ("posttest", "transfer")]
    header(s, sn, "诊断与后测：先看证据，再讲答案",
           f"诊断 {len(diag)} 题 · 练习 {sum(1 for i in items if i.get('phase')=='practice')} 题 · 后测/迁移 {len(post)} 题")
    samples = diag[:3] + post[:1]
    for i, it in enumerate(samples[:4]):
        y = 4.35 + i * 3.12
        card(s, sn, x=1.4, y=y, w=31.0, h=2.82)
        s.append(shape(sn, text=f"{it.get('id')} · {PHASE.get(it.get('phase'), it.get('phase'))} · {KIND.get(it.get('kind'), it.get('kind'))}",
                       x=1.75, y=y + 0.22, w=8, h=0.5, size=9.5, bold=True, color=TEAL))
        s.append(shape(sn, text=clip(it.get("prompt", ""), 58), x=1.75, y=y + 0.68, w=21.5, h=1.2,
                       size=12, bold=True))
        opts = it.get("options") or {}
        opt_line = "   ".join(f"{k}. {clip(v, 18)}" for k, v in sorted(opts.items()))
        if opt_line:
            s.append(shape(sn, text=clip(opt_line, 95), x=1.75, y=y + 1.82, w=24.5, h=0.75,
                           size=9.5, color=MUTED))
        ans = it.get("answer")
        ans_txt = "、".join(map(str, ans)) if isinstance(ans, list) else ("见 rubric" if ans is None else str(ans))
        s.append(shape(sn, text=f"答案：{ans_txt}", x=26.6, y=y + 0.75, w=5.3, h=0.8, size=11, bold=True,
                       color=AMBER, align="right"))
    footer(s, sn, title, sn)

    # activities
    sn += 1
    s = by[sn]
    header(s, sn, "学习活动：让学习者动手", "活动模式来自策略包，反馈检查写明了“怎么算完成”。")
    for i, a in enumerate(activities[:4]):
        y = 4.35 + i * 3.12
        card(s, sn, x=1.4, y=y, w=31.0, h=2.82, accent=ACCENTS[i % 3])
        s.append(shape(sn, text=clip(a.get("title", ""), 30), x=1.85, y=y + 0.25, w=21.5, h=0.72,
                       size=14, bold=True))
        s.append(shape(sn, text=f"{ACT.get(a.get('pattern'), a.get('pattern'))} · {a.get('duration_min')} 分钟 · {a.get('id')}",
                       x=23.4, y=y + 0.32, w=8.5, h=0.55, size=9.5, color=MUTED, align="right"))
        s.append(shape(sn, text=clip(a.get("instructions", ""), 112), x=1.85, y=y + 1.08, w=29.6, h=1.0,
                       size=11, color=INK, valign="top"))
        fb = clip(a.get("feedback", ""), 80)
        if fb:
            s.append(shape(sn, text="反馈：" + fb, x=1.85, y=y + 2.15, w=29.6, h=0.5, size=9, color=MUTED))
    footer(s, sn, title, sn)

    # sources + review
    sn += 1
    s = by[sn]
    header(s, sn, "来源与复习节奏", "每个判断都能回到来源；掌握后进入 1 / 3 / 7 / 14 天复习队列。")
    card(s, sn, x=1.4, y=4.35, w=20.2, h=11.35)
    lines = []
    for src in sources[:7]:
        lines.append(f"{src.get('id')} · {clip(src.get('title',''), 34)}")
        lines.append(f"   {src.get('kind','')} · {clip(src.get('url') or src.get('locator',''), 68)}")
    s.append(shape(sn, text="\n".join(lines), x=1.8, y=4.75, w=19.4, h=10.4, size=10.5, color=INK, valign="top"))
    card(s, sn, x=22.0, y=4.35, w=10.3, h=11.35, fill=SOFT_AMBER, line=LINE)
    s.append(shape(sn, text="间隔复习", x=22.35, y=4.65, w=8, h=0.7, size=14, bold=True, color=AMBER))
    intervals = (bp.get("review_policy") or {}).get("intervals_days", [1, 3, 7, 14])
    s.append(shape(sn, text=" → ".join(f"Day {d}" for d in intervals), x=22.35, y=5.6, w=9.6, h=1.2,
                   size=15, bold=True))
    s.append(shape(sn, text=f"掌握阈值：{int(round(((bp.get('review_policy') or {}).get('mastery_threshold', 0.8)) * 100))}%\n\n每次通过推进一轮；\n忘记则回到第 1 轮。",
                   x=22.35, y=7.15, w=9.5, h=4.0, size=11, color=MUTED, valign="top"))
    s.append(shape(sn, text=f"目标\n{clip(bp.get('outcome',''), 72)}", x=22.35, y=11.4, w=9.5, h=3.7,
                   size=10.5, color=INK, valign="top"))
    footer(s, sn, title, sn)

    # closing
    sn = len(slides)
    s = by[sn]
    s.append(shape(sn, x=1.8, y=2.2, w=0.16, h=1.15, fill=TEAL_BRIGHT))
    s.append(shape(sn, text="开始你的第一轮学习循环", x=2.25, y=2.25, w=16, h=0.8, size=12, bold=True, color=TEAL_BRIGHT))
    s.append(shape(sn, text="从第一次诊断开始", x=1.75, y=4.6, w=30.0, h=2.4, size=40, bold=True, color=WHITE))
    s.append(shape(sn, text=clip(bp.get("outcome", ""), 82), x=1.8, y=7.8, w=29.8, h=1.5, size=16, color="CBD5E1"))
    for i, (label, x, w) in enumerate([(f"{n_nodes} 个节点", 1.8, 8.2), (f"{len(items)} 套题", 10.5, 8.2),
                                       (f"{len(activities)} 个活动", 19.2, 8.2)]):
        s.append(shape(sn, x=x, y=10.9, w=w, h=1.75, fill=DARK_CARD, line=DARK_LINE, geometry="roundRect"))
        s.append(shape(sn, text=label, x=x + 0.25, y=11.2, w=w - 0.5, h=1.15, size=13, bold=True,
                       color=LIGHT_TEXT, align="center"))
    s.append(shape(sn, x=1.8, y=15.5, w=3.0, h=0.08, fill=TEAL_BRIGHT))
    s.append(shape(sn, text="Learn-Kit · 学习蓝图 · OfficeCLI 生成", x=1.8, y=16.7, w=20, h=0.6, size=9, color="64748B"))
    return slides, by


def run(args, check=True):
    res = subprocess.run([OFFICECLI, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and res.returncode != 0:
        raise RuntimeError("officecli failed: " + " ".join(args) + "\n" + res.stdout + "\n" + res.stderr)
    return res


def batch(out_path: Path, ops):
    if not ops:
        return
    fd, name = tempfile.mkstemp(prefix="lk_ppt_", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(ops, f, ensure_ascii=False)
        run(["batch", str(out_path), "--input", name, "--json"])
    finally:
        try:
            os.unlink(name)
        except OSError:
            pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Render a Learning Blueprint to PowerPoint via OfficeCLI")
    ap.add_argument("blueprint")
    ap.add_argument("--out", default=str(ROOT / "dist"))
    ap.add_argument("--name", default=None)
    args = ap.parse_args(argv)
    bp = json.loads(Path(args.blueprint).read_text(encoding="utf-8"))
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    name = args.name or f"{bp.get('id', 'blueprint')}.pptx"
    out = out_dir / name
    slides, by = build_ops(bp)
    run(["close", str(out)], check=False)
    try:
        if out.exists():
            out.unlink()
    except OSError:
        pass
    run(["create", str(out)])
    batch(out, slides)
    for i in range(1, len(slides) + 1):
        batch(out, by[i])
    run(["close", str(out)])
    val = run(["validate", str(out)], check=False)
    issues = run(["view", str(out), "issues"], check=False)
    print(f"[ok] {out} ({out.stat().st_size/1024:.0f} KB, {len(slides)} slides)")
    print(val.stdout.strip().splitlines()[0] if val.stdout.strip() else "")
    first = issues.stdout.strip().splitlines()
    print(first[0] if first else "")
    return 0 if val.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
