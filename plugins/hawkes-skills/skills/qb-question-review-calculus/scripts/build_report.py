#!/usr/bin/env python3
"""
build_report.py  —  Bake a QB review into the no-API report app.

Takes the scraped question JSON (from the Tampermonkey scraper) plus a reviews
JSON (produced by Claude during the review step) and injects both into
assets/template.html, producing a standalone HTML report that renders the exact
same interactive app — role tabs, verdict buttons, iteration switcher — with the
review results already filled in. No API key required.

Usage:
  python build_report.py \
      --questions path/to/scraped.json \
      --reviews   path/to/reviews.json \
      --out       path/to/report.html \
      [--template path/to/template.html] \
      [--no-calculator]

See reference/data_schema.md for the reviews JSON schema.

THE CALCULATOR CHECK (added 2026-10-22). Before baking, this script runs
calc_iter_check.py over every question and writes what it finds into the math
rows of the checklist (CALC_ROWS below) and into the Iteration Quality Check.
The reviewer used to be told the answer column is right "by construction" and to
look only for a wrong answer typed identically to the key; on the 35 CLC 2e
scrapes that missed two wrong answers graded correct, a solution that restated a
rate as the side length in all 50 iterations, and a blank variable that broke a
solution line. A calculator finding always wins over a hand-written pass. A clean
calculator row never overwrites a hand-written fail: the calculator only reads
part of the working, and the reviewer may have seen what it could not.
"""
import argparse, json, os, sys

VALID_STATUS = {"pass", "fail", "na", "flag"}
VALID_VERDICT = {"pass", "fail", "flag"}
# Number of checklist items per role — must match the CL definition in the app.
ROLE_ITEM_COUNTS = {"copy_all": 20, "qb_all": 17, "sme_all": 15}

# Checklist rows the calculator decides: (role, idx) -> (finding types, coverage
# tags that mean the row was actually checked, severity per finding type).
CALC_ROWS = {
    ("sme_all", 1):  (("RECOMPUTE", "KEYMATCH"), ("recompute", "keymatch"),
                      {"RECOMPUTE": "urgent", "KEYMATCH": "urgent"}),
    ("sme_all", 5):  (("UNDEFINED",), ("collide",), {"UNDEFINED": "urgent"}),
    ("sme_all", 6):  (("DISPLAY",), ("collide",), {"DISPLAY": "moderate"}),
    ("sme_all", 8):  (("CHAIN", "USUB", "ROOTS", "RESTATE"), ("chain", "usub"),
                      {"CHAIN": "critical", "USUB": "critical", "ROOTS": "critical",
                       "RESTATE": "critical"}),
    ("sme_all", 9):  (("FINAL",), ("final",), {"FINAL": "urgent"}),
    ("sme_all", 14): (("COLLIDE", "TOLERANCE"), ("collide",),
                      {"COLLIDE": "urgent", "TOLERANCE": "urgent"}),
    ("qb_all", 2):   (("MARKUP",), ("markup",), {"MARKUP": "minor"}),
    ("qb_all", 8):   (("COLLIDE", "TOLERANCE", "DUPLICATE"), ("collide",),
                      {"COLLIDE": "urgent", "TOLERANCE": "urgent", "DUPLICATE": "moderate"}),
}
SEV_RANK = {"urgent": 0, "critical": 1, "moderate": 2, "minor": 3}
# Iteration status per finding type: these two do not make an iteration wrong.
SOFT = {"DISPLAY", "DUPLICATE", "MARKUP"}


def warn(msg):
    print(f"  [warn] {msg}", file=sys.stderr)


def _iters_text(lst):
    lst = sorted(set(lst))
    out, i = [], 0
    while i < len(lst):
        j = i
        while j + 1 < len(lst) and lst[j + 1] == lst[j] + 1:
            j += 1
        out.append(str(lst[i]) if i == j else f"{lst[i]}-{lst[j]}")
        i = j + 1
    return ", ".join(out)


def kept_questions(parsed):
    """Same filter and order as parseJSON() in the app: a name and a non-empty steps array."""
    if isinstance(parsed, dict):
        qs = parsed.get("questions") or parsed.get("items") or [parsed]
    else:
        qs = parsed
    return [q for q in qs if isinstance(q, dict) and q.get("name") and q.get("steps")]


def apply_calculator(questions, reviews):
    """Run the calculator on every question and merge its results into reviews."""
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    try:
        import calc_iter_check as cic
    except ImportError as e:
        sys.exit("ERROR: the calculator check could not start (" + str(e) + ").\n"
                 "Install it with:  pip install sympy antlr4-python3-runtime==4.11\n"
                 "(--no-calculator builds without it, and the report then has NO math "
                 "check across iterations.)")
    for qi, q in enumerate(questions):
        rv = reviews.setdefault(str(qi), {"verdict": "pass", "aiResults": {}})
        findings, cov = cic.check_question(q)
        n_it = len(cic.build_iterations(q))
        ran = set()
        for k, v in cov.items():
            if isinstance(v, list):
                ran.update(v)
        print(f"  calculator q{qi} {q.get('name')}: {len(findings)} finding(s); "
              f"checked {sorted(ran)}; solution sides read {cov.get('solution_sides_checked')}")
        air = rv.setdefault("aiResults", {})

        # ---- checklist rows
        for (role, idx), (types, needs, sev) in CALC_ROWS.items():
            hits = [f for f in findings if f["check"] in types]
            checked = any(t in ran for t in needs)
            if not hits and not checked:
                continue
            res = air.setdefault(role, {"summary": "", "verdict": "pass", "items": []})
            items = res.setdefault("items", [])
            item = next((it for it in items if it.get("idx") == idx), None)
            if item is None:
                item = {"idx": idx, "status": "na", "note": ""}
                items.append(item)
                items.sort(key=lambda it: it.get("idx", 0))
            if hits:
                tier = min((sev[f["check"]] for f in hits), key=SEV_RANK.get)
                parts = []
                for f in hits:
                    step = f" step {f['step']}" if len(q.get("steps", [])) > 1 else ""
                    parts.append(f"{f['detail']}{step} (iteration{'s' if len(f['iters']) > 1 else ''} "
                                 f"{_iters_text(f['iters'])})")
                note = f"[{tier.capitalize()}] Calculator check: " + "; ".join(parts) + "."
                if item.get("status") == "fail" and item.get("note"):
                    note += " Reviewer: " + item["note"]
                item.update(status="fail", severity=tier, note=note,
                            flagged_iterations=sorted({i for f in hits for i in f["iters"]}))
            elif item.get("status") != "fail":
                item.update(status="pass",
                            note=f"Calculator check: clean in all {n_it} iterations.")
                item.pop("severity", None)
                item.pop("flagged_iterations", None)
            else:
                item["note"] = (item.get("note") or "") + \
                    " (The calculator found nothing here in the lines it could read.)"

        # ---- role and question verdicts
        rank = {"pass": 0, "flag": 1, "fail": 2}
        worst = "pass"
        for role, res in air.items():
            if any(it.get("status") == "fail" for it in res.get("items", [])):
                res["verdict"] = "fail"
            worst = max(worst, res.get("verdict") or "pass", key=rank.get)

        # ---- iteration quality check
        per_iter = {i: [] for i in range(1, n_it + 1)}
        for f in findings:
            for i in f["iters"]:
                per_iter.setdefault(i, []).append(f)
        old = {r.get("iter"): r for r in (rv.get("iterCheckResult") or {}).get("iterResults", [])}
        rows = []
        for i in sorted(per_iter):
            fs = per_iter[i]
            status = ("fail" if any(f["check"] not in SOFT for f in fs)
                      else "flag" if fs else "pass")
            row = {"iter": i, "status": status,
                   "note": "; ".join(f"{f['check'].lower()}: {f['detail']}" for f in fs)}
            for k in ("difficulty", "difficultyReason"):
                if old.get(i, {}).get(k):
                    row[k] = old[i][k]
            rows.append(row)
        overall = ("fail" if any(r["status"] == "fail" for r in rows)
                   else "flag" if any(r["status"] == "flag" for r in rows) else "pass")
        prev = rv.get("iterCheckResult") or {}
        not_checked = []
        if "tolerance: not in this scrape" in ran:
            not_checked.append("tolerance (this scrape has no Tolerance setting; "
                               "re-scrape with the current collector)")
        if not ran - {"tolerance: not in this scrape"}:
            not_checked.append("everything: the answers are read off a graph or are "
                               "text, so check them by reading")
        rv["iterCheckResult"] = {
            "overallVerdict": overall,
            "summary": (f"Calculator check over all {n_it} iterations: "
                        f"{len(findings)} finding(s). Solution lines read: "
                        f"{cov.get('solution_sides_checked')}."
                        + (" Not checked: " + "; ".join(not_checked) + "." if not_checked else "")),
            "iterResults": rows,
            "difficultySummary": prev.get("difficultySummary"),
            "mathPlausibilityIssues": [f"✓ {t} ran" for t in sorted(ran)
                                        if not t.startswith("tolerance:")],
            "plausibilityIssues": prev.get("plausibilityIssues", []),
            "issues": [f"{f['check']} step {f['step']}, iterations {_iters_text(f['iters'])}: "
                       f"{f['detail']}" for f in findings],
        }
        worst = max(worst, overall, key=rank.get)
        rv["verdict"] = max(rv.get("verdict") or "pass", worst, key=rank.get)
    return reviews


def validate_reviews(reviews):
    """Light structural validation + shape normalization. Warns on soft issues."""
    if not isinstance(reviews, dict):
        sys.exit("ERROR: reviews JSON must be an object keyed by question index.")
    for qkey, rv in reviews.items():
        if not isinstance(rv, dict):
            sys.exit(f"ERROR: reviews['{qkey}'] must be an object.")
        if rv.get("verdict") not in VALID_VERDICT:
            warn(f"q{qkey}: top-level verdict missing/invalid "
                 f"({rv.get('verdict')!r}); expected pass|fail|flag.")
        # Normalize each review to the exact shape selectQ() builds in the app.
        # Without checks/edits the renderer throws reading reviews[idx].checks.
        rv.setdefault("notes", "")
        rv.setdefault("edits", {})
        rv.setdefault("checks", {})
        rv.setdefault("iterResult", None)
        rv.setdefault("aiResults", {})
        air = rv.get("aiResults", {})
        if not air:
            warn(f"q{qkey}: no aiResults — report will show an empty review.")
        for role_key, res in air.items():
            if role_key not in ROLE_ITEM_COUNTS:
                warn(f"q{qkey}: unexpected aiResults key '{role_key}' "
                     f"(expected copy_all/qb_all/sme_all).")
            items = res.get("items", [])
            expected = ROLE_ITEM_COUNTS.get(role_key)
            if expected is not None and len(items) != expected:
                warn(f"q{qkey}/{role_key}: {len(items)} items, expected "
                     f"{expected}. Indices must run 0..{expected-1} to line up "
                     f"with the checklist.")
            for it in items:
                if it.get("status") not in VALID_STATUS:
                    warn(f"q{qkey}/{role_key} idx {it.get('idx')}: bad status "
                         f"{it.get('status')!r}.")
            res.setdefault("loading", False)
    return reviews


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_template = os.path.normpath(os.path.join(here, "..", "assets", "template.html"))

    ap = argparse.ArgumentParser(description="Bake a QB review into the report app.")
    ap.add_argument("--questions", required=True, help="Scraped question JSON file.")
    ap.add_argument("--reviews", required=True, help="Reviews JSON file (from Claude).")
    ap.add_argument("--out", required=True, help="Output HTML report path.")
    ap.add_argument("--template", default=default_template, help="Report template HTML.")
    ap.add_argument("--no-calculator", action="store_true",
                    help="Skip the calculator check (the report then has no math check "
                         "across iterations). Only for a machine where SymPy cannot be installed.")
    args = ap.parse_args()

    # Read the raw scraped JSON as TEXT — parseJSON() in the app expects a string
    # and performs its own JSON.parse plus iteration reconstruction.
    with open(args.questions, encoding="utf-8") as f:
        raw_questions_text = f.read()
    try:
        parsed_q = json.loads(raw_questions_text)
    except json.JSONDecodeError as e:
        sys.exit(f"ERROR: --questions is not valid JSON: {e}")

    with open(args.reviews, encoding="utf-8") as f:
        reviews = json.load(f)
    reviews = {str(k): v for k, v in reviews.items()} if isinstance(reviews, dict) else reviews
    if args.no_calculator:
        warn("--no-calculator: NO iteration math check in this report.")
    else:
        reviews = apply_calculator(kept_questions(parsed_q), reviews)
    reviews = validate_reviews(reviews)

    with open(args.template, encoding="utf-8") as f:
        template = f.read()

    marker = "<!-- __BAKED_DATA_INJECTION_POINT__ -->"
    if marker not in template:
        idx = template.rfind("</body>")
        if idx == -1:
            sys.exit("ERROR: template has neither injection marker nor </body>.")
        template = template[:idx] + marker + "\n" + template[idx:]

    raw_js = json.dumps(raw_questions_text).replace("</", "<\\/")
    reviews_js = json.dumps(reviews, ensure_ascii=True).replace("</", "<\\/")

    inject = (
        "<script>\n"
        "/* ---- BAKED-IN REVIEW DATA (no API required) ---- */\n"
        "window.__BAKED__ = true;\n"
        "(function () {\n"
        "  try {\n"
        f"    var RAW_QUESTIONS = {raw_js};\n"
        f"    var BAKED_REVIEWS = {reviews_js};\n"
        "    questions = parseJSON(RAW_QUESTIONS);\n"
        "    reviews = BAKED_REVIEWS;\n"
        "    if (typeof seedBakedFindings === 'function') seedBakedFindings();\n"
        "    if (typeof renderSidebar === 'function') renderSidebar();\n"
        "    if (typeof updateStats === 'function') updateStats();\n"
        "    if (questions.length && typeof selectQ === 'function') selectQ(0);\n"
        "  } catch (e) {\n"
        "    console.error('Bake-in failed:', e);\n"
        "    alert('Baked report failed to load: ' + e.message);\n"
        "  }\n"
        "})();\n"
        "</script>\n"
    )

    out_html = template.replace(marker, inject + marker)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(out_html)

    n_q = len(parsed_q) if isinstance(parsed_q, list) else 1
    print(f"OK  ->  {args.out}")
    print(f"      questions embedded: ~{n_q}, reviews for {len(reviews)} question(s), "
          f"{len(out_html):,} bytes")


if __name__ == "__main__":
    main()
