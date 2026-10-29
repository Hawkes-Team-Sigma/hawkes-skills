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

from ff_snapshot import DEFAULT_OUT as FF_OUT, load_snapshot as load_ff, step_text  # noqa: E402
from ot_snapshot import DEFAULT_OUT as OT_OUT                            # noqa: E402
from ff_drift import cards_in, iter_fields, txt, TOOL_NAME               # noqa: E402

TOOLS = ["ti", "xl", "ds", "r", "mt", "rg", "sp", "jmp", "hk"]

# OT is "Other Technologies" — TI is out of its scope BY DESIGN, because the
# textbook carries the TI instructions and TI-84 gets its own learn-screen tab.
# So a TI card has no OT counterpart and never will; adding one would duplicate
# the book. TI is therefore an intentional TWO-source check, FF -> QB, run by
# reconcile_ff_only() below. It is not a gap, and it is not fixed by capturing
# TI screens.
#
# This was dead for one run of the script: the name was declared, the docstring
# promised the FF-alone check, and nothing implemented it. Because reconcile()
# iterates the OT example list, a tool absent from OT is not merely unanchored,
# it is invisible — `--tool ti` returned "0 findings" on a chapter with ten
# questions carrying TI content. Silence read exactly like agreement.
OT_HAS_NO = {"ti"}


def _num(s):
    return re.findall(r"-?\d+(?:\.\d+)?", str(s or ""))


def load_qb(qb_dir: str, lessons: set[str], chapters: set[str] | None = None) -> dict:
    """{lesson: [ {name, path, tools:{tool:[card,...]}} ]} for questions with a tech block.

    `lessons` comes from the OT examples, so on its own it silently drops any
    lesson OT has no example for — which is every lesson as far as a TI-only
    check is concerned. `chapters` keeps those lessons in scope so
    reconcile_ff_only() can see them.
    """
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
        if lessons and lesson not in lessons and m.group(1) not in (chapters or set()):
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
    # The operation's own steps, then its sub-cards' (rv variants such as "A binomial
    # count X" on Normal Probability, which carry the 6.5 sqrt(np(1-p)) step). A tool's
    # steps can be one list or routes ({"desktop": [...], "web": [...]}).
    sets = [rec.get("steps", {}).get(tool)]
    sets += [v.get(tool) for v in (rec.get("variants") or {}).values()]
    for got in sets:
        routes = got.values() if isinstance(got, dict) else [got or []]
        for steps in routes:
            for s in steps or []:
                parts.append(step_text(s))
    return txt(" ".join(p for p in parts if p)).lower()


def ff_ops_for(ff: dict, lesson: str) -> list[str]:
    return sorted(k for k, v in ff["operations"].items() if lesson in (v.get("sec") or []))


_GLOBAL_BLOB: dict[int, dict[str, str]] = {}


def ff_tool_global(ff: dict, tool: str) -> str:
    """Everything the FF teaches for `tool`, across every operation and lesson.

    ff_ops_for() scopes to ops tagged to one lesson, which is right for asking
    "does the FF document this lesson". It is wrong for asking "does the FF
    teach this function at all", and the QB check needs the second question.

    A thread question chains operations across lessons: 8.2.TH1 and 9.2.TH1 both
    open with a prerequisite card computing x̄ and s before the t-procedure. The
    FF teaches mean / sd / AVERAGE / STDEV.S under "Descriptive Statistics: One
    Variable", tagged to 3.x — so scoped to 8.2 it looks undocumented, and eight
    of sixteen findings were that artifact rather than a defect. Checking the
    global blob separates "taught, just under another lesson" from "taught
    nowhere", and only the latter is a finding worth a person's time.
    """
    cache = _GLOBAL_BLOB.setdefault(id(ff), {})
    if tool not in cache:
        cache[tool] = " ".join(ff_tool_blob(ff, op, tool) for op in ff["operations"])
    return cache[tool]


# Tokens worth comparing: a function call, an Excel-style =NAME, or a menu word.
_FN = re.compile(r"[A-Za-z][A-Za-z0-9_.]{2,}\s*\(|=[A-Z][A-Z0-9_.]{2,}")
# English that survives the regex when it is followed by a bracket.
_STOP = {"the", "and", "for", "not", "sum", "min", "max", "abs", "count", "value",
         "enter", "press", "click", "type", "select", "read", "result", "cell",
         "alone", "with", "call", "column", "columns", "expression", "sort",
         "vector", "options", "digits", "row", "rows", "list", "table", "data",
         "values", "range", "field", "name", "step", "steps", "this", "that",
         "use", "using", "set", "add", "see", "one", "two", "each", "any",
         # More prose that survives by being followed by a bracket, all of it
         # found by auditing real findings: "the interval gives (56.17, 57.94)",
         # "Returns (0.7639, 1.3361)", "the 12 differences (2010s − 1990s)".
         "gives", "give", "returns", "return", "difference", "differences",
         "take", "takes", "store", "stores", "choose", "subtract",
         "yield", "yields", "interval",
         # NB: never add "mean", "median", "var" or "sd" here — they are real R
         # functions and stopping them would hide the findings worth having.
         # R/Python literals. The =NAME branch below is for Excel's =STDEV.S; on
         # R keyword arguments it turns `lower.tail=FALSE` into a function named
         # "false" that no source will ever document.
         "true", "false", "na", "null", "nan", "inf"}


def card_text(card: dict) -> str:
    """What the card actually says — ``said``, never a recomposition of it.

    cards_in() builds ``said`` from header/setup/rows AND falls back to the
    flattened panel body when neither a setup line nor any row parsed, because
    two card layouts exist in the bank and the structured regexes only fit the
    newer one. Rebuilding it here from header/setup/rows threw that fallback
    away, so every old-layout card (3.2.TH4 and all of Chapter 10's threads)
    arrived as the empty string and passed the syntax check by having nothing
    to check. Read the field cards_in() already computed.
    """
    said = (card.get("said") or "").strip()
    if said:
        return said
    return " ".join([card.get("header", ""), card.get("setup", "")]
                    + [r[1] for r in card.get("rows", [])]).strip()


def fn_tokens(texts) -> set[str]:
    out = set()
    for t in texts if isinstance(texts, (list, tuple)) else [texts]:
        for m in _FN.finditer(str(t or "")):
            tok = m.group(0).rstrip("(").strip().lstrip("=").lower()
            if tok and tok not in _STOP and len(tok) > 2:
                out.add(tok)
    return out


# TI does not have syntax in the sense fn_tokens() looks for. A TI card is a
# MENU PATH — "STAT › CALC › 1:1-Var Stats L1", "read x̄", "scroll down to Med" —
# and _FN wants a function call or an Excel-style =NAME. On Chapter 3 it returns
# the empty set for all eleven TI cards, so the SYNTAX check silently passes
# every time. A second flavour of the same silence the FF-alone pass was added
# to end.
#
# The fix is NOT to loosen _FN. Free segmentation on › would pull in
# "enter the 18 grosses in L1", which is the question's data, not TI vocabulary,
# and the FF will never contain it — exactly the false-positive class that made
# a first run of this script emit 208 findings for Chapter 3.
#
# So: a CONTROLLED VOCABULARY. Only tokens that are part of the calculator's own
# language are eligible, which keeps the check data-independent like the others.
_TI_VOCAB = [
    # menus and keys
    "stat plot", "stat", "calc", "edit", "vars", "distr", "tests", "list",
    "math", "window", "trace", "zoom", "2nd",
    # commands
    "1-var stats", "2-var stats", "linreg", "med-med", "normalcdf", "invnorm",
    "normalpdf", "tcdf", "invt", "binompdf", "binomcdf", "poissonpdf",
    "poissoncdf", "geometpdf", "randint", "seq", "sortа", "sorta", "sortd",
    # read targets
    "x̄", "sx", "σx", "σ", "med", "q1", "q3", "minx", "maxx", "σx²", "σx2",
    "σx̄", "n", "σx", "Σx", "Σx²", "Σx2",
]
_TI_VOCAB = sorted({v.lower() for v in _TI_VOCAB}, key=len, reverse=True)


def ti_tokens(texts) -> set[str]:
    """TI menu/command/read-target vocabulary present in `texts`.

    Longest-first so "1-var stats" is claimed before "stat", and "stat plot"
    before "stat" — otherwise a card that says STAT PLOT looks like it said STAT.
    """
    blob = " ".join(str(t or "") for t in
                    (texts if isinstance(texts, (list, tuple)) else [texts]))
    blob = re.sub(r"\s+", " ", blob).lower()
    out, claimed = set(), []
    for v in _TI_VOCAB:
        for m in re.finditer(re.escape(v), blob):
            span = (m.start(), m.end())
            if any(span[0] >= c[0] and span[1] <= c[1] for c in claimed):
                continue
            claimed.append(span)
            out.add(v)
    # A bare "n" or "σ" matches inside almost any word; only count them as a read
    # target when the card is telling you to read one.
    for bare in ("n", "σ"):
        if bare in out and not re.search(r"read\s+%s\b" % re.escape(bare), blob):
            out.discard(bare)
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
                qb_toks = fn_tokens([card_text(c)])
                miss = sorted(tk for tk in qb_toks
                              if tk not in ot_toks
                              and not any(tk in b for b in ff_blobs.values()))
                if not miss:
                    continue
                gbl = ff_tool_global(ff, tool)
                unknown = [tk for tk in miss if tk not in gbl]
                elsewhere = [tk for tk in miss if tk in gbl]
                if unknown:
                    rows.append({**base, "check": "SYNTAX", "verdict": "DRIFT",
                                 "ot": ", ".join(sorted(ot_toks)[:3]),
                                 "ff": "", "qb": "%s: %s" % (q["name"], ", ".join(unknown[:3])),
                                 "detail": "QB card uses syntax in neither OT nor FF"})
                if elsewhere:
                    rows.append({**base, "check": "SYNTAX", "verdict": "CROSS-LESSON",
                                 "ot": "", "ff": "taught under another lesson",
                                 "qb": "%s: %s" % (q["name"], ", ".join(elsewhere[:3])),
                                 "detail": "FF teaches this, but not for %s — "
                                           "expected on a thread card" % lesson})

    return rows


def reconcile_ff_only(ff: dict, qb: dict, only_tools: set[str] | None) -> list[dict]:
    """FF -> QB for the tools OT does not cover (TI). Driven by the QB set.

    reconcile() walks the OT examples, so it can only ever see the eight tools OT
    documents. This pass walks the QB lessons instead, which is the only way a
    tool absent from OT gets looked at at all.

    Two sources, so two of the four verdicts cannot arise: OT-ABSENT needs an OT
    claim to contradict, and the OT-vs-FF SYNTAX check needs an OT syntax string.
    What remains is real: FF-GAP (a QB question teaches TI for a lesson the FF
    documents no TI for) and DRIFT (a QB card types something the FF never
    teaches). Both are data-independent, like the checks above — see the long
    note below for why a value comparison is unsound here too.
    """
    rows = []
    for tool in sorted(OT_HAS_NO):
        if only_tools and tool not in only_tools:
            continue
        for lesson, qb_qs in sorted(qb.items()):
            cards = [(q, c) for q in qb_qs for c in q["tools"].get(tool, [])]
            if not cards:
                continue
            ops = ff_ops_for(ff, lesson)
            ff_blobs = {op: ff_tool_blob(ff, op, tool) for op in ops}
            ff_has = any(ff_blobs.values())
            # Tier/evidence describe the ANCHOR, and TI's anchor is the printed
            # book — not a screenshot we took, and not something this script can
            # re-verify. Saying "textbook" keeps that visible in the CSV.
            base = {"lesson": lesson, "example": "—", "tool": TOOL_NAME.get(tool, tool),
                    "tier": "book", "evidence": "textbook"}

            if not ff_has:
                rows.append({**base, "check": "COVERAGE", "verdict": "FF-GAP",
                             "ot": "n/a — out of OT scope by design",
                             "ff": "no entry",
                             "qb": ", ".join(sorted({q["name"] for q, _ in cards})[:3]),
                             "detail": "QB teaches %s for %s; FF documents none"
                                       % (TOOL_NAME.get(tool, tool), lesson)})
                continue

            toks = ti_tokens if tool == "ti" else fn_tokens
            for q, c in cards:
                miss = sorted(tk for tk in toks([card_text(c)])
                              if not any(tk in b for b in ff_blobs.values()))
                if not miss:
                    continue
                gbl = ff_tool_global(ff, tool)
                unknown = [tk for tk in miss if tk not in gbl]
                elsewhere = [tk for tk in miss if tk in gbl]
                if unknown:
                    rows.append({**base, "check": "SYNTAX", "verdict": "DRIFT",
                                 "ot": "n/a — out of OT scope by design",
                                 "ff": "; ".join(sorted(ops))[:60],
                                 "qb": "%s: %s" % (q["name"], ", ".join(unknown[:3])),
                                 "detail": "QB card uses syntax the FF does not teach"})
                if elsewhere:
                    rows.append({**base, "check": "SYNTAX", "verdict": "CROSS-LESSON",
                                 "ot": "n/a — out of OT scope by design",
                                 "ff": "taught under another lesson",
                                 "qb": "%s: %s" % (q["name"], ", ".join(elsewhere[:3])),
                                 "detail": "FF teaches this, but not for %s — "
                                           "expected on a thread card" % lesson})
    return rows


def check_empty_cards(qb: dict, only_tools: set[str] | None) -> list[dict]:
    """A tech card that is present but says nothing.

    Every other check in this file works by comparing text, so a card with no
    text passes all of them — no tokens, nothing to disagree with. An empty card
    ships a tab a student can click into and find nothing, so it is a defect,
    not a silence to keep.

    MUST go through card_text(). A first cut of this check tested header/setup/
    rows directly and reported 285 blank cards in Chapters 5-6 — every one of
    them an old-layout card whose content sits in ``said``. Nine tools blank on
    the same question is a parser bug, not a content defect; if this ever fires
    across a whole tech block again, suspect the reader before the bank.

    Driven by the QB set, and reported once per question+tool rather than per
    card, since two blank TI cards in a question are one thing to fix.
    """
    rows = []
    for lesson, qb_qs in sorted(qb.items()):
        for q in qb_qs:
            for tool, cards in sorted(q["tools"].items()):
                if only_tools and tool not in only_tools:
                    continue
                blank = [c for c in cards if not txt(card_text(c)).strip()]
                if not blank:
                    continue
                rows.append({"lesson": lesson, "example": "—",
                             "tool": TOOL_NAME.get(tool, tool),
                             "tier": "—", "evidence": "—",
                             "check": "CONTENT", "verdict": "EMPTY",
                             "ot": "", "ff": "",
                             "qb": "%s: %d blank card(s)" % (q["name"], len(blank)),
                             "detail": "tech card present but has no header, setup or steps"})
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
    for _stream in (sys.stdout, sys.stderr):           # cp1252 consoles (Windows)
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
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

    want = None
    if args.ch:
        want = {c.lstrip("0") for c in args.ch}
        ot = {**ot, "examples": {k: v for k, v in ot["examples"].items()
                                 if v.get("chapter") in want}}
    lessons = {e.get("lesson") for e in ot["examples"].values()}
    qb = load_qb(args.qb, lessons, want)

    print("OT %s (%d examples) x FF %s (%d ops) x QB (%d lesson(s) with tech blocks)\n"
          % (ot.get("generated"), len(ot["examples"]), ff.get("generated"),
             ff.get("operation_count", 0), len(qb)))

    only = set(args.tool) if args.tool else None
    rows = (reconcile(ot, ff, qb, only)
            + reconcile_ff_only(ff, qb, only)
            + check_empty_cards(qb, only))

    order = {"DRIFT": 0, "EMPTY": 1, "OT-ABSENT": 2, "FF-GAP": 3, "PROVISIONAL": 4,
             "CROSS-LESSON": 5}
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
