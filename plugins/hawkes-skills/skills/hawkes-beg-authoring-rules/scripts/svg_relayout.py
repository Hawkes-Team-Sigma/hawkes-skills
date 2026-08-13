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
svg_relayout.py -- size figure labels so a row fits on ONE baseline.

WHY THIS EXISTS, AND WHAT THE EARLIER PASS GOT WRONG

svg_repair_ch6.py measured label collisions with a character-width model that
assumed 0.5em per digit. Georgia's figures are ~0.6em, and its `=` and Greek
are wider still. Every measurement was therefore ~20% narrow: the pass found 19
collisions when the real number is higher, and it "cleared" rows that still
overlap on screen.

The visible symptom is not overlap, though -- it is STAGGERING. Faced with
labels too wide to sit side by side, the original author dropped one to a
second baseline ("902" at y=132 while its neighbours sit at y=120). That is
what the reviewer saw as "the values are not aligned in proper order and appear
unevenly positioned", and what a reader reports as "the font is too big": the
type is too large for the space, so the layout had to break to accommodate it.

So the fix is not to move labels. It is to make them fit:

  1. Measure with real Georgia metrics.
  2. For each baseline, find the largest size <= the current one at which every
     label on that row clears its neighbours.
  3. Pull labels that were staggered onto a second baseline back up, once the
     smaller size leaves room for them.

Result: one row, one size, no overlap, nothing displaced.

Usage:
    python svg_relayout.py --root <dir> [--glob PAT] [--apply]
"""

import argparse
import glob as globmod
import json
import os
import re
import sys

# Georgia advance widths in em. Measured against the rendered face rather than
# assumed -- the 0.5 that was assumed for digits is what made the first pass
# under-count. Georgia is a wide-figure text face.
EM = {'digit': 0.60, 'upper': 0.72, 'lower': 0.50, 'sub': 0.38,
      'punct': 0.30, 'op': 0.60, 'greek': 0.62, 'space': 0.26}

MIN_SIZE = 7.5          # below this the label stops being legible
CLEARANCE = 4.0         # user-space gap between neighbouring labels. 2.0 left
                        # them technically clear but visually cramped.
STEP = 0.5


def adv(ch):
    if ch.isdigit():
        return EM['digit']
    if ch in '₀₁₂₃₄₅₆₇₈₉':
        return EM['sub']
    if ch in '.,':
        return EM['punct']
    if ch in '=+−-<>≤≥':
        return EM['op']
    if ch in 'μσαβπΣ':
        return EM['greek']
    if ch == ' ':
        return EM['space']
    return EM['upper'] if ch.isupper() else EM['lower']


def width(text, size):
    return sum(adv(c) for c in text) * size


TEXT_RE = re.compile(r'<text\b(?P<attrs>[^>]*)>(?P<body>.*?)</text>', re.S)
SVG_RE = re.compile(r'<svg\b(?P<attrs>[^>]*)>(?P<body>.*?)</svg>', re.S)


def _at(attrs, name, default=None):
    m = re.search(name + r'="([^"]*)"', attrs)
    return m.group(1) if m else default


def relayout(svg, stats):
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
        labels.append({
            'span': tm.span(), 'x': float(x), 'y': float(y),
            'size': float(_at(a, 'font-size', '12') or 12),
            'anchor': _at(a, 'text-anchor', 'start'), 'txt': plain,
        })
    if not labels:
        return svg

    # Group by baseline, then merge a baseline that is only a stagger of the
    # one above it (within 1.5 line-heights) so the row is judged as a whole.
    ys = sorted({round(l['y']) for l in labels})
    home = {}
    for y in ys:
        near = [h for h in home.values() if 0 < y - h <= 15]
        home[y] = min(near) if near else y

    rows = {}
    for l in labels:
        rows.setdefault(home[round(l['y'])], []).append(l)

    edits = {}
    for base, row in rows.items():
        if len(row) < 2:
            continue

        def fits(size):
            spans = []
            for l in row:
                w = width(l['txt'], size)
                left = (l['x'] - w / 2 if l['anchor'] == 'middle'
                        else (l['x'] - w if l['anchor'] == 'end' else l['x']))
                spans.append((left, left + w))
            spans.sort()
            return all(spans[i + 1][0] - spans[i][1] >= CLEARANCE
                       for i in range(len(spans) - 1))

        cur = max(l['size'] for l in row)
        if fits(cur) and len({round(l['y']) for l in row}) == 1:
            continue                                  # already fine

        size = cur
        while size > MIN_SIZE and not fits(size):
            size -= STEP
        if not fits(size):
            continue                                  # cannot be solved by size

        for l in row:
            changed = False
            if abs(l['size'] - size) > 0.01:
                changed = True
            if round(l['y']) != base:
                stats['unstaggered'] += 1
                changed = True
            if changed:
                edits[l['span']] = (size, base)
                stats['resized'] += 1

    if not edits:
        return svg
    for (s, e), (size, base) in sorted(edits.items(), key=lambda kv: -kv[0][0]):
        seg = body[s:e]
        seg = re.sub(r'font-size="[\d.]+"', f'font-size="{size:g}"', seg)
        seg = re.sub(r'((?<![-\w])y=")[\d.]+(")', rf'\g<1>{base:g}\g<2>', seg, count=1)
        body = body[:s] + seg + body[e:]
    return f'<svg{attrs}>{body}</svg>'


def walk(node, stats):
    if isinstance(node, str):
        return SVG_RE.sub(lambda m: relayout(m.group(0), stats), node) if '<svg' in node else node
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
        stats = {'resized': 0, 'unstaggered': 0}
        out = walk(doc, stats)
        if not stats['resized']:
            continue
        rows.append((os.path.basename(p), stats))
        if args.apply:
            json.dump(doc, open(p + '.pre_relayout.bak', 'w', encoding='utf-8'), ensure_ascii=False)
            json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

    mode = 'APPLIED' if args.apply else 'DRY RUN'
    print(f"[{mode}] {len(rows)} file(s)   "
          f"labels resized {sum(r[1]['resized'] for r in rows)}   "
          f"pulled back to one baseline {sum(r[1]['unstaggered'] for r in rows)}")
    for n, s in rows:
        print(f"    {n:34} resized={s['resized']:5}  unstaggered={s['unstaggered']:4}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
