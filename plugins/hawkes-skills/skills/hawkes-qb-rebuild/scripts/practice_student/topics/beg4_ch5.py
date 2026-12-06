r"""BEG 4e Chapter 5 calculators (5.1 discrete random variables and expected value, 5.2 binomial, 5.3 Poisson,
5.4 hypergeometric), built for the 2026-12-02 Chapter 5 gate folder (49 questions; 5.3.TB7-TB16, 5.3.CQ7 and
5.3.CQ8 keep their beg4_poisson_normal topics).

Method (BEG3 Chapter 5; the BEG4 files follow it):
  5.1  E(X) = sum x P(X = x); sigma^2 = sum x^2 P(X = x) - mu^2, sigma = sqrt(sigma^2). E(aX) = a E(X). A discrete
       random variable is found by counting; a measurement is continuous.
  5.2  P(X = x) = nCx p^x (1 - p)^(n - x); mu = np, sigma = sqrt(np(1 - p)); cumulative table P(X <= x) to 4 places,
       P(X > k) = 1 - P(X <= k), P(X >= k) = 1 - P(X <= k - 1). Binomial probabilities to four places.
  5.3  P(X = x) = e^(-lambda) lambda^x / x!; mu = sigma^2 = lambda; lambda is scaled to the length of the interval.
  5.4  P(X = x) = kCx (N-k)C(n-x) / NCn; mu = n k / N, sigma^2 = n k (N - k)(N - n) / (N^2 (N - 1)).

Everything is worked from what the STUDENT sees (stem, table, the question of each part), never from the key,
distractor or Solution cells: the numbers are read out of the rendered words and tables, and every probability is
computed exactly (fractions for binomial and hypergeometric, 40-digit Decimal exp for Poisson). Every stored 0%
free-response answer must be a mistake this module computes AND the mistake its own feedback names
(wrong-answer-unexplained, feedback-mismatch, feedback-unread). Every multiple-choice choice is judged from its
words. A screen that rests on a definition or a judgement is marked CONCEPT: the calculator only shows that the
key agrees with the rule written here, so a person still confirms it. Technology cards: every decimal a card shows
must be an input of the version or one of the version's computed values rounded to the places it shows
(card-number); the practice student separately grades each card's final value.

Spec {"topic": name} (no columns: nothing is read from a cell the student does not see as such):
  ch5_discrete      5.1.CQ1   CONCEPT (count / measurement / no quantity named)
  ch5_ev_table      5.1.CQ2   E(X), its 4 product steps and the sum; Step 1 formula choices evaluated on the table;
                              Part 2 CONCEPT; Part 3 E(aX) choices evaluated
  ch5_ev_claims     5.1.CQ3   stated E(X) vs the table; mode, median and "exactly" choices computed; average CONCEPT
  ch5_ev_game       5.1.CQ4   stated E(X) vs the table; sign, "fair" (E = 0) computed
  ch5_suppliers     5.1.CQ5   both E(X); which is lower computed; the other three reasons CONCEPT
  ch5_plan          5.1.RD1   expected payout vs price computed; the reasons of the wrong choices CONCEPT
  ch5_returns       5.1.RD2   both standard deviations (two boxes) and the three stored mistakes; Part 2 larger SD
  ch5_life          5.1.RD3   the four Step-By-Step values; which expected gain is larger
  ch5_guess_mean    5.2.CQ1   n/c and its three mistakes; Part 2 CONCEPT; Part 3 the score against the mean
  ch5_binom_who     5.2.CQ2   CONCEPT (two outcomes by reclassifying; the stem's facts checked)
  ch5_binom_pmf     5.2.CQ3   P(X = x), its three mistakes, the Solution table, the stem's "most likely" claim
  ch5_binom_interp  5.2.CQ4   stated P(X = x) computed; CONCEPT reading of a group probability
  ch5_binom_center  5.2.CQ5   the two means; which is larger
  ch5_binom_usual   5.2.CQ6   mu, sigma, their mistakes, mu +/- 2 sigma (with sigma rounded as the Solution does,
                              and exact: a version where the two disagree is reported)
  ch5_binom_tail    5.2.CQ7, CQ8, CQ9, CQ11   P(X > k) / P(X >= k) by technology and by the table, their mistakes,
                              the cumulative table excerpt cell by cell, Part 2 against the stem's threshold
  ch5_binom_zero    5.2.CQ10  (1 - p)^n, its mistakes, both table excerpts, Part 2 comparison
  ch5_binom_table   5.2.RD1   the stem's table cell by cell; mode; P(X = n)
  ch5_kickers       5.2.RD2   the table's mean and SD from n and the rate; smaller SD; Part 2 CONCEPT
  ch5_binom_exact   5.2.TB25  np and P(X = np) computed; the two "correct" claims CONCEPT
  ch5_zero_defects  5.2.TB29  (1 - p)^n computed; reasons CONCEPT
  ch5_poisson_is    5.3.CQ1   CONCEPT (a count of independent events in an interval)
  ch5_lambda        5.3.CQ2   Part 1 CONCEPT; Part 2 lambda scaled to the new interval; Part 3 e^(-lambda) evaluated
  ch5_poisson_interp 5.3.CQ3  stated P(X = x) computed; "at least", "on average" computed; group share CONCEPT
  ch5_poisson_model 5.3.CQ4   CONCEPT (no fixed number of trials; the rate is not a maximum)
  ch5_poisson_scale 5.3.CQ5   lambda scaled, sqrt(lambda); every choice's pair computed
  ch5_poisson_atleast 5.3.CQ6 1 - e^(-lambda) computed; "exactly one", "none", "on average" computed
  ch5_shoebill      5.3.RD1   lambda, P(X = 2), P(X >= 1): every choice computed
  ch5_hurricanes    5.3.RD2   P(X >= 3) and its three mistakes as percents; Part 2 count per generation
  ch5_goals         5.3.RD3   P(X = 0) and its mistakes; Part 2 expected 0-0 matches in the season
  ch5_hyper_why     5.4.CQ1   CONCEPT
  ch5_hyper_params  5.4.CQ2   (N, n, k) read from the words, three boxes; the three swaps
  ch5_hyper_interp  5.4.CQ3-CQ6  stated P(X = x) computed; "at least" and population share computed; rest CONCEPT
  ch5_hyper_binom   5.4.CQ7   hypergeometric P(X = x), the binomial value in the stem, cumulative mistakes;
                              Part 2: n / N at most 5% (book rule of thumb) computed, reasons CONCEPT
  ch5_hyper_tail    5.4.CQ8   binomial against hypergeometric on a grid: upper tails and typical counts
  ch5_walleye       5.4.RD1   N = n k / x, 35% of it (both roundings), the low end; mistakes
  ch5_walleye2      5.4.RD2   both means, both SDs (two boxes), the stored mistakes; coefficient of variation
"""
import html as _html
import itertools
import math
import re
from decimal import Decimal, getcontext
from fractions import Fraction

from qrender import settings, accepts, boxes, round_half_up, html_to_text, asked_places, key_places
from .gate_common import D, render_safe, numbers
from .beg4_poisson_normal import _judge
from .beg4_ch2 import err

getcontext().prec = 40

TOPIC_NAMES = ('ch5_discrete', 'ch5_ev_table', 'ch5_ev_claims', 'ch5_ev_game', 'ch5_suppliers', 'ch5_plan', 'ch5_returns',
               'ch5_life', 'ch5_guess_mean', 'ch5_binom_who', 'ch5_binom_pmf', 'ch5_binom_interp', 'ch5_binom_center',
               'ch5_binom_usual', 'ch5_binom_tail', 'ch5_binom_zero', 'ch5_binom_table', 'ch5_kickers', 'ch5_binom_exact',
               'ch5_zero_defects', 'ch5_poisson_is', 'ch5_lambda', 'ch5_poisson_interp', 'ch5_poisson_model',
               'ch5_poisson_scale', 'ch5_poisson_atleast', 'ch5_shoebill', 'ch5_hurricanes', 'ch5_goals', 'ch5_hyper_why',
               'ch5_hyper_params', 'ch5_hyper_interp', 'ch5_hyper_binom', 'ch5_hyper_tail', 'ch5_walleye', 'ch5_walleye2')
FAMILY = {'ev': 'expected value E(X)', 'prod': 'the product x P(X = x)', 'sd2': 'the two standard deviations',
          'gain_a': 'the expected gain of the first policy', 'profit_a': 'the expected profit of the first policy',
          'gain_b': 'the expected gain of the second policy', 'profit_b': 'the expected profit of the second policy',
          'bmean': 'the binomial mean', 'bsd': 'the binomial standard deviation', 'bpmf': 'the binomial P(X = x)',
          'tail': 'the binomial tail probability', 'p0': 'P(X = 0)', 'Nnk': 'N, n and k', 'hyp': 'the hypergeometric P(X = x)',
          'Nest': 'the population estimate', 'quota': 'the catch limit', 'means2': 'the two means', 'sds2': 'the two standard deviations'}
F, T = False, True
UNREAD = Decimal(-999999)


# --- reading what the student sees ------------------------------------------------------------

def _clean(s):
    s = s.replace('⁢', ' ').replace('⁡', ' ').replace(' ', ' ').replace('\xa0', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def txt(q, s, row):
    """The words of a field as the student reads them: every value filled in, a "<" or ">" of the math kept,
    figures, styles and comments removed, a comma of a big number kept."""
    s = re.sub(r'<svg.*?</svg>|<style.*?</style>|<!--.*?-->', ' ', str(s or ''), flags=re.S)

    def ex(m):
        t = q.expr_text(int(m.group(1)), row, [])
        return ' ' + t.replace('<', ' LT ').replace('>', ' GT ') + ' '
    s = re.sub(r'@Expression\[(\d+)\]', ex, s)
    s = q._sub_vars(s, row, [])
    s = re.sub(r'<(?:br|/p|/div|/td|/th|/li|/tr|/caption)[^>]*>', r'\g<0> ', s)
    t = _clean(html_to_text(s)).replace(' LT ', ' < ').replace(' GT ', ' > ').replace('{,}', ',')
    t = t.replace('’', "'").replace('−', '-')
    t = re.sub(r'([(\[“]) ', r'\1', t)
    t = re.sub(r' ([,.;:)\]”%])', r'\1', t)
    return re.sub(r'(\d) -(?=[a-z])', r'\1-', t)


def head(q, row):
    return txt(q, q.d.get('questionHeader') or '', row)


def ask(q, row, i=0):
    """The stem and the question of one part."""
    return (head(q, row) + ' ' + txt(q, q.steps[i].get('questionStatement') or '', row)).strip()


def sol(q, row, i=0):
    return txt(q, q.steps[i].get('solution'), row)


def body(s):
    """A tutor field after its restated stem (the Header / Body divider)."""
    p = re.split(r'<br />\r?\n<br />\r?\n', s or '', maxsplit=1)
    return p[1] if len(p) == 2 else p[0]


NUMS = re.compile(r'(?<![\w.])-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?')


def nums(t):
    """Every number in a text, signed, as a Decimal (a comma of a big number dropped)."""
    out = []
    for m in NUMS.finditer(t or ''):
        try:
            out.append(Decimal(m.group(0).replace(',', '')))
        except Exception:
            pass
    return out


def N1(pat, t, cast=Decimal):
    m = re.search(pat, t or '')
    if not m:
        return None
    try:
        return cast(m.group(1).replace(',', ''))
    except Exception:
        return None


def safe_numbers(q, s, row):
    return numbers(_clean(render_safe(q, re.sub(r'<style.*?</style>', ' ', s or '', flags=re.S), row)))


def need(q, row, i, want, where='solution'):
    got = safe_numbers(q, body(q.steps[i].get(where)), row)
    bad = [str(v) for v in want if abs(D(str(v))) not in got]
    return [err('solution-line', 'Part %d %s' % (i + 1, where), 'a value the Solution needs is missing or wrong.', ', '.join(bad))] if bad else []


def fr(x):
    x = Fraction(x)
    return Decimal(x.numerator) / Decimal(x.denominator)


def R(x, dp):
    return round_half_up(fr(x) if isinstance(x, Fraction) else Decimal(x), dp)


def unread(what, ex=''):
    return [err('cannot-read-data', 'stem', 'the calculator could not read %s.' % what, str(ex)[:220])]


def choices(q, row, unit):
    return [(txt(q, a.get('text') or '', row).rstrip(), (a.get('credit') or 0) >= 100) for a in unit.get('answers') or []]


def rules(rs):
    def truth(s):
        for pat, res in rs:
            m = re.search(pat, s, re.I)
            if m:
                return res(m) if callable(res) else res
        return None
    return truth


def where(q, unit):
    """(part index, Step-By-Step index or None) of a screen."""
    for i, st in enumerate(q.steps):
        if st is unit:
            return i, None
        for j, s in enumerate(st.get('stepByStep') or []):
            if s is unit:
                return i, j
    return None, None


def tables(q, h, row):
    """[{'caption': text, 'rows': [[cell text, ...], ...]}] of every table in a field, values filled in."""
    out = []
    h = re.sub(r'@Expression\[(\d+)\]', lambda m: ' ' + q.expr_text(int(m.group(1)), row, []) + ' ', str(h or ''))
    h = q._sub_vars(h, row, [])
    for t in re.findall(r'<table\b.*?</table>', h, re.S):
        cap = re.search(r'<caption[^>]*>(.*?)</caption>', t, re.S)
        rows = []
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', t, re.S):
            rows.append([_clean(_html.unescape(re.sub(r'<span class="sr-only">.*?</span>|<[^>]+>', ' ', c))).replace('−', '-')
                         for c in re.findall(r'<t[hd]\b[^>]*>(.*?)</t[hd]>', tr, re.S)])
        c = re.sub(r' ([,.;:)])', r'\1', _clean(_html.unescape(re.sub(r'<[^>]+>', ' ', cap.group(1))))) if cap else ''
        out.append({'caption': c, 'rows': rows})
    return out


def two_col(tab):
    """[(x, p)] of a two-column distribution table (header row skipped)."""
    out = []
    for r in tab['rows']:
        if len(r) == 2:
            try:
                out.append((Decimal(r[0].replace('$', '').replace(',', '').replace(' ', '')), Decimal(r[1])))
            except Exception:
                pass
    return out


# --- exact distributions --------------------------------------------------------------------------

def C(n, r):
    return math.comb(int(n), int(r)) if 0 <= int(r) <= int(n) else 0


def bpmf(n, x, p):
    p = Fraction(p)
    return C(n, x) * p ** int(x) * (1 - p) ** (int(n) - int(x)) if 0 <= int(x) <= int(n) else Fraction(0)


def bcdf(n, x, p):
    return sum((bpmf(n, k, p) for k in range(0, int(x) + 1)), Fraction(0))


def ppmf(lam, x):
    lam = Decimal(lam)
    return (-lam).exp() * lam ** int(x) / math.factorial(int(x))


def pcdf(lam, x):
    return sum((ppmf(lam, k) for k in range(0, int(x) + 1)), Decimal(0))


def hpmf(N, k, n, x):
    return Fraction(C(k, x) * C(N - k, n - x), C(N, n))


def hcdf(N, k, n, x):
    return sum((hpmf(N, k, n, j) for j in range(0, int(x) + 1)), Fraction(0))


def dec(x):
    return fr(x) if isinstance(x, (Fraction, int)) else Decimal(x)


# --- quantities ------------------------------------------------------------------------------------

def put(Q, name, fam, kind, value, label, fb=None):
    """A quantity; fb = the words the feedback of a stored wrong answer with this value must contain (regex)."""
    v = tuple(dec(x) for x in value) if isinstance(value, tuple) else dec(value)
    Q[name] = {'family': fam, 'kind': kind, 'value': v, 'label': label, 'tags': set(), 'feedback_expected': False, 'fb': fb}


def family_of_text(question, prefix):
    t = (question + ' ' + prefix).lower().replace('−', '-')
    for pat, fam in ((r'calculate and interpret the expected value|add the products found above', 'ev'),
                     (r'find the value of x ?⋅ ?p ?\(', 'prod'),
                     (r'standard deviation of the annual return for each', 'sd2'),
                     (r'expected gain per customer, e ?\(x\), for the mississippi', 'gain_a'),
                     (r'expected profit if the company sells this mississippi', 'profit_a'),
                     (r'expected gain per customer, e ?\(x\), for the california', 'gain_b'),
                     (r'expected profit if the company sells this california', 'profit_b'),
                     (r'what is the expected value of x\?|find the mean number of people', 'bmean'),
                     (r'find the standard deviation of the number who test positive', 'bsd'),
                     (r'construct the binomial probability distribution', 'bpmf'),
                     (r'find p ?\(x ?> ?\d+\)|guesses on all questions passes|at least \d+ heads in \d+ flips', 'tail'),
                     (r'shipment has no defective', 'p0'),
                     (r'identify the population size', 'Nnk'),
                     (r'find the actual probability that exactly', 'hyp'),
                     (r'estimate the total number of', 'Nest'),
                     (r'how many walleye is that', 'quota'),
                     (r'expected number of recaptured fish', 'means2'),
                     (r'standard deviation of the number of recaptured fish', 'sds2')):
        if re.search(pat, t):
            return fam
    return None


# 5.1 ---------------------------------------------------------------------------------------------

def dist_of(q, row, which=0, field=None):
    """[(x, p)] of the which-th distribution table the student sees (header, else Part 1 question)."""
    h = (q.d.get('questionHeader') or '') + ' ' + (q.steps[0].get('questionStatement') or '') if field is None else field
    T_ = [two_col(t) for t in tables(q, h, row)]
    T_ = [t for t in T_ if t]
    return T_[which] if len(T_) > which else []


def ev(d):
    return sum((x * p for x, p in d), Decimal(0))


def ev_facts(q, row):
    d = dist_of(q, row)
    a = N1(r'(?:Each traveler (?:pays|is charged) (?:a )?|company earns )\$ ?(\d+(?:\.\d+)?)', txt(q, q.steps[2].get('questionStatement'), row))
    return d, a


def returns_facts(q, row):
    """The two distributions of 5.1.RD2 with each range at its midpoint (the stem: -15% lowest, 35% highest)."""
    h = head(q, row)
    lo, hi = N1(r'with (-?\d+)% for the lowest range', h), N1(r'and (-?\d+)% for the highest', h)
    out = []
    for t in tables(q, q.d.get('questionHeader') or '', row):
        d = []
        for r in t['rows'][1:]:
            if len(r) != 2:
                continue
            lab = r[0].replace(' ', '')
            m = re.fullmatch(r'(-?\d+)%tounder(-?\d+)%', lab)
            if m:
                x = (Decimal(m.group(1)) + Decimal(m.group(2))) / 2
            elif lab.startswith('below'):
                x = lo
            elif lab.endswith('ormore'):
                x = hi
            else:
                x = None
            if x is None:
                return None
            d.append((x, Decimal(r[1])))
        out.append(d)
    return out if len(out) == 2 and lo is not None and hi is not None else None


def var_parts(d):
    mu = ev(d)
    s2 = sum((x * x * p for x, p in d), Decimal(0))
    return mu, s2, s2 - mu * mu


def life_facts(q, row):
    t = ask(q, row)
    prem = N1(r'for \$ ?(\d+) per month', t)
    a = re.search(r'In (\w+), where the CDC reports a (?:\d{4} )?death rate of (\d+(?:\.\d+)?) deaths per ([\d,]+) residents.*?offers a \$ ?([\d,]+) policy', t)
    b = re.search(r'In (\w+), where the death rate is lower at (\d+(?:\.\d+)?) per ([\d,]+), the company can offer a larger \$ ?([\d,]+) policy', t)
    n = N1(r'sells ([\d,]+) policies in each state', t)
    if not (prem and a and b and n):
        return None
    pa = Decimal(a.group(2)) / Decimal(a.group(3).replace(',', ''))
    pb = Decimal(b.group(2)) / Decimal(b.group(3).replace(',', ''))
    ga = 12 * prem - Decimal(a.group(4).replace(',', '')) * pa
    gb = 12 * prem - Decimal(b.group(4).replace(',', '')) * pb
    return {'A': a.group(1), 'B': b.group(1), 'ga': ga, 'gb': gb, 'n': n, 'pa': pa, 'pb': pb, 'prem': prem,
            'payA': Decimal(a.group(4).replace(',', '')), 'payB': Decimal(b.group(4).replace(',', '')),
            'ra': a.group(2), 'rb': b.group(2), 'per': a.group(3)}


# 5.2 ---------------------------------------------------------------------------------------------

def pct(t, pat):
    v = N1(pat, t)
    return None if v is None else Fraction(v) / 100


def tail_facts(q, row):
    """(n, p, k, event 'gt' / 'ge', threshold of Part 2) from the words of 5.2.CQ7, CQ8, CQ9, CQ11."""
    h, p1 = head(q, row), txt(q, q.steps[0].get('questionStatement'), row)
    p2 = txt(q, q.steps[1].get('questionStatement'), row) if len(q.steps) > 1 else ''
    # "operates an aircraft with N seats" (2026-12-02); "operates a N-seat aircraft" before it
    m = re.search(r'has (\d+) appointment slots in a day\. To allow for no-shows, it books (\d+) patients', h) or \
        re.search(r'operates an aircraft with (\d+) seats\. To allow for no-shows, it sells (\d+) tickets', h) or \
        re.search(r'operates an? (\d+)-seat aircraft\. To allow for no-shows, it sells (\d+) tickets', h)
    if m and re.search(r'P\(X > %s\)' % m.group(1), p1):
        return int(m.group(2)), pct(h, r'shows up independently with a probability of (\d+)%'), int(m.group(1)), 'gt', Fraction(1, 2), 'majority'
    m = re.search(r'plants (\d+) of these seeds', h) or re.search(r'buys a lot of (\d+) of these phones', h)
    k = N1(r'Find P\(X > (\d+)\)', p1, int)
    if m and k is not None and re.search(r'more than (?:one|%d) (?:phones? in the lot fails|of the planted seeds fails)' % k, p1):
        th = N1(r'only if its probability is less than (\d+(?:\.\d+)?)', p2)
        return int(m.group(1)), pct(h, r'independently with a probability of (\d+)%'), k, 'gt', Fraction(th) if th else None, 'negligible'
    m = re.search(r'A quiz has (\d+) multiple-choice questions, each with (\d+) answer choices and one correct answer\. A student passes by answering at least (\d+) questions correctly', h)
    if m and 'guesses on all questions passes' in p1:
        th = N1(r'good chance as a probability of at least (\d+(?:\.\d+)?)', p2)
        return int(m.group(1)), Fraction(1, int(m.group(2))), int(m.group(3)), 'ge', Fraction(th) if th else None, 'good'
    m = re.search(r'lands heads independently with a probability of 50%\. To test this, \w+ flips the coin (\d+) times and gets (\d+) heads', h)
    if m and re.search(r'at least %s heads in %s flips' % (m.group(2), m.group(1)), p1):
        th = N1(r'unlikely for a fair coin if its probability is less than (\d+(?:\.\d+)?)', p2)
        return int(m.group(1)), Fraction(1, 2), int(m.group(2)), 'ge', Fraction(th) if th else None, 'unlikely'
    return None


def tail_value(n, p, k, ev_):
    return {'gt': 1 - bcdf(n, k, p), 'ge': 1 - bcdf(n, k - 1, p), 'eq': bpmf(n, k, p), 'le': bcdf(n, k, p),
            'lt': bcdf(n, k - 1, p)}[ev_]


def zero_facts(q, row):
    h = head(q, row)
    n, p = N1(r'orders a shipment of (\d+) ', h, int), pct(h, r'defective (?:\(fails to bloom\) )?independently with probability (\d+)%')
    p2 = txt(q, q.steps[1].get('questionStatement'), row)
    n2, q2 = N1(r'ships (\d+) [\w ]+ per shipment', p2, int), pct(p2, r'defective (?:\(fails to bloom\) )?independently with probability (\d+)%')
    return (n, p, n2, q2) if None not in (n, p, n2, q2) else None


def usual_facts(q, row):
    h = head(q, row)
    n = N1(r'screens (\d+) adults', h, int)
    p = pct(h, r'with a probability of (\d+)%')
    p3 = txt(q, q.steps[2].get('questionStatement'), row)
    s = N1(r'is a result of (\d+) positive tests usual', p3, int)
    if not re.search(r'^Values within μ ?± ?2 ?σ are considered usual', p3):
        return None
    return (n, p, s) if None not in (n, p, s) else None


def guess_facts(q, row):
    h = head(q, row)
    m = re.search(r'quiz has (\d+) questions, each with (\d+) answer choices', h)
    s = N1(r'actually got (\d+) questions correct', txt(q, q.steps[2].get('questionStatement'), row), int)
    return (int(m.group(1)), int(m.group(2)), s) if m and s is not None else None


def pmf_facts(q, row):
    h = head(q, row)
    p = pct(h, r'each unit passes final inspection independently with a probability of (\d+)%')
    n = N1(r'tests a batch of (\d+) units, and X is the number of units in the batch that pass inspection', h, int)
    if p is None or n is None:
        # "each prototype circuit board passes an accelerated stress test independently with a probability of 30%. An
        # engineer tests a batch of 6 boards, and X is the number of boards in the batch that pass the test." (Ch5 walk A13)
        p = pct(h, r'each [\w -]+? passes [\w -]+? independently with a probability of (\d+)%')
        n = N1(r'tests a batch of (\d+) (\w+), and X is the number of \2 in the batch that pass', h, int)
    x = N1(r'find P\(X=(\d+)\)', txt(q, q.steps[0].get('questionStatement'), row).replace(' ', ''), int)
    if x is None:
        x = N1(r'(?:find|Enter)P\(X=(\d+)\)', txt(q, q.steps[0].get('questionStatement'), row).replace(' ', ''), int)
    return (n, p, x) if None not in (n, p, x) else None


# 5.3 ---------------------------------------------------------------------------------------------

UNIT_MIN = {'minute': 1, 'hour': 60, 'day': 1440}


def minutes(words):
    w = words.lower().strip()
    m = re.fullmatch(r'(?:one |an? )?(minute|hour|day)', w)
    if m:
        return UNIT_MIN[m.group(1)]
    if w in ('half an hour', 'half-hour', 'a half hour'):
        return 30
    m = re.fullmatch(r'(\d+) ?-? ?(minutes?|hours?)', w)
    if m:
        return int(m.group(1)) * (1 if m.group(2).startswith('minute') else 60)
    return None


# --- quantities by topic ---------------------------------------------------------------------------

NEEDED = {'ch5_ev_table': ['ev'], 'ch5_returns': ['sd2'], 'ch5_life': ['gain_a', 'profit_a', 'gain_b', 'profit_b'],
          'ch5_guess_mean': ['bmean'], 'ch5_binom_pmf': ['bpmf'], 'ch5_binom_usual': ['bmean', 'bsd'], 'ch5_binom_tail': ['tail'],
          'ch5_binom_zero': ['p0'], 'ch5_hyper_params': ['Nnk'], 'ch5_hyper_binom': ['hyp'], 'ch5_walleye': ['Nest', 'quota'],
          'ch5_walleye2': ['means2', 'sds2']}


def quantities(q, row, spec):
    t, Q = spec['topic'], {}
    if t == 'ch5_ev_table':
        d, _ = ev_facts(q, row)
        if d:
            E = ev(d)
            put(Q, 'ev', 'ev', 'right', E, 'sum of x P(X = x) from the table')
            put(Q, 'ev_one', 'ev', 'wrong', sum(p for _, p in d), 'the probabilities added', r'add to the same total|is the sum of the probabilities, not')
            put(Q, 'ev_avg', 'ev', 'wrong', E / len(d), 'the sum of the products divided by the number of values',
                r'not found by dividing by the number of values|not that sum divided by %d' % len(d))
            put(Q, 'ev_add', 'ev', 'wrong', sum((x + p for x, p in d), Decimal(0)), 'each value added to its probability',
                r'multiplied by its probability, not added')
            put(Q, 'ev_plain', 'ev', 'wrong', sum(x for x, _ in d) / len(d), 'the plain mean of the values',
                r'not found by dividing by the number of values')
    elif t == 'ch5_returns':
        f = returns_facts(q, row)
        if f:
            (m1, s1, v1), (m2, s2, v2) = var_parts(f[0]), var_parts(f[1])
            put(Q, 'sd2', 'sd2', 'right', (v1.sqrt(), v2.sqrt()), 'sqrt(sum x^2 P - mu^2) for each investment')
            put(Q, 'sd2_var', 'sd2', 'wrong', (v1, v2), 'the variances', r'formula gives the variance|take the square root of the variance')
            put(Q, 'sd2_nomu', 'sd2', 'wrong', (s1.sqrt(), s2.sqrt()), 'mu^2 not subtracted', r'subtracts the square of the mean from the sum')
            put(Q, 'sd2_mu', 'sd2', 'wrong', ((s1 - m1).sqrt(), (s2 - m2).sqrt()), 'mu subtracted, not mu^2', r'square of the mean, not the mean itself')
    elif t == 'ch5_life':
        f = life_facts(q, row)
        if f:
            put(Q, 'gain_a', 'gain_a', 'right', f['ga'], 'annual premium less payout times P(death), first state')
            put(Q, 'profit_a', 'profit_a', 'right', f['ga'] * f['n'], 'the expected gain times the policies sold, first state')
            put(Q, 'gain_b', 'gain_b', 'right', f['gb'], 'annual premium less payout times P(death), second state')
            put(Q, 'profit_b', 'profit_b', 'right', f['gb'] * f['n'], 'the expected gain times the policies sold, second state')
    elif t == 'ch5_guess_mean':
        f = guess_facts(q, row)
        if f:
            n, c, _ = f
            put(Q, 'bmean', 'bmean', 'right', Fraction(n, c), 'np with p = 1 / choices')
            put(Q, 'bm_nc', 'bmean', 'wrong', n * c, 'questions times choices', r'not from the number of questions and the number of answer choices|not by the number of answer choices')
            put(Q, 'bm_p', 'bmean', 'wrong', Fraction(1, c), 'p alone', r'probability of success on a single question is not itself|multiply the probability of a correct guess by the number of questions')
            put(Q, 'bm_add', 'bmean', 'wrong', n + Fraction(1, c), 'n + p', r'multiplied, not added')
    elif t == 'ch5_binom_pmf':
        f = pmf_facts(q, row)
        if f:
            n, p, x = f
            put(Q, 'bpmf', 'bpmf', 'right', bpmf(n, x, p), 'nCx p^x (1 - p)^(n - x)')
            put(Q, 'bpmf_lo', 'bpmf', 'wrong', bpmf(n, x - 1, p), 'P(X = x - 1)', r'count one unit away|not one more or one fewer')
            put(Q, 'bpmf_hi', 'bpmf', 'wrong', bpmf(n, x + 1, p), 'P(X = x + 1)', r'count one unit away|not one more or one fewer')
            put(Q, 'bpmf_nofail', 'bpmf', 'wrong', C(n, x) * Fraction(p) ** x, 'nCx p^x, the failures left out',
                r'leaves the failing units out|forget to multiply by \(1-p\)n-x for the \w+ that fail')
    elif t == 'ch5_binom_usual':
        f = usual_facts(q, row)
        if f:
            n, p, _ = f
            mu, var = n * p, n * p * (1 - p)
            put(Q, 'bmean', 'bmean', 'right', mu, 'np')
            put(Q, 'bm_n', 'bmean', 'wrong', n, 'n alone', r'number of adults screened is not the mean|not the number screened alone')
            put(Q, 'bm_q', 'bmean', 'wrong', n * (1 - p), 'n(1 - p)', r'not the probability of a negative one')
            put(Q, 'bm_pct', 'bmean', 'wrong', n * p * 100, 'n times the percent', r'written as a decimal before it is multiplied|is written as [\d.]+ before multiplying')
            put(Q, 'bsd', 'bsd', 'right', fr(var).sqrt(), 'sqrt(np(1 - p))')
            put(Q, 'bsd_var', 'bsd', 'wrong', var, 'the variance', r'stops at the variance|take the square root of the variance')
            put(Q, 'bsd_np', 'bsd', 'wrong', fr(mu).sqrt(), 'sqrt(np), 1 - p left out', r'how often a negative test occurs as well|multiplies np by \(1-p\), not np alone')
            put(Q, 'bsd_pq', 'bsd', 'wrong', fr(p * (1 - p)).sqrt(), 'sqrt(p(1 - p)), n left out', r'leaves the number of screenings out|includes the number screened n, not only p\(1-p\)')
    elif t == 'ch5_binom_tail':
        f = tail_facts(q, row)
        if f and f[1] is not None:
            n, p, k, e, _, kind = f
            v = tail_value(n, p, k, e)
            put(Q, 'tail', 'tail', 'right', v, 'P(X %s %d) by technology' % ('>' if e == 'gt' else '>=', k))
            put(Q, 'tail_tbl', 'tail', 'right', 1 - R(bcdf(n, k if e == 'gt' else k - 1, p), 4), '1 minus the 4-place table value')
            if e == 'gt':
                # the second form of each is the Ch5 walk wording (A27-A44, 2026-12-05)
                ws = [('ge', r'does not belong in the count|includes the case of exactly|not \d+ or more|two or more, not one or more'),
                      ('eq', r'means two or more, not exactly|not exactly (?:one|\d+)\b'),
                      ('le', r'this is the probability (?:that the (?:flight|day) is not|of at most)|forget to subtract the cumulative probability from 1')]
                put(Q, 'w_all', 'tail', 'wrong', bpmf(n, n, p), 'P(X = n), every trial a success', r'not only when every|not all \d+ booked')
            else:
                ws = [('gt', r'must be included and not excluded|includes (?:a score of )?exactly \d+'),
                      ('eq', r'not exactly the passing mark|not for that exact number alone|not exactly \d+'),
                      ('lt', r'this is the probability (?:of failing|of fewer)|forget to subtract the cumulative probability from 1')]
            for name, fb in ws:
                put(Q, 'w_' + name, 'tail', 'wrong', tail_value(n, p, k, name), 'P(X %s %d)' % (name, k), fb)
                if name in ('ge', 'gt', 'le', 'lt'):
                    tv = {'ge': 1 - R(bcdf(n, k - 1, p), 4), 'gt': 1 - R(bcdf(n, k, p), 4), 'le': R(bcdf(n, k, p), 4), 'lt': R(bcdf(n, k - 1, p), 4)}[name]
                    put(Q, 'w_%s_tbl' % name, 'tail', 'wrong', tv, 'P(X %s %d) from the table' % (name, k), fb)
                if name == 'eq':
                    # P(X = k) as two 4-place cumulative table values subtracted (Ch5 walk A63, 2026-12-05): the table twin
                    put(Q, 'w_eq_tbl', 'tail', 'wrong', R(bcdf(n, k, p), 4) - R(bcdf(n, k - 1, p), 4), 'P(X = %d) from the table' % k, fb)
    elif t == 'ch5_binom_zero':
        f = zero_facts(q, row)
        if f:
            n, p, _, _ = f
            put(Q, 'p0', 'p0', 'right', (1 - p) ** n, '(1 - p)^n')
            put(Q, 'p0_c', 'p0', 'wrong', 1 - (1 - p) ** n, 'P(X >= 1)', r'at least one defective|probability of at least one')
            put(Q, 'p0_1', 'p0', 'wrong', bpmf(n, 1, p), 'P(X = 1)', r'not exactly one|probability of exactly one')
            # P(X = 1) from two 4-place cumulative table values (Ch5 walk A63, 2026-12-05)
            put(Q, 'p0_1_tbl', 'p0', 'wrong', R(bcdf(n, 1, p), 4) - R(bcdf(n, 0, p), 4), 'P(X = 1) from the cumulative table', r'not exactly one|probability of exactly one')
            put(Q, 'p0_q', 'p0', 'wrong', 1 - p, '1 - p, one bulb only', r'applies once for each|to the power n')
    elif t == 'ch5_hyper_params':
        f = hyper_words(q, row)
        if f:
            N, n, k = f
            put(Q, 'Nnk', 'Nnk', 'right', (N, n, k), '(N, n, k) from the words')
            put(Q, 'Nkn', 'Nnk', 'wrong', (N, k, n), 'n and k switched', r'have been switched|not the other way around')
            put(Q, 'nNk', 'Nnk', 'wrong', (n, N, k), 'N and n switched', r'not the number selected in the sample')
            put(Q, 'knN', 'Nnk', 'wrong', (k, n, N), 'N and k switched', r'not the number of successes in it')
    elif t == 'ch5_hyper_binom':
        f = hb_facts(q, row)
        if f:
            N, k, n, x = f['N'], f['k'], f['n'], f['x']
            put(Q, 'hyp', 'hyp', 'right', hpmf(N, k, n, x), 'kCx (N-k)C(n-x) / NCn')
            put(Q, 'hyp_b', 'hyp', 'wrong', bpmf(n, x, Fraction(k, N)), 'the binomial with p = k/N', r'same chance of a defect|binomial value assumes independent draws')
            # the second form of each is the Ch5 walk wording (2026-12-05)
            put(Q, 'hyp_le', 'hyp', 'wrong', hcdf(N, k, n, x), 'P(X <= x)', r'up to and including|P\(X≤%d\) is cumulative' % x)
            put(Q, 'hyp_ge', 'hyp', 'wrong', 1 - hcdf(N, k, n, x - 1), 'P(X >= x)', r'upward|P\(X≥%d\) adds every count from %d up' % (x, x))
    elif t == 'ch5_walleye':
        f = walleye_facts(q, row)
        if f:
            k, n, x, share = f['k'], f['n'], f['x'], f['share']
            Nh = Fraction(n * k, x)
            put(Q, 'Nest', 'Nest', 'right', Nh, 'n k / x')
            put(Q, 'Nest_inv', 'Nest', 'wrong', Fraction(k * x, n), 'k x / n', r'belongs in the denominator|go in the denominator')
            put(Q, 'Nest_sum', 'Nest', 'wrong', k + n - x, 'k + n - x', r'not an overlapping-groups problem|not from adding the counts')
            put(Q, 'quota', 'quota', 'right', share * Nh, 'the share of the unrounded estimate')
            put(Q, 'quota_r', 'quota', 'right', share * Fraction(R(Nh, 0)), 'the share of the rounded estimate')
            put(Q, 'quota_n', 'quota', 'wrong', share * n, 'the share of the catch', r'not of the fish caught in the sample')
            put(Q, 'quota_rest', 'quota', 'wrong', (1 - share) * Fraction(R(Nh, 0)), 'the remaining share of the rounded estimate', r'not the remaining share|not the remaining \d+%')
            put(Q, 'quota_rest_u', 'quota', 'wrong', (1 - share) * Nh, 'the remaining share of the unrounded estimate', r'not the remaining share|not the remaining \d+%')
    elif t == 'ch5_walleye2':
        f = walleye2_facts(q, row)
        if f:
            (n1, k1, N1_), (n2, k2, N2_) = f
            mu = lambda n, k, N: Fraction(n * k, N)
            var = lambda n, k, N: Fraction(n * k * (N - k) * (N - n), N * N * (N - 1))
            put(Q, 'means2', 'means2', 'right', (mu(n1, k1, N1_), mu(n2, k2, N2_)), 'n k / N for each survey')
            put(Q, 'm_untag', 'means2', 'wrong', (Fraction(n1 * (N1_ - k1), N1_), Fraction(n2 * (N2_ - k2), N2_)), 'the untagged fraction', r'not the fraction that is untagged')
            put(Q, 'm_frac', 'means2', 'wrong', (Fraction(k1, N1_), Fraction(k2, N2_)), 'k / N, n left out', r'multiplied by the sample size|not the tagged fraction alone')
            put(Q, 'm_swapN', 'means2', 'wrong', (mu(n1, k1, N2_), mu(n2, k2, N1_)), 'each survey with the other estimate', r"own estimate as its population size|uses its own estimate as N, not the other survey's estimate")
            sd = lambda n, k, N: fr(var(n, k, N)).sqrt()
            put(Q, 'sds2', 'sds2', 'right', (sd(n1, k1, N1_), sd(n2, k2, N2_)), 'sqrt(n k (N - k)(N - n) / (N^2 (N - 1)))')
            bsd_ = lambda n, k, N: fr(n * Fraction(k, N) * (1 - Fraction(k, N))).sqrt()
            put(Q, 's_binom', 'sds2', 'wrong', (bsd_(n1, k1, N1_), bsd_(n2, k2, N2_)), 'the binomial SD, no correction factor', r'correction factor|includes the factor N-n, not the binomial variance alone')
            put(Q, 's_var', 'sds2', 'wrong', (fr(var(n1, k1, N1_)), fr(var(n2, k2, N2_))), 'the variances', r'formula gives the variance|take the square root of the variance')
            nok = lambda n, k, N: fr(Fraction(n * k * (N - n), N * (N - 1))).sqrt()
            put(Q, 's_noNk', 'sds2', 'wrong', (nok(n1, k1, N1_), nok(n2, k2, N2_)), 'the factor (N - k)/N left out', r'not tagged, N-k|includes the untagged count N-k')
    for fam in NEEDED.get(t, ()):
        if not any(i['family'] == fam and i['kind'] == 'right' for i in Q.values()):
            put(Q, fam, fam, 'right', UNREAD, 'the answer (the stem, table or figure could not be read)')
    return Q


def extra(q, row, spec, unit):
    """5.1.CQ2 Step-By-Step: the product of the x and P(X = x) the step names, which must be a row of the table."""
    Q = {}
    if spec['topic'] == 'ch5_ev_table':
        t = txt(q, unit.get('instruction') or '', row).replace(' ', '')
        m = re.search(r'whenx=(-?\d+(?:\.\d+)?)andP\(X=x\)=(\d+(?:\.\d+)?)', t)
        if m:
            x, p = Decimal(m.group(1)), Decimal(m.group(2))
            d, _ = ev_facts(q, row)
            put(Q, 'prod', 'prod', 'right', x * p if (x, p) in d else UNREAD, 'x P(X = x) for a row of the table')
    return Q


def hyper_words(q, row):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    m = re.search(r'An? [\w -]+? of (\d+) [\w -]+? includes (\d+) (?:that|who) .*? randomly selects (\d+) of them without replacement', t)
    return (int(m.group(1)), int(m.group(3)), int(m.group(2))) if m else None


def hb_facts(q, row):
    h = head(q, row)
    m = re.search(r'inspecting a batch of (\d+) [\w ]+?, of which (\d+) are defective\. She selects (\d+) [\w ]+? at random without replacement and wants the probability that exactly (\d+) of them', h)
    if not m or 'She mistakenly treats the draws as independent and uses the binomial distribution' not in h:
        return None
    N, k, n, x = map(int, m.groups())
    # the fraction is read from the safe rendering, which keeps numerator and denominator apart
    hs = _clean(render_safe(q, q.d.get('questionHeader') or '', row))
    pb = re.search(r'p ?= ?\( ?(\d+) ?/? ?(\d+) ?\) ?= ?(\d+(?:\.\d+)?) ?, obtaining a probability of about (\d+(?:\.\d+)?)', hs) or \
        re.search(r'p ?= ?\( ?(\d+) ?/? ?(\d+) ?\) ?= ?(\d+(?:\.\d+)?) ?\.? She obtains a probability of about (\d+(?:\.\d+)?)', hs)   # Ch5 walk
    return {'N': N, 'k': k, 'n': n, 'x': x, 'pb': pb}


def walleye_facts(q, row):
    h = head(q, row)
    k = N1(r'(\d+) walleye had been tagged and released', h, int)
    m = re.search(r'the crew caught (\d+) walleye, and (\d+) of them were already tagged', h)
    share = pct(txt(q, q.steps[1].get('questionStatement'), row), r'at most (\d+)% of the walleye population')
    if not (k and m and share):
        return None
    return {'k': k, 'n': int(m.group(1)), 'x': int(m.group(2)), 'share': share}


def walleye2_facts(q, row):
    h = head(q, row)
    a = re.search(r'(\d+) walleye were tagged and released; a later catch of (\d+) walleye contained (\d+) tagged fish, giving an estimate of about ([\d,]+) walleye', h)
    # ", because the 30 untagged walleye in that last catch were tagged too" since the Ch5 walk (2026-12-05)
    b = re.search(r'By the end of the spring survey, (\d+) walleye carried tags(?:, because [^.]*)?\. In a summer gill-net survey, (\d+) walleye were caught, and only (\d+) of them were tagged\. From these counts the survey team reported an estimate of about ([\d,]+) walleye', h)
    if not (a and b):
        return None
    g = lambda s: int(s.replace(',', ''))
    return (g(a.group(2)), g(a.group(1)), g(a.group(4))), (g(b.group(2)), g(b.group(1)), g(b.group(4)))


# --- stored wrong answers ------------------------------------------------------------------------

def unit_family(q, row, spec, u, Q):
    pre = ' '.join(txt(q, a.get('prefix') or '', row) for a in (u.get('answers') or [])[:1])
    fam = family_of_text(txt(q, u.get('questionStatement') or u.get('instruction'), row), pre)
    if fam:
        return fam
    key = [a for a in u.get('answers') or [] if (a.get('credit') or 0) >= 100]
    if key:
        kv = tuple(q.value(b, row) for b in boxes(key[0]))
        for it in Q.values():
            v = it['value'] if isinstance(it['value'], tuple) else (it['value'],)
            if it['kind'] == 'right' and None not in kv and len(v) == len(kv) and all(
                    round_half_up(a, key_places([b])) == b for a, b in zip(v, kv)):
                return it['family']
    return None


def stored_wrong_findings(q, row, spec):
    out = []
    for lab, u, sbs in q.parts():
        if u.get('answerType') != 'freeResponse':
            continue
        Q = dict(quantities(q, row, spec))
        Q.update(extra(q, row, spec, u))
        fam = unit_family(q, row, spec, u, Q)
        text = txt(q, u.get('questionStatement') or u.get('instruction'), row)
        key = [a for a in u.get('answers') or [] if (a.get('credit') or 0) >= 100]
        kp = key_places([q.value(b, row) for b in boxes(key[0])]) if key else 4
        places = asked_places(text)
        if places in (None, 'exact'):
            # the question names no rounding: Learn rounds to the screen's DecimalAccuracy (as the practice student does)
            md = str((u.get('metadata') or {}).get('DecimalAccuracy') or '')
            places = max(kp, int(md)) if md.isdigit() and not re.search(r'\bround', text, re.I) else kp
        for i, a in enumerate(u.get('answers') or []):
            if (a.get('credit') or 0) >= 100:
                continue
            vals = tuple(q.value(b, row) for b in boxes(a))
            da, tol = settings(u, a)
            fb = txt(q, a.get('explainError') or '', row)
            hit = []
            for k_, it in Q.items():
                if it['family'] != fam or it['kind'] != 'wrong':
                    continue
                v = it['value'] if isinstance(it['value'], tuple) else (it['value'],)
                if None in vals or len(v) != len(vals):
                    continue
                if all(accepts(round_half_up(x, places), s, da, tol) for x, s in zip(v, vals)):
                    hit.append(k_)
            shown = ', '.join(map(str, vals))
            if not hit:
                out.append(err('wrong-answer-unexplained', lab, 'stored wrong answer %d matches no known mistake for this screen.' % (i + 1), shown))
                continue
            if any(Q[h]['fb'] and re.search(Q[h]['fb'], fb, re.I) for h in hit):
                continue
            other = [k_ for k_, it in Q.items() if it['family'] == fam and it['kind'] == 'wrong' and it['fb'] and re.search(it['fb'], fb, re.I)]
            if other:
                out.append(err('feedback-mismatch', lab, 'wrong answer %d is %s, but its feedback names another mistake (%s).'
                               % (i + 1, Q[hit[0]]['label'], Q[other[0]]['label']), '%s: %s' % (shown, fb[:140])))
            else:
                out.append(err('feedback-unread', lab, 'the calculator cannot tell which mistake the feedback of wrong answer %d names.' % (i + 1), fb[:140]))
    return out


# --- technology cards and tables -----------------------------------------------------------------

def panels(q, i):
    """[(tool, html)] of the technology panels of Part i's Solution."""
    s, out = q.steps[i].get('solution') or '', []
    for m in re.finditer(r'<div class="([^"]*)">', s):
        cls = m.group(1).split()
        tool = [re.match(r'(?:qbx-)?p-[\w]+-(\w+)$', c) for c in cls]
        tool = [x.group(1) for x in tool if x]
        if not tool or not any(re.match(r'(?:qbx-)?pan-', c) for c in cls):
            continue
        depth, pos = 1, len(s)
        for tm in re.finditer(r'<div\b|</div>', s[m.end():]):
            depth += 1 if tm.group(0) != '</div>' else -1
            if depth == 0:
                pos = m.end() + tm.start()
                break
        out.append((tool[0], s[m.end():pos]))
    return out


def places_of(x):
    e = x.as_tuple().exponent
    return -e if e < 0 else 0


def card_numbers(q, row, i, inputs, outputs):
    """Every decimal a technology card shows is an input of this version or a computed value rounded to the places
    it shows, half up or half to even (an exact tie such as 0.017578125 shows as 0.01757812 in R and on the TI-84;
    table panels are checked cell by cell elsewhere). A value shown as a percent counts as 100 times the value."""
    ins = {Decimal(str(dec(v))) for v in inputs}
    outs = [dec(v) for v in outputs]
    outs += [100 * o for o in outs]
    bad = []
    for tool, h in panels(q, i):
        if tool in ('table', 'tbl'):
            continue
        for x in nums(txt(q, h, row)):
            if '.' not in str(x) and x not in ins:
                continue
            if x in ins or any(round_half_up(o, places_of(x)) == x or o.quantize(Decimal(1).scaleb(-places_of(x))) == x for o in outs):
                continue
            if '.' in str(x):
                bad.append('%s: %s' % (tool, x))
    return [err('card-number', 'Part %d technology cards' % (i + 1), 'a decimal on a card is neither an input nor a value of this '
                'version, rounded.', '; '.join(bad[:6]))] if bad else []


def flat(q, row, i):
    """Part i's Solution after its restated stem, as one string without spaces (cards cut off)."""
    s = txt(q, body(q.steps[i].get('solution')), row)
    # cut the cards only: a Therefore line after the block (5.1.RD2, Ch5 walk 2026-12-05) is still read
    return re.sub(r'Technology Instructions:.*?(?=Therefore|$)', '', s, flags=re.S).replace(' ', '')


def lines(q, row, i, want):
    s = flat(q, row, i)
    bad = [w for w in want if w.replace(' ', '') not in s]
    return [err('solution-line', 'Part %d solution' % (i + 1), 'a line of the Solution is missing or wrong.', ' ; '.join(bad))] if bad else []


def s_(x):
    """A number as the Solution writes it (no trailing zeros of an exact decimal)."""
    x = dec(x).normalize()
    return format(x, 'f')


CARD_RULES = [
    ('n', r'(?:number of trials(?: is)?|trials is|Number of trials(?: \(n\))? is|No\. of Trials is|\bN is) (\d+)'),
    ('p', r'(?:probability of success|success probability is|Event probability is|Prob\. of Success is|P\(Success\) is|Probability of success \(p\) is) (\d*\.?\d+)'),
    ('k', r'(?:number of successes is|Value(?: \(x\))? is|(?:Above|Below|At most|At least) and enter|first to) (\d+)'),
    ('b', r'enter (\d+) as the bound|set both bounds to (\d+)'),
    ('v12', r'Value 1 is (\d+) and Value 2 is (\d+)'),
    ('knp', r'BINOM\.DIST\s?\((\d+),(\d+),(\d*\.\d+)|[pd]binom\((\d+),(\d+),(\d*\.\d+)\)|BINOM\s?\((\d+),(\d+),(\d*\.\d+)\)'),
    ('npk', r'binomialdist\s?\((\d+),(\d*\.\d+)\)\s?\.(?:cdf|pdf)\s?\((\d+)\)'),
    ('xl', r'POISSON\.DIST\s?\((\d+),(\d*\.?\d+)|[pd]pois\((\d+),(\d*\.?\d+)\)|POISSON\s?\((\d+),(\d*\.?\d+)\)'),
    ('lx', r'poissondist\s?\((\d*\.?\d+)\)\s?\.(?:cdf|pdf)\s?\((\d+)\)'),
]


def card_params(q, row, i, n=None, p=None, ks=(), bounds=(), lam=None):
    """The inputs a technology card types (trials, p, x, a bound, lambda, the arguments of a command) are this
    version's."""
    bad = []
    for tool, h in panels(q, i):
        if tool in ('table', 'tbl'):
            continue
        t = txt(q, h, row).replace(', ', ',')
        for name, pat in CARD_RULES:
            for m in re.finditer(pat, t):
                g = [x for x in m.groups() if x is not None]
                ok = True
                if name == 'n' and n is not None:
                    ok = int(g[0]) == n
                elif name == 'p' and p is not None:
                    ok = D(g[0]) == fr(p)
                elif name == 'k' and ks:
                    ok = int(g[0]) in ks
                elif name == 'b' and bounds:
                    ok = int(g[0]) in bounds
                elif name == 'v12' and ks:
                    ok = int(g[1]) in ks and int(g[0]) == int(g[1]) - 1        # JMP q1 < X <= q2 for P(X = x)
                elif name == 'knp' and n is not None:
                    ok = int(g[0]) in ks and int(g[1]) == n and D(g[2]) == fr(p)
                elif name == 'npk' and n is not None:
                    ok = int(g[0]) == n and D(g[1]) == fr(p) and int(g[2]) in ks
                elif name == 'xl' and lam is not None:
                    ok = int(g[0]) in ks and D(g[1]) == D(lam)
                elif name == 'lx' and lam is not None:
                    ok = D(g[0]) == D(lam) and int(g[1]) in ks
                if not ok:
                    bad.append('%s: %s' % (tool, m.group(0)))
    return [err('card-input', 'Part %d technology cards' % (i + 1), 'a card types an input that is not this version\'s.', '; '.join(bad[:5]))] if bad else []


def cum_tables(q, row, i, kind='Cumulative binomial'):
    """Cumulative binomial table excerpts of Part i's Solution: [(n, [p...], {x: [cells]}, caption)].
    kind='Binomial probabilities, P(X=x)': the excerpts of the standard binomial table (Table D) instead."""
    out = []
    for t in tables(q, q.steps[i].get('solution'), row):
        n = N1(r'for n ?= ?(\d+)', t['caption'], int)
        if n is None or kind not in t['caption'].replace('P(X = x)', 'P(X=x)'):
            continue
        rows = t['rows']
        ps = [Fraction(c) for c in rows[0][1:]]
        body_ = {int(r[0]): [Decimal(c) for c in r[1:]] for r in rows[1:] if r and r[0].isdigit()}
        out.append((n, ps, body_, t['caption']))
    return out


def check_cum_tables(q, row, i, want=None, pmf=False):
    """Every cell = P(X <= x) for its n and p to 4 places; the highlighted cell is the one the Solution uses.
    pmf=True: the standard binomial table (Table D), every cell P(X = x) (5.2.CQ10 since the Ch5 walk B4, 2026-12-05)."""
    out = []
    T_ = cum_tables(q, row, i, 'Binomial probabilities, P(X=x)' if pmf else 'Cumulative binomial')
    F_ = bpmf if pmf else bcdf
    what = 'P(X = x)' if pmf else 'P(X <= x)'
    if not T_:
        return [err('table', 'Part %d solution' % (i + 1), 'no %s table excerpt was found.' % ('binomial probability' if pmf else 'cumulative binomial'))]
    for n, ps, body_, cap in T_:
        bad = []
        for x, cells in body_.items():
            for p, c in zip(ps, cells):
                if R(F_(n, x, p), 4) != c:
                    bad.append('x=%d p=%s: %s, not %s' % (x, fr(p), c, R(F_(n, x, p), 4)))
        if sorted(body_) != list(range(0, n + 1)):
            bad.append('rows %s, not 0 to %d' % (sorted(body_)[:3] + ['...'] + sorted(body_)[-2:], n))
        if bad:
            out.append(err('table', 'Part %d solution' % (i + 1), 'a cell of the %s table is not %s to four places.'
                           % ('binomial probability' if pmf else 'cumulative binomial', what), '; '.join(bad[:4])))
        # "row x=1" / "column p=0.50" when the caption holds an expression (2026-12-02), "x = 1" in plain text before
        h = re.search(r'Highlighted: row x ?= ?(\d+), column p ?= ?(\d+(?:\.\d+)?), value (\d+(?:\.\d+)?)', cap)
        if 'Highlighted' in cap and not h:
            out.append(err('table', 'Part %d solution' % (i + 1), 'the caption of the table excerpt was not understood.', cap[-90:]))
        if want and h:
            k, p = want
            if (int(h.group(1)), Fraction(h.group(2))) != (k, Fraction(p)) or D(h.group(3)) != R(F_(n, k, p), 4):
                out.append(err('table', 'Part %d solution' % (i + 1), 'the highlighted cell is not %s for x = %d, p = %s.' % (what, k, fr(p)), cap[-90:]))
    return out


# --- multiple choice -----------------------------------------------------------------------------

def check_choice(q, row, unit, spec, lab):
    f = CHOICE.get(spec['topic'])
    if not f:
        return None
    i, j = where(q, unit)
    return f(q, row, unit, i, j)


def J(q, row, unit, truth, what):
    return _judge(choices(q, row, unit), truth, what)


def same(a, b):
    return a is not None and b is not None and Decimal(a) == Decimal(b)


# 5.1
def c_discrete(q, row, unit, i, j):
    s = txt(q, q.steps[0].get('questionStatement'), row)
    s = s[s.find('Why or why not?') + 15:].strip()
    # CONCEPT: a count ("The number of ...") is discrete; an amount of time or a measurement is continuous; a phrase
    # that names no quantity cannot be classified
    kind = ('count' if re.match(r'^The number of ', s) else 'measure' if re.match(r'^The (?:amount of time|length|weight|height|distance)', s)
            else 'none' if not re.search(r'\b(number|amount|time|length|weight|height|distance|count|how many)\b', s, re.I) else None)
    if kind is None:
        return [('ERROR', 'cannot-read-scenario', 'the calculator could not classify the quantity.', s)]
    return J(q, row, unit, rules([(r'^Yes, because it is a count', kind == 'count'), (r'^No, because it is a measurement', kind == 'measure'),
                                  (r'^It is impossible to determine', kind == 'none')]), 'CONCEPT: %s' % kind)


def c_ev_table(q, row, unit, i, j):
    d, a = ev_facts(q, row)
    if not d:
        return [('ERROR', 'cannot-read-data', 'the table could not be read.')]
    E = ev(d)
    if i == 0 and j == 0:
        def truth(s):
            s = s.replace(' ', ' ')
            if re.search(r'∑\s?P\s?\(X\s?=\s?x\s?i\)\s*$', s):
                # "E(X) = μ = ∑P(X = xi)" (Ch5 walk A11, 2026-12-05): the probabilities alone, which add to 1
                return sum((p for _, p in d), Decimal(0)) == E
            m = re.search(r'x\s?i\s?([⋅+\-−÷])\s?P', s)
            if not m:
                return None
            op = {'⋅': lambda x, p: x * p, '+': lambda x, p: x + p, '-': lambda x, p: x - p, '−': lambda x, p: x - p, '÷': lambda x, p: x / p}[m.group(1)]
            v = sum((op(x, p) for x, p in d), Decimal(0))
            if re.search(r'\)\s?\]\s?/\s?n\s*$', s):
                v = v / len(d)          # "∑[xi ⋅ P(X = xi)] / n": the sum divided by the number of values
            return v == E and m.group(1) == '⋅'
        return J(q, row, unit, truth, 'each formula evaluated on the table, E(X) = %s' % E)
    if i == 1:
        return J(q, row, unit, rules([(r'^Over many days, the average number .* will approach the expected value', T),     # CONCEPT
                                      (r'exactly the expected number', len({x for x, _ in d}) == 1),
                                      (r'most common number .* is equal to the expected value', max(d, key=lambda r: r[1])[0] == E),
                                      (r'largest number of', max(x for x, _ in d) == E)]), 'CONCEPT long-run mean; mode / max computed')
    if a is None:
        return [('ERROR', 'cannot-read-data', 'the amount per traveler could not be read.')]

    def truth(s):
        s = s.replace(' ', '').rstrip('.')
        m = re.fullmatch(r'(\d+(?:\.\d+)?)⋅E\(X\)', s)
        if m:
            return Decimal(m.group(1)) == a
        m = re.fullmatch(r'E\(X\)\+(\d+(?:\.\d+)?)', s)
        if m:
            return False
        if s == 'E(X)':
            return a == 1
        return None
    return J(q, row, unit, truth, 'E(aX) = a E(X), a = %s' % a)


def ev_claim_facts(q, row):
    t = ask(q, row)
    d = dist_of(q, row)
    Es = N1(r'computes the expected value E\(X\) ?= ?(-?\d+(?:\.\d+)?)', t) or N1(r'the expected value is E\(X\) ?= ?(-?\d+(?:\.\d+)?)', t.replace('$', ''))
    return d, Es


def c_ev_claims(q, row, unit, i, j):
    d, Es = ev_claim_facts(q, row)
    if not d or Es is None:
        return [('ERROR', 'cannot-read-data', 'the table or E(X) could not be read.')]
    E = ev(d)
    below = sum((p for x, p in d if x < E), Decimal(0))
    return J(q, row, unit, rules([(r'^On average, an? .* has about (\d+(?:\.\d+)?) ', lambda m: D(m.group(1)) == E == Es),   # CONCEPT reading
                                  (r' has exactly (\d+(?:\.\d+)?) ', lambda m: False if E != int(E) else None),
                                  (r'most common number of .* is (\d+(?:\.\d+)?)', lambda m: max(d, key=lambda r: r[1])[0] == D(m.group(1))),
                                  (r'^Half of all .* have fewer than (\d+(?:\.\d+)?)', lambda m: below == Decimal('0.5')),
                                  # "The median number of ... is 0.125." (Ch5 walk B2, 2026-12-05): the median of the table
                                  (r'^The median number of .* is (-?\d+(?:\.\d+)?)\.?$', lambda m: median(d) == D(m.group(1)))]), 'E(X) = %s' % E)


def median(d):
    """The median of a discrete distribution: the smallest x whose cumulative probability reaches 0.5
    (the midpoint of two values when it is exactly 0.5 there)."""
    c = Decimal(0)
    xs = sorted(d)
    for k, (x, p) in enumerate(xs):
        c += p
        if c == Decimal('0.5') and k + 1 < len(xs):
            return (x + xs[k + 1][0]) / 2
        if c >= Decimal('0.5'):
            return x
    return None


def c_ev_game(q, row, unit, i, j):
    d, Es = ev_claim_facts(q, row)
    if not d or Es is None:
        return [('ERROR', 'cannot-read-data', 'the table or E(X) could not be read.')]
    E = ev(d)
    return J(q, row, unit, rules([(r'^On average, over many plays, \w+ loses about \$ ?(\d+(?:\.\d+)?) per play', lambda m: E < 0 and -E == D(m.group(1)) and Es == E),
                                  (r'^On average, over many plays, \w+ gains about \$ ?(\d+(?:\.\d+)?) per play', lambda m: E > 0 and E == D(m.group(1))),
                                  (r'^On every play', len(d) == 1),
                                  (r'^The game is fair', E == 0)]), 'E(X) = %s' % E)


def supplier_facts(q, row):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    T_ = [two_col(x) for x in tables(q, q.steps[0].get('questionStatement'), row)]
    T_ = [x for x in T_ if x]
    return (T_[0], T_[1]) if len(T_) == 2 and 'Supplier A' in t and 'Supplier B' in t else None


def c_suppliers(q, row, unit, i, j):
    f = supplier_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the two tables could not be read.')]
    EA, EB = ev(f[0]), ev(f[1])
    low = 'A' if EA < EB else 'B' if EB < EA else None

    def truth(s):
        m = re.match(r'^Supplier ([AB]), because (.*)$', s)
        if not m:
            return None
        if 'expected number of defects is lower' in m.group(2):
            return m.group(1) == low
        return False             # CONCEPT: zero-defect batch, most likely count, largest count are not the average
    return J(q, row, unit, truth, 'E(A) = %s, E(B) = %s' % (EA, EB))


def plan_facts(q, row):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    price = N1(r'is offered a \$ ?(\d[\d,]*(?:\.\d+)?) protection plan', t)
    if price is None:   # "is offered a protection plan for $170" since the Ch5 walk (2026-12-05)
        price = N1(r'is offered a protection plan for \$ ?(\d[\d,]*(?:\.\d+)?)', t)
    rate = N1(r'about (\d+(?:\.\d+)?)% of these products need a covered repair during the plan, and such a repair', t)
    cost = N1(r'need a covered repair during the plan, and such a repair would cost about \$ ?(\d[\d,]*(?:\.\d+)?)', t)
    return (price, rate / 100, cost) if None not in (price, rate, cost) else None


def c_plan(q, row, unit, i, j):
    f = plan_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the plan could not be read from the stem.')]
    price, p, cost = f
    E = p * cost
    return J(q, row, unit, rules([(r'^No; on average the plan pays back less than it costs', E < price),
                                  (r'^Yes; a \$ ?[\d,]+ repair would cost far more', False),             # CONCEPT: compares a cost, not the expectation
                                  (r'^Yes; the plan removes all chance', False),                           # CONCEPT
                                  (r'^No; the product will never need a repair', p == 0),
                                  (r'^Yes; on average the plan pays back more than it costs', E > price),
                                  (r'^No; the plan costs more than one repair would', price > cost)]), 'expected payout %s vs %s' % (E, price))


def c_returns(q, row, unit, i, j):
    f = returns_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the two tables could not be read.')]
    sg, sb = var_parts(f[0])[2].sqrt(), var_parts(f[1])[2].sqrt()
    return J(q, row, unit, rules([(r'^Gold, because its annual returns are more spread out', sg > sb),
                                  (r'^The bonds, because', False if sb < sg else None),
                                  (r'^Neither; they are equally risky', sg == sb),
                                  (r'^Gold, because it had the single best year', False)]), 'SD gold %.2f, bonds %.2f' % (sg, sb))   # CONCEPT


def c_life(q, row, unit, i, j):
    f = life_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the policies could not be read from the stem.')]
    hi = f['A'] if f['ga'] > f['gb'] else f['B']

    def truth(s):
        m = re.match(r'^(\w+), because it has the higher expected gain per customer', s)
        if m:
            return m.group(1) == hi
        m = re.match(r'^(\w+), because its smaller payout costs the company less', s)
        if m:
            return False                       # CONCEPT: the payout amount is not the expected gain
        if s.startswith('Both, because the monthly premium is the same'):
            return f['ga'] == f['gb']
        return None
    return J(q, row, unit, truth, 'E %s %s vs %s %s' % (f['A'], f['ga'], f['B'], f['gb']))


# 5.2
def c_guess(q, row, unit, i, j):
    f = guess_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the quiz could not be read.')]
    n, c, s = f
    mu, sd = Fraction(n, c), math.sqrt(n * (1 / c) * (1 - 1 / c))
    if i == 1:
        return J(q, row, unit, rules([(r'long-run average number of correct guesses over many quizzes', T),       # CONCEPT
                                      (r'exact number of questions', F), (r'maximum number', mu == n), (r'total number of possible answer patterns', F)]),
                 'CONCEPT: the mean is a long-run average')
    # a score is about what guessing gives inside mu +- 2 sigma, higher or below outside it (Ch5 walk B1, 2026-12-05: the
    # counts were re-picked so every other version has |z| >= 2; before, any score above or below the mean was keyed so)
    z = float(s - mu) / sd
    return J(q, row, unit, rules([(r'is about equal to what(?:.s| is) expected', abs(z) < 2), (r'is higher than expected', z >= 2),
                                  (r'is below what is expected', z <= -2),
                                  (r'exactly one standard deviation above the mean', abs(float(s - mu) - sd) < 1e-9),
                                  (r'shows the expected value was found wrong', F)]),     # CONCEPT: E(X) is a long-term average
             'score %d vs mean %s, z = %.2f' % (s, fr(mu), z))


def c_who(q, row, unit, i, j):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    srs = 'simple random sampling' in t
    fixed = re.search(r'(?:asked|surveyed) \d+ ', t) is not None
    two = re.search(r'redefine the outcomes as a success and a failure', t) is not None
    return J(q, row, unit, rules([(r'can reclassify the outcomes as two instead of three', two and srs and fixed),       # CONCEPT
                                  (r'trials are not independent', not srs), (r'no fixed number of trials', not fixed),
                                  (r'probability of success is not the same', False),
                                  (r'correct, but only if the probability of success is exactly 0\.5', False)]),   # CONCEPT: any fixed p
                 'CONCEPT: two outcomes by reclassifying')


def c_pmf(q, row, unit, i, j):
    f = pmf_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'n, p or x could not be read.')]
    n, p, x = f
    P = bpmf(n, x, p)
    P4 = R(P, 4)
    return J(q, row, unit, rules([(r'^No\. Exactly \d+ passing \w+ has probability only about (\d+(?:\.\d+)?), which is less than one-half', lambda m: D(m.group(1)) == P4 and P < Fraction(1, 2)),
                                  (r'^Yes\. Because exactly \d+ is the most likely value, it occurs in more than half', P > Fraction(1, 2)),
                                  (r'^Yes\. A probability of about (\d+(?:\.\d+)?) is high enough', lambda m: P > Fraction(9, 10)),
                                  (r'^No, but only because exactly \d+ passing \w+ can never actually occur', P == 0),
                                  (r'^Yes\. P\(X ?≤ ?\d+\) is more than one-half, so most batches', F)]), 'P = %s' % P4)   # CONCEPT: P(X <= x) is not P(X = x)


def c_binterp(q, row, unit, i, j):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    p = pct(t, r'independently with a probability of (\d+)%')
    n = N1(r'follows a group of (\d+) ', t, int)
    m = re.search(r'P\(X=(\d+)\)[=≈](\d+(?:\.\d+)?)%', t.replace(' ', ''))     # ≈ since 2026-12-02, = before
    if not (p and n and m):
        return [('ERROR', 'cannot-read-data', 'the stem could not be read.', t[:200])]
    x, st = int(m.group(1)), D(m.group(2))
    P = R(bpmf(n, x, p) * 100, 2)
    return J(q, row, unit, rules([(r'^In many groups of (\d+) \w+, about (\d+(?:\.\d+)?)% of the groups would have exactly (\d+) ', lambda m: (int(m.group(1)), D(m.group(2)), int(m.group(3))) == (n, P, x) and st == P),
                                  (r'^Exactly \d+ of the \d+ \w+ will respond', F),
                                  (r'^About (\d+(?:\.\d+)?)% of the \d+ \w+ in this group will respond', lambda m: D(m.group(1)) == fr(p * 100) and False),
                                  (r'^For any single \w+ in the group, the chance .* is (\d+(?:\.\d+)?)%', lambda m: D(m.group(1)) == fr(p * 100))]), 'P(X = %d) = %s%%' % (x, P))


def c_center(q, row, unit, i, j):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    m = re.search(r'^(\w+) and (\w+) each take (\d+) free throws\. \1 makes each shot independently with a probability of (\d+)%, while \2 makes each shot independently with a probability of (\d+)%', t)
    if not m:
        return [('ERROR', 'cannot-read-data', 'the stem could not be read.', t[:200])]
    A, B, n, pa, pb = m.group(1), m.group(2), int(m.group(3)), int(m.group(4)), int(m.group(5))
    hi = A if pa > pb else B if pb > pa else None
    return J(q, row, unit, rules([(r'^(\w+)\'s distribution is centered on a higher number of made shots, because a larger probability', lambda m: m.group(1) == hi),
                                  (r'^(\w+)\'s distribution is centered on a higher number of made shots, because a smaller probability', F),
                                  (r'^(\w+)\'s distribution is centered on a lower number of made shots', lambda m: hi is not None and m.group(1) != hi and False),
                                  (r'^Both distributions are centered on the same number', pa == pb),
                                  (r'^Both distributions are centered on half of the (\d+) shots', lambda m: pa == pb == 50 and int(m.group(1)) == n)]),
             'means %s vs %s' % (n * pa / 100, n * pb / 100))


def usual_bounds(q, row):
    f = usual_facts(q, row)
    if not f:
        return None
    n, p, s = f
    mu, sd = fr(n * p), fr(n * p * (1 - p)).sqrt()
    sdr = R(sd, 2)
    return n, p, s, mu, sd, (R(mu, 2) - 2 * sdr, R(mu, 2) + 2 * sdr), (mu - 2 * sd, mu + 2 * sd)


def c_usual(q, row, unit, i, j):
    b = usual_bounds(q, row)
    if not b:
        return [('ERROR', 'cannot-read-data', 'n, p or the count could not be read.')]
    n, p, s, mu, sd, (lo, hi), _ = b
    inside = lo <= s <= hi

    def bounds_ok(m):
        return D(m.group(1)) == lo and D(m.group(2)) == hi
    ein = b[6][0] <= s <= b[6][1]
    return J(q, row, unit, rules([(r'is usual, because it lies within the interval from (\d+(?:\.\d+)?) to (\d+(?:\.\d+)?)', lambda m: inside and bounds_ok(m)),
                                  (r'is unusual, because it lies outside the interval from (\d+(?:\.\d+)?) to (\d+(?:\.\d+)?)', lambda m: (not inside) and bounds_ok(m)),
                                  # the choices name the rule, not the endpoints, since the Ch5 walk (A1, 2026-12-05)
                                  (r'is usual, because it lies within μ ?± ?2 ?σ\.?$', ein),
                                  (r'is unusual, because it lies outside μ ?± ?2 ?σ\.?$', not ein),
                                  (r'is unusual, because it does not equal the mean', F),      # CONCEPT: usual is a range, not the mean
                                  (r'is usual, because it lies within μ ?± ?3 ?σ', F),          # CONCEPT: the rule given is mu +- 2 sigma
                                  (r'cannot be judged without first finding the exact probability', F),
                                  (r'is impossible, because X can only equal the mean', F)]), '%s to %s, count %d' % (lo, hi, s))


def c_tail(q, row, unit, i, j):
    f = tail_facts(q, row)
    if not f or f[4] is None:
        return [('ERROR', 'cannot-read-data', 'the event or the threshold could not be read.')]
    n, p, k, e, th, kind = f
    P = tail_value(n, p, k, e)
    P4 = R(P, 4)
    ab = lambda m: D(m.group(1)) == P4
    if kind == 'majority':
        rs = [(r'^No\. Overbooking has probability only about (\d+(?:\.\d+)?), so it occurs on a small share', lambda m: ab(m) and P < th),
              (r'^Yes\. (?:Passengers|Patients) are very likely to show up, so most (?:flights|days) end up overbooked', P > th),
              (r'^Yes\. A chance of about (\d+(?:\.\d+)?) is high enough to expect overbooking on nearly every (?:flight|day)', lambda m: P > Fraction(9, 10)),
              (r'^No\. An overbooking situation can never actually occur', P == 0),
              (r'^Yes\. The clinic books more patients than it has slots, so most days more patients than slots show up', P > th),
              (r'^No\. Overbooking happens only on the days when every booked patient shows up', F)]    # CONCEPT: X > slots, not X = n
    elif kind == 'negligible':
        rs = [(r'^No\. A probability of about (\d+(?:\.\d+)?) is not negligible', lambda m: ab(m) and P >= th),
              (r'^Yes\. A single (?:phone rarely fails|seed rarely fails to sprout), so more than one almost never does', P < th),
              (r'^Yes\. A probability of about (\d+(?:\.\d+)?) is small enough to treat as zero', lambda m: P < th),
              (r'^No\. More than one (?:phone|seed) is certain to fail', P == 1),
              (r'^Yes\. A probability of about (\d+(?:\.\d+)?) is greater than (\d+(?:\.\d+)?), so .* is safe to ignore', F)]   # CONCEPT: the comparison reversed
    elif kind == 'good':
        rs = [(r'^No\. The probability of passing by guessing is only about (\d+(?:\.\d+)?)', lambda m: ab(m) and P < th),
              (r'^Yes\. Guessing each question gives a good chance', P >= th),
              (r'^Yes\. A chance of about (\d+(?:\.\d+)?) makes passing roughly even', lambda m: abs(P - Fraction(1, 2)) < Fraction(1, 20)),
              (r'^No\. Passing by guessing is impossible', P == 0),
              (r'^Yes\. Passing needs only about half of the questions correct, so the chance of passing is about 0\.5', abs(P - Fraction(1, 2)) < Fraction(1, 20))]
    else:
        rs = [(r'^Unlikely for a fair coin, so it is evidence the coin may be biased', P < th),
              (r'^Common for a fair coin', P >= th),
              (r'^Proof the coin is biased', P == 0),
              (r'^Uninformative', False)]                                    # CONCEPT
    return J(q, row, unit, rules(rs), 'P = %s against %s' % (P4, fr(th)))


def c_zero(q, row, unit, i, j):
    f = zero_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the two suppliers could not be read.')]
    n, p, n2, p2 = f
    a, b = (1 - p) ** n, (1 - p2) ** n2
    word = 'higher than' if p2 > p else 'lower than' if p2 < p else 'the same as'
    return J(q, row, unit, rules([(r'^Correct—the new supplier is more likely', b > a), (r'^Incorrect—the new supplier is less likely', b < a),
                                  (r'equally likely to be defect-free', a == b),
                                  (r"defect rate per bulb is ([\w ]+?) the current supplier's, and the rate alone decides", lambda m: False if m.group(1) == word else None)]),
             'P0 current %s, new %s' % (R(a, 4), R(b, 4)))


def rd1_facts(q, row):
    h = head(q, row)
    n = N1(r'Let X be the number of the (\d+) offspring', h, int)
    p = N1(r'with a probability of (\d+(?:\.\d+)?)\.', h)
    T_ = tables(q, q.d.get('questionHeader') or '', row)
    if not (n and p and T_):
        return None
    rows = T_[0]['rows']
    if rows and len(rows[0]) == 2 and rows[0][0] == 'x' and not re.match(r'^\d+$', rows[0][1]):
        # vertical table (5.2.RD1 since the Ch5 walk, 2026-12-05): header row "x | Probability", one row per x
        body = [r for r in rows[1:] if len(r) >= 2]
        return n, Fraction(p), [int(r[0]) for r in body], [Decimal(r[1]) for r in body]
    xs = [int(c) for c in rows[0][1:]] if rows and rows[0][0] == 'x' else None
    ps = [Decimal(c) for c in rows[1][1:]] if len(rows) > 1 else None
    return n, Fraction(p), xs, ps


def c_btable(q, row, unit, i, j):
    f = rd1_facts(q, row)
    if not f or not f[2]:
        return [('ERROR', 'cannot-read-data', 'the table could not be read.')]
    n, p, xs, ps = f
    if i == 0:
        mode = xs[ps.index(max(ps))]
        def mode_true(s):
            # a bare count, or a count with its reason (5.2.RD1 since 2026-12-02): the count must be the mode, and a reason
            # that quotes P(X = x) = p must quote the mode and its table probability
            m = re.fullmatch(r'(\d+)(?:, because (.*))?', s)
            if not m:
                return None
            if D(m.group(1)) != mode:
                return False
            pq = re.search(r'P\s*\(\s*X\s*=\s*(\d+)\s*\)\s*=\s*([\d.]+)', m.group(2) or '')
            return not pq or (D(pq.group(1)) == mode and D(pq.group(2)) == max(ps))
        return J(q, row, unit, mode_true, 'the largest probability is at x = %d' % mode)
    v = ps[xs.index(n)] if n in xs else None
    return J(q, row, unit, lambda s: D(s) == v if re.fullmatch(r'[\d.]+', s) else None, 'P(X = %d) = %s' % (n, v))


def kick_rows(q, row):
    T_ = tables(q, q.d.get('questionHeader') or '', row)
    if not T_:
        return None
    out = []
    for r in T_[0]['rows'][1:]:
        if len(r) == 5:
            out.append((r[0], int(r[1]), Fraction(r[2].replace('%', '')) / 100, D(r[3]), D(r[4])))
    return out if len(out) == 2 else None


def c_kickers(q, row, unit, i, j):
    K = kick_rows(q, row)
    if not K:
        return [('ERROR', 'cannot-read-data', 'the table could not be read.')]
    if i == 1:
        return J(q, row, unit, rules([(r'stays closer to the mean, so it is more predictable', T), (r'makes more field goals on average', F),
                                      (r'attempts more field goals', F), (r'less predictable', F)]), 'CONCEPT: a smaller SD means less spread')
    sds = {r[0]: fr(r[1] * r[2] * (1 - r[2])).sqrt() for r in K}
    shown = {r[0]: r[4] for r in K}
    lo = min(sds, key=sds.get)
    hi = max(sds, key=sds.get)
    # the Ch5 walk choices (B7 Option 1, 2026-12-05): a name and its reason; the SD quoted must be that kicker's table value
    return J(q, row, unit, rules([(r'^(.+) is more consistent\.?$', lambda m: m.group(1) == lo),
                                  (r'^(.+), because his standard deviation of (\d+(?:\.\d+)?) is the smaller one\.?$',
                                   lambda m: m.group(1) == lo and shown.get(m.group(1)) == D(m.group(2)) and lo != hi),
                                  (r'^(.+), because his standard deviation of (\d+(?:\.\d+)?) is the larger one\.?$', F),   # CONCEPT: larger SD, more spread
                                  (r'^Equally consistent, because both kickers have the same mean', len(set(sds.values())) == 1),   # CONCEPT: SD, not mean
                                  (r'^(.+), because he attempts more field goals', F),                  # CONCEPT: attempts are not spread
                                  (r'equally consistent', len(set(sds.values())) == 1), (r'cannot be determined', F)]), 'smaller SD: %s' % lo)


def exact_facts(q, row):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    p = pct(t, r'has a closing rate of (\d+)%')
    m = re.search(r'expect to close exactly (\d+) out of every (\d+) sales calls', t) or \
        re.search(r'claims that, because of this rate, exactly (\d+) out of every (\d+) sales calls should close', t)   # Ch5 walk, 2026-12-05
    return (int(m.group(2)), p, int(m.group(1))) if p and m else None


def c_exact(q, row, unit, i, j):
    f = exact_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the stem could not be read.')]
    n, p, x = f
    P = R(bpmf(n, x, p) * 100, 2)
    return J(q, row, unit, rules([(r'^The representative is incorrect\. μ ?= ?np ?= ?(\d+) is only a long-run average, so the chance of closing exactly (\d+) in one set of (\d+) calls is (?:just )?(\d+(?:\.\d+)?)%',
                                   lambda m: (D(m.group(1)), int(m.group(2)), int(m.group(3)), D(m.group(4))) == (fr(n * p), x, n, P) and fr(n * p) == x),
                                  (r'^The representative is correct\. Because the expected value', bpmf(n, x, p) == 1),
                                  (r'^The representative is correct, because', bpmf(n, x, p) == 1)]), 'P(X = %d) = %s%%' % (x, P))


def zd_facts(q, row):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    n = N1(r'samples (\d+) items', t, int)
    st = N1(r'P\(X ?= ?0\) ?≈ ?(\d+(?:\.\d+)?)%', t)
    return (n, st) if n and st is not None else None


def c_zd(q, row, unit, i, j):
    f = zd_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the stem could not be read.')]
    return J(q, row, unit, rules([(r'^No\. A high probability of zero defects only means a small sample', T),             # CONCEPT
                                  (r'^Yes\.', F), (r'^No, because a high probability of zero defects means the defect rate .* must actually be high', F),
                                  (r'^No, because a sample of only \d+ items is too small for any binomial probability', F)]),   # CONCEPT (Ch5 walk B10)
             'CONCEPT: P(X = 0) high does not mean no defects')


# 5.3
def c_poisson_is(q, row, unit, i, j):
    s = txt(q, q.steps[0].get('questionStatement'), row)
    s = s[s.find('random variable?') + 16:].strip()
    # CONCEPT: a count of separate events over a fixed interval of time, with no fixed number of trials, no stopping
    # event, no condition and no fixed schedule, is Poisson
    no = re.search(r'\b(?:time|proportion|percentage|out of|until|given they|every \d+ orders|runs out|breaks down)\b', s, re.I)
    yes = re.match(r'^You (?:count|record) the number of .* (?:hour|minute|period|interval|window|day)\b', s)   # "record": Ch5 walk
    kind = 'no' if no else 'yes' if yes else None
    if kind is None:
        return [('ERROR', 'cannot-read-scenario', 'the calculator could not classify the scenario.', s)]
    return J(q, row, unit, rules([(r'^Yes$', kind == 'yes'), (r'^No$', kind == 'no')]), 'CONCEPT: %s' % kind)


def lambda_facts(q, row):
    h = head(q, row)
    m = re.search(r'receives an average of (\d+(?:\.\d+)?) calls per ([\w ]+?)\. Let X', h)
    if m:
        lam_, unitw = m.group(1), m.group(2)
    else:
        # "Let X be the number of calls a call center receives in one hour. X follows a Poisson distribution with λ = 3."
        # (Ch5 walk, 2026-12-05)
        m = re.search(r'Let X be the number of calls an? [\w ]+? receives in ([\w ]+?)\. X follows a Poisson distribution with λ ?= ?(\d+(?:\.\d+)?)', h)
        if not m:
            return None
        lam_, unitw = m.group(2), m.group(1)
    p2 = txt(q, q.steps[1].get('questionStatement'), row)
    w = re.search(r'observed calls over ([\w ]+?), what would happen', p2)
    a, b = minutes(unitw), minutes(w.group(1)) if w else None
    if not a or not b:
        return None
    lam = D(lam_)
    return lam, lam * Decimal(b) / Decimal(a), unitw, Fraction(b, a)


def c_lambda(q, row, unit, i, j):
    f = lambda_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the rate or the new interval could not be read.')]
    lam, new, unitw, _ = f
    if i == 0:
        return J(q, row, unit, rules([(r'is the mean number of calls in %s' % re.escape(unitw), T), (r'maximum possible', F),           # CONCEPT
                                      (r'most common \(mode\)', F), (r'standard deviation', F),
                                      (r'^It is the probability of receiving a call in %s\.$' % re.sub(r'^one\\ ', '(?:one|an?) ', re.escape(unitw)), F)]),   # λ is a count, not a probability (2026-12-02)
                     'CONCEPT: lambda is the mean count in the interval')
    if i == 1:
        return J(q, row, unit, rules([(r'^The new λ would stay (\d+(?:\.\d+)?)', lambda m: D(m.group(1)) == new),
                                      (r'^The new λ would be (\d+(?:\.\d+)?), since the expected number of calls is proportional to time, and probabilities would shift toward fewer', lambda m: D(m.group(1)) == new and new < lam),
                                      (r'^The new λ would double to (\d+(?:\.\d+)?)', lambda m: D(m.group(1)) == new),
                                      (r'^The probabilities would not change at all', new == lam),
                                      # the Ch5 walk choices (2026-12-05)
                                      (r'^The new λ would be (\d+(?:\.\d+)?), and the probabilities would shift toward fewer', lambda m: D(m.group(1)) == new and new < lam),
                                      (r'^The new λ would be (\d+(?:\.\d+)?), and the probabilities would shift toward more', lambda m: D(m.group(1)) == new and new > lam),
                                      (r'^The new λ would be (\d+(?:\.\d+)?), but the probabilities would not change', lambda m: D(m.group(1)) == new == lam)]),
                     'new lambda %s' % new)

    def truth(s):
        s = s.replace(' ', '')
        m = re.fullmatch(r'(1-)?e-(\d+(?:\.\d+)?)', s)
        if not m:
            return None
        return m.group(1) is None and D(m.group(2)) == new
    return J(q, row, unit, truth, 'P(X = 0) = e^-%s' % new)


def pi_facts(q, row):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    lam = N1(r'at an average rate of (\d+(?:\.\d+)?) per', t)
    m = re.search(r'P\(X ?= ?(\d+)\) ?[=≈] ?(\d+(?:\.\d+)?)', t)                 # ≈ since 2026-12-02, = before
    return (lam, int(m.group(1)), D(m.group(2))) if lam is not None and m else None


def c_pinterp(q, row, unit, i, j):
    f = pi_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the stem could not be read.')]
    lam, x, st = f
    # Poisson probabilities to four places (BEG3 5.3; 2026-12-02 files); the older copies state three
    dp = len(str(st).split('.')[1]) if '.' in str(st) else 0
    if dp not in (3, 4):
        return [('ERROR', 'cannot-read-data', 'the stated probability has %d decimal places, not four (or the older three).' % dp)]
    P = R(ppmf(lam, x), dp)
    ge = R(1 - pcdf(lam, x - 1), dp)
    return J(q, row, unit, rules([(r'there is about a (\d+(?:\.\d+)?) probability that exactly (\d+) ', lambda m: D(m.group(1)) == P == st and int(m.group(2)) == x),
                                  (r'there is about a (\d+(?:\.\d+)?) probability that at least (\d+) ', lambda m: D(m.group(1)) == ge),
                                  (r'^About [\d.]+% of all .* occur in groups of exactly', F),                          # CONCEPT
                                  (r'^On average, (\d+) .* occur in each', lambda m: D(m.group(1)) == lam)]), 'P(X = %d) = %s' % (x, P))


def c_pmodel(q, row, unit, i, j):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    rate = N1(r'at an average rate of (\d+(?:\.\d+)?) per', t)
    return J(q, row, unit, rules([(r'^A Poisson random variable, because it counts how many .* occur in one [\w -]+, with no fixed number of trials', T),   # CONCEPT
                                  (r'^A binomial random variable', F),
                                  (r'^A Poisson random variable, because the number of .* can never exceed (\d+(?:\.\d+)?)', F)]), 'CONCEPT: count in an interval, rate %s' % rate)


def ps_facts(q, row):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    m = re.search(r'average rate of (\d+(?:\.\d+)?) per (hour|minute)\. Let X be the number of .* in a randomly selected (\d+)-minute period', t)
    if not m:
        return None
    rate, per, mins = D(m.group(1)), UNIT_MIN[m.group(2)], int(m.group(3))
    return rate, rate * mins / per


def ps_places(q, row):
    """The places sigma is rounded to: one since the Ch5 walk (B3, 2026-12-05, the Solution's sigma line), two before."""
    m = re.search(r'σ=sqrt\(λ\)=sqrt\([\d.]+\)≈\d+\.(\d+)', flat(q, row, 0))
    return 1 if m and len(m.group(1)) == 1 else 2


def c_pscale(q, row, unit, i, j):
    f = ps_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the rate or the period could not be read.')]
    rate, lam = f
    sd = R(lam.sqrt(), ps_places(q, row))

    def truth(s):
        m = re.match(r'^The mean is (\d+(?:\.\d+)?) and the standard deviation is (about )?(\d+(?:\.\d+)?)\.?$', s)
        if not m:
            return None
        mu, s_ = D(m.group(1)), D(m.group(3))
        return mu == lam and (s_ == sd if m.group(2) else s_ == lam.sqrt())
    return J(q, row, unit, truth, 'lambda %s, sigma %s' % (lam, sd))


def pa_facts(q, row):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    lam = N1(r'at an average rate of (\d+(?:\.\d+)?) per', t)
    st = N1(r'P\(X ?≥ ?1\) ?[=≈] ?(\d+(?:\.\d+)?)', t)                       # ≈ since 2026-12-02, = before
    return (lam, st) if lam is not None and st is not None else None


def c_patleast(q, row, unit, i, j):
    f = pa_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the stem could not be read.')]
    lam, st = f
    P = R(1 - ppmf(lam, 0), 4)
    return J(q, row, unit, rules([(r'about a (\d+(?:\.\d+)?) probability that one or more ', lambda m: D(m.group(1)) == P == st),
                                  (r'about a (\d+(?:\.\d+)?) probability that exactly one ', lambda m: D(m.group(1)) == R(ppmf(lam, 1), 4)),
                                  (r'about a (\d+(?:\.\d+)?) probability that no ', lambda m: D(m.group(1)) == R(ppmf(lam, 0), 4)),
                                  (r'^On average, (\d+(?:\.\d+)?) ', lambda m: D(m.group(1)) == lam)]), 'P(X >= 1) = %s' % P)


def shoe_facts(q, row):
    h = head(q, row)
    rate = N1(r'at an average rate of (\d+(?:\.\d+)?) catches per hour', h)
    hrs = N1(r'for a daylight session of (\d+) hours', h)                       # 2026-12-02 wording
    if hrs is None:
        hrs = N1(r'for an? (\d+)-hour daylight session', h)
    return (rate, hrs, rate * hrs) if rate and hrs else None


def c_shoebill(q, row, unit, i, j):
    f = shoe_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the rate or the session could not be read.')]
    rate, hrs, lam = f
    if i == 0:
        return J(q, row, unit, lambda s: D(s) == lam if re.fullmatch(r'[\d.]+', s) else None, 'lambda = %s' % lam)
    if i == 1:
        x = N1(r'photographs exactly (\d+) catches', txt(q, q.steps[1].get('questionStatement'), row), int)
        v = R(ppmf(lam, x), 4)
        return J(q, row, unit, lambda s: D(s) == v if re.fullmatch(r'[\d.]+', s) else None, 'P(X = %s) = %s' % (x, v))
    v = R(1 - ppmf(lam, 0), 4)
    return J(q, row, unit, lambda s: D(s) == v if re.fullmatch(r'[\d.]+', s) else None, 'P(X >= 1) = %s' % v)


def hur_facts(q, row):
    h = head(q, row)
    lam = N1(r'Poisson random variable with mean (\d+(?:\.\d+)?)', h)
    k = N1(r'having (\d+) or more hurricanes', h, int)
    return (lam, k) if lam and k else None


def c_hurr(q, row, unit, i, j):
    f = hur_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the stem could not be read.')]
    lam, k = f
    P = 1 - pcdf(lam, k - 1)
    pc = R(P * 100, 0)
    if i == 0:
        # a whole percent before the Ch5 walk, four decimal places since (B1, 2026-12-05)
        return J(q, row, unit, lambda s: (D(s.rstrip('%')) == pc if s.endswith('%') else D(s) == R(P, 4)) if re.fullmatch(r'[\d.]+%?', s) else None,
                 'P(X >= %d) = %s%% = %s' % (k, pc, R(P, 4)))
    return J(q, row, unit, rules([(r'^No\. At about (\d+)% a year it happens several times in a generation', lambda m: D(m.group(1)) == pc and P * 20 >= 2),
                                  (r'^Yes\. A probability near (\d+)% means such a year comes about once in a generation', lambda m: abs(P * 25 - 1) < Decimal('0.5')),
                                  (r'^Yes\. Because the mean', F),
                                  (r'^No, but the reverse: \d+ or more happens in most years', P > Decimal('0.5'))]), 'P = %s%%, %s to %s years in 20 to 30' % (pc, R(20 * P, 0), R(30 * P, 0)))


def goal_facts(q, row):
    h = head(q, row)
    lam = N1(r'Poisson random variable with mean (\d+(?:\.\d+)?)', h)
    m = N1(r'across (\d+) matches', h, int)
    return (lam, m) if lam and m else None


def c_goals(q, row, unit, i, j):
    f = goal_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the stem could not be read.')]
    lam, m = f
    P = ppmf(lam, 0)
    pc = R(P * 100, 1)
    if i == 0:
        # a percent to one place before the Ch5 walk, four decimal places since (B1, 2026-12-05); the mean 2.93 is not a probability
        return J(q, row, unit, lambda s: D(s.rstrip('%')) == pc if re.fullmatch(r'[\d.]+%', s) else (D(s) == R(P, 4) if re.fullmatch(r'[\d.]+', s) else None),
                 'P(X = 0) = %s%% = %s' % (pc, R(P, 4)))
    cnt = m * P
    t2 = txt(q, q.steps[1].get('questionStatement'), row)
    th = re.search(r'Treat a result as a freak only if it is expected less than once in a (\d+)-match season', t2)
    if not th or int(th.group(1)) != m:
        return [('ERROR', 'cannot-read-data', 'the rule for a freak (less than once in the season of the stem) was not found.', t2[:160])]
    # "many times": CONCEPT, taken as more than 5 a season
    return J(q, row, unit, rules([(r'^The claim overstates it\. A 0–0 is uncommon, but it still happens many times a season', cnt > 5),
                                  (r'^The claim is correct\. A 0–0 is almost impossible', cnt < 1),
                                  (r'^The claim is beside the point', F),
                                  (r'^The claim is correct\. Since about (\d+(?:\.\d+)?)% is a small percentage', lambda m_: cnt < 1),
                                  (r'^The claim is correct\. Since (\d+(?:\.\d+)?) is a small probability', lambda m_: cnt < 1)]), '%.1f expected 0-0 matches' % cnt)


# 5.4
def c_hyper_why(q, row, unit, i, j):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    alt = N1(r'and not by an? (\w+) distribution\?', t, str)
    wr = 'without replacement' in t
    return J(q, row, unit, rules([(r'^This is hypergeometric because each draw changes the probability of success', wr and alt == 'binomial'),     # CONCEPT
                                  (r'^This is hypergeometric because it counts items drawn from a finite group, not events in an interval', wr and alt == 'Poisson'),
                                  (r'^This is hypergeometric because it counts items drawn without replacement, not a continuous measurement', wr and alt == 'normal'),
                                  (r'^This is hypergeometric because \w+ distributions (?:require|cannot)', F),
                                  # the Ch5 walk choices (2026-12-05): each names a false reason
                                  (r'^This is hypergeometric because the probability of success stays the same on every draw', F),   # CONCEPT: a binomial trait
                                  (r'^This is hypergeometric because each item can fall into more than two categories', F),           # CONCEPT: two types here
                                  (r'^This is hypergeometric because the sample is too small for a \w+ model', F),                    # CONCEPT: no size rule
                                  (r'^This is hypergeometric because the items occur at a constant average rate', F)]),               # CONCEPT: a Poisson trait
             'CONCEPT: without replacement vs %s' % alt)


def hi_facts(q, row):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    w = hyper_words(q, row)
    m = re.search(r'contains exactly (\d+) of the [\w -]+? is about (\d+)%', t)
    return (w, int(m.group(1)), D(m.group(2))) if w and m else None


def c_hinterp(q, row, unit, i, j):
    f = hi_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the stem could not be read.')]
    (N, n, k), x, st = f
    P = R(hpmf(N, k, n, x) * 100, 0)
    ge = R((1 - hcdf(N, k, n, x - 1)) * 100, 0)
    return J(q, row, unit, rules([(r'^In about (\d+)% of such samples, exactly (\d+) of the selected', lambda m: D(m.group(1)) == P == st and int(m.group(2)) == x),
                                  (r'^In about (\d+)% of such samples, at least (\d+) of the selected', lambda m: D(m.group(1)) == ge),
                                  (r'^About (\d+)% of all (\d+) ', lambda m: D(m.group(1)) == R(Fraction(k * 100, N), 0)),
                                  # Ch5 walk (2026-12-05): "About 40% of the 10 defective phone chargers in the batch would be selected."
                                  # On average n/N of the k items are selected
                                  (r'^About (\d+)% of the (\d+) [\w -]+? in the [\w -]+? would be selected', lambda m: int(m.group(2)) == k and D(m.group(1)) == R(Fraction(n * 100, N), 0)),
                                  (r'^Exactly (\d+) of the (\d+) selected', lambda m: hpmf(N, k, n, int(m.group(1))) == 1)]), 'P(X = %d) = %s%%' % (x, P))


def c_hb(q, row, unit, i, j):
    f = hb_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the stem could not be read.')]
    small = Fraction(f['n'], f['N']) <= Fraction(5, 100)        # book rule of thumb, quoted in the Solution
    return J(q, row, unit, rules([(r'^No—they are close only because so little of the batch is drawn', small),
                                  (r'^Yes—since the probability is small', F), (r'^Yes—the binomial and hypergeometric always', F),
                                  (r'^No—they will only agree once the sample size is much larger', F)]), 'n/N = %s' % fr(Fraction(f['n'], f['N'])))


def hyper_tail_grid():
    """Over N in 20..200, k, n with n/N from 10% to 50%: does the binomial put more probability than the
    hypergeometric on an unusually high count (>= mean + 2 SD) and less on the count nearest the mean? A mean
    under 2 is left out of the "typical" test: its nearest count is 0, an end of the range, where the binomial
    is the larger one (N = 20, k = 2, n = 2: 0.81 against 0.805)."""
    over, under, gap = True, True, Fraction(0)
    for N in (20, 40, 80, 200):
        for kf in (Fraction(1, 10), Fraction(1, 4), Fraction(1, 2)):
            k = int(N * kf)
            for nf in (Fraction(1, 10), Fraction(1, 4), Fraction(1, 2)):
                n = int(N * nf)
                p = Fraction(k, N)
                mu, sd = n * p, math.sqrt(n * p * (1 - p))
                m = round(mu)
                if mu >= 2:
                    under = under and bpmf(n, m, p) < hpmf(N, k, n, m)
                hi = math.ceil(mu + 2 * sd)
                if hi <= min(n, k):
                    b, h = 1 - bcdf(n, hi - 1, p), 1 - hcdf(N, k, n, hi - 1)
                    over = over and b > h
                    gap = max(gap, b - h)
    return over, under, gap


def c_htail(q, row, unit, i, j):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    m = re.search(r'the probability that the sample contains (an unusually high number|close to the typical number) of', t)
    if not m:
        return [('ERROR', 'cannot-read-data', 'the event could not be read.', t[:200])]
    high = m.group(1).startswith('an unusually')
    over, under, gap = hyper_tail_grid()
    direction = ('over' if over else None) if high else ('under' if under else None)

    def truth(s):
        a = re.match(r'^She would be (over|under)estimating it, so (an unusual|a typical) result seems (more|less) likely than it is', s)
        if a:
            return (a.group(1) == direction and (a.group(2) == 'an unusual') == high and (a.group(3) == 'more') == (a.group(1) == 'over'))
        if re.match(r'^She would be estimating it correctly', s):
            return False
        a = re.match(r'^She would be (over|under)estimating it, but the difference is always too small to matter', s)
        if a:
            return False if gap > Fraction(1, 100) else None
        if re.match(r'^She would be misjudging it, but whether too high or too low depends only on the sample size', s):
            return False if direction else None        # the grid's direction holds for every sample size (Ch5 walk choice)
        return None
    return J(q, row, unit, truth, '%s event: binomial %sestimates (grid)' % ('high' if high else 'typical', direction))


def c_walleye(q, row, unit, i, j):
    f = walleye_facts(q, row)
    t = txt(q, q.steps[2].get('questionStatement'), row)
    off = N1(r'off by as much as (\d+) fish', t, int)
    low = N1(r'could be as low as about (\d+)', t, int)
    rng = N1(r'gives a range of (\d+) fish on either side of the estimate', t, int)     # Ch5 walk A37 (2026-12-05)
    if f and off is None and low is None and rng is not None:
        off, low = rng, int(R(Fraction(f["n"] * f["k"], f["x"]), 0)) - rng
    if not f or off is None or low is None:
        return [('ERROR', 'cannot-read-data', 'the estimate or its range could not be read.')]
    Nh = R(Fraction(f['n'] * f['k'], f['x']), 0)
    share = f['share']
    ok_low = Nh - off == low

    def val(m):
        return D(m.group(1))
    return J(q, row, unit, rules([(r'^About (\d+) fish, because the limit should use the low end of the estimate', lambda m: ok_low and val(m) == R(share * low, 0)),
                                  (r'^About (\d+) fish, because the limit should use the high end', F),
                                  (r'^About (\d+) fish, because that is (\d+)% of the estimated population', F),            # CONCEPT: not the safest
                                  (r'^About (\d+) fish, because that is the size of the estimated population', F),
                                  (r'^About (\d+) fish, because the limit of (\d+) should be lowered by (\d+) fish', F)]),      # CONCEPT: the range is the estimate's
             'low end %s, 35%% = %s' % (low, R(share * low, 0)))


def c_walleye2(q, row, unit, i, j):
    f = walleye2_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the two surveys could not be read.')]
    (n1, k1, N1_), (n2, k2, N2_) = f
    cv = []
    for n, k, N in f:
        mu = Fraction(n * k, N)
        sd = fr(Fraction(n * k * (N - k) * (N - n), N * N * (N - 1))).sqrt()
        cv.append(sd / fr(mu))
    return J(q, row, unit, rules([(r'^The spring estimate, because its coefficient of variation is much smaller', cv[0] * 3 < cv[1]),
                                  (r'^The summer estimate, because it sampled a deeper part', F),
                                  (r'^The summer estimate, because its coefficient of variation is much smaller', cv[1] * 3 < cv[0]),
                                  (r'^The summer estimate, because its recapture count has a smaller standard deviation', F),        # CONCEPT
                                  (r'^The spring estimate, because more fish were tagged', k1 > k2 and None)]), 'CV %.3f vs %.3f' % (cv[0], cv[1]))


CHOICE = {'ch5_discrete': c_discrete, 'ch5_ev_table': c_ev_table, 'ch5_ev_claims': c_ev_claims, 'ch5_ev_game': c_ev_game,
          'ch5_suppliers': c_suppliers, 'ch5_plan': c_plan, 'ch5_returns': c_returns, 'ch5_life': c_life, 'ch5_guess_mean': c_guess,
          'ch5_binom_who': c_who, 'ch5_binom_pmf': c_pmf, 'ch5_binom_interp': c_binterp, 'ch5_binom_center': c_center,
          'ch5_binom_usual': c_usual, 'ch5_binom_tail': c_tail, 'ch5_binom_zero': c_zero, 'ch5_binom_table': c_btable,
          'ch5_kickers': c_kickers, 'ch5_binom_exact': c_exact, 'ch5_zero_defects': c_zd, 'ch5_poisson_is': c_poisson_is,
          'ch5_lambda': c_lambda, 'ch5_poisson_interp': c_pinterp, 'ch5_poisson_model': c_pmodel, 'ch5_poisson_scale': c_pscale,
          'ch5_poisson_atleast': c_patleast, 'ch5_shoebill': c_shoebill, 'ch5_hurricanes': c_hurr, 'ch5_goals': c_goals,
          'ch5_hyper_why': c_hyper_why, 'ch5_hyper_interp': c_hinterp, 'ch5_hyper_binom': c_hb, 'ch5_hyper_tail': c_htail,
          'ch5_walleye': c_walleye, 'ch5_walleye2': c_walleye2}


# --- per-version checks ------------------------------------------------------------------------------

def ends_with_key(q, row):
    """The Solution of every multiple-choice part ends on the keyed choice."""
    out = []
    norm = lambda s: re.sub(r'[^\w≈=]', '', s.lower())
    for i, st in enumerate(q.steps):
        if st.get('answerType') != 'multipleChoice':
            continue
        keys = [norm(txt(q, a.get('text') or '', row)) for a in st['answers'] if (a.get('credit') or 0) >= 100]
        s = norm(sol(q, row, i))
        end = s[s.rfind('therefore'):]
        if any(k not in end for k in keys):
            out.append(err('solution-end-key', 'Part %d solution' % (i + 1), 'the Solution does not end on the keyed choice.', keys[0][:80]))
    return out


def check_version(q, row, spec):
    out = stored_wrong_findings(q, row, spec) + ends_with_key(q, row)
    f = VERSION.get(spec['topic'])
    return out + (f(q, row, spec) if f else [])


def v_ev_table(q, row, spec):
    d, a = ev_facts(q, row)
    if not d:
        return unread('the table', head(q, row)[:200])
    out = []
    if sum(p for _, p in d) != 1:
        out.append(err('table', 'stem table', 'the probabilities do not add to 1.', sum(p for _, p in d)))
    E = ev(d)
    sbs = q.steps[0].get('stepByStep') or []
    pairs = []
    for u in sbs:
        m = re.search(r'whenx=(-?\d+(?:\.\d+)?)andP\(X=x\)=(\d+(?:\.\d+)?)', txt(q, u.get('instruction') or '', row).replace(' ', ''))
        if m:
            pairs.append((D(m.group(1)), D(m.group(2))))
    if pairs != d:
        out.append(err('sbs-data', 'Part 1 SBS', 'the steps do not take the rows of the table in order.', '%s vs %s' % (pairs, d)))
    out += need(q, row, 0, [E] + [x * p for x, p in d])
    out += card_numbers(q, row, 0, [x for x, _ in d] + [p for _, p in d], [E])
    if a is None:
        return out + unread('the amount per traveler', ask(q, row, 2)[:200])
    out += need(q, row, 2, [a, E, a * E] + [a * x for x, _ in d] + [a * x * p for x, p in d])
    # Part 3: the daily-total table cell by cell (x, a x, P, a x P, to cents) and both routes to E(Total)
    T_ = [t for t in tables(q, q.steps[2].get('solution'), row) if t['caption'].startswith('Expected value of the daily total')]
    c2 = lambda v: '%.2f' % v
    want = [[s_(x) for x, _ in d], [c2(a * x) for x, _ in d], [str(p) for _, p in d], [c2(a * x * p) for x, p in d]]
    if not T_ or [r[1:] for r in T_[0]['rows']] != want:
        out.append(err('table', 'Part 3 solution', 'the daily-total table is not x, a x, P(X = x), a x P(X = x) of this version.',
                       '%s vs %s' % ([r[1:] for r in T_[0]['rows']] if T_ else None, want)))
    out += lines(q, row, 2, ['%s⋅E(X)=%s⋅%s=$%s' % (c2(a), c2(a), s_(E), c2(a * E)),
                             'E(Total)=%s=$%s' % ('+'.join(c2(a * x * p) for x, p in d), c2(a * E))])
    return out


def v_ev_claims(q, row, spec):
    d, Es = ev_claim_facts(q, row)
    if not d or Es is None:
        return unread('the table and E(X)', ask(q, row)[:200])
    out = []
    if sum(p for _, p in d) != 1:
        out.append(err('table', 'stem table', 'the probabilities do not add to 1.', sum(p for _, p in d)))
    E = ev(d)
    if E != Es and -E != Es:
        out.append(err('stem-data', 'stem', 'the E(X) stated in the stem is not the expected value of the table.', '%s vs %s' % (Es, E)))
    return out


def v_suppliers(q, row, spec):
    f = supplier_facts(q, row)
    if not f:
        return unread('the two tables', ask(q, row)[:200])
    out = [err('table', 'stem table', 'a supplier\'s probabilities do not add to 1.', s) for s in (sum(p for _, p in t) for t in f) if s != 1]
    EA, EB = ev(f[0]), ev(f[1])
    if EA == EB:
        out.append(err('stem-data', 'stem', 'the two expected values are equal, so no supplier is better.', EA))
    s = sol(q, row).replace(' ', '')
    for name, d, E in (('A', f[0], EA), ('B', f[1], EB)):
        line = '+'.join('%s(%s)' % (x, p) for x, p in d) + '=%s' % R(E, 2)
        dot = '+'.join('%s⋅%s' % (x, p) for x, p in d) + '=%s' % R(E, 2)      # "1⋅0.60+2⋅0.30" since the Ch5 walk (2026-12-05)
        if line not in s and dot not in s:
            out.append(err('solution-line', 'Part 1 solution', 'the expected value of Supplier %s is missing or wrong.' % name, line))
    return out


def v_plan(q, row, spec):
    f = plan_facts(q, row)
    if not f:
        return unread('the plan', ask(q, row)[:200])
    price, p, cost = f
    return need(q, row, 0, [p, 1 - p, cost, R(p * cost, 2), price])


def v_returns(q, row, spec):
    f = returns_facts(q, row)
    if not f:
        return unread('the two tables', head(q, row)[:200])
    out = [err('table', 'stem table', 'the probabilities of a table do not add to 1.', s) for s in (sum(p for _, p in t) for t in f) if s != 1]
    want = []
    for d in f:
        m, s2, v = var_parts(d)
        want += [m, s2, v, R(v.sqrt(), 1)] + [x * p for x, p in d] + [x * x * p for x, p in d]
    out += need(q, row, 0, want)
    # each Solution table: every row x, P, xP, x^2 P and the totals, then the three lines from the totals
    T_ = [t for t in tables(q, q.steps[0].get('solution'), row) if t['rows'] and t['rows'][0][0].startswith('Midpoint')]
    if len(T_) != 2:
        return out + [err('table', 'Part 1 solution', 'the two calculation tables were not found.')]
    for d, t in zip(f, T_):
        want_rows = [[x, p, x * p, x * x * p] for x, p in d] + [[None, sum(p for _, p in d), ev(d), var_parts(d)[1]]]
        got = []
        for r in t['rows'][1:]:
            try:
                got.append([None if c == 'Total' else D(c) for c in r])
            except Exception:
                got.append(r)
        if got != want_rows:
            out.append(err('table', 'Part 1 solution', 'a row of a calculation table is not x, P, xP, x^2 P.', '%s vs %s' % (got[:2], want_rows[:2])))
        m, s2, v = var_parts(d)
        # "P(X=xi)=7.5%σ2", and "μ=E(XG)=∑[xi⋅P(XG=xi)]=7.5%σ2" since the Ch5 walk (2026-12-05): the variable may be
        # named after the investment
        f0 = flat(q, row, 0)
        mm = '%.1f' % m if m == int(m) else s_(m)
        if not re.search(r'P\(X\w?=xi\)\]?=%s%%σ2' % re.escape(mm), f0):
            out.append(err('solution-line', 'Part 1 solution', 'a line of the Solution is missing or wrong.', 'P(X=xi)]=%s%%σ2' % mm))
        out += lines(q, row, 0, ['=%s-(%.1f)2=%s' % (s_(s2), m, s_(v)), 'σ=sqrt(%s)≈%s%%' % (s_(v), R(v.sqrt(), 1))])
    sg, sb = (R(var_parts(d)[2].sqrt(), 1) for d in f)
    out += lines(q, row, 0, ['isabout%s%%forgoldandabout%s%%forthebonds' % (sg, sb)]) + lines(q, row, 1, ['isabout%s%%forgoldandabout%s%%forthebonds' % (sg, sb)])
    return out


def v_life(q, row, spec):
    f = life_facts(q, row)
    if not f:
        return unread('the policies', ask(q, row)[:200])
    out = need(q, row, 0, [12 * f['prem'], f['pa'], f['pb'], R(f['ga'], 2), R(f['gb'], 2), R(f['ga'] * f['n'], 0), R(f['gb'] * f['n'], 0)])
    c = lambda x: '{:,}'.format(int(x)) if x == int(x) else str(x)
    yr = 12 * f['prem']
    if 'premium=12⋅$' in flat(q, row, 0):
        # the book's two-outcome table for each state (Ch5 walk B9 Option 1, 2026-12-05): gain x = premium - payout or
        # premium, E = (premium - payout) P(dies) + premium P(survives), then the profit for n policies
        want = ['(%s%s)=%s' % (f['ra'], f['per'], s_(f['pa'])), '(%s%s)=%s' % (f['rb'], f['per'], s_(f['pb'])),
                'premium=12⋅$%s=$%s' % (f['prem'], yr), '$%s>$%s' % tuple(sorted([str(R(f['ga'], 2)), str(R(f['gb'], 2))], key=D, reverse=True))]
        for st, pay, pd, g in (('M', f['payA'], f['pa'], f['ga']), ('C', f['payB'], f['pb'], f['gb'])):
            want += ['=(%s)⋅%s+%s⋅%s=$%s' % (c(yr - pay), s_(pd), yr, s_(1 - pd), R(g, 2)),
                     '=%s⋅$%s=$%s' % (c(f['n']), R(g, 2), c(R(g * f['n'], 0))),
                     'percustomeris$%s,andthetotalexpectedprofitfrom%scustomersis$%s' % (R(g, 2), c(f['n']), c(R(g * f['n'], 0)))]
        return out + lines(q, row, 0, want)
    return out + lines(q, row, 0, ['(%s%s)=%s' % (f['ra'], f['per'], s_(f['pa'])), '(%s%s)=%s' % (f['rb'], f['per'], s_(f['pb'])),
                                   'premium=12($%s)=$%s' % (f['prem'], 12 * f['prem']),
                                   '=$%s-$%s(%s)=$%s' % (12 * f['prem'], c(f['payA']), s_(f['pa']), R(f['ga'], 2)),
                                   '=$%s-$%s(%s)=$%s' % (12 * f['prem'], c(f['payB']), s_(f['pb']), R(f['gb'], 2)),
                                   '%s($%s)=$%s' % (c(f['n']), R(f['ga'], 2), c(R(f['ga'] * f['n'], 0))),
                                   '%s($%s)=$%s' % (c(f['n']), R(f['gb'], 2), c(R(f['gb'] * f['n'], 0))),
                                   '$%s>$%s' % tuple(sorted([str(R(f['ga'], 2)), str(R(f['gb'], 2))], key=D, reverse=True)),
                                   'percustomeris$%s,andthetotalexpectedprofitfrom%scustomersis$%s' % (R(f['ga'], 2), c(f['n']), c(R(f['ga'] * f['n'], 0))),
                                   'percustomeris$%s,andthetotalexpectedprofitfrom%scustomersis$%s' % (R(f['gb'], 2), c(f['n']), c(R(f['gb'] * f['n'], 0)))])


def v_guess(q, row, spec):
    f = guess_facts(q, row)
    if not f:
        return unread('the quiz', head(q, row)[:200])
    n, c, s = f
    mu = R(Fraction(n, c), 2)
    out = need(q, row, 0, [n, c, mu]) + need(q, row, 2, [s, mu])
    s3 = sol(q, row, 2)
    sign = '=' if s == Fraction(n, c) else '>' if Fraction(n, c) > s else '<'
    if not re.search(r'%s ?%s ?%d\b' % (re.escape(str(mu)), re.escape(sign), s), s3):
        out.append(err('solution-line', 'Part 3 solution', 'the comparison of the mean with the score is missing or wrong.', '%s %s %d' % (mu, sign, s)))
    return out


def v_pmf(q, row, spec):
    f = pmf_facts(q, row)
    if not f:
        return unread('n, p and x', ask(q, row)[:200])
    n, p, x = f
    out = []
    probs = [bpmf(n, k, p) for k in range(n + 1)]
    if max(probs) != probs[x]:
        out.append(err('stem-data', 'Part 2', 'the question says %d is the most likely outcome, but it is not.' % x, [str(R(v, 4)) for v in probs]))
    T_ = [t for t in tables(q, q.steps[0].get('solution'), row) if t['rows'] and t['rows'][0][0] == 'x']
    if not T_:
        out.append(err('table', 'Part 1 solution', 'the distribution table was not found.'))
    else:
        r = T_[0]['rows']
        got = list(zip(r[0][1:], r[1][1:]))
        want = [(str(k), str(R(probs[k], 4))) for k in range(n + 1)]
        if got != want:
            out.append(err('table', 'Part 1 solution', 'the distribution table is not P(X = x) for x = 0 to n, to four places.', '%s vs %s' % (got[:3], want[:3])))
    P = probs[x]
    out += need(q, row, 0, [n, x, R(P, 4), C(n, x)]) + need(q, row, 1, [R(P, 4)])
    sign = '=' if R(P, 4) == fr(P) else '≈'
    old_line = 'P(X=%d)=%d⋅%s%d⋅%s%d%s%s' % (x, C(n, x), s_(p), x, s_(1 - p), n - x, sign, R(P, 4))
    # the worked line with the p^x and (1-p)^(n-x) values (Ch5 walk A15, 2026-12-05)
    new_line = 'P(X=%d)=%dC%d⋅(%s)%d⋅(1-%s)%d=%d⋅%s⋅%s%s%s' % (x, n, x, s_(p), x, s_(p), n - x, C(n, x), s_(Fraction(p) ** x),
                                                           s_(Fraction(1 - p) ** (n - x)), sign, R(P, 4))
    out += lines(q, row, 0, ['(n=%d,p=%s)' % (n, s_(p)), new_line if new_line.replace(' ', '') in flat(q, row, 0) else old_line])
    out += card_numbers(q, row, 0, [fr(p), n, x], [P]) + card_params(q, row, 0, n, p, {x}, {x})
    return out


def v_binterp(q, row, spec):
    return []


def v_center(q, row, spec):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    m = re.search(r'take (\d+) free throws\. \w+ makes each shot independently with a probability of (\d+)%, while \w+ makes each shot independently with a probability of (\d+)%', t)
    if not m:
        return unread('the two players', t[:200])
    n, a, b = int(m.group(1)), D(m.group(2)) / 100, D(m.group(3)) / 100
    pa, pb = '%.2f' % a, '%.2f' % b
    sign = '<' if a < b else '>' if a > b else '='
    return need(q, row, 0, [n, n * a, n * b]) + lines(q, row, 0, [
        'μ1=np=%d(%s)=%s' % (n, pa, s_(n * a)), 'μ2=np=%d(%s)=%s' % (n, pb, s_(n * b)),
        'μ1=%s%s%s=μ2' % (s_(n * a), sign, s_(n * b))])


def v_usual(q, row, spec):
    b = usual_bounds(q, row)
    if not b:
        return unread('n, p or the count', head(q, row)[:200])
    n, p, s, mu, sd, (lo, hi), (elo, ehi) = b
    out = need(q, row, 0, [n, fr(p), R(mu, 2)]) + need(q, row, 1, [R(mu, 2), R(sd, 2), fr(n * p * (1 - p))]) + need(q, row, 2, [lo, hi, s])
    sdr, m2 = R(sd, 2), R(mu, 2)
    full = 'atfullprecision' in flat(q, row, 2)
    if full:
        # the endpoints from sigma at full precision (Ch5 walk A1, 2026-12-05): mu - 2(sigma to six places), to two places
        sd6 = R(sd, 6)
        lo, hi = R(m2 - 2 * sd6, 2), R(m2 + 2 * sd6, 2)
        out = need(q, row, 0, [n, fr(p), R(mu, 2)]) + need(q, row, 1, [R(mu, 2), R(sd, 2), fr(n * p * (1 - p))]) + need(q, row, 2, [lo, hi, s, sd6])
    lt = lambda a, b: '≤' if a <= b else '>'
    cmp_ = ('%s≤%d≤%s' % (lo, s, hi)) if lo <= s <= hi else ('%d<%s' % (s, lo) if s < lo else '%s<%d' % (hi, s))
    out += lines(q, row, 0, ['μ=np=%d⋅%s=%s' % (n, s_(p), m2)])
    out += lines(q, row, 1, ['sqrt(%s(1-%s))=sqrt(%s)%s%s' % (m2, s_(p), s_(n * p * (1 - p)), '=' if sdr == sd else '≈', sdr)])
    if full:
        f2 = flat(q, row, 2)
        for sg, e in (('-', lo), ('+', hi)):
            pat = r'μ\%s2σ[=≈]%s\%s2\(%s\)[=≈]%s' % (sg, re.escape(str(m2)), sg, re.escape(s_(sd6) if sd6 == sd else str(sd6)), re.escape(str(e)))
            if not re.search(pat, f2):
                out.append(err('solution-line', 'Part 3 solution', 'a line of the Solution is missing or wrong.', 'μ%s2σ≈%s%s2(%s)≈%s' % (sg, m2, sg, sd6, e)))
        out += lines(q, row, 2, [cmp_])
    else:
        out += lines(q, row, 2, ['μ-2σ=%s-2(%s)=%s' % (m2, sdr, lo), 'μ+2σ=%s+2(%s)=%s' % (m2, sdr, hi), cmp_])
    end = sol(q, row, 1)
    if ('approximately %s' % sdr in end) == (sdr == sd):
        out.append(err('solution-line', 'Part 2 solution', 'the closing sentence says "approximately" for an exact value, or leaves it out for a rounded one.', end[-80:]))
    if (lo <= s <= hi) != (elo <= s <= ehi):
        out.append(err('usual-rounding', 'Part 3', 'the count is usual with the rounded sigma and not with the exact one (or the other way).',
                       '%s..%s vs %.4f..%.4f, count %d' % (lo, hi, elo, ehi, s)))
    if (s == lo or s == hi):
        out.append(('NOTE', 'usual-boundary', 'Part 3', 'the count is on an endpoint of mu +/- 2 sigma.', str(s)))
    return out


def v_tail(q, row, spec):
    f = tail_facts(q, row)
    if not f:
        return unread('the event', head(q, row)[:200])
    n, p, k, e, th, kind = f
    if p is None:
        return unread('p', head(q, row)[:200])
    kk = k if e == 'gt' else k - 1
    P = tail_value(n, p, k, e)
    out = check_cum_tables(q, row, 0, (kk, p))
    out += need(q, row, 0, [n, fr(p), kk, R(bcdf(n, kk, p), 4), R(P, 4)])
    out += card_numbers(q, row, 0, [fr(p), n, k, kk, kk + 1], [P, bcdf(n, kk, p)])
    out += card_params(q, row, 0, n, p, {k, kk}, {kk + 1})
    s = flat(q, row, 0)
    pp = '%.2f' % float(p)
    if not ('n=%d' % n in s or 'with%dtrials' % n in s) or not any(('p=%s' % x in s or 'probabilityofsuccess%s' % x in s) for x in (pp, s_(p))):
        out.append(err('solution-line', 'Part 1 solution', 'n or p in the Solution is not the stem\'s.', 'n = %d, p = %s' % (n, pp)))
    if th is not None:
        out += need(q, row, 1, [R(P, 4), fr(th)])
    if R(P, 4) != 1 - R(bcdf(n, kk, p), 4):
        out.append(('NOTE', 'table-vs-tech', 'Part 1', 'the table route and the technology value differ in the fourth place.', '%s vs %s' % (1 - R(bcdf(n, kk, p), 4), R(P, 4))))
    return out


def v_zero(q, row, spec):
    f = zero_facts(q, row)
    if not f:
        return unread('the suppliers', head(q, row)[:200])
    n, p, n2, p2 = f
    a, b = (1 - p) ** n, (1 - p2) ** n2
    out = []
    # the standard binomial table (Table D) since the Ch5 walk (B4, 2026-12-05), the cumulative table before
    pmf = bool(cum_tables(q, row, 0, 'Binomial probabilities, P(X=x)'))
    out += check_cum_tables(q, row, 0, (0, p), pmf) + check_cum_tables(q, row, 1, (0, p2), pmf)
    out += need(q, row, 0, [n, fr(1 - p), R(a, 4)]) + need(q, row, 1, [n2, fr(1 - p2), R(b, 4)])
    out += card_numbers(q, row, 0, [fr(p), fr(1 - p), n, 0], [a]) + card_numbers(q, row, 1, [fr(p2), fr(1 - p2), n2, 0], [b])
    out += card_params(q, row, 0, n, p, {0}, {0}) + card_params(q, row, 1, n2, p2, {0}, {0})
    if 'P(Y=0)' in flat(q, row, 1):
        # A39 (Ch5 walk, 2026-12-05): 1 - p as written (0.9, not 0.9000), Y for the new supplier, then the two compared
        sg = lambda u, v: '>' if u > v else '<' if u < v else '='
        out += lines(q, row, 0, ['P(X=0)=(1-%s)%d=(%s)%d%s%s' % (s_(p), n, s_(1 - p), n, '=' if R(a, 4) == fr(a) else '≈', R(a, 4))])
        out += lines(q, row, 1, ['P(Y=0)=(1-%s)%d=(%s)%d%s%s' % (s_(p2), n2, s_(1 - p2), n2, '=' if R(b, 4) == fr(b) else '≈', R(b, 4))])
        cmp_ = 'Comparingthetwoprobabilities:%s%s%s' % (R(b, 4), sg(R(b, 4), R(a, 4)), R(a, 4))     # after the cards
        if cmp_ not in sol(q, row, 1).replace(' ', ''):
            out.append(err('solution-line', 'Part 2 solution', 'a line of the Solution is missing or wrong.', cmp_))
        return out
    out += lines(q, row, 0, ['P(X=0)=(1-%s)%d=(%.4f)%d≈%s' % (s_(p), n, 1 - p, n, R(a, 4))])
    out += lines(q, row, 1, ['P(X=0)=(1-%s)%d=(%.4f)%d≈%s' % (s_(p2), n2, 1 - p2, n2, R(b, 4))])
    return out


def v_btable(q, row, spec):
    f = rd1_facts(q, row)
    if not f or not f[2]:
        return unread('the table', head(q, row)[:200])
    n, p, xs, ps = f
    out = []
    if xs != list(range(n + 1)) or ps != [R(bpmf(n, k, p), 4) for k in range(n + 1)]:
        out.append(err('table', 'stem table', 'the table is not P(X = x) for x = 0 to n, to four places.', '%s / %s' % (ps, [str(R(bpmf(n, k, p), 4)) for k in range(n + 1)])))
    cap = tables(q, q.d.get('questionHeader') or '', row)[0]['caption']
    if not cap:
        # the title is a centred <p> above the table (Copy Data form, Ch5 walk A49, 2026-12-05)
        m = re.search(r'(Binomial distribution for .*?) x \| Probability', head(q, row))
        cap = m.group(1) if m else ''
    if not re.search(r'among %d \w+, with a %s probability' % (n, re.escape(s_(p) if len(s_(p)) > 3 else '%.2f' % float(p))), cap):
        out.append(err('table', 'stem table', 'the table title does not give the n and p of the stem.', cap))
    mode = xs[ps.index(max(ps))] if ps else None
    out += lines(q, row, 0, ['P(X=%d)=%s' % (mode, max(ps))]) + lines(q, row, 1, ['P(X=%d)=%s' % (n, R(bpmf(n, n, p), 4))])
    return out


def v_kickers(q, row, spec):
    K = kick_rows(q, row)
    if not K:
        return unread('the table', head(q, row)[:200])
    out = []
    for name, n, p, mean, sd in K:
        if R(n * p, 0) != mean or R(fr(n * p * (1 - p)).sqrt(), 2) != sd:
            out.append(err('table', 'stem table', 'the mean or the SD of %s is not np or sqrt(np(1 - p)) from the table.' % name,
                           '%s %s vs %s %s' % (mean, sd, R(n * p, 0), R(fr(n * p * (1 - p)).sqrt(), 2))))
    if K[0][3] != K[1][3]:
        out.append(err('stem-data', 'Solution', 'the two means differ, but the Solution says they are the same.', (K[0][3], K[1][3])))
    lo, hi = sorted(K, key=lambda r: r[4])
    if 'Comparingthetwostandarddeviations:' in sol(q, row, 0).replace(' ', ''):
        # Ch5 walk A2 (2026-12-05): the sentence without the values, then the centred comparison
        # the "From the table, ... the larger." sentence went in the fresh review (2026-12-05: result before the working)
        out += lines(q, row, 0, ['the same mean of %s made' % K[0][3]])
        pat = r'Comparingthetwostandarddeviations:σ%s[=≈]%s<%s[=≈]σ%s' % tuple(re.escape(str(x).replace(' ', '')) for x in (lo[0], lo[4], hi[4], hi[0]))
        if not re.search(pat, sol(q, row, 0).replace(' ', '')):
            out.append(err('solution-line', 'Part 1 solution', 'the comparison of the two standard deviations is missing or wrong.',
                           'σ%s≈%s<%s≈σ%s' % (lo[0], lo[4], hi[4], hi[0])))
        return out
    out += lines(q, row, 0, ['the same mean of %s made' % K[0][3], '%s has the smaller standard deviation (%s) and %s the larger (%s)' % (lo[0], lo[4], hi[0], hi[4])])
    return out


def v_exact(q, row, spec):
    f = exact_facts(q, row)
    if not f:
        return unread('the stem', ask(q, row)[:200])
    n, p, x = f
    out = []
    if fr(n * p) != x:
        out.append(err('stem-data', 'stem', 'the count claimed is not np.', (n, fr(p), x)))
    P = bpmf(n, x, p)
    out += need(q, row, 0, [n, fr(p), x, R(P, 4), R(P * 100, 2)])
    s = sol(q, row)
    sign = '=' if R(P, 4) == fr(P) else '≈'
    s_ = s.replace(' ', '')
    other = '≈' if sign == '=' else '='
    if sign + str(R(P, 4)) not in s_ or other + str(R(P, 4)) in s_:
        out.append(err('sign', 'Part 1 solution', 'the = / ≈ sign before the probability is wrong for this version.', '%s %s' % (sign, R(P, 4))))
    pp = '%.2f' % float(p)
    out += lines(q, row, 0, ['μ=np=%d(%s)=%d' % (n, pp, x), '(%s)%d(1-%s)%d%s%s=%s%%' % (pp, x, pp, n - x, sign, R(P, 4), R(P * 100, 2))])
    return out


def v_zd(q, row, spec):
    t = txt(q, q.steps[0].get('questionStatement'), row)
    f = zd_facts(q, row)
    s = sol(q, row)
    p = N1(r'assumed defect rate is p ?= ?(\d+(?:\.\d+)?)', s)
    if not f or p is None:
        return unread('n, p or the probability', t[:200])
    n, st = f
    out = []
    if R((1 - p) ** n * 100, 2) != st:
        out.append(err('stem-data', 'stem', 'the probability stated is not (1 - p)^n for the defect rate of the Solution.', (st, R((1 - p) ** n * 100, 2))))
    for a in q.steps[0]['answers']:
        m = re.search(r'low defect rate, (\d+(?:\.\d+)?)%', txt(q, a.get('explainError') or '', row))
        if m and D(m.group(1)) / 100 != p:
            out.append(err('feedback-mismatch', 'Part 1', 'the defect rate in the feedback is not the version\'s.', m.group(0)))
    P = (1 - p) ** n
    out += lines(q, row, 0, ['n=%d' % n, 'P(X=0)=(1-p)n=(1-%s)%d≈%s=%s%%' % (p, n, R(P, 4), R(P * 100, 2))])
    return out


def v_lambda(q, row, spec):
    f = lambda_facts(q, row)
    if not f:
        return unread('the rate', head(q, row)[:200])
    lam, new, _, ratio = f
    mul = '⋅' if 'newλ=%s⋅(' % s_(lam) in flat(q, row, 1) else '×'      # the book's dot since the Ch5 walk (2026-12-05)
    return need(q, row, 1, [lam, new]) + need(q, row, 2, [new]) + lines(q, row, 1, ['newλ=%s%s(%d%d)=%s' % (s_(lam), mul, ratio.numerator, ratio.denominator, s_(new))])


def v_pinterp(q, row, spec):
    f = pi_facts(q, row)
    if not f:
        return unread('the stem', ask(q, row)[:200])
    lam, x, st = f
    out = []
    dp = len(str(st).split('.')[1]) if '.' in str(st) else 0      # four places (2026-12-02 files), three in the older copies
    if dp not in (3, 4):
        out.append(err('stem-data', 'stem', 'the P(X = x) stated has %d decimal places, not four (or the older three).' % dp, str(st)))
    elif R(ppmf(lam, x), dp) != st:
        out.append(err('stem-data', 'stem', 'the P(X = x) stated is not the Poisson value.', '%s vs %s' % (st, R(ppmf(lam, x), dp))))
    if flat(q, row, 0).startswith('ForaPoissonrandomvariableX,theprobabilityofobtaining'):
        # the book's definition opens the Solution and the "average is lambda" sentence is gone (Ch5 walk A14, 2026-12-05)
        return out + need(q, row, 0, [x, st])
    return out + need(q, row, 0, [x, st, lam])


def v_pscale(q, row, spec):
    f = ps_facts(q, row)
    if not f:
        return unread('the rate', ask(q, row)[:200])
    rate, lam = f
    mins = N1(r'randomly selected (\d+)-minute period', ask(q, row), int)
    per = 60 if 'per hour' in ask(q, row) else 1
    dp = ps_places(q, row)
    return need(q, row, 0, [rate, lam, R(lam.sqrt(), dp)]) + lines(q, row, 0, [
        'λ=%s⋅(%d÷%d)=%s' % (s_(rate), mins, per, s_(lam)), 'σ=sqrt(λ)=sqrt(%s)%s%s' % (s_(lam), '=' if R(lam.sqrt(), dp) == lam.sqrt() else '≈', R(lam.sqrt(), dp))])


def v_patleast(q, row, spec):
    f = pa_facts(q, row)
    if not f:
        return unread('the stem', ask(q, row)[:200])
    lam, st = f
    out = []
    if R(1 - ppmf(lam, 0), 4) != st:
        out.append(err('stem-data', 'stem', 'the P(X >= 1) stated is not 1 - e^(-lambda).', '%s vs %s' % (st, R(1 - ppmf(lam, 0), 4))))
    if flat(q, row, 0).startswith('ForaPoissonrandomvariableX,theprobabilityofobtaining'):
        # the book's definition opens the Solution and the "average is lambda" sentence is gone (Ch5 walk A20, 2026-12-05)
        return out + need(q, row, 0, [st, R(ppmf(lam, 0), 4)])
    return out + need(q, row, 0, [st, R(ppmf(lam, 0), 4), lam])


def v_shoebill(q, row, spec):
    f = shoe_facts(q, row)
    if not f:
        return unread('the rate', head(q, row)[:200])
    rate, hrs, lam = f
    x = N1(r'photographs exactly (\d+) catches', txt(q, q.steps[1].get('questionStatement'), row), int)
    P2, P3 = ppmf(lam, x), 1 - ppmf(lam, 0)
    out = need(q, row, 0, [rate, hrs, lam]) + need(q, row, 1, [lam, x, R(P2, 4)]) + need(q, row, 2, [lam, R(P3, 4)])
    out += card_numbers(q, row, 1, [lam, x, rate], [P2]) + card_numbers(q, row, 2, [lam, 0, 1, rate], [P3, ppmf(lam, 0)])
    out += card_params(q, row, 1, ks={x}, lam=lam) + card_params(q, row, 2, ks={0, 1}, lam=lam)
    out += lines(q, row, 0, ['λ=%s⋅%s=%s' % (s_(rate), s_(hrs), s_(lam))]) + lines(q, row, 1, ['λ=%s' % s_(lam), 'P(X=%d)=' % x])
    return out


def v_poisson_is(q, row, spec):
    """The Solution's reason speaks of the scenario's own interval: its numbers are the scenario's."""
    s = txt(q, q.steps[0].get('questionStatement'), row)
    sc = s[s.find('random variable?') + 16:]
    r = sol(q, row)
    r = r[r.rfind('remains constant.') + 17:r.rfind('Therefore')]
    extra_ = [x for x in nums(r) if x not in nums(sc)]
    return [err('solution-line', 'Part 1 solution', 'the reason names a number the scenario does not have.', '%s | %s' % (extra_, r[:120]))] if extra_ else []


def v_hurr(q, row, spec):
    f = hur_facts(q, row)
    if not f:
        return unread('the stem', head(q, row)[:200])
    lam, k = f
    out = []
    h = head(q, row)
    m = re.search(r'From (\d{4}) through (\d{4}), (\d+) hurricanes .*? an average of about (\d+(?:\.\d+)?) per year', h)
    if not m or R(Fraction(int(m.group(3)), int(m.group(2)) - int(m.group(1)) + 1), 1) != D(m.group(4)) or D(m.group(4)) != lam:
        out.append(err('stem-data', 'stem', 'the average per year is not the count over the years, or not the mean used.', m.groups() if m else h[:120]))
    P = 1 - pcdf(lam, k - 1)
    rows = [R(ppmf(lam, x), 4) for x in range(k)]
    out += need(q, row, 0, [lam] + rows + [R(pcdf(lam, k - 1), 4)])
    out += card_numbers(q, row, 0, [lam, k, k - 1], [P, pcdf(lam, k - 1)]) + card_params(q, row, 0, ks={k, k - 1}, lam=lam)
    s2 = sol(q, row, 1)
    a, b = R(20 * P, 0), R(30 * P, 0)
    g = N1(r'Take a generation to be (\d+) years', txt(q, q.steps[1].get('questionStatement'), row), int)
    if g:
        # the generation is given in the question since the Ch5 walk (B2 Option 1, 2026-12-05): g P(X >= k), then compared with 1
        e = R(g * R(P, 4), 0)
        out += lines(q, row, 1, ['%d⋅%s≈%s' % (g, R(P, 4), e), '%s%s1' % (e, '>' if e > 1 else '<' if e < 1 else '=')])
    elif 'roughly 20 to 30 years' not in s2 or 'about %s to %s such years' % (a, b) not in s2:
        out.append(err('solution-line', 'Part 2 solution', 'the number of such years in a generation is wrong.', '%s to %s' % (a, b)))
    # the table excerpt (Table panel): every row is the Poisson P(X = x) to four places; its sum and the complement
    tab = [t for t in tables(q, q.steps[0].get('solution'), row) if t['rows'] and t['rows'][0][0] == 'x']
    rows_ = [(int(r[0]), D(r[1])) for t in tab for r in t['rows'][1:] if len(r) == 2 and r[0].isdigit()]
    # the caption's "λ = 1.8" is an expression since 2026-12-02 (renders "λ=1.8"); plain text before
    if rows_ != [(x, R(ppmf(lam, x), 4)) for x in range(k)] or not tab or not re.search(r'λ ?= ?%s(?!\d)' % re.escape(str(lam)), tab[0]['caption']) or 'λ=%s' % lam not in tab[0]['rows'][0][-1].replace(' ', ''):
        out.append(err('table', 'Part 1 solution', 'the Poisson table excerpt is not P(X = x) for x = 0 to %d, lambda = %s.' % (k - 1, lam), rows_))
    tp = ''.join(txt(q, h_, row) for tl, h_ in panels(q, 0) if tl == 'table').replace(' ', '')
    rs = [R(ppmf(lam, x), 4) for x in range(k)]
    for w in ('P(X≤%d)=%s=%s' % (k - 1, '+'.join(map(str, rs)), sum(rs)), 'P(X≥%d)=1-%s=%s≈%s%%' % (k, sum(rs), 1 - sum(rs), R((1 - sum(rs)) * 100, 0))):
        if w.endswith('%') and w not in tp:
            w = w[:w.rfind('≈')]          # four places, no percent, since the Ch5 walk (B1, 2026-12-05)
            if not re.search(re.escape(w) + r'(?![\d%≈])', tp):
                out.append(err('solution-line', 'Part 1 table panel', 'a line of the table route is missing or wrong.', w))
            continue
        if w not in tp:
            out.append(err('solution-line', 'Part 1 table panel', 'a line of the table route is missing or wrong.', w))
    if 'x=0throughx=%d' % (k - 1) not in tp:
        out.append(err('solution-line', 'Part 1 table panel', 'the rows added are not x = 0 to %d.' % (k - 1)))
    out += lines(q, row, 0, ['P(X≥%d)=1-P(X≤%d)' % (k, k - 1)])
    return out


def v_goals(q, row, spec):
    f = goal_facts(q, row)
    if not f:
        return unread('the stem', head(q, row)[:200])
    lam, m = f
    h = head(q, row)
    out = []
    g = N1(r'([\d,]+) goals were scored across', h, int)
    if not g or R(Fraction(g, m), 2) != lam:
        out.append(err('stem-data', 'stem', 'the mean is not goals / matches.', (g, m, lam)))
    P = ppmf(lam, 0)
    new = 'FromPart1,P(X=0)≈' in flat(q, row, 1)        # four places carried into Part 2 since the Ch5 walk (B1, 2026-12-05)
    dp = 4 if new else 3
    out += need(q, row, 0, [lam, R(P, 4)]) + need(q, row, 1, [m, R(P, dp), R(m * R(P, dp), 0)])
    out += card_numbers(q, row, 0, [lam, 0], [P]) + card_params(q, row, 0, ks={0}, lam=lam)
    c = R(m * R(P, dp), 0)
    out += lines(q, row, 0, ['P(X=0)=(e-%s%s00!)=e-%s≈%s' % (lam, lam, lam, R(P, 4)), ('sox=0andthemeanis%s' % lam) if 'sox=0andthemeanis' in flat(q, row, 0) else
                             ('resultisexactlyzerogoals.Here,λ=%sandx=0' % lam)])   # fresh review 2026-12-05: rule first
    out += lines(q, row, 1, ['FromPart1,P(X=0)≈%s' % R(P, 4) if new else 'P(X=0)isabout%s%%' % R(P * 100, 1), '%d⋅%s≈%s' % (m, R(P, dp), c),
                             '%s%s1' % (c, '>' if c > 1 else '<'), 'expectedabout%stimes' % c])
    return out


def v_hparams(q, row, spec):
    f = hyper_words(q, row)
    return [] if f else unread('N, n and k', ask(q, row)[:200])


def v_hinterp(q, row, spec):
    f = hi_facts(q, row)
    if not f:
        return unread('the stem', ask(q, row)[:200])
    (N, n, k), x, st = f
    P = R(hpmf(N, k, n, x) * 100, 0)
    return [] if P == st else [err('stem-data', 'stem', 'the probability stated is not the hypergeometric P(X = x) as a whole percent.', '%s vs %s' % (st, P))]


def v_hb(q, row, spec):
    f = hb_facts(q, row)
    if not f or not f['pb']:
        return unread('the batch or the binomial value', head(q, row)[:240])
    N, k, n, x = f['N'], f['k'], f['n'], f['x']
    pb = f['pb']
    out = []
    if (int(pb.group(1)), int(pb.group(2))) != (k, N) or D(pb.group(3)) != fr(Fraction(k, N)) or D(pb.group(4)) != R(bpmf(n, x, Fraction(k, N)), 4):
        out.append(err('stem-data', 'stem', 'the binomial p or the binomial value in the stem is wrong.', pb.group(0)))
    H = hpmf(N, k, n, x)
    out += need(q, row, 0, [N, k, N - k, n, x, n - x, R(H, 4)])
    out += card_numbers(q, row, 0, [N, k, n, x, N - k, fr(Fraction(k, N))], [H, bpmf(n, x, Fraction(k, N))]) + card_params(q, row, 0, ks={x})
    return out


def v_walleye(q, row, spec):
    f = walleye_facts(q, row)
    if not f:
        return unread('the counts', head(q, row)[:200])
    Nh = Fraction(f['n'] * f['k'], f['x'])
    k, n, x, sh = f['k'], f['n'], f['x'], f['share']
    N0 = R(Nh, 0)
    t3 = txt(q, q.steps[2].get('questionStatement'), row)
    low = N1(r'could be as low as about (\d+)', t3, int)
    rng = N1(r'gives a range of (\d+) fish on either side of the estimate', t3, int)     # Ch5 walk A37 (2026-12-05)
    if low is None and rng is not None:
        low = int(N0) - rng
    out = (need(q, row, 0, [k, n, x, R(Nh, 6), N0]) + need(q, row, 1, [fr(sh), R(Nh, 6), R(sh * Nh, 2), R(sh * Nh, 0), R(sh * Fraction(N0), 1)]))
    out += lines(q, row, 0, ['%d⋅(%dN)=%d' % (n, k, x), 'N=(%d⋅%d%d)≈%s≈%s' % (k, n, x, R(Nh, 6), N0)])
    out += lines(q, row, 1, ['%s⋅%s≈%s≈%s' % (s_(sh), R(Nh, 6), R(sh * Nh, 2), R(sh * Nh, 0)),
                             '%s⋅%s=%s≈%s' % (s_(sh), N0, s_(sh * Fraction(N0)), R(sh * Fraction(N0), 0))])
    if low is not None:
        # "The low end of the range is 630 − 90 = 540" since the Ch5 walk open items (2026-12-05)
        f2 = flat(q, row, 2).replace('−', '-')
        if rng is not None and ('lowendoftherangeis%d-%d=%d' % (int(N0), rng, low)) in f2:
            out += lines(q, row, 2, ['%s⋅%d=%s' % (s_(sh), low, s_(sh * low))])
        else:
            out += lines(q, row, 2, ['aslowas%d' % low, '%s⋅%d=%s' % (s_(sh), low, s_(sh * low))])
    out += lines(q, row, 1, ['is%susingtheunroundedestimate,or%susingtheroundedestimate' % (R(sh * Nh, 0), R(sh * Fraction(N0), 0))])
    return out


def v_walleye2(q, row, spec):
    f = walleye2_facts(q, row)
    if not f:
        return unread('the two surveys', head(q, row)[:200])
    (n1, k1, N1_), (n2, k2, N2_) = f
    out = []
    h = head(q, row)
    if R(Fraction(n1 * k1, int(re.search(r'contained (\d+) tagged', h).group(1))), 0) != N1_:
        out.append(err('stem-data', 'stem', 'the spring estimate is not n k / x.'))
    want = []
    for n, k, N in f:
        var = Fraction(n * k * (N - k) * (N - n), N * N * (N - 1))
        want += [R(Fraction(n * k, N), 1), R(var, 6), R(fr(var).sqrt(), 1)]
    out += need(q, row, 0, want[0::3]) + need(q, row, 1, want[1::3] + want[2::3])
    s1, s2, s3 = flat(q, row, 0), flat(q, row, 1), flat(q, row, 2)
    for j, (n, k, N) in enumerate(f):
        mu, var = want[3 * j], want[3 * j + 1]
        sd = want[3 * j + 2]
        if not re.search(r'%d⋅\(%d%s\)≈%s' % (n, k, re.escape('{:,}'.format(N)).replace(',', ',?'), mu), s1):
            out.append(err('solution-line', 'Part 1 solution', 'the mean line of a survey is missing or wrong.', '%d·%d/%d ≈ %s' % (n, k, N, mu)))
        if 'σ=sqrt(%s)≈%s' % (var, sd) not in s2:
            out.append(err('solution-line', 'Part 2 solution', 'the SD line of a survey is missing or wrong.', 'sqrt(%s) ≈ %s' % (var, sd)))
        if '≈%sσ=sqrt(%s)≈%s' % (var, var, sd) not in s2:
            out.append(err('solution-line', 'Part 2 solution', 'the variance line of a survey is missing or wrong.', '%s, sqrt %s' % (var, sd)))
        cv = R(sd / mu * 100, 0)
        # "CV=((4.3106.0))⋅100%≈4%" (the book's CV formula with its 100%) since the Ch5 walk (2026-12-05)
        if not any(w % (sd, m_, cv) in s3 for m_ in (mu, s_(mu)) for w in ('CV=(%s%s)≈%s%%', 'CV=((%s%s))⋅100%%≈%s%%')):
            out.append(err('solution-line', 'Part 3 solution', 'a coefficient of variation line is missing or wrong.', '%s/%s ≈ %s%%' % (sd, mu, cv)))
    out += lines(q, row, 0, ['thespringmeanis%sandthesummermeanis%s' % (want[0], want[3])])
    out += lines(q, row, 1, ['thespringstandarddeviationis%sandthesummerstandarddeviationis%s' % (want[2], want[5])])
    return out


VERSION = {'ch5_ev_table': v_ev_table, 'ch5_ev_claims': v_ev_claims, 'ch5_ev_game': v_ev_claims, 'ch5_suppliers': v_suppliers,
           'ch5_plan': v_plan, 'ch5_returns': v_returns, 'ch5_life': v_life, 'ch5_guess_mean': v_guess, 'ch5_binom_pmf': v_pmf,
           'ch5_binom_center': v_center, 'ch5_binom_usual': v_usual, 'ch5_binom_tail': v_tail, 'ch5_binom_zero': v_zero,
           'ch5_binom_table': v_btable, 'ch5_kickers': v_kickers, 'ch5_binom_exact': v_exact, 'ch5_zero_defects': v_zd,
           'ch5_lambda': v_lambda, 'ch5_poisson_is': v_poisson_is, 'ch5_poisson_interp': v_pinterp, 'ch5_poisson_scale': v_pscale, 'ch5_poisson_atleast': v_patleast,
           'ch5_shoebill': v_shoebill, 'ch5_hurricanes': v_hurr, 'ch5_goals': v_goals, 'ch5_hyper_params': v_hparams,
           'ch5_hyper_interp': v_hinterp, 'ch5_hyper_binom': v_hb, 'ch5_walleye': v_walleye, 'ch5_walleye2': v_walleye2}
