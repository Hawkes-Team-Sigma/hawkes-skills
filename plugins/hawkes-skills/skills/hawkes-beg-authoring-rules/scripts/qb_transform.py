#!/usr/bin/env python3
r"""qb_transform.py -- the guarded s1a/s2/s4a transform for a Format B question.

ONE implementation of numeral wrapping, because writing the regex per file cost
three corruptions in a single session:

  * "1998" inside the MathML namespace URL of markup just inserted
  * the digits inside a numeric entity -- &#955; (lambda), &#215; (times)
  * the index inside a reference -- @Expression[0] -> @Expression[<math>...0...</math>]
    which QB rejects outright: "is not a valid expression reference".

Everything below is opt-in per transform, and every run ends with an integrity
gate that FAILS LOUDLY rather than writing a damaged file.

Usage:
    python3 qb_transform.py <question.json> [--aria] [--separators] [--bold]
                            [--numerals] [--divider] [--source] [--partrefs]
                            [--all] [--dry-run]
"""
import json, re, sys, copy, uuid, argparse

NS = "http://www.w3.org/1998/Math/MathML"
MATH_OPEN = '<math xmlns="%s">' % NS
mnum = lambda x: "%s<mn>%s</mn></math>" % (MATH_OPEN, x)
mvar = lambda r: "%s<mtext>%s</mtext></math>" % (MATH_OPEN, r)

# ---------------------------------------------------------------- guards ----
# A numeral is only "bare" when it is none of these. Each entry exists because
# something broke without it.
PROTECT = re.compile(
    r"<math[\s\S]*?</math>"              # markup we (or the author) inserted
    r"|<style[\s\S]*?</style>"           # CSS: font-weight:700, 10px, ...
    r"|<table[\s\S]*?</table>"           # tables handled separately
    r"|<small><em>[\s\S]*?</em></small>" # Source citation: content, not maths
    r"|<[^>]+>"                          # any tag, incl. its attributes
    r"|&[a-zA-Z#0-9]+;"                  # entities: &#955; &#215; &ndash;
    r"|@Expression\[\d+\]"               # reference index -- NEVER wrap
    r"|@Variable\.\w+\[\w+\]"            # ditto
    r"|(?:Step|step|Part|part)\s+\d+"    # "part 1" is a cross-reference
    r"|\b\d{1,3}-\d{2,4}\b"              # TI-84, model numbers
)
BARE_NUM = re.compile(r"(?<![\w.\-\[])\d[\d,]*(?:\.\d+)?(?![\w.\-\]])")
# A reference lookup table (standard normal, cumulative binomial, t, chi-square)
# is EXEMPT: its ~570 numeric cells stay plain. A question's own data table is
# content and IS wrapped. Heuristic: cell count.
REFERENCE_TABLE_MIN_CELLS = 60


def wrap_numerals(s, count):
    out = []
    for seg in re.split("(%s)" % PROTECT.pattern, s):
        if not seg:
            continue
        if PROTECT.fullmatch(seg):
            out.append(seg)
            continue
        seg2, c = BARE_NUM.subn(lambda m: mnum(m.group(0)), seg)
        count[0] += c
        out.append(seg2)
    return "".join(out)


def is_reference_table(html):
    return html.count("<td") >= REFERENCE_TABLE_MIN_CELLS


# ------------------------------------------------------------- transforms ---
TOK = re.compile(r"(?P<fn>[A-Za-z][A-Za-z0-9_]*)|(?P<num>-?\d+(?:\.\d+)?)"
                 r"|(?P<op>[(),*/=+\-.])|(?P<ws>\s+)")

def build_expression(text):
    """formula string -> (LaTeX, MathML). \left( \right) per the parens rule."""
    lat, mml = [], []
    for m in TOK.finditer(text):
        g, v = m.lastgroup, m.group(0)
        if g == "ws":
            lat.append(" ")
        elif g == "fn":
            lat.append(r"\text{%s}" % v); mml.append("<mi>%s</mi>" % v)
        elif g == "num":
            lat.append(v); mml.append("<mn>%s</mn>" % v)
        elif v == "(":
            lat.append(r"\left("); mml.append('<mo stretchy="false">(</mo>')
        elif v == ")":
            lat.append(r"\right)"); mml.append('<mo stretchy="false">)</mo>')
        elif v == "*":
            lat.append(r"\times"); mml.append("<mo>&#215;</mo>")
        elif v == "/":
            lat.append(r"\div"); mml.append("<mo>&#247;</mo>")
        else:
            lat.append(v); mml.append("<mo>%s</mo>" % v)
    return "".join(lat), MATH_OPEN + "".join(mml) + "</math>"

# body pattern that cannot swallow a nested closing tag (s1b: "non-greedy is
# not local" -- (.*?)</span> stops at an INNER </span> and truncates the match)
def body(tag):
    return r"((?:(?!</?%s)[\s\S])*?)" % tag

DIV, FLAT = "<br />\n<br />\n", "<br /><br />"
ORPHAN = re.compile(r"<br /><br />([A-Z][A-Za-z]{1,9})$")


def repair_divider(t):
    """s11d: the collector flattens the Header/Body divider on every scrape."""
    j = t.find(DIV)
    if j < 0:
        return t, None
    head, tail = t[:j], t[j + len(DIV):]
    if re.search(r"<br />&nbsp;$", head):
        return t, None                              # authored end -- leave it
    m = ORPHAN.search(head)
    if m and re.match(r"[a-z&]", tail):
        # deterministic: a sentence was cut in half, so rejoin it. The true
        # divider is the next one down.
        return head[:m.start()] + FLAT + m.group(1) + " " + tail, "rejoined-orphan"
    if head.count(FLAT) >= 2:
        # NOT auto-fixable. A flattened join and a legitimately three-paragraph
        # header look identical from the markup: 5.2.CQ7 steps[1] (restatement /
        # scenario / the claim) and 5.2.RD2 (restatement / scenario / table ref)
        # are both CORRECT and both have two flat breaks. Promoting the last one
        # would push the claim -- and RD2's table -- out of the Header. Report it.
        return t, "REVIEW-divider"
    return t, None


# ------------------------------------------------------------------ gate ----
BAD_REF = re.compile(r"@(?:Expression|Variable\.\w+)\[(?![\dA-Z]+\])")

def integrity(doc, raw, notes=None):
    """`problems` BLOCK the write. `notes` (optional list) are advisory only."""
    problems = []
    if notes is None:
        notes = []
    if BAD_REF.search(raw):
        problems.append("markup inside a reference (@Expression[<math>...])")
    idx = {int(e["index"]) for e in (doc.get("expressions") or [])
           if str(e.get("index", "")).lstrip("-").isdigit()}
    for n in {int(x) for x in re.findall(r"@Expression\[(\d+)\]", raw)}:
        if n not in idx:
            problems.append("dangling @Expression[%d]" % n)
    # CORRECTED 2026-08-12. This gate used to BLOCK the write with "role/aria-*
    # survived (QB strips it)". That premise is false -- QB stores them verbatim
    # (3.2.CQ1_elite holds 128 role="img" + 128 aria-label), and per-symbol
    # labelling is the approved pattern for generated cards. The real reason to
    # prefer the Expression Builder is Elite's 2026-08-06 finding that ARIA did
    # not make the highlighted value announce. So: advisory note, never a block.
    if re.search(r"\brole=|\baria-", raw):
        notes.append(
            "role/aria-* present -- stored by QB, fine on a name or glyph; "
            "check it is not standing in for the Expression Builder on maths")
    if "org/<math" in raw or "&#<math" in raw:
        problems.append("namespace or entity corrupted by numeral wrapping")
    for m in re.finditer(r"<math[\s\S]*?</math>", raw):
        if m.group(0).count("<math") > 1:
            problems.append("nested <math>")
            break
    return problems


def sniff(raw, doc):
    for kw in (dict(indent=2), dict(indent=2, ensure_ascii=False)):
        for tail in ("", "\n"):
            if json.dumps(doc, **kw) + tail == raw:
                return kw, tail
    raise SystemExit("unrecognised serialization -- refusing to rewrite")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    for flag in ("aria", "separators", "bold", "numerals", "divider", "source",
                 "partrefs", "all", "dry-run", "force-aria"):
        ap.add_argument("--" + flag, action="store_true")
    a = ap.parse_args()
    # --all must NOT pull in --aria; see the fail-safe below.
    on = lambda n: getattr(a, n.replace("-", "_")) or (a.all and n != "aria")

    # FAIL-SAFE, 2026-08-12. --aria was built on the premise that QB strips
    # role/aria-* on save, so deleting author labels lost nothing. That premise
    # is FALSE: QB stores them verbatim (3.2.CQ1_elite holds 128 role="img" +
    # 128 aria-label). The pass therefore DESTROYS working accessible names --
    # including the per-symbol labels that are the approved pattern for
    # generated cards. Refuse by default rather than silently do harm; the
    # escape hatch is explicit and self-documenting.
    #
    # RETIRED, 2026-08-13. The review this was waiting for happened, and the
    # answer is that the pass is obsolete rather than fixable. The official
    # standard now IS aria-hidden + sr-only twins (and aria-labelledby on SVGs),
    # so every rule in this pass is actively destructive against correct markup:
    # it deletes single-glyph aria-hidden spans as "chevrons", strips
    # aria-hidden attributes off real content, and unwraps labelled spans --
    # which would silently undo the migration performed by
    # a11y_sronly_convert.py. There is no --force escape any more, because
    # there is no longer a case where running it is right.
    if on("aria"):
        raise SystemExit(
            "--aria is RETIRED (2026-08-13) and cannot be forced.\n"
            "The official accessibility standard is now:\n"
            '  <span aria-hidden="true">glyph</span>'
            '<span class="sr-only">spoken</span>\n'
            "  <svg role=\"img\" aria-labelledby=\"descId titleId\"> ... "
            "+ trailing sr-only div\n"
            "Every rule in this pass DELETES that markup: it strips aria-hidden\n"
            "spans, unwraps labelled spans, and drops role/aria-* off figures.\n"
            "Running it would undo a11y_sronly_convert.py across the bank.\n"
            "\n"
            "To MIGRATE old aria-label markup, use:\n"
            "  python3 a11y_sronly_convert.py --root <dir> --apply\n"
            "The other passes (--separators, --bold, --all) are unaffected.")

    raw = open(a.path, encoding="utf-8").read()
    doc = json.loads(raw)
    kw, tail = sniff(raw, doc)
    before = copy.deepcopy(doc)
    st = {}
    bump = lambda k, n=1: st.__setitem__(k, st.get(k, 0) + n)
    nxt = [max([int(e["index"]) for e in doc.get("expressions") or []
            if str(e.get("index","")).lstrip("-").isdigit()] or [-1]) + 1]
    new_expressions = []          # appended AFTER the walk -- walk() rebuilds lists

    def field(t):
        if on("aria"):
            # An SVG's accessible name is rewritten as a <title> ELEMENT here.
            # NOTE 2026-08-12: the premise for that -- "QB strips role/aria-* on
            # save, so aria-label on a figure is silently lost" -- is FALSE. QB
            # stores them (ACCESSIBILITY_MARKUP_STANDARDS s1a). <title> is still a
            # valid accessible name, but this pass DELETES author labels QB would
            # have kept, so --aria wants a review before it is run again.
            # Behaviour left unchanged pending that review.
            def svg_title(m):
                open_tag, label = m.group(0), m.group("label")
                cleaned = re.sub(r'\s*\brole="[^"]*"|\s*\baria-label="[^"]*"', "", open_tag)
                bump("svg-titled")
                return cleaned + "<title>" + label + "</title>"
            t = re.sub(r'<svg(?=[^>]*\baria-label=")[^>]*'
                       r'\baria-label="(?P<label>[^"]*)"[^>]*>', svg_title, t)
            # any remaining role/aria-* on an svg that had no label
            t, c = re.subn(r'(<svg[^>]*?)\s*\brole="[^"]*"', r"\1", t); bump("svg-role-dropped", c)
            # decorative glyph -> delete outright (the glyph is noise either way;
            # the "aria-hidden is stripped too" premise is withdrawn -- see NOTE)
            t, c = re.subn(r'<span[^>]*aria-hidden="true"[^>]*>\s*(?:&[a-zA-Z#0-9]+;|[^\w<])\s*</span>\s*', "", t); bump("chevrons", c)
            # aria-hidden wrapping real CONTENT: keep the content, drop the attribute
            t, c = re.subn(r'<span([^>]*)\s+aria-hidden="[^"]*"([^>]*)>', r"<span\1\2>", t); bump("aria-hidden-dropped", c)
            t, c = re.subn(r'<span(?=[^>]*\baria-label=)[^>]*>' + body("span") + r"</span>", r"\1", t); bump("unwrapped", c)
            def code(m):
                plain = re.sub(r"<[^>]+>", "", m.group(2)).strip()
                if not re.search(r"[()=*/]", plain) or "&" in plain:
                    return m.group(0)
                lat, mml = build_expression(plain)
                new_expressions.append({"id": str(uuid.uuid4()), "index": nxt[0],
                                        "value": lat, "mathml": mml})
                ref = "@Expression[%d]" % nxt[0]; nxt[0] += 1; bump("formulas")
                return m.group(1) + ref + m.group(3)
            t = re.sub(r"(<code[^>]*>)" + body("code") + r"(</code>)", code, t)
            t = re.sub(r"(<span[^>]*(?:Consolas|monospace)[^>]*>)" + body("span") + r"(</span>)", code, t)
        if on("separators"):
            t, c = re.subn(r"\s*(?:&rsaquo;|&rarr;)\s*", " then ", t); bump("separators", c)
        if on("bold"):
            t, c = re.subn(r"<(b|strong)>\s*(@Expression\[\d+\]|@Variable\.\w+\[\w+\])\s*</\1>", r"\2", t); bump("bold", c)
        if on("divider"):
            t2, what = repair_divider(t)
            if what:
                bump(what)
                if not what.startswith("REVIEW"):
                    t = t2
        if on("numerals"):
            c = [0]
            if "<table" in t and is_reference_table(t):
                bump("reference-tables-skipped")     # exempt: cells stay plain
            else:
                t = wrap_numerals(t, c); bump("numerals", c[0])
        return t

    def walk(o):
        if isinstance(o, dict):
            return {k: (v if k in ("id", "questionId", "objectiveId", "folder",
                                   "dataSource", "index", "mathml", "value")
                        else walk(v)) for k, v in o.items()}
        if isinstance(o, list):
            return [walk(v) for v in o]
        if isinstance(o, str) and o.strip():
            # A variable-column cell with no markup is DATA (the value injected
            # through @Variable.X[Y]); the REFERENCE gets wrapped, never the
            # value. Wrapping it would put <math> inside the variable itself.
            if "<" not in o and "@" not in o:
                return o
            return field(o)
        return o

    doc = walk(doc)
    if new_expressions:
        doc.setdefault("expressions", []).extend(new_expressions)

    if on("partrefs"):
        def pr(o):
            if isinstance(o, dict):  return {k: pr(v) for k, v in o.items()}
            if isinstance(o, list):  return [pr(v) for v in o]
            if isinstance(o, str):
                o2, c = re.subn(r"\bStep (\d+)", r"part \1", o); bump("part-refs", c); return o2
            return o
        doc = pr(doc)

    if on("source"):
        for k in ("questionHeader", "questionStatement"):
            t = doc.get(k) or ""
            m = re.search(r"<em>(Source:[\s\S]*?)</em>", t)
            if m and "<small>" not in t:
                doc[k] = t.replace(m.group(0), "<small><em>%s</em></small>" % m.group(1), 1)
                bump("source")

    out = json.dumps(doc, **kw) + tail
    notes = []
    problems = integrity(doc, out, notes)
    if problems:
        sys.exit("REFUSING TO WRITE %s:\n  - %s" % (a.path, "\n  - ".join(sorted(set(problems)))))
    for n in sorted(set(notes)):
        print("  note: %s" % n)
    if not a.dry_run and out != raw:
        open(a.path, "w", encoding="utf-8", newline="").write(out)
    print("%-46s %s%s" % (a.path.split("/")[-1],
                          "  ".join("%s=%s" % (k, v) for k, v in sorted(st.items()) if v) or "no change",
                          "   [dry-run]" if a.dry_run else ""))


if __name__ == "__main__":
    main()
