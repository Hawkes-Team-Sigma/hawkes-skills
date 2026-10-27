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
import argparse, json, os, re, sys

# "pending" = a row nobody has read yet (the accessibility lane is created up front so a
# question cannot skip it; its reading rows stay pending until a reviewer fills them).
VALID_STATUS = {"pass", "fail", "na", "flag", "pending"}
VALID_VERDICT = {"pass", "fail", "flag"}
# Number of checklist items per role — must match the CL definition in the app.
ROLE_ITEM_COUNTS = {"copy_all": 20, "qb_all": 17, "sme_all": 15, "a11y_all": 19}

# ---------------------------------------------------------------- accessibility
# The Accessibility lane, ported from the statistics reviewer (2026-10-22): same 19
# rows, same scan. Rows decided by scanning the markup: index -> scanner key, matching
# the `auto:` fields on CL.a11y in the template. The rest of the lane is read.
#
# Row numbers follow the checklist as the app draws it. (The statistics builder at
# the time wrote svgRegionStroke to row 18, the screen-reader row, imgAlt to row 17,
# the text-box row, and svgTextContrast to row 18; here each lands on its own row.)
A11Y_AUTO_IDX = {
    0: "ariaLabel", 1: "loneHidden", 2: "supSub", 4: "endash",
    7: "svgShape", 8: "svgDangling", 9: "svgDupeIds", 11: "svgEntity",
    12: "svgRegionStroke",
}
# Extra scans folded into a row; a fail always wins over a pass.
#   svgFocusable / svgTitleText  keyboard users tabbing in; an empty <title> names it ""
#   imgAlt                       raster image alt present and under 125 characters
#   svgTextContrast              SVG label text under 4.5:1
#   graphAlt                     a QB graph (visuals) with no alt text: fail-only, so
#                                row 10 (does the description say what the graph shows)
#                                stays the reviewer's to read when alt text is there
A11Y_AUTO_EXTRA = {
    7: ("svgFocusable", "svgTitleText", "imgAlt"),
    10: ("graphAlt",),
    12: ("svgTextContrast",),
}
FAIL_ONLY = {"graphAlt"}

# Checklist rows the calculator decides: (role, idx) -> (finding types, coverage
# tags that mean the row was actually checked, severity per finding type).
CALC_ROWS = {
    ("sme_all", 1):  (("RECOMPUTE", "KEYMATCH", "DESMOS_MATH"), ("recompute", "keymatch", "desmos_math"),
                      {"RECOMPUTE": "urgent", "KEYMATCH": "urgent", "DESMOS_MATH": "urgent"}),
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
    # QB Desmos graphs (added 2026-10-26, desmos_check.py)
    ("qb_all", 16):  (("DESMOS_MISSING", "DESMOS_VARS", "DESMOS_MATH", "DESMOS_VIEW"), ("desmos",),
                      {"DESMOS_MISSING": "urgent", "DESMOS_VARS": "urgent", "DESMOS_MATH": "urgent",
                       "DESMOS_VIEW": "moderate"}),
}
SEV_RANK = {"urgent": 0, "critical": 1, "moderate": 2, "minor": 3}
# Iteration status per finding type: these two do not make an iteration wrong.
SOFT = {"DISPLAY", "DUPLICATE", "MARKUP", "DESMOS_VIEW"}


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
            # QB's own long-description feature: alt=" " plus aria-describedby pointing
            # at an sr-only description. The house standard exempts it
            # (ACCESSIBILITY_MARKUP_STANDARDS.md); it counts as described when the
            # id it points at exists and holds text.
            d = re.search(r'aria-describedby="([^"]+)"', t, re.I)
            described = bool(d) and re.search(
                r'id="' + re.escape(d.group(1)) + r'"[^>]*>\s*[^<\s]', s) is not None
            if not a or not a.group(1).strip():
                if not described:
                    _bad.append("no alt text and no linked description")
            elif len(a.group(1)) > 125:
                _bad.append(f"alt {len(a.group(1))} chars (limit 125)")
        r["imgAlt"] = (("fail", f"{len(_bad)} of {len(_imgs)} <img>: " + "; ".join(_bad[:3]))
                       if _bad else
                       ("pass", f"{len(_imgs)} image(s), each with alt text under 125 characters "
                                f"or a linked description"))

    svgs = list(re.finditer(r'<svg\b([^>]*)>', s))
    if not svgs:
        for k in ("svgShape", "svgDangling", "svgDupeIds", "svgEntity",
                  "svgRegionStroke"):
            r[k] = ("na", "no SVG figures in this question")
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
        scan.update(_graph_alt(q))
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
                if scan_key in FAIL_ONLY and status != "fail":
                    continue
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


def _graph_alt(q):
    """A QB graph-builder graph placed in the question (@Graph[n]) needs alt text: the
    visual's own alt field, or the graph's <gridsummary> / <gridcaption>. Graphs that
    are stored but never placed are not shown to anyone and are skipped."""
    vis = [v for v in (q.get("visuals") or []) if isinstance(v, dict)]
    placed = set(re.findall(r"@Graph\[(\d+)\]", json.dumps(q)))
    vis = [v for v in vis if str(v.get("index")) in placed]
    if not vis:
        return {}

    def has_alt(v):
        x = v.get("xml") or ""
        inner = " ".join(re.findall(r"<grid(?:summary|caption)>(.*?)</grid(?:summary|caption)>", x, re.S))
        return bool((v.get("ariaLabel") or v.get("alt") or v.get("content") or "").strip()
                    or re.sub(r"<[^>]+>", "", inner).strip())
    missing = [str(v.get("index")) for v in vis if not has_alt(v)]
    if missing:
        return {"graphAlt": ("fail", f"{len(missing)} of {len(vis)} graph(s) placed in the question "
                                     f"have no alt text, summary or caption (graph {', '.join(missing)})")}
    return {"graphAlt": ("pass", f"{len(vis)} graph(s) carry alt text")}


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
        if parsed.get("name") and isinstance(parsed.get("steps"), list):
            qs = [parsed]
        else:
            qs = parsed.get("questions") or parsed.get("items") or list(parsed.values())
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
              f"checked {sorted(ran)}; solution sides read {cov.get('solution_sides_checked')}"
              + (f"; Desmos graph lines read {cov['desmos_lines_read']}" if cov.get("desmos_lines_read") else ""))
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
        if "desmos: not in this scrape" in ran:
            not_checked.append("the Desmos graph (this scrape has only its placeholder; "
                               "re-scrape with Collector v4.36 or later)")
        if not ran - {"tolerance: not in this scrape", "desmos: not in this scrape"}:
            not_checked.append("everything: the answers are read off a graph or are "
                               "text, so check them by reading")
        rv["iterCheckResult"] = {
            "overallVerdict": overall,
            "summary": (f"Calculator check over all {n_it} iterations: "
                        f"{len(findings)} finding(s). Solution lines read: "
                        f"{cov.get('solution_sides_checked')}."
                        + (f" Desmos graph lines read: {cov['desmos_lines_read']}." if cov.get("desmos_lines_read") else "")
                        + (" Not checked: " + "; ".join(not_checked) + "." if not_checked else "")),
            "iterResults": rows,
            "difficultySummary": prev.get("difficultySummary"),
            "mathPlausibilityIssues": [f"✓ {t} ran" for t in sorted(ran)
                                        if not t.startswith(("tolerance:", "desmos:"))],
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


def _open_in_browser(path, names):
    """Open the finished report the way a person would and confirm each question is
    listed. Returns None when no headless browser is available, else a list of problems."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None
    probs = []
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("dialog", lambda d: (errs.append(d.message), d.dismiss()))
            pg.goto("file://" + os.path.abspath(path))
            pg.wait_for_timeout(2000)
            text = pg.inner_text("body")
            b.close()
    except Exception:
        return None
    if "No questions found" in text:
        probs.append("any question (it shows 'No questions found')")
    for n in names:
        if n and n not in text:
            probs.append(f"the question {n}")
    probs += [f"an error on load: {e[:120]}" for e in errs]
    return probs


def verify(questions, reviews, out_path, calculator_ran):
    """Final self-check (added 2026-10-26). A report that opens empty, a question with no
    review, a lane with missing rows, or an iteration check that does not cover every
    iteration used to ship silently. Now the build says VERIFIED or NOT VERIFIED, and the
    reviewer quotes that line to the user."""
    problems = []
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if not questions:
        problems.append("no question in the file has a name and steps, so the report would open empty "
                        "(was the scrape changed or cut short?)")
    try:
        import calc_iter_check as cic
    except ImportError:
        cic = None
    iters_per_q = []
    for qi, q in enumerate(questions):
        rv = reviews.get(str(qi))
        name = q.get("name") or f"question {qi}"
        if not rv:
            problems.append(f"{name}: no review written for it")
            continue
        air = rv.get("aiResults") or {}
        for role, n in ROLE_ITEM_COUNTS.items():
            items = (air.get(role) or {}).get("items") or []
            if len(items) != n:
                problems.append(f"{name}: the {role} checklist has {len(items)} of {n} rows")
            pend = [it.get("idx") for it in items if it.get("status") in (None, "", "pending")]
            if pend:
                problems.append(f"{name}: the {role} checklist has rows not reviewed: {pend}")
        n_it = len(cic.build_iterations(q)) if cic else None
        iters_per_q.append(n_it)
        if calculator_ran:
            rows = (rv.get("iterCheckResult") or {}).get("iterResults") or []
            if n_it and len(rows) != n_it:
                problems.append(f"{name}: the iteration check covers {len(rows)} of {n_it} iterations")
    if not os.path.exists(out_path) or os.path.getsize(out_path) < 10000:
        problems.append("the report file was not written")
    else:
        opened = _open_in_browser(out_path, [q.get("name") or "" for q in questions])
        if opened is None:
            print("  (browser check skipped: no headless browser here; the data checks above still ran)")
        elif opened:
            problems.append("the report opens without " + "; ".join(opened))
    if problems:
        print("NOT VERIFIED:")
        for p in problems:
            print("  - " + p)
        sys.exit(1)
    if calculator_ran:
        its = ", ".join(str(n) for n in iters_per_q)
        print(f"VERIFIED: {len(questions)} question(s); every checklist complete; "
              f"math checked in all iterations ({its}).")
    else:
        print(f"VERIFIED (NO MATH CHECK): {len(questions)} question(s); every checklist complete; "
              f"the calculator did NOT run, so no iteration was math-checked. Tell the user.")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_template = os.path.normpath(os.path.join(here, "..", "assets", "template.html"))

    ap = argparse.ArgumentParser(description="Bake a QB review into the report app.")
    ap.add_argument("--questions", required=True, help="Scraped question JSON file.")
    ap.add_argument("--reviews", required=True, help="Reviews JSON file (from Claude).")
    ap.add_argument("--out", required=True, help="Output HTML report path.")
    ap.add_argument("--template", default=default_template, help="Report template HTML.")
    ap.add_argument("--no-calculator", action="store_true",
                    help="Skip the calculator check. ONLY when the user, told that the report then "
                         "has no math check across iterations, asks for it. Never on your own.")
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
    n_a11y = autofill_a11y(kept_questions(parsed_q), reviews)
    print(f"  [a11y] auto-filled {n_a11y} accessibility row(s)")
    # the lane counts toward the question verdict like every other lane
    _rank = {"pass": 0, "flag": 1, "fail": 2}
    for rv in reviews.values():
        lane = (rv.get("aiResults") or {}).get("a11y_all") or {}
        if lane.get("verdict") in _rank:
            rv["verdict"] = max(rv.get("verdict") or "pass", lane["verdict"], key=_rank.get)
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

    n_q = len(kept_questions(parsed_q))
    print(f"OK  ->  {args.out}")
    print(f"      questions embedded: {n_q}, reviews for {len(reviews)} question(s), "
          f"{len(out_html):,} bytes")
    verify(kept_questions(parsed_q), reviews, args.out, not args.no_calculator)


if __name__ == "__main__":
    main()
