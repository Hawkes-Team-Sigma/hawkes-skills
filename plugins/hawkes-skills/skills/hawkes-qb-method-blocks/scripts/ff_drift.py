# -*- coding: utf-8 -*-
"""ff_drift.py — does every shipped tech block still match the Function Finder?

``ff_cards.py`` keeps NEW cards correct. This keeps OLD ones honest: it walks
question JSON, pulls each 9-tool card out of the rendered HTML, and checks the
card's route against ``references/ff_snapshot.json``. It is a *lead generator*,
not a proof — it flags cards worth a human look, in three ways:

  ROUTE     the card names a menu/product the Function Finder does not teach for
            this operation (the 3.1 Rguroo "Data > f(x) Functions > Summary
            Statistic" class of bug — the exact thing this tool was built for)
  FUNCTION  the card's function token is absent from the FF syntax for that tool
            (``QUARTILE.EXC`` vs ``QUARTILE.INC``, ``STDEV.S`` vs ``STDEV.P``)
  LEGACY    retired markup: an ``<iframe>``/``tech_embed``, pre-CSS-policy class
            names, or the retired quartile note wording

Usage
-----
    python scripts/ff_drift.py "<QB-source>/BEG4/json writer/Chapter 3"
    python scripts/ff_drift.py <path> --op "Descriptive Statistics: One Variable"
    python scripts/ff_drift.py <path> --csv drift.csv
    python scripts/ff_drift.py <path> --quiet      # findings only, exit 1 if any

Operation inference: a file's lesson number is read from its ``name`` (e.g.
"BEG 4e 3.3.TH6" -> 3.3) and matched to the FF ``sec`` tags. Override with --op
when a question deliberately uses another operation.
"""
from __future__ import annotations

import argparse
import csv
import glob
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ff_cards import ORDER, TOOL_NAME, op_routes, op_steps, ops_for_section  # noqa: E402
from ff_snapshot import load_snapshot  # noqa: E402
from ff_cards import snapshot as _ff_snap  # noqa: E402


def ff_snapshot_ops(op: str) -> dict:
    """The raw FF record for an operation — used to ask whether a tool has a real
    sc/syn entry, as distinct from op_routes()'s first-step fallback."""
    return _ff_snap()["operations"].get(op, {})

# A card panel in either class family: legacy `pan-<sfx> p-<sfx>-<tool>` or the
# CSS-policy `qbx-pan-<sfx> qbx-p-<sfx>-<tool>`.
PANEL_RE = re.compile(
    r'<div class="(?:qbx-)?pan-([A-Za-z0-9]+) (?:qbx-)?p-\1-([a-z]+)">(.*?)'
    r'(?=<div class="(?:qbx-)?pan-|$)', re.S)
HDR_RE = re.compile(r'letter-spacing:\.3px;">(.*?)</span>', re.S)
SETUP_RE = re.compile(r'Setup:</span>(.*?)</span>', re.S)
ROW_RE = re.compile(
    r'margin-right:8px;">(.*?)</span>'
    r'<span style="font-family:Consolas,monospace;color:#24292f;">(.*?)</span>'
    r'(?:\s*<span style="color:#1e7e34;font-weight:600;">(.*?)</span>)?', re.S)

TUTOR_FIELDS = ("solution", "stepByStep", "hint", "explainError")

RETIRED_NOTE_TOKENS = ("Locator Method", "Median-split", "Using Formulas", "Using Technology")
LEGACY_CLASS_TOKENS = ("qbcoll_", "collapse-label", "collapse-content")

# Distinctive menu / product names, per tool. Deliberately NARROW: only phrases
# that identify WHICH tool inside the product the card is sending the student to.
# Generic words ("dataset", "column", "table") are excluded — they appear in every
# route and so distinguish nothing, which is exactly how the 3.1 Rguroo bug
# ("Dataset > Summary Statistics") slipped past an earlier, looser word list.
# Tool NAMES are excluded too: the card header always contains them.
#
# Expression tools (Excel, Desmos, R) are not route-checked at all — for them the
# FUNCTION check is the meaningful one.
ROUTE_WORDS = {
    "ti": ["stat", "calc", "1-var stats", "distr", "edit"],
    "mt": ["stat", "basic statistics", "display descriptive statistics", "calc",
           "calculator", "assistant", "graph"],
    "rg": ["analytics", "numerical summaries", "univariate", "data import",
           "summary statistic", "f(x)", "probability calculator", "plots"],
    "sp": ["analyze", "descriptives", "frequencies", "explore", "weight cases",
           "compute variable", "transform", "chart builder"],
    "jmp": ["analyze", "distribution", "tables", "summary", "graph builder",
            "fit y by x"],
    "hk": ["one variable stats", "two variable stats", "regression"],
}

# Routes we have positively established are NOT what the Function Finder teaches.
# This list is deliberately explicit rather than inferred: the FF step prose often
# MENTIONS a wrong route in order to warn students off it ("the Data toolbox's
# Summary Statistic has none"), so a substring test against the steps quietly
# accepts the very route the FF is steering away from. Seeded from the Chapter 3
# audit of 30 Jul 2026. Add a row whenever a review turns up another.
#
# A deprecation is ALWAYS scoped to the operations it was derived from — never
# global to a tool. The same route is right in one lesson and wrong in another:
#   Rguroo "Summary Statistic"  wrong for Descriptive Statistics (3.1-3.3, where
#     Numerical Summaries is taught), RIGHT for Discrete Random Variable (5.1) —
#     FF's own sc says so.
#   SPSS "Transform > Compute Variable"  wrong for the weighted mean (Weight Cases
#     is the route), RIGHT for every ch5 distribution — FF's sp steps use it.
#   JMP "formula column"  wrong for the weighted mean (the Weight/Freq role is the
#     route), RIGHT for binomial and hypergeometric in ch5.
# Un-scoped, these produced 14 false ROUTE findings on Chapter 5 alone.
#
#   tool -> [(phrase, what to use instead, {operation-name substrings it applies to}), ...]
#   An empty set means "every operation".
DEPRECATED_ROUTES = {
    "rg": [
        ("summary statistic",
         "Analytics > Analysis > Numerical Summaries > Univariate "
         "(the Data toolbox's Summary Statistic has no Mode and is not the taught route)",
         {"descriptive statistics"}),
        ("f(x) functions",
         "Analytics > Analysis > Numerical Summaries",
         {"descriptive statistics"}),
        ("product column",
         "Numerical Summaries with the weights in the Frequency slot",
         {"weighted mean", "grouped data"}),
    ],
    "sp": [
        ("transform",
         "Data > Weight Cases, then Frequencies or Descriptives — "
         "do not build a product column by hand",
         {"weighted mean", "grouped data"}),
        ("compute variable",
         "Data > Weight Cases, then Frequencies or Descriptives",
         {"weighted mean", "grouped data"}),
    ],
    "jmp": [
        ("formula column",
         "Analyze > Distribution with the weights in the Weight or Freq role",
         {"weighted mean", "grouped data"}),
        ("tables > summary",
         "Analyze > Distribution with the weights in the Weight or Freq role",
         {"weighted mean", "grouped data"}),
    ],
    "hk": [
        ("one-variable statistics",
         "One Variable Stats (the Function Finder's spelling)",
         set()),
    ],
}

FUNC_RE = re.compile(r"[A-Za-z][A-Za-z0-9_.]*\s*\(|=[A-Z][A-Z0-9_.]+")


def txt(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def lesson_of(name: str) -> str | None:
    m = re.search(r"\b(\d{1,2})\.(\d{1,2})\b", name or "")
    return "%s.%s" % (m.group(1), m.group(2)) if m else None


def _as_text(v):
    """A tutor field is usually a string, but stepByStep can be a list of
    sub-steps (or a dict of them). Flatten whatever we get to searchable HTML."""
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return " ".join(_as_text(x) for x in v)
    if isinstance(v, dict):
        return " ".join(_as_text(x) for x in v.values())
    return ""


def iter_fields(q: dict):
    for i, st in enumerate(q.get("steps") or []):
        if not isinstance(st, dict):
            continue
        for f in TUTOR_FIELDS:
            v = _as_text(st.get(f))
            if v:
                yield "step%d.%s" % (i, f), v
    for f in TUTOR_FIELDS:
        v = _as_text(q.get(f))
        if v:
            yield f, v


def cards_in(field: str):
    """Yield one dict per tool panel.

    Two card layouts exist in the bank: the current `scard` span layout, and an
    older `<div>` + `<ol><li>` layout (e.g. 3.2.TH4). The structured header/setup/
    row regexes only fit the first, so when they come up empty we fall back to the
    panel's flattened text as ``said`` — otherwise every old-layout card looks like
    it names no route at all and the ANCHOR check fires on all nine tools.

    The fallback must trigger on a card whose BODY did not parse, not merely on a
    card that produced no text at all. Chapter 6's inverse-normal cards (6.4.CQ4-CQ6,
    6.4.RD3-RD6) carry a header — "Minitab &middot; menu" — but state the taught
    route in prose rather than in a Setup line or a labelled row, so the structured
    regexes return nothing and ``said`` collapses to the header alone. That is
    non-empty, the old guard did not fire, and the ANCHOR check then reported 21
    findings against cards that do in fact name the route. Fall back whenever
    neither a setup line nor any row parsed."""
    for m in PANEL_RE.finditer(field):
        sfx, tool, body = m.group(1), m.group(2), m.group(3)
        hdr = HDR_RE.search(body)
        setup = SETUP_RE.search(body)
        rows = [(txt(a), txt(b), txt(c or "")) for a, b, c in ROW_RE.findall(body)]
        card = {"sfx": sfx, "tool": tool,
                "header": txt(hdr.group(1)) if hdr else "",
                "setup": txt(setup.group(1)) if setup else "",
                "rows": rows}
        card["said"] = " ".join([card["header"], card["setup"]] + [r[1] for r in rows]).strip()
        if not card["setup"] and not rows:
            card["said"] = " ".join([card["said"], txt(body)]).strip()
        yield card


def ff_blob(op: str, tool: str) -> str:
    """Route text PLUS the full numbered steps — used for the FUNCTION check,
    where a function named anywhere in the instructions counts as taught."""
    parts = [op_routes(op).get(tool, "")] + op_steps(op, tool)
    return txt(" ".join(parts)).lower()


def ff_route_blob(op: str, tool: str) -> str:
    """ROUTE text ONLY (`sc` / `syn`) — used for the ANCHOR check. The steps are
    deliberately excluded here: they discuss wrong routes in order to warn about
    them, so including them lets a card cite the warned-against route and pass."""
    return txt(op_routes(op).get(tool, "")).lower()


# Generic helpers and English words that show up inside a formula but say nothing
# about whether the card matches the Function Finder.
FUNC_STOPWORDS = {
    "the", "and", "for", "not", "sum", "min", "max", "abs", "count", "length",
    "sqrt", "mean", "read", "check", "options", "deviation", "weights", "values",
    "freq", "frequency", "columns", "column", "select", "customize", "digits",
}


def check_card(card: dict, op: str, ops: list[str] | None = None) -> list[tuple[str, str]]:
    tool = card["tool"]
    if tool not in ROUTE_WORDS:
        return []
    blob = ff_blob(op, tool)
    if not blob:
        return []
    said = card.get("said", "").lower()
    out = []

    ops = ops or [op]
    route_blob = ff_route_blob(op, tool)
    taught = [w for w in ROUTE_WORDS[tool] if w in route_blob]

    # (a) the card uses a route we have established the Function Finder does not
    # teach — but ONLY if the FF does not teach it for THIS operation.
    #
    # A deprecation is never global to a tool. "Summary Statistic" is the wrong
    # Rguroo route for Descriptive Statistics (3.1-3.3, where Numerical Summaries
    # is taught) and the RIGHT one for Discrete Random Variable (5.1, expected
    # value with frequency weights) — FF's own sc says so. Likewise JMP's
    # "formula column" is wrong for the weighted mean, where the Weight/Freq role
    # is the taught route, and right for binomial and hypergeometric in ch5.
    #
    # Which text to guard against is not obvious, and both simple choices fail:
    #   route only  -> JMP documents its route ONLY in steps, so every correct ch5
    #                  JMP "formula column" card is flagged
    #   route+steps -> FF's Descriptive Statistics steps MENTION Summary Statistic
    #                  in order to warn against it, which suppresses the real ch3
    #                  Rguroo finding
    # So: prefer route text, and fall back to steps only for a tool that has no
    # route text at all. Rguroo has sc, so its cautionary steps cannot mask the
    # finding; JMP has none, so its steps are the only evidence available.
    # Scoped: a deprecation only applies to the operations it was derived from.
    for entry in DEPRECATED_ROUTES.get(tool, []):
        phrase, instead = entry[0], entry[1]
        scope = entry[2] if len(entry) > 2 else set()
        if phrase not in said:
            continue
        if scope and not any(s in o.lower() for o in ops for s in scope):
            continue                      # not one of the operations this applies to
        if phrase in route_blob:
            continue                      # FF teaches it here after all
        out.append(("ROUTE", '%s card uses "%s" — use %s'
                    % (TOOL_NAME[tool], phrase, instead)))

    # (b) the card never names the route the Function Finder DOES teach
    if taught and not any(w in said for w in taught):
        out.append(("ANCHOR", "card never names the taught %s route (expected one of: %s)"
                    % (TOOL_NAME[tool], ", ".join('"%s"' % w for w in sorted(taught)[:3]))))

    for m in FUNC_RE.finditer(said):
        fn = m.group(0).rstrip("(").strip().lstrip("=")
        if len(fn) < 3 or fn.lower() in FUNC_STOPWORDS:
            continue
        if fn.lower() not in blob:
            out.append(("FUNCTION", "%r not in the Function Finder syntax for %s"
                        % (fn, TOOL_NAME[tool])))
    return out


def check_card_any(card: dict, ops: list[str]) -> list[tuple[str, str]]:
    """A lesson can legitimately use several Function Finder operations — 3.1 is
    tagged Descriptive Statistics, Weighted Mean AND Grouped Data. Keep only the
    findings that hold against EVERY candidate operation; anything explained by
    one of them is not drift, it is the card using that other operation."""
    if not ops:
        return []
    sets = [set(check_card(card, op, ops)) for op in ops]
    return sorted(set.intersection(*sets))


def scan_file(path: str, forced_op: str | None) -> list[dict]:
    q = json.load(open(path, encoding="utf-8"))
    if not isinstance(q, dict) or "steps" not in q:
        return []          # iteration dumps, keymaps, indexes — not a question
    qname = q.get("name") or os.path.basename(path)
    findings = []

    whole = json.dumps(q)
    for token, label in ((("<iframe", "tech_embed"), "retired iframe / tech_embed"),
                         (LEGACY_CLASS_TOKENS, "pre-CSS-policy class names"),
                         (RETIRED_NOTE_TOKENS, "retired quartile-note wording")):
        hit = [t for t in token if t in whole]
        if hit:
            findings.append({"question": qname, "field": "-", "tool": "-",
                             "kind": "LEGACY", "detail": "%s (%s)" % (label, ", ".join(hit))})

    if forced_op:
        ops = [forced_op]
    else:
        sec = lesson_of(qname)
        ops = ops_for_section(sec) if sec else []

    for fname, field in iter_fields(q):
        for card in cards_in(field):
            if not ops:
                findings.append({"question": qname, "field": fname, "tool": card["tool"],
                                 "kind": "SKIPPED",
                                 "detail": "no Function Finder operation matched this lesson; pass --op"})
                break
            for kind, detail in check_card_any(card, ops):
                findings.append({"question": qname, "field": fname,
                                 "tool": TOOL_NAME.get(card["tool"], card["tool"]),
                                 "kind": kind, "detail": detail})
    return findings


def main(argv=None):
    for _stream in (sys.stdout, sys.stderr):           # cp1252 consoles (Windows)
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("target", help="question .json, or a directory of them")
    ap.add_argument("--op", help="force the Function Finder operation for every file")
    ap.add_argument("--csv", help="also write the findings to this CSV")
    ap.add_argument("--quiet", action="store_true", help="print findings only")
    args = ap.parse_args(argv)

    if os.path.isdir(args.target):
        files = sorted(glob.glob(os.path.join(args.target, "**", "*.json"), recursive=True))
    else:
        files = [args.target]

    snap = load_snapshot()
    if not args.quiet:
        print("Function Finder snapshot: %s (%d operations)\n"
              % (snap["generated"], snap["operation_count"]))

    all_findings, scanned = [], 0
    for f in files:
        if any(os.sep + d in f for d in ("_backup", "_archive", "_to_delete", "_build")):
            continue
        try:
            found = scan_file(f, args.op)
        except (json.JSONDecodeError, KeyError):
            continue
        scanned += 1
        all_findings.extend(found)

    by_kind: dict[str, int] = {}
    for fnd in all_findings:
        by_kind[fnd["kind"]] = by_kind.get(fnd["kind"], 0) + 1

    cur = None
    for fnd in all_findings:
        if fnd["question"] != cur:
            cur = fnd["question"]
            print("\n%s" % cur)
        print("  [%-8s] %-12s %s  %s" % (fnd["kind"], fnd["tool"], fnd["field"], fnd["detail"]))

    if not args.quiet:
        print("\n%d file(s) scanned, %d finding(s): %s"
              % (scanned, len(all_findings),
                 ", ".join("%s %d" % (k, v) for k, v in sorted(by_kind.items())) or "none"))

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=["question", "field", "tool", "kind", "detail"])
            w.writeheader()
            w.writerows(all_findings)
        if not args.quiet:
            print("wrote %s" % args.csv)

    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main())
