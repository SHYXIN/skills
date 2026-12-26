#!/usr/bin/env python3
"""Build the self-contained bro agent edition and publish it to Gitee main.

Branches on https://gitee.com/theshyxin/bro:
  - base : raw backnotprop/bro main snapshot (auto-mirrored by GHA)
  - main : this agent edition, rebuilt from base by this script

Overlay applied on top of base:
  1. skills/bro -> skills/bro-bro, skills/sharpen -> skills/sharpen-bro,
     skills/recap -> skills/recap-bro (frontmatter name, plugin.json,
     skills.sh.json, README list, agents/openai.yaml and command mentions updated).
  2. Adds AGENT-EDITION.md and an Agent edition section in README.md.

After publishing main (unless --no-install), installs the edition locally with
cn-skills for the requested agents.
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
from pathlib import Path

DEFAULT_REPO_URL = "git@gitee.com:theshyxin/bro.git"
DEFAULT_UPSTREAM_URL = "https://github.com/backnotprop/bro.git"
DEFAULT_UPSTREAM_REF = "main"
DEFAULT_AGENTS = "codebuddy,claude-code,codex,workbuddy,opencode,dsh"
TEXT_SUFFIXES = {".md", ".json", ".yaml", ".yml"}
RENAMES = {
    "bro": "bro-bro",
    "sharpen": "sharpen-bro",
    "recap": "recap-bro",
}

AGENT_EDITION = """# Agent edition (Gitee `main`)

This `main` branch is a self-contained agent edition built from `base` (the
`backnotprop/bro` mirror) by the `sync-bro` skill in the SHYXIN/skills
repository.

## What changes from base

- `skills/bro` is installed as `bro-bro` (frontmatter `name: bro-bro`) so it
  never clashes with pstack's `bro`.
- `skills/sharpen` is installed as `sharpen-bro` (pstack already ships its own
  `sharpen`).
- `skills/recap` is installed as `recap-bro` (dsh-tui has a built-in `/recap`).
- References in README, `.claude-plugin/plugin.json`, `skills.sh.json`, and
  the renamed skills' `agents/openai.yaml` are updated to the new names.
- All other bro skills keep their upstream names and content.

## Branches

- `base`: raw `backnotprop/bro` `main` snapshot (mirrored by GHA).
- `main`: this agent edition, rebuilt from `base` by `sync-bro`.

Do not edit `main` by hand. Edit the overlay in `sync-bro` and rerun it.
The weekly GitHub Action only updates `base`.
"""

README_EDITION_BLOCK = """## Agent edition (this Gitee `main`)

This `main` branch is a self-contained agent edition rebuilt from `base` (the `backnotprop/bro` mirror) by `/sync-bro`:

- Three conflicting skills are renamed: `bro` → `bro-bro`, `sharpen` → `sharpen-bro`, `recap` → `recap-bro`, so they never clash with pstack's `bro`/`sharpen` or dsh-tui's built-in `/recap`. Plugin manifests and agent prompts are updated to match.
- Install this edition: `cn-skills add https://gitee.com/theshyxin/bro --copy --yes --global --agent <agents>`.
- See [AGENT-EDITION.md](./AGENT-EDITION.md). Do not edit `main` by hand; run `/sync-bro` to rebuild it.

"""


def write_lf(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")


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


def rewrite_commands(text: str) -> str:
    for old, new in RENAMES.items():
        text = re.sub(rf"(?<![\w-])/{re.escape(old)}(?![\w-])", f"/{new}", text)
        text = re.sub(rf"\${re.escape(old)}(?![\w-])", f"${new}", text)
    return text


def apply_overlay(repo: Path) -> None:
    skills = repo / "skills"
    for old, new in RENAMES.items():
        if not (skills / old).is_dir():
            raise RuntimeError(f"expected skills/{old} in base, not found")
        if (skills / new).exists():
            raise RuntimeError(f"base already contains skills/{new}; refusing to double-apply")
    for old, new in RENAMES.items():
        shutil.move(str(skills / old), str(skills / new))

    for old, new in RENAMES.items():
        skill_dir = skills / new
        skill_md = skill_dir / "SKILL.md"
        content = rewrite_commands(skill_md.read_text(encoding="utf-8"))
        name_pattern = re.compile(rf"(?m)^name:\s*{re.escape(old)}\s*$")
        if not name_pattern.search(content):
            raise RuntimeError(f"frontmatter name: {old} not found in {skill_md}")
        content = name_pattern.sub(f"name: {new}", content, count=1)
        write_lf(skill_md, content)

        yaml_path = skill_dir / "agents" / "openai.yaml"
        yaml = yaml_path.read_text(encoding="utf-8")
        yaml = replace_required(
            yaml,
            f'display_name: "{old}"',
            f'display_name: "{new}"',
            f"{new}/agents/openai.yaml display_name",
        )
        yaml = re.sub(rf"\${re.escape(old)}(?![\w-])", f"${new}", yaml)
        if f"${new}" not in yaml:
            raise RuntimeError(f"dollar command ${old} not found in {yaml_path}")
        write_lf(yaml_path, yaml)

    plugin_path = repo / ".claude-plugin" / "plugin.json"
    plugin = json.loads(plugin_path.read_text(encoding="utf-8"))
    plugin["skills"] = [
        f"./skills/{RENAMES.get(p.rsplit('/', 1)[-1], p.rsplit('/', 1)[-1])}" for p in plugin["skills"]
    ]
    write_lf(plugin_path, json.dumps(plugin, ensure_ascii=False, indent=2) + "\n")

    skills_sh_path = repo / "skills.sh.json"
    skills_sh = json.loads(skills_sh_path.read_text(encoding="utf-8"))
    for grouping in skills_sh.get("groupings", []):
        grouping["skills"] = [RENAMES.get(n, n) for n in grouping.get("skills", [])]
    write_lf(skills_sh_path, json.dumps(skills_sh, ensure_ascii=False, indent=2) + "\n")

    codex_plugin_path = repo / ".codex-plugin" / "plugin.json"
    if codex_plugin_path.exists():
        codex = json.loads(codex_plugin_path.read_text(encoding="utf-8"))
        prompts = codex.get("interface", {}).get("defaultPrompt", [])
        for i, prompt in enumerate(prompts):
            if prompt == "Bro, say that again without the jargon.":
                prompts[i] = "Use $bro-bro to say that again without the jargon."
        write_lf(codex_plugin_path, json.dumps(codex, ensure_ascii=False, indent=2) + "\n")

    readme_path = repo / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    for old, new in RENAMES.items():
        readme = replace_required(
            readme,
            f"- `{old}`:",
            f"- `{new}`:",
            f"README skill list line for {old}",
        )
    if "## Agent edition (this Gitee `main`)" not in readme:
        readme = replace_required(
            readme,
            "## Skills\n",
            README_EDITION_BLOCK + "## Skills\n",
            "README ## Skills heading",
        )
    write_lf(readme_path, readme)

    write_lf(repo / "AGENT-EDITION.md", AGENT_EDITION)


def verify_overlay(repo: Path) -> None:
    errors = []
    skills = repo / "skills"
    for old, new in RENAMES.items():
        if (skills / old).exists():
            errors.append(f"skills/{old} still exists")
        skill = skills / new / "SKILL.md"
        if not skill.exists():
            errors.append(f"missing {skill.relative_to(repo)}")
            continue
        head = "\n".join(skill.read_text(encoding="utf-8").splitlines()[:6])
        if f"name: {new}" not in head.replace("\r\n", "\n"):
            errors.append(f"{skill.relative_to(repo)} does not declare name: {new}")
        yaml_path = skills / new / "agents" / "openai.yaml"
        yaml = yaml_path.read_text(encoding="utf-8") if yaml_path.exists() else ""
        if f'display_name: "{new}"' not in yaml:
            errors.append(f"{yaml_path.relative_to(repo)} display_name is not {new}")
        if f"${new}" not in yaml:
            errors.append(f"{yaml_path.relative_to(repo)} default_prompt does not reference ${new}")

    plugin_path = repo / ".claude-plugin" / "plugin.json"
    plugin = json.loads(plugin_path.read_text(encoding="utf-8"))
    expected_paths = {f"./skills/{new}" for new in RENAMES.values()}
    if not expected_paths.issubset(set(plugin.get("skills", []))):
        errors.append("plugin.json is missing renamed skill paths")
    for old in RENAMES:
        if f"./skills/{old}" in plugin.get("skills", []):
            errors.append(f"plugin.json still lists ./skills/{old}")

    skills_sh = json.loads((repo / "skills.sh.json").read_text(encoding="utf-8"))
    listed = {n for g in skills_sh.get("groupings", []) for n in g.get("skills", [])}
    if not set(RENAMES.values()).issubset(listed):
        errors.append("skills.sh.json is missing renamed skills")
    for old in RENAMES:
        if old in listed:
            errors.append(f"skills.sh.json still lists {old}")

    readme = (repo / "README.md").read_text(encoding="utf-8")
    if "## Agent edition (this Gitee `main`)" not in readme:
        errors.append("README.md is missing Agent edition block")
    for old, new in RENAMES.items():
        if f"- `{old}`:" in readme:
            errors.append(f"README.md still lists skill {old}")
        if f"- `{new}`:" not in readme:
            errors.append(f"README.md is missing skill list entry {new}")
    if not (repo / "AGENT-EDITION.md").exists():
        errors.append("AGENT-EDITION.md missing")

    forbidden = {
        "path skills/<old>(/)": re.compile(r"skills/(bro|sharpen|recap)(?=[\"'/\s])"),
        "slash-command /<old>": re.compile(r"(?<![\w-])/(bro|sharpen|recap)(?![\w-])"),
        "dollar $<old>": re.compile(r"\$(bro|sharpen|recap)(?![\w-])"),
        "frontmatter name: <old>": re.compile(r"(?m)^name:\s*(bro|sharpen|recap)\s*$"),
        "openai display_name <old>": re.compile(r'display_name:\s*"(bro|sharpen|recap)"'),
    }
    for item in sorted(repo.rglob("*")):
        if ".git" in item.parts or not item.is_file():
            continue
        if item.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if item.name == "AGENT-EDITION.md":
            continue
        text = item.read_text(encoding="utf-8", errors="replace")
        if item.name == "README.md":
            text = text.replace(README_EDITION_BLOCK, "")
        for label, pattern in forbidden.items():
            if pattern.search(text):
                errors.append(f"{item.relative_to(repo).as_posix()}: still matches {label}")

    if errors:
        raise RuntimeError("overlay verification failed:\n  - " + "\n  - ".join(errors))


def fetch_ref(repo: Path, url: str, ref: str, dest: str) -> bool:
    result = git(
        repo,
        "fetch",
        "--no-tags",
        url,
        f"+refs/heads/{ref}:{dest}",
        check=False,
        capture=True,
    )
    return result.returncode == 0


def prepare_worktree(repo: Path, args) -> None:
    git(repo, "init", "-q")
    git(repo, "remote", "add", "origin", args.repo_url)

    if args.base_url:
        base_ref = args.base_ref or DEFAULT_UPSTREAM_REF
        if not fetch_ref(repo, args.base_url, base_ref, "refs/remotes/base/head"):
            raise RuntimeError(f"cannot fetch {base_ref} from {args.base_url}")
        base_commit = git(repo, "rev-parse", "refs/remotes/base/head", capture=True).stdout.strip()
    else:
        ok_base = fetch_ref(repo, "origin", "base", "refs/remotes/origin/base")
        if ok_base:
            base_commit = git(repo, "rev-parse", "origin/base", capture=True).stdout.strip()
        else:
            seed_url = args.seed_url or DEFAULT_UPSTREAM_URL
            seed_ref = args.seed_ref or DEFAULT_UPSTREAM_REF
            if not fetch_ref(repo, seed_url, seed_ref, "refs/remotes/seed/head"):
                raise RuntimeError(
                    f"remote base branch is missing and cannot fetch seed {seed_ref} from {seed_url}"
                )
            base_commit = git(repo, "rev-parse", "refs/remotes/seed/head", capture=True).stdout.strip()
            print(f"remote base branch missing: seeding base from {seed_url} {seed_ref}")
            if not args.dry_run:
                git(repo, "push", "origin", f"{base_commit}:refs/heads/base")
                print("seeded remote base branch")

    fetch_ref(repo, "origin", "main", "refs/remotes/origin/main")
    git(repo, "checkout", "-q", "-B", "main", base_commit)
    git(repo, "config", "user.name", "sync-bro")
    git(repo, "config", "user.email", "sync-bro@users.noreply.github.com")


def derive_install_url(repo_url: str) -> str:
    if repo_url.startswith("git@gitee.com:"):
        return "https://gitee.com/" + repo_url[len("git@gitee.com:"):].removesuffix(".git")
    return repo_url.removesuffix(".git")


def ensure_default_branch_main(repo: Path, repo_url: str) -> None:
    """cn-skills clones the remote default branch; it must be main, not base."""
    result = git(repo, "ls-remote", "--symref", repo_url, "HEAD", check=False, capture=True)
    if result.returncode == 0 and "ref: refs/heads/main" in result.stdout:
        return
    raise RuntimeError(
        "Gitee default branch is not main (probably base, the first pushed branch). "
        "Set the repository default branch to main (Gitee repo settings or API "
        "PATCH /repos/{owner}/{repo} with default_branch=main) and rerun; "
        "otherwise cn-skills would install the upstream unrenamed skills from base."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="build and verify the edition locally; do not push or install")
    parser.add_argument("--no-install", action="store_true", help="skip local cn-skills install after pushing")
    parser.add_argument("--repo-url", default=os.environ.get("BRO_GITEE_URL", DEFAULT_REPO_URL))
    parser.add_argument("--install-url", default=os.environ.get("BRO_INSTALL_URL", ""))
    parser.add_argument("--agents", default=os.environ.get("BRO_AGENTS", DEFAULT_AGENTS))
    parser.add_argument("--base-url", default="", help="fetch base from this repo instead of Gitee origin/base (for dry-run before the Gitee repo exists)")
    parser.add_argument("--base-ref", default="")
    parser.add_argument("--seed-url", default="")
    parser.add_argument("--seed-ref", default="")
    parser.add_argument("--keep-workdir", action="store_true", help="keep the temporary git worktree for inspection")
    args = parser.parse_args()
    if not args.install_url:
        args.install_url = derive_install_url(args.repo_url)

    workdir = Path(tempfile.mkdtemp(prefix="sync-bro-"))
    try:
        prepare_worktree(workdir, args)
        base_short = git(workdir, "rev-parse", "--short", "HEAD", capture=True).stdout.strip()
        apply_overlay(workdir)
        verify_overlay(workdir)
        git(workdir, "add", "-A")
        version = "?"
        for candidate in (workdir / ".codex-plugin" / "plugin.json", workdir / ".claude-plugin" / "plugin.json"):
            if candidate.exists():
                m = re.search(r'"version"\s*:\s*"([^"]+)"', candidate.read_text(encoding="utf-8"))
                if m:
                    version = m.group(1)
                    break
        status = git(workdir, "status", "--porcelain", capture=True).stdout.strip()
        if not status:
            print("edition tree is identical to base; nothing to commit")
        else:
            git(workdir, "commit", "-q", "-m", f"agent-edition: bro {version} from base {base_short}")
        head = git(workdir, "rev-parse", "HEAD", capture=True).stdout.strip()
        head_tree = git(workdir, "rev-parse", "HEAD^{tree}", capture=True).stdout.strip()
        remote_main = git(workdir, "rev-parse", "origin/main", capture=True, check=False)
        remote_tree = None
        if remote_main.returncode == 0:
            remote_tree = git(workdir, "rev-parse", "origin/main^{tree}", capture=True, check=False).stdout.strip()

        print(f"bro version: {version}")
        print(f"built commit: {head[:12]} (base {base_short[:12]})")
        changed = " | ".join(git(workdir, "diff", "--stat", f"{base_short}..HEAD", capture=True).stdout.strip().splitlines())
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

        ensure_default_branch_main(workdir, args.repo_url)

        cn = shutil.which("cn-skills")
        if not cn:
            raise RuntimeError("cn-skills not found in PATH; install cn-skills-cli or rerun with --no-install")
        cmd = [
            cn,
            "add",
            args.install_url,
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
