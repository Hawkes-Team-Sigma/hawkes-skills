"""Complete-the-statement vocabulary drills (BEG4 1.3.TB8,14, 1.4.TB2,4,7,10, 1.5.TB17-20 and the like).

Inputs are what the student sees: the statement (the stem, with the version's words filled in) and the
choice texts. The key columns are never read. The spec gives, for each term in the drill, the cue phrases
of its book definition: words that appear when a statement describes that term and not when it describes
another. The judge reads the statement, finds the one term whose cues it carries, and checks the screen:

  * exactly one term's cues are in the statement (otherwise the statement is ambiguous or unreadable);
  * the keyed choice is that term, and it is the only keyed choice;
  * every wrong choice is another term of the drill, none repeated;
  * a wrong choice's feedback names its own term ("Remember that big data ...") and no other term
    (rule C10: feedback never points at another choice).

Spec: {"topic": "vocab_definition",
       "terms": {"big data": ["traditional tools", "volume, variety"], ...}}
Cues are matched case-insensitively on the rendered text.
"feedback_names_own": false (default true) for a question whose feedback depends on the version's key
(1.4.TB16,18: anonymous or confidential); then only the "Remember that" opening is checked.
"""
import re

from .gate_text_common import norm, wording_checks

TOPIC_NAMES = ('vocab_definition',)
FAMILY = {}


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def _low(t):
    return norm(t).lower().replace('\u2019', "'")


def matched_terms(text, terms):
    t = _low(text)
    return [term for term, cues in terms.items() if any(c.lower() in t for c in cues)]


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    terms = spec['terms']
    stem = q.render(unit.get('questionStatement') or '', row)
    out = []
    hit = matched_terms(stem, terms)
    if len(hit) != 1:
        out.append(('ERROR', 'vocab-statement', 'the statement does not describe exactly one term of the drill.',
                    'terms whose cues appear: %s' % (hit or 'none')))
    answers = unit.get('answers') or []
    keyed = [a for a in answers if (a.get('credit') or 0) >= 100]
    if len(keyed) != 1:
        out.append(('ERROR', 'vocab-keys', 'the screen does not have exactly one keyed choice.', ''))
    seen = []
    for a in answers:
        txt = _low(q.render(a.get('text') or '', row)).rstrip('.')
        if txt not in terms:
            out.append(('ERROR', 'vocab-choice', 'a choice is not one of the drill\'s terms.', txt))
            continue
        if txt in seen:
            out.append(('ERROR', 'vocab-repeat', 'a term is offered twice.', txt))
        seen.append(txt)
        if (a.get('credit') or 0) >= 100:
            if len(hit) == 1 and txt != hit[0]:
                out.append(('ERROR', 'vocab-wrong-key', 'the keyed term is not the term the statement describes.',
                            'keyed %s, statement describes %s' % (txt, hit[0])))
        else:
            if txt in hit:
                out.append(('ERROR', 'vocab-second-right', 'a choice marked wrong is the term the statement describes.', txt))
            fb = _low(q.render(a.get('explainError') or '', row))
            if not spec.get('feedback_names_own', True):
                if not fb.startswith('remember that'):
                    out.append(('ERROR', 'vocab-feedback-own', 'a wrong choice\'s feedback does not open with "Remember that".', fb[:80]))
                continue
            if not fb.startswith('remember that ' + txt):
                out.append(('ERROR', 'vocab-feedback-own', 'a wrong choice\'s feedback does not open with its own term.',
                            fb[:80]))
            others = [t for t in terms if t != txt and re.search(r'\b%s\b' % re.escape(t), fb)
                      and not re.search(r'\b%s\b' % re.escape(t), txt)]
            # a term named inside the choice's own definition is allowed when it is part of that definition
            others = [t for t in others if t not in spec.get('allowed_in_feedback', {}).get(txt, [])]
            if others:
                out.append(('ERROR', 'vocab-feedback-other', 'a wrong choice\'s feedback names another term.',
                            '%s names %s' % (txt, others)))
    return out


def check_version(q, row, spec):
    return list(wording_checks(q, row))
