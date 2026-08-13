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
svg_drop_area_labels.py -- remove the cumulative-area value printed inside a
normal-curve panel.

WHY

The three-panel subtraction figures print the area as a bare decimal inside
each curve (0.9772 - 0.0465 = 0.9307). It lands mid-curve, on top of the dashed
mean line, and there is no room to place it clear of both the line and the
shaded edge -- it reads as clutter rather than as a label.

It is also redundant. The sentence immediately above the figure already states
the same three numbers:

    "First look up the area to the left of z2 = 2.00, which is 0.9772. Second,
     look up the area to the left of z1 = -1.68, which is 0.0465. Finally,
     subtract: 0.9772 - 0.0465 = 0.9307."

So the figure loses no information, and the textbook's own version of this
figure carries the value only where it fits cleanly.

WHAT IT REMOVES

A `<text>` whose whole content is a bare decimal (0.9772, .0465) sitting ABOVE
the axis line -- i.e. inside the curve. Axis ticks, z labels, the panel
operators and anything below the axis are left alone. Nothing is repositioned.

The screen-reader description is untouched: it is real text in the sr-only div
and still gives the areas, so a student who cannot see the figure is unaffected
by removing a visual duplicate.

Usage:
    python svg_drop_area_labels.py --root <dir> [--glob PAT] [--apply]
"""

import argparse
import glob as globmod
import json
import os
import re
import sys

SVG_RE = re.compile(r'<svg\b(?P<attrs>[^>]*)>(?P<body>.*?)</svg>', re.S)
TEXT_RE = re.compile(r'<text\b(?P<attrs>[^>]*)>(?P<body>.*?)</text>', re.S)
# A bare cumulative area: "0.9772", ".0465". NOT "2.00" (a z value) and not a
# whole number, which would be an axis tick.
AREA = re.compile(r'^0?\.\d{2,4}$')


def _at(a, n, d=None):
    m = re.search(n + r'="([^"]*)"', a)
    return m.group(1) if m else d


def process(svg, stats):
    m = SVG_RE.match(svg)
    if not m:
        return svg
    body = m.group('body')

    axis = [float(z.group(1)) for z in re.finditer(r'<line[^>]*\by1="([\d.]+)"', body)]
    if not axis:
        return svg
    axis_y = max(axis)

    drop = []
    for tm in TEXT_RE.finditer(body):
        plain = re.sub(r'<[^>]+>', '', tm.group('body')).strip()
        if not AREA.fullmatch(plain):
            continue
        y = _at(tm.group('attrs'), r'(?<![-\w])y')
        if y is None or float(y) >= axis_y:
            continue                      # below the axis: leave it
        drop.append(tm.span())

    if not drop:
        return svg
    for s, e in sorted(drop, reverse=True):
        body = body[:s] + body[e:]
    stats['removed'] += len(drop)
    stats['figures'] += 1
    return f"<svg{m.group('attrs')}>{body}</svg>"


def walk(node, stats):
    if isinstance(node, str):
        return SVG_RE.sub(lambda m: process(m.group(0), stats), node) if '<svg' in node else node
    if isinstance(node, list):
        return [walk(v, stats) for v in node]
    if isinstance(node, dict):
        return {k: walk(v, stats) for k, v in node.items()}
    return node


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--glob', default='*.json')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()

    for p in sorted(globmod.glob(os.path.join(args.root, args.glob))):
        if '.bak' in p:
            continue
        try:
            doc = json.load(open(p, encoding='utf-8'))
        except (json.JSONDecodeError, OSError):
            continue
        st = {'removed': 0, 'figures': 0}
        out = walk(doc, st)
        if not st['removed']:
            continue
        print(f"  {os.path.basename(p):32} removed {st['removed']:3} area label(s) "
              f"from {st['figures']:3} figure(s)")
        if args.apply:
            json.dump(doc, open(p + '.pre_arealabels.bak', 'w', encoding='utf-8'),
                      ensure_ascii=False)
            json.dump(out, open(p, 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=2)
    return 0


if __name__ == '__main__':
    sys.exit(main())
