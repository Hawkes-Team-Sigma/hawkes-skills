"""The complement of an event (DIS 4e 6.2, Probability Law 5: P(A^c) = 1 - P(A); the
complement of A is every outcome of the sample space not in A).

Spec, which statement is the complement (multiple choice):
  {"topic": "complement_choice"}
  The event is read from the stem ("... event A as the event that <statement>."). Each
  statement about N items is turned into the set of counts k (items with the property)
  that make it true: none -> {0}, at least one -> {1..N}, exactly one -> {1}, all -> {N},
  with "not" / "un-" turning the property around (k -> N - k). A choice is the
  complement exactly when its set is every count outside the event's set. The keyed
  choice must be the complement and no other choice may be, in every version.

Spec, the probability of the complement (free response):
  {"topic": "complement_prob", "p": "D"}                       a given P(A), or
  {"topic": "complement_prob", "count": "I", "total": "G", "count_word": "H"}  counts
  "mistakes": [names]  the wrong answers the question claims to catch with its own feedback
RIGHT: 1 - P(A), with P(A) = count/total. WRONG: P(A) itself, 1 + P(A), the answer as a
percentage, 100 minus the probability, the count of outcomes not in A, the count in A.
"""
import re
from decimal import Decimal

from qrender import given_fields
from .gate_common import D, dcell, cell, render_safe, is_half, stray_numbers, answer_findings, genfb_findings, rq, numbers

TOPIC_NAMES = ('complement_choice', 'complement_prob')
FAMILY = {'pc': 'probability of the complement'}
WORDS = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve'.split())}


def family_of_text(question, prefix):
    return 'pc'


# --- which statement is the complement ------------------------------------------------

def _verb(t):
    if t in ('is', 'are'):
        return 'be'
    if t.endswith('s') and not t.endswith('ss'):
        return t[:-1]
    return t


def _parse(stmt):
    """(quantifier, N, noun, predicate tokens, negated) or None."""
    s = re.sub(r'\s+', ' ', stmt.strip().lower().rstrip('.'))
    m = re.match(r'^(none|at least one|exactly one) of the (\w+) (\w+) (.+)$', s)
    if m:
        quant, n, noun, pred = m.groups()
    else:
        m = re.match(r'^(all) (\w+) (\w+) (.+)$', s)
        if not m:
            return None
        quant, n, noun, pred = m.groups()
    n = WORDS.get(n, int(n) if n.isdigit() else None)
    if n is None:
        return None
    tok = pred.split()
    neg = False
    if len(tok) > 1 and tok[0] in ('is', 'are', 'does', 'do') and tok[1] == 'not':
        neg = True
        tok = tok[2:] if tok[0] in ('does', 'do') else [tok[0]] + tok[2:]
    tok = [_verb(tok[0])] + tok[1:]
    return quant, n, noun.rstrip('s'), tok, neg


def _same_pred(base, tok):
    """0 if tok says the same property as base, 1 if it says the opposite (un-), None if unrelated."""
    if tok == base:
        return 0
    if len(tok) == len(base):
        diff = [(x, y) for x, y in zip(base, tok) if x != y]
        if len(diff) == 1:
            x, y = diff[0]
            if y == 'un' + x or x == 'un' + y:
                return 1
    return None


def _set(parsed, base):
    quant, n, noun, tok, neg = parsed
    flip = _same_pred(base, tok)
    if flip is None:
        return None
    neg = neg ^ bool(flip)
    s = {'none': {0}, 'at least one': set(range(1, n + 1)), 'exactly one': {1}, 'all': {n}}[quant]
    return {n - k for k in s} if neg else s


def _event(q, row):
    stem = ' '.join(q.render(f, row) for f in given_fields(q))
    m = re.search(r'event A as the event that (.+?)\.', re.sub(r'\s+', ' ', stem))
    return m.group(1) if m else None


def check_choice(q, row, unit, spec, lab):
    if spec.get('topic') != 'complement_choice':
        return None
    out = []
    ev = _event(q, row)
    pe = _parse(ev) if ev else None
    if pe is None:
        return [('ERROR', 'cannot-parse-event', 'the calculator could not read event A from the stem.', ev or '(none)')]
    base = pe[3] if not pe[4] else pe[3]
    A = _set(pe, base)
    full = set(range(pe[1] + 1))
    comp = full - A
    truths = []
    for i, a in enumerate(unit.get('answers') or []):
        t = q.render(a.get('text') or '', row)
        pa = _parse(t)
        if pa is None or pa[1] != pe[1] or pa[2] != pe[2]:
            out.append(('ERROR', 'cannot-parse-choice', 'the calculator could not read choice %d.' % (i + 1), t))
            truths.append(None)
            continue
        s = _set(pa, base)
        if s is None:
            out.append(('ERROR', 'cannot-parse-choice', 'choice %d is about a different property.' % (i + 1), t))
            truths.append(None)
            continue
        is_comp = s == comp
        truths.append(is_comp)
        keyed = (a.get('credit') or 0) >= 100
        if keyed and not is_comp:
            out.append(('ERROR', 'key-not-complement', 'the keyed choice is not the complement of A.',
                        '"%s" is true for counts %s; the complement is %s' % (t, sorted(s), sorted(comp))))
        if not keyed and is_comp:
            out.append(('ERROR', 'unkeyed-complement', 'a choice graded wrong is the complement of A.', t))
    if truths.count(True) != 1 and None not in truths:
        out.append(('ERROR', 'complement-count', '%d choices describe the complement; exactly one should.'
                    % truths.count(True)))
    return out


# --- probability of the complement ------------------------------------------------------

def _p(q, row, spec):
    if 'p' in spec:
        return dcell(q, row, spec, 'p')
    return dcell(q, row, spec, 'count') / dcell(q, row, spec, 'total')


def quantities(q, row, spec):
    if spec.get('topic') != 'complement_prob':
        return {}
    p = _p(q, row, spec)
    fb = set(spec.get('mistakes') or [])
    Q = {}

    def add(name, kind, value, label):
        Q[name] = {'family': 'pc', 'kind': kind, 'value': D(value), 'label': label, 'tags': set(),
                   'feedback_expected': name in fb}
    add('pc', 'right', 1 - p, 'the complement rule 1 - P(A)')
    add('given', 'wrong', p, 'P(A) itself, not its complement')
    add('plus', 'wrong', 1 + p, '1 + P(A), added in place of subtracted')
    add('pct', 'wrong', (1 - p) * 100, 'the complement written as a percentage')
    add('from100', 'wrong', 100 - p, '100 - P(A), subtracted from 100')
    add('given_pct', 'wrong', p * 100, 'P(A) as a percentage')
    if 'count' in spec:
        tot, c = dcell(q, row, spec, 'total'), dcell(q, row, spec, 'count')
        add('notcount', 'wrong', tot - c, 'the count of outcomes not in A, not divided by the total')
        add('count', 'wrong', c, 'the count in A')
    return Q


def check_version(q, row, spec):
    out = []
    if spec.get('topic') == 'complement_prob':
        p = _p(q, row, spec)
        stem = re.sub(r'\s+', ' ', render_safe(q, q.d.get('questionStatement'), row))
        if not (0 <= p <= 1):
            out.append(('ERROR', 'p-range', 'data', 'P(A) is not between 0 and 1.', str(p)))
        if 'p' in spec:
            if not re.search(r'P \( A \) = %s\b|P\(A\) ?= ?%s\b' % (re.escape(str(dcell(q, row, spec, 'p'))), re.escape(str(dcell(q, row, spec, 'p')))), stem):
                if D(cell(q, row, spec, 'p')) not in numbers(stem):
                    out.append(('ERROR', 'stem-p', 'stem', 'the stem does not print the P(A) the calculator used.',
                                str(cell(q, row, spec, 'p'))))
        else:
            c, tot = cell(q, row, spec, 'count'), cell(q, row, spec, 'total')
            w = (cell(q, row, spec, 'count_word') or '').strip() if 'count_word' in spec else c
            # a numeral count held as inline MathML in the cell (<math><mn>20</mn></math>) reads as its number
            w = re.sub(r'<[^>]+>', '', str(w)).strip()
            wn = WORDS.get(w.lower(), int(w) if w.isdigit() else None)
            if wn is None or wn != int(D(c)):
                out.append(('ERROR', 'count-word', 'stem', 'the count printed in words is not the count used.',
                            '"%s" vs %s' % (w, c)))
            if not re.search(r'Of the %s \w[\w ]*?, %s ' % (re.escape(str(tot)), re.escape(w)), stem):
                out.append(('ERROR', 'stem-counts', 'stem', 'the stem does not print the counts the calculator used.',
                            'expected "Of the %s ..., %s"' % (tot, w)))
            if D(c) > D(tot):
                out.append(('ERROR', 'count-range', 'data', 'the count is larger than the total.'))
            if rq(1 - p, 2) != 1 - p:
                out.append(('NOTE' if not is_half(1 - p, 2) else 'WARN', 'not-exact-2dp', 'Part 1',
                            'the answer does not end at two decimal places, so it is rounded%s.'
                            % (' and lies on the rounding boundary' if is_half(1 - p, 2) else ''), str(1 - p)))
        st = q.steps[0]
        sol = render_safe(q, st.get('solution'), row)
        allowed = [p, 1 - p, 1, rq(p, 2), rq(1 - p, 2)]
        if 'count' in spec:
            allowed += [dcell(q, row, spec, 'count'), dcell(q, row, spec, 'total')]
        bad = stray_numbers(sol, allowed)
        if bad:
            out.append(('ERROR', 'sol-number', 'Part 1 solution', 'the Solution prints a number that no step of this '
                        'version produces.', ', '.join(map(str, bad))))
        if rq(1 - p, 2) not in numbers(sol[-120:]):
            out.append(('ERROR', 'sol-answer', 'Part 1 solution', 'the Solution does not end on the computed answer.',
                        str(rq(1 - p, 2))))
        out += answer_findings(q, row)
    else:
        st = q.steps[0]
        sol = q.render(st.get('solution'), row)
        key = [a for a in st.get('answers') or [] if (a.get('credit') or 0) >= 100]
        ev = _event(q, row)
        pe = _parse(ev) if ev else None
        if pe is not None:
            n = pe[1]
            nums_word = [w for w, i in WORDS.items() if i == n]
            if not re.search(r'\b(%s|%d)\b' % ('|'.join(nums_word), n), sol):
                out.append(('ERROR', 'sol-n', 'Part 1 solution', 'the Solution never names the number of items.', str(n)))
        if key:
            kt = re.sub(r'\W+', ' ', q.render(key[0].get('text'), row)).strip().lower()
            if kt not in re.sub(r'\W+', ' ', sol).lower():
                out.append(('ERROR', 'sol-choice', 'Part 1 solution', 'the Solution does not state the keyed choice.', kt))
    if row == 0:
        out += genfb_findings(q)
    return out


def load(q, row, spec):
    return {}
