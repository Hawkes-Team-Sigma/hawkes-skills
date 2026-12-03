#!/usr/bin/env python3
"""
house_figure.py -- build a normal-curve figure by COPYING the Hawkes house
figure, instead of deriving a layout of our own.

PROVENANCE

Every constant below was read out of a shipped Hawkes practice-page figure
(supplied 2026-08-13, both the "?" form and the answered form of the same
three-panel subtraction). They are not estimates. Each formula was checked
against the shipped coordinates and reproduces them to the last decimal:

    y(-4)              147.95471254523315   <- shipped
    x(-0.75)           106.40625            <- shipped
    x(1.83)            178.96875            <- shipped
    area label centre   91.65768773935295   <- shipped (between)
    area label centre  112.53095603212228   <- shipped (left of z2)
    leader start       145.97785598356595   <- shipped (left of z1)
    leader end         133.91142393426378   <- shipped
    area label y       124.41142393426378   <- shipped

FOUR THINGS THE HOUSE DOES THAT WE DID NOT

1. NO DASHED CUT-OFF LINES. The boundary of the shaded region IS the vertical
   edge of the region path. This is the whole overlap problem: our figures drew
   a dashed line at the cut-off and then printed the area value on top of it.
   No line, no collision -- there is nothing left to collide with.

2. THE OPERATORS LIVE OUTSIDE THE SVG. "=" and "-" are separate elements
   between the panels, not <text> inside a wide combined canvas. That is why
   the house never has a 13px operator sitting against a 10px label.

3. THREE PANELS ARE THREE SEPARATE SVGs, each on the standard 255x175 canvas.
   Ours was one 743-wide canvas with translate() groups.

4. THE MEAN LABEL IS CONDITIONAL. The house prints "0" at the mean when it
   clears the nearest cut-off label and DROPS it when it does not -- in the
   shipped figure the same panel set has "0" present on one panel and an empty
   text element on the other two. It is not "always label" or "never label".

WHAT IS DELIBERATELY NOT COPIED

  - the CSS classes (stat-curve, area first disable, stringLabel). QB content
    does not load that stylesheet; 1,000 of 1,099 <text> elements in lesson 6.2
    carry an inline font-size and none carry a class. Copying the classes would
    drop every label to browser-default black Times.
  - role="presentation" on the root. The practice page hides the graphic from
    assistive technology and relies on a live region. QB follows the official
    "Question Builder Accessibility Support" pattern instead: role="img" +
    aria-labelledby + <title id> + <g aria-hidden> + trailing sr-only div.
  - the palette. The house strokes everything black and fills via CSS. We keep
    the existing QB palette so this figure matches the question-statement
    figure directly above it.
"""

import math
import re

from svg_math_labels import mathify   # numbers on a figure are Math (Elite; 2026-12-03)

# --- house canvas (shipped practice-page figure) ----------------------------
CANVAS_W = 255.0
CANVAS_H = 175.0
AXIS_Y = 150.0
X_LEFT = 15.0                # axis start
X_RIGHT = 240.0              # axis end
X_MEAN = 127.5
PX_PER_Z = 28.125            # (240 - 15) / 8
Z_MIN, Z_MAX = -4.0, 4.0

TICK_BOTTOM = 153.375        # ticks run from the axis down to here
LABEL_Y = 162.875            # axis-label anchor; baseline is LABEL_Y + TSPAN_DY
CUT_LABEL_Y = 163.375        # cut-off labels sit 0.5 lower than the endpoints
TSPAN_DY = 5.5
FONT = 10.0

# An area value is centred in its region. Where the region is too shallow to
# hold the type, the house moves the value up and draws a vertical leader back
# down into the region. 10.04 units got a leader in the shipped figure; 76.9
# did not.
LEADER_BELOW = 14.0
LEADER_LABEL_GAP = 9.5

# The mean label is dropped when a cut-off label would crowd it. Measured
# against the shipped figure: a cut-off 21.1 units away caused it to be
# dropped, one 51.5 units away did not.
MEAN_CLEAR = 10.0

# --- palette (kept from the QB figures, NOT from the house page) ------------
FILL_REST = "#f8f2bd"
FILL_REGION = "#a9c7e8"
# The shaded region MUST carry a stroked boundary, not just a different fill.
# Measured: #a9c7e8 against #f8f2bd is 1.53:1 and against white 1.75:1 -- far
# under the 3:1 that WCAG 1.4.11 requires of a graphical object needed to
# understand the content, and "which side is shaded" is the whole point of the
# figure. It also fails 1.4.1: colour would be the only visual means of
# conveying it. WAVE reports "no contrast errors" here and always will -- it
# cannot measure inside an SVG, as its own Contrast tab warns. The stroke fixes
# both, and the house figure strokes its region too.
REGION_EDGE = "#173a63"          # 6.60:1 on the fill, 10.11:1 on the pale band
CURVE = "#a93a2d"
AXIS = "#444"
TEXT = "#222"
VALUE = "#173a63"
SANS = "'DejaVu Sans','Segoe UI',Arial,Helvetica,sans-serif"

MINUS = "−"
SUB1, SUB2 = "₁", "₂"


def X(z):
    return X_MEAN + PX_PER_Z * z


def Y(z):
    """The shipped curve exactly: y = 148 - 135*exp(-z^2/2)."""
    return 148.0 - 135.0 * math.exp(-z * z / 2.0)


def fmt_z(z):
    return f"{z:.2f}".replace("-", MINUS)


def _adv(c):
    if c.isdigit():
        return 0.556
    if c in ".,":
        return 0.278
    if c in "-" + MINUS:
        return 0.333
    return 0.556


def half_width(text, size=FONT):
    """Half the advance width, Arial metrics."""
    return sum(_adv(c) for c in str(text)) * size / 2.0


def _curve_points(z0, z1, step=0.05):
    n = max(2, int(round((z1 - z0) / step)))
    zs = [z0 + (z1 - z0) * i / n for i in range(n + 1)]
    return zs


def _curve_path():
    zs = _curve_points(Z_MIN, Z_MAX)
    return "M" + "L".join(f"{X(z):.4f},{Y(z):.4f}" for z in zs)


def _region_path(za, zb):
    """The house region shape: up the left edge, along the curve, down the
    right edge, closed. The vertical edges are what mark the cut-offs, which is
    why no dashed line is needed."""
    zs = _curve_points(za, zb)
    body = "L".join(f"{X(z):.4f},{Y(z):.4f}" for z in zs)
    return (f"M{X(za):.4f},{AXIS_Y:.1f}V{Y(za):.4f}L{body}"
            f"V{AXIS_Y:.1f}Z")


def _axis_label(x, text, y=LABEL_Y, fill=TEXT):
    return (f'<text x="{x:.4f}" y="{y:.3f}" text-anchor="middle" '
            f'font-family="{SANS}" font-size="{FONT:g}" fill="{fill}">'
            f'<tspan dy="{TSPAN_DY}">{text}</tspan></text>')


def _tick(x):
    return (f'<path d="M{x:.4f},{AXIS_Y:.1f}V{TICK_BOTTOM}" fill="none" '
            f'stroke="{AXIS}" stroke-width="1"/>')


def panel(cuts, shade, area, uid, title, desc, label_mean=None, math=True):
    """One 255x175 house panel on the standard normal scale.

    cuts   : one or two z values bounding the shaded region
    shade  : 'between' | 'left'
    area   : the value printed inside the region, or None
    """
    if shade == "between":
        za, zb = min(cuts), max(cuts)
    elif shade == "left":
        za, zb = Z_MIN, cuts[0]
    else:                                     # 'right'
        za, zb = cuts[0], Z_MAX

    g = []
    # whole curve, pale; then the region of interest
    g.append(f'<path d="{_region_path(Z_MIN, Z_MAX)}" fill="{FILL_REST}"/>')
    g.append(f'<path d="{_region_path(za, zb)}" fill="{FILL_REGION}" '
             f'stroke="{REGION_EDGE}" stroke-width="1"/>')
    g.append(f'<path d="{_curve_path()}" fill="none" stroke="{CURVE}" '
             f'stroke-width="1.6"/>')
    g.append(f'<path d="M{X_LEFT:.1f},{AXIS_Y:.1f}L{X_RIGHT:.1f},{AXIS_Y:.1f}" '
             f'fill="none" stroke="{AXIS}" stroke-width="1"/>')

    # endpoint ticks and labels, exactly as the house draws them
    g.append(_tick(X_LEFT))
    g.append(_axis_label(X_LEFT, MINUS + "4"))
    g.append(_tick(X_RIGHT))
    g.append(_axis_label(X_RIGHT, "4"))

    # the mean: tick always, label only when it clears the nearest cut-off
    g.append(_tick(X_MEAN))
    if label_mean is None:
        label_mean = all(
            abs(X(c) - X_MEAN) - half_width("0") - half_width(fmt_z(c))
            >= MEAN_CLEAR for c in cuts)
    if label_mean:
        g.append(_axis_label(X_MEAN, "0"))

    for c in cuts:
        g.append(_tick(X(c)))
        g.append(_axis_label(X(c), fmt_z(c), y=CUT_LABEL_Y))

    # the area value, centred in its region; leader if the region is shallow
    if area is not None:
        xm = (X(za) + X(zb)) / 2.0
        zm = (xm - X_MEAN) / PX_PER_Z
        yc = Y(zm)
        if (AXIS_Y - yc) >= LEADER_BELOW:
            g.append(f'<text x="{xm:.4f}" y="{(yc + 152.0) / 2.0:.5f}" '
                     f'text-anchor="middle" font-family="{SANS}" '
                     f'font-size="{FONT:g}" fill="{VALUE}">'
                     f'<tspan dy="{TSPAN_DY}">{area}</tspan></text>')
        else:
            start = (yc + 152.0) / 2.0
            end = 2.0 * yc - 146.0
            g.append(f'<path d="M{xm:.4f},{start:.5f}L{xm:.4f},{end:.5f}" '
                     f'fill="none" stroke="{AXIS}" stroke-width="1"/>')
            g.append(f'<text x="{xm:.4f}" y="{end - LEADER_LABEL_GAP:.5f}" '
                     f'text-anchor="middle" font-family="{SANS}" '
                     f'font-size="{FONT:g}" fill="{VALUE}">'
                     f'<tspan dy="{TSPAN_DY}">{area}</tspan></text>')

    svg = (f'<svg viewBox="0 0 {CANVAS_W:g} {CANVAS_H:g}" '
            f'width="{CANVAS_W:g}" height="{CANVAS_H:g}" '
            f'style="width:{CANVAS_W:g}px;max-width:100%;height:auto" '
            f'xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-labelledby="ch6Desc{uid} ch6Title{uid}">'
            f'<title id="ch6Title{uid}">{title}</title>'
            f'<g aria-hidden="true">{"".join(g)}</g></svg>'
            f'<div class="sr-only" id="ch6Desc{uid}">{desc}</div>')
    # math=False only for a layout check that reads the <text> labels.
    return mathify(svg) if math else svg


def fmt_raw(v):
    """A raw-score axis label: integers stay integers, the minus is U+2212."""
    if abs(v - round(v)) < 1e-9:
        s = str(int(round(v)))
    else:
        s = f"{v:.2f}".rstrip("0").rstrip(".")
    return s.replace("-", MINUS)


def raw_panel(mu, sigma, cuts, shade, uid, title, desc,
              area=None, label_mean=None, math=True):
    """A house panel on a RAW-SCORE scale (mean mu, sd sigma).

    Identical geometry to panel() -- same 255x175 canvas, same curve, same
    ticks -- but positions come from z = (x - mu) / sigma and the labels show
    the raw values. Added 2026-08-14: 6.2.CQ2's eight iterations had been drawn
    on canvases 255 to 743 wide (all 150 tall), so the same question rendered
    figures between 319px and 700px, labels looked two to three times bigger on
    the narrow ones, and iteration 8's cut-offs collided into "382400". Widening
    the canvas to fit labels is the withdrawn approach; the house canvas is
    fixed and the mean label drops out instead.
    """
    z = lambda v: (v - mu) / float(sigma)
    zc = [z(c) for c in cuts]
    if shade == "between":
        za, zb = min(zc), max(zc)
    elif shade == "left":
        za, zb = Z_MIN, zc[0]
    else:
        za, zb = zc[0], Z_MAX

    g = []
    g.append(f'<path d="{_region_path(Z_MIN, Z_MAX)}" fill="{FILL_REST}"/>')
    g.append(f'<path d="{_region_path(za, zb)}" fill="{FILL_REGION}" '
             f'stroke="{REGION_EDGE}" stroke-width="1"/>')
    g.append(f'<path d="{_curve_path()}" fill="none" stroke="{CURVE}" '
             f'stroke-width="1.6"/>')
    g.append(f'<path d="M{X_LEFT:.1f},{AXIS_Y:.1f}L{X_RIGHT:.1f},{AXIS_Y:.1f}" '
             f'fill="none" stroke="{AXIS}" stroke-width="1"/>')

    # the mean: tick always, label only when it clears the nearest cut-off
    g.append(_tick(X_MEAN))
    if label_mean is None:
        label_mean = all(
            abs(X(z(c)) - X_MEAN) - half_width(fmt_raw(mu))
            - half_width(fmt_raw(c)) >= MEAN_CLEAR for c in cuts)
    if label_mean:
        g.append(_axis_label(X_MEAN, fmt_raw(mu)))

    for c in cuts:
        g.append(_tick(X(z(c))))
        g.append(_axis_label(X(z(c)), fmt_raw(c), y=CUT_LABEL_Y))

    if area is not None:
        xm = (X(za) + X(zb)) / 2.0
        zm = (xm - X_MEAN) / PX_PER_Z
        yc = Y(zm)
        if (AXIS_Y - yc) >= LEADER_BELOW:
            g.append(f'<text x="{xm:.4f}" y="{(yc + 152.0) / 2.0:.5f}" '
                     f'text-anchor="middle" font-family="{SANS}" '
                     f'font-size="{FONT:g}" fill="{VALUE}">'
                     f'<tspan dy="{TSPAN_DY}">{area}</tspan></text>')

    svg = (f'<svg viewBox="0 0 {CANVAS_W:g} {CANVAS_H:g}" '
            f'width="{CANVAS_W:g}" height="{CANVAS_H:g}" '
            f'style="width:{CANVAS_W:g}px;max-width:100%;height:auto" '
            f'xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-labelledby="ch6Desc{uid} ch6Title{uid}">'
            f'<title id="ch6Title{uid}">{title}</title>'
            f'<g aria-hidden="true">{"".join(g)}</g></svg>'
            f'<div class="sr-only" id="ch6Desc{uid}">{desc}</div>')
    # math=False only for a layout check that reads the <text> labels.
    return mathify(svg) if math else svg


CURVE_DESC = ("A normal distribution curve drawn from " + MINUS + "4 to 4 "
              "using a mean of 0 and a standard deviation of 1.")


def _op(sym, spoken):
    """An operator BETWEEN panels -- outside the SVG, as MathML, so it is
    spoken and so it cannot collide with a label."""
    return ('<span style="display:inline-block;vertical-align:middle;'
            'padding:0 6px">'
            '<math xmlns="http://www.w3.org/1998/Math/MathML">'
            f'<mo>{sym}</mo></math></span>')


def _cell(svg):
    """A div, not a span: the figure carries a trailing <div class="sr-only">
    and a div inside a span is invalid nesting -- the browser hoists it out of
    the inline-block and the row breaks.

    The row around the cells is white-space:nowrap, so the description is told it may wrap:
    unwrapped, a reviewer's 'show sr-only text' pushed the curves out of view (Elite,
    6.2.CQ2, 2026-11-19)."""
    svg = re.sub(r'(<div class="sr-only" id="[^"]+")>', r'\1 style="white-space:normal">', svg)
    return f'<div style="display:inline-block;vertical-align:middle">{svg}</div>'


def subtraction_row(z1, z2, area_lt_z1, area_lt_z2, area_between, uid):
    """The three-panel subtraction, house style:

        [ area left of z2 ]  -  [ area left of z1 ]  =  [ area between ]

    Three separate 255x175 SVGs with the operators as MathML between them.
    """
    p_lt2 = panel([z2], "left", area_lt_z2, f"{uid}1",
                  f"Area left of z{SUB2}",
                  CURVE_DESC + " The area under the curve to the left of the "
                  f"value labeled {fmt_z(z2)} is shaded and labeled "
                  f"{area_lt_z2}.")
    p_lt1 = panel([z1], "left", area_lt_z1, f"{uid}2",
                  f"Area left of z{SUB1}",
                  CURVE_DESC + " The area under the curve to the left of the "
                  f"value labeled {fmt_z(z1)} is shaded and labeled "
                  f"{area_lt_z1}.")
    p_btw = panel([z1, z2], "between", area_between, f"{uid}3",
                  f"Area from z{SUB1} to z{SUB2}",
                  CURVE_DESC + " The area under the curve between the values "
                  f"labeled {fmt_z(z1)} and labeled {fmt_z(z2)} is shaded and "
                  f"labeled {area_between}.")
    # Three 255px panels plus two operators need ~800px; the tutor panel is
    # ~750. So the row WILL wrap, and the only question is where. Left to
    # itself it breaks after each panel and strands the operator at the end of
    # the line ("[figure] −" / "[figure] =") , which reads as nothing at all.
    #
    # Glue each operator to the panel that FOLLOWS it and let the breaks fall
    # between those groups. Wrapped, it reads as an ordinary multi-line
    # equation:
    #         [ area left of z2 ]
    #     −   [ area left of z1 ]
    #     =   [ area between    ]
    # and unwrapped, on a wide screen, it is still one row.
    # NB: a <div>, not a <span> -- _cell() is a div and each figure carries a
    # trailing <div class="sr-only">. A div inside a span is invalid nesting;
    # the browser hoists it out and the grouping silently stops working.
    nowrap = 'display:inline-block;white-space:nowrap;vertical-align:middle'
    return ('<div style="text-align:center">'
            f'<div style="{nowrap}">{_cell(p_lt2)}</div>'
            f'<div style="{nowrap}">{_op(MINUS, "minus")}{_cell(p_lt1)}</div>'
            f'<div style="{nowrap}">{_op("=", "equals")}{_cell(p_btw)}</div>'
            '</div>')


# --- self-check against the shipped figure ----------------------------------
if __name__ == "__main__":
    checks = [
        ("y(-4)", Y(-4), 147.95471254523315),
        ("y(0)", Y(0), 13.0),
        ("x(-0.75)", X(-0.75), 106.40625),
        ("x(1.83)", X(1.83), 178.96875),
    ]
    xm = (X(-0.75) + X(1.83)) / 2
    checks.append(("area centre, between",
                   (Y((xm - X_MEAN) / PX_PER_Z) + 152) / 2, 91.65768773935295))
    xm = (X(-4) + X(1.83)) / 2
    checks.append(("area centre, left of z2",
                   (Y((xm - X_MEAN) / PX_PER_Z) + 152) / 2, 112.53095603212228))
    xm = (X(-4) + X(-0.75)) / 2
    yc = Y((xm - X_MEAN) / PX_PER_Z)
    checks += [("leader start", (yc + 152) / 2, 145.97785598356595),
               ("leader end", 2 * yc - 146, 133.91142393426378),
               ("label y", 2 * yc - 146 - 9.5, 124.41142393426378)]
    bad = 0
    for name, got, want in checks:
        ok = abs(got - want) < 1e-6
        bad += not ok
        print(f"  {'OK ' if ok else 'BAD'} {name:26} {got!r:24} want {want!r}")
    print("all shipped coordinates reproduced" if not bad else f"{bad} MISMATCH")
