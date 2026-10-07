#!/usr/bin/env python3
"""
THE RATCHET FOR THE REGISTRY ITSELF.

`rule_registry.py` answers "is this rule enforced?" — but a report nobody runs is
failure mode #4 from its own docstring ("the gate not actually running") applied
to the gate. This script is the gate.

It checks two things:

  1. STALE  — RULES.json / RULE_COVERAGE.md do not match what rule_registry.py
     produces right now. Someone changed a rule, a check, or a checklist item and
     did not regenerate. This is a WARNING, not a failure (2026-10-07): the
     skills themselves are fine, only the summary lags, and the regression check
     below runs on the freshly regenerated registry either way. Skill edits made
     in the GitHub web editor cannot regenerate at all, so failing on this made
     main go red on every such edit without anything being wrong. Pass
     `--strict` to fail on it again.

  2. REGRESSION — a rule got WEAKER than the committed baseline: enforcement
     dropped (ERROR -> WARN -> NONE), or a brand-new rule arrived unenforced.

It deliberately does NOT fail on the 4 rules that are unenforced today. Those are
a known, documented debt; blocking every build on them would mean turning the gate
off within a week. The ratchet only forbids going backwards. To pay one down,
enforce it and run `--update` to lower the baseline — which can never be raised
again without an explicit, reviewable commit to RULE_BASELINE.json.

Usage:
    python rule_coverage_gate.py            # check; exit 1 on regression, warn on stale
    python rule_coverage_gate.py --strict   # exit 1 on stale as well
    python rule_coverage_gate.py --update   # accept current state as the baseline
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, "RULES.json")
COVERAGE = os.path.join(HERE, "RULE_COVERAGE.md")
BASELINE = os.path.join(HERE, "RULE_BASELINE.json")
REGISTRY = os.path.join(HERE, "rule_registry.py")

# Higher is stronger. A rule may only move up.
#
# NOTE ranks with NONE, not above it. An ADVISORY note is deliberately not
# enforced -- nothing fails when the rule breaks -- so for the ratchet's purpose
# it is exactly as strong as no check at all. Ranking it 1 would let a rule be
# downgraded from WARN to NOTE and call that progress.
#
# It was missing entirely until 2026-09-03, which crashed the gate outright:
# RANK[now] is evaluated for every rule absent from the baseline, `solution-closer`
# is a NOTE rule and was absent, so the gate raised KeyError('NOTE') and CI failed
# on main without ever reporting a finding. The gate that guards the registry was
# itself unguarded -- failure mode #4 from rule_registry.py's docstring, one level
# up.
RANK = {"NONE": 0, "NOTE": 0, "WARN": 1, "ERROR": 2}


def read(path):
    """Read a file, normalising CRLF so a Windows checkout never fails the gate."""
    with open(path, "rb") as fh:
        return fh.read().replace(b"\r\n", b"\n")


def main():
    update = "--update" in sys.argv
    strict = "--strict" in sys.argv

    before = {p: read(p) for p in (RULES, COVERAGE) if os.path.exists(p)}

    result = subprocess.run([sys.executable, REGISTRY],
                            capture_output=True, text=True, cwd=HERE)
    if result.returncode != 0:
        print("rule_registry.py failed to run:\n" + result.stderr)
        return 1
    print(result.stdout.strip())

    failures = []
    stale = []

    # ---- 1. staleness (a warning unless --strict) ----------------------------
    for path in (RULES, COVERAGE):
        name = os.path.basename(path)
        if path not in before:
            failures.append("%s was missing from the repo" % name)
        elif before[path] != read(path):
            stale.append(
                "%s is out of date — regenerate with `python rule_registry.py` "
                "and commit the result" % name)
    for s in stale:
        # a GitHub annotation: shows on the run as a warning, does not fail it
        print("::warning title=Rule summary out of date::" + s)
    if strict:
        failures.extend(stale)

    current = {r["id"]: r["enforced"] for r in json.load(open(RULES, encoding="utf-8"))}

    # ---- 2. regression against the baseline ---------------------------------
    if update:
        json.dump(current, open(BASELINE, "w", encoding="utf-8"),
                  indent=1, sort_keys=True, ensure_ascii=False)
        print("baseline updated: %d rules" % len(current))
        return 0

    if not os.path.exists(BASELINE):
        print("no RULE_BASELINE.json — create it with `--update`")
        return 1

    baseline = json.load(open(BASELINE, encoding="utf-8"))

    for rule_id, was in sorted(baseline.items()):
        now = current.get(rule_id)
        if now is None:
            failures.append("rule `%s` disappeared from the registry (was %s)"
                            % (rule_id, was))
        elif RANK[now] < RANK[was]:
            failures.append("rule `%s` WEAKENED: %s -> %s" % (rule_id, was, now))

    for rule_id, now in sorted(current.items()):
        if rule_id not in baseline and RANK[now] == 0:
            failures.append(
                "new rule `%s` arrived with NO enforcement — add a check, or "
                "accept the debt explicitly with `--update`" % rule_id)

    if failures:
        print("\nRULE COVERAGE GATE FAILED\n")
        for f in failures:
            print("  - " + f)
        print("\nSee RULE_COVERAGE.md for the full table.")
        return 1

    weak = sorted(r for r, e in current.items() if RANK[e] == 0)
    print("gate passed — no rule weakened. carrying %d unenforced: %s"
          % (len(weak), ", ".join(weak) or "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
