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
svg_mean_label.py -- drop the "mu=" prefix from a normal-curve mean label and
put the label back on the shared baseline.

THE PROBLEM

On a normal-curve figure the mean label sits at the centre and a cutoff label
sits wherever the data puts it. When the cutoff is close to the mean the two
labels do not fit side by side, and the author's workaround was to drop one
onto a second baseline. 35 of 40 figures in 6.2.CQ2 are staggered that way.
That is what the reviewer reported as "the values are not aligned in proper
order and appear unevenly positioned".

WHY RESIZING DOES NOT FIX IT

In the 471/500/608 figure the two labels are 21.8 user units apart and
"mu=500" alone is 31.7 units wide at 10.5pt. There is no legible size at which
they clear: at 7pt the gap is still under 5 units. An earlier attempt
(svg_relayout.py) tried to solve this by shrinking, bailed on the rows it could
not solve, and pulled OTHER rows onto one baseline where they then collided --
strictly worse than leaving it alone. That approach is withdrawn.

WHAT ACTUALLY FITS

Removing the "mu=" prefix. The mean is already marked by the dashed vertical
line, so the prefix carries no information the figure does not already show,
and it is 12.7 units of the 31.7. With "500" alone:

    '471' spans 128.8-147.6 ; '500' spans 150.6-169.5   -> clears by 3.0

at the ORIGINAL 10.5pt, with no resizing and nothing displaced. The label then
returns to the shared baseline.

The screen-reader description is untouched: it is real text in the sr-only div
and still says "mean", so nothing is lost for a student who cannot see the
dashed line.

Usage:
    python svg_mean_label.py --root <dir> [--glob PAT] [--apply]
"""

import argparse
import glob as globmod
import json
import os
import re
import sys

EM = {'digit': 0.60, 'upper': 0.72, 'lower': 0.50, 'sub': 0.38,
      'punct': 0.30, 'op': 0.60, 'greek': 0.62, 'space': 0.26}


def adv(c):
    if c.isdigit():
        return EM['digit']
    if c in '₀₁₂₃₄₅₆₇₈₉':
        return EM['sub']
    if c in '.,':
        return EM['punct']
    if c in '=+−-<>≤≥':
        return EM['op']
    if c in 'μσαβπΣ':
        return EM['greek']
    if c == ' ':
        return EM['space']
    return EM['upper'] if c.isupper() else EM['lower']


def width(t, s):
    return sum(adv(c) for c in t) * s


TEXT_RE = re.compile(r'<text\b(?P<attrs>[^>]*)>(?P<body>.*?)</text>', re.S)
SVG_RE = re.compile(r'<svg\b(?P<attrs>[^>]*)>(?P<body>.*?)</svg>', re.S)
# "mu=500", "μ = 1050", with or without spaces.
MEAN_LABEL = re.compile(r'^\s*(?:μ|&mu;|mu)\s*=\s*(?P<val>[-−]?[\d.,]+)\s*$')


def _at(a, n, d=None):
    m = re.search(n + r'="([^"]*)"', a)
    return m.group(1) if m else d


def span_of(l):
    w = width(l['txt'], l['size'])
    if l['anchor'] == 'middle':
        return l['x'] - w / 2, l['x'] + w / 2
    if l['anchor'] == 'end':
        return l['x'] - w, l['x']
    return l['x'], l['x'] + w


def process_svg(svg, stats):
    m = SVG_RE.match(svg)
    if not m:
        return svg
    attrs, body = m.group('attrs'), m.group('body')

    labels = []
    for tm in TEXT_RE.finditer(body):
        a, t = tm.group('attrs'), tm.group('body')
        plain = re.sub(r'<[^>]+>', '', t).strip()
        x, y = _at(a, r'(?<![-\w])x'), _at(a, r'(?<![-\w])y')
        if not plain or x is None or y is None:
            continue
        labels.append({'span': tm.span(), 'x': float(x), 'y': float(y),
                       'size': float(_at(a, 'font-size', '12') or 12),
                       'anchor': _at(a, 'text-anchor', 'start'),
                       'txt': plain, 'raw': tm.group(0)})

    mean = next((l for l in labels if MEAN_LABEL.match(l['txt'])), None)
    if mean is None:
        return svg

    val = MEAN_LABEL.match(mean['txt']).group('val')
    shortened = dict(mean, txt=val)

    # Which baseline should the labels share? The one most of them are on.
    counts = {}
    for l in labels:
        counts[round(l['y'])] = counts.get(round(l['y']), 0) + 1
    base = max(counts, key=lambda k: (counts[k], -k))

    # Everything that would share that baseline once the strays come home.
    row = [l for l in labels if abs(round(l['y']) - base) <= 15]
    trial = [shortened if l is mean else dict(l, y=base) for l in row]

    spans = sorted(span_of(l) for l in trial)
    if any(spans[i + 1][0] - spans[i][1] < 2.0 for i in range(len(spans) - 1)):
        # Even without the prefix they do not fit. Shorten the label anyway --
        # it is still an improvement -- but leave the staggering in place
        # rather than creating an overlap.
        stats['shortened_only'] += 1
        seg = re.sub(r'>\s*' + re.escape(mean['txt']) + r'\s*<', f'>{val}<', mean['raw'])
        return svg.replace(mean['raw'], seg, 1)

    edits = []
    for l in row:
        raw = l['raw']
        new = raw
        if l is mean:
            new = re.sub(r'>\s*' + re.escape(mean['txt']) + r'\s*<', f'>{val}<', new)
            stats['prefix_dropped'] += 1
        if round(l['y']) != base:
            new = re.sub(r'((?<![-\w])y=")[\d.]+(")', rf'\g<1>{base:g}\g<2>', new, count=1)
            stats['unstaggered'] += 1
        if new != raw:
            edits.append((raw, new))

    for raw, new in edits:
        svg = svg.replace(raw, new, 1)
    return svg


def walk(node, stats):
    if isinstance(node, str):
        return SVG_RE.sub(lambda m: process_svg(m.group(0), stats), node) if '<svg' in node else node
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

    rows = []
    for p in sorted(globmod.glob(os.path.join(args.root, args.glob))):
        if '.bak' in p:
            continue
        try:
            doc = json.load(open(p, encoding='utf-8'))
        except (json.JSONDecodeError, OSError):
            continue
        stats = {'prefix_dropped': 0, 'unstaggered': 0, 'shortened_only': 0}
        out = walk(doc, stats)
        if not any(stats.values()):
            continue
        rows.append((os.path.basename(p), stats))
        if args.apply:
            json.dump(doc, open(p + '.pre_meanlabel.bak', 'w', encoding='utf-8'), ensure_ascii=False)
            json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

    mode = 'APPLIED' if args.apply else 'DRY RUN'
    print(f"[{mode}] {len(rows)} file(s)   "
          f"prefix dropped {sum(r[1]['prefix_dropped'] for r in rows)}   "
          f"pulled onto one baseline {sum(r[1]['unstaggered'] for r in rows)}   "
          f"shortened but still staggered {sum(r[1]['shortened_only'] for r in rows)}")
    for n, s in rows:
        print(f"    {n:34} dropped={s['prefix_dropped']:4} unstaggered={s['unstaggered']:4} "
              f"still_staggered={s['shortened_only']:4}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
