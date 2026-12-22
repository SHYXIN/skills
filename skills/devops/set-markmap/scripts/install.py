#!/usr/bin/env python3
"""Install or update the mindmap-markmap-viewer skill into local agent skill dirs.

Primary target: ~/.agents/skills/mindmap-markmap-viewer
Secondary targets (only if their parent skills dir already exists):
  ~/.claude/skills, ~/.codex/skills, ~/.codebuddy/skills,
  ~/.workbuddy/skills, ~/.config/opencode/skills

Standard library only. Idempotent: re-running updates the installed copies.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

UPSTREAM_URL = "https://github.com/Jaderson-bit/mindmap-markmap-viewer.git"
SKILL_NAME = "mindmap-markmap-viewer"
REQUIRED = ("SKILL.md", "scripts/render_markmap.py", "assets/vendor")


def other_agent_skill_dirs():
    home = Path.home()
    return [
        home / ".claude" / "skills",
        home / ".codex" / "skills",
        home / ".codebuddy" / "skills",
        home / ".workbuddy" / "skills",
        home / ".config" / "opencode" / "skills",
    ]


def stage_source(source: str, workdir: Path):
    """Return (staged_skill_dir, revision_label). Accepts a git URL or local dir."""
    local = Path(source).expanduser()
    repo = workdir / "repo"
    if local.exists() and local.is_dir():
        shutil.copytree(local, repo, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        return repo, "local:" + str(local.resolve())

    git = shutil.which("git")
    if not git:
        raise RuntimeError("未找到 git；请先安装 Git，或用 --source 指向本地已克隆的目录")
    res = subprocess.run(
        [git, "clone", "--depth", "1", "--quiet", source, str(repo)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if res.returncode != 0:
        detail = (res.stderr or res.stdout or "").strip()
        raise RuntimeError("git clone 失败：" + (detail or "未知错误"))
    rev = subprocess.run(
        [git, "-C", str(repo), "rev-parse", "--short", "HEAD"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return repo, (rev.stdout.strip() or source)


def validate(repo: Path):
    missing = [rel for rel in REQUIRED if not (repo / rel).exists()]
    if missing:
        raise RuntimeError(
            "克隆下来的目录不像 mindmap-markmap-viewer，缺少：" + ", ".join(missing)
        )


def copy_skill(src: Path, dest: Path):
    """Copy skill contents over dest without copying VCS/cache dirs."""
    dest.mkdir(parents=True, exist_ok=True)
    skip = {".git", "__pycache__", ".DS_Store"}
    ignore = shutil.ignore_patterns(*skip)
    for item in src.iterdir():
        if item.name in skip:
            continue
        target = dest / item.name
        if item.is_dir():
            shutil.copytree(item, target, dirs_exist_ok=True, ignore=ignore)
        else:
            shutil.copy2(item, target)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="安装/更新 mindmap-markmap-viewer，并同步到已存在的各 agent 技能目录"
    )
    parser.add_argument(
        "--source", default=UPSTREAM_URL,
        help="git 仓库 URL 或本地目录（默认官方 GitHub）",
    )
    parser.add_argument(
        "--no-sync", action="store_true",
        help="只安装到 ~/.agents/skills，不复制到其他 agent 技能目录",
    )
    args = parser.parse_args(argv)

    home = Path.home()
    primary = home / ".agents" / "skills" / SKILL_NAME

    try:
        with tempfile.TemporaryDirectory(prefix="markmap-install-") as tmp:
            staged, revision = stage_source(args.source, Path(tmp))
            validate(staged)

            copy_skill(staged, primary)
            print(f"[ok] source   : {args.source} @ {revision}")
            print(f"[ok] installed: {primary}")

            synced, skipped = [], []
            if not args.no_sync:
                seen = {primary.resolve()}
                for parent in other_agent_skill_dirs():
                    if not parent.is_dir():
                        skipped.append(str(parent))
                        continue
                    dest = parent / SKILL_NAME
                    try:
                        key = dest.resolve()
                    except OSError:
                        key = dest
                    if key in seen:
                        skipped.append(str(parent) + " (same target)")
                        continue
                    seen.add(key)
                    copy_skill(staged, dest)
                    synced.append(str(dest))
                for path in synced:
                    print(f"[ok] synced   : {path}")
                for path in skipped:
                    print(f"[skip] {path}")
            else:
                print("[skip] sync to other agents (--no-sync)")

        print("[done] 新开一个 agent 会话后生效；或让当前 agent 重新读取技能目录。")
        print("[next] python <set-markmap>\\scripts\\build_mindmap.py outline.md -o outline.html")
        return 0
    except (RuntimeError, OSError) as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
