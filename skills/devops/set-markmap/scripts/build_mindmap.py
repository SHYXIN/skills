#!/usr/bin/env python3
"""Build a single-file offline interactive mind map (markmap) from a Markdown outline.

Uses the installed mindmap-markmap-viewer skill (Python standard library only),
then patches the generated page so the map fills the visible pane (`100vh`)
instead of the upstream hard-coded 888px height, and re-fits on window resize.

Usage:
  python build_mindmap.py outline.md                    # -> outline.html
  python build_mindmap.py outline.md -o out.html --expand-level 3
  python build_mindmap.py outline.md --search "显卡"
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SKILL_NAME = "mindmap-markmap-viewer"

REFIT_SCRIPT = r"""
<script>
(function () {
  var timer;
  function refit() {
    var btn = document.querySelector('.mm-toolbar-item[title="Fit window size"]');
    if (btn) btn.click();
  }
  window.addEventListener("resize", function () {
    clearTimeout(timer);
    timer = setTimeout(refit, 120);
  });
  setTimeout(refit, 250);
})();
</script>
"""


def candidate_skill_dirs():
    home = Path.home()
    return [
        home / ".agents" / "skills" / SKILL_NAME,
        home / ".claude" / "skills" / SKILL_NAME,
        home / ".codex" / "skills" / SKILL_NAME,
        home / ".codebuddy" / "skills" / SKILL_NAME,
        home / ".workbuddy" / "skills" / SKILL_NAME,
        home / ".config" / "opencode" / "skills" / SKILL_NAME,
    ]


def find_markmap_skill(explicit: str | None) -> Path:
    if explicit:
        p = Path(explicit).expanduser().resolve()
        for cand in (p, p.parent, p.parent.parent):
            if (cand / "scripts" / "render_markmap.py").is_file():
                return cand
        raise RuntimeError(
            "--skill-dir 下找不到 scripts/render_markmap.py：" + str(p)
        )
    for p in candidate_skill_dirs():
        if (p / "scripts" / "render_markmap.py").is_file():
            return p
    raise RuntimeError(
        "找不到 mindmap-markmap-viewer 技能。先运行 "
        "<set-markmap>/scripts/install.py，或用 --skill-dir 指定其根目录。"
    )


def make_responsive(html: str) -> str:
    """Replace upstream's fixed 888px map height with viewport height + refit."""
    html = re.sub(
        r"html, body \{ margin:0; padding:0;",
        "html, body { margin:0; padding:0; height:100%;",
        html,
        count=1,
    )
    html, n = re.subn(
        r"#markmap \{ width:100%; height:\d+px; display:block; \}",
        "#markmap { width:100%; height:100vh; min-height:280px; display:block; }",
        html,
        count=1,
    )
    if n == 0 and "height:100vh" not in html:
        # Upstream layout changed: inject an override style instead of failing.
        override = (
            "<style>\n"
            "html, body { height:100%; }\n"
            "#markmap { width:100%; height:100vh !important; min-height:280px; display:block; }\n"
            "</style>\n"
        )
        m = re.search(r"<!doctype html>", html, flags=re.I)
        if m:
            html = html[: m.end()] + "\n" + override + html[m.end():]
        else:
            html = override + html
    if 'window.addEventListener("resize"' not in html:
        html = html + REFIT_SCRIPT
    return html


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Markdown 大纲 -> 单文件离线交互思维导图（含 100vh 自适应修复）"
    )
    parser.add_argument("input", help="Markdown 大纲文件路径")
    parser.add_argument("-o", "--output", help="输出 HTML 路径（默认：输入同名 .html）")
    parser.add_argument(
        "--expand-level", type=int, metavar="N",
        help="初始展开层级（覆盖 frontmatter）；-1 = 全部展开",
    )
    parser.add_argument(
        "--search", metavar="QUERY",
        help="按关键词过滤（保留命中节点及其祖先/子孙，自动全部展开）",
    )
    parser.add_argument(
        "--background", default="#0a0f14",
        help="页面背景色（默认 #0a0f14；白字必须配深色底）",
    )
    parser.add_argument(
        "--skill-dir",
        help="mindmap-markmap-viewer 根目录（默认自动在常见 agent 技能目录里查找）",
    )
    args = parser.parse_args(argv)

    inp = Path(args.input).expanduser()
    if not inp.is_file():
        print(f"[error] 输入文件不存在：{inp}", file=sys.stderr)
        return 2

    try:
        root = find_markmap_skill(args.skill_dir)
        sys.path.insert(0, str(root / "scripts"))
        from render_markmap import (  # noqa: E402
            apply_presets, build_html, filter_markmap, set_expand_level,
        )

        md = inp.read_text(encoding="utf-8")
        src = apply_presets(md)

        if args.search:
            src, matched = filter_markmap(src, args.search)
            if matched == 0:
                print(f"[error] 没有节点命中关键词：{args.search}", file=sys.stderr)
                return 2
            print(f"[ok] search '{args.search}': {matched} matching node(s)")

        if args.expand_level is not None:
            src = set_expand_level(src, args.expand_level)

        html = build_html(src, height=900, background=args.background)
        html = make_responsive(html)

        out = Path(args.output).expanduser() if args.output else inp.with_suffix(".html")
        if out.exists() and out.is_dir():
            out = out / (inp.stem + ".html")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")

        external = bool(
            re.search(r"<script[^>]+\bsrc\s*=|<link[^>]+\bhref\s*=", html, flags=re.I)
        )
        print(f"[ok] skill  : {root}")
        print(f"[ok] output : {out} ({out.stat().st_size / 1024:.0f} KB)")
        print(
            "[ok] check  : offline=" + ("no" if external else "yes")
            + ", 100vh=" + ("yes" if "height:100vh" in html else "no")
            + ", refit=" + ("yes" if 'window.addEventListener("resize"' in html else "no")
        )
        return 0
    except (RuntimeError, OSError) as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
