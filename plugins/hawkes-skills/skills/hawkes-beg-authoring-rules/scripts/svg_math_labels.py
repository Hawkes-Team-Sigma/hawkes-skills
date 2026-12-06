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
years are plain text (Hala 2026-11-24). A year-like number that sits on top of a
bar is a COUNT, not a year, and becomes Math (2.2.RD2's 2,191 delays, BEG4 Ch2
walk 2.2-T4, Hala 2026-12-05).

COLOUR (BEG4 Ch2 walk 2.4-T6, Hala 2026-12-05): Learn draws a <math> in the page's
text colour, not the colour of the div around it, so a light label on a dark fill
(white "220 gallons" on 2.4.TB19's callout, the 2.4.TB27 header) came out dark on
dark. A light label (luminance over 0.5, so it sits on a dark fill) keeps its
colour with <mstyle mathcolor="..."> inside the <math>. colour_unstyled() lists converted
labels that still lack it (--check-color).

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
import html
import json
import re
import sys

MATH = '<math xmlns="http://www.w3.org/1998/Math/MathML">{}</math>'
NUM = r"[−-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?|[−-]?\d+(?:\.\d+)?"

OPS = {"=": "=", "≥": "&#8805;", "≤": "&#8804;", "<": "&lt;", ">": "&gt;",
       "&lt;": "&lt;", "&gt;": "&gt;", "≈": "&#8776;"}
OP_RE = "|".join(re.escape(k) for k in sorted(OPS, key=len, reverse=True))
TEXT = re.compile(r"<text([^>]*)>(.*?)</text>", re.S)


# Numbers that stay plain text: a year (Hala 2026-11-24), a clock time, and an
# ordinal (SKILL.md: "ordinals stay plain", 35th). Character references such as
# &#8212; are decoded first, so their digits are never read as numbers.
KEEP = re.compile(r"\b(?:19|20)\d\d\b(?![.,]\d)|\b\d{1,2}:\d\d\b|\b\d+(?:st|nd|rd|th)\b")
# the same without the year: a count printed on a bar (2.2.RD2, 2026-12-05)
KEEP_NO_YEAR = re.compile(r"\b\d{1,2}:\d\d\b|\b\d+(?:st|nd|rd|th)\b")
YEAR_ONLY = re.compile(r"(?:19|20)\d\d")
NAMED = {"white": "#ffffff", "black": "#000000"}


def is_light(colour):
    """True for a light text colour (relative luminance over 0.5): a label drawn on a dark fill.
    Only these need mathcolor: a dark or grey label drawn in the page's dark text colour stays legible."""
    c = NAMED.get((colour or "").strip().lower(), (colour or "").strip().lower())
    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{6})", c)
    if not m:
        return False
    h = m.group(1)
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    lin = [(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4) for v in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2] > 0.5


def _plain(inner):
    return html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()


def has_number(inner, years=True):
    """True when a <text> label draws a number that must be Math. years=False: a
    year-like number counts too (the label sits on a bar, so it is a count)."""
    return bool(re.search(r"\d", (KEEP if years else KEEP_NO_YEAR).sub("", _plain(inner))))


def _esc(s):
    return html.escape(s, quote=False)


def _words_math(inner):
    """P(E or F), P(low carbon): single letters are <mi>, words are <mtext>."""
    out, words = [], inner.split()
    i = 0
    while i < len(words):
        if len(words[i]) == 1 and words[i].isalpha():
            out.append("<mi>{}</mi>".format(words[i]))
            i += 1
            continue
        j = i
        while j < len(words) and not (len(words[j]) == 1 and words[j].isalpha()):
            j += 1
        t = " ".join(words[i:j])
        t = ("&#160;" if i else "") + _esc(t) + ("&#160;" if j < len(words) else "")
        out.append("<mtext>{}</mtext>".format(t))
        i = j
    return "".join(out)


def mnum(s):
    s = s.replace("-", "−")
    if s.startswith("−"):
        return "<mrow><mo>&#x2212;</mo><mn>{}</mn></mrow>".format(s[1:])
    return "<mn>{}</mn>".format(s)


def to_math(inner, years=True):
    """The label's content as XHTML with MathML, or None to leave it alone.
    years=False: a year-like number is a count (the label sits on a bar)."""
    if not has_number(inner, years):
        return None
    plain = _plain(inner)
    m = (re.fullmatch(r"([A-Za-z])<tspan[^>]*>(\d+)</tspan>", inner.strip())
         or re.fullmatch(r"([A-Za-z])(\d)", plain))            # V1, Q3
    if m:
        return MATH.format("<msub><mi>{}</mi><mn>{}</mn></msub>".format(*m.groups()))
    m = re.fullmatch(r"P\((.+?)\)\s?(" + OP_RE + r")\s?(" + NUM + r")", plain)
    if m:                                            # P(E or F) = 0.62
        return MATH.format("<mi>P</mi><mo>(</mo>{}<mo>)</mo><mo>{}</mo>{}".format(
            _words_math(m.group(1)), OPS[m.group(2)], mnum(m.group(3))))
    # Everything else: words stay text, and each number becomes its own
    # <math>, taking with it a "$" before it, a "%" after it, and a lone
    # letter with a relation before it ("z = 0", "x >= 3"). House forms:
    # $ is <mtext>$</mtext> as the Builder stores \unit{$}\invistimes.
    out, last = [], 0
    run = re.compile((KEEP if years else KEEP_NO_YEAR).pattern + r"|(\$\s?)?(?:\b([A-Za-z])\s?(" + OP_RE
                     + r")\s?)?(" + NUM + r")(\s?%)?")
    for n in run.finditer(plain):
        if n.group(4) is None:                       # a year, time or ordinal
            continue
        out.append(_esc(plain[last:n.start()]))
        body = ("<mtext>$</mtext>" if n.group(1) else "")
        body += ("<mi>{}</mi><mo>{}</mo>".format(n.group(2), OPS[n.group(3)])
                 if n.group(2) else "")
        body += mnum(n.group(4)) + ("<mo>%</mo>" if n.group(5) else "")
        out.append(MATH.format(body))
        last = n.end()
    out.append(_esc(plain[last:]))
    return "".join(out)


def _attr(a, name, default=None):
    m = re.search(r'\b%s="([^"]*)"' % name, a)
    return m.group(1) if m else default


def _css(svg):
    """class -> {property: value} from the figure's own <style> (Illustrator
    exports size and colour their labels by class, 2.4.CQ1_elite)."""
    out = {}
    for style in re.findall(r"<style[^>]*>(.*?)</style>", svg, re.S):
        for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", style):
            props = dict((k.strip(), v.strip()) for k, v in
                         (d.split(":", 1) for d in body.split(";") if ":" in d))
            for c in re.findall(r"\.([\w-]+)", sel):
                out.setdefault(c, {}).update(props)
    return out


def _bars(svg):
    """(left, top, width) of every bar-like <rect> of a figure: narrower than half the
    canvas and taller than it is wide or filled (not the background, not a legend square)."""
    out = []
    for a in re.findall(r"<rect\b([^>]*)>", svg):
        try:
            x, y = float(_attr(a, "x", "0")), float(_attr(a, "y", "0"))
            w, h = float(_attr(a, "width", "0")), float(_attr(a, "height", "0"))
        except ValueError:
            continue
        if 4 < w < 200 and h > 4 and not (w == h and w < 16):
            out.append((x, y, w))
    return out


def on_bar(a, inner, bars):
    """True when a year-like label sits just above a bar and over it: a count printed
    on the bar (2.2.RD2), not a year on the category axis."""
    if not bars or not YEAR_ONLY.fullmatch(_plain(inner).replace(",", "")):
        return False
    first = re.match(r"\s*<tspan([^>]*)>", inner)
    tsp = first.group(1) if first else ""
    try:
        x = float(_attr(a, "x") or _attr(tsp, "x") or "0")
        y = float(_attr(a, "y") or _attr(tsp, "y") or "0") + float(_attr(tsp, "dy") or 0)
    except ValueError:
        return False
    return any(bx - 2 <= x <= bx + bw + 2 and -2 <= by - y <= 14 for bx, by, bw in bars)


def _mathcolor(body, colour):
    """Every <math> of a light label keeps its colour (Learn draws math in the page's text
    colour, so light-on-dark came out dark on dark: 2.4.TB19/TB27, 2026-12-05)."""
    if not is_light(colour):
        return body
    return re.sub(r'(<math\b[^>]*>)(?!<mstyle mathcolor)(.*?)(</math>)',
                  lambda m: '%s<mstyle mathcolor="%s">%s</mstyle>%s' % (m.group(1), colour, m.group(2), m.group(3)),
                  body, flags=re.S)


def _replace_text(m, css=None, bars=None):
    a, inner = m.group(1), m.group(2)
    if "qbx-axislabel" in a:
        return m.group(0)
    content = to_math(inner, years=not on_bar(a, inner, bars))
    if content is None:
        return m.group(0)
    cprops = {}
    for c in (_attr(a, "class") or "").split():
        cprops.update((css or {}).get(c, {}))
    first = re.match(r"\s*<tspan([^>]*)>", inner)
    tsp = first.group(1) if first else ""
    x = float(_attr(a, "x") or _attr(tsp, "x") or "0")
    y = float(_attr(a, "y") or _attr(tsp, "y") or "0")
    dy = _attr(tsp, "dy")
    if dy:
        y += float(dy)
    fs = float(re.sub(r"px$", "", _attr(a, "font-size") or cprops.get("font-size", "12")))
    fill = _attr(a, "fill") or cprops.get("fill", "#222")
    fw = _attr(a, "font-weight") or cprops.get("font-weight", "400")
    weight = "700" if fw in ("bold", "700") else "400"
    content = _mathcolor(content, fill)
    anchor = _attr(a, "text-anchor") or cprops.get("text-anchor", "start")
    # Words in the label keep the figure's font; only the <math> changes.
    # Italic is NOT carried: the validator bans font-style:italic (markers
    # and cards are upright), 2.4.TB21, 2026-12-03.
    ff = (_attr(a, "font-family") or cprops.get("font-family", "")).replace('"', "'")
    extra = "font-family:%s;" % ff if ff else ""
    # Wide enough for the label (MathML serif runs ~0.62 em a character),
    # never narrower than the 120/200 the Chapter 6 figures use: a
    # foreignObject clips what overflows it.
    est = int(len(_plain(inner)) * fs * 0.62) + 12
    w = max(120 if anchor == "middle" else 200, est)
    left = {"middle": x - w / 2, "start": x, "end": x - w}[anchor]
    align = {"middle": "center", "start": "left", "end": "right"}[anchor]
    cls = ' class="%s"' % _attr(a, "class") if _attr(a, "class") else ""
    # Bold labels keep their size; plain numbers drop a pixel (MathML's serif
    # reads larger: FIGURE_STANDARD 5a). The div's top sits 0.8 em above the old
    # baseline so the number keeps the text's baseline and clears a tick mark.
    fo = ('<foreignObject{cls} x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h:g}">'
          '<div xmlns="http://www.w3.org/1999/xhtml" '
          'style="font-size:{fs:g}px;line-height:1;text-align:{al};width:{w}px;'
          'color:{c};font-weight:{fw};{extra}white-space:nowrap;">{body}</div>'
          '</foreignObject>').format(cls=cls, x=left, y=y - 0.8 * fs, w=w,
                                     h=max(22, round(fs * 1.9)),
                                     fs=fs if weight == "700" else fs - 1,
                                     al=align, c=fill, fw=weight, extra=extra, body=content)
    tr = _attr(a, "transform")                  # translate(...)/rotate(...) placing
    return '<g transform="%s">%s</g>' % (tr, fo) if tr else fo


def mathify(text):
    """Every number label inside every <svg> of `text` becomes Math.
    Text outside the <svg> elements (the sr-only description) is untouched."""
    def one(s):
        css, bars = _css(s.group(0)), _bars(s.group(0))
        return TEXT.sub(lambda m: _replace_text(m, css, bars), s.group(0))
    return re.sub(r"<svg\b.*?</svg>", one, text, flags=re.S)


def plain_number_labels(text):
    """The plain-text number labels left in the figures of `text` (for checks). A year-like
    number on top of a bar is a count and is listed (2.2.RD2, 2026-12-05)."""
    found = []
    for s in re.finditer(r"<svg\b.*?</svg>", text, re.S):
        bars = _bars(s.group(0))
        for t in TEXT.finditer(s.group(0)):
            if "qbx-axislabel" not in t.group(1) and has_number(t.group(2), years=not on_bar(t.group(1), t.group(2), bars)):
                found.append(_plain(t.group(2)))
    return found


FO_LABEL = re.compile(r'<foreignObject\b[^>]*>\s*<div\b[^>]*style="([^"]*)"[^>]*>(.*?)</div>\s*</foreignObject>', re.S)


def colour_unstyled(text):
    """Converted labels (foreignObject > div > math) in a light colour whose <math> has no
    mathcolor: Learn draws them in the page's dark text colour, on their dark fill (2.4-T6)."""
    found = []
    for s in re.finditer(r"<svg\b.*?</svg>", text, re.S):
        for m in FO_LABEL.finditer(s.group(0)):
            c = re.search(r"(?:^|;)\s*color:\s*([^;]+)", m.group(1))
            colour = c.group(1).strip() if c else ""
            if not is_light(colour) or "<math" not in m.group(2):
                continue
            if re.search(r"<math\b[^>]*>(?!<mstyle mathcolor)", m.group(2)):
                found.append((colour, _plain(m.group(2))))
    return found


def add_mathcolor(text):
    """colour_unstyled() fixed: every such <math> gets <mstyle mathcolor> (idempotent)."""
    def fo(m):
        c = re.search(r"(?:^|;)\s*color:\s*([^;]+)", m.group(1))
        return m.group(0).replace(m.group(2), _mathcolor(m.group(2), c.group(1).strip() if c else ""))

    def one(s):
        return FO_LABEL.sub(fo, s.group(0))
    return re.sub(r"<svg\b.*?</svg>", one, text, flags=re.S)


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
            new = add_mathcolor(mathify(o))
            n += (len(plain_number_labels(o)) - len(plain_number_labels(new))
                  + len(colour_unstyled(mathify(o))) - len(colour_unstyled(new)))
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
    ap.add_argument("--check-color", action="store_true",
                    help="only list converted labels in a non-default colour without mathcolor")
    a = ap.parse_args()
    total = 0
    if a.check_color:
        for p in a.files:
            hits = []

            def walk(o):
                if isinstance(o, dict):
                    for v in o.values():
                        walk(v)
                elif isinstance(o, list):
                    for v in o:
                        walk(v)
                elif isinstance(o, str) and "<svg" in o:
                    hits.extend(colour_unstyled(o))
            walk(json.load(open(p, encoding="utf-8")))
            if hits:
                print("{}: {} label(s) without mathcolor, e.g. {}".format(p, len(hits), hits[0]))
            total += len(hits)
        print("{} label(s) without mathcolor".format(total))
        return 1 if total else 0
    for p in a.files:
        n = _fix_file(p, a.write)
        if n:
            print("{}: {} label(s)".format(p, n))
        total += n
    print("{} label(s) {}".format(total, "written" if a.write else "to convert (dry run)"))


if __name__ == "__main__":
    sys.exit(main())
