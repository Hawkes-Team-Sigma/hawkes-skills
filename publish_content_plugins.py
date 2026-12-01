#!/usr/bin/env python3
r"""
publish_content_plugins.py -- copy the skills into the company plugin repo.

hawkes-skills (this repo) is where skills are written. The company repo
(Tools.Blueprints.Content, cloned at ../Tools.Blueprints.Content) is how the team
receives them: hawkes-qb (any title), hawkes-interactives (widgets) and
hawkes-stat (statistics). content_plugins.json says which skill goes where.

Usage:
    python publish_content_plugins.py            # copy, rebuild docs, commit, push the PR branch
    python publish_content_plugins.py --dry-run  # show what would change, touch nothing
    python publish_content_plugins.py --no-push  # copy, rebuild docs and commit only
    python publish_content_plugins.py --only a,b # publish only these skills, remove nothing

Each skill folder in the target is replaced by a fresh copy, so edits and
deletions both carry over. content_overrides/<skill>/ (if any) is laid over the
copy: its files replace or add to the skill's, and the paths listed in its
_exclude.txt are left out. This is how the team gets a different version of a
skill than the one installed here (hawkes-beg-authoring-rules, 2026-11-18). A skill in this repo that content_plugins.json does
not list stops the run: decide its plugin first. The target's README skill
table and docs/skill-catalog.md are rebuilt by its tools/build_docs.py; its
other files (marketplace.json, plugin.json, docs) are never touched.

Master on the company repo only takes pull requests. The run first merges
master in (so merged PRs are not lost), then pushes to the branch
content-marketplace and prints the link to open the PR. An open PR from that
branch picks up the new commit by itself.
"""

import argparse
import filecmp
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(HERE, "plugins", "hawkes-skills", "skills")
MAP = os.path.join(HERE, "content_plugins.json")
OVERRIDES = os.path.join(HERE, "content_overrides")
BRANCH = "content-marketplace"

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


def staged(name, tmp):
    """The skill folder as the company repo gets it: the source, plus its override."""
    src = os.path.join(SKILLS, name)
    ovr = os.path.join(OVERRIDES, name)
    if not os.path.isdir(ovr):
        return src
    out = os.path.join(tmp, name)
    shutil.copytree(src, out, ignore=ignore)
    excl = os.path.join(ovr, "_exclude.txt")
    if os.path.isfile(excl):
        for line in open(excl, encoding="utf-8"):
            rel = line.strip()
            if not rel or rel.startswith("#"):
                continue
            path = os.path.join(out, *rel.split("/"))
            if not os.path.exists(path):
                sys.exit(f"content_overrides/{name}/_exclude.txt: {rel} is not in the skill")
            (shutil.rmtree if os.path.isdir(path) else os.remove)(path)
    for root, dirs, files in os.walk(ovr):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f == "_exclude.txt" or os.path.splitext(f)[1] in SKIP_EXT:
                continue
            rel = os.path.relpath(os.path.join(root, f), ovr)
            os.makedirs(os.path.dirname(os.path.join(out, rel)), exist_ok=True)
            shutil.copy2(os.path.join(root, f), os.path.join(out, rel))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--only", help="comma-separated skill names; other skills are left as they are")
    a = ap.parse_args()
    only = set(a.only.split(",")) if a.only else None

    cfg = json.load(open(MAP, encoding="utf-8"))
    target = os.path.normpath(os.path.join(HERE, cfg["target"]))
    if not os.path.isfile(os.path.join(target, ".claude-plugin", "marketplace.json")):
        sys.exit(f"No marketplace at {target}")
    has_remote = bool(git(target, "remote", check=False))
    if git(target, "status", "--porcelain"):
        sys.exit(f"{target} has uncommitted changes. Commit or remove them first.")
    # The dry run merges the company master too (a local merge, nothing pushed), so its preview is
    # what the real run will do: on 2026-11-18 a dry run against a stale local master showed no
    # removal, and the real run then removed a colleague's skill merged that morning.
    if has_remote:
        os.environ["GIT_TERMINAL_PROMPT"] = "0"
        git(target, "fetch", "-q", "origin")
        r = subprocess.run(["git", "merge", "-q", "--no-edit", "origin/master"],
                           cwd=target, capture_output=True, text=True)
        if r.returncode:
            subprocess.run(["git", "merge", "--abort"], cwd=target)
            sys.exit("Merging the company repo's master failed; nothing was copied:\n" + r.stderr)

    where = {}
    for plugin, names in cfg["plugins"].items():
        for n in names:
            if n in where:
                sys.exit(f"{n} is listed under both {where[n]} and {plugin}")
            where[n] = plugin

    skip = set(cfg.get("not_published", []))
    both = skip & set(where)
    if both:
        sys.exit("Listed both in a plugin and in not_published: " + ", ".join(sorted(both)))
    have = sorted(d for d in os.listdir(SKILLS)
                  if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md")) and d not in skip)
    unlisted = [s for s in have if s not in where]
    if unlisted:
        sys.exit("Not in content_plugins.json yet, add each to a plugin "
                 "(" + ", ".join(cfg["plugins"]) + ") or to not_published:\n  "
                 + "\n  ".join(unlisted))
    gone = [s for s in where if s not in have]

    if only and only - set(have):
        sys.exit("--only: not a skill here: " + ", ".join(sorted(only - set(have))))
    changed, removed = [], []
    tmp = tempfile.mkdtemp(prefix="content_publish_")
    for s in have:
        if only and s not in only:
            continue
        dst = os.path.join(target, "plugins", where[s], "skills", s)
        src = staged(s, tmp)
        if tree_differs(src, dst):
            changed.append(f"{where[s]}/{s}")
            if not a.dry_run:
                shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(src, dst, ignore=ignore)

    # A skill that moved plugin, or was retired from this repo. A skill that someone added to the
    # company repo by hand (not from hawkes-skills) is NEVER removed: it is not ours to delete
    # (2026-11-18: a run removed Caitlin Coleman's question-creation-stb-bulkupload, PR 17809,
    # because it was not in this repo; restored the same day). Retire one of ours by listing it
    # under "retired" in content_plugins.json.
    retired = set(cfg.get("retired", []))
    kept = []
    for plugin in cfg["plugins"]:
        sdir = os.path.join(target, "plugins", plugin, "skills")
        for s in (os.listdir(sdir) if os.path.isdir(sdir) else []):
            if where.get(s) == plugin:
                continue
            if only and (s in where or s in retired):
                continue
            if s in where or s in retired:
                removed.append(f"{plugin}/{s}")
                if not a.dry_run:
                    shutil.rmtree(os.path.join(sdir, s))
            else:
                kept.append(f"{plugin}/{s}")
    for k in kept:
        print("  keep    %s (added in the company repo, not from hawkes-skills)" % k)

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

    docs = os.path.join(target, "tools", "build_docs.py")
    if os.path.isfile(docs):
        r = subprocess.run([sys.executable, docs], capture_output=True, text=True)
        if r.returncode:
            sys.exit("Rebuilding the docs failed:\n" + r.stderr)
        print(r.stdout.strip())

    src_rev = git(HERE, "rev-parse", "--short", "HEAD")
    dirty = git(HERE, "status", "--porcelain", "--", "plugins")
    note = f" (hawkes-skills {src_rev}{' + uncommitted edits' if dirty else ''})"
    new = {c.split("/", 1)[1]: c.split("/", 1)[0] for c in changed}
    names = [f"{s} moved to {p}" if any(r.endswith("/" + s) for r in removed) else s
             for s, p in new.items()]
    names += [r.split("/", 1)[1] + " removed" for r in removed
              if r.split("/", 1)[1] not in new]
    upd = [n for n in names if not n.endswith(" removed")]
    rem = [n[:-len(" removed")] for n in names if n.endswith(" removed")]
    parts = (["Update " + ", ".join(upd)] if upd else []) + (["Remove " + ", ".join(rem)] if rem else [])
    msg = "; ".join(parts) + note
    git(target, "add", "-A")
    git(target, "commit", "-q", "-m", msg)
    print("Committed: " + git(target, "log", "--oneline", "-1"))

    if a.no_push:
        return
    if not has_remote:
        print("No remote set on the company repo yet, so nothing was pushed.")
        return
    git(target, "push", "-q", "origin", "HEAD:refs/heads/" + BRANCH)
    url = git(target, "remote", "get-url", "origin")
    print(f"Pushed to branch {BRANCH}.")
    print("If no PR is open from it yet, open one into master:")
    print(f"  {url}/pullrequestcreate?sourceRef={BRANCH}&targetRef=master")
    print("The team gets it once the PR is merged and Claude Code restarts.")


if __name__ == "__main__":
    main()
