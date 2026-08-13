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
svg_widen.py -- give a figure's labels room by widening its coordinate space,
so every label sits on ONE baseline at full size.

THE REQUIREMENT

No label may be dropped to a second line. A value pushed below its neighbours
is what the reviewer reported as "not aligned in proper order and unevenly
positioned", and it is the thing to eliminate -- not to tidy up.

WHY THE OBVIOUS FIXES DO NOT WORK

  Scale the image up.   Text and gaps scale together, so the overlap in user
                        units is identical. A bigger picture, same collision.
  Shrink the font.      In the 382/400 figure the two labels are 13.5 user
                        units apart and a three-digit label needs ~19. Clearing
                        them needs ~6.3pt, which is unreadable. An earlier
                        attempt (svg_relayout.py, withdrawn) shrank what it
                        could, gave up on the rest, and pulled other rows
                        together into fresh overlaps -- worse than untouched.

WHAT WORKS

Widening the coordinate space changes the RATIO of label width to label
spacing, which is the only thing that matters. Multiply every x by k and the
viewBox width by k; the labels stay the same size in user units but move
further apart. Render at a proportionally larger pixel width and the type ends
up nearly unchanged on screen:

    viewBox 320 -> 560 (k=1.75), width 440 -> 700
    text 14.4px -> 13.1px       382/400 gap  -7.4px -> +5.9px

k is chosen per figure: the smallest value from WIDEN_STEPS at which every row
fits on one baseline at the authored font size. Only if no k succeeds does the
figure fall back to a modest font reduction, and even then the labels stay on
one line.

Usage:
    python svg_widen.py --root <dir> [--glob PAT] [--apply] [--max-px 700]
"""

import argparse
import glob as globmod
import json
import os
import re
import sys

EM = {'digit': 0.60, 'upper': 0.72, 'lower': 0.50, 'sub': 0.38,
      'punct': 0.30, 'op': 0.60, 'greek': 0.62, 'space': 0.26}
WIDEN_STEPS = (1.0, 1.25, 1.4, 1.6, 1.75, 2.0, 2.25, 2.5)
FONT_FALLBACK = (1.0, 0.92, 0.85, 0.78)
CLEAR = 3.0                      # user-space gap required between labels
TARGET_SCALE = 1.25              # rendered px per user unit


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


def _at(a, n, d=None):
    m = re.search(n + r'="([^"]*)"', a)
    return m.group(1) if m else d


def read_labels(body):
    out = []
    for tm in TEXT_RE.finditer(body):
        a, t = tm.group('attrs'), tm.group('body')
        plain = re.sub(r'<[^>]+>', '', t).strip()
        x, y = _at(a, r'(?<![-\w])x'), _at(a, r'(?<![-\w])y')
        if not plain or x is None or y is None:
            continue
        out.append({'raw': tm.group(0), 'x': float(x), 'y': float(y),
                    'size': float(_at(a, 'font-size', '12') or 12),
                    'anchor': _at(a, 'text-anchor', 'start'), 'txt': plain})
    return out


def rows_of(labels):
    """Group labels into visual rows, merging a stagger into its home row."""
    ys = sorted({round(l['y']) for l in labels})
    home = {}
    for y in ys:
        near = [h for h in home.values() if 0 < y - h <= 16]
        home[y] = min(near) if near else y
    rows = {}
    for l in labels:
        rows.setdefault(home[round(l['y'])], []).append(l)
    return rows


def row_fits(row, k, fscale):
    spans = []
    for l in row:
        w = width(l['txt'], l['size'] * fscale)
        x = l['x'] * k
        left = x - w / 2 if l['anchor'] == 'middle' else (x - w if l['anchor'] == 'end' else x)
        spans.append((left, left + w))
    spans.sort()
    return all(spans[i + 1][0] - spans[i][1] >= CLEAR for i in range(len(spans) - 1))


def transform(svg, k, fscale, px):
    out = re.sub(r'viewBox="([\d.-]+) ([\d.-]+) ([\d.]+) ([\d.]+)"',
                 lambda m: f'viewBox="{m.group(1)} {m.group(2)} {float(m.group(3))*k:g} {m.group(4)}"',
                 svg, count=1)
    if re.search(r'(?<![-\w])width="[\d.]+"', out):
        out = re.sub(r'(?<![-\w])width="[\d.]+"', f'width="{px:g}"', out, count=1)
    else:
        out = out.replace('<svg', f'<svg width="{px:g}"', 1)
    out = re.sub(r'style="width:\s*[\d.]+px', f'style="width:{px:g}px', out, count=1)
    if k != 1.0:
        out = re.sub(r'(?<![-\w])(x|x1|x2|cx)="([-\d.]+)"',
                     lambda m: f'{m.group(1)}="{float(m.group(2))*k:.1f}"', out)

        def pathfix(pm):
            """Scale only the X of every coordinate pair.

            The path data is written "M10.0 182.0 L14.7 182.0" -- the command
            letter is GLUED to the first number, with no space. An earlier
            version split on whitespace and tested `t in ('M','L')`, which never
            matched 'M10.0'; every token then fell through to "scale any number
            I see", so the Y coordinates were scaled and the X were not. The
            curve stretched downward and detached from its own axis.

            Parse commands and numbers properly instead, and scale strictly the
            first number of each pair.
            """
            d = pm.group(1)
            tok = re.findall(r'([MmLlHhVvCcSsQqTtAaZz])|(-?\d*\.?\d+)', d)
            out_parts, cmd, idx = [], None, 0
            for letter, num in tok:
                if letter:
                    cmd, idx = letter, 0
                    out_parts.append(letter)
                    continue
                v = float(num)
                if cmd in ('H', 'h'):
                    v *= k                       # horizontal: always an X
                elif cmd in ('V', 'v'):
                    pass                         # vertical: always a Y
                elif idx % 2 == 0:
                    v *= k                       # even index in a pair = X
                out_parts.append(f"{v:g}")
                idx += 1
            s2, prev = '', ''
            for p_ in out_parts:
                if p_.isalpha():
                    s2 += p_
                else:
                    s2 += ('' if prev.isalpha() else ' ') + p_
                prev = p_
            return 'd="' + s2 + '"'
        out = re.sub(r'd="([^"]+)"', pathfix, out)
    if fscale != 1.0:
        out = re.sub(r'font-size="([\d.]+)"',
                     lambda m: f'font-size="{float(m.group(1))*fscale:.1f}"', out)
    return out


def unstagger(svg):
    """Put every label back on its row's dominant baseline."""
    m = SVG_RE.match(svg)
    attrs, body = m.group('attrs'), m.group('body')
    labels = read_labels(body)
    n = 0
    for base, row in rows_of(labels).items():
        counts = {}
        for l in row:
            counts[round(l['y'])] = counts.get(round(l['y']), 0) + 1
        home = max(counts, key=lambda z: (counts[z], -z))
        for l in row:
            if round(l['y']) != home:
                new = re.sub(r'((?<![-\w])y=")[\d.]+(")', rf'\g<1>{home:g}\g<2>', l['raw'], count=1)
                body = body.replace(l['raw'], new, 1)
                n += 1
    return f'<svg{attrs}>{body}</svg>', n


def process(svg, stats, max_px):
    m = SVG_RE.match(svg)
    if not m:
        return svg
    labels = read_labels(m.group('body'))
    if not labels:
        return svg
    vb = re.search(r'viewBox="[\d.-]+ [\d.-]+ ([\d.]+)', svg)
    if not vb:
        return svg
    vbw = float(vb.group(1))
    rows = rows_of(labels)

    chosen = None
    for fscale in FONT_FALLBACK:
        for k in WIDEN_STEPS:
            if vbw * k * TARGET_SCALE > max_px * 1.35:
                break
            if all(row_fits(r, k, fscale) for r in rows.values()):
                chosen = (k, fscale)
                break
        if chosen:
            break
    if not chosen:
        chosen = (WIDEN_STEPS[-1], FONT_FALLBACK[-1])
        stats['unsolved'] += 1

    k, fscale = chosen
    # A figure that already fits keeps its authored width. Applying TARGET_SCALE
    # to everything shrank untouched figures from 440px to 400px -- a 9%
    # reduction nobody asked for, on figures that had no problem.
    if k == 1.0 and fscale == 1.0:
        cur_px = _at(m.group('attrs'), r'(?<![-\w])width')
        px = float(cur_px) if cur_px else round(vbw * TARGET_SCALE)
    else:
        px = min(max_px, round(vbw * k * TARGET_SCALE))
    out = transform(svg, k, fscale, px)
    out, moved = unstagger(out)
    if k != 1.0:
        stats['widened'] += 1
    if fscale != 1.0:
        stats['font_reduced'] += 1
    stats['unstaggered'] += moved
    stats['figures'] += 1
    return out


def walk(node, stats, max_px):
    if isinstance(node, str):
        return SVG_RE.sub(lambda m: process(m.group(0), stats, max_px), node) if '<svg' in node else node
    if isinstance(node, list):
        return [walk(v, stats, max_px) for v in node]
    if isinstance(node, dict):
        return {k: walk(v, stats, max_px) for k, v in node.items()}
    return node


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--glob', default='*.json')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--max-px', type=int, default=700)
    args = ap.parse_args()

    for p in sorted(globmod.glob(os.path.join(args.root, args.glob))):
        if '.bak' in p:
            continue
        try:
            doc = json.load(open(p, encoding='utf-8'))
        except (json.JSONDecodeError, OSError):
            continue
        st = {'figures': 0, 'widened': 0, 'font_reduced': 0,
              'unstaggered': 0, 'unsolved': 0}
        out = walk(doc, st, args.max_px)
        if not st['figures']:
            continue
        print(f"  {os.path.basename(p):32} figures={st['figures']:3} widened={st['widened']:3} "
              f"font_reduced={st['font_reduced']:3} labels_raised={st['unstaggered']:3} "
              f"unsolved={st['unsolved']:2}")
        if args.apply:
            json.dump(doc, open(p + '.pre_widen.bak', 'w', encoding='utf-8'), ensure_ascii=False)
            json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    return 0


if __name__ == '__main__':
    sys.exit(main())
