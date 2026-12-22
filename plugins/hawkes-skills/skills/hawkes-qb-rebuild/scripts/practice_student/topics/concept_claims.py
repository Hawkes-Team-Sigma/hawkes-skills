"""Concept choice screens, one keyed choice or select-all (BEG4 1.5 and the like).

Inputs are what the student sees: the stem, the part's question and the choice texts. The key columns are
never used to decide what is right. The spec gives, per part, the claims that are true and false by the
book's definitions, per scenario:
  {"topic": "concept_claims", "parts": [
     {"ask": <regex in the part question>,
      "cases": [{"cue": <regex in stem or question>, "right": [<regex>, ...], "wrong": [<regex>, ...]}],
      "wrong": [<regex false in every scenario>, ...],
      "disputed": [[<regex>, <why the book makes it arguable>], ...]}]}
Checks: exactly one part and one scenario match; each choice matches a claim; a choice is keyed when, and
only when, it is true for THIS scenario; every true claim is offered; no disputed choice is offered;
"Select all" is in the question when, and only when, several choices are keyed.
"""
import re
from .gate_text_common import norm, wording_checks
TOPIC_NAMES = ('concept_claims',)
FAMILY = {}


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def _t(q, s, row):
    t = norm(q.render(s or '', row))
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t)


def _hit(pats, t):
    return any(re.search(p, t, re.I) for p in pats)


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    ask = _t(q, unit.get('questionStatement'), row)
    stem = _t(q, q.d.get('questionHeader') or q.d.get('questionStatement'), row) + ' ' + ask
    parts = [p for p in spec['parts'] if re.search(p['ask'], ask, re.I)]
    if not parts:
        return None
    if len(parts) > 1:
        return [('ERROR', 'cc-part', 'the question matches more than one part of the spec.', ask[:90])]
    p = parts[0]
    cases = [c for c in p['cases'] if re.search(c.get('cue', ''), stem, re.I)]
    if len(cases) != 1:
        return [('ERROR', 'cc-scenario', 'the stem does not match exactly one scenario.', '%d match' % len(cases))]
    c = cases[0]
    out, keyed, seen = [], 0, set()
    if c.get('no_answer'):
        out.append(('ERROR', 'cc-stem', 'the stem does not give what the keyed choice states.', c['no_answer']))
    for a in unit.get('answers') or []:
        t = _t(q, a.get('text'), row)
        full = (a.get('credit') or 0) >= 100
        keyed += full
        for pat, why in p.get('disputed', []):
            if re.search(pat, t, re.I):
                out.append(('ERROR', 'cc-disputed', 'a choice the book makes arguable: ' + why, t[:90]))
        r = [i for i, x in enumerate(c['right']) if re.search(x, t, re.I)]
        w = _hit(c.get('wrong', []) + p.get('wrong', []), t)
        if r and not w:
            seen.update(r)
            if not full:
                out.append(('ERROR', 'cc-right-marked-wrong', 'a true choice is graded wrong.', t[:90]))
        elif w and not r:
            if full:
                out.append(('ERROR', 'cc-wrong-key', 'a false choice is keyed.', t[:90]))
        else:
            out.append(('ERROR', 'cc-unread', 'a choice matches no claim for this scenario, or both.', t[:90]))
    if len(seen) != len(c['right']):
        out.append(('ERROR', 'cc-missing-right', 'a true claim for this scenario is not among the choices.', ask[:60]))
    if ('select all' in ask.lower()) != (keyed > 1):
        out.append(('ERROR', 'cc-select-all', '"Select all" and the number of keyed choices disagree.', str(keyed)))
    return out


def check_version(q, row, spec):
    return list(wording_checks(q, row))
