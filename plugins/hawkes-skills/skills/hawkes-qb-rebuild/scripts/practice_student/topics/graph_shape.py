"""Shapes of graphs (BEG3 2.3, DBS2 7.1, DIS4 8.1): which graph has a uniform, symmetric,
skewed-to-the-right or skewed-to-the-left shape, and which statement defines a shape.

Inputs are the graphs the student sees: each choice is a QB bar graph (a histogram) in a
variable cell, and its bar heights are read from the graph's <value> tags. The key columns
are never read.

The book (BEG3 2.3, "Shapes of Graphs"):
  uniform            the frequency of each class is relatively the same;
  symmetric          a vertical line drawn through the center would give mirror images;
  skewed to the right the majority of the data fall on the left side of the distribution;
  skewed to the left  the majority of the data fall on the right side of the distribution.
A uniform graph is also symmetric, so a "symmetric" key must not sit beside a uniform choice.

Measured on the bar heights h_1..h_k (as frequencies at positions 1..k):
  uniform     coefficient of variation of the heights below 0.15;
  symmetric   mirror difference (sum |h_i - h_(k+1-i)| / 2 sum h) below 0.12 and |skewness| below 0.25;
  skewed      skewness of the positions weighted by height above 0.25 (right) or below -0.25 (left).
These cut-offs separate all 93 live BEG3 2.3 pictures by their names (2026-11-19). A graph
whose measures sit near a cut-off is reported as a WARN so a person looks at it.

Every choice is judged: the keyed choice must have the asked shape and be the only one that
does. A wrong choice whose feedback says "The graph you chose is <shape>" must have that shape.
A choice that is a definition sentence is matched to its shape by the book's words.

Spec: {"topic": "graph_shape"}   (optionally "set": the variable set name; "graph": the column of a
graph SHOWN in the question, when the question asks for that graph's shape and the choices are words)
"""
import re
from decimal import Decimal

from .gate_text_common import norm, wording_checks

TOPIC_NAMES = ('graph_shape',)
FAMILY = {}
SHAPES = ('uniform', 'symmetric', 'skewed to the right', 'skewed to the left')
REF = re.compile(r'@Variable\.(\w+)\[([A-Z]+)\]')


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def bars(cell):
    if not cell or 'qml_graph' not in str(cell):
        return None
    vals = [Decimal(v) for v in re.findall(r'<value>\s*(-?\d+(?:\.\d+)?)\s*</value>', str(cell))]
    return vals or None


def measures(h):
    h = [float(x) for x in h]
    k, tot = len(h), sum(h)
    mean_h = tot / k
    cv = (sum((x - mean_h) ** 2 for x in h) / k) ** 0.5 / mean_h if mean_h else 0
    mu = sum((i + 1) * x for i, x in enumerate(h)) / tot
    var = sum(x * ((i + 1) - mu) ** 2 for i, x in enumerate(h)) / tot
    skew = sum(x * ((i + 1) - mu) ** 3 for i, x in enumerate(h)) / tot / var ** 1.5 if var else 0
    mirror = sum(abs(a - b) for a, b in zip(h, h[::-1])) / (2 * tot)
    return cv, mirror, skew


def shape(h):
    cv, mirror, skew = measures(h)
    if cv < 0.15:
        s = 'uniform'
    elif mirror < 0.12 and abs(skew) < 0.25:
        s = 'symmetric'
    elif skew > 0.25:
        s = 'skewed to the right'
    elif skew < -0.25:
        s = 'skewed to the left'
    else:
        s = None
    near = (0.10 <= cv < 0.20) or (s == 'symmetric' and (mirror >= 0.08 or abs(skew) >= 0.18)) \
        or (s and s.startswith('skewed') and abs(skew) < 0.35)
    return s, near, 'cv %.2f, mirror %.2f, skewness %.2f' % (cv, mirror, skew)


def definition_shape(text):
    t = text.lower().strip().rstrip('.')
    # a choice that is just a shape name ("Symmetric, but not uniform" is symmetric)
    if t in ('uniform',):
        return 'uniform'
    if t.startswith('symmetric'):
        return 'symmetric'
    if t in ('skewed to the right', 'skewed to the left'):
        return t
    # "where do the data fall" statements (BEG 3e 2.3.PCN8-11 Step-By-Step part 1)
    if t.startswith('evenly across all'):
        return 'uniform'
    if t.startswith('evenly on both sides'):
        return 'symmetric'
    if t.startswith('on the left side') and 'tail on the right' in t:
        return 'skewed to the right'
    if t.startswith('on the right side') and 'tail on the left' in t:
        return 'skewed to the left'
    if 'relatively the same' in t or 'rectangular' in t:
        return 'uniform'
    if 'mirror' in t or 'evenly on both sides' in t:
        return 'symmetric'
    if 'majority of the data' in t and 'left' in t:
        return 'skewed to the right'
    if 'majority of the data' in t and 'right' in t:
        return 'skewed to the left'
    return None


def asked(text):
    t = text.lower()
    hits = [(t.find(s), s) for s in SHAPES if s in t]
    return min(hits)[1] if hits else None


def _prompt(q, unit, row):
    return norm(q.render(unit.get('questionStatement') or unit.get('instruction') or '', row))


def _choice(q, row, a):
    refs = REF.findall(a.get('text') or '')
    if len(refs) == 1:
        h = bars(q.cell(refs[0][0], refs[0][1], row))
        if h:
            return 'graph', h
    return 'text', norm(q.render(a.get('text') or '', row))


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    want = asked(_prompt(q, unit, row))
    shown = None
    if want is None and spec.get('graph'):
        h = bars(q.cell(spec.get('set') or next(iter(q.sets)), spec['graph'], row))
        if h:
            want, near, why = shape(h)
            shown = why
            if want is None:
                return [('ERROR', 'gs-no-shape', "the question's graph has no clear shape.", why)]
            if near:
                pass                          # reported once per version in check_version
    if want is None:
        return None
    out = []
    answers = unit.get('answers') or []
    kinds = [_choice(q, row, a) for a in answers]
    got = []
    for a, (kind, x) in zip(answers, kinds):
        if kind == 'graph':
            s, near, why = shape(x)
            if s is None:
                out.append(('ERROR', 'gs-no-shape', 'a choice graph has no clear shape.', why))
            elif near:
                out.append(('WARN', 'gs-near-cutoff', 'a choice graph is close to the line between two shapes; a person '
                            'should look at it.', '%s: %s' % (s, why)))
        else:
            s = definition_shape(x)
            if s is None:
                return None              # not a shape-definition screen this topic judges
        got.append(s)
    for a, s, (kind, x) in zip(answers, got, kinds):
        keyed = (a.get('credit') or 0) >= 100
        if keyed and s != want:
            out.append(('ERROR', 'gs-wrong-key', 'the keyed choice does not have the shape the question asks for.',
                        'asked %s, keyed choice is %s' % (want, s)))
        if not keyed and s == want:
            out.append(('ERROR', 'gs-second-right', 'a choice marked wrong also has the asked shape.',
                        'asked %s' % want))
        # a uniform GRAPH is also symmetric; a uniform DEFINITION does not define symmetric
        if not keyed and want == 'symmetric' and s == 'uniform' and kind == 'graph':
            out.append(('ERROR', 'gs-uniform-is-symmetric', 'a uniform graph is also symmetric, so it cannot be a wrong '
                        'choice when the question asks for a symmetric shape.', ''))
        fb = norm(q.render(a.get('explainError') or '', row))
        m = re.search(r'The graph you chose is (uniform|symmetric|skewed to the right|skewed to the left)', fb)             or (re.search(r'shape is (uniform|symmetric|skewed to the right|skewed to the left)', fb) if shown else None)
        if m and m.group(1) != s:
            out.append(('ERROR', 'gs-feedback-shape', 'a wrong choice\'s feedback names a different shape from its graph.',
                        'feedback says %s, graph is %s' % (m.group(1), s)))
        if not keyed and kind == 'graph' and not m and unit.get('explainError') is not None and 'stepByStep' in unit:
            out.append(('WARN', 'gs-feedback-unread', 'a wrong choice\'s feedback does not name its graph\'s shape.', fb[:120]))
    if sum(1 for a in answers if (a.get('credit') or 0) >= 100) != 1:
        out.append(('ERROR', 'gs-keys', 'the screen does not have exactly one keyed choice.', ''))
    return out


def check_version(q, row, spec):
    out = list(wording_checks(q, row))
    if spec.get('graph'):
        h = bars(q.cell(spec.get('set') or next(iter(q.sets)), spec['graph'], row))
        if h:
            s_, near, why = shape(h)
            if near:
                out.append(('WARN', 'gs-near-cutoff', 'stem', "the question's graph is close to the line between two "
                            'shapes; a person should look at it.', '%s: %s' % (s_, why)))
    for lab, unit, sbs in q.parts():
        if unit.get('answerType') != 'multipleChoice':
            continue
        gs = [_choice(q, row, a) for a in unit.get('answers') or []]
        hs = [tuple(x) for k, x in gs if k == 'graph']
        if len(hs) != len(set(hs)):
            out.append(('ERROR', 'gs-duplicate', lab, 'two choice graphs in one version are the same.', ''))
        for a in unit.get('answers') or []:
            refs = REF.findall(a.get('text') or '')
            if len(refs) != 1:
                continue
            c = str(q.cell(refs[0][0], refs[0][1], row) or '')
            m = re.search(r'<vertical>.*?<maxvalue>\s*(\d+(?:\.\d+)?)\s*</maxvalue>', c, re.S)
            h = bars(c)
            if h and m and max(h) > Decimal(m.group(1)):
                out.append(('ERROR', 'gs-off-scale', lab, 'a bar is taller than its graph\'s axis.',
                            'max bar %s, axis %s' % (max(h), m.group(1))))
    return out
