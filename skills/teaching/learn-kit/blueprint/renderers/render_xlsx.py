#!/usr/bin/env python3
"""Render a Learning Blueprint as an editable Excel workbook via OfficeCLI.

Sheets: 概览 / 学习路线 / 题目 / 活动 / 来源 / 附录
Usage: python renderers/render_xlsx.py blueprints/01-gpu-memory.json --out dist [--name x.xlsx]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OFFICECLI = shutil.which("officecli") or "officecli"
PATTERN = {"concept": "概念理解", "procedure": "程序操作", "language": "语言表达",
           "problem_solving": "问题解决", "project": "项目实践", "mixed": "混合策略"}
PHASE = {"diagnostic": "诊断", "practice": "练习", "posttest": "后测", "transfer": "迁移"}
KIND = {"single_choice": "单选", "multi_choice": "多选", "numeric": "数值", "short_answer": "简答",
        "structured": "结构化", "code": "代码", "rubric_task": "Rubric 任务"}
ACT = {"worked_example": "示例建模", "guided_practice": "引导练习", "independent_practice": "独立练习",
       "retrieval_practice": "提取练习", "explain_back": "讲给别人", "error_analysis": "错误分析",
       "performance_task": "表现任务", "reflection": "自省复盘", "project": "项目实践"}


def col_letter(n: int) -> str:
    s = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def val(v):
    if v is None:
        return ""
    if isinstance(v, (list, tuple)):
        return "；".join(str(x) for x in v)
    if isinstance(v, dict):
        return json.dumps(v, ensure_ascii=False)
    return str(v)


def cell_ops(sheet: str, rows: list[list], widths: list[int] | None = None) -> list[dict]:
    ops = []
    for r, row in enumerate(rows, 1):
        for c, v in enumerate(row, 1):
            coord = f"{col_letter(c)}{r}"
            props = {"value": val(v), "type": "string"}
            if r == 1:
                props.update({"bold": True, "fill": "E6F4F1"})
            ops.append({"command": "set", "path": f"/{sheet}/{coord}", "props": props})
    if widths:
        for i, w in enumerate(widths, 1):
            ops.append({"command": "set", "path": f"/{sheet}/col[{col_letter(i)}]", "props": {"width": str(w)}})
    return ops


def run(args, check=True):
    res = subprocess.run([OFFICECLI, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and res.returncode != 0:
        raise RuntimeError("officecli failed: " + " ".join(args) + "\n" + res.stdout + "\n" + res.stderr)
    return res


def batch(out: Path, ops):
    for i in range(0, len(ops), 450):
        chunk = ops[i:i + 450]
        fd, name = tempfile.mkstemp(prefix="lk_xlsx_", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(chunk, f, ensure_ascii=False)
            run(["batch", str(out), "--input", name, "--json"])
        finally:
            try:
                os.unlink(name)
            except OSError:
                pass


def build_sheets(bp: dict) -> dict[str, tuple[list[list], list[int]]]:
    nodes, items, acts = bp.get("nodes", []), bp.get("items", []), bp.get("activities", [])
    sources = bp.get("sources", [])
    pattern = PATTERN.get(bp.get("primary_pattern"), bp.get("primary_pattern"))
    review = bp.get("review_policy") or {}
    overview = [
        ["字段", "内容"],
        ["学习蓝图", bp.get("title", "")],
        ["ID", bp.get("id", "")],
        ["类型", pattern],
        ["语言", bp.get("language", "")],
        ["摘要", bp.get("summary", "")],
        ["学完能做到", bp.get("outcome", "")],
        ["学习目标", "\n".join(f"{i}. {g}" for i, g in enumerate(bp.get("goals") or [], 1))],
        ["能力节点", f"{len(nodes)} 个"],
        ["评估题", f"{len(items)} 套"],
        ["学习活动", f"{len(acts)} 个"],
        ["来源", f"{len(sources)} 条"],
        ["复习间隔（天）", " / ".join(str(x) for x in review.get("intervals_days", [1, 3, 7, 14]))],
        ["掌握阈值", str(review.get("mastery_threshold", 0.8))],
        ["生成日期", date.today().isoformat()],
    ]
    roadmap = [["编号", "能力节点", "类型", "学完能做到", "前置", "学完的证据", "常见误解", "来源"]]
    for n in nodes:
        roadmap.append([n.get("id"), n.get("title"), n.get("type"), n.get("objective"),
                        "、".join(n.get("prerequisites") or []),
                        "；".join(n.get("evidence") or []),
                        "；".join(n.get("misconceptions") or []),
                        "、".join(n.get("source_ids") or [])])
    qrows = [["题号", "节点", "题型", "阶段", "题干", "选项", "答案", "解析", "难度", "分值", "评分标准"]]
    for it in items:
        opts = it.get("options") or {}
        opt_txt = "；".join(f"{k}. {v}" for k, v in sorted(opts.items()))
        ans = it.get("answer")
        if isinstance(ans, list):
            ans = "、".join(map(str, ans))
        elif ans is None:
            ans = "见 rubric"
        rubric = "；".join(f"{r.get('criterion')}（权重 {r.get('weight')}）：" +
                          " / ".join(f"{l.get('label')}-{l.get('descriptor')}" for l in (r.get("levels") or []))
                          for r in (it.get("rubric") or []))
        qrows.append([it.get("id"), it.get("node"), KIND.get(it.get("kind"), it.get("kind")),
                      PHASE.get(it.get("phase"), it.get("phase")), it.get("prompt"), opt_txt, ans,
                      it.get("explain", ""), it.get("difficulty"), it.get("points", 1), rubric])
    arows = [["活动", "节点", "模式", "标题", "指导", "分钟", "反馈", "来源"]]
    for a in acts:
        arows.append([a.get("id"), "、".join(a.get("nodes") or []), ACT.get(a.get("pattern"), a.get("pattern")),
                      a.get("title"), a.get("instructions"), a.get("duration_min"), a.get("feedback", ""),
                      "、".join(a.get("source_ids") or [])])
    srows = [["编号", "标题", "类型", "链接 / 位置", "许可", "备注"]]
    for s in sources:
        srows.append([s.get("id"), s.get("title"), s.get("kind"), s.get("url") or s.get("locator", ""),
                      s.get("license", ""), s.get("notes", "")])
    xrows = [["编号", "标题", "类型", "正文"]]
    for x in bp.get("appendices") or []:
        xrows.append([x.get("id"), x.get("title"), x.get("kind", ""), x.get("body", "")])
    return {
        "概览": (overview, [18, 90]),
        "学习路线": (roadmap, [8, 24, 12, 42, 14, 44, 42, 18]),
        "题目": (qrows, [8, 8, 12, 8, 50, 36, 16, 50, 8, 8, 60]),
        "活动": (arows, [8, 12, 14, 28, 60, 8, 42, 24]),
        "来源": (srows, [8, 40, 10, 48, 28, 54]),
        "附录": (xrows, [8, 28, 12, 110]),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Render a Learning Blueprint to Excel via OfficeCLI")
    ap.add_argument("blueprint")
    ap.add_argument("--out", default=str(ROOT / "dist"))
    ap.add_argument("--name", default=None)
    args = ap.parse_args(argv)
    bp = json.loads(Path(args.blueprint).read_text(encoding="utf-8"))
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    name = args.name or f"{bp.get('id', 'blueprint')}.xlsx"
    out = out_dir / name
    sheets = build_sheets(bp)
    run(["close", str(out)], check=False)
    try:
        if out.exists():
            out.unlink()
    except OSError:
        pass
    run(["create", str(out)])
    names = list(sheets)
    # first sheet is created by default; rename it, add the rest
    batch(out, [{"command": "set", "path": "/Sheet1", "props": {"name": names[0]}}])
    batch(out, [{"command": "add", "parent": "/", "type": "sheet", "props": {"name": n}} for n in names[1:]])
    for n in names:
        rows, widths = sheets[n]
        batch(out, cell_ops(n, rows, widths))
    run(["close", str(out)])
    val = run(["validate", str(out)], check=False)
    issues = run(["view", str(out), "issues"], check=False)
    print(f"[ok] {out} ({out.stat().st_size/1024:.0f} KB, {len(names)} sheets)")
    print(val.stdout.strip().splitlines()[0] if val.stdout.strip() else "")
    first = issues.stdout.strip().splitlines()
    print(first[0] if first else "")
    return 0 if val.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
