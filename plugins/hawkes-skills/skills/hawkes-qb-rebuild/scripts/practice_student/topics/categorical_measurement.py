"""Topic calculator: categorical-or-measurement classification (BEG4 1.2 exercise #25 and the like).

Installed 2026-12-21 from the 1.2.TB25 walk prototype (item 5, Hala "Yes, approve all"), with the Part 3
rule changed for item 1 (the new choices name both outcomes).

Inputs are what the student sees: the quoted data description in the part's question, and the choice
texts. Key columns are never read. Choices are read by their MEANING (the class or the group outcome
they name), never by their exact wording, so reworded choices keep being judged. The spec gives the
book-definition cues for the descriptions:

  measurement_cues  : words that show numerical values were assigned (a unit: "in minutes", "degrees")
  ordered_label_cues: words that show ordered labels with no numbers ("listed as")
  categorical_cues  : words naming unordered categories ("blood types", "breeds")

Judge, per version:
  * the description carries exactly one class of cue (else ERROR: ambiguous or unreadable);
  * a class screen (every choice names exactly one of Categorical / Measurement): exactly one keyed
    choice, and it is the class the description shows; an ordered-label description on such a screen is
    an ERROR (no right answer);
  * a problem screen (the choices conclude that the data fit "neither group" or "both groups"): the
    description must be ordered labels (neither group). The keyed choice concludes "neither group" with a
    reason true for the description; every wrong choice concludes "both groups", or concludes "neither
    group" with a reason that is false for the description (says the data are unordered or cannot be
    placed into categories, or that numerical values are assigned). A choice whose conclusion cannot be
    read is an ERROR, never a pass;
  * every wrong choice's feedback opens "Remember that".
"""
import re
from .gate_text_common import norm, wording_checks  # noqa

TOPIC_NAMES = ('categorical_measurement',)
FAMILY = {}


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def _low(t):
    t = re.sub(r'<[^>]+>', ' ', t or '')
    return re.sub(r'\s+', ' ', norm(t).lower().replace('\u2019', "'")).strip()


def described(text):
    m = re.search('\u201c(.+?)\u201d', text)
    return m.group(1) if m else None


def classify(desc, spec):
    d = _low(desc)
    hits = set()
    if any(c in d for c in spec['ordered_label_cues']):
        hits.add('neither')
    if any(c in d for c in spec['measurement_cues']):
        hits.add('measurement')
    if any(c in d for c in spec['categorical_cues']):
        hits.add('categorical')
    return hits


def class_named(t):
    """'categorical' or 'measurement' when the choice names exactly one class and no group outcome."""
    if re.search(r'\b(neither|both)\b', t):
        return None
    named = {c for c in ('categorical', 'measurement') if re.search(r'\b' + c + r'\b', t)}
    return named.pop() if len(named) == 1 else None


def outcome(t):
    """(conclusion, reason) of a problem-screen choice: conclusion 'neither' | 'both' | None."""
    parts = re.split(r',?\s+\bso\b\s+', t)
    if len(parts) < 2:
        return None, t
    concl, reason = parts[-1], ' so '.join(parts[:-1])
    n, b = bool(re.search(r'\bneither\b', concl)), bool(re.search(r'\bboth\b', concl))
    if n == b:
        return None, reason
    return ('neither' if n else 'both'), reason


# facts a reason can state about ordered labels with no numbers: (pattern, true for ordered labels?)
NEG = r"(?:cannot|can't|can not|could not|are not|is not|aren't|isn't|have no|has no|with no|no|not|without)"
FACTS = [
    (r'\b' + NEG + r'\s+(?:be\s+)?(?:placed|put|sorted|grouped)\s+(?:in|into)\s+categor', False),
    (r'\b(?:placed|put|sorted|grouped)\s+(?:in|into)\s+categor', True),
    (r'\b' + NEG + r'\s+(?:be\s+)?(?:\w+\s+)?(?:ordered|ranked|order)\b|\bunordered\b|\bno (?:meaningful |natural )?order\b', False),
    (r'\b(?:ordered|ranked|order)\b', True),
    (r'\b' + NEG + r'\s+(?:\w+\s+)?(?:numerical values|numbers|numeric values)\b|\bno numerical\b', True),
    (r'\b(?:numerical values|numbers) (?:are|were) assigned\b|\bhave numerical values\b|\bare numbers\b', False),
]


def reason_facts(reason):
    """[(fact text, true for ordered labels with no numbers)]; a negated fact hides the plain one it contains."""
    out, used = [], []
    for pat, truth in FACTS:
        for m in re.finditer(pat, reason):
            if any(s <= m.start() < e for s, e in used):
                continue
            used.append((m.start(), m.end()))
            out.append((m.group(0), truth))
    return out


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    stem = q.render(unit.get('questionStatement') or '', row)
    desc = described(stem)
    out = []
    if not desc:
        return [('ERROR', 'cm-no-description', 'no quoted data description in the question.', stem[:80])]
    hits = classify(desc, spec)
    answers = unit.get('answers') or []
    keyed = [a for a in answers if (a.get('credit') or 0) >= 100]
    if len(keyed) != 1:
        out.append(('ERROR', 'cm-keys', 'the screen does not have exactly one keyed choice.', ''))
    texts = [_low(q.render(a.get('text') or '', row)).rstrip('.') for a in answers]
    if len(set(texts)) != len(texts):
        out.append(('ERROR', 'cm-repeat', 'a choice is offered twice.', str(texts)))
    if len(hits) != 1:
        out.append(('ERROR', 'cm-ambiguous', 'the description does not carry exactly one class of cue.',
                    '%s -> %s' % (desc, sorted(hits) or 'none')))
        return out
    cls = hits.pop()
    classes = [class_named(t) for t in texts]
    class_screen = all(classes)
    for a, t, named in zip(answers, texts, classes):
        right = (a.get('credit') or 0) >= 100
        if class_screen:
            if cls == 'neither':
                out.append(('ERROR', 'cm-no-right-choice', 'ordered labels offered as categorical or measurement.', desc))
                break
            if right and named != cls:
                out.append(('ERROR', 'cm-wrong-key', 'keyed %s, the description shows %s.' % (named, cls), desc))
            if not right and named == cls:
                out.append(('ERROR', 'cm-second-right', 'a choice marked wrong is the class the description shows.', desc))
        else:
            if cls != 'neither':
                out.append(('ERROR', 'cm-problem-on-classifiable', 'the problem part names data that fit a group.', desc))
                break
            concl, reason = outcome(t)
            facts = reason_facts(reason)
            false_facts = [f for f, ok in facts if not ok]
            if concl is None:
                out.append(('ERROR', 'cm-cannot-read', 'the choice does not conclude "neither group" or "both groups".', t))
            elif right:
                if concl != 'neither':
                    out.append(('ERROR', 'cm-wrong-key', 'the keyed choice concludes "%s groups", ordered labels fit neither.' % concl, t))
                elif not facts:
                    out.append(('ERROR', 'cm-cannot-read', 'the keyed choice gives no reason that can be checked.', t))
                elif false_facts:
                    out.append(('ERROR', 'cm-wrong-key', 'the keyed choice gives a reason false for ordered labels: %s.'
                                % '; '.join(false_facts), t))
            else:
                if concl == 'neither' and not false_facts:
                    out.append(('ERROR', 'cm-second-right', 'a choice marked wrong concludes "neither group" with a reason '
                                'true for ordered labels.', t))
        if not right:
            fb = _low(q.render(a.get('explainError') or '', row))
            if not fb.startswith('remember that'):
                out.append(('ERROR', 'cm-feedback', 'a wrong choice\'s feedback does not open "Remember that".', fb[:80]))
    return out


def check_version(q, row, spec):
    return list(wording_checks(q, row))
