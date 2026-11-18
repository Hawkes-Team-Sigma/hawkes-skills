"""Shared helpers for the content-gate topic modules (uniform_cont, complement_rule,
residual_line). Not a topic itself: it defines no TOPIC_NAMES.

  D(x)                 exact Decimal from a cell or a number
  render_safe(q, s, row)  student-facing text with every number kept apart: the shared
                       renderer joins a fraction's numerator and denominator ("20-820-2")
                       and drops text after a "<" sign, so number checks use this one
  numbers(text)        every number in a text, as a Decimal (absolute value)
  is_half(v, dp)       the exact value lies on a rounding boundary at dp places
  answer_findings(q, row)  for every free-response screen: two wrong answers with the same
                       graded value but different feedback, and a wrong answer that grades
                       the same as the key
  genfb_findings(q)    a screen whose general feedback lists no areas to check
  stray_numbers(text, allowed)  numbers in a Solution that no legitimate step produces
"""
import html as _html
import re
from decimal import Decimal, getcontext, ROUND_HALF_UP

from qrender import settings, boxes, round_half_up, html_to_text

getcontext().prec = 40


def D(x):
    if isinstance(x, Decimal):
        return x
    s = str(x).replace('{,}', '').replace(',', '').replace('−', '-').replace('{', '').replace('}', '')
    s = s.replace('\\minus', '-').strip()
    return Decimal(s)


def cell(q, row, spec, key):
    sn = spec.get('set') or next(iter(q.sets))
    return q.cell(sn, spec[key], row)


def dcell(q, row, spec, key):
    return D(cell(q, row, spec, key))


def _mathml_spaced(m):
    m = re.sub(r'</mrow>\s*<mrow>', ' / ', m)
    m = re.sub(r'<mfrac>', ' ( ', m)
    m = re.sub(r'</mfrac>', ' ) ', m)
    m = re.sub(r'<msqrt>', ' sqrt( ', m)
    m = re.sub(r'</msqrt>', ' ) ', m)
    m = re.sub(r'<[^>]+>', ' ', m)
    m = _html.unescape(m).replace('&lt;', '<').replace('&gt;', '>')
    return re.sub(r'\s+', ' ', m.replace('\xa0', ' ')).strip()


def render_safe(q, s, row):
    if not s:
        return ''
    miss = []

    def ex(mo):
        e = q.expr.get(int(mo.group(1)))
        if e is None:
            return ' █ '
        m = e.get('mathml') or ''
        if not m:
            return ' ' + q._sub_vars(e.get('value') or '', row, miss) + ' '
        t = _mathml_spaced(q._sub_vars(m, row, miss))
        return ' ' + t.replace('<', ' LT ').replace('>', ' GT ') + ' '
    s = re.sub(r'@Expression\[(\d+)\]', ex, str(s))
    s = q._sub_vars(s, row, miss)
    t = html_to_text(s)
    return t.replace(' LT ', ' < ').replace(' GT ', ' > ')


NUM = re.compile(r'(?<![\w.])\d[\d,]*(?:\.\d+)?')


def numbers(text):
    out = []
    for m in NUM.finditer(text.replace('{,}', ',')):
        try:
            out.append(Decimal(m.group(0).replace(',', '')))
        except Exception:
            pass
    return out


def is_half(v, dp):
    v = abs(D(v)) * (Decimal(10) ** dp)
    return v - int(v) == Decimal('0.5')


def stray_numbers(text, allowed):
    allowed = {abs(D(a)).normalize() for a in allowed}
    return sorted({n for n in numbers(text) if n.normalize() not in allowed})


def _fb_key(t):
    return re.sub(r'\s+', ' ', t or '').strip().lower()


def answer_findings(q, row):
    out = []
    for lab, unit, sbs in q.parts():
        if unit.get('answerType') != 'freeResponse':
            continue
        ans = unit.get('answers') or []
        key = [a for a in ans if (a.get('credit') or 0) >= 100]
        if not key:
            continue
        da_k, _ = settings(unit, key[0])
        kv = [q.value(b, row) for b in boxes(key[0])]
        seen = {}
        for i, a in enumerate(ans):
            if (a.get('credit') or 0) >= 100:
                continue
            da, tol = settings(unit, a)
            vals = [q.value(b, row) for b in boxes(a)]
            if any(v is None for v in vals):
                continue
            g = tuple(round_half_up(v, max(da, 0)) for v in vals)
            gk = tuple(round_half_up(v, max(da_k, 0)) for v in kv if v is not None)
            if g == gk:
                out.append(('ERROR', 'wrong-equals-key', lab, 'wrong answer %d has the same graded value as the key, '
                            'so Learn cannot tell them apart.' % (i + 1), ', '.join(map(str, g))))
            fb = _fb_key(q.render(a.get('explainError') or '', row))
            if g in seen and seen[g][1] != fb:
                out.append(('ERROR', 'dup-wrong-value', lab, 'wrong answers %d and %d have the same value but '
                            'different feedback, so one feedback can never show.' % (seen[g][0] + 1, i + 1),
                            ', '.join(map(str, g))))
            elif g not in seen:
                seen[g] = (i, fb)
    return out


def genfb_findings(q):
    out = []
    for lab, unit, sbs in q.parts():
        if sbs:
            continue
        g = unit.get('explainError') or ''
        wrong = [a for a in unit.get('answers') or [] if (a.get('credit') or 0) < 100]
        if unit.get('answerType') == 'multipleChoice' and wrong and all((a.get('explainError') or '').strip()
                                                                       for a in wrong):
            # house rule (validate_format_b check_gee_filler): this GEE never triggers, so its body is
            # one safety-net sentence, not a list
            continue
        if not g.strip():
            out.append(('WARN', 'genfb-missing', lab, 'the part has no general feedback.'))
        elif not re.search(r'<li\b|•|&bull;', g):
            out.append(('WARN', 'genfb-no-areas', lab, 'the general feedback lists no areas or steps to check '
                        '(no bulleted list), so a student who misses gets no direction.'))
    return out


def rq(v, dp):
    return round_half_up(v, dp)
