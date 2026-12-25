#!/usr/bin/env python3
"""Validate learn-kit-blueprint Learning Blueprint pilot files.

Runs JSON Schema (Draft 2020-12) plus cross-reference / coverage checks.
Usage: python validate_blueprints.py [blueprints_dir]
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT / "learning-blueprint.schema.json"
DEFAULT_DIR = ROOT / "blueprints"


def find_cycle(nodes: dict[str, dict]) -> list[str] | None:
    state: dict[str, int] = {}
    stack: list[str] = []

    def dfs(nid: str):
        if state.get(nid) == 1:
            return stack[stack.index(nid):] + [nid]
        if state.get(nid) == 2:
            return None
        state[nid] = 1
        stack.append(nid)
        for pre in nodes[nid].get("prerequisites", []):
            if pre in nodes:
                found = dfs(pre)
                if found:
                    return found
        stack.pop()
        state[nid] = 2
        return None

    for nid in nodes:
        found = dfs(nid)
        if found:
            return found
    return None


def check_blueprint(path: Path, schema: dict, validator: Draft202012Validator) -> tuple[list[str], dict]:
    errors: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        return [f"invalid JSON: {exc}"], {}
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path)):
        where = ".".join(str(x) for x in err.absolute_path) or "<root>"
        errors.append(f"schema[{where}]: {err.message}")

    nodes = {n.get("id"): n for n in data.get("nodes", []) if isinstance(n, dict)}
    items = {i.get("id"): i for i in data.get("items", []) if isinstance(i, dict)}
    acts = {a.get("id"): a for a in data.get("activities", []) if isinstance(a, dict)}
    sources = {s.get("id"): s for s in data.get("sources", []) if isinstance(s, dict)}

    for label, seq, key in (("node", nodes, "nodes"), ("item", items, "items"),
                            ("activity", acts, "activities"), ("source", sources, "sources")):
        if len(seq) != len(data.get(key, [])):
            errors.append(f"{key} IDs are missing or duplicated")

    used_sources: set[str] = set()
    for nid, node in nodes.items():
        for pre in node.get("prerequisites", []) or []:
            if pre not in nodes:
                errors.append(f"node {nid}: unknown prerequisite {pre}")
        if nid in (node.get("prerequisites") or []):
            errors.append(f"node {nid}: self prerequisite")
        for sid in node.get("source_ids", []) or []:
            used_sources.add(sid)
            if sid not in sources:
                errors.append(f"node {nid}: unknown source {sid}")
    cycle = find_cycle(nodes)
    if cycle:
        errors.append("prerequisite cycle: " + " -> ".join(cycle))

    node_items = Counter()
    for qid, item in items.items():
        nid = item.get("node")
        if nid not in nodes:
            errors.append(f"item {qid}: unknown node {nid}")
        else:
            node_items[nid] += 1
        for sid in item.get("source_ids", []) or []:
            used_sources.add(sid)
            if sid not in sources:
                errors.append(f"item {qid}: unknown source {sid}")
        kind = item.get("kind")
        opts = item.get("options") or {}
        ans = item.get("answer")
        if kind == "single_choice" and ans not in opts:
            errors.append(f"item {qid}: single_choice answer {ans!r} not in options")
        if kind == "multi_choice":
            if not isinstance(ans, list) or not ans:
                errors.append(f"item {qid}: multi_choice answer must be a non-empty array")
            elif any(a not in opts for a in ans):
                errors.append(f"item {qid}: multi_choice answer not in options")
        if kind == "rubric_task" and len(item.get("rubric") or []) < 2:
            errors.append(f"item {qid}: rubric_task needs at least 2 criteria")
        if kind == "numeric" and not isinstance(ans, (int, float)):
            errors.append(f"item {qid}: numeric answer must be a number")

    node_acts = Counter()
    for aid, act in acts.items():
        for nid in act.get("nodes", []) or []:
            if nid not in nodes:
                errors.append(f"activity {aid}: unknown node {nid}")
            else:
                node_acts[nid] += 1
        for sid in act.get("source_ids", []) or []:
            used_sources.add(sid)
            if sid not in sources:
                errors.append(f"activity {aid}: unknown source {sid}")

    for nid in nodes:
        if node_items[nid] == 0:
            errors.append(f"node {nid}: no assessment item")
        if node_acts[nid] == 0:
            errors.append(f"node {nid}: no learning activity")
    for sid in sources:
        if sid not in used_sources:
            errors.append(f"source {sid}: not referenced by any node/item/activity")

    summary = {
        "id": data.get("id"),
        "pattern": data.get("primary_pattern"),
        "nodes": len(nodes), "items": len(items), "activities": len(acts), "sources": len(sources),
        "item_kinds": dict(Counter(i.get("kind") for i in items.values())),
        "activity_patterns": dict(Counter(a.get("pattern") for a in acts.values())),
    }
    return errors, summary


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    folder = Path(args[0]).resolve() if args else DEFAULT_DIR
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    files = sorted(folder.glob("*.json"))
    if not files:
        print(f"no blueprint JSON files in {folder}")
        return 1
    total_errors = 0
    for path in files:
        errors, summary = check_blueprint(path, schema, validator)
        print(f"=== {path.name} ===")
        if summary:
            print(f"id={summary['id']} pattern={summary['pattern']} nodes={summary['nodes']} "
                  f"items={summary['items']} activities={summary['activities']} sources={summary['sources']}")
            print(f"item kinds: {summary['item_kinds']} | activity patterns: {summary['activity_patterns']}")
        if errors:
            total_errors += len(errors)
            print(f"FAILED ({len(errors)} error(s))")
            for err in errors:
                print(" -", err)
        else:
            print("PASS")
        print()
    print("BLUEPRINTS_PASS" if total_errors == 0 else f"BLUEPRINTS_FAILED ({total_errors} error(s))")
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
