"""Is a graph's vertical scale too large, too small, or appropriate for its data? (BEG3 2.3
"Scaling of Graphs"; DIS4 3.4, DBS2 3.5 on a vertical scale that does not start at zero.)

Input is the graph the student sees: a QB line or bar graph in a variable cell, read for its
vertical axis (<minvalue>, <maxvalue>) and its plotted values. The key columns are never read.

The book gives the principle ("check to make sure that the scale represents the data well"); the
cut-offs are ours (BEG 3e 2.3.PCN6, Hala 2026-11-19), set so each version is clearly one kind:
  appropriate  axis from 0 to at most 1.5 times the largest value;
  too large    axis from 0 to at least 3 times the largest value;
  too small    axis starts above 0, at or above half of the smallest value, and at least 40% of the way up
               the axis (2026-11-19 review: starts at 14-30% read as appropriate).
Anything else is "unclear" and an ERROR: the version could be argued either way.

Judged: the keyed choice names the graph's kind and no other choice does; a wrong choice's feedback
("Remember that a scale is too large / too small / appropriate when ...") describes that choice;
the Solution's axis and data ranges match the graph.

Spec: {"topic": "yscale", "graph": "A"}
"""
import re

from .gate_text_common import norm, wording_checks

TOPIC_NAMES = ('yscale',)
FAMILY = {}
WORDS = {'large': 'too large', 'small': 'too small', 'ok': 'appropriate'}


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def read(cell):
    c = str(cell or '')
    v = re.search(r'<vertical>.*?<minvalue>\s*(-?\d+(?:\.\d+)?)\s*</minvalue>\s*<maxvalue>\s*(-?\d+(?:\.\d+)?)\s*</maxvalue>', c, re.S)
    vals = [float(x) for x in re.findall(r'<value>\s*(-?\d+(?:\.\d+)?)\s*</value>', c)]
    if not v or not vals:
        return None
    return float(v.group(1)), float(v.group(2)), vals


def kind(cell):
    r = read(cell)
    if r is None:
        return None, ''
    lo, hi, vals = r
    why = 'axis %g to %g, data %g to %g' % (lo, hi, min(vals), max(vals))
    if lo == 0 and hi <= 1.5 * max(vals):
        return 'ok', why
    if lo == 0 and hi >= 3 * max(vals):
        return 'large', why
    if lo > 0 and lo >= min(vals) / 2 and lo <= min(vals) and lo >= 0.4 * hi:
        return 'small', why
    return 'unclear', why


def _graph(q, row, spec):
    return q.cell(spec.get('set') or next(iter(q.sets)), spec['graph'], row)


def _says(text):
    t = text.lower()
    hits = [k for k, w in WORDS.items() if re.search(r'\bis ' + w + r'\b', t)]
    return hits[0] if len(hits) == 1 else None


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    k, why = kind(_graph(q, row, spec))
    if k is None:
        return [('ERROR', 'ys-no-graph', 'the question\'s graph was not read.', '')]
    out = []
    if k == 'unclear':
        out.append(('ERROR', 'ys-unclear', 'the graph\'s scale is not clearly too large, too small or appropriate.', why))
    for a in unit.get('answers') or []:
        t = norm(q.render(a.get('text') or '', row))
        s = _says(t)
        keyed = (a.get('credit') or 0) >= 100
        if s is None:
            out.append(('ERROR', 'ys-unread', 'a choice does not name one kind of scale.', t))
            continue
        if k != 'unclear' and keyed != (s == k):
            out.append(('ERROR', 'ys-wrong-key', 'the keyed choice does not fit the graph\'s scale.',
                        '%s; "%s" credit %s' % (why, t, a.get('credit'))))
        fb = norm(q.render(a.get('explainError') or '', row)).lower()
        if not keyed:
            m = re.search(r'a scale is (too large|too small|appropriate) when', fb)
            if not m or m.group(1) != WORDS[s]:
                out.append(('ERROR', 'ys-feedback', 'a wrong choice\'s feedback does not explain that choice.', fb[:140]))
    sol = norm(q.render(unit.get('solution') or '', row))
    m = re.search(r'axis runs from (-?\d+(?:\.\d+)?) to (-?\d+(?:\.\d+)?), and the revenues run from (-?\d+(?:\.\d+)?) to (-?\d+(?:\.\d+)?)', sol)
    r = read(_graph(q, row, spec))
    if m and r:
        if [float(x) for x in m.groups()] != [r[0], r[1], min(r[2]), max(r[2])]:
            out.append(('ERROR', 'ys-solution-ranges', 'the Solution\'s ranges differ from the graph.', m.group(0)))
    return out


def check_version(q, row, spec):
    out = list(wording_checks(q, row))
    r = read(_graph(q, row, spec))
    if r and (min(r[2]) < r[0] or max(r[2]) > r[1]):
        out.append(('ERROR', 'ys-off-scale', 'stem', 'a value lies outside the graph\'s axis.', ''))
    return out
