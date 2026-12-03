# -*- coding: utf-8 -*-
"""svg_math_labels.py -- the numbers drawn on a figure are Math.

THE RULE (Elite, BEG 4e 6.2.CQ2-CQ4 and 6.4.CQ2, CQ3, CQ6, RD1-RD3,
2026-08-12 to 09-02; again 7.1.CQ8, 2026-12-03):
    "The numerical values shown on the graph should be formatted using Math
    notation rather than as plain text."
Only descriptive words stay plain text. The <title> and the sr-only description
stay plain text (they feed the accessible name).

THE FORM (verified live in QB, 2026-09-02; FIGURE_STANDARD.md section 5a):
<foreignObject> -> XHTML <div> -> <math>. A <math> placed straight inside an
SVG <text> draws NOTHING (the 6.2.CQ3 "mean (z = )" defect).

    plain number / negative     <math><mn>1.5</mn></math>, <mrow><mo>-</mo><mn>..</mn></mrow>
    percent                     <math><mn>45</mn><mo>%</mo></math>
    "mean = 123"                mean = <math><mn>123</mn></math>
    "z = -0.90", "x >= 3"       <math><mi>z</mi><mo>=</mo>...</math>
    "boundary x = 2.5"          boundary <math><mi>x</mi><mo>=</mo><mn>2.5</mn></math>
    "V<tspan>1</tspan>"         <math><msub><mi>V</mi><mn>1</mn></msub></math>
    any other label with words  each number in it becomes its own <math>

Left as they are: labels with no digit (the axis letter, legend words), the
class="qbx-axislabel" axis name, and a label that is only a year (1900-2099):
years are plain text (Hala 2026-11-24).

History: this is fix_ch6_figure_math_2026-10-28.py (QB-source, 1,161 labels in
Chapter 6) made general. Chapter 6 was fixed, but the rule was not written into
the skill, the builder or the validator, so Chapters 2-4 and 7.1.CQ8 shipped
plain text (2026-12-03). Idempotent: a converted label is a <foreignObject>,
not a <text>, so a second run changes nothing.

    from svg_math_labels import mathify          # one <svg>...</svg> string
    python svg_math_labels.py FILE.json ...       # dry run: count per file
    python svg_math_labels.py FILE.json ... --write
"""
import argparse
import json
import re
import sys

MATH = '<math xmlns="http://www.w3.org/1998/Math/MathML">{}</math>'
NUM = r"[−-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?|[−-]?\d+(?:\.\d+)?"
YEAR = re.compile(r"(?:19|20)\d\d")
OPS = {"=": "=", "≥": "&#8805;", "≤": "&#8804;", "<": "&lt;", ">": "&gt;",
       "&lt;": "&lt;", "&gt;": "&gt;", "≈": "&#8776;"}
OP_RE = "|".join(re.escape(k) for k in sorted(OPS, key=len, reverse=True))
TEXT = re.compile(r"<text([^>]*)>(.*?)</text>", re.S)


def _plain(inner):
    return re.sub(r"<[^>]+>", "", inner).strip()


def has_number(inner):
    """True when a <text> label draws a number that must be Math."""
    p = _plain(inner)
    return bool(re.search(r"\d", p)) and not YEAR.fullmatch(p)


def mnum(s):
    s = s.replace("-", "−")
    if s.startswith("−"):
        return "<mrow><mo>&#x2212;</mo><mn>{}</mn></mrow>".format(s[1:])
    return "<mn>{}</mn>".format(s)


def to_math(inner):
    """The label's content as XHTML with MathML, or None to leave it alone."""
    if not has_number(inner):
        return None
    plain = _plain(inner)
    m = (re.fullmatch(r"([A-Za-z])<tspan[^>]*>(\d+)</tspan>", inner.strip())
         or re.fullmatch(r"([A-Za-z])(\d)", plain))            # V1, Q3
    if m:
        return MATH.format("<msub><mi>{}</mi><mn>{}</mn></msub>".format(*m.groups()))
    if re.fullmatch(NUM, plain):
        return MATH.format(mnum(plain))
    m = re.fullmatch(r"(" + NUM + r")\s?%", plain)
    if m:
        return MATH.format(mnum(m.group(1)) + "<mo>%</mo>")
    m = re.fullmatch(r"(?:(.*?[A-Za-z,:])\s+)?([A-Za-z])\s?(" + OP_RE + r")\s?(" + NUM + r")", plain)
    if m and (m.group(1) is None or len(m.group(1)) > 1 or m.group(1).endswith(",")):
        words, var, op, num = m.groups()
        body = MATH.format("<mi>{}</mi><mo>{}</mo>{}".format(var, OPS[op], mnum(num)))
        return (words + " " + body) if words else body
    m = re.fullmatch(r"(.*?[A-Za-z])\s?(=)\s?(" + NUM + r")", plain)
    if m:                                            # "mean = 123"
        return "{} = {}".format(m.group(1), MATH.format(mnum(m.group(3))))
    # words with numbers in them: each number (with a lone letter and a
    # relation before it, "z = 0") becomes its own <math>
    out, last = [], 0
    run = re.compile(r"(?:\b([A-Za-z])\s?(" + OP_RE + r")\s?)?(" + NUM + r")")
    for n in run.finditer(plain):
        out.append(plain[last:n.start()])
        lead = ("<mi>{}</mi><mo>{}</mo>".format(n.group(1), OPS[n.group(2)])
                if n.group(1) else "")
        out.append(MATH.format(lead + mnum(n.group(3))))
        last = n.end()
    out.append(plain[last:])
    return "".join(out)


def _attr(a, name, default=None):
    m = re.search(r'\b%s="([^"]*)"' % name, a)
    return m.group(1) if m else default


def _replace_text(m):
    a, inner = m.group(1), m.group(2)
    if "qbx-axislabel" in a:
        return m.group(0)
    content = to_math(inner)
    if content is None:
        return m.group(0)
    x, y = float(_attr(a, "x", "0")), float(_attr(a, "y", "0"))
    dy = re.match(r'\s*<tspan[^>]*\bdy="([\d.\-]+)"', inner)
    if dy:
        y += float(dy.group(1))
    fs = float(_attr(a, "font-size", "12"))
    fill = _attr(a, "fill", "#222")
    weight = "700" if _attr(a, "font-weight", "400") in ("bold", "700") else "400"
    anchor = _attr(a, "text-anchor", "start")
    w = 120 if anchor == "middle" else 200
    left = {"middle": x - w / 2, "start": x, "end": x - w}[anchor]
    align = {"middle": "center", "start": "left", "end": "right"}[anchor]
    cls = ' class="%s"' % _attr(a, "class") if _attr(a, "class") else ""
    # Bold labels keep their size; plain numbers drop a pixel (MathML's serif
    # reads larger: FIGURE_STANDARD 5a). The div's top sits 0.8 em above the old
    # baseline so the number keeps the text's baseline and clears a tick mark.
    return ('<foreignObject{cls} x="{x:.1f}" y="{y:.1f}" width="{w}" height="22">'
            '<div xmlns="http://www.w3.org/1999/xhtml" '
            'style="font-size:{fs:g}px;line-height:1;text-align:{al};width:{w}px;'
            'color:{c};font-weight:{fw};white-space:nowrap;">{body}</div>'
            '</foreignObject>').format(cls=cls, x=left, y=y - 0.8 * fs, w=w,
                                       fs=fs if weight == "700" else fs - 1,
                                       al=align, c=fill, fw=weight, body=content)


def mathify(html):
    """Every number label inside every <svg> of `html` becomes Math.
    Text outside the <svg> elements (the sr-only description) is untouched."""
    return re.sub(r"<svg\b.*?</svg>",
                  lambda s: TEXT.sub(_replace_text, s.group(0)), html, flags=re.S)


def plain_number_labels(html):
    """The plain-text number labels left in the figures of `html` (for checks)."""
    found = []
    for s in re.finditer(r"<svg\b.*?</svg>", html, re.S):
        for t in TEXT.finditer(s.group(0)):
            if "qbx-axislabel" not in t.group(1) and has_number(t.group(2)):
                found.append(_plain(t.group(2)))
    return found


def _fix_file(path, write):
    with open(path, encoding="utf-8", newline="") as fh:
        raw = fh.read()
    d = json.loads(raw)
    n = 0

    def walk(o):
        nonlocal n
        if isinstance(o, dict):
            for k, v in o.items():
                o[k] = walk(v)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                o[i] = walk(v)
        elif isinstance(o, str) and "<svg" in o:
            new = mathify(o)
            n += len(plain_number_labels(o)) - len(plain_number_labels(new))
            return new
        return o

    walk(d)
    if n and write:
        m = re.match(r"\{\r?\n( *)\"", raw)
        out = json.dumps(d, ensure_ascii=False, indent=len(m.group(1)) if m else 2)
        if "\r\n" in raw:
            out = out.replace("\n", "\r\n")
        if raw.endswith("\n"):
            out += "\r\n" if raw.endswith("\r\n") else "\n"
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(out)
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    total = 0
    for p in a.files:
        n = _fix_file(p, a.write)
        if n:
            print("{}: {} label(s)".format(p, n))
        total += n
    print("{} label(s) {}".format(total, "written" if a.write else "to convert (dry run)"))


if __name__ == "__main__":
    sys.exit(main())
