#!/usr/bin/env python3
"""Shim: runs the ONE Format B validator, hawkes-beg-authoring-rules/scripts/validate_format_b.py.

This file used to be a separate 225-line "structural pre-flight" (last touched
2026-09-09). Every check it made -- single object, required fields, UUIDs,
_writerMode, empty iterations[], the divider separator, a correct answer at
100 -- is also made by the house-rules validator, which has grown to ~5,800
lines while this copy stood still. In the Chapter 8 review (2026-10-30) it
printed "OK -- 0 errors. Ready to load" on 18 files that the real validator
fails with 44 errors. Two validators with one name is how that happens, so
there is now one, and this path forwards to it: same arguments, same output,
same exit code, from any working directory.

Usage (unchanged):
    python validate_format_b.py question.json
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = (
    # the plugin layout: skills/hawkes-qb-authoring/scripts -> skills/hawkes-beg-authoring-rules/scripts
    os.path.join(HERE, "..", "..", "hawkes-beg-authoring-rules", "scripts", "validate_format_b.py"),
    # a skill zip unpacked one folder deeper than its sibling
    os.path.join(HERE, "..", "..", "..", "hawkes-beg-authoring-rules", "scripts", "validate_format_b.py"),
)


def main():
    for path in CANDIDATES:
        path = os.path.normpath(path)
        if os.path.isfile(path):
            env = dict(os.environ, PYTHONUTF8=os.environ.get("PYTHONUTF8", "1"))
            return subprocess.call([sys.executable, path] + sys.argv[1:], env=env)
    sys.stderr.write(
        "validate_format_b.py: the real validator was not found.\n"
        "Install the hawkes-beg-authoring-rules skill next to hawkes-qb-authoring;\n"
        "it holds scripts/validate_format_b.py. Looked in:\n  "
        + "\n  ".join(os.path.normpath(p) for p in CANDIDATES) + "\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())
