# -*- coding: utf-8 -*-
"""ff_snapshot.py — freeze the Function Finder into a JSON the skill can read.

The Function Finder (``BEG_Function_Finder.html``) is the SOURCE OF TRUTH for what
a student is taught: which menu path, which function, which argument order, for
each of the nine tools. It is edited independently of this skill, so anything the
skill hardcodes goes stale silently. This script removes the hardcoding: it parses
the live file and writes ``references/ff_snapshot.json``, which ``ff_cards.py``
(authoring) and ``ff_drift.py`` (QA) both read.

Run it whenever the Function Finder changes:

    python scripts/ff_snapshot.py                       # auto-locates the FF
    python scripts/ff_snapshot.py --ff <path-to-html>
    python scripts/ff_snapshot.py --diff                # show what moved, write nothing

Snapshot shape
--------------
{
  "generated":  "2026-07-30",
  "source":     "<path>",
  "sha256":     "<hash of the parsed html>",
  "operations": {
      "Descriptive Statistics: One Variable": {
          "topic": "...", "ch": [3], "sec": ["3.1","3.2","3.3"],
          "hk": "One Variable Stats",
          "syn": {"ti": "1-Var Stats", "xl": "=AVERAGE / =MEDIAN / ...", ...},
          "sc":  {"mt": "Stat > Basic Statistics > ...", ...},
          "steps": {"ti": [{"t": "...", "img": "..."}, ...], ...}
      }, ...
  }
}

``syn`` is the copy-ready syntax, ``sc`` the short menu path, ``steps`` the full
numbered instructions. A card should prefer ``sc``/``steps`` for menu-driven tools
(Minitab, Rguroo, SPSS, JMP, Hawkes) and ``syn`` for expression tools (Excel,
Desmos, R, TI-84).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import sys

TOOLS = ["ti", "xl", "ds", "r", "mt", "rg", "sp", "jmp", "hk"]

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
DEFAULT_OUT = os.path.join(SKILL, "references", "ff_snapshot.json")

# Where the Function Finder normally lives, most-canonical first. The stat-tools
# copy is the deployed one; BEG/BEG4/tools/ has at times held only a redirect stub.
CANDIDATES = [
    "beg-evaluation/stat-tools/BEG_Function_Finder.html",
    "beg-evaluation/BEG/BEG4/tools/BEG_Function_Finder.html",
    "stat-tools/BEG_Function_Finder.html",
    "BEG/BEG4/tools/BEG_Function_Finder.html",
]


def locate_ff(start: str | None = None) -> str:
    """Walk up from ``start`` looking for the Function Finder; return the biggest hit.

    Size matters: a 1 KB file is the redirect stub, not the real thing.
    """
    start = os.path.abspath(start or os.getcwd())
    seen: list[str] = []
    node = start
    for _ in range(8):
        for rel in CANDIDATES:
            p = os.path.join(node, rel)
            if os.path.isfile(p):
                seen.append(p)
        parent = os.path.dirname(node)
        if parent == node:
            break
        node = parent
    if not seen:
        raise SystemExit(
            "ff_snapshot: could not find BEG_Function_Finder.html.\n"
            "Pass it explicitly:  python scripts/ff_snapshot.py --ff <path>"
        )
    seen.sort(key=os.path.getsize, reverse=True)
    if os.path.getsize(seen[0]) < 100_000:
        raise SystemExit(
            "ff_snapshot: the only Function Finder found is %d bytes — that is the "
            "redirect stub, not the real file. Point --ff at the deployed copy."
            % os.path.getsize(seen[0])
        )
    return seen[0]


def _grab_literal(text: str, name: str):
    """Extract the JS array/object literal assigned to ``name``.

    Brace-matching with string awareness — the Function Finder is one long minified
    line, so a regex cannot be trusted to find the closing bracket.
    """
    m = re.search(r"(?:const|var|let)\s+%s\s*=" % re.escape(name), text)
    if not m:
        raise KeyError(name)
    i = m.end()
    while text[i] in " \n\t\r":
        i += 1
    open_c = text[i]
    close_c = "]" if open_c == "[" else "}"
    depth = 0
    instr = False
    esc = False
    for j in range(i, len(text)):
        c = text[j]
        if esc:
            esc = False
            continue
        if c == "\\":
            esc = True
            continue
        if instr:
            if c == '"':
                instr = False
            continue
        if c == '"':
            instr = True
            continue
        if c == open_c:
            depth += 1
        elif c == close_c:
            depth -= 1
            if depth == 0:
                return json.loads(text[i:j + 1])
    raise ValueError("unbalanced literal for %s" % name)


def parse(ff_path: str) -> dict:
    text = open(ff_path, encoding="utf-8", errors="replace").read()
    data = _grab_literal(text, "DATA")     # list of operations
    steps = _grab_literal(text, "STEPS")   # {tool: {operation: [{t, img}, ...]}}

    ops: dict[str, dict] = {}
    for entry in data:
        name = entry.get("n")
        if not name:
            continue
        rec = {
            "topic": entry.get("topic", ""),
            "ch": entry.get("ch", []),
            "sec": entry.get("sec", []),
            "section": entry.get("section", ""),
            "what": entry.get("w", ""),
            "hk": entry.get("hk", ""),
            "syn": entry.get("syn", {}) or {},
            "sc": entry.get("sc", {}) or {},
            "link": entry.get("link", {}) or {},
            "steps": {},
        }
        # An operation can file its steps under another key: "Normal Probability"
        # has _steps = "Normal Probability (cdf)", and each variant in "rv" names
        # its own ("Normal Probability: Sample Mean"). Looking them up by "n" alone
        # left six operations with no steps, so three_way.py reported the FF as not
        # teaching NORM.S.DIST while the live FF shows it with screenshots
        # (2026-10-29).
        key = entry.get("_steps") or name
        for tool in TOOLS:
            got = (steps.get(tool) or {}).get(key)
            if got:
                rec["steps"][tool] = got
        variants = {}
        for label, rv in (entry.get("rv") or {}).items():
            vkey = (rv or {}).get("steps") or label
            vs = {t: (steps.get(t) or {}).get(vkey) for t in TOOLS}
            vs = {t: v for t, v in vs.items() if v}
            if vs and vkey != key:
                variants[label] = vs
        if variants:
            rec["variants"] = variants
        ops[name] = rec

    return {
        "generated": datetime.date.today().isoformat(),
        "source": ff_path,
        "sha256": hashlib.sha256(text.encode("utf-8", "replace")).hexdigest(),
        "operation_count": len(ops),
        "operations": ops,
    }


def step_text(step) -> str:
    """One Function Finder step's text. The FF stored steps as {"t": ..., "img": ...};
    the stat-tools rebuild (2026-10) stores plain strings. Every reader goes through
    here -- three_way.py crashed on the new shape ('str' object has no attribute
    'get') and, run against the stale snapshot instead, reported 0 findings for
    Chapter 6 where the current data gives 54 (2026-10-28)."""
    if isinstance(step, str):
        return step
    return (step or {}).get("t", "") if isinstance(step, dict) else ""


def load_snapshot(path: str = DEFAULT_OUT) -> dict:
    """Read the committed snapshot. Used by ff_cards.py and ff_drift.py."""
    if not os.path.isfile(path):
        raise SystemExit(
            "ff_snapshot: %s missing. Run `python scripts/ff_snapshot.py` first." % path
        )
    return json.load(open(path, encoding="utf-8"))


def _summarize_diff(old: dict, new: dict) -> list[str]:
    out = []
    o, n = old.get("operations", {}), new["operations"]
    for gone in sorted(set(o) - set(n)):
        out.append("REMOVED  %s" % gone)
    for added in sorted(set(n) - set(o)):
        out.append("ADDED    %s" % added)
    for name in sorted(set(o) & set(n)):
        for field in ("syn", "sc", "hk"):
            a, b = o[name].get(field), n[name].get(field)
            if a != b:
                if isinstance(b, dict):
                    for tool in sorted(set(list((a or {}).keys()) + list(b.keys()))):
                        if (a or {}).get(tool) != b.get(tool):
                            out.append("CHANGED  %s [%s.%s]\n           was: %s\n           now: %s"
                                       % (name, field, tool, (a or {}).get(tool), b.get(tool)))
                else:
                    out.append("CHANGED  %s [%s]\n           was: %s\n           now: %s" % (name, field, a, b))
        for tool in TOOLS:
            a = [step_text(s) for s in (o[name].get("steps", {}).get(tool) or [])]
            b = [step_text(s) for s in (n[name].get("steps", {}).get(tool) or [])]
            if a != b:
                out.append("CHANGED  %s [steps.%s]  %d step(s) -> %d step(s)"
                           % (name, tool, len(a), len(b)))
    return out


def main(argv=None):
    for _stream in (sys.stdout, sys.stderr):           # cp1252 consoles (Windows)
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ff", help="path to BEG_Function_Finder.html")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--diff", action="store_true",
                    help="report what changed vs the committed snapshot, write nothing")
    args = ap.parse_args(argv)

    ff = args.ff or locate_ff()
    new = parse(ff)

    if os.path.isfile(args.out):
        old = json.load(open(args.out, encoding="utf-8"))
        # The same FF can still give a different snapshot when this parser changes
        # (2026-10-29: steps filed under _steps), so compare the parsed operations too.
        if old.get("sha256") == new["sha256"] and old.get("operations") == new["operations"]:
            print("ff_snapshot: unchanged (%s, %d operations)" % (ff, new["operation_count"]))
            return 0
        changes = _summarize_diff(old, new)
        print("ff_snapshot: Function Finder changed since %s — %d difference(s)"
              % (old.get("generated", "?"), len(changes)))
        for line in changes:
            print("  " + line)
        if args.diff:
            print("\n(--diff: nothing written)")
            return 1 if changes else 0
    elif args.diff:
        print("ff_snapshot: no committed snapshot yet; run without --diff to create one.")
        return 1

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(new, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print("ff_snapshot: wrote %s  (%d operations, source %s)"
          % (args.out, new["operation_count"], ff))
    return 0


if __name__ == "__main__":
    sys.exit(main())
