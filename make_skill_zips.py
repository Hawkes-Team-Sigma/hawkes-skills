#!/usr/bin/env python3
r"""
make_skill_zips.py -- package each skill as a zipped folder you upload to Claude.

The person using it needs no GitHub access and no setup: they download one file,
upload it to Claude, and the skill is available.

Usage:
    python make_skill_zips.py                     # all skills -> dist/
    python make_skill_zips.py hawkes-tech-capture-excel
    python make_skill_zips.py --out somewhere/
    python make_skill_zips.py --list

Each skill produces two identical archives under two names:

    <name>.zip     upload this one in Claude's skill settings
    <name>.skill   in Cowork this renders with a one-click "Save skill" button

Both contain the skill folder (SKILL.md plus any scripts/ or references/),
which is the layout Claude expects.

These are SNAPSHOTS. Re-run this after changing a skill, and hand out the new
file -- an old copy keeps working from the old instructions.
"""

import argparse
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(HERE, "plugins", "hawkes-skills", "skills")
DIST = os.path.join(HERE, "dist")

# "outputs" is a per-run working directory (scraped.json, reviews.json,
# report.html) belonging to one question on one day. Without this, every
# qb-question-review bundle would ship ~600 KB of an unrelated scrape.
SKIP_DIRS = {"__pycache__", ".git", ".ipynb_checkpoints", "outputs"}
SKIP_EXT = {".pyc", ".pyo"}


def skill_names():
    if not os.path.isdir(SKILLS):
        return []
    return sorted(
        d for d in os.listdir(SKILLS)
        if os.path.isfile(os.path.join(SKILLS, d, "SKILL.md"))
    )


def pack(name, outdir):
    src = os.path.join(SKILLS, name)
    if not os.path.isfile(os.path.join(src, "SKILL.md")):
        raise SystemExit(f"error: {name} has no SKILL.md")
    os.makedirs(outdir, exist_ok=True)
    target = os.path.join(outdir, name + ".zip")

    n = 0
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(src):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for f in sorted(files):
                if os.path.splitext(f)[1] in SKIP_EXT:
                    continue
                full = os.path.join(root, f)
                # store paths as <skill-name>/... so the archive carries the folder
                rel = os.path.join(name, os.path.relpath(full, src))
                z.write(full, rel.replace(os.sep, "/"))
                n += 1

    # same bytes under the .skill name, for the one-click install button in Cowork
    twin = os.path.join(outdir, name + ".skill")
    with open(target, "rb") as a, open(twin, "wb") as b:
        b.write(a.read())

    size = os.path.getsize(target)
    print(f"  {name:40} {n:2} file(s)  {size / 1024:6.1f} KB   -> .zip + .skill")
    return target


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="skills to pack (default: all)")
    ap.add_argument("--out", default=DIST, help="output folder (default dist/)")
    ap.add_argument("--list", action="store_true", help="list skills and exit")
    args = ap.parse_args()

    available = skill_names()
    if not available:
        raise SystemExit(f"error: no skills found under {SKILLS}")
    if args.list:
        for n in available:
            print(" ", n)
        return 0

    names = args.names or available
    unknown = [n for n in names if n not in available]
    if unknown:
        raise SystemExit("error: unknown skill(s): " + ", ".join(unknown)
                         + "\navailable: " + ", ".join(available))

    print(f"packing {len(names)} skill(s) into {os.path.relpath(args.out, HERE)}/")
    for n in names:
        pack(n, args.out)
    print("\nDrag a .skill file into Claude and press \"Save skill\" to install it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
