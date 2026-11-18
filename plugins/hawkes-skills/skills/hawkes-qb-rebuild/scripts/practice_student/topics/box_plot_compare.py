"""Comparing groups from their box plots (DIS 4e 4.3): which group has the largest or
smallest IQR, the largest or smallest median, the greatest percentage above or below a
value.

Inputs are the box plots the student sees: each plot cell is a number-line widget whose
JSON gives the five numbers it draws (boxminval, q1val, q2val, q3val, boxmaxval), and
the name in the same table row. The key columns are never read.

The book (DIS 4e 4.3): IQR = Q3 - Q1; the median (Q2) is the line through the box; Q1,
Q2 and Q3 are the 25th, 50th and 75th percentiles, so about 75% of the data are at or
above Q1, 50% at or above Q2 and 25% at or above Q3 (and the reverse for "below").

For "the greatest percentage above x" each group gets the band its plot allows:
  x below the minimum 100%, at the minimum about 100%, between the minimum and Q1 75-100%,
  at Q1 75%, between Q1 and Q2 50-75%, at Q2 50%, between Q2 and Q3 25-50%, at Q3 25%,
  between Q3 and the maximum 0-25%, at or above the maximum 0%  (mirrored for "below").
The keyed group must be the ONE group whose band lies above every other group's band;
otherwise the plots do not settle the answer.

Every choice is judged: the keyed choice must be the extreme and every other choice must
not be. A feedback that says "you found the GROUP with the smallest ..." (the opposite
extreme) must be attached to the choice that IS that opposite extreme.

Spec: {"topic": "boxplot_compare",
       "groups": [["D", "E", "AD"], ...],   # name, box plot, screen-reader text columns
       "context": "A"}                      # the sentence that lists the group names
What each part asks (IQR, median or percentage; largest or smallest; above or below x)
is read from the part's question as the student sees it.
"""
import json
import re
from decimal import Decimal

from .gate_text_common import norm, dec, wording_checks

TOPIC_NAMES = ('boxplot_compare',)
FAMILY = {}
FIVE = ('minimum', 'first quartile', 'median', 'third quartile', 'maximum')


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def _sn(q, spec):
    return spec.get('set') or next(iter(q.sets))


def groups(q, row, spec):
    """[(name, (min, Q1, Q2, Q3, max), axis(min, max, divisions), sr text)]"""
    out = []
    for name_c, plot_c, sr_c in spec['groups']:
        name = norm(q.render(str(q.cell(_sn(q, spec), name_c, row)), row))
        raw = str(q.cell(_sn(q, spec), plot_c, row))
        m = re.search(r'CDATA\[(.*?)\]\]>', raw, re.S)
        p = json.loads(m.group(1))['boxplot']
        pl = p['plot']
        five = tuple(Decimal(pl[k]) for k in ('boxminval', 'q1val', 'q2val', 'q3val', 'boxmaxval'))
        texts = tuple(dec(pl.get(k + 'text')) for k in ('boxminval', 'q1val', 'q2val', 'q3val', 'boxmaxval'))
        line = p['numline']['baseline']['line']
        axis = (Decimal(line['minval']), Decimal(line['maxval']), Decimal(line['divisions']))
        sr = norm(q.render(str(q.cell(_sn(q, spec), sr_c, row)), row)) if sr_c else ''
        out.append((name, five, axis, sr, texts))
    return out


def ask(text):
    """What a part asks, from its words: ('iqr'|'median', 'largest'|'smallest') or
    ('pct', 'above'|'below', x)."""
    t = norm(text)
    m = re.search(r'greatest percentage of .*? (above|below) (-?\d+(?:\.\d+)?)', t)
    if m:
        return ('pct', m.group(1), Decimal(m.group(2)))
    m = re.search(r'has the (largest|smallest|greatest|least) (interquartile range|median)', t)
    if m:
        ext = {'greatest': 'largest', 'least': 'smallest'}.get(m.group(1), m.group(1))
        return ('iqr' if m.group(2).startswith('inter') else 'median', ext)
    return None


def band(x, five, side):
    """(low, high) percentage of the data above (or below) x that the plot allows."""
    mn, q1, q2, q3, mx = five
    if side == 'below':
        lo, hi = band(-x, tuple(-v for v in reversed(five)), 'above')
        return lo, hi
    pts = [(mn, 100), (q1, 75), (q2, 50), (q3, 25), (mx, 0)]
    if x < mn:
        return (100, 100)
    if x >= mx:
        return (0, 0)
    for v, p in pts:
        if x == v:
            return (p, p)
    for (v1, p1), (v2, p2) in zip(pts, pts[1:]):
        if v1 < x < v2:
            return (p2, p1)      # open band
    return (0, 100)


def _value(kind, five):
    return five[3] - five[1] if kind == 'iqr' else five[2]


def _extreme(G, a):
    """(winner name or None, per-name score) for what the part asks."""
    if a[0] == 'pct':
        bands = {n: band(a[2], f, a[1]) for n, f, *_ in G}

        def beats(n, o):
            bn, bo = bands[n], bands[o]
            point = bn[0] == bn[1] and bo[0] == bo[1]
            return bn[0] > bo[1] or (bn[0] == bo[1] and not point)
        best = [n for n in bands if all(beats(n, o) for o in bands if o != n)]
        return (best[0] if len(best) == 1 else None), bands
    vals = {n: _value(a[0], f) for n, f, *_ in G}
    target = max(vals.values()) if a[1] == 'largest' else min(vals.values())
    win = [n for n, v in vals.items() if v == target]
    return (win[0] if len(win) == 1 else None), vals


def _opposite(a):
    if a[0] == 'pct':
        return ('pct', 'below' if a[1] == 'above' else 'above', a[2])
    return (a[0], 'smallest' if a[1] == 'largest' else 'largest')


def _fmt(a, scores):
    if a[0] == 'pct':
        return '; '.join('%s %s' % (n, ('%d%%' % b[0]) if b[0] == b[1] else '%d-%d%%' % b) for n, b in scores.items())
    return '; '.join('%s %s' % (n, v) for n, v in scores.items())


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    qt = norm(q.render(unit.get('questionStatement') or '', row))
    a = ask(qt)
    if a is None:
        return [('NOTE', 'bp-unread', 'the part\'s question was not read.', qt)]
    G = groups(q, row, spec)
    names = [g[0] for g in G]
    win, scores = _extreme(G, a)
    ex = '%s; %s' % (' '.join(str(x) for x in a), _fmt(a, scores))
    out = []
    if win is None:
        out.append(('ERROR', 'bp-no-single-answer', 'the box plots do not single out one group for what the part asks.', ex))
    owin, oscores = _extreme(G, _opposite(a))
    choices = [norm(q.render(x.get('text') or '', row)) for x in unit.get('answers') or []]
    if sorted(choices) != sorted(names):
        out.append(('ERROR', 'bp-choices-not-groups', 'the choices are not the four groups in the table.',
                    'choices %s, table %s' % (choices, names)))
    for x, t in zip(unit.get('answers') or [], choices):
        keyed = (x.get('credit') or 0) >= 100
        if win is not None and keyed != (t == win):
            out.append(('ERROR', 'bp-wrong-credit', 'the keyed choice is not the group the box plots single out (or the '
                        'right group gets no credit).', '%s: "%s" credit %s' % (ex, t, x.get('credit'))))
        fb = norm(q.render(x.get('explainError') or '', row))
        m = re.search(r'you found the .+? with the (largest|smallest) (interquartile range|median)', fb)
        m2 = re.search(r'you found the .+? with the greatest percentage of .*? (above|below) (-?\d+(?:\.\d+)?)', fb)
        fa = None
        if m:
            fa = ('iqr' if m.group(2).startswith('inter') else 'median', m.group(1))
        elif m2:
            fa = ('pct', m2.group(1), Decimal(m2.group(2)))
            m = m2
        if fa:
            fwin, fsc = _extreme(G, fa)
            if fwin is None or t != fwin:
                out.append(('ERROR', 'bp-feedback-wrong-group', 'a feedback says the student found the group with the '
                            'opposite extreme, but that choice is not that group.',
                            '"%s" is attached to %s; the %s is %s (%s)' % (m.group(0), t, ' '.join(str(v) for v in fa),
                                                                            fwin, _fmt(fa, fsc))))
    return out


def check_version(q, row, spec):
    out = list(wording_checks(q, row))
    G = groups(q, row, spec)
    names = [g[0] for g in G]
    # the sentence that introduces the groups names the same four groups as the table
    if spec.get('context'):
        ctx = norm(q.render(str(q.cell(_sn(q, spec), spec['context'], row)), row))
        m = re.search(r'\(([^)]*)\)', ctx)
        if m:
            listed = [re.sub(r'^and\s+', '', s.strip()) for s in m.group(1).split(',') if s.strip()]
            if sorted(listed) != sorted(names):
                out.append(('ERROR', 'bp-names-differ', 'stem', 'the sentence lists different group names from the table '
                            'and the choices.', 'sentence: %s; table: %s' % (', '.join(listed), ', '.join(names))))
    for name, five, axis, sr, texts in G:
        if list(five) != sorted(five):
            out.append(('ERROR', 'bp-order', 'stem', 'a box plot\'s five numbers are not in order.', '%s %s' % (name, five)))
        if five[0] < axis[0] or five[4] > axis[1]:
            out.append(('ERROR', 'bp-off-axis', 'stem', 'a box plot\'s minimum or maximum lies outside its number line\'s '
                        'range (how Learn draws it was not checked).', '%s (%s), axis %s to %s'
                        % (name, ', '.join(str(v) for v in five), axis[0], axis[1])))
        step = (axis[1] - axis[0]) / axis[2]
        if step != step.to_integral_value():
            out.append(('NOTE', 'bp-axis-step', 'stem', 'the number line\'s tick spacing is not a whole number (not checked '
                        'in Learn how the labels show).', '%s: %s to %s in %s divisions = %s' % (name, axis[0], axis[1], axis[2], step)))
        if any(t is not None and t != v for t, v in zip(texts, five)):
            out.append(('ERROR', 'bp-label', 'stem', 'a box plot\'s printed value differs from where it is drawn.', name))
        if sr:
            m = re.search(r'Box plot for (.*?): minimum (-?\d+(?:\.\d+)?), first quartile (-?\d+(?:\.\d+)?), median (-?\d+(?:\.\d+)?), '
                          r'third quartile (-?\d+(?:\.\d+)?), maximum (-?\d+(?:\.\d+)?)', sr)
            if not m:
                out.append(('WARN', 'bp-sr-unread', 'stem', 'the screen-reader text was not read.', sr))
            elif m.group(1) != name or tuple(Decimal(m.group(i)) for i in range(2, 7)) != five:
                out.append(('ERROR', 'bp-sr-differs', 'stem', 'the screen-reader text differs from the box plot.',
                            '%s vs %s %s' % (sr, name, five)))
    # worked lines in each solution
    for lab, unit, sbs in q.parts():
        sol = norm(q.render(unit.get('solution') or '', row))
        a = ask(norm(q.render(unit.get('questionStatement') or '', row)))
        if a is None:
            continue
        byname = {g[0]: g[1] for g in G}
        for n, f in byname.items():
            if a[0] == 'iqr':
                m = re.search(re.escape(n) + r' : (-?\d+(?:\.\d+)?) - (-?\d+(?:\.\d+)?) = (-?\d+(?:\.\d+)?)', sol)
                if not m:
                    out.append(('WARN', 'bp-solution-unread', lab + ' solution', 'a group\'s IQR line was not found.', n))
                elif tuple(Decimal(m.group(i)) for i in (1, 2, 3)) != (f[3], f[1], f[3] - f[1]):
                    out.append(('ERROR', 'bp-solution-iqr', lab + ' solution', 'a group\'s IQR line differs from its box plot.',
                                '%s; plot Q1 %s, Q3 %s' % (m.group(0), f[1], f[3])))
            elif a[0] == 'median':
                m = re.search(re.escape(n) + r' : (-?\d+(?:\.\d+)?)', sol)
                if not m:
                    out.append(('WARN', 'bp-solution-unread', lab + ' solution', 'a group\'s median line was not found.', n))
                elif Decimal(m.group(1)) != f[2]:
                    out.append(('ERROR', 'bp-solution-median', lab + ' solution', 'a group\'s median differs from its box plot.',
                                '%s; plot median %s' % (m.group(0), f[2])))
            else:
                b = band(a[2], f, a[1])
                m = re.search(re.escape(n) + r' has (between (\d+)% and (\d+)%|(\d+)%) of', sol)
                if not m:
                    out.append(('WARN', 'bp-solution-unread', lab + ' solution', 'a group\'s percentage line was not found.', n))
                    continue
                said = (int(m.group(2)), int(m.group(3))) if m.group(2) else (int(m.group(4)),) * 2
                if said != b:
                    out.append(('ERROR', 'bp-solution-pct', lab + ' solution', 'a group\'s percentage differs from its box plot.',
                                '"%s"; the plot gives %s' % (m.group(0), ('%d%%' % b[0]) if b[0] == b[1] else '%d-%d%%' % b)))
        win, scores = _extreme(G, a)
        m = re.search(r'Therefore,[^.]* is ([^.]+)\.?\s*$', sol)
        if win and m and m.group(1).strip(' .') != win:
            out.append(('ERROR', 'bp-solution-conclusion', lab + ' solution', 'concludes a different group.',
                        '%s vs %s' % (m.group(1), win)))
    return out
