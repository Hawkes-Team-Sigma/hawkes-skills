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
svg_area_leaders.py -- connect a cumulative-area label to the region it labels.

THE DEFECT

On the three-panel subtraction figures the area value is placed at a fixed
offset, not relative to the shaded region. Where the region is wide the label
lands inside it and reads correctly. Where the region is narrow the label ends
up floating over empty curve with nothing tying it to anything:

    panel 1   shaded 10.0-107.5   label at  73.5   inside
    panel 2   shaded 182.0-219.7  label at 251.0   31 units clear of it
    panel 3   shaded 391.7-451.5  label at 527.0   76 units clear of it

A value sitting next to a region it does not touch is what makes these figures
read as arbitrary.

THE HOUSE FIX

The learn-screen figure for the same example (Example 6.2.6) handles the narrow
case with a leader line -- the label stays outside where there is room, and a
short rule runs from it into the region:

    <text class="svgMath" text-anchor="middle" x="20" y="90">0.0465</text>
    <path class="line strokeAxis" d="M30 95 l 15 33"></path>

So: leave a label that already sits inside its region alone, and give every
label that does not a leader back to the region's midpoint. Nothing is removed
-- an earlier pass deleted these labels outright, which diverged from the
learn screen and from the textbook.

Usage:
    python svg_area_leaders.py --root <dir> [--glob PAT] [--apply]
"""

import argparse
import glob as globmod
import json
import os
import re
import sys

SVG_RE = re.compile(r'<svg\b(?P<attrs>[^>]*)>(?P<body>.*?)</svg>', re.S)
TEXT_RE = re.compile(r'<text\b(?P<attrs>[^>]*)>(?P<body>.*?)</text>', re.S)
AREA = re.compile(r'^0?\.\d{2,4}$')
# The blue fill is the region of interest; the pale fill is the remainder.
REGION_FILL = re.compile(r'<path d="([^"]+)"[^>]*fill="(#a9c7e8|#bcd6ec)"', re.I)

EM_DIGIT = 0.60


def label_width(t, size):
    return len(t) * EM_DIGIT * size


def _at(a, n, d=None):
    m = re.search(n + r'="([^"]*)"', a)
    return m.group(1) if m else d


def region_bounds(body):
    """x-extent of every shaded region-of-interest, left to right."""
    out = []
    for m in REGION_FILL.finditer(body):
        xs = [float(t) for t in re.findall(r'[ML]\s*([\d.]+)', m.group(1))]
        if xs:
            out.append((min(xs), max(xs)))
    return sorted(out)


def curve_y_at(body, x):
    """Approximate the curve height at x, so the leader stops on the shape."""
    best, bestdx = None, 1e9
    for m in re.finditer(r'[ML]\s*([\d.]+)\s+([\d.]+)', body):
        px, py = float(m.group(1)), float(m.group(2))
        dx = abs(px - x)
        if dx < bestdx:
            bestdx, best = dx, py
    return best if best is not None else 90.0


def process(svg, stats):
    m = SVG_RE.match(svg)
    if not m:
        return svg
    attrs, body = m.group('attrs'), m.group('body')

    regions = region_bounds(body)
    if not regions:
        return svg

    additions = []
    for tm in TEXT_RE.finditer(body):
        plain = re.sub(r'<[^>]+>', '', tm.group('body')).strip()
        if not AREA.fullmatch(plain):
            continue
        a = tm.group('attrs')
        x, y = _at(a, r'(?<![-\w])x'), _at(a, r'(?<![-\w])y')
        if x is None or y is None:
            continue
        x, y = float(x), float(y)
        size = float(_at(a, 'font-size', '10') or 10)
        w = label_width(plain, size)
        lo, hi = x - w / 2, x + w / 2

        # the region this label belongs to: the nearest one
        reg = min(regions, key=lambda r: abs((r[0] + r[1]) / 2 - x))
        if lo >= reg[0] and hi <= reg[1]:
            stats['already_inside'] += 1
            continue

        mid = (reg[0] + reg[1]) / 2
        top = curve_y_at(body, mid)
        # start just under the label, on the side facing the region
        sx = lo - 2 if mid < x else hi + 2
        sy = y + 5
        ey = min(top + 12, sy + 40)
        if ey <= sy + 4:
            ey = sy + 16
        additions.append(f'<path d="M{sx:.1f} {sy:.1f} L{mid:.1f} {ey:.1f}" '
                         f'fill="none" stroke="#444" stroke-width="0.9"/>')
        stats['leaders'] += 1

    if not additions:
        return svg
    body = body + ''.join(additions)
    stats['figures'] += 1
    return f'<svg{attrs}>{body}</svg>'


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
        st = {'leaders': 0, 'already_inside': 0, 'figures': 0}
        out = walk(doc, st)
        if not st['leaders'] and not st['already_inside']:
            continue
        print(f"  {os.path.basename(p):32} leaders added {st['leaders']:3}  "
              f"labels already inside their region {st['already_inside']:3}  "
              f"figures touched {st['figures']:3}")
        if args.apply:
            json.dump(doc, open(p + '.pre_leaders.bak', 'w', encoding='utf-8'), ensure_ascii=False)
            json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    return 0


if __name__ == '__main__':
    sys.exit(main())
