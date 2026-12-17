#!/usr/bin/env python3
"""Build the self-contained pstack agent edition and publish it to Gitee main.

Branches on https://gitee.com/theshyxin/pstack:
  - upstream : raw backnotprop/pstack upstream snapshot (auto-mirrored by GHA)
  - base     : raw backnotprop/pstack main snapshot (auto-mirrored by GHA)
  - main     : this agent edition, rebuilt from base by this script

Overlay applied on top of base:
  1. skills/tdd -> skills/tdd-pstack, skills/teach -> skills/teach-pstack
     and all pstack-internal references are rewritten to the new names.
  2. Default harness Cursor -> generic agent (~/.agents paths):
     setup-pstack, poteto-agent, and the poteto-mode Harness section.
  3. Adds AGENT-EDITION.md and a pointer in the mirror README section.

After publishing main (unless --no-install), installs the edition locally with
cn-skills for the requested agents.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_REPO_URL = "https://gitee.com/theshyxin/pstack.git"
DEFAULT_AGENTS = "codebuddy,claude-code,codex,workbuddy,opencode,dsh"
TEXT_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".ts", ".tsx", ".js", ".sh", ".py", ".txt", ".mdc"}

AGENT_EDITION = """# Agent edition (Gitee `main`)

This `main` branch is a self-contained agent edition built from `base` (the
harness-neutral snapshot of `backnotprop/pstack`) by the `sync-pstack` skill
in the SHYXIN/skills repository.

## What changes from base

- The conflicting `tdd` skill is installed as `tdd-pstack` (frontmatter
  `name: tdd-pstack`). Router tables, relative skill links, and command
  examples inside pstack point to `tdd-pstack`, so they never resolve to
  another skill set's `tdd`.
- The conflicting `teach` skill is installed as `teach-pstack`, with the same
  internal reference rewrite.
- The default harness is a generic agent under `~/.agents/`:
  - `setup-pstack` writes `~/.agents/pstack-models.md` by default; the Cursor
    rule file is optional.
  - `agents/poteto-agent.md` looks up `poteto-mode` via `~/.agents/skills/`
    by default.
  - The `poteto-mode` Harness section lists `~/.agents/` first; Cursor stays
    supported as an option.
- Cursor compatibility notes, `.cursor-plugin/`, and `automations/benny/`
  remain in place for Cursor users.

## Branches

- `upstream`: raw `cursor/plugins/pstack` snapshot (mirrored from
  `backnotprop/pstack` `upstream`).
- `base`: `backnotprop/pstack` `main` snapshot with its harness-neutral edits.
- `main`: this agent edition, rebuilt from `base` by `sync-pstack`.

Do not edit `main` by hand. Edit the overlay in `sync-pstack` and rerun it.
The weekly GitHub Action only updates `upstream` and `base`.
"""

README_EDITION_BLOCK = """
## Agent edition (this Gitee `main`)

This `main` branch is a self-contained agent edition rebuilt from `base` (the `backnotprop/pstack` mirror) by `/sync-pstack`:

- The conflicting `tdd` / `teach` skills are renamed to `tdd-pstack` / `teach-pstack` and all pstack-internal references are rewritten to match, so they coexist with other skill sets.
- The default harness is a generic agent (`~/.agents/pstack-models.md`, `~/.agents/skills/`); Cursor remains supported as an option.
- See [AGENT-EDITION.md](./AGENT-EDITION.md). Do not edit `main` by hand; run `/sync-pstack` to rebuild it.

"""

SETUP_BLOCK_OLD = """Write pstack's model settings, one model per role:

- **Cursor:** `~/.cursor/rules/pstack-models.mdc`, an always-applied rule.
- **Claude Code:** `~/.claude/rules/pstack-models.md`. Claude Code loads every file in `~/.claude/rules/` into each new session.
- **Every other harness** (Codex, Pi, OpenCode, and others): `~/.agents/pstack-models.md`. These harnesses don't load it on their own, so pstack skills read this file when they pick a model.

"The settings file" below means the file for your harness. In Claude Code, if that file is missing, read `~/.agents/pstack-models.md` instead, where older versions of this skill wrote it.
"""

SETUP_BLOCK_NEW = """Write pstack's model settings, one model per role:

- **Default (generic agent):** `~/.agents/pstack-models.md`. This edition defaults to a generic agent; pstack skills read this file when they pick a model.
- **Claude Code:** `~/.claude/rules/pstack-models.md`. Claude Code loads every file in `~/.claude/rules/` into each new session.
- **Cursor (optional):** `~/.cursor/rules/pstack-models.mdc`, an always-applied rule. Cursor is still supported, but it is not the default in this edition.

"The settings file" below means `~/.agents/pstack-models.md` unless you are in Claude Code or Cursor. In Claude Code, if that file is missing, read `~/.agents/pstack-models.md` instead, where older versions of this skill wrote it.
"""

SETUP_DETECT_OLD = "(Cursor `Task`, Claude Code `Agent`, OpenCode `task`, Codex `spawn_agent`)"
SETUP_DETECT_NEW = "(your harness's subagent tool: Claude Code `Agent`, OpenCode `task`, Codex `spawn_agent`, Cursor `Task`)"

SETUP_WRITE_OLD = (
    "In Cursor, include the frontmatter below with `alwaysApply: true`. In other harnesses, "
    "write the settings file without the frontmatter (start at the first `#` line). "
    "Overwrite the whole file so re-runs stay idempotent. Shape:"
)
SETUP_WRITE_NEW = (
    "Only in Cursor, include the frontmatter below with `alwaysApply: true`. In the default "
    "generic agent and other non-Cursor harnesses, write the settings file without the "
    "frontmatter (start at the first `#` line). Overwrite the whole file so re-runs stay "
    "idempotent. Shape:"
)

SETUP_CONFIRM_OLD = (
    "Tell the user which file was written. In Cursor and Claude Code, it applies to new sessions. "
    "In other harnesses, pstack skills read `~/.agents/pstack-models.md` when they pick a model. "
    "Re-running this skill updates it."
)
SETUP_CONFIRM_NEW = (
    "Tell the user which file was written. In the default generic agent, pstack skills read "
    "`~/.agents/pstack-models.md` when they pick a model. In Claude Code and Cursor, the rule "
    "applies to new sessions. Re-running this skill updates it."
)

POTETO_AGENT_OLD = (
    "Use the absolute path your parent gave you. With no path, before any other work, search "
    "`~/.cursor/plugins/` for a file whose path ends in `skills/poteto-mode/SKILL.md`. If more "
    "than one file matches, use the copy whose `.cursor-plugin/plugin.json` has the highest `version`."
)
POTETO_AGENT_NEW = (
    "Use the absolute path your parent gave you. With no path, before any other work, read "
    "`~/.agents/skills/poteto-mode/SKILL.md` (or search `~/.agents/skills/` for a file whose path "
    "ends in `skills/poteto-mode/SKILL.md`). If more than one file matches, use the copy whose "
    "`plugin.json` (or `.cursor-plugin/plugin.json` for a Cursor plugin install) has the highest `version`."
)

POTETO_MODE_OPEN_OLD = (
    "pstack was written for Cursor. In another harness (Claude Code, Codex, Pi, OpenCode, Antigravity, "
    "and others), read Cursor-specific instructions in this skill, its playbooks, and the routed skills "
    "through these mappings. If you can't tell which harness you are, check which of the paths below exist."
)
POTETO_MODE_OPEN_NEW = (
    "pstack was written for Cursor. This edition defaults to a generic agent: skill folders, model "
    "settings, and agent lookups use the `~/.agents/` paths below unless your harness says otherwise, "
    "and Cursor is still supported. In another harness (Claude Code, Codex, Pi, OpenCode, Antigravity, "
    "and others), read Cursor-specific instructions in this skill, its playbooks, and the routed skills "
    "through these mappings. If you can't tell which harness you are, check which of the paths below exist."
)

POTETO_MODE_MODELS_OLD = (
    "- **Model settings.** Cursor loads `~/.cursor/rules/pstack-models.mdc` and Claude Code loads "
    "`~/.claude/rules/pstack-models.md` automatically. Elsewhere, `/setup-pstack` writes "
    "`~/.agents/pstack-models.md`. Read it at task start if it exists. If a model name doesn't resolve "
    "in your harness, use its closest equivalent. Cursor puts the reasoning level and speed in the model "
    "name (`-xhigh`, `-fast`). Elsewhere, set the level with your subagent tool's effort option if it "
    "has one (`effort` on Claude Code's `Agent`), and skip what your tool can't set."
)
POTETO_MODE_MODELS_NEW = (
    "- **Model settings.** This edition defaults to `~/.agents/pstack-models.md`; `/setup-pstack` writes "
    "it, so read it at task start if it exists. Claude Code loads `~/.claude/rules/pstack-models.md` "
    "automatically, and Cursor loads `~/.cursor/rules/pstack-models.mdc`. If a model name doesn't resolve "
    "in your harness, use its closest equivalent. Cursor puts the reasoning level and speed in the model "
    "name (`-xhigh`, `-fast`). Elsewhere, set the level with your subagent tool's effort option if it "
    "has one (`effort` on Claude Code's `Agent`), and skip what your tool can't set."
)

POTETO_MODE_FOLDERS_OLD = (
    "- **Skill folders.** Project: `.cursor/skills/` (Cursor), `.claude/skills/` (Claude Code), "
    "`.pi/skills/` (Pi), `.agents/skills/` (Codex, OpenCode, and others). User: `~/.cursor/skills/`, "
    "`~/.claude/skills/`, `~/.pi/agent/skills/`, `~/.codex/skills/`, `~/.gemini/config/skills/` "
    "(Antigravity), `~/.agents/skills/`."
)
POTETO_MODE_FOLDERS_NEW = (
    "- **Skill folders.** Default (generic agent): `.agents/skills/` in the project and `~/.agents/skills/` "
    "for the user. Other harnesses: `.cursor/skills/` and `~/.cursor/skills/` (Cursor), `.claude/skills/` "
    "and `~/.claude/skills/` (Claude Code), `.pi/skills/` and `~/.pi/agent/skills/` (Pi), "
    "`~/.codex/skills/` (Codex), and `~/.gemini/config/skills/` (Antigravity)."
)


def run(cmd, cwd=None, check=True, capture=False):
    printable = " ".join(str(c) for c in cmd)
    if not capture:
        print(f"+ {printable}", flush=True)
    result = subprocess.run(
        [str(c) for c in cmd],
        cwd=str(cwd) if cwd else None,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.STDOUT if capture else None,
        encoding="utf-8",
        errors="replace",
    )
    if check and result.returncode != 0:
        if capture:
            print(result.stdout, file=sys.stderr)
        raise RuntimeError(f"command failed ({result.returncode}): {printable}")
    return result


def git(repo: Path, *args, check=True, capture=False):
    return run(["git", "-C", str(repo), *args], check=check, capture=capture)


def replace_required(text: str, old: str, new: str, label: str) -> str:
    if old not in text:
        raise RuntimeError(f"overlay anchor not found in upstream base: {label}")
    return text.replace(old, new, 1)


def rewrite_references(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    original = text

    # Skill directory paths (links in README/docs/poteto-help, and dir names in prose).
    text = text.replace("skills/tdd/", "skills/tdd-pstack/")
    text = text.replace("skills/teach/", "skills/teach-pstack/")

    # Slash-command references: /tdd -> /tdd-pstack, /teach -> /teach-pstack.
    text = re.sub(r"(?<![\w-])/tdd(?![\w-])", "/tdd-pstack", text)
    text = re.sub(r"(?<![\w-])/teach(?![\w-])", "/teach-pstack", text)

    # Inline code and bold skill-name mentions.
    text = text.replace("`tdd`", "`tdd-pstack`")
    text = text.replace("`teach`", "`teach-pstack`")
    text = text.replace("**tdd**", "**tdd-pstack**")
    text = text.replace("**teach**", "**teach-pstack**")

    # README quick-reference key: "tdd:               /tdd implement".
    text = re.sub(r"(?m)^tdd:\s+", "tdd-pstack:        ", text)

    # Any remaining bare lowercase "tdd" token in this repo is a skill reference.
    text = re.sub(r"(?<![\w-])tdd(?![\w-])", "tdd-pstack", text)

    if text != original:
        path.write_text(text, encoding="utf-8")
    return original


def apply_overlay(repo: Path) -> None:
    skills = repo / "skills"
    tdd_dir, teach_dir = skills / "tdd", skills / "teach"
    if not tdd_dir.is_dir() or not teach_dir.is_dir():
        raise RuntimeError("expected skills/tdd and skills/teach in base, not found")
    if (skills / "tdd-pstack").exists() or (skills / "teach-pstack").exists():
        raise RuntimeError("base already contains -pstack skill directories; refusing to double-apply")

    shutil.move(str(tdd_dir), str(skills / "tdd-pstack"))
    shutil.move(str(teach_dir), str(skills / "teach-pstack"))

    for item in sorted(repo.rglob("*")):
        if ".git" in item.parts or not item.is_file():
            continue
        if item.suffix.lower() not in TEXT_SUFFIXES:
            continue
        rewrite_references(item)

    for dirname, old_name, new_name in (
        ("tdd-pstack", "tdd", "tdd-pstack"),
        ("teach-pstack", "teach", "teach-pstack"),
    ):
        skill = skills / dirname / "SKILL.md"
        content = skill.read_text(encoding="utf-8")
        pattern = re.compile(rf"(?m)^name: {re.escape(old_name)}$")
        if re.search(rf"(?m)^name: {re.escape(new_name)}$", content):
            continue  # already rewritten by the global tdd reference pass
        if not pattern.search(content):
            raise RuntimeError(f"frontmatter name: {old_name} not found in {skill}")
        skill.write_text(pattern.sub(f"name: {new_name}", content, count=1), encoding="utf-8")

    setup = repo / "skills" / "setup-pstack" / "SKILL.md"
    content = setup.read_text(encoding="utf-8")
    content = replace_required(content, SETUP_BLOCK_OLD, SETUP_BLOCK_NEW, "setup-pstack path block")
    content = replace_required(content, SETUP_DETECT_OLD, SETUP_DETECT_NEW, "setup-pstack detect line")
    content = replace_required(content, SETUP_WRITE_OLD, SETUP_WRITE_NEW, "setup-pstack write rule")
    content = replace_required(content, SETUP_CONFIRM_OLD, SETUP_CONFIRM_NEW, "setup-pstack confirm line")
    setup.write_text(content, encoding="utf-8")

    poteto_agent = repo / "agents" / "poteto-agent.md"
    content = poteto_agent.read_text(encoding="utf-8")
    content = replace_required(content, POTETO_AGENT_OLD, POTETO_AGENT_NEW, "agents/poteto-agent.md lookup")
    poteto_agent.write_text(content, encoding="utf-8")

    poteto_mode = repo / "skills" / "poteto-mode" / "SKILL.md"
    content = poteto_mode.read_text(encoding="utf-8")
    content = replace_required(content, POTETO_MODE_OPEN_OLD, POTETO_MODE_OPEN_NEW, "poteto-mode harness intro")
    content = replace_required(content, POTETO_MODE_MODELS_OLD, POTETO_MODE_MODELS_NEW, "poteto-mode model settings")
    content = replace_required(content, POTETO_MODE_FOLDERS_OLD, POTETO_MODE_FOLDERS_NEW, "poteto-mode skill folders")
    poteto_mode.write_text(content, encoding="utf-8")


def verify_overlay(repo: Path) -> None:
    errors = []
    skills = repo / "skills"
    if (skills / "tdd").exists() or (skills / "teach").exists():
        errors.append("skills/tdd or skills/teach still exists")
    for dirname, expected in (("tdd-pstack", "tdd-pstack"), ("teach-pstack", "teach-pstack")):
        skill = skills / dirname / "SKILL.md"
        if not skill.exists():
            errors.append(f"missing {skill.relative_to(repo)}")
            continue
        head = "\n".join(skill.read_text(encoding="utf-8").splitlines()[:6])
        if f"name: {expected}" not in head.replace("\r\n", "\n"):
            errors.append(f"{skill.relative_to(repo)} does not declare name: {expected}")

    forbidden = {
        "slash-command /tdd": re.compile(r"(?<![\w-])/tdd(?![\w-])"),
        "slash-command /teach": re.compile(r"(?<![\w-])/teach(?![\w-])"),
        "path skills/tdd/": re.compile(r"skills/tdd/"),
        "path skills/teach/": re.compile(r"skills/teach/"),
        "backtick tdd": re.compile(r"`tdd`"),
        "backtick teach": re.compile(r"`teach`"),
        "bold tdd": re.compile(r"\*\*tdd\*\*"),
        "bold teach": re.compile(r"\*\*teach\*\*"),
        "frontmatter name tdd": re.compile(r"(?m)^name: (tdd|teach)\s*$"),
    }
    for item in sorted(repo.rglob("*")):
        if ".git" in item.parts or not item.is_file():
            continue
        if item.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = item.read_text(encoding="utf-8", errors="replace")
        if item.name == "AGENT-EDITION.md":
            continue
        if item.name == "README.md":
            # The Agent edition block explains the rename and intentionally names the old skills.
            text = text.replace(README_EDITION_BLOCK, "")
        for label, pattern in forbidden.items():
            if pattern.search(text):
                errors.append(f"{item.relative_to(repo).as_posix()}: still matches {label}")

    setup = (skills / "setup-pstack" / "SKILL.md").read_text(encoding="utf-8")
    if "- **Default (generic agent):** `~/.agents/pstack-models.md`" not in setup:
        errors.append("setup-pstack: default generic agent model path missing")
    if SETUP_BLOCK_OLD.splitlines()[2] in setup:
        errors.append("setup-pstack: old Cursor-first bullet still present")

    agent = (repo / "agents" / "poteto-agent.md").read_text(encoding="utf-8")
    if "`~/.agents/skills/poteto-mode/SKILL.md`" not in agent:
        errors.append("agents/poteto-agent.md: default ~/.agents/skills lookup missing")
    if "search `~/.cursor/plugins/`" in agent:
        errors.append("agents/poteto-agent.md: old Cursor default lookup still present")

    mode = (skills / "poteto-mode" / "SKILL.md").read_text(encoding="utf-8")
    if "This edition defaults to a generic agent" not in mode:
        errors.append("poteto-mode: generic agent default intro missing")
    if "Default (generic agent): `.agents/skills/`" not in mode:
        errors.append("poteto-mode: default skill folders missing")

    if errors:
        raise RuntimeError("overlay verification failed:\n  - " + "\n  - ".join(errors))


def add_edition_docs(repo: Path) -> None:
    (repo / "AGENT-EDITION.md").write_text(AGENT_EDITION, encoding="utf-8")
    readme = repo / "README.md"
    text = readme.read_text(encoding="utf-8")
    if "<!-- mirror:end -->" not in text:
        raise RuntimeError("README.md mirror:end marker not found")
    if "## Agent edition (this Gitee `main`)" in text:
        return
    text = text.replace("<!-- mirror:end -->", README_EDITION_BLOCK + "<!-- mirror:end -->", 1)
    readme.write_text(text, encoding="utf-8")


def fetch_branch(repo: Path, branch: str) -> bool:
    result = git(
        repo,
        "fetch",
        "--no-tags",
        "origin",
        f"+refs/heads/{branch}:refs/remotes/origin/{branch}",
        check=False,
        capture=True,
    )
    return result.returncode == 0


def prepare_worktree(repo: Path, dry_run: bool) -> None:
    git(repo, "init", "-q")
    git(repo, "remote", "add", "origin", repo_url_holder["url"])
    ok_main = fetch_branch(repo, "main")
    ok_base = fetch_branch(repo, "base")
    fetch_branch(repo, "upstream")

    if not ok_base:
        if not ok_main:
            raise RuntimeError("cannot fetch Gitee main or base; check repository URL / network credentials")
        main_readme = git(repo, "show", "origin/main:README.md", capture=True, check=False)
        if main_readme.returncode == 0 and "## Agent edition (this Gitee `main`)" in main_readme.stdout:
            raise RuntimeError(
                "remote base branch is missing but main is already the agent edition; "
                "trigger the Sync pstack to Gitee workflow or restore base from backnotprop/pstack first"
            )
        print("remote base branch missing: seeding base from current Gitee main (raw mirror)")
        if dry_run:
            git(repo, "update-ref", "refs/remotes/origin/base", git(repo, "rev-parse", "origin/main", capture=True).stdout.strip())
        else:
            git(repo, "push", "origin", "refs/remotes/origin/main:refs/heads/base")
            if not fetch_branch(repo, "base"):
                raise RuntimeError("failed to seed and fetch base branch")

    base_ref = git(repo, "rev-parse", "origin/base", capture=True).stdout.strip()
    git(repo, "checkout", "-q", "-B", "main", base_ref)
    run(["git", "-C", str(repo), "config", "user.name", "sync-pstack"])
    run(["git", "-C", str(repo), "config", "user.email", "sync-pstack@users.noreply.github.com"])


repo_url_holder = {"url": DEFAULT_REPO_URL}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="build and verify the edition locally; do not push or install")
    parser.add_argument("--no-install", action="store_true", help="skip local cn-skills install after pushing")
    parser.add_argument("--repo-url", default=os.environ.get("PSTACK_GITEE_URL", DEFAULT_REPO_URL))
    parser.add_argument("--agents", default=os.environ.get("PSTACK_AGENTS", DEFAULT_AGENTS))
    parser.add_argument("--keep-workdir", action="store_true", help="keep the temporary git worktree for inspection")
    args = parser.parse_args()
    repo_url_holder["url"] = args.repo_url

    workdir = Path(tempfile.mkdtemp(prefix="sync-pstack-"))
    try:
        prepare_worktree(workdir, args.dry_run)
        apply_overlay(workdir)
        add_edition_docs(workdir)
        verify_overlay(workdir)
        git(workdir, "add", "-A")
        base_short = git(workdir, "rev-parse", "--short", "origin/base", capture=True).stdout.strip()
        version = "?"
        for candidate in (workdir / "plugin.json", workdir / ".cursor-plugin" / "plugin.json"):
            if candidate.exists():
                m = re.search(r'"version"\s*:\s*"([^"]+)"', candidate.read_text(encoding="utf-8"))
                if m:
                    version = m.group(1)
                    break
        status = git(workdir, "status", "--porcelain", capture=True).stdout.strip()
        if not status:
            print("edition tree is identical to base; nothing to commit")
        else:
            git(workdir, "commit", "-q", "-m", f"agent-edition: pstack {version} from base {base_short}")
        head = git(workdir, "rev-parse", "HEAD", capture=True).stdout.strip()
        head_tree = git(workdir, "rev-parse", "HEAD^{tree}", capture=True).stdout.strip()
        remote_main = git(workdir, "rev-parse", "origin/main", capture=True, check=False)
        remote_tree = None
        if remote_main.returncode == 0:
            remote_tree = git(workdir, "rev-parse", "origin/main^{tree}", capture=True, check=False).stdout.strip()

        print(f"pstack version: {version}")
        print(f"built commit: {head[:12]} (base {base_short[:12]})")

        changed = " | ".join(git(workdir, "diff", "--stat", "origin/base..HEAD", capture=True).stdout.strip().splitlines())
        print("diff stat:\n" + changed)

        if args.dry_run:
            print("dry-run: verified overlay; not pushing and not installing")
            return 0

        if head_tree == remote_tree:
            print("Gitee main already has this edition tree; skip push")
        else:
            git(workdir, "push", "--force", "origin", "HEAD:refs/heads/main")
            print("pushed agent edition to Gitee main")

        if args.no_install:
            print("--no-install: skipped local cn-skills install")
            return 0

        cn = shutil.which("cn-skills")
        if not cn:
            raise RuntimeError("cn-skills not found in PATH; install cn-skills-cli or rerun with --no-install")
        cmd = [
            cn,
            "add",
            args.repo_url,
            "--copy",
            "--yes",
            "--global",
            "--agent",
            args.agents,
        ]
        print("installing edition locally via cn-skills ...")
        result = run(cmd, check=False)
        if result.returncode != 0:
            raise RuntimeError(
                "cn-skills add failed after pushing Gitee main; rerun the install command manually "
                f"or rerun this script (it will skip an unchanged push): {' '.join(cmd)}"
            )
        print("local install finished")
        return 0
    finally:
        if args.keep_workdir:
            print(f"kept workdir: {workdir}")
        else:
            shutil.rmtree(workdir, ignore_errors=True)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 - CLI surface
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
