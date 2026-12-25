#!/usr/bin/env python3
"""Pilot analysis: compute pre/post, blind-spot closure, completion, review queue from a state JSON."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.learning_engine import LearningEngine  # noqa: E402

REPORTS = ROOT / "pilot" / "reports"


def mean(values):
    vals = [v for v in values if v is not None]
    return sum(vals) / len(vals) if vals else None


def pct(v):
    return "—" if v is None else f"{round(v * 100)}%"


def analyze(bp_path: Path, state_path: Path, label: str = "dry-run") -> dict:
    bp = json.loads(bp_path.read_text(encoding="utf-8"))
    raw_state = json.loads(state_path.read_text(encoding="utf-8"))
    state = raw_state["state"] if isinstance(raw_state, dict) and isinstance(raw_state.get("state"), dict) else raw_state
    eng = LearningEngine(bp, state)
    nodes = bp.get("nodes", [])
    items = bp.get("items", [])
    activities = bp.get("activities", [])
    diag_items = [i for i in items if i.get("phase") == "diagnostic"]
    post_items = [i for i in items if i.get("phase") in ("practice", "posttest", "transfer")]
    formal_post = [i for i in items if i.get("phase") in ("posttest", "transfer")]
    diag = eng.mastery(["diagnostic"])
    post_all = eng.mastery(["practice", "posttest", "transfer"])
    post_formal = eng.mastery(["posttest", "transfer"])
    diag_answered = [i for i in diag_items if i["id"] in eng.state["responses"]]
    diag_covered = {i["node"] for i in diag_answered}
    post_covered = {i["node"] for i in post_items if i["id"] in eng.state["responses"]}
    formal_covered = {i["node"] for i in formal_post if i["id"] in eng.state["responses"]}
    blind_assessed = [n["id"] for n in nodes if diag[n["id"]]["status"] == "learning"]
    unassessed = [n["id"] for n in nodes if diag[n["id"]]["status"] == "unassessed"]
    closed = [nid for nid in blind_assessed if post_all[nid]["mastered"]]
    completed_items = sum(1 for i in items if i["id"] in eng.state["responses"])
    completed_acts = sum(1 for a in activities if eng.state.get("activities", {}).get(a["id"]))
    row = []
    for n in nodes:
        nid = n["id"]
        row.append({
            "node": nid, "title": n.get("title", ""),
            "pre": diag[nid]["mastery"], "post_all": post_all[nid]["mastery"],
            "post_formal": post_formal[nid]["mastery"],
            "diag_n": len(diag[nid]["item_ids"]), "post_n": len(post_all[nid]["item_ids"]),
            "status": "mastered" if post_all[nid]["mastered"] else ("learning" if post_all[nid]["mastery"] is not None else "unassessed"),
        })
    metrics = {
        "blueprint": bp.get("id"), "label": label, "checked_on": date.today().isoformat(),
        "nodes": len(nodes), "items": len(items), "activities": len(activities),
        "diagnostic_answered": len(diag_answered), "diagnostic_items": len(diag_items),
        "diagnostic_node_coverage": f"{len(diag_covered)}/{len(nodes)}",
        "post_items_answered": sum(1 for i in post_items if i["id"] in eng.state["responses"]),
        "post_items": len(post_items), "post_node_coverage": f"{len(post_covered)}/{len(nodes)}",
        "formal_post_answered": sum(1 for i in formal_post if i["id"] in eng.state["responses"]),
        "formal_post_items": len(formal_post), "formal_post_node_coverage": f"{len(formal_covered)}/{len(nodes)}",
        "pre_avg": mean([diag[n["id"]]["mastery"] for n in nodes]),
        "post_avg": mean([post_all[n["id"]]["mastery"] for n in nodes]),
        "formal_post_avg": mean([post_formal[n["id"]]["mastery"] for n in nodes]),
        "assessed_blind_spots": blind_assessed, "unassessed_nodes": unassessed,
        "blind_spots_closed": closed,
        "blind_closure_rate": (len(closed) / len(blind_assessed)) if blind_assessed else None,
        "completion_items": f"{completed_items}/{len(items)}",
        "completion_activities": f"{completed_acts}/{len(activities)}",
        "reviews_in_queue": len(eng.state.get("reviews", {})),
        "reviews_due_today": len(eng.review_queue(date.today().isoformat())),
        "review_stages": dict(Counter(rev.get("stage") for rev in eng.state.get("reviews", {}).values())),
        "rows": row,
        "notes": [
            "系统性后测/迁移题量少；学后证据（练习+后测+迁移）用于前测—学后闭环分析。",
            "自动化干跑 / 模拟回答，不是真实学习者数据；真实试点需按 PILOT-PLAN.md 执行。",
        ],
    }
    REPORTS.mkdir(parents=True, exist_ok=True)
    base = f"pilot-{label}-{bp.get('id')}"
    (REPORTS / f"{base}.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = [f"# Pilot Report · {bp.get('title')} ({label})", "",
             f"- Blueprint: `{bp.get('id')}`", f"- Checked: {metrics['checked_on']}",
             f"- 数据性质：**自动化干跑 / 模拟回答，非真实学习者**", "",
             "## Summary", "",
             f"- 诊断题完成：{metrics['diagnostic_answered']}/{metrics['diagnostic_items']}；诊断节点覆盖：**{metrics['diagnostic_node_coverage']}**",
             f"- 学后证据（练习+后测+迁移）完成：{metrics['post_items_answered']}/{metrics['post_items']}；节点覆盖：**{metrics['post_node_coverage']}**",
             f"- 正式后测/迁移题完成：{metrics['formal_post_answered']}/{metrics['formal_post_items']}；节点覆盖：**{metrics['formal_post_node_coverage']}**",
             f"- 前测平均：{pct(metrics['pre_avg'])} → 学后平均：{pct(metrics['post_avg'])}；正式后测/迁移平均：{pct(metrics['formal_post_avg'])}",
             f"- 盲区闭合：{metrics['blind_spots_closed']} / {metrics['assessed_blind_spots']}（{pct(metrics['blind_closure_rate'])}）；未评估节点：{metrics['unassessed_nodes']}",
             f"- 完成度：题目 {metrics['completion_items']}，活动 {metrics['completion_activities']}；复习队列 {metrics['reviews_in_queue']} 个，今天到期 {metrics['reviews_due_today']} 个",
             "", "## Per-node evidence", "",
             "| Node | Title | Pre | Post (all) | Formal post | Diag n | Post n | Status |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    lines += [f"| {r['node']} | {r['title']} | {pct(r['pre'])} | {pct(r['post_all'])} | {pct(r['post_formal'])} | {r['diag_n']} | {r['post_n']} | {r['status']} |" for r in row]
    lines += ["", "## Notes", ""] + [f"- {n}" for n in metrics["notes"]]
    (REPORTS / f"{base}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return metrics


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Analyze a pilot state JSON against a blueprint")
    ap.add_argument("--blueprint", required=True)
    ap.add_argument("--state", required=True)
    ap.add_argument("--label", default="dry-run")
    args = ap.parse_args(argv)
    m = analyze(Path(args.blueprint), Path(args.state), args.label)
    print(f"[pilot] {m['label']} {m['blueprint']}: diag {m['diagnostic_node_coverage']} | post {m['post_node_coverage']} | "
          f"blind-closure {pct(m['blind_closure_rate'])} | items {m['completion_items']} | due {m['reviews_due_today']}")
    print(f"  report: {REPORTS / ('pilot-' + m['label'] + '-' + m['blueprint'] + '.md')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
