#!/usr/bin/env python3
"""
commit_gate.py -- block a commit that makes a question WORSE, and nothing else.

WHY (2026-11-11)
  The pre-commit hook (QB-source tools/check_house_rules.sh) was switched off on
  2026-09-20 because it blocked on OLD debt: ratchet.py fails on any validator
  ERROR anywhere in the chapter folder, and spacing_rules / tech_card_prose fail
  on findings a file already had. With 194 files carrying an ERROR, nearly every
  commit was blocked, so the hook was renamed .off -- and then nothing ran.
  4.6.TB6 went out on 2026-11-10 with 4 ERRORs ("{,} thousands separator inside
  <mn>") that the validator reported; the same defect Elite had already flagged
  twice.

WHAT IT DOES
  For each staged question JSON, run the checks on the STAGED blob and on the
  HEAD blob, and compare:
    * a new validator ERROR                       -> blocked
    * a new spacing_rules / tech_card_prose line  -> blocked
    * a new validator WARN                        -> listed, not blocked
  A file that is new to the repo is compared against nothing, so all its ERRORs
  block. Old debt never blocks; new debt cannot get in.

USAGE (from the hook)
  python commit_gate.py --repo <QB-source root> <staged path> [...]
Exit 0 = nothing got worse. Exit 1 = blocked, with the new findings.
"""
import argparse
import collections
import os
import re
import subprocess
import sys
import tempfile

# A warning can hold a character the console code page cannot print (U+2212 minus, 2026-11-16): the print
# raised UnicodeEncodeError and the commit failed for a non-blocking warning. Write UTF-8, replace what fails.
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

HERE = os.path.dirname(os.path.abspath(__file__))
VALIDATOR = os.path.join(HERE, "validate_format_b.py")
HARD = [os.path.join(HERE, n) for n in ("spacing_rules.py", "tech_card_prose.py")]


def norm(line):
    """Compare by message, not by position: indices shift when expressions renumber,
    and the checkers print the temp copy's path (staged_X vs head_X)."""
    line = re.sub(r"\S*commit_gate_\S*?[\\/](?:staged|head)_", "<file>", line)
    line = re.sub(r"\[\d+\]", "[#]", line)
    line = re.sub(r"@Expression\[#\]|expressions\[#\]", "E[#]", line)
    # Column letters shift too when the variable manager is cleaned (empty/unused columns removed,
    # 2026-11-23): an old finding on var[N] reads var[L] afterwards and must not count as new.
    line = re.sub(r"\[[A-Z]{1,3}\]", "[#]", line)
    # a cell label names its column in lower case (set[#][r]) and some findings list columns
    # ("column(s) B, D, AE, AF hold ..."): both shift the same way (F3 column clean-up, 2026-12-10)
    line = re.sub(r"(\.set\[#\])\[[a-z]{1,3}\]", r"\1[#]", line)
    line = re.sub(r"\b[Cc]olumn\(s\) [A-Z]{1,3}(?:, [A-Z]{1,3})*", "column(s) #", line)
    line = re.sub(r"\b[Cc]olumns? [A-Z]{1,3}\b", "column #", line)
    return line.strip()


def run(script, path):
    # The checkers print to a pipe, and a child Python on Windows writes a pipe in the console code page (cp1252):
    # the first finding holding a character it cannot encode (an approx sign in tech_card_prose's context line)
    # killed the run, so the HEAD copy reported only the findings before that line and every later one read as
    # NEW in the staged copy (BEG4 Ch 8, 2026-11-21: 51 "new HARD" that all existed at HEAD). Make the child
    # write UTF-8, which is how this side decodes it.
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, script, path], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env)
    if "Traceback (most recent call last)" in (p.stderr or ""):
        # A crash prints no finding, so it read as a clean file (2026-12-01: a broken validator passed the gate).
        print("house-rules: %s CRASHED, so nothing was checked:\n%s" % (os.path.basename(script), p.stderr[-600:]))
        sys.exit(1)
    return p.stdout.splitlines()


def findings(path):
    out = {"ERROR": collections.Counter(), "WARN": collections.Counter(), "HARD": collections.Counter()}
    for l in run(VALIDATOR, path):
        if l.startswith("ERROR"):
            out["ERROR"][norm(l)] += 1
        elif l.startswith("WARN"):
            out["WARN"][norm(l)] += 1
    for h in HARD:
        if os.path.exists(h):
            for l in run(h, path):
                # "FOUND <file>: N" is the script's own summary line, not a finding; a lower N
                # read as a NEW line and blocked a commit that removed a finding (3.2.CQ1, 2026-11-20).
                if l.strip() and not l.startswith("OK") and not l.startswith("FOUND"):
                    out["HARD"][norm(l)] += 1
    return out


def blob(repo, ref_path):
    p = subprocess.run(["git", "-C", repo, "show", ref_path], capture_output=True)
    return p.stdout if p.returncode == 0 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("paths", nargs="+")
    a = ap.parse_args()
    blocked = False
    tmp = tempfile.mkdtemp(prefix="commit_gate_")
    for rel in a.paths:
        staged = blob(a.repo, ":" + rel)
        if staged is None:
            continue
        old = blob(a.repo, "HEAD:" + rel)
        sp = os.path.join(tmp, "staged_" + os.path.basename(rel))
        open(sp, "wb").write(staged)
        now = findings(sp)
        if old is not None:
            hp = os.path.join(tmp, "head_" + os.path.basename(rel))
            open(hp, "wb").write(old)
            was = findings(hp)
        else:
            was = {k: collections.Counter() for k in now}
        new = {k: now[k] - was[k] for k in now}
        name = os.path.basename(rel)
        if new["ERROR"] or new["HARD"]:
            blocked = True
            print("BLOCKED  %s%s" % (name, "  (new file)" if old is None else ""))
            for k in ("ERROR", "HARD"):
                for msg, n in new[k].items():
                    print("   new %-5s x%d  %s" % (k, n, msg[:220]))
        if new["WARN"]:
            print("note     %s: %d new warning(s), not blocking" % (name, sum(new["WARN"].values())))
            for msg in list(new["WARN"])[:5]:
                print("   new WARN   %s" % msg[:200])
    if blocked:
        print("\nCommit blocked: these files gained a validator ERROR or a spacing/technology-card finding.\n"
              "Old debt never blocks; only what this commit adds. Fix it, or (genuinely needed) git commit --no-verify")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
