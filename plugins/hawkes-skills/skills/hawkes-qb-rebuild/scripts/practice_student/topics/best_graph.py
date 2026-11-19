"""Which graph best depicts the data without misrepresenting it? (BEG3 2.3 "Scaling of Graphs";
DIS4 3.4 / DBS2 3.5 misleading graphs; DIS 3e 3.5.5.)

Inputs are what the student sees: the data table in the question (its value column, read from the
table's <mn> cells, years in the first column) and each choice, a QB line or bar graph in a
variable cell, read for its vertical axis and plotted values. The key columns are never read.

A choice graph is judged on two things:
  scale    by the yscale rule (BEG 3e 2.3.PCN6, Hala 2026-11-19): appropriate 0 to at most 1.5 x the
           largest value; too large 0 to at least 3 x it; too small starts above 0, at or above half
           of the smallest value; anything else is unclear (ERROR);
  plotted  every plotted value equals the table's value, in order.
The keyed choice must be the only graph that is both appropriate and plotted right, and every
wrong graph must have exactly one fault. A wrong choice's feedback must name its graph's fault
("too small", "too large", or "plotted" for the misplotted graph).

Spec: {"topic": "best_graph", "table": "H"}   the column holding the question's data table
"""
import re

from .gate_text_common import norm, wording_checks
from .yscale import kind as scale_kind, read as read_graph

TOPIC_NAMES = ('best_graph',)
FAMILY = {}
REF = re.compile(r'@Variable\.(\w+)\[([A-Z]+)\]')
WORDS = {'large': 'too large', 'small': 'too small', 'plot': 'plotted'}


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def table_values(cell):
    rows = re.findall(r'<tr>(.*?)</tr>', str(cell or ''), re.S)
    out = []
    for r in rows:
        cells = re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)
        if len(cells) >= 2:
            m = re.search(r'<mn>\s*(-?\d+(?:\.\d+)?)\s*</mn>', cells[-1])
            if m:
                out.append(float(m.group(1)))
    return out


def judge(cell, data):
    k, why = scale_kind(cell)
    r = read_graph(cell)
    plotted = r is not None and len(r[2]) == len(data) and all(abs(a - b) < 1e-9 for a, b in zip(r[2], data))
    faults = []
    if k in ('large', 'small'):
        faults.append(k)
    if not plotted:
        faults.append('plot')
    return k, plotted, faults, why


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    data = table_values(q.cell(spec.get('set') or next(iter(q.sets)), spec['table'], row))
    if not data:
        return [('ERROR', 'bg-no-table', 'the question\'s data table was not read.', '')]
    out, best = [], []
    for a in unit.get('answers') or []:
        refs = REF.findall(a.get('text') or '')
        if len(refs) != 1:
            return None
        cell = q.cell(refs[0][0], refs[0][1], row)
        if read_graph(cell) is None:
            return None
        k, plotted, faults, why = judge(cell, data)
        keyed = (a.get('credit') or 0) >= 100
        if k == 'unclear':
            out.append(('ERROR', 'bg-unclear', 'a graph\'s scale is not clearly too large, too small or appropriate.', why))
        if not faults and k == 'ok':
            best.append(a)
        if keyed and faults:
            out.append(('ERROR', 'bg-wrong-key', 'the keyed graph misrepresents the data.', '%s; faults %s' % (why, faults)))
        if not keyed:
            if not faults:
                out.append(('ERROR', 'bg-second-right', 'a graph marked wrong depicts the data correctly.', why))
            elif len(faults) > 1:
                out.append(('ERROR', 'bg-two-faults', 'a wrong graph has more than one fault.', '%s; %s' % (why, faults)))
            fb = norm(q.render(a.get('explainError') or '', row)).lower()
            said = [f for f, w in WORDS.items() if w in fb]
            if faults and said != faults[:1]:
                out.append(('ERROR', 'bg-feedback', 'a wrong choice\'s feedback does not name its graph\'s fault.',
                            'fault %s, feedback names %s' % (faults, said)))
    if len(best) != 1:
        out.append(('ERROR', 'bg-best', 'the screen does not have exactly one graph that depicts the data correctly.',
                    '%d found' % len(best)))
    if sum(1 for a in unit.get('answers') or [] if (a.get('credit') or 0) >= 100) != 1:
        out.append(('ERROR', 'bg-keys', 'the screen does not have exactly one keyed choice.', ''))
    sol = norm(q.render(unit.get('solution') or '', row))
    m = re.search(r'prices in the table run from (-?\d+(?:\.\d+)?) to (-?\d+(?:\.\d+)?)', sol)
    if m and [float(x) for x in m.groups()] != [min(data), max(data)]:
        out.append(('ERROR', 'bg-solution-range', 'the Solution\'s range of the data differs from the table.', m.group(0)))
    return out


def check_version(q, row, spec):
    out = list(wording_checks(q, row))
    data = table_values(q.cell(spec.get('set') or next(iter(q.sets)), spec['table'], row))
    for lab, unit, sbs in q.parts():
        for a in unit.get('answers') or []:
            refs = REF.findall(a.get('text') or '')
            if len(refs) != 1:
                continue
            r = read_graph(q.cell(refs[0][0], refs[0][1], row))
            if r and (min(r[2]) < r[0] or max(r[2]) > r[1]):
                out.append(('ERROR', 'bg-off-scale', lab, 'a plotted value lies outside its graph\'s axis.',
                            'axis %g to %g' % (r[0], r[1])))
    if data and len(set(data)) == 1:
        out.append(('WARN', 'bg-flat', 'stem', 'every value in the table is the same.', ''))
    return out
