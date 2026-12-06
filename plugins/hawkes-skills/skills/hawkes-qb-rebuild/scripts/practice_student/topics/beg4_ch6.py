"""BEG 4e Chapter 6 calculators (6.1 normal curves, 6.2 standard normal areas, 6.3 normal probabilities,
6.4 cutoffs from areas, 6.5 normal approximation to the binomial), built for the 2026-11-24 Chapter 6
gate folder (22 questions).

Book method (BEG3 6.1 to 6.5): z = (x - mu) / sigma; the table gives the area to the LEFT of z with z to
2 places and 4-place areas; a right tail is 1 minus that area; a "between" area is the upper area minus
the lower. Inverse (6.4): scan the table for the area closest to the one wanted; when the area lies exactly
halfway between two table areas, use the z-value halfway between (0.0500 -> -1.645); then x = mu + z sigma.
Technology: the exact z (normalcdf / invNorm). 6.5: mu = np, sigma = sqrt(np(1 - p)), the continuity
correction moves the boundary 0.5 toward including the count.

Every value is worked out from the version's own inputs (mu, sigma, x, the area, n, p), never from the
key or distractor columns. An input can be a cell column ("B") or a literal for a value fixed in the
text: a number (500) or a string that starts with "=" ("=26.2"). A spec key "neg": ["x"] negates the
listed inputs (a cell that holds only the size of a negative value).

Free response
  ch6_probs     {"mu", "sd", "gt", "lt", "lo", "hi"}       6.3.TB5
                P(X > gt), P(X < lt), P(lo < X < hi): technology (exact z) and the table (z to 2 places,
                4-place areas) are right; the other tail, the upper or lower area alone, the two areas
                added and the area outside the interval are wrong.
Multiple choice (check_choice judges every choice true or false in every version)
  ch6_param_claim   {"look", "verb", "param"}             6.1.CQ1, 6.1.CQ1b   what changing mu or sigma does
  ch6_two_curves    {"graph", "a", "b", "mc", ...}        6.1.CQ7 (mc "fund"), 6.1.RD1 (mc "sat", "pa", "pb")
                    centre and spread read from the two curves drawn in the SVG (peak position, half-height
                    width), matched to the legend names
  ch6_three_centers {"graph", "a", "b", "c"}             6.1.CQ5   three curves, same spread: where fund a is centred
  ch6_continuous    {"x", "p", "table"}                   6.1.CQ8   P(X = x) = 0 for a continuous variable
  ch6_area_compare  {"a1","s1","b1","t1","a2","s2","b2","t2"}  6.2.CQ1   two intervals of z (value, sign cell)
  ch6_z_rounding    {"mu","sd","x","p","pr","z","zr"}     6.2.CQ10  z rounded to 1 place before the table
  ch6_tail_pct      {"mu","sd","x","side"}                6.2.RD1   "About P% of ..." for P(X > x) or P(X < x)
  ch6_z_meaning     {}                                     6.3.CQ1   z read from the stem; words and numbers
  ch6_left_interp   {"mu","sd","x","limit"}               6.3.RD1   P(X < x), its percent, the decision rule
  ch6_cutoff_method {"goal"}                               6.4.CQ1   which area to look up for the goal
  ch6_cutoff        {"mu","sd","pct","tail","unit","act_above","act_below"}  6.4.CQ2, CQ3, RD1, RD2
                    Part 1 the cutoff mu + z sigma (table and technology must give the same choice; each
                    distractor one real mistake: the sign of z dropped, z added without sigma, the area split
                    between two tails); Part 2 the z-score in the stem converted and compared with the cutoff
  ch6_sd_cutoff     {"sd1","sd2","pct"}                   6.4.CQ4   the larger sigma gives the higher cutoff
  ch6_percentile_sym {}                                    6.4.CQ5   percentiles p and 100 - p are mirror images
  ch6_central_change {"old","new","mu","sd","n", cells}   6.4.CQ6   central p% bands, bottles outside
  ch6_z_not_converted {"pct","z"}                         6.4.RD5   the z-score left unconverted
  ch6_central_one_tail {"pct","zs","mu","sd","lo","hi"}   6.4.RD6   the whole central area looked up as a left area
  ch6_binom_normal  {"n","p","k","exact"}                 6.5.CQ2   approximation (technology key, table route must
                    pick the same choice), distractors without / with the wrong continuity correction or with
                    the variance in place of sigma; Part 2 the comparison with the exact binomial
Added 2026-11-30 (the other 21 questions of the gate folder; 6.2.CQ9 uses beg4_poisson_normal's normalcdf_error)
  ch6_three_curves  {"graph","a","b","c","mc"}             6.1.CQ2, CQ3 (mc "spread"), 6.1.CQ4 (mc "center")
  ch6_two_drugs     {"graph","a","b"}                      6.1.CQ6
  ch6_shaded_area   {"graph","x"}                          6.1.RD2   area and side measured on the drawing
  ch6_z_reading     {"who","what","size","unit"}           6.2.CQ3 to CQ6   z read from the stem
  ch6_z_order       {"mu","sd","x","size"}                 6.2.CQ7   (mu - x) / sigma
  ch6_left_for_right {"mu","sd","x","left","right","zrow","zcol"}  6.2.CQ8
  ch6_prob_interp   {"mu","sd","side","x" or "lo","hi","phrase","decision"}  6.3.CQ4 to CQ7
  ch6_tail_error    {"mu","sd","pct","tail","size","area","wrong","cut"}     6.4.RD3, RD4
  ch6_normal_ok     {"n","pct","p","np","nq","npsign","nqsign"}    6.5.CQ1a, CQ1b
  ch6_continuity    {"n","p","k"}                          6.5.CQ3
  ch6_poultry       {}                                     6.5.RD2   n, p and ranges read from the table
  ch6_dairy         {}                                     6.5.RD3   the same; the condition fails in at least one region
Added 2026-12-05 (Chapter 6 walk, Hala 'Yes, all'): 6.2.CQ2 uses ch6_probs (z_pair, left_lo, left_hi Step-By-Step
screens); 6.3.CQ3, RD2 use ch6_prob_interp (decisions 'patients', 'alerts'; RD2 "places": 3); 6.3.CQ8 (the old
6.2.CQ9) keeps beg4_poisson_normal's normalcdf_error; 6.4.RD5 "mu","sd","cut" and RD6 "clo","chi" check the stored
corrected values; Part 2 decisions read the cutoff stated in Part 2.
  ch6_cc_critique   {}                                     6.5.CQ4   continuity correction left out of the student work
  ch6_why_fails     {}                                     6.5.CQ5   np (or n(1 - p)) below 10
  ch6_fit_compare   {}                                     6.5.CQ6   the team with both np and n(1 - p) at least 10
  ch6_minsize       {}                                     6.5.CQ7   max(ceil(10 / p), ceil(10 / (1 - p)))
  ch6_hepb          {}                                     6.5.RD1   age-group table, as ch6_dairy
Replaces beg4_poisson_normal's z_rounding and binom_normal for these files: since 2026-11-18 the 6.2.CQ10 cells
moved (a context column was added, the z cells hold the size of z) and 6.5.CQ2's key became the technology
value (Hala, 7723694e: key from the unrounded sigma).
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP
from statistics import NormalDist

from .gate_common import D, cell, render_safe
from .beg4_poisson_normal import _judge, _part
from .beg4_ch7 import r, r2, r4, phi, table_left, _q, _choices, _rules, _clean

TOPIC_NAMES = ('ch6_probs', 'ch6_param_claim', 'ch6_two_curves', 'ch6_continuous', 'ch6_area_compare',
               'ch6_z_rounding', 'ch6_tail_pct', 'ch6_z_meaning', 'ch6_left_interp', 'ch6_cutoff_method',
               'ch6_cutoff', 'ch6_sd_cutoff', 'ch6_percentile_sym', 'ch6_central_change', 'ch6_z_not_converted',
               'ch6_central_one_tail', 'ch6_binom_normal', 'ch6_three_centers')
FAMILY = {'p_gt': 'probability of more than a value', 'p_lt': 'probability of less than a value',
          'p_between': 'probability between two values', 'z_pair': 'two z-scores',
          'left_lo': 'area to the left of the lower z-score', 'left_hi': 'area to the left of the upper z-score'}
F = False


# --- inputs ---------------------------------------------------------------------------------

def val(q, row, spec, key):
    v = spec[key]
    if isinstance(v, (int, float)):
        out = D(repr(v))
    elif isinstance(v, str) and v.startswith('='):
        out = D(v[1:])
    else:
        out = D(cell(q, row, spec, key))
    return -out if key in spec.get('neg', ()) else out


def txt(q, row, spec, key):
    v = spec[key]
    if isinstance(v, str) and v.startswith('='):
        return v[1:]
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', str(cell(q, row, spec, key) or ''))).strip()


def family_of_text(question, prefix):
    return None


# --- normal table and technology ---------------------------------------------------------------

GRID = [Decimal(i) / 100 for i in range(-349, 350)]
AREAS = [r4(phi(z)) for z in GRID]


def table_inv(p):
    """The book's inverse table route: the z whose 4-place area is closest to p; exactly halfway between
    two table areas -> the z halfway between (BEG3 6.4: 0.0500 -> -1.645)."""
    p = D(p)
    best = min(abs(a - p) for a in AREAS)
    zs = [z for z, a in zip(GRID, AREAS) if abs(a - p) == best]
    return sum(zs) / len(zs)


def tech_inv(p):
    return D(repr(NormalDist().inv_cdf(float(p))))


def to_unit(v, unit):
    u = D(unit)
    return (D(v) / u).quantize(Decimal(1), ROUND_HALF_UP) * u


def nums(s):
    """Every number in a rendered text (thousands commas, {,}, the minus sign kept)."""
    s = s.replace('{,}', '').replace('−', '-').replace('−', '-')
    out = []
    for m in re.finditer(r'-?\s?\d[\d,]*(?:\.\d+)?', s):
        t = m.group(0).replace(',', '').replace(' ', '')
        try:
            out.append(D(t))
        except Exception:
            pass
    return out


WORDS = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}


def word_num(s):
    """'three' -> 3, 'two and a half' -> 2.5, '0.5' -> 0.5."""
    s = s.strip().lower()
    m = re.fullmatch(r'(\w+)(?: and a half)?', s)
    if re.fullmatch(r'-?\d+(?:\.\d+)?', s):
        return D(s)
    if m and m.group(1) in WORDS:
        return D(WORDS[m.group(1)]) + (Decimal('0.5') if 'half' in s else 0)
    return None


def stem_text(q, row, unit=None):
    t = (q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or '')
    if unit is not None:
        t += ' ' + (unit.get('questionStatement') or '')
    return _clean(render_safe(q, t, row).replace('█', ''))


# --- free response: 6.3.TB5 -------------------------------------------------------------------

def quantities(q, row, spec):
    t = spec['topic']
    if t != 'ch6_probs':
        return {}
    v = lambda k: val(q, row, spec, k)
    mu, sd = v('mu'), v('sd')
    z = lambda x: (x - mu) / sd
    out = []
    if 'gt' in spec:
        zz = z(v('gt'))
        out += [_q('gt_tech', 'p_gt', 'right', 1 - phi(zz), 'P(X > x) by technology (exact z)'),
                _q('gt_table', 'p_gt', 'right', 1 - table_left(zz), 'P(X > x) from the table (z to 2 places)'),
                _q('gt_left', 'p_gt', 'wrong', table_left(zz), 'the table area to the left (not subtracted from 1)'),
                _q('gt_left_tech', 'p_gt', 'wrong', phi(zz), 'the area to the left by technology')]
    if 'lt' in spec:
        zz = z(v('lt'))
        out += [_q('lt_tech', 'p_lt', 'right', phi(zz), 'P(X < x) by technology (exact z)'),
                _q('lt_table', 'p_lt', 'right', table_left(zz), 'P(X < x) from the table (z to 2 places)'),
                _q('lt_right', 'p_lt', 'wrong', 1 - table_left(zz), 'the area to the right (1 minus the table area)'),
                _q('lt_right_tech', 'p_lt', 'wrong', 1 - phi(zz), 'the area to the right by technology')]
    if 'lo' in spec:
        z1, z2 = z(v('lo')), z(v('hi'))
        a1, a2 = table_left(z1), table_left(z2)
        out += [_q('bt_tech', 'p_between', 'right', phi(z2) - phi(z1), 'P(lo < X < hi) by technology'),
                _q('bt_table', 'p_between', 'right', a2 - a1, 'the 4-place table areas subtracted'),
                _q('bt_upper', 'p_between', 'wrong', a2, 'the area below the upper bound only'),
                _q('bt_lower', 'p_between', 'wrong', a1, 'the area below the lower bound only'),
                _q('bt_sum', 'p_between', 'wrong', a1 + a2, 'the two table areas added'),
                _q('bt_outside', 'p_between', 'wrong', 1 - (a2 - a1), 'the area outside the interval'),
                # 6.2 walk T1 (Hala 2026-12-05): the Step-By-Step screens of a between question (6.2.CQ2): the two
                # z-values, then each table area
                _q('bt_zpair', 'z_pair', 'right', (r2(z1), r2(z2)), 'z1 and z2 to 2 places'),
                _q('bt_zpair_swap', 'z_pair', 'wrong', (r2(z2), r2(z1)), 'z1 and z2 swapped'),
                _q('bt_left_lo', 'left_lo', 'right', a1, 'the table area to the left of z1'),
                _q('bt_left_lo_tech', 'left_lo', 'right', phi(z1), 'the area to the left of z1 by technology'),
                _q('bt_left_lo_c', 'left_lo', 'wrong', 1 - a1, 'the area to the right of z1'),
                _q('bt_left_hi', 'left_hi', 'right', a2, 'the table area to the left of z2'),
                _q('bt_left_hi_tech', 'left_hi', 'right', phi(z2), 'the area to the left of z2 by technology'),
                _q('bt_left_hi_c', 'left_hi', 'wrong', 1 - a2, 'the area to the right of z2')]
    return dict(out)


def check_version(q, row, spec):
    return []


# --- the two-curve graphs (6.1) ------------------------------------------------------------------

def _curves(svg):
    """{legend name: (peak x, half-height width)} from the SVG's curve paths and legend lines."""
    legend = {}
    for m in re.finditer(r'<line[^>]*stroke="(#[0-9a-fA-F]{3,6})"[^>]*/>\s*<text[^>]*>([^<]+)</text>', svg):
        legend[m.group(1).lower()] = m.group(2).strip()
    base = None
    m = re.search(r'<line x1="[\d.]+" y1="([\d.]+)" x2="[\d.]+" y2="\1"', svg)
    if m:
        base = float(m.group(1))
    out = {}
    for m in re.finditer(r'<path d="(M [^"]+)"[^>]*stroke="(#[0-9a-fA-F]{3,6})"', svg):
        pts = [tuple(map(float, p.split(','))) for p in re.findall(r'(-?[\d.]+,-?[\d.]+)', m.group(1))]
        if len(pts) < 20 or m.group(2).lower() not in legend:
            continue
        b = base if base is not None else max(y for _, y in pts)
        top = min(pts, key=lambda p: p[1])
        half = b - (b - top[1]) / 2
        xs = [x for x, y in pts if y <= half]
        out[legend[m.group(2).lower()]] = (top[0], max(xs) - min(xs), b - top[1])
    return out


def _rel(a, b, tol):
    return 'higher' if a - b > tol else 'lower' if b - a > tol else 'same'


def _two_curves(q, row, spec, part, ch):
    svg = str(cell(q, row, spec, 'graph') or '')
    cv = _curves(svg)
    na, nb = txt(q, row, spec, 'a'), txt(q, row, spec, 'b')
    if na not in cv or nb not in cv:
        return [('ERROR', 'cannot-read-graph', 'the calculator could not find both curves in the graph legend.', '%s %s' % (na, nb))]
    out = []
    (xa, wa, ha), (xb, wb, hb) = cv[na], cv[nb]
    mean = {na: _rel(xa, xb, 3), nb: _rel(xb, xa, 3)}            # relation of each to the other
    spread = {na: _rel(wa, wb, 3), nb: _rel(wb, wa, 3)}
    if (ha > hb) != (wa < wb) and spread[na] != 'same':
        out.append(('ERROR', 'curve-heights', 'the taller curve is not the narrower one, so the two curves do not '
                    'have the same area.', '%s %.0f/%.0f, %s %.0f/%.0f' % (na, ha, wa, nb, hb, wb)))
    desc = re.search(r'class="sr-only"[^>]*>(.*?)</div>', svg, re.S)
    desc = _clean(re.sub(r'<[^>]+>', ' ', desc.group(1))) if desc else ''
    mm = re.search(r'(\w[\w ]*?) is centered to the (right|left) of (\w[\w ]*?) and is (wider|narrower)', desc)
    if mm:
        s, side, o, w = mm.groups()
        if s in mean and (mean[s] != ('higher' if side == 'right' else 'lower') or spread[s] != ('higher' if w == 'wider' else 'lower')):
            out.append(('ERROR', 'graph-desc', 'the graph description does not match the curves drawn.', mm.group(0)))
    mc = spec.get('mc')
    if mc == 'fund':
        def truth(s):
            vol = None
            m = re.search(r'the two funds (?:are equally volatile|have the same variability)', s)
            if m:
                vol = ('eq', None)
            m2 = re.search(r'^\s*(?:but|and) (?:it|(.+?)) (?:is (more|less) volatile|has (more|less) variability in its returns) than (.+?)\.?$', s.split(',', 1)[-1])
            vol_who = vol_rel = None   # 2026-11-24: 'volatile' replaced by 'variability' in the questions; read either form
            if m2:
                vol_who, vol_rel = m2.group(1), m2.group(2) or m2.group(3)
            m1 = re.match(r'^(.+?) earns a (higher|lower) average annual return than (.+?),', s)
            m0 = re.match(r'^(.+?) and (.+?) earn the same average annual return', s)
            if m1:
                subj, rel = m1.group(1), m1.group(2)
            elif m0:
                subj, rel = m0.group(1), 'same'
            else:
                return None
            if subj not in mean:
                return None
            ok_mean = mean[subj] == rel
            if vol and vol[0] == 'eq':
                ok_vol = spread[subj] == 'same'
            elif m2:
                who = vol_who or subj
                if who not in spread:
                    return None
                ok_vol = spread[who] == ('higher' if vol_rel == 'more' else 'lower')
            else:
                return None
            return ok_mean and ok_vol
        return out + _judge(ch, truth, '%s vs %s: mean %s, spread %s' % (nb, na, mean[nb], spread[nb]))
    if mc == 'sat':
        pa, pb = val(q, row, spec, 'pa'), val(q, row, spec, 'pb')
        if part == 0:
            def truth(s):
                m = re.match(r'^(.+?) had a higher average score than (.+?), (?:and|but) (.+)$', s)
                if not m or m.group(1) not in mean:
                    return None
                subj, rest = m.group(1), m.group(3)
                if mean[subj] != 'higher':
                    return False
                if 'about equally spread out' in rest:
                    return spread[subj] == 'same'
                m2 = re.match(r"(.+?)'s scores were (less|more) spread out", rest)
                if not m2 or m2.group(1) not in spread:
                    return None
                return spread[m2.group(1)] == ('lower' if m2.group(2) == 'less' else 'higher')
            return out + _judge(ch, truth, '%s: mean %s, spread %s' % (na, mean[na], spread[na]))
        low = na if pa < pb else nb

        def truth(s):
            # key reworded 2026-11-24 (review 1 item 19): 'Mostly stronger students take an optional SAT, so ...'
            m = re.search(r"(?:Where the SAT is optional, mostly stronger students take it|Mostly stronger students take an optional SAT), "
                          r"so (.+?)'s scores are higher and more alike", s)
            if m:
                return m.group(1) == low and mean[low] == 'higher' and spread[low] == 'lower'
            # 2026-11-24 (Hala): 'optional' dropped from stem and key: 'Mostly stronger students chose to take the SAT
            # in <state>, so its scores are higher and more alike.'
            m = re.search(r"Mostly stronger students chose to take the SAT in (.+?), so its scores are higher and more alike", s)
            if m:
                return m.group(1) == low and mean[low] == 'higher' and spread[low] == 'lower'
            return _rules([(r'(?:just )?sample size', F), (r'(?:simply )?more capable', F), (r'random chance', F)])(s)
        return out + _judge(ch, truth, 'lower participation: %s (%s%% vs %s%%)' % (low, min(pa, pb), max(pa, pb)))
    return None


# --- multiple choice ------------------------------------------------------------------------

def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t == 'ch6_probs':
        return None
    part = _part(unit, q)
    if t in ADDED:
        return _added(q, row, spec, unit, part)
    v = lambda k: val(q, row, spec, k)
    ch = _choices(q, row, unit)
    out = []

    if t == 'ch6_param_claim':
        look, verb, param = (txt(q, row, spec, k).lower() for k in ('look', 'verb', 'param'))
        look = re.sub(r'^appear ', '', look)          # a cell may read 'appear taller and narrower'
        up = verb.startswith('incr')
        if param == 'mean':
            effect = 'shift to the right' if up else 'shift to the left'
        else:
            effect = 'flatter and wider' if up else 'taller and narrower'
        right = look == effect
        shift_look = look.startswith('shift')
        stem = stem_text(q, row, unit)
        if ('we should %s the %s' % (verb, param)) not in stem:
            out.append(('ERROR', 'stem-cells', 'the claim in the stem does not use the verb and parameter cells.', stem[-120:]))

        def truth(s):
            m = re.match(r'^Incorrect, because (increasing|decreasing) the (mean|standard deviation) does not (affect the spread|move the center)', s)
            if m:
                same_claim = m.group(1).startswith(verb[:4]) and m.group(2) == param
                fact = (m.group(2) == 'mean') == (m.group(3) == 'affect the spread')
                relevant = (m.group(3) == 'move the center') == shift_look
                return (not right) and same_claim and fact and relevant
            m = re.match(r'^(Correct|Incorrect), because (increasing|decreasing) the (mean|standard deviation) '
                         r'(?:shifts the curve to the (right|left)|makes the curve (taller and narrower|flatter and wider))\.?$', s)
            if m and (m.group(1) == 'Incorrect' or m.group(4) or right):
                said = 'shift to the ' + m.group(4) if m.group(4) else m.group(5)
                if not (m.group(2).startswith(verb[:4]) and m.group(3) == param):
                    return False
                # 'Correct': the claim is right and names that look; 'Incorrect': the claim is wrong and this is the real effect
                return (right and said == look) if m.group(1) == 'Correct' else ((not right) and said == effect)
            m = re.match(r'^Correct, because (increasing|decreasing) the (mean|standard deviation) (?:makes the curve|pulls the center of the curve to the) (.+?)\.?$', s)
            if m:
                return right and m.group(1).startswith(verb[:4]) and m.group(2) == param
            if re.match(r"^Incorrect, because it(?:'s| is) impossible to change a normal curve", s):   # 'it is' since 2026-11-24
                return False
            return None
        return out + _judge(ch, truth, '%s the %s -> %s; claim: %s' % (verb, param, effect, look))

    if t == 'ch6_two_curves':
        return _two_curves(q, row, spec, part, ch)

    if t == 'ch6_three_centers':
        # 6.1.CQ5 (added 2026-11-24): three curves with the same spread; where fund A's centre sits
        cv = _curves(str(cell(q, row, spec, 'graph') or ''))
        names = [txt(q, row, spec, k) for k in ('a', 'b', 'c')]
        if any(n not in cv for n in names):
            return [('ERROR', 'cannot-read-graph', 'the calculator could not find all three curves in the legend.', ', '.join(names))]
        (xa, wa, _), others = cv[names[0]], [cv[n] for n in names[1:]]
        # the half-height width is read off sampled points (4.4 px apart in these SVGs), so one sample step of
        # difference is the drawing grid, not a different spread
        if any(abs(w - wa) > 5 for _, w, _ in others):
            out.append(('ERROR', 'graph-spread', 'the stem says the three curves have the same spread, but their widths differ.',
                        ', '.join('%s %.0f' % (n, cv[n][1]) for n in names)))
        pos = ('higher' if all(xa - x > 3 for x, _, _ in others) else
               'lower' if all(x - xa > 3 for x, _, _ in others) else 'between')

        def truth(s):
            m = re.match(r'^(.+?) earns a (higher|lower) average annual return than the other two funds', s)
            if m:
                return m.group(1) == names[0] and m.group(2) == pos
            if re.search(r'varies more from year to year than the other two', s):
                return False
            if re.search(r'tracked over a larger number of years', s):
                return False
            return None
        return out + _judge(ch, truth, '%s centred %s than the other two' % (names[0], pos))

    if t == 'ch6_continuous':
        x, p = v('x'), v('p')
        tab = render_safe(q, str(cell(q, row, spec, 'table') or ''), row).replace('−', '-')
        rows = re.findall(r'(-?[\d.]+)\s*<\s*x\s*[≤<=]+\s*(-?[\d.]+)\s*\|?\s*([\d.]+)', tab)
        probs = [D(c) for _, _, c in rows]
        if not rows or sum(probs) != 1:
            out.append(('ERROR', 'table', 'the table probabilities could not be read or do not add to 1.', tab[:120]))
        hit = [D(c) for a, b, c in rows if D(a) < x <= D(b)]
        if hit and hit[0] != p:
            out.append(('ERROR', 'class-prob', 'the probability quoted for the value is not the probability of its class.',
                        '%s vs %s' % (p, hit[0])))
        rules = [(r'is a continuous random variable; individual probabilities cannot be gleaned .*P\(X\s*=\s*x\)\s*,? is zero', True),
                 (r'narrower widths', F), (r'decimal places', F), (r'^There is no error', F),
                 # Ch6 walk 2026-12-05: P(X = x) is zero however narrow the class, so this claim is false
                 (r'could be gleaned from a table if each class were narrow enough', F)]
        return out + _judge(ch, _rules(rules), 'continuous variable, P(X = %s) = 0' % x)

    if t == 'ch6_area_compare':
        def endpoint(vk, sk):
            sgn = txt(q, row, spec, sk)
            return -v(vk) if sgn in ('−', '-') else v(vk)
        a1, b1, a2, b2 = endpoint('a1', 's1'), endpoint('b1', 't1'), endpoint('a2', 's2'), endpoint('b2', 't2')
        A1, A2 = phi(b1) - phi(a1), phi(b2) - phi(a2)
        mirror = a1 == -b2 and b1 == -a2
        width = b1 - a1
        if b2 - a2 != width:
            out.append(('ERROR', 'widths', 'the two intervals do not have the same width.', '%s %s' % (b1 - a1, b2 - a2)))
        stem = stem_text(q, row, unit)

        def interval(s):
            m = re.search(r'from (-?[\d.]+) to (-?[\d.]+)', s.replace('−', '-'))
            return (D(m.group(1)), D(m.group(2))) if m else None

        def area_of(iv):
            return A1 if iv == (a1, b1) else A2 if iv == (a2, b2) else None

        def truth(s):
            if re.search(r'is larger because the curve is taller over that interval', s):
                iv = interval(s)
                me, other = area_of(iv), (A2 if iv == (a1, b1) else A1)
                return None if me is None else me > other + Decimal('0.0001')
            if re.search(r'is smaller since the curve is lower there', s):
                iv = interval(s)
                me, other = area_of(iv), (A2 if iv == (a1, b1) else A1)
                return None if me is None else me < other - Decimal('0.0001')
            if re.search(r'same because the intervals mirror each other about the mean', s):
                return mirror
            return _rules([(r'approximately the same because the intervals have the same width', F),
                           (r'areas are equal because both intervals have a width', F),
                           (r'is larger because these values are greater', F),
                           (r'same due to the symmetry of the curve', mirror),
                           (r'less because it has to be a negative amount', F),
                           (r'tail of the normal curve is always heavier', F)])(s)
        nums_stem = nums(stem.split('compare')[0])[-4:] + nums(stem.split('compare')[-1])[:4]
        if nums_stem[:2] != [a2, b2] or nums_stem[-2:] != [a1, b1]:
            out.append(('ERROR', 'stem-intervals', 'the intervals in the stem are not the ones the cells give.', stem[-140:]))
        return out + _judge(ch, truth, '[%s, %s] area %s vs [%s, %s] area %s' % (a1, b1, r4(A1), a2, b2, r4(A2)))

    if t == 'ch6_z_rounding':
        mu, sd, x = v('mu'), v('sd'), v('x')
        zc = (x - mu) / sd
        z2 = r2(zc)
        zr = abs(z2).quantize(Decimal('0.1'), ROUND_HALF_UP) * (1 if z2 > 0 else -1)
        p, pr = table_left(z2), table_left(zr)
        if v('z') != abs(z2) or v('zr') != abs(zr):
            out.append(('ERROR', 'z-cells', 'z or the rounded z does not follow from the data.', '%s %s vs %s %s' % (v('z'), v('zr'), abs(z2), abs(zr))))
        if v('p') != p or v('pr') != pr:
            out.append(('ERROR', 'areas', 'an area is not the table area at its z.', '%s %s vs %s %s' % (v('p'), v('pr'), p, pr)))
        if part == 0:
            def truth(s):
                m = re.search(r'rounded before the table was read; use the computed z-score, (-?\d+(?:\.\d+)?)', s.replace('−', '-'))
                if m:
                    return zr != z2 and D(m.group(1)) == z2
                return _rules([(r'calculation is correct', zr == z2), (r'nearest whole number', F),
                               (r'subtracted from (?:one|1)\b', F)])(s)
            return out + _judge(ch, truth, 'z %s rounded to %s' % (z2, zr))

        def truth(s):
            # 'no effect, because the table gives the same area for both z-scores' (Ch6 walk 2026-12-05)
            return _rules([(r'understated', pr < p), (r'overstated', pr > p), (r'no (?:real )?effect', pr == p),
                           (r'stays correct', pr == p)])(s)
        return out + _judge(ch, truth, 'rounded %s vs correct %s' % (pr, p))

    if t == 'ch6_tail_pct':
        mu, sd, x = v('mu'), v('sd'), v('x')
        right = txt(q, row, spec, 'side').strip() in ('>', '&gt;')
        z = (x - mu) / sd
        tab = (1 - table_left(z)) if right else table_left(z)
        tech = (1 - phi(z)) if right else phi(z)
        # B5 (Hala 'Yes, fix them' 2026-11-24, review 1 item 20): the key shows the technology value rounded half up;
        # the table route must still land nearest the key. Each distractor is a real mistake made by either route.
        key = r(tech * 100, 2)
        mistakes = {}
        for p in (tab, tech):
            mistakes[r((1 - p) * 100, 2)] = 'the other side'
            mistakes[r(abs(p - Decimal('0.5')) * 100, 2)] = 'between the mean and x'
            mistakes[r(2 * p * 100, 2)] = 'both tails'
        # the same mistakes made on the shown (rounded) percentage, as a student working from it would
        mistakes[r(100 - key, 2)] = 'the other side'
        mistakes[r(abs(key - 50), 2)] = 'between the mean and x'
        mistakes[r(2 * key, 2)] = 'both tails'
        vals = []
        for s, keyed in ch:
            m = re.search(r'About ([\d.]+)\s*%', s)
            vals.append(D(m.group(1)) if m else None)
        out += _nearest(ch, vals, [r(tab * 100, 2), key], 'table percent %s, technology percent %s' % (r(tab * 100, 2), key))
        out += _distractors(ch, vals, key, mistakes)

        def truth(s):
            m = re.search(r'About ([\d.]+)\s*%', s)
            return D(m.group(1)) == key if m else None
        return out + _judge(ch, truth, 'P = %s (technology; table %s)' % (r4(tech), r4(tab)))

    if t == 'ch6_z_meaning':
        stem = stem_text(q, row, unit).replace('−', '-')
        m = re.search(r'z-score of\s*([+-]?)\s*(\d+(?:\.\d+)?)', stem)
        if not m:
            return [('ERROR', 'cannot-read-z', 'the calculator could not read the z-score in the stem.', stem[-100:])]
        z = D(m.group(2)) * (-1 if m.group(1) == '-' else 1)

        def truth(s):
            if z == 0:
                return _rules([(r'equals the mean', True), (r'\b0 (?:distance|points|minutes)|score is 0\b|is 0 minutes', F),
                               (r'0th percentile', F), (r'standard deviation must be zero', F)])(s)
            mm = re.search(r'(?:is|swam|scored) ([\w .]+?) standard deviations (above|below) the mean', s)
            if mm:
                n = word_num(mm.group(1))
                return None if n is None else (n == abs(z) and mm.group(2) == ('above' if z > 0 else 'below'))
            return _rules([(r'times (?:slower|faster|lower|higher|shorter|longer|less far|farther) than', F),
                           (r'(?:kilometers|points|minutes) (?:less|more) than', F),
                           (r'^Without knowing', F)])(s)
        return _judge(ch, truth, 'z = %s' % z)

    if t == 'ch6_left_interp':
        mu, sd, x = v('mu'), v('sd'), v('x')
        z = (x - mu) / sd
        tab, tech = table_left(z), phi(z)
        if r4(tech) != tab:
            out.append(('WARN', 'table-tech', 'the table and technology areas differ at 4 places.', '%s vs %s' % (tab, r4(tech))))
        pct = r(tab * 100, 1)
        limit = D(spec.get('limit', 1))
        if part == 0:
            def truth(s):
                m = re.match(r'^([\d.]+)\s*—\s*about ([\d.]+)% of years would finish below that level', s)
                if not m:
                    return None
                return D(m.group(1)) == tab and D(m.group(2)) == r(D(m.group(1)) * 100, 1)
            vals = [D(re.match(r'^([\d.]+)', s).group(1)) if re.match(r'^([\d.]+)', s) else None for s, _ in ch]
            out += _distractors(ch, vals, tab, {1 - tab: 'the area to the right', Decimal('0.5') - tab: 'the area between x and the mean',
                                                Decimal('0.5000'): 'the area left of the mean'})
            return out + _judge(ch, truth, 'P(X < %s) = %s' % (x, tab))
        risky = pct >= limit

        def truth(s):
            m = re.search(r'^Avoid this fund .*?a roughly ([\d.]+)% chance', s)
            if m:
                return risky and D(m.group(1)) == pct
            m = re.search(r'^Use this fund for the two-year goal, since a chance of ([\d.]+)% is low enough', s)
            if m:
                return (not risky) and D(m.group(1)) == pct
            # Ch6 walk B1 (Hala 2026-12-05): the share of years with a gain (above 0 %), and the share below x quoted
            # as a percent (the decimal read as a percent is a wrong share)
            m = re.search(r'^Use this fund for the two-year goal, since ([\d.]+)\s*% is the chance of a gain', s)
            if m:
                gain = {r((1 - table_left(-mu / sd)) * 100, 1), r((1 - phi(-mu / sd)) * 100, 1)}
                return (not risky) and D(m.group(1)) in gain
            m = re.search(r'^Use this fund for the two-year goal: only about ([\d.]+)\s*% of years finish below', s)
            if m:
                return (not risky) and D(m.group(1)) == pct
            return _rules([(r'^Use this fund freely', F), (r'^Wait and decide later', F)])(s)
        return out + _judge(ch, truth, '%s%% vs the %s%% limit' % (pct, limit))

    if t == 'ch6_cutoff_method':
        goal = txt(q, row, spec, 'goal').lower()
        pm = re.search(r'(\d+)\s*%', goal)
        pct = D(pm.group(1)) / 100 if pm else None
        kind = ('central' if re.search(r'middle|central', goal) else
                'low' if re.search(r'fastest|bottom|\blowest|shortest|quick', goal) else
                'high' if re.search(r'slowest|longest|highest|delayed', goal) else None)
        if kind is None or pct is None:
            return [('ERROR', 'cannot-read-goal', 'the calculator could not tell which part of the distribution the goal is.', goal)]

        def area_ok(m):
            return D(m.group(1)) == pct

        def truth(s):
            m = re.search(r'find the z-value for which ([\d.]+) lies to the left, then convert it to the wait-time threshold below which', s)
            if m:
                return kind == 'low' and area_ok(m)
            m = re.search(r'find the z-value for which ([\d.]+) lies to the right, then convert it to the wait-time threshold above which', s)
            if m:
                return kind == 'high' and area_ok(m)
            m = re.search(r'find the two z-values that enclose the middle ([\d.]+), then convert each', s)
            if m:
                return kind == 'central' and area_ok(m)
            return _rules([(r'treat [\d.]+ as (?:a|the) z-value', F), (r'single most common \(modal\)', F)])(s)
        return _judge(ch, truth, '%s %s' % (kind, pct))

    if t == 'ch6_cutoff':
        return _cutoff(q, row, spec, unit, part, ch)

    if t == 'ch6_sd_cutoff':
        s1, s2, pct = v('sd1'), v('sd2'), v('pct')
        hi = '1' if s1 > s2 else '2'
        if pct >= 50 or s1 == s2:
            out.append(('ERROR', 'setup', 'the top percentage must be under 50% and the two standard deviations different.', '%s %s %s' % (s1, s2, pct)))

        def truth(s):
            m = re.match(r'^Version (\d), because its larger standard deviation pushes the cutoff farther above the mean', s)
            if m:
                return m.group(1) == hi
            return _rules([(r'^Version \d, because a smaller standard deviation makes high scores rarer', F),
                           (r'^They are equal', F), (r'cannot be determined', F)])(s)
        return out + _judge(ch, truth, 'sigma %s vs %s, top %s%%' % (s1, s2, pct))

    if t == 'ch6_percentile_sym':
        stem = stem_text(q, row, unit)
        m = re.search(r'score at the ([\d.]+)(?:st|nd|rd|th)\b.*?with the score at the ([\d.]+)(?:st|nd|rd|th)\b', stem)
        if not m:
            return [('ERROR', 'cannot-read-percentiles', 'the calculator could not read the two percentiles.', stem[-150:])]
        p1, p2 = D(m.group(1)), D(m.group(2))
        mean, sd = D(spec.get('mu', 100)), D(spec.get('sd', 15))
        sym = p1 + p2 == 100
        low = mean + tech_inv(min(p1, p2) / 100) * sd
        if low <= 0:
            out.append(('ERROR', 'negative-score', 'the lower percentile score is not positive.', str(low)))

        def truth(s):
            return _rules([(r'^Each is the same number of IQ points from the mean', sym),
                           (r'is more IQ points above the mean than', not sym and max(p1, p2) + min(p1, p2) > 100),
                           (r'not enough information', F), (r'must be a negative number', F)])(s)
        return out + _judge(ch, truth, 'percentiles %s and %s' % (p1, p2))

    if t == 'ch6_central_change':
        old, new, mu, sd, n = v('old'), v('new'), v('mu'), v('sd'), v('n')
        zo, zn = table_inv((1 + old / 100) / 2), table_inv((1 + new / 100) / 2)
        if 'lo_old' in spec:
            got = [v(k) for k in ('lo_old', 'hi_old', 'lo_new', 'hi_new')]
            want = [r(mu - zo * sd, 1), r(mu + zo * sd, 1), r(mu - zn * sd, 1), r(mu + zn * sd, 1)]
            if got != want:
                out.append(('ERROR', 'bounds', 'the band boundaries are not mu -/+ z sigma with the table z.', '%s vs %s' % (got, want)))
        if 'out_old' in spec:
            got = [v('out_old'), v('out_new')]
            want = [n * (100 - old) / 100, n * (100 - new) / 100]
            if got != want:
                out.append(('ERROR', 'counts', 'the counts outside the band are not n times the share outside.', '%s vs %s' % (got, want)))
        wider = new > old
        rules = [[(r'^Both boundaries move farther from the mean, widening', wider),
                  (r'^Both boundaries move closer to the mean, narrowing', not wider),
                  (r'lower boundary moves while the upper boundary stays fixed', F), (r'boundaries do not change', F)],
                 [(r'^Fewer bottles are pulled, so inspection costs go down', wider),
                  (r'^More bottles are pulled, so inspection costs go up', not wider),
                  (r'number pulled does not change', F), (r'Every bottle is now pulled', F),
                  # a central band below 100 % always leaves bottles outside it (Ch6 walk 2026-12-05)
                  (r'^No bottles are pulled', new >= 100)]]
        return out + _judge(ch, _rules(rules[part]), 'central %s%% -> %s%%' % (old, new))

    if t == 'ch6_z_not_converted':
        pct, zs = v('pct'), v('z')
        z = table_inv(pct / 100)
        if abs(zs) != abs(z):
            out.append(('ERROR', 'z-value', 'the z-score in the student work is not the table z for the area.', '%s vs %s' % (zs, z)))
        stem = stem_text(q, row, unit).replace('−', '-')
        m = re.search(r'cutoff temperature is\s*(-)?\s*([\d.]+)', stem)
        if not m or D(m.group(2)) != abs(z):
            out.append(('ERROR', 'student-work', 'the quoted cutoff is not the unconverted z-score.', m.group(0) if m else stem[-80:]))
        if 'cut' in spec:   # 6.4 walk T1 (Hala 2026-12-05): the corrected cutoff the Solution shows
            mu, sd = v('mu'), v('sd')
            right = r(mu + z * sd, 2)
            if v('cut') != right:
                out.append(('ERROR', 'cells', 'the stored correct cutoff does not follow from the table z, the mean and sigma.', '%s vs %s' % (v('cut'), right)))
            tech = r(mu + tech_inv(pct / 100) * sd, 2)
            if tech != right:
                out.append(('WARN', 'table-tech', 'the table and technology cutoffs round to different values.', '%s vs %s' % (right, tech)))
        rules = [(r'still needs to be converted to a temperature', True), (r'^There is no error', F),
                 (r'area should be reported as the cutoff', F), (r'should be positive before it is used', F)]
        return out + _judge(ch, _rules(rules), 'z = %s left unconverted' % z)

    if t == 'ch6_central_one_tail':
        pct, zs, mu, sd = v('pct'), v('zs'), v('mu'), v('sd')
        z_used = table_inv(pct / 100)
        z_right = table_inv((1 + pct / 100) / 2)
        if zs != z_used:
            out.append(('ERROR', 'z-value', 'the student z-score is not the table z with the whole central area to its left.', '%s vs %s' % (zs, z_used)))
        if 'lo' in spec and (v('lo') != r(mu - zs * sd, 2) or v('hi') != r(mu + zs * sd, 2)):
            out.append(('ERROR', 'range', 'the student range is not mu -/+ z sigma.', '%s %s' % (v('lo'), v('hi'))))
        if 'clo' in spec:   # 6.4 walk T1 (Hala 2026-12-05): the correct range the Solution shows
            want = (r(mu - z_right * sd, 2), r(mu + z_right * sd, 2))
            if (v('clo'), v('chi')) != want:
                out.append(('ERROR', 'cells', 'the stored correct range is not mu -/+ z sigma with the table z.', '%s %s vs %s' % (v('clo'), v('chi'), want)))
            zt = tech_inv((1 + pct / 100) / 2)
            tech = (r(mu - zt * sd, 2), r(mu + zt * sd, 2))
            if tech != want:
                out.append(('WARN', 'table-tech', 'the table and technology ranges round to different values.', '%s vs %s' % (want, tech)))
        rules = [(r'leftover area must be split between two tails, so the z-score is too small', zs < z_right),
                 (r'^There is no error', zs == z_right), (r'mean should be excluded', F),
                 (r'standard deviation should be doubled', F)]
        return out + _judge(ch, _rules(rules), 'z used %s, correct %s' % (zs, z_right))

    if t == 'ch6_binom_normal':
        return _binom(q, row, spec, part, ch)
    return None


# --- shared choice checks ---------------------------------------------------------------------

def _nearest(ch, vals, routes, what):
    """Every legitimate route's value must be closest to the keyed choice (a student who works it by the table or by
    technology finds the key among the choices, nearer than any distractor)."""
    out = []
    keyed = [v for (s, k), v in zip(ch, vals) if k and v is not None]
    if not keyed:
        return out
    for rv in routes:
        best = min((abs(v - rv), i) for i, v in enumerate(vals) if v is not None)
        if not ch[best[1]][1]:
            out.append(('ERROR', 'route-picks-distractor', 'a legitimate route lands nearest a wrong choice (%s).' % what,
                        '%s -> %s' % (rv, ch[best[1]][0])))
    return out


def _distractors(ch, vals, key, mistakes):
    """Each numeric distractor must be one of the listed real mistakes, and no two the same."""
    out, seen = [], set()
    for (s, keyed), v in zip(ch, vals):
        if keyed or v is None:
            continue
        if v in seen:
            out.append(('ERROR', 'distractor-repeat', 'two distractors show the same value.', s))
        seen.add(v)
        if v == key:
            continue
        if not any(v == m for m in mistakes):
            out.append(('ERROR', 'distractor-unexplained', 'a distractor matches no known mistake (%s).'
                        % ', '.join(sorted(set(mistakes.values()))), s))
    return out


def _cutoff(q, row, spec, unit, part, ch):
    v = lambda k: val(q, row, spec, k)
    mu, sd, pct = v('mu'), v('sd'), v('pct') / 100
    upper = spec['tail'] == 'upper'
    u = spec.get('unit', '1')
    left_area = 1 - pct if upper else pct
    z_tab, z_tech = table_inv(left_area), tech_inv(left_area)
    cut_tab, cut_tech = mu + z_tab * sd, mu + z_tech * sd
    key = to_unit(cut_tab, u)
    out = []
    if to_unit(cut_tech, u) != key:
        out.append(('ERROR', 'table-tech-differ', 'the table and technology cutoffs round to different values.',
                    '%s vs %s' % (key, to_unit(cut_tech, u))))
    if part == 0:
        half = 1 - pct / 2 if upper else pct / 2
        mistakes = {}
        for z, how in ((z_tab, 'table'), (z_tech, 'technology')):
            mistakes[to_unit(mu - z * sd, u)] = 'the sign of z dropped'
            mistakes[to_unit(mu + z, u)] = 'z added to the mean without sigma'
        for z in (table_inv(half), tech_inv(half)):
            mistakes[to_unit(mu + z * sd, u)] = 'the area split between two tails'
        vals = [(nums(s.replace('$', ' ')) or [None])[0] for s, _ in ch]
        out += _distractors(ch, vals, key, mistakes)
        out += _nearest(ch, vals, [cut_tab, cut_tech], 'unrounded cutoffs %s / %s' % (r(cut_tab, 4), r(cut_tech, 4)))
        return out + _judge(ch, lambda s: (lambda n: None if not n else n[0] == key)(nums(s.replace('$', ' '))),
                            'cutoff %s (z %s)' % (key, z_tab))
    text = _clean(render_safe(q, unit.get('questionStatement') or '', row)).replace('−', '-')
    m = re.search(r'z-score of\s*(-?\s*\d+(?:\.\d+)?)', text)
    if not m:
        return [('ERROR', 'cannot-read-z', 'the calculator could not read the z-score in Part 2.', text[-100:])]
    zq = D(m.group(1).replace(' ', ''))
    xq = mu + zq * sd
    sides = {('above' if xq > c else 'below') for c in (cut_tab, cut_tech, key)}
    if len(sides) > 1:
        out.append(('ERROR', 'decision-on-edge', 'the converted value is on different sides of the rounded and unrounded '
                    'cutoffs, so the decision depends on rounding.', '%s vs %s' % (r(xq, 3), key)))
    side = 'above' if xq > key else 'below'
    act = {'above': spec['act_above'], 'below': spec['act_below']}

    def truth(s):
        # 'Do not sign this recruit' (6.4.CQ3, Ch6 walk 2026-12-05) beside 'Pass on this ...'
        mm = re.match(r'^((?:Do not )?\w+(?: on)?) this .*?, since the converted [\w -]+ is (above|at or below|below) the cutoff', s)
        if mm:
            said = 'above' if mm.group(2) == 'above' else 'below'
            return said == side and re.fullmatch(act[said], mm.group(1)) is not None
        return _rules([(r'every (?:order|applicant|patient|recruit)', F), (r'^Compare the z-score', F),
                       (r'cannot be decided from a z-score alone', F)])(s)
    return out + _judge(ch, truth, 'x = %s is %s the cutoff %s' % (r(xq, 3), side, key))


def _binom(q, row, spec, part, ch):
    v = lambda k: val(q, row, spec, k)
    n, p, k = int(v('n')), v('p'), int(v('k'))
    mu = n * p
    var = mu * (1 - p)
    sd = var.sqrt()
    zc = (k - Decimal('0.5') - mu) / sd
    tech, table = 1 - phi(zc), 1 - table_left(zc)
    exact = 1 - sum(Decimal(math.comb(n, j)) * p ** j * (1 - p) ** (n - j) for j in range(k))
    out = []
    if 'exact' in spec and v('exact') != r4(exact):
        out.append(('ERROR', 'exact', 'the exact binomial value is not P(X >= k).', '%s vs %s' % (v('exact'), r4(exact))))
    if part == 0:
        vals = [(nums(s) or [None])[0] for s, _ in ch]
        names = {}
        for lab, z in (('no continuity correction', (k - mu) / sd), ('boundary moved up by 0.5', (k + Decimal('0.5') - mu) / sd),
                       ('the variance in place of sigma', (k - Decimal('0.5') - mu) / var)):
            names[r4(1 - phi(z))] = lab
            names[r4(1 - table_left(z))] = lab
        out += _distractors(ch, vals, r4(tech), names)
        out += _nearest(ch, vals, [tech, table], 'technology %s, table %s' % (r4(tech), r4(table)))
        return out + _judge(ch, lambda s: (lambda x: None if not x else x[0] == r4(tech))(nums(s)),
                            'approximation %s (technology; table %s)' % (r4(tech), r4(table)))
    stem = _clean(render_safe(q, q.steps[part].get('questionStatement') or '', row))
    m = re.search(r'exact binomial probability is P\(X\s*≥\s*\d+\)\s*=\s*([\d.]+)', stem)
    if m and D(m.group(1)) != r4(exact):
        out.append(('ERROR', 'exact-shown', 'the exact probability in Part 2 is not P(X >= k).', '%s vs %s' % (m.group(1), r4(exact))))
    a = r4(tech)

    def truth(s):
        return _rules([(r'smaller than the exact', a < r4(exact)), (r'larger than the exact', a > r4(exact)),
                       (r'about the same size', abs(a - r4(exact)) < Decimal('0.005')),
                       (r'should be discarded', F)])(s)
    return out + _judge(ch, truth, 'approx %s vs exact %s' % (a, r4(exact)))


# --- 21 questions added 2026-11-30 ------------------------------------------------------------

BLANKS = re.compile('[⁡⁢⁣  ]')
HALF = Decimal('0.5')


def _text(q, row, raw):
    return _clean(BLANKS.sub(' ', render_safe(q, raw or '', row).replace('█', ' '))).replace('−', '-')


def _whole(q, row, unit=None):
    """Header, statement and (for a part) its question; the part repeats the stem when there is no separate one."""
    out = []
    for raw in (q.d.get('questionHeader'), q.d.get('questionStatement'), (unit or {}).get('questionStatement')):
        t = _text(q, row, raw)
        if t and t not in ' '.join(out):
            out.append(t)
    return ' '.join(out)


def _has(text, n):
    """The number n is shown in the text (12 and 12.0 are the same number)."""
    return any(x == D(n) for x in nums(text))


def _desc(svg):
    return _clean(re.sub(r'<[^>]+>', ' ', ' '.join(re.findall(r'class="sr-only"[^>]*>(.*?)</div>', svg, re.S))))


def _three(q, row, spec, ch):
    """6.1.CQ3 (mc 'spread': same centre, one fund wider or narrower) and 6.1.CQ4 (mc 'center': same spread,
    one drug centred higher or lower). Everything is measured on the three drawn curves."""
    svg = str(cell(q, row, spec, 'graph') or '')
    cv = _curves(svg)
    names = [txt(q, row, spec, k) for k in ('a', 'b', 'c')]
    if any(n not in cv for n in names):
        return [('ERROR', 'cannot-read-graph', 'the calculator could not find all three curves in the legend.', ', '.join(names))]
    out = []
    (xa, wa, _), oth = cv[names[0]], [cv[n] for n in names[1:]]

    def rel(me, others, tol):
        return ('higher' if all(me - v > tol for v in others) else 'lower' if all(v - me > tol for v in others) else
                'same' if all(abs(me - v) <= tol for v in others) else 'between')
    pos, wid = rel(xa, [o[0] for o in oth], 5), rel(wa, [o[1] for o in oth], 5)
    desc = _desc(svg)
    if spec['mc'] == 'spread':
        if pos != 'same':
            out.append(('ERROR', 'graph-centre', 'the stem says the three curves are centred at the same value, but they are not.', pos))
        m = re.search(re.escape(names[0]) + r' is the (widest|narrowest)', desc)
        if not m or m.group(1) != {'higher': 'widest', 'lower': 'narrowest'}.get(wid):
            out.append(('ERROR', 'graph-desc', 'the graph description does not match the curves drawn.', desc[:160]))

        def truth(s):
            m = re.match(r"^(.+?)'s annual return (varies more widely|is more consistent) from year to year than the other two funds", s)
            if m:
                return m.group(1) == names[0] and wid == ('higher' if 'widely' in m.group(2) else 'lower')
            m = re.match(r'^(.+?) earns a (higher|lower) average annual return than the other two funds', s)
            if m:
                return m.group(1) == names[0] and m.group(2) == pos
            # 6.1.CQ2: the same question with drugs
            m = re.match(r"^Patients' responses to (.+?) (vary more widely|are more consistent) than their responses to the other two drugs", s)
            if m:
                return m.group(1) == names[0] and wid == ('higher' if 'widely' in m.group(2) else 'lower')
            # Ch6 walk 2026-12-05: 'are less consistent' (the wider curve) replaces 'vary more widely'
            m = re.match(r"^Patients' responses to (.+?) are (less|more) consistent than their responses to the other two drugs", s)
            if m:
                return m.group(1) == names[0] and wid == ('higher' if m.group(2) == 'less' else 'lower')
            m = re.match(r'^(.+?) lowers blood pressure by a (greater|smaller) average amount than the other two drugs', s)
            if m:
                return m.group(1) == names[0] and pos == ('higher' if m.group(2) == 'greater' else 'lower')
            return F if re.search(r'has been tracked over a larger number of years|was given to a larger number of patients', s) else None
        return out + _judge(ch, truth, '%s spread %s, centre %s' % (names[0], wid, pos))
    if wid != 'same':
        out.append(('ERROR', 'graph-spread', 'the stem says the three curves have the same spread, but their widths differ.', wid))
    m = re.search(re.escape(names[0]) + r' is centered at the (largest|smallest) value', desc)
    if not m or m.group(1) != {'higher': 'largest', 'lower': 'smallest'}.get(pos):
        out.append(('ERROR', 'graph-desc', 'the graph description does not match the curves drawn.', desc[:160]))

    def truth(s):
        m = re.match(r'^(.+?) lowers blood pressure by a (greater|smaller) average amount than the other two drugs', s)
        if m:
            return m.group(1) == names[0] and pos == ('higher' if m.group(2) == 'greater' else 'lower')
        m = re.match(r"^Patients' responses to (.+?) vary (more|less) than their responses to the other two drugs", s)
        if m:
            return m.group(1) == names[0] and wid == ('higher' if m.group(2) == 'more' else 'lower')
        return F if re.search(r'was given to a larger number of patients', s) else None
    return out + _judge(ch, truth, '%s centre %s, spread %s' % (names[0], pos, wid))


def _two_drugs(q, row, spec, ch):
    """6.1.CQ6: centre and consistency of drug B against drug A, read from the two curves drawn."""
    svg = str(cell(q, row, spec, 'graph') or '')
    cv = _curves(svg)
    a, b = txt(q, row, spec, 'a'), txt(q, row, spec, 'b')
    if a not in cv or b not in cv:
        return [('ERROR', 'cannot-read-graph', 'the calculator could not find both curves in the graph legend.', '%s %s' % (a, b))]
    out = []
    (xa, wa, ha), (xb, wb, hb) = cv[a], cv[b]
    mean, wid = _rel(xb, xa, 5), _rel(wb, wa, 5)
    if wid != 'same' and (ha > hb) != (wa < wb):
        out.append(('ERROR', 'curve-heights', 'the taller curve is not the narrower one.', '%s/%s' % (a, b)))
    desc = _desc(svg)
    m = re.search(re.escape(b) + r' is centered to the (right|left) of ' + re.escape(a) + r' and is (wider|narrower)', desc)
    if not m or (m.group(1), m.group(2)) != ({'higher': 'right', 'lower': 'left'}.get(mean), {'higher': 'wider', 'lower': 'narrower'}.get(wid)):
        out.append(('ERROR', 'graph-desc', 'the graph description does not match the curves drawn.', desc[:160]))

    def truth(s):
        m = re.match(r'^%s lowers blood pressure by a (greater|smaller) average amount than %s, ' % (re.escape(b), re.escape(a)), s)
        m0 = re.match(r'^%s and %s lower blood pressure by the same average amount, ' % (re.escape(b), re.escape(a)), s)
        if m:
            ok = mean == ('higher' if m.group(1) == 'greater' else 'lower')
        elif m0:
            ok = mean == 'same'
        else:
            return None
        rest = s[(m or m0).end():]
        if re.match(r'and the two drugs are equally consistent', rest):
            return ok and wid == 'same'
        # 'less consistent' is the wider curve
        m2 = re.match(r"(?:but|and) (?:its|%s's) effect is (less|more) consistent than %s's" % (re.escape(b), re.escape(a)), rest)
        return None if not m2 else ok and wid == ('higher' if m2.group(1) == 'less' else 'lower')
    return out + _judge(ch, truth, '%s vs %s: mean %s, spread %s' % (b, a, mean, wid))


def _shaded_area(q, row, spec, unit, ch):
    """6.1.RD2: the shaded region and its area measured on the drawn curve (sigma from the curve's height at every
    point), so neither the stored area nor the percent column is taken on trust."""
    svg = str(cell(q, row, spec, 'graph') or '')
    paths = re.findall(r'<path d="(M [^"]+)" fill="([^"]+)" stroke="([^"]+)"', svg)

    def pts(p):
        return [tuple(map(float, t.split(','))) for t in re.findall(r'-?[\d.]+,-?[\d.]+', p)]
    curve = [pts(p) for p, f, s in paths if f == 'none']
    shade = [pts(p) for p, f, s in paths if f != 'none' and s == 'none']
    base = re.search(r'<line x1="[\d.]+" y1="([\d.]+)" x2="[\d.]+" y2="\1" stroke="#333"', svg)
    if len(curve) != 1 or len(shade) != 1 or not base:
        return [('ERROR', 'cannot-read-graph', 'the calculator could not find the curve and one shaded region.', '%d %d' % (len(curve), len(shade)))]
    y0, c, sh = float(base.group(1)), curve[0], shade[0]
    peak = min(c, key=lambda p: p[1])
    top = y0 - peak[1]
    centre = sum(p[0] * (y0 - p[1]) for p in c) / sum(y0 - p[1] for p in c)
    ds = sorted(abs(x - centre) / math.sqrt(-2 * math.log((y0 - y) / top)) for x, y in c if 0.1 < (y0 - y) / top < 0.9)
    sig = ds[len(ds) // 2]
    xs = [p[0] for p in sh]
    right = abs(max(xs) - max(p[0] for p in c)) < 3
    left = abs(min(xs) - min(p[0] for p in c)) < 3
    if right == left:
        return [('ERROR', 'cannot-read-graph', 'the shaded region is not one tail of the curve.', '%s-%s' % (min(xs), max(xs)))]
    edge = min(xs) if right else max(xs)
    z = r2(D(repr((edge - centre) / sig)))
    out = []
    marks = [D(v) for v in re.findall(r'<mn>([\d.]+)</mn>', svg)]
    desc = re.search(r'A normal curve with mean ([\d.]+); the region to the (right|left) of ([\d.]+) is shaded', svg)
    if not desc:
        # Elite's description form (6.1 walk A26, Hala 2026-12-05): 'A dashed vertical line marks the mean at 520 ...
        # The area under the curve to the right of 630 is shaded light blue.'
        desc = re.search(r'marks the mean at ([\d.]+)\b.*?The area under the curve to the (right|left) of ([\d.]+) is shaded', svg, re.S)
    x = val(q, row, spec, 'x')
    if not desc or len(marks) != 2 or D(desc.group(1)) != marks[0] or D(desc.group(3)) != marks[1] or marks[1] != x \
            or (desc.group(2) == 'right') != right:
        out.append(('ERROR', 'graph-desc', 'the axis labels, the description and the shaded region do not agree.', '%s %s' % (marks, desc and desc.group(0))))
    m = re.search(r'shaded area\s*=\s*([\d.]+)', _whole(q, row, unit))
    if not m:
        return out + [('ERROR', 'cannot-read-area', 'the calculator could not read the shaded area in the stem.', '')]
    area = D(m.group(1))
    # drawing grid: the edge and sigma are known to about 0.03 of a standard deviation
    near = [table_left(z + Decimal(i) / 100) for i in range(-3, 4)]
    if area not in [(1 - a) if right else a for a in near]:
        out.append(('ERROR', 'area-drawn', 'the area labelled is not the area of the region drawn.', '%s, drawn z %s' % (area, z)))

    def truth(s):
        m = re.match(r'^About ([\d.]+)\s*% of these scores are (greater|less) than ([\d.]+?)\.?$', s)
        return None if not m else (D(m.group(1)) == area * 100 and (m.group(2) == 'greater') == right and D(m.group(3)) == marks[-1])
    for s, k in ch:
        m = re.match(r'^About ([\d.]+)', s)
        if m and not k and D(m.group(1)) not in (area * 100, area, (1 - area) * 100):
            out.append(('ERROR', 'distractor-unexplained', 'a distractor matches no known mistake (the decimal called a percent, the other side).', s))
    return out + _judge(ch, truth, 'shaded %s of %s, area %s (drawn z %s)' % ('right' if right else 'left', marks[-1], area, z))


def _z_reading(q, row, spec, unit, ch):
    """6.2.CQ3 to CQ6: the z-score in the stem (size cell and sign cell) read in words."""
    stem = _whole(q, row, unit)
    m = re.search(r'corresponds to z\s*=\s*(-)?\s*(\d+\.\d+)', stem)
    if not m:
        return [('ERROR', 'cannot-read-z', 'the calculator could not read the z-score in the stem.', stem[-120:])]
    z = D(m.group(2)) * (-1 if m.group(1) else 1)
    out = []
    # a name cell may hold inline math ('<math><mn>40</mn></math>-yard dash time'): compare what is shown
    # a name in the house screen-reader form (<span aria-hidden>VO2</span><span class="sr-only">V O 2</span>)
    # reads as the visible text, as the rendered choice shows it (6.2.CQ3 v3, Ch6 walk 2026-12-05)
    subj, what, unit_w = (_clean(re.sub(r'<[^>]+>', '', re.sub(r'<span class="sr-only">.*?</span>', '', str(cell(q, row, spec, k) or ''))))
                          for k in ('who', 'what', 'unit'))
    if abs(z) != val(q, row, spec, 'size') or z == 0 or r2(z) != z:
        out.append(('ERROR', 'z-cells', 'the z-score shown is not the one in the cells, is zero, or is not to 2 places.', str(z)))
    side = 'above' if z > 0 else 'below'

    def truth(s):
        m = re.match(r"^%s's %s is ([\d.]+) (.+?) (above|below) the mean\.?$" % (re.escape(subj), re.escape(what)), s)
        if m:
            if m.group(2) not in ('standard deviations', unit_w):
                return None
            return D(m.group(1)) == abs(z) and m.group(2) == 'standard deviations' and m.group(3) == side
        return F if re.search(r'times as large as the mean', s) else None
    return out + _judge(ch, truth, 'z = %s' % z)


def _z_order(q, row, spec, unit, part, ch):
    """6.2.CQ7: the z-score was worked out as (mu - x) / sigma."""
    mu, sd, x = (val(q, row, spec, k) for k in ('mu', 'sd', 'x'))
    stem = _whole(q, row)
    m = re.search(r'=\s*\(\s*(\d[\d.]*)\s*-\s*(\d[\d.]*)\s+(?:/\s*)?(\d[\d.]*)\s*\)\s*=\s*(-)?\s*(\d+\.\d+)', stem)
    if not m:
        return [('ERROR', 'cannot-read-work', 'the calculator could not read the work in the stem.', stem[-120:])]
    first, second, below = (D(m.group(i)) for i in (1, 2, 3))
    shown = D(m.group(5)) * (-1 if m.group(4) else 1)
    z = (x - mu) / sd
    out = []
    if r2((first - second) / below) != shown:
        out.append(('ERROR', 'student-work', 'the z-score shown does not follow from the work shown.', m.group(0)))
    if shown == r2(z) or r2(abs(z)) != val(q, row, spec, 'size'):
        out.append(('ERROR', 'z-cells', 'the work shows no error, or the size cell is not |z|.', '%s vs %s' % (shown, r2(z))))
    if part == 0:
        rules = [(r'mean and the value were subtracted in the wrong order', (first, second, below) == (mu, x, sd)),
                 (r'^The calculation is correct', shown == r2(z)),
                 (r'divided by the variance instead', F),
                 (r"mean and the standard deviation were used in each other's places", below == mu)]
        return out + _judge(ch, _rules(rules), 'shown %s, z = %s' % (shown, r2(z)))
    rules = [(r'^The reading would be called below average', z > 0 > shown),
             (r'no real effect', shown == r2(z)),
             (r'^A below-average reading would look unusually high', z < 0 < shown),
             (r'still be classified the same way', (z > 0) == (shown > 0))]
    return out + _judge(ch, _rules(rules), 'reported %s, correct %s' % (shown, r2(z)))


def _left_for_right(q, row, spec, unit, part, ch):
    """6.2.CQ8: P(X > limit) reported as the table area to the left."""
    mu, sd, x = (val(q, row, spec, k) for k in ('mu', 'sd', 'x'))
    z = (x - mu) / sd
    left, right, rtech = table_left(z), 1 - table_left(z), r4(1 - phi(z))
    out = []
    stem = _whole(q, row)
    m = re.search(r'found z\s*=\s*(-)?\s*(\d+\.\d+), looked up .*? reported the probability of exceeding the limit as (\d\.\d+)', stem)
    if not m:
        return [('ERROR', 'cannot-read-work', 'the calculator could not read the z-score and the reported area in the stem.', stem[-200:])]
    zs, rep = D(m.group(2)) * (-1 if m.group(1) else 1), D(m.group(3))
    # 'above a screening limit of' since the Ch6 walk (2026-12-05)
    if not re.search(r'above (?:the safety|a screening) limit of', stem) or not all(_has(stem, n) for n in (mu, sd, x)):
        out.append(('ERROR', 'stem-cells', 'the stem does not ask for the area above the limit with these numbers.', stem[:160]))
    if zs != r2(z) or r2(z) != z:
        out.append(('ERROR', 'z-cells', 'the z-score in the stem is not (x - mu) / sigma at 2 places.', '%s vs %s' % (zs, z)))
    if val(q, row, spec, 'left') != left or val(q, row, spec, 'right') != right:
        out.append(('ERROR', 'areas', 'a stored area is not the table area.', '%s %s' % (left, right)))
    if val(q, row, spec, 'zrow') + val(q, row, spec, 'zcol') != abs(r2(z)):
        out.append(('ERROR', 'table-cell', 'the table row and column do not give the z-score.', str(z)))
    if rtech != right:
        out.append(('WARN', 'table-tech', 'the table and technology areas differ at 4 places.', '%s vs %s' % (right, rtech)))
    correct = rep in (right, rtech)
    if part == 0:
        rules = [(r'table value is the area to the left of z, not the area to the right', rep == left != right),
                 (r'^The calculation is correct', correct),
                 (r'negative z-score cannot be used', F),
                 # z = (x - mu) / sigma (BEG3 6.2): dividing by the variance is never the fix (Ch6 walk 2026-12-05)
                 (r'should have been divided by the variance', F),
                 (r'subtracted from one-half', abs(HALF - rep) in (right, rtech))]
        return out + _judge(ch, _rules(rules), 'reported %s, left %s, right %s' % (rep, left, right))
    rules = [(r'^The share over the limit is understated', rep < right and not correct), (r'makes no real difference', correct),
             (r'^The share over the limit is overstated', rep > right and not correct), (r'reported proportion stays correct', correct)]
    return out + _judge(ch, _rules(rules), 'reported %s, correct %s' % (rep, right))


def _prob_interp(q, row, spec, unit, part, ch):
    """6.3.CQ4 to CQ7: the probability (table and technology worked separately), its percent, the decision."""
    def v(k):
        return val(q, row, spec, k)
    mu, sd, side = v('mu'), v('sd'), spec['side']
    if side == 'between':
        want = (v('lo'), v('hi'))
        z1, z2 = ((x - mu) / sd for x in want)
        ta, tb, ea, eb = table_left(z1), table_left(z2), phi(z1), phi(z2)
        tab, tech = tb - ta, eb - ea
        mist = {'the upper area alone': (tb, eb), 'the lower area alone': (ta, ea), 'the area outside': (1 - tab, 1 - tech)}
        ask = r'between (\d+(?:\.\d+)?) and (\d+(?:\.\d+)?)'
    else:
        want = (v('x'),)
        z1 = (want[0] - mu) / sd
        tl, el = table_left(z1), phi(z1)
        tab, tech = (1 - tl, 1 - el) if side == 'right' else (tl, el)
        mist = {'the other side': (1 - tab, 1 - tech), 'the area between the mean and x': (abs(HALF - tab), abs(HALF - tech))}
        if side == 'right':
            mist['both tails'] = (2 * tab, 2 * tech)
        else:
            mist['the area left of the mean'] = (HALF, HALF)
        ask = ('greater' if side == 'right' else 'less') + r' than (\d+(?:\.\d+)?)'
    tab_full = tab
    # 6.3 walk T1 (Hala 2026-12-05): a question may show its areas to fewer than 4 places (6.3.RD2: 3)
    places = int(spec.get('places', 4))
    rp = (lambda x: D(x).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))
    if places != 4:
        tab, mist = rp(tab), {n: (rp(t), e) for n, (t, e) in mist.items()}
    out = []
    p1 = _text(q, row, q.steps[0].get('questionStatement'))
    m = re.search(r'Find the probability that .*? is ' + ask, p1)
    if not m or tuple(D(g) for g in m.groups()) != want:
        out.append(('ERROR', 'stem-cells', 'Part 1 does not ask for the probability the cells give.', p1[-140:]))
    # 6.3.RD2: 'RHR has a mean of 65.5 bpm and a standard deviation of 7.7 bpm'
    m = re.search(r'(?:with|has) a mean of (\d+(?:\.\d+)?)\b.*?standard deviation of (\d+(?:\.\d+)?)', _whole(q, row))
    if not m or (D(m.group(1)), D(m.group(2))) != (mu, sd):
        out.append(('ERROR', 'stem-cells', 'the mean or standard deviation in the stem is not the one in the cells.', m.group(0)[-80:] if m else ''))
    if 'hours' in spec and v('hours') * 60 + v('minutes') != want[0]:
        out.append(('ERROR', 'hours-minutes', 'the hours and minutes do not give the boundary.', ''))
    tech4 = r4(tech) if places == 4 else rp(tech)
    if tech4 != tab:
        out.append(('WARN', 'table-tech', 'the table and technology probabilities differ at %d places.' % places, '%s vs %s' % (tab, tech4)))
    pcts = {r(tab_full * 100, 1), r(tech * 100, 1)}
    if len(pcts) > 1:
        out.append(('WARN', 'table-tech-percent', 'the percent from the table area and from the unrounded technology area differ.', str(sorted(pcts))))
    if part == 0:
        form = r'^(\d\.\d+)\s*—\s*about ([\d.]+)\s*% of ' + spec['phrase']
        vals = []
        for s, keyed in ch:
            m = re.match(form, s)
            vals.append(D(m.group(1)) if m else None)
            if not m:
                continue
            a, pc = D(m.group(1)), D(m.group(2))
            if pc != r(a * 100, 1):
                out.append(('ERROR', 'percent-shown', 'the percent in a choice is not its probability to 1 decimal place.', s))
            if keyed:
                continue
            hit = [n for n, (t, e) in mist.items() if a == t]
            if not hit:
                out.append(('ERROR', 'distractor-unexplained', 'a distractor matches no known mistake (%s).' % ', '.join(sorted(mist)), s))
                continue
            e = mist[hit[0]][1]
            if (r4(e) if places == 4 else rp(e)) != a:
                out.append(('WARN', 'distractor-table-tech', 'a distractor differs by technology at 4 places (%s).' % hit[0], '%s vs %s' % (a, r4(e))))
            elif r(e * 100, 1) != pc:
                out.append(('WARN', 'distractor-percent', 'the percent of a distractor differs by technology (%s).' % hit[0], '%s vs %s' % (pc, r(e * 100, 1))))
        out += _nearest(ch, vals, [tab, tech], 'table %s, technology %s' % (tab, tech4))
        seen = [x for x in vals if x is not None]
        if len(set(seen)) != len(seen):
            out.append(('ERROR', 'distractor-repeat', 'two choices show the same probability.', ', '.join(map(str, seen))))

        def truth(s):
            m = re.match(form, s)
            return None if not m else (D(m.group(1)) in (tab, tech4) and D(m.group(2)) in pcts)
        return out + _judge(ch, truth, 'P = %s (table), %s (technology)' % (tab, tech4))

    # the decision choices: the percent and the facts they state are judged; whether a share is "small" is a reading
    def pc(m):
        return D(m.group(1)) in pcts
    # Ch6 walk B1 (Hala 2026-12-05): Part 2 states its cutoff ("only if fewer than 10 % of orders ..."); each choice is
    # judged on the action the cutoff gives, the share it quotes (the event, or its complement where it says so)
    # and the limit it names
    p2 = _text(q, row, (unit or {}).get('questionStatement'))
    ml = re.search(r'([\d.]+)\s*%', p2)
    L = D(ml.group(1)) if ml else None
    comp = {r((1 - tab_full) * 100, 1), r((1 - tech) * 100, 1)}
    share = r(tab_full * 100, 1)

    def below_limit():
        return L is not None and all(x < L for x in pcts)

    def above_limit():
        return L is not None and all(x > L for x in pcts)

    def is_pc(g):
        return D(g) in pcts

    def is_comp(g):
        return D(g) in comp

    def lim(g):
        return L is not None and D(g) == L
    if side == 'between':
        lo_pcts = {r(table_left(z1) * 100, 1), r(phi(z1) * 100, 1)}
    new = {
        'orders': [(r'^Run it: about ([\d.]+)\s*% of orders would be refunded, (?:far )?below \D*?([\d.]+)\s*% limit',
                    lambda m: is_pc(m.group(1)) and lim(m.group(2)) and below_limit()),
                   (r'^Cancel it: about ([\d.]+)\s*% of orders would arrive on time', lambda m: is_comp(m.group(1)) and not below_limit()),
                   (r'no order would ever be refunded', tab_full == 0)],
        'sessions': [(r'^Fund the upgrade: about ([\d.]+)\s*% of sessions take longer than (\d+(?:\.\d+)?) seconds, above the ([\d.]+)\s*% limit',
                      lambda m: is_pc(m.group(1)) and D(m.group(2)) == want[0] and lim(m.group(3)) and above_limit()),
                     (r'^Skip the upgrade: about ([\d.]+)\s*% of sessions load within', lambda m: is_comp(m.group(1)) and not above_limit()),
                     (r'^Skip the upgrade: only about ([\d.]+)\s*% of sessions take longer than (\d+(?:\.\d+)?) seconds, below ([\d.]+)\s*%',
                      lambda m: is_pc(m.group(1)) and lim(m.group(3)) and not above_limit()),
                     # the stem says many users abandon, not all: "will surely abandon" is never supported
                     (r'users will surely abandon', F)],
        # no cutoff stated: "most could benefit" is the in-range share below one half
        'students': [(r'^Skip the campaign: about ([\d.]+)\s*% of students sleep outside the recommended range, so most are fine',
                      lambda m: is_comp(m.group(1)) and tab_full > HALF),
                     (r'^Launch it: about ([\d.]+)\s*% of students sleep less than ([\d.]+) hours',
                      lambda m: side == 'between' and D(m.group(2)) == want[0] and D(m.group(1)) in lo_pcts and tab_full < HALF)],
        'runners': [(r'^Advise more training: only about ([\d.]+)\s*% of these runners beat the standard, below ([\d.]+)\s*%',
                     lambda m: is_pc(m.group(1)) and lim(m.group(2)) and below_limit()),
                    (r'^Advise them to register now: about ([\d.]+)\s*% of these runners finish slower than the standard',
                     lambda m: is_comp(m.group(1)) and not below_limit()),
                    (r'no runner in this group can beat the standard', tab_full == 0)],
        # 6.3.CQ3 (6.3 walk T1): the share is planned for; only the in-range share is the counseling share
        'patients': [(r'^Plan counseling for about ([\d.]+)\s*% of patients, the share expected in the Elevated range', lambda m: is_pc(m.group(1))),
                     # Part 2 says the program is only for readings in the Elevated range
                     (r'^Plan counseling for about ([\d.]+)\s*% of patients, the share expected above the Elevated range',
                      F if 'only for patients whose readings are in the Elevated range' in p2 else None),
                     # the stem gives no number of patients, so a count of patients cannot follow from the probability
                     (r'^Plan counseling for about [\d.]+ patients, the number expected', F)],
        # 6.3.RD2 (6.3 walk T1): healthy users above the threshold get a false alert
        'alerts': [(r'^Keep the threshold: (?:only )?about ([\d.]+)\s*% of healthy users get a false alert, below the ([\d.]+)\s*% limit',
                    lambda m: is_pc(m.group(1)) and lim(m.group(2)) and below_limit()),
                   (r'^Raise the threshold: about ([\d.]+)\s*% of healthy users fall below (\d+(?:\.\d+)?) bpm',
                    lambda m: is_comp(m.group(1)) and D(m.group(2)) == want[0] and not below_limit()),
                   # the stem is about healthy adults: no share of them "must be unhealthy"
                   (r'must be unhealthy', F)],
    }.get(spec['decision'], [])
    if L is None and spec['decision'] in ('orders', 'sessions', 'runners', 'alerts') and any(re.search(p, s) for p, _ in new for s, _k in ch):
        out.append(('ERROR', 'cannot-read-limit', 'the calculator could not read the cutoff in Part 2.', p2[-120:]))
    rules = new + {
        'orders': [(r'^Run it: only about ([\d.]+)\s*% of orders would be refunded', lambda m: pc(m) and tab < HALF),
                   (r'more than half of all orders would arrive late', tab > HALF),
                   (r'no order can take longer than', F), (r'cannot be found without tracking every order', F)],
        'sessions': [(r'^Fund the upgrade: about ([\d.]+)\s*% of sessions take longer than (\d+(?:\.\d+)?)',
                      lambda m: pc(m) and D(m.group(2)) == want[0] and tab > Decimal('0.1')),
                     (r'fewer than 1 in 1,?000 mobile sessions', tab < Decimal('0.001')),
                     (r'no session can take longer than', F), (r'cannot be found from a mean and standard deviation', F)],
        'students': [(r'^Launch it: only about ([\d.]+)\s*% of students sleep in the recommended range, so most could benefit',
                      lambda m: pc(m) and tab < HALF),
                     (r'essentially all students already sleep within', tab > Decimal('0.95')),
                     (r'sleeping within the range is effectively impossible', tab < Decimal('0.005')),
                     (r'in-range share needs each student.s actual sleep hours', F)],
        'runners': [(r'^Advise more training: only about ([\d.]+)\s*% of these runners currently beat the standard',
                     lambda m: pc(m) and tab < HALF),
                    (r'most club runners already beat the qualifying time', tab > HALF),
                    (r'qualifying is impossible when the mean is above', F),
                    (r'qualifying share needs every runner.s actual time', F)],
    }.get(spec['decision'], [])
    return out + _judge(ch, _rules(rules), 'P = %s' % tab)


def _tail_error(q, row, spec, unit, ch):
    """6.4.RD3 (low tail, the positive z used) and 6.4.RD4 (top tail, the tail area used as the area to the left)."""
    def v(k):
        return val(q, row, spec, k)
    mu, sd, pct = v('mu'), v('sd'), v('pct')
    area = pct / 100
    upper = spec['tail'] == 'upper'
    left = 1 - area if upper else area
    zt, ze = table_inv(left), tech_inv(left)
    right = to_unit(mu + zt * sd, 1)
    stem = _whole(q, row, unit)
    out = []
    m = re.search(r'x\s*=\s*μ\s*\+\s*z\s*σ\s*=\s*(\d+)\s*\+\s*\(\s*(-)?\s*([\d.]+)\s*\)\s*\(\s*(\d+)\s*\)\s*≈\s*(\d+)', stem)
    m0 = re.search(r'mean of (\d+)\b.*?standard deviation of (\d+)', stem)
    p0 = re.search(('top' if upper else 'lowest') + r' (\d+(?:\.\d+)?)\s*%', stem)
    if not m or not m0 or not p0:
        return [('ERROR', 'cannot-read-work', 'the calculator could not read the work in the stem.', stem[:200])]
    zs = D(m.group(3)) * (-1 if m.group(2) else 1)
    smu, ssd, scut = D(m.group(1)), D(m.group(4)), D(m.group(5))
    if (D(m0.group(1)), D(m0.group(2)), D(p0.group(1))) != (mu, sd, pct) or pct >= 50:
        out.append(('ERROR', 'stem-cells', 'the mean, standard deviation or percent in the stem is not the one expected.', m0.group(0)[:60]))
    if scut != to_unit(smu + zs * ssd, 1):
        out.append(('ERROR', 'student-work', 'the cutoff shown does not follow from the work shown.', m.group(0)))
    if zs != -zt:
        out.append(('ERROR', 'student-z', 'the z-score in the work is not the table z with the wrong sign.', '%s vs %s' % (zs, zt)))
    if v('size') != abs(zt) or v('wrong') != scut or v('cut') != right or v('area') != left:
        out.append(('ERROR', 'cells', 'a stored z, area or cutoff does not follow from the percent, the mean and sigma.',
                    'z %s area %s cutoff %s wrong %s' % (zt, left, right, scut)))
    if to_unit(mu + ze * sd, 1) != right:
        out.append(('WARN', 'table-tech', 'the table and technology cutoffs round to different values.', '%s vs %s' % (right, to_unit(mu + ze * sd, 1))))
    noerr = scut == right
    if not upper:
        rules = [(r'z-score should be negative, since the lowest ([\d.]+)\s*% lies below the mean',
                  lambda m: zt < 0 < zs and D(m.group(1)) == pct),
                 (r'^There is no error', noerr),
                 (r'mean and standard deviation were entered in the wrong positions', (smu, ssd) == (sd, mu)),
                 (r'area should have been read directly as the cutoff', F)]
    else:
        ma = re.search(r'inv\s*Norm\s*\(\s*([\d.]+)\s*\)', stem)
        used = D(ma.group(1)) if ma else None
        if used != area:
            out.append(('ERROR', 'student-area', 'the area in the work is not the tail area.', str(used)))
        rules = [(r'cumulative area should be (\d\.\d+), not the tail area (\d\.\d+)',
                  lambda m: D(m.group(1)) == left and D(m.group(2)) == area == used),
                 (r'^There is no error', noerr),
                 (r'standard deviation should be added to the z-score', F),
                 (r'cutoff should equal ([\d.]+)\s*%, the percent itself', lambda m: D(m.group(1)) == right)]
    return out + _judge(ch, _rules(rules), 'z %s, cutoff %s; shown z %s, cutoff %s' % (zt, right, zs, scut))


def _normal_ok(q, row, spec, unit, ch):
    """6.5.CQ1a, CQ1b: np >= 10 and n(1 - p) >= 10 (BEG3 6.5)."""
    def v(k):
        return val(q, row, spec, k)
    stem = _whole(q, row, unit)
    n, p = v('n'), v('pct') / 100
    np_, nq = n * p, n * (1 - p)
    ok = np_ >= 10 and nq >= 10
    out = []
    # 'claims that a normal distribution cannot be used' since the Ch6 walk (2026-12-05)
    mh = re.search(r"([A-Z]\w+) claims (?:they can't use a normal distribution|that a normal distribution cannot be used)", stem)
    mi = re.search(r'([A-Z]\w+) says that the approximation is allowed', stem)
    if not mh or not mi:
        return [('ERROR', 'cannot-read-claims', 'the calculator could not read who claims what.', stem[:160])]
    no, yes = mh.group(1), mi.group(1)
    if not _has(stem, n) or not re.search(r'(?<![\d.])' + re.escape(str(v('pct'))) + r'\s*%', stem):
        out.append(('ERROR', 'stem-cells', 'the stem does not show n and the percent in the cells.', stem[:160]))
    if v('np') != np_ or v('nq') != nq or v('p') != p:
        out.append(('ERROR', 'cells', 'p, np or n(1 - p) does not follow from n and the percent.', '%s %s' % (np_, nq)))
    for k, w in (('npsign', np_), ('nqsign', nq)):
        s = txt(q, row, spec, k).replace('&lt;', '<')
        if s != ('≥' if w >= 10 else '<'):
            out.append(('ERROR', 'sign-cell', 'the comparison with 10 is the wrong way round.', '%s %s 10' % (w, s)))
    rule = [(r'^the sample size is large enough to balance out the low probability', True, p < HALF),
            (r"^the small probability (?:isn't|is not) coupled with a large enough sample size", False, p < HALF),
            (r'^the sample is too small to offset a success rate this far from 50\s*%', False, p != HALF),
            (r'^the sample is too small even with the symmetry that a success rate of 50\s*% guarantees', False, p == HALF),
            (r'^the success rate of 50\s*% guarantees perfect symmetry, which allows', True, p == HALF),
            (r'^the probability of success coupled with this sample size allows', True, True),
            (r'^the sample is large enough for this probability of success', True, True),
            (r'^the sample is not (?:quite )?large enough', False, True)]   # 'not quite' dropped in the Ch6 walk

    def truth(s):
        m = re.match(r'^(\w+); (.+)$', s)
        if not m or m.group(1) not in (no, yes):
            return None
        for pat, says, fits in rule:
            if re.search(pat, m.group(2)):
                return says == ok and (m.group(1) == yes) == ok and fits
        return None
    return out + _judge(ch, truth, 'np = %s, n(1 - p) = %s' % (np_, nq))


def _continuity(q, row, spec, unit, ch):
    """6.5.CQ3: P(X >= k) becomes the area to the right of k - 0.5 (BEG3 Table 6.5.1)."""
    n, p, k = (val(q, row, spec, c) for c in ('n', 'p', 'k'))
    stem = _whole(q, row, unit)
    out = []
    m = re.search(r'at least (\d+) of the attempts, P\s*\(\s*X\s*≥\s*(\d+)\s*\)', stem)
    mp = re.search(r'probability p\s*=\s*(\d+\.\d+)\s*\. In n\s*=\s*(\d+)', stem)
    if not m or not mp or (D(m.group(1)), D(m.group(2)), D(mp.group(1)), D(mp.group(2))) != (k, k, p, n):
        out.append(('ERROR', 'stem-cells', 'n, p or k in the stem is not the one in the cells, or the stem does not ask for "at least".', stem[:200]))
    if n * p < 10 or n * (1 - p) < 10:
        out.append(('ERROR', 'conditions', 'np or n(1 - p) is below 10.', '%s %s' % (n * p, n * (1 - p))))
    b = k - HALF

    def truth(s):
        m = re.match(r'^P\s*\(\s*X\s*([≥≤<>])\s*(\d+(?:\.\d+)?)\s*\)\s*, (.+)$', s)
        if not m:
            return None
        rel, x, why = m.group(1), D(m.group(2)), m.group(3)
        if (rel, x) not in (('≥', b), ('≥', k + HALF), ('≥', k), ('≤', b)):
            return None
        mi = re.match(r'so that the value (\d+) is included', why)
        if mi:
            return rel == '≥' and x == b and D(mi.group(1)) == k
        return F if re.match(r'so that the boundary lies above|since no continuity correction|since the tail runs the other way', why) else None

    def area_truth(s):
        # the area form (Ch6 walk 2026-12-05): 'The area to the right of 45.5, so that the value 46 is included.'
        m = re.match(r'^The area to the (right|left) of (\d+(?:\.\d+)?)\s*[,.]\s*(.*)$', s)
        if m:
            side, x, why = m.group(1), D(m.group(2)), m.group(3)
            mi = re.match(r'so that the value (\d+) is included', why)
            if mi:
                return side == 'right' and x == b and D(mi.group(1)) == k
            if re.match(r'so that the boundary lies above (\d+)', why):
                return side == 'right' and x == b and b > k     # the boundary k - 0.5 lies below k
            if re.match(r'since .*? is a left tail', why):
                return side == 'left' and False                 # "at least" (checked in the stem) is a right tail
            return None
        m = re.match(r'^The area between (\d+(?:\.\d+)?) and (\d+(?:\.\d+)?), so that only the value (\d+) is included', s)
        if m:
            # that area is P(X = k); the stem asks for P(X >= k), which also holds every count above k
            return (D(m.group(1)), D(m.group(2))) == (b, k + HALF) and k >= n
        return truth(s)
    return out + _judge(ch, area_truth, 'P(X >= %s)' % b)


def _exact_interval(x, n):
    """The exact binomial 95% range, as percents (bisection on the two tails)."""
    def tail(p, lo):
        ks = range(x, n + 1) if lo else range(0, x + 1)
        # in logs: math.comb(1603, k) is too large for a float (6.5.RD1, n = 1603)
        if p <= 0 or p >= 1:
            return float(any(k == (0 if p <= 0 else n) for k in ks))
        c = math.lgamma(n + 1)
        return sum(math.exp(c - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(p) + (n - k) * math.log(1 - p))
                   for k in ks)

    def solve(lo):
        a, b = 0.0, 1.0
        for _ in range(80):
            m = (a + b) / 2
            if (tail(m, lo) < 0.025) == lo:
                a = m
            else:
                b = m
        return 100 * a
    return solve(True), solve(False)


def _poultry(q, row, spec, unit, part, ch):
    """6.5.RD2: each group's n and p read from the table; n(1 - p) below 10 in every group."""
    stem = _whole(q, row)
    rows = re.findall(r'([A-Z]\w+(?: \w+)?, for \w+) \| (\d+) \| ([\d.]+)\s*% \| ([\d.]+)\s*%\s*[–-]\s*([\d.]+)\s*%', stem)
    if len(rows) != 3:
        return [('ERROR', 'cannot-read-table', 'the calculator could not read the three rows of the table in the stem.', stem[-200:])]
    out, G = [], []
    for name, n, p, lo, hi in rows:
        n, ph = int(n), D(p) / 100
        x = int(r(n * ph, 0))
        e = Decimal(x) / n
        if r(e * 100, 1) != D(p):
            out.append(('ERROR', 'proportion', 'no whole number of flocks gives the proportion shown.', '%s: %s%% of %d' % (name, p, n)))
        m95 = Decimal('1.959964') * (e * (1 - e) / n).sqrt()
        raw = (r((e - m95) * 100, 1), r((e + m95) * 100, 1))
        if (raw[0], min(raw[1], Decimal(100))) != (D(lo), D(hi)):
            out.append(('ERROR', 'range', 'the reported range is not p +/- 1.96 sqrt(p(1 - p)/n), capped at 100%.', '%s: %s-%s vs %s-%s' % (name, lo, hi, *raw)))
        ex = _exact_interval(x, n)
        G.append((n * ph, n * (1 - ph), float(raw[1] - raw[0]), ex[1] - ex[0]))
    np_bad, nq_bad = all(g[0] < 10 for g in G), all(g[1] < 10 for g in G)
    if any((g[0] < 10) != np_bad or (g[1] < 10) != nq_bad for g in G):
        out.append(('ERROR', 'groups-differ', 'the groups do not all pass or all fail the same condition.', str(G)))
    what = '; '.join('np %s, n(1 - p) %s' % g[:2] for g in G)
    if part == 0:
        # 6.5 walk B1 (Hala 2026-12-05): 'The researchers treated the flocks as independent' replaces 'sampled independently'
        indep = ('sampled independently' in stem or 'treated the flocks as independent' in stem) and 'either seropositive or seronegative' in stem
        rules = [(r'^The n\s*\(\s*1\s*[-−]\s*p\s*\)\s*≥\s*10 condition, because the expected number of seronegative flocks is below 10', nq_bad),
                 (r'^The n\s*p\s*≥\s*10 condition, because the expected number of seropositive flocks is below 10', np_bad),
                 (r'^The independence condition', F if indep else None),
                 (r'^The fixed-number-of-trials condition', F)]
        return out + _judge(ch, _rules(rules), what)
    fails = np_bad or nq_bad
    rules = [(r'^The reported range is unreliable, so the exact binomial distribution should be used', fails),
             (r'^The range is only slightly too wide', all(w > e for _, _, w, e in G)),
             (r'^There is no real consequence', not fails),
             (r'^Only the point estimate is affected', F)]
    return out + _judge(ch, _rules(rules), what)


def _dairy(q, row, spec, unit, part, ch):
    """6.5.RD3: each region's n and p read from the table; the condition fails in at least one region, the same one wherever it fails."""
    stem = _whole(q, row)
    rows = re.findall(r'(SE\d+ \([^)]+\)) \| (\d+) \| ([\d.]+)\s*% \| ([\d.]+)\s*%\s*[–-]\s*([\d.]+)\s*%', stem)
    if len(rows) != 3:
        return [('ERROR', 'cannot-read-table', 'the calculator could not read the three rows of the table in the stem.', stem[-200:])]
    out, G = [], []
    for name, n, p, lo, hi in rows:
        n, ph = int(n), D(p) / 100
        e = Decimal(int(r(n * ph, 0))) / n
        # published value kept: Roelofs 2024, Table 2 prints 3.9% for 2 of 52 (findings_6_5.md, 2026-10-28)
        if r(e * 100, 1) != D(p) and (name.split()[0], n, p) != ('SE32', 52, '3.9'):
            out.append(('ERROR', 'proportion', 'no whole number of herds gives the proportion shown.', '%s: %s%% of %d' % (name, p, n)))
        m95 = Decimal('1.959964') * (e * (1 - e) / n).sqrt()
        raw = ((e - m95) * 100, (e + m95) * 100)
        if (max(r(raw[0], 1), Decimal(0)), min(r(raw[1], 1), Decimal(100))) != (D(lo), D(hi)):
            out.append(('ERROR', 'range', 'the reported range is not p +/- 1.96 sqrt(p(1 - p)/n), kept between 0% and 100%.', '%s: %s-%s vs %.2f-%.2f' % (name, lo, hi, *raw)))
        ex = _exact_interval(int(r(n * ph, 0)), n)
        G.append((n * ph, n * (1 - ph), float(raw[1] - raw[0]), ex[1] - ex[0]))
    np_bad, nq_bad = any(g[0] < 10 for g in G), any(g[1] < 10 for g in G)
    what = '; '.join('np %s, n(1 - p) %s' % g[:2] for g in G)
    if part == 0:
        indep = 'sampled independently' in stem and 'either positive or negative' in stem
        rules = [(r'^The n\s*p\s*≥\s*10 condition, because the expected number of test-positive herds is too small', np_bad),
                 (r'^The n\s*\(\s*1\s*[-−]\s*p\s*\)\s*≥\s*10 condition, because the expected number of test-negative herds is below 10', nq_bad),
                 (r'^The independence condition', F if indep else None),
                 (r'^The fixed-number-of-trials condition', F)]
        return out + _judge(ch, _rules(rules), what)
    bad = [g for g in G if g[0] < 10 or g[1] < 10]
    rules = [(r'^The reported range is unreliable, so the exact binomial distribution should be used', bool(bad)),
             (r'^The range is only slightly too wide', bool(bad) and all(w > e for _, _, w, e in bad)),
             (r'^There is no real consequence', not bad),
             (r'^Only the point estimate is affected', F)]
    return out + _judge(ch, _rules(rules), what)


# --- 6.5 walk A37 (Hala 2026-12-05 'Yes, all'): CQ4-CQ7 and RD1 -------------------------------------

MINUS = r'\s*[-−]\s*'


def _cc_critique(q, row, spec, unit, ch):
    """6.5.CQ4: the student's work for P(X >= k) as shown in the stem; the continuity correction is checked
    against the student's own boundary, mu = np and sigma = sqrt(np(1 - p)) against n and p."""
    stem = _whole(q, row, unit)
    m = re.search(r'p\s*=\s*([\d.]+)\s*\.\s.*?\bn\s*=\s*(\d+)\b.*?P\s*\(\s*X\s*≥\s*(\d+)\s*\).*?μ\s*=\s*([\d.]+).*?'
                  r'σ\s*([=≈])\s*([\d.]+)\s*\.\s*So z\s*=\s*\(\s*([\d.]+)' + MINUS + r'([\d.]+)\s*\)\s*÷\s*([\d.]+)\s*([=≈])\s*([\d.]+)', stem, re.S)
    if not m:
        return [('ERROR', 'cannot-read-work', 'the calculator could not read the student work in the stem.', stem[:200])]
    p, n, k, mu_s, sd_eq, sd_s, kk, mu2, sd2, _, z_s = m.groups()
    p, n, k, mu_s, sd_s, kk, mu2, sd2, z_s = D(p), int(n), int(k), D(mu_s), D(sd_s), D(kk), D(mu2), D(sd2), D(z_s)
    mu, var = n * p, n * p * (1 - p)
    sd = var.sqrt()
    out = []
    if mu * 1 < 10 or n * (1 - p) < 10:
        out.append(('ERROR', 'conditions', 'np or n(1 - p) is below 10, but the stem says the approximation is appropriate.', '%s %s' % (mu, n * (1 - p))))
    if mu_s != mu or mu2 != mu_s or sd2 != sd_s or r2(sd) != r2(sd_s) or (sd_eq == '=' and sd_s != sd):
        out.append(('ERROR', 'student-work', 'the mean or standard deviation in the work does not follow from n and p.', m.group(0)[-120:]))
    if r2((kk - mu2) / sd2) != z_s:
        out.append(('ERROR', 'student-work', 'the z-score in the work does not follow from the numbers shown.', m.group(0)[-80:]))
    b = k - HALF                      # the corrected boundary for P(X >= k)

    def truth(s):
        if re.match(r'^The continuity correction was omitted', s):
            return kk == k            # the work starts from k, not k - 0.5
        if re.match(r'^The standard deviation should be n\s*p\s*\(\s*1' + MINUS + r'p\s*\), without the square root', s):
            return F                  # sigma = sqrt(np(1 - p)) (BEG3 6.5)
        mm = re.match(r'^The boundary should be raised above (\d+)', s)
        if mm:
            return D(mm.group(1)) == k and b > k
        if re.match(r'^There is no error', s):
            return kk == b and sd_s == r2(sd)
        return None
    return out + _judge(ch, truth, 'student boundary %s, corrected %s' % (kk, b))


def _why_fails(q, row, spec, unit, ch):
    """6.5.CQ5: why the approximation is a poor choice: the expected count below 10 (BEG3 6.5)."""
    stem = _whole(q, row, unit)
    m = re.search(r'p\s*=\s*([\d.]+)\s*\(\s*([\d.]+)\s*%\s*\)\s*\.\s.*?\bn\s*=\s*(\d+)\b', stem, re.S)
    if not m:
        return [('ERROR', 'cannot-read-stem', 'the calculator could not read n and p in the stem.', stem[:200])]
    p, pc, n = D(m.group(1)), D(m.group(2)), int(m.group(3))
    np_, nq = n * p, n * (1 - p)
    out = []
    if pc != p * 100:
        out.append(('ERROR', 'stem-cells', 'the percent in the stem is not p.', m.group(0)))
    if np_ >= 10 and nq >= 10:
        out.append(('ERROR', 'conditions', 'both np and n(1 - p) are at least 10, so the approximation does not fail.', '%s %s' % (np_, nq)))

    def truth(s):
        mm = re.match(r'^Because n\s*p\s*=\s*([\d.]+) is less than 10, leaving the binomial right-skewed', s)
        if mm:
            return D(mm.group(1)) == np_ and np_ < 10 and p < HALF
        mm = re.match(r'^Because n\s*\(\s*1' + MINUS + r'p\s*\)\s*=\s*([\d.]+) is less than 10, leaving the binomial left-skewed', s)
        if mm:
            return D(mm.group(1)) == nq and nq < 10 and p > HALF
        mm = re.match(r'^Because the variance n\s*p\s*\(\s*1' + MINUS + r'p\s*\)\s*=\s*([\d.]+) is less than 10', s)
        if mm:
            if D(mm.group(1)) != np_ * (1 - p):
                out.append(('ERROR', 'distractor-value', 'the variance quoted is not np(1 - p).', s))
            return F                  # the conditions are on np and n(1 - p), not on the variance
        # the book's condition is np >= 10 and n(1 - p) >= 10: no sample-size floor of 30, no need for p = 0.5
        return _rules([(r'needs a sample of at least 30', F), (r'is not exactly 0\.5, so a normal curve can never be used', F)])(s)
    return out + _judge(ch, truth, 'np = %s, n(1 - p) = %s' % (np_, nq))


def _fit_compare(q, row, spec, unit, ch):
    """6.5.CQ6: the team whose np and n(1 - p) are both at least 10."""
    stem = _whole(q, row, unit)
    m = re.search(r'Team A\b.*?\bn\s*=\s*(\d+)\b.*?\bp\s*=\s*([\d.]+)\s*\.\s.*?Team B\b.*?\bn\s*=\s*(\d+)\b.*?\bp\s*=\s*([\d.]+)', stem, re.S)
    if not m:
        return [('ERROR', 'cannot-read-stem', 'the calculator could not read the two teams in the stem.', stem[:200])]
    team = {'A': (int(m.group(1)), D(m.group(2).rstrip('.'))), 'B': (int(m.group(3)), D(m.group(4).rstrip('.')))}
    ok = {t: n * p >= 10 and n * (1 - p) >= 10 for t, (n, p) in team.items()}
    out = []
    if ok['A'] == ok['B']:
        out.append(('ERROR', 'setup', 'both teams pass or both fail the np and n(1 - p) condition.', str(team)))

    def truth(s):
        mm = re.match(r'^Team (A|B), because only its n\s*p and n\s*\(\s*1' + MINUS + r'p\s*\) are both at least 10', s)
        if mm:
            other = 'B' if mm.group(1) == 'A' else 'A'
            return ok[mm.group(1)] and not ok[other]
        # n alone, p near 0 and "binomial" are not the book's condition
        return _rules([(r'^Team (?:A|B), because it contacts more customers, and a larger n alone', F),
                       (r'^Team (?:A|B), because its p is closer to 0', F),
                       (r'^Both equally well, because each team', F)])(s)
    return out + _judge(ch, truth, 'A %s, B %s' % (ok['A'], ok['B']))


def _minsize(q, row, spec, unit, ch):
    """6.5.CQ7: the smallest n with np >= 10 and n(1 - p) >= 10; Sarah solved only np >= 10."""
    stem = _whole(q, row, unit)
    mp = re.search(r'knows that ([\d.]+)\s*% of', stem)
    mn = re.search(r'plans to use a sample of (\d+)', stem)
    if not mp or not mn:
        return [('ERROR', 'cannot-read-stem', 'the calculator could not read the percent and the planned sample in the stem.', stem[:200])]
    p, plan = D(mp.group(1)) / 100, int(mn.group(1))
    need_p, need_q = math.ceil(10 / p), math.ceil(10 / (1 - p))
    nmin = max(need_p, need_q)
    out = []
    if plan != need_p:
        out.append(('ERROR', 'student-work', 'the planned sample is not the smallest n with np >= 10.', '%s vs %s' % (plan, need_p)))

    def truth(s):
        mm = re.match(r'^No; the minimum sample size is (\d+)', s)
        if mm:
            return int(mm.group(1)) == nmin and plan != nmin
        mm = re.match(r'^Yes; her sample size of (\d+) is correct', s)
        if mm:
            return int(mm.group(1)) == plan == nmin
        return None
    return out + _judge(ch, truth, 'minimum n %s (np: %s, n(1 - p): %s)' % (nmin, need_p, need_q))


def _hepb(q, row, spec, unit, part, ch):
    """6.5.RD1: each age group's n and p read from the table; the condition fails in at least one group."""
    stem = _whole(q, row)
    rows = re.findall(r'(\d+\s*[–-]\s*\d+|\d+ and older) \| (\d+) \| ([\d.]+)\s*% \| ([\d.]+)\s*%\s*[–-]\s*([\d.]+)\s*%', stem)
    if len(rows) != 3:
        return [('ERROR', 'cannot-read-table', 'the calculator could not read the three rows of the table in the stem.', stem[-300:])]
    out, G = [], []
    for name, n, p, lo, hi in rows:
        n, ph = int(n), D(p) / 100
        x = int(r(n * ph, 0))
        e = Decimal(x) / n
        if r(e * 100, 1) != D(p):
            out.append(('ERROR', 'proportion', 'no whole number of people gives the proportion shown.', '%s: %s%% of %d' % (name, p, n)))
        m95 = Decimal('1.959964') * (e * (1 - e) / n).sqrt()
        raw = ((e - m95) * 100, (e + m95) * 100)
        if (max(r(raw[0], 1), Decimal(0)), min(r(raw[1], 1), Decimal(100))) != (D(lo), D(hi)):
            out.append(('ERROR', 'range', 'the reported range is not p +/- 1.96 sqrt(p(1 - p)/n), kept between 0% and 100%.',
                        '%s: %s-%s vs %.2f-%.2f' % (name, lo, hi, *raw)))
        ex = _exact_interval(x, n)
        G.append((n * ph, n * (1 - ph), float(raw[1] - raw[0]), ex[1] - ex[0]))
    np_bad, nq_bad = any(g[0] < 10 for g in G), any(g[1] < 10 for g in G)
    what = '; '.join('np %s, n(1 - p) %s' % g[:2] for g in G)
    if part == 0:
        indep = 'tested independently' in stem and 'either positive or negative' in stem
        rules = [(r'^The n\s*p\s*≥\s*10 condition, because the expected number of successes', np_bad),
                 (r'^The n\s*\(\s*1\s*[-−]\s*p\s*\)\s*≥\s*10 condition, because the expected number of failures', nq_bad),
                 (r'^The independence condition', F if indep else None),
                 # n is fixed in each group (the number tested); different group sizes do not break it
                 (r'^The fixed-number-of-trials condition', F)]
        return out + _judge(ch, _rules(rules), what)
    bad = [g for g in G if g[0] < 10 or g[1] < 10]
    rules = [(r'^The reported range is unreliable, so the exact binomial distribution should be used', bool(bad)),
             (r'^The range is only slightly too wide', bool(bad) and all(w > e for _, _, w, e in bad)),
             (r'^There is no real consequence', not bad),
             (r'^Only the point estimate is affected', F)]
    return out + _judge(ch, _rules(rules), what)


def _added(q, row, spec, unit, part):
    t = spec['topic']
    ch = [(re.sub(r'(?<=\d) (?=[.,])', '', _clean(BLANKS.sub(' ', s))), k) for s, k in _choices(q, row, unit, True)]
    if t in ('ch6_three_curves', 'ch6_two_drugs'):
        return (_three if t == 'ch6_three_curves' else _two_drugs)(q, row, spec, ch)
    if t in ('ch6_z_order', 'ch6_left_for_right', 'ch6_prob_interp', 'ch6_poultry', 'ch6_dairy', 'ch6_hepb'):
        return {'ch6_z_order': _z_order, 'ch6_left_for_right': _left_for_right, 'ch6_prob_interp': _prob_interp,
                'ch6_poultry': _poultry, 'ch6_dairy': _dairy, 'ch6_hepb': _hepb}[t](q, row, spec, unit, part, ch)
    return {'ch6_shaded_area': _shaded_area, 'ch6_z_reading': _z_reading, 'ch6_tail_error': _tail_error,
            'ch6_normal_ok': _normal_ok, 'ch6_continuity': _continuity, 'ch6_cc_critique': _cc_critique,
            'ch6_why_fails': _why_fails, 'ch6_fit_compare': _fit_compare, 'ch6_minsize': _minsize}[t](q, row, spec, unit, ch)


ADDED = ('ch6_three_curves', 'ch6_two_drugs', 'ch6_shaded_area', 'ch6_z_reading', 'ch6_z_order', 'ch6_left_for_right',
         'ch6_prob_interp', 'ch6_tail_error', 'ch6_normal_ok', 'ch6_continuity', 'ch6_poultry', 'ch6_dairy',
         'ch6_cc_critique', 'ch6_why_fails', 'ch6_fit_compare', 'ch6_minsize', 'ch6_hepb')
TOPIC_NAMES = TOPIC_NAMES + ADDED
