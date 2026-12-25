#!/usr/bin/env python3
"""Render a Learning Blueprint as a printable Word handbook via OfficeCLI docx.

Usage: python renderers/render_word.py blueprints/01-gpu-memory.json --out dist [--name x.docx]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OFFICECLI = shutil.which("officecli") or "officecli"
PHASE = {"diagnostic": "诊断自测", "practice": "练习", "posttest": "后测", "transfer": "迁移"}
PATTERN = {
    "concept": "概念理解", "procedure": "程序操作", "language": "语言表达",
    "problem_solving": "问题解决", "project": "项目实践", "mixed": "混合策略",
}
ACT = {
    "worked_example": "示例建模", "guided_practice": "引导练习", "independent_practice": "独立练习",
    "retrieval_practice": "提取练习", "explain_back": "讲给别人", "error_analysis": "错误分析",
    "performance_task": "表现任务", "reflection": "自省复盘", "project": "项目实践",
}


def cell(v):
    s = "" if v is None else str(v)
    return s.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def row(values):
    return "| " + " | ".join(cell(v) for v in values) + " |"


def table(headers, rows):
    out = [row(headers), "| " + " | ".join("---" for _ in headers) + " |"]
    out += [row(r) for r in rows]
    return out


def answer_text(item):
    ans = item.get("answer")
    if isinstance(ans, list):
        return "、".join(str(x) for x in ans)
    if ans is None:
        return "见 rubric / 解析"
    return str(ans)


def build_markdown(bp: dict) -> str:
    md = [f"# {bp.get('title', '学习手册')}", ""]
    md += [f"**{PATTERN.get(bp.get('primary_pattern'), bp.get('primary_pattern', ''))} · {bp.get('language', '')}**", ""]
    if bp.get("summary"):
        md += [bp["summary"], ""]
    if bp.get("outcome"):
        md += [f"> 学完能做到：{bp['outcome']}", ""]
    md += ["## 学习目标", ""]
    md += [f"{i}. {g}" for i, g in enumerate(bp.get("goals") or [], 1)]
    md += ["", "## 学习路线", ""]
    md += table(["编号", "能力节点", "类型", "学完能做到", "前置"],
                [[n.get("id"), n.get("title"), n.get("type"), n.get("objective"),
                  "、".join(n.get("prerequisites") or []) or "—"] for n in bp.get("nodes") or []])
    md += ["", "## 学习活动", ""]
    for n in bp.get("nodes") or []:
        md += [f"### {n.get('id')} · {n.get('title')}", "", f"**目标：** {n.get('objective', '')}", ""]
        if n.get("evidence"):
            md += ["**学完的证据**", ""] + [f"- {e}" for e in n["evidence"]] + [""]
        if n.get("misconceptions"):
            md += ["**常见误解**", ""] + [f"- {e}" for e in n["misconceptions"]] + [""]
        acts = [a for a in bp.get("activities") or [] if n.get("id") in (a.get("nodes") or [])]
        if acts:
            md += ["**动手活动**", ""]
            for a in acts:
                md += [f"- **{a.get('title')}**（{ACT.get(a.get('pattern'), a.get('pattern'))} · {a.get('duration_min')} 分钟）"]
                md += [f"  - 做法：{a.get('instructions', '')}"]
                if a.get("feedback"):
                    md += [f"  - 反馈检查：{a.get('feedback')}"]
            md.append("")
    for phase, title in (("diagnostic", "诊断自测"), ("practice", "练习"), ("posttest", "后测 / 迁移")):
        items = [i for i in bp.get("items") or []
                 if i.get("phase") == phase or (phase == "posttest" and i.get("phase") == "transfer")]
        if not items:
            continue
        md += [f"## {title}", ""]
        for it in items:
            md += [f"### {it.get('id')} · {it.get('prompt', '')}", ""]
            opts = it.get("options") or {}
            if opts:
                md += [f"- {k}. {v}" for k, v in sorted(opts.items())] + [""]
            if it.get("rubric"):
                md += ["**评分标准（自评 / 互评）**", ""]
                md += table(["维度", "权重", "0–最高水平描述"],
                            [[r.get("criterion"), r.get("weight", ""),
                              "；".join(f"{l.get('label')}: {l.get('descriptor')}" for l in (r.get("levels") or []))]
                             for r in it["rubric"]])
                md.append("")
            if it.get("kind") in ("structured", "code"):
                md += [f"（{it.get('kind')} 题：请在本地 / 对应工具中完成并记录自评）", ""]
            md += ["我的答案：________________________________________________", ""]
    md += ["## 答案与解析", ""]
    for phase, title in (("diagnostic", "诊断答案"), ("practice", "练习答案"), ("posttest", "后测 / 迁移答案")):
        items = [i for i in bp.get("items") or []
                 if i.get("phase") == phase or (phase == "posttest" and i.get("phase") == "transfer")]
        if not items:
            continue
        md += [f"### {title}", ""]
        md += table(["题号", "答案", "解析"],
                    [[i.get("id"), answer_text(i), i.get("explain", "")] for i in items])
        md.append("")
    md += ["## 来源", ""]
    md += table(["编号", "标题", "类型", "链接 / 位置", "许可", "备注"],
                [[s.get("id"), s.get("title"), s.get("kind"), s.get("url") or s.get("locator", ""),
                  s.get("license", ""), s.get("notes", "")] for s in bp.get("sources") or []])
    md.append("")
    for a in bp.get("appendices") or []:
        md += [f"## 附录 · {a.get('title', '')}", "", a.get("body", ""), ""]
    return "\n".join(md) + "\n"


def run(args, check=True):
    res = subprocess.run([OFFICECLI, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and res.returncode != 0:
        raise RuntimeError("officecli failed: " + " ".join(args) + "\n" + res.stdout + "\n" + res.stderr)
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Render a Learning Blueprint to Word via OfficeCLI")
    ap.add_argument("blueprint")
    ap.add_argument("--out", default=str(ROOT / "dist"))
    ap.add_argument("--name", default=None)
    args = ap.parse_args(argv)
    bp = json.loads(Path(args.blueprint).read_text(encoding="utf-8"))
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    name = args.name or f"{bp.get('id', 'blueprint')}.docx"
    out = out_dir / name
    md = build_markdown(bp)
    fd, tmp_name = tempfile.mkstemp(prefix="lk_word_", suffix=".md")
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        tmp.write_text(md, encoding="utf-8")
        run(["close", str(out)], check=False)
        try:
            if out.exists():
                out.unlink()
        except OSError:
            pass
        run(["create", str(out)])
        run(["add", str(out), "/", "--type", "markdown", "--prop", f"src={tmp}"])
        run(["close", str(out)])
    finally:
        try:
            tmp.unlink()
        except OSError:
            pass
    val = run(["validate", str(out)], check=False)
    issues = run(["view", str(out), "issues"], check=False)
    print(f"[ok] {out} ({out.stat().st_size/1024:.0f} KB)")
    print(val.stdout.strip().splitlines()[0] if val.stdout.strip() else "")
    fl = issues.stdout.strip().splitlines()
    print(fl[0] if fl else "")
    return 0 if val.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
