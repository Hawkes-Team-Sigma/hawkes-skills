"""Percentile statements (DIS 4.3): true or false, select all that are true, and
"interpret the statement" questions about one person's percentile.

The book's definition (DIS 4e 4.3, Pth Percentile): the Pth percentile is a value x such
that approximately P percent of the data is less than or equal to x and approximately
(100 - P) percent is greater than or equal to x; "the 30th percentile is a value such
that about 30 percent of the values are below it, and around 70 percent are above it".
The 50th percentile is the median.

Each statement is read from its own words, never from the key:
  * a percentage claim: "X% are at or below / below / lower or equal", "higher than X%",
    "better than X%", "exceeds X%" say X percent are BELOW, true when X = P;
    "X% scored higher / above / more / longer" say X percent are ABOVE, true when X = 100 - P.
    For a time, "faster" is a lower value and "slower" a higher one; for a speed it is
    the other way round.
  * a median claim: at the median (P = 50), above (P > 50), below (P < 50), slightly
    above (50 < P <= 60), just below (40 <= P < 50), far below (P <= 25).
  * a position claim: low or near the lower end (P <= 20 true, P >= 50 false), high
    (P >= 75 true, P <= 50 false), top or extremely high (P >= 90 true, P <= 50 false),
    above or better than most (P > 50), below most (P < 50), the highest value (P = 100).
  A claim that falls between a true band and a false band, or a percentage claim with a
  hedge ("fewer than X%"), is not settled by the definition: that is a WARN, never a pass.

Topics (spec "topic"):
  percentile_tf        {"statement": "A"}  one statement, choices True / False
  percentile_select    {"stem": "A"}       "X is in the Pth percentile for V"; each
                                           choice is a statement about X
  percentile_interpret {"stem": "A"}       "X% of ... at or below NAME"; choices name
                                           a percentile, a percentage or a rank
"""
import re

from qrender import html_to_text, mathml_to_text  # noqa: F401
from .gate_text_common import norm, ordinal, wording_checks

TOPIC_NAMES = ('percentile_tf', 'percentile_select', 'percentile_interpret')
FAMILY = {}

TIME_WORDS = re.compile(r'\btimes?\b|\bduration of the race\b', re.I)
SPEED_WORDS = re.compile(r'\bspeeds?\b', re.I)


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def _cell(q, row, spec, key):
    sn = spec.get('set') or next(iter(q.sets))
    return q.cell(sn, spec[key], row)


def _text(q, row, raw):
    return norm(q.render(raw, row))


def percentile_of(text):
    m = re.search(r'(\d+)(st|nd|rd|th) percentile', text)
    return int(m.group(1)) if m else None


def percentiles_named(text):
    return [int(m.group(1)) for m in re.finditer(r'(\d+)(st|nd|rd|th) percentile', text)]


BELOW_BEFORE = re.compile(r'\b(higher|better|more|greater|faster|slower|lower|less|worse)\s+than\s+(?:about\s+|approximately\s+|only\s+)?(\d+)%'
                          r'|\b(exceeds?|outperform\w*)\s+(?:about\s+|approximately\s+)?(\d+)%', re.I)
PCT = re.compile(r'(\d+(?:\.\d+)?)%')


def _direction_after(words, is_time, is_speed):
    """'below' or 'above' from the words after "X%"."""
    w = words.lower()
    w = re.split(r'[.;]| so | not \d', w)[0]
    if re.search(r'\bat or below\b|\bbelow\b|\blower or equal\b|\bless than or equal\b|\bat or lower\b|\blower\b|\bless\b', w):
        return 'below'
    if re.search(r'\bfaster\b|\bas fast\b|\bquicker\b', w):
        return 'below' if is_time else ('above' if is_speed else None)
    if re.search(r'\bslower\b', w):
        return 'above' if is_time else ('below' if is_speed else None)
    if re.search(r'\bat or above\b|\babove\b|\bhigher\b|\bgreater\b|\bmore\b|\blonger\b|\bbetter\b|\bexceed', w):
        return 'above'
    return None


def judge(text, P=None, is_time=None, is_speed=None):
    """(verdict, what) for one statement: verdict True, False or None (not settled by the
    definition); what is a short description of the claim, for the report."""
    t = norm(text)
    if P is None:
        P = percentile_of(t)
    if P is None:
        return None, 'no percentile named'
    if is_time is None:
        is_time = bool(TIME_WORDS.search(t))
    if is_speed is None:
        is_speed = bool(SPEED_WORDS.search(t))
    hedge = re.search(r'\b(fewer|less|more) than (about )?\d+%', t, re.I)
    m = BELOW_BEFORE.search(t)
    if m and not (hedge and hedge.start() <= m.start() <= hedge.end()):
        word = (m.group(1) or m.group(3) or '').lower()
        X = int(m.group(2) or m.group(4))
        if word in ('higher', 'better', 'more', 'greater', 'exceeds', 'exceed') or word.startswith('outperform'):
            d = 'below'
        elif word == 'faster':
            d = 'below' if not is_time else 'above'
        elif word == 'slower':
            d = 'above' if not is_time else 'below'
        else:   # lower than X%, worse than X%: X percent are above
            d = 'above'
        return (X == P if d == 'below' else X == 100 - P), '%d%% %s' % (X, d)
    m = PCT.search(t)
    if m:
        X = int(float(m.group(1)))
        d = _direction_after(t[m.end():], is_time, is_speed)
        if d is None:
            return None, '%d%% in an unread direction' % X
        right = (X == P) if d == 'below' else (X == 100 - P)
        if hedge:
            # "fewer than 12% scored higher" when about 12% are above: the definition says
            # "approximately", so a strict "fewer than" is neither clearly true nor false
            return (None if right else False), 'hedged %s: %s' % (d, hedge.group(0))
        return right, '%d%% %s' % (X, d)
    tl = t.lower()
    if re.search(r'slightly above the median', tl):
        return (True if 50 < P <= 60 else False if (P <= 50 or P >= 75) else None), 'slightly above the median'
    if re.search(r'just below the median', tl):
        return (True if 40 <= P < 50 else False if (P >= 50 or P <= 25) else None), 'just below the median'
    if re.search(r'far below the median', tl):
        return (True if P <= 25 else False if P >= 45 else None), 'far below the median'
    if re.search(r'\b(at the median|represents the median|is the median)\b', tl):
        return P == 50, 'at the median'
    if re.search(r'\b(above|higher than|greater than) the median\b', tl):
        return P > 50, 'above the median'
    if re.search(r'\b(below|lower than|less than) the median\b', tl):
        return P < 50, 'below the median'
    if re.search(r'highest (possible )?(score|value)|maximum', tl) and not re.search(r'among the highest|near the highest', tl):
        return P == 100, 'the highest value'
    if re.search(r'\b(above|higher than|better than) most\b', tl):
        return P > 50, 'above most'
    if re.search(r'\bbelow most\b|\blower than most\b|\bworse than most\b', tl):
        return P < 50, 'below most'
    if re.search(r'among the top|extremely high|among the highest|one of the highest|near the highest|very high', tl):
        return (True if P >= 90 else False if P <= 50 else None), 'one of the highest'
    if re.search(r'among the lowest|one of the lowest|near the lower end|near the lowest|very low|\blow (value|score|position)|relatively low|lowest results', tl):
        return (True if P <= 20 else False if P >= 50 else None), 'one of the lowest'
    if re.search(r'\ba high (score|value)\b|relatively high|\bhigh position\b', tl):
        return (True if P >= 75 else False if P <= 50 else None), 'a high value'
    if re.search(r'\bdistribution\b|\bvalue\b', tl) and re.search(r'\blow\b', tl):
        return (True if P <= 20 else False if P >= 50 else None), 'a low value'
    return None, 'not read'


def _keyed(unit):
    return [(a.get('credit') or 0) >= 100 for a in unit.get('answers') or []]


# --- true or false -------------------------------------------------------------------------

def _tf_check(q, row, unit, spec):
    out = []
    stmt = _text(q, row, _cell(q, row, spec, 'statement'))
    P = percentile_of(stmt)
    verdict, what = judge(stmt, P)
    ans = unit.get('answers') or []
    texts = [_text(q, row, a.get('text') or '') for a in ans]
    keyed = [t for t, k in zip(texts, _keyed(unit)) if k]
    if sorted(t.lower() for t in texts) != ['false', 'true']:
        out.append(('ERROR', 'tf-choices', 'the choices are not exactly True and False.', ' / '.join(texts)))
        return out
    if verdict is None:
        out.append(('WARN', 'tf-unsettled', 'the statement is not clearly true or false by the book\'s definition of a '
                    'percentile, so the key cannot be confirmed.', '"%s" (%s; keyed %s)' % (stmt, what, keyed[0] if keyed else '-')))
    elif len(keyed) != 1 or keyed[0].lower() != str(verdict).lower():
        out.append(('ERROR', 'tf-wrong-key', 'the keyed choice is not the truth of the statement.',
                    '"%s" is %s (%s), keyed %s' % (stmt, verdict, what, keyed)))
    return out


# --- select all -------------------------------------------------------------------------------

def _select_check(q, row, unit, spec):
    out = []
    stem = _text(q, row, _cell(q, row, spec, 'stem'))
    P = percentile_of(stem)
    is_time = bool(TIME_WORDS.search(stem))
    is_speed = bool(SPEED_WORDS.search(stem))
    for i, (a, k) in enumerate(zip(unit.get('answers') or [], _keyed(unit))):
        t = _text(q, row, a.get('text') or '')
        verdict, what = judge(t, P, is_time, is_speed)
        if verdict is None:
            out.append(('WARN', 'select-unsettled', 'a choice is not clearly true or false by the book\'s definition, so its '
                        'credit cannot be confirmed.', '"%s" (%s; credit %s)' % (t, what, a.get('credit'))))
        elif verdict != k:
            out.append(('ERROR', 'select-wrong-credit', 'a true choice gets no credit or a false choice gets full credit.',
                        'P = %d, "%s" is %s (%s) but has credit %s' % (P, t, verdict, what, a.get('credit'))))
    return out


# --- interpret ---------------------------------------------------------------------------------

def _interpret_check(q, row, unit, spec):
    out = []
    stem = _text(q, row, _cell(q, row, spec, 'stem'))
    m = re.search(r'(\d+)% (?:of [\w ]+?)?(?:are |scored |weigh |had |earn |finished )?[\w ]*?at or below', stem)
    if not m:
        return [('NOTE', 'interpret-unread', 'the stem does not say "X% ... at or below"; not judged.', stem)]
    X = int(m.group(1))
    name = re.search(r"at or below ([A-Z][a-z]+)", stem)
    name = name.group(1) if name else None
    for a, k in zip(unit.get('answers') or [], _keyed(unit)):
        t = _text(q, row, a.get('text') or '')
        pm = re.search(r'(\d+)(st|nd|rd|th) percentile', t)
        if pm:
            truth = int(pm.group(1)) == X
            what = 'a percentile of %s' % pm.group(1)
        else:
            truth = False   # "scored 88% on", "ranked 88th", "88% of the average": not what a percentile says
            what = 'a percentage or a rank, not a percentile'
        if truth != k:
            out.append(('ERROR', 'interpret-wrong-credit', 'a choice\'s credit does not match its truth.',
                        '%d%% at or below; "%s" is %s (%s), credit %s' % (X, t, truth, what, a.get('credit'))))
        if name and not t.startswith(name):
            out.append(('ERROR', 'interpret-name', 'a choice names a different person from the stem.', '%s vs "%s"' % (name, t)))
    return out


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    topic = spec.get('topic')
    if topic == 'percentile_tf':
        return _tf_check(q, row, unit, spec)
    if topic == 'percentile_select':
        return _select_check(q, row, unit, spec)
    if topic == 'percentile_interpret':
        return _interpret_check(q, row, unit, spec)
    return None


# --- version checks -----------------------------------------------------------------------------

def _clauses(text):
    """Fact clauses of an explanation: split on "so", "and", semicolons; drop "not N%"."""
    t = re.sub(r'^However,\s*', '', text.strip())
    t = re.sub(r',?\s*not (the )?\d+%\.?|,?\s*not an? [\w ]+\.?$|,?\s*not the highest score\.?', '', t)
    parts = re.split(r',\s*so\s+|\s+so\s+|;\s*', t)
    return [p.strip(' .,') for p in parts if p.strip(' .,')]


def check_version(q, row, spec):
    out = list(wording_checks(q, row))
    topic = spec.get('topic')
    st = q.steps[0]
    sol = norm(q.render(st.get('solution'), row))
    if topic == 'percentile_tf':
        stmt = _text(q, row, _cell(q, row, spec, 'statement'))
        P = percentile_of(stmt)
        verdict, what = judge(stmt, P)
        # every percentile the solution and feedback name is this version's P
        fb = ' '.join(norm(q.render(a.get('explainError') or '', row)) for a in st.get('answers') or [])
        for where, t in (('Part 1 solution', sol), ('Part 1 feedback', fb)):
            for n in percentiles_named(t):
                if n != P:
                    out.append(('ERROR', 'tf-other-percentile', where, 'names a percentile that is not the statement\'s.',
                                '%s vs %s' % (ordinal(n), ordinal(P))))
        m = re.search(r'the statement is (True|False)\b', sol)
        if not m:
            out.append(('WARN', 'tf-no-conclusion', 'Part 1 solution', 'does not end "the statement is True/False".'))
        elif verdict is not None and m.group(1) != str(verdict):
            out.append(('ERROR', 'tf-solution-wrong', 'Part 1 solution', 'concludes the opposite of the truth.',
                        '"%s" is %s' % (stmt, verdict)))
        # the restated claim says what the statement says
        if 'restated' in spec:
            rest = _text(q, row, _cell(q, row, spec, 'restated'))
            rv, rwhat = judge(rest, P)
            if rv != verdict:
                out.append(('WARN', 'tf-restated', 'Part 1 solution', 'restates the statement as a different claim.',
                            '"%s" (%s) is restated as "%s" (%s)' % (stmt, what, rest, rwhat)))
        if 'explain' in spec:
            ex = _text(q, row, _cell(q, row, spec, 'explain'))
            if verdict is True and not ex.startswith('This agrees'):
                out.append(('ERROR', 'tf-explain', 'Part 1 solution', 'explains a true statement as false.', ex))
            if verdict is False:
                if not ex.startswith('However'):
                    out.append(('ERROR', 'tf-explain', 'Part 1 solution', 'explains a false statement as true.', ex))
                for c in _clauses(ex):
                    cv, cw = judge(c, P)
                    if cv is False:
                        out.append(('ERROR', 'tf-explain-fact', 'Part 1 solution', 'the explanation states something false.',
                                    '"%s" (P = %d)' % (c, P)))
                    elif cv is None:
                        out.append(('NOTE', 'tf-explain-unread', 'Part 1 solution', 'an explanation clause was not judged.',
                                    '"%s"' % c))
    elif topic in ('percentile_select', 'percentile_interpret'):
        stem = _text(q, row, _cell(q, row, spec, 'stem'))
        if topic == 'percentile_select':
            P = percentile_of(stem)
        else:
            m = re.search(r'(\d+)%', stem)
            P = int(m.group(1)) if m else None
        if P is None:
            return out
        m = re.search(r'In this case, the (\d+)(?:st|nd|rd|th) percentile is a value such that approximately (\d+)% of the data '
                      r'is less than or equal to that value and approximately (\d+)% of the data is greater than or equal', sol)
        if not m:
            out.append(('WARN', 'pct-solution-unread', 'Part 1 solution', 'the "In this case" sentence was not found.'))
        elif (int(m.group(1)), int(m.group(2)), int(m.group(3))) != (P, P, 100 - P):
            out.append(('ERROR', 'pct-solution-numbers', 'Part 1 solution', 'the "In this case" sentence has the wrong numbers.',
                        'P = %d: %s, %s%%, %s%%' % (P, m.group(1), m.group(2), m.group(3))))
        is_time = bool(TIME_WORDS.search(stem))
        has_note = 'lower time is faster' in sol
        if is_time != has_note:
            out.append(('WARN', 'pct-time-note', 'Part 1 solution',
                        'the note that a lower time is faster is missing for a time' if is_time else
                        'has the note that a lower time is faster, but the variable is not a time.', stem))
        if topic == 'percentile_interpret':
            # the reversed-percentile feedback names 100 - P
            for a in st.get('answers') or []:
                f = norm(q.render(a.get('explainError') or '', row))
                for n in percentiles_named(f):
                    if n != 100 - P:
                        out.append(('ERROR', 'interpret-feedback-number', 'Part 1 feedback',
                                    'the "percentage above" feedback names the wrong percentile.',
                                    '%s, should be %s' % (ordinal(n), ordinal(100 - P))))
    return out
