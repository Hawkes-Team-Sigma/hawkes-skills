"""BEG 4e Chapter 3 calculators (3.1 measures of center, 3.2 measures of dispersion, 3.3 measures of
relative position), built for the 2026-11-24 Chapter 3 gate folder (14 questions).

Book method (BEG3 Chapter 3):
  3.1  mean = sum / n; median = the middle of the ORDERED data (mean of the two middle values when n is
       even); a frequency distribution's mean is the weighted mean of the class midpoints,
       midpoint = (lower limit + upper limit) / 2 (the book's 3.1.26 answer, 16.895, uses 14.995 for
       14.5 - 15.49). Mean > median: skewed to the right, and the median is the better centre.
  3.2  population sigma = sqrt(sum (x - mu)^2 / N), sample s = sqrt(sum (x - x-bar)^2 / (n - 1));
       CV = sd / mean * 100%. Every technology gives the same values (only more digits).
  3.3  z = (x - mu) / sigma. Location of the Pth percentile l = n P / 100 in the ORDERED data: a decimal
       l moves up to the next whole number; a whole l averages the values in positions l and l + 1.
       Percentile of a value: P = (number of values <= x) / n * 100, rounded to a whole number (the
       highest position of a repeated value). Technology routes accepted where the question says so:
       Excel PERCENTILE.INC / R type 7 and PERCENTILE.EXC / Minitab type 6. The percentile OF a value is a
       counting method (hawkes-qb-tech-answers: no function answer accepted).

Every value is worked out from the version's own data (the table the student sees, parsed from the
cell or field that holds it, or the input cells), never from the key or distractor columns. Every
stored 0% free-response answer must be one of the listed real mistakes (check_version), each
multiple-choice choice is judged true or false from its words and the version's data.

Free response
  ch3_mean_median   {"table": "B", "n": "G"}                 3.1.RD1 Part 1 (mean, median)
                    wrong: the two swapped, the sum for the mean, the midrange for the median
  ch3_pop_cv        {}                                       3.2.CQ1 Part 1 and its 3 SBS steps: population
                    mean, sigma, CV of the two sets in the header table. Wrong: the ratio not times 100, the
                    variance for sigma (and its CV), the rows swapped, mean / sd * 100, the sample sd
  ch3_two_sample_sd {"a": "A", "b": "B", "pick": "AA"}       3.2.RD1 (s of each city's table; Part 2 the city
                    with the smaller s). Wrong: population sd, swapped, the variance
  ch3_z_report      {"x": "B", "mu": 250, "sd": 50, "pct": "C"}  3.3.RD2 Part 1 z; Part 2 z vs the reported rank
  ch3_pctl          {"table": "K", "P": "C", "x": "G"}       3.3.TB5,7,9 Part 1 the Pth percentile (book, INC,
                    EXC accepted), Part 2 the percentile of x. Wrong: the formula on the unsorted table,
                    the values below x only, the count itself, the percent above
  ch3_rank_of_value {"table": "D", "x": "A", "state": "G"}  3.3.TB8 percentile of a state's value (pairs table)
Multiple choice
  ch3_grouped_flood {"lo": [...], "hi": [...], "f": [...], "flood": "B", "shown": "R"}   3.1.TB26
  ch3_sd_meaning    {"mean": "C", "sd": "D"}                 3.2.CQ2
  ch3_sd_compare    {"a": "A", "ma": "B", "sa": "C", "b": "D", "mb": "E", "sb": "F"}   3.2.CQ4
  ch3_box_match     {"graph": "H", "scenario": "A"}          3.3.CQ1 (Part 1 letters A/B graded in check_version)
  ch3_box_compact   {"graph": "A"}                           3.3.CQ3 (vertical box plots, whiskers 10th/90th)
  ch3_rank_or_z     {"situation": "A"}                       3.3.CQ4
  ch3_pct_sign      {}                                       3.3.TB40
  ch3_pctl_state    {"table": "F", "P": "A", "loc": "B", "pos": "C", "value": "H"}   3.3.TB6
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP, ROUND_CEILING, ROUND_FLOOR

from qrender import settings, accepts, boxes, key_places, round_half_up
from .gate_common import D, cell, render_safe
from .beg4_poisson_normal import _judge, _part
from .beg4_ch7 import _q, _choices, _rules, _clean

TOPIC_NAMES = ('ch3_mean_median', 'ch3_pop_cv', 'ch3_two_sample_sd', 'ch3_z_report', 'ch3_pctl', 'ch3_rank_of_value',
               'ch3_grouped_flood', 'ch3_sd_meaning', 'ch3_sd_compare', 'ch3_box_match', 'ch3_box_compact',
               'ch3_rank_or_z', 'ch3_pct_sign', 'ch3_pctl_state')
FAMILY = {'mm': 'mean and median', 'cv6': 'mean, sigma and CV of both sets', 'mean2': 'mean of each set',
          'sd2': 'standard deviation of each set', 'cv2': 'coefficient of variation of each set',
          's2': 'sample standard deviation of each city', 'z': 'z-score', 'pv': 'value at the Pth percentile',
          'pr': 'percentile of a value'}
F = False


# --- inputs ---------------------------------------------------------------------------------

def val(q, row, spec, key):
    v = spec[key]
    if isinstance(v, (int, float)):
        return D(repr(v))
    if isinstance(v, str) and v.startswith('='):
        return D(v[1:])
    return D(re.sub(r'<[^>]+>', '', str(cell(q, row, spec, key))))


def txt(q, row, spec, key):
    s = str(cell(q, row, spec, key) or '')
    s = re.sub(r'<span class="sr-only">[^<]*</span>', '', s)
    return _clean(re.sub(r'<[^>]+>', ' ', s).replace('&nbsp;', ' ')).replace(' ,', ',')


def fill(q, s, row):
    """The HTML of a field with every @Expression and variable filled in (tags kept, so tables can be read)."""
    miss = []
    s = re.sub(r'@Expression\[(\d+)\]', lambda m: ' ' + q.expr_text(int(m.group(1)), row, miss) + ' ', str(s or ''))
    return q._sub_vars(s, row, miss)


def _plain(h):
    h = re.sub(r'<span class="sr-only">[^<]*</span>', '', h)
    return _clean(re.sub(r'<[^>]+>', ' ', h).replace('&nbsp;', ' ').replace('{,}', '').replace('&amp;', '&'))


def _num(s):
    s = s.replace(',', '').replace('{', '').replace('}', '').replace('−', '-').strip()
    try:
        return D(s)
    except Exception:
        return None


def table_rows(h):
    """[[(tag, plain text), ...] per body row] of the first data table in the HTML."""
    m = re.search(r'<table[^>]*>(.*?)</table>', h, re.S)
    if not m:
        return []
    body = re.search(r'<tbody>(.*?)</tbody>', m.group(1), re.S)
    out = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', body.group(1) if body else m.group(1), re.S):
        out.append([(t, _plain(c)) for t, c in re.findall(r'<(t[hd])\b[^>]*>(.*?)</t[hd]>', tr, re.S)])
    return out


def td_values(h):
    """Every numeric data cell (td) in reading order."""
    return [v for r in table_rows(h) for t, c in r if t == 'td' for v in [_num(c)] if v is not None]


def name_value_pairs(h):
    """[(name, value)] from a table of name (th) / value (td) pairs, in reading order."""
    out = []
    for r in table_rows(h):
        name = None
        for t, c in r:
            if t == 'th':
                name = c
            elif name is not None:
                out.append((name, _num(c)))
                name = None
    return out


def columns(h):
    """The numeric td cells of a table, column by column."""
    cols = {}
    for r in table_rows(h):
        for i, (t, c) in enumerate([x for x in r if x[0] == 'td']):
            v = _num(c)
            if v is not None:
                cols.setdefault(i, []).append(v)
    return [cols[k] for k in sorted(cols)]


# --- statistics ------------------------------------------------------------------------------

def mean(x):
    return sum(x) / len(x)


def median(x):
    s = sorted(x)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def ss(x):
    m = mean(x)
    return sum((v - m) ** 2 for v in x)


def pop_sd(x):
    return (ss(x) / len(x)).sqrt()


def samp_sd(x):
    return (ss(x) / (len(x) - 1)).sqrt()


def book_pctl(data, P):
    """BEG3 3.3 locator: l = nP/100; decimal -> next whole position; whole -> mean of positions l, l + 1."""
    s = sorted(data)
    n = len(s)
    l = D(n) * D(P) / 100
    if l == l.to_integral_value():
        i = int(l)
        return (s[i - 1] + s[i]) / 2 if i < n else s[-1]
    return s[int(l.to_integral_value(ROUND_CEILING)) - 1]


def locator_unsorted(data, P):
    """The same locator applied to the values in the order the table lists them (not sorted first)."""
    n = len(data)
    l = D(n) * D(P) / 100
    if l == l.to_integral_value():
        i = int(l)
        return (data[i - 1] + data[i]) / 2 if i < n else data[-1]
    return data[int(l.to_integral_value(ROUND_CEILING)) - 1]


def _interp(s, h):
    """Value at 1-based position h, interpolated (clamped to the ends)."""
    if h <= 1:
        return s[0]
    if h >= len(s):
        return s[-1]
    i = int(h.to_integral_value(ROUND_FLOOR))
    return s[i - 1] + (h - i) * (s[i] - s[i - 1])


def inc_pctl(data, P):
    s = sorted(data)
    return _interp(s, (len(s) - 1) * D(P) / 100 + 1)


def exc_pctl(data, P):
    s = sorted(data)
    return _interp(s, (len(s) + 1) * D(P) / 100)


def pct_of(data, x, strict=False):
    c = sum(1 for v in data if (v < x if strict else v <= x))
    return c, D(c) / len(data) * 100


# --- free response ------------------------------------------------------------------------------

def family_of_text(question, prefix):
    return None


def _data_from(q, row, spec, key):
    return td_values(fill(q, cell(q, row, spec, key), row))


def quantities(q, row, spec):
    t = spec['topic']
    out = []
    if t == 'ch3_mean_median':
        x = _data_from(q, row, spec, 'table')
        mn, md = mean(x), median(x)
        mid = (max(x) + min(x)) / 2
        out += [_q('mm', 'mm', 'right', (mn, md), 'the mean and the median of the ordered data'),
                _q('mm_swap', 'mm', 'wrong', (md, mn), 'the mean and the median swapped'),
                _q('mm_sum', 'mm', 'wrong', (sum(x), md), 'the sum entered as the mean'),
                _q('mm_mid', 'mm', 'wrong', (mn, mid), 'the midrange (max + min) / 2 entered as the median'),
                _q('mm_unsorted', 'mm', 'wrong', (mn, _unsorted_median(x)), 'the middle of the unsorted list as the median')]
    elif t == 'ch3_pop_cv':
        a, b = _cv_sets(q, row)
        ma, mb, sa, sb = mean(a), mean(b), pop_sd(a), pop_sd(b)
        ca, cb = sa / ma * 100, sb / mb * 100
        va, vb = ss(a) / len(a), ss(b) / len(b)
        xa, xb = samp_sd(a), samp_sd(b)
        out += [_q('cv6', 'cv6', 'right', (ma, sa, ca, mb, sb, cb), 'mean, sigma and CV of both sets'),
                _q('cv6_x100', 'cv6', 'wrong', (ma, sa, ca / 100, mb, sb, cb / 100), 'the CV ratio not multiplied by 100'),
                _q('cv6_var', 'cv6', 'wrong', (ma, va, va / ma * 100, mb, vb, vb / mb * 100), 'the variance in place of sigma'),
                _q('cv6_swap', 'cv6', 'wrong', (mb, sb, cb, ma, sa, ca), 'the two data sets swapped'),
                _q('cv6_inv', 'cv6', 'wrong', (ma, sa, ma / sa * 100, mb, sb, mb / sb * 100), 'the mean divided by sigma'),
                _q('cv6_samp', 'cv6', 'wrong', (ma, xa, xa / ma * 100, mb, xb, xb / mb * 100), 'the sample sd (n - 1) for a population'),
                _q('mean2', 'mean2', 'right', (ma, mb), 'the two population means'),
                _q('mean2_swap', 'mean2', 'wrong', (mb, ma), 'the two means swapped'),
                _q('sd2', 'sd2', 'right', (sa, sb), 'the two population standard deviations'),
                _q('sd2_samp', 'sd2', 'wrong', (xa, xb), 'the sample sd (n - 1) for a population'),
                _q('sd2_var', 'sd2', 'wrong', (va, vb), 'the variance in place of sigma'),
                _q('sd2_swap', 'sd2', 'wrong', (sb, sa), 'the two standard deviations swapped'),
                _q('cv2', 'cv2', 'right', (ca, cb), 'the two coefficients of variation'),
                _q('cv2_x100', 'cv2', 'wrong', (ca / 100, cb / 100), 'the CV ratio not multiplied by 100'),
                _q('cv2_inv', 'cv2', 'wrong', (ma / sa * 100, mb / sb * 100), 'the mean divided by sigma'),
                _q('cv2_swap', 'cv2', 'wrong', (cb, ca), 'the two CVs swapped')]
    elif t == 'ch3_two_sample_sd':
        a, b = _data_from(q, row, spec, 'a'), _data_from(q, row, spec, 'b')
        out += [_q('s2', 's2', 'right', (samp_sd(a), samp_sd(b)), 'the sample standard deviation of each city'),
                _q('s2_pop', 's2', 'wrong', (pop_sd(a), pop_sd(b)), 'the population sd (divided by n)'),
                _q('s2_swap', 's2', 'wrong', (samp_sd(b), samp_sd(a)), 'the two cities swapped'),
                _q('s2_var', 's2', 'wrong', (ss(a) / (len(a) - 1), ss(b) / (len(b) - 1)), 'the sample variance (no square root)')]
    elif t == 'ch3_z_report':
        x, mu, sd = val(q, row, spec, 'x'), val(q, row, spec, 'mu'), val(q, row, spec, 'sd')
        z = (x - mu) / sd
        out += [_q('z', 'z', 'right', z, 'z = (x - mu) / sigma'),
                _q('z_raw', 'z', 'wrong', x / sd, 'x / sigma (the mean not subtracted)'),
                _q('z_sign', 'z', 'wrong', -z, 'the sign reversed (mu - x)'),
                _q('z_mu', 'z', 'wrong', (x - mu) / mu, 'the gap divided by the mean, not by sigma'),
                _q('z_var', 'z', 'wrong', (x - mu) / sd ** 2, 'the gap divided by the variance'),
                _q('z_order', 'z', 'wrong', x - mu / sd, 'x - mu / sigma (order of operations)')]
    elif t == 'ch3_pctl':
        x = _data_from(q, row, spec, 'table')
        P = val(q, row, spec, 'P')
        out += [_q('pv_book', 'pv', 'right', book_pctl(x, P), 'the book locator l = nP/100 on the ordered data'),
                _q('pv_inc', 'pv', 'right', inc_pctl(x, P), 'PERCENTILE.INC (R type 7)'),
                _q('pv_exc', 'pv', 'right', exc_pctl(x, P), 'PERCENTILE.EXC (Minitab, type 6)'),
                _q('pv_unsorted', 'pv', 'wrong', locator_unsorted(x, P), 'the locator applied to the unsorted table')]
        if 'x' in spec:
            v = val(q, row, spec, 'x')
            c, p = pct_of(x, v)
            cs, ps = pct_of(x, v, True)
            out += _rank_routes(c, p, cs, ps)
    elif t == 'ch3_rank_of_value':
        pairs = name_value_pairs(fill(q, cell(q, row, spec, 'table'), row))
        x = [v for _, v in pairs]
        v = val(q, row, spec, 'x')
        c, p = pct_of(x, v)
        cs, ps = pct_of(x, v, True)
        out += _rank_routes(c, p, cs, ps)
    return dict(out)


def _rank_routes(c, p, cs, ps):
    return [_q('pr', 'pr', 'right', round_half_up(p, 0), 'P = (number of values <= x) / n * 100, rounded'),
            _q('pr_below', 'pr', 'wrong', round_half_up(ps, 0), 'only the values below x counted'),
            _q('pr_count', 'pr', 'wrong', D(c), 'the count of values <= x, not a percent'),
            _q('pr_above', 'pr', 'wrong', 100 - round_half_up(p, 0), 'the percent above x (100 - P)')]


def _unsorted_median(x):
    n = len(x)
    return x[n // 2] if n % 2 else (x[n // 2 - 1] + x[n // 2]) / 2


def _cv_sets(q, row):
    h = fill(q, q.d.get('questionHeader') or '', row)
    cols = columns(h)
    return cols[0], cols[1]


def covers(q, unit, spec):
    if spec['topic'] == 'ch3_box_match' and unit.get('answerType') == 'freeResponse':
        return 'the four letters matched from the box plots (check_version)'
    return None


# --- per-version checks -------------------------------------------------------------------------

def _fr_units(q):
    return [(lab, u) for lab, u, _ in q.parts() if u.get('answerType') == 'freeResponse']


def stored_wrong_findings(q, row, spec):
    """Each 0% answer of a free-response screen must be one of the listed real mistakes of that screen's
    quantity (and not equal to a correct route)."""
    Q = quantities(q, row, spec)
    out = []
    for lab, u in _fr_units(q):
        ans = u.get('answers') or []
        keys = [a for a in ans if (a.get('credit') or 0) >= 100]
        if not keys:
            continue
        kv = [q.value(b, row) for b in boxes(keys[0])]
        if any(v is None for v in kv):
            continue
        p = key_places(kv)
        fams = {it['family'] for it in Q.values() if it['kind'] == 'right' and
                (lambda vv: len(vv) == len(kv) and all(round_half_up(a, p) == b for a, b in zip(vv, kv)))(
                    it['value'] if isinstance(it['value'], tuple) else (it['value'],))}
        if not fams:
            continue
        for i, a in enumerate(ans):
            if (a.get('credit') or 0) >= 100:
                continue
            av = [q.value(b, row) for b in boxes(a)]
            if any(v is None for v in av):
                continue
            da, tol = settings(u, a)
            hit = [it['label'] for it in Q.values() if it['family'] in fams and it['kind'] == 'wrong' and
                   (lambda vv: len(vv) == len(av) and all(accepts(x, y, da, tol) for x, y in zip(vv, av)))(
                       it['value'] if isinstance(it['value'], tuple) else (it['value'],))]
            if not hit:
                out.append(('ERROR', 'wrong-answer-unexplained', lab, 'stored wrong answer %d matches no known mistake '
                            'for this screen.' % (i + 1), ', '.join(map(str, av))))
    return out


def check_version(q, row, spec):
    t = spec['topic']
    out = stored_wrong_findings(q, row, spec)
    if t == 'ch3_mean_median' and 'n' in spec:
        x = _data_from(q, row, spec, 'table')
        if val(q, row, spec, 'n') != len(x):
            out.append(('ERROR', 'n-cell', 'stem', 'the n shown does not match the number of values in the table.',
                        '%s vs %d' % (val(q, row, spec, 'n'), len(x))))
    if t == 'ch3_box_match':
        out += _box_letters(q, row, spec)
    if t == 'ch3_rank_of_value' and 'state' in spec:
        pairs = dict(name_value_pairs(fill(q, cell(q, row, spec, 'table'), row)))
        st, v = txt(q, row, spec, 'state'), val(q, row, spec, 'x')
        if pairs.get(st) != v:
            out.append(('ERROR', 'value-not-in-table', 'stem', 'the value named in the stem is not the table value for that row.',
                        '%s: table %s, stem %s' % (st, pairs.get(st), v)))
    if t == 'ch3_pctl_state':
        out += _state_cells(q, row, spec)
    if t == 'ch3_grouped_flood' and 'shown' in spec:
        mean_c = _grouped(q, row, spec)[1]
        if round_half_up(mean_c, 2) != val(q, row, spec, 'shown'):
            out.append(('ERROR', 'shown-mean', 'solution', 'the mean shown in the solution is not the weighted mean of the midpoints.',
                        '%s vs %s' % (val(q, row, spec, 'shown'), round_half_up(mean_c, 2))))
    return out


# --- box plots ------------------------------------------------------------------------------------

def _attrs(tag):
    return {k: v for k, v in re.findall(r'([\w-]+)="([^"]*)"', tag)}


def _svg_parts(svg):
    g = re.sub(r'<title[^>]*>.*?</title>', '', svg, flags=re.S)
    lines = [_attrs(m) for m in re.findall(r'<line\b[^>]*>', g)]
    rects = [_attrs(m) for m in re.findall(r'<rect\b[^>]*>', g)]
    circles = [_attrs(m) for m in re.findall(r'<circle\b[^>]*>', g)]
    texts = [(_attrs(a), _clean(re.sub(r'<[^>]+>', '', b))) for a, b in re.findall(r'<text\b([^>]*)>(.*?)</text>', g, re.S)]
    f = lambda d, k: float(d.get(k, 0))
    L = [(f(l, 'x1'), f(l, 'y1'), f(l, 'x2'), f(l, 'y2')) for l in lines]
    R = [(f(r, 'x'), f(r, 'y'), f(r, 'width'), f(r, 'height')) for r in rects if r.get('fill', '').lower() not in ('#ffffff', '#fff')]
    C = [(f(c, 'cx'), f(c, 'cy')) for c in circles]
    T = [(f(a, 'x'), f(a, 'y'), s) for a, s in texts]
    return L, R, C, T


def _axis(ticks):
    """Linear map from pixel to value through two tick marks [(pixel, value)]."""
    ticks = sorted(ticks)
    (p0, v0), (p1, v1) = ticks[0], ticks[-1]
    return lambda p: v0 + (p - p0) * (v1 - v0) / (p1 - p0)


def box_h(svg):
    """Horizontal box plots: {label: dict(min, q1, med, q3, max, whisker_lo, whisker_hi, outliers)}."""
    L, R, C, T = _svg_parts(svg)
    ticks = []
    for x, y, s in T:
        if re.fullmatch(r'-?\d+(?:\.\d+)?', s):
            tl = [l for l in L if l[0] == l[2] and abs(l[0] - x) < 0.6 and l[3] - l[1] < 8]
            if tl:
                ticks.append((x, float(s)))
    ax = _axis(ticks)
    out = {}
    for x, y, s in T:
        if not re.fullmatch(r'[A-Z]', s):
            continue
        cy = [r for r in R if r[1] <= y - 3.5 <= r[1] + r[3]]
        if not cy:
            continue
        bx, by, bw, bh = cy[0]
        mid = by + bh / 2
        vert = [l for l in L if l[0] == l[2] and min(l[1], l[3]) <= mid <= max(l[1], l[3]) and abs(l[3] - l[1]) < bh + 1]
        med = [l[0] for l in vert if bx + 0.5 < l[0] < bx + bw - 0.5]
        caps = [l[0] for l in vert if not (bx - 0.5 <= l[0] <= bx + bw + 0.5)]
        outs = [c[0] for c in C if abs(c[1] - mid) < 1]
        lo, hi = min(caps), max(caps)
        o = {'q1': ax(bx), 'q3': ax(bx + bw), 'med': ax(med[0]) if med else None, 'wlo': ax(lo), 'whi': ax(hi),
             'out': [ax(c) for c in outs]}
        o['min'] = min([o['wlo']] + o['out'])
        o['max'] = max([o['whi']] + o['out'])
        out[s] = o
    return out


def box_v(svg):
    """Vertical box plots: {label: dict(p10, q1, med, mean, q3, p90)}."""
    L, R, C, T = _svg_parts(svg)
    ticks = []
    for x, y, s in T:
        if re.fullmatch(r'-?\d+(?:\.\d+)?', s):
            tl = [l for l in L if l[1] == l[3] and l[2] - l[0] < 8 and abs(l[1] - (y - 4)) < 3]
            if tl:
                ticks.append((tl[0][1], float(s)))
    ax = _axis(ticks)
    out = {}
    for x, y, s in T:
        m = re.fullmatch(r'Route ([A-Z])', s)
        if not m:
            continue
        box = [r for r in R if r[0] <= x <= r[0] + r[2]]
        if not box:
            continue
        bx, by, bw, bh = box[0]
        hor = [l for l in L if l[1] == l[3] and l[0] >= bx - 0.5 and l[2] <= bx + bw + 0.5 and l[2] - l[0] > 5]
        med = [l[1] for l in hor if by + 0.5 < l[1] < by + bh - 0.5 and abs(l[2] - l[0] - bw) < 1]
        caps = [l[1] for l in hor if not (by - 0.5 <= l[1] <= by + bh + 0.5)]
        dots = [c[1] for c in C if bx <= c[0] <= bx + bw]
        out[s] = {'q3': ax(by), 'q1': ax(by + bh), 'med': ax(med[0]) if med else None, 'mean': ax(dots[0]) if dots else None,
                  'p90': ax(min(caps)), 'p10': ax(max(caps))}
    return out


def _desc_numbers(svg, label):
    d = re.search(r'class="sr-only"[^>]*>(.*?)</div>', svg, re.S)
    return _clean(re.sub(r'<[^>]+>', ' ', d.group(1))) if d else ''


def _close(a, b):
    return a is not None and b is not None and abs(a - b) < 0.3


def _box_desc_check(svg, plots, what):
    """The screen-reader description must give the same numbers as the drawing."""
    desc = _desc_numbers(svg, None)
    out = []
    for lab, o in plots.items():
        m = re.search(r'Plot %s: minimum ([\d.]+), first quartile ([\d.]+), median ([\d.]+), third quartile ([\d.]+)' % lab, desc)
        if m and what == 'h':
            got = [float(v) for v in m.groups()]
            want = [o['wlo'], o['q1'], o['med'], o['q3']]
            if not all(_close(a, b) for a, b in zip(got, want)):
                out.append(('ERROR', 'graph-desc', 'the box plot description does not match the drawing (plot %s).' % lab,
                            '%s vs %s' % (got, [round(w, 1) for w in want])))
        m = re.search(r'%s: 10th percentile ([\d.]+), 25th percentile ([\d.]+), median ([\d.]+), mean ([\d.]+), 75th percentile ([\d.]+), 90th percentile ([\d.]+)' % re.escape(lab), desc)
        if m and what == 'v':
            got = [float(v) for v in m.groups()]
            want = [o['p10'], o['q1'], o['med'], o['mean'], o['q3'], o['p90']]
            if not all(_close(a, b) for a, b in zip(got, want)):
                out.append(('ERROR', 'graph-desc', 'the box plot description does not match the drawing (%s).' % lab,
                            '%s vs %s' % (got, [round(w, 1) for w in want])))
    return out


def _argmin(plots, f):
    vals = {k: f(o) for k, o in plots.items()}
    best = min(vals.values())
    who = [k for k, v in vals.items() if abs(v - best) < 1e-6]
    return who[0] if len(who) == 1 else None


def _box_facts(plots):
    """{property: the one restaurant that has it, or None when the plots do not settle it}."""
    med = _argmin(plots, lambda o: o['med'])
    iqr = _argmin(plots, lambda o: o['q3'] - o['q1'])
    rng = _argmin(plots, lambda o: o['max'] - o['min'])
    outl = [k for k, o in plots.items() if any(v > o['q3'] for v in o['out'])]
    return {'median': med, 'consistent': iqr if iqr == rng else None, 'outlier': outl[0] if len(outl) == 1 else None,
            'minimum': _argmin(plots, lambda o: o['min'])}


def _prop_of_prefix(p):
    p = p.lower()
    for k, pat in (('median', r'shorter median'), ('consistent', r'more consistent'), ('outlier', r'unusually long'),
                   ('minimum', r'shorter minimum')):
        if re.search(pat, p):
            return k
    return None


def _box_letters(q, row, spec):
    svg = str(cell(q, row, spec, 'graph') or '')
    plots = box_h(svg)
    out = _box_desc_check(svg, plots, 'h')
    facts = _box_facts(plots)
    for lab, u in _fr_units(q):
        ans = u.get('answers') or []
        key = next((a for a in ans if (a.get('credit') or 0) >= 100), None)
        if not key:
            continue
        props = [_prop_of_prefix(_plain(b.get('prefix') or '')) for b in key.get('textBoxes') or []]
        if None in props:
            out.append(('ERROR', 'cannot-read-statement', lab, 'the calculator could not read a statement.', str(props)))
            continue
        truth = tuple(facts[p] for p in props)
        if None in truth:
            out.append(('ERROR', 'plots-do-not-settle', lab, 'the box plots do not settle every statement.', str(dict(zip(props, truth)))))
            continue
        kv = tuple(str(b.get('value')).strip() for b in key['textBoxes'])
        if kv != truth:
            out.append(('ERROR', 'key-wrong', lab, 'the keyed letters do not match the box plots.', '%s vs %s' % (kv, truth)))
        flip = {'A': 'B', 'B': 'A'}
        groups = {(0,): 'statement 1 reversed', (1,): 'statement 2 reversed', (2,): 'statement 3 reversed',
                  (3,): 'statement 4 reversed', (0, 1): 'the first two reversed', (2, 3): 'the last two reversed',
                  (0, 1, 2, 3): 'all four reversed'}
        mistakes = {tuple(flip[c] if i in g else c for i, c in enumerate(truth)): n for g, n in groups.items()}
        seen = set()
        for i, a in enumerate(ans):
            if (a.get('credit') or 0) >= 100:
                continue
            av = tuple(str(b.get('value')).strip() for b in a.get('textBoxes') or [])
            if av == truth:
                out.append(('ERROR', 'wrong-equals-right', lab, 'stored wrong answer %d is the correct matching.' % (i + 1), str(av)))
            elif av not in mistakes:
                out.append(('ERROR', 'wrong-answer-unexplained', lab, 'stored wrong answer %d matches no known mistake.' % (i + 1), str(av)))
            if av in seen:
                out.append(('ERROR', 'duplicate-wrong', lab, 'two stored wrong answers are the same.', str(av)))
            seen.add(av)
    return out


# --- 3.3.TB6 --------------------------------------------------------------------------------------

def _state_route(q, row, spec):
    pairs = name_value_pairs(fill(q, cell(q, row, spec, 'table'), row))
    P = val(q, row, spec, 'P')
    n = len(pairs)
    srt = sorted(pairs, key=lambda p: p[1])
    l = D(n) * P / 100
    return pairs, srt, n, P, l


def _state_cells(q, row, spec):
    pairs, srt, n, P, l = _state_route(q, row, spec)
    out = []
    if 'loc' in spec and round_half_up(l, 2) != val(q, row, spec, 'loc'):
        out.append(('ERROR', 'loc-cell', 'solution', 'the location shown is not nP/100.', '%s vs %s' % (val(q, row, spec, 'loc'), l)))
    if l == l.to_integral_value():
        out.append(('ERROR', 'between-two', 'Part 1', 'l = nP/100 is a whole number, so the book averages two values and no '
                    'single state represents the percentile.', str(l)))
        return out
    pos = int(l.to_integral_value(ROUND_CEILING))
    if 'pos' in spec and val(q, row, spec, 'pos') != pos:
        out.append(('ERROR', 'pos-cell', 'solution', 'the position shown is not l rounded up.', '%s vs %s' % (val(q, row, spec, 'pos'), pos)))
    if 'value' in spec and val(q, row, spec, 'value') != srt[pos - 1][1]:
        out.append(('ERROR', 'value-cell', 'solution', 'the value shown is not the value in that position.', '%s vs %s' % (val(q, row, spec, 'value'), srt[pos - 1][1])))
    return out


# --- 3.1.TB26 ---------------------------------------------------------------------------------------

def _grouped(q, row, spec):
    lo = [val(q, row, {**spec, 'k': c}, 'k') for c in spec['lo']]
    hi = [val(q, row, {**spec, 'k': c}, 'k') for c in spec['hi']]
    f = [val(q, row, {**spec, 'k': c}, 'k') for c in spec['f']]
    n = sum(f)
    book = sum((a + b) / 2 * w for a, b, w in zip(lo, hi, f)) / n               # (lower + upper limit) / 2
    gap = lo[1] - hi[0] if len(lo) > 1 else 0
    marks = sum((a + b + gap) / 2 * w for a, b, w in zip(lo, hi, f)) / n         # class boundaries' midpoint
    return book, marks


# --- multiple choice ----------------------------------------------------------------------------------

def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    part = _part(unit, q)
    ch = _choices(q, row, unit)
    out = []

    if t == 'ch3_mean_median':
        x = _data_from(q, row, spec, 'table')
        mn, md = mean(x), median(x)
        right = mn > md
        shape = 'right' if mn > md else 'left' if mn < md else 'symmetric'

        def truth(s):
            m = re.match(r'^Skewed to the (right|left), because the (mean|median) is greater than the (mean|median)', s)
            if m:
                gt = (mn > md) if m.group(2) == 'mean' else (md > mn)
                consistent = (m.group(1) == 'right') == (m.group(2) == 'mean')
                return m.group(1) == shape and gt and consistent
            if re.match(r'^Symmetric', s):
                return shape == 'symmetric'
            if re.match(r'^The median, because it is not affected by the few high-priced', s):
                return right
            return _rules([(r'^The mean, because', F), (r'^Either measure', F)])(s)
        return _judge(ch, truth, 'mean %s, median %s: %s' % (round_half_up(mn, 2), md, shape))

    if t == 'ch3_pop_cv':
        a, b = _cv_sets(q, row)
        ma, mb, sa, sb = mean(a), mean(b), pop_sd(a), pop_sd(b)
        ca, cb = round_half_up(sa / ma * 100, 9), round_half_up(sb / mb * 100, 9)
        sa9, sb9 = round_half_up(sa, 9), round_half_up(sb, 9)
        larger_sd_smaller_cv = (sa9 > sb9 and ca < cb and ma > mb) or (sb9 > sa9 and cb < ca and mb > ma)
        same_cv = ca == cb and ma != mb and sa9 != sb9
        same_sd_diff_cv = sa9 == sb9 and ca != cb

        def truth(s):
            return _rules([(r'^A larger SD can give a smaller CV if the mean is much larger', larger_sd_smaller_cv),
                           (r'^A much larger mean and SD can still give the same CV', same_cv),
                           (r'^The same SD can give different CV values when the means differ', same_sd_diff_cv),
                           (r'^A data set with a larger SD will always have a larger CV', F),
                           (r'^A change in SD always moves the CV in the same direction', F),
                           (r'^The CV is unaffected by a change', F)])(s)
        return _judge(ch, truth, 'sd %s / %s, CV %s / %s' % (round_half_up(sa, 3), round_half_up(sb, 3),
                                                              round_half_up(ca, 3), round_half_up(cb, 3)))

    if t == 'ch3_two_sample_sd':
        a, b = _data_from(q, row, spec, 'a'), _data_from(q, row, spec, 'b')
        na, nb = _city(q, row, 'a', spec), _city(q, row, 'b', spec)
        sa, sb = samp_sd(a), samp_sd(b)
        less = na if sa < sb else nb if sb < sa else None
        more = nb if less == na else na

        def truth(s):
            m = re.match(r'^(.+?), because its daily high temperatures varied less over the week than those in (.+?)\.?$', s)
            if m:
                return m.group(1) == less and m.group(2) == more
            return _rules([(r'^Either city', F), (r'larger sample standard deviation indicates more reliable', F),
                           (r'wider swing in its daily highs gives the family more variety', F)])(s)
        return _judge(ch, truth, 's %s %s, %s %s' % (na, round_half_up(sa, 2), nb, round_half_up(sb, 2)))

    if t == 'ch3_z_report':
        x, mu, sd, pct = (val(q, row, spec, k) for k in ('x', 'mu', 'sd', 'pct'))
        z = (x - mu) / sd
        inconsistent = (z > 0 and pct <= 50) or (z < 0 and pct >= 50)
        side = 'above' if z > 0 else 'below'

        def truth(s):
            m = re.match(r'^No, the values are inconsistent\. A score (above|below) the national mean must have a percentile rank (above|below) 50 ?%', s)
            if m:
                return inconsistent and m.group(1) == side and m.group(2) == side
            return _rules([(r'^Yes, the values are consistent\. The z-score and the percentile rank are independent', F),
                           (r'^We cannot determine consistency', F), (r'^We need to know the exact shape', F)])(s)
        return _judge(ch, truth, 'z = %s, reported %s%%' % (round_half_up(z, 2), pct))

    if t == 'ch3_grouped_flood':
        book, marks = _grouped(q, row, spec)
        flood = val(q, row, spec, 'flood')
        sides = {('above' if m > flood else 'below' if m < flood else 'at') for m in (book, marks)}
        if len(sides) > 1:
            return [('ERROR', 'decision-on-edge', 'the two midpoint conventions put the mean on different sides of the flood stage.',
                     '%s / %s vs %s' % (book, marks, flood))]
        side = sides.pop()

        def truth(s):
            return _rules([(r'^No\. The estimated mean water level is below', side == 'below'),
                           (r'^Yes\. The estimated mean water level is above', side == 'above'),
                           (r'cannot be determined', F), (r'must equal the flood stage', F)])(s)
        return _judge(ch, truth, 'grouped mean %s (limits) / %s (boundaries) vs flood %s' % (round_half_up(book, 3), round_half_up(marks, 3), flood))

    if t == 'ch3_sd_meaning':
        m, s_ = val(q, row, spec, 'mean'), val(q, row, spec, 'sd')

        def truth(s):
            mm = re.match(r'^We can expect a typical accuracy score to differ from ([\d.]+) ?% by about ([\d.]+) percentage points', s)
            if mm:
                return D(mm.group(1)) == m and D(mm.group(2)) == s_
            return _rules([(r'answered .* of test questions incorrectly', F), (r'^Every test produced an accuracy exactly', F),
                           (r'highest and lowest accuracy scores differed', F)])(s)
        return _judge(ch, truth, 'mean %s%%, sd %s' % (m, s_))

    if t == 'ch3_sd_compare':
        na, nb = txt(q, row, spec, 'a'), txt(q, row, spec, 'b')
        ma, sa, mb, sb = (val(q, row, spec, k) for k in ('ma', 'sa', 'mb', 'sb'))
        less = na if sa < sb else nb
        if (sa / ma < sb / mb) != (sa < sb):
            out.append(('ERROR', 'cv-disagrees', 'the company with the smaller sd does not have the smaller CV, so '
                        '"similar average price levels" does not make the sds directly comparable.', '%s/%s vs %s/%s' % (sa, ma, sb, mb)))
        own = lambda s: re.sub(r'[’\']s?$', '', s.strip())

        def truth(s):
            mm = re.match(r'^(.+?) daily stock prices tend to stay closer to its average, showing less variability', s)
            if mm:
                return own(mm.group(1)) == less
            return _rules([(r'larger standard deviation means the prices are more reliable', F),
                           (r'^Both companies have similar daily price variability', F), (r'^We cannot judge', F)])(s)
        return out + _judge(ch, truth, '%s sd %s, %s sd %s' % (na, sa, nb, sb))

    if t == 'ch3_box_match':
        svg = str(cell(q, row, spec, 'graph') or '')
        facts = _box_facts(box_h(svg))
        sc = txt(q, row, spec, 'scenario')
        cons = re.search(r'consisten|reliab|\brisk\b|unexpected|stays about the same|predict|plan around|suddenly|'
                         r'not knowing|smoothly|far longer', sc, re.I)
        speed = re.search(r'sooner|shorter wait|fast|quick|least time|early|rush|soon', sc, re.I)
        goal = 'consistent' if cons else 'median' if speed else None
        if goal is None:
            return [('ERROR', 'cannot-read-scenario', 'the calculator could not tell what the scenario asks for.', sc)]
        best = facts[goal]

        def truth(s):
            mm = re.match(r'^Restaurant ([AB]), because (.+?)\.?$', s)
            if not mm:
                return None
            who, why = mm.groups()
            prop = ('median' if re.search(r'typical wait times are shorter', why) else
                    'consistent' if re.search(r'more consistent', why) else
                    'no_outlier' if re.search(r'no outliers', why) else
                    'minimum' if re.search(r'minimum wait time is lower', why) else None)
            if prop is None:
                return None
            fact = (who != facts['outlier']) if prop == 'no_outlier' else facts[prop] == who
            return fact and prop == goal and who == best
        return _judge(ch, truth, 'goal %s -> %s; %s' % (goal, best, facts))

    if t == 'ch3_box_compact':
        svg = str(cell(q, row, spec, 'graph') or '')
        plots = box_v(svg)
        out += _box_desc_check(svg, plots, 'v')
        iqr = _argmin(plots, lambda o: o['q3'] - o['q1'])
        rng = _argmin(plots, lambda o: o['p90'] - o['p10'])
        if iqr is None or iqr != rng:
            return out + [('ERROR', 'plots-do-not-settle', 'the narrowest box and the narrowest 10th-90th span are not the same route.',
                           '%s / %s' % (iqr, rng))]

        def truth(s):
            mm = re.match(r'^Route ([A-Z]), because its box plot is the most compact', s)
            if mm:
                return 'Route ' + mm.group(1) == iqr
            return _rules([(r'because it has the lowest (median|mean)', F), (r'because its median is between the other two', F)])(s)
        return out + _judge(ch, truth, 'most compact %s' % iqr)

    if t == 'ch3_rank_or_z':
        sc = txt(q, row, spec, 'situation')
        dist = re.search(r'how far|farther above|measured against|standard deviations', sc, re.I)
        rank = re.search(r'\brank|relative to all|fraction of|what percent', sc, re.I)
        if bool(dist) == bool(rank):
            return [('ERROR', 'cannot-read-situation', 'the calculator could not tell whether the situation asks for a rank or a distance.', sc)]
        want = 'z' if dist else 'pr'

        def truth(s):
            return _rules([(r"^Use the percentile rank, because it describes a value's rank within the group", want == 'pr'),
                           (r"^Use the z-score, because it describes a value's distance from the mean in standard deviations", want == 'z'),
                           (r'^Use either measure', F), (r'^Use the raw value alone', F)])(s)
        return _judge(ch, truth, 'situation asks for %s' % want)

    if t == 'ch3_pct_sign':
        def truth(s):
            mm = re.match(r'^No, because a percentile rank is a percent and falls between (\S+) and (\S+?)\.?$', s)
            if mm:
                return D(mm.group(1)) == 0 and D(mm.group(2)) == 100
            return _rules([(r'^Yes, because the negative sign', F), (r'^It cannot be determined', F),
                           (r'falls below the mean has a percentile rank of 0', F)])(s)
        return _judge(ch, truth, 'a percentile rank is between 0 and 100')

    if t == 'ch3_pctl_state':
        pairs, srt, n, P, l = _state_route(q, row, spec)
        if l == l.to_integral_value():
            return [('ERROR', 'between-two', 'l = nP/100 is a whole number: no single state is the percentile.', str(l))]
        pos = int(l.to_integral_value(ROUND_CEILING))
        key = srt[pos - 1][0]
        desc = sorted(pairs, key=lambda p: -p[1])
        mistakes = {}
        for name, why in ((srt[pos - 2][0], 'l rounded down, not up'), (srt[pos][0], 'one position too far'),
                          (desc[pos - 1][0], 'counted from the largest value'), (pairs[pos - 1][0], 'the unsorted table position'),
                          (srt[int(round_half_up(l, 0)) - 1][0], 'l rounded to the nearest whole number'),
                          (srt[min(n, int(P)) - 1][0], 'position P, not nP/100')):
            if name != key:
                mistakes.setdefault(name, why)
        for s, keyed in ch:
            if not keyed and s not in mistakes:
                out.append(('ERROR', 'distractor-unexplained', 'a distractor matches no known mistake (%s).'
                            % ', '.join(sorted(set(mistakes.values()))), s))
        return out + _judge(ch, lambda s: s == key, 'position %d of %d (l = %s): %s' % (pos, n, l, key))

    return None


def _city(q, row, which, spec):
    """The city named in a table's title cell (Daily high temperatures (F) in Denver, CO, ...)."""
    h = fill(q, cell(q, row, spec, which), row)
    t = _plain(re.search(r'<p[^>]*>(.*?)</p>', h, re.S).group(1)) if re.search(r'<p[^>]*>(.*?)</p>', h, re.S) else ''
    m = re.search(r' in (.+?, [A-Z]{2})\b', t)
    return m.group(1) if m else t
