"""Percentiles, quartiles, IQR, five-number summary, outliers, box-plot shape, the
percent below the median and the percentile of a data value (DIS 4e 4.3).

Every answer is worked out from the data table the student sees (and the percentile or
value the question asks about), never from an answer or key column.

THE BOOK'S ROUTE (DIS 4e 4.3, "Finding the Pth Percentile"): order the data; location
l = n(P/100); if l is not a whole number round it up and take that position; if l is a
whole number average the values in positions l and l + 1. Quartiles are the 25th, 50th
and 75th percentiles; IQR = Q3 - Q1; an outlier lies more than 1.5 IQR above Q3 or below
Q1; the percentile of a value x is (number of data values <= x) / n * 100.

TECHNOLOGY ROUTES are legitimate only when the question accepts them BY DESIGN: the
part's technology note names the function, or the 100%-credit answers give that route's
value in at least half of the versions where it differs from the book. Candidates:
  inc   Excel PERCENTILE.INC / QUARTILE.INC, R's default (Hyndman-Fan type 7)
  exc   Excel PERCENTILE.EXC / QUARTILE.EXC (type 6; Minitab and SPSS use the same rule)
  ti    TI-84 1-Var Stats Q1 and Q3 (median of each half, the median left out when n is odd)
  princ Excel PERCENTRANK.INC = (number < x) / (n - 1), cut (not rounded) to 3 decimals
  prexc Excel PERCENTRANK.EXC = (number < x + 1) / (n + 1), cut to 3 decimals
A legitimate route the question does not accept is kind 'other' (never a misconception).

Spec:
  {"topic": one of TOPIC_NAMES,
   "data": "B",            # the column holding the data table
   "n": "A",               # optional: the column printing n (checked against the table)
   "P": "E",               # dis4_percentile: the percentile asked for
   "which": "B",           # dis4_quartile: first / second / third
   "x": "F",               # the value asked about (rank, outlier, between quartiles)
   "show": {"H": "loc"},   # optional: columns that print a quantity (checked per version)
   "show_text": {"I": ["pos"]},   # optional: text columns that must print these quantities
   "set": "var"}

check_version also takes every free-response part itself: each 100%-credit answer must
equal a route the question accepts; each 0%-credit answer must differ from every
legitimate route and should be a known misconception; no two wrong answers may share a
value with different feedback. A comma list (the five-number summary) is checked as a
whole: every 100% list must come from ONE route.
"""
import math
import re
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR

from qrender import round_half_up, settings, boxes

TOPIC_NAMES = ('dis4_percentile', 'dis4_iqr', 'dis4_five_number', 'dis4_quartile', 'dis4_outlier',
               'dis4_pct_below_median', 'dis4_box_shape', 'dis4_percentile_rank')

FAMILY = {'pctl': 'percentile', 'iqr': 'interquartile range', 'quart': 'quartile',
          'below': 'percentage below the median', 'rank': 'percentile of a data value',
          'five': 'five-number summary'}
TOPIC_FAMILY = {'dis4_percentile': 'pctl', 'dis4_iqr': 'iqr', 'dis4_quartile': 'quart',
                'dis4_pct_below_median': 'below', 'dis4_percentile_rank': 'rank', 'dis4_five_number': 'five'}
ROUTE_LABEL = {'book': "the book's method", 'inc': 'Excel PERCENTILE.INC / QUARTILE.INC (R type 7)',
               'exc': 'Excel PERCENTILE.EXC / QUARTILE.EXC (Minitab, SPSS)', 'ti': 'TI-84 1-Var Stats',
               'princ': 'Excel PERCENTRANK.INC', 'prexc': 'Excel PERCENTRANK.EXC'}
TD = re.compile(r'<td[^>]*>(.*?)</td>', re.S)
NUMRE = re.compile(r'(?<![\w.])-?\d[\d,]*(?:\.\d+)?')


def family_of_text(question, prefix):
    return None          # each question asks for one quantity; the key decides


# --- reading the version ------------------------------------------------------------

def _num(s):
    s = re.sub(r'<[^>]+>', '', str(s)).replace('{,}', '').replace(',', '').replace('−', '-')
    s = s.replace('{', '').replace('}', '').replace('\\minus', '-').strip()
    return Decimal(s)


def _sn(q, spec):
    return spec.get('set') or next(iter(q.sets))


def cellval(q, row, spec, key):
    c = spec.get(key)
    if not c:
        return None
    try:
        return _num(q.cell(_sn(q, spec), c, row))
    except Exception:
        return None


def data_shown(q, row, spec):
    """The values in the data table, in the order shown."""
    return [_num(c) for c in TD.findall(str(q.cell(_sn(q, spec), spec['data'], row)))]


def data(q, row, spec):
    return sorted(data_shown(q, row, spec))


# --- the methods ------------------------------------------------------------------------

def book(x, P):
    n = len(x)
    l = Decimal(n) * Decimal(P) / 100
    if l == l.to_integral_value():
        l = int(l)
        return (x[l - 1] + x[l]) / 2 if l < n else x[n - 1]
    return x[int(l.to_integral_value(ROUND_CEILING)) - 1]


def location(x, P):
    return Decimal(len(x)) * Decimal(P) / 100


def interp(x, h):
    n = len(x)
    h = min(max(h, Decimal(1)), Decimal(n))
    lo = int(h.to_integral_value(ROUND_FLOOR))
    if lo >= n:
        return x[n - 1]
    return x[lo - 1] + (h - lo) * (x[lo] - x[lo - 1])


def inc(x, P):
    return interp(x, (len(x) - 1) * Decimal(P) / 100 + 1)


def exc(x, P):
    return interp(x, (len(x) + 1) * Decimal(P) / 100)


def median(x):
    n = len(x)
    return x[n // 2] if n % 2 else (x[n // 2 - 1] + x[n // 2]) / 2


def ti(x, P):
    n = len(x)
    if P == 50:
        return median(x)
    if P == 25:
        return median(x[:n // 2])
    if P == 75:
        return median(x[(n + 1) // 2:])
    return None


def down(x, P):
    """Location rounded DOWN (or, for a whole-number location, no averaging): the book-route slip."""
    l = location(x, P)
    return x[max(int(l.to_integral_value(ROUND_FLOOR)), 1) - 1]


def next_pos(x, P):
    """Location rounded up and then one more position, or the (l + 1)th value alone."""
    l = location(x, P)
    k = int(l.to_integral_value(ROUND_CEILING)) + (0 if l == l.to_integral_value() else 1)
    return x[min(k, len(x)) - 1]


def cut3(v):
    return v.quantize(Decimal('0.001'), rounding=ROUND_FLOOR)


ROUTE_FN = {'book': book, 'inc': inc, 'exc': exc, 'ti': ti}


def routes_at(x, P):
    out = {}
    for r, f in ROUTE_FN.items():
        v = f(x, P)
        if v is not None:
            out[r] = v
    return out


# --- what the question accepts by design -------------------------------------------------

def _note_routes(q):
    """Routes the parts' technology notes name."""
    txt = ' '.join(str(st.get('solution') or '') for st in q.steps)
    out = {'book'}
    if re.search(r'PERCENTILE\.INC|QUARTILE\.INC', txt):
        out.add('inc')
    if re.search(r'PERCENTILE\.EXC|QUARTILE\.EXC', txt):
        out.add('exc')
    if re.search(r'PERCENTRANK\.INC', txt):
        out.add('princ')
    if re.search(r'PERCENTRANK\.EXC', txt):
        out.add('prexc')
    if re.search(r'TI-8[34]|1-Var Stats', txt):
        out.add('ti')
    return out


def _fr_units(q):
    return [(i, st) for i, st in enumerate(q.steps) if st.get('answerType') == 'freeResponse']


def _ans_values(q, row, a):
    """One answer's value: a Decimal, a tuple for a comma list, or None."""
    raw = boxes(a)[0] if boxes(a) else None
    if raw is None:
        return None
    filled = q._sub_vars(str(raw), row, [])
    if ',' in filled.replace('{,}', ''):
        try:
            return tuple(_num(p) for p in filled.split(','))
        except Exception:
            return None
    return q.value(raw, row)


_design = {}


def design(q, spec):
    """{route: why accepted} for the routes this question accepts, worked out once."""
    key = (getattr(q, 'path', id(q)), spec.get('topic'))
    if key in _design:
        return _design[key]
    named = _note_routes(q)
    acc = {r: 'named in the technology note' for r in named}
    acc.setdefault('book', "the book's method is always accepted")   # never decided by the file's own answers
    for r in spec.get('routes') or []:           # the routes the author ruled must be accepted (spec "routes")
        acc[r] = 'required by the spec'
    if spec.get('routes'):
        _design[key] = acc
        return acc
    seen, hit = {}, {}
    for row in range(q.nver):
        Q = _route_values(q, row, spec)
        for ui, st in _fr_units(q):
            vals = []
            for a in st.get('answers') or []:
                if (a.get('credit') or 0) >= 100:
                    vals.append((_ans_values(q, row, a), settings(st, a)))
            bk = Q.get('book')
            for r, v in Q.items():
                if r == 'book' or v is None or bk is None or _same(v, bk, 2):
                    continue
                seen[r] = seen.get(r, 0) + 1
                if any(_match(v, av, da) for av, (da, tol) in vals):
                    hit[r] = hit.get(r, 0) + 1
    for r, n in seen.items():
        if r not in acc and hit.get(r, 0) * 2 >= n and n:
            acc[r] = 'accepted by the key in %d of the %d versions where it differs from the book' % (hit[r], n)
    _design[key] = acc
    return acc


def _same(a, b, dp):
    if isinstance(a, tuple) or isinstance(b, tuple):
        return isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b) and all(
            round_half_up(u, dp) == round_half_up(v, dp) for u, v in zip(a, b))
    return round_half_up(a, dp) == round_half_up(b, dp)


def _match(v, av, da):
    if av is None or v is None:
        return False
    if isinstance(v, tuple) != isinstance(av, tuple):
        return False
    return _same(v, av, da)


# --- the quantities -----------------------------------------------------------------------

def _P(q, row, spec):
    t = spec['topic']
    if t == 'dis4_percentile':
        return cellval(q, row, spec, 'P')
    if t == 'dis4_quartile':
        w = str(q.cell(_sn(q, spec), spec['which'], row)).strip().lower()
        return {'first': 25, 'second': 50, 'third': 75}.get(w)
    return None


def _rank_routes(x, v):
    n = len(x)
    le = sum(1 for t in x if t <= v)
    lt = sum(1 for t in x if t < v)
    return {'book': Decimal(le) * 100 / n,
            'princ': cut3(Decimal(lt) / (n - 1)) * 100,
            'prexc': cut3(Decimal(lt + 1) / (n + 1)) * 100}


def _route_values(q, row, spec):
    """{route: value} of every legitimate route for the quantity the question asks for."""
    x = data(q, row, spec)
    t = spec['topic']
    if t in ('dis4_percentile', 'dis4_quartile'):
        return routes_at(x, _P(q, row, spec))
    if t == 'dis4_iqr':
        return {r: v3 - routes_at(x, 25)[r] for r, v3 in routes_at(x, 75).items()}
    if t == 'dis4_five_number':
        a, b = routes_at(x, 25), routes_at(x, 75)
        return {r: (x[0], a[r], median(x), b[r], x[-1]) for r in a}
    if t == 'dis4_pct_below_median':
        m = median(x)
        return {'book': Decimal(sum(1 for v in x if v < m)) * 100 / len(x)}
    if t == 'dis4_percentile_rank':
        return _rank_routes(x, cellval(q, row, spec, 'x'))
    return {}


_cache = {}


def quantities(q, row, spec):
    key = (getattr(q, 'path', id(q)), row, spec.get('topic'))
    if key in _cache:
        return _cache[key]
    t = spec['topic']
    fam = TOPIC_FAMILY.get(t)
    Q = {}
    if fam is None or fam == 'five':
        _cache[key] = Q
        return Q
    x = data(q, row, spec)
    n = len(x)
    acc = design(q, spec)

    def add(name, kind, value, label, fb=False, tags=()):
        if value is None:
            return
        Q[name] = {'family': fam, 'kind': kind, 'value': Decimal(value), 'label': label, 'tags': set(tags),
                   'feedback_expected': fb}

    for r, v in _route_values(q, row, spec).items():
        add('route_' + r, 'right' if r in acc else 'other', v, ROUTE_LABEL[r])

    if t in ('dis4_percentile', 'dis4_quartile'):
        P = _P(q, row, spec)
        l = location(x, P)
        add('loc', 'wrong', l, 'the location l in place of the data value', fb=True)
        if l != l.to_integral_value():
            add('down', 'wrong', down(x, P), 'the location rounded down in place of up', fb=True)
            add('avg_ceil', 'wrong', (x[int(l.to_integral_value(ROUND_CEILING)) - 1] + x[min(int(l.to_integral_value(ROUND_CEILING)), n - 1)]) / 2,
                'two values averaged although the location is not a whole number', fb=True)
        else:
            add('down', 'wrong', x[int(l) - 1], 'the value in position l only (not averaged with l + 1)', fb=True)
            add('next', 'wrong', x[min(int(l), n - 1)], 'the value in position l + 1 only (not averaged)', fb=True)
        add('wrongend_book', 'wrong', book(x, 100 - P), 'the percentile counted from the largest value (book route)', fb=True)
        add('wrongend_inc', 'wrong', inc(x, 100 - P), 'the percentile counted from the largest value (PERCENTILE.INC)', fb=True)
        add('k_1000', 'wrong', inc(x, Decimal(P) / 10), 'PERCENTILE.INC with k = P/1000 (decimal point slipped)', fb=True)
        add('iqr_book', 'wrong', book(x, 75) - book(x, 25), 'the IQR (book route) in place of the percentile', fb=True)
        add('iqr_inc', 'wrong', inc(x, 75) - inc(x, 25), 'the IQR (QUARTILE.INC) in place of the percentile', fb=True)
        if t == 'dis4_quartile':
            for PP, nm in ((25, 'Q1'), (50, 'Q2'), (75, 'Q3')):
                if PP != P:
                    for r, v in routes_at(x, PP).items():
                        add('other_%s_%s' % (nm, r), 'wrong', v, '%s (%s) in place of the quartile asked for' % (nm, ROUTE_LABEL[r]), fb=True)
            add('min', 'wrong', x[0], 'the minimum', fb=True)
            add('max', 'wrong', x[-1], 'the maximum', fb=True)
    elif t == 'dis4_iqr':
        b1, b3 = book(x, 25), book(x, 75)
        add('down_both', 'wrong', down(x, 75) - down(x, 25), 'both locations rounded down (or not averaged)', fb=True)
        add('down_q1', 'wrong', b3 - down(x, 25), 'the Q1 location rounded down (or not averaged)', fb=True)
        add('down_q3', 'wrong', down(x, 75) - b1, 'the Q3 location rounded down (or not averaged)', fb=True)
        add('next_q1', 'wrong', b3 - next_pos(x, 25), 'Q1 read one position too far', fb=True)
        add('next_q3', 'wrong', next_pos(x, 75) - b1, 'Q3 read one position too far', fb=True)
        add('mix_inc3_exc1', 'wrong', inc(x, 75) - exc(x, 25), 'Q3 from QUARTILE.INC minus Q1 from QUARTILE.EXC (two methods mixed)')
        add('mix_exc3_inc1', 'wrong', exc(x, 75) - inc(x, 25), 'Q3 from QUARTILE.EXC minus Q1 from QUARTILE.INC (two methods mixed)')
        for r in ('book', 'inc'):
            add('q1_' + r, 'wrong', routes_at(x, 25)[r], 'Q1 (%s) in place of the IQR' % ROUTE_LABEL[r], fb=True)
            add('q3_' + r, 'wrong', routes_at(x, 75)[r], 'Q3 (%s) in place of the IQR' % ROUTE_LABEL[r], fb=True)
        add('range', 'wrong', x[-1] - x[0], 'the range in place of the IQR', fb=True)
    elif t == 'dis4_pct_below_median':
        m = median(x)
        lt = sum(1 for v in x if v < m)
        add('median', 'wrong', m, 'the median itself', fb=True)
        add('n', 'wrong', n, 'the number of data values', fb=True)
        add('count', 'wrong', lt, 'the count below the median, not a percentage', fb=True)
        add('prop', 'wrong', Decimal(lt) / n, 'the proportion, not multiplied by 100', fb=True)
        add('le', 'wrong', Decimal(sum(1 for v in x if v <= m)) * 100 / n, 'the percentage at or below the median', fb=True)
        add('half', 'wrong', Decimal(50), 'assumed exactly half lie below the median', fb=True)
    elif t == 'dis4_percentile_rank':
        v = cellval(q, row, spec, 'x')
        le = sum(1 for t_ in x if t_ <= v)
        lt = sum(1 for t_ in x if t_ < v)
        add('prop', 'wrong', Decimal(le) / n, 'the proportion, not multiplied by 100', fb=True)
        add('count', 'wrong', le, 'the count (position) in place of the percentile', fb=True)
        add('lt', 'wrong', Decimal(lt) * 100 / n, 'counted the values less than x only (not "or equal")', fb=True)
        add('above', 'wrong', Decimal(n - le) * 100 / n, 'the percentage above x', fb=True)
        add('iqr_inc', 'wrong', inc(x, 75) - inc(x, 25), 'the IQR (QUARTILE.INC) in place of the percentile', fb=True)
        add('iqr_book', 'wrong', book(x, 75) - book(x, 25), 'the IQR (book route) in place of the percentile', fb=True)
        add('princ_prop', 'wrong', cut3(Decimal(lt) / (n - 1)), 'PERCENTRANK.INC not multiplied by 100', fb=True)
    _cache[key] = Q
    return Q


# --- multiple choice --------------------------------------------------------------------------

def _nums(t):
    out = []
    for m in NUMRE.finditer(t.replace('{,}', '')):
        try:
            out.append(Decimal(m.group(0).replace(',', '')))
        except Exception:
            pass
    return out


def _texts(q, row, unit):
    ans = unit.get('answers') or []
    return ans, [re.sub(r'\s+', ' ', q.render(a.get('text') or '', row)).strip() for a in ans]


def _keyed(ans):
    return [i for i, a in enumerate(ans) if (a.get('credit') or 0) >= 100]


REL = [('ge', r'greater than or equal to|or more\b|at least'), ('le', r'less than or equal to|or less\b|or fewer\b|at most'),
       ('gt', r'more than|greater than|over\b'), ('lt', r'less than|fewer than|under\b')]


def parse_statement(t):
    """(exact?, A, relation, V) of "Approximately A% of ... <relation> V ..." or None."""
    m = re.match(r'\s*(Approximately|Exactly|About)?\s*(-?[\d.]+)\s*%\s*of\b(.*)$', t, re.I)
    if not m:
        return None
    exact = (m.group(1) or '').lower() == 'exactly'
    A = Decimal(m.group(2))
    rest = m.group(3)
    rel = None
    for r, pat in REL:
        mm = re.search(pat, rest, re.I)
        if mm:
            rel = r
            break
    # V: the number in the rest (the "or less" phrasing puts it before the relation)
    vs = _nums(re.sub(r'\$\s*⁢?', '', rest))
    V = vs[0] if vs else None
    if rel is None:
        rel = 'eq'
    return exact, A, rel, V


def judge_statement(x, exact, A, rel, V, routes_ok):
    """'true', 'false' or 'ambiguous' for one interpretation statement, from the data.
    routes_ok: the routes the question accepts (a value that is a route's Pth percentile
    has approximately P% of the data at or below it, by the book's definition)."""
    n = len(x)
    if V is None:
        return 'unparsed'
    if A < 0 or A > 100:
        return 'impossible'
    le = Decimal(sum(1 for t in x if t <= V)) * 100 / n
    lt = Decimal(sum(1 for t in x if t < V)) * 100 / n
    ge = 100 - lt
    gt = 100 - le
    eq = le - lt
    pct = {'le': le, 'lt': lt, 'ge': ge, 'gt': gt, 'eq': eq}[rel]
    if exact:
        return 'true' if pct == A else 'false'
    def is_pctl(P):
        if P <= 0 or P >= 100:
            return False
        return any(f(x, P) == V for r, f in ROUTE_FN.items() if r in routes_ok and f(x, P) is not None)
    route_true = (rel in ('le',) and is_pctl(A)) or (rel in ('ge', 'gt') and is_pctl(100 - A))
    if route_true or abs(pct - A) <= Decimal('0.5'):
        return 'true'
    if abs(pct - A) <= Decimal(100) / n:
        return 'ambiguous'
    return 'false'


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    ans, texts = _texts(q, row, unit)
    keyed = _keyed(ans)
    x = data(q, row, spec)
    acc = design(q, spec)
    out = []
    joined = ' '.join(texts)
    if re.search(r'\d\s*%', joined) and any(parse_statement(s) for s in texts):
        return _check_statements(q, row, spec, texts, keyed, x, acc, unit)
    if t == 'dis4_quartile':
        return _check_between(q, row, spec, texts, keyed, x, acc)
    if t == 'dis4_outlier':
        return _check_outlier(q, row, spec, texts, keyed, x, acc)
    if t == 'dis4_box_shape':
        return _check_shape(q, row, spec, texts, keyed, x, acc)
    if t == 'dis4_iqr' or re.search(r'spread over|range of', joined, re.I):
        return _check_iqr_interp(q, row, spec, texts, keyed, x, acc)
    return None


def _expected_statement(q, row, spec, x, acc, unit):
    """(A, set of right V) the keyed interpretation must state."""
    t = spec['topic']
    qt = q.render(unit.get('questionStatement') or '', row)
    if t == 'dis4_percentile':
        P = _P(q, row, spec)
        return P, {round_half_up(v, 2) for r, v in routes_at(x, P).items() if r in acc}
    if t == 'dis4_five_number':
        mq = re.search(r'Q\s*_?\{?\s*([123])', qt)
        k = int(mq.group(1)) if mq else 1
        P = {1: 25, 2: 50, 3: 75}[k]
        return Decimal(P), {round_half_up(v, 2) for r, v in routes_at(x, P).items() if r in acc}
    if t == 'dis4_percentile_rank':
        # the part names the percentile it interprets ("interprets the 67th percentile"); it must be a
        # value an accepted route gives for this version
        v = cellval(q, row, spec, 'x')
        m = re.search(r'(\d+)\s*(?:\\text\{)?\s*(?:st|nd|rd|th)\}?\s*percentile', re.sub(r'\s+', ' ', qt))
        A = Decimal(m.group(1)) if m else None
        return A, {v}
    return None, set()


def _check_statements(q, row, spec, texts, keyed, x, acc, unit):
    out = []
    A0, Vs = _expected_statement(q, row, spec, x, acc, unit)
    if spec['topic'] == 'dis4_percentile_rank':
        ok = {round_half_up(w, 0) for r, w in _rank_routes(x, cellval(q, row, spec, 'x')).items() if r in acc}
        if A0 is None:
            out.append(('WARN', 'mc-unparsed', 'the part does not name the percentile it interprets.'))
        elif A0 not in ok:
            out.append(('ERROR', 'mc-asks-wrong-percentile', 'the part interprets a percentile no accepted route gives.',
                        '%s; accepted routes give %s' % (A0, ', '.join(map(str, sorted(ok))))))
        elif A0 != round_half_up(_rank_routes(x, cellval(q, row, spec, 'x'))['book'], 0):
            out.append(('NOTE', 'mc-interprets-tech', 'the part interprets a technology percentile, not the book\'s.',
                        '%s; book %s' % (A0, round_half_up(_rank_routes(x, cellval(q, row, spec, 'x'))['book'], 0))))
    for i, s in enumerate(texts):
        p = parse_statement(s)
        if not p:
            out.append(('WARN', 'mc-unparsed', 'choice %d could not be read as a percentage statement.' % (i + 1), s[:90]))
            continue
        exact, A, rel, V = p
        verdict = judge_statement(x, exact, A, rel, V, acc)
        if verdict == 'impossible':
            out.append(('ERROR', 'mc-impossible-percent', 'choice %d states an impossible percentage (over 100%%), so it can be '
                        'ruled out without any statistics.' % (i + 1), s[:110]))
        if i in keyed:
            if verdict != 'true':
                out.append(('ERROR', 'mc-key-wrong', 'the keyed choice is not true for the data.', '%s: %s' % (verdict, s[:110])))
            if A0 is not None and A != A0:
                out.append(('ERROR', 'mc-key-number', 'the keyed choice states a different percentage from the one asked about.', '%s%% vs %s%%: %s' % (A, A0, s[:110])))
            if Vs and V is not None and round_half_up(V, 2) not in Vs:
                out.append(('ERROR', 'mc-key-number', 'the keyed choice states a value no accepted route gives.',
                            '%s vs %s: %s' % (V, ', '.join(map(str, sorted(Vs))), s[:110])))
        else:
            if verdict == 'true':
                out.append(('ERROR', 'mc-wrong-choice-true', 'wrong choice %d is true for this version\'s data.' % (i + 1), s[:110]))
            elif verdict == 'ambiguous':
                out.append(('WARN', 'mc-wrong-choice-near', 'wrong choice %d is within one data value of true '
                            '(the share of data it describes is close to the stated percentage).' % (i + 1), s[:110]))
    return out


def _quartiles(x, r):
    return [f(x, P) for P, f in ((25, ROUTE_FN[r]), (50, ROUTE_FN[r]), (75, ROUTE_FN[r]))]


def _check_between(q, row, spec, texts, keyed, x, acc):
    out = []
    v = cellval(q, row, spec, 'x')
    if v is None:
        return None
    names = ['the minimum', 'Q1', 'Q2', 'Q3', 'the maximum']
    # "Which quartile contains x?" (First ... Fourth Quartile): the kth quartile group holds the values
    # greater than Q(k-1) and at most Qk, so a value on a quartile has one answer
    group_form = any(re.match(r'\s*(first|second|third|fourth)\s+quartile', t, re.I) for t in texts)

    def region(r):
        q1, q2, q3 = _quartiles(x, r)
        b = [x[0], q1, q2, q3, x[-1]]
        if group_form:
            for k in range(4):
                if (b[k] < v or k == 0 and v == b[0]) and v <= b[k + 1]:
                    return (names[k], names[k + 1])
            return 'outside'
        if v in b[1:4]:
            return 'on ' + names[b.index(v)]
        for k in range(4):
            if b[k] <= v < b[k + 1] or (k == 3 and v == b[4]):
                return (names[k], names[k + 1])
        return 'outside'
    regs = {r: region(r) for r in ROUTE_FN if r in acc}
    if len(set(regs.values())) > 1:
        out.append(('WARN', 'routes-disagree', 'the accepted quartile routes place the value in different intervals.',
                    '; '.join('%s: %s' % (r, g) for r, g in regs.items())))
    want = regs.get('book')
    def says(t):
        mg = re.match(r'\s*(first|second|third|fourth)\s+quartile', t, re.I)
        if mg:
            k = ['first', 'second', 'third', 'fourth'].index(mg.group(1).lower())
            return (names[k], names[k + 1])
        tl = t.lower().replace('min ', 'minimum ')
        found = re.findall(r'minimum|maximum|q\s*_?\{?\s*[123]', tl)
        lab = []
        for f in found:
            f = f.replace(' ', '').replace('_', '').replace('{', '')
            lab.append({'minimum': 'the minimum', 'maximum': 'the maximum'}.get(f, f.upper()))
        return tuple(lab)
    for i, t in enumerate(texts):
        s = says(t)
        if isinstance(want, str):
            if i in keyed:
                out.append(('WARN', 'mc-on-boundary', 'the value equals a quartile, so "between" has no single answer.', want + ': ' + t))
            continue
        ok = set(s) == set(want)
        if i in keyed and not ok:
            out.append(('ERROR', 'mc-key-wrong', 'the keyed interval does not hold by the book quartiles.',
                        '"%s"; value %s lies between %s and %s; quartiles %s' % ((t, v) + tuple(want) + (', '.join(map(str, _quartiles(x, 'book'))),))))
        if i not in keyed and ok:
            out.append(('ERROR', 'mc-wrong-choice-true', 'wrong choice %d is the right interval.' % (i + 1), t))
    if not isinstance(want, str) and not any(set(says(texts[i])) == set(want) for i in range(len(texts))):
        out.append(('ERROR', 'mc-no-true-choice', 'no choice names the right interval.', '%s and %s' % want))
    return out


def fences(x, r):
    q1, q3 = ROUTE_FN[r](x, 25), ROUTE_FN[r](x, 75)
    i = q3 - q1
    return q1 - Decimal('1.5') * i, q3 + Decimal('1.5') * i


def _check_outlier(q, row, spec, texts, keyed, x, acc):
    out = []
    v = cellval(q, row, spec, 'x')
    res = {}
    for r in ROUTE_FN:
        if r in acc:
            lo, hi = fences(x, r)
            res[r] = v > hi or v < lo
    if len(set(res.values())) > 1:
        out.append(('WARN', 'routes-disagree', 'the accepted quartile routes disagree on whether the value is an outlier.',
                    '; '.join('%s fences %s: %s' % (r, tuple(str(f) for f in fences(x, r)), 'outlier' if o else 'not') for r, o in res.items())))
    is_out = res['book']
    for r in ('inc', 'exc', 'ti'):
        if r not in acc:
            lo, hi = fences(x, r)
            if (v > hi or v < lo) != is_out:
                out.append(('NOTE', 'route-disagrees', 'by %s (not accepted by this question) the answer would differ.' % ROUTE_LABEL[r],
                            'fences %s, %s' % (lo, hi)))
    for i, t in enumerate(texts):
        yes = bool(re.match(r'\s*yes', t, re.I))
        no = bool(re.match(r'\s*no', t, re.I))
        right = (yes and is_out) or (no and not is_out)
        if i in keyed and not right:
            lo, hi = fences(x, 'book')
            out.append(('ERROR', 'mc-key-wrong', 'the keyed choice is wrong by the book\'s fences.', '"%s"; value %s; fences %s, %s' % (t, v, lo, hi)))
        if i not in keyed and right:
            out.append(('ERROR', 'mc-wrong-choice-true', 'wrong choice %d is the right answer.' % (i + 1), t))
    if v not in x:
        # the student may add the value to the data before finding the quartiles; the answer must not change
        y = sorted(x + [v])
        lo2, hi2 = fences(y, 'book')
        both = (v > hi2 or v < lo2) == is_out
        out.append(('WARN' if both else 'ERROR', 'value-not-in-data',
                    'the value asked about is not in the data table%s.' % ('' if both else
                    ', and adding it to the data changes the answer'),
                    '%s; fences without it %s, with it %s' % (v, tuple(str(f) for f in fences(x, 'book')), (str(lo2), str(hi2)))))
    return out


def shape(x, r, ratio=Decimal('1.25')):
    q1, q3 = ROUTE_FN[r](x, 25), ROUTE_FN[r](x, 75)
    left, right = q1 - x[0], x[-1] - q3
    if left == right:
        return 'symmetric', left, right
    big, small = max(left, right), min(left, right)
    near = small > 0 and big / small < ratio
    s = 'right' if right > left else 'left'
    return (s + '?' if near else s), left, right


def _check_shape(q, row, spec, texts, keyed, x, acc):
    out = []
    res = {r: shape(x, r) for r in ROUTE_FN if r in acc}
    base = {r: s[0].rstrip('?') for r, s in res.items()}
    if len(set(base.values())) > 1:
        out.append(('WARN', 'routes-disagree', 'the accepted quartile routes give different shapes.',
                    '; '.join('%s whiskers %s and %s' % (r, s[1], s[2]) for r, s in res.items())))
    s, l, r_ = res['book']
    if s.endswith('?'):
        out.append(('WARN', 'shape-near-equal', 'the whiskers are within 25% of each other, so "approximately symmetric" '
                    'is arguable.', 'book whiskers %s (Q1 side) and %s (Q3 side)' % (l, r_)))
    want = s.rstrip('?')
    for i, t in enumerate(texts):
        tl = t.lower()
        says = 'right' if 'right' in tl else 'left' if 'left' in tl else 'symmetric' if 'symmetric' in tl else None
        ok = says == want
        if i in keyed and not ok:
            out.append(('ERROR', 'mc-key-wrong', 'the keyed shape does not match the book\'s whiskers.',
                        '"%s"; whiskers %s (Q1 side) and %s (Q3 side)' % (t, l, r_)))
        if i not in keyed and ok:
            out.append(('ERROR', 'mc-wrong-choice-true', 'wrong choice %d is the right shape.' % (i + 1), t))
    return out


def _check_iqr_interp(q, row, spec, texts, keyed, x, acc):
    out = []
    ok_vals = {round_half_up(v3 - routes_at(x, 25)[r], 2) for r, v3 in routes_at(x, 75).items() if r in acc}
    for i, t in enumerate(texts):
        ns = [n for n in _nums(t) if n != 50]
        if i in keyed:
            if not re.search(r'middle 50', t, re.I):
                out.append(('ERROR', 'mc-key-wrong', 'the keyed choice is not the middle-50% interpretation.', t))
            if ns and not any(round_half_up(n, 2) in ok_vals for n in ns):
                out.append(('ERROR', 'mc-key-number', 'the keyed choice states a value no accepted IQR gives.',
                            '%s vs %s: %s' % (ns[0], ', '.join(map(str, sorted(ok_vals))), t)))
        elif re.search(r'middle 50', t, re.I):
            out.append(('ERROR', 'mc-wrong-choice-true', 'wrong choice %d is also the middle-50%% interpretation.' % (i + 1), t))
        else:
            # the range choice is true when the IQR happens to equal the range (never here, but checked)
            if re.search(r'highest and lowest|all the', t, re.I) and ns and round_half_up(x[-1] - x[0], 2) == round_half_up(ns[0], 2):
                out.append(('ERROR', 'mc-wrong-choice-true', 'wrong choice %d states the range correctly.' % (i + 1), t))
            if re.search(r'average', t, re.I) and ns and round_half_up(sum(x) / len(x), 2) == round_half_up(ns[0], 2):
                out.append(('ERROR', 'mc-wrong-choice-true', 'wrong choice %d states the mean correctly.' % (i + 1), t))
    return out


# --- per-version checks -------------------------------------------------------------------------

def _printed(q, row, spec):
    """{quantity name: value} that the show / show_text columns may refer to."""
    x = data(q, row, spec)
    n = len(x)
    out = {'n': Decimal(n), 'min': x[0], 'max': x[-1], 'median': median(x), 'range': x[-1] - x[0]}
    for P, nm in ((25, 'q1'), (50, 'q2'), (75, 'q3')):
        for r, v in routes_at(x, P).items():
            out['%s_%s' % (nm, r)] = v
        out['loc_' + nm] = location(x, P)
        l = location(x, P)
        out['pos_' + nm] = l.to_integral_value(ROUND_CEILING) if l != l.to_integral_value() else l
    for r in ROUTE_FN:
        out['iqr_' + r] = routes_at(x, 75)[r] - routes_at(x, 25)[r]
        lo, hi = fences(x, r)
        out['lofence_' + r], out['hifence_' + r] = lo, hi
        q1, q3 = ROUTE_FN[r](x, 25), ROUTE_FN[r](x, 75)
        out['lwhisk_' + r], out['rwhisk_' + r] = q1 - x[0], x[-1] - q3
    P = _P(q, row, spec)
    if P is not None:
        out['P'] = Decimal(P)
        l = location(x, P)
        out['loc'] = l
        out['pos'] = l.to_integral_value(ROUND_CEILING) if l != l.to_integral_value() else l
        for r, v in routes_at(x, P).items():
            out['p_' + r] = v
        out['wrongend_inc'] = inc(x, 100 - P)
        out['k_1000'] = inc(x, Decimal(P) / 10)
    v = cellval(q, row, spec, 'x')
    if v is not None:
        out['x'] = v
        le = sum(1 for t in x if t <= v)
        lt = sum(1 for t in x if t < v)
        out['count_le'], out['count_lt'] = Decimal(le), Decimal(lt)
        for r, w in _rank_routes(x, v).items():
            out['rank_' + r] = w
            out['rank_%s_int' % r] = round_half_up(w, 0)
        out['princ_prop'] = cut3(Decimal(lt) / (n - 1))
        out['prexc_prop'] = cut3(Decimal(lt + 1) / (n + 1))
    m = median(x)
    out['count_below_median'] = Decimal(sum(1 for t in x if t < m))
    out['pct_below_median'] = out['count_below_median'] * 100 / n
    return out


def _places(d):
    e = d.as_tuple().exponent
    return -e if isinstance(e, int) and e < 0 else 0


def check_version(q, row, spec):
    out = []
    try:
        shown = data_shown(q, row, spec)
    except Exception as e:
        return [('ERROR', 'inputs', 'data', 'the calculator could not read the data table.', str(e))]
    x = sorted(shown)
    if not shown:
        return [('ERROR', 'inputs', 'data', 'no data values found in the data column.')]
    if shown != x:
        out.append(('WARN', 'data-not-ordered', 'data', 'the table is not in ascending order, though the solution may say it is.'))
    n = cellval(q, row, spec, 'n')
    if n is not None and n != len(x):
        out.append(('ERROR', 'n-mismatch', 'data', 'the stem n does not match the number of values in the table.',
                    'n = %s, %d values' % (n, len(x))))
    v = cellval(q, row, spec, 'x')
    if v is not None and spec['topic'] == 'dis4_percentile_rank' and v not in x:
        out.append(('ERROR', 'value-not-in-data', 'data', 'the value asked about is not one of the data values.', str(v)))
    out += _text_checks(q, row, spec, x)
    out += _design_notes(q, row, spec)
    pr = _printed(q, row, spec)
    for col, name in (spec.get('show') or {}).items():
        got = cellval(q, row, {**spec, 'c': col}, 'c')
        if name not in pr:
            out.append(('WARN', 'spec', 'spec', 'show names an unknown quantity %s.' % name))
            continue
        want = pr[name]
        if got is None:
            out.append(('ERROR', 'printed-missing', 'column %s' % col, 'the column does not hold a number (%s expected).' % name))
        elif round_half_up(want, _places(got)) != got:
            out.append(('ERROR', 'printed-wrong', 'column %s' % col, 'the column does not match %s from the data.' % name,
                        'prints %s, the data give %s' % (got, want.normalize() if isinstance(want, Decimal) else want)))
    for col, names in (spec.get('show_text') or {}).items():
        t = q.render(str(q.cell(_sn(q, spec), col, row)), row)
        ns = _nums(t)
        for name in names:
            want = pr.get(name)
            if want is None:
                continue
            if not any(round_half_up(want, _places(g)) == g for g in ns):
                out.append(('ERROR', 'printed-wrong', 'column %s' % col, 'the text does not show %s from the data.' % name,
                            '%s expected: %s' % (want.normalize(), t[:160].replace('\n', ' '))))
    out += _fr_checks(q, row, spec)
    return out


def covers(q, unit, spec):
    """A five-number-summary screen (the key is a comma list in one box) is graded by _fr_checks in
    check_version, every version: each 100% list must be one accepted route, each accepted route must be
    graded right, each 0% list must be no route. Report it as checked."""
    if spec.get('topic') != 'dis4_five_number' or unit.get('answerType') != 'freeResponse':
        return None
    key = next((a for a in unit.get('answers') or [] if (a.get('credit') or 0) >= 100), None)
    if key is None or not isinstance(_ans_values(q, 0, key), tuple):
        return None
    return 'five-number summary (list), every route'


def _fr_checks(q, row, spec):
    """Every 100% answer is an accepted route; every 0% answer is no route, and is a known slip."""
    out = []
    t = spec['topic']
    acc = design(q, spec)
    R = _route_values(q, row, spec)
    Qd = quantities(q, row, spec)
    wrongs = {k: v for k, v in Qd.items() if v['kind'] == 'wrong'}
    for ui, st in _fr_units(q):
        lab = 'Part %s' % st.get('step', ui + 1)
        answers = st.get('answers') or []
        if not answers:
            continue
        seen_wrong = {}
        for ai, a in enumerate(answers):
            v = _ans_values(q, row, a)
            if v is None:
                out.append(('WARN', 'answer-unread', lab, 'answer %d has no readable value.' % (ai + 1)))
                continue
            da, tol = settings(st, a)
            cr = a.get('credit') or 0
            routes = [r for r, w in R.items() if _match(w, v, da)]
            if cr >= 100:
                good = [r for r in routes if r in acc]
                if not good:
                    if isinstance(v, tuple):
                        mix = _mixed_five(q, row, spec, v, da)
                        why = ('it mixes routes: ' + mix) if mix else 'no single route gives this list'
                    else:
                        ms = [w['label'] for w in wrongs.values() if _match(w['value'], v, da)]
                        why = ('it equals ' + '; '.join(ms)) if ms else ('it equals %s, not accepted by design' % ', '.join(routes) if routes else 'no known route or slip gives it')
                    out.append(('ERROR', 'credit-not-a-route', lab, '100%%-credit answer %d (%s) is not a route the question '
                                'accepts.' % (ai + 1, _ref(a)), '%s: %s' % (_fmt(v), why)))
            else:
                ok_routes = [r for r in routes]
                if ok_routes:
                    out.append(('ERROR', 'wrong-answer-is-right', lab, 'wrong answer %d (%s) equals a legitimate route.' %
                                (ai + 1, _ref(a)), '%s = %s' % (_fmt(v), ', '.join(ROUTE_LABEL[r] for r in ok_routes))))
                elif not isinstance(v, tuple):
                    ms = [w['label'] for w in wrongs.values() if _match(w['value'], v, da)]
                    if not ms:
                        out.append(('WARN', 'wrong-answer-unexplained', lab, 'wrong answer %d (%s) matches no known slip.'
                                    % (ai + 1, _ref(a)), _fmt(v)))
                fb = re.sub(r'\s+', ' ', q.render(a.get('explainError') or '', row)).strip()
                # compared as Learn grades: both rounded to the step's DecimalAccuracy (10.5 and 11 collide at 0 places)
                k = _fmt(tuple(round_half_up(w, da) for w in v) if isinstance(v, tuple) else round_half_up(v, da))
                if k in seen_wrong and seen_wrong[k][1] != fb:
                    out.append(('ERROR', 'wrong-answers-collide', lab, 'wrong answers %d and %d have the same value but '
                                'different feedback; Learn shows only one of them.' % (seen_wrong[k][0] + 1, ai + 1), k))
                seen_wrong.setdefault(k, (ai, fb))
        # a 0% answer equal to a 100% answer
        full = [(_ans_values(q, row, a), settings(st, a)[0]) for a in answers if (a.get('credit') or 0) >= 100]
        for ai, a in enumerate(answers):
            if (a.get('credit') or 0) >= 100:
                continue
            v = _ans_values(q, row, a)
            for fv, da in full:
                if v is not None and _match(fv, v, da):
                    out.append(('ERROR', 'wrong-equals-full', lab, 'wrong answer %d (%s) equals a 100%%-credit answer.' % (ai + 1, _ref(a)), _fmt(v)))
                    break
        if t == 'dis4_five_number':
            for r in acc:
                if r in R and not any(_match(R[r], fv, da) for fv, da in full):
                    out.append(('ERROR', 'right-graded-wrong', lab, '%s is graded wrong.' % ROUTE_LABEL[r], _fmt(R[r])))
    return out


def _mixed_five(q, row, spec, v, da):
    x = data(q, row, spec)
    a, b = routes_at(x, 25), routes_at(x, 75)
    a['location rounded down'], b['location rounded down'] = down(x, 25), down(x, 75)
    q1 = [r for r, w in a.items() if round_half_up(w, da) == round_half_up(v[1], da)]
    q3 = [r for r, w in b.items() if round_half_up(w, da) == round_half_up(v[3], da)]
    if q1 and q3 and not set(q1) & set(q3) - {'location rounded down'}:
        return 'Q1 by %s, Q3 by %s' % ('/'.join(q1), '/'.join(q3))
    return ''


def _ref(a):
    raw = str(boxes(a)[0] if boxes(a) else '')
    cols = re.findall(r'\[([A-Z]+)\](?=,|\s*$)', raw)
    return 'column ' + ','.join(cols) if cols else raw[:30]


def _fmt(v):
    if isinstance(v, tuple):
        return ', '.join(format(w.normalize(), 'f') for w in v)
    return format(v.normalize(), 'f') if isinstance(v, Decimal) else str(v)


ORDINAL = re.compile(r'(?<![\d.])(\d+)\s*(?:\\text\{)?\s*(st|nd|rd|th)\b')
ARTICLE_A = re.compile(r'\b(a|A)\s+([aeiouAEIOU]\w*)')
A_OK = re.compile(r'^(uni|use|usu|uti|one|once|eu|ur[aeiou]|U\.S|US\b)', re.I)


def _suffix(n):
    n = int(n)
    if 10 <= n % 100 <= 20:
        return 'th'
    return {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')


def _student_text(q, row):
    """Every field the student can see in this version, as (where, text)."""
    out = [('stem', q.render(q.d.get('questionStatement') or '', row))]
    for st in q.steps:
        lab = 'Part %s' % st.get('step', q.steps.index(st) + 1)
        for k in ('questionStatement', 'hint', 'solution', 'explainError'):
            if st.get(k):
                out.append(('%s %s' % (lab, k), q.render(st[k], row)))
        for i, a in enumerate(st.get('answers') or []):
            for k in ('text', 'explainError'):
                if a.get(k):
                    out.append(('%s answer %d %s' % (lab, i + 1, k), q.render(a[k], row)))
    return out


def _text_checks(q, row, spec, x):
    out = []
    seen = set()
    cd_fields, cd_text = [], ''
    for where, t in _student_text(q, row):
        flat = re.sub(r'\s+', ' ', t)
        for m in ORDINAL.finditer(flat):
            if m.group(2) != _suffix(m.group(1)) and ('ord', m.group(0)) not in seen:
                seen.add(('ord', m.group(0)))
                out.append(('ERROR', 'ordinal-suffix', where.split(' answer')[0],
                            'a number has the wrong ordinal ending.', '"%s" should end in "%s"' % (m.group(0), _suffix(m.group(1)))))
        for m in ARTICLE_A.finditer(flat):
            if not A_OK.match(m.group(2)) and ('art', m.group(0)) not in seen:
                seen.add(('art', m.group(0)))
                out.append(('ERROR', 'article', where.split(' answer')[0], '"a" before a vowel sound.', '"%s"' % m.group(0)))
        if re.search(r'Challenge Dataset', flat):
            cd_fields.append(where)
            cd_text = cd_text or flat[flat.find('Challenge'):flat.find('Challenge') + 60]
    if cd_fields:
        out.append(('ERROR', 'leftover-label', 'table title', 'the data table title still shows the authoring label '
                    '"Challenge Dataset:" (in the stem, hint, feedback and solution).', '%s (%d fields)' % (cd_text, len(cd_fields))))
    stem = ' '.join(t for w, t in _student_text(q, row) if w == 'stem' or w.endswith('questionStatement'))
    if re.search(r'\bquiz|\bexam\b|test score', stem, re.I) and x[-1] > 100 and not re.search(r'out of|possible|maximum', stem, re.I):
        out.append(('WARN', 'realism-score-over-100', 'data', 'a quiz or test score above 100 with no maximum stated.',
                    'largest score %s' % x[-1]))
    for st in q.steps:
        if st.get('answerType') == 'freeResponse':
            g = str(st.get('explainError') or '')
            if g and '<li' not in g and row == 0:
                out.append(('WARN', 'general-feedback-no-steps', 'Part %s' % st.get('step', 1),
                            'the general feedback lists no steps to check.'))
    return out


def _design_notes(q, row, spec):
    out = []
    acc = design(q, spec)
    named = _note_routes(q)
    for r, why in acc.items():
        if r not in named and row == 0:
            out.append(('WARN', 'route-not-named', 'technology note', '%s is accepted but the technology note does not name it.'
                        % ROUTE_LABEL[r], why))
    R = _route_values(q, row, spec)
    for ui, st in _fr_units(q):
        full = [(_ans_values(q, row, a), settings(st, a)[0]) for a in st.get('answers') or [] if (a.get('credit') or 0) >= 100]
        for r, v in R.items():
            if r in acc or v is None:
                continue
            if not any(_match(v, fv, da) for fv, da in full):
                out.append(('NOTE', 'route-not-accepted', 'Part %s' % st.get('step', ui + 1),
                            '%s is graded wrong (the question does not accept it by design).' % ROUTE_LABEL[r], _fmt(v)))
    return out


def load(q, row, spec):
    x = data(q, row, spec)
    out = {'number of data values': len(x)}
    t = spec['topic']
    P = _P(q, row, spec)
    if P is not None:
        l = location(x, P)
        out['location is a whole number'] = l == l.to_integral_value()
    if t in ('dis4_iqr', 'dis4_five_number', 'dis4_outlier', 'dis4_box_shape', 'dis4_quartile'):
        out['Q1 location is a whole number'] = location(x, 25) == location(x, 25).to_integral_value()
    if t == 'dis4_pct_below_median':
        out['n is even'] = len(x) % 2 == 0
    return out
