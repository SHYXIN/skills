#!/usr/bin/env python3
"""Automated dry-run pilot (simulated responses) for all three pilot blueprints
(GPU concept + Git procedure + English writing).

NOT human learner data. Produces state JSON under pilot/runs and reports under
pilot/reports using pilot/pilot.py. Real learner sessions follow PILOT-PLAN.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "pilot"))
from engine.learning_engine import LearningEngine  # noqa: E402
from pilot import analyze  # noqa: E402

RUNS = ROOT / "pilot" / "runs"


def correct_answer(item):
    kind = item["kind"]
    if kind == "rubric_task":
        return {"rubric_score": 1.0}
    if kind == "multi_choice":
        return list(item["answer"])
    return item["answer"]


def simulate(bp_path: Path, profile: str) -> dict:
    bp = json.loads(bp_path.read_text(encoding="utf-8"))
    eng = LearningEngine(bp)
    items = list(eng.items.values())
    diag = [i for i in items if i.get("phase") == "diagnostic"]
    # Simulated learner: answers most diagnostic items, misses the first non-trivial one;
    # completes practice/transfer/posttest after study, with one rubric at partial level.
    missed = None
    for item in diag:
        if missed is None and item.get("kind") == "single_choice" and item.get("id") not in ("Q1",):
            missed = item["id"]
            if item.get("options"):
                wrong = next((k for k in sorted(item["options"]) if k != item["answer"]), item["answer"])
                eng.record_response(item["id"], wrong, when="2026-12-25")
                continue
        ans = correct_answer(item)
        if isinstance(ans, dict):
            eng.record_response(item["id"], None, rubric_score=ans["rubric_score"], when="2026-12-25")
        else:
            eng.record_response(item["id"], ans, when="2026-12-25")
    for item in items:
        if item.get("phase") == "diagnostic":
            continue
        if item.get("kind") == "rubric_task":
            eng.record_response(item["id"], None, rubric_score=0.5, when="2026-12-25")
        elif item.get("kind") == "multi_choice":
            eng.record_response(item["id"], list(item["answer"]), when="2026-12-25")
        else:
            eng.record_response(item["id"], item["answer"], when="2026-12-25")
    for act in bp.get("activities", []):
        eng.toggle_activity(act["id"])
    RUNS.mkdir(parents=True, exist_ok=True)
    state = eng.state_dict()
    path = RUNS / f"{bp['id']}-{profile}.json"
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    analyze(bp_path, path, label=profile)
    return state


def main() -> int:
    for name in ("01-gpu-memory.json", "02-git-branching.json", "03-english-topic-sentence.json"):
        p = ROOT / "blueprints" / name
        simulate(p, "dry-run")
        print(f"[dry-run] {name} done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
