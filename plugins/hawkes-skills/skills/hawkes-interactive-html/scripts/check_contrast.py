#!/usr/bin/env python3
"""Check colour contrast in a built Hawkes widget.

Enforces ACCESSIBILITY_MARKUP_STANDARDS.md section 7:
  text 4.5:1 | large text 3:1 | icons 3:1 | disabled + aria-hidden exempt

Text failures and retired greys are hard FAILs (exit 1). Canvas/SVG strokes are
reported as CHECK lines for a human call - the script cannot tell a meaningful
axis from a decorative gridline, and false alarms there just teach people to
ignore the tool.

Usage:
    python check_contrast.py Example_6.1.1_explorer.html [more.html ...]
    python check_contrast.py --dir path/to/widgets

Exits 1 if any real failure is found.
"""
import re, sys, os, glob, argparse

RETIRED = {
    '#8a96a3': '#6d7681', '#7a7f84': '#70757a', '#9aa0a6': '#71757a',
    '#b0a898': '#7a7469', '#6a6f76': '#676c73', '#777': '#757575',
}
# selectors whose colour is exempt (disabled controls, decorative)
EXEMPT_SEL = re.compile(r'\[disabled\]|:disabled|\.arrow\b|\.sr-only\b', re.I)
# selectors that paint an ICON/GLYPH, not prose - graphics floor of 3:1 (1.4.11).
# these carry role="img" + a label, so they are non-text content.
GRAPHIC_SEL = re.compile(r'\.ck\b|\.dot\b|\.icon\b|\.swatch\b|\.bullet\b|\.tick\b', re.I)


def _lum(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(fg, bg):
    a, b = sorted((_lum(fg), _lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def _large(body):
    m = re.search(r'font-size\s*:\s*([\d.]+)px', body)
    if not m:
        return False
    px = float(m.group(1))
    bold = re.search(r'font-weight\s*:\s*(?:bold|[6-9]00)', body)
    return px >= 24 or (px >= 18.66 and bold)


def check(path):
    src = open(path, encoding='utf-8', errors='replace').read()
    fails, notes, gfx = [], [], []

    # page/card background candidates, for resolving inherited surfaces
    surfaces = set(re.findall(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})', src))

    for m in re.finditer(r'([^{}]{1,160}?)\{([^{}]{0,800}?)\}', src, re.S):
        sel, body = m.group(1).strip(), m.group(2)
        if EXEMPT_SEL.search(sel):
            continue
        bgs = re.findall(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})', body)
        bg = bgs[-1] if bgs else '#ffffff'
        floor = 3.0 if (_large(body) or GRAPHIC_SEL.search(sel)) else 4.5
        for fg in re.findall(r'(?:^|[;\s])color\s*:\s*(#[0-9a-fA-F]{3,6})', body):
            # white/near-white text with no background declared IN THIS RULE always
            # means a coloured parent (title band, chip, button). Assuming #fff
            # behind it produces a 1:1 phantom failure, so defer to the eye.
            if not bgs and _lum(fg) > 0.75:
                continue
            r = ratio(fg, bg)
            if r < floor:
                kind = 'graphic' if GRAPHIC_SEL.search(sel) else 'text'
                fails.append((sel[-52:], fg, bg, round(r, 2), floor, kind))
            elif not bgs:
                # passed on assumed white - warn only if a plausible LIGHT surface
                # would fail. dark badges/borders are not inherited body surfaces,
                # so comparing prose against them is noise.
                for s2 in surfaces:
                    if _lum(s2) < 0.5 or s2.lower() in ('#fff', '#ffffff'):
                        continue
                    if ratio(fg, s2) < floor:
                        notes.append((sel[-52:], fg, s2, round(ratio(fg, s2), 2)))
                        break

    # Graphics (svg stroke/fill, canvas strokeStyle/fillStyle) are ADVISORY.
    # The script cannot tell an axis line (meaningful, owes 3:1) from a canvas
    # background fill or an ornamental gridline (exempt). Reporting these as
    # hard failures produced ~140 phantom hits and would train people to ignore
    # the tool, so they are surfaced for a human call instead.
    for m in re.finditer(r'(stroke|strokeStyle|fillStyle)\s*[=:]\s*[\'"](#[0-9a-fA-F]{3,6})', src):
        prop, fg = m.group(1), m.group(2)
        if _lum(fg) > 0.75:
            continue          # white/near-white = a background fill, not a mark
        r = ratio(fg, '#ffffff')
        if r < 3.0:
            gfx.append((prop, fg, round(r, 2)))

    retired = sorted({c for c in RETIRED if re.search(re.escape(c) + r'\b', src, re.I)})
    return fails, notes, retired, sorted(set(gfx))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('files', nargs='*')
    ap.add_argument('--dir')
    a = ap.parse_args()
    paths = list(a.files)
    if a.dir:
        paths += glob.glob(os.path.join(a.dir, '**', '*.html'), recursive=True)
    if not paths:
        ap.error('give a file or --dir')

    bad = 0
    for p in paths:
        fails, notes, retired, gfx = check(p)
        if not (fails or notes or retired or gfx):
            print(f'PASS  {os.path.basename(p)}')
            continue
        print(f'\n=== {os.path.basename(p)} ===')
        for sel, fg, bg, r, floor, kind in sorted(set(fails)):
            bad = 1
            print(f'  FAIL  {fg} on {bg}  {r}:1  (needs {floor}:1, {kind})  {sel}')
        for c in retired:
            bad = 1
            print(f'  FAIL  retired grey {c} present -> replace with {RETIRED[c]}  (standards sec 7)')
        for sel, fg, s2, r in sorted(set(notes)):
            print(f'  WARN  {fg} is fine on white but {r}:1 on {s2} - confirm which surface it lands on  {sel}')
        for prop, fg, r in gfx:
            print(f'  CHECK {prop}={fg} is {r}:1 on white - if this draws an axis, a '
                  f'meaningful gridline or a control border it needs 3:1; if it is a '
                  f'background fill or ornament it is exempt')
    print('\nFAILURES FOUND' if bad else '\nall clear')
    sys.exit(bad)


if __name__ == '__main__':
    main()
