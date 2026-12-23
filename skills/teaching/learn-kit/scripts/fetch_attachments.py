#!/usr/bin/env python3
"""Collect real learning attachments for a learn-kit pack.

Agent workflow helper:
  1. The agent explores the topic and writes a plan JSON (list of items):
       {"id":"A1","module":"模块名","title":"资料标题","url":"https://...",
        "use":"什么时候看","kind":"auto|md|markdown|pdf|pdf_snapshot|url","filename":"可选文件名"}
  2. This script verifies the URL and saves an offline copy into <out-dir>/附件:
       - web pages default to cleaned Markdown snapshots (md/markdown/auto/page)
       - real PDFs download directly as .pdf (kind pdf or URL ending .pdf)
       - other direct files (.md/.csv/.txt/.json/.xml) download as-is
       - kind pdf_snapshot prints a webpage to PDF via Edge/Chrome
       - kind url/online keeps the URL only
     and merges the resulting `attachments` entries into --result and/or --spec.
  3. If a page cannot be fetched/snapshotted, the item is kept as URL-only with a
     clear status/reason (never fabricated as an offline file).

Usage:
  python fetch_attachments.py plan.json --out-dir <pack_dir> --spec pack.json [--result attachments.json]
  python fetch_attachments.py plan.json --out-dir <pack_dir> --result attachments.json --proxy http://127.0.0.1:7897
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import date
from pathlib import Path

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36 learn-kit/1.0")


def find_browser(explicit: str | None = None) -> str | None:
    cands = []
    if explicit:
        cands.append(explicit)
    env_b = os.environ.get("LEARNKIT_BROWSER")
    if env_b:
        cands.append(env_b)
    cands += [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for name in ("msedge", "microsoft-edge", "chrome", "google-chrome", "chromium"):
        w = shutil.which(name)
        if w:
            cands.append(w)
    for c in cands:
        if c and Path(c).is_file():
            return str(c)
    return None


def safe_name(text: str, limit: int = 72) -> str:
    s = re.sub(r'[\\/:*?"<>|\r\n\t]+', "_", str(text or "")).strip()
    s = re.sub(r"\s+", " ", s)
    return s[:limit].rstrip(" .") or "attachment"


def probe(url: str, timeout: int = 25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read(4096)
        return r.status, (r.headers.get("Content-Type") or ""), r.geturl(), data


def fetch_html(url: str, timeout: int = 45) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def retry_call(fn, attempts: int = 3):
    last = None
    for i in range(attempts):
        try:
            return fn()
        except Exception as exc:  # transient TLS resets are common on corporate networks
            last = exc
            if i < attempts - 1:
                time.sleep(1.5 * (i + 1))
    raise last


def download(url: str, dest: Path, timeout: int = 60):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    if not data:
        raise RuntimeError("empty response")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


def snapshot_pdf(browser: str, url: str, dest: Path, proxy: str = "", timeout: int = 90):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        dest.unlink()
    with tempfile.TemporaryDirectory(prefix="learnkit-edge-") as profile:
        cmd = [
            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
            "--virtual-time-budget=9000", "--ignore-certificate-errors",
            f"--user-data-dir={profile}", f"--print-to-pdf={dest}",
        ]
        if proxy:
            cmd.append(f"--proxy-server={proxy}")
        cmd.append(url)
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=timeout)
    if not dest.is_file():
        raise RuntimeError("browser produced no PDF: " + (res.stderr or res.stdout or "")[-160:].replace("\n", " "))
    head = dest.read_bytes()[:5]
    if head != b"%PDF-":
        raise RuntimeError("snapshot output is not a PDF")
    if dest.stat().st_size < 20000:
        raise RuntimeError(f"snapshot PDF too small: {dest.stat().st_size} bytes")


def html_to_markdown(html_bytes: bytes, url: str, fetch_date: str) -> str:
    """Extract the main article of an HTML page and return clean Markdown."""
    from bs4 import BeautifulSoup
    from markdownify import markdownify as html2md

    soup = BeautifulSoup(html_bytes, "html.parser")
    for tag in soup(["script", "style", "noscript", "nav", "header", "footer",
                     "aside", "form", "iframe", "svg"]):
        tag.decompose()
    main = (soup.select_one("main") or soup.select_one("article")
            or soup.select_one("[role=main]") or soup.body or soup)
    body_md = html2md(str(main), heading_style="ATX")
    body_md = re.sub(r"\n{3,}", "\n\n", body_md).strip()
    if len(body_md) < 200:
        raise RuntimeError(f"extracted article too short ({len(body_md)} chars)")
    title = (soup.title.get_text(strip=True) if soup.title else "") or url
    return (f"# {title}\n\n> 来源：{url}\n> 获取日期：{fetch_date}（learn-kit 网页 Markdown 快照）\n\n"
            f"{body_md}\n")


def classify(url: str, kind: str, content_type: str):
    """Return (flow, ext). Web pages default to clean Markdown, not PDF."""
    path = url.split("?")[0].lower()
    ext = Path(path).suffix
    if kind in ("url", "online"):
        return "url", ""
    if kind == "pdf_snapshot":
        return "pdf_snapshot", ".pdf"
    if kind == "pdf" or path.endswith(".pdf") or "application/pdf" in (content_type or "").lower():
        return "pdf", ".pdf"
    if ext in (".md", ".markdown", ".txt", ".csv", ".json", ".xml"):
        return "file", ext
    if kind in ("auto", "page", "md", "markdown"):
        return "md", ".md"
    raise ValueError(f"unsupported kind: {kind}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Download/snapshot real attachments for learn-kit")
    ap.add_argument("plan", help="plan JSON: list of items or {items:[...]}")
    ap.add_argument("--out-dir", required=True, help="pack output directory (files go to <out-dir>/附件)")
    ap.add_argument("--spec", help="optional pack JSON to update with attachments")
    ap.add_argument("--result", help="optional path to write attachments JSON")
    ap.add_argument("--browser", help="explicit Edge/Chrome executable for webpage PDF snapshots")
    ap.add_argument("--proxy", default="", help="proxy URL for urllib and headless browser, e.g. http://127.0.0.1:7897")
    ap.add_argument("--date", default=date.today().isoformat(), help="fetch date stored in metadata")
    args = ap.parse_args(argv)

    if args.proxy:
        for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
            os.environ[k] = args.proxy

    plan_obj = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    items = plan_obj.get("items", []) if isinstance(plan_obj, dict) else plan_obj
    out_dir = Path(args.out_dir).resolve()
    att_dir = out_dir / "附件"
    att_dir.mkdir(parents=True, exist_ok=True)
    browser = find_browser(args.browser)
    results = []
    offline = 0
    for idx, item in enumerate(items):
        item = dict(item)
        aid = item.get("id") or f"A{idx+1}"
        title = item.get("title") or item.get("url") or aid
        url = (item.get("url") or "").strip()
        kind = item.get("kind") or "auto"
        file_rel = ""
        status = ""
        typ = ""
        reason = ""
        if not url:
            # local file provided directly by the user
            local_src = item.get("source_file") or item.get("file") or ""
            src = Path(local_src).expanduser()
            if src.is_file() and src.stat().st_size > 0:
                target_name = safe_name(item.get("filename") or f"{aid}_{title}{src.suffix}")
                dest = att_dir / target_name
                shutil.copy2(src, dest)
                file_rel = "附件/" + target_name
                typ = item.get("type") or "原始文档"
                status = "离线可用"
                offline += 1
            else:
                status = "待补充（无 URL 且本地源文件不存在）"
        else:
            ext = Path(url.split("?")[0]).suffix
            probe_err = ""
            content_type = ""
            try:
                http_status, content_type, _final, _head = retry_call(lambda: probe(url))
            except Exception as exc:
                probe_err = str(exc)[:140]
                http_status = None

            if not probe_err:
                try:
                    flow, ext = classify(url, kind, content_type)
                    if flow == "url":
                        status = "仅在线"
                        typ = "在线页面"
                    else:
                        base = item.get("filename")
                        if not base:
                            base = f"{aid}_{safe_name(title)}"
                        else:
                            base = safe_name(base)
                        if Path(base).suffix.lower() != ext:
                            base = base + ext
                        # keep filenames unique
                        dest = att_dir / base
                        if dest.exists():
                            dest = att_dir / f"{aid}_{base}"
                        if flow == "pdf":
                            download(url, dest)
                            head = dest.read_bytes()[:5]
                            if head != b"%PDF-":
                                raise RuntimeError("downloaded file is not a PDF")
                            typ = "PDF 原始文档" if url.split("?")[0].lower().endswith(".pdf") or kind == "pdf" else "网页 PDF 快照"
                        elif flow == "file":
                            download(url, dest)
                            typ = {".md": "Markdown", ".markdown": "Markdown", ".txt": "文本",
                                   ".csv": "CSV", ".json": "JSON", ".xml": "XML"}.get(ext.lower(), "原始文件")
                        elif flow == "md":
                            html_bytes = retry_call(lambda: fetch_html(url))
                            md_text = html_to_markdown(html_bytes, url, args.date)
                            dest.parent.mkdir(parents=True, exist_ok=True)
                            dest.write_text(md_text, encoding="utf-8")
                            typ = "网页 Markdown 快照"
                        elif flow == "pdf_snapshot":
                            if not browser:
                                raise RuntimeError("no Edge/Chrome found for webpage PDF snapshot; pass --browser or use kind=md/url")
                            snapshot_pdf(browser, url, dest, proxy=args.proxy)
                            typ = "网页 PDF 快照"
                        else:
                            raise RuntimeError("unsupported flow")
                        if not dest.is_file() or dest.stat().st_size <= 0:
                            raise RuntimeError("saved file is missing/empty")
                        file_rel = "附件/" + dest.name
                        status = "离线可用"
                        offline += 1
                except Exception as exc:
                    status = "仅在线（自动保存失败：" + str(exc)[:100] + "）"
                    typ = "在线页面"
                    reason = str(exc)[:200]
            else:
                # Some servers block scripted probes but browser may still work.
                if browser and kind not in ("url", "online", "md", "markdown", "auto", "page"):
                    try:
                        base = safe_name(item.get("filename") or f"{aid}_{safe_name(title)}")
                        if not base.lower().endswith(".pdf"):
                            base += ".pdf"
                        dest = att_dir / base
                        snapshot_pdf(browser, url, dest, proxy=args.proxy)
                        file_rel = "附件/" + dest.name
                        status = "离线可用"
                        typ = "网页 PDF 快照"
                        offline += 1
                    except Exception as exc2:
                        status = "仅在线（抓取失败：" + (probe_err or str(exc2))[:90] + "）"
                        typ = "在线页面"
                        reason = (probe_err + " / " + str(exc2))[:200]
                else:
                    status = "仅在线（抓取失败：" + probe_err[:100] + "）"
                    typ = "在线页面"
                    reason = probe_err

        rec = {
            "id": aid,
            "module": item.get("module", ""),
            "title": title,
            "type": typ or item.get("type", ""),
            "file": file_rel,
            "url": url,
            "use": item.get("use", ""),
            "date": args.date,
            "status": status,
        }
        if reason:
            rec["note"] = reason
        results.append(rec)
        if file_rel:
            print(f"[ok] {aid}: offline 附件/{Path(file_rel).name}")
        else:
            print(f"[url] {aid}: {status} -> {url}")

    if args.result:
        rp = Path(args.result)
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[ok] wrote {rp}")
    if args.spec:
        sp = Path(args.spec)
        spec = json.loads(sp.read_text(encoding="utf-8"))
        existing = spec.get("attachments", [])
        by_id = {a.get("id"): a for a in existing}
        order = [a.get("id") for a in existing]
        for rec in results:
            rid = rec.get("id")
            if rid not in by_id:
                order.append(rid)
            by_id[rid] = rec
        spec["attachments"] = [by_id[i] for i in order]
        sp.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[ok] updated spec attachments: {sp}")
    print(f"ATTACHMENTS_FETCHED total={len(results)} offline={offline} online_only={len(results) - offline}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
