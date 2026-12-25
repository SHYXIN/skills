#!/usr/bin/env python3
"""Build a printable Word learning handbook (.docx) from a learn-kit pack spec.

Uses OfficeCLI (docx Markdown import) so the output stays editable native Word
headings, lists, tables and paragraphs.  No Excel/openpyxl dependency.
Usage:
  python build_word.py 学习包配置.json --out <dir> [--name <标题>-学习手册.docx]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OFFICECLI = shutil.which("officecli") or "officecli"


def _run(args: list[str], check=True):
    res = subprocess.run([OFFICECLI, *args], capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    if check and res.returncode != 0:
        raise RuntimeError(
            "officecli failed: officecli " + " ".join(args) +
            f"\n--- stdout ---\n{res.stdout}\n--- stderr ---\n{res.stderr}"
        )
    return res


def cell(value) -> str:
    s = "" if value is None else str(value)
    s = s.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")
    return s.strip()


def row(values) -> str:
    return "| " + " | ".join(cell(v) for v in values) + " |"


def table(headers, rows) -> list[str]:
    out = [row(headers), "| " + " | ".join("---" for _ in headers) + " |"]
    out.extend(row(r) for r in rows)
    return out


def question_block(q, index: int, prefix: str) -> list[str]:
    lines = [f"**{q.get('id', prefix + str(index))}. {q.get('question', '')}**", ""]
    opts = q.get("options") or {}
    for key in sorted(opts):
        lines.append(f"- {key}. {opts[key]}")
    lines += ["", "我的答案：________", ""]
    return lines


def build_markdown(spec: dict) -> str:
    title = spec.get("title", "学习手册")
    subtitle = spec.get("subtitle", "")
    duration = spec.get("duration", "")
    desc = spec.get("description", "")
    modules = spec.get("modules") or []
    pre = spec.get("pretest") or []
    post = spec.get("posttest") or []
    practice = spec.get("practice") or {}
    lab = spec.get("chart_lab") or {}
    concepts = spec.get("concept_diagrams") or []
    formulas = spec.get("formulas") or []
    resources = spec.get("resources") or []
    attachments = spec.get("attachments") or []

    md: list[str] = [f"# {title}", ""]
    meta = " · ".join(x for x in [subtitle, duration] if x)
    if meta:
        md += [f"**{meta}**", ""]
    if desc:
        md += [desc, ""]
    md += [f"> 学习手册 · 生成日期 {spec.get('generated', '')} · 版本 {spec.get('version', '1.0')}", "",
           "## 学习闭环", "",
           "先测 → 看盲区 → 按路线学 → 实战 → 后测 → 复盘。每一步都留下书面记录，学完再回看前测与复盘。", "",
           "## 怎么用", "",
           "1. 先做「诊断自测」，不会的题直接留空，不必先查答案。",
           "2. 对照「学习路线」按模块学习，完成动手任务后再看「概念图解」和「速查」。",
           "3. 用「图表实验室」练习读图，用「实战练习」检验应用能力。",
           "4. 学完做「后测」，把错题与卡点写入「错题与复盘」，按「间隔复习打卡」回看。",
           "5. 延伸阅读从「资源链接」和「附件目录」开始。", ""]

    md += ["## 01 学习路线", ""]
    md += table(
        ["编号", "模块", "学完能做到", "核心要点", "动手任务", "建议分钟"],
        [[m.get("id", ""), m.get("name", ""), m.get("goal", ""),
          "、".join(m.get("topics") or []), m.get("practice", ""), m.get("minutes", "")]
         for m in modules],
    )
    md.append("")

    md += ["## 02 诊断自测（前测）", "", "不会的题请留空；答案与解析见文末。", ""]
    for i, q in enumerate(pre, 1):
        md += question_block(q, i, "Q")

    if practice:
        md += ["## 03 实战练习", "", f"### {practice.get('title', '任务清单')}", ""]
        tasks = practice.get("tasks") or []
        md += table(["编号", "任务", "提示", "我的答案"],
                    [[t.get("id", ""), t.get("task", ""), t.get("hint", ""), " "]
                     for t in tasks])
        md.append("")
        cols = practice.get("columns") or []
        raw_cols = [c for c in cols if not c.get("formula")]
        formula_cols = [c for c in cols if c.get("formula")]
        if practice.get("rows"):
            md += [f"### 数据表：{practice.get('dataset_name', '练习数据')}", ""]
            md += table([c.get("name", c.get("key", "")) for c in raw_cols],
                        [[r.get(c.get("key"), "") for c in raw_cols] for r in practice.get("rows")])
            md.append("")
        if formula_cols:
            md.append("计算列：" + "；".join(
                f"{c.get('name', '')} = `{c.get('formula', '').replace('{r}', '当前行')}`"
                for c in formula_cols) + "（可在纸质版中手算，或使用 Excel 版自动计算）。")
            md.append("")

    if lab:
        md += ["## 04 图表实验室", "", "### 选图指南", ""]
        md += table(["图表类型", "适合", "不适合", "例子"],
                    [[g.get("type", ""), g.get("fit", ""), g.get("avoid", ""), g.get("example", "")]
                     for g in (lab.get("guide") or [])])
        md.append("")
        for ch in lab.get("charts") or []:
            md += [f"### {ch.get('title', ch.get('label', '图表示例'))}", ""]
            headers = ch.get("headers") or []
            rows = ch.get("rows") or []
            if headers and rows:
                md += table(headers, rows)
                md.append("")
            note = ch.get("note")
            if note:
                md += [f"读图提示：{note}", ""]

    if concepts:
        md += ["## 05 概念图解", ""]
        for c in concepts:
            md += [f"### {c.get('title', '概念图解')}", ""]
            kind = c.get("kind")
            if kind == "flow":
                for i, s in enumerate(c.get("steps") or [], 1):
                    md.append(f"{i}. **{s.get('title', '')}** — {s.get('desc', '')}")
                md.append("")
            elif kind == "compare":
                md += table(c.get("headers") or ["项", "说明"], c.get("rows") or [])
                md.append("")
            elif kind == "quadrants":
                md += table(["象限", "说明"],
                            [[it.get("name", ""), it.get("desc", "")] for it in (c.get("items") or [])])
                md.append("")
            elif kind == "errors":
                md += table(["错误码 / 状态", "常见原因", "怎么修"],
                            [[it.get("code", ""), it.get("cause", ""), it.get("fix", "")]
                             for it in (c.get("items") or [])])
                md.append("")
            else:
                md.append(str(c))

    if formulas:
        md += ["## 06 速查", ""]
        md += table(["名称 / 能力", "用途", "语法 / 写法", "示例", "小贴士"],
                    [[f.get("name", ""), f.get("usage", ""), f.get("syntax", ""),
                      f.get("example", ""), f.get("tip", "")] for f in formulas])
        md.append("")

    md += ["## 07 资源链接", ""]
    md += table(["模块", "资料", "类型", "链接", "什么时候看", "离线要点"],
                [[r.get("module", ""), r.get("name", ""), r.get("type", ""),
                  r.get("url", ""), r.get("use", ""), r.get("offline", "")] for r in resources])
    md.append("")
    if attachments:
        md += ["## 08 附件目录", ""]
        md += table(["编号", "模块", "标题", "类型", "本地文件", "来源 URL", "用途", "日期", "状态"],
                    [[a.get("id", ""), a.get("module", ""), a.get("title", ""), a.get("type", ""),
                      a.get("file", ""), a.get("url", ""), a.get("use", ""), a.get("date", ""),
                      a.get("status", "")] for a in attachments])
        md.append("")
    else:
        md += ["## 08 附件目录", "", "本学习包暂无附件；可按资源链接延伸阅读。", ""]

    md += ["## 09 后测", "", "学完后独立完成，再对照文末答案与解析。", ""]
    for i, q in enumerate(post, 1):
        md += question_block(q, i, "Q")

    md += ["## 10 错题与复盘", ""]
    md += table(["日期", "模块", "题目 / 卡点", "错因", "下次复习"],
                [[" ", " ", " ", " ", " "] for _ in range(8)])
    md.append("")

    md += ["## 11 间隔复习打卡", ""]
    md += table(["轮次", "建议时间", "复习内容", "完成"],
                [["Day 1", "学完当天", "回看前测错题 + 速查", "☐"],
                 ["Day 3", "3 天后", "重做实战任务 + 一键复盘", "☐"],
                 ["Day 7", "7 天后", "后测错题 + 概念图解", "☐"],
                 ["Day 14", "14 天后", "快速过一遍速查与资源", "☐"]])
    md.append("")

    md += ["## 附：答案与解析", "", "### 前测答案", ""]
    md += table(["题号", "答案", "解析"],
                [[q.get("id", f"Q{i}"), q.get("answer", ""), q.get("explain", "")]
                 for i, q in enumerate(pre, 1)])
    md.append("")
    md += ["### 后测答案", ""]
    md += table(["题号", "答案", "解析"],
                [[q.get("id", f"Q{i}"), q.get("answer", ""), q.get("explain", "")]
                 for i, q in enumerate(post, 1)])
    md.append("")
    if practice:
        md += ["### 实战任务答案", ""]
        md += table(["编号", "任务", "预期值"],
                    [[t.get("id", ""), t.get("task", ""), t.get("expected", "")]
                     for t in (practice.get("tasks") or [])])
        md.append("")
    return "\n".join(md) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build a Word learning handbook from a learn-kit spec")
    ap.add_argument("spec", help="path to pack JSON")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--name", default=None, help="output docx filename")
    ap.add_argument("--save-md", action="store_true", help="also keep the intermediate Markdown")
    args = ap.parse_args(argv)
    spec_path = Path(args.spec).expanduser().resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    name = args.name or (spec.get("outputs") or {}).get("docx") or f"{spec.get('title', '学习手册')}-学习手册.docx"
    out_path = out_dir / name
    md = build_markdown(spec)

    if args.save_md:
        tmp_md = out_dir / (out_path.stem + ".md")
    else:
        fd, tmp_name = tempfile.mkstemp(prefix="learnkit_word_", suffix=".md")
        os.close(fd)
        tmp_md = Path(tmp_name)
    try:
        tmp_md.write_text(md, encoding="utf-8")
        _run(["close", str(out_path)], check=False)
        try:
            if out_path.exists():
                out_path.unlink()
        except OSError:
            pass
        _run(["create", str(out_path)])
        _run(["add", str(out_path), "/", "--type", "markdown", "--prop", f"src={tmp_md}"])
        _run(["close", str(out_path)])
    finally:
        if not args.save_md:
            try:
                tmp_md.unlink()
            except OSError:
                pass
    size_kb = out_path.stat().st_size / 1024
    print(f"[ok] built {out_path} ({size_kb:.0f} KB)")
    val = _run(["validate", str(out_path)], check=False)
    print(val.stdout.strip().splitlines()[0] if val.stdout.strip() else "")
    issues = _run(["view", str(out_path), "issues"], check=False)
    first = issues.stdout.strip().splitlines()
    print(first[0] if first else "")
    return 0 if val.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
