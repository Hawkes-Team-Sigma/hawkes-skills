#!/usr/bin/env python3
"""check_rubric.py -- the rules validate_format_b.py does NOT check.

Every rule below is documented in the authoring skills or review_rubric.md and
has no enforcement, so it can only be caught by reading -- which is exactly how
the EE redirect (296 bank EEs) and the bare-integer rule got missed. Each check
reports PASS / FAIL / CANNOT-CHECK with the offending text, so completeness
comes from coverage rather than from anyone's recall.

CANNOT-CHECK is a first-class result: a rule that needs the QB platform or the
student view is named and left open, never silently passed.
"""
import json, re, sys, html, collections

REDIRECT = "You may want to check your work and try again."
SEP = "<br />\n<br />\n"
STEM_FIELDS = ("questionStatement", "questionHeader", "questionTemplate", "directions")
TUTOR_FIELDS = ("hint", "solution", "explainError")


def strip(t, keep_refs=False):
    t = re.sub(r'<style>.*?</style>', ' ', t or '', flags=re.S)
    t = re.sub(r'<math\b.*?</math>', ' ', t, flags=re.S | re.I)
    if not keep_refs:
        t = re.sub(r'@Expression\[\d+\]|@Variable\.\w+\[\w+\]', ' \u2022 ', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()


class R:
    def __init__(self):
        self.rows = []

    def add(self, rule, status, note=""):
        self.rows.append((rule, status, note))

    def verdict(self, rule, bad, cannot=False, note=""):
        if cannot:
            self.add(rule, "CANNOT-CHECK", note)
        elif bad:
            self.add(rule, "FAIL", " | ".join(bad[:6]) + (f"  (+{len(bad)-6} more)" if len(bad) > 6 else ""))
        else:
            self.add(rule, "PASS", note)


def fields(d):
    """(label, text, is_student_visible) for every authored field + variable cell."""
    for k in STEM_FIELDS:
        if isinstance(d.get(k), str):
            yield k, d[k], True
    for si, s in enumerate(d.get("steps", []) or []):
        for k in STEM_FIELDS:
            if isinstance(s.get(k), str):
                yield f"steps[{si}].{k}", s[k], True
        for k in TUTOR_FIELDS:
            if isinstance(s.get(k), str):
                yield f"steps[{si}].{k}", s[k], False
        for ai, a in enumerate(s.get("answers", []) or []):
            for k, vis in (("text", True), ("_template", True), ("explainError", False)):
                if isinstance(a.get(k), str):
                    yield f"steps[{si}].answers[{ai}].{k}", a[k], vis
    for v in d.get("variables", []) or []:
        for ri, row in enumerate((v or {}).get("set", []) or [], 1):
            for ci, cell in enumerate(row or []):
                if isinstance(cell, str):
                    yield f"var row{ri} col{_sheet_col(ci)}", cell, True


def _sheet_col(i):
    """0 -> A, 25 -> Z, 26 -> AA: the column name QB shows (chr(65+i) ran past Z)."""
    s, i = "", i + 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def check(path):
    d = json.load(open(path, encoding="utf-8"))
    r = R()
    blob = json.dumps(d, ensure_ascii=False)
    steps = d.get("steps", []) or []

    # -- EE house form (review_rubric 4 + 3b) -------------------------------
    bad1, bad2 = [], []
    for lbl, t, _ in fields(d):
        if REDIRECT not in t:
            continue
        if not (lbl.endswith(".explainError") and ".answers[" in lbl) and not lbl.startswith("var "):
            continue                                   # GEE: rubric 4 excludes it
        i = t.rfind(REDIRECT)
        if i == 0:
            continue                                   # EE is only the redirect
        # Either divider form: SEP "<br />\n<br />\n", or the approved SEP_PARA
        # paragraph break "<br /><br />" with no newlines (spacing_rules.py
        # SEP_PARA). The newline-only pattern failed every EE in Chapter 8 and
        # lesson 6.4 that uses the approved closer (2026-10-30).
        if not re.search(r'<br\s*/?>\s*<br\s*/?>\s*$', t[:i]):
            bad1.append(f"{lbl}: redirect not preceded by the divider")
        # A numerical EE now also guides to the method: a centred formula plus
        # what its symbols stand for (Elite, rule going forward, 2026-11-05).
        # The one-sentence limit applies to the why-incorrect part only.
        guide = re.search(r'<br\s*/?>\s*&nbsp;\s*<div[^>]*text-align\s*:\s*center', t[:i], re.I)
        if guide:
            pre = strip(t[:guide.start()])
            if pre.count('.') > 2:
                bad2.append(f"{lbl}: {pre.count('.')} sentences before the formula")
            continue
        body = strip(t[:i])
        if body.count('.') > 1:
            bad2.append(f"{lbl}: {body.count('.')} sentences")
        elif len(body) > 120:
            bad2.append(f"{lbl}: {len(body)} chars")
    r.verdict("ee-redirect-divider", bad1)
    r.verdict("ee-one-sentence-120", bad2)

    # -- every number goes through the Expression Builder (11a) -------------
    ORD = re.compile(r'\d+\s*(?:st|nd|rd|th)\b', re.I)
    bad = []
    for lbl, t, vis in fields(d):
        # NOT gated on `vis`. That flag means "prints and exports" (CSS_POLICY 3);
        # 11a's scope is everything the STUDENT READS, which includes the tutor:
        # "stem, questionHeader, hint, solution, GEE, per-distractor EE, answer
        # text, or a variable column". Gating on vis skipped every tutor field --
        # i.e. most of the maths in the question -- and reported CQ5 clean while
        # its Solution typed P(F | E) as text.
        if lbl.endswith("._template"):
            continue
        # A VALUE column is meant to hold a bare number -- "Variable columns hold
        # bare numbers only; add %, =, ( ) in the expression value." The Builder
        # then references it as \variable[VAR][COL]. Only numbers baked into
        # PROSE are the defect (a whole-cell number is not).
        # The house writes a thousands separator as {,} so that LaTeX sets it
        # without a spurious thin space -- "10{,}000", "7{,}307{,}872{,}110".
        # The braces used to defeat both tests below: the whole-cell exemption
        # did not match, and the prose scan then split the cell into "10" and
        # "000" and reported two bare numerals. 708 phantom findings across six
        # files, which is how a real one gets lost. Normalise first, and allow
        # a number to carry several groups. 2026-09-18.
        cell = (t or '').replace('{,}', ',')
        if lbl.startswith("var ") and re.fullmatch(
                r'\s*-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?\s*', cell):
            continue
        txt = re.sub(r'<small>.*?</small>', ' ', cell, flags=re.S | re.I)   # source citations exempt
        txt = strip(txt)
        txt = ORD.sub(' ', txt)
        txt = re.sub(r'\b[A-Z][A-Za-z]*[-\u2011]\d+\b', ' ', txt)             # TI-84 style proper nouns
        for m in re.finditer(r'(?<![\w.\u2022])\d+(?:[.,]\d+)?(?![\w.])', txt):
            bad.append(f"{lbl}: bare {m.group(0)!r} in \u2026{txt[max(0,m.start()-38):m.end()+22].strip()}\u2026")
        for m in re.finditer(r'P\s*\(|(?<![a-zA-Z])[=\u2264\u2265\u00b1\u00d7\u00f7\u221a\u2211](?![a-zA-Z])', txt):
            bad.append(f"{lbl}: math {m.group(0)!r} in prose \u2026{txt[max(0,m.start()-38):m.end()+22].strip()}\u2026")
    r.verdict("expression-builder-prose", bad)

    # -- tutor header connector (TUTOR_HEADER_STANDARD rule 1) --------------
    bad = []
    for lbl, t, vis in fields(d):
        if vis or not any(lbl.endswith(k) for k in TUTOR_FIELDS):
            continue
        head = strip(t.split(SEP, 1)[0])
        if not head.startswith("You were asked to"):
            continue
        if "for the following" not in head:
            alt = re.search(r'\b(based on|given) the following\b', head)
            bad.append(f"{lbl}: {alt.group(0)!r}" if alt else f"{lbl}: no 'for the following'")
    r.verdict("header-connector", bad)

    # -- spacing around a panel div (11c-ii; DIV_CLOSE_EXTRA is dead code) ---
    bad = []
    for lbl, t, _ in fields(d):
        for pat, msg in ((r'</div>\s*<br\s*/?>\s*<br\s*/?>', "</div> followed by two <br />"),
                         (r'</p>\s*<br\s*/?>\s*<br\s*/?>', "</p> followed by two <br />"),
                         (r'<br\s*/?>\s*<br\s*/?>\s*<div\b', "two <br /> before a <div>")):
            for _m in re.finditer(pat, t or '', re.I):
                bad.append(f"{lbl}: {msg}")
    r.verdict("div-spacing-close", bad)

    # -- Solution ends with the answer, stated plainly (SME 2026-08-05) -----
    bad = []
    for si, s in enumerate(steps):
        tail = strip(s.get("solution") or "")
        if not tail:
            continue
        if not re.search(r'Therefore,\s+the\s+answer\s+is\b', tail):
            m = re.search(r'(Therefore[^.]{0,60}|[^.]{0,40})$', tail)
            bad.append(f"steps[{si}].solution ends {m.group(0).strip()[:70]!r}")
    r.verdict("solution-ends-answer", bad)

    # -- Solution/Hint voice ------------------------------------------------
    bad = []
    for si, s in enumerate(steps):
        for k in ("solution", "hint"):
            body = strip((s.get(k) or "").split(SEP, 1)[-1])
            for m in re.finditer(r'[^.]*\byou\b[^.]*\.', body, re.I):
                bad.append(f"steps[{si}].{k}: {m.group(0).strip()[:90]!r}")
    r.verdict("tutor-voice-we", bad)

    # -- GEE shape by answerType -------------------------------------------
    # A select-all (Checkbox) step -- an MC step with more than one correct
    # answer -- REQUIRES Elite's opener "It appears you made a mistake in one or
    # more of the following areas:" (SKILL.md, "Exception -- a select-all
    # step"; EE_GEE_SBS_RULES.md, "Select-all step"; review_rubric.md). The ban
    # on "It appears you" is for per-answer EEs and free-response GEEs, so on a
    # select-all step that one opener is lifted out before the banned-phrase
    # test, and nothing else is (8.1.CQ3, 8.3.CQ1, 8.4.CQ1, 8.5.CQ2, 2026-10-30).
    SELECT_ALL_OPENER = "It appears you made a mistake in one or more of the following areas:"
    bad = []
    for si, s in enumerate(steps):
        gee = s.get("explainError") or ""
        if not gee:
            continue
        body = gee.split(SEP, 1)[-1]
        fr = (s.get("answerType") or d.get("answerType") or "").lower().startswith("free")
        n_correct = sum(1 for a in (s.get("answers") or []) if isinstance(a, dict)
                        and (a.get("isCorrect") or (a.get("credit") or 0) >= 100))
        select_all = not fr and n_correct > 1
        if fr:
            # Two accepted shapes (Elite, 2026-11-05): the mistake list, or, for a
            # simple formula step, the definition with its formula on a centred line.
            definition_form = ("text-align:center" in body.replace(" ", "")
                               and "<ol" not in body.lower())
            if not definition_form:
                if "You may have made a mistake in one of the following" not in strip(body):
                    bad.append(f"steps[{si}] FR GEE: wrong opener")
                if "<ol" not in body.lower():
                    bad.append(f"steps[{si}] FR GEE: no <ol> of -ing phrases (or a centred formula)")
        if REDIRECT not in strip(body):
            bad.append(f"steps[{si}] GEE: no closing redirect")
        plain = strip(body)
        if select_all:
            plain = plain.replace(SELECT_ALL_OPENER, " ", 1)
        for banned in ("The answer you submitted is incorrect", "It appears you"):
            if banned in plain:
                bad.append(f"steps[{si}] GEE: banned phrasing {banned!r}")
    r.verdict("gee-shape", bad)

    # -- CSS guardrails G1-G8 ----------------------------------------------
    bad = []
    BANNED = ("card", "btn", "badge", "collapse", "fade", "show", "active",
              "hidden", "d-none", "qbcoll")
    for lbl, t, vis in fields(d):
        for css in re.findall(r'<style>(.*?)</style>', t or '', re.S):
            if vis:
                bad.append(f"{lbl}: <style> in a student-visible field (hard rule)")
            for cls in set(re.findall(r'\.([A-Za-z_][\w-]*)', css)):
                if cls == "sr-only":
                    continue
                if not cls.startswith("qbx-"):
                    bad.append(f"{lbl}: class .{cls} not qbx- prefixed (G2)")
                elif any(cls[4:].startswith(b) or cls[4:] == b for b in BANNED):
                    bad.append(f"{lbl}: class .{cls} reuses a platform name (G2)")
            for sel in re.findall(r'(?:^|\})\s*([^{}@]+)\{', css):
                for part in sel.split(','):
                    part = part.strip()
                    if part and not part.startswith('.') and not part.startswith('@'):
                        bad.append(f"{lbl}: bare selector {part[:40]!r} (G3)")
            if "!important" in css:
                bad.append(f"{lbl}: {css.count('!important')} x !important (G7)")
            if "@import" in css or re.search(r'url\((?!data:)', css):
                bad.append(f"{lbl}: @import / external url() (G6)")
            if "position:fixed" in css.replace(" ", ""):
                bad.append(f"{lbl}: position:fixed (G5)")
            for cont in re.findall(r'\.(qbx-[\w-]+)\{([^}]*)\}', css):
                pass
            # position:absolute needs a positioned ancestor or it escapes (G5)
            if "position:absolute" in css.replace(" ", ""):
                containers = re.findall(r'\.(qbx-[\w-]+)\s*\{([^}]*)\}', css)
                rooted = any("position:relative" in body.replace(" ", "")
                             for name, body in containers)
                if not rooted:
                    bad.append(f"{lbl}: position:absolute with no positioned container (G5)")
    r.verdict("css-guardrails", bad)

    # -- DOM ids unique across the whole question --------------------------
    ids = collections.Counter()
    for lbl, t, _ in fields(d):
        for i in re.findall(r'\bid="([^"]+)"', t or ''):
            ids[i] += 1
    r.verdict("dom-id-unique", [f"{i} used {n}x" for i, n in ids.items() if n > 1])

    # -- references resolve, nothing orphaned ------------------------------
    bad = []
    defined = {e.get("index") for e in d.get("expressions", []) or []}
    used = {int(x) for x in re.findall(r'@Expression\[(\d+)\]', blob)}
    bad += [f"@Expression[{i}] referenced, not defined" for i in sorted(used - defined)]
    bad += [f"expressions[{i}] defined, never referenced" for i in sorted(defined - used)]
    # Column names are spreadsheet names: A..Z, then AA, AB, ... A question with
    # more than 26 columns used to be given names past 'Z' in the ASCII table --
    # '[', '\\', ']' -- and the single-letter reference pattern could not see a
    # real AA either, so every such question reported a page of phantom columns
    # and hid any genuine one. 15 files across the bank; found on 7.3.TB12, which
    # carries 67 (2026-09-18).
    def _colname(i):
        s = ""
        i += 1
        while i:
            i, r = divmod(i - 1, 26)
            s = chr(65 + r) + s
        return s
    for v in d.get("variables", []) or []:
        n = len((v.get("set") or [[]])[0])
        cols = {_colname(i) for i in range(n)}
        ref = set(re.findall(r'@Variable\.\w+\[([A-Z]+)\]', blob)) | set(re.findall(r'\\variable\[\w+\]\[([A-Z]+)\]', blob))
        bad += [f"variable column {c} defined, never referenced" for c in sorted(cols - ref)]
        bad += [f"variable column {c} referenced, does not exist" for c in sorted(ref - cols)]
    r.verdict("refs-resolve", bad)

    # -- an expression's LaTeX and its MathML must say the same thing ------
    bad = []
    for e in d.get("expressions", []) or []:
        v, m = e.get("value", ""), e.get("mathml", "")
        vref = set(re.findall(r'\\variable\[\w+\]\[([A-Z])\]', v))
        mref = set(re.findall(r'@Variable\.\w+\[([A-Z])\]', m))
        if mref and not vref:
            bad.append(f"expressions[{e.get('index')}]: mathml carries {sorted(mref)} "
                       f"but value has no reference ({v[:46]!r})")
        elif vref != mref and (vref or mref):
            bad.append(f"expressions[{e.get('index')}]: value {sorted(vref)} vs mathml {sorted(mref)}")
    r.verdict("latex-mathml-agree", bad)

    # -- ShowPreviousStepAnswer where a part reuses an earlier answer -------
    bad = []
    for si, s in enumerate(steps):
        if si == 0:
            continue
        txt = strip((s.get("questionStatement") or "") + " " + (s.get("solution") or ""))
        # "From Part 1, ..." also reuses an earlier answer (BEG4 Ch5 walk 5.2-T2, Hala 2026-12-05)
        if re.search(r'\b(you found|the probability you found|your answer|found (?:in|above)|from parts? \d)\b', txt, re.I):
            if str((s.get("metadata") or {}).get("ShowPreviousStepAnswer", "")).lower() != "true":
                bad.append(f"steps[{si}] reuses step {si-1}'s answer, ShowPreviousStepAnswer not true")
    r.verdict("show-prev-step", bad)

    # -- em-dash closed, no fake lists -------------------------------------
    bad = []
    for lbl, t, _ in fields(d):
        for m in re.finditer(r'(?:\s|&nbsp;)(?:&mdash;|&#8212;|\u2014)|(?:&mdash;|&#8212;|\u2014)(?:\s|&nbsp;)', t or ''):
            bad.append(f"{lbl}: em-dash with adjacent whitespace")
        if len(re.findall(r'&bull;|&#8226;|\u2022', t or '')) >= 2:
            bad.append(f"{lbl}: bullet characters used as list markers")
    r.verdict("emdash-and-lists", bad)

    # -- every answer box carries the same prefix --------------------------
    # House pattern, 53 steps bank-wide. The 9 exceptions are all lesson 4.3,
    # where only the 100%% answer got one, so a student who submits a distractor
    # sees a bare box where the correct answer shows "P(E and F) =".
    bad = []
    for si, s in enumerate(steps):
        ans = [a for a in (s.get("answers") or []) if isinstance(a, dict)]
        if len(ans) < 2 or not any(a.get("value") is not None for a in ans):
            continue
        pre = [(a.get("prefix") or "").strip() for a in ans]
        if pre[0] and any(p != pre[0] for p in pre[1:]):
            miss = [i for i, x in enumerate(pre) if x != pre[0]]
            bad.append(f"steps[{si}]: answers {miss} lack the prefix {pre[0]!r} "
                       f"that answer 0 carries")
    r.verdict("answer-prefix-parity", bad)

    # -- things no file can answer -----------------------------------------
    r.verdict("sr-only-hidden-in-portal", [], cannot=True,
              note=".sr-only must render hidden in the student preview")
    r.verdict("css-two-place-test", [], cannot=True,
              note="tutor widget: student view + styles disabled (CSS_POLICY 5)")
    r.verdict("answer-order-lock", [], cannot=True,
              note="AllAnswersAreLocked / OrderLocked live in the QB editor")
    r.verdict("nvda-read-through", [], cannot=True,
              note="one iteration read end to end with a screen reader")
    return r


if __name__ == "__main__":
    for path in sys.argv[1:]:
        r = check(path)
        name = path.rsplit("/", 1)[-1]
        print("=" * 78)
        print(name)
        print("=" * 78)
        for rule, status, note in r.rows:
            mark = {"PASS": "  ok  ", "FAIL": " FAIL ", "CANNOT-CHECK": " ---- "}[status]
            print(f"[{mark}] {rule:26s} {note[:150]}")
        f = sum(1 for _, s, _ in r.rows if s == "FAIL")
        c = sum(1 for _, s, _ in r.rows if s == "CANNOT-CHECK")
        print(f"\n{f} failing, {c} need the platform, "
              f"{len(r.rows)-f-c} passing, {len(r.rows)} rules checked\n")
