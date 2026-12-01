r"""BEG 4e Chapter 4 calculators (4.1 probability, 4.2 Addition Rule, 4.3 Multiplication Rule and counting, 4.4
Bayes' Theorem, 4.5 permutations and combinations, 4.6 combining the rules), built for the 2026-11-24
Chapter 4 gate folder (25 questions).

Method (BEG3 Chapter 4; 4.4 Bayes' Theorem is new in BEG4 and follows its Example 4.4.3 as the skill records it):
  4.1  classical P(E) = n(E) / n(S), all outcomes known and equally likely; experimental: from the outcomes of
       repeated trials; subjective: an educated guess; Law of Large Numbers: the more trials, the closer the
       experimental probability is to the true probability.
  4.2  P(E or F) = P(E) + P(F) - P(E and F); mutually exclusive events have no outcomes in common.
  4.3  without replacement P(E and F) = P(E) * P(F | E); Fundamental Counting Principle k1 * k2 * ... * kn.
  4.4  P(A | B) = P(B | A) P(A) / P(B), P(B) = P(A and B) + P(A^c and B).
  4.5  nPr = n! / (n - r)!, nCr = n! / (r! (n - r)!).
  4.6  counts of cases that cannot overlap are added; P(E) = n(E) / n(S) with n(S) and n(E) counted.

Everything is worked out from what the student sees (stem, table, figure), never from the key or distractor
columns: the events are found by listing (the 8 outcomes of three trials, the 4 cells of a cross, the 52 cards,
every joint distribution on a grid, every n and r), and the counts are exact whole numbers. Every stored 0%
free-response answer must be the mistake its own feedback names (wrong-answer-unexplained, feedback-mismatch).
Every multiple-choice choice is judged from its words. A screen that rests on a definition or a judgement is
marked CONCEPT: the calculator shows only that the key agrees with the rule written here, so a person still
confirms it.

Spec {"topic": name, ...column letters}:
  ch4_types            {}                           4.1.CQ1 CONCEPT
  ch4_not_classical    {}                           4.1.CQ2 CONCEPT
  ch4_type_reason      {}                           4.1.CQ3 CONCEPT
  ch4_lln              {"claim"}                    4.1.CQ4 CONCEPT
  ch4_three_trials     {"list", "fig"}              4.1.CQ7
  ch4_punnett          {"table", "S", "E"}          4.1.RD1 (Part 2: what a probability means is CONCEPT)
  ch4_exclusive        {}                           4.2.CQ1 (implications tested; what "never" asks is CONCEPT)
  ch4_deck             {"l1", "l2", "names"}        4.2.CQ3
  ch4_energy           {"table", "fig"}             4.2.RD1 (Part 3, which reason counts, is CONCEPT)
  ch4_password         {}                           4.3.CQ2
  ch4_pallet           {}                           4.3.RD1 (Part 2, which reason counts, is CONCEPT)
  ch4_bayes_table      {"target", "complement"}     4.4.RD1, 4.4.RD2 (Part 2 computed, except "almost none")
  ch4_bayes_test       {}                           4.4.RD3 (Part 2, which reason counts, is CONCEPT)
  ch4_spam             {}                           4.4.TB7 and its 7 Step-By-Step screens
  ch4_rare {} 4.4.TB11 (CONCEPT: "best explains")   ch4_bayes_what {} 4.4.TB12 CONCEPT
  ch4_cond {} 4.4.TB13 (choice 1 is a definition, CONCEPT; the other three are tested on every joint distribution)
  ch4_rfact            {}                           4.5.CQ1 (Part 1 CONCEPT; Part 2 computed)
  ch4_lottery          {}                           4.5.RD3
  ch4_perm1            {}                           4.5.TB37 and its 5 Step-By-Step screens
  ch4_tapas            {}                           4.6.CQ1 (which categories a diet excludes is CONCEPT)
  ch4_route {} 4.6.TB16 CONCEPT                     ch4_combined {} 4.6.TB17 CONCEPT
  ch4_orchestra        {}                           4.6.TB6
"""
import html as _html
import itertools
import math
import re
import xml.etree.ElementTree as ET
from decimal import Decimal
from fractions import Fraction

from qrender import settings, accepts, boxes, round_half_up, html_to_text
from .gate_common import D, cell, render_safe, numbers
from .beg4_poisson_normal import _judge
from .beg4_ch7 import _q, _choices, _rules, _clean
from .beg4_ch3 import fill, table_rows
from .beg4_ch2 import plain, err, ends_with_key, svgs, stexts

TOPIC_NAMES = ('ch4_types', 'ch4_not_classical', 'ch4_type_reason', 'ch4_lln', 'ch4_three_trials', 'ch4_punnett',
               'ch4_exclusive', 'ch4_deck', 'ch4_energy', 'ch4_password', 'ch4_pallet', 'ch4_bayes_table',
               'ch4_bayes_test', 'ch4_spam', 'ch4_rare', 'ch4_bayes_what', 'ch4_cond', 'ch4_rfact', 'ch4_lottery',
               'ch4_perm1', 'ch4_tapas', 'ch4_route', 'ch4_combined', 'ch4_orchestra')
FAMILY = {'p3t': 'probability of event E in three trials', 'cross': 'probability from the Punnett square',
          'or': 'probability of one event or the other', 'low': 'probability of a low-carbon source',
          'both': 'probability that both pass', 'post': 'P(A | B)', 'pac': 'P(A complement)', 'pbac': 'P(B | A complement)',
          'pab': 'P(A and B)', 'pacb': 'P(A complement and B)', 'pb': 'P(B)', 'r': 'the value of r',
          'white': 'white-ball selections', 'tickets': 'possible tickets', 'w1': 'ways to choose the dishes',
          'w2': 'ways to choose from the dishes allowed', 'w3': 'probability that the selection meets the requirement',
          'o1': 'possible sections', 'o2': 'probability of one section size'}
F, T = False, True
UNREAD = -999999


# --- reading what the student sees --------------------------------------------------------------

def txt(q, s, row):
    """The words of a field as the student reads them: values filled in, figures, styles and comments removed.
    Letters written one tag at a time (the alleles c c) stay together."""
    h = re.sub(r'<svg.*?</svg>|<style.*?</style>|<!--.*?-->', ' ', fill(q, s or '', row), flags=re.S)
    t = _clean(html_to_text(re.sub(r'<(?:br|/p|/div|/td|/th|/li)[^>]*>', r'\g<0> ', h)).replace('{,}', ''))
    t = re.sub(r'([(\[“]) ', r'', t)
    return re.sub(r' ([,.;:)\]”%])', r'', re.sub(r'(\d) -(?=[a-z])', r'-', t))


def ask(q, row, i=0):
    """The stem and the question of one part, every value filled in."""
    return txt(q, (q.d.get('questionHeader') or '') + ' <br /> ' + (q.steps[i].get('questionStatement') or ''), row)


def sol(q, row, i=0):
    return txt(q, q.steps[i].get('solution'), row)


def ctext(q, row, spec, key):
    return txt(q, str(cell(q, row, spec, key) or ''), row)


def safe_numbers(q, s, row):
    """Numbers of a field with a fraction's numerator and denominator kept apart."""
    return numbers(_clean(render_safe(q, re.sub(r'<style.*?</style>', ' ', s or '', flags=re.S), row)))


def body(s):
    """A tutor field after its restated stem (the Header / Body divider), so the stem's own numbers do not count."""
    p = re.split(r'<br />\r?\n<br />\r?\n', s or '', maxsplit=1)
    return p[1] if len(p) == 2 else p[0]


def mml(e):
    """MathML as a line of text, a fraction written (a/b)."""
    tag = e.tag.split('}')[-1]
    kids = [mml(c) for c in e]
    if tag == 'mfrac' and len(kids) == 2:
        return '(%s/%s)' % tuple(kids)
    if tag == 'mtr':
        return ''.join(kids) + ' '
    return (e.text or '') + ''.join(k + (c.tail or '') for k, c in zip(kids, e))


def compact(q, row, i):
    """The Solution body as one string without spaces; a fraction is written (a/b)."""
    def ex(m):
        x = q.expr.get(int(m.group(1))) or {}
        t = re.sub(r'<!--.*?-->', '', q._sub_vars(x.get('mathml') or x.get('value') or '', row, []))
        try:
            return ' ' + mml(ET.fromstring(_html.unescape(re.sub(r'&(lt|gt|amp);', r'&amp;;', t)))) + ' '
        except ET.ParseError:
            return ' ' + q.expr_text(int(m.group(1)), row, []) + ' '
    h = re.sub(r'<style.*?</style>', ' ', re.sub(r'@Expression\[(\d+)\]', ex, body(q.steps[i].get('solution'))), flags=re.S)
    return re.sub(r'\s|⁢|⁡', '', _clean(html_to_text(q._sub_vars(h, row, [])))).replace('−', '-').replace('&gt;', '>').replace('&lt;', '<')


def lines(q, row, i, want):
    s = compact(q, row, i)
    bad = [w for w in want if w not in s]
    return [err('solution-line', 'Part %d solution' % (i + 1), 'a line of the calculation is missing or wrong.', ' ; '.join(bad))] if bad else []


def same_symbols(q, texts):
    """The formulas are judged from their LaTeX; the letters and digits of the MathML the student sees must agree."""
    out = []
    for t in texts:
        for k in re.findall(r'@Expression\[(\d+)\]', t or ''):
            e = q.expr[int(k)]
            a = re.sub(r'\\variable\[\w+\]\[[A-Z]+\]', '', e.get('value') or '')
            a = re.sub(r'\\text\{([^}]*)\}', r'\1', a.replace('\\complement', '∁'))
            a = re.sub(r'\\[a-z]+', '', a)
            b = re.sub(r'@Variable\.\w+\[[A-Z]+\]|\\variable\[\w+\]\[[A-Z]+\]', '', re.sub(r'<[^>]+>', '', e.get('mathml') or '')).replace('&#x2201;', '∁')
            b = re.sub(r'&[#\w]+;', '', b)
            x, y = (sorted(re.findall(r'[A-Za-z0-9∁]', v)) for v in (a, b))
            if x != y:
                out.append(err('latex-vs-mathml', 'expression %s' % k, 'the MathML does not show the same letters and digits as the LaTeX.', '%s / %s' % (a, b)))
    return out


def need(q, row, i, want, where='solution'):
    got = safe_numbers(q, body(q.steps[i].get(where)), row)
    bad = [str(v) for v in want if D(str(v)) not in got]
    return [err('solution-line', 'Part %d %s' % (i + 1, where), 'a value the Solution needs is missing or wrong.', ', '.join(bad))] if bad else []


def fr(x, dp=30):
    """A Fraction as a Decimal with dp places: an exact value stays exact."""
    x = Fraction(x)
    return Decimal(x.numerator) / Decimal(x.denominator)


def big_numbers(q, row, i, allowed):
    """Every large number of the Solution (the tool cards too) is one of the counts."""
    bad = sorted({n for n in safe_numbers(q, body(q.steps[i].get('solution')), row) if n >= 10000} - {D(a) for a in allowed})
    return [err('solution-line', 'Part %d solution' % (i + 1), 'a count shown (text or tool card) is not one of the counts.', ', '.join(map(str, bad)))] if bad else []


def sign_and_closer(q, row, i, exact, places):
    """The = / ≈ sign before the final value, and "approximately" in the closing sentence (a NOTE: no rule)."""
    s, v = sol(q, row, i), round_half_up(fr(exact), places)
    is_exact = fr(exact) == v
    out = []
    for m in re.finditer(r'([=≈])\s*%s(?![\d.])' % re.escape(str(v)), s.replace(',', '')):
        if (m.group(1) == '=') != is_exact:
            out.append(err('sign', 'Part %d solution' % (i + 1), 'the = / ≈ sign before the answer is wrong for this version.', '%s, exact %.8f' % (m.group(0), float(exact))))
            break
    end = s[s.rfind('Therefore'):]
    if ('approximately' in end) == is_exact and str(v) in end.replace(',', ''):
        out.append(('NOTE', 'closer-approximately', 'Part %d solution' % (i + 1), 'the closing sentence and the rounding of the '
                    'answer do not agree on "approximately".', end[-110:]))
    return out


def unread(what, ex=''):
    return [err('cannot-read-data', 'stem', 'the calculator could not read %s.' % what, ex)]


def C(n, r):
    return math.comb(int(n), int(r))


def Pm(n, r):
    return math.perm(int(n), int(r))


# --- LaTeX formulas, evaluated -------------------------------------------------------------------

class Bad(Exception):
    pass


def lx(s):
    s = re.sub(r'\\left|\\right|\\displaystyle|\\,|\\;|\s', '', s or '')
    return s.replace('\\dfrac', '\\frac').replace('\\cdot', '*').replace('\\mid', '|')


def evaluate(s, env, probs=None):
    """The value of a formula: numbers, letters of env, + - *, factorials, fractions, nPr, nCr, P(event)."""
    s, pos = lx(s), [0]

    def peek(k=1):
        return s[pos[0]:pos[0] + k]

    def eat(t):
        if peek(len(t)) != t:
            raise Bad(s + ' at ' + str(pos[0]))
        pos[0] += len(t)

    def group():
        eat('{')
        v = expr()
        eat('}')
        return v

    def primary():
        m = re.match(r'\{\}_\{(\w+)\}([PC])_\{?(\w+)\}?', s[pos[0]:])
        if m:
            pos[0] += m.end()
            a, b = (Fraction(env[x]) if x in env else Fraction(x) for x in (m.group(1), m.group(3)))
            if b > a or b < 0:
                raise Bad('nPr')
            return Fraction((Pm if m.group(2) == 'P' else C)(a, b))
        if probs:
            for ev, v in sorted(probs.items(), key=lambda k: -len(k[0])):
                if peek(len(ev)) == ev:
                    pos[0] += len(ev)
                    return Fraction(v)
        if peek(5) == '\\frac':
            eat('\\frac')
            a, b = group(), group()
            if b == 0:
                raise Bad('zero')
            return a / b
        for o, c in (('(', ')'), ('[', ']')):
            if peek() == o:
                eat(o)
                v = expr()
                eat(c)
                return v
        m = re.match(r'\d+', s[pos[0]:])
        if m:
            pos[0] += m.end()
            return Fraction(int(m.group(0)))
        if peek() in env:
            v = env[peek()]
            pos[0] += 1
            return Fraction(v)
        raise Bad(s + ' at ' + str(pos[0]))

    def factor():
        v = primary()
        while peek() == '!':
            eat('!')
            if v.denominator != 1 or v < 0:
                raise Bad('factorial')
            v = Fraction(math.factorial(int(v)))
        return v

    def term():
        v = factor()
        while True:
            if peek() == '*':
                eat('*')
                v *= factor()
            elif peek() and peek() not in '+-)]}=':
                v *= factor()
            else:
                return v

    def expr():
        neg = peek() == '-'
        if neg:
            eat('-')
        v = -term() if neg else term()
        while peek() and peek() in '+-':
            o = peek()
            eat(o)
            v = v + term() if o == '+' else v - term()
        return v
    v = expr()
    if pos[0] != len(s):
        raise Bad(s + ' left over')
    return v


def holds(eq, envs, probs=None):
    """True when the equation is true in every case given (None when it cannot be read)."""
    parts = lx(eq).split('=')
    seen = False
    for i, e in enumerate(envs):
        try:
            v = [evaluate(x, e, probs[i] if probs else None) for x in parts]
        except Bad as b:
            if ' at ' in str(b) or 'left over' in str(b):
                return None
            return False
        seen = True
        if len(set(v)) != 1:
            return False
    return seen


def latex(q, text):
    """The LaTeX of an answer that is one expression, else its plain words."""
    m = re.fullmatch(r'\s*@Expression\[(\d+)\]\s*', text or '')
    return q.expr[int(m.group(1))].get('value') if m else re.sub(r'<[^>]+>', '', text or '').strip()


def joints():
    """Joint distributions of two events A, B on a grid: every P(A and B), P(A only), P(B only), P(neither)."""
    n = 12
    return [tuple(Fraction(x, n) for x in (a, b, c, n - a - b - c)) for a in range(n + 1) for b in range(n + 1 - a)
            for c in range(n + 1 - a - b) if a + b and a + c]


def pr(j):
    ab, a_, b_, no = j
    A, B = ab + a_, ab + b_
    return {'A': A, 'B': B, 'AB': ab, 'A|B': ab / B, 'B|A': ab / A}


# --- the facts of each question -------------------------------------------------------------------

def trial_facts(q, row):
    """(sequences in the event, all 8 sequences) from the words of the stem. M = success, N = failure."""
    t = ask(q, row)
    S = [''.join(x) for x in itertools.product('MN', repeat=3)]
    m = re.search(r'Let E be the event that, in three (.+?), (.+?)\. What is the probability', t)
    if not m or not re.search(r'\b50 ?% of the time', t) or 'independent' not in t:
        return None, S
    ev = m.group(2)
    num = {'one': 1, 'two': 2, 'three': 3}
    k = re.search(r'(exactly|at least|at most) (one|two|three)\b', ev)
    if k:
        n = num[k.group(2)]
        test = {'exactly': lambda c: c == n, 'at least': lambda c: c >= n, 'at most': lambda c: c <= n}[k.group(1)]
    elif 'all three times' in ev:
        test = lambda c: c == 3
    else:
        return None, S
    ch = 'N' if re.search(r'\bmiss(?:es)?\b|\btails\b|\bincorrectly\b', ev) else 'M'
    return [s for s in S if test(s.count(ch))], S


def cross_facts(q, row):
    """(the four cells, the favorable ones, recessive?) worked from the genotypes and the rule in the stem."""
    t = ask(q, row)
    rec = re.search(r'only if they inherit two recessive alleles \((\w)\1\)', t)
    dom = re.search(r'if they inherit at least one dominant allele \((\w)\), while', t)
    g = re.findall(r'genotype (\w\w)\b', t)
    if re.search(r'two parents who each carry the recessive allele, with genotype', t):
        g = g * 2
    if not (rec or dom) or len(g) != 2:
        return None
    cells = [''.join(sorted(a + b, key=lambda ch: (ch.islower(), ch))) for b in g[1] for a in g[0]]
    recessive = rec is not None
    up = dom.group(1) if dom else rec.group(1).upper()
    fav = [c for c in cells if (c == c.lower() if recessive else up in c)]
    other = [c for c in cells if (c != c.upper() if recessive else c == up + up)]   # the other trait's rule
    return cells, fav, other, recessive


RANKS = ['ace'] + [str(i) for i in range(2, 11)] + ['jack', 'queen', 'king']
SUITS = {'clubs': 'black', 'spades': 'black', 'diamonds': 'red', 'hearts': 'red'}
DECK = [(r, s) for s in SUITS for r in RANKS]


def cards(words):
    w = re.sub(r'^an? ', '', words.strip().lower())
    if w in ('red card', 'black card'):
        return {c for c in DECK if SUITS[c[1]] == w.split()[0]}
    if w == 'face card':
        return {c for c in DECK if c[0] in ('jack', 'queen', 'king')}
    if w in RANKS:
        return {c for c in DECK if c[0] == w}
    if w + 's' in SUITS:
        return {c for c in DECK if c[1] == w + 's'}
    return set()


def deck_facts(q, row):
    m = re.search(r'Write E for (an? [\w ]+?) and F for (an? [\w ]+?)\.', ask(q, row))
    a = re.search(r'Find the probability that the card is (an? [\w ]+?) or (an? [\w ]+?)\.', ask(q, row))
    if not m or not a or m.groups() != a.groups():
        return None
    e, f = cards(m.group(1)), cards(m.group(2))
    return (e, f, m.groups()) if e and f else None


RENEW = ('hydro', 'wind', 'solar', 'bioenergy & other renewables')
FOSSIL = ('coal', 'natural gas', 'oil & other fossil')


def energy_facts(q, row, spec):
    R = [[c for _, c in r] for r in table_rows(fill(q, cell(q, row, spec, 'table'), row))]
    P = {r[0].lower(): D(r[1]) for r in R if len(r) == 2}
    m = re.search(r'came from (\w+) or (\w+)\?', ask(q, row, 0))
    return P, (m.groups() if m else None)


def pallet_facts(q, row):
    t = ask(q, row, 0)
    m = re.search(r'defect rate of about (\d+) ?%, so a pallet of (\d+) modules contains about (\d+) defective', t)
    k = re.search(r'randomly tests (\d+) of the (\d+) modules', t)
    th = re.search(r'is at least (0\.\d+); otherwise the pallet is returned', ask(q, row, 1))
    if not (m and k and th):
        return None
    return tuple(int(x) for x in m.groups()) + tuple(int(x) for x in k.groups()) + (Fraction(th.group(1)),)


def bayes_rows(q, row, spec):
    """[(name, count, share in the event)], index of the group asked about; the share is 1 - pct for a complement."""
    R = []
    for r in table_rows(fill(q, q.d.get('questionHeader') or '', row)):
        c = [x[1] for x in r]
        if len(c) == 3:
            p = Fraction(c[2].replace('%', '').strip()) / 100
            R.append((c[0], int(c[1].replace(',', '').replace('{', '').replace('}', '')), 1 - p if spec.get('complement') else p))
    t = ask(q, row, 0)
    t = t[t.find('Suppose one of these'):].lower()
    hit = [i for i, r in enumerate(R) if (r[0].lower() in t or r[0].lower().rstrip('.') + ' worker' in t)]
    if not R or len(hit) != 1:
        return None
    if bool(spec.get('complement')) != ('did not arrive on time' in t):
        return None
    return R, hit[0]


def bayes_table(q, row, spec):
    b = bayes_rows(q, row, spec)
    if not b:
        return None
    R, i = b
    n = sum(r[1] for r in R)
    pb = sum(Fraction(r[1], n) * r[2] for r in R)
    prior, cond = Fraction(R[i][1], n), R[i][2]
    flip = sum(Fraction(r[1], n) * (1 - r[2]) for r in R)
    return {'R': R, 'i': i, 'n': n, 'prior': prior, 'cond': cond, 'num': prior * cond, 'pb': pb, 'post': prior * cond / pb,
            'flip': prior * (1 - cond) / flip, 'shares': [Fraction(r[1], n) * r[2] / pb for r in R]}


def test_facts(q, row):
    t = ask(q, row, 0)
    a = re.search(r'correctly identified ([\d.]+) ?% of those who were infected', t)
    b = re.search(r'correctly ruled out ([\d.]+) ?% of those who were not infected', t)
    p = re.search(r'Assume the probability that this patient is infected is ([\d.]+\d)', t)
    w = re.search(r'([\d.]+) ?% of the COVID-19 laboratory tests', t)
    th = re.search(r'at least (\d+) ?% likely', ask(q, row, 1))
    if not (a and b and p and w and th):
        return None
    d = spam_like(Fraction(p.group(1)), Fraction(a.group(1)) / 100, 1 - Fraction(b.group(1)) / 100)
    d['threshold'], d['week'] = Fraction(int(th.group(1)), 100), Fraction(w.group(1)) / 100
    return d


def spam_like(prior, sens, fpr):
    ab, acb = prior * sens, (1 - prior) * fpr
    return {'prior': prior, 'cond': sens, 'fpr': fpr, 'num': ab, 'acb': acb, 'pb': ab + acb, 'post': ab / (ab + acb),
            'flip': ab / (ab + (1 - prior) * (1 - fpr))}


def spam_facts(q, row):
    t = ask(q, row, 0)
    a = re.search(r'correctly identifies (\d+) ?% of spam emails as spam', t)
    b = re.search(r'flags (\d+) ?% of legitimate emails as spam', t)
    p = re.search(r'Historically, (\d+) ?% of all incoming emails at this server are spam', t)
    ok = 'Let A be the event that an email is spam and let B be the event that the filter flags the email as spam' in t
    if not (a and b and p and ok):
        return None
    return spam_like(*(Fraction(int(x.group(1)), 100) for x in (p, a, b)))


def lottery_facts(q, row):
    t = ask(q, row, 0)
    a = re.search(r'selects (\d+) different numbers from (\d+) white balls', t)
    b = re.search(r'Before the change, a play cost \$ ?(\d+) and the Mega Ball was drawn from (\d+) gold balls\. '
                  r'After the change, a play costs \$ ?(\d+) and the Mega Ball is drawn from (\d+) gold balls', t)
    k = re.search(r'In how many ways can a player select (\d+) different white balls from the (\d+) available', t)
    if not (a and b and k) or a.groups() != k.groups() or 'one gold Mega Ball from a separate pool' not in t or 'white balls, numbered 1 through %s,' % a.group(2) not in t:
        return None
    if 'in effect after the' not in ask(q, row, 1) or 'The order in which the white balls are drawn does not matter' not in t:
        return None
    r, n = map(int, a.groups())
    c0, g0, c1, g1 = map(int, b.groups())
    return {'n': n, 'r': r, 'old': g0, 'new': g1, 'c0': c0, 'c1': c1, 'W': C(n, r), 'p4': re.search(r'fell', t)}


# CONCEPT: the categories a diet rules out, among the category names these menus use
ANIMAL = {'cheese', 'meat', 'seafood', 'cream-based', 'pork', 'egg', 'fish', 'shrimp'}
DIET = {'vegan': ANIMAL, 'allergic to seafood': {'seafood', 'fish', 'shrimp'}, 'allergic to dairy': {'cheese', 'cream-based'}}


def tapas_facts(q, row):
    t = ask(q, row, 0)
    m = re.search(r'choose (\d+) shareable tapas', t)
    menu = [(int(n), c) for n, c in re.findall(r'(\d+) ([a-z][a-z -]*?) dishes', t[t.find('There are'):t.find('Each dish')])]
    p2 = ask(q, row, 1)
    d = re.search(r'choose your (\d+) tapas if (\w+) (.+?) dishes\?', p2)
    if not m or len(menu) != 4 or not d or 'exactly one of these categories' not in t:
        return None
    words = re.search(r'(?:cannot eat|does not like) (.+)$', d.group(3))
    if not words:
        return None
    out = set(words.group(1).split(' or '))
    cats = {c for _, c in menu}
    if 'seafood' in out and 'seafood' not in cats:
        out = (out - {'seafood'}) | (cats & DIET['allergic to seafood'])
    r = int(m.group(1))
    n, k = sum(x for x, _ in menu), sum(x for x, c in menu if c not in out)
    diet = [v for w, v in DIET.items() if w in d.group(3)]
    return {'r': r, 'r2': int(d.group(1)), 'menu': menu, 'out': out, 'n': n, 'k': k, 'N': C(n, r), 'U': C(k, r),
            'known': out <= cats, 'diet_ok': (cats & diet[0] == out) if diet else True,
            'prod': math.prod(x for x, _ in menu), 'prod2': math.prod(x for x, c in menu if c not in out)}


def orchestra_facts(q, row):
    t, t2 = ask(q, row, 0), ask(q, row, 1)
    m = re.search(r'needs from (\d+) to (\d+) first violins', t)
    n = re.search(r'There are (\d+) violinists', t)
    k = re.search(r'what is the probability that it has (\d+) first violins', t2)
    if not (m and n and k):
        return None
    lo, hi, n, k = int(m.group(1)), int(m.group(2)), int(n.group(1)), int(k.group(1))
    c = {r: C(n, r) for r in range(lo, hi + 1)}
    return (lo, hi, n, k, c) if k in c else None


# --- free response -------------------------------------------------------------------------------

SBS_PREFIX = {'P(A∁)': 'pac', 'P(B|A∁)': 'pbac', 'P(AandB)': 'pab', 'P(A∁andB)': 'pacb', 'P(B)': 'pb', 'P(A|B)': 'post'}


def family_of_text(question, prefix):
    t = question.lower()
    for pat, fam in (('probability of event e', 'p3t'), ('using the punnett square, find', 'cross'),
                     ('low-carbon source', 'low'), (r'came from \w+ or \w+\?', 'or'), ('find the probability that the card is', 'or'),
                     ('both tested modules pass', 'both'), ('find the probability that it (?:came from|was) a', 'post'),
                     ('actually has covid', 'post'), ('enter the value of r', 'r'), ('different white balls', 'white'),
                     ('how many different tickets', 'tickets'), (r'what is the probability that the selection', 'w3'),
                     (r'choose your \d+ tapas if', 'w2'), (r'choose your \d+ tapas', 'w1'),
                     ('how many possible ways can the first violin', 'o1'), ('what is the probability that it has', 'o2')):
        if re.search(pat, t):
            return fam
    p = re.sub(r'[\s=]', '', prefix).replace('∣', '|')
    return SBS_PREFIX.get(p)


NEEDED = {'ch4_three_trials': ['p3t'], 'ch4_punnett': ['cross'], 'ch4_deck': ['or'], 'ch4_energy': ['or', 'low'], 'ch4_pallet': ['both'],
          'ch4_bayes_table': ['post'], 'ch4_bayes_test': ['post'], 'ch4_spam': ['post', 'pac', 'pbac', 'pab', 'pacb', 'pb'],
          'ch4_perm1': ['r'], 'ch4_lottery': ['white', 'tickets'], 'ch4_tapas': ['w1', 'w2', 'w3'], 'ch4_orchestra': ['o1', 'o2']}


def quantities(q, row, spec):
    t, out = spec['topic'], {}

    def put(kind, name, fam, v, label):
        out[name] = _q(name, fam, kind, fr(v), label)[1]
    right = lambda *a: put('right', *a)
    wrong = lambda *a: put('wrong', *a)
    if t == 'ch4_three_trials':
        ev, S = trial_facts(q, row)
        if ev is not None:
            k = len(ev)
            right('p3t', 'p3t', Fraction(k, len(S)), 'n(E) / n(S), the outcomes listed')
            wrong('cnt', 'p3t', k, 'the number of outcomes, not a probability')
            wrong('six', 'p3t', Fraction(k, 6), 'divided by 2 * 3, not 2^3')
            wrong('three', 'p3t', Fraction(k, 3), 'divided by the number of attempts')
            wrong('left', 'p3t', Fraction(len(S) - k, len(S)), 'the complement')
    elif t == 'ch4_punnett':
        f = cross_facts(q, row)
        if f:
            cells, fav, oth, _ = f
            right('cross', 'cross', Fraction(len(fav), 4), 'favorable cells / 4')
            wrong('cnt', 'cross', len(fav), 'the number of cells, not a probability')
            wrong('pct', 'cross', 25 * len(fav), 'a percent, not a decimal')
            wrong('oth', 'cross', Fraction(len(oth), 4), 'the cells counted by the rule of the other kind of trait')
    elif t == 'ch4_deck':
        f = deck_facts(q, row)
        if f:
            e, g, _ = f
            n = Fraction(len(DECK))
            right('or', 'or', len(e | g) / n, 'P(E) + P(F) - P(E and F), the cards counted')
            wrong('add', 'or', (len(e) + len(g)) / n, 'the overlap not subtracted')
            wrong('plus', 'or', (len(e) + len(g) + len(e & g)) / n, 'the overlap added')
            wrong('pe', 'or', len(e) / n, 'P(E) only')
            wrong('pf', 'or', len(g) / n, 'P(F) only')
            wrong('and', 'or', len(e & g) / n, 'P(E and F)')
    elif t == 'ch4_energy':
        P, two = energy_facts(q, row, spec)
        if two and all(x in P for x in two + RENEW + FOSSIL + ('nuclear',)):
            a, b = (Fraction(P[x]) for x in two)
            right('or', 'or', a + b, 'the two shares added')
            wrong('prod', 'or', a * b, 'the two shares multiplied')
            wrong('one_a', 'or', a, 'the first source only')
            wrong('one_b', 'or', b, 'the second source only')
            ren, fos = sum(Fraction(P[x]) for x in RENEW), sum(Fraction(P[x]) for x in FOSSIL)
            right('low', 'low', ren + Fraction(P['nuclear']), 'nuclear and every renewable source added')
            right('low_c', 'low', 1 - fos, '1 minus the fossil shares')
            wrong('ren', 'low', ren, 'nuclear left out')
            wrong('fos', 'low', fos, 'the fossil share')
    elif t == 'ch4_pallet':
        f = pallet_facts(q, row)
        if f:
            _, n, d, k, n2, _ = f
            g = n - d
            right('both', 'both', Fraction(Pm(g, k), Pm(n, k)), 'without replacement, the Multiplication Rule')
            wrong('indep', 'both', Fraction(g, n) ** k, 'the draws treated as independent')
            wrong('single', 'both', Fraction(g, n), 'one module only')
            wrong('def', 'both', Fraction(Pm(d, k), Pm(n, k)), 'both defective')
    elif t in ('ch4_bayes_table', 'ch4_bayes_test', 'ch4_spam'):
        f = bayes_table(q, row, spec) if t == 'ch4_bayes_table' else test_facts(q, row) if t == 'ch4_bayes_test' else spam_facts(q, row)
        if f:
            right('post', 'post', f['post'], "Bayes' Theorem from the stem's values")
            wrong('cond', 'post', f['cond'], 'P(B | A)')
            wrong('prior', 'post', f['prior'], 'P(A)')
            wrong('num', 'post', f['num'], 'the numerator P(A and B)')
            wrong('pb_', 'post', f['pb'], 'P(B)')
            wrong('flip', 'post', f['flip'], 'the percentage used in place of its complement')
            if t == 'ch4_spam':
                right('pac', 'pac', 1 - f['prior'], '1 - P(A)')
                right('pbac', 'pbac', f['fpr'], 'the rate at which legitimate email is flagged')
                right('pab', 'pab', f['num'], 'P(B | A) P(A)')
                right('pacb', 'pacb', f['acb'], 'P(B | A^c) P(A^c)')
                right('pb', 'pb', f['pb'], 'P(A and B) + P(A^c and B)')
    elif t == 'ch4_perm1':
        m = re.search(r'Simplify n ?P ?(\d+)\.', ask(q, row))
        if m:
            right('r', 'r', int(m.group(1)), 'the subscript after P in the question')
    elif t == 'ch4_lottery':
        f = lottery_facts(q, row)
        if f:
            W = f['W']
            right('white', 'white', W, 'nCr of the white balls')
            wrong('perm', 'white', Pm(f['n'], f['r']), 'the order counted')
            wrong('w_old', 'white', W * f['old'], 'the Mega Ball pool before the change included')
            wrong('w_new', 'white', W * f['new'], 'the Mega Ball pool after the change included')
            wrong('div', 'white', Fraction(f['n'], f['r']), 'n / r')
            wrong('rep', 'white', f['n'] ** f['r'], 'repetition allowed')
            right('tickets', 'tickets', W * f['new'], 'white-ball selections times Mega Balls')
            wrong('t_old', 'tickets', W * f['old'], 'the pool in effect before the change')
            wrong('t_add', 'tickets', W + f['new'], 'the Mega Balls added')
            wrong('t_white', 'tickets', W, 'the white balls only')
            wrong('t_perm', 'tickets', Pm(f['n'], f['r']) * f['new'], 'the order of the white balls counted')
    elif t == 'ch4_tapas':
        f = tapas_facts(q, row)
        if f and f['known'] and f['U']:
            n, k, r, N, U = f['n'], f['k'], f['r'], f['N'], f['U']
            right('w1', 'w1', N, 'nCr of all the dishes')
            wrong('w1_prod', 'w1', f['prod'], 'one dish of each type')
            wrong('w1_perm', 'w1', Pm(n, r), 'a permutation')
            wrong('w1_inv', 'w1', Fraction(1, N), 'the probability of one selection')
            right('w2', 'w2', U, 'nCr of the dishes allowed')
            wrong('w2_prod', 'w2', f['prod2'], 'one dish of each allowed type')
            wrong('w2_perm', 'w2', Pm(k, r), 'a permutation')
            wrong('w2_inv', 'w2', Fraction(1, U), 'the probability of one selection')
            wrong('w2_all', 'w2', N, 'the dishes ruled out not removed')
            right('w3', 'w3', Fraction(U, N), 'n(E) / n(S)')
            wrong('w3_flip', 'w3', Fraction(N, U), 'n(S) / n(E)')
            wrong('w3_comp', 'w3', 1 - Fraction(U, N), 'the complement')
            wrong('w3_one', 'w3', Fraction(1, N), 'one selection counted as favorable')
            # feedback "the favorable outcomes are only the selections meeting the requirement": a student who
            # counted selections that do NOT meet it (all of them, or the others)
            wrong('w3_toomany', 'w3', 1, 'every selection counted as favorable')
    elif t == 'ch4_orchestra':
        f = orchestra_facts(q, row)
        if f:
            lo, hi, n, k, c = f
            tot = sum(c.values())
            right('o1', 'o1', tot, 'the combinations of every size added')
            wrong('mid', 'o1', c[k], 'one size only')
            wrong('big', 'o1', c[hi], 'the largest size only')
            wrong('small1', 'o1', c[lo], 'the smallest size only')
            wrong('ends', 'o1', c[lo] + c[hi], 'the two end sizes only')
            right('o2', 'o2', Fraction(c[k], tot), 'nCk over the total of Part 1')
            wrong('small', 'o2', Fraction(c[lo], tot), 'the smallest size')
            wrong('large', 'o2', Fraction(c[hi], tot), 'the largest size')
            wrong('ratio', 'o2', Fraction(c[k], c[hi]), 'divided by the sections of one size')
    for fam in NEEDED.get(t, ()):
        # unreadable stem: no right answer can match, so the version is reported, never skipped
        if not any(i['family'] == fam and i['kind'] == 'right' for i in out.values()):
            put('right', fam, fam, UNREAD, 'the answer (the stem, table or figure could not be read)')
    return out


# what a 0% answer's own feedback says went wrong -> the quantity the stored value must be (first match wins)
FEEDBACK = {
    'p3t': [('is a fraction, not a count', 'cnt'), ('found by multiplying two by itself three times', 'six'), ('not by multiplying two by three', 'six'), ('not the number of attempts', 'three')],
    'cross': [('number of favorable cells is a count', 'cnt'), ('not as a percent', 'pct'), ('counting the cells the other way', 'oth')],
    'or': [('so they are not counted twice', 'add'), ('it does not add them', 'plus'), ('either event, not just one', 'pe|pf'),
           ('means you add their probabilities', 'prod'), ('instead of using just one', 'one_a|one_b')],
    'low': [('nuclear is also a low-carbon', 'ren'), ('not fossil fuels', 'fos')],
    'both': [('two draws are not independent', 'indep'), ('both tested modules pass, not just one', 'single')],
    'post': [(r'is counted among .+, not among', 'cond'), ('condition on different events', 'cond'),
             (r'updates a probability after .+ so it does not return', 'prior'), ('instead of stopping at the numerator', 'num'),
             ('is the denominator of', 'pb_')],
    'white': [('not the order they were drawn in', 'perm'), ('Mega Ball pool is not included yet', 'w_old|w_new'),
              ('not the pool size divided by the number chosen', 'div')],
    'tickets': [(r'instead of the \d+ used before', 't_old'), ('the Mega Balls multiply the white-ball', 't_add'), ('until a Mega Ball has been chosen', 't_white')],
    'w1': [('one dish from each type', 'w1_prod'), ('a combination and not a permutation', 'w1_perm'), ('not the probability of a selection', 'w1_inv')],
    'w2': [('one dish from each allowed type', 'w2_prod'), ('a combination and not a permutation', 'w2_perm'), ('not the probability of a selection', 'w2_inv')],
    'w3': [('not the other way around', 'w3_flip'), ('not its complement', 'w3_comp'),
           ('favorable outcomes are only the selections meeting', 'w3_toomany'),
           ('every selection that meets the requirement, not a single selection', 'w3_one')],
    'o1': [('a section of a single size', 'mid'), ('the largest section is only one', 'big'), ('not just the two end sizes', 'ends')],
    'o2': [('smallest section size is not', 'small'), ('largest section size is not', 'large'), ('denominator is every possible section', 'ratio')],
}


def stored_wrong_findings(q, row, spec):
    Q, out = quantities(q, row, spec), []
    for lab, u, _ in q.parts():
        vals = [str(q.value(boxes(a)[0], row)) for a in u.get('answers') or [] if u.get('answerType') == 'freeResponse' and (a.get('credit') or 0) < 100]
        dup = sorted({D(v) for v in vals if v != 'None' and sum(D(x) == D(v) for x in vals if x != 'None') > 1})
        if dup:
            out.append(err('duplicate-wrong', lab, 'two stored wrong answers have the same value.', dup[0]))
    for lab, u, sbs in q.parts():
        if u.get('answerType') != 'freeResponse':
            continue
        pre = ' '.join(txt(q, a.get('prefix') or '', row) for a in (u.get('answers') or [])[:1])
        fam = family_of_text(txt(q, u.get('questionStatement') or u.get('instruction'), row), pre)
        for i, a in enumerate(u.get('answers') or []):
            if (a.get('credit') or 0) >= 100:
                continue
            v = q.value(boxes(a)[0], row)
            fb = fb_of(q, row, a)
            da, tol = settings(u, a)
            hit = [k for k, it in Q.items() if it['family'] == fam and it['kind'] == 'wrong' and v is not None and
                   accepts(it['value'], v, da, tol)]
            if not hit:
                out.append(err('wrong-answer-unexplained', lab, 'stored wrong answer %d matches no known mistake for this screen.' % (i + 1), v))
                continue
            want = next((name for pat, name in FEEDBACK.get(fam, []) if re.search(pat, fb, re.I)), None)
            if want is None:
                out.append(err('feedback-unread', lab, 'the calculator cannot tell which mistake the feedback of wrong answer %d '
                               'names.' % (i + 1), fb[:100]))
            elif not any(re.fullmatch(want, h) for h in hit):
                out.append(err('feedback-mismatch', lab, 'wrong answer %d is %s, but its feedback names another mistake.'
                               % (i + 1, Q[hit[0]]['label']), '%s: %s' % (v, fb[:120])))
    return out


# --- rules from definitions and judgement (CONCEPT) ------------------------------------------------

def type_of(s):
    """The type of probability a 4.1.CQ1 scenario asks for, from its words (BEG3 4.1 definitions)."""
    hits = [k for k, pat in (('subjective', r'you think|you believe|your personal estimate'),
                             ('experimental', r'traffic data|observed probability|according to records|past statistics|traffic records'),
                             ('classical', r'\bSkittles?\b|red from the bag')) if re.search(pat, s)]
    return hits[0] if len(hits) == 1 else None


def situation_of(s):
    hits = [k for k, pat in (('subjective', r'\b(?:estimates|believes)\b'),
                             ('experimental', r'Out of \d+ products tested, \d+ passed|In the last \d+ games, the team won \d+|In a survey of \d+ customers, \d+ preferred'),
                             ('classical', r'fair six-sided die is rolled|drawn randomly from a standard 52-card deck|chosen at random from 1 to 10')) if re.search(pat, s)]
    return hits[0] if len(hits) == 1 else None


# 4.1.CQ2: a reason defeats classical probability when it says the outcomes cannot all be listed (the sample space
# is unknown or keeps changing) or that they are not equally likely
REASON = _rules([
    (r'estimated (?:with an experiment|using real-world data)', F), (r'^No data have been collected', F), (r'too many seats to calculate', F),
    (r'^No probability can be assigned', F), (r'applies only to games of chance', F),
    (r'is unknown', T), (r'not equal(?:ly likely)?\b', T), (r'not always present', T), (r'changes? (?:constantly|frequently|over time|throughout)', T),
    (r'unpredictable', T), (r'varies by time', T), (r'more popular than others', T), (r'different seating preferences', T),
    (r'equal chance of being chosen', T), (r'constantly enter and leave', T), (r'patterns vary', T), (r'not synchronized', T)])


def scenarios(q, row):
    return [txt(q, x, row) for x in re.findall(r'<li[^>]*>(.*?)</li>', fill(q, q.steps[0]['questionStatement'], row), re.S)]


def statement_truth(s, want):
    """4.2.CQ1: does the statement force the events to be mutually exclusive ('always') or force them to share an
    outcome ('never')? Tested on every population in which each of the two events is possible."""
    worlds = [w for k in range(1, 5) for w in itertools.combinations(('AB', 'A', 'B', 'none'), k)]
    if re.match(r'^There are no conditions under which', s):
        return False                       # a claim that no condition exists is no condition
    if re.match(r'^The two characteristics are equally common', s):
        ok = lambda w: True                # equal counts can be had with and without overlap
    elif re.match(r'^There are no ', s):
        ok = lambda w: 'AB' not in w
    elif re.match(r'^Some ', s):
        ok = lambda w: 'AB' in w
    elif re.match(r'^All (?:\w+ ){1,2}contain both ', s):
        ok = lambda w: w == ('AB',)
    elif re.match(r'^All ', s):
        ok = lambda w: 'AB' in w and 'A' not in w
    elif re.match(r'^These events are always mutually exclusive', s):
        ok = lambda w: 'AB' not in w
    else:
        return None
    W = [w for w in worlds if any(x in w for x in ('AB', 'A')) and any(x in w for x in ('AB', 'B')) and ok(w)]
    return bool(W) and all(('AB' not in w) if want == 'always' else ('AB' in w) for w in W)


STOP = set('a an the is of in to and or be with that your you event consider apartment hotel flight sushi roll rolls apartments hotels '
           'flights within minutes mile less costs offers offer includes has have contains'.split())


def content(s):
    return {w[:5] for w in re.findall(r'[a-z0-9]+', s.lower().replace('-', ' ')) if w not in STOP}


# --- multiple choice -------------------------------------------------------------------------------

def check_choice(q, row, unit, spec, lab):
    f = CHOICE.get(spec['topic'])
    return f(q, row, unit, spec, lab) if f else None


def part_no(q, unit):
    return next((i for i, s in enumerate(q.steps) if s is unit), None)


def c_types(q, row, unit, spec, lab):
    S = scenarios(q, row)
    kinds = [type_of(s) for s in S]
    if len(S) != 3 or None in kinds or len(set(kinds)) != 3:
        return [('ERROR', 'cannot-read-scenario', 'the calculator could not classify the three scenarios.', str(list(zip(S, kinds))))]
    norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
    want = {k: norm(s) for s, k in zip(S, kinds)}

    def truth(s):
        m = re.split(r'\b(Subjective|Experimental|Classical) ?= ?', s)
        got = dict(zip([x.lower() for x in m[1::2]], [norm(x) for x in m[2::2]]))
        if len(got) != 3 or any(v not in want.values() for v in got.values()):
            return None
        return got == want
    return _judge(_choices(q, row, unit), truth, ', '.join(kinds))


def c_not_classical(q, row, unit, spec, lab):
    return _judge(_choices(q, row, unit), REASON, 'unknown or changing outcomes, or outcomes not equally likely')


def c_type_reason(q, row, unit, spec, lab):
    st = ask(q, row, 0)
    k = situation_of(st)
    if k is None:
        return [('ERROR', 'cannot-read-scenario', 'the calculator could not classify the situation.', st)]

    def truth(s):
        if re.match(r'^All .*known and equally likely', s):
            noun = 'die' if 'die' in s else '52-card' if '52 cards' in s else '1 to 10' if '1 to 10' in s else '\0'
            return k == 'classical' and noun in st
        return _rules([(r'educated guess based on judgments?, making it an example of subjective', k == 'subjective'),
                       (r'outcomes observed in trials, making it an example of experimental', k == 'experimental'),
                       (r'lists all the outcomes, making it an example of classical', F),
                       (r'^The two possible outcomes are not equally likely, so the criteria for experimental', F),
                       (r'can only be estimated by repeating the experiment', F)])(s)
    return _judge(_choices(q, row, unit), truth, k)


def c_lln(q, row, unit, spec, lab):
    return _judge(_choices(q, row, unit), _rules([(r'^Repeat the experiment for many more trials', T), (r'^Conclude that', F),
                  (r'balance out the early results', F), (r'^Nothing can be done', F)]), 'Law of Large Numbers: more trials')


def c_punnett(q, row, unit, spec, lab):
    f = cross_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the cross could not be worked from the stem.')]
    p = Fraction(len(f[1]), 4)
    trait = re.search(r"couple's child having (.+?)\. Using", ask(q, row, 0))

    def truth(s):
        m = re.match(r"^Each of the couple's children has a (\d+) ?% chance of having (.+?)\.$", s.replace('’', "'"))
        if m:
            return Fraction(int(m.group(1)), 100) == p and trait is not None and m.group(2) == trait.group(1)
        return _rules([(r'^About \d+ ?% of all people', F), (r'^If the couple has four children, exactly \d of them', F),
                       (r'definitely', p == 1)])(s)
    return _judge(_choices(q, row, unit), truth, 'P(E) = %s' % p)


def c_exclusive(q, row, unit, spec, lab):
    m = re.search(r'Under what condition would these events (always|never) be mutually exclusive', ask(q, row, 0))
    if not m:
        return [('ERROR', 'cannot-read-data', 'the question was not understood.')]
    return _judge(_choices(q, row, unit), lambda s: statement_truth(s, m.group(1)), m.group(1) + ' mutually exclusive')


def c_energy(q, row, unit, spec, lab):
    P, _ = energy_facts(q, row, spec)
    if not all(x in P for x in RENEW + FOSSIL + ('nuclear',)):
        return [('ERROR', 'cannot-read-data', 'the table could not be read.')]
    v = sum(Fraction(P[x]) for x in RENEW + ('nuclear',))
    if 'more than half of its electricity comes from low-carbon sources' not in ask(q, row, 2):
        return [('ERROR', 'cannot-read-data', 'the rule of Part 3 was not understood.')]
    return _judge(_choices(q, row, unit), _rules([
        (r'^Yes, because more than half of its electricity comes from low-carbon', v > Fraction(1, 2)),
        (r'^No, because less than half of its electricity comes from low-carbon', v < Fraction(1, 2)),
        (r'uses several different low-carbon sources', F), (r'still uses some fossil fuels', F)]), 'low-carbon share %s' % fr(v))


def c_password(q, row, unit, spec, lab):
    t = ask(q, row, 0)
    m = re.search(r'repetition of characters is (allowed|not allowed)\..* versus when repetition is (allowed|not allowed)\?', t)
    if not m or m.group(1) == m.group(2):
        return [('ERROR', 'cannot-read-data', 'the question was not understood.', t)]
    # every pool of characters and every length of two or more: with repetition N^L, without it N(N - 1)...
    more = all(N ** L > Pm(N, L) for N in (10, 26, 36, 52, 62) for L in range(2, 9))
    # a first character from a smaller pool A, the rest from all N: A * N^(L-1) against A * (N - 1)...
    more = more and all(A * N ** (L - 1) > A * Pm(N - 1, L - 1) for A, N in ((26, 36), (26, 52), (52, 62)) for L in range(2, 9))
    up = more and m.group(1) == 'allowed'
    return _judge(_choices(q, row, unit), _rules([(r'^It increases the number', up), (r'^It decreases the number', not up and more),
                  (r'remains the same', F), (r'impossible to determine', F)]), 'repetition %s' % m.group(1))


def c_pallet(q, row, unit, spec, lab):
    f = pallet_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the pallet could not be read from the stem.')]
    _, n, d, k, _, th = f
    p = Fraction(Pm(n - d, k), Pm(n, k))
    return _judge(_choices(q, row, unit), _rules([
        (r'^Accept the pallet, because the probability that both tested modules pass is at least the threshold', p >= th),
        (r'^Return the pallet, because the probability that both tested modules pass is below the threshold', p < th),
        (r'because most individual modules pass', F), (r'because at least one module in the pallet is defective', F)]), '%.4f vs %s' % (float(p), fr(th)))


def c_bayes_table(q, row, unit, spec, lab):
    f = bayes_table(q, row, spec)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the table could not be read.')]
    p, others = f['post'], [s for i, s in enumerate(f['shares']) if i != f['i']]
    half = Fraction(1, 2)
    return _judge(_choices(q, row, unit), _rules([
        (r'^Fewer than half of the positive tests came from', p < half), (r'^More than half of the positive tests came from', p > half),
        (r'^Almost none of the positive tests', p < Fraction(1, 50)),                 # CONCEPT: "almost none" = under 2%
        (r'^About the same number of positive tests', abs(p - half) < Fraction(1, 20)),
        (r'a smaller share of the flights .* than of the flights it scheduled', p < f['prior']),
        (r'a larger share of the flights .* than of the flights it scheduled', p > f['prior']),
        (r'the same share of the flights', p == f['prior']),
        (r'a larger share of the flights .* than any other carrier', p > max(others))]), 'share %.4f, before %.4f' % (float(p), float(f['prior'])))


def c_bayes_test(q, row, unit, spec, lab):
    f = test_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the test could not be read from the stem.')]
    meets = f['post'] >= f['threshold']
    return _judge(_choices(q, row, unit), _rules([
        (r'^Send the patient .* falls short of the clinic', not meets), (r'^Record the case .* meets the clinic', meets),
        (r'^Record the case .* rarely misidentifies', F),
        (r'^Send the patient .* fails to detect most', not meets and f['cond'] < Fraction(1, 2))]), '%.4f vs %s' % (float(f['post']), fr(f['threshold'])))


def prob_env(prior, sens, fpr):
    d = spam_like(prior, sens, fpr)
    c = 'A^{\\complement}'
    return {'P(A|B)': d['post'], 'P(B|A)': sens, 'P(A)': prior, 'P(B|%s)' % c: fpr, 'P(%s)' % c: 1 - prior, 'P(B)': d['pb'],
            'P(A\\text{and}B)': d['num'], 'P(%s\\text{and}B)' % c: d['acb']}


def c_spam(q, row, unit, spec, lab):
    G = [prob_env(Fraction(a, 10), Fraction(b, 10), Fraction(c, 10)) for a in (1, 3, 5, 8) for b in (2, 6, 9) for c in (1, 4, 7)]
    ch = [(latex(q, a.get('text')), (a.get('credit') or 0) >= 100) for a in unit['answers']]
    return _judge(ch, lambda s: holds(s, [{}] * len(G), G), "Bayes' Theorem on %d cases" % len(G))


def c_rare(q, row, unit, spec, lab):
    g = [(Fraction(p, 100), Fraction(s, 100), Fraction(f, 100)) for p in (1, 2, 5, 10, 30, 60) for s in (90, 95, 99) for f in (1, 5, 10, 40)]
    D_ = [(p, s, f, spam_like(p, s, f)) for p, s, f in g]
    low = [x for x in D_ if x[3]['post'] < Fraction(1, 2)]
    fits = bool(low) and all((x[3]['acb'] > x[3]['num']) == (x[3]['post'] < Fraction(1, 2)) for x in D_) and any(x[0] <= Fraction(5, 100) for x in low)
    same = all(x[1] == x[3]['post'] for x in D_)
    return _judge(_choices(q, row, unit), _rules([
        (r'^When the condition is rare, the group without it produces more false positives than the group with it produces true positives', fits),
        (r'are the same quantity', same), (r'^A test with a high detection rate must also have a low false positive rate', F),
        (r'given to too few people', F)]), 'PPV below one half exactly when false positives outnumber true positives')


def c_bayes_what(q, row, unit, spec, lab):
    J = [pr(j) for j in joints()]
    ok = all(p['A|B'] == p['B|A'] * p['A'] / p['B'] for p in J)
    return _judge(_choices(q, row, unit), _rules([
        (r'^It gives P\(A ?. ?B\) when what is known is P\(B ?. ?A\) and the unconditional probabilities', ok),
        (r'^It gives the probability that both events occur together', all(p['A|B'] == p['AB'] for p in J)),
        (r'^It removes the condition entirely', all(p['A|B'] == p['A'] for p in J)), (r'^It gives an exact value', F)]), 'checked on every joint distribution')


def c_cond(q, row, unit, spec, lab):
    J = [pr(j) for j in joints()]
    diff = [p for p in J if p['A|B'] != p['B|A']]
    rarer = all((p['A|B'] > p['B|A']) == (p['B'] < p['A']) for p in diff)   # the larger one conditions on the rarer event
    out = _judge(_choices(q, row, unit), _rules([
        (r'^They condition on different events: one assumes B occurred, the other assumes A occurred', T),      # CONCEPT (definition)
        (r'^They are equal, since both describe the probability that A and B occur together', not diff),
        (r'^They are equal whenever A and B are independent', all(p['A|B'] == p['B|A'] for p in J if p['AB'] == p['A'] * p['B'])),
        (r'^The larger of the two is always the one that conditions on the rarer event', rarer),
        (r'^The larger of the two is always the one that conditions on the more common event',
         all((p['A|B'] > p['B|A']) == (p['B'] > p['A']) for p in diff))]), 'checked on %d joint distributions' % len(J))
    fb = ' '.join(txt(q, a.get('explainError') or '', row) for a in unit['answers'])
    if rarer and 'which one is larger depends on the probabilities involved, not on a fixed rule' in fb:
        out.append(('ERROR', 'feedback-false', 'the feedback says no fixed rule decides which is larger, but P(A | B) / P(B | A) = '
                    'P(A) / P(B), so the one that conditions on the rarer event is always the larger.'))
    return out


def c_rfact(q, row, unit, spec, lab):
    if part_no(q, unit) == 0:
        return _judge(_choices(q, row, unit), _rules([(r'ordering of the items selected', T), (r'^The number of the items selected', F),
                      (r'^The total number of items available', F)]), 'CONCEPT: r! counts the orderings of the selected items')
    if 'more than one item' not in ask(q, row, 1) or 'permutations than combinations' not in ask(q, row, 1):
        return [('ERROR', 'cannot-read-data', 'the sentence to complete was not understood.')]
    cases = [(Pm(n, r), C(n, r)) for n in range(2, 9) for r in range(2, n + 1)]
    return _judge(_choices(q, row, unit), _rules([(r'^more$', all(a > b for a, b in cases)), (r'^(?:fewer|less)$', all(a < b for a, b in cases)),
                  (r'^the same number of$', all(a == b for a, b in cases))]), '%d cases of n and r' % len(cases))


def c_lottery(q, row, unit, spec, lab):
    f = lottery_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the rules could not be read from the stem.')]
    fell = Fraction(f['old'] - f['new'], f['old'])

    def drop(m):
        return Fraction(int(m.group(1)), 100) == fell
    return _judge(_choices(q, row, unit), _rules([
        (r'^The number of possible tickets fell by (?:about )?(\d+) ?%, so each ticket.s chance at the jackpot rose slightly', lambda m: drop(m) and f['new'] < f['old']),
        (r'^The number of possible tickets fell by (?:about )?(\d+) ?%, because', drop),
        (r'^The number of possible tickets did not change', fell == 0), (r'^The number of possible tickets rose', fell < 0)]), 'fell by %s%%' % fr(fell * 100))


def c_perm1(q, row, unit, spec, lab):
    N = range(3, 8)
    t = txt(q, unit.get('questionStatement') or unit.get('instruction'), row)
    ch = [(latex(q, a.get('text')), (a.get('credit') or 0) >= 100) for a in unit['answers']]
    same = lambda target: (lambda s: holds('%s=%s' % (target, s), [{'n': n, 'r': 1} for n in N]))
    if 'Which formula do you begin with' in t:
        envs = [{'n': n, 'r': r} for n in N for r in range(1, n)]
        truth = lambda s: lx(s).startswith('{}_{n}P_{r}=') and holds(s, envs)   # a permutation formula, and true
    elif 'Which product does the numerator' in t:
        truth = lambda s: lx(s).startswith('n!=') and holds(s, [{'n': n} for n in N])
    elif 'Which expression do you get' in t:
        truth = same('(n-1)!')
    elif 'Simplify' in t or 'in simplest form' in t:
        truth = same('{}_{n}P_{1}')
    else:
        return [('ERROR', 'cannot-read-data', 'the question was not understood.', t)]
    return _judge(ch, truth, 'n = 3 to 7')


def c_route(q, row, unit, spec, lab):
    cases = [(n, k) for n in range(2, 9) for k in range(1, n + 1)]
    single = all(k == 1 for n, k in cases)                        # the complement of "at least k" has k cases (0 .. k - 1)
    mixed = len({(n - k + 1) < k for n, k in cases}) == 2         # each side is the shorter one in some problem
    indep = all(1 - p['A'] == 1 - p['A'] and p['AB'] == p['A'] * p['B'] for p in map(pr, joints()))
    return _judge(_choices(q, row, unit), _rules([
        (r'^By comparing how many separate cases each side covers, then taking whichever side has fewer', mixed),
        (r'^Always by the complement rule, because the complement of an event of this kind is a single case', single),
        (r'^Always by summing directly, because the complement rule holds only when the events are independent', indep),
        (r'^By whether the outcomes are equally likely', F)]), 'at least k of n: n - k + 1 cases against k')


def c_combined(q, row, unit, spec, lab):
    return _judge(_choices(q, row, unit), _rules([
        (r'^Several techniques can now appear in one problem, so you must decide which ones apply and when', T),
        (r'replaced by a single general formula', F), (r'^Only the arithmetic gets heavier', F), (r'^Order stops mattering', F)]),
        'CONCEPT: BEG3 4.6 combines the earlier techniques')


CHOICE = {'ch4_types': c_types, 'ch4_not_classical': c_not_classical, 'ch4_type_reason': c_type_reason, 'ch4_lln': c_lln,
          'ch4_punnett': c_punnett, 'ch4_exclusive': c_exclusive, 'ch4_energy': c_energy, 'ch4_password': c_password,
          'ch4_pallet': c_pallet, 'ch4_bayes_table': c_bayes_table, 'ch4_bayes_test': c_bayes_test, 'ch4_spam': c_spam,
          'ch4_rare': c_rare, 'ch4_bayes_what': c_bayes_what, 'ch4_cond': c_cond, 'ch4_rfact': c_rfact,
          'ch4_lottery': c_lottery, 'ch4_perm1': c_perm1, 'ch4_route': c_route, 'ch4_combined': c_combined}

# Solutions that end by quoting the keyed choice (the others have their own check below)
QUOTES = {'ch4_type_reason', 'ch4_lln', 'ch4_punnett', 'ch4_exclusive', 'ch4_energy', 'ch4_pallet', 'ch4_bayes_table',
          'ch4_bayes_test', 'ch4_rare', 'ch4_bayes_what', 'ch4_cond', 'ch4_lottery', 'ch4_perm1', 'ch4_route', 'ch4_combined'}


# --- per-version checks ---------------------------------------------------------------------------

def check_version(q, row, spec):
    out = stored_wrong_findings(q, row, spec)
    if spec['topic'] in QUOTES:
        out += ends_with_key(q, row)
    f = VERSION.get(spec['topic'])
    return out + (f(q, row, spec) if f else [])


def fb_of(q, row, a):
    return txt(q, a.get('explainError'), row).replace('’', "'")


def v_types(q, row, spec):
    out, S = [], scenarios(q, row)
    kinds = [type_of(s) for s in S]
    s = sol(q, row)
    for x, k in zip(S, kinds):
        if re.sub(r'\W', '', x) + 'Thisis%sprobability' % k not in re.sub(r'\W', '', s):
            out.append(err('solution-line', 'Part 1 solution', 'the Solution names another type for a scenario.', '%s: %s' % (k, x)))
    for a in q.steps[0]['answers']:
        if (a.get('credit') or 0) >= 100:
            continue
        m = re.split(r'\b(Subjective|Experimental|Classical) ?= ?', txt(q, a['text'], row))
        lab = {type_of(v): k.lower() for k, v in zip(m[1::2], m[2::2])}
        f = fb_of(q, row, a)
        W = '(subjective|experimental|classical)'
        for kind, pat in (('subjective', r'(?:personally expect|belief-based scenario) ' + W),
                          ('experimental', r'(?:(?:built|based) on collected data|data-based scenario) ' + W),
                          ('classical', r'equally(?: |-)likely(?: |-)outcomes(?: scenario)? ' + W)):
            g = re.search(pat, f)
            if g and g.group(1) != lab.get(kind):
                out.append(err('feedback-mismatch', 'Part 1', 'the feedback describes another choice.', f[-200:]))
            elif not g and not (kind == 'subjective' and 'identified the subjective scenario correctly' in f and lab.get(kind) == kind):
                out.append(err('feedback-unread', 'Part 1', 'the feedback does not say how the %s scenario was labeled.' % kind, f[-200:]))
    return out


def v_not_classical(q, row, spec):
    out, s = [], sol(q, row)
    for c, k in _choices(q, row, q.steps[0]):
        m = re.search(re.escape(c.rstrip('.')) + r': This is (correct|incorrect) because (.{20,})', s)
        if not m or (m.group(1) == 'correct') != k:
            out.append(err('solution-line', 'Part 1 solution', 'the Solution does not mark this choice as it is keyed.', c))
        elif k and not re.search(r'sample space|equally likely', m.group(2)[:260]):
            out.append(err('solution-line', 'Part 1 solution', 'the reason does not name the condition that fails.', c))
    return out


def v_type_reason(q, row, spec):
    out, st = [], ask(q, row)
    k = situation_of(st)
    if k and 'This makes it %s probability' % k not in sol(q, row):
        out.append(err('solution-line', 'Part 1 solution', 'the Solution names another type.', k))
    m = re.search(r'(?:Out of|In the last|In a survey of) (\d+) [a-z]+(?: tested)?, (?:the team won )?(\d+)', st)
    if k == 'experimental' and (not m or int(m.group(2)) > int(m.group(1))):
        out.append(err('stem-data', 'stem', 'the count is larger than the number of trials, or could not be read.', st[:80]))
    for c, _ in _choices(q, row, q.steps[0]):
        m = re.search(r'\{ ?(\w+) ?, ?does not (\w+) ?\}', c)
        if 'sample space' in c and (not m or m.group(1) != m.group(2) or
                                    {'win': 'w[io]n'}.get(m.group(1), m.group(1)) and not re.search({'win': 'w[io]n'}.get(m.group(1), m.group(1)), st)):
            out.append(err('choice-vs-stem', 'Part 1', 'the sample space of this choice is not the stem\'s event.', c))
    return out


def v_lln(q, row, spec):
    out, st, s = [], ask(q, row), sol(q, row)
    claim = ctext(q, row, spec, 'claim')
    noun = re.search(r'\b(coin|die|spinner|deck|bag|wheel)\b', claim)
    first = st[:st.find('. After only')]
    if not noun or noun.group(1) not in first or len(re.findall(r'probability of (.+?) was quite different', st)) != 1:
        out.append(err('choice-vs-stem', 'Part 1', 'the device of the second choice is not the stem\'s.', claim))
    if 'does not mean that ' + claim not in s:
        out.append(err('solution-line', 'Part 1 solution', 'the Solution does not answer the second choice.', claim))
    if 'Law of Large Numbers' not in s or 'as the number of trials increases' not in s:
        out.append(err('solution-line', 'Part 1 solution', 'the Solution does not use the Law of Large Numbers.'))
    return out


def v_trials(q, row, spec):
    ev, S = trial_facts(q, row)
    if ev is None:
        return unread('the event', ask(q, row)[:160])
    out = []
    listed = re.findall(r'[MN]{3}', re.sub(r'[ ,]', ' ', re.sub(r'</?var>', '', re.sub(r'<span class="sr-only">.*?</span>', '', str(cell(q, row, spec, 'list'))))))
    sr = re.search(r'class="sr-only">(.*?)</span>', str(cell(q, row, spec, 'list')))
    if sorted(listed) != sorted(ev) or not sr or [x.replace(' ', '') for x in sr.group(1).split(', ')] != listed:
        out.append(err('solution-line', 'Part 1 solution', 'the outcomes listed are not those of the event.', '%s, not %s' % (listed, ev)))
    h = str(cell(q, row, spec, 'fig'))
    leaves = [t for _, _, t in stexts(svgs(h)[0]) if re.fullmatch(r'[MN]{3}', t)]
    d = [x.replace(' ', '') for x in re.findall(r'\b[MN] [MN] [MN]\b', plain(h))]
    if sorted(leaves) != sorted(S) or d != leaves:
        out.append(err('figure', 'tree diagram', 'the leaves or the description are not the eight outcomes.', '%s / %s' % (leaves, d)))
    s = sol(q, row)
    m = re.search(r'M represents “(.+?)” and N represents “(.+?)[.,]?”', s.replace('"', '”'))
    if not m or re.search(r'miss|tails|incorrect', m.group(1)) or not re.search(r'miss|tails|incorrect', m.group(2)):
        out.append(err('solution-line', 'Part 1 solution', 'the letters M and N do not stand for success and failure.', m.groups() if m else s[300:500]))
    if 'n(E)=%d' % len(ev) not in s.replace(' ', ''):
        out.append(err('solution-line', 'Part 1 solution', 'n(E) is wrong.', len(ev)))
    return out + need(q, row, 0, [8, round_half_up(fr(Fraction(len(ev), 8)), 4)]) + sign_and_closer(q, row, 0, Fraction(len(ev), 8), 4)


def v_punnett(q, row, spec):
    f = cross_facts(q, row)
    if not f:
        return unread('the cross', ask(q, row)[:160])
    cells, fav, oth, rec = f
    out = []
    R = [[c.replace(' ', '') for _, c in r] for r in table_rows(fill(q, cell(q, row, spec, 'table'), row))]
    got = [c for r in R for c in r if re.fullmatch(r'[A-Za-z]{2}', c)]
    if sorted(got) != sorted(cells):
        out.append(err('table-vs-stem', 'table', 'the Punnett square is not the cross of the genotypes in the stem.', '%s, not %s' % (got, cells)))
    sets = [re.findall(r'\w\w', ctext(q, row, spec, k)) for k in ('S', 'E')]
    if sorted(sets[0]) != sorted(cells) or sorted(sets[1]) != sorted(fav):
        out.append(err('solution-line', 'Part 1 solution', 'the sets listed are not the outcomes.', sets))
    for a in q.steps[0]['answers']:
        m = re.search(r'the other way gives ([\d.]+\d)', fb_of(q, row, a))
        if m and D(m.group(1)) != q.value(boxes(a)[0], row):
            out.append(err('feedback-mismatch', 'Part 1', 'the feedback quotes another value.', m.group(1)))
    p = Fraction(len(fav), 4)
    trait = re.search(r"couple's child having (.+?)\. Using", ask(q, row, 0).replace('’', "'"))
    for x in [c for c, _ in _choices(q, row, q.steps[1])] + [fb_of(q, row, a) for a in q.steps[1]['answers'] if a.get('explainError')]:
        if not trait or trait.group(1) not in x:
            if 'cystic fibrosis' in x or 'red hair' in x or 'extra finger' in x or 'albinism' in x or 'sickle' in x or 'have' in x:
                out.append(err('choice-vs-stem', 'Part 2', 'a choice or its feedback does not name the trait of the stem.', x))
    s2 = sol(q, row, 1)
    if 'a %d%% chance of' % (100 * p) not in s2.replace(' %', '%'):
        out.append(err('solution-line', 'Part 2 solution', 'the percent is not P(E).', p))
    for c, _ in _choices(q, row, q.steps[1]):
        m = re.search(r'exactly (\d) of them', c) or re.search(r'^About (\d+) ?%', c)
        if m and int(m.group(1)) not in (len(fav), 25 * len(fav)):
            out.append(err('choice-vs-stem', 'Part 2', 'the number in this choice is not from Part 1.', c))
    return out + need(q, row, 0, [4, len(fav), round_half_up(fr(p), 4)]) + sign_and_closer(q, row, 0, p, 4)


def v_exclusive(q, row, spec):
    out, t = [], ask(q, row)
    w = re.search(r'You want (.+?)\. Consider (.+?)\. Under what', t)
    if w and sorted(numbers(w.group(1))) != sorted(numbers(w.group(2))):
        out.append(err('stem-data', 'stem', 'the events do not use the numbers of the wish.', w.group(0)[:120]))
    m = re.search(r'Consider the event that (.+?) and the event that (.+?)\. Under what', t)
    w = re.search(r'would these events (always|never) be', t)
    if not m or not w:
        return unread('the two events', t)
    A, B = content(m.group(1)), content(m.group(2))
    for c, _ in _choices(q, row, q.steps[0]):
        if re.match(r'^(There are no conditions|The two characteristics|These events)', c):
            continue
        k = content(c)
        if not (A - B) & k or not (B - A) & k:
            out.append(err('choice-vs-stem', 'Part 1', 'a choice is not about the two events of the stem.', '%s | %s / %s' % (c, m.group(1), m.group(2))))
    s = sol(q, row)
    want = ('Always mutually exclusive means the two events cannot occur at the same time' if w.group(1) == 'always' else
            'Never mutually exclusive means the two events share at least one outcome')
    if want not in s:
        out.append(err('solution-line', 'Part 1 solution', 'the Solution defines the other word (always / never).', w.group(1)))
    for a in q.steps[0]['answers']:
        if (a.get('credit') or 0) >= 100:
            continue
        c, f = txt(q, a['text'], row), fb_of(q, row, a)
        p = ('depends on the outcomes available' if 'depends on the outcomes available' in f and c.startswith('There are no conditions') else
             'cannot also be never mutually exclusive' if 'cannot also be never' in f and c.startswith('These events') else
             'no such condition exists' if c.startswith('There are no conditions') else 'never occur together' if c.startswith('These events') else
             'how common each one is' if c.startswith('The two char') else 'never occurring together' if c.startswith('There are no') else
             'always occurring together' if c.startswith('All') else 'at least one option has both')
        if p not in f:
            out.append(err('feedback-mismatch', 'Part 1', 'the feedback does not describe this choice.', c + ' | ' + f[:120]))
    return out


def v_deck(q, row, spec):
    f = deck_facts(q, row)
    if not f:
        return unread('the two events', ask(q, row)[-200:])
    e, g, w = f
    out, t = [], ask(q, row)
    n = numbers(t[:t.find('Write E')])
    facts = re.search(r'contains (\d+) cards \((\d+) red, (\d+) black\) divided into (\d+) suits \(clubs, spades, diamonds, and hearts\), '
                      r'where each suit contains (\d+) cards \(ace, 2 through 10, jack, queen, and king\)\. Of these cards, (\d+) are face cards \((\d+) jacks, (\d+) queens, (\d+) kings\)', t)
    if not facts or [int(x) for x in facts.groups()] != [52, 26, 26, 4, 13, 12, 4, 4, 4]:
        out.append(err('stem-data', 'stem', 'the description of the deck is wrong.', n))
    b = e & g
    names = ctext(q, row, spec, 'names')
    s = sol(q, row)
    if 'are %s, so %d cards are in both events' % (names, len(b)) not in s or 'both %s and %s' % w not in s:
        out.append(err('solution-line', 'Part 1 solution', 'the sentence about the cards in both events is wrong.', len(b)))
    said = set()
    ranks = [r for r in RANKS if re.search(r'\b%ss?\b' % r, names)]
    suits = [x for x in SUITS if x in names] or [x for x in SUITS if SUITS[x] in names.split() or SUITS[x] in names.replace('the ', '').split()]
    said = {(r, x) for r in ranks for x in suits}
    if said != b:
        out.append(err('solution-line', 'Part 1 solution', 'the cards named are not the cards in both events.', names))
    lab = [ctext(q, row, spec, k).lower() for k in ('l1', 'l2')]
    if lab != [re.sub(r'^an? ', '', x) for x in w]:
        out.append(err('figure', 'Venn diagram', 'the labels are not the two events.', lab))
    p = Fraction(len(e | g), 52)
    F3 = [len(e), len(g), len(b)]
    out += lines(q, row, 0, ['P(E)=(%d/52)' % F3[0], 'P(F)=(%d/52)' % F3[1], 'P(EandF)=(%d/52)' % F3[2], '(%d/52)+(%d/52)-(%d/52)' % tuple(F3)])
    return out + need(q, row, 0, [52, len(e), len(g), len(b), round_half_up(fr(p), 2)]) + sign_and_closer(q, row, 0, p, 2)


def v_energy(q, row, spec):
    P, two = energy_facts(q, row, spec)
    out = []
    if sum(P.values()) != 1 or set(P) != set(RENEW + FOSSIL + ('nuclear',)):
        out.append(err('table', 'table', 'the shares do not add to 1, or a source is missing.', sum(P.values())))
    if not two or len(out) and set(P) != set(RENEW + FOSSIL + ('nuclear',)):
        return out + unread('the two sources')
    a, b = P[two[0]], P[two[1]]
    low, fos = sum(P[x] for x in RENEW) + P['nuclear'], sum(P[x] for x in FOSSIL)
    country = re.search(r"chosen unit of (.+?)'s 2024", ask(q, row, 0).replace('’', "'"))
    title = plain(fill(q, cell(q, row, spec, 'table'), row))
    if not country or 'source: %s, 2024' % country.group(1) not in title:
        out.append(err('table', 'table', 'the table is titled with another country.', title[:80]))
    out += need(q, row, 0, [a, b, a + b]) + need(q, row, 1, [P['nuclear'], P['hydro'], P['wind'], P['solar'], P['bioenergy & other renewables'], low, fos])
    bio = 'bioenergy & other renewables'
    out += lines(q, row, 0, ['P(%s)=%s' % (two[0], a), 'P(%s)=%s' % (two[1], b), '%s+%s=%s' % (a, b, a + b)])
    out += lines(q, row, 1, ['+'.join(str(P[x]) for x in ('nuclear', 'hydro', 'wind', 'solar', bio)) + '=%s' % low, '1-%s=%s' % (fos, low)])
    s3, side = sol(q, row, 2), 'more' if low > Decimal('0.5') else 'less'
    if '%s%s0.50' % (low, '>' if side == 'more' else '<') not in re.sub(r'\s', '', _clean(render_safe(q, q.steps[2]['solution'], row))):
        out.append(err('solution-line', 'Part 3 solution', 'the comparison with 0.50 is wrong.', low))
    h = str(cell(q, row, spec, 'fig'))
    if 'The probability %s is marked on the scale, in the %s than half low-carbon region' % (low, side) not in plain(h):
        out.append(err('figure', 'probability scale', 'the description is not this version\'s.', plain(h)[-120:]))
    tx = stexts(svgs(h)[0])
    x0, x1 = (next(x for x, _, t in tx if t == k) for k in ('0', '1'))
    mark = [x for x, _, t in tx if t == 'P(low carbon) = %s' % low]
    poly = re.search(r'<polygon points="([^"]*)"', h)
    tip = float(poly.group(1).split()[-1].split(',')[0]) if poly else -1
    want = x0 + (x1 - x0) * float(low)
    if not mark or abs(tip - want) > 1:
        out.append(err('figure', 'probability scale', 'the marker or its label is not at the probability.', '%s, not %s' % (tip, want)))
    if country and "So %s's grid is %s than half low-carbon" % (country.group(1), side) not in s3.replace('’', "'"):
        out.append(err('solution-line', 'Part 3 solution', 'another country or the wrong side of one half is named.'))
    return out


def v_password(q, row, spec):
    out, t, s = [], ask(q, row), sol(q, row)
    up = re.search(r'repetition of characters is (allowed|not allowed)', t).group(1) == 'allowed'
    end = 'Therefore, %s repetition %s the number of possible passwords.' % (('allowing', 'increases') if up else ('disallowing', 'decreases'))
    if not s.endswith(end):
        out.append(err('solution-end', 'Part 1 solution', 'the Solution does not end on the keyed effect.', s[-90:]))
    if re.search(r'must start with a letter|first character must be', t):
        for bad in ('each position in the password can be filled with any available character',
                    'The number of choices stays the same for every position'):
            if bad in s:
                out.append(err('solution-line', 'Part 1 solution', 'false for this version: the first character is restricted, so '
                               'not every position can take any character and the numbers of choices differ: "%s".' % bad))
        for a in q.steps[0]['answers']:
            if 'each position in the password can still be filled from the full set of characters' in fb_of(q, row, a):
                out.append(err('feedback-false', 'Part 1', 'the feedback says each position can be filled from the full set, but the '
                               'first character is restricted in this version.', fb_of(q, row, a)[60:230]))
    return out


def v_pallet(q, row, spec):
    f = pallet_facts(q, row)
    if not f:
        return unread('the pallet', ask(q, row)[:200])
    rate, n, d, k, n2, th = f
    out = []
    if n2 != n or rate * n != 100 * d or k != 2:
        out.append(err('stem-data', 'stem', 'the defect rate, the pallet and the defective count do not agree.', f))
    g, p = n - d, Fraction(Pm(n - d, k), Pm(n, k))
    s2 = sol(q, row, 1)
    end = 'at least the threshold, the installer can accept' if p >= th else 'below the threshold, the pallet should be returned'
    if 'Because this probability is ' + end not in s2:
        out.append(err('solution-line', 'Part 2 solution', 'the decision sentence is wrong.', end))
    return (out + need(q, row, 0, [n, d, g, g - 1, n - 1, round_half_up(fr(p), 4)]) + need(q, row, 1, [round_half_up(fr(p), 4), fr(th)])
            + sign_and_closer(q, row, 0, p, 4))


def v_bayes_table(q, row, spec):
    f = bayes_table(q, row, spec)
    if not f:
        return unread('the table', ask(q, row)[:200])
    out, r = [], lambda x, dp: round_half_up(fr(x), dp)
    want = [f['n'], r(f['pb'], 6), r(f['post'], 4)]
    for name, c, p in f['R']:
        want += [c, r(Fraction(c, f['n']), 6), r(Fraction(c, f['n']) * p, 6), fr(p)]
    out += need(q, row, 0, want) + sign_and_closer(q, row, 0, f['post'], 4)
    pc = r(f['post'] * 100, 2)
    s2 = sol(q, row, 1)
    if '%s%%' % pc not in s2.replace(' %', '%'):
        out.append(err('solution-line', 'Part 2 solution', 'the percentage is not the Part 1 probability.', pc))
    if spec.get('complement'):
        pr_ = r(f['prior'] * 100, 2)
        if 'scheduled %s%% of' % pr_ not in ask(q, row, 1).replace(' %', '%'):
            out.append(err('stem-data', 'Part 2', 'the share of the flights stated in the question is wrong.', pr_))
        low = min(f['R'], key=lambda x: x[2]) is f['R'][f['i']]
        if ('lowest percentage of late flights' in s2) != low or '%s%%' % fr(f['cond'] * 100) not in s2.replace(' %', '%'):
            out.append(err('solution-line', 'Part 2 solution', 'the reason about this carrier\'s late flights is wrong.'))
    else:
        rest = r(100 - f['post'] * 100, 2)
        if 'remaining %s%%' % rest not in s2.replace(' %', '%'):
            out.append(err('solution-line', 'Part 2 solution', 'the remaining percentage is wrong.', rest))
        R, i = f['R'], f['i']
        if not (R[i][1] == min(x[1] for x in R) and R[i][2] == min(x[2] for x in R)):
            out.append(err('solution-line', 'Part 2 solution', 'this group is not both the smaller one and the one with the lower rate.'))
    return out


def v_bayes_test(q, row, spec):
    f = test_facts(q, row)
    if not f:
        return unread('the test', ask(q, row)[:200])
    r = lambda x, dp: round_half_up(fr(x), dp)
    out = need(q, row, 0, [fr(f['prior']), fr(f['cond']), fr(1 - f['prior']), fr(f['fpr']), r(f['num'], 6), r(f['acb'], 6), r(f['pb'], 6), r(f['post'], 4)])
    if f['prior'] != f['week']:
        out.append(err('stem-data', 'stem', 'the assumed probability is not the percentage reported that week.', fr(f['prior'])))
    if '%s%%' % r(f['post'] * 100, 2) not in sol(q, row, 1).replace(' %', '%') and '%s' % r(f['post'], 4) not in sol(q, row, 1):
        out.append(err('solution-line', 'Part 2 solution', 'the Part 1 probability is not shown.'))
    return out + sign_and_closer(q, row, 0, f['post'], 4)


def v_spam(q, row, spec):
    f = spam_facts(q, row)
    if not f:
        return unread('the filter', ask(q, row)[:200])
    r = lambda x, dp: round_half_up(fr(x), dp)
    out = need(q, row, 0, [fr(f['prior']), fr(f['cond']), fr(f['fpr']), fr(1 - f['prior']), fr(f['num']), fr(f['acb']), fr(f['pb']), r(f['post'], 4)])
    out += same_symbols(q, [a.get('text') for u in q.steps[0].get('stepByStep') or [] for a in u['answers']])
    # the Step-By-Step instruction quotes the rate of the stem
    for u in (q.steps[0].get('stepByStep') or []):
        t = txt(q, u.get('instruction'), row)
        m = re.search(r'flags (\d+) ?% of legitimate', t)
        if m and Fraction(int(m.group(1)), 100) != f['fpr']:
            out.append(err('sbs-data', 'Part 1 SBS', 'the rate in the step is not the stem\'s.', t))
        m = re.search(r'given that P\(A\)=([\d.]+\d)', t.replace(' ', '') if 'given' not in t else t)
        if m and Fraction(m.group(1)) != f['prior']:
            out.append(err('sbs-data', 'Part 1 SBS', 'P(A) in the step is not the stem\'s.', t))
    return out + sign_and_closer(q, row, 0, f['post'], 4)


def v_rfact(q, row, spec):
    s1, s2 = sol(q, row, 0), sol(q, row, 1)
    out = []
    if 'represents the different possible orderings of the selected items' not in s1:
        out.append(err('solution-end', 'Part 1 solution', 'the Solution does not end on the keyed idea.', s1[-100:]))
    if 'permutations will always be greater than combinations' not in s2:
        out.append(err('solution-end', 'Part 2 solution', 'the Solution does not end on the keyed word.', s2[-100:]))
    return out


def v_perm1(q, row, spec):
    S = [q.steps[0]] + list(q.steps[0].get('stepByStep') or [])
    out = same_symbols(q, [a.get('text') for u in S for a in u['answers']] + [u.get('questionStatement') or u.get('instruction') for u in S])
    if not re.search(r'Simplify n ?P ?1\.', ask(q, row)):
        out += unread('the permutation', ask(q, row))
    if 'nP1=(n(n-1)!/(n-1)!)=n' not in compact(q, row, 0):
        out.append(err('solution-line', 'Part 1 solution', 'the last line of the simplification is missing or wrong.', compact(q, row, 0)[-160:]))
    return out


def v_route(q, row, spec):
    ok = 'P(A)=1-P(A∁)' in ask(q, row).replace(' ', '').replace('−', '-')
    return [] if ok else [err('stem-data', 'stem', 'the Complement Rule in the stem is wrong.', ask(q, row)[:260])]


def v_lottery(q, row, spec):
    f = lottery_facts(q, row)
    if not f:
        return unread('the rules', ask(q, row)[:200])
    W, o, n = f['W'], f['old'], f['new']
    out = need(q, row, 0, [f['n'], f['r'], W]) + need(q, row, 1, [W, n, W * n])
    out += big_numbers(q, row, 0, [W]) + big_numbers(q, row, 1, [W, W * n]) + big_numbers(q, row, 2, [W, W * n, W * o])
    fell, rose = Fraction(o - n, o) * 100, Fraction(f['c1'] - f['c0'], f['c0']) * 100
    out += need(q, row, 2, [W * n, W * o, W * (o - n), o, f['c0'], f['c1']])
    s3 = sol(q, row, 2).replace(' %', '%')
    if 'about %s%% of the earlier total' % fr(fell) not in s3 and 'is %s%% of the earlier total' % fr(fell) not in s3:
        out.append(err('solution-line', 'Part 3 solution', 'the percentage of the tickets removed is wrong.', fr(fell)))
    if 'rise of %s%%' % fr(rose) not in s3:
        out.append(err('solution-line', 'Part 3 solution', 'the percentage of the price rise is wrong.', fr(rose)))
    shown = s3 + ' ' + ' '.join(c for c, _ in _choices(q, row, q.steps[2])).replace(' %', '%')
    exact = [x for x in (fell, 100 - fell) if x.denominator == 1 and 'about %s%%' % fr(x) in shown]
    if exact:
        out.append(err('about-exact', 'Part 3', 'an exact percentage is called "about".', ', '.join('about %s%%' % fr(x) for x in exact)))
    return out


def v_tapas(q, row, spec):
    f = tapas_facts(q, row)
    if not f:
        return unread('the menu', ask(q, row, 1)[:260])
    out = []
    if not f['U']:
        return [err('stem-data', 'Part 2', 'fewer dishes are allowed than are chosen.', (f['menu'], f['out']))]
    if not f['known'] or f['r2'] != f['r']:
        out.append(err('stem-data', 'Part 2', 'a category ruled out is not on the menu, or the number of dishes changes.', f['out']))
    if not f['diet_ok']:
        out.append(err('stem-data', 'Part 2', 'the categories named are not those the diet rules out (CONCEPT list).', (f['menu'], f['out'])))
    n, k, r, N, U = (f[x] for x in ('n', 'k', 'r', 'N', 'U'))
    out += need(q, row, 0, [n, r, n - r, N] + [x for x, _ in f['menu']]) + need(q, row, 1, [n, k, r, k - r, U])
    out += need(q, row, 2, [n, k, r, N, U, round_half_up(fr(Fraction(U, N)), 4)])
    P_ = Pm(k, k - r)
    out += lines(q, row, 0, ['%s=%d' % ('+'.join(str(x) for x, _ in f['menu']), n), 'n=%d' % n, 'r=%d' % r, '(%d!/%d!(%d-%d)!)=(%d!/%d!%d!)=%d' % (n, r, n, r, n, r, n - r, N)])
    out += lines(q, row, 1, ['n=%d' % k, 'r=%d' % r, '(%d!/%d!(%d-%d)!)=(%d!/%d!%d!)=%d' % (k, r, k, r, k, r, k - r, U)])
    out += lines(q, row, 2, ['(%d!/%d!(%d-%d)!)=(%d!/%d!⋅%d!)=(%d⋅%d!/%d!⋅%d!)=%d' % (k, r, k, r, k, r, k - r, P_, r, r, k - r, U), '(%d/%d)≈' % (U, N)])
    return out + sign_and_closer(q, row, 2, Fraction(U, N), 4)


def v_orchestra(q, row, spec):
    f = orchestra_facts(q, row)
    if not f:
        return unread('the sizes', ask(q, row)[:200])
    lo, hi, n, k, c = f
    tot = sum(c.values())
    out = []
    if hi - lo != 2 or k != lo + 1:
        out.append(err('stem-data', 'stem', 'the Solution\'s three sizes are not the sizes of the stem.', (lo, hi, k)))
    out += need(q, row, 0, [n, lo, k, hi, tot] + list(c.values())) + need(q, row, 1, [tot, c[k], round_half_up(fr(Fraction(c[k], tot)), 4)])
    out += big_numbers(q, row, 0, list(c.values()) + [tot]) + big_numbers(q, row, 1, [c[k], tot])
    return out + sign_and_closer(q, row, 1, Fraction(c[k], tot), 4)


VERSION = {'ch4_types': v_types, 'ch4_not_classical': v_not_classical, 'ch4_type_reason': v_type_reason, 'ch4_lln': v_lln,
           'ch4_three_trials': v_trials, 'ch4_punnett': v_punnett, 'ch4_exclusive': v_exclusive, 'ch4_deck': v_deck, 'ch4_energy': v_energy,
           'ch4_password': v_password, 'ch4_pallet': v_pallet, 'ch4_bayes_table': v_bayes_table, 'ch4_bayes_test': v_bayes_test,
           'ch4_spam': v_spam, 'ch4_perm1': v_perm1, 'ch4_route': v_route, 'ch4_rfact': v_rfact, 'ch4_lottery': v_lottery, 'ch4_tapas': v_tapas, 'ch4_orchestra': v_orchestra}
