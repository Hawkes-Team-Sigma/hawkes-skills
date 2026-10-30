"""Lesson-level gate: run the house-rule validator over every question in a
lesson and report findings GROUPED BY RULE.

WHY THIS EXISTS
---------------
`validate_format_b.py` is per question, and the review workflow treated its
WARNINGS as advisory ("every ERROR is a finding"). That is how a whole class of
defects reached Elite in August 2026: each individual question looked fine or
merely warned, and nobody saw that the same warning was firing on 43 questions at
once. A defect that appears once is a slip; the same defect on every question in
a lesson is a rule nobody is enforcing, and only a lesson-level view shows the
difference.

So: review a LESSON, not a question. A rule firing on one question is a fix. A
rule firing across the lesson is a decision — apply it everywhere or write down
why it does not apply.

USAGE
-----
    python3 check_lesson.py "<...>/BEG4/json writer/Chapter 6" 6_4
    python3 check_lesson.py "<...>/BEG4/json writer/Chapter 6"        # whole chapter
    python3 check_lesson.py --verbose "<...>/Chapter 8" 8_2   # every hit in full

The default view shortens each rule to ~110 characters so the groups read as a
table. -v / --verbose adds, under each group, every hit with its file, its field
and the FULL message -- the shortened rule alone hid what the finding was.

Exit status: 1 if any ERROR, else 0. Warnings never fail the run — they are
printed grouped, with the question list, so each group gets triaged explicitly.
"""
import sys, os, re, glob, json, io, contextlib, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_format_b as V


def findings(path):
    """(errors, warnings) for one question file, using the validator's own checks."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, list):                      # legacy scrape shape
        data = data[0] if data else {}
    # EVERY check, through the validator's single entry point. This used to call
    # three check groups by hand, so the ~60 others main() runs never ran here and
    # Chapter 6 read "0 errors" while the validator found 104 (2026-10-28).
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            errors, warnings, _notes = V.run_checks(data)
    except Exception as exc:                         # a broken check must not hide the file
        return [], [f"[run_checks raised {exc!r}]"]
    return errors, warnings


def split_field(msg):
    """(field, rest) -- the validator prefixes most messages with 'steps[1].hint: '."""
    m = re.match(r"^([^:]{0,60}):\s*", msg)
    if m and re.search(r"[\[\].]|^[a-zA-Z_]+$", m.group(1)):
        return m.group(1), msg[m.end():]
    return "", msg


def rule_key(msg):
    """Collapse a finding to the RULE it represents, so counts mean something."""
    msg = re.sub(r"^[^:]{0,60}:\s*", "", msg)        # drop the field label
    msg = re.sub(r"\d+", "N", msg)
    msg = re.sub(r"'[^']*'", "'…'", msg)
    msg = re.sub(r'"[^"]*"', '"…"', msg)
    return msg[:110]


def main():
    for stream in (sys.stdout, sys.stderr):           # cp1252 consoles (Windows)
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    args = sys.argv[1:]
    verbose = any(a in ("-v", "--verbose") for a in args)
    args = [a for a in args if a not in ("-v", "--verbose")]
    if not args:
        print(__doc__)
        return 2
    folder = args[0]
    prefix = args[1] if len(args) > 1 else ""
    files = [f for f in sorted(glob.glob(os.path.join(folder, "*.json")))
             if ".bak" not in f and "qml" not in f
             and (not prefix or prefix in os.path.basename(f))]
    if not files:
        print(f"no question files matching {prefix!r} in {folder}")
        return 2

    err_groups = collections.defaultdict(list)
    warn_groups = collections.defaultdict(list)
    per_file = {}
    full = collections.defaultdict(list)            # (title, rule) -> [(file, msg)]
    for f in files:
        name = os.path.basename(f)[:-5]
        e, w = findings(f)
        per_file[name] = (len(e), len(w))
        for m in e:
            err_groups[rule_key(m)].append(name)
            full[("ERRORS", rule_key(m))].append((name, m))
        for m in w:
            warn_groups[rule_key(m)].append(name)
            full[("WARNINGS", rule_key(m))].append((name, m))

    total_e = sum(v[0] for v in per_file.values())
    total_w = sum(v[1] for v in per_file.values())
    print(f"{len(files)} question(s) — {total_e} error(s), {total_w} warning(s)\n")

    for title, groups in (("ERRORS", err_groups), ("WARNINGS", warn_groups)):
        if not groups:
            continue
        print(f"== {title} by rule ==")
        for rule, who in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            uniq = sorted(set(who))
            scope = "LESSON-WIDE" if len(uniq) >= max(3, len(files) // 2) else "isolated"
            print(f"  [{len(who):3}x on {len(uniq):2} question(s)] {scope}")
            print(f"      {rule}")
            print(f"      {', '.join(n.replace('BEG_4e_', '') for n in uniq)}")
            if verbose:
                for name, m in full[(title, rule)]:
                    field, rest = split_field(m)
                    print(f"        - {name}.json  [{field or '-'}]")
                    print(f"          {rest}")
        print()

    if warn_groups:
        print("Every warning group above needs a decision: fix it across the "
              "lesson, or record why it does not apply. A group marked "
              "LESSON-WIDE is a rule nobody is enforcing, not a slip.")
    return 1 if total_e else 0


if __name__ == "__main__":
    sys.exit(main())
