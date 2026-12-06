"""A formula calculator for the practice student: each answer screen's correct value and its
known mistakes are written as formulas over the version's RAW inputs, so a wrong key or a
wrong formula in the question cannot confirm itself.

Built for BEG4 chapter 4 (probability and counting, 2026-10-26), where every screen is a
short closed-form calculation (classical probability, addition and multiplication rules,
conditional probability, Bayes' Theorem, the Fundamental Counting Principle, permutations,
combinations). Any topic with closed-form answers can use it.

Spec (one entry per question in the spec file):

  {"topic": "formula",
   "in":  {"pA": "A/100", "pBA": "B/100", "pBAc": "C/100"},   # named inputs (optional)
   "screens": {
     "Part 1": {
        "right": "pBA*pA / (pBA*pA + pBAc*(1-pA))",              # the correct value
        "alt":   {"label": "formula"},                            # other legitimate routes
        "wrong": {"P(B|A) in place of P(A|B)": "pBA", ...}        # real misconceptions
     },
     "Part 1 SBS 4": {"right": "pBA*pA"}
   }}

A formula is a Python expression. Its names are
  * the input names from "in";
  * column letters (A, B, ..., AA, AB, ...) for this version's iteration-table cells;
  * x(n) for the number shown by Expression[n] (questions without an iteration table);
  * nCr(n, r), nPr(n, r), fact(n), sumC(n, lo, hi) = nCr(n, lo) + ... + nCr(n, hi), and min, max,
    abs (C and P are column letters).
Every number is an exact fraction, so "exact" answers are exact.

A screen's right value may be a tuple, one value per answer box.

Helpers for raw inputs that are words, not numbers (so nothing is read off a computed column):
  txt('A')                 the text of a cell
  word('K')                a number written as a word ("Eighty" -> 80)
  tbl('B', 'Wind')         the number in the row "Wind" of the HTML table held in a cell
  nset('H')                how many items the set {Cc, Cc, cc, cc} in a cell lists
  cards('A'), cards_both('A', 'B')   cards of a standard deck matching "a king", "a red card", ...
  outcomes3('E')           how many of the 8 outcomes of three trials an event such as
                           "makes exactly two of the free throws" covers
  lookup('A', {"cardiac": "H", ...})  the column named by a text cell

"checks" (optional) are conditions the version's numbers must meet, each an expression that
must be true: {"the defective count is 10% of the pallet": "C == B/100*(C+D)"}.

What the calculator reports, on top of the practice student's own grading:
  ERROR rounded-answer-carried  a part builds on an earlier part's rounded answer (see "rounding rules")
  ERROR key-not-calculator   the screen's key is not the calculator's correct value
  ERROR wrong-choice-is-key  a listed wrong answer of the screen is graded correct
  NOTE  no-recipe            a free-response screen the spec does not describe
"""
import re
from decimal import Decimal, getcontext
from fractions import Fraction
from math import comb, factorial, perm

from qrender import accepts, boxes, key_places, round_half_up, settings, asked_places

getcontext().prec = 40
FAMILY = {}

# callables (q, row, env) that add a topic's own functions to the formula names before the spec's
# "in" inputs are worked out (sampling_dist.py adds the normal probabilities, 2026-10-27)
EXTRA_ENV = []

_COL = re.compile(r'^[A-Z]{1,2}$')


def _frac(v):
    if v is None:
        return None
    if isinstance(v, Fraction):
        return v
    s = str(v).replace('{,}', '').replace(',', '').replace('\u2212', '-').replace('\\minus', '-').strip()
    s = s.replace('{', '').replace('}', '').replace('\\%', '').replace('%', '')
    try:
        return Fraction(Decimal(s))
    except Exception:
        return None


def _num_in_expr(q, idx, row):
    """The single number an expression shows (12{,}972 -> 12972); None if it is not one number."""
    e = q.expr.get(int(idx))
    if not e:
        return None
    raw = q._sub_vars(e.get('value') or '', row, [])
    raw = raw.replace('{,}', '').replace('\\percent', '').replace('\\%', '')
    raw = re.sub(r'\\unit\{\$\}\\invistimes', '', raw).strip()
    m = re.fullmatch(r'-?\d+(?:\.\d+)?', raw)
    return _frac(raw) if m else None


class _Cols(dict):
    def __init__(self, q, row, setname):
        super().__init__()
        self.q, self.row, self.setname = q, row, setname

    def __missing__(self, key):
        if _COL.match(key):
            v = _frac(self.q.cell(self.setname, key, self.row))
            if v is None:
                raise NameError(f'column {key} has no number in version {self.row + 1}')
            return v
        raise NameError(key)


WORDS = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen '
                                    'fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
WORDS.update({'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80,
              'ninety': 90})


def _plain(s):
    s = re.sub(r'<[^>]+>', '', str(s or ''))
    return s.replace('&amp;', '&').replace('&nbsp;', ' ').replace('&#xA0;', ' ').strip()


def _word_number(s):
    t = _plain(s).lower().replace('-', ' ').split()
    if not t or any(w not in WORDS for w in t):
        raise ValueError(f'"{s}" is not a number word')
    return Fraction(sum(WORDS[w] for w in t))


def _table_value(html, label, col=1):
    """Number in the table row whose first cell starts with label (case-insensitive)."""
    for tr in re.findall(r'<tr>(.*?)</tr>', str(html), re.S):
        cells = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', tr, re.S)
        if cells and _plain(cells[0]).lower().startswith(label.lower()):
            return _frac(_plain(cells[col]))
    raise ValueError(f'no table row "{label}"')


def _set_size(html):
    """Number of items in the first {a, b, c} set a cell shows."""
    m = re.search(r'\{([^{}]*)\}', _plain(html))
    if not m:
        raise ValueError('no set {...} in the cell')
    return Fraction(len([x for x in m.group(1).split(',') if x.strip()]))


# a standard 52-card deck, so card counts are worked out, not read from the question
_DECK = [(r, s) for s in ('clubs', 'spades', 'diamonds', 'hearts')
         for r in ('ace', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'jack', 'queen', 'king')]


def _card_test(desc):
    d = _plain(desc).lower()
    d = re.sub(r'^(an?|the)\s+', '', d)
    m = re.fullmatch(r'(ace|jack|queen|king|\d+)s? of (club|spade|diamond|heart)s', d)
    if m:
        return lambda c, r=m.group(1), s=m.group(2): c[0] == r and c[1] == s + 's'
    d = d.rstrip('s')
    if d in ('red card', 'red'):
        return lambda c: c[1] in ('diamonds', 'hearts')
    if d in ('black card', 'black'):
        return lambda c: c[1] in ('clubs', 'spades')
    if d in ('face card', 'face'):
        return lambda c: c[0] in ('jack', 'queen', 'king')
    for suit in ('club', 'spade', 'diamond', 'heart'):
        if d == suit:
            return lambda c, s=suit: c[1] == s + 's'
    for rank in ('ace', 'jack', 'queen', 'king'):
        if d == rank:
            return lambda c, r=rank: c[0] == r
    raise ValueError(f'card "{desc}" not understood')


def _outcomes3(desc):
    """Number of the 8 outcomes of three trials that the event describes."""
    d = _plain(desc).lower()
    fail = bool(re.search(r'\bmiss', d))   # the event counts misses, not successes
    words = {'one': 1, 'two': 2, 'three': 3, 'none': 0}
    m = re.search(r'all three', d)
    if m:
        ks = {3}
    else:
        m = re.search(r'(exactly|at least|at most) (one|two|three)', d)
        if not m:
            raise ValueError(f'event "{desc}" not understood')
        k = words[m.group(2)]
        ks = {k} if m.group(1) == 'exactly' else set(range(k, 4)) if m.group(1) == 'at least' else set(range(0, k + 1))
    n = sum(comb(3, k) for k in ks)
    return Fraction(n)


def _env(q, row, spec):
    setname = spec.get('set') or (next(iter(q.sets)) if q.sets else '')
    env = _Cols(q, row, setname)
    cell = lambda c: q.cell(setname, c, row)  # noqa: E731
    env.update({'nCr': lambda n, r: Fraction(comb(int(n), int(r))),
                'nPr': lambda n, r: Fraction(perm(int(n), int(r))),
                'fact': lambda n: Fraction(factorial(int(n))),
                'x': lambda i: _num_in_expr(q, i, row),
                'txt': lambda c: _plain(cell(c)),
                'word': lambda c: _word_number(cell(c)),
                'tbl': lambda c, label, col=1: _table_value(cell(c), label, int(col)),
                'nset': lambda c: _set_size(cell(c)),
                'cards': lambda c: Fraction(sum(1 for k in _DECK if _card_test(cell(c))(k))),
                'cards_both': lambda c1, c2: Fraction(sum(1 for k in _DECK if _card_test(cell(c1))(k)
                                                          and _card_test(cell(c2))(k))),
                'outcomes3': lambda c: _outcomes3(cell(c)),
                'sumC': lambda n, lo, hi: Fraction(sum(comb(int(n), k) for k in range(int(lo), int(hi) + 1))),
                'lookup': lambda c, mapping: env[mapping[_plain(cell(c)).lower()]],
                'min': min, 'max': max, 'abs': abs, 'sum': sum, 'range': range, 'int': int, 'Fraction': Fraction})
    for hook in EXTRA_ENV:
        hook(q, row, env)
    for name, f in (spec.get('in') or {}).items():
        env[name] = _eval(f, env)
    return env


def _eval(f, env):
    if isinstance(f, (int, float)):
        return Fraction(str(f))
    src = re.sub(r'(?<![\w.])(\d+\.\d+|\d+)(?![\w.])', lambda m: f'Fraction("{m.group(1)}")', str(f))
    v = eval(src, {'__builtins__': {}}, env)
    return tuple(Fraction(x) for x in v) if isinstance(v, tuple) else Fraction(v)


def _dec(v):
    if isinstance(v, tuple):
        return tuple(_dec(x) for x in v)
    return Decimal(v.numerator) / Decimal(v.denominator)


def _label_of(q, unit):
    for lab, u, _ in q.parts():
        if u is unit:
            return lab
    return None


def _screens(spec):
    return spec.get('screens') or {}


def quantities(q, row, spec):
    return {}


def extra(q, row, spec, unit):
    """Only the quantities of the screen being graded, so one screen never takes another's."""
    lab = _label_of(q, unit)
    sc = _screens(spec).get(lab)
    if not sc:
        return {}
    env = _env(q, row, spec)
    out = {}

    def add(name, kind, f, label):
        try:
            v = _eval(f, env)
        except ZeroDivisionError:
            return
        out[f'{lab}:{name}'] = {'family': lab, 'kind': kind, 'value': _dec(v), 'label': label,
                                'tags': set(), 'feedback_expected': kind == 'wrong'}

    add('right', 'right', sc['right'], sc.get('right_label') or 'the correct value')
    for k, f in (sc.get('alt') or {}).items():
        add('alt:' + k, 'right', f, k)
    for k, f in (sc.get('wrong') or {}).items():
        add('wrong:' + k, 'wrong', f, k)
    FAMILY[lab] = lab
    return out


def family_of_text(question, prefix):
    return None


def check_choice(q, row, unit, spec, lab):
    """"choices": {"Part 3": [[regex, formula or true/false], ...]}: a choice matching a regex is true when its
    formula is true for this version (Chapter 4 walk 2026-12-05: 4.5.RD1/RD2 Part 3)."""
    rules = (spec.get('choices') or {}).get(lab)
    if not rules:
        return None
    from .beg4_poisson_normal import _judge
    from .beg4_ch7 import _choices, _rules
    env = _env(q, row, spec)
    return _judge(_choices(q, row, unit), _rules([(r, f if isinstance(f, bool) else bool(_eval(f, env))) for r, f in rules]),
                  'spec choice rules')


# --- the calculator's own checks -----------------------------------------------------------

def _key_value(q, raw, row):
    """Numeric value of an answer value; also reads \\dfrac{a}{b} keys."""
    v = q.value(raw, row)
    if v is not None:
        return Fraction(v)
    s = q._sub_vars(str(raw or ''), row, [])
    m = re.fullmatch(r'\s*\\d?frac\{([^{}]+)\}\{([^{}]+)\}\s*', s)
    if m:
        a, b = _frac(m.group(1)), _frac(m.group(2))
        if a is not None and b:
            return a / b
    return None


def _asked(text):
    """Decimal places the screen asks for. "Round your answer to four decimal places. Do not round
    intermediate values." asks for four places; the skill's asked_places reads it as exact."""
    t = text.lower()
    if re.search(r'round[^.]*?\b(one|two|three|four|five|six|\d)\s+decimal place|nearest (whole|integer|tenth|hundredth|thousandth)', t):
        return asked_places(re.sub(r'do not round intermediate values?', '', t))
    return asked_places(t)


def _fr_units(q):
    for lab, u, sbs in q.parts():
        if u.get('answerType') == 'freeResponse':
            yield lab, u, sbs


# --- rounding rules (author, 2026-10-27) -------------------------------------------------------
# Every question is checked against the rounding rules of its chapter, every time. The rules that
# hold in every chapter are checked here; a chapter adds its own under "rounding" in its spec
# entries (sampling_dist.py reads the chapter 7 ones).
#
#   ERROR rounded-answer-carried   a part builds on an earlier part's ROUNDED answer: its solution
#                                  shows the rounded value, not the value to six places, or its question
#                                  says "Based on your answer in Part N" and never tells the student
#                                  to keep full precision. The book's Rounding Rule: avoid rounding
#                                  intermediate values; if needed, keep at least six decimal places.

FULL_PRECISION = re.compile(r'use full precision', re.I)
BASED_ON = re.compile(r'based on your answers? in part (\d)|previous part|from part (\d)', re.I)


def _shown_numbers(text):
    return {Decimal(m.replace(',', '')) for m in re.findall(r'(?<![\w.])\d[\d,]*\.\d+', text)}


def check_carried(q, row, spec, env):
    """A later part that builds on an earlier part's answer keeps that answer at full precision."""
    out = []
    units = [(lab, u) for lab, u, sbs in q.parts() if not sbs]
    exact = {}
    for lab, u in units:
        sc = _screens(spec).get(lab)
        if not sc or u.get('answerType') != 'freeResponse':
            continue
        try:
            v = _eval(sc['right'], env)
        except Exception:
            continue
        if isinstance(v, tuple):
            continue
        key = next((a for a in u.get('answers') or [] if (a.get('credit') or 0) >= 100), None)
        kv = _key_value(q, boxes(key)[0], row) if key else None
        if kv is None or kv == v:
            continue                       # the answer is exact, so nothing is lost by carrying it
        exact[lab] = (abs(_dec(kv)), abs(round_half_up(_dec(v), 6)))
    for i, (lab, u) in enumerate(units):
        if u.get('answerType') != 'freeResponse':
            continue                       # a decision or an interpretation reads the answer; it does not compute with it
        later = [l for l, _ in units[:i] if l in exact]
        if not later:
            continue
        qtext = q.render(u.get('questionStatement') or '', row)
        # the printed z-table and the technology cards are not the worked solution: drop them before reading it
        raw = re.sub(r'<table.*?</table>', ' ', u.get('solution') or '', flags=re.S)
        raw = re.sub(r'<div class="qbx-pans-.*', ' ', raw, flags=re.S)
        sol = q.render(raw, row)
        shown = _shown_numbers(sol)
        for j in later:
            rounded, full = exact[j]
            n = j.split()[-1]
            uses_rounded = rounded in shown and full not in shown
            said = BASED_ON.search(qtext) and (n in ' '.join(g or '' for g in BASED_ON.search(qtext).groups())
                                              or 'previous' in qtext.lower())
            if uses_rounded:
                out.append(('ERROR', 'rounded-answer-carried', lab,
                            f'the solution works from the rounded {j} answer, {rounded}, not the full-precision '
                            f'value {full}; the book keeps at least six decimal places in intermediate values.'))
            if (uses_rounded or said) and not FULL_PRECISION.search(qtext):
                out.append(('ERROR', 'rounded-answer-carried', lab,
                            f'the part builds on the {j} answer but never tells the student to use full precision '
                            f'(at least six decimal places), not the rounded answer.'))
    return out


def check_version(q, row, spec):
    out = []
    env = None
    try:
        out += check_carried(q, row, spec, _env(q, row, spec))
    except Exception as e:
        out.append(('ERROR', 'spec-error', 'rounding', f'the rounding check fails to run: {e}.'))
    # data checks: what the scenario's numbers must satisfy ("the number defective is 10% of the pallet")
    for msg, f in (spec.get('checks') or {}).items():
        try:
            env = env or _env(q, row, spec)
            ok = bool(_eval(f, env))
        except Exception as e:
            out.append(('ERROR', 'spec-error', 'data', f'the check "{msg}" fails to run: {e}.'))
            continue
        if not ok:
            out.append(('ERROR', 'data-check', 'data', f'{msg} does not hold.'))
    for lab, u, sbs in _fr_units(q):
        answers = u.get('answers') or []
        key = next((a for a in answers if a.get('isCorrect') or (a.get('credit') or 0) >= 100), None)
        if key is None:
            continue
        da, tol = settings(u, key)
        kvals = [_key_value(q, b, row) for b in boxes(key)]
        # every listed wrong answer must be graded wrong
        if None not in kvals:
            for i, a in enumerate(answers):
                if a is key or (a.get('credit') or 0) > 0:
                    continue
                wv = [_key_value(q, b, row) for b in boxes(a)]
                if None in wv or len(wv) != len(kvals):
                    continue
                if all(accepts(_dec(w), _dec(k), *settings(u, a)) for w, k in zip(wv, kvals)):
                    out.append(('ERROR', 'wrong-choice-is-key', lab,
                                f'listed wrong answer {i + 1} is graded correct.',
                                ', '.join(str(_dec(w)) for w in wv)))
        sc = _screens(spec).get(lab)
        if not sc:
            if row == 0:
                out.append(('NOTE', 'no-recipe', lab, 'the spec gives no formula for this screen; '
                            'its key was not worked out by the calculator.'))
            continue
        if env is None:
            env = _env(q, row, spec)
        try:
            rv = _eval(sc['right'], env)
        except Exception as e:  # a spec slip: say so, do not hide it
            out.append(('ERROR', 'spec-error', lab, f'the spec formula fails: {e}.'))
            continue
        rv = rv if isinstance(rv, tuple) else (rv,)
        if None in kvals:
            out.append(('WARN', 'key-unreadable', lab, 'the key is not a number the calculator can read; check it by hand.'))
            continue
        if len(rv) != len(kvals):
            out.append(('ERROR', 'spec-error', lab, f'the spec gives {len(rv)} values for {len(kvals)} answer boxes.'))
            continue
        # the student types the value the way the question asks it rounded
        text = q.render(u.get('questionStatement') or u.get('instruction') or '', row)
        places = _asked(text)
        if places is None:
            places = da
            # the value has more decimals than the box keeps, so the student must round, but is not told how
            if row == 0 and 'frac' not in str(key.get('value')) and any(round_half_up(_dec(r), da) != _dec(r) for r in rv):
                out.append(('WARN', 'no-rounding-instruction', lab,
                            f'the answer must be rounded to {da} decimal places to be graded, but the step never '
                            f'says to round.'))
        ok = []
        for r, k in zip(rv, kvals):
            s = _dec(r) if places == 'exact' else round_half_up(_dec(r), places)
            ok.append(accepts(s, _dec(k), da, tol))
        # the precision the question asks for must be enforced: an answer rounded to one place fewer
        # than asked is graded wrong (unless it happens to equal the key there)
        if isinstance(places, int) and places >= 1 and all(ok):
            loose = []
            for r, k in zip(rv, kvals):
                coarse = round_half_up(_dec(r), places - 1)
                if coarse != round_half_up(_dec(r), places) and accepts(coarse, _dec(k), da, tol):
                    loose.append(str(coarse))
            if loose:
                out.append(('ERROR', 'precision-not-enforced', lab,
                            f'an answer rounded to {places - 1} decimal place{"s" if places != 2 else ""} '
                            f'is graded correct although the question asks for {places}.',
                            f'{", ".join(loose)} accepted (decimal accuracy {da}, tolerance {tol})'))
        if not all(ok):
            shown = ', '.join(str(round_half_up(_dec(r), 6)) for r in rv)
            keyed = ', '.join(str(_dec(k)) for k in kvals)
            out.append(('ERROR', 'key-not-calculator', lab,
                        'the key is not the correct value the calculator works out.',
                        f'calculator {shown}, key {keyed}'))
    return out

TOPIC_NAMES = ('formula',)
