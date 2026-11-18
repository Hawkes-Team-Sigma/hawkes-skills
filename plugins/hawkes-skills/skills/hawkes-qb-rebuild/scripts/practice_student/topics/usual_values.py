"""Usual and unusual values from the Empirical Rule (DIS 4e 4.2 and 4.3).

The book (DIS 4e 4.2, Empirical Rule): for bell-shaped data about 95% of the data lie
within 2 standard deviations of the mean; "a deviation of more than two sigma from the
mean is to be expected about once in every twenty observations". The questions call a
value unusual when it falls outside mean +/- 2 standard deviations, that is when its
z-score (DIS 4e 4.3: z = (x - mu) / sigma) is below -2 or above 2. DIS 4e Chapter 4 has no
separate definition of "unusual"; a value ON the boundary is reported, never judged.

Topics (spec "topic"):
  er_usual_range  {"mu": "C", "sd": "D"}
      free response: the minimum and the maximum of the range of usual observations,
      mu - 2 sigma and mu + 2 sigma. Wrong answers: one or three standard deviations,
      the other end of the range.
      multiple choice: "Would it be unusual to have X?" Each choice says unusual or not
      unusual, and inside or outside the range; read from its words.
  z_usual         {"mu": "C", "sd": "D"}
      free response: the z-score of the value the screen names (read from the screen),
      rounded to two places. Wrong answers: the sign reversed, not dividing by sigma,
      x - mu / sigma (order of operations), dividing by the variance.
      multiple choice: "Would it be unusual ...?" Each choice says unusual or not and
      where z is (between -2 and 2, less than -2, greater than 2).
"""
import re
from decimal import Decimal

from qrender import round_half_up
from .gate_text_common import norm, dec, wording_checks

TOPIC_NAMES = ('er_usual_range', 'z_usual')
FAMILY = {'lo': 'minimum of the range of usual observations', 'hi': 'maximum of the range of usual observations',
          'z': 'z-score'}


def family_of_text(question, prefix):
    t = (question + ' ' + prefix).lower()
    if 'z-score' in t or 'z -score' in t:
        return 'z'
    if 'minimum' in t:
        return 'lo'
    if 'maximum' in t:
        return 'hi'
    return None


def _get(q, row, spec, key):
    sn = spec.get('set') or next(iter(q.sets))
    return dec(q.cell(sn, spec[key], row))


def _musd(q, row, spec):
    return _get(q, row, spec, 'mu'), _get(q, row, spec, 'sd')


def _item(fam, kind, value, label, fb=False):
    return {'family': fam, 'kind': kind, 'value': value, 'label': label, 'tags': set(), 'feedback_expected': fb}


def quantities(q, row, spec):
    mu, sd = _musd(q, row, spec)
    Q = {}
    if spec.get('topic') == 'er_usual_range':
        Q['lo2'] = _item('lo', 'right', mu - 2 * sd, 'the mean minus two standard deviations')
        Q['lo1'] = _item('lo', 'wrong', mu - sd, 'one standard deviation in place of two', True)
        Q['lo3'] = _item('lo', 'wrong', mu - 3 * sd, 'three standard deviations in place of two', True)
        Q['lo_hi'] = _item('lo', 'wrong', mu + 2 * sd, 'the maximum in place of the minimum', True)
        Q['hi2'] = _item('hi', 'right', mu + 2 * sd, 'the mean plus two standard deviations')
        Q['hi1'] = _item('hi', 'wrong', mu + sd, 'one standard deviation in place of two', True)
        Q['hi3'] = _item('hi', 'wrong', mu + 3 * sd, 'three standard deviations in place of two', True)
        Q['hi_lo'] = _item('hi', 'wrong', mu - 2 * sd, 'the minimum in place of the maximum', True)
    return Q


def _screen_x(q, row, unit):
    t = norm(q.render(unit.get('questionStatement') or '', row))
    m = re.search(r'z-score of (-?\d+(?:\.\d+)?)', t) or re.search(r'to have (-?\d+(?:\.\d+)?)', t)
    return Decimal(m.group(1)) if m else None


def extra(q, row, spec, unit):
    if spec.get('topic') != 'z_usual':
        return {}
    x = _screen_x(q, row, unit)
    if x is None:
        return {}
    mu, sd = _musd(q, row, spec)
    z = (x - mu) / sd
    return {
        'z': _item('z', 'right', z, 'the z-score (x - mu) / sigma'),
        'z_sign': _item('z', 'wrong', -z, 'the z-score with the sign reversed', True),
        'z_nodiv': _item('z', 'wrong', x - mu, 'x - mu without dividing by sigma', True),
        'z_order': _item('z', 'wrong', x - mu / sd, 'x - mu / sigma (order of operations)', True),
        'z_var': _item('z', 'wrong', (x - mu) / (sd * sd), 'dividing by the variance in place of sigma'),
    }


# --- multiple choice ------------------------------------------------------------------------

def _claims(t):
    """(unusual?, place) a choice or feedback states. place is 'inside'/'outside' for the
    range, or 'between'/'below'/'above' for z."""
    tl = t.lower()
    u = None
    if re.search(r'would not be unusual', tl):
        u = False
    elif re.search(r'would be unusual', tl):
        u = True
    place = None
    if re.search(r'falls? outside', tl):
        place = 'outside'
    elif re.search(r'falls? inside', tl):
        place = 'inside'
    elif re.search(r'between -2 and 2|falls? between', tl):
        place = 'between'
    elif re.search(r'less than -2', tl):
        place = 'below'
    elif re.search(r'greater than 2', tl):
        place = 'above'
    return u, place


def _truth(q, row, spec, unit):
    """(x, unusual?, true place(s), boundary?) for the value this screen asks about."""
    mu, sd = _musd(q, row, spec)
    t = norm(q.render(unit.get('questionStatement') or '', row))
    m = re.search(r'to have (-?\d+(?:\.\d+)?)', t)
    if not m:
        return None
    x = Decimal(m.group(1))
    lo, hi = mu - 2 * sd, mu + 2 * sd
    z = (x - mu) / sd
    boundary = x in (lo, hi)
    unusual = x < lo or x > hi
    places = {'outside' if unusual else 'inside'}
    places.add('below' if z < -2 else 'above' if z > 2 else 'between')
    zr = round_half_up(z, 2)
    if (zr < -2 or zr > 2) != unusual or abs(zr) == 2:
        boundary = True
    return x, unusual, places, boundary, z, lo, hi


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    tr = _truth(q, row, spec, unit)
    if tr is None:
        return [('NOTE', 'usual-unread', 'the screen does not say "to have X"; not judged.')]
    x, unusual, places, boundary, z, lo, hi = tr
    ex = 'x = %s, z = %s, range %s to %s' % (x, round_half_up(z, 4), lo, hi)
    out = []
    if boundary:
        out.append(('ERROR', 'usual-boundary', 'the value is on the edge of the range (or z rounds to the other side of '
                    '2), so usual or unusual is not settled.', ex))
    for i, a in enumerate(unit.get('answers') or []):
        t = norm(q.render(a.get('text') or '', row))
        u, place = _claims(t)
        nums = [Decimal(n) for n in re.findall(r'value (-?\d+(?:\.\d+)?)', t)]
        if any(n != x for n in nums):
            out.append(('ERROR', 'usual-choice-value', 'a choice names a different value from the question.', '%s: "%s"' % (ex, t)))
        if u is None or place is None:
            out.append(('NOTE', 'usual-choice-unread', 'a choice was not read.', '"%s"' % t))
            continue
        true = (u == unusual) and (place in places)
        keyed = (a.get('credit') or 0) >= 100
        if true != keyed:
            out.append(('ERROR', 'usual-wrong-credit', 'a true choice gets no credit or a false choice gets full credit.',
                        '%s; "%s" is %s, credit %s' % (ex, t, true, a.get('credit'))))
        fb = norm(q.render(a.get('explainError') or '', row))
        if fb:
            fnums = [Decimal(n) for n in re.findall(r'value (-?\d+(?:\.\d+)?)', fb)]
            if any(n != x for n in fnums):
                out.append(('ERROR', 'usual-feedback-value', 'a feedback names a different value from the question.', '%s: "%s"' % (ex, fb)))
            fu, fplace = _claims(fb)
            # "you failed to notice X falls outside" states a fact; "misinterpreted what it means for X to fall
            # inside" repeats the choice's own claim, which is the true one when that feedback is used
            if fplace is not None and fplace not in places and 'misinterpreted' not in fb:
                out.append(('ERROR', 'usual-feedback-fact', 'a feedback states the wrong place for the value.', '%s: "%s"' % (ex, fb)))
            if 'misinterpreted' in fb and fplace is not None and fplace not in places:
                out.append(('ERROR', 'usual-feedback-fact', 'a "misinterpreted" feedback is attached to a choice whose place is false.',
                            '%s: "%s"' % (ex, fb)))
    return out


# --- version checks ----------------------------------------------------------------------------

FEEDBACK_WORDS = {'lo1': 'one standard deviation', 'hi1': 'one standard deviation', 'lo3': 'three standard deviations',
                  'hi3': 'three standard deviations', 'lo_hi': 'maximum', 'hi_lo': 'minimum', 'z_sign': 'sign error',
                  'z_nodiv': 'divide by the standard deviation', 'z_order': 'order of operations'}


def _stored_wrong(q, row, spec, unit, lab):
    """Each stored wrong answer is a named misconception, and its feedback names that one."""
    from qrender import boxes, settings, accepts
    out = []
    t = norm(q.render(unit.get('questionStatement') or '', row))
    fam = family_of_text(t, '')
    Q = dict(quantities(q, row, spec))
    Q.update(extra(q, row, spec, unit))
    for i, a in enumerate(unit.get('answers') or []):
        if (a.get('credit') or 0) >= 100:
            continue
        v = q.value(boxes(a)[0], row)
        da, tol = settings(unit, a)
        hits = [n for n, it in Q.items() if it['family'] == fam and it['kind'] == 'wrong' and accepts(it['value'], v, da, tol)]
        fb = norm(q.render(a.get('explainError') or '', row))
        if not hits:
            out.append(('WARN', 'stored-wrong-unknown', lab, 'a stored wrong answer matches none of the known mistakes.',
                        '%s ("%s")' % (v, fb[:90])))
            continue
        if not any(FEEDBACK_WORDS.get(n, '~') in fb for n in hits):
            out.append(('ERROR', 'stored-wrong-feedback', lab, 'a stored wrong answer\'s feedback names a different mistake.',
                        '%s is %s; feedback "%s"' % (v, ' / '.join(Q[n]['label'] for n in hits), fb[:120])))
    return out


def check_version(q, row, spec):
    out = list(wording_checks(q, row))
    mu, sd = _musd(q, row, spec)
    lo, hi = mu - 2 * sd, mu + 2 * sd
    for lab, unit, sbs in q.parts():
        if unit.get('answerType') == 'freeResponse':
            out += _stored_wrong(q, row, spec, unit, lab)
        sol = norm(q.render(unit.get('solution') or '', row))
        if spec.get('topic') == 'er_usual_range':
            calcs = list(re.finditer(r'(-?\d+(?:\.\d+)?) ([-+]) 2 \( ?(-?\d+(?:\.\d+)?) ?\) = (-?\d+(?:\.\d+)?)', sol))
            if unit.get('answerType') == 'freeResponse' and not calcs:
                out.append(('WARN', 'range-solution-unread', lab + ' solution', 'the worked calculation was not found.'))
            for m in calcs:
                a, op, b, r = Decimal(m.group(1)), m.group(2), Decimal(m.group(3)), Decimal(m.group(4))
                want = a - 2 * b if op == '-' else a + 2 * b
                if a != mu or b != sd or r != want:
                    out.append(('ERROR', 'range-solution', lab + ' solution', 'the worked calculation does not match the data.',
                                m.group(0)))
            m = re.search(r'from (-?\d+(?:\.\d+)?) to (-?\d+(?:\.\d+)?)', sol)
            if m and (Decimal(m.group(1)), Decimal(m.group(2))) != (lo, hi):
                out.append(('ERROR', 'range-solution', lab + ' solution', 'states the wrong range.',
                            '%s, should be %s to %s' % (m.group(0), lo, hi)))
            if unit.get('answerType') == 'multipleChoice':
                tr = _truth(q, row, spec, unit)
                if tr:
                    x, unusual = tr[0], tr[1]
                    said = re.search(r'it would (not )?be unusual', sol.split('Since')[-1])
                    if said and (said.group(1) is None) != unusual:
                        out.append(('ERROR', 'usual-solution', lab + ' solution', 'concludes the wrong answer.',
                                    'x = %s, range %s to %s' % (x, lo, hi)))
        else:
            # the renderer shows the fraction as "( 70 - 78.6 6.1 )": numerator, then denominator
            found = 0
            for m in re.finditer(r'z = \( ?(-?\d+(?:\.\d+)?) - (-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?) ?\) ≈ (-?\d+(?:\.\d+)?)', sol):
                found += 1
                x, mm, s, r = map(Decimal, m.groups())
                if x != _screen_x(q, row, unit) or mm != mu or s != sd or r != round_half_up((x - mu) / sd, 2):
                    out.append(('ERROR', 'z-solution', lab + ' solution', 'the worked z-score does not match the data.', m.group(0)))
            if unit.get('answerType') == 'freeResponse' and not found:
                out.append(('WARN', 'z-solution-unread', lab + ' solution', 'the worked z-score was not found.'))
            if unit.get('answerType') == 'multipleChoice':
                tr = _truth(q, row, spec, unit)
                if tr:
                    x, unusual, places, boundary, z = tr[:5]
                    m = re.search(r'z-score of (-?\d+(?:\.\d+)?) (falls between|is greater than|is less than)', sol)
                    if m:
                        if Decimal(m.group(1)) != round_half_up(z, 2):
                            out.append(('ERROR', 'z-solution', lab + ' solution', 'quotes a z-score that is not this value\'s.',
                                        '%s, z = %s' % (m.group(1), round_half_up(z, 2))))
                        pl = {'falls between': 'between', 'is greater than': 'above', 'is less than': 'below'}[m.group(2)]
                        if pl not in places:
                            out.append(('ERROR', 'z-solution', lab + ' solution', 'places the z-score on the wrong side of 2.',
                                        'z = %s' % round_half_up(z, 2)))
                    said = re.search(r'Therefore, it would (not )?be unusual', sol)
                    if said and (said.group(1) is None) != unusual:
                        out.append(('ERROR', 'usual-solution', lab + ' solution', 'concludes the wrong answer.', 'z = %s' % round_half_up(z, 2)))
    return out
