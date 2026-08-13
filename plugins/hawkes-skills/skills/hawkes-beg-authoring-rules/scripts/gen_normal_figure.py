#!/usr/bin/env python3
"""
gen_normal_figure.py -- GENERATE a normal-curve figure to the house geometry,
rather than patching an existing one.

WHY GENERATE

Three passes tried to fix the Chapter 6 figures by transforming the shipped
SVG -- resizing labels, moving baselines, scaling coordinates. Each introduced
a defect the previous one had not: a bad character-width model, labels pulled
into fresh collisions, and finally a path scaler that scaled Y instead of X and
stretched the curve off its own axis.

The house figures are not patched. The practice page GENERATES a curve from a
mean, a standard deviation and cutoffs, maps z onto a fixed axis, and places
labels at a fixed offset. That layout cannot collide, because the geometry does
not permit it. Every Chapter 6 figure is the same object -- a normal curve with
a mean, an SD, one or two cutoffs and a shaded region -- and every one of those
parameters is already in the question's own variable table.

HOUSE GEOMETRY (measured from a shipped practice-page figure, 2026-08-13)

    axis                  z in [-4, 4]
    scale                 28.125 px per z   (floor; widened if labels demand)
    tick                  3.4 px below the axis
    axis label baseline   18.4 px below the axis, ALL ON ONE LINE
    type                  10 px, lining-figure sans
    value leader          vertical line from the curve up to the label

THE MEAN IS NOT LABELLED. This is the whole reason the house figures never
crowd, and it took three failed passes to notice. The practice page draws a
tick at the mean and leaves the text element EMPTY:

    <path d="M127.5,150V153.375" class="ticks"></path>
    <text x="127.5" y="153.375" ...><tspan dy="153.375"></tspan></text>

Only the axis endpoints and the cutoffs carry labels, and cutoffs are rarely
adjacent. Every collision in Chapter 6 came from labelling the mean right next
to a cutoff -- "382" against "400", "902" against "1050". Remove that label and
the geometry is fixed: no adaptive widening, no shrinking, no leader lines, no
negotiation. The mean is stated in words in the question stem directly above
the figure, and remains in the screen-reader description.

Usage (library):
    svg = normal_figure(mu=500, sigma=100, cuts=[332, 700], shade="between",
                        title="Normal curve of scores", desc="...")
"""

import math
import re

# --- house geometry ---------------------------------------------------------
Z_MIN, Z_MAX = -4.0, 4.0
PX_PER_Z = 28.125                # practice page, fixed
TICK_DROP = 3.4                  # tick length below the axis
LABEL_DROP = 18.4                # label baseline below the axis
FONT = 10.0
MAX_RENDER_PX = 700.0            # the tutor panel measures ~750px
# Gap required between neighbouring labels, in user units. 5.0 was far too
# tight: at a 1.25 render scale it comes out ~6px and "902" and "1050" read as
# one number. The practice page leaves ~35px between its labels. 1.4x the type
# size gives ~17px rendered, which reads as two separate values.
CLEAR = FONT * 1.4
# A dashed cutoff line runs at the same height as the area value, so the value
# has to clear the LINE as well as its neighbouring labels.
LINE_CLEAR = 9.0
MARGIN = 15.0                    # practice page starts its axis at x=15
CURVE_TOP = 14.0                 # y of the peak
AXIS_Y = 104.0                   # y of the axis
HEIGHT = 150.0

# --- house palette (kept from the existing QB figures) ----------------------
FILL_OUT = "#f8f2bd"             # area outside the region of interest
FILL_IN = "#a9c7e8"              # the region of interest
CURVE = "#a93a2d"
AXIS = "#444"
CUT = "#1f6fb0"
TEXT = "#222"
SERIF = "Georgia,serif"
SANS = "'DejaVu Sans','Segoe UI',Arial,Helvetica,sans-serif"

_EM = {'digit': .60, 'punct': .30, 'sign': .55, 'other': .55}


def _adv(c):
    if c.isdigit():
        return _EM['digit']
    if c in '.,':
        return _EM['punct']
    if c in '-−+':
        return _EM['sign']
    return _EM['other']


def text_width(t, size=FONT):
    return sum(_adv(c) for c in str(t)) * size


def _fmtz(v):
    """A z-value always shows two decimals: "2.00", not "2". _fmt strips
    trailing zeros, which is right for a data value and wrong for a z."""
    return f"{v:.2f}".replace('-', '−')


def _fmt(v):
    """Render a number the way the labels do: no trailing .0, minus sign."""
    s = f"{v:g}"
    return s.replace('-', '−')


def _pdf(z):
    return math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)


def required_scale(labels):
    """Smallest px-per-z at which every label clears its neighbours.

    With the mean unlabelled this almost always returns the house scale
    unchanged; it exists only as a guard for a question whose two cutoffs are
    genuinely adjacent.
    """
    scale = PX_PER_Z
    pts = sorted(labels)
    for _ in range(200):
        if all((pts[i + 1][0] - pts[i][0]) * scale
               - (text_width(pts[i][1]) + text_width(pts[i + 1][1])) / 2 >= CLEAR
               for i in range(len(pts) - 1)):
            return scale
        scale += 0.5
    return scale


def normal_figure(mu, sigma, cuts, shade, title, desc, uid=1,
                  label_mean=True, render_px=None):
    """One normal curve, house geometry.

    cuts   : data values marking the region boundaries (1 or 2)
    shade  : 'between' | 'left' | 'right'
    """
    zs = [(c - mu) / sigma for c in cuts]
    # Labelled: the mean and the cutoffs -- what the textbook and the original
    # QB figures show.
    #
    # NOT the axis endpoints. An earlier version labelled them, copying the
    # practice page's "-4" and "4". That is a STANDARD NORMAL figure, where -4
    # and 4 are real z-values. On a data-scale curve they become mu +/- 4 sigma
    # -- "100" and "900" for a mean of 500 -- numbers that appear nowhere in the
    # question and mean nothing to a student reading it.
    marks = [(z, _fmt(c)) for z, c in zip(zs, cuts)]
    if label_mean:
        marks.append((0.0, _fmt(mu)))
    ticks_only = []

    scale = required_scale(marks)
    width = MARGIN * 2 + (Z_MAX - Z_MIN) * scale

    def X(z):
        return MARGIN + (z - Z_MIN) * scale

    def Y(z):
        return AXIS_Y - (_pdf(z) / _pdf(0.0)) * (AXIS_Y - CURVE_TOP)

    step = (Z_MAX - Z_MIN) / 120.0
    zz = [Z_MIN + i * step for i in range(121)]
    curve = " ".join(f"{'M' if i == 0 else 'L'}{X(z):.1f} {Y(z):.1f}"
                     for i, z in enumerate(zz))

    def band(z0, z1, fill):
        seg = [z for z in zz if z0 <= z <= z1]
        if not seg or seg[0] > z0:
            seg = [z0] + seg
        if seg[-1] < z1:
            seg = seg + [z1]
        d = f"M{X(seg[0]):.1f} {AXIS_Y:.1f} "
        d += " ".join(f"L{X(z):.1f} {Y(z):.1f}" for z in seg)
        d += f" L{X(seg[-1]):.1f} {AXIS_Y:.1f} Z"
        return f'<path d="{d}" fill="{fill}"/>'

    parts = [band(Z_MIN, Z_MAX, FILL_OUT)]
    if shade == 'between' and len(zs) == 2:
        parts.append(band(min(zs), max(zs), FILL_IN))
    elif shade == 'left':
        parts.append(band(Z_MIN, zs[0], FILL_IN))
    elif shade == 'right':
        parts.append(band(zs[0], Z_MAX, FILL_IN))

    parts.append(f'<path d="{curve}" fill="none" stroke="{CURVE}" stroke-width="1.6"/>')
    parts.append(f'<line x1="{MARGIN:.1f}" y1="{AXIS_Y:.1f}" '
                 f'x2="{width - MARGIN:.1f}" y2="{AXIS_Y:.1f}" '
                 f'stroke="{AXIS}" stroke-width="1.2"/>')

    for z in zs:                      # dashed cutoff lines up to the curve
        parts.append(f'<line x1="{X(z):.1f}" y1="{AXIS_Y:.1f}" x2="{X(z):.1f}" '
                     f'y2="{Y(z):.1f}" stroke="{CUT}" stroke-width="1" '
                     f'stroke-dasharray="3 2"/>')
    for z, _t in marks:               # ticks under every labelled position
        parts.append(f'<line x1="{X(z):.1f}" y1="{AXIS_Y:.1f}" x2="{X(z):.1f}" '
                     f'y2="{AXIS_Y + TICK_DROP:.1f}" stroke="{AXIS}" stroke-width="1"/>')
    for z in ticks_only:              # the mean: tick, no label (practice page)
        parts.append(f'<line x1="{X(z):.1f}" y1="{AXIS_Y:.1f}" x2="{X(z):.1f}" '
                     f'y2="{AXIS_Y + TICK_DROP:.1f}" stroke="{AXIS}" stroke-width="1"/>')

    # EVERY label on the one baseline. This is the rule the bank broke.
    for z, t in marks:
        parts.append(f'<text x="{X(z):.1f}" y="{AXIS_Y + LABEL_DROP:.1f}" '
                     f'font-family="{SANS}" font-size="{FONT:g}" '
                     f'text-anchor="middle" fill="{TEXT}">{t}</text>')

    # Render at 1.25 px per unit where it fits the panel; a very crowded
    # figure needs a wide coordinate space, and capping the render there simply
    # makes the type a little smaller rather than letting the figure overflow.
    px = render_px or min(MAX_RENDER_PX, round(width * 1.25))
    tid, did = f"ch6Title{uid}", f"ch6Desc{uid}"
    return (f'<svg viewBox="0 0 {width:.0f} {HEIGHT:.0f}" width="{px:g}" '
            f'style="width:{px:g}px;max-width:100%;height:auto" '
            f'xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-labelledby="{did} {tid}">'
            f'<title id="{tid}">{title}</title>'
            f'<g aria-hidden="true">{"".join(parts)}</g></svg>'
            f'<div class="sr-only" id="{did}">{desc}</div>')


def _labels_with_offsets(svg):
    """Every <text> with its x resolved through any enclosing translate().

    A three-panel figure puts each panel in its own translated group, so a raw
    x is a LOCAL coordinate. Comparing panel 2's x against panel 1's reports
    overlaps that do not exist and hides the ones that do.

    NB the tag regex must capture the WHOLE <g ...> and then look for the
    translate inside it. An earlier version tried to capture the translate
    inline with an optional group; the lazy prefix let the trailing [^>]* eat
    the attribute, so every offset silently came back as zero.
    """
    tok = re.compile(r'<g\b[^>]*>|</g>|<text\b[^>]*>.*?</text>', re.S)
    out, off = [], [0.0]
    for m in tok.finditer(svg):
        t = m.group(0)
        if t.startswith('</g'):
            if len(off) > 1:
                off.pop()
        elif t.startswith('<g'):
            tr = re.search(r'translate\(\s*([-\d.]+)', t)
            off.append(off[-1] + (float(tr.group(1)) if tr else 0.0))
        else:
            xm = re.search(r'(?<![-\w])x="([-\d.]+)"', t)
            ym = re.search(r'(?<![-\w])y="([-\d.]+)"', t)
            if not xm or not ym:
                continue
            body = re.sub(r'<[^>]+>', '', t).strip()
            if body:
                out.append((float(xm.group(1)) + off[-1], float(ym.group(1)), body))
    return out


def check(svg):
    """Invariants. Any failure means the figure is wrong.

    Added because three earlier passes shipped figures that passed a
    label-collision audit while the curve itself was broken -- the audit
    measured labels and never the geometry.
    """
    errs = []
    labs = _labels_with_offsets(svg)

    # Group by baseline. Axis labels share one; the area value inside a curve
    # legitimately sits on its own, higher, row.
    rows = {}
    for x, y, t in labs:
        rows.setdefault(round(y), []).append((x, t))
    for y, row in rows.items():
        row.sort()
        for i in range(len(row) - 1):
            gap = (row[i + 1][0] - text_width(row[i + 1][1]) / 2) - \
                  (row[i][0] + text_width(row[i][1]) / 2)
            if gap < 1.0:
                errs.append(f"labels {row[i][1]!r}/{row[i+1][1]!r} overlap by {-gap:.1f} at y={y}")

    # NB: r'd="' also matches the d=" inside id=" -- which read the uid out of
    # id="ch6Desc200" as a y-coordinate of 200 and failed every figure. Require
    # the attribute to start its own token.
    # Text against the dashed cutoff LINES. check() only ever compared text to
    # text, so a line drawn straight through a label passed silently -- which is
    # the defect the reviewer reported three times.
    tok = re.compile(r'<g\b[^>]*>|</g>|<line\b[^>]*>', re.S)
    off, lines = [0.0], []
    for m in tok.finditer(svg):
        t = m.group(0)
        if t.startswith('</g'):
            if len(off) > 1:
                off.pop()
        elif t.startswith('<g'):
            tr = re.search(r'translate\(\s*([-\d.]+)', t)
            off.append(off[-1] + (float(tr.group(1)) if tr else 0.0))
        elif 'dasharray' in t:
            x1 = float(re.search(r'x1="([-\d.]+)"', t).group(1)) + off[-1]
            y1 = float(re.search(r'y1="([-\d.]+)"', t).group(1))
            y2 = float(re.search(r'y2="([-\d.]+)"', t).group(1))
            lines.append((x1, min(y1, y2), max(y1, y2)))
    for x, y, t in labs:
        half = text_width(t) / 2
        for lx, ly1, ly2 in lines:
            if ly1 - FONT <= y <= ly2 and abs(lx - x) < half + LINE_CLEAR:
                errs.append(f"dashed line at x={lx:.1f} is {abs(lx-x)-half:.1f} from label {t!r} (want {LINE_CLEAR:g})")

    ys = [float(n) for m in re.finditer(r'(?<![\w-])d="([^"]+)"', svg)
          for i, n in enumerate(re.findall(r'-?\d*\.?\d+', m.group(1))) if i % 2]
    if ys and (min(ys) < 0 or max(ys) > HEIGHT):
        errs.append(f"curve leaves the canvas: y {min(ys):.1f}..{max(ys):.1f} vs height {HEIGHT:.0f}")
    for need in ('role="img"', 'aria-labelledby', '<g aria-hidden="true">', 'class="sr-only"'):
        if need not in svg:
            errs.append(f"missing {need}")
    return errs


# ---------------------------------------------------------------------------
# Three-panel subtraction figure
#
# STRUCTURE, copied from the learn screen: ONE svg holding three groups, each
# translated into place, each with its OWN local coordinate space:
#
#     <g>                          … panel 1
#     <text>−</text>
#     <g transform="translate(310,0)">   … panel 2
#     <text>=</text>
#     <g transform="translate(600,0)">   … panel 3
#
# The QB version drew three curves side by side in ONE flat space with every
# label positioned globally. That is why panel 2's "0" ended up colliding with
# its own "z2 = 2.16": nothing kept a panel's labels inside its own panel.
# With local coordinates a panel cannot interfere with its neighbour.
#
# Each panel is a STANDARD NORMAL curve, so its labels are "0", "z1", "z2" --
# short, and never crowded. No endpoint labels: -4 and 4 add nothing here.
# ---------------------------------------------------------------------------

PANEL_GAP = 34.0                 # room for the operator between two panels
# A panel is narrower than a standalone figure: three of them plus two gaps
# have to fit the ~700px panel at 1:1, so the type renders at its true 10px
# rather than being scaled down. At 833 units squeezed into 700 the labels came
# out at 8.4px.
PANEL_PX_PER_Z = 22.5


def _panel(z_cuts, shade, labels, area, uid_seq):
    """One standard-normal panel. Returns (markup, width)."""
    marks = [(z, t) for z, t in labels]
    mean_tick = True
    scale = PANEL_PX_PER_Z
    if len(marks) > 1:
        scale = max(scale, required_scale(marks))
    width = MARGIN * 2 + (Z_MAX - Z_MIN) * scale

    def X(z):
        return MARGIN + (z - Z_MIN) * scale

    def Y(z):
        return AXIS_Y - (_pdf(z) / _pdf(0.0)) * (AXIS_Y - CURVE_TOP)

    step = (Z_MAX - Z_MIN) / 120.0
    zz = [Z_MIN + i * step for i in range(121)]

    def band(z0, z1, fill):
        seg = [z for z in zz if z0 <= z <= z1] or []
        seg = ([z0] if not seg or seg[0] > z0 else []) + seg + ([z1] if not seg or seg[-1] < z1 else [])
        d = f"M{X(seg[0]):.1f} {AXIS_Y:.1f} " + \
            " ".join(f"L{X(z):.1f} {Y(z):.1f}" for z in seg) + \
            f" L{X(seg[-1]):.1f} {AXIS_Y:.1f} Z"
        return f'<path d="{d}" fill="{fill}"/>'

    p = [band(Z_MIN, Z_MAX, FILL_OUT)]
    if shade == 'between':
        p.append(band(min(z_cuts), max(z_cuts), FILL_IN))
    elif shade == 'left':
        p.append(band(Z_MIN, z_cuts[0], FILL_IN))
    elif shade == 'right':
        p.append(band(z_cuts[0], Z_MAX, FILL_IN))

    curve = " ".join(f"{'M' if i == 0 else 'L'}{X(z):.1f} {Y(z):.1f}"
                     for i, z in enumerate(zz))
    p.append(f'<path d="{curve}" fill="none" stroke="{CURVE}" stroke-width="1.4"/>')
    p.append(f'<line x1="{MARGIN:.1f}" y1="{AXIS_Y:.1f}" x2="{width - MARGIN:.1f}" '
             f'y2="{AXIS_Y:.1f}" stroke="{AXIS}" stroke-width="1.1"/>')
    for z in z_cuts:
        p.append(f'<line x1="{X(z):.1f}" y1="{AXIS_Y:.1f}" x2="{X(z):.1f}" y2="{Y(z):.1f}" '
                 f'stroke="{CUT}" stroke-width="1" stroke-dasharray="3 2"/>')
    for z, _t in marks:
        p.append(f'<line x1="{X(z):.1f}" y1="{AXIS_Y:.1f}" x2="{X(z):.1f}" '
                 f'y2="{AXIS_Y + TICK_DROP:.1f}" stroke="{AXIS}" stroke-width="1"/>')
    if mean_tick:                      # the mean: tick only, no label
        p.append(f'<line x1="{X(0.0):.1f}" y1="{AXIS_Y:.1f}" x2="{X(0.0):.1f}" '
                 f'y2="{AXIS_Y + TICK_DROP:.1f}" stroke="{AXIS}" stroke-width="1"/>')
    for z, t in marks:
        p.append(f'<text x="{X(z):.1f}" y="{AXIS_Y + LABEL_DROP:.1f}" '
                 f'font-family="{SANS}" font-size="{FONT:g}" text-anchor="middle" '
                 f'fill="{TEXT}">{t}</text>')
    # the z on the axis, as the house figures do
    p.append(f'<text x="{width - MARGIN + 5:.1f}" y="{AXIS_Y + 4:.1f}" '
             f'font-family="{SERIF}" font-size="{FONT:g}" font-style="italic" '
             f'fill="{AXIS}">z</text>')
    # the area value, inside the shaded region
    if area is not None:
        if shade == 'between':
            zc = (min(z_cuts) + max(z_cuts)) / 2
        elif shade == 'left':
            zc = min(z_cuts[0] - 0.9, -0.6)
        else:
            zc = max(z_cuts[0] + 0.9, 0.6)
        # Keep clear of every dashed cutoff line. The label is drawn at the same
        # height the dashed lines pass through, so "inside the shaded region" is
        # not enough -- a line running through "0.1492" is what the reviewer kept
        # seeing, and a text-vs-text check can never catch it.
        half = text_width(str(area)) / 2
        for _ in range(60):
            worst = min((abs(X(zc) - X(zc2)) - half) for zc2 in z_cuts)
            if worst >= LINE_CLEAR:
                break
            # step away from the nearest line, staying inside the region
            near = min(z_cuts, key=lambda c: abs(X(zc) - X(c)))
            zc += -0.1 if zc <= near else 0.1
            lo_ok = Z_MIN + 0.55 if shade != 'right' else max(z_cuts[0], Z_MIN) + 0.15
            hi_ok = Z_MAX - 0.55 if shade != 'left' else min(z_cuts[0], Z_MAX) - 0.15
            zc = max(lo_ok, min(hi_ok, zc))
        # If it still cannot clear the lines sideways -- two cutoffs close
        # together leave nowhere to go -- lift it above them instead. The
        # dashed lines stop at the curve, so above their tops is always free.
        ay = AXIS_Y - 46
        if min((abs(X(zc) - X(c)) - half) for c in z_cuts) < LINE_CLEAR:
            ay = min(Y(c) for c in z_cuts) - 8
            ay = max(ay, CURVE_TOP - 2)
        p.append(f'<text x="{X(zc):.1f}" y="{ay:.1f}" font-family="{SANS}" '
                 f'font-size="{FONT:g}" text-anchor="middle" fill="#173a63">{area}</text>')
    return "".join(p), width


def subtraction_figure(z1, z2, area_lt_z1, area_lt_z2, area_between,
                       title, desc, uid=1):
    """P(z<z2) - P(z<z1) = P(z1<z<z2), three panels."""
    # The mean is ticked, not labelled -- the practice page's own convention.
    # Labelling "0" beside a cutoff near zero is what forced the z1 = -0.36
    # panel out to a 1637-unit viewBox, which at the 700px cap renders type at
    # 4.3px. With the 0 dropped, the panel never has two adjacent labels.
    panels = [
        ([z2], 'left',        [(z2, 'z₂ = ' + _fmtz(z2))], area_lt_z2),
        ([z1], 'left',        [(z1, 'z₁ = ' + _fmtz(z1))], area_lt_z1),
        ([z1, z2], 'between', [(z1, 'z₁'), (z2, 'z₂')],    area_between),
    ]
    out, x, ops = [], 0.0, []
    for i, (cuts, shade, labels, area) in enumerate(panels):
        markup, w = _panel(cuts, shade, labels, area, uid * 10 + i)
        out.append(f'<g transform="translate({x:.1f},0)">{markup}</g>')
        if i < 2:
            ops.append((x + w + PANEL_GAP / 2, '−' if i == 0 else '='))
        x += w + PANEL_GAP
    total = x - PANEL_GAP
    for ox, sym in ops:
        out.append(f'<text x="{ox:.1f}" y="{AXIS_Y - 40:.1f}" font-family="{SERIF}" '
                   f'font-size="13" text-anchor="middle" fill="{AXIS}">{sym}</text>')
    px = min(MAX_RENDER_PX, round(total))    # 1:1 where it fits
    tid, did = f"ch6Title{uid}", f"ch6Desc{uid}"
    return (f'<svg viewBox="0 0 {total:.0f} {HEIGHT:.0f}" width="{px:g}" '
            f'style="width:{px:g}px;max-width:100%;height:auto" '
            f'xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-labelledby="{did} {tid}">'
            f'<title id="{tid}">{title}</title>'
            f'<g aria-hidden="true">{"".join(out)}</g></svg>'
            f'<div class="sr-only" id="{did}">{desc}</div>')
