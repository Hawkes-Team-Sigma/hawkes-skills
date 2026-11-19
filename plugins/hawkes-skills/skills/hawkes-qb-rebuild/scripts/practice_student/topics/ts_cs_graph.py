"""Time-series graph or cross-sectional graph (BEG3 2.3; DBS2 2.4, DIS4 2.5 as data).

Input is the graph the student sees: a QB bar graph in a variable cell in the question,
read from its horizontal axis title and category labels. The key columns are never read.

The book (BEG3 2.3): "A time-series graph is a line graph that is used to display a variable
whose values change over time. A cross-sectional graph displays information collected at only
one point in time." (Exercise 3 calls a bar graph of a value for each of five years a
time-series graph, so the kind of graph is decided by the horizontal axis, not by bars or lines.)

A graph is time-series when its horizontal axis is a time unit (Year, Month, Quarter, Week,
Day) or its category labels are all years or month names; cross-sectional otherwise.

Judged screens:
  "time-series graph or a cross-sectional graph" -> the keyed choice names the graph's kind;
  "values ... change over time" (Yes/No)          -> Yes for time-series, No for cross-sectional.
A wrong choice's feedback that says "values change over time" or "one point in time" must fit
the graph.

Spec: {"topic": "ts_cs_graph", "graph": "C"}   the column holding the question's graph
"""
import re

from .gate_text_common import norm, wording_checks

TOPIC_NAMES = ('ts_cs_graph',)
FAMILY = {}
TIME_UNITS = ('year', 'month', 'quarter', 'week', 'day')
MONTHS = ('jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec')


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def _cdata(s):
    return re.sub(r'<!\[CDATA\[(.*?)\]\]>', r'\1', re.sub(r'</?script[^>]*>', '', s or ''), flags=re.S).strip()


def axis(cell):
    c = str(cell or '')
    h = re.search(r'<horizontal>(.*?)</horizontal>', c, re.S)
    if not h:
        return None
    cap = _cdata((re.search(r'<axiscaption>(.*?)</axiscaption>', h.group(1), re.S) or [None, ''])[1])
    labs = [_cdata(x) for x in re.findall(r'<label>(.*?)</label>', h.group(1), re.S)]
    return cap, labs


def kind(cell):
    a = axis(cell)
    if a is None:
        return None
    cap, labs = a
    if cap.lower() in TIME_UNITS:
        return 'time-series'
    if labs and all(re.fullmatch(r'(19|20)\d\d', x) for x in labs):
        return 'time-series'
    if labs and all(x.lower()[:3] in MONTHS for x in labs):
        return 'time-series'
    return 'cross-sectional'


def _graph(q, row, spec):
    return q.cell(spec.get('set') or next(iter(q.sets)), spec['graph'], row)


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    full = norm(q.render(unit.get('questionStatement') or unit.get('instruction') or '', row)).lower()
    # judge by the screen's own question (its last sentence ending in "?"), not by the restated
    # header above it, which names both kinds of graph on every screen
    qs = re.findall(r'[^.?!]*\?', full)
    prompt = qs[-1] if qs else full
    k = kind(_graph(q, row, spec))
    if k is None:
        return [('ERROR', 'tc-no-graph', 'the question\'s graph was not read.', '')]
    out = []
    answers = unit.get('answers') or []
    texts = [norm(q.render(a.get('text') or '', row)).lower() for a in answers]
    if 'time-series graph or a cross-sectional graph' in prompt or 'cross-sectional graph or a time-series graph' in prompt:
        want = lambda t: t.startswith(k)
    elif 'change over time' in prompt:
        want = lambda t: t.startswith('yes' if k == 'time-series' else 'no')
    else:
        return None
    for a, t in zip(answers, texts):
        keyed = (a.get('credit') or 0) >= 100
        if keyed != want(t):
            out.append(('ERROR', 'tc-wrong-key', 'the keyed choice does not fit the graph.',
                        'graph is %s; "%s" credit %s' % (k, t, a.get('credit'))))
        fb = norm(q.render(a.get('explainError') or '', row)).lower()
        if not keyed and fb:
            says_ts = 'its values change over time' in fb
            says_cs = 'from one point in time' in fb
            if (says_ts and k != 'time-series') or (says_cs and k != 'cross-sectional'):
                out.append(('ERROR', 'tc-feedback', 'a feedback describes the other kind of graph.', fb[:160]))
    if sum(1 for a in answers if (a.get('credit') or 0) >= 100) != 1:
        out.append(('ERROR', 'tc-keys', 'the screen does not have exactly one keyed choice.', ''))
    return out


def check_version(q, row, spec):
    out = list(wording_checks(q, row))
    c = str(_graph(q, row, spec) or '')
    vals = [float(v) for v in re.findall(r'<value>\s*(-?\d+(?:\.\d+)?)\s*</value>', c)]
    m = re.search(r'<vertical>.*?<minvalue>\s*(-?\d+(?:\.\d+)?)\s*</minvalue>\s*<maxvalue>\s*(-?\d+(?:\.\d+)?)\s*</maxvalue>', c, re.S)
    if not vals:
        out.append(('ERROR', 'tc-no-bars', 'stem', 'the graph has no bars.', ''))
    elif m and (min(vals) < float(m.group(1)) or max(vals) > float(m.group(2))):
        out.append(('ERROR', 'tc-off-scale', 'stem', 'a bar lies outside its graph\'s axis.', '%s to %s' % m.groups()))
    a = axis(c)
    if a and len(a[1]) != len(vals):
        out.append(('ERROR', 'tc-labels', 'stem', 'the number of category labels differs from the number of bars.',
                    '%d labels, %d bars' % (len(a[1]), len(vals))))
    return out
