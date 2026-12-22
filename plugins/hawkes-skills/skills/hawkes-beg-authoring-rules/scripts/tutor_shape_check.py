#!/usr/bin/env python3
"""TUTOR_HEADER_STANDARD §1a — the Header SHAPE, checked.  (2026-08-27)

WHY THIS EXISTS
    §1a has been the rule since 2026-08-19:

        You were asked to <paraphrase of the QUESTION only>.<br /><br />
        <the SETUP, copied as is>     <- multi-step: questionHeader, verbatim
        <br />\\n<br />\\n             <- the one divider
        <body>

    Nothing enforced the "copied as is" half. `check_header_field()` in
    validate_format_b.py tests INFORMATIONAL COMPLETENESS -- it collects the
    @Expression / @Variable references from the statement and asserts they all
    appear somewhere in the Header -- and says so in its own comment: "the test
    is informational completeness, not a verbatim copy". It is also a WARNING.

    So a setup broken into two paragraphs keeps every reference and passes
    silently. BEG 4e 6.3.TB5 shipped that way in all NINE of its tutor fields
    and it took Elite reading it by eye to find:

        ...standard deviation of @Expression[1] calories.<br /><br />Assume
        that calorie intakes follow a normal distribution.
                                       vs. questionHeader, which is one sentence
        ...standard deviation of @Expression[1] calories. Assume that calorie
        intakes follow a normal distribution.

    That is the whole point of the rule: on the tutor screen the student can no
    longer see the question, so the setup is REPRODUCED, not re-typed.

THE COMPARISON MUST KEEP THE PARAGRAPH STRUCTURE
    The first version of this check normalised `<br />` to a space -- and would
    have reported 6.3.TB5 as clean, because "calories.<br /><br />Assume" and
    "calories. Assume" collapse to the same string. A check that cannot see the
    defect that motivated it is worse than no check (§8b). `_norm()` therefore
    keeps break runs as tokens.

WHAT IS STRIPPED BEFORE COMPARING, AND WHY
    `questionHeader` legitimately carries apparatus a tutor is REQUIRED to drop:
    the Copy Data button (§4), the `Source:` line (§8), and the rounding
    instruction (§1 rule 6). Comparing without stripping those reported 717
    violations where the true number is 470 -- 247 of them questions obeying
    three other rules correctly. That is the same trap `check_header_field`
    already records hitting on 6.3.TB5 and 6.4.RD1/RD2.

RULE IDS
    tutor-shape-no-break    the opener is not followed by <br /><br />
    tutor-shape-reworded    the setup is neither questionHeader nor a sub/superset
    tutor-shape-extra       the setup carries questionHeader PLUS something more
                            (usually the step's ask -- §1a: the ask appears ONCE)
    tutor-shape-truncated   the setup is a truncation -- information is lost

    All WARN. 71 BEG4 files break §1a today; an ERROR would fail the gate on
    every one of them and the gate would be switched off by lunchtime. Promote
    once the back catalogue is clean -- that is what ratchet.py is for.
"""
from __future__ import annotations

import re

__all__ = ["check_tutor_shape", "setup_of", "normalise"]

DIVIDER = re.compile(r"<br\s*/?>\s*\n\s*<br\s*/?>")
# SEP_PARA: two breaks with NO newline between them. The newline form is the
# divider and is handled above -- see §5, the distinction 726 fields were once
# rewritten across.
SEP_PARA = re.compile(r"<br\s*/?>\s*<br\s*/?>")
TUTOR_FIELDS = ("hint", "solution", "explainError")


def _strip_apparatus(t):
    """Remove what the stem carries and a tutor field must NOT repeat."""
    t = t or ""
    t = re.sub(r"(?is)<div[^>]*text-align\s*:\s*right[^>]*>.*?</div>", "", t)
    t = re.sub(r"(?is)<button.*?</button>", "", t)
    t = re.sub(r"(?is)<small>.*?</small>", "", t)
    t = re.sub(r"(?is)<em>\s*Source\s*:.*?</em>", "", t)
    t = re.sub(r"(?is)Round(?:ed)?\s+your\s+answer.*?(?:\.|$)", " ", t)
    # the tutor copy of a data-table keeps data-clipboard-source; the stem's
    # copy may carry extra clipboard wiring. Neither is content.
    t = re.sub(r'\sdata-clipboard-\w+="[^"]*"', "", t)
    # NOT stripped: a real-data question's data-set LINK LIST. It was, for one
    # afternoon on 2026-09-23, on a reading of Elite's "the source only needs to
    # be in the question statement" -- and that reading was wrong. The links are
    # the DATA FILE, not a citation, and the tutor screen hides the question, so
    # a student in the hint or the solution has no other way back to the file.
    # They belong in the tutors and the comparison must see them on both sides.
    return t


# A spoken twin is PRESENTATION, not content. 6.4.RD3 writes "U.S." in the
# tutor with an sr-only twin and plainly in the statement; comparing them raw
# reports a rewording, and the only ways to "fix" it are to delete an
# accessibility affordance or to hand-edit the stem. Neither is this check's
# business, so both sides are reduced to their visible text first.
TWIN = re.compile(r'<span aria-hidden="true">(.*?)</span>\s*'
                  r'<span class="sr-only"[^>]*>.*?</span>', re.S)
SR_ONLY = re.compile(r'<span class="sr-only"[^>]*>.*?</span>', re.S)

# A tutor Header that adds the FIGURE is obeying §1, not breaking §1a: "the
# Header must carry the graph/table". 6.1.RD2's statement has no figure block
# and its tutor header adds one, which the raw comparison reported as a
# rewording. Compared again with the centred figure blocks removed from both
# sides, so the check stays about the PROSE.
FIGURE_BLOCK = re.compile(
    r'(?is)(?:\|)?\s*<(?:p|div)[^>]*text-(?:align|center)[^>]*>.*?</(?:p|div)>'
    r'|(?:\|)?\s*<svg.*?</svg>'
    r'|(?:\|)?\s*@Graph\[\d+\]')


def _prose_only(t, figure_refs=()):
    for ref in figure_refs:
        t = t.replace(ref, "")
    return re.sub(r"\s+", " ", FIGURE_BLOCK.sub("", t)).strip().strip("|").strip()


def _letter(i):
    """0 -> 'A', 25 -> 'Z', 26 -> 'AA'. Past 26 columns the names go Excel-style;
    chr(65+i) would produce '[', '\\', ']', which look plausible in a diff."""
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def figure_refs(data):
    """`@Variable.X[Y]` tokens whose column holds an SVG or a data table.

    Lesson 6.1 bakes its curves into a variable column and the tutor header
    references the bare token -- so the figure does not look like a figure to a
    text comparison, and six files (6.1.CQ3-CQ8) were reported as reworded for
    carrying the graph §1 REQUIRES them to carry. The stems have no figure
    block, so the difference is real; it is just not a defect.
    """
    out = set()
    for v in data.get("variables") or []:
        if not isinstance(v, dict) or not v.get("name"):
            continue
        rows = v.get("set") or []
        if not rows:
            continue
        ncols = max(len(r) for r in rows)
        for ci in range(ncols):
            cells = [str(r[ci]) for r in rows if ci < len(r)]
            if cells and all("<svg" in c or "<table" in c for c in cells):
                out.add(f"@Variable.{v['name']}[{_letter(ci)}]")
    return out


# A typographic entity and its literal character are the SAME character, and QB
# does not round-trip them consistently -- it preserves &rsquo;/&mdash;/&nbsp; as
# entities while decoding mathematical ones. 6.3.CQ5 has &rsquo; in the stem and
# ’ in the tutor, which is an encoding difference, not a rewording. Only
# typographic entities are folded; &lt;/&gt;/&amp; are left alone so nothing
# here can turn text into markup.
ENTITIES = {
    "&rsquo;": "’", "&lsquo;": "‘",
    "&rdquo;": "”", "&ldquo;": "“",
    "&mdash;": "—", "&ndash;": "–",
    "&hellip;": "…", "&nbsp;": " ", "&#39;": "'",
}


def _fold_entities(t):
    for ent, ch in ENTITIES.items():
        t = t.replace(ent, ch)
    return t


def normalise(t):
    """Whitespace-insensitive, STRUCTURE-sensitive form for comparison.

    Break runs survive as `|` tokens, so a setup split into two paragraphs does
    NOT compare equal to a one-paragraph questionHeader. Trailing breaks and
    the GEE's `<br />&nbsp;` tail are dropped -- they are spacing, not content.
    Spoken twins are reduced to their visible half (see TWIN above).
    """
    t = _strip_apparatus(t)
    t = TWIN.sub(r"\1", t)
    t = SR_ONLY.sub("", t)
    # An anchor is MARKUP AROUND EXISTING TEXT, not text. §4 puts the technology
    # link in the Hint and the same sentence unlinked in the Solution, so the
    # tutor legitimately wraps a word the stem leaves bare -- 6.2.CQ9's hint
    # inserts only `<a href=…>` and `</a>`, no new words. Comparing the tags
    # reported a rewording and blocked the repair of a real split.
    t = re.sub(r"(?is)</?a\b[^>]*>", "", t)
    t = _fold_entities(t)
    # collapse each run of <br /> (and the whitespace around it) to one token
    t = re.sub(r"(?:\s*<br\s*/?>\s*)+", "|", t)
    t = re.sub(r"[ \t\r\n]+", " ", t)
    return t.strip().strip("|").strip()


def source_setup(data):
    """The text a tutor Header's setup must reproduce, or None if not derivable.

    multi-step  -> questionHeader (§1a).
    single-step -> steps[0].questionStatement MINUS its asking sentence. §1a
        calls that "minus its final asking sentence", which sounds like a
        judgement call and usually is not: the statement itself separates the
        setup from the ask with a DIVIDER, so the part before the first divider
        is the setup, verbatim and unambiguous.

        Single-step questions were skipped entirely in the first version of this
        check, on the grounds that no regex should guess where the ask begins.
        That was too cautious and it cost real coverage — 6.4.CQ4 and CQ5 both
        split their setup across two paragraphs and both reported clean, and it
        took a human reading the GEE on screen to notice. When the statement
        carries no divider the boundary genuinely is a judgement call, and those
        are still skipped.
    """
    steps = data.get("steps") or []
    if len(steps) >= 2:
        # The source block never goes in a tutor (§8). Drop it whole BEFORE any
        # paragraph split: several sources are separate paragraphs inside one
        # <small> (TH9 1.3, 2026-12-03), and splitting first left one of them
        # behind as a "setup paragraph" the tutor had rightly omitted.
        qh = re.sub(r"(?is)(?:<br\s*/?>\s*)*<small>.*?</small>", "", data.get("questionHeader") or "")
        return qh if normalise(qh) else None
    if not steps:
        return None
    stmt = str(steps[0].get("questionStatement") or "")
    # The source block never goes in a tutor (§8), on a single-step question as
    # on a multi-step one: drop it before the ask is split off, or the "minus
    # its last paragraph" reading drops the source and keeps the ask, and a
    # correct header reads as truncated (BEG 4e 1.4.RD1, 2026-12-21).
    stmt = re.sub(r"(?is)(?:<br\s*/?>\s*)*<small>.*?</small>", "", stmt)
    # The setup/ask boundary is marked EITHER by the divider or by a plain
    # paragraph break. Requiring the divider skipped 6.5.CQ3/CQ5/CQ6/CQ7
    # ENTIRELY -- they use `<br /><br />` -- so the lesson was reported clean
    # while their GEE headers were split. A file the check silently declines to
    # look at is indistinguishable from a file that passed, which is why this
    # was found by a human reading the screen and not by the tool.
    if DIVIDER.search(stmt):
        setup = DIVIDER.split(stmt, 1)[0]
    elif SEP_PARA.search(stmt):
        setup = stmt                     # source_variants() offers it with and
                                         # without its last paragraph (the ask)
    else:
        return None                      # no marked boundary -> leave to review
    norm = normalise(setup)
    # A setup that is nothing but a variable reference carries no comparable
    # text -- the scenario lives in the variable column and is injected per
    # iteration. 6.5.CQ1a's whole setup is "@Variable.BEG4e[C]"; comparing that
    # against the tutor's expanded prose reports a rewording that is not one.
    if not norm or re.fullmatch(r"(?:@Variable\.\w+\[\w+\]|\||\s)+", norm):
        return None
    return setup


def source_variants(data):
    """The acceptable setups, most complete first.

    On a single-step question the ask does not always sit after the divider --
    6.4.RD3 puts "What is the error in this solution?" in its own PARAGRAPH
    before it, so "everything before the first divider" over-reaches by one
    paragraph and the tutor is right to omit it. §1a's "minus its final asking
    sentence" is exactly this case.

    Rather than guess where the ask starts, offer both readings: the setup as
    taken, and the setup minus its last paragraph. A tutor matching EITHER is
    correct. That keeps the paragraph-split defect visible -- a split matches
    neither -- without inventing an ask detector.
    """
    src = source_setup(data)
    if src is None:
        return []
    out = [src]
    parts = SEP_PARA.split(src)
    if len(parts) > 1:
        trimmed = SEP_PARA.split(src)[:-1]
        joined = "<br /><br />".join(trimmed)
        if normalise(joined):
            out.append(joined)
    # The ask straight after a list: list-break-spacing puts ONE <br /> between
    # them, so the ask shares the list's paragraph (BEG4 1.3.RD2, 2026-12-22).
    m = re.search(r"(.*</[uo]l>)\s*<br\s*/?>\s*([^<>]*\?)\s*$", src, re.S | re.I)
    if m and normalise(m.group(1)):
        out.append(m.group(1))
    return out


def setup_of(field_text):
    """(opener, setup) from a tutor field, or (opener, None) if §1a's break is absent."""
    head = DIVIDER.split(field_text, 1)[0]
    parts = SEP_PARA.split(head, 1)
    if len(parts) < 2:
        return head, None
    return parts[0], parts[1]


_COPY_BTN = re.compile(
    r'<div[^>]*>\s*<button[^>]*>\s*Copy\s*Data\s*</button>\s*</div>(?:\s*<br\s*/?>)?',
    re.I | re.S)
_CLIP_ATTR = re.compile(r'\s*data-clipboard-(?:source|target|transpose)="[^"]*"', re.I)


def copy_data_twins(data):
    """ref -> set of refs holding the SAME content minus the Copy Data button.

    Ported from validate_format_b.copy_data_twins (2026-09-08) for the same
    reason. §7 says the tutor repeats the <table> but NOT the Copy Data button,
    so a question whose table is baked into a variable column authors TWO
    columns: the stem points at the one with the button, the tutor at its
    button-free twin. This check compares the setups as literal strings, so
    obeying §7 made it report the tutor as REWORDED -- three warnings on
    3.3.TB6, whose header carries @Variable.var[I] exactly where the statement
    carries @Variable.var[H].

    Deliberately narrow: two columns are twins only when EVERY row matches once
    the button markup and the clipboard attributes are removed, so a column
    that differs in any cell is still reported.
    """
    def norm(cell):
        if not isinstance(cell, str):
            return None
        return re.sub(r"\s+", " ", _CLIP_ATTR.sub("", _COPY_BTN.sub("", cell))).strip()

    twins = {}
    for v in data.get("variables", []) or []:
        if not isinstance(v, dict):
            continue
        name = v.get("name")
        rows = [r for r in (v.get("set") or []) if isinstance(r, list)]
        if not rows:
            continue
        width = max(len(r) for r in rows)
        cols = {}
        for ci in range(width):
            sig = tuple(norm(r[ci]) if ci < len(r) else None for r in rows)
            if not any(x for x in sig):
                continue
            cols.setdefault(sig, []).append(ci)
        for sig, idxs in cols.items():
            if len(idxs) < 2:
                continue
            refs = {"@Variable.%s[%s]" % (name, _letter(ci)) for ci in idxs}
            for r in refs:
                twins.setdefault(r, set()).update(refs - {r})
    return twins


def _twin_canoniser(data):
    """Rewrite every Copy-Data-twinned ref to one representative of its group,
    so the stem's with-button column and the tutor's button-free twin compare
    equal (2026-09-08, 3.3.TB6)."""
    twins = copy_data_twins(data)
    if not twins:
        return lambda t: t
    canon = {}
    for ref, others in twins.items():
        canon[ref] = sorted({ref} | others)[0]
    pat = re.compile("|".join(re.escape(k) for k in
                              sorted(canon, key=len, reverse=True)))
    return lambda t: pat.sub(lambda m: canon[m.group(0)], t) if t else t


def check_tutor_shape(data, errors, warnings):
    steps = data.get("steps") or []
    _canon = _twin_canoniser(data)
    figs = {_canon(f) for f in figure_refs(data)}
    variants = [normalise(_canon(v)) for v in source_variants(data)]
    variants = [v for v in variants if v]
    if not variants:
        return
    qh = variants[0]

    for si, step in enumerate(steps):
        if not isinstance(step, dict):
            continue
        for f in TUTOR_FIELDS:
            v = step.get(f)
            if not isinstance(v, str) or not v.strip():
                continue
            if not DIVIDER.search(v):
                continue          # check_header_field owns the missing divider
            label = f"steps[{si}].{f}"
            opener, setup_raw = setup_of(v)
            if setup_raw is None:
                warnings.append(
                    f"{label}: the opener is not followed by '<br /><br />' — "
                    f"§1a's shape is the paraphrase, then the break, then the "
                    f"setup copied from questionHeader "
                    f"[tutor-shape-no-break]")
                continue
            setup = normalise(_canon(setup_raw))
            if setup in variants:
                continue
            # a tutor that only ADDS the figure is obeying §1 (see FIGURE_BLOCK
            # and figure_refs: the figure may be a block OR a variable token)
            if any(_prose_only(setup, figs) == _prose_only(v, figs)
                   for v in variants):
                continue
            # compare against the closest reading, so the reported difference
            # points at the real one rather than at the ask
            qh = min(variants, key=lambda v: abs(len(v) - len(setup)))
            if qh and qh in setup:
                extra = setup.replace(qh, "").strip(" |")
                # Hala, 2026-09-25: the opener only ASKS; a later part's details
                # (a decision threshold, the earlier part's result) stay in the
                # restated setup, word for word. So an extra is a defect only
                # when it repeats the ask or the rounding line.
                if not _ASKS.search(re.sub(r"<[^>]+>", " ", extra)):
                    continue
                warnings.append(
                    f"{label}: the setup carries questionHeader plus "
                    f"{len(extra)} more characters — §1a says copy the setup "
                    f"only; the ask belongs in the opening paraphrase and "
                    f"appears ONCE. Extra begins: {extra[:70]!r} "
                    f"[tutor-shape-extra]")
            elif setup and setup in qh and _claim_moved_to_opener(
                    qh, setup, _canon(opener or "")):
                # Elite, 3.2.CQ7, 2026-09-25: a CQ's claim is stated ONCE, in
                # the "You were asked to" opener, and dropped from the restated
                # setup. Nothing is lost when every reference in the dropped
                # tail is carried by the opener.
                continue
            elif setup and setup in qh:
                lost = len(qh) - len(setup)
                warnings.append(
                    f"{label}: the setup is a truncation of questionHeader — "
                    f"{lost} characters of the scenario are missing. The tutor "
                    f"screen hides the question, so anything dropped here the "
                    f"student cannot recover [tutor-shape-truncated]")
            elif len(steps) >= 2 and _ask_cut_mid_statement(
                    qh, setup, _canon((opener or "") + " " + " ".join(
                        str(st.get("questionStatement") or "")
                        for st in steps if isinstance(st, dict)))):
                # 9.2.1/9.2.5/9.2.6, 2026-10-16 (Hala): the same rule for a
                # multi-step question whose questionHeader carries the overall
                # ask ("Use this data to find the 98% confidence interval ...")
                # in the middle, ahead of the assumptions. The tutor paraphrases
                # the step's ask and drops that sentence, so the ask appears ONCE,
                # as the original BEG3 tutor headers do. Nothing is lost when the
                # dropped sentence's values are carried by this opener or by one
                # of the parts' own statements (Part 3: "Construct the 98% ...").
                continue
            elif len(steps) == 1 and _ask_cut_mid_statement(
                    normalise(_canon(str(steps[0].get("questionStatement") or ""))),
                    setup, _canon(opener or "")):
                # 4.2.CQ3, 2026-09-25: the ask and the rounding line sit in the
                # MIDDLE of the stem, ahead of a figure and a notation line. The
                # tutor drops exactly those sentences (ask once, rounding never
                # repeated) and keeps everything else verbatim -- that obeys §1a.
                continue
            else:
                src = ("questionHeader" if len(steps) >= 2
                       else "the question statement's setup")
                warnings.append(
                    f"{label}: the setup does not reproduce {src}. "
                    f"§1a is a copy, not a re-typing — the usual cause is a "
                    f"'<br /><br />' splitting one paragraph into two. "
                    f"{_first_difference(qh, setup)} [tutor-shape-reworded]")


_ASKS = re.compile(r"\?|\b(?:Find|Determine|Calculate|Compute|Round|Which|What|"
                   r"Identify|Decide|Choose|Select|Explain|Interpret)\b")
_REF = re.compile(r"@(?:Variable\.\w+\[\w+\]|Expression\[\d+\])")


def _claim_moved_to_opener(qh, setup, opener):
    """True when the setup drops only a trailing claim whose every reference
    the opener already carries (the claim-stated-once shape, 3.2.CQ7)."""
    if not qh.startswith(setup):
        return False
    tail = qh[len(setup):]
    refs = set(_REF.findall(tail))
    return bool(refs) and refs <= set(_REF.findall(opener)) \
        and not re.search(r"<(?:table|ul|ol|svg)\b", tail)


def _ask_cut_mid_statement(full, setup, opener):
    """True when `setup` is the whole statement minus ONE run of sentences
    (the ask, and a rounding line) whose references the opener carries."""
    if not full or not setup or len(setup) >= len(full):
        return False
    i = 0
    while i < len(setup) and setup[i] == full[i]:
        i += 1
    j = 0
    while j < len(setup) - i and setup[-1 - j] == full[-1 - j]:
        j += 1
    added = setup[i:len(setup) - j]
    cut = full[i:len(full) - j]
    if added.strip(" |") or not cut.strip():
        return False
    if re.search(r"<(?:table|ul|ol|svg|img|div)\b", cut) or len(cut) > 400:
        return False
    refs = set(_REF.findall(cut))
    return refs <= set(_REF.findall(opener))


def _first_difference(a, b):
    """A short, quotable pointer at where the two strings part company."""
    n = min(len(a), len(b))
    i = 0
    while i < n and a[i] == b[i]:
        i += 1
    if i == n and len(a) == len(b):
        return ""
    lo = max(0, i - 25)
    return (f"First difference at char {i}: questionHeader has "
            f"{a[lo:i + 35]!r}, the header has {b[lo:i + 35]!r}")


# --------------------------------------------------------------------------- CLI
def _main(argv=None):
    import argparse
    import collections
    import json
    import pathlib

    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--summary", action="store_true",
                    help="counts by rule id and by file, no per-finding detail")
    args = ap.parse_args(argv)

    files = []
    for p in args.paths:
        path = pathlib.Path(p)
        files += (sorted(x for x in path.rglob("*.json") if ".bak" not in x.name)
                  if path.is_dir() else [path])

    kinds = collections.Counter()
    per_file = collections.Counter()
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception:                                   # noqa: BLE001
            continue
        if not isinstance(data, dict):
            continue
        errors, warnings = [], []
        check_tutor_shape(data, errors, warnings)
        for w in warnings:
            m = re.search(r"\[([a-z-]+)\]$", w)
            kinds[m.group(1) if m else "?"] += 1
        per_file[f.name] += len(warnings)
        if warnings and not args.summary:
            print(f"\n=== {f.name}")
            for w in warnings:
                print(f"  WARN  {w}")
        elif not warnings and not args.quiet and not args.summary:
            print(f"ok    {f.name}")

    print(f"\n{len(files)} file(s) checked — {sum(kinds.values())} finding(s) "
          f"across {sum(1 for v in per_file.values() if v)} file(s).")
    for k, n in kinds.most_common():
        print(f"   {n:>5}  {k}")
    if args.summary:
        print("\n  worst files:")
        for name, n in per_file.most_common(15):
            if n:
                print(f"   {n:>5}  {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
