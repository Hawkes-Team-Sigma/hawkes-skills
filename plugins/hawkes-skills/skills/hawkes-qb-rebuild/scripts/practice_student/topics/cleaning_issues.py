"""Data-cleaning issues in a described data set, and the effect of one (BEG4 1.4.TB14, data wrangling).

Inputs are what the student sees: the stem (the data set described in words) and each part's question
and choice texts. Key columns are never read. The spec gives, for each kind of issue the book's
cleaning step fixes, its name as the choices write it, cue phrases that show it in a description, the
phrases that show which issue Part 2's question names (part2_cues), and the effect a correct Part 2 choice states.

  Part 1 (choices are lists of issue names joined with "and"): the issues found from the cues must be
         exactly the keyed list; every wrong list must differ from it; a wrong list's feedback must
         open "Remember that" and name an issue the list adds (one not in the data).
  Part 2 (the question names one thing in the data, never the issue's term, so it does not give
         Part 1 away; the spec's part2_cues tell which issue that thing is): the keyed choice must be that issue's effect, every wrong
         choice another issue's effect, none repeated; a wrong choice's feedback names the issue
         whose effect it states.

Spec: {"topic": "cleaning_issues", "issues": {"E": {"name": "errors", "cues": [...],
        "part2_cues": ["age entered"], "effect": "...", "feedback_word": "error"}, ...}}
"""
import re

from .gate_text_common import norm, wording_checks

TOPIC_NAMES = ('cleaning_issues',)
FAMILY = {}


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def _low(t):
    return norm(t).lower().replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')


def _stem(q, row):
    return _low(q.render(q.d.get('questionHeader') or q.d.get('questionStatement') or '', row))


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    iss = spec['issues']
    stem = _stem(q, row)
    qtext = _low(q.render(unit.get('questionStatement') or '', row))
    answers = unit.get('answers') or []
    texts = [_low(q.render(a.get('text') or '', row)).rstrip('.') for a in answers]
    keyed = [i for i, a in enumerate(answers) if (a.get('credit') or 0) >= 100]
    out = []
    if len(keyed) != 1:
        return [('ERROR', 'ci-keys', 'the screen does not have exactly one keyed choice.', '')]
    names = {c: d['name'].lower() for c, d in iss.items()}

    def as_set(t):
        parts = [p.strip() for p in t.split(' and ')]
        inv = {v: k for k, v in names.items()}
        return frozenset(inv[p] for p in parts) if all(p in inv for p in parts) else None

    sets = [as_set(t) for t in texts]
    if all(s is not None for s in sets):          # Part 1
        found = frozenset(c for c, d in iss.items() if any(cue.lower() in stem for cue in d['cues']))
        if sets[keyed[0]] != found:
            out.append(('ERROR', 'ci-wrong-key', 'the keyed issues are not the issues the data show.',
                        'keyed %s, data show %s' % (sorted(sets[keyed[0]]), sorted(found))))
        for i, s in enumerate(sets):
            if i == keyed[0]:
                continue
            if s == found:
                out.append(('ERROR', 'ci-second-right', 'a wrong choice lists exactly the issues the data show.', texts[i]))
            fb = _low(q.render(answers[i].get('explainError') or '', row))
            added = [c for c in s if c not in found]
            if not fb.startswith('remember that') or not any(iss[c]['feedback_word'] in fb for c in added):
                out.append(('ERROR', 'ci-feedback', 'a wrong choice\'s feedback does not name an issue it adds.', fb[:90]))
        if len(set(sets)) != len(sets):
            out.append(('ERROR', 'ci-repeat', 'two choices list the same issues.', ''))
        return out
    # Part 2
    asked = [c for c, d in iss.items() if any(x.lower() in qtext for x in d['part2_cues'])]
    if len(asked) != 1:
        return [('ERROR', 'ci-part2-ask', 'the question does not name exactly one issue.', qtext[:90])]
    eff = {c: d['effect'].lower().rstrip('.') for c, d in iss.items()}
    inv = {v: k for k, v in eff.items()}
    codes = [inv.get(t) for t in texts]
    if any(c is None for c in codes):
        return None
    if codes[keyed[0]] != asked[0]:
        out.append(('ERROR', 'ci-wrong-key', 'the keyed effect is not the effect of the issue asked about.',
                    'asked %s, keyed effect of %s' % (asked[0], codes[keyed[0]])))
    if len(set(codes)) != len(codes):
        out.append(('ERROR', 'ci-repeat', 'an effect is offered twice.', ''))
    for i, c in enumerate(codes):
        if i == keyed[0]:
            continue
        fb = _low(q.render(answers[i].get('explainError') or '', row))
        if not fb.startswith('remember that') or iss[c]['feedback_word'] not in fb:
            out.append(('ERROR', 'ci-feedback', 'a wrong effect\'s feedback does not name the issue it belongs to.', fb[:90]))
    return out


def check_version(q, row, spec):
    return list(wording_checks(q, row))
