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
  ch4_perm1            {}                           4.5.TB35-TB40 (nCn, nC1, nP1, nPn, nPn-1, nCn-1) and their 5
                                                    Step-By-Step screens; a letter value of r is graded in check_version
  ch4_tapas            {}                           4.6.CQ1 (which categories a diet excludes is CONCEPT)
  ch4_route {} 4.6.TB16 CONCEPT                     ch4_combined {} 4.6.TB17 CONCEPT
  ch4_orchestra        {}                           4.6.TB6

Added in the Chapter 4 walk (2026-12-05, Hala "Yes, all"), merged from the grading reviewer's lesson calculators;
these sections sit at the end of the file and register through QFUN / CHOICE / VERSION / COVERS:
  ch4_type_choice      {}                           4.1.CQ5 CONCEPT (classical device vs observed data)
  ch4_sample_space3    {}                           4.1.CQ6
  ch4_freq_table       {}                           4.1.RD2
  ch4_valid            {}                           4.2.CQ2 (a valid probability, 0 <= P <= 1, sum 1)
  ch4_or_overlap       {}                           4.2.CQ4-CQ10 (P(E or F) with an overlap)
  ch4_or_exclusive     {}                           4.2.CQ11, CQ12 (mutually exclusive)
  ch4_held             {}                           4.3.CQ1 (fraction keys graded in check_version)
  ch4_indep {} 4.3.CQ3   ch4_suppliers {} 4.3.CQ4   ch4_ducks {} 4.3.CQ5   ch4_audit {} 4.3.CQ6
  ch4_bayes_pct        {"order": [roles], "wrong"}  4.4.TB5, TB6, TB8, TB9, TB10, DIS2, DIS4; roles pa, pna, pba,
                                                    nba, pbna, spec, pb, nb in the order the stem gives them
  ch4_bayes_groups     {}                           4.4.DIS1, DIS3
  ch4_identify         {"order": [roles]}           4.4.TB1-TB4 (which probability each number is)
  ch4_perm_tf          {}                           4.5.CQ2 CONCEPT (order in permutations and combinations)
  ch4_arrange          {}                           4.5.TB58 (n! / (n1! n2! ...), most arrangements)
  ch4_pairs {} 4.6.RD1   ch4_draft {} 4.6.RD2   ch4_symphony {} 4.6.TB13   ch4_constraint {} 4.6.TB15
  4.5.RD1 and RD2 use the generic "formula" topic (topics/formula.py), with "choices" rules for Part 3.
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
    t = _clean(html_to_text(re.sub(r'<(?:br|/p|/div|/td|/th|/li)\b[^>]*>', r'\g<0> ', h)).replace('{,}', ''))
    t = re.sub(r'([(\[“]) ', r'\1', t)
    return re.sub(r' ([,.;:)\]”%])', r'\1', re.sub(r'(\d) -(?=[a-z])', r'\1-', t))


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
            return ' ' + mml(ET.fromstring(_html.unescape(re.sub(r'&(lt|gt|amp);', r'&amp;\1;', t)))) + ' '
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
    """The cards an event names; the words combine ('a red face card', 'a black king', 'a heart')."""
    w = re.sub(r'^an? ', '', words.strip().lower())
    S, hit = set(DECK), False
    for colour in ('red', 'black'):
        if re.search(r'\b%s\b' % colour, w):
            S, hit = {c for c in S if SUITS[c[1]] == colour}, True
    if re.search(r'\bface cards?\b', w):
        S, hit = {c for c in S if c[0] in ('jack', 'queen', 'king')}, True
    for r in RANKS:
        if re.search(r'\b%ss?\b' % r, w):
            S, hit = {c for c in S if c[0] == r}, True
    for x in SUITS:
        if re.search(r'\b%ss?\b' % x[:-1], w):
            S, hit = {c for c in S if c[1] == x}, True
    left = re.sub(r'\b(?:of|red|black|face|cards?|hearts?|spades?|clubs?|diamonds?|%s)s?\b' % '|'.join(RANKS), '', w).strip()
    return S if hit and not left else set()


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
    # 2026-12-05 rebuild (Hala approved): the Kiwa PI Berlin rate is context only, and the pallet is given outright,
    # "Suppose this pallet of 20 modules contains exactly 2 defective ones"; the rate is then None (not tied to the pallet)
    m2 = re.search(r'this pallet of (\d+) modules contains exactly (\d+) defective', t)
    k = re.search(r'randomly tests (\d+) of the (\d+) modules', t)
    th = re.search(r'is at least (0\.\d+); otherwise,? the pallet is returned', ask(q, row, 1))
    if not ((m or m2) and k and th):
        return None
    head = tuple(int(x) for x in m.groups()) if m else (None,) + tuple(int(x) for x in m2.groups())
    return head + tuple(int(x) for x in k.groups()) + (Fraction(th.group(1)),)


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
    m = re.search(r'choose (\d+) (?:different )?shareable tapas', t)
    menu = [(int(n), c) for n, c in re.findall(r'(\d+) ([a-z][a-z -]*?) dishes', t[t.find('There are'):t.find('Each dish')])]
    p2 = ask(q, row, 1)
    d = re.search(r'choose your (\d+) tapas if (\w+) (.+?) dishes(?:, so that none of the tapas chosen is one of those dishes)?\?', p2)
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
                     ('how many different tickets', 'tickets'), (r'what is the probability that the selection (?:would )?meet', 'w3'),
                     (r'choose your \d+ tapas if', 'w2'), (r'choose your \d+ tapas', 'w1'),
                     ('how many possible ways can the first violin', 'o1'), ('what is the probability that it has', 'o2')):
        if re.search(pat, t):
            return fam
    for pat, fam in FAM_EXTRA:            # topics added in the Chapter 4 walk (2026-12-05), at the end of the file
        if re.search(pat, t):
            return fam
    p = re.sub(r'[\s=]', '', prefix).replace('∣', '|')
    return SBS_PREFIX.get(p) or SBS_EXTRA.get(p)


NEEDED = {'ch4_three_trials': ['p3t'], 'ch4_punnett': ['cross'], 'ch4_deck': ['or'], 'ch4_energy': ['or', 'low'], 'ch4_pallet': ['both'],
          'ch4_bayes_table': ['post'], 'ch4_bayes_test': ['post'], 'ch4_spam': ['post', 'pac', 'pbac', 'pab', 'pacb', 'pb'],
          'ch4_perm1': ['r'], 'ch4_lottery': ['white', 'tickets'], 'ch4_tapas': ['w1', 'w2', 'w3'], 'ch4_orchestra': ['o1', 'o2']}


def quantities(q, row, spec):
    t, out = spec['topic'], {}

    def put(kind, name, fam, v, label):
        out[name] = _q(name, fam, kind, tuple(fr(x) for x in v) if isinstance(v, tuple) else fr(v), label)[1]
    right = lambda *a: put('right', *a)
    wrong = lambda *a: put('wrong', *a)
    if t in QFUN:                         # topics added in the Chapter 4 walk (2026-12-05), at the end of the file
        QFUN[t](q, row, spec, right, wrong)
    elif t == 'ch4_three_trials':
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
            wrong('two', 'low', a + b, 'the two sources of Part 1 only')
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
        m = re.search(r'Simplify n ?[PC] ?(\d+)\.', ask(q, row))   # r = n and r = n - 1: COVERS (4.5 section)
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
    'p3t': [('is a fraction, not a count', 'cnt'), ('found by multiplying two by itself three times', 'six'), ('not by multiplying two by three', 'six'), ('not two times three', 'six'),
            ('not the number of attempts', 'three'), ('not the count alone', 'cnt')],
    'cross': [('number of favorable cells is a count', 'cnt'), ('not the count alone', 'cnt'), ('not as a percent', 'pct'),
              ('not a percent', 'pct'), ('counting the cells the other way', 'oth'),
              ('a recessive trait needs two recessive alleles and a dominant trait needs one dominant', 'oth')],
    'or': [('so they are not counted twice', 'add'), ('it does not add them', 'plus'), ('either event, not just one', 'pe|pf'),
           ('means you add their probabilities', 'prod'), ('instead of using just one', 'one_a|one_b')],
    'low': [('nuclear is also a low-carbon', 'ren'), ('not fossil fuels', 'fos'), ('not the fossil-fuel shares', 'fos'),
            ('are only part of the low-carbon share', 'two')],
    'both': [('two draws are not independent', 'indep'), ('both tested modules pass, not just one', 'single'),
             ('count the modules that pass, not the defective ones', 'def')],
    'post': [(r'is counted among .+, not among', 'cond'), ('condition on different events', 'cond'),
             (r'updates a probability after .+ so it does not return', 'prior'), ('instead of stopping at the numerator', 'num'),
             ('is the denominator of', 'pb_')],
    'white': [('not the order they were drawn in', 'perm'), ('Mega Ball pool is not included yet', 'w_old|w_new'),
              ('white-ball selections only, not the tickets with a Mega Ball', 'w_old|w_new'),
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


def _accepts_all(val, v, da, tol):
    if isinstance(val, tuple) or isinstance(v, tuple):
        return isinstance(val, tuple) and isinstance(v, tuple) and len(val) == len(v) and all(accepts(x, y, da, tol) for x, y in zip(val, v))
    return accepts(val, v, da, tol)


def stored_wrong_findings(q, row, spec):
    Q, out = quantities(q, row, spec), []
    for lab, u, _ in q.parts():
        # every box of an answer counts (4.4.TB1-TB4 have three boxes; only the first was compared before 2026-12-05)
        vals = [tuple(q.value(b, row) for b in boxes(a)) for a in u.get('answers') or [] if u.get('answerType') == 'freeResponse' and (a.get('credit') or 0) < 100]
        vals = [tuple(D(x) for x in v) for v in vals if None not in v]
        dup = sorted({v for v in vals if vals.count(v) > 1})
        dup = [', '.join(map(str, d)) for d in dup]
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
            bx = [q.value(b, row) for b in boxes(a)]
            v = bx[0] if len(bx) == 1 else (None if None in bx else tuple(bx))    # several boxes: every box compared
            fb = fb_of(q, row, a)
            da, tol = settings(u, a)
            hit = [k for k, it in Q.items() if it['family'] == fam and it['kind'] == 'wrong' and v is not None and
                   _accepts_all(it['value'], v, da, tol)]
            if not hit:
                out.append(err('wrong-answer-unexplained', lab, 'stored wrong answer %d matches no known mistake for this screen.' % (i + 1), v))
                continue
            pats = FEEDBACK_T.get(spec['topic'], {}).get(fam) or FEEDBACK.get(fam, [])
            want = next((name for pat, name in pats if re.search(pat, fb, re.I)), None)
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
                             ('classical', r'\bSkittles?\b|red from the bag|bag.s contents are known|choosing red')) if re.search(pat, s)]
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
    (r'can be (?:listed|counted)\.?$', F),        # 'The outcomes, pulled over or not pulled over, can be listed.' (4.1.CQ2, 2026-12-05)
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
    if re.match(r'^The two characteristics are equally common|^Most \w+ have at least one of the two', s):
        ok = lambda w: True                # equal counts, or 'most have one', can be had with and without overlap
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
        if re.match(r'^All (?:the )?possible outcomes are known and equally likely, making it', s):
            return k == 'classical'                  # the 2026-12-05 wording names no device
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
        (r'uses several different low-carbon sources', F), (r'still uses some fossil fuels', F),
        (r'wind and solar together make up more than half', sum(Fraction(P[x]) for x in ('wind', 'solar')) > Fraction(1, 2)),
        (r'nuclear power is not a low-carbon source', F)]), 'low-carbon share %s' % fr(v))


def c_password(q, row, unit, spec, lab):
    t = ask(q, row, 0)
    m = re.search(r'repetition of characters is (allowed|not allowed)\..* (?:versus|compared with) when repetition is (allowed|not allowed)\?', t)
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
        (r'because most individual modules pass', F), (r'because at least one module in the pallet is defective', F),
        (r'first tested module is put back', F), (r'at least one tested module fails is above the threshold', F)]), '%.4f vs %s' % (float(p), fr(th)))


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
        (r'are the same quantity', same), (r'^A test with a high detection rate (?:must )?also ha(?:s|ve) a low false positive rate', F),
        (r'given to too few people', F),
        # 4.4.TB14 (2026-12-05 wording)
        (r'^The healthy group is far larger, so its false positives make up a large share of all positive results', fits),
        (r'describe the same event in a different order', same),
        (r"false positive rate is larger than its detection rate", F),                 # not needed: PPV < sensitivity with fpr < sensitivity
        (r'stays at its overall rate after the test result is known', all(x[3]['post'] == x[0] for x in D_))]),
        'PPV below one half exactly when false positives outnumber true positives')


def c_bayes_what(q, row, unit, spec, lab):
    J = [pr(j) for j in joints()]
    ok = all(p['A|B'] == p['B|A'] * p['A'] / p['B'] for p in J)
    return _judge(_choices(q, row, unit), _rules([
        (r'^It gives P\(A ?. ?B\) when what is known is P\(B ?. ?A\) and the unconditional probabilities', ok),
        (r'^It gives the probability that both events occur together', all(p['A|B'] == p['AB'] for p in J)),
        (r'^It removes the condition', all(p['A|B'] == p['A'] for p in J)), (r'^It gives an exact value', F)]), 'checked on every joint distribution')


def c_cond(q, row, unit, spec, lab):
    J = [pr(j) for j in joints()]
    diff = [p for p in J if p['A|B'] != p['B|A']]
    rarer = all((p['A|B'] > p['B|A']) == (p['B'] < p['A']) for p in diff)   # the larger one conditions on the rarer event
    out = _judge(_choices(q, row, unit), _rules([
        (r'^They condition on different events: one assumes B occurred, the other assumes A occurred', T),      # CONCEPT (definition)
        (r'^They are equal, since both describe the probability that A and B occur together', not diff),
        (r'^They are equal (?:whenever|when) A and B are independent', all(p['A|B'] == p['B|A'] for p in J if p['AB'] == p['A'] * p['B'])),
        (r'^The larger of the two is (?:always )?the one that conditions on the rarer event', rarer),
        (r'^The larger of the two is (?:always )?the one that conditions on the more common event',
         all((p['A|B'] > p['B|A']) == (p['B'] > p['A']) for p in diff))]), 'checked on %d joint distributions' % len(J))
    fb = ' '.join(txt(q, a.get('explainError') or '', row) for a in unit['answers'])
    if rarer and 'which one is larger depends on the probabilities involved, not on a fixed rule' in fb:
        out.append(('ERROR', 'feedback-false', 'the feedback says no fixed rule decides which is larger, but P(A | B) / P(B | A) = '
                    'P(A) / P(B), so the one that conditions on the rarer event is always the larger.'))
    return out


def c_rfact(q, row, unit, spec, lab):
    if part_no(q, unit) == 0:
        return _judge(_choices(q, row, unit), _rules([(r'orderings? of the items selected', T), (r'^The number of (?:the )?items selected', F),
                      (r'^The total number of items available', F)]), 'CONCEPT: r! counts the orderings of the selected items')
    a2 = ask(q, row, 1)
    if 'more than one item' not in a2 or not ('permutations than combinations' in a2 or 'permutations will always be' in a2):
        return [('ERROR', 'cannot-read-data', 'the sentence to complete was not understood.')]
    cases = [(Pm(n, r), C(n, r)) for n in range(2, 9) for r in range(2, n + 1)]
    return _judge(_choices(q, row, unit), _rules([(r'^(?:more|greater than)$', all(a > b for a, b in cases)),
                  (r'^(?:fewer|less|less than)$', all(a < b for a, b in cases)),
                  (r'^(?:the same number of|equal to)$', all(a == b for a, b in cases))]), '%d cases of n and r' % len(cases))


def c_lottery(q, row, unit, spec, lab):
    f = lottery_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the rules could not be read from the stem.')]
    fell = Fraction(f['old'] - f['new'], f['old'])

    def drop(m):
        return Fraction(int(m.group(1)), 100) == fell
    return _judge(_choices(q, row, unit), _rules([
        (r'^The number of possible tickets fell by (?:about )?(\d+) ?%, so each ticket.s chance at the jackpot rose slightly', lambda m: drop(m) and f['new'] < f['old']),
        (r'^The number of possible tickets fell by (?:about )?(\d+) ?%, so each ticket.s chance at the jackpot rose sharply',
         lambda m: drop(m) and fell >= Fraction(1, 2)),
        (r'^The number of possible tickets fell by (?:about )?(\d+) ?%, because', drop),
        (r'^The number of possible tickets did not change', fell == 0), (r'^The number of possible tickets rose', fell < 0)]), 'fell by %s%%' % fr(fell * 100))


def perm_of(q, row):
    """Simplify nPr / nCr with r = 1, n or n - 1 (4.5.TB35-TB40): the kind, r, and the values for each n."""
    m = re.search(r'Simplify n ?([PC]) ?(n ?- ?1|n|1)\.', ask(q, row))
    if not m:
        return None
    K, rs = m.group(1), m.group(2).replace(' ', '')
    rf = {'1': lambda n: 1, 'n': lambda n: n, 'n-1': lambda n: n - 1}[rs]
    sub = '(n-%s)!' % ('(n-1)' if rs == 'n-1' else rs)
    return {'K': K, 'rs': rs, 'rf': rf, 'word': 'permutation' if K == 'P' else 'combination',
            'val': lambda n: Pm(n, rf(n)) if K == 'P' else C(n, rf(n)),
            'den': lambda n: math.factorial(n - rf(n)) * (math.factorial(rf(n)) if K == 'C' else 1),
            'dtxt': sub if K == 'P' else ('(n-1)!' if rs == 'n-1' else rs + '!') + sub}


def _same_value(target, N):
    """True when an expression in n equals target(n) for every n of N (None when it cannot be read)."""
    def t(s):
        try:
            return all(evaluate(s, {'n': n}) == target(n) for n in N)
        except Bad as b:
            return None if (' at ' in str(b) or 'left over' in str(b)) else False
    return t


def c_perm1(q, row, unit, spec, lab):
    N = range(3, 8)
    f = perm_of(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the permutation or combination to simplify was not read.', ask(q, row)[:120])]
    t = txt(q, unit.get('questionStatement') or unit.get('instruction'), row)
    ch = [(latex(q, a.get('text')), (a.get('credit') or 0) >= 100) for a in unit['answers']]
    if 'Which formula do you begin with' in t:
        envs = [{'n': n, 'r': r} for n in N for r in range(1, n)]
        truth = lambda s: lx(s).startswith('{}_{n}%s_{r}=' % f['K']) and holds(s, envs)   # a formula of this kind, and true
    elif 'Which product does the numerator' in t:
        truth = lambda s: lx(s).startswith('n!=') and holds(s, [{'n': n} for n in N])
    elif 'Which expression is the numerator' in t:
        truth = _same_value(math.factorial, N)
    elif 'denominator' in t:
        truth = _same_value(f['den'], N)
    elif 'Simplify' in t or 'in simplest form' in t:
        truth = _same_value(f['val'], N)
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
        (r'replaced by (?:a single|one) general formula', F), (r'^Only the arithmetic gets heavier', F), (r'^Order stops mattering', F)]),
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
        # the one-mistake form (TCR C10, 2026-12-05): "Remember that X probability needs/comes from ..., not <what the
        # scenario shows>" names the one scenario this choice labels X; the scenario is read from the 'not' phrase
        g = re.search(r'Remember that ' + W + r' probability .*?, not (a personal belief|collected data|observed data|'
                      r'equally likely outcomes|a known sample space)', f)
        if g:
            shown = {'a personal belief': 'subjective', 'collected data': 'experimental', 'observed data': 'experimental',
                     'equally likely outcomes': 'classical', 'a known sample space': 'classical'}[g.group(2)]
            if lab.get(shown) != g.group(1) or shown == g.group(1):
                out.append(err('feedback-mismatch', 'Part 1', 'the feedback describes another choice.', f[-200:]))
            continue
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
    if 'Law of Large Numbers' not in s or not re.search(r'as the number of trials increases|the greater the number of trials', s):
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
        if re.match(r'^(There are no conditions|The two characteristics|These events|Most options have at least one of the two)', c):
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
        # the phrases each choice's feedback may use (the one-mistake forms of the 2026-12-05 batch added)
        ps = (('depends on the outcomes available', 'no such condition exists', 'depends on the available outcomes') if c.startswith('There are no conditions') else
              ('cannot also be never', 'never occur together') if c.startswith('These events') else
              ('how common each one is', 'how common each is') if c.startswith('The two char') else
              ('never occurring together', 'when no option has both characteristics') if c.startswith('There are no') else
              ('always occurring together', 'when every option with one characteristic has the other') if c.startswith('All') else
              ('not just one of them',) if c.startswith('Most') else ('at least one option has both', 'not even one option with both'))
        if not any(p in f for p in ps):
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
    s0 = compact(q, row, 0)
    for k, n_ in zip(('P(E)', 'P(F)', 'P(EandF)'), F3):
        if '%s=(%d/52)' % (k, n_) not in s0 and '%s,is%d/52' % (k, n_) not in s0:      # the 2026-12-05 wording: "P(E), is 4/52"
            out.append(err('solution-line', 'Part 1 solution', 'a line of the calculation is missing or wrong.', '%s = %d/52' % (k, n_)))
    out += lines(q, row, 0, ['(%d/52)+(%d/52)-(%d/52)' % tuple(F3)])
    dp = 4 if 'four decimal places' in t else 2
    return out + need(q, row, 0, [52, len(e), len(g), len(b), round_half_up(fr(p), dp)]) + sign_and_closer(q, row, 0, p, dp)


def v_energy(q, row, spec):
    P, two = energy_facts(q, row, spec)
    out = []
    # Real data (Ember 2024) rounded to the table's places: the shares may miss 1 by at most half a unit in the last
    # place per share (4.2.RD1, 2026-12-05 rebuild, Hala approved; the question notes the rounding and accepts both routes)
    dp = max([-v.as_tuple().exponent for v in P.values()] or [0])
    slack = Decimal(len(P)) * Decimal(5).scaleb(-dp - 1) if q.d.get('realData') else Decimal(0)
    if abs(sum(P.values()) - 1) > slack or set(P) != set(RENEW + FOSSIL + ('nuclear',)):
        out.append(err('table', 'table', 'the shares do not add to 1, or a source is missing.', sum(P.values())))
    if not two or len(out) and set(P) != set(RENEW + FOSSIL + ('nuclear',)):
        return out + unread('the two sources')
    a, b = P[two[0]], P[two[1]]
    low, fos = sum(P[x] for x in RENEW) + P['nuclear'], sum(P[x] for x in FOSSIL)
    country = re.search(r"chosen unit of (.+?)'s? 2024", ask(q, row, 0).replace('’', "'"))
    title = plain(fill(q, cell(q, row, spec, 'table'), row))
    if not country or 'source: %s, 2024' % country.group(1) not in title:
        out.append(err('table', 'table', 'the table is titled with another country.', title[:80]))
    out += need(q, row, 0, [a, b, a + b]) + need(q, row, 1, [P['nuclear'], P['hydro'], P['wind'], P['solar'], P['bioenergy & other renewables'], low, fos])
    bio = 'bioenergy & other renewables'
    f4 = lambda x: '%.4f' % round_half_up(x, 4)          # the answers are shown to four places (2026-12-05 batch)
    s0 = compact(q, row, 0)
    for k, v in ((two[0], a), (two[1], b)):
        if 'P(%s)=%s' % (k, v) not in s0 and 'P(%s),is%s' % (k, v) not in s0:
            out.append(err('solution-line', 'Part 1 solution', 'a line of the calculation is missing or wrong.', 'P(%s) = %s' % (k, v)))
    out += lines(q, row, 0, ['%s+%s=%s' % (a, b, f4(a + b))])
    # the Complement Rule route gives 1 - fossil, which differs from the added shares when the rounded shares do not
    # add to 1; both are accepted (the second at credit 100), and the Solution's closing names the other value
    comp = 1 - fos
    out += lines(q, row, 1, ['+'.join(str(P[x]) for x in ('nuclear', 'hydro', 'wind', 'solar', bio)) + '=%s' % f4(low),
                             '1-%s=%s' % (f4(fos), f4(comp))])
    if f4(comp) != f4(low):
        if not q.d.get('realData'):
            out.append(err('table', 'table', 'the two routes differ but the table is not rounded real data.', (f4(low), f4(comp))))
        alt = [a for a in q.steps[1]['answers'] if not a.get('isCorrect') and a.get('credit') == 100]
        if not alt or not any(D(txt(q, '@Variable.%s[%s]' % m.groups(), row)) == D(f4(comp))
                              for a in alt for m in [re.search(r'\\variable\[(\w+)\]\[([A-Z]+)\]', a.get('value') or '')] if m):
            out.append(err('grading', 'Part 2', 'the Complement Rule answer is not accepted at credit 100.', f4(comp)))
        if 'or%susingtheComplementRule' % f4(comp) not in compact(q, row, 1):
            out.append(err('solution-line', 'Part 2 solution', 'the closing does not give the Complement Rule value.', f4(comp)))
    s3, side = sol(q, row, 2), 'more' if low > Decimal('0.5') else 'less'
    r3 = re.sub(r'\s', '', _clean(render_safe(q, q.steps[2]['solution'], row)))
    if not any('%s%s0.50' % (x, '>' if side == 'more' else '<') in r3 for x in (low, f4(low))):
        out.append(err('solution-line', 'Part 3 solution', 'the comparison with 0.50 is wrong.', low))
    h = str(cell(q, row, spec, 'fig'))
    if not any('The probability %s is marked on the scale, in the %s than half low-carbon region' % (x, side) in plain(h) for x in (low, f4(low))):
        out.append(err('figure', 'probability scale', 'the description is not this version\'s.', plain(h)[-120:]))
    tx = stexts(svgs(h)[0]) + _fo_texts(svgs(h)[0])   # MathML labels in foreignObjects (f06fc2a9)
    x0, x1 = (next(x for x, _, t in tx if t == k) for k in ('0', '1'))
    mark = [x for x, _, t in tx if t.replace(' ', '') in ('P(lowcarbon)=%s' % low, 'P(lowcarbon)=%s' % f4(low))]
    poly = re.search(r'<polygon points="([^"]*)"', h)
    tip = float(poly.group(1).split()[-1].split(',')[0]) if poly else -1
    want = x0 + (x1 - x0) * float(low)
    if not mark or abs(tip - want) > 1:
        out.append(err('figure', 'probability scale', 'the marker or its label is not at the probability.', '%s, not %s' % (tip, want)))
    if 'than half low-carbon region' in s3 and 'in the %s than half low-carbon region' % side not in s3:
        out.append(err('solution-line', 'Part 3 solution', 'the wrong side of one half is named.'))
    return out


def _fo_texts(svg):
    """[(x_centre, y, text)] of MathML labels in foreignObjects (figure numbers are Math since 2026-12-03)."""
    out = []
    for a, b in re.findall(r'<foreignObject\b([^>]*)>(.*?)</foreignObject>', svg, re.S):
        x = float(re.search(r'\bx="([-\d.]+)"', a).group(1))
        w = float(re.search(r'\bwidth="([-\d.]+)"', a).group(1))
        y = float(re.search(r'\by="([-\d.]+)"', a).group(1))
        toks = re.findall(r'<m(?:i|o|n|text)\b[^>]*>(.*?)</m(?:i|o|n|text)>', b, re.S)
        t = ''.join((' = ' if k.strip() == '=' else k) for k in toks)
        out.append((x + w / 2, y, _html.unescape(t)))
    return out


def v_password(q, row, spec):
    out, t, s = [], ask(q, row), sol(q, row)
    up = re.search(r'repetition of characters is (allowed|not allowed)', t).group(1) == 'allowed'
    ends = ['Therefore, %s repetition %s the number of possible passwords.' % w for w in
            ((('allowing', 'increases'),) if up else (('disallowing', 'decreases'), ('not allowing', 'decreases')))]
    if not any(s.endswith(e) for e in ends):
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
    if n2 != n or (rate is not None and rate * n != 100 * d) or k != 2:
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
    if not re.search(r'represents the different possible orderings of the selected items|removes all the different orderings of the selected items', s1):
        out.append(err('solution-end', 'Part 1 solution', 'the Solution does not end on the keyed idea.', s1[-100:]))
    if not re.search(r'permutations will always be greater than combinations|number of permutations is greater than the number of combinations', s2):
        out.append(err('solution-end', 'Part 2 solution', 'the Solution does not end on the keyed word.', s2[-100:]))
    return out


def v_perm1(q, row, spec):
    S = [q.steps[0]] + list(q.steps[0].get('stepByStep') or [])
    out = same_symbols(q, [a.get('text') for u in S for a in u['answers']] + [u.get('questionStatement') or u.get('instruction') for u in S])
    f = perm_of(q, row)
    if not f:
        return out + unread('the permutation or combination', ask(q, row))
    K, rs, N = f['K'], f['rs'], range(3, 8)
    st = [re.sub(r'\s', '', txt(q, u.get('questionStatement') or u.get('instruction'), row)) for u in S[1:]]
    if len(st) != 5:
        return out + [err('steps', 'Step-By-Step', 'the Step-By-Step does not have its five screens.')]
    if 'indicatesa%s' % f['word'] not in st[0]:
        out.append(err('stem-data', 'Part 1 SBS 1', 'the letter is said to name the wrong kind of count.', st[0][:120]))
    if 'Substituter=%sintothe%sformula' % (rs, f['word']) not in st[2]:
        out.append(err('stem-data', 'Part 1 SBS 3', 'the value substituted for r is not the subscript.', st[2][:120]))
    if 'Replacingrgives' in st[3] and 'denominator.%sSimplify' % f['dtxt'] not in st[3]:
        out.append(err('stem-data', 'Part 1 SBS 4', 'the denominator shown is not the formula with r replaced.', st[3][:120]))
    # SBS 2 (the value of r): a letter key (n, n - 1) is graded here, see COVERS
    for a in S[2].get('answers') or []:
        v = [re.sub(r'\s', '', str(b.get('value') if isinstance(b, dict) else b)) for b in (a.get('textBoxes') or [a.get('value')])]
        if ((a.get('credit') or 0) >= 100) != (v == [rs]):
            out.append(err('key-false' if (a.get('credit') or 0) >= 100 else 'wrong-is-right', 'Part 1 SBS 2',
                           'the answer %s for r is graded %s.' % (v, 'right' if (a.get('credit') or 0) >= 100 else 'wrong')))
    c = compact(q, row, 0)
    if 'n%s%s=(n!/%s)' % (K, rs, f['dtxt']) not in c:
        out.append(err('solution-line', 'Part 1 solution', 'the substitution line is missing or wrong.', c[-200:]))
    end = c[:c.find('Therefore')] if 'Therefore' in c else c
    m = re.fullmatch(r'n%s%s=\((.+)/(.+)\)=(.+)' % (K, re.escape(rs)), end[end.rfind('n%s%s=(' % (K, rs)):])
    ok = False
    if m:
        try:
            ok = all(evaluate(m.group(1), {'n': n}) / evaluate(m.group(2), {'n': n}) == f['val'](n) == evaluate(m.group(3), {'n': n}) for n in N)
        except (Bad, ZeroDivisionError):
            ok = False
    if not ok:
        out.append(err('solution-line', 'Part 1 solution', 'the last line of the simplification is missing or wrong.', end[-160:]))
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
    out += big_numbers(q, row, 0, [W, Pm(f['n'], f['r'])]) +big_numbers(q, row, 1, [W, W * n]) + big_numbers(q, row, 2, [W, W * n, W * o])
    fell, rose = Fraction(o - n, o) * 100, Fraction(f['c1'] - f['c0'], f['c0']) * 100
    out += need(q, row, 2, [W * n, W * o, W * (o - n), o, f['c0'], f['c1']])
    s3 = sol(q, row, 2).replace(' %', '%')
    if ('about %s%% of the earlier total' % fr(fell) not in s3 and 'is %s%% of the earlier total' % fr(fell) not in s3
            and '=%s%%' % fr(fell) not in compact(q, row, 2)):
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
    out += need(q, row, 2, [N, U, round_half_up(fr(Fraction(U, N)), 4)])   # Part 3 takes n(S), n(E) from Parts 1-2 (2026-12-05 batch)
    out += lines(q, row, 0, ['%s=%d' % ('+'.join(str(x) for x, _ in f['menu']), n), 'n=%d' % n, 'r=%d' % r, '(%d!/%d!(%d-%d)!)=(%d!/%d!%d!)=%d' % (n, r, n, r, n, r, n - r, N)])
    out += lines(q, row, 1, ['n=%d' % k, 'r=%d' % r, '(%d!/%d!(%d-%d)!)=(%d!/%d!%d!)=%d' % (k, r, k, r, k, r, k - r, U)])
    out += lines(q, row, 2, ['n(S)=%d' % N, 'n(E)=%d' % U, '(%d/%d)≈' % (U, N)])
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


# =================================================================================================
# Added in the Chapter 4 multireview walk (Hala 2026-12-05 'Yes, all', TOOL-1): the lesson calculators the
# grading reviewers wrote (4.2 Addition Rule, 4.6 combined counting) merged here, and new topics for every
# screen the 2026-11-24 module did not check. Each added topic registers in QFUN (free-response quantities),
# CHOICE (multiple choice), VERSION (per-version checks), FAM_EXTRA / SBS_EXTRA (what a screen asks for) and
# FEEDBACK_T (topic-specific feedback -> mistake). Same rule as above: everything from what the student sees.
# =================================================================================================

QFUN, FEEDBACK_T, FAM_EXTRA, SBS_EXTRA = {}, {}, [], {}
HALF = Decimal('0.5')
NUM = r'(\d*\.?\d+)'


def _qfun(*names):
    def reg(f):
        for n in names:
            QFUN[n] = f
        return f
    return reg


# --- 4.2 Addition Rule (grading reviewer's ch4_or_overlap, ch4_or_exclusive, ch4_valid) -----------------

def overlap_facts(q, row):
    t = ask(q, row, 0)
    m = re.search(r'the probability of (.+?) is ' + NUM + r', the probability of (.+?) is ' + NUM +
                  r', and the probability of (?:having )?both is ' + NUM, t)
    return (D(m.group(2)), D(m.group(4)), D(m.group(5))) if m else None


def exclusive_facts(q, row):
    t = ask(q, row, 0)
    cats = re.search(r'\(([^()]+?), or ([^()]+?)\)\. The table below', t)
    m = re.search(r'(?:in the|about) (.+?) or (.+?)(?: category)?\?', txt(q, q.steps[0].get('questionStatement'), row))
    if not cats or not m:
        return None
    names = [c.strip() for c in cats.group(1).split(',')] + [cats.group(2).strip()]
    P = {}
    for n in names:
        v = re.search(re.escape(n) + r'\s*\|?\s*' + NUM, t)
        if v:
            P[n.lower()] = D(v.group(1))
    a, b = m.group(1).lower(), m.group(2).lower()
    if len(P) != len(names) or a not in P or b not in P:
        return None
    n = None
    if len(q.steps) > 2:
        k = re.search(r'(?:sees|receives) ([\d,]+) ', txt(q, q.steps[2].get('questionStatement'), row))
        n = D(k.group(1).replace(',', '')) if k else None
    return P, P[a], P[b], n


@_qfun('ch4_or_overlap')
def q_or_overlap(q, row, spec, right, wrong):
    f = overlap_facts(q, row)
    if f:
        a, b, c = f
        right('or', 'orx', a + b - c, 'P(E) + P(F) - P(E and F)')
        wrong('add', 'orx', a + b, 'P(E) + P(F), the overlap not subtracted')
        wrong('plus', 'orx', a + b + c, 'the overlap added')
        wrong('pe', 'orx', a, 'P(E) only')
        wrong('pf', 'orx', b, 'P(F) only')
        wrong('and', 'orx', c, 'P(E and F)')


@_qfun('ch4_or_exclusive')
def q_or_exclusive(q, row, spec, right, wrong):
    f = exclusive_facts(q, row)
    if f:
        P, a, b, n = f
        right('or', 'orx', a + b, 'P(E) + P(F), mutually exclusive')
        wrong('prod', 'orx', a * b, 'P(E) * P(F)')
        wrong('pe', 'orx', a, 'P(E) only')
        wrong('pf', 'orx', b, 'P(F) only')
        wrong('rest', 'orx', 1 - a - b, 'the other categories')
        if n is not None:
            right('cnt', 'cnt', n * (a + b), 'n * P(E or F)')
            wrong('ce', 'cnt', n * a, 'n * P(E)')
            wrong('cf', 'cnt', n * b, 'n * P(F)')
            wrong('crest', 'cnt', n * (1 - a - b), 'n * the other categories')
            wrong('tot', 'cnt', n, 'n, not multiplied')


FEEDBACK_T['ch4_or_overlap'] = {'orx': [('not counted twice', 'add'), ('double-counts', 'plus'), ('subtracted from the sum, not added', 'plus'),
                                        ('combine both probabilities', 'pe|pf')]}
FEEDBACK_T['ch4_or_exclusive'] = {'orx': [('you add their probabilities', 'prod'), ('instead of using just one', 'pe|pf'),
                                          ('not the other categories', 'rest'), ('not of the other categories', 'rest')],
                                  'cnt': [('not one category alone', 'ce|cf'), ('not referred', 'crest'), ('multiply', 'tot')]}


def _p_or(q, row, spec):
    if spec['topic'] == 'ch4_or_overlap':
        f = overlap_facts(q, row)
        return (f[0] + f[1] - f[2], f) if f else (None, None)
    f = exclusive_facts(q, row)
    return (f[1] + f[2], f) if f else (None, None)


def c_valid(q, row, unit, spec, lab):
    m = re.search(r'the probability of .+? is [█\s]*(−|-)?[█\s]*' + NUM + r'\.', ask(q, row, 0))   # empty sign slot reads as a hole mark
    if not m:
        return [('ERROR', 'cannot-read-data', 'the stated value was not read.')]
    v = D(m.group(2)) * (-1 if m.group(1) else 1)
    ok = Decimal(0) <= v <= 1
    return _judge(_choices(q, row, unit), _rules([
        (r'^Yes, but only because', F), (r'^Yes, but a probability of 0 means the event is certain', F),
        (r'^Yes\. A probability can be any value between 0 and 1, inclusive', ok and 0 < v < 1),
        (r'^Yes\. A probability of 0 is allowed; it means the event cannot occur', v == 0),
        (r'^Yes\.', F),
        (r'^No\. A probability must be between 0 and 1, and a value greater than 1 is not possible', v > 1),
        (r'^No\. A probability must be between 0 and 1, and a probability can never be negative', v < 0),
        (r'^No\.', F)]), 'value %s' % v)


def c_or(q, row, unit, spec, lab):
    P, f = _p_or(q, row, spec)
    if P is None:
        return [('ERROR', 'cannot-read-data', 'the stem or table was not read.')]
    a, b = (f[1], f[2]) if spec['topic'] == 'ch4_or_exclusive' else (f[0], f[1])
    both_more = a > HALF and b > HALF
    return _judge(_choices(q, row, unit), _rules([
        (r'because both .+ are more likely than not', both_more),
        (r'cannot both happen', (f[2] == 0) if spec['topic'] == 'ch4_or_overlap' else F),
        (r'can also be in the', F),
        (r'^Yes, because .*\bmore likely than not', P > HALF),
        (r'^No, because .*\bless likely than not', P < HALF),
        (r'^Yes, because .*\bless likely', F), (r'^No, because .*\bmore likely', F)]), 'P(E or F) = %s' % P)


def v_or(q, row, spec):
    P, f = _p_or(q, row, spec)
    if P is None:
        return unread('the stem or table')
    out = []
    if P == HALF:
        out.append(err('threshold-tie', 'Part 2', 'P(E or F) is exactly 0.50: neither more nor less likely than not.', P))
    if spec['topic'] == 'ch4_or_overlap' and f[2] > min(f[0], f[1]):
        out.append(err('stem-data', 'stem', 'P(E and F) is larger than P(E) or P(F).', f))
    if spec['topic'] == 'ch4_or_exclusive' and sum(f[0].values()) != 1:
        out.append(err('table', 'table', 'the category probabilities do not add to 1.', sum(f[0].values())))
    return out


# --- 4.6 combined counting (grading reviewer's ch4_pairs, ch4_draft, ch4_symphony, ch4_constraint) ---------

def pairs_facts(q, row):
    a, b = re.search(r'A patient takes (\d+) prescription drugs', ask(q, row, 0)), re.search(r'A second patient takes (\d+) prescription drugs', ask(q, row, 1))
    c = re.search(r'list of (\d+) drugs now includes (\d+) drug', ask(q, row, 2))
    return (int(a.group(1)), int(b.group(1)), int(c.group(1)), int(c.group(2))) if a and b and c else None


def draft_facts(q, row):
    t = ask(q, row, 0)
    n = re.search(r'uses (\d+) ping-pong balls', t)
    r = re.search(r'(\d+) balls are drawn', t)
    A = re.search(r'Before the lottery, (\d+) of the possible', t)
    c = re.search(r'were each assigned (\d+) of the (\d+) combinations', t)
    k = 3 if 'the three teams with the worst' in t else None
    old = re.search(r'given a (\d+(?:\.\d)?)% chance', ask(q, row, 2))
    if not (n and r and A and c and k and old):
        return None
    return {'n': int(n.group(1)), 'r': int(r.group(1)), 'A': int(A.group(1)), 'c': int(c.group(1)), 'k': k,
            'old': Fraction(old.group(1)) / 100}


def sym_facts(q, row):
    t = ask(q, row, 0)
    m = re.search(r'has (\d+) Mozart, (\d+) Haydn, and (\d+) Schubert symphonies', t)
    k = re.search(r'schedule of the (\d+) symphonies', t)
    if not (m and k) or int(k.group(1)) % 3:
        return None
    M, H, S = map(int, m.groups())
    k = int(k.group(1))
    r = k // 3
    return {'M': M, 'H': H, 'S': S, 'k': k, 'r': r, 'N': M + H + S, 'ne': C(M, r) * C(H, r) * C(S, r)}


@_qfun('ch4_pairs')
def q_pairs(q, row, spec, right, wrong):
    f = pairs_facts(q, row)
    if f:
        for fam, n in (('p1', f[0]), ('p2', f[1])):
            right(fam, fam, C(n, 2), 'nC2')
            wrong(fam + '_perm', fam, Pm(n, 2), 'the order counted (nP2)')
            wrong(fam + '_self', fam, C(n + 1, 2), 'a drug paired with itself (nC2 + n)')
            wrong(fam + '_sq', fam, n * n, 'order counted and a drug paired with itself (n^2)')
            wrong(fam + '_one', fam, n, 'each drug on its own')


@_qfun('ch4_draft')
def q_draft(q, row, spec, right, wrong):
    f = draft_facts(q, row)
    if f:
        n, r, A, c, k = f['n'], f['r'], f['A'], f['c'], f['k']
        right('d1', 'd1', C(n, r), 'nCr of the balls')
        wrong('d1_perm', 'd1', Pm(n, r), 'the order counted (nPr)')
        wrong('d1_rep', 'd1', n ** r, 'a ball drawn again (n^r)')
        wrong('d1_assigned', 'd1', A, 'the assigned combinations only')
        right('d2', 'd2', Fraction(k * c, A), 'k c / assigned')
        wrong('d2_one', 'd2', Fraction(c, A), 'one team only')
        wrong('d2_all', 'd2', Fraction(k * c, C(n, r)), 'the discarded combination counted in n(S)')
        wrong('d2_teams', 'd2', Fraction(k, n), 'three teams out of fourteen, equally likely')


@_qfun('ch4_symphony')
def q_symphony(q, row, spec, right, wrong):
    f = sym_facts(q, row)
    if f:
        ne, k, r, N = f['ne'], f['k'], f['r'], f['N']
        right('s1', 's1', ne * math.factorial(k), 'C(M,r)C(H,r)C(S,r) k!')
        wrong('s1_noorder', 's1', ne, 'the order left out')
        wrong('s1_within', 's1', ne * math.factorial(r) ** 3, 'ordered only within each composer')
        wrong('s1_any', 's1', Pm(N, k), 'any k symphonies in order (no equal split)')
        right('s2', 's2', Fraction(ne, C(N, k)), 'n(E) / n(S), both unordered')
        right('s2_ord', 's2', Fraction(ne * math.factorial(k), Pm(N, k)), 'n(E) / n(S), both ordered')
        wrong('s2_single', 's2', Fraction(k, N), 'single symphonies, k / N')
        wrong('s2_two', 's2', Fraction(C(f['M'], r) * C(f['H'], r), C(N, 2 * r)), 'one composer left out')
        wrong('s2_mixed', 's2', Fraction(ne, Pm(N, k)), 'n(E) unordered over n(S) ordered (nPr)')
        wrong('s2_comp', 's2', 1 - Fraction(ne, C(N, k)), 'the complement (no equal split)')
        wrong('s2_fact', 's2', Fraction(ne * math.factorial(k), C(N, k)), 'the k! of Part 1 kept in n(E)')


FEEDBACK.update({
    'p1': [('not by the order they are checked', 'p1_perm'), ('not paired with itself', 'p1_self'), ('instead of each drug on its own', 'p1_one')],
    'p2': [('checked in either order', 'p2_perm'), ('not paired with itself', 'p2_self'), ('no drug is counted against itself', 'p2_sq'), ('ordered draw that can repeat a drug', 'p2_sq')],
    'd1': [('rearranging the same four balls', 'd1_perm'), ('cannot come up a second time', 'd1_rep'), ('including the unassigned one', 'd1_assigned'), ('including any unassigned', 'd1_assigned')],
    'd2': [('three teams together', 'd2_one'), ('unassigned combination is discarded', 'd2_all'), ('do not have equal chances', 'd2_teams')],
    's1': [('still have to be arranged', 's1_noorder'), ('not only within each composer', 's1_within'), ('instead of any symphonies at all', 's1_any')],
    's2': [('not single symphonies', 's2_single'), ('no factorial belongs in the count', 's2_fact|s2_mixed'), ('all three composers have to be represented', 's2_two'),
           ('count the same kind of outcome', 's2_mixed'), ('not the selections without one', 's2_comp')],
})
FAM_EXTRA += [('a second patient takes', 'p2'), (r'a patient takes \d+ prescription', 'p1'),
              ('four-ball combinations can be drawn', 'd1'), ('probability that the first pick goes', 'd2'),
              ('how many different schedules', 's1'), ('selection holds an equal number', 's2')]


def c_pairs(q, row, unit, spec, lab):
    f = pairs_facts(q, row)
    if not f or f[3] != 1:
        return [('ERROR', 'cannot-read-data', 'the drug list was not understood.', ask(q, row, 2)[:200])]
    n = f[2]
    p = Fraction(n - 1, C(n, 2))                       # pairs holding the new drug over all pairs
    return _judge(_choices(q, row, unit), _rules([
        (r'^Only (?:about )?(\d+)% of the pairs contain the new drug, since it is 1 of the', F),   # 1 drug of n is not the pairs' share
        (r'^Only (?:about )?(\d+)% of the pairs contain the new drug, so one random check would probably miss it',
         lambda m: abs(p * 100 - int(m.group(1))) < 1 and p < Fraction(1, 2)),
        (r'^Every pair drawn at random contains the new drug', p == 1),
        (r'^The new drug is in exactly one pair', n - 1 == 1),
        (r'as likely to find the new drug as not', p == Fraction(1, 2))]), 'P(new drug in the pair) = %s' % fr(p))


def c_draft(q, row, unit, spec, lab):
    f = draft_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the lottery facts were not understood.', ask(q, row, 2)[:200])]
    one = Fraction(f['c'], f['A'])
    p = f['k'] * one
    pct = lambda m: Fraction(m) / 100
    return _judge(_choices(q, row, unit), _rules([
        (r'^No\. The three worst teams hold (\d+\.\d)% of the chance, so the first pick falls elsewhere more often',
         lambda m: pct(m.group(1)) == p and p < Fraction(1, 2)),
        (r'^Yes\. Each of the three teams holds (\d+\.\d)%.*nearly certain', lambda m: pct(m.group(1)) == one and p >= Fraction(9, 10)),
        (r'^No\. The three teams together hold only (\d+\.\d)% of the chance', lambda m: pct(m.group(1)) == p),
        (r"^Yes\. Flattening raised the worst team's chance from (\d+\.\d)% to (\d+\.\d)%",
         lambda m: pct(m.group(1)) == f['old'] and pct(m.group(2)) == one and one > f['old'])]),
        'P(one of the three) = %s, one team %s, before 2019 %s' % (fr(p), fr(one), fr(f['old'])))


def c_constraint(q, row, unit, spec, lab):
    # tested on every committee of size 2d from d disciplines of 2 to 5 members: the constraint never changes
    # n(S) = C(N, 2d) and leaves n(E) = prod C(m_i, 2) at most n(S), strictly smaller in some (so 'neither' is false)
    same_S, smaller_E, p_changes = True, True, False
    for d in (2, 3):
        for sizes in itertools.product(range(2, 6), repeat=d):
            N, k = sum(sizes), 2 * d
            nS = C(N, k)
            nE = math.prod(C(m, 2) for m in sizes)
            smaller_E &= nE <= nS
            p_changes |= nE < nS
    return _judge(_choices(q, row, unit), _rules([
        (r'^It narrows the favorable count only, since n\(S\) still counts every selection', same_S and smaller_E),
        (r'^It narrows both counts equally', not same_S),
        (r'^It narrows the total count only', not same_S),
        (r'^It changes neither count', not p_changes)]), 'CONCEPT: committees of 2d from d disciplines, tested')


CHOICE.update({'ch4_valid': c_valid, 'ch4_or_overlap': c_or, 'ch4_or_exclusive': c_or,
               'ch4_pairs': c_pairs, 'ch4_draft': c_draft, 'ch4_constraint': c_constraint})
VERSION.update({'ch4_or_overlap': v_or, 'ch4_or_exclusive': v_or})
QUOTES |= {'ch4_pairs', 'ch4_draft', 'ch4_constraint'}
NEEDED.update({'ch4_pairs': ['p1', 'p2'], 'ch4_draft': ['d1', 'd2'], 'ch4_symphony': ['s1', 's2']})


# --- 4.1 (grading reviewer's own_checks.py: CQ5, CQ6, RD2) ----------------------------------------------------

CLASSICAL_DEVICE = r'\bfair\b|well-shuffled standard deck|equal(?:-sized)? (?:colored )?sections|equal sections|equal numbers of|one of each'
OBSERVED = r'\bmany\b|records?\b|\bpast\b|\bdata\b|\btest(?:s|ed)?\b|\btrials?\b|\blogs\b|\btracks\b|\bsurvey|\binspects\b|\bdecades\b|thousands|all day'


def c_type_choice(q, row, unit, spec, lab):
    """4.1.CQ5: classical exactly when the stem names a device with equally likely outcomes (fair, standard deck, equal
    sections, one of each); experimental when the probability can only come from observed results (BEG3 4.1)."""
    t = ask(q, row, 0)
    cls, obs = bool(re.search(CLASSICAL_DEVICE, t)), bool(re.search(OBSERVED, t[:t.find('Which type')]))
    if cls == obs:
        return [('ERROR', 'cannot-read-scenario', 'the calculator could not tell whether the outcomes are equally likely.', t[:160])]
    return _judge(_choices(q, row, unit), _rules([
        (r'^Classical probability, because the outcomes are equally likely and the sample space is known', cls),
        (r'^Classical probability, because you can simply count the equally likely outcomes', cls),
        (r'^Classical probability, because .*(?:past data|measuring|observed)', F),
        (r'^Experimental probability, because it uses outcomes observed in repeated trials', not cls),
        (r'^Experimental probability, because you would have to perform the experiment many times', not cls),
        (r'^Experimental probability, because all of the possible outcomes are equally likely', F),
        (r'^Subjective probability', F)]), 'classical' if cls else 'experimental')


WORD_N = {'two': 2, 'three': 3, 'four': 4}


def c_sample_space3(q, row, unit, spec, lab):
    """4.1.CQ6: the sample space of n ordered coin flips is every H/T sequence of length n, each listed once."""
    t = ask(q, row, 0)
    m = re.search(r'sample space for the (two|three|four) flips', t)
    if not m or 'heads, H, or tails, T' not in t:
        return [('ERROR', 'cannot-read-data', 'the number of flips was not read.', t[-160:])]
    S = sorted(''.join(x) for x in itertools.product('HT', repeat=WORD_N[m.group(1)]))
    return _judge(_choices(q, row, unit), lambda s: sorted(re.findall(r'\b[HT]+\b', s)) == S, '%d sequences' % len(S))


def rd2_facts(q, row):
    t = ask(q, row, 0)
    rows = dict((c.lower(), int(n)) for c, n in re.findall(r'\b(blue|orange|green|yellow|red|brown) \| (\d+)\b', t))
    tot = re.search(r'Total \| (\d+)', t)
    col = re.search(r'randomly selected candy is (\w+)\. Using the table', t)
    if len(rows) != 6 or not tot or not col or col.group(1) not in rows:
        return None
    return rows, int(tot.group(1)), col.group(1)


@_qfun('ch4_freq_table')
def q_freq_table(q, row, spec, right, wrong):
    f = rd2_facts(q, row)
    if f:
        rows, n, c = f
        right('freq', 'freq', Fraction(rows[c], n), 'f / n from the table')
        wrong('f_cnt', 'freq', rows[c], 'the frequency itself')
        wrong('f_rest', 'freq', 1 - Fraction(rows[c], n), 'the other colors')
        wrong('f_pct', 'freq', Fraction(100 * rows[c], n), 'a percent')


FEEDBACK['freq'] = [('not the frequency itself', 'f_cnt'), ('not the frequencies of the other colors', 'f_rest'), ('not a percent', 'f_pct')]
FAM_EXTRA.append((r'using the table, find p\(e\)', 'freq'))
FAMILY['freq'] = 'P(E) from the frequency table'
NEEDED['ch4_freq_table'] = ['freq']


def c_freq_table(q, row, unit, spec, lab):
    f = rd2_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the table was not read.')]
    rows, n, c = f
    pct = Fraction(100 * rows[c], n)
    # "about N%": N is the percent rounded to a whole number (the 712-candy table of 2026-12-05 gives 18.68% -> 19%;
    # the earlier table gave whole percents exactly)
    whole = round_half_up(fr(pct), 0)
    return _judge(_choices(q, row, unit), _rules([
        (r'there is about an? (\d+)% chance that it is (\w+)\.$', lambda m: D(m.group(1)) == whole and m.group(2) == c),
        (r'has about an? (\d+)% chance of being (\w+)\.$', lambda m: D(m.group(1)) == whole and m.group(2) == c),
        (r'contains exactly', F), (r'will definitely be', F), (r'the number counted', F)]), 'P(E) = %s' % fr(pct / 100))


def v_freq_table(q, row, spec):
    f = rd2_facts(q, row)
    if not f:
        return unread('the table', ask(q, row)[:200])
    rows, n, c = f
    out = []
    if sum(rows.values()) != n:
        out.append(err('table', 'table', 'the frequencies do not add to the total.', (sum(rows.values()), n)))
    return out + need(q, row, 0, [rows[c], n, round_half_up(fr(Fraction(rows[c], n)), 4)])


CHOICE.update({'ch4_type_choice': c_type_choice, 'ch4_sample_space3': c_sample_space3, 'ch4_freq_table': c_freq_table})
VERSION.update({'ch4_freq_table': v_freq_table})
QUOTES |= {'ch4_type_choice', 'ch4_sample_space3', 'ch4_freq_table'}


# --- 4.3 (grading reviewer's own_check_4_3.py: CQ1, CQ3, CQ4, CQ5, CQ6) -----------------------------------------

COVERS = {}


def covers(q, unit, spec):
    """A screen whose key the core cannot read (a fraction in one box): the topic grades it in check_version."""
    f = COVERS.get(spec['topic'])
    return f(q, unit, spec) if f else None


def _decide(p, th, strict=False):
    """The decision rule of a Part 2: act when p >= threshold (or p > threshold when the stem says 'greater than')."""
    return p > th if strict else p >= th


def held_facts(q, row):
    t = ask(q, row, 0)
    b = re.search(r'you each draw and hold (\d+) cards', t)
    c = re.search(r'The most desirable card to draw is (an? [\w ]+?), and neither of you has', t)
    if not b or not c or 'draws next without replacement and gets a card that is not' not in t:
        return None
    f = len(cards(c.group(1)))
    H = 52 - 2 * int(b.group(1))
    return (f, H) if f else None


def c_held(q, row, unit, spec, lab):
    f = held_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the hands or the card wanted were not read.', ask(q, row, 0)[:200])]
    fav, H = f
    up = Fraction(fav, H - 1) > Fraction(fav, H)       # one card that is not favorable leaves the deck
    return _judge(_choices(q, row, unit), _rules([
        (r'is wrong\. The probability of you drawing .* has increased', up), (r'is wrong\. The probability of you drawing .* has decreased', not up),
        (r'is correct', F), (r'impossible to determine', F),
        (r'^It has increased', up), (r'^It has decreased', not up), (r'^It has remained the same', F)]), '%d/%d then %d/%d' % (fav, H, fav, H - 1))


def _frac_cells(q, a, row):
    m = re.fullmatch(r'\s*\\dfrac\{\\variable\[(\w+)\]\[([A-Z]+)\]\}\{\\variable\[(\w+)\]\[([A-Z]+)\]\}\s*', a.get('value') or '')
    if not m:
        return None
    return tuple(int(D(str(q.value('\\variable[%s][%s]' % (m.group(k), m.group(k + 1)), row)))) for k in (1, 3))


def v_held(q, row, spec):
    f = held_facts(q, row)
    if not f:
        return unread('the hands', ask(q, row, 0)[:200])
    fav, H = f
    out = []
    want = {0: (fav, H), 2: (fav, H - 1)}
    for i, u in enumerate(q.steps[0].get('stepByStep') or []):
        lab = 'Part 1 SBS %d' % (i + 1)
        if u.get('answerType') != 'freeResponse':
            continue
        for a in u.get('answers') or []:
            if (a.get('credit') or 0) < 100:
                continue
            if i in want:
                fc = _frac_cells(q, a, row)
                if fc is not None:
                    if fc != want[i]:
                        out.append(err('key-wrong', lab, 'the fraction keyed is not the probability worked from the stem.', '%s/%s, not %d/%d' % (fc + want[i])))
                    continue
                v = q.value(boxes(a)[0], row)
                da, tol = settings(u, a)
                if v is None or not accepts(fr(Fraction(*want[i])), v, da, tol):
                    out.append(err('key-wrong', lab, 'the decimal keyed is not the probability worked from the stem.', '%s, not %d/%d' % (v, want[i][0], want[i][1])))
            elif i == 1:
                v = q.value(boxes(a)[0], row)
                if v is None or D(v) != H - 1:
                    out.append(err('key-wrong', lab, 'the cards left are not 52 minus the cards held minus one.', '%s, not %d' % (v, H - 1)))
    return out


COVERS['ch4_held'] = lambda q, unit, spec: ('the probability and cards left worked from the stem'
                                            if unit is not q.steps[0] and unit.get('answerType') == 'freeResponse' else None)


def c_indep(q, row, unit, spec, lab):
    """4.3.CQ3: dependent when the first item is not put back (set aside, picked from those that remain); independent
    when it is returned or the units work separately (BEG3 4.3 definitions)."""
    t = ask(q, row, 0)
    dep = bool(re.search(r'not returned|sets? it aside|from those (?:that|still)|that remain|still on the tray|installs it|and assembled', t))
    ind = bool(re.search(r'returned to the bin|operate separately|on its own|no effect on', t))
    if dep == ind:
        return [('ERROR', 'cannot-read-scenario', 'the calculator could not tell whether the first item goes back.', t[:200])]
    return _judge(_choices(q, row, unit), _rules([
        (r'^The events are independent, so multiply the probability of the first event by the probability of the second', ind),
        (r'^The events are dependent, so multiply the probability of the first event by the conditional probability', dep),
        (r'mutually exclusive', F), (r'add the probabilities of the two events and subtract', F)]), 'dependent' if dep else 'independent')


def supplier_facts(q, row):
    t = ask(q, row, 0)
    p = re.findall(r'delivers its shipment on time with probability (0\.\d+)', t)
    th = re.search(r'is at least (0\.\d+)\.', ask(q, row, 1))
    return (Fraction(p[0]), Fraction(p[1]), Fraction(th.group(1))) if len(p) == 2 and th and 'independently' in t else None


@_qfun('ch4_suppliers')
def q_suppliers(q, row, spec, right, wrong):
    f = supplier_facts(q, row)
    if f:
        a, b, _ = f
        right('and2', 'and2', a * b, 'P(E) P(F), independent')
        wrong('and2_add', 'and2', a + b, 'the probabilities added')
        wrong('and2_a', 'and2', a, 'P(E) only')
        wrong('and2_b', 'and2', b, 'P(F) only')
        wrong('and2_or', 'and2', a + b - a * b, 'the Addition Rule (one or the other)')


def c_suppliers(q, row, unit, spec, lab):
    f = supplier_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the probabilities or the threshold were not read.')]
    p, th = f[0] * f[1], f[2]
    return _judge(_choices(q, row, unit), _rules([
        (r'^Promise on-time delivery, because the probability of delivering the order on time is at least the threshold', _decide(p, th)),
        (r'^Do not promise on-time delivery, because the probability of delivering the order on time is below the threshold', not _decide(p, th)),
        (r'only one of the two shipments needs', F), (r'at least one supplier will probably be late', F)]), '%s vs %s' % (fr(p), fr(th)))


def ducks_facts(q, row):
    t = ask(q, row, 0)
    m = re.search(r' (\d+) ([a-z ]+?), of which (\d+) are winners', t)
    th = re.search(r'greater than (0\.\d+)\.', ask(q, row, 1))
    if not m or not th or 'without replacement' not in t:
        return None
    return int(m.group(1)), int(m.group(3)), Fraction(th.group(1))


@_qfun('ch4_ducks')
def q_ducks(q, row, spec, right, wrong):
    f = ducks_facts(q, row)
    if f:
        N, k, _ = f
        right('nr', 'nr', Fraction(k, N) * Fraction(k - 1, N - 1), 'k/N (k - 1)/(N - 1), without replacement')
        wrong('nr_rep', 'nr', Fraction(k, N) ** 2, 'with replacement')
        wrong('nr_one', 'nr', Fraction(k, N), 'the first draw only')
        wrong('nr_half', 'nr', Fraction(k, N) * Fraction(k - 1, N), 'one winner removed, the total kept')


def c_ducks(q, row, unit, spec, lab):
    f = ducks_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the tub or the threshold was not read.')]
    N, k, th = f
    p = Fraction(k, N) * Fraction(k - 1, N - 1)
    play = _decide(p, th, strict=True)
    return _judge(_choices(q, row, unit), _rules([
        (r'^Play the game, because the probability of drawing two winners is greater than the threshold', play),
        (r'^Do not play the game, because the probability of drawing two winners is at most the threshold', not play),
        (r'put back', F), (r'is zero', p == 0)]), '%s vs %s' % (fr(p), fr(th)))


def audit_facts(q, row):
    t = ask(q, row, 0)
    m = re.search(r'Filter result \| Actually spam \| Legitimate \| Flagged \| (\d+) \| (\d+) \| Not flagged \| (\d+) \| (\d+)', t)
    th = re.search(r'is at least (0\.\d+);', ask(q, row, 1))
    return tuple(int(x) for x in m.groups()) + (Fraction(th.group(1)),) if m and th else None


@_qfun('ch4_audit')
def q_audit(q, row, spec, right, wrong):
    f = audit_facts(q, row)
    if f:
        fs, fl, ns, nl, _ = f
        n = fs + fl + ns + nl
        right('cnd', 'cnd', Fraction(fs, fs + fl), 'n(flagged and spam) / n(flagged)')
        wrong('cnd_rev', 'cnd', Fraction(fs, fs + ns), 'P(E | F): divided by the spam emails')
        wrong('cnd_joint', 'cnd', Fraction(fs, n), 'P(E and F): divided by all emails')
        wrong('cnd_pe', 'cnd', Fraction(fs + fl, n), 'P(E), the share flagged')


def c_audit(q, row, unit, spec, lab):
    f = audit_facts(q, row)
    if not f:
        return [('ERROR', 'cannot-read-data', 'the audit table or the threshold was not read.')]
    fs, fl, ns, nl, th = f
    p = Fraction(fs, fs + fl)
    return _judge(_choices(q, row, unit), _rules([
        (r'^Enable automatic deletion, because the probability is at least the threshold', _decide(p, th)),
        (r'^Send flagged emails to review, because the probability is below the threshold', not _decide(p, th)),
        (r'flagged every spam email', F), (r'most flagged emails in the audit are legitimate', fl > fs)]), '%s vs %s' % (fr(p), fr(th)))


FEEDBACK.update({
    'and2': [('not found by adding', 'and2_add'), ('not just one', 'and2_a|and2_b'), ('not use the Addition Rule', 'and2_or')],
    'nr': [('starts from a smaller group', 'nr_rep'), ('not just the first', 'nr_one'), ('one less, not the same', 'nr_half')],
    'cnd': [('not to all the spam emails', 'cnd_rev'), ('not by the total audited', 'cnd_joint'), ('the proportion flagged is P\\(E\\)', 'cnd_pe')],
})
FAMILY.update({'and2': 'P(E and F), independent', 'nr': 'P(E and F), without replacement', 'cnd': 'P(F | E) from the table'})
FAM_EXTRA += [(r'probability that the order is delivered to the customer on time', 'and2'),
              (r'probability that both .+ are winners', 'nr'), (r'is actually spam given that it was flagged', 'cnd')]
NEEDED.update({'ch4_suppliers': ['and2'], 'ch4_ducks': ['nr'], 'ch4_audit': ['cnd']})
CHOICE.update({'ch4_held': c_held, 'ch4_indep': c_indep, 'ch4_suppliers': c_suppliers, 'ch4_ducks': c_ducks, 'ch4_audit': c_audit})
VERSION.update({'ch4_held': v_held})
QUOTES |= {'ch4_held', 'ch4_indep', 'ch4_suppliers', 'ch4_ducks', 'ch4_audit'}


# --- 4.4 (grading reviewer's calc44.py / sbs44.py: TB1-TB6, TB8-TB10, TB14, DIS1-DIS4) ---------------------------

NUMWORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
            'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17,
            'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60,
            'seventy': 70, 'eighty': 80, 'ninety': 90}


def pcts(t):
    """Every percentage of a text in reading order, as a Fraction ('Five percent', 'Eighty-five percent', '0.5%')."""
    out = []
    for m in re.finditer(r'(\d+(?:\.\d+)?|[A-Za-z]+(?:[- ][A-Za-z]+)?)\s*(?:%|percent\b)', t):
        w = m.group(1)
        if re.fullmatch(r'[\d.]+', w):
            out.append(Fraction(w) / 100)
            continue
        ws = w.lower().replace('-', ' ').split()
        while ws and ws[0] not in NUMWORDS:
            ws = ws[1:]
        if ws and all(x in NUMWORDS for x in ws):
            out.append(Fraction(sum(NUMWORDS[x] for x in ws), 100))
    return out


def bayes_roles(q, row, spec):
    """{role: value} from the stem's percentages read in the order the spec names ('pa' P(A), 'pna' P(A^c), 'pba'
    P(B | A), 'nba' P(B^c | A), 'pbna' P(B | A^c), 'spec' P(B^c | A^c), 'pb' P(B), 'nb' P(B^c)); the rest is worked out."""
    p = pcts(ask(q, row, 0))
    order = spec.get('order') or []
    if len(p) < len(order):
        return None
    r = dict(zip(order, p))
    if 'pna' in r:
        r['pa'] = 1 - r['pna']
    if 'nba' in r:
        r['pba'] = 1 - r['nba']
    if 'spec' in r:
        r['pbna'] = 1 - r['spec']
    if 'nb' in r:
        r['pb'] = 1 - r['nb']
    if 'pa' not in r or 'pba' not in r or not ('pbna' in r or 'pb' in r):
        return None
    pa, pba = r['pa'], r['pba']
    num = pa * pba
    if 'pb' not in r:
        r['pb'] = num + (1 - pa) * r['pbna']
    elif 'pbna' not in r:
        r['pbna'] = (r['pb'] - num) / (1 - pa) if pa != 1 else None
    pb = r['pb']
    r.update({'num': num, 'acb': pb - num, 'post': num / pb if pb else None, 'given_pb': 'pb' in order or 'nb' in order})
    return r


@_qfun('ch4_bayes_pct')
def q_bayes_pct(q, row, spec, right, wrong):
    r = bayes_roles(q, row, spec)
    if not r or r['post'] is None:
        return
    pa, pba, pbna, pb, num, post = (r[k] for k in ('pa', 'pba', 'pbna', 'pb', 'num', 'post'))
    right('post', 'post', post, "Bayes' Theorem from the stem's percentages")
    wrong('cond', 'post', pba, 'P(B | A)')
    wrong('prior', 'post', pa, 'P(A)')
    wrong('num', 'post', num, 'the numerator P(A and B)')
    wrong('pb_', 'post', pb, 'P(B)')
    wrong('mult', 'post', num * pb, 'P(A and B) times P(B)')
    wrong('sub', 'post', pb - num, 'P(B) minus P(A and B)')
    wrong('post_c', 'post', 1 - post, 'P(A^c | B)')
    if not r['given_pb'] and pbna:
        wrong('flip', 'post', num / (num + (1 - pa) * (1 - pbna)), 'the percentage used in place of its complement')
        if 'den_fp' in (spec.get('wrong') or ()):          # only where the question names it (4.4.DIS4)
            wrong('den_fp', 'post', num / ((1 - pa) * pbna), 'divided by the false positives only')
    if 'pna' in (spec.get('order') or []):
        wrong('pna_as', 'post', (1 - pa) * pba / pb, 'P(A^c) used as P(A)')
    right('pa', 'pa', pa, 'P(A)')
    right('pac', 'pac', 1 - pa, '1 - P(A)')
    if pbna is not None:
        right('pbac', 'pbac', pbna, 'P(B | A^c)')
        right('pacb', 'pacb', (1 - pa) * pbna, 'P(B | A^c) P(A^c)')
    right('pab', 'pab', num, 'P(B | A) P(A)')
    right('pb', 'pb', pb, 'P(B)')


def groups_facts(q, row):
    """4.4.DIS1 (three parties) and DIS3 (online / face-to-face): (prior of the group asked, its rate, P(B))."""
    t = ask(q, row, 0)
    p = pcts(t)
    m = re.search(r'probability that this (?:person|voter) is an? (\w+)\?', t)
    # 2026-12-05 rebuild (Hala approved): "29% are registered Republicans, 60% are registered Democrats and 11% are
    # registered as independents (no party)" and "... of the Republicans, ... of the Democrats and ... of the independents"
    three = (re.search(r'are Republicans, .+ are Democrats and .+ are Independents', t)
             or re.search(r'are registered Republicans, .+ are registered Democrats and .+ are registered as independents\b.*?'
                          r'of the Republicans, .+ of the Democrats and .+ of the independents', t))
    if m and len(p) >= 6 and three:
        share = dict(zip(('Republican', 'Democrat', 'Independent'), p[:3]))
        rate = dict(zip(('Republican', 'Democrat', 'Independent'), p[3:6]))
        g = m.group(1).capitalize()
        if g not in share or sum(share.values()) != 1:
            return None
        return share[g], rate[g], sum(share[k] * rate[k] for k in share)
    m = re.search(r'(\d+) out of every (\d+) students? ha(?:s|ve) failed the online class and (\d+) out of every (\d+) students? ha(?:s|ve) failed the face-to-face', t)
    if m and len(p) >= 2 and 'took the class online?' in t:
        fo, fc = Fraction(int(m.group(1)), int(m.group(2))), Fraction(int(m.group(3)), int(m.group(4)))
        po, pc = p[:2]
        return (po, fo, po * fo + pc * fc) if po + pc == 1 else None
    return None


@_qfun('ch4_bayes_groups')
def q_bayes_groups(q, row, spec, right, wrong):
    f = groups_facts(q, row)
    if f:
        prior, rate, pb = f
        num = prior * rate
        right('post', 'post', num / pb, "Bayes' Theorem, every group added in P(B)")
        wrong('num', 'post', num, 'P(A and B)')
        wrong('mult', 'post', num * pb, 'P(A and B) times P(B)')
        wrong('sub', 'post', pb - num, 'P(B) minus P(A and B)')
        wrong('post_c', 'post', 1 - num / pb, 'the other group')
        wrong('cond', 'post', rate, 'P(B | A)')


FEEDBACK_T['ch4_bayes_pct'] = FEEDBACK_T['ch4_bayes_groups'] = FEEDBACK_T['ch4_bayes_table'] = FEEDBACK_T['ch4_bayes_test'] = {'post': [
    (r'does not stop at P\(A\) or at the numerator', 'prior|num'),
    (r'does not stop at the numerator|instead of stopping at the numerator', 'num'),
    (r'it does not multiply them', 'mult'), (r'it does not subtract them', 'sub'),
    (r'not of both together|not that an item is both|not of both events', 'num'),
    (r'not face-to-face|not P\(D∁.C\)', 'post_c'),
    (r'not only the false positives', 'den_fp'), (r'not P\(C.D\)', 'cond'),
    (r'is counted among .+, not among', 'cond'), ('condition on different events', 'cond'),
    (r'not of all (?:tests|scheduled flights)|not the probability before the test', 'prior'),
    (r'updates a probability after .+ so it does not return', 'prior'),
    ('is the denominator of', 'pb_'),
    ('a reported percentage and its complement describe opposite outcomes', 'flip'),
    ('the reported percentage describes the applicants who would not', 'pna_as')]}
SBS_EXTRA.update({'P(A)': 'pa', 'P(D∁)': 'pac', 'P(D|C)': 'post'})
FAM_EXTRA += [(r'what is p ?\(d∁\)', 'pac'), (r'calculate p ?\(d.c\)', 'post'), (r'what is p ?\(a\) ?\?', 'pa'),
              (r'what is the probability that (?:this (?:person|voter) is an?|it is defective|a student who failed|the person actually|'
               r'the (?:applicant|passenger|email|patient|day|widget)\b)', 'post'),
              (r'given that an item is completely inspected', 'post'), (r'probability that the person actually does have cancer', 'post')]
NEEDED.update({'ch4_bayes_pct': ['post'], 'ch4_bayes_groups': ['post']})


def _letters_ab(s):
    """A Bayes formula written with other event letters (D, C) read as A, B."""
    return re.sub(r'(?<=[(|∣ ])D(?=\W)', 'A', re.sub(r'(?<=[(|∣ ])C(?=\W)', 'B', s)) if re.search(r'P\\left\(D|P\(D', s) else s


def c_bayes_pct(q, row, unit, spec, lab):
    if unit is q.steps[0]:
        return None
    G = [prob_env(Fraction(a, 10), Fraction(b, 10), Fraction(c, 10)) for a in (1, 3, 5, 8) for b in (2, 6, 9) for c in (1, 4, 7)]
    ch = [(_letters_ab(lx(latex(q, a.get('text')))), (a.get('credit') or 0) >= 100) for a in unit['answers']]
    return _judge(ch, lambda s: holds(s, [{}] * len(G), G), "Bayes' Theorem on %d cases" % len(G))


def v_bayes_pct(q, row, spec):
    r = bayes_roles(q, row, spec)
    if not r or r['post'] is None:
        return unread('the percentages (spec "order")', ask(q, row)[:200])
    out = []
    if r['given_pb'] and not (r['num'] <= r['pb'] <= r['num'] + 1 - r['pa']):
        out.append(err('stem-data', 'stem', 'P(B) is impossible for these P(A) and P(B | A).', fr(r['pb'])))
    return out + sign_and_closer(q, row, 0, r['post'], 4)


def v_bayes_groups(q, row, spec):
    f = groups_facts(q, row)
    return unread('the groups', ask(q, row)[:200]) if not f else sign_and_closer(q, row, 0, f[0] * f[1] / f[2], 4)


def ident_facts(q, row, spec):
    r = bayes_roles(q, row, spec)
    return (r['pa'], r['pba'], r['pb']) if r else None


@_qfun('ch4_identify')
def q_identify(q, row, spec, right, wrong):
    f = ident_facts(q, row, spec)
    if f:
        a, b, c = f
        right('ident', 'ident', (a, b, c), 'P(A), P(B | A), P(B) read from the stem')
        wrong('id_swap', 'ident', (c, b, a), 'P(A) and P(B) exchanged')
        wrong('id_cond', 'ident', (a, c, b), 'P(B | A) and P(B) exchanged')
        for i in range(3):
            v = list(f)
            v[i] = 1 - v[i]
            wrong('id_c%d' % i, 'ident', tuple(v), 'a percentage used in place of its complement')


FEEDBACK['ident'] = [('each box expects the probability named on it', 'id_swap'), ('counted within a restricted group', 'id_cond'),
                     ('a reported percentage and its complement', 'id_c0|id_c1|id_c2')]
FAMILY.update({'ident': 'P(A), P(B | A) and P(B)', 'pa': 'P(A)'})
FAM_EXTRA.append((r'identify p\(a\), p\(b.a\) and p\(b\)', 'ident'))
NEEDED['ch4_identify'] = ['ident']
STOPW = set('a an the is of in to and or be by that this does do not no its it s'.split())


def _words(s):
    return {w[:4] for w in re.findall(r"[a-z]+", s.lower()) if w not in STOPW}


def c_identify(q, row, unit, spec, lab):
    """TB1-TB4 Part 2: the notation of the event the question describes, from the definitions of A and B in the stem."""
    m = re.search(r'Let A be the event that (.+?) and let B be the event that (.+?)\.', ask(q, row, 0))
    t = txt(q, unit.get('questionStatement'), row)
    w = re.search(r'wants to know the probability that (.+?)(, given that | and also )(.+?)\. Which', t)
    if not m or not w:
        return [('ERROR', 'cannot-read-data', 'the events or the question were not read.', t[:200])]
    A, B = _words(m.group(1)), _words(m.group(2))
    A, B = A - B, B - A

    def name(cl):
        k = _words(cl)
        a, b = len(k & A), len(k & B)
        if a == b:
            return None
        neg = bool(re.search(r'\bnot\b|\bno\b', cl))
        return ('A' if a > b else 'B') + ('∁' if neg else '')
    x, y = name(w.group(1)), name(w.group(3))
    if not x or not y:
        return [('ERROR', 'cannot-read-data', 'an event of the question was not matched to A or B.', t[:200])]
    want = 'P(%s∣%s)' % (x, y) if 'given' in w.group(2) else 'P(%s and %s)' % (x, y)
    norm = lambda s: re.sub(r'\s', '', s).replace('|', '∣')
    return _judge(_choices(q, row, unit), lambda s: norm(s) == norm(want), want)


CHOICE.update({'ch4_bayes_pct': c_bayes_pct, 'ch4_identify': c_identify})
VERSION.update({'ch4_bayes_pct': v_bayes_pct, 'ch4_bayes_groups': v_bayes_groups})
QUOTES |= {'ch4_identify'}


# --- 4.5 (Chapter 4 walk 2026-12-05: TB35-TB40 general, CQ2, TB58) -----------------------------------------------

# the value of r is a letter (nCn, nPn-1): the core cannot read it, v_perm1 grades it version by version
COVERS['ch4_perm1'] = lambda q, unit, spec: ('the value of r read from the subscript, graded in check_version'
                                             if unit is not q.steps[0] and unit.get('answerType') == 'freeResponse' else None)


def c_perm_tf(q, row, unit, spec, lab):
    """CQ2: True or false? statements about order in permutations and combinations."""
    s = re.sub(r'^True or false\?\s*', '', ask(q, row)).strip()
    m = re.match(r'(?:In an? )?(permutation|combination)s?,? order (matters|does not matter)', s)
    k = re.match(r'An? (permutation|combination) is an ordered (permutation|combination)', s)
    if m:
        truth = (m.group(1) == 'permutation') == (m.group(2) == 'matters')
    elif k:
        truth = k.group(1) == 'permutation' and k.group(2) == 'combination'
    else:
        return [('ERROR', 'cannot-read-data', 'the statement was not understood.', s[:160])]
    return _judge(_choices(q, row, unit), _rules([(r'^True$', truth), (r'^False$', not truth)]), 'CONCEPT: %s' % s)


def arrangements(w):
    """Distinct arrangements of the letters of a word: n! / (n1! n2! ...)."""
    out = math.factorial(len(w))
    for c in set(w):
        out //= math.factorial(w.count(c))
    return out


def c_arrange(q, row, unit, spec, lab):
    """TB58: the word with the most distinct arrangements (no repeated letter)."""
    m = re.search(r'greatest number of different (\w+)-letter arrangements', ask(q, row))
    ch = _choices(q, row, unit)
    words = [re.sub(r'\W', '', c).upper() for c, _ in ch]
    size = {'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7}.get(m.group(1)) if m else None
    if not size or any(len(w) != size for w in words):
        return [('ERROR', 'cannot-read-data', 'the words or their length were not read.', ', '.join(words))]
    top = max(arrangements(w) for w in words)
    return _judge(ch, lambda s: arrangements(re.sub(r'\W', '', s).upper()) == top,
                  ', '.join('%s %d' % (w, arrangements(w)) for w in words))


def v_arrange(q, row, spec):
    out = []
    for c, fb in ((txt(q, a.get('text'), row), txt(q, a.get('explainError') or '', row)) for a in q.steps[0]['answers']
                  if (a.get('credit') or 0) < 100):
        w = re.sub(r'\W', '', c).upper()
        reps = sorted(x for x in set(w) if w.count(x) > 1)
        one = re.search(r'repeated ([A-Z]) in (\w+)', fb)
        two = re.search(r'(\w+) repeats two letters', fb)
        if not ((one and one.group(2) == w and reps == [one.group(1)]) or (two and two.group(1) == w and len(reps) == 2)):
            out.append(err('feedback-mismatch', 'Part 1', 'the feedback does not name the repeated letters of %s.' % w, fb[:120]))
    return out


CHOICE.update({'ch4_perm_tf': c_perm_tf, 'ch4_arrange': c_arrange})
VERSION.update({'ch4_arrange': v_arrange})

# 4.6 feedback cut to one sentence (C10, Chapter 4 walk fixes 2026-12-05): the new wording of each mistake
for _k, _more in {
        'p1': [('not a drug paired with itself', 'p1_self'), ('not each drug on its own', 'p1_one')],
        'p2': [('gives the same pair, not a second', 'p2_perm'), ('not a drug paired with itself', 'p2_self')],
        'd1': [('in a different order are the same combination', 'd1_perm'), ('including unassigned ones', 'd1_assigned')],  # 4.6.RD2 after the Ch4 fresh review
        'd2': [('set by its share of the combinations, not by an equal chance', 'd2_teams')],
        's1': [('also sets the playing order, not only which symphonies are chosen', 's1_noorder'),
               ('equal number from each composer, not any symphonies at all', 's1_any'),
               ('has to hold an equal number from each composer', 's1_any')],  # 4.6.TB13 after the Ch4 fresh review
        'o1': [('not the sections of one size', 'mid'), ('not only the largest sections', 'big')],
        'o2': [('not of the smallest size', 'small'), ('not of the largest size', 'large')]}.items():
    FEEDBACK[_k] = FEEDBACK[_k] + _more


# --- (new lesson sections go above this line) ---------------------------------------------------------------

# the broad 4.2 patterns go last, so a more specific screen of another topic is never read as 'P(E or F)'
FAMILY.update({'orx': 'probability of E or F', 'cnt': 'expected count', 'p1': 'pairs for the first patient',
               'p2': 'pairs for the second patient', 'd1': 'four-ball combinations', 'd2': 'probability the pick goes to the three teams',
               's1': 'possible schedules', 's2': 'probability of an equal split'})
FAM_EXTRA += [(r'how many of (?:them|these)', 'cnt'), (r'probability that .*(?:at least one of the two| or )', 'orx')]
TOPIC_NAMES = TOPIC_NAMES + tuple(sorted((set(QFUN) | set(CHOICE) | set(VERSION)) - set(TOPIC_NAMES)))
