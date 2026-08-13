"""Normal-curve SVG generator for BEG 6.x questions (matches the baked house format).
Reuses the invariant bell-curve outline; parameterizes shaded tail + threshold + labels.

TYPOGRAPHY (2026-08-13, from the SME/accessibility review of Chapter 6)

Numeric labels use a LINING-figure sans face; letters stay in Georgia.

Georgia is an oldstyle-figure font: its zero is x-height and ring-shaped, so at
the 10-11px these labels render at, `0` is genuinely hard to tell from a capital
`O`. That was reported as a content defect ("the value 0 appears similar to the
alphabet O") when it is a font-selection defect. Variables keep the serif so
`x`, `z` and the Greek still read as mathematics.

Operators are capped at OPERATOR_SIZE. The chapter shipped `−` and `=` at
font-size 20 against 10-13 labels, which is what "the mathematical content is
displayed in a large font, causing it to overlap" described.

Existing figures were repaired by
`hawkes-beg-authoring-rules/scripts/svg_repair_ch6.py`.
"""
import re

# Lining figures -- see the note above. Numerals only.
NUM_FONT = "'DejaVu Sans','Segoe UI',Arial,Helvetica,sans-serif"
SERIF = "Georgia,serif"
OPERATOR_SIZE = 13.0

CURVE = 'M 30.0 199.8 L 31.7 199.8 L 33.3 199.8 L 35.0 199.7 L 36.7 199.7 L 38.3 199.7 L 40.0 199.6 L 41.7 199.6 L 43.3 199.5 L 45.0 199.5 L 46.7 199.4 L 48.3 199.4 L 50.0 199.3 L 51.7 199.2 L 53.3 199.2 L 55.0 199.1 L 56.7 199.0 L 58.3 198.9 L 60.0 198.7 L 61.7 198.6 L 63.3 198.5 L 65.0 198.3 L 66.7 198.2 L 68.3 198.0 L 70.0 197.8 L 71.7 197.6 L 73.3 197.4 L 75.0 197.1 L 76.7 196.9 L 78.3 196.6 L 80.0 196.3 L 81.7 195.9 L 83.3 195.6 L 85.0 195.2 L 86.7 194.8 L 88.3 194.3 L 90.0 193.9 L 91.7 193.3 L 93.3 192.8 L 95.0 192.2 L 96.7 191.6 L 98.3 190.9 L 100.0 190.2 L 101.7 189.5 L 103.3 188.7 L 105.0 187.9 L 106.7 187.0 L 108.3 186.0 L 110.0 185.0 L 111.7 184.0 L 113.3 182.9 L 115.0 181.7 L 116.7 180.5 L 118.3 179.2 L 120.0 177.8 L 121.7 176.4 L 123.3 174.9 L 125.0 173.3 L 126.7 171.7 L 128.3 170.0 L 130.0 168.2 L 131.7 166.4 L 133.3 164.4 L 135.0 162.4 L 136.7 160.4 L 138.3 158.2 L 140.0 156.0 L 141.7 153.7 L 143.3 151.3 L 145.0 148.9 L 146.7 146.4 L 148.3 143.8 L 150.0 141.1 L 151.7 138.4 L 153.3 135.6 L 155.0 132.8 L 156.7 129.9 L 158.3 126.9 L 160.0 123.9 L 161.7 120.8 L 163.3 117.7 L 165.0 114.6 L 166.7 111.4 L 168.3 108.2 L 170.0 104.9 L 171.7 101.7 L 173.3 98.4 L 175.0 95.1 L 176.7 91.8 L 178.3 88.5 L 180.0 85.3 L 181.7 82.0 L 183.3 78.8 L 185.0 75.5 L 186.7 72.4 L 188.3 69.2 L 190.0 66.2 L 191.7 63.1 L 193.3 60.2 L 195.0 57.3 L 196.7 54.5 L 198.3 51.8 L 200.0 49.1 L 201.7 46.6 L 203.3 44.2 L 205.0 41.9 L 206.7 39.7 L 208.3 37.6 L 210.0 35.6 L 211.7 33.8 L 213.3 32.2 L 215.0 30.6 L 216.7 29.3 L 218.3 28.1 L 220.0 27.0 L 221.7 26.1 L 223.3 25.3 L 225.0 24.8 L 226.7 24.3 L 228.3 24.1 L 230.0 24.0 L 231.7 24.1 L 233.3 24.3 L 235.0 24.8 L 236.7 25.3 L 238.3 26.1 L 240.0 27.0 L 241.7 28.1 L 243.3 29.3 L 245.0 30.6 L 246.7 32.2 L 248.3 33.8 L 250.0 35.6 L 251.7 37.6 L 253.3 39.7 L 255.0 41.9 L 256.7 44.2 L 258.3 46.6 L 260.0 49.1 L 261.7 51.8 L 263.3 54.5 L 265.0 57.3 L 266.7 60.2 L 268.3 63.1 L 270.0 66.2 L 271.7 69.2 L 273.3 72.4 L 275.0 75.5 L 276.7 78.8 L 278.3 82.0 L 280.0 85.3 L 281.7 88.5 L 283.3 91.8 L 285.0 95.1 L 286.7 98.4 L 288.3 101.7 L 290.0 104.9 L 291.7 108.2 L 293.3 111.4 L 295.0 114.6 L 296.7 117.7 L 298.3 120.8 L 300.0 123.9 L 301.7 126.9 L 303.3 129.9 L 305.0 132.8 L 306.7 135.6 L 308.3 138.4 L 310.0 141.1 L 311.7 143.8 L 313.3 146.4 L 315.0 148.9 L 316.7 151.3 L 318.3 153.7 L 320.0 156.0 L 321.7 158.2 L 323.3 160.4 L 325.0 162.4 L 326.7 164.4 L 328.3 166.4 L 330.0 168.2 L 331.7 170.0 L 333.3 171.7 L 335.0 173.3 L 336.7 174.9 L 338.3 176.4 L 340.0 177.8 L 341.7 179.2 L 343.3 180.5 L 345.0 181.7 L 346.7 182.9 L 348.3 184.0 L 350.0 185.0 L 351.7 186.0 L 353.3 187.0 L 355.0 187.9 L 356.7 188.7 L 358.3 189.5 L 360.0 190.2 L 361.7 190.9 L 363.3 191.6 L 365.0 192.2 L 366.7 192.8 L 368.3 193.3 L 370.0 193.9 L 371.7 194.3 L 373.3 194.8 L 375.0 195.2 L 376.7 195.6 L 378.3 195.9 L 380.0 196.3 L 381.7 196.6 L 383.3 196.9 L 385.0 197.1 L 386.7 197.4 L 388.3 197.6 L 390.0 197.8 L 391.7 198.0 L 393.3 198.2 L 395.0 198.3 L 396.7 198.5 L 398.3 198.6 L 400.0 198.7 L 401.7 198.9 L 403.3 199.0 L 405.0 199.1 L 406.7 199.2 L 408.3 199.2 L 410.0 199.3 L 411.7 199.4 L 413.3 199.4 L 415.0 199.5 L 416.7 199.5 L 418.3 199.6 L 420.0 199.6 L 421.7 199.7 L 423.3 199.7 L 425.0 199.7 L 426.7 199.8 L 428.3 199.8 L 430.0 199.8'   # invariant standard-normal bell outline
_pts = [(float(a), float(b)) for a, b in re.findall(r'([\d.]+) ([\d.]+)', CURVE)]
SCALE = 200.0 / 3.7          # px per z (x in [30,430], center 230, +-3.7 z)
CX = 230.0                   # mean x-pixel
BASE = 200.0                 # baseline y

def _y_at(px):
    """Interpolate curve y at pixel-x px."""
    if px <= _pts[0][0]:
        return _pts[0][1]
    if px >= _pts[-1][0]:
        return _pts[-1][1]
    for i in range(1, len(_pts)):
        if _pts[i][0] >= px:
            x0, y0 = _pts[i-1]; x1, y1 = _pts[i]
            t = (px - x0) / (x1 - x0) if x1 != x0 else 0
            return y0 + t * (y1 - y0)
    return _pts[-1][1]

def _fmt(v): return f"{v:.1f}"


# --- accessibility ----------------------------------------------------------
# Official shape, "Question Builder Accessibility Support" (2026-08-13); rules in
# hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md 4b.
# An `aria-label` on the <svg> is NOT the fix: it is announced only on direct
# interaction with the image and is missed by keyboard navigation.
_SEQ = [0]


def reset_ids(start=0):
    """Restart the id counter -- call once per question so ids are stable."""
    _SEQ[0] = start


def accessible_svg(svg, desc, title=None):
    """Wrap a bare `<svg ...>...</svg>` in the four-part accessible shape.

    Returns the svg with `role="img"` + `aria-labelledby`, a short `<title id>`,
    a `<g aria-hidden="true">` around the graphics, and the full description in
    a trailing `<div class="sr-only" id>`. Ids are unique per call.
    """
    _SEQ[0] += 1
    did, tid = f"a11yDesc{_SEQ[0]}", f"a11yTitle{_SEQ[0]}"
    if title is None:
        title = "Normal curve"

    open_end = svg.index(">") + 1
    head, body = svg[:open_end], svg[open_end:-len("</svg>")]
    head = head.replace(' role="img"', "")
    head = head[:-1] + f' role="img" aria-labelledby="{did} {tid}">'
    return (f'{head}<title id="{tid}">{title}</title>'
            f'<g aria-hidden="true">{body}</g></svg>'
            f'<div class="sr-only" id="{did}">{desc}</div>')


def _describe_tail(mu_label, x_label, tail):
    side = "right" if tail == "right" else "left"
    return (f"Normal curve with a mean of {mu_label} and a cutoff marked at "
            f"{x_label}; the area to the {side} of {x_label} is shaded.")


def _describe_between(mu_s, a_s, b_s):
    return (f"Normal curve with a mean of {mu_s}; the area between {a_s} and "
            f"{b_s} is shaded.")


def make_svg(mu_label, x_label, z, tail, desc=None, accessible=True):
    """tail: 'right' = shade P(X> x); 'left' = shade P(X< x).

    `desc` overrides the generated description -- pass one whenever the scenario
    gives the figure a meaning the geometry alone does not (§4b: say nothing the
    figure does not show, give away nothing it withholds).
    """
    tx = round(CX + z * SCALE, 1)
    yt = round(_y_at(tx), 1)
    if tail == "right":
        seg = [p for p in _pts if p[0] > tx]
        d = f"M {_fmt(tx)} {_fmt(BASE)} L {_fmt(tx)} {_fmt(yt)} "
        d += " ".join(f"L {_fmt(px)} {_fmt(py)}" for px, py in seg)
        d += f" L {_fmt(_pts[-1][0])} {_fmt(BASE)} Z"
    else:  # left
        seg = [p for p in _pts if p[0] < tx]
        d = f"M {_fmt(_pts[0][0])} {_fmt(BASE)} "
        d += " ".join(f"L {_fmt(px)} {_fmt(py)}" for px, py in seg)
        d += f" L {_fmt(tx)} {_fmt(yt)} L {_fmt(tx)} {_fmt(BASE)} Z"
    svg = (
        '<svg width="460" height="256" viewBox="0 0 460 256" '
        'xmlns="http://www.w3.org/2000/svg" role="img">'
        f'<path d="{d}" fill="#bcd6ec" stroke="none" opacity="0.85"/>'
        f'<path d="{CURVE}" fill="none" stroke="#c0143c" stroke-width="2.2"/>'
        '<line x1="24" y1="200.0" x2="436" y2="200.0" stroke="#222" stroke-width="1.3"/>'
        '<text x="438" y="204.0" font-size="13" font-style="italic" '
        'font-family="Georgia,serif" fill="#222">x</text>'
        f'<line x1="{CX}" y1="200.0" x2="{CX}" y2="24.0" stroke="#444" '
        'stroke-width="1" stroke-dasharray="4 3"/>'
        f'<line x1="{_fmt(tx)}" y1="200.0" x2="{_fmt(tx)}" y2="194.0" '
        'stroke="#444" stroke-width="1"/>'
        f'<text x="{CX}" y="216.0" font-size="12" text-anchor="middle" '
        f'font-family="Georgia,serif" fill="#222">{mu_label}</text>'
        f'<text x="{_fmt(tx)}" y="216.0" font-size="12" text-anchor="middle" '
        f'font-family="Georgia,serif" fill="#222">{x_label}</text>'
        '</svg>')
    if not accessible:
        return svg
    return accessible_svg(svg, desc or _describe_tail(mu_label, x_label, tail))

def make_svg_between(mu_s, a_s, b_s, z1, z2, desc=None, accessible=True):
    """Shade the band between z1 and z2 (a < b). Mean dashed line always at CX."""
    x1 = round(CX + z1 * SCALE, 1); x2 = round(CX + z2 * SCALE, 1)
    y1 = round(_y_at(x1), 1); y2 = round(_y_at(x2), 1)
    seg = [p for p in _pts if x1 < p[0] < x2]
    d = "M %s 200.0 L %s %s " % (_fmt(x1), _fmt(x1), _fmt(y1))
    d += " ".join("L %s %s" % (_fmt(px), _fmt(py)) for px, py in seg)
    d += " L %s %s L %s 200.0 Z" % (_fmt(x2), _fmt(y2), _fmt(x2))
    ticks = ""
    for xt in (x1, x2):
        if abs(xt - CX) > 0.5:
            ticks += ('<line x1="%s" y1="200.0" x2="%s" y2="194.0" stroke="#444" stroke-width="1"/>'
                      % (_fmt(xt), _fmt(xt)))
    svg = (
        '<svg width="460" height="256" viewBox="0 0 460 256" '
        'xmlns="http://www.w3.org/2000/svg" role="img">'
        '<path d="%s" fill="#bcd6ec" stroke="none" opacity="0.85"/>'
        '<path d="%s" fill="none" stroke="#c0143c" stroke-width="2.2"/>'
        '<line x1="24" y1="200.0" x2="436" y2="200.0" stroke="#222" stroke-width="1.3"/>'
        '<text x="438" y="204.0" font-size="13" font-style="italic" font-family="Georgia,serif" fill="#222">x</text>'
        '<line x1="%s" y1="200.0" x2="%s" y2="24.0" stroke="#444" stroke-width="1" stroke-dasharray="4 3"/>'
        '%s%s'
        '<text x="%s" y="216.0" font-size="12" text-anchor="middle" font-family="Georgia,serif" fill="#222">%s</text>'
        '<text x="%s" y="216.0" font-size="12" text-anchor="middle" font-family="Georgia,serif" fill="#222">%s</text>'
        '</svg>') % (
        d, CURVE, _fmt(CX), _fmt(CX), ticks,
        # lower-bound label at x1 only when it does not sit on the mean line
        ('<text x="%s" y="216.0" font-size="12" text-anchor="middle" font-family="Georgia,serif" fill="#222">%s</text>'
         % (_fmt(x1), a_s)) if abs(x1 - CX) > 3 else '',
        _fmt(CX), mu_s, _fmt(x2), b_s)
    if not accessible:
        return svg
    return accessible_svg(svg, desc or _describe_between(mu_s, a_s, b_s))
