# -*- coding: utf-8 -*-
"""three_way.py — reconcile Other Technologies x Function Finder x QB.

The hierarchy is **OT -> FF -> QB**. OT is the source of truth because it is the
only source backed by screenshots of the tool and by answers captured from it.
FF must describe what OT shows. QB questions must match both. Fixes flow
downhill; OT changes only on a fresh capture.

    python scripts/three_way.py --qb "<QB-source>/BEG4/json writer" --ch 3
    python scripts/three_way.py --qb <path> --ch 5 6 --csv ch56_audit.csv
    python scripts/three_way.py --qb <path> --ch 6 --tool rg      # one tool
    python scripts/three_way.py --qb <path> --ch 3 --fix-routes   # apply QB route fixes

Checks (both DATA-INDEPENDENT — see the long note in the body for why a value
comparison across OT and QB is unsound and must not be added back)
-----------------------------------------------------------------
SYNTAX    OT's typed command vs the FF syntax for that tool vs the QB card's
          monospace column.
COVERAGE  OT documents a tool the FF does not, or vice versa.

Verdicts
--------
OK           all present sources agree
DRIFT        they disagree — the detail column says how
FF-GAP       OT documents this tool for this operation, FF does not
OT-ABSENT    OT says the tool cannot do this; anything downstream claiming it can
             is wrong
PROVISIONAL  tier C (JMP, Hawkes) — never captured, so OT itself is unconfirmed.
             Reported, never auto-fixed: aligning QB to an unverified claim
             propagates it into graded questions and you fix it twice.
NO-QB        no QB question in this lesson carries a tech block for this tool

--fix-routes rewrites QB card route text to OT's, for tier A and B only.
"""
from __future__ import annotations

import argparse
import csv
import glob
import html as _html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ff_snapshot import DEFAULT_OUT as FF_OUT, load_snapshot as load_ff  # noqa: E402
from ot_snapshot import DEFAULT_OUT as OT_OUT                            # noqa: E402
from ff_drift import cards_in, iter_fields, txt, TOOL_NAME               # noqa: E402

TOOLS = ["ti", "xl", "ds", "r", "mt", "rg", "sp", "jmp", "hk"]

# OT has no TI panel by design — TI-84 gets its own tab in the learn screen — so
# a QB TI card has no OT counterpart and is checked against the FF alone.
OT_HAS_NO = {"ti"}


def _num(s):
    return re.findall(r"-?\d+(?:\.\d+)?", str(s or ""))


def load_qb(qb_dir: str, lessons: set[str]) -> dict:
    """{lesson: [ {name, path, tools:{tool:[card,...]}} ]} for questions with a tech block."""
    out: dict[str, list] = {}
    for path in sorted(glob.glob(os.path.join(qb_dir, "**", "*.json"), recursive=True)):
        if any(os.sep + d in path for d in ("_backup", "_archive", "_to_delete", "_build")):
            continue
        try:
            q = json.load(open(path, encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(q, dict) or "steps" not in q:
            continue
        name = q.get("name") or os.path.basename(path)
        m = re.search(r"\b(\d{1,2})\.(\d{1,2})\b", name)
        if not m:
            continue
        lesson = "%s.%s" % (m.group(1), m.group(2))
        if lessons and lesson not in lessons:
            continue
        tools: dict[str, list] = {}
        for fname, field in iter_fields(q):
            for card in cards_in(field):
                tools.setdefault(card["tool"], []).append({**card, "field": fname})
        if tools:
            out.setdefault(lesson, []).append(
                {"name": name, "path": path, "tools": tools})
    return out


def ff_tool_blob(ff: dict, op: str, tool: str) -> str:
    rec = ff["operations"].get(op) or {}
    parts = [rec.get("syn", {}).get(tool, ""), rec.get("sc", {}).get(tool, "")]
    if tool == "hk":
        parts.append(rec.get("hk", ""))
    for s in (rec.get("steps", {}).get(tool) or []):
        parts.append(s.get("t", ""))
    return txt(" ".join(p for p in parts if p)).lower()


def ff_ops_for(ff: dict, lesson: str) -> list[str]:
    return sorted(k for k, v in ff["operations"].items() if lesson in (v.get("sec") or []))


# Tokens worth comparing: a function call, an Excel-style =NAME, or a menu word.
_FN = re.compile(r"[A-Za-z][A-Za-z0-9_.]{2,}\s*\(|=[A-Z][A-Z0-9_.]{2,}")
# English that survives the regex when it is followed by a bracket.
_STOP = {"the", "and", "for", "not", "sum", "min", "max", "abs", "count", "value",
         "enter", "press", "click", "type", "select", "read", "result", "cell",
         "alone", "with", "call", "column", "columns", "expression", "sort",
         "vector", "options", "digits", "row", "rows", "list", "table", "data",
         "values", "range", "field", "name", "step", "steps", "this", "that",
         "use", "using", "set", "add", "see", "one", "two", "each", "any"}


def fn_tokens(texts) -> set[str]:
    out = set()
    for t in texts if isinstance(texts, (list, tuple)) else [texts]:
        for m in _FN.finditer(str(t or "")):
            tok = m.group(0).rstrip("(").strip().lstrip("=").lower()
            if tok and tok not in _STOP and len(tok) > 2:
                out.add(tok)
    return out


def reconcile(ot: dict, ff: dict, qb: dict, only_tools: set[str] | None) -> list[dict]:
    rows = []
    for num, e in sorted(ot["examples"].items()):
        lesson = e.get("lesson") or "?"
        ops = ff_ops_for(ff, lesson)
        qb_qs = qb.get(lesson, [])

        for tool, t in e["tools"].items():
            if only_tools and tool not in only_tools:
                continue
            tier = t.get("tier", "C")
            evid = t.get("evidence", "none")
            base = {"lesson": lesson, "example": num, "tool": TOOL_NAME.get(tool, tool),
                    "tier": tier, "evidence": evid}

            # ---- COVERAGE ------------------------------------------------
            ff_blobs = {op: ff_tool_blob(ff, op, tool) for op in ops}
            ff_has = any(ff_blobs.values())
            if not t.get("documented"):
                if ff_has:
                    rows.append({**base, "check": "COVERAGE", "verdict": "OT-ABSENT",
                                 "ot": t.get("reason", "not documented")[:90],
                                 "ff": "documents this tool", "qb": "",
                                 "detail": "OT says the tool cannot do this; FF claims it can"})
                continue
            if not ff_has:
                rows.append({**base, "check": "COVERAGE",
                             "verdict": "PROVISIONAL" if tier == "C" else "FF-GAP",
                             "ot": "documented", "ff": "no entry", "qb": "",
                             "detail": "OT documents %s for %s; FF has nothing"
                                       % (TOOL_NAME.get(tool, tool), lesson)})
                continue

            # ---- SYNTAX: OT vs FF ---------------------------------------
            # `syntax` ONLY — never `steps`. `syntax` comes from the kbd/mono
            # spans, so it is what the student actually types. `steps` is prose,
            # and "used alone (...)" / "the column (...)" tokenize as function
            # calls, which produced most of a first run's Chapter 3 findings.
            ot_toks = fn_tokens(t.get("syntax", []))
            if ot_toks:
                unknown = sorted(tk for tk in ot_toks
                                 if not any(tk in b for b in ff_blobs.values()))
                if unknown:
                    rows.append({**base, "check": "SYNTAX",
                                 "verdict": "PROVISIONAL" if tier == "C" else "DRIFT",
                                 "ot": ", ".join(unknown[:3]),
                                 "ff": "; ".join(sorted(ops))[:60], "qb": "",
                                 "detail": "OT teaches syntax the FF does not list"})

            # ---- QB ------------------------------------------------------
            cards = [(q, c) for q in qb_qs for c in q["tools"].get(tool, [])]
            if not cards:
                continue
            ot_vals = set(_num(t.get("result", "")))
            for q, c in cards:
                said = " ".join([c.get("header", ""), c.get("setup", "")]
                                + [r[1] for r in c.get("rows", [])])
                qb_toks = fn_tokens([said])
                miss = sorted(tk for tk in qb_toks
                              if tk not in ot_toks
                              and not any(tk in b for b in ff_blobs.values()))
                if miss:
                    rows.append({**base, "check": "SYNTAX", "verdict": "DRIFT",
                                 "ot": ", ".join(sorted(ot_toks)[:3]),
                                 "ff": "", "qb": "%s: %s" % (q["name"], ", ".join(miss[:3])),
                                 "detail": "QB card uses syntax in neither OT nor FF"})

    return rows


# ---------------------------------------------------------------------------
# WHY THERE IS NO VALUE CHECK HERE  (do not add one back)
#
# OT and QB do not share data. OT teaches the textbook's example; QB asks a
# different one. They are joined only by lesson number. So comparing computed
# results across them produces confident nonsense — 3.1.1 (seven patients'
# exercise hours, 6.9) against 3.1.TH6 (18 tour grosses, 771.43) is not a
# finding, and a first cut of this script emitted 208 of them for Chapter 3.
#
# Comparing the METHOD CLUSTERING instead — which tools print the same number as
# each other — fails for a subtler version of the same reason. Clustering is a
# property of the tools AND the data: in OT's 3.3.5 (n = 135, odd) R's type-7
# interpolation and Tukey hinges coincide at 19.85, while in 3.3.TH6 (n = 18,
# even) they diverge. METHOD_NOTES.md tabulates exactly this for odd vs even n.
# So a cluster observed on one dataset cannot be carried to another.
#
# Both surviving checks are DATA-INDEPENDENT, which is what makes them sound:
#   COVERAGE  does a source document this tool for this operation at all
#   SYNTAX    does a source teach a function or menu path the others do not list
#
# Method clusters ARE checked — properly — against the documented rule in
# QUARTILE_METHOD_NOTE.md by ff_drift.py, not inferred from another problem's
# numbers. Per-tool display precision lives only in the screenshots (116 of 127
# OT examples print one shared value across all eight tools), so it needs OCR or
# a human reading captures; it is not inferable from the snapshot text.


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--qb", required=True, help="the QB 'json writer' directory")
    ap.add_argument("--ch", nargs="*", help="chapters, e.g. --ch 5 6")
    ap.add_argument("--tool", nargs="*", help="restrict to these tool keys")
    ap.add_argument("--ot", default=OT_OUT)
    ap.add_argument("--ff", default=FF_OUT)
    ap.add_argument("--csv")
    args = ap.parse_args(argv)

    ot = json.load(open(args.ot, encoding="utf-8"))
    ff = load_ff(args.ff)

    if args.ch:
        want = {c.lstrip("0") for c in args.ch}
        ot = {**ot, "examples": {k: v for k, v in ot["examples"].items()
                                 if v.get("chapter") in want}}
    lessons = {e.get("lesson") for e in ot["examples"].values()}
    qb = load_qb(args.qb, lessons)

    print("OT %s (%d examples) x FF %s (%d ops) x QB (%d lesson(s) with tech blocks)\n"
          % (ot.get("generated"), len(ot["examples"]), ff.get("generated"),
             ff.get("operation_count", 0), len(qb)))

    rows = reconcile(ot, ff, qb, set(args.tool) if args.tool else None)

    order = {"DRIFT": 0, "OT-ABSENT": 1, "FF-GAP": 2, "PROVISIONAL": 3}
    # A QB-side finding depends on the question and tool, not on which OT example
    # in the lesson it was matched against — so it would otherwise be repeated
    # once per example (5.4.CQ7's four cards reported 16 times across 5.4's four
    # OT examples). Collapse those; OT-side findings stay per example.
    seen = set()
    deduped = []
    for r in rows:
        key = (r["check"], r["verdict"], r["tool"], r["qb"]) if r.get("qb") else None
        if key is not None:
            if key in seen:
                continue
            seen.add(key)
        deduped.append(r)
    rows = deduped

    rows.sort(key=lambda r: (order.get(r["verdict"], 9), r["lesson"], r["example"], r["tool"]))

    cur = None
    for r in rows:
        key = (r["verdict"], r["check"])
        if key != cur:
            cur = key
            print("\n--- %s / %s ---" % key)
        print("  %-8s %-10s %-11s t%s/%-10s %s"
              % (r["lesson"], r["example"], r["tool"], r["tier"], r["evidence"], r["detail"]))
        for src in ("ot", "ff", "qb"):
            if r.get(src):
                print("        %-3s %s" % (src.upper(), r[src][:110]))

    import collections
    c = collections.Counter(r["verdict"] for r in rows)
    print("\n%d finding(s): %s" % (len(rows),
          ", ".join("%s %d" % kv for kv in sorted(c.items())) or "none"))

    if args.csv:
        cols = ["lesson", "example", "tool", "tier", "evidence", "check",
                "verdict", "ot", "ff", "qb", "detail"]
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
        print("wrote %s" % args.csv)

    return 1 if any(r["verdict"] == "DRIFT" for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
