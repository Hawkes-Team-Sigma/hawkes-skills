#!/usr/bin/env python3
r"""
publish_content_plugins.py -- copy the skills into the company plugin repo.

hawkes-skills (this repo) is where skills are written. The company repo
(hawkes-content-plugins) is only how the team receives them: two plugins,
hawkes-qb (any title) and hawkes-stat (statistics). content_plugins.json says
which skill goes where.

Usage:
    python publish_content_plugins.py            # copy, commit, push if a remote is set
    python publish_content_plugins.py --dry-run  # show what would change, touch nothing
    python publish_content_plugins.py --no-push  # copy and commit only

Each skill folder in the target is replaced by a fresh copy, so edits and
deletions both carry over. A skill in this repo that content_plugins.json does
not list stops the run: decide its plugin first. The target's own files
(marketplace.json, plugin.json, README) are never touched.
"""

import argparse
import filecmp
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(HERE, "plugins", "hawkes-skills", "skills")
MAP = os.path.join(HERE, "content_plugins.json")

# Same exclusions as make_skill_zips.py: caches and per-run working folders.
SKIP_DIRS = {"__pycache__", ".git", ".ipynb_checkpoints", "outputs"}
SKIP_EXT = {".pyc", ".pyo"}


def ignore(_dir, names):
    return [n for n in names
            if n in SKIP_DIRS or os.path.splitext(n)[1] in SKIP_EXT]


def git(cwd, *args, check=True):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"git {' '.join(args)} failed:\n{r.stderr}")
    return r.stdout.strip()


def tree_differs(src, dst):
    """True if dst is missing or differs from src (ignoring skipped files)."""
    if not os.path.isdir(dst):
        return True
    c = filecmp.dircmp(src, dst, ignore=list(SKIP_DIRS))
    def walk(c):
        left = [n for n in c.left_only if os.path.splitext(n)[1] not in SKIP_EXT]
        if left or c.right_only or c.diff_files or c.funny_files:
            return True
        return any(walk(s) for s in c.subdirs.values())
    return walk(c)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()

    cfg = json.load(open(MAP, encoding="utf-8"))
    target = os.path.normpath(os.path.join(HERE, cfg["target"]))
    if not os.path.isfile(os.path.join(target, ".claude-plugin", "marketplace.json")):
        sys.exit(f"No marketplace at {target}")

    where = {}
    for plugin, names in cfg["plugins"].items():
        for n in names:
            if n in where:
                sys.exit(f"{n} is listed under both {where[n]} and {plugin}")
            where[n] = plugin

    have = sorted(d for d in os.listdir(SKILLS)
                  if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md")))
    unlisted = [s for s in have if s not in where]
    if unlisted:
        sys.exit("Not in content_plugins.json yet, add each to hawkes-qb or "
                 "hawkes-stat:\n  " + "\n  ".join(unlisted))
    gone = [s for s in where if s not in have]

    changed, removed = [], []
    for s in have:
        dst = os.path.join(target, "plugins", where[s], "skills", s)
        if tree_differs(os.path.join(SKILLS, s), dst):
            changed.append(f"{where[s]}/{s}")
            if not a.dry_run:
                shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(os.path.join(SKILLS, s), dst, ignore=ignore)

    # A skill that moved plugin, or was removed from this repo or the map.
    for plugin in cfg["plugins"]:
        sdir = os.path.join(target, "plugins", plugin, "skills")
        for s in (os.listdir(sdir) if os.path.isdir(sdir) else []):
            if where.get(s) != plugin:
                removed.append(f"{plugin}/{s}")
                if not a.dry_run:
                    shutil.rmtree(os.path.join(sdir, s))

    if gone:
        print("Listed but not in this repo (ignored): " + ", ".join(gone))
    if not changed and not removed:
        print("Company repo already matches. Nothing to publish.")
        return
    for c in changed:
        print("  update ", c)
    for r in removed:
        print("  remove ", r)
    if a.dry_run:
        print("Dry run: nothing written.")
        return

    src_rev = git(HERE, "rev-parse", "--short", "HEAD")
    dirty = git(HERE, "status", "--porcelain", "--", "plugins")
    note = f" (hawkes-skills {src_rev}{' + uncommitted edits' if dirty else ''})"
    new = {c.split("/", 1)[1]: c.split("/", 1)[0] for c in changed}
    names = [f"{s} moved to {p}" if any(r.endswith("/" + s) for r in removed) else s
             for s, p in new.items()]
    names += [r.split("/", 1)[1] + " removed" for r in removed
              if r.split("/", 1)[1] not in new]
    msg = "Update " + ", ".join(names) + note
    git(target, "add", "-A")
    git(target, "commit", "-q", "-m", msg)
    print("Committed: " + git(target, "log", "--oneline", "-1"))

    if a.no_push:
        return
    if not git(target, "remote", check=False):
        print("No remote set on the company repo yet, so nothing was pushed.")
        return
    git(target, "push", "-q")
    print("Pushed. The team gets it the next time Claude Code starts.")


if __name__ == "__main__":
    main()
