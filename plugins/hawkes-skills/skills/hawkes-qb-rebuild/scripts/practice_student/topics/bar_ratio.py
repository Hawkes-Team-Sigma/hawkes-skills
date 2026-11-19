"""Two bar graphs of the same counts, one vertical axis from zero and one not: how many times as many
in one category as in another, and which graph better represents the data (DIS 3e 3.5.9; BEG3 2.3
"Scaling of Graphs", DIS4 3.4 / DBS2 3.5 on an axis that does not start at zero).

Inputs are what the student sees: both QB bar graphs (bar values, vertical axis) and the two years
the question names. The key columns are never read.

  right   the count in the first year divided by the count in the second (from the bars);
  wrong   the reversed division; the ratio of the bar lengths in the graph whose axis does not
          start at zero, (a - low) / (b - low) (the misconception the question is about).
Step-By-Step: the two counts, then the ratio.
Multiple choice: the keyed choice names the graph whose vertical axis starts at zero.
Per version: every listed wrong answer has its own feedback; both graphs show the same bars; exactly one starts at zero; the counts are printed on
the bars (showlabels true), so they can be read exactly.

Spec: {"topic": "bar_ratio", "graphs": ["B", "C"], "years": ["E", "F"]}
"""
import re
from decimal import Decimal

from .gate_text_common import norm, wording_checks

TOPIC_NAMES = ('bar_ratio',)
FAMILY = {'ratio': 'how many times as many', 'first': 'the first count', 'second': 'the second count'}


def family_of_text(question, prefix):
    t = (prefix + ' ' + question).lower()
    if ('how many times as many' in t or t.strip().startswith('finally, divide')) and 'begin by' not in t             and 'next, find' not in t:
        return 'ratio'
    if t.strip().startswith('begin by finding the number'):
        return 'first'
    if t.strip().startswith('next, find the number'):
        return 'second'
    return None


def D(x):
    return Decimal(repr(float(x)))


def _graph(cell):
    c = str(cell or '')
    v = re.search(r'<vertical>.*?<minvalue>\s*(-?\d+(?:\.\d+)?)\s*</minvalue>', c, re.S)
    vals = [float(x) for x in re.findall(r'<value>\s*(-?\d+(?:\.\d+)?)\s*</value>', c)]
    lab = re.search(r'<showlabels>\s*(\w+)\s*</showlabels>', c)
    cap = re.search(r'<chartcaption>.*?CDATA\[(.*?)\]', c, re.S)
    return {'low': float(v.group(1)) if v else None, 'vals': vals, 'labels': bool(lab and lab.group(1) == 'true'),
            'name': (cap.group(1).split()[-1] if cap else '')}


def _read(q, row, spec):
    sn = spec.get('set') or next(iter(q.sets))
    g = [_graph(q.cell(sn, c, row)) for c in spec['graphs']]
    y1, y2 = (int(re.findall(r'\d+', str(q.cell(sn, c, row)))[-1]) for c in spec['years'])   # '5', 'Year 5' or MathML
    return g, y1, y2


def quantities(q, row, spec):
    g, y1, y2 = _read(q, row, spec)
    zero = [x for x in g if x['low'] == 0]
    other = [x for x in g if x['low'] not in (0, None)]
    if not zero:
        return {}
    a, b = zero[0]['vals'][y1 - 1], zero[0]['vals'][y2 - 1]
    Q = {'ratio': {'family': 'ratio', 'kind': 'right', 'value': D(a / b), 'label': 'the first count divided by the second',
                   'tags': set(), 'feedback_expected': False},
         'rev': {'family': 'ratio', 'kind': 'wrong', 'value': D(b / a), 'label': 'the reversed division',
                 'tags': set(), 'feedback_expected': True},
         'first': {'family': 'first', 'kind': 'right', 'value': D(a), 'label': 'the count in Year %d' % y1,
                   'tags': set(), 'feedback_expected': False},
         'second': {'family': 'second', 'kind': 'right', 'value': D(b), 'label': 'the count in Year %d' % y2,
                    'tags': set(), 'feedback_expected': False}}
    if other:
        lo = other[0]['low']
        Q['bars'] = {'family': 'ratio', 'kind': 'wrong', 'value': D((a - lo) / (b - lo)),
                     'label': 'the ratio of the bar lengths in the graph that does not start at zero', 'tags': set(),
                     'feedback_expected': True}
    return Q


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    g, y1, y2 = _read(q, row, spec)
    zero = [x['name'] for x in g if x['low'] == 0]
    texts = [norm(q.render(a.get('text') or '', row)) for a in unit.get('answers') or []]
    if not any(re.match(r'Graph [AB] better represents', t) for t in texts):
        return None
    out = []
    for a, t in zip(unit.get('answers') or [], texts):
        keyed = (a.get('credit') or 0) >= 100
        m = re.match(r'Graph ([AB]) better represents', t)
        right = bool(m) and zero == [m.group(1)]
        if keyed != right:
            out.append(('ERROR', 'br-wrong-key', 'the keyed choice is not the graph whose axis starts at zero.',
                        'zero-start graph %s; "%s" credit %s' % (zero, t, a.get('credit'))))
    return out


def check_version(q, row, spec):
    out = list(wording_checks(q, row))
    g, y1, y2 = _read(q, row, spec)
    if len({tuple(x['vals']) for x in g}) != 1:
        out.append(('ERROR', 'br-different-bars', 'stem', 'the two graphs do not show the same counts.', ''))
    if sum(1 for x in g if x['low'] == 0) != 1:
        out.append(('ERROR', 'br-zero', 'stem', 'exactly one graph must start its vertical axis at zero.',
                    str([x['low'] for x in g])))
    if not all(x['labels'] for x in g):
        out.append(('ERROR', 'br-no-labels', 'stem', 'a graph does not print the counts on its bars, so they cannot be '
                    'read exactly.', ''))
    v = g[0]['vals']
    if not (1 <= y1 <= len(v) and 1 <= y2 <= len(v)) or y1 == y2:
        out.append(('ERROR', 'br-years', 'stem', 'the years asked are not two different bars.', '%s, %s' % (y1, y2)))
    elif v[y1 - 1] == v[y2 - 1]:
        out.append(('ERROR', 'br-equal', 'stem', 'the two counts are equal, so the reversed division is also right.', ''))
    for lab, unit, sbs in q.parts():
        if sbs:
            continue
        for i, ans in enumerate(unit.get('answers') or []):
            if (ans.get('credit') or 0) == 0 and not norm(q.render(ans.get('explainError') or '', row)).strip():
                out.append(('ERROR', 'br-no-feedback', lab, 'wrong answer %d has no feedback of its own.' % (i + 1), ''))
    for x in g:
        if x['low'] and min(x['vals']) <= x['low']:
            out.append(('ERROR', 'br-off-scale', 'stem', 'a bar does not reach above the axis start.', ''))
    return out
