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
      [--template path/to/template.html]

See reference/data_schema.md for the reviews JSON schema.
"""
import argparse, json, os, sys

VALID_STATUS = {"pass", "fail", "na", "flag"}
VALID_VERDICT = {"pass", "fail", "flag"}
# Number of checklist items per role — must match the CL definition in the app.
ROLE_ITEM_COUNTS = {"copy_all": 22, "qb_all": 15, "sme_all": 19}


def warn(msg):
    print(f"  [warn] {msg}", file=sys.stderr)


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
