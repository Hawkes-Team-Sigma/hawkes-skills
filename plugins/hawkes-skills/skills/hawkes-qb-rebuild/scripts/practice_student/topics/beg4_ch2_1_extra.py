r"""BEG 4e 2.1 calculators the Chapter 2 gate lacked (grading walk 2026-12-05, proposed tool fix).

  ch2_relfreq_meaning {}   2.1.RD1   relative frequency = f / n of the class the stem names; the keyed choice
                                     reads it as the share of the n countries in that one class
  ch2_valid_pct       {}   2.1.TB25  Percent = f / everyone surveyed, Valid Percent = f / everyone who answered,
                                     Cumulative Percent = running Valid Percent; key = Valid Percent of the row
  ch2_round_up        {}   2.1.TB26  class width = range / classes rounded UP; rounding down ends the last class
                                     below the largest value
  ch2_cumulative      {}   2.1.TB28  cumulative frequency = running total of the frequencies; the last one is n

Every value is read from the version's own table and stem, never from the key. The wording rules for the
reason choices are CONCEPT (a person confirms them); the numbers they rest on are computed.
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP

from .beg4_ch2 import plain, stem, rendered, err, nums
from .beg4_ch3 import fill, table_rows
from .beg4_ch7 import _choices, _rules
from .beg4_poisson_normal import _judge

TOPIC_NAMES = ('ch2_relfreq_meaning', 'ch2_valid_pct', 'ch2_round_up', 'ch2_cumulative')
FAMILY = {}
F, T = False, True


def r(x, p):
    return Decimal(x).quantize(Decimal(1).scaleb(-p), ROUND_HALF_UP)


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def rows(q, row):
    return [[c for _, c in rw] for rw in table_rows(fill(q, q.steps[0].get('questionTemplate'), row))]


def ints(s):
    return [int(x) for x in re.findall(r'\d+', s.replace('{,}', ''))]


# --- 2.1.RD1 ---------------------------------------------------------------------------------------
def rd1(q, row):
    R = [(ints(c[0]), ints(c[1])[0]) for c in rows(q, row) if len(c) >= 2 and len(ints(c[0])) == 2]
    n = sum(f for _, f in R)
    s = stem(q, row)
    m = re.search(r'for the (\d+)\D+?(\d+) class is (\d+(?:\.\d+)?)', s)
    lo, hi, rf = int(m.group(1)), int(m.group(2)), Decimal(m.group(3))
    f = dict((tuple(k), v) for k, v in R)[(lo, hi)]
    return n, f, rf


def rd1_version(q, row):
    n, f, rf = rd1(q, row)
    out = []
    if r(Decimal(f) / n, 3) != rf:
        out.append(err('value-wrong', 'stem', 'the relative frequency shown is not f / n.', '%s vs %s/%s' % (rf, f, n)))
    if str(n) not in stem(q, row):
        out.append(err('n-cell', 'stem', 'the total is not the table total.', n))
    return out


# --- 2.1.TB25 --------------------------------------------------------------------------------------
def tb25(q, row):
    body, ans, miss, tot = [], None, None, None
    for c in rows(q, row):
        if len(c) < 3 or not re.fullmatch(r'\d+', c[1].replace(' ', '')):
            continue
        name, f = c[0], int(c[1].replace(' ', ''))
        # SPSS labels since the 2026-12-05 walk: Total (answered), Missing System, Total (surveyed)
        if name.startswith('Total who') or (name == 'Total' and ans is None):
            ans = f
        elif name.startswith('Did not') or name.startswith('Missing'):
            miss = f
        elif name.startswith('Total surveyed') or name == 'Total':
            tot = f
        else:
            body.append((name, f, [Decimal(x) for x in c[2:5]]))
    return body, ans, miss, tot


def tb25_version(q, row):
    body, A, M, N = tb25(q, row)
    out = []
    if sum(f for _, f, _ in body) != A or A + M != N:
        out.append(err('totals', 'table', 'the frequencies do not add to the totals.', (A, M, N)))
    cum = 0
    for name, f, (p, vp, cp) in body:
        cum += f
        want = (r(Decimal(f) * 100 / N, 1), r(Decimal(f) * 100 / A, 1), r(Decimal(cum) * 100 / A, 1))
        if (p, vp, cp) != want:
            out.append(err('table-vs-data', 'table', 'a Percent, Valid Percent or Cumulative Percent is not computed from the frequencies.',
                           '%s %s vs %s' % (name, (p, vp, cp), want)))
    return out


# --- 2.1.TB26 --------------------------------------------------------------------------------------
def tb26(q, row):
    s = stem(q, row)
    mn, mx = [Decimal(x) for x in re.search(r'smallest value was ([\d.]+) and the largest was ([\d.]+)', s).groups()]
    k = int(re.search(r'with (\d+) classes', s).group(1))
    w = Decimal(re.search(r'class width of ([\d.]+)', s).group(1))
    # 2.1-B1 (2026-12-05) took the "last class ends at" sentence out of the stem: the end is worked out
    # from the stem's own numbers (whole-number counts, so a class ends 1 below the next lower limit)
    m = re.search(r'last class ends at ([\d.]+)', s)
    end = Decimal(m.group(1)) if m else mn + k * w - 1
    return mn, mx, k, w, end


def tb26_version(q, row):
    mn, mx, k, w, end = tb26(q, row)
    out = []
    qt = (mx - mn) / k
    if w != math.floor(qt) or qt == math.floor(qt):
        out.append(err('value-wrong', 'stem', 'the width is not the quotient rounded down, or the quotient is whole.', (qt, w)))
    if end != mn + k * w - 1:
        out.append(err('value-wrong', 'stem', 'the last class does not end where k classes of width w end.', (end, mn + k * w - 1)))
    if mn + k * math.ceil(qt) - 1 < mx:
        out.append(err('value-wrong', 'stem', 'rounding up would not reach the largest value either.', mx))
    return out


# --- 2.1.TB28 --------------------------------------------------------------------------------------
def tb28(q, row):
    R = [(ints(c[1])[0], ints(c[2])[0]) for c in rows(q, row) if len(c) >= 3 and ints(c[1]) and ints(c[2])]
    n = int(re.search(r' for (\d+) ', stem(q, row)).group(1))
    f = [a for a, _ in R]
    cf = [b for _, b in R]
    true = [sum(f[:i + 1]) for i in range(len(f))]
    return n, f, cf, true


def check_version(q, row, spec):
    fn = {'ch2_relfreq_meaning': rd1_version, 'ch2_valid_pct': tb25_version, 'ch2_round_up': tb26_version}.get(spec['topic'])
    return fn(q, row) if fn else []


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    ch = _choices(q, row, unit)
    J = lambda truth, what: _judge(ch, truth, what)
    if t == 'ch2_relfreq_meaning':
        n, f, rf = rd1(q, row)
        pct = r(Decimal(f) * 100 / n, 1)
        lo, hi = re.search(r'for the (\d+)\D+?(\d+) class is', stem(q, row)).groups()
        return J(_rules([(r'or less', F), (r'randomly chosen person', F), (r'full range of possible', F),       # CONCEPT
                         (r'^About ([\d.]+)% of the (\d+) countries .* falls in the',
                          lambda m: Decimal(m.group(1)) == pct and int(m.group(2)) == n),
                         (r'^About ([\d.]+)% of the countries and territories have a life expectancy in the (\d+)\D+?(\d+) range',
                          lambda m: Decimal(m.group(1)) == pct and m.group(2, 3) == (lo, hi))]), '%s of %s = %s%%' % (f, n, pct))
    if t == 'ch2_valid_pct':
        body, A, _, _ = tb25(q, row)
        name = re.search(r'chose (.*?)\?', stem(q, row)).group(1).strip('“”"')
        f = dict((b[0], b[1]) for b in body)[name]
        vp = r(Decimal(f) * 100 / A, 1)
        return J(lambda s: (Decimal(s.rstrip('%').strip()) == vp) if re.fullmatch(r'[\d.]+ ?%', s) else None,
                 '%s / %s answered = %s%%' % (f, A, vp))
    if t == 'ch2_round_up':
        mn, mx, k, w, end = tb26(q, row)
        down_misses = end < mx
        return J(_rules([(r'^Yes; the class width should have been rounded up', down_misses),
                         (r'^Yes; the number of classes should have been increased', F),                          # CONCEPT
                         (r'^No;', not down_misses)]), 'last class ends at %s, largest value %s' % (end, mx))
    if t == 'ch2_cumulative':
        n, f, cf, true = tb28(q, row)
        return J(_rules([(r'^Yes; the cumulative frequencies do not reach', sum(f) == n and cf[-1] != n),
                         (r'^Yes; the frequencies do not add up', sum(f) != n),
                         (r'^Yes; the cumulative frequency of the first class should have been zero', F),          # CONCEPT
                         (r'^No;', cf == true and cf[-1] == n)]), 'f %s, cf %s, n %s' % (f, cf, n))
    return None
