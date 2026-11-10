#!/usr/bin/env python3
"""
ratchet.py -- make the house rules stick without blocking the back catalogue.

THE PROBLEM THIS SOLVES

validate_format_b.py has caught the <var>/<em>, div-spacing and
"for the following" rules for months. They are WARNINGS, because the back
catalogue is not clean and turning them into errors would fail 30 of the 54
files in Chapter 6 alone. So nothing fails, nobody acts, and the same three
findings come back from the reviewer on question after question -- CQ3, CQ5 and
CQ6 each listed the identical three "Fixed by Elite" items.

A warning that never blocks anything is a log line, not a rule.

THE RATCHET

Record today's warning count per file as a baseline. Then:

  * a file may never exceed its baseline        -> regressions fail
  * a file NOT in the baseline must be clean    -> new questions are held to the
                                                   rule from day one
  * counts that drop are banked on --update     -> debt only ever shrinks

Existing debt never blocks anyone. New debt cannot be created. The back
catalogue drains as files are touched anyway.

USAGE

    # bank today's state (once)
    ratchet.py --root "QB-source/BEG4/json writer/Chapter 6" --update

    # in review / pre-commit
    ratchet.py --root "QB-source/BEG4/json writer/Chapter 6"

Exit 0 = no file got worse. Exit 1 = something regressed, with the diff.

Run remediate_house_rules.py --apply FIRST -- it clears the <var> and
"for the following" categories mechanically, so the baseline you bank is the
irreducible remainder rather than work a script could have done.
"""
import argparse
import collections
import glob as globmod
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VALIDATOR = os.path.join(HERE, "validate_format_b.py")
DEFAULT_BASELINE = os.path.join(HERE, "warning_baseline.json")

# Warning text -> stable category key. Keep these coarse: the point is to stop
# a category growing, not to fingerprint a specific line number.
CATEGORIES = [
    (re.compile(r"not preceded by '<br />&nbsp;'|two <br /> (?:before|after)"
                r"|a single <br /> between"), "div-spacing"),
    (re.compile(r"the letter carries no tag|a single character in <em>"), "bare-var"),
    (re.compile(r"for the following"), "for-the-following"),
    (re.compile(r"NUMERIC column used raw"), "raw-number"),
    (re.compile(r"Copy Data"), "copy-data"),
    (re.compile(r"highlight"), "highlight-announce"),
    (re.compile(r"punctuation inside <mn>"), "mn-punctuation"),
    (re.compile(r"two assignments in a row"), "stacked-expressions"),
    # added 2026-09-04 -- every one of these shipped through Chapter 3 with no
    # check watching it. They are warnings because the back catalogue carries
    # real debt (38, 27 and 5 files); the ratchet is what makes them binding.
    (re.compile(r"hand-written <math> in prose"), "prose-mathml"),
    (re.compile(r"the ask is repeated below a paraphrase"), "ask-repeated"),
    (re.compile(r"second blank line"), "list-break-spacing"),
    (re.compile(r"HTML markup inside an expression"), "html-in-expression"),
    # added 2026-11-10 (Elite: one GEE structure). 36 files carried the mixed
    # shape when the check landed; their counts were banked under this key.
    (re.compile(r"mixes a list of mistakes"), "gee-mixed"),
]


def categorise(line):
    for pat, key in CATEGORIES:
        if pat.search(line):
            return key
    return "other"


def scan(path):
    """Return (errors, {category: count}) for one file."""
    try:
        out = subprocess.run([sys.executable, VALIDATOR, path],
                             capture_output=True, text=True, timeout=120).stdout
    except (subprocess.SubprocessError, OSError) as exc:
        return 1, {"validator-failed": 1, "_exc": str(exc)[:80]}
    errors = sum(1 for l in out.splitlines() if l.startswith("ERROR"))
    counts = collections.Counter(categorise(l) for l in out.splitlines()
                                 if l.startswith("WARN"))
    return errors, dict(counts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--glob", default="*.json")
    ap.add_argument("--baseline", default=DEFAULT_BASELINE)
    ap.add_argument("--update", action="store_true",
                    help="bank the current state (only lowers recorded debt)")
    ap.add_argument("--rebaseline", action="store_true",
                    help="bank the current state EXACTLY, raising figures where "
                         "they grew. Only legitimate when a NEW CHECK shipped "
                         "and the extra findings are its output, not a "
                         "regression. Requires --reason.")
    ap.add_argument("--reason", default="",
                    help="why a --rebaseline is justified; printed and required")
    args = ap.parse_args()

    base = {}
    if os.path.exists(args.baseline):
        base = json.load(open(args.baseline, encoding="utf-8"))

    current, regressions, improvements, new_dirty, hard_errors = {}, [], [], [], []
    paths = [p for p in sorted(globmod.glob(os.path.join(args.root, args.glob)))
             if ".bak" not in p]

    for path in paths:
        name = os.path.basename(path)
        errors, counts = scan(path)
        current[name] = counts
        if errors:
            hard_errors.append((name, errors))
        was = base.get(name)
        if was is None:
            if counts:
                new_dirty.append((name, counts))
            continue
        for cat, n in counts.items():
            if n > was.get(cat, 0):
                regressions.append((name, cat, was.get(cat, 0), n))
        for cat, n in was.items():
            if counts.get(cat, 0) < n:
                improvements.append((name, cat, n, counts.get(cat, 0)))

    total = collections.Counter()
    for c in current.values():
        total.update(c)
    print(f"{len(paths)} file(s) scanned — "
          + ("clean" if not total else
             "  ".join(f"{k}={v}" for k, v in sorted(total.items()))))

    if improvements:
        print(f"\nIMPROVED ({len(improvements)}):")
        for n, c, a, b in improvements[:20]:
            print(f"  {n:38} {c:20} {a} -> {b}")

    ok = True
    if hard_errors:
        ok = False
        print(f"\nHARD ERRORS — these never pass:")
        for n, e in hard_errors:
            print(f"  {n:38} {e} error(s)")
    if regressions:
        ok = False
        print(f"\nREGRESSIONS — a file got worse than its baseline:")
        for n, c, a, b in regressions:
            print(f"  {n:38} {c:20} {a} -> {b}")
    if new_dirty:
        ok = False
        print(f"\nNEW FILES must be clean (not in the baseline):")
        for n, c in new_dirty:
            print(f"  {n:38} {dict(c)}")

    # A NEW CHECK is the one thing --update cannot express. It banks
    # `min(new, recorded)`, so a file already in the baseline keeps its old,
    # lower figure and fails forever against findings that did not exist when
    # the figure was banked. Without this flag, shipping any new WARN means
    # either fixing the whole back catalogue first or leaving the gate broken
    # for everyone -- and a gate that fails everything gets switched off.
    # Deliberately separate from --update, loudly named, and it demands a reason.
    if args.rebaseline:
        if not args.reason.strip():
            print("\n--rebaseline requires --reason \"<why this is not a "
                  "regression>\". Refusing to raise recorded debt silently.")
            return 2
        merged = dict(base)
        raised = []
        for name, counts in current.items():
            was = base.get(name, {})
            for k, v in counts.items():
                if v > was.get(k, 0):
                    raised.append((name, k, was.get(k, 0), v))
            merged[name] = dict(counts)
        json.dump(merged, open(args.baseline, "w", encoding="utf-8"),
                  indent=1, sort_keys=True)
        print(f"\nREBASELINED: {args.baseline}")
        print(f"  reason: {args.reason}")
        print(f"  {len(current)} scanned, {len(merged)} recorded, "
              f"{len(raised)} figure(s) RAISED")
        for n, c, a, b in raised[:15]:
            print(f"    {n:38} {c:20} {a} -> {b}")
        if len(raised) > 15:
            print(f"    ... and {len(raised) - 15} more")
        return 0

    if args.update:
        # Start from the EXISTING baseline and update only what we just scanned.
        # This used to build `merged` from `current` alone, which silently
        # dropped every file outside --root: banking one chapter at a time
        # erased all the others, and the last (empty) directory left a baseline
        # of 0 entries. Found 2026-08-19 while adding Ch 1/3/4/10 and the
        # threads, which had never been baselined at all.
        merged = dict(base)
        for name, counts in current.items():
            was = base.get(name, {})
            # bank improvements, never raise a recorded figure
            merged[name] = {k: min(v, was[k]) if k in was else v
                            for k, v in counts.items()}
        json.dump(merged, open(args.baseline, "w", encoding="utf-8"),
                  indent=1, sort_keys=True)
        print(f"\nbaseline written: {args.baseline} "
              f"({len(current)} scanned, {len(merged)} recorded in total)")
        return 0

    print("\nOK — nothing got worse." if ok else "\nFAILED — see above.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
