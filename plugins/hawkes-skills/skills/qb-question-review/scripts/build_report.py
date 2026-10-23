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
import argparse, json, os, re, sys

# "pending" = not yet reviewed. The app already renders it (getAllItems falls
# back to 'pending' for a missing row); it became a written value when the
# accessibility lane started being created up-front so a question cannot skip
# it, which means the human rows exist and are explicitly outstanding.
VALID_STATUS = {"pass", "fail", "na", "flag", "pending"}
VALID_VERDICT = {"pass", "fail", "flag"}
# Number of checklist items per role — must match the CL definition in the app.
ROLE_ITEM_COUNTS = {"copy_all": 25, "qb_all": 19, "sme_all": 19, "a11y_all": 19}

# Accessibility checklist rows that are decided by scanning the markup rather
# than by reading. Index -> scanner key; see scan_a11y() and the `auto:` fields
# on CHECKLISTS.a11y in the template. The rest of the lane is human judgement.
A11Y_AUTO_IDX = {
    0: "ariaLabel", 1: "loneHidden", 2: "supSub", 4: "endash",
    7: "svgShape", 8: "svgDangling", 9: "svgDupeIds", 11: "svgEntity",
    12: "svgRegionStroke",
}
# Fixed 2026-10-22: svgRegionStroke was mapped to row 18 (the screen-reader
# read-through), imgAlt to row 17 (answer-box size) and svgTextContrast to row 18,
# so their results showed under the wrong checklist text. Each now writes the row
# that names it, in the CL.a11y order the app draws: 7 figure shape (images too),
# 12 shaded regions and contrast.

# Added 2026-08-18. These are scannable and were not being scanned; each one
# shipped a real defect through a review that reported the lane clean.
#   svgFocusable    keyboard users tabbing into a decorative graphic
#   svgTitleText    an empty <title> names the figure ""
#   imgAlt          a 149-character alt passed qb item 17 by hand-reading
#   svgTextContrast a 3.70:1 white in-bar label shipped; nothing measured it
# They share rows with the checks above because the checklist is fixed at 19
# items; the scanner writes whichever finding is worse.
A11Y_AUTO_EXTRA = {
    7: ("svgFocusable", "svgTitleText", "imgAlt"),
    12: ("svgTextContrast",),
}

# A hidden glyph holding only one of these is *meant* to be silent.
_DECOR = re.compile(r'^(?:&rsaquo;|›|&middot;|·|&bull;|•|&nbsp;|\s)*$')



# ---------------------------------------------------------------- contrast
# Added 2026-08-18. Nothing measured contrast before, which is how a 3.70:1
# white in-bar label and a 149-character alt shipped through a clean review.
def _lum(hexc):
    h = hexc.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    try:
        ch = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    except ValueError:
        return None
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = [f(c) for c in ch]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a, b="#ffffff"):
    la, lb = _lum(a), _lum(b)
    if la is None or lb is None:
        return None
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _all_strings(o, out):
    if isinstance(o, str):
        out.append(o)
    elif isinstance(o, list):
        for v in o:
            _all_strings(v, out)
    elif isinstance(o, dict):
        for v in o.values():
            _all_strings(v, out)
    return out


def scan_a11y(question):
    """Mechanical accessibility defects in one scraped question.

    Returns {scanner_key: (status, note)}. A clean scan is a FLOOR, not a
    ceiling: it means nothing detectable is broken, not that the question is
    accessible. Items 3, 5, 6, 10, 12-17 are deliberately not scanned — they
    need a person.
    """
    s = "\n".join(_all_strings(question, []))
    r = {}

    # NOTE: do NOT subtract the aria-labelledby count. `aria-label=` cannot
    # match inside `aria-labelledby=` (the next character is 'l', not '='), so
    # subtracting double-discounts and lets a reintroduced aria-label score as
    # clean. Caught in testing, 2026-08-13.
    n_lab = len(re.findall(r'aria-label\s*=', s))
    if n_lab > 0:
        eg = (re.search(r'aria-label="([^"]{0,60})', s) or [None, ""])[1]
        r["ariaLabel"] = ("fail", f'{n_lab} aria-label attribute(s) in content — retired. e.g. "{eg}…"')
    else:
        r["ariaLabel"] = ("pass", "no aria-label in content")

    lone = []
    for m in re.finditer(r'<span[^>]*aria-hidden="true"[^>]*>((?:(?!</span>).)*)</span>'
                         r'(\s*<span[^>]*class="sr-only"[^>]*>)?', s, re.S):
        if m.group(2):
            continue
        inner = re.sub(r'<[^>]+>', '', m.group(1))
        if _DECOR.match(inner):
            continue
        lone.append(inner.strip()[:40])
    r["loneHidden"] = (("fail", f'{len(lone)} hidden element(s) with no sr-only twin, e.g. "{lone[0]}"')
                       if lone else ("pass", "every hidden glyph has its twin"))

    subs = list(re.finditer(r'<su[pb]\b[^>]*>.*?</su[pb]>', s, re.S))
    unpaired = [m for m in subs if 'aria-hidden="true"' not in s[max(0, m.start() - 120):m.start()]]
    if subs and unpaired:
        r["supSub"] = ("fail", f"{len(unpaired)} of {len(subs)} sup/sub not inside an aria-hidden twin — check the spoken wording")
    elif subs:
        r["supSub"] = ("pass", f"{len(subs)} sup/sub, all paired")
    else:
        r["supSub"] = ("na", "no sup/sub in this question")

    dashes = list(re.finditer(r'\d\s*(?:&ndash;|–)\s*\d', s))
    bad = [m for m in dashes if 'aria-hidden' not in s[max(0, m.start() - 90):m.start()]]
    if bad:
        r["endash"] = ("fail", f'{len(bad)} numeric en-dash range(s) with no "to" twin — reads as "minus"')
    elif dashes:
        r["endash"] = ("pass", f"{len(dashes)} range(s), all paired")
    else:
        r["endash"] = ("na", "no numeric en-dash ranges")

    # -- raster images: alt present, non-empty, under 125 chars.
    # Runs BEFORE the no-figure early return: a question can have images and no
    # SVG (4.2.CQ3 is exactly that), and qb item 17 was being judged by hand.
    _imgs = re.findall(r'<img\b[^>]*>', s, re.I)
    if _imgs:
        _bad = []
        for t in _imgs:
            a = re.search(r'\balt="([^"]*)"', t, re.I)
            if not a or not a.group(1).strip():
                _bad.append("missing/empty alt")
            elif len(a.group(1)) > 125:
                _bad.append(f"alt {len(a.group(1))} chars (limit 125)")
        r["imgAlt"] = (("fail", f"{len(_bad)} of {len(_imgs)} <img>: " + "; ".join(_bad[:3]))
                       if _bad else
                       ("pass", f"{len(_imgs)} image(s), alt present and under 125 chars"))

    svgs = list(re.finditer(r'<svg\b([^>]*)>', s))
    if not svgs:
        for k in ("svgShape", "svgDangling", "svgDupeIds", "svgEntity",
                  "svgRegionStroke"):
            r[k] = ("na", "no figures in this question")
        return r

    # Judge EACH figure, not the document. A single surviving wrapper anywhere
    # would otherwise vouch for every broken figure in the question.
    blocks = re.findall(r'<svg\b([^>]*)>(.*?)</svg>', s, re.S)
    unnamed = [a for a, _ in blocks if "aria-labelledby=" not in a]
    nogroup = [a for a, b in blocks if "aria-labelledby=" in a
               and '<g aria-hidden="true">' not in b]
    notitle = [a for a, b in blocks if "aria-labelledby=" in a
               and not re.search(r'<title\b[^>]*id=', b)]
    if unnamed:
        r["svgShape"] = ("fail", f"{len(unnamed)} of {len(blocks)} <svg> missing aria-labelledby — unnamed graphic")
    elif nogroup:
        r["svgShape"] = ("fail", f'{len(nogroup)} of {len(blocks)} <svg> named but missing the <g aria-hidden="true"> wrapper')
    elif notitle:
        r["svgShape"] = ("fail", f"{len(notitle)} of {len(blocks)} <svg> named but carrying no <title id>")
    else:
        r["svgShape"] = ("pass", f"{len(blocks)} figure(s) in the four-part shape")

    ids, dangling = [], []
    for m in svgs:
        lb = re.search(r'aria-labelledby="([^"]+)"', m.group(1))
        if not lb:
            continue
        parts = lb.group(1).split()
        did, tid = (parts + parts)[:2]
        ids += [did, tid]
        for i in (did, tid):
            if f'id="{i}"' not in s:
                dangling.append(i)
    if dangling:
        r["svgDangling"] = ("fail", f'{len(dangling)} dangling id reference(s), e.g. "{dangling[0]}" — the figure is silently unnamed')
    elif ids:
        r["svgDangling"] = ("pass", "every aria-labelledby resolves")
    else:
        # Nothing carried aria-labelledby, so there is nothing to resolve. Say
        # so rather than "all resolved" — a vacuous pass next to svgShape's
        # fail is how a reviewer talks themselves out of the real finding.
        r["svgDangling"] = ("na", "no named figures to check — see the shape row")

    # Duplicates are counted over the ids ACTUALLY DECLARED in the markup, not
    # just the ones referenced. Two <div class="sr-only"> sharing an id is the
    # same defect as two figures pointing at one, and only this catches it.
    declared = re.findall(r'\bid="(a11y[A-Za-z]*\d+|[A-Za-z_][\w:-]*)"', s)
    declared = [d for d in declared if d in set(ids)] or ids
    dupes = sorted({i for i in declared if declared.count(i) > 1})
    if dupes:
        r["svgDupeIds"] = ("fail", f'{len(dupes)} id(s) declared more than once, e.g. "{dupes[0]}" — associations break after the first')
    else:
        r["svgDupeIds"] = ("pass", f"{len(ids)//2} figure(s), all ids unique")

    descs = re.findall(r'<div class="sr-only"[^>]*>(.*?)</div>', s, re.S)
    ent = [d for d in descs if re.search(r'&\w+;|&#\d+;', d)]
    # A region distinguished only by its fill conveys meaning with colour
    # alone. Measured on the Chapter 6 palette the two fills are 1.53:1, under
    # the 3:1 WCAG 1.4.11 requires of a graphical object you must read. No
    # scanner reports this: WAVE cannot measure inside an SVG.
    #
    # Judge PER FIGURE, and only where there is something to distinguish: a
    # curve carries a background band AND a region of interest. The band needs
    # no outline -- the stroked curve is its edge -- so the test is that at
    # least one filled path in the figure carries a boundary. Counting every
    # filled path instead reported 80 of 112 on figures that are correct.
    _bad_fig = 0
    _fig = 0
    for _svg in re.findall(r'<svg\b.*?</svg>', s, re.S | re.I):
        _fills = re.findall(r'<(?:path|rect|polygon|circle)\b[^>]*fill="#(?!fff|ffffff)[0-9a-fA-F]{3,6}"[^>]*>',
                            _svg, re.I)
        if len(_fills) < 2:
            continue                      # nothing to tell apart
        _fig += 1
        # A stroke is ONE way to bound a region; >=3:1 against the canvas is the
        # other, and WCAG 1.4.11 asks for the contrast, not the stroke. Testing
        # for a stroke alone reported 126 false failures on 4.2 (2026-08-18),
        # where every marker is 5.1-8.7:1 on white.
        _unbounded = []
        for t in _fills:
            if re.search(r'stroke=', t, re.I):
                continue
            _c = re.search(r'fill="(#[0-9a-fA-F]{3,6})"', t, re.I)
            _r = _contrast(_c.group(1)) if _c else None
            if _r is not None and _r < 3.0:
                _unbounded.append(t)
        if _unbounded:
            _bad_fig += 1
    if _bad_fig:
        r["svgRegionStroke"] = ("fail", f"{_bad_fig} of {_fig} figure(s) distinguish "
                                        f"the shaded region by fill alone - no "
                                        f"boundary stroke, so colour is the only cue")
    elif _fig:
        r["svgRegionStroke"] = ("pass", f"{_fig} figure(s), shaded region bounded by "
                                        f"a stroke as well as a fill")
    r["svgEntity"] = (("fail", f"{len(ent)} description(s) contain an HTML entity — reads unpredictably")
                      if ent else ("pass", "descriptions are entity-free"))

    # -- focusable="false" on every <svg> (keyboard users must not tab into it)
    _svgs = re.findall(r'<svg\b[^>]*>', s, re.I)
    _nofocus = [t for t in _svgs if 'focusable=' not in t.lower()]
    if _svgs:
        r["svgFocusable"] = (("fail", f"{len(_nofocus)} of {len(_svgs)} <svg> missing "
                                      f'focusable="false" — keyboard users tab into the graphic')
                             if _nofocus else
                             ("pass", f'all {len(_svgs)} <svg> carry focusable="false"'))

    # -- <title> must not be empty (an empty title names the figure "")
    _empty_title = re.findall(r'<title\b[^>]*>\s*</title>', s, re.I)
    if re.search(r'<title\b', s, re.I):
        r["svgTitleText"] = (("fail", f"{len(_empty_title)} <title> element(s) are empty")
                             if _empty_title else ("pass", "every <title> carries text"))

    # -- text inside an SVG must clear 4.5:1 against the canvas
    _lowtext = []
    for _svg in re.findall(r'<svg\b.*?</svg>', s, re.S | re.I):
        _bg = "#ffffff"
        for _t in re.finditer(r'<text\b[^>]*fill="(#[0-9a-fA-F]{3,6})"[^>]*>([^<]+)</text>', _svg, re.I):
            c = _contrast(_t.group(1), _bg)
            # a label sitting ON a filled band is judged by the reviewer, not here
            _y = re.search(r'\by="([\d.]+)"', _t.group(0))
            _onband = False
            if _y:
                for _rect in re.finditer(r'<rect\b[^>]*y="([\d.]+)"[^>]*height="([\d.]+)"', _svg, re.I):
                    _y0 = float(_rect.group(1)); _y1 = _y0 + float(_rect.group(2))
                    if _y0 <= float(_y.group(1)) <= _y1:
                        _onband = True
            if _onband or c is None:
                continue
            if c < 4.5:
                _lowtext.append(f'"{_t.group(2)[:18]}" {_t.group(1)} = {c:.2f}:1')
    if re.search(r'<svg\b', s, re.I):
        r["svgTextContrast"] = (("fail", f"{len(_lowtext)} SVG label(s) under 4.5:1 — "
                                         + "; ".join(_lowtext[:3]))
                                if _lowtext else
                                ("pass", "every SVG label off the bands clears 4.5:1"))
    return r



def autofill_a11y(questions, reviews):
    """Pre-mark the scannable accessibility rows from the markup.

    The reviewer confirms or overrides in the app, so this writes the finding
    rather than deciding it. Rows the scanner does not cover are left exactly
    as the reviewer wrote them; if the lane is absent entirely it is created so
    a question can never silently skip accessibility.
    """
    filled = 0
    for qi, q in enumerate(questions):
        # reviews may be keyed by int or str depending on who wrote the file.
        key = qi if qi in reviews else str(qi)
        rv = reviews.setdefault(key, {})
        rv.setdefault("aiResults", {})
        lane = rv["aiResults"].setdefault("a11y_all", {})
        items = {it.get("idx"): it for it in lane.get("items", [])}
        scan = scan_a11y(q)
        for idx in range(ROLE_ITEM_COUNTS["a11y_all"]):
            items.setdefault(idx, {"idx": idx, "status": "pending", "note": ""})
        for idx, scan_key in A11Y_AUTO_IDX.items():
            if scan_key not in scan:
                continue
            status, note = scan[scan_key]
            items[idx]["status"] = status
            items[idx]["note"] = f"[auto] {note}"
            filled += 1
        # extra scans fold into their row; a fail always wins over a pass
        for idx, keys in A11Y_AUTO_EXTRA.items():
            for scan_key in keys:
                if scan_key not in scan:
                    continue
                status, note = scan[scan_key]
                cur = items.get(idx, {"idx": idx, "status": "pending", "note": ""})
                if cur.get("status") == "fail" and status != "fail":
                    continue
                cur["status"] = status
                prev = cur.get("note", "")
                add = f"[auto] {note}"
                cur["note"] = (prev + " | " + add) if prev.startswith("[auto]") else add
                items[idx] = cur
                filled += 1
        lane["items"] = [items[i] for i in sorted(items)]
        lane.setdefault("loading", False)
        st = {it["status"] for it in lane["items"]}
        lane["verdict"] = "fail" if "fail" in st else ("flag" if "flag" in st else
                          ("pass" if st <= {"pass", "na"} else lane.get("verdict", "flag")))
    return filled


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
                     f"(expected copy_all/qb_all/sme_all/a11y_all).")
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

    # Accessibility is scanned from the markup BEFORE validation, so the lane
    # exists (and is counted) even when the reviewer did not write one. Four
    # lanes, always — a question cannot silently skip accessibility.
    qlist = parsed_q if isinstance(parsed_q, list) else [parsed_q]
    n = autofill_a11y(qlist, reviews)
    if n:
        print(f"  [a11y] auto-filled {n} checklist row(s) across "
              f"{len(qlist)} question(s)")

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
