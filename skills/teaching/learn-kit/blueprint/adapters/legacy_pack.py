#!/usr/bin/env python3
"""Convert a legacy learn-kit 学习包配置.json into a Learning Blueprint.

Preserves modules (nodes), pre/post tests (items), module practice tasks
(activities), practice tasks (items + activity) and keeps formulas, dataset,
chart lab, concept diagrams, attachments and local links as appendices.

Usage:
  python adapters/legacy_pack.py <legacy.json> --out adapted/<id>.json
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path


def sanitize_id(text: str) -> str:
    slug = re.sub(r"[^a-z0-9-]+", "-", str(text or "").lower()).strip("-")
    if len(slug) < 3:
        slug = "pack-" + (slug or "x")
    return "legacy-" + slug


def source_kind(label: str) -> str:
    s = str(label or "")
    if any(x in s for x in ("官方文档", "项目文档", "文档")):
        return "doc"
    if "视频" in s:
        return "video"
    if any(x in s for x in ("书", "教程")):
        return "book" if "书" in s else "course"
    if "课程" in s:
        return "course"
    return "web"


def fmt(v):
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return "" if v is None else str(v)


def table_text(headers, rows):
    out = [" | ".join(fmt(h) for h in headers), " | ".join("---" for _ in headers)]
    out += [" | ".join(fmt(v).replace("\n", " ") for v in r) for r in rows]
    return "\n".join(out)


def concept_text(c: dict) -> str:
    title = c.get("title", "")
    kind = c.get("kind", "")
    lines = [f"## {title}（{kind}）"]
    if kind == "flow":
        for i, s in enumerate(c.get("steps") or [], 1):
            lines.append(f"{i}. {fmt(s.get('title'))} — {fmt(s.get('desc'))}")
    elif kind == "compare":
        lines.append(table_text(c.get("headers") or [], c.get("rows") or []))
    elif kind == "quadrants":
        for it in c.get("items") or []:
            lines.append(f"- {fmt(it.get('name'))}：{fmt(it.get('desc'))}")
    elif kind == "errors":
        for it in c.get("items") or []:
            lines.append(f"- {fmt(it.get('code'))}｜原因：{fmt(it.get('cause'))}｜修复：{fmt(it.get('fix'))}")
    else:
        lines.append(fmt(c))
    return "\n".join(lines)


def adapt(spec: dict) -> dict:
    modules = spec.get("modules") or []
    module_names = [m.get("name", "") for m in modules]
    node_by_module = {name: f"N{i+1}" for i, name in enumerate(module_names)}
    resources = spec.get("resources") or []
    attachments = spec.get("attachments") or []
    practice = spec.get("practice") or {}

    sources = []
    by_module = defaultdict(list)
    all_source_ids = []
    for r in resources:
        sid = f"S{len(sources)+1}"
        note_parts = [fmt(r.get(k)) for k in ("module", "type", "use", "offline") if fmt(r.get(k))]
        src = {
            "id": sid,
            "title": r.get("name") or r.get("title") or sid,
            "kind": source_kind(r.get("type", "")),
            "url": r.get("url", ""),
            "locator": r.get("module", ""),
            "accessed": spec.get("generated", ""),
            "license": "来源网站条款（按原链接核对许可）",
            "notes": "；".join(note_parts),
        }
        sources.append(src)
        all_source_ids.append(sid)
        by_module[r.get("module", "")].append(sid)
    if not sources:
        for a in attachments:
            sid = f"S{len(sources)+1}"
            sources.append({
                "id": sid, "title": a.get("title") or sid, "kind": "web",
                "url": a.get("url", ""), "locator": a.get("file", ""),
                "accessed": a.get("date", ""), "license": "旧学习包附件（按原来源核对）",
                "notes": f"{a.get('module','')} · {a.get('use','')}",
            })
            all_source_ids.append(sid)
    if not sources:
        sources = [{"id": "S1", "title": "旧学习包原始资料", "kind": "other",
                    "license": "未提供", "notes": "旧配置未提供资源链接；迁移时保留占位来源。"}]
        all_source_ids = ["S1"]

    def module_sources(name: str) -> list[str]:
        return by_module.get(name) or all_source_ids[:3] or ["S1"]

    nodes = []
    for i, m in enumerate(modules):
        goal = m.get("goal") or f"掌握 {m.get('name', '')} 的核心内容"
        evidence = [goal]
        if m.get("practice"):
            evidence.append(m.get("practice"))
        nodes.append({
            "id": f"N{i+1}",
            "title": m.get("name") or f"模块 {i+1}",
            "type": "skill" if m.get("practice") else "concept",
            "objective": goal,
            "prerequisites": [f"N{i}"] if i > 0 else [],
            "misconceptions": [],
            "evidence": evidence,
            "source_ids": module_sources(m.get("name", "")),
        })

    activities = []
    for i, m in enumerate(modules):
        sid = module_sources(m.get("name", ""))
        minutes = int(m.get("minutes") or 15)
        activities.append({
            "id": f"A{len(activities)+1}",
            "nodes": [f"N{i+1}"],
            "pattern": "guided_practice",
            "title": f"{m.get('name', '')} · 动手任务",
            "instructions": m.get("practice") or f"完成「{m.get('name', '')}」的核心任务，并对照学完的证据自检。",
            "duration_min": minutes if minutes > 0 else 15,
            "feedback": "完成后对照模块目标与学完的证据，记录还不确定的地方。",
            "source_ids": sid,
        })

    items = []
    for phase, key in (("diagnostic", "pretest"), ("posttest", "posttest")):
        for q in spec.get(key) or []:
            nid = node_by_module.get(q.get("module"), nodes[0]["id"] if nodes else "N1")
            opts = {str(k): str(v) for k, v in (q.get("options") or {}).items()}
            items.append({
                "id": f"Q{len(items)+1}", "node": nid, "kind": "single_choice",
                "phase": phase, "prompt": q.get("question", ""), "options": opts,
                "answer": q.get("answer", ""), "explain": q.get("explain", ""),
                "difficulty": 2, "points": 1,
                "source_ids": module_sources(q.get("module", "")) if q.get("module") in by_module else all_source_ids[:3],
            })

    if practice:
        pnode = f"N{len(nodes)+1}"
        tasks = practice.get("tasks") or []
        nodes.append({
            "id": pnode,
            "title": "实战练习：" + (practice.get("title") or "任务清单"),
            "type": "skill",
            "objective": f"独立完成 {len(tasks)} 个实战任务，并把结果与预期值核对。",
            "prerequisites": [nodes[-1]["id"]] if nodes else [],
            "misconceptions": [],
            "evidence": [f"完成 {len(tasks)} 个任务并核对预期值", "能解释每个任务的思路与常见错误"],
            "source_ids": all_source_ids[:],
        })
        for t in tasks:
            expected = t.get("expected")
            task_type = t.get("type", "number")
            if task_type == "number":
                try:
                    expected_num = float(expected)
                except (TypeError, ValueError):
                    expected_num = None
            else:
                expected_num = None
            if expected_num is not None:
                item = {
                    "id": f"Q{len(items)+1}", "node": pnode, "kind": "numeric", "phase": "practice",
                    "prompt": t.get("task", ""), "answer": expected_num,
                    "tolerance": float(t.get("tolerance", 0) or 0),
                    "explain": f"提示：{t.get('hint', '')}；预期值：{expected}。" if t.get("hint") else f"预期值：{expected}。",
                    "difficulty": 2, "points": 1, "source_ids": all_source_ids[:],
                }
            else:
                ans = fmt(expected)
                item = {
                    "id": f"Q{len(items)+1}", "node": pnode, "kind": "short_answer", "phase": "practice",
                    "prompt": t.get("task", ""), "answer": ans, "keywords": [ans] if ans else [],
                    "explain": f"提示：{t.get('hint', '')}；预期值：{ans}。" if t.get("hint") else f"预期值：{ans}。",
                    "difficulty": 2, "points": 1, "source_ids": all_source_ids[:],
                }
            items.append(item)
        task_lines = [f"- {t.get('id', 'T')} {t.get('task', '')}（提示：{t.get('hint', '')}；预期：{fmt(t.get('expected'))}）" for t in tasks]
        activities.append({
            "id": f"A{len(activities)+1}", "nodes": [pnode], "pattern": "performance_task",
            "title": practice.get("title") or "实战练习",
            "instructions": f"使用数据集「{practice.get('dataset_name', '练习数据')}」完成 {len(tasks)} 个任务：\n" + "\n".join(task_lines),
            "duration_min": 30,
            "feedback": "对照预期值与解析，把错题和卡点记录到复盘/错题清单。",
            "source_ids": all_source_ids[:],
        })

    if not activities:
        activities.append({
            "id": "A1", "nodes": [n["id"] for n in nodes] or ["N1"], "pattern": "reflection",
            "title": "开始学习", "instructions": "阅读节点目标与证据，完成一个最小任务。",
            "duration_min": 10, "feedback": "能说出自己已会与不会的部分。", "source_ids": all_source_ids[:],
        })
    # Ensure every source is referenced somewhere (validator checks this).
    activities[-1]["source_ids"] = sorted(set(activities[-1].get("source_ids", [])) | set(all_source_ids))

    appendices = []
    def add_app(title, kind, body):
        if body and body.strip():
            appendices.append({"id": f"X{len(appendices)+1}", "title": title, "kind": kind, "body": body.strip()})

    if spec.get("formulas"):
        lines = [f"### {fmt(f.get('name'))}\n- 用途：{fmt(f.get('usage'))}\n- 写法：{fmt(f.get('syntax'))}\n- 示例：{fmt(f.get('example'))}\n- 提示：{fmt(f.get('tip'))}" for f in spec["formulas"]]
        add_app(spec.get("quickref_title") or "速查", "formula", "\n\n".join(lines))
    if practice:
        lines = [f"标题：{fmt(practice.get('title'))}", f"数据集：{fmt(practice.get('dataset_name'))}"]
        if practice.get("intro"):
            lines.append(fmt(practice.get("intro")))
        cols = practice.get("columns") or []
        rows = practice.get("rows") or []
        lines += ["", table_text([c.get("name") or c.get("key") for c in cols],
                                 [[r.get(c.get("key"), "") for c in cols] for r in rows])]
        if practice.get("footer"):
            lines += ["", fmt(practice.get("footer"))]
        tasks = practice.get("tasks") or []
        lines += ["", "任务："]
        lines += [f"- {t.get('id','T')} {t.get('task','')}（提示：{t.get('hint','')}；预期：{fmt(t.get('expected'))}；容差：{fmt(t.get('tolerance'))}）" for t in tasks]
        add_app("实战练习：任务与数据", "practice", "\n".join(lines))
    if spec.get("chart_lab"):
        lab = spec["chart_lab"]
        lines = ["### 选图指南"]
        for g in lab.get("guide") or []:
            lines.append(f"- {fmt(g.get('type'))}｜适合：{fmt(g.get('fit'))}｜不适合：{fmt(g.get('avoid'))}｜例子：{fmt(g.get('example'))}")
        for ch in lab.get("charts") or []:
            lines += ["", f"### {fmt(ch.get('title') or ch.get('label'))}（{fmt(ch.get('kind'))}）"]
            headers = ch.get("headers") or []
            rows = ch.get("rows") or []
            if headers:
                lines.append(table_text(headers, rows))
            if ch.get("note"):
                lines.append(f"读图提示：{fmt(ch.get('note'))}")
        add_app("图表实验室", "chart", "\n".join(lines))
    if spec.get("concept_diagrams"):
        add_app("概念图解", "concept", "\n\n".join(concept_text(c) for c in spec["concept_diagrams"]))
    if attachments:
        lines = []
        for a in attachments:
            lines.append(f"- {fmt(a.get('id'))}｜{fmt(a.get('module'))}｜{fmt(a.get('title'))}｜{fmt(a.get('type'))}｜文件：{fmt(a.get('file'))}｜URL：{fmt(a.get('url'))}｜用途：{fmt(a.get('use'))}｜日期：{fmt(a.get('date'))}｜状态：{fmt(a.get('status'))}")
        add_app("附件目录", "attachments", "\n".join(lines))
    if spec.get("local_links"):
        lines = []
        for link in spec["local_links"]:
            if isinstance(link, dict):
                lines.append(f"- {fmt(link.get('label'))} → {fmt(link.get('target'))}（{fmt(link.get('desc'))}）")
            else:
                arr = list(link)
                lines.append(f"- {fmt(arr[0] if len(arr)>0 else '')} → {fmt(arr[1] if len(arr)>1 else '')}（{fmt(arr[2] if len(arr)>2 else '')}）")
        add_app("本地链接", "links", "\n".join(lines))

    outcome = spec.get("description") or spec.get("subtitle") or "能够独立完成本学习包的核心目标。"
    goals = [m.get("goal", "") for m in modules if m.get("goal")] or [outcome]
    bp = {
        "schema_version": "0.1",
        "id": sanitize_id(spec.get("slug") or spec.get("title") or "pack"),
        "title": spec.get("title") or "学习包",
        "language": "zh-CN",
        "primary_pattern": "mixed",
        "summary": spec.get("description") or spec.get("subtitle") or "由旧学习包迁移的蓝图。",
        "outcome": outcome,
        "version": spec.get("version") or "1.0",
        "updated": spec.get("generated") or "",
        "tags": ["legacy", "migrated"],
        "goals": goals,
        "review_policy": {"intervals_days": [1, 3, 7, 14], "mastery_threshold": 0.8},
        "nodes": nodes,
        "items": items,
        "activities": activities,
        "sources": sources,
        "appendices": appendices,
    }
    return bp


def convert(spec_path: str | Path, out_path: str | Path, *, quiet: bool = False) -> tuple[dict, Path]:
    spec = json.loads(Path(spec_path).expanduser().read_text(encoding="utf-8"))
    bp = adapt(spec)
    out = Path(out_path).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(bp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not quiet:
        print(f"[ok] adapted {spec_path} -> {out} | nodes={len(bp['nodes'])} items={len(bp['items'])} "
              f"activities={len(bp['activities'])} sources={len(bp['sources'])} appendices={len(bp['appendices'])}")
    return bp, out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Convert legacy learn-kit spec to Learning Blueprint")
    ap.add_argument("spec", help="legacy 学习包配置.json")
    ap.add_argument("--out", required=True, help="output blueprint JSON path")
    args = ap.parse_args(argv)
    convert(args.spec, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
