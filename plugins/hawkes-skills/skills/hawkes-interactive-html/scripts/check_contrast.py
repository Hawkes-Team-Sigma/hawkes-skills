#!/usr/bin/env python3
"""Check colour contrast in a built Hawkes widget.

Enforces ACCESSIBILITY_MARKUP_STANDARDS.md section 7:
  text 4.5:1 | large text 3:1 | icons 3:1 | disabled + aria-hidden exempt

Text failures and retired greys are hard FAILs (exit 1). Canvas/SVG strokes are
reported as CHECK lines for a human call - the script cannot tell a meaningful
axis from a decorative gridline, and false alarms there just teach people to
ignore the tool.

CSS custom properties (lesson 6.1 walk T1, 2026-12-05): a colour written as
var(--accent) or var(--accent, #0E7C90) is resolved from the file's own
declarations (:root, the #hw-* wrapper, or the rule itself; a chain such as
--accent: var(--teal) is followed) and checked like a written hex. Explore 6.1's
tabs (#0E7C90 on #f2f5f8, 4.46:1) and .payh (4.49:1 on #eef7f9) were passed
before because the colour was a var(). A finding that exists only because a
var() was resolved prints as "WARN  var" and does not fail the run: it reaches
widgets outside lesson 6.1, which are fixed in their own lesson walks.

Opacity (lesson 4.3 walk T5, 2026-12-13): `opacity` below 1 on a text rule, or
on a rule whose descendants set a text colour, fades the text toward the
surface behind it. Explore 4.3 Narrowing's `.dim{opacity:.34}` put table counts
at 1.62:1 and the script passed it, since it read only the colour. The colour
the student sees is now worked out (text and its own background blended with
the surface behind, opacities of nested rules multiplied) and checked against
the same floors. FAIL on lesson 4.3's widgets, "WARN  opacity" elsewhere (it
reaches widgets outside lesson 4.3, which are fixed in their own lesson walks).
Disabled controls, ::before / ::after / placeholder, keyframes and opacity 0
are exempt; an opacity set by script
(.style.opacity) prints as CHECK.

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


RULE_RE = re.compile(r'([^{}]{1,160}?)\{([^{}]{0,800}?)\}', re.S)
VAR_RE = re.compile(r'var\(\s*(--[\w-]+)\s*(?:,\s*([^()]*?|[^()]*\([^()]*\)[^()]*?))?\s*\)')
HEX_RE = re.compile(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b')


def _clean_sel(sel):
    """The selector text before '{', without a leading comment or tag."""
    sel = sel.strip()
    if '*/' in sel:
        sel = sel[sel.rfind('*/') + 2:]
    if '<' in sel:
        sel = sel[sel.rfind('>') + 1:]
    return sel.strip()


def _custom_props(src):
    """name -> [(selector, raw value)] for every --name: value in a CSS rule
    (inline style="--dx:..." attributes are animation offsets, not colours)."""
    props = {}
    for m in RULE_RE.finditer(src):
        sel = _clean_sel(m.group(1))
        for d in re.finditer(r'(?:^|[;{\s])(--[\w-]+)\s*:\s*([^;{}]+)', m.group(2)):
            props.setdefault(d.group(1), []).append((sel, d.group(2).strip()))
    return props


def _scope_pick(decls, sel):
    """The declaration that applies to a rule with selector `sel`: one that is
    the same everywhere; else the rule's own, a wrapper the selector starts
    with (#hw-explore for '#hw-explore .tabs button'), :root/html/body; else
    the last one written (it wins in the cascade for the same element)."""
    vals = {v for _, v in decls}
    if len(vals) == 1:
        return decls[0][1]
    own = [v for s, v in decls if s == sel]
    if own:
        return own[-1]
    first = sel.split(',')[0].strip()
    pref = [(len(s), v) for s, v in decls if s and first.startswith(s.split(',')[0].strip())]
    if pref:
        return max(pref)[1]
    root = [v for s, v in decls if re.search(r':root|\bhtml\b|\bbody\b', s)]
    return root[-1] if root else decls[-1][1]


def _resolve(text, sel, props, depth=0):
    """Replace every var(--x[, fallback]) in `text` with its value, following
    chains up to 6 deep. An unresolved var keeps its fallback or is left as is."""
    if depth > 6 or 'var(' not in text:
        return text

    def sub(m):
        name, fb = m.group(1), m.group(2)
        if name in props:
            return _resolve(_scope_pick(props[name], sel), sel, props, depth + 1)
        if fb:
            return _resolve(fb.strip(), sel, props, depth + 1)
        return m.group(0)
    return VAR_RE.sub(sub, text)


def _rule_findings(sel, body, surfaces):
    fails, notes = [], []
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
            for s2 in sorted(surfaces):
                if _lum(s2) < 0.5 or s2.lower() in ('#fff', '#ffffff'):
                    continue
                if ratio(fg, s2) < floor:
                    notes.append((sel[-52:], fg, s2, round(ratio(fg, s2), 2)))
                    break
    return fails, notes


# ---------------------------------------------------------------- opacity (lesson 4.3 walk T5)
STRICT_43 = re.compile(r'(CYU|Interactive)_4\.3[a-z]?_')
OPA_EXEMPT = re.compile(r'\[disabled\]|:disabled|aria-disabled|\.disabled\b|\.sr-only\b|::?(?:before|after|placeholder)\b', re.I)
KEYFRAME_SEL = re.compile(r'^\s*(?:\d+(?:\.\d+)?%|from|to)(?:\s*,\s*(?:\d+(?:\.\d+)?%|from|to))*\s*$', re.I)


def _hex6(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    return h.lower()


def _blend(fg, bg, a):
    """fg drawn at alpha a over bg, in sRGB as browsers composite it."""
    f, b = _hex6(fg), _hex6(bg)
    out = ''
    for i in (0, 2, 4):
        out += '%02x' % round(a * int(f[i:i + 2], 16) + (1 - a) * int(b[i:i + 2], 16))
    return '#' + out


def _opacity_of(body):
    m = None
    for m in re.finditer(r'(?:^|[;{\s])opacity\s*:\s*([\d.]+)\s*(%?)', body):
        pass
    if not m:
        return None
    try:
        v = float(m.group(1)) / (100 if m.group(2) else 1)
    except ValueError:
        return None
    return v


def opacity_findings(src, props=None):
    """(selector, fg, bg, alpha, seen fg, seen bg, ratio, floor) for text that
    an opacity below 1 takes under its floor, and the CHECK list of
    script-set opacities."""
    rules = []
    for m in RULE_RE.finditer(src):
        sel = _clean_sel(m.group(1))
        body = m.group(2)
        if props and 'var(' in body:
            body = _resolve(body, sel, props)
        if not sel or KEYFRAME_SEL.match(sel) or sel.startswith('@'):
            continue
        rules.append((sel, body))
    # the page's text colour: the last colour on body / html / :root or the #hw-* wrapper
    base = '#222222'
    for sel, body in rules:
        if re.fullmatch(r'\s*(?:html|body|:root|#hw-[\w-]+|\.hw-[\w-]+)\s*', sel):
            c = re.findall(r'(?:^|[;\s])color\s*:\s*(#[0-9a-fA-F]{3,6})\b', body)
            if c:
                base = c[-1]
    out = []
    for osel, obody in rules:
        a = _opacity_of(obody)
        if a is None or a <= 0 or a >= 1 or OPA_EXEMPT.search(osel):
            continue
        oparts = [x.strip() for x in osel.split(',') if x.strip()]
        obg = (re.findall(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})\b', obody) or [None])[-1]
        targets = [(osel, obody, a)]
        for dsel, dbody in rules:
            if dsel == osel or OPA_EXEMPT.search(dsel):
                continue
            for dp in (x.strip() for x in dsel.split(',')):
                if any(dp.startswith(op) and len(dp) > len(op) and (dp[len(op)].isspace() or dp[len(op)] == '>')
                       for op in oparts):
                    d_a = _opacity_of(dbody)
                    targets.append((dsel, dbody, a * (d_a if d_a is not None and 0 < d_a < 1 else 1)))
                    break
        for tsel, tbody, ta in targets:
            fgs = re.findall(r'(?:^|[;\s])color\s*:\s*(#[0-9a-fA-F]{3,6})\b', tbody)
            if tsel != osel and not fgs:
                continue          # a descendant rule with no colour adds nothing
            fg = fgs[-1] if fgs else base
            tbg = (re.findall(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})\b', tbody) or [obg])[-1]
            behind = '#ffffff'
            el_bg = tbg or behind
            seen_fg = _blend(_blend(fg, el_bg, 1.0), behind, ta)
            seen_bg = _blend(el_bg, behind, ta)
            r = ratio(seen_fg, seen_bg)
            floor = 3.0 if (_large(tbody) or GRAPHIC_SEL.search(tsel)) else 4.5
            if r < floor:
                out.append((tsel[-52:], fg, el_bg, round(ta, 3), seen_fg, seen_bg, round(r, 2), floor))
    # inline style="opacity:..." on an element with text
    for m in re.finditer(r'<(\w+)\b[^>]*\bstyle\s*=\s*"([^"]*)"[^>]*>([^<]{2,})', src):
        a = _opacity_of(m.group(2))
        if a is None or a <= 0 or a >= 1 or not re.search(r'\w', m.group(3)):
            continue
        fgs = re.findall(r'(?:^|[;\s])color\s*:\s*(#[0-9a-fA-F]{3,6})\b', m.group(2))
        fg = fgs[-1] if fgs else base
        seen = _blend(fg, '#ffffff', a)
        r = ratio(seen, '#ffffff')
        if r < 4.5:
            out.append(('<%s style> "%s"' % (m.group(1), m.group(3).strip()[:30]), fg, '#ffffff', a, seen, '#ffffff', round(r, 2), 4.5))
    script = sorted({m.group(0).strip()[:60] for m in re.finditer(r'\.style\.opacity\s*=\s*[^;\n]+', src)
                     if not re.search(r"=\s*['\"]?(?:1|0|''|\"\")['\"]?\s*$", m.group(0))})
    return sorted(set(out)), script


def check(path):
    src = open(path, encoding='utf-8', errors='replace').read()
    fails, notes, gfx = [], [], []
    vfails, vnotes = [], []          # found only once var() is resolved (WARN)
    props = _custom_props(src)

    # page/card background candidates, for resolving inherited surfaces
    surfaces = set(re.findall(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})', src))
    vsurfaces = set(surfaces)
    if props:
        for m in RULE_RE.finditer(src):
            body = m.group(2)
            if 'var(' in body:
                vsurfaces |= set(re.findall(r'background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,6})',
                                            _resolve(body, _clean_sel(m.group(1)), props)))

    for m in RULE_RE.finditer(src):
        sel, body = m.group(1).strip(), m.group(2)
        if EXEMPT_SEL.search(sel):
            continue
        if props and 'var(' in body:
            # the same rule with every var() written out; what it adds is WARN
            rbody = _resolve(body, _clean_sel(sel), props)
            f0, n0 = _rule_findings(sel, body, surfaces)
            f1, n1 = _rule_findings(sel, rbody, vsurfaces)
            vfails += [f for f in f1 if f not in f0]
            seen0 = {(n[0], n[1]) for n in n0}
            vnotes += [n for n in n1 if (n[0], n[1]) not in seen0]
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
    ofails, oscript = opacity_findings(src, props)
    return fails, notes, retired, sorted(set(gfx)), sorted(set(vfails)), sorted(set(vnotes)), ofails, oscript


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
        fails, notes, retired, gfx, vfails, vnotes, ofails, oscript = check(p)
        strict43 = bool(STRICT_43.match(os.path.basename(p)))
        if not (fails or notes or retired or gfx or vfails or vnotes or ofails or oscript):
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
        # found once var(--x) is resolved (lesson 6.1 walk T1): WARN, never a FAIL
        for sel, fg, bg, r, floor, kind in vfails:
            print(f'  WARN  var  {fg} on {bg}  {r}:1  (needs {floor}:1, {kind}; colour set through var(--...))  {sel}')
        for sel, fg, s2, r in vnotes:
            print(f'  WARN  var  {fg} is fine on white but {r}:1 on {s2} - confirm which surface it lands on '
                  f'(colour set through var(--...))  {sel}')
        # opacity on text or its ancestors (lesson 4.3 walk T5): FAIL on lesson 4.3, WARN elsewhere
        for sel, fg, bg, al, sfg, sbg, r, floor in ofails:
            if strict43:
                bad = 1
            print(f'  {"FAIL " if strict43 else "WARN  opacity"} {fg} on {bg} at opacity {al} is seen as {sfg} on {sbg}  '
                  f'{r}:1  (needs {floor}:1, text)  {sel}')
        for x in oscript:
            print(f'  CHECK opacity set by script ({x}) - if it fades text the student reads, it needs 4.5:1 as seen')
        for prop, fg, r in gfx:
            print(f'  CHECK {prop}={fg} is {r}:1 on white - if this draws an axis, a '
                  f'meaningful gridline or a control border it needs 3:1; if it is a '
                  f'background fill or ornament it is exempt')
    print('\nFAILURES FOUND' if bad else '\nall clear')
    sys.exit(bad)


if __name__ == '__main__':
    main()
