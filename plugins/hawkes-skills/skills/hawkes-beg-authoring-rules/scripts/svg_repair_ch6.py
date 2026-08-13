#!/usr/bin/env python3
"""
WITHDRAWN 2026-08-13 -- superseded by house_figure.py.

This script PATCHED a shipped figure. The house does not patch figures; it
generates them from a mean, an SD and cut-offs on a fixed axis, and the
exact geometry is now known (references/FIGURE_STANDARD.md section 0).
Every patching pass introduced a defect the previous one had not. Kept
only as a record of what was tried.
"""
"""
svg_repair_ch6.py -- fix the Chapter 6 figures the accessibility/SME review
raised (2026-08-13), and name every one of them properly.

Reported by the reviewer:
  1. maths in the SVGs renders in a large font and overlaps other values in
     some iterations; values look unevenly positioned
  2. the numeral 0 reads as the letter O
  3. <title>/<desc>: "Syam will share how the SVG code should be written"
     -- that specification is the one already in hand (Question Builder
     Accessibility Support), so it is applied here rather than waited for.

A fifth "finding" was withdrawn: a first pass reported eight SVGs at width="2"
against a 440-unit viewBox. That was a bad regex -- r'\bwidth=' also matches
stroke-width="2", because \b applies after the hyphen. The width guard below is
kept, with a correct pattern, and finds nothing. Worth remembering before
reporting a defect measured with a word boundary.

WHAT EACH FIX IS AND WHY

  numerals   Georgia is an OLDSTYLE-figure face: its 0 is x-height and
             ring-shaped, so at 10-11px it is genuinely hard to tell from a
             capital O. Numeric labels move to a lining sans stack; letters
             stay in Georgia so x, z and mu still read as mathematics. This is
             the actual cause of report 2 -- not a stray character.

  operators  6.2.CQ2 sets the panel operators (minus, equals) at font-size 20
             while every other label in the same figure is 10-13. That is
             report 1's "large font": the operator is nearly twice the size of
             its neighbours and crowds them.

  z labels   'z1=-0.3600' collides with the mean '0' label -- up to 22 units of
             overlap. The labels carry FOUR decimals while the step's own
             answer accuracy is TWO, so the figure contradicts the rounding the
             question asks for. Rounding the label to 2 dp fixes the collision
             and the inconsistency together.

  ticks      Axis ticks in 6.3.CQ3 / 6.3.CQ6 / 6.4.RD3 collide with each other
             ('120'/'121', '6.9'/'7'). Alternate labels are dropped where
             neighbours overlap, keeping the first and last; the tick MARKS
             stay, only the text goes.

  naming     role="img" + aria-labelledby -> a short <title id> and the
             description in a trailing <div class="sr-only">, per section 4b of
             ACCESSIBILITY_MARKUP_STANDARDS. The existing <desc> is the source
             of the description; <desc> is dropped because readers do not
             reliably announce it, which is the whole reason for the change.

Usage:
    python svg_repair_ch6.py --root "<Chapter 6 dir>" [--apply] [--report out.csv]
"""

import argparse
import csv
import json
import os
import re
import sys

# --- typography -------------------------------------------------------------
# Lining figures, so 0 cannot be mistaken for O. Kept to faces that ship
# everywhere QB renders; the fallback chain ends at a generic sans.
NUM_FONT = "'DejaVu Sans','Segoe UI',Arial,Helvetica,sans-serif"
SERIF = "Georgia,serif"

# Anything at or above this is an operator blown out of proportion to the
# labels around it (measured: the rest of the chapter runs 10-13).
OVERSIZE = 18.0
OPERATOR_SIZE = 13.0

# A label is "numeric" when it is digits/decimal/sign only -- possibly with a
# variable prefix like "z1=" which stays in the serif face via a tspan.
NUMERIC_ONLY = re.compile(r'^[\s−+\-]?[\d.,]+$')
Z_LABEL = re.compile(r'^(?P<lead>[A-Za-z]₀?[₁-₉]?\s*=\s*)'
                     r'(?P<num>[−\-+]?\d+\.\d+)$')

TEXT_RE = re.compile(r'<text\b(?P<attrs>[^>]*)>(?P<body>.*?)</text>', re.S)
SVG_RE = re.compile(r'<svg\b(?P<attrs>[^>]*)>(?P<body>.*?)</svg>', re.S)

# Advance widths in em, by character class -- enough to find collisions.
_W = {'digit': .50, 'lower': .48, 'upper': .68, 'sub': .32,
      'sign': .55, 'dot': .26, 'eq': .55, 'space': .24}


def _adv(ch):
    if ch.isdigit():
        return _W['digit']
    if ch in '₀₁₂₃₄₅₆₇₈₉':
        return _W['sub']
    if ch == '.':
        return _W['dot']
    if ch == '=':
        return _W['eq']
    if ch in '−-+':
        return _W['sign']
    if ch == ' ':
        return _W['space']
    return _W['upper'] if ch.isupper() else _W['lower']


def text_width(t, size):
    return sum(_adv(c) for c in t) * size


def _attr(attrs, name, default=None):
    m = re.search(name + r'="([^"]*)"', attrs)
    return m.group(1) if m else default


def _set_attr(attrs, name, value):
    if re.search(name + r'="[^"]*"', attrs):
        return re.sub(name + r'="[^"]*"', f'{name}="{value}"', attrs)
    return attrs + f' {name}="{value}"'


class Stats:
    def __init__(self):
        self.numerals = self.operators = self.zlabels = 0
        self.ticks = self.widths = self.named = self.staggered = 0


def repair_svg(svg, stats, seq):
    """Return the repaired <svg>...</svg> plus its trailing sr-only div."""
    m = SVG_RE.match(svg)
    if not m:
        return svg
    attrs, body = m.group('attrs'), m.group('body')

    # -- 4. a width attribute that bears no relation to the viewBox ----------
    vb = _attr(attrs, 'viewBox')
    # NB: r'\bwidth' also matches stroke-width="2" -- \b applies after the
    # hyphen. That produced a phantom "eight SVGs are 2px wide" finding.
    # Require the attribute to start the token.
    w = _attr(attrs, r'(?<![-\w])width')
    if vb and w:
        try:
            vbw = float(vb.split()[2])
            if float(w) < vbw * 0.5:
                attrs = _set_attr(attrs, r'(?<![-\w])width', str(int(vbw)))
                attrs = re.sub(r'style="width:\s*[\d.]+px', f'style="width:{int(vbw)}px', attrs)
                stats.widths += 1
        except (ValueError, IndexError):
            pass

    # -- 1/2. per-<text> typography -----------------------------------------
    def fix_text(tm):
        a, t = tm.group('attrs'), tm.group('body')
        plain = re.sub(r'<[^>]+>', '', t)
        size = float(_attr(a, 'font-size', '12') or 12)

        # operator blown out of scale with its neighbours
        if size >= OVERSIZE and plain.strip() in ('−', '-', '=', '+', '×'):
            a = _set_attr(a, 'font-size', str(OPERATOR_SIZE))
            stats.operators += 1

        # z label carrying more decimals than the step grades to
        zm = Z_LABEL.match(plain.strip())
        if zm:
            num = zm.group('num')
            if len(num.split('.')[1]) > 2:
                short = f"{float(num.replace(chr(8722), '-')):.2f}"
                if short.startswith('-'):
                    short = '−' + short[1:]
                t = zm.group('lead') + short
                plain = t
                stats.zlabels += 1

        # numerals in a lining face; leave letters in the serif
        if NUMERIC_ONLY.match(plain.strip()) and 'font-family' in a:
            if SERIF in (_attr(a, 'font-family') or ''):
                a = _set_attr(a, 'font-family', NUM_FONT)
                stats.numerals += 1
        return f'<text{a}>{t}</text>'

    body = TEXT_RE.sub(fix_text, body)

    # -- 3. thin colliding tick labels ---------------------------------------
    body = thin_ticks(body, stats)

    # -- naming: role=img + aria-labelledby + <g aria-hidden> + sr-only div ---
    # The authored <title> here is a full sentence ("Normal curve of scores
    # with the region between two scores shaded.") and <desc> adds the axis
    # detail. aria-labelledby names DESC first, then TITLE, so the description
    # has to be the complete one and the title the short handle -- otherwise a
    # reader hears the axis fragment before it knows what the figure is.
    title = re.search(r'<title[^>]*>(.*?)</title>', body, re.S)
    desc = re.search(r'<desc[^>]*>(.*?)</desc>', body, re.S)
    t_raw = (title.group(1).strip() if title else '')
    d_raw = (desc.group(1).strip() if desc else '')

    full = ' '.join(x for x in (t_raw, d_raw) if x).strip()
    desc_txt = full or 'Figure'
    # Short handle: the leading noun phrase of the authored title -- but only
    # where that leaves something meaningful. Splitting "Area left of z2 minus
    # area left of z1 equals area between." at " of " yields "Area left", which
    # names nothing. Accept a prefix only if it is a plausible label on its own.
    title_txt = (t_raw or 'Figure').rstrip(' .')
    if len(title_txt) > 60:
        for sep in (', ', '. ', ' with ', ' showing ', ' of '):
            i = title_txt.find(sep)
            if 12 <= i <= 60:
                title_txt = title_txt[:i]
                break
        else:
            title_txt = title_txt[:60].rsplit(' ', 1)[0]
    title_txt = title_txt.rstrip(' .,;:') or 'Figure'

    seq[0] += 1
    tid, did = f'ch6Title{seq[0]}', f'ch6Desc{seq[0]}'

    body = re.sub(r'<title[^>]*>.*?</title>', '', body, flags=re.S)
    body = re.sub(r'<desc[^>]*>.*?</desc>', '', body, flags=re.S)

    if 'aria-labelledby' not in attrs:
        attrs = re.sub(r'\s*role="[^"]*"', '', attrs).rstrip()
        attrs += f' role="img" aria-labelledby="{did} {tid}"'
        stats.named += 1

    body = (f'<title id="{tid}">{title_txt}</title>'
            f'<g aria-hidden="true">{body}</g>')
    return (f'<svg{attrs}>{body}</svg>'
            f'<div class="sr-only" id="{did}">{desc_txt}</div>')


MIN_TICK_SIZE = 9.0


def thin_ticks(body, stats):
    """Resolve label collisions on a shared baseline.

    Three cases, in order of how much they cost the reader:

    1. A bare '0' colliding with a z label. On a standard normal curve the
       mean is ALWAYS 0 and is already drawn as a dashed line, whereas the
       cutoff is the value that varies per iteration. Drop the '0'.
    2. Three or more ticks colliding: drop alternates, keeping the endpoints.
    3. Exactly two colliding ticks -- both are endpoints, so neither can go.
       Shrink both until they clear, down to MIN_TICK_SIZE.
    """
    items = []
    for tm in TEXT_RE.finditer(body):
        a, t = tm.group('attrs'), tm.group('body')
        plain = re.sub(r'<[^>]+>', '', t).strip()
        x, y = _attr(a, r'(?<![-\w])x'), _attr(a, r'(?<![-\w])y')
        if x is None or y is None or not plain:
            continue
        size = float(_attr(a, 'font-size', '12') or 12)
        anchor = _attr(a, 'text-anchor', 'start')
        w = text_width(plain, size)
        left = float(x) - w / 2 if anchor == 'middle' else (float(x) - w if anchor == 'end' else float(x))
        items.append({'span': tm.span(), 'y': round(float(y)), 'l': left,
                      'r': left + w, 'txt': plain, 'size': size,
                      'numeric': bool(NUMERIC_ONLY.match(plain))})

    rows = {}
    for it in items:
        rows.setdefault(it['y'], []).append(it)

    drop, shrink, stagger = [], [], []
    for y, row in rows.items():
        row.sort(key=lambda d: d['l'])

        # 1. the redundant mean label
        gone = set()
        for i in range(len(row) - 1):
            a, b = row[i], row[i + 1]
            if b['l'] - a['r'] >= 1.0:
                continue
            for zero, other in ((a, b), (b, a)):
                if zero['txt'] == '0' and Z_LABEL.match(other['txt']):
                    if id(zero) not in gone:
                        drop.append(zero['span'])
                        gone.add(id(zero))
                    break
        row = [r for r in row if id(r) not in gone]

        # 2/3. numeric ticks still colliding
        ticks = [r for r in row if r['numeric']]
        clash = [i for i in range(len(ticks) - 1)
                 if ticks[i + 1]['l'] - ticks[i]['r'] < 1.0]
        if not clash:
            continue
        if len(ticks) > 2:
            i = 1
            while i < len(ticks) - 1:
                if ticks[i]['l'] - ticks[i - 1]['r'] < 1.0:
                    drop.append(ticks[i]['span'])
                    i += 2
                else:
                    i += 1
        else:
            worst = min(ticks[i + 1]['l'] - ticks[i]['r'] for i in clash)
            sizes = []
            for t in ticks:
                need = t['size'] * (1 - (abs(worst) + 2) / max(t['r'] - t['l'], 1))
                new = max(MIN_TICK_SIZE, round(need, 1))
                sizes.append(new)
                shrink.append((t['span'], new))
            # 4. Two ticks so close that even the floor size will not separate
            #    them (6.4.RD3: the mean and a cutoff 14.7 units apart on a
            #    460-wide figure). Neither can be dropped -- both are values the
            #    reader needs -- so stagger the left one onto a second row.
            #    Shrinking further would just make both unreadable.
            scale = min(sizes) / max(ticks[0]['size'], 1)
            still = (ticks[1]['l'] - (ticks[0]['l'] + (ticks[0]['r'] - ticks[0]['l']) * scale))
            if still < 1.0:
                stagger.append((ticks[0]['span'], round(min(sizes) + 3, 1)))

    stats.ticks += len(drop)
    stag = {s: dy for (s, e), dy in stagger}
    edits = ([(s, e, 'drop', None) for s, e in drop] +
             [(s, e, 'size', v) for (s, e), v in shrink])
    for s, e, kind, val in sorted(edits, key=lambda z: -z[0]):
        if kind == 'drop':
            body = body[:s] + body[e:]
            continue
        seg = re.sub(r'font-size="[\d.]+"', f'font-size="{val}"', body[s:e])
        if s in stag:                       # move onto a second row
            dy = stag[s]
            m = re.search(r'(?<![-\w])y="([\d.]+)"', seg)
            if m:
                seg = seg[:m.start(1)] + str(round(float(m.group(1)) + dy, 1)) + seg[m.end(1):]
                stats.staggered += 1
        body = body[:s] + seg + body[e:]
    return body


def process(doc, stats, seq):
    if isinstance(doc, str):
        if '<svg' not in doc:
            return doc
        return SVG_RE.sub(lambda m: repair_svg(m.group(0), stats, seq), doc)
    if isinstance(doc, list):
        return [process(v, stats, seq) for v in doc]
    if isinstance(doc, dict):
        return {k: process(v, stats, seq) for k, v in doc.items()}
    return doc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--report')
    args = ap.parse_args()

    rows = []
    for fn in sorted(os.listdir(args.root)):
        if not fn.endswith('.json') or '.bak' in fn:
            continue
        p = os.path.join(args.root, fn)
        try:
            doc = json.load(open(p, encoding='utf-8'))
        except (json.JSONDecodeError, OSError):
            continue
        raw = json.dumps(doc)
        if '<svg' not in raw:
            continue
        stats, seq = Stats(), [0]
        out = process(doc, stats, seq)
        touched = (stats.numerals + stats.operators + stats.zlabels +
                   stats.ticks + stats.widths + stats.named)
        if not touched:
            continue
        rows.append((fn, stats.named, stats.numerals, stats.operators,
                     stats.zlabels, stats.ticks, stats.widths))
        if args.apply:
            with open(p + '.pre_svgfix.bak', 'w', encoding='utf-8') as f:
                json.dump(doc, f, ensure_ascii=False)
            with open(p, 'w', encoding='utf-8') as f:
                json.dump(out, f, ensure_ascii=False, indent=2)

    mode = 'APPLIED' if args.apply else 'DRY RUN'
    tot = [sum(r[i] for r in rows) for i in range(1, 7)]
    print(f"[{mode}] {len(rows)} file(s)")
    print(f"  named {tot[0]}   numerals {tot[1]}   operators {tot[2]}   "
          f"z-labels {tot[3]}   ticks dropped {tot[4]}   widths {tot[5]}")
    for r in rows:
        print(f"    {r[0]:34} named={r[1]:4} num={r[2]:4} op={r[3]:3} "
              f"z={r[4]:3} tick={r[5]:3} w={r[6]:2}")
    if args.report:
        with open(args.report, 'w', newline='', encoding='utf-8') as f:
            wr = csv.writer(f)
            wr.writerow(['file', 'named', 'numerals', 'operators',
                         'z_labels', 'ticks_dropped', 'widths'])
            wr.writerows(rows)
    return 0


if __name__ == '__main__':
    sys.exit(main())
