#!/usr/bin/env python3
"""Trusted source -> blueprint pipeline for learn-kit-blueprint.

Stages:
  1. fetch: snapshot each source from a source pack (local file or URL) into
     sources/<pack>/ with a manifest (sha256, URL, license, usage note).
  2. qa: schema + cross-reference checks + citation coverage, answer/distractor
     quality, rubric checks, source snapshot/hash checks; writes a report.
  3. release: copy a passing blueprint into grounded/.

Usage:
  python authoring/pipeline.py fetch --all [--refetch]
  python authoring/pipeline.py qa --blueprint blueprints/..json --pack authoring/source_packs/..json [--release-dir grounded]
  python authoring/pipeline.py run --all [--refetch]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import markdownify
import requests
from bs4 import BeautifulSoup
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from validate_blueprints import SCHEMA_PATH, check_blueprint  # noqa: E402

SOURCES_DIR = ROOT / "sources"
REPORTS_DIR = ROOT / "reports"
PACKS_DIR = ROOT / "authoring" / "source_packs"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) learn-kit-blueprint/0.1"}
SUPPORTED_SOURCE_KINDS = {"web", "book", "video", "doc", "course", "other"}


def resolve_path(value: str) -> Path:
    p = Path(value).expanduser()
    if not p.is_absolute():
        p = ROOT / p
    return p.resolve()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def cleanup_text(text: str, limit: int = 140000) -> str:
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) > limit:
        text = text[:limit].rstrip() + "\n\n[local snapshot truncated for indexing]\n"
    return text


def fetch_url(url: str) -> tuple[str, int]:
    res = requests.get(url, headers=UA, timeout=30)
    res.raise_for_status()
    soup = BeautifulSoup(res.text, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "header", "footer", "nav", "aside", "form"]):
        tag.decompose()
    node = None
    for selector in (".prose", "article", ".markdown-body", "#mw-content-text", "main", "#content"):
        cand = soup.select_one(selector)
        if cand is not None and len(cand.get_text(" ", strip=True)) >= 300:
            node = cand
            break
    if node is None:
        node = soup.find("main") or soup.find("article") or soup.find("body")
    if node is None:
        return "", res.status_code
    text = markdownify.markdownify(str(node), heading_style="ATX")
    return cleanup_text(text), res.status_code


def snapshot_pack(pack_path: Path, refetch: bool = False) -> dict:
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    pack_id = pack["pack_id"]
    out_dir = SOURCES_DIR / pack_id
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"
    old = {}
    if manifest_path.exists():
        try:
            old = {x["id"]: x for x in json.loads(manifest_path.read_text(encoding="utf-8")).get("sources", [])}
        except Exception:
            old = {}
    entries = []
    errors = []
    for src in pack.get("sources", []):
        sid = src.get("id", "")
        title = src.get("title", "")
        if not sid or not title:
            errors.append(f"source missing id/title: {src}")
            continue
        if src.get("kind") not in SUPPORTED_SOURCE_KINDS:
            errors.append(f"source {sid}: unsupported kind {src.get('kind')!r}")
        for required in ("license", "usage_note"):
            if not str(src.get(required, "")).strip():
                errors.append(f"source {sid}: missing {required}")
        snapshot = out_dir / f"{sid}.md"
        origin = "local" if src.get("local_path") else "url"
        fetch_status = None
        if src.get("local_path"):
            lp = resolve_path(src["local_path"])
            if not lp.exists():
                errors.append(f"source {sid}: local_path not found: {lp}")
                continue
            body = lp.read_text(encoding="utf-8", errors="replace")
            fetch_status = "local"
        elif src.get("url"):
            if not refetch and snapshot.exists() and old.get(sid, {}).get("url") == src["url"]:
                body = snapshot.read_text(encoding="utf-8")
                # strip our header if reusing; keep simple hashes stable by reusing file
                entries.append({**old[sid], "reused": True})
                continue
            try:
                body, fetch_status = fetch_url(src["url"])
            except Exception as exc:  # noqa: BLE001
                errors.append(f"source {sid}: fetch failed: {exc}")
                continue
        else:
            errors.append(f"source {sid}: no local_path or url")
            continue
        if len(cleanup_text(body)) < 100:
            errors.append(f"source {sid}: snapshot too short ({len(body)} chars)")
        header = (
            f"# {title}\n\n"
            f"> Source: {src.get('url', 'local file')}\n"
            f"> Retrieved: {date.today().isoformat()}\n"
            f"> Kind: {src.get('kind')} · License: {src.get('license')}\n"
            f"> Usage: {src.get('usage_note')}\n\n---\n\n"
        )
        text = header + cleanup_text(body) + "\n"
        snapshot.write_text(text, encoding="utf-8")
        entries.append({
            "id": sid, "title": title, "kind": src.get("kind"), "url": src.get("url", ""),
            "origin": origin, "local_path": src.get("local_path", ""), "snapshot": f"sources/{pack_id}/{sid}.md",
            "sha256": sha256_text(text), "bytes": len(text.encode("utf-8")), "chars": len(text),
            "retrieved": date.today().isoformat(), "http_status": fetch_status,
            "license": src.get("license", ""), "usage_note": src.get("usage_note", ""),
        })
    manifest = {
        "pack_id": pack_id, "topic": pack.get("topic", ""), "blueprint": pack.get("blueprint", ""),
        "retrieved": date.today().isoformat(), "source_pack": f"authoring/source_packs/{pack_id}.json",
        "sources": entries, "errors": errors,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def load_manifest(pack_path: Path) -> dict:
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    path = SOURCES_DIR / pack["pack_id"] / "manifest.json"
    if not path.exists():
        raise FileNotFoundError(f"manifest not found: {path}; run `fetch` first")
    return json.loads(path.read_text(encoding="utf-8"))


def qa_blueprint(bp_path: Path, pack_path: Path, release_dir: Path | None = None) -> dict:
    bp = json.loads(bp_path.read_text(encoding="utf-8"))
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    manifest = load_manifest(pack_path)
    manifest_by_id = {s["id"]: s for s in manifest.get("sources", [])}
    errors: list[str] = []
    warnings: list[str] = []
    gates: list[tuple[str, str, str]] = []

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    base_errors, summary = check_blueprint(bp_path, schema, validator)
    errors.extend(base_errors)
    gates.append(("结构 / 引用 / 前置 DAG / 覆盖", "PASS" if not base_errors else "FAIL",
                  f"{len(base_errors)} error(s)" if base_errors else "schema + refs + coverage"))

    # Manifest and snapshots
    snap_errors = []
    source_rows = []
    bp_sources = {s["id"]: s for s in bp.get("sources", [])}
    for sid, s in bp_sources.items():
        ms = manifest_by_id.get(sid)
        if not ms:
            snap_errors.append(f"source {sid}: not in source pack {pack['pack_id']}")
            continue
        snap = ROOT / ms["snapshot"]
        if not snap.exists():
            snap_errors.append(f"source {sid}: snapshot missing: {snap}")
            continue
        text = snap.read_text(encoding="utf-8")
        if sha256_text(text) != ms.get("sha256"):
            snap_errors.append(f"source {sid}: snapshot sha256 differs from manifest")
        if len(text) < 200:
            snap_errors.append(f"source {sid}: snapshot too short")
        if s.get("url") and ms.get("url") and s["url"] != ms["url"]:
            snap_errors.append(f"source {sid}: URL mismatch between blueprint and manifest")
        if not str(ms.get("license", "")).strip() or not str(ms.get("usage_note", "")).strip():
            snap_errors.append(f"source {sid}: missing license/usage_note in manifest")
        source_rows.append({
            "id": sid, "title": s.get("title", ""), "origin": ms.get("origin"),
            "status": ms.get("http_status"), "chars": len(text),
            "sha": str(ms.get("sha256", ""))[:12], "license": ms.get("license", ""),
            "snapshot": ms.get("snapshot", ""),
        })
    if not source_rows:
        snap_errors.append("no sources matched manifest")
    extra_sources = set(manifest_by_id) - set(bp_sources)
    if extra_sources:
        warnings.append("source pack has unused sources: " + ", ".join(sorted(extra_sources)))
    errors.extend(snap_errors)
    gates.append(("来源快照 / URL / hash / 许可说明", "PASS" if not snap_errors else "FAIL",
                  f"{len(source_rows)} sources verified" if not snap_errors else f"{len(snap_errors)} error(s)"))

    # Quality gates on content
    choice_errors, numeric_errors, short_errors, rubric_errors, cite_errors, activity_errors = [], [], [], [], [], []
    items = bp.get("items", [])
    nodes = bp.get("nodes", [])
    activities = bp.get("activities", [])
    for n in nodes:
        if not n.get("source_ids"):
            cite_errors.append(f"node {n['id']}: no source_ids")
        if not n.get("misconceptions"):
            cite_errors.append(f"node {n['id']}: no misconceptions listed")
        if not (n.get("evidence") or []):
            cite_errors.append(f"node {n['id']}: no evidence")
    for a in activities:
        if not a.get("source_ids"):
            cite_errors.append(f"activity {a['id']}: no source_ids")
        if not a.get("feedback"):
            activity_errors.append(f"activity {a['id']}: no feedback")
        if int(a.get("duration_min", 0) or 0) <= 0:
            activity_errors.append(f"activity {a['id']}: duration_min must be positive")
        refs = {eid for eid in (a.get("nodes") or [])}
        if not refs:
            activity_errors.append(f"activity {a['id']}: no nodes")
    for it in items:
        if not it.get("source_ids"):
            cite_errors.append(f"item {it['id']}: no source_ids")
        if not str(it.get("explain", "")).strip():
            cite_errors.append(f"item {it['id']}: no explain")
        kind = it.get("kind")
        if kind in ("single_choice", "multi_choice"):
            opts = it.get("options") or {}
            norm = [re.sub(r"\s+", " ", str(v).strip().lower()) for v in opts.values()]
            if len(opts) < 3:
                choice_errors.append(f"item {it['id']}: fewer than 3 options")
            if len(norm) != len(set(norm)):
                choice_errors.append(f"item {it['id']}: duplicate option text")
            if any(not str(v).strip() for v in opts.values()):
                choice_errors.append(f"item {it['id']}: empty option")
            ans = it.get("answer")
            if kind == "single_choice":
                if ans not in opts:
                    choice_errors.append(f"item {it['id']}: answer not in options")
            else:
                if not isinstance(ans, list) or not ans or any(a not in opts for a in ans):
                    choice_errors.append(f"item {it['id']}: multi answer not in options")
        elif kind == "numeric":
            if not isinstance(it.get("answer"), (int, float)):
                numeric_errors.append(f"item {it['id']}: numeric answer must be number")
            if it.get("tolerance") is None:
                numeric_errors.append(f"item {it['id']}: missing tolerance")
        elif kind == "short_answer":
            if not str(it.get("answer", "")).strip():
                short_errors.append(f"item {it['id']}: empty short answer")
            if not it.get("keywords"):
                short_errors.append(f"item {it['id']}: short_answer needs keywords")
        elif kind == "rubric_task":
            rub = it.get("rubric") or []
            if len(rub) < 2:
                rubric_errors.append(f"item {it['id']}: rubric needs >=2 criteria")
            weights = [r.get("weight") for r in rub]
            if any(w is None for w in weights) or sum(float(w or 0) for w in weights) <= 0:
                rubric_errors.append(f"item {it['id']}: rubric weights missing/invalid")
            for r in rub:
                levels = r.get("levels") or []
                if len(levels) < 2:
                    rubric_errors.append(f"item {it['id']}: criterion {r.get('criterion')!r} needs >=2 levels")
                labels = [str(l.get("label", "")) for l in levels]
                if len(labels) != len(set(labels)):
                    rubric_errors.append(f"item {it['id']}: duplicate level labels")
                if any(not str(l.get("descriptor", "")).strip() for l in levels):
                    rubric_errors.append(f"item {it['id']}: empty level descriptor")
    errors += cite_errors + choice_errors + numeric_errors + short_errors + rubric_errors + activity_errors
    diag_errors = []
    formal_post_errors = []
    for n in nodes:
        nid = n["id"]
        if not any(i.get("node") == nid and i.get("phase") == "diagnostic" for i in items):
            diag_errors.append(f"node {nid}: no diagnostic item")
        if not any(i.get("node") == nid and i.get("phase") in ("posttest", "transfer") for i in items):
            formal_post_errors.append(f"node {nid}: no formal posttest/transfer item")
    errors += diag_errors + formal_post_errors
    gates.append(("诊断节点覆盖", "PASS" if not diag_errors else "FAIL",
                  "every node has a diagnostic item" if not diag_errors else f"{len(diag_errors)} node(s) missing diagnostic items"))
    gates.append(("正式后测/迁移节点覆盖", "PASS" if not formal_post_errors else "FAIL",
                  "every node has a formal posttest/transfer item" if not formal_post_errors else f"{len(formal_post_errors)} node(s) missing formal post items"))
    gates.append(("引用覆盖 / 可追溯", "PASS" if not cite_errors else "FAIL",
                  f"{len(cite_errors)} issue(s)" if cite_errors else "all nodes/items/activities cite sources"))
    gates.append(("选择题干扰项质量", "PASS" if not choice_errors else "FAIL",
                  f"{len(choice_errors)} issue(s)" if choice_errors else "options unique/non-empty, key valid"))
    gates.append(("数值 / 简答题答案质量", "PASS" if not (numeric_errors + short_errors) else "FAIL",
                  f"{len(numeric_errors) + len(short_errors)} issue(s)" if (numeric_errors + short_errors) else "numeric tolerance + short-answer keywords"))
    gates.append(("Rubric 完整性", "PASS" if not rubric_errors else "FAIL",
                  f"{len(rubric_errors)} issue(s)" if rubric_errors else "criteria/weights/levels/descriptors valid"))
    gates.append(("活动设计质量", "PASS" if not activity_errors else "FAIL",
                  f"{len(activity_errors)} issue(s)" if activity_errors else "duration/feedback/nodes present"))

    # Coverage matrix
    matrix_rows = []
    for n in nodes:
        nid = n["id"]
        matrix_rows.append({
            "node": nid, "title": n.get("title", ""),
            "items": [i["id"] for i in items if i.get("node") == nid],
            "activities": [a["id"] for a in activities if nid in (a.get("nodes") or [])],
            "sources": n.get("source_ids", []),
        })

    passed = not errors
    gates.append(("总质检", "PASS" if passed else "FAIL",
                  f"{len(errors)} error(s), {len(warnings)} warning(s)" if errors or warnings else "all gates passed"))

    report = {
        "blueprint": bp.get("id"), "title": bp.get("title"), "pack_id": pack["pack_id"],
        "checked_on": date.today().isoformat(), "status": "PASS" if passed else "FAIL",
        "errors": errors, "warnings": warnings, "gates": [{"gate": g, "result": r, "detail": d} for g, r, d in gates],
        "sources": source_rows, "coverage": matrix_rows,
        "counts": {"nodes": len(nodes), "items": len(items), "activities": len(activities),
                   "sources": len(bp_sources), "item_kinds": dict(Counter(i.get("kind") for i in items)),
                   "activity_patterns": dict(Counter(a.get("pattern") for a in activities))},
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_json = REPORTS_DIR / f"{bp.get('id')}-qa.json"
    report_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report_md = REPORTS_DIR / f"{bp.get('id')}-qa.md"
    lines = [f"# QA Report · {bp.get('title')}", "",
             f"- Blueprint: `{bp.get('id')}`", f"- Source pack: `{pack['pack_id']}`",
             f"- Checked: {report['checked_on']}", f"- Result: **{report['status']}**", ""]
    lines += ["## Gates", "", "| Gate | Result | Detail |", "| --- | --- | --- |"]
    lines += [f"| {g['gate']} | {g['result']} | {g['detail']} |" for g in report["gates"]]
    lines += ["", "## Sources", "", "| ID | Origin | Status | Chars | SHA256 | License |", "| --- | --- | --- | --- | --- | --- |"]
    lines += [f"| {s['id']} | {s['origin']} | {s['status']} | {s['chars']} | `{s['sha']}` | {s['license']} |" for s in source_rows]
    lines += ["", "## Coverage matrix", "", "| Node | Items | Activities | Sources |", "| --- | --- | --- | --- |"]
    lines += [f"| {m['node']} · {m['title']} | {', '.join(m['items'])} | {', '.join(m['activities'])} | {', '.join(m['sources'])} |" for m in matrix_rows]
    lines += ["", "## Errors", ""] + ([f"- {e}" for e in errors] if errors else ["- none"])
    lines += ["", "## Warnings", ""] + ([f"- {w}" for w in warnings] if warnings else ["- none"])
    report_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    released = None
    if passed and release_dir is not None:
        release_dir.mkdir(parents=True, exist_ok=True)
        target = release_dir / f"{bp.get('id')}.json"
        shutil.copy2(bp_path, target)
        released = str(target)
    return {**report, "report_md": str(report_md), "report_json": str(report_json), "released": released}


def print_manifest(manifest: dict):
    print(f"[fetch] {manifest['pack_id']}: {len(manifest['sources'])} sources")
    for s in manifest["sources"]:
        print(f"  {s['id']} {s['origin']} {s['http_status']} {s['chars']} chars -> {s['snapshot']}")
    for e in manifest.get("errors", []):
        print("  ERROR:", e)
    return 0 if not manifest.get("errors") else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="learn-kit-blueprint trusted source -> blueprint pipeline")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_fetch = sub.add_parser("fetch")
    p_fetch.add_argument("--pack", help="single pack JSON; omit with --all")
    p_fetch.add_argument("--all", action="store_true")
    p_fetch.add_argument("--refetch", action="store_true")
    p_qa = sub.add_parser("qa")
    p_qa.add_argument("--blueprint", required=True)
    p_qa.add_argument("--pack", required=True)
    p_qa.add_argument("--release-dir", default="grounded")
    p_run = sub.add_parser("run")
    p_run.add_argument("--all", action="store_true")
    p_run.add_argument("--refetch", action="store_true")
    args = ap.parse_args(argv)

    if args.cmd == "fetch":
        packs = sorted(PACKS_DIR.glob("*.json")) if args.all else [resolve_path(args.pack)]
        code = 0
        for p in packs:
            code |= print_manifest(snapshot_pack(p, refetch=args.refetch))
        return code

    if args.cmd == "qa":
        res = qa_blueprint(resolve_path(args.blueprint), resolve_path(args.pack),
                           resolve_path(args.release_dir) if args.release_dir else None)
        print(f"[qa] {res['blueprint']}: {res['status']} | {len(res['errors'])} error(s), {len(res['warnings'])} warning(s)")
        print(f"  report: {res['report_md']}")
        if res.get("released"):
            print(f"  released: {res['released']}")
        for e in res["errors"]:
            print("  ERROR:", e)
        return 0 if res["status"] == "PASS" else 1

    if args.cmd == "run":
        code = 0
        for pack_path in sorted(PACKS_DIR.glob("*.json")):
            pack = json.loads(pack_path.read_text(encoding="utf-8"))
            manifest_path = SOURCES_DIR / pack["pack_id"] / "manifest.json"
            if args.refetch or not manifest_path.exists():
                print_manifest(snapshot_pack(pack_path, refetch=args.refetch))
            bp_path = ROOT / pack["blueprint"]
            res = qa_blueprint(bp_path, pack_path, ROOT / "grounded")
            print(f"[qa] {res['blueprint']}: {res['status']} | {len(res['errors'])} error(s)"
                  + (f" | released -> {res['released']}" if res.get("released") else ""))
            for e in res["errors"]:
                print("  ERROR:", e)
            code |= 0 if res["status"] == "PASS" else 1
        return code
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
