r"""BEG 4e Chapter 2 calculators (2.1 frequency distributions, 2.2 qualitative displays, 2.3 quantitative
displays, 2.4 analyzing graphs, infographics and dashboards), built for the 2026-11-24 Chapter 2 gate
folder (25 questions).

Method (BEG3 Chapter 2 and the questions' own definitions):
  2.1  class width = (largest - smallest) / number of classes, rounded UP to the precision of the data;
       a class ends one unit of precision below the next lower limit; midpoint = (lower + upper) / 2;
       relative frequency = f / n.
  2.2  pie chart: each category as a share of the whole; bar graph: the amount in each category, any order;
       Pareto chart: a bar graph with the bars in descending order of frequency, typically for nominal data;
       side-by-side: one bar per group in each category; stacked: one bar per category, split by group.
  2.3  a line graph shows change over time; histogram, stem-and-leaf plot and dot plot show how the values
       are distributed.
  2.4  the axis must fit the data, the time axis must run in date order, pictures must keep their areas in
       proportion, a graph of percentages gives no counts, causes or future values.

The values come from the question's own table, figure (SVG bars, wedges, cards, axis, scale) or text,
never from the key or distractor columns. Every stored 0% free-response answer must be the mistake its
own feedback names (wrong-answer-unexplained, feedback-mismatch). Every multiple-choice choice is judged
from its words. A screen that rests on a definition or a judgement, not on numbers, is marked CONCEPT:
its rule is a definition or this file's own reading, so a person still confirms it.

Spec {"topic": name, ...column letters}:
  ch2_class_goal     {"goal"}                          2.1.CQ1 CONCEPT
  ch2_quakes {}      2.1.RD2          ch2_obesity {}   2.1.RD3
  ch2_rel_vs_raw     {"c", "d", "table"}               2.1.TB27
  ch2_ungrouped      {}                                2.1.TB29 (the cut-offs, 10 and 40 values, are CONCEPT)
  ch2_midpoint       {"n", "mid", ("mean",) "lo", "hi", "table"} 2.1.TB30
  ch2_display        {"text"}                          2.2.CQ1 CONCEPT
  ch2_display_rd     {"table", "year"}                 2.2.RD1 CONCEPT
  ch2_delay          {"table", "fig", "sol"}           2.2.RD2 (Part 1 CONCEPT)
  ch2_pareto_valid   {"table", "sol"(, "cat", "col")}  2.2.TB3, 2.2.TB5 (ordinal / nominal is CONCEPT)
  ch2_pareto_order   {"table", "sol"}                  2.2.TB4
  ch2_courses        {"q", "n", "sol"}                 2.2.TB7
  ch2_pets           {"fig"}                           2.2.TB8
  ch2_pie            {"table", "fig", "wedge", "sign"} 2.2.TB9-10
  ch2_conclude       {"graph"}                         2.3.CQ2 (causes and predictions are CONCEPT)
  ch2_time_display   {}                                2.3.RD1 CONCEPT
  ch2_pictograph     {"fig", ...}                      2.4.CQ1
  ch2_multi_response {} 2.4.RD1 CONCEPT      ch2_axis_range {} 2.4.RD2      ch2_date_order {} 2.4.RD3
  ch2_infographic    {"fig", "gal", "u1", "u2", "u3"}  2.4.TB19 (Part 3 CONCEPT)
  ch2_dashboard      {"fig", ...}                      2.4.TB21 (Part 3 CONCEPT)
  ch2_static_dynamic {} 2.4.TB26 CONCEPT     ch2_crowded {"fig", "n", "goal"} 2.4.TB27 CONCEPT
  ch2_wordcloud      {"fig"}                           2.2.TB1-2 (unique largest type; description = figure)
  ch2_display_benefit {}                              2.3.CQ1_elite CONCEPT (statement -> display)
  ch2_best_misleading {"graphs": [3 letters]}         2.4.CQ2_elite (graph faults read from the QB graph XML)
  2.1 RD1/TB25/TB26/TB28: see beg4_ch2_1_extra.py (ch2_relfreq_meaning, ch2_valid_pct, ch2_round_up, ch2_cumulative)
"""
import base64
import html as _html
import math
import re
from decimal import Decimal, ROUND_CEILING

from qrender import settings, accepts, boxes, round_half_up, mathml_to_text
from .gate_common import D, cell, render_safe, numbers
from .beg4_poisson_normal import _judge, _part
from .beg4_ch7 import _q, _choices, _rules, _clean
from .beg4_ch3 import fill, table_rows, td_values, name_value_pairs, _attrs

TOPIC_NAMES = ('ch2_class_goal', 'ch2_quakes', 'ch2_obesity', 'ch2_rel_vs_raw', 'ch2_ungrouped', 'ch2_midpoint',
               'ch2_display', 'ch2_display_rd', 'ch2_delay', 'ch2_pareto_valid', 'ch2_pareto_order', 'ch2_courses',
               'ch2_pets', 'ch2_pie', 'ch2_conclude', 'ch2_time_display', 'ch2_pictograph', 'ch2_multi_response',
               'ch2_axis_range', 'ch2_date_order', 'ch2_infographic', 'ch2_dashboard', 'ch2_static_dynamic',
               'ch2_crowded', 'ch2_display_benefit', 'ch2_wordcloud', 'ch2_best_misleading')
FAMILY = {'rf': 'relative frequency of the lowest class', 'cw': 'class width', 'cnt': 'count in the first class',
          'enrol': 'enrollment asked for', 'share': 'percentage a wedge represents', 'inc': 'percentage increase',
          'two': 'two percentages combined', 'gal': 'gallons for one use', 'dollars': 'dollars from one category'}
F, T = False, True
MONTHS = 'January February March April May June July August September October November December'.split()


# --- reading what the student sees --------------------------------------------------------------

def plain(h):
    h = re.sub(r'<svg.*?</svg>|<span class="sr-only">[^<]*</span>', ' ', str(h), flags=re.S)
    t = _html.unescape(re.sub(r'<[^>]+>', ' ', h)).replace('{,}', '').replace('\xa0', ' ')
    return re.sub(r' ([,.;:])', r'\1', _clean(t))


def ctext(q, row, spec, key):
    return plain(cell(q, row, spec, key) or '')


def rendered(q, s, row):
    """A field with every expression and cell filled in, plain, figures removed."""
    return plain(fill(q, s, row))


def svgs(h):
    return re.findall(r'<svg.*?</svg>', str(h), re.S)


def imgs(h):
    """The decoded SVG of every embedded picture, with its alt text."""
    out = []
    for tag in re.findall(r'<img\b[^>]*>', str(h)):
        m = re.search(r'base64,([A-Za-z0-9+/=]+)', tag)
        a = re.search(r'alt="([^"]*)"', tag)
        if m:
            out.append((base64.b64decode(m.group(1)).decode('utf-8'), _html.unescape(a.group(1)) if a else ''))
    return out


def stexts(svg):
    """[(x, y, text)] of every text of a picture, in order. GRADING-WALK PATCH 2026-12-05: a label that
    svg_math_labels.py turned into <foreignObject><div><math> is read too, at the anchor and baseline the
    converter started from (x from text-align, y = top + 0.8 em of the original size; dy folded in).
    A braced comma {,} in a converted number is dropped (2.2 walk)."""
    out = []
    for m in re.finditer(r'<text\b([^>]*)>(.*?)</text>|<foreignObject\b([^>]*)>(.*?)</foreignObject>', svg, re.S):
        if m.group(1) is not None:
            a, b = m.group(1), m.group(2)
            out.append((float(_attrs(a).get('x', 0) or 0), float(_attrs(a).get('y', 0) or 0),
                        _clean(_html.unescape(re.sub(r'<[^>]+>', '', b)))))
        else:
            a, b = _attrs(m.group(3)), re.sub(r'\{,\}', '', m.group(4))
            sm = re.search(r'style="([^"]*)"', b)
            st = sm.group(1) if sm else ''
            fm = re.search(r'font-size:([\d.]+)px', st)
            fs = float(fm.group(1)) if fm else 12.0
            fs0 = fs if 'font-weight:700' in st else fs + 1
            am = re.search(r'text-align:(\w+)', st)
            al = am.group(1) if am else 'left'
            x, w = float(a.get('x', 0) or 0), float(a.get('width', 0) or 0)
            x = {'center': x + w / 2, 'right': x + w}.get(al, x)
            y = float(a.get('y', 0) or 0) + 0.8 * fs0
            out.append((x, y, _clean(_html.unescape(re.sub(r'<[^>]+>', '', b)))))
    return out


def rects(svg):
    f = lambda d, k: float(d.get(k, 0) or 0)
    return [(f(a, 'x'), f(a, 'y'), f(a, 'width'), f(a, 'height'), a.get('fill', '').lower())
            for a in map(_attrs, re.findall(r'<rect\b[^>]*>', svg))]


def is_num(s):
    return re.fullmatch(r'\d+(?:\.\d+)?', s) is not None


def bars(svg):
    """Vertical bars: [{cat, group, value (the number printed above, or None), x, w, h}], left to right, lower
    part first. Categories come from the labels under the baseline, groups from the legend squares."""
    R, TX = rects(svg), stexts(svg)
    square = lambda r: r[2] == r[3] and r[2] < 16
    leg = {}
    for x, y, w, h, c in filter(square, R):
        t = [s for tx, ty, s in TX if 0 < tx - (x + w) < 8 and abs(ty - (y + h)) < 6]
        leg[c] = t[0].lower() if t else '?'
    B = [r for r in R if not square(r) and r[2] < 120]
    base = max(r[1] + r[3] for r in B)
    cats = {}
    for x, y, s in TX:
        if y > base + 5 and s and not is_num(s):
            cats.setdefault(x, []).append(s)
    out = []
    for x, y, w, h, c in sorted(B, key=lambda r: (r[0], -r[1])):
        mid = x + w / 2
        val = [s for tx, ty, s in TX if abs(tx - mid) < 1 and 0 < y - ty < 10 and is_num(s)]
        near = min(cats, key=lambda k: abs(k - mid))
        out.append({'cat': ' '.join(cats[near]).lower(), 'group': leg.get(c, ''), 'value': int(val[0]) if val else None,
                    'x': x, 'w': w, 'h': h})
    return out


def proportional(items, tol=0.8):
    """items [(height in px, value)] share one scale that starts at zero (within tol px)."""
    top = max(items, key=lambda p: p[1])
    k = top[0] / float(top[1])
    return all(abs(h - k * float(v)) <= tol for h, v in items)


desc = plain     # the words outside the picture in a cell are its screen-reader description


def pairs_of(q, row, spec):
    return name_value_pairs(fill(q, cell(q, row, spec, 'table'), row))


def header_cells(h):
    """The column headings (the last header row) of the first table."""
    return [plain(c) for c in re.findall(r'<th\b[^>]*>(.*?)</th>', re.split(r'<tbody', str(h))[0], re.S)]


def stem(q, row):
    return rendered(q, (q.d.get('questionHeader') or '') + ' ' + (q.steps[0].get('questionTemplate') or ''), row)


def _frac_text(q, i, row):
    """An expression as text with a / between a fraction's numerator and denominator (the shared reader
    joins <mfrac><mn>21.7</mn><mn>6</mn></mfrac> into "21.76"; 2.1.RD3 Solution, Ch2 walk 2026-12-05)."""
    e = q.expr.get(i)
    if not e or not e.get('mathml'):
        return '@Expression[%d]' % i
    m = re.sub(r'<mfrac>(.*?)</mfrac>', lambda f: '<mfrac>' + re.sub(r'</(mn|mrow|mi)>\s*<(mn|mrow|mi)\b', r'</\1><mo>/</mo><\2', f.group(1), count=1) + '</mfrac>',
               e['mathml'], flags=re.S)
    return mathml_to_text(q._sub_vars(m, row, []))


def sol(q, row, part=0):
    s = re.sub(r'@Expression\[(\d+)\]', lambda m: ' ' + _frac_text(q, int(m.group(1)), row) + ' ', str(q.steps[part].get('solution') or ''))
    return rendered(q, s, row)


def nums(s):
    return numbers(s.replace('{,}', ','))


def err(code, where, msg, ex=''):
    return ('ERROR', code, where, msg, str(ex))


def ends_with_key(q, row):
    """The Solution of every multiple-choice part ends on the keyed choice(s)."""
    out = []
    norm = lambda s: re.sub(r'[^\w≈=]', '', s.lower())
    for i, st in enumerate(q.steps):
        if st.get('answerType') != 'multipleChoice':
            continue
        keys = [norm(plain(fill(q, a.get('text') or '', row))) for a in st['answers'] if (a.get('credit') or 0) >= 100]
        s = norm(sol(q, row, i))
        # "3 or 4 broad age classes would suffice to capture ..." is the choice "3 or 4 age classes would suffice"
        end = s[s.rfind('therefore'):].replace('broadage', 'age')
        if any(k not in end for k in keys):
            out.append(err('solution-end-key', 'Part %d solution' % (i + 1), 'the Solution does not end on the keyed choice.', keys[0]))
    return out


# --- the figures and tables of each question -----------------------------------------------------

def quake_classes(q, row):
    out = []
    for r in table_rows(fill(q, q.d['questionHeader'], row)):
        n = nums(' '.join(c for _, c in r))
        out.append((n[0], n[1], int(n[2])))
    return out


def ob_values(q, row):
    return td_values(fill(q, q.d['questionHeader'], row))


def ob_classes(x, k=6, unit=Decimal('0.1')):
    w = ((max(x) - min(x)) / k).quantize(unit, rounding=ROUND_CEILING)
    lo = [min(x) + i * w for i in range(k)]
    return w, [(a, a + w - unit, sum(1 for v in x if a <= v <= a + w - unit)) for a in lo]


def two_col(q, row, spec):
    """(class labels, first column, second column)."""
    rows = [r[-3:] for r in table_rows(fill(q, cell(q, row, spec, 'table'), row))]
    return [r[0][1] for r in rows], [int(D(r[1][1])) for r in rows], [int(D(r[2][1])) for r in rows]


def course_figs(q):
    s = svgs(q.d['questionHeader'])
    side, st = bars(s[0]), bars(s[1])
    parts, tot = {}, {}
    for b in side:
        parts.setdefault(b['cat'], {})[b['group']] = b['value']
    for b in st:
        if b['value'] is not None:
            tot[b['cat']] = b['value']
    return side, st, parts, tot


def course_ask(q, row, spec):
    """(kind, course, group) of what the stem asks, read from its words."""
    s = ctext(q, row, spec, 'q').lower()
    m = re.search(r'how many students are enrolled in (.+?) altogether', s)
    if m:
        return 'total', m.group(1), None
    m = re.search(r'how many more (\w+) than (\w+) are enrolled in (.+?)\?', s)
    if m:
        return 'diff', m.group(3), (m.group(1), m.group(2))
    m = re.search(r'how many (freshmen|sophomores) are enrolled in (.+?)\?', s)
    if m:
        return 'part', m.group(2), m.group(1)
    return None, None, None


def wedges(svg):
    """[(letter, share of the circle)] clockwise from the top, from the arcs; each letter by where it is drawn."""
    out = []
    for d in re.findall(r'<path d="([^"]*)"', svg):
        n = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', d)]
        cx, cy, x1, y1 = n[:4]
        x2, y2 = n[-2:]
        ang = lambda x, y: math.degrees(math.atan2(x - cx, cy - y)) % 360
        a, s = ang(x1, y1), (ang(x2, y2) - ang(x1, y1)) % 360
        L = [t for x, y, t in stexts(svg) if re.fullmatch('[A-Z]', t) and (ang(x, y) - a) % 360 < s]
        out.append((L[0] if len(L) == 1 else '?', s / 360))
    return out


def pie_ask(q, row, spec):
    P = pairs_of(q, row, spec)
    n = sum(v for _, v in P)
    W = dict(wedges(svgs(cell(q, row, spec, 'fig'))[0]))
    letter = ctext(q, row, spec, 'wedge')
    s = W.get(letter)
    hit = [(c, v) for c, v in P if s is not None and abs(float(v / n) - s) < 0.003]
    return P, n, W, letter, (hit[0] if len(hit) == 1 else (None, None))


def qgraph(h):
    lab = r'<label><script type="text"><!\[CDATA\[(.*?)\]\]'
    return {'title': re.findall(r'CDATA\[(.*?)\]\]', h)[0], 'x': re.findall(lab, h[:h.find('<vertical>')]),
            'axis': re.findall(r'<axiscaption><script type="text"><!\[CDATA\[(.*?)\]\]', h)[-1],
            'v': [D(x) for x in re.findall(r'<bar><value>(.*?)</value>', h)],
            'min': D(re.search(r'<minvalue>(.*?)<', h).group(1)), 'max': D(re.search(r'<maxvalue>(.*?)<', h).group(1))}


def picto(q, row, spec):
    """(old, new, old year, new year, area ratio) read from the pictograph itself: the same outline drawn twice,
    the second enlarged by one scale factor (so its area is the factor squared)."""
    s = svgs(cell(q, row, spec, 'fig'))[0]
    t = [plain(x) for x in re.findall(r'<tspan[^>]*>(.*?)</tspan>', s)]
    # GRADING-WALK PATCH 2026-12-05: amounts converted to <foreignObject><math> by svg_math_labels.py
    t += [re.sub(r'\s+', ' ', plain(x)).strip().replace('$ ', '$') for x in re.findall(r'<foreignObject\b[^>]*>(.*?)</foreignObject>', s, re.S)]
    money = [D(m.group(1)) for m in (re.search(r'\$([\d.]+) million', x) for x in t) if m]
    years = [x for x in t if re.fullmatch(r'\d{4}', x)]
    P = re.findall(r'<path\b[^>]* d="([^"]*)"', s)
    sc = re.findall(r'scale\(([\d.]+)\)', s)
    if len(P) == 2 and P[0] == P[1] and len(sc) == 1 and len(money) == 2 and len(years) == 2:
        return money[0], money[1], years[0], years[1], D(sc[0]) ** 2
    return None


def pct_bars(q, row, spec):
    """({use: (percent, bar length, bar left edge, color)}, gallons per day) of the infographic."""
    s = svgs(cell(q, row, spec, 'fig'))[0]
    TX, R, out = stexts(s), rects(s), {}
    for x, y, t in TX:
        m = re.fullmatch(r'(\d+)%', t)
        if m:
            name = [u for a, b, u in sorted(TX, key=lambda t: abs(t[1] - y)) if abs(b - y) < 6 and a < 60 and len(u) > 1][0]
            r = sorted(R, key=lambda r: abs(r[1] + r[3] / 2 - y))[0]
            out[name.lower()] = (int(m.group(1)), r[2], r[0], r[4])
    g = [m.group(1) for m in (re.search(r'about ([\d,]+) gallons', t) for _, _, t in TX) if m]
    return out, D(g[0])


def cards(svg):
    """({card label: value}, {card label: note}) of a dashboard."""
    TX, v, n = stexts(svg), {}, {}
    for x, y, w, h, c in rects(svg):
        t = [s for a, b, s in TX if x <= a <= x + w and y <= b <= y + h]
        if c == '#ffffff' and len(t) >= 2:
            v[t[0].lower()] = t[1]
            n[t[0].lower()] = t[2] if len(t) > 2 else ''
    return v, n


def dash(q, row, spec):
    v, n = cards(svgs(cell(q, row, spec, 'fig'))[0])
    m = lambda k: D(v[k].replace('$', ''))
    return {'today': m("today's sales"), 'yest': m("yesterday's sales"), 'avg': m('weekly average'),
            'last': m('same day last week'), 'cat': v['most popular category'].lower(), 'visitors': m('visitors today'),
            'pct': D(re.search(r'(\d+)% of today', n['most popular category']).group(1)),
            'note': n["yesterday's sales"], 'cards': v}


def line_pts(svg):
    """(axis minimum, maximum, [(x px, value)]) of a line chart."""
    num = [(y, float(t)) for x, y, t in stexts(svg) if re.fullmatch(r'-?\d+(?:\.\d+)?', t) and 0 < x < 79]
    (y0, v0), (y1, v1) = num[0], num[-1]
    pts = re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)"', svg)
    return v0, v1, [(float(x), v0 + (float(y) + 4 - y0) * (v1 - v0) / (y1 - y0)) for x, y in pts]


def date_figs(q):
    """[(dates left to right, {date: {county color: count}}, alt text)] of the two charts."""
    out = []
    for s, alt in imgs(q.steps[0]['questionTemplate']):
        TX = stexts(s)
        yl = [(y, float(t)) for x, y, t in TX if x < 80 and is_num(t)]
        k = (yl[-1][1] - yl[0][1]) / (yl[0][0] - yl[-1][0])
        days = [(x, t) for x, y, t in TX if re.fullmatch(r'\d\d/\d\d', t)]
        val = {}
        for x, y, w, h, c in rects(s):
            if x > 80 and w < 12.5 and w != h:
                val.setdefault(min(days, key=lambda p: abs(p[0] - x - w / 2))[1], {})[c] = round(h * k)
        out.append(([t for _, t in days], val, alt))
    return out


# --- free response -------------------------------------------------------------------------------

def family_of_text(question, prefix):
    t = question.lower()
    for pat, fam in (('relative frequency of the lowest', 'rf'), ('class width should', 'cw'), ('how many countries', 'cnt'),
                     ('what percentage of the total does wedge', 'share'), ('by what percentage did funds', 'inc'),
                     ('what percentage of indoor water', 'two'), ('how many gallons of water', 'gal'),
                     ('how many dollars of today', 'dollars'), ('enrolled in', 'enrol')):
        if pat in t:
            return fam
    return None


def quantities(q, row, spec):
    t, out = spec['topic'], []
    right = lambda name, fam, v, label: out.append(_q(name, fam, 'right', v, label))
    wrong = lambda name, fam, v, label: out.append(_q(name, fam, 'wrong', v, label))
    if t == 'ch2_quakes':
        f = [c[2] for c in quake_classes(q, row)]
        n = sum(f)
        rf = D(f[0]) / n
        right('rf', 'rf', rf * 100, 'f / n of the lowest class, as a percentage')
        for i, v in enumerate(f[1:]):
            wrong('rf_c%d' % i, 'rf', D(v) / n * 100, 'the relative frequency of another class')
        wrong('rf_comp', 'rf', 100 - rf * 100, 'everything outside the class')
        wrong('rf_f', 'rf', f[0], 'the count, not a share')
        wrong('rf_dec', 'rf', rf, 'the decimal, not a percentage')
    elif t == 'ch2_obesity':
        x = ob_values(q, row)
        w, c = ob_classes(x)
        raw = (max(x) - min(x)) / 6
        right('cw', 'cw', w, 'range / 6, rounded up to one decimal place')
        wrong('cw_near', 'cw', round_half_up(raw, 1), 'the width rounded to the nearest, not up')
        wrong('cw_range', 'cw', max(x) - min(x), 'the range, not divided by the number of classes')
        wrong('cw_whole', 'cw', raw.to_integral_value(rounding=ROUND_CEILING), 'the width rounded up to a whole number')
        right('cnt', 'cnt', c[0][2], 'the values in the first class')
        wrong('cnt_open', 'cnt', sum(1 for v in x if c[0][0] < v <= c[0][1]), 'the smallest value left out')
        wrong('cnt_2', 'cnt', c[1][2], 'the second class, not the first')
        # the class carried past its end: up to the next class's lower limit, or up to its first value
        nxt = min(v for v in x if v > c[0][1])
        for nm, top in (('cnt_limit', c[1][0]), ('cnt_next', nxt)):
            v = sum(1 for y in x if y <= top)
            if v != c[0][2]:
                wrong(nm, 'cnt', v, 'values counted past the end of the first class')
    elif t == 'ch2_courses':
        _, _, P, _ = course_figs(q)
        kind, course, g = course_ask(q, row, spec)
        if course in P:
            fr, so = P[course]['freshmen'], P[course]['sophomores']
            val = {'total': fr + so, 'diff': abs(fr - so), 'fr': fr, 'so': so}
            key = {'total': 'total', 'diff': 'diff', 'part': 'fr' if g == 'freshmen' else 'so'}[kind]
            lab = {'total': 'the whole course', 'diff': 'the difference between the classes', 'fr': 'the freshman bar',
                   'so': 'the sophomore bar'}
            for k, v in val.items():
                (right if k == key else wrong)('en_' + k, 'enrol', v, lab[k])
            if kind == 'part':
                for c2, p2 in P.items():
                    if c2 != course:
                        wrong('en_o_' + c2, 'enrol', p2[g], 'the same class in another course (%s)' % c2)
    elif t == 'ch2_pie':
        P, n, _, _, (c, f) = pie_ask(q, row, spec)
        if c:
            right('sh', 'share', f / n * 100, 'frequency / total of the wedge named')
            for i, (c2, f2) in enumerate(x for x in P if x[0] != c):
                wrong('sh_c%d' % i, 'share', f2 / n * 100, 'the share of another category (%s)' % c2)
            wrong('sh_f', 'share', f, 'the frequency, not a percentage')
            wrong('sh_other', 'share', f / (n - f) * 100, 'compared with the other categories combined')
            wrong('sh_left', 'share', 100 - f / n * 100, 'the share left over')
            wrong('sh_dec', 'share', f / n, 'the decimal, not a percentage')
    elif t == 'ch2_pictograph':
        p = picto(q, row, spec)
        if p:
            a, b = p[0], p[1]
            right('inc', 'inc', (b - a) / a * 100, '(new - old) / old * 100')
            wrong('inc_10', 'inc', (b - a) / a * 10, 'the ratio multiplied by 10, not by 100')
            wrong('inc_dec', 'inc', (b - a) / a, 'the decimal, not a percentage')
            wrong('inc_sum', 'inc', (b + a) / a * 100, 'the amounts added, not subtracted')
            wrong('inc_d', 'inc', b - a, 'the increase in dollars, not a percentage')
            wrong('inc_new', 'inc', (b - a) / b * 100, 'divided by the new amount')
    elif t == 'ch2_infographic':
        B, g = pct_bars(q, row, spec)
        u = [ctext(q, row, spec, k).lower() for k in ('u1', 'u2', 'u3')]
        if all(k in B for k in u):
            a, b, c = (B[k][0] for k in u)
            right('two', 'two', a + b, 'the two bars added')
            wrong('two_a', 'two', a, 'the first use alone')
            wrong('two_b', 'two', b, 'the second use alone')
            wrong('two_c', 'two', 100 - a - b, 'everything else')
            right('gal', 'gal', g * c / 100, 'the percent as a decimal times the daily total')
            wrong('gal_p', 'gal', c, 'the percent, not gallons')
            wrong('gal_x', 'gal', g * c, 'the percent not written as a decimal')
            wrong('gal_d', 'gal', g * a / 100, 'the share of the first use named in Part 1')
    elif t == 'ch2_dashboard':
        d = dash(q, row, spec)
        s = d['pct'] / 100
        right('dol', 'dollars', d['today'] * s, 'the share times today\'s sales')
        wrong('dol_avg', 'dollars', d['avg'] * s, 'the share of the weekly average')
        wrong('dol_yes', 'dollars', d['yest'] * s, 'the share of yesterday\'s total')
        wrong('dol_last', 'dollars', d['last'] * s, 'the share of the same day last week')
        wrong('dol_x', 'dollars', d['today'] * d['pct'], 'the percentage not written as a decimal')
    out = dict(out)
    for name, fam in NEEDED.get(t, ()):
        # an unreadable figure or stem: no right answer can match, so the version is reported, never skipped
        out.setdefault(name, _q(name, fam, 'right', -999999, 'the answer (its figure or stem could not be read)')[1])
    return out


NEEDED = {'ch2_courses': [('en_total', 'enrol'), ('en_diff', 'enrol'), ('en_fr', 'enrol'), ('en_so', 'enrol')], 'ch2_pie': [('sh', 'share')],
          'ch2_pictograph': [('inc', 'inc')], 'ch2_infographic': [('two', 'two'), ('gal', 'gal')]}

# what a 0% answer's own feedback says went wrong -> the quantity the stored value must be (first match wins)
FEEDBACK = {
    'ch2_quakes': [('not the count of another class|count of the class named, not another class', r'rf_c\d'), ('not everything outside', 'rf_comp'), ('not the count itself', 'rf_f'),
                   ('instead of a decimal', 'rf_dec')],
    'ch2_obesity': [('never to the nearest|always rounded up, not down', 'cw_near'),
                    ('range is only the first step|divide the range by the number of classes', 'cw_range'),
                    ('rounded up to the precision of the data|round up to one decimal place, not to a whole number', 'cw_whole'),
                    ('ends just below where the second class begins', 'cnt_limit|cnt_next'),
                    ('smallest value, so that value is counted', 'cnt_open')],
    'ch2_courses': [('this is the difference between', 'en_diff'), ('this is the freshman (?:bar only|class in the same)', 'en_fr'),
                    ('this is the sophomore (?:bar only|class in the same)', 'en_so'), ('this is the whole course', 'en_total'),
                    (r'number of freshmen in .* not the difference', 'en_fr'),
                    (r'number of sophomores in .* not the difference', 'en_so'),
                    (r'this is the (?:freshman|sophomore) class in (.+?), not', 'en_o_%s')],
    'ch2_pie': [('belongs to a different category|category, not another category', r'sh_c\d'),
                ('a frequency is a count|not the frequency alone', 'sh_f'),
                ('other categories combined|total of all frequencies, not of the other categories', 'sh_other'),
                ('what is left over|not the share left after removing it', 'sh_left'), ('as a percentage instead of a decimal', 'sh_dec')],
    'ch2_pictograph': [('you must multiply by 100, not by 10|percentage multiplies by 100, not by 10', 'inc_10'), ('not by adding the old amount and the new', 'inc_sum'), ('not new plus old', 'inc_sum'),
                       ('amount increased is not the percent(?:age)? increase', 'inc_d')],
    'ch2_infographic': [('share of everything else|share of the other categories, not of the two named', 'two_c'),
                        ('asks for two categories together', 'two_a'), ('alone, not of the two categories together', 'two_a|two_b'),
                        ('not a count of gallons|not a number of gallons', 'gal_p'),
                        ('multiplying by the percentage instead|used as a decimal, not as a whole number', 'gal_x'),
                        ('uses the share of', 'gal_d')],
    'ch2_dashboard': [('applies it to the weekly average|not to the weekly average', 'dol_avg'),
                      ('write the percentage as a decimal|used as a decimal, not as a whole number', 'dol_x'),
                      ("applies it to yesterday's total|not to yesterday's total", 'dol_yes'), ('not to the same day last week', 'dol_last')],
}


def stored_wrong_findings(q, row, spec):
    """Each 0% answer must be a named mistake of its screen, and the one its own feedback names; a value quoted
    in the feedback must be that answer."""
    Q, out = quantities(q, row, spec), []
    if spec['topic'] == 'ch2_best_misleading':        # letter answers: graded in best_version
        return out
    for lab, u, _ in q.parts():
        if u.get('answerType') != 'freeResponse':
            continue
        fam = family_of_text(rendered(q, u.get('questionTemplate') or u.get('questionStatement'), row), '')
        for i, a in enumerate(u.get('answers') or []):
            if (a.get('credit') or 0) >= 100:
                continue
            v = q.value(boxes(a)[0], row)
            fb = plain(fill(q, a.get('explainError') or '', row)).replace('’', "'")
            da, tol = settings(u, a)
            hit = [k for k, it in Q.items() if it['family'] == fam and it['kind'] == 'wrong' and v is not None and
                   accepts(it['value'], v, da, tol)]
            if not hit:
                out.append(err('wrong-answer-unexplained', lab, 'stored wrong answer %d matches no known mistake for this screen.'
                               % (i + 1), v))
                continue
            want = None
            for pat, name in FEEDBACK.get(spec['topic'], []):
                m = re.search(pat, fb, re.I)
                if m:
                    want = (name % re.escape(m.group(1).lower())) if '%s' in name else name
                    break
            if want is None:
                out.append(err('feedback-unread', lab, 'the calculator cannot tell which mistake the feedback of wrong answer %d '
                               'names.' % (i + 1), fb[:90]))
            elif not any(re.fullmatch(want, h) for h in hit):
                out.append(err('feedback-mismatch', lab, 'wrong answer %d is %s, but its feedback names another mistake.'
                               % (i + 1, Q[hit[0]]['label']), '%s: %s' % (v, fb[:90])))
            # a value quoted in the feedback must be this answer's; the C10 "Remember that X, not Y." texts of the
            # 2026-12-05 walk may quote none (the formula's 100 is not a quoted value)
            quoted = [x for x in nums(fb) if x != 100]
            if spec['topic'] in ('ch2_pie', 'ch2_dashboard', 'ch2_infographic') and quoted and v not in quoted:
                out.append(err('feedback-mismatch', lab, 'the feedback of wrong answer %d does not show that answer\'s value.'
                               % (i + 1), '%s: %s' % (v, fb[:90])))
    return out


# --- rules from definitions and judgement (CONCEPT) ------------------------------------------------

SCALES = [['a', 'b', 'c', 'd or f'], ['very satisfied', 'satisfied', 'neutral', 'dissatisfied', 'very dissatisfied'],
          ['small', 'medium', 'large', 'x-large'],
          ['less than high school', 'high school', 'some college', 'associate', "bachelor's", 'graduate'],
          ['mild', 'medium', 'hot', 'extra hot'], ['white', 'yellow', 'green', 'blue', 'black'],
          ['baby boomer', 'generation x', 'millennial', 'generation z'],
          ['one star', 'two stars', 'three stars', 'four stars', 'five stars']]
NOMINAL = [{'o', 'a', 'b', 'ab'}, {'chrome', 'safari', 'edge', 'firefox', 'other'}, {'dog', 'cat', 'fish', 'bird', 'reptile'},
           {'pepperoni', 'margherita', 'supreme', 'veggie'},
           {'study space', 'borrow materials', 'use a computer', 'attend an event'},
           {'car', 'bus', 'bicycle', 'walking', 'rideshare'}, {'flat tire', 'dead battery', 'lockout', 'out of fuel', 'overheating'},
           {'email', 'text message', 'phone call', 'live chat'},
           {'football', 'soccer', 'basketball', 'track and field', 'volleyball', 'tennis'},
           {'norway', 'spain', 'united kingdom', 'japan', 'switzerland'}, {'billing', 'technical support', 'sales', 'returns'},
           {'north campus', 'south campus', 'east campus', 'west campus'}]


def ordered(cats):
    """True: a set order (ordinal); False: none (nominal); None: the calculator does not know these categories."""
    c = [x.replace('’', "'").strip().lower() for x in cats]
    if set(c) in NOMINAL:
        return False
    if any(set(c) <= set(s) and [x for x in s if x in c] in (c, c[::-1]) for s in SCALES):
        return True
    return None


def display_of(statement):
    s = statement.lower()
    hits = [name for name, ok in (
        ('side-by-side bar graph', 'different groups' in s and 'separate bars' in s),
        ('stacked bar graph', 'different groups' in s and 'one bar per category' in s),
        ('pareto chart', 'descending order' in s), ('pie chart', 'in relation to the whole' in s),
        ('bar graph', 'order the categories according to their needs' in s)) if ok]
    return hits[0] if len(hits) == 1 else None


METRIC_FOR = {  # 2.4.TB21 Part 3: the need the stem states -> the metric that reports it
    'typical customer is spending more or less per purchase': 'average order value', 'how busy checkout': 'order count',
    'turns visits into sales': 'conversion rate', 'how loyal the store': 'repeat-buyer rate',
    'one book or several at a time': 'items per order', 'give up before paying': 'abandoned-cart rate',
    'which book customers wanted most': 'top-selling title', 'hours of the day are busiest': 'hourly sales trend',
    'send their purchases back': 'refund rate', 'how happy buyers are': 'average star rating',
    # needs reworded in the 2026-12-05 walk
    'times of day bring in the most money': 'hourly sales trend', 'completed sale is later reversed': 'refund rate',
    'how satisfied customers are': 'average star rating'}
GOAL = {  # 2.4.TB27: the decision -> (metrics that track it or warn about it, metrics that do not); CONCEPT
         # (portal logins, evening waitlist, out of stock: choices of the 2026-12-05 walk)
    'free shipping on larger orders': ('shipping cost|average order|cart abandonment', 'reviews left|support tickets|average rating'),
    'extra afternoon appointment slot': ('appointments|no-shows|average wait', 'claims denied|claims filed|satisfaction|portal logins'),
    'second evening class': ('classes held|evening waitlist|class fill|peak hour', 'cafe sales|renewals due|average visit'),
    'how many pastries to order': ('pastries sold|waste items|transactions', 'refunds|rating|staff on shift'),
    'buy a second truck': ('crews out|miles driven|jobs done', 'rating|callbacks|invoices sent'),
    'saturday branch hours': ('branch visits|appointments|lobby wait', 'fraud alerts|loans approved|cards issued'),
    'second pharmacist': ('scripts filled|waiting|average wait', 'returns|rating|front-shop sales|out of stock'),
    'expand the rental program': ('rentals out|returns due|repairs open', 'new members|average ticket|low stock')}


# --- per-version checks ---------------------------------------------------------------------------

def check_version(q, row, spec):
    out = stored_wrong_findings(q, row, spec) + ends_with_key(q, row)
    f = VERSION.get(spec['topic'])
    return out + (f(q, row, spec) if f else [])


def missing(where, text, want):
    """A finding when a number the Solution needs is not in it."""
    got = nums(text)
    bad = [str(v) for v in want if D(v) not in got]
    return [err('solution-line', where, 'a value the Solution needs is missing or wrong.', ', '.join(bad))] if bad else []


def quakes_version(q, row, spec):
    c = quake_classes(q, row)
    f = [x[2] for x in c]
    out = missing('Part 1 solution', sol(q, row, 0), [sum(f), f[0], round_half_up(D(f[0]) / sum(f) * 100, 1)])
    out += missing('Part 2 solution', sol(q, row, 1), [round_half_up(D(f[0]) / sum(f) * 100, 1), f[-1]])
    if not all(a > b for a, b in zip(f, f[1:])):
        out.append(err('solution-line', 'Part 2 solution', 'the counts do not fall steadily.', f))
    w = {b[0] - a[0] for a, b in zip(c, c[1:])}
    u = Decimal(1).scaleb(c[0][0].as_tuple().exponent)          # one unit of the limits' precision (0.1 since the 2026-12-05 walk)
    if len(w) != 1 or any(a[1] + u != b[0] for a, b in zip(c, c[1:])):
        out.append(err('classes', 'table', 'the classes are unequal, overlap or leave a gap.', w))
    return out


def obesity_version(q, row, spec):
    x = ob_values(q, row)
    w, c = ob_classes(x)
    out = []
    shown = [(a[0], a[1], int(a[2])) for a in (nums(' '.join(v for _, v in r)) for r in
             table_rows(fill(q, q.steps[2].get('questionTemplate'), row)))]
    if shown != c or sum(k[2] for k in c) != len(x):
        out.append(err('table-vs-data', 'Part 3', 'the completed distribution is not the one the data give.',
                       [tuple(map(str, k)) for k in shown if k not in c]))
    out += missing('Part 1 solution', sol(q, row, 0), [max(x), min(x), max(x) - min(x), w])
    first = sorted(v for v in x if v <= c[0][1])
    out += missing('Part 2 solution', sol(q, row, 1), first + [min(v for v in x if v > c[0][1]), c[0][1], c[1][0], c[0][2]])
    f = [k[2] for k in c]
    if not (max(f) in f[2:4] and f[0] < f[1] < f[2] and f[-1] < f[-2] < f[-3]):
        out.append(err('solution-line', 'Part 3 solution', 'the counts do not gather in the middle and thin out at both ends.', f))
    return out + missing('Part 3 solution', sol(q, row, 2), [max(x), min(x)])


def rel_version(q, row, spec):
    cl, a, b = two_col(q, row, spec)
    out = []
    heads = ' '.join(header_cells(cell(q, row, spec, 'table'))).lower()
    for k in ('c', 'd'):
        nm = re.sub(r'^the ', '', ctext(q, row, spec, k)).lower()
        if nm not in heads:
            out.append(err('name-vs-table', 'stem', 'a group named in the stem is not a column of the table.', nm))
    if sum(b) < 2 * sum(a):
        out.append(err('solution-line', 'Part 1 solution', 'the second group does not cover far more than the first.', (sum(a), sum(b))))
    n = [nums(x) for x in cl]
    if len({y[0] - x[0] for x, y in zip(n, n[1:])}) != 1 or any(y[0] != x[1] + 1 for x, y in zip(n, n[1:])):
        out.append(err('classes', 'table', 'the classes are unequal, overlap or leave a gap.', cl))
    return out


def mid_rows(q, row, spec):
    return [(D(r[0][1]), D(r[1][1])) for r in table_rows(fill(q, cell(q, row, spec, 'table'), row))]


def midpoint_version(q, row, spec):
    R = mid_rows(q, row, spec)
    g = lambda k: D(ctext(q, row, spec, k))
    n = sum(f for _, f in R)
    m = sum(x * f for x, f in R) / n
    out = []
    if n != g('n'):
        out.append(err('n-cell', 'stem', 'the count shown is not the table\'s total.', '%s vs %s' % (g('n'), n)))
    if (g('lo'), g('hi')) != (R[0][0], R[-1][0]):
        out.append(err('limits', 'stem', 'the class limits are not the first and last values of the table.', g('lo')))
    if 'mean' in spec and round_half_up(m, 2) != g('mean'):     # the mean column left the file in the 2026-12-05 walk
        out.append(err('solution-line', 'Part 1 solution', 'the mean shown is not the mean of the table.', '%s vs %s' % (g('mean'), m)))
    if m >= g('mid'):
        out.append(err('solution-line', 'Part 1 solution', 'the midpoint does not overstate the mean of the table.', round_half_up(m, 2)))
    return out


def rd1_version(q, row, spec):
    tot = sum(v for _, v in pairs_of(q, row, spec))
    out = []
    if not (Decimal('99.5') <= tot <= Decimal('100.5')):
        out.append(err('not-a-whole', 'table', 'the shares do not add to about 100, so a pie chart would not fit.', tot))
    if ctext(q, row, spec, 'year') not in ctext(q, row, spec, 'table'):
        out.append(err('year', 'table', 'the table is not titled with the year in the stem.'))
    return out


def delay_version(q, row, spec):
    out = []
    P = sorted(pairs_of(q, row, spec), key=lambda p: -p[1])
    short = {'national aviation system': 'nas', 'aircraft arriving late': 'late aircraft'}
    h = str(cell(q, row, spec, 'fig'))
    B = bars(svgs(h)[0])
    if [(b['cat'], b['value']) for b in B] != [(short.get(n.lower(), n.lower()), int(v)) for n, v in P]:
        out.append(err('figure-vs-table', 'figure', 'the Pareto chart is not the table in descending order.', [(b['cat'], b['value']) for b in B]))
    if not proportional([(b['h'], b['value']) for b in B]):
        out.append(err('figure-scale', 'figure', 'the bars are not drawn to one scale from zero.'))
    if 'left to right: %s.' % '; '.join('%s, %s' % (n.lower(), v) for n, v in P) not in desc(h):
        out.append(err('figure-vs-description', 'figure', 'the description is not the chart.', desc(h)[-150:]))
    if pairs_of(q, row, spec) == P:
        out.append(err('solution-line', 'Part 1 solution', 'the published order is already the order of size.'))
    if P[0][0] != 'National Aviation System':
        out.append(err('solution-line', 'Part 1 and 2 solution', 'the largest cause is not National Aviation System.', P[0][0]))
    if len({v for _, v in P}) < len(P):
        out.append(err('tie', 'table', 'two counts are equal.'))
    val, s = dict(P), ctext(q, row, spec, 'sol').lower()
    for k in ('Air carrier', 'Aircraft arriving late'):
        m = re.search(k.lower() + r' (?:accounts for|for) (\d+)', s)
        if not m or int(m.group(1)) != val[k]:
            out.append(err('solution-line', 'Part 2 solution', 'the Solution\'s count is not the table\'s.', k))
    return out


def valid_version(q, row, spec):
    out = []
    P = pairs_of(q, row, spec)
    s, names = ctext(q, row, spec, 'sol'), [n for n, _ in P]
    by = [n for n, _ in sorted(P, key=lambda p: -p[1])]
    o = ordered(names)
    if len({v for _, v in P}) < len(P):
        out.append(err('tie', 'table', 'two categories have the same value, so the Pareto order is not unique.'))
    if o is not None and ('ordinal data' in s or 'nominal data, which' in s) and ('represent ordinal' in s) != o:
        out.append(err('solution-line', 'Part 1 solution', 'the Solution names the other level of measurement.'))
    m = re.search(r'bars would (?:run|be) (.+?), (?:which|and no(?:thing| information))', s)
    if m:
        if m.group(1) != ', '.join(by):
            out.append(err('solution-line', 'Part 1 solution', 'the order of the bars is not by frequency.', m.group(1)))
        if o and by in (names, names[::-1]):
            out.append(err('solution-line', 'Part 1 solution', 'by frequency the bars keep the natural order.', by))
    elif 'col' not in spec:
        out.append(err('cannot-read-data', 'Part 1 solution', 'the order of the bars was not found.'))
    if 'col' in spec:
        head = header_cells(cell(q, row, spec, 'table'))[-2:]
        for k, i in (('cat', 0), ('col', 1)):
            if ctext(q, row, spec, k) != head[i]:
                out.append(err('solution-heading', 'Part 1 hint', 'the column named in the text is not the table\'s heading.',
                               '%s vs %s' % (ctext(q, row, spec, k), head[i])))
        m = re.search(r'such as ([\d.]+) ?(?:%|minutes)? for (.+?), not', s)
        if m and (m.group(2), D(m.group(1))) not in P:
            out.append(err('solution-line', 'Part 1 solution', 'the example value is not the table\'s.', m.group(0)))
    return out


def order_version(q, row, spec):
    out = []
    P = pairs_of(q, row, spec)
    val, names = dict(P), [n for n, _ in P]
    vals = sorted(val.values(), reverse=True)
    st = ctext(q, row, spec, 'sol') if spec.get('sol') else ''
    if 'gives' not in st:                     # since the 2026-12-05 walk the Solution itself holds the ordered counts
        st = sol(q, row, 0)
    m = re.search(r'gives (.+?),? so', st)
    if not m or nums(m.group(1)) != vals:
        out.append(err('solution-line', 'Part 1 solution', 'the ordered counts are not the table\'s.', m.group(1) if m else ''))
    if len(set(vals)) < len(vals):
        out.append(err('tie', 'table', 'two counts are equal, so the order is not unique.'))
    for a in q.steps[0]['answers']:
        if (a.get('credit') or 0) >= 100:
            continue
        L = plain(fill(q, a.get('text') or '', row)).rstrip('.').split(', ')
        f = plain(fill(q, a.get('explainError') or '', row))
        ok = False
        key = sorted(names, key=val.get, reverse=True)
        off = [i for i in range(len(key)) if i < len(L) and L[i] != key[i]]
        if re.search('not in the order the table (?:happens to list|lists) them', f):
            ok = L == names and L != key
        elif 'down to the smallest, not upward' in f:
            ok = L == key[::-1]
        elif 'at least as tall as the bar after it' in f:              # 2026-12-05 walk wording: one neighbouring pair swapped
            ok = sorted(L) == sorted(key) and len(off) == 2 and off[1] == off[0] + 1
        elif 'two neighboring bars do not follow' in f:
            ok = sorted(L) == sorted(key) and len(off) == 2 and off[1] == off[0] + 1 and len(key) == {'three': 3, 'four': 4}.get((re.search(r'of the (\w+) bars', f) or [0, ''])[1])
        if not ok:
            out.append(err('feedback-mismatch', 'Part 1', 'the feedback does not describe this choice\'s order.', f[:120]))
    return out


def courses_version(q, row, spec):
    out = []
    side, st, P, tot = course_figs(q)
    if not proportional([(b['h'], b['value']) for b in side]):
        out.append(err('figure-scale', 'figure 1', 'the side-by-side bars are not to one scale.'))
    if not proportional([(b['h'], P[b['cat']][b['group']]) for b in st]) or any(sum(P[c].values()) != tot.get(c) for c in P):
        out.append(err('figure-scale', 'figure 2', 'the stacked bars or totals do not match the side-by-side figure.', tot))
    d = desc(q.d['questionHeader']).lower()
    for c, p in P.items():
        if '%s, %d freshmen and %d sophomores' % (c, p['freshmen'], p['sophomores']) not in d or '%s, %d' % (c, tot[c]) not in d.split('stacked bar graph')[-1]:
            out.append(err('figure-vs-description', 'figure', 'the description is not the figures.', c))
    kind, course, g = course_ask(q, row, spec)
    if course not in P:
        return out + [err('cannot-read-data', 'stem', 'the question was not understood.', ctext(q, row, spec, 'q'))]
    n = ctext(q, row, spec, 'n').lower()
    ask = {'total': 'the total enrollment in', 'diff': 'how many more %s than %s' % tuple(g) if kind == 'diff' else '', 'part': 'the number of %s in' % (g,)}[kind]
    if course not in n or ask not in n:
        out.append(err('header-vs-question', 'Part 1', 'the "asked to determine" line names another quantity.', n))
    if kind == 'diff' and P[course][g[0]] <= P[course][g[1]]:
        out.append(err('stem', 'stem', 'the group named as larger is not larger.'))
    v = P[course]
    allowed = {'total': {sum(v.values())}, 'part': {v[g]} if kind == 'part' else set(), 'diff': set(v.values()) | {abs(v['freshmen'] - v['sophomores'])}}[kind]
    if set(nums(ctext(q, row, spec, 'sol'))) != {D(x) for x in allowed}:
        out.append(err('solution-line', 'Part 1 solution', 'the numbers of the Solution are not the figure\'s.', ctext(q, row, spec, 'sol')[-120:]))
    return out


def pets_version(q, row, spec):
    out = []
    h = str(cell(q, row, spec, 'fig'))
    s = svgs(h)[0]
    B, d = bars(s), desc(h).lower()
    full = {'cats': (47, 59), 'dogs': (56, 37), 'reptiles': (13, 6), 'birds': (28, 30)}   # printed on versions 1-4
    who = lambda b: full[b['cat']][0 if 'warren' in b['group'] else 1]
    side = all(b['value'] is not None for b in B)
    if not proportional([(b['h'], who(b)) for b in B]) or any(b['value'] not in (None, who(b)) for b in B if side):
        out.append(err('figure-scale', 'figure', 'the bars are not to one scale, or not the practice\'s counts.'))
    for c, (w, k) in full.items():
        tot = [b['value'] for b in B if b['cat'] == c and b['value'] is not None]
        if not side and tot != [w + k]:
            out.append(err('figure-vs-table', 'figure', 'a printed total is not the two parts added.', c))
        if ('%s, %d seen by dr. warren and %d seen by dr. campbell' % (c, w, k) if side else '%s, %d' % (c, w + k)) not in d:
            out.append(err('figure-vs-description', 'figure', 'the description is not the figure.', c))
    if [t for x, y, t in stexts(s) if is_num(t) and 0 < x < min(b['x'] for b in B)]:
        out.append(err('solution-line', 'figure', 'the graph has a scale, but the Solution says it has none.'))
    if ('The side-by-side bar graph prints' in sol(q, row)) != side:
        out.append(err('solution-line', 'Part 1 solution', 'the Solution describes the other kind of graph.'))
    for a in q.steps[0]['answers']:
        f = plain(fill(q, a.get('explainError') or '', row)).lower()
        c = plain(fill(q, a.get('text') or '', row)).lower()
        if (a.get('credit') or 0) >= 100:
            continue
        kind = 'prints' if c.startswith('how many') else 'draws'
        if ('side-by-side graph' in f) != side or kind not in f:
            out.append(err('feedback-mismatch', 'Part 1', 'the feedback describes another graph or question.', f[:90]))
    return out


def pie_version(q, row, spec):
    P, n, W, letter, (c, f) = pie_ask(q, row, spec)
    out = []
    if c is None or any(abs(a - b) > 0.003 for a, b in zip(sorted(float(v / n) for _, v in P), sorted(W.values()))):
        return [err('figure-vs-table', 'figure', 'the wedges are not the table\'s shares, or the wedge named is no single category.', W)]
    srt = sorted(W.values())
    if min(b - a for a, b in zip(srt, srt[1:])) < 0.02:
        out.append(err('figure-close', 'figure', 'two wedges are too close in size to tell apart.', [round(x, 3) for x in srt]))
    d = desc(cell(q, row, spec, 'fig'))
    rank = [l for l, _ in sorted(W.items(), key=lambda p: -p[1])]
    if re.findall(r'\b([A-Z]), the (?:largest|second largest|third largest|smallest) wedge', d) != rank or \
            'clockwise from the top: ' + ', '.join(l for l, _ in wedges(svgs(cell(q, row, spec, 'fig'))[0])) not in d:
        out.append(err('figure-vs-description', 'figure', 'the description is not the figure.', d))
    word = ['largest', 'second-largest', 'third-largest', 'smallest'][rank.index(letter)]
    s1 = sol(q, row, 0)
    if 'is the %s wedge' % word not in s1 or 'matches the %s frequency' % word not in s1:
        out.append(err('solution-line', 'Part 1 solution', 'the size word is not the wedge\'s rank.', word))
    pc = round_half_up(f / n * 100, 1)
    out += missing('Part 1 solution', s1, [f, n]) + missing('Part 2 solution', sol(q, row, 1), [f, n, pc])
    if ctext(q, row, spec, 'sign') != ('=' if f / n * 100 == pc else '≈'):
        out.append(err('sign', 'Part 2 solution', 'the = / ≈ sign is wrong for this version.', '%s/%s' % (f, n)))
    return out


SCENARIO = {'patients': ('Patient Satisfaction (%)', 'Hospital'), 'employees': ('Employee Attendance (%)', 'Attendance'),
            'flights': ('On-time Arrival Rate (%)', 'Airline'), 'orders': ('On-time Service Rate (%)', 'Restaurant'),
            'customers': ('Customer Retention (%)', 'Retention')}


def conclude_version(q, row, spec):
    out = []
    g = qgraph(str(cell(q, row, spec, 'graph')))
    v = g['v']
    mi = [MONTHS.index(m) if m in MONTHS else -9 for m in g['x']]
    if len(v) != len(mi) or any(b != a + 1 for a, b in zip(mi, mi[1:])):
        out.append(err('figure', 'graph', 'the months are not in order or do not match the bars.', g['x']))
    if (g['min'], g['max']) != (0, 100):
        out.append(err('figure', 'graph', 'the percent axis is not 0 to 100.'))
    key = ' '.join(c for c, k in _choices(q, row, q.steps[0]) if c.startswith('The number')).lower()
    if not any(n in key and g['axis'] == ax and w in g['title'] for n, (ax, w) in SCENARIO.items()):
        out.append(err('figure-vs-choices', 'graph', 'the graph is about another scenario than the choices.', g['title']))
    low = max(v) < 25
    s = sol(q, row)
    if not (('remain very low throughout' in s) if low else (min(v) > 70 and 'remain high throughout' in s)):
        out.append(err('solution-line', 'Part 1 solution', 'the Solution\'s low / high is not the graph\'s.'))
    for a in q.steps[0]['answers']:
        if (a.get('credit') or 0) >= 100:
            continue
        c, f = plain(fill(q, a.get('text') or '', row)), plain(fill(q, a.get('explainError') or '', row))
        # old wording | the C10 wording of the 2026-12-05 walk ("Remember that X, not Y.")
        hl = 'low' if low else 'high'
        need = ('reason why the percentages are %s|not the reasons the percentages are %s' % (hl, hl) if 'because' in c else
                'actually shows percentages|shown as a percentage, not as a count' if c.startswith('The number') else
                'predict what will happen|not what will happen' if ' will ' in c else '\0')
        if not re.search(need, f):
            out.append(err('feedback-mismatch', 'Part 1', 'the feedback does not describe this choice\'s mistake.', c))
        m = re.search(r'(less|more) than (\d+) from (\w+) to (\w+)', c)
        if m and not (all((x < D(m.group(2))) if m.group(1) == 'less' else (x > D(m.group(2))) for x in v) and
                      [m.group(3), m.group(4)] == [g['x'][0], g['x'][-1]]):
            out.append(err('choice-vs-figure', 'Part 1', 'the number or months of this choice are not the graph\'s.', c))
        m = re.search(r'notable bump in (\w+)', c)
        st = [b - x for x, b in zip(v, v[1:])]
        if m and m.group(1) != g['x'][-1]:
            out.append(err('choice-vs-figure', 'Part 1', 'the month of the bump is not the graph\'s last month.', c))
        elif m and st[-1] <= 0:
            out.append(err('choice-vs-figure', 'Part 1', 'the last month shows no rise.', c))
        elif m and st[-1] < max(st):
            out.append(('NOTE', 'bump-not-largest', 'Part 1', 'the "notable bump" in the last month is smaller than an earlier '
                        'rise.', 'rises %s' % [str(x) for x in st]))
    return out


def picto_version(q, row, spec):
    p = picto(q, row, spec)
    if not p:
        return [err('figure', 'pictograph', 'the two symbols, amounts or years could not be read.')]
    a, b, y1, y2, area = p
    out = []
    g = lambda k: ctext(q, row, spec, k)
    if (D(g('old')), D(g('new')), g('y1'), g('y2')) != (a, b, y1, y2):
        out.append(err('figure-vs-cells', 'pictograph', 'the figure\'s amounts or years are not those of the text.', p))
    d = desc(cell(q, row, spec, 'fig'))
    for piece in ('smaller symbol above the year %s represents $%s million' % (y1, a),
                  'larger symbol above the year %s represents $%s million' % (y2, b)):
        if piece not in d:
            out.append(err('figure-vs-description', 'pictograph', 'the description is not the figure.', piece))
    pct = (b - a) / a * 100
    pr = round_half_up(pct, 1)
    if g('sign') != ('=' if pct == pr else '≈') or ('approximately' in g('by')) == (pct == pr):
        out.append(err('sign', 'Part 1 solution', 'the = / ≈ sign or the word "approximately" is wrong for this version.', '%.4f' % pct))
    out += missing('Part 1 solution', sol(q, row, 0), [a, b, b - a, pr])
    out += missing('Part 2 solution', sol(q, row, 1), [round_half_up(area, 1), round_half_up(b / a, 2 if round_half_up(b / a, 1) == 2 else 1)])
    if D(g('area')) != round_half_up(area, 1) or D(g('ratio')) != round_half_up(b / a, 2 if round_half_up(b / a, 1) == 2 else 1):
        out.append(err('solution-line', 'Part 2 solution', 'the area or growth ratio shown is wrong.', '%s %.3f' % (area, b / a)))
    big = pct > 100
    for k, v in (('more', 'more than' if big else 'less than'), ('doub', 'more than doubled' if big else 'did not quite double'),
                 ('size', 'smaller' if area < b / a else 'larger'), ('ver', 'understates' if area < b / a else 'exaggerates')):
        if k in spec and g(k) != v:            # 'more' and 'size' columns left the file in the 2026-12-05 walk
            out.append(err('solution-line', 'Part 2 solution', 'the words of the Solution do not match this version.', '%s, not %s' % (g(k), v)))
    for x in q.steps[1]['answers']:
        f, c = plain(fill(q, x.get('explainError') or '', row)), plain(fill(q, x.get('text') or '', row))
        if (x.get('credit') or 0) < 100 and c.startswith('No.'):
            if 'but the' in c:   # 2.4-B1 (2026-12-05): the wrong "No." states the Part 1 fact and misreads the areas
                if ('more than doubled' in c) != big or 'compared by their areas' not in f:
                    out.append(err('feedback-mismatch', 'Part 2', 'the wrong "No." choice does not state the Part 1 fact, or its feedback is not about the areas.', f[:100]))
            elif ('change claimed for the %s fund does not match the percentage from Part 1' % ('scholarship' if 'scholarship' in c else 'donation') not in f
                  or ('more than doubled' in c) == big):
                out.append(err('feedback-mismatch', 'Part 2', 'the feedback says more / less wrongly.', f[:100]))
    if D(g('ratio')) == 2:
        out.append(('NOTE', 'shown-2.0', 'Part 2 solution', 'the growth shown as 2.0 stands beside "more than doubled" or "did not quite double".',
                    '%.3f' % (b / a)))
    return out


def same_charts(q):
    ref = [s for s, _ in imgs(q.steps[0]['questionTemplate'])]
    return [err('figure', f, 'the charts here are not the charts of the question.') for f in
            ('solution', 'hint', 'explainError', 'questionStatement') if imgs(q.steps[0].get(f)) and [s for s, _ in imgs(q.steps[0][f])] != ref]


def axis_version(q, row, spec):
    out = same_charts(q)
    (c1, a1), (c2, a2) = imgs(q.steps[0]['questionTemplate'])
    A1, A2 = line_pts(c1), line_pts(c2)
    for (l, h, _), alt in ((A1, a1), (A2, a2)):
        w = 'runs from %s%g to %g degrees' % ('negative ' if l < 0 else '', abs(l), h)
        if w not in alt:
            out.append(err('figure-vs-description', 'charts', 'the alt text\'s axis range is not the chart\'s.', w))
    p1, p2 = A1[2], A2[2]
    if len(p1) != len(p2) or any(abs(a[0] - b[0]) > 0.1 or abs(a[1] - b[1]) > 0.05 for a, b in zip(p1, p2)):
        out.append(err('figure', 'charts', 'the two charts do not plot the same values.'))
    s = re.sub(r'\s', '', render_safe(q, q.steps[0]['solution'], row)).replace('−', '-')
    if 'runsfrom%gto%g' % (A1[0], A1[1]) not in s:
        out.append(err('solution-line', 'Part 1 solution', 'the axis range in the Solution is not Chart 1\'s.'))
    k = len(p2) // 4
    if sum(v for _, v in p2[-k:]) / k < sum(v for _, v in p2[:k]) / k + 1:
        out.append(err('solution-line', 'Part 1 solution', 'the data show no upward trend.'))
    return out


def date_version(q, row, spec):
    out = same_charts(q)
    (d1, v1, a1), (d2, v2, a2) = date_figs(q)
    if len(d1) != 12 or sorted(d1) != sorted(d2) or any(len(x) != 5 for x in v1.values()) or v1 != v2:
        out.append(err('figure', 'charts', 'the two charts do not show the same counts.'))
    t1, t2 = ([sum(v[d].values()) for d in ds] for ds, v in ((d1, v1), (d2, v2)))
    if t1 != sorted(t1, reverse=True):
        out.append(err('solution-line', 'Part 1 solution', 'Chart 1 is not sorted by case count.', t1))
    if t2 in (sorted(t2), sorted(t2, reverse=True)):
        out.append(err('solution-line', 'Part 1 solution', 'in date order the counts do run one way.', t2))
    for d, a in ((d1, a1), (d2, a2)):
        if ', '.join('%s %d' % (MONTHS[int(x[:2]) - 1], int(x[3:])) for x in d) not in a:
            out.append(err('figure-vs-description', 'charts', 'the alt text\'s dates are not the chart\'s.', d))
    return out


def info_version(q, row, spec):
    out = []
    B, g = pct_bars(q, row, spec)
    if sum(v[0] for v in B.values()) != 100 or not proportional([(v[1], v[0]) for v in B.values()]) or len({v[2] for v in B.values()}) != 1:
        out.append(err('figure-scale', 'infographic', 'the bars do not add to 100, share one baseline, or keep one scale.'))
    d = desc(cell(q, row, spec, 'fig')).lower()
    if '; '.join('%s, %d percent' % (k, v[0]) for k, v in B.items()) not in d or 'about %s gallons' % g not in d:
        out.append(err('figure-vs-description', 'infographic', 'the description is not the figure.', d[-160:]))
    if D(ctext(q, row, spec, 'gal')) != g:
        out.append(err('figure-vs-stem', 'stem', 'the gallons in the stem are not the figure\'s.', g))
    u = [ctext(q, row, spec, k).lower() for k in ('u1', 'u2', 'u3')]
    if any(x not in B for x in u):
        return out + [err('figure-vs-stem', 'stem', 'a use named in the stem is not a bar.', u)]
    a, b, c = (D(B[x][0]) for x in u)
    for (i, want) in ((0, [a, b, a + b]), (1, [c, g, c / 100, g * c / 100])):
        out += missing('Part %d solution' % (i + 1), sol(q, row, i), want)
    for i, names in ((0, u[:1]), (1, u[:1])):
        f = ' '.join(plain(fill(q, x.get('explainError') or '', row)) for x in q.steps[i]['answers'])
        if any(n not in f for n in names):
            out.append(err('feedback-mismatch', 'Part %d' % (i + 1), 'the feedback names another use.', names))
    return out


def dash_version(q, row, spec):
    out = []
    d = dash(q, row, spec)
    g = lambda k: ctext(q, row, spec, k)
    for k in ('today', 'yest', 'avg', 'last', 'pct'):
        if k in spec and D(g(k)) != d[k]:      # avg and last columns left the file in the 2026-12-05 walk
            out.append(err('figure-vs-cells', 'dashboard', 'a card is not the value the text uses.', '%s %s' % (k, d[k])))
    if g('cat') not in (d['cat'], d['cat'] + 's', d['cat'] + ' books'):
        out.append(err('figure-vs-cells', 'dashboard', 'the category is not the figure\'s.', d['cat']))
    t = desc(cell(q, row, spec, 'fig')).replace(',', '')
    for w in ("Today's sales %s dollars" % d['today'], "Yesterday's sales %s dollars" % d['yest'], 'Weekly average %s dollars' % d['avg'],
              'category %s %s percent' % (d['cat'], d['pct']), 'Same day last week %s dollars' % d['last'],
              'Visitors today %s unique' % d['visitors'], d['note']):
        if w not in t:
            out.append(err('figure-vs-description', 'dashboard', 'the description is not the figure.', w))
    if ('above' in d['note']) != (d['yest'] > d['avg']):
        out.append(err('figure', 'dashboard', 'yesterday\'s note is not true of its values.', d['note']))
    if len(d['cards']) != 6:
        out.append(err('figure', 'dashboard', 'the dashboard does not show six cards.', len(d['cards'])))
    s1, s2 = sol(q, row, 0), sol(q, row, 1)
    sub = re.search(r'\$?(\d+) ?- ?\$?(\d+) ?= ?\$?(\d+)', s1)        # 2026-12-05 Solution: larger - smaller = gap
    if not ('larger total belongs to %s' % ('today' if d['today'] > d['yest'] else 'yesterday') in s1 or
            (sub and (D(sub.group(1)), D(sub.group(2))) == (max(d['today'], d['yest']), min(d['today'], d['yest'])))):
        out.append(err('solution-line', 'Part 1 solution', 'the larger day is wrong.'))
    out += missing('Part 1 solution', s1, [d['today'], d['yest'], d['avg'], abs(d['today'] - d['yest'])])
    v = d['today'] * d['pct'] / 100
    exact = v == round_half_up(v, 0)
    if g('sign') != ('=' if exact else '≈') or ('approximately' in g('concl')) == exact:
        out.append(err('sign', 'Part 2 solution', 'the = / ≈ sign or the word "approximately" is wrong for this version.', v))
    out += missing('Part 2 solution', s2, [d['today'], d['pct'], d['pct'] / 100, round_half_up(v, 0)])
    gap = {'weekly average instead|between today and the weekly average': abs(d['today'] - d['avg']),
           'same day last week': abs(d['today'] - d['last']),
           'smaller (?:sales )?total is the one that is behind': abs(d['today'] - d['yest'])}
    for a in q.steps[0]['answers']:
        c, f = plain(fill(q, a.get('text') or '', row)), plain(fill(q, a.get('explainError') or '', row))
        k = [x for n, x in gap.items() if re.search(n, f)]
        if (a.get('credit') or 0) < 100 and (len(k) != 1 or k[0] not in nums(c)):
            out.append(err('feedback-mismatch', 'Part 1', 'the choice\'s amount is not the gap its feedback names.', c))
    for a in q.steps[2]['answers']:
        c, f = plain(fill(q, a.get('text') or '', row)), plain(fill(q, a.get('explainError') or '', row))
        if (a.get('credit') or 0) < 100 and not (c in f and (('not ' + g('need')) in f or 'not the need asked about' in f)):
            out.append(err('feedback-mismatch', 'Part 3', 'the feedback does not name this choice and the need.', c))
    return out


def crowded_version(q, row, spec):
    out = []
    h = str(cell(q, row, spec, 'fig'))
    v, _ = cards(svgs(h)[0])
    if 'n' in spec and len(v) != int(ctext(q, row, spec, 'n')):   # the count column left the file in the 2026-12-05 walk
        out.append(err('count', 'figure', 'the number of cards is not the number in the stem.', len(v)))
    # the stem's "shows N metrics" and the header's "N metrics" label must both be the number of cards
    said_n = [int(m) for m in re.findall(r'(\d+) metrics', stem(q, row))] + \
             [int(m) for _, _, t in stexts(svgs(h)[0]) for m in re.findall(r'^(\d+) metrics$', t)]
    if any(k != len(v) for k in said_n):
        out.append(err('count', 'figure', 'the number of metrics in the stem or the header is not the number of cards.', (said_n, len(v))))
    for s, _ in _choices(q, row, q.steps[0]):
        if s.lower() not in v:
            out.append(err('choice-not-on-figure', 'Part 1', 'a choice is not a card on the dashboard.', s))
    said = {}
    for x in desc(h).split('The cards read:')[-1].rstrip(' .').split(';'):
        m = re.match(r'\s*(.+?), (.+)$', x)
        if m:
            said[m.group(1).lower()] = m.group(2)
    words = {'pt sessions': 'personal training sessions'}
    for k, val in v.items():
        w = said.get(words.get(k, k))
        if w is None or nums(val)[:1] != nums(w)[:1]:
            out.append(err('figure-vs-description', 'figure', 'a card and its description differ.', '%s: %s / %s' % (k, val, w)))
    return out


def time_version(q, row, spec):
    R = [(r[0][1], D(r[1][1])) for r in table_rows(fill(q, q.steps[0]['questionTemplate'], row))]
    y, v, out = [int(a) for a, _ in R], dict(R), []
    if y != sorted(y) or ['%s' % y[0], '%s' % y[-1]] != list(re.search(r'from (\d{4}) to (\d{4})', stem(q, row)).groups()):
        out.append(err('years', 'table', 'the years are not in order, or the stem names other years.', y))
    if not (v['2020'] < v['2019'] and v['2020'] < v['2023'] and R[-1][1] == max(v.values()) and R[0][1] == min(v.values())):
        out.append(err('solution-line', 'Part 1 solution', 'the upward trend or the 2020 dip is not in the data.'))
    return out


def multi_version(q, row, spec):
    x = td_values(fill(q, q.steps[0]['questionTemplate'], row))
    out = missing('Part 1 solution', sol(q, row), [sum(x), 100])
    if x != sorted(x, reverse=True):
        out.append(err('data', 'table', 'the "most-reported" list is not in order.'))
    return out


def display_version(q, row, spec):
    """A wrong choice's feedback that opens by naming a display must name that choice."""
    out = []
    for a in q.steps[0]['answers']:
        c, f = (plain(fill(q, a.get(k) or '', row)).lower() for k in ('text', 'explainError'))
        m = re.match(r"(?:remember that )?(?:though )?(?:an? )?(?:you're on the right track, but )?(pie chart|bar graph|pareto chart|side-by-side bar graph|"
                     r"stacked bar graph)", f)
        if (a.get('credit') or 0) < 100 and m and m.group(1) != c:
            out.append(err('feedback-mismatch', 'Part 1', 'the feedback describes another display than this choice.', '%s: %s' % (c, f[:80])))
    return out


def benefit_version(q, row, spec):
    """Each wrong choice's feedback names its own display (2.3.CQ1_elite)."""
    out = []
    names = ('histogram', 'stem-and-leaf plot', 'dot plot', 'choropleth map', 'line graph')
    for a in q.steps[0]['answers']:
        if (a.get('credit') or 0) >= 100:
            continue
        c, f = (plain(fill(q, a.get(k) or '', row)).lower() for k in ('text', 'explainError'))
        c = c.strip().rstrip('.')
        f = f.replace('line graphs', 'line graph').replace('dot plots', 'dot plot').replace('stem-and-leaf plots', 'stem-and-leaf plot')
        named = [n for n in names if n in f]
        if c not in named:
            out.append(err('feedback-mismatch', 'Part 1', 'the feedback does not name this choice.', '%s: %s' % (c, f[:90])))
    return out


def cloud_sizes(svg, h=''):
    """{term: type size} of a word cloud, from the font-size of each text. The title the description names
    ('titled "X"', printed in the picture since the 2026-12-05 walk) is not a term."""
    out = {}
    t = re.search(r'titled [“"]([^”"]+)[”"]', desc(h) if h else '')
    for a, b in re.findall(r'<text\b([^>]*)>(.*?)</text>', svg, re.S):
        fs = re.search(r'font-size="([\d.]+)"', a)
        w = _clean(_html.unescape(re.sub(r'<[^>]+>', '', b))).lower()
        if t and w == t.group(1).lower():
            continue
        out[w] = D(fs.group(1)) if fs else None
    return out


def cloud_version(q, row, spec):
    h = str(cell(q, row, spec, 'fig'))
    W = cloud_sizes(svgs(h)[0], h)
    out = []
    top = max(W.values())
    if list(W.values()).count(top) != 1:
        out.append(err('tie', 'figure', 'two terms share the largest type, so the most frequent term is not unique.'))
    want = '; '.join('%s, %s point' % (w, v) for w, v in W.items())
    got = re.sub(r';\s*', '; ', desc(h).lower())
    if want not in got:
        out.append(err('figure-vs-description', 'figure', 'the description is not the word cloud.', got[-150:]))
    return out


def _qml_cd(h, tag):
    return [x.strip() for x in re.findall(r'<%s>\s*<script type="text"><!\[CDATA\[(.*?)\]\]' % tag, h, re.S)]


def qml_graph(h):
    """A QB graph (qml_graph XML) as the student sees it: title, axis captions, axis ends, plotted values."""
    h = str(h)
    return {'title': ''.join(_qml_cd(h, 'chartcaption')),
            'axes': _qml_cd(h, 'axiscaption'),
            'min': [float(x) for x in re.findall(r'<minvalue>([-\d.]+)<', h)],
            'max': [float(x) for x in re.findall(r'<maxvalue>([-\d.]+)<', h)],
            'vals': [float(x) for x in re.findall(r'<value>([-\d.]+)</value>', h)],
            'bar': 'bargraph' in h}


def graph_faults(g, pct=None):
    """The display rules the question's Hint lists: a title, both axes labelled, a bar graph, and a y-axis
    scale that fits the data (0% to 100% for a percent axis, BEG3 2.3 Exercise 7; otherwise from 0 to less
    than twice the largest value). pct: the three graphs show the same data, so a graph with its axis labels
    removed is still a percent graph when another one says so."""
    f = []
    if not g['title']:
        f.append('no title')
    if len([a for a in g['axes'] if a]) < 2:
        f.append('axis label missing')
    if not g['bar']:
        f.append('not a bar graph')
    if g['vals'] and g['max'] and g['min']:
        top, lo, hi = max(g['vals']), min(g['min']), max(g['max'])
        if pct is None:
            pct = any('%' in a or 'percent' in a.lower() for a in g['axes'])
        if lo > 0:
            f.append('y-axis starts at %g' % lo)
        if (pct and hi != 100) or (not pct and hi >= 2 * top):
            f.append('y-axis to %g for a largest value of %g' % (hi, top))
    return f


def best_misleading(q, row, spec):
    """{letter: faults} for the three graphs and (best, most misleading), each None when not unique."""
    L = 'ABC'
    Gr = {l: qml_graph(cell(q, row, {'g': c}, 'g')) for l, c in zip(L, spec['graphs'])}
    pct = any('%' in a or 'percent' in a.lower() for g in Gr.values() for a in g['axes'])
    G = {l: graph_faults(g, pct) for l, g in Gr.items()}
    best = [l for l in L if not G[l]]
    most = max(len(v) for v in G.values())
    worst = [l for l in L if len(G[l]) == most]
    return G, (best[0] if len(best) == 1 else None), (worst[0] if len(worst) == 1 and most else None)


def covers(q, unit, spec):
    """A screen this file grades itself, version by version, in check_version (letters, not numbers)."""
    if spec['topic'] == 'ch2_best_misleading' and unit.get('answerType') == 'freeResponse':
        return 'the best and most misleading graphs, judged from the graphs (check_version)'
    return None


def best_version(q, row, spec):
    G, b, w = best_misleading(q, row, spec)
    out = []
    if b is None:
        out.append(err('no-unique-best', 'figure', 'not exactly one graph follows every rule.', G))
    if w is None:
        out.append(err('no-unique-worst', 'figure', 'no single graph breaks the most rules.', G))
    if b is None or w is None:
        return out
    for lab, unit, _ in q.parts():
        if unit.get('answerType') != 'freeResponse':
            continue
        seen = {}
        for i, a in enumerate(unit.get('answers') or []):
            got = tuple(plain(fill(q, str(v or ''), row)).strip().upper() for v in boxes(a))
            right = got == (b, w)
            cr = a.get('credit') or 0
            if cr >= 100 and not right:
                out.append(err('key-false', lab, 'a 100% answer is not (best, most misleading) read from the graphs.',
                               '%s vs %s%s; faults %s' % (got, b, w, G)))
            if cr < 100 and right:
                out.append(err('right-graded-wrong', lab, 'a 0% answer is the right pair.', '%s answer %d' % (got, i + 1)))
            if got in seen:
                out.append(err('duplicate-answer', lab, 'two stored answers are the same pair.', '%s answers %d and %d' % (got, seen[got], i + 1)))
            seen.setdefault(got, i + 1)
    return out


VERSION = {'ch2_display': display_version, 'ch2_quakes': quakes_version, 'ch2_obesity': obesity_version, 'ch2_rel_vs_raw': rel_version, 'ch2_midpoint': midpoint_version,
           'ch2_display_rd': rd1_version, 'ch2_delay': delay_version, 'ch2_pareto_valid': valid_version, 'ch2_pareto_order': order_version,
           'ch2_courses': courses_version, 'ch2_pets': pets_version, 'ch2_pie': pie_version, 'ch2_conclude': conclude_version,
           'ch2_time_display': time_version, 'ch2_pictograph': picto_version, 'ch2_multi_response': multi_version,
           'ch2_axis_range': axis_version, 'ch2_date_order': date_version, 'ch2_infographic': info_version,
           'ch2_dashboard': dash_version, 'ch2_crowded': crowded_version, 'ch2_display_benefit': benefit_version,
           'ch2_wordcloud': cloud_version, 'ch2_best_misleading': best_version}


# --- multiple choice ------------------------------------------------------------------------------

def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    ch = _choices(q, row, unit)
    part = _part(unit, q)
    J = lambda truth, what: _judge(ch, truth, what)
    unread = lambda msg, ex='': [('ERROR', 'cannot-read-data', msg, str(ex))]

    if t == 'ch2_wordcloud':
        h = str(cell(q, row, spec, 'fig'))
        W = cloud_sizes(svgs(h)[0], h)
        top = max(W.values())
        return J(lambda s: None if s.lower() not in W else W[s.lower()] == top, 'largest type: %s' % top)

    if t == 'ch2_display_benefit':
        st = stem(q, row).lower()
        rules = [('bar graph' in st and 'relative frequenc' in st, 'histogram'),
                 ('retains the original data' in st and 'groups certain data points' in st and 'on its side' in st, 'stem-and-leaf plot'),
                 ('retains the original data' in st and 'does not group' in st and 'number line' in st, 'dot plot'),
                 ('shades of color' in st and 'geographic' in st, 'choropleth map'),
                 ('over time' in st, 'line graph')]
        k = [d for ok, d in rules if ok]
        if len(k) != 1:
            return unread('the statement was not understood.', st[-160:])
        return J(lambda c: c.strip().rstrip('.').lower() == k[0], 'the statement describes a %s' % k[0])

    if t == 'ch2_class_goal':
        g = ctext(q, row, spec, 'goal').lower()
        few = bool(re.search('generational trends|broad differences between life stages', g))
        many = bool(re.search('incremental|finely tuned|from one age group to the next', g))
        if few == many:
            return unread('the goal was not understood.', g)

        def truth(s):
            if re.search(r'does not depend on the goal', s):
                return False                                   # CONCEPT: the goal sets the number of classes
            m = re.search(r'(\d+) (?:or|to) (\d+) age classes', s)
            # broad life stages: 3 or 4 classes (1 or 2 leave nothing to compare, 2.1-B5 2026-12-05); fine detail: 8 or more
            return None if not m else (3 <= int(m.group(1)) and int(m.group(2)) <= 4) if few else (int(m.group(1)) >= 8)
        return J(truth, 'broad life stages need few classes, fine detail needs many')

    if t == 'ch2_quakes':
        f = [c[2] for c in quake_classes(q, row)]
        return J(_rules([('near the low end', D(f[0]) / sum(f) > Decimal('0.5')), ('spread out evenly', max(f) < 1.5 * min(f)),
                         ('strongest .* most common', f[-1] == max(f)),
                         ('middle class of the range holds the most', len(f) % 2 == 1 and f[len(f) // 2] == max(f) and f.count(max(f)) == 1),
                         ('symmetric', all(abs(a - b) <= 0.2 * max(a, b) for a, b in zip(f, f[::-1])))]), 'class counts %s' % f)

    if t == 'ch2_obesity':
        x = ob_values(q, row)
        f, r = [k[2] for k in ob_classes(x)[1]], max(x) / min(x)
        return J(_rules([('vary widely, with the highest country nearly three times', Decimal('2.7') <= r < 3),
                         ('much the same', r < Decimal('1.5')), ('very top', D(f[-1]) / sum(f) > Decimal('0.5')),
                         ('two clearly separated groups', 0 in f)]), 'counts %s, highest / lowest %.2f' % (f, r))

    if t == 'ch2_rel_vs_raw':
        _, a, b = two_col(q, row, spec)
        return J(_rules([(r'^Are .* more common', sum(a) != sum(b)),
                         (r'more .* in the second class than in the fourth', len(a) < 4 or a[1] == a[3]), (r'^How many .* in all', F), (r'^Did .* record more .* in all than', F),
                         (r'^Which class holds the most', a.count(max(a)) > 1)]), 'totals %d and %d' % (sum(a), sum(b)))

    if t == 'ch2_ungrouped':
        def truth(s):
            m = re.search(r'run from ([\d,. {}]+?) to ([\d,. {}]+?)\.?$', s)
            if not m:
                return None
            k = D(m.group(2).replace(' ', '')) - D(m.group(1).replace(' ', '')) + 1
            return True if 1 < k <= 10 else False if k >= 40 else None
        return J(truth, 'an ungrouped distribution needs few distinct values')

    if t == 'ch2_midpoint':
        R = mid_rows(q, row, spec)
        n, mid = sum(f for _, f in R), (R[0][0] + R[-1][0]) / 2
        low = R[0][1] > n / 2 and sum(f for x, f in R if x < mid) >= n * Decimal('0.75') and all(a[1] >= b[1] for a, b in zip(R, R[1:]))
        return J(_rules([('bunch near the low end', low), ('worked out incorrectly', D(ctext(q, row, spec, 'mid')) != mid),
                         ('occurs most often', F), ('half of the values falling on each side', F)]), 'counts %s' % [str(f) for _, f in R])

    if t == 'ch2_display':
        d = display_of(ctext(q, row, spec, 'text'))
        names = {'pie chart', 'bar graph', 'pareto chart', 'side-by-side bar graph', 'stacked bar graph'}
        return J(lambda s: None if d is None or s.lower() not in names else s.lower() == d, 'the statement describes a %s' % d)

    if t == 'ch2_display_rd':
        whole = 'what portion of the total each source supplied' in stem(q, row)
        return J(_rules([('^A pie chart', T if whole else None), ('^A (bar graph|Pareto chart|side-by-side)', F if whole else None)]),
                 'each source as a share of the total')

    if t == 'ch2_delay' and part == 0:
        rank = 'ranked from most to fewest' in rendered(q, unit.get('questionTemplate'), row)
        return J(_rules([('^A Pareto chart', T if rank else None), ('^A (bar graph|pie chart|side-by-side)', F if rank else None)]),
                 'bars in descending order')
    if t == 'ch2_delay':
        val = dict(pairs_of(q, row, spec))
        if 'cannot control the weather, the national aviation system, or airport security' not in rendered(q, unit.get('questionTemplate'), row):
            return unread('the causes out of the team\'s control were not understood.')
        can = {k: v for k, v in val.items() if k.lower() not in ('extreme weather', 'national aviation system', 'security')}
        return J(lambda s: None if s not in val else (s in can and val[s] == max(can.values())),
                 'the larger of %s' % {k: str(v) for k, v in can.items()})

    if t == 'ch2_pareto_valid':
        P = pairs_of(q, row, spec)
        o = ordered([n for n, _ in P])
        head = header_cells(cell(q, row, spec, 'table'))[-1]
        fr = bool(re.match('Number (of|Ordered)', head)) and all(v == v.to_integral_value() for _, v in P)
        if o is None or fr == bool(re.search('Average|Rate', head)):
            return unread('the categories or the kind of value were not understood.', head)
        return J(_rules([('^Yes, because these categories have no natural order', fr and not o),
                         ('^No, because these categories have a natural order', o),
                         ('^No, because these values are not frequencies', not fr), ('^Yes, because any set of qualitative data', F),
                         ('^No, because the frequencies must be converted', F)]),
                 '%s, %s' % ('counts' if fr else 'not counts', 'ordinal' if o else 'nominal'))

    if t == 'ch2_pareto_order':
        P = pairs_of(q, row, spec)
        k = [n for n, _ in sorted(P, key=lambda p: -p[1])]
        return J(lambda s: (lambda L: L == k if sorted(L) == sorted(k) else None)(s.rstrip('.').split(', ')), ', '.join(k))

    if t == 'ch2_courses':
        _, _, P, _ = course_figs(q)
        kind, course, g = course_ask(q, row, spec)
        if course not in P:
            return unread('the question was not understood.')
        v = P[course]
        need = {'total': [sum(v.values())], 'diff': list(v.values()), 'part': [v.get(g)]}[kind]
        # a graph shows what is asked directly when every number needed is printed over that course's own bars
        side = [b['value'] for b in course_figs(q)[0] if b['cat'] == course]
        stk = [b['value'] for b in course_figs(q)[1] if b['cat'] == course]
        return J(_rules([('side-by-side', all(x in side for x in need)), ('stacked', all(x in stk for x in need))]),
                 'needs %s; printed %s and %s' % (need, side, stk))

    if t == 'ch2_pets':
        B = bars(svgs(cell(q, row, spec, 'fig'))[0])
        V, h, H = {}, {}, {}
        for b in B:
            V.setdefault(b['cat'], {})[b['group']] = b['value']
            h[b['cat']] = h.get(b['cat'], 0) + b['h']
            H.setdefault(b['group'], []).append(b['h'])
        side = all(b['value'] is not None for b in B)
        one = lambda v, w: v.count((max if w == 'most' else min)(v)) == 1

        def truth(s):        # True = the graph can NOT answer it without arithmetic
            s = s.lower()
            m = re.match(r'how many (\w+) were seen altogether', s)
            if m:
                return side if m.group(1) in V else None
            m = re.match(r'how many (\w+) did (dr\. \w+) see', s)
            if m:
                return (not side) if m.group(1) in V and m.group(2) in H else None
            m = re.match(r'which animal did (dr\. \w+) see the (most|least)', s)
            if m:
                return not (side and one(H[m.group(1)], m.group(2)))
            m = re.match(r'which animal was seen the (most|least)', s)
            if m:
                return not (not side and one(list(h.values()), m.group(1)))
            m = re.match(r'which veterinarian saw more (\w+)', s)
            return not (side and len(set(V[m.group(1)].values())) == 2) if m else None
        return J(truth, 'each count is printed, no totals' if side else 'totals only are printed')

    if t == 'ch2_pie':
        P, _, _, letter, (c, _) = pie_ask(q, row, spec)
        return J(lambda s: None if c is None or s not in dict(P) else s == c, 'wedge %s is %s' % (letter, c))

    if t == 'ch2_conclude':
        g = qgraph(str(cell(q, row, spec, 'graph')))
        v = g['v']
        neg = 'are unsatisfied|are absent|are late|are served late|are not retained'
        pos = 'are satisfied|are present|arrive on time|are served on time|are retained'

        def truth(s):
            s = s.rstrip('.')
            if 'because' in s or ' will ' in s:
                return False                                   # CONCEPT: past values show no cause and no future
            if s.startswith('The number of'):
                return False if '(%)' in g['axis'] else None   # percentages give no counts
            m = re.search('(?:overwhelming majority of|and most) .*? (%s|%s)$' % (neg, pos), s)   # 'and most': 2026-12-05 key
            if not m:
                return None
            if re.fullmatch(neg, m.group(1)):
                return max(v) < 25 and v[-1] > v[0] and s.startswith('Despite increases in')
            return min(v) > 70 and 'high across the months' in s
        return J(truth, 'bars %s' % [str(x) for x in v])

    if t == 'ch2_time_display':
        timed = 'how these emissions have changed over the period' in stem(q, row)
        return J(_rules([('^A line graph', T if timed else None), ('histogram|stem-and-leaf|dot plot', F if timed else None)]), 'change over time')

    if t == 'ch2_pictograph':
        p = picto(q, row, spec)
        if not p:
            return unread('the pictograph could not be read.')
        a, b, _, y2, area = p
        r = b / a
        return J(_rules([(r'more than doubled, so the graphic for (\d{4}) should be even larger',
                          lambda m: r > 2 and area < r and m.group(1) == y2),
                         (r"did not quite double, but the graphic for (\d{4}) has an area considerably more than double",
                          lambda m: r < 2 and area > Decimal('2.5') and m.group(1) == y2),
                         (r'^Yes\. The area .* proportionally', abs(area - r) / r < Decimal('0.05')),
                         # 2.4-B1 (2026-12-05): both "No." choices state the Part 1 fact and differ on the area
                         (r'^No\. The \w+ fund (more than doubled|did not quite double), but the (\d{4}) graphic has less than double the area',
                          lambda m: (m.group(1) == 'more than doubled') == (r > 2) and area < 2 and area < r and m.group(2) == y2),
                         (r'^No\. The \w+ fund (more than doubled|did not quite double), but the (\d{4}) graphic has far more than double the area',
                          lambda m: (m.group(1) == 'more than doubled') == (r > 2) and area > Decimal('2.5') and area > r and m.group(2) == y2)]),
                 'growth %.2f times, area %.2f times' % (r, area))

    if t == 'ch2_multi_response':
        tot = sum(td_values(fill(q, unit.get('questionTemplate'), row)))
        multi = tot > 101 and 'check every' in stem(q, row)
        return J(_rules([('^A bar graph, because (?:a developer can be counted in more than one|each language is a separate category and the shares do not form one whole)', multi),
                         ('^A pie chart', not multi),
                         ('^A histogram', F), ('^A line graph', F)]), 'the percentages add to %s' % tot)

    if t == 'ch2_axis_range':
        A1, A2 = [line_pts(s) for s, _ in imgs(unit['questionTemplate'])]
        use = lambda A: (max(v for _, v in A[2]) - min(v for _, v in A[2])) / (A[1] - A[0])
        f1, f2 = use(A1), use(A2)
        return J(_rules([('^Chart 2, because its y-axis is matched to the actual range', f2 > 0.5 and f1 < 0.1),
                         ('^Chart 2, because it uses fewer data points', len(A2[2]) < len(A1[2])),
                         ('^Chart 2, because it shows the temperature rising by the same amount every year', F),     # CONCEPT: the yearly changes differ
                         ('^Chart 1, because (its wider|a wider range)', f1 > 0.5)]),
                 'the data fill %.0f%% and %.0f%% of the axes' % (100 * f1, 100 * f2))

    if t == 'ch2_date_order':
        (d1, _, _), (d2, _, _) = date_figs(q)
        return J(_rules([('^Chart 2, because (?:the|its) dates on the x-axis are in (?:chronological|calendar) order', d2 == sorted(d2) and d1 != sorted(d1)),
                         ('^Chart 2, because it shows the daily counts rising steadily', F),                         # CONCEPT: the order is the point, not a trend
                         ('^Chart 2, because it includes fewer days', len(d2) < len(d1)),
                         ('^Chart 1, because (sorting|the bars are easier)', d1 == sorted(d1))]), 'dates %s / %s' % (d1[:3], d2[:3]))

    if t == 'ch2_infographic':
        B, _ = pct_bars(q, row, spec)
        ok = len({v[2] for v in B.values()}) == 1 and proportional([(v[1], v[0]) for v in B.values()])
        return J(_rules([('share one baseline, so their lengths|start at one shared baseline and use one common scale', ok), ('badge beside each label', F), ('filled with a different color', F),
                         ('daily total is printed', F)]), 'lengths on one baseline carry the sizes')

    if t == 'ch2_dashboard' and part == 0:
        d = dash(q, row, spec)

        def truth(s):
            m = re.search(r'Today is (ahead|behind) by \$? ?([\d, {}]+)', s)
            diff = d['today'] - d['yest']
            return None if not m else (m.group(1) == 'ahead') == (diff > 0) and D(m.group(2).replace(' ', '')) == abs(diff)
        return J(truth, 'today %s, yesterday %s' % (d['today'], d['yest']))
    if t == 'ch2_dashboard' and part == 2:
        need = ctext(q, row, spec, 'need').replace('’', "'")
        k = [v for n, v in METRIC_FOR.items() if n in need]
        on = dash(q, row, spec)['cards']
        return J(lambda s: None if len(k) != 1 or s.lower() not in METRIC_FOR.values() else (s.lower() == k[0] and s.lower() not in on),
                 '"%s" is reported by %s' % (need, k))

    if t == 'ch2_static_dynamic':
        m = re.search(r'true of (an infographic|a data dashboard) but not of (an infographic|a data dashboard)', stem(q, row))
        if not m or m.group(1) == m.group(2):
            return unread('the two displays were not understood.', stem(q, row)[-120:])
        dyn = 'dashboard' in m.group(1)
        return J(_rules([('^It is dynamic', dyn), ('^It is static', not dyn), ('main points can be seen quickly', F),
                         ('reading each component individually', F)]), 'an infographic is static, a dashboard dynamic')

    if t == 'ch2_crowded':
        g = ctext(q, row, spec, 'goal').lower()
        k = [v for n, v in GOAL.items() if n in g]

        def truth(s):
            s = s.lower()
            return None if len(k) != 1 else True if re.fullmatch(k[0][0], s) else False if re.fullmatch(k[0][1], s) else None
        return J(truth, 'metrics that track or warn about "%s"' % g)
    return None
