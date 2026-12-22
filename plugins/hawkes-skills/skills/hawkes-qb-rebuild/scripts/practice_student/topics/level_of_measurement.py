"""Topic calculator: data classification (BEG4 1.2).

Installed 2026-12-21 from the 1.2 walk prototype (item 50, Hala "Yes, approve all"). Changed on install so
reworded choices keep being judged by meaning: a reason's general statements ("ratio data are
quantitative") are judged as statements about the class, not about the variable, and a "lead" choice
whose classification is right but whose reason is false is judged false.

Reads what the student sees (the rendered part question and choice texts; the key columns are never read),
finds the variable the part is about in the spec's book table, and judges every choice true or false
against the book's classification of that variable:
  type  qualitative | quantitative
  cd    discrete | continuous | neither
  level nominal | ordinal | interval | ratio
Modes (spec "parts": {"Part 1": mode}):
  claim  "A student claims that X is A, B, and C. Is the student correct?" (Yes/No choices)
  lead   the choice's classification words before "because"/"—" are the claim (CQ1a/b/c, CQ2, RD1, RD2);
         the reason after it is judged too: a classification word it gives the variable, a general
         statement about a class, and the known false generalizations (FALSE_REASONS, plus spec
         "false_reasons": [regex, ...])
  pair   two variables, "X are L1, and Y are L2" or "Both variables are L" (CQ3); spec "pair": [L1, L2]
  fixed  a concept part with no classification to judge: the keyed choice must start with the approved
         key (spec "fixed": {part: key start, or a list of key starts}), no wrong choice may. This is the
         one mode that reads wording: when the key is reworded the part fails (wrong-key) until the spec
         gets the new key start, so a reword is never passed silently.
  statement  each choice is a statement whose truth depends on the variable's classification (CQ1a/b/c and
         RD2 Part 2, Hala 2026-12-21 'Yes, apply all'): spec "statements": [[regex, {attr: value} or false], ...];
         the first regex that matches the choice decides it: true when the book table gives the variable every
         listed value, false when the entry is false (a misconception that is never true). A choice no regex
         matches is an ERROR, so a reworded choice is never passed silently.
Exactly one choice must be true and it must be the keyed one. A choice that cannot be read is an ERROR.
"""
import re
from .gate_text_common import norm

TOPIC_NAMES = ('level_of_measurement',)
FAMILY = {}
TYPE = ('qualitative', 'quantitative')
CD = ('discrete', 'continuous')
LEVEL = ('nominal', 'ordinal', 'interval', 'ratio')
ATTR = {w: 'type' for w in TYPE}
ATTR.update({w: 'cd' for w in CD})
ATTR.update({w: 'level' for w in LEVEL})
CLASSWORD = r'(qualitative|quantitative|discrete|continuous|nominal|ordinal|interval|ratio)'
# what the book says every member of a class is (BEG4 1.2): nominal/ordinal data are qualitative,
# interval/ratio data are quantitative, discrete and continuous data are quantitative
GENERAL = {'nominal': {'type': 'qualitative'}, 'ordinal': {'type': 'qualitative'},
           'interval': {'type': 'quantitative'}, 'ratio': {'type': 'quantitative'},
           'discrete': {'type': 'quantitative'}, 'continuous': {'type': 'quantitative'}}
# generalizations the book does not make and that are false (TCR D5: discrete is countable with gaps,
# not "whole numbers only"; a continuous variable can take whole-number values)
FALSE_REASONS = (
    r'\bnever takes? (?:any )?(?:whole[- ]number|decimal|fractional) values\b',
    r'\bonly (?:takes? )?whole[- ]number values\b',
    r'\balways (?:needs?|requires?) (?:a )?larger samples?\b',
    # qualitative data can be recorded with numbers (ZIP codes, jersey numbers; 1.2 walk)
    r'\bnever recorded with numbers\b',
    # quantitative data are not only whole numbers (TCR D5; CQ1a decision 53)
    r'\balways recorded with whole numbers\b',
)


def family_of_text(question, prefix):
    return None


def quantities(q, row, spec):
    return {}


def low(t):
    t = re.sub(r'<[^>]+>', ' ', t or '')
    return re.sub(r'\s+', ' ', norm(t).lower().replace('\u2019', "'")).strip()


def find_var(text, table):
    t = low(text)
    hits = [k for k in table if low(k) in t]
    return max(hits, key=len) if hits else None


def general_statements(seg):
    """Take out statements about a whole class ("ratio data are quantitative", "a continuous variable
    never takes ..."). Returns (the rest of the segment, [True/False/None per statement])."""
    truths = []
    pat = re.compile(r'\b(?:an?\s+)?' + CLASSWORD + r'\s+(?:data|variables?|level|measurements?)\b'
                     r'\s+(?:are|is|has|have|never|always|only|can|must|cannot)\b[^,;.\u2014]*')

    def judge(m):
        cls, rest = m.group(1), m.group(0)[m.end(1) - m.start(0):]
        if any(re.search(p, rest) for p in FALSE_REASONS):
            truths.append(False)
            return ' '
        verdicts = []
        known = GENERAL.get(cls, {})
        for neg, w in re.findall(r'\b(not\s+)?' + CLASSWORD + r'\b', rest):
            attr = ATTR[w]
            if attr in known:
                verdicts.append((known[attr] == w) != bool(neg))
            else:
                verdicts.append(None)
        # a statement that gives the class no classification ("ordinal data have an order") is not
        # judged here: a wrong choice resting on it is then judged true and fails as second-right
        if verdicts:
            truths.append(None if None in verdicts else all(verdicts))
        return ' '
    rest = pat.sub(judge, seg)
    # "ratio is a level of quantitative data", "nominal data are a kind of qualitative data"
    pat2 = re.compile(r'\b' + CLASSWORD + r'\s+(?:data\s+|variables?\s+)?(?:is|are)\s+(?:an?\s+|the\s+)?'
                      r'(?:level|kind|type|form)s?\s+of\s+(?:\w+\s+)?' + CLASSWORD + r'\b')

    def judge2(m):
        known = GENERAL.get(m.group(1), {})
        attr = ATTR[m.group(2)]
        truths.append((known[attr] == m.group(2)) if attr in known else None)
        return ' '
    rest = pat2.sub(judge2, rest)
    return rest, truths


def words(seg):
    """[(word, negated)] for every classification word the segment gives the variable."""
    out = []
    for m in re.finditer(r'\b(not\s+|nor\s+|neither\s+)?' + CLASSWORD + r'\b', seg):
        out.append((m.group(2), bool(m.group(1))))
    return out


def reason_ok(reason, book, spec):
    """False when the reason states something false (about the variable, about a class, or a known
    false generalization); None when a general statement cannot be judged; True otherwise."""
    if any(re.search(p, reason) for p in FALSE_REASONS + tuple(spec.get('false_reasons') or ())):
        return False
    rest, truths = general_statements(reason)
    if False in truths:
        return False
    if None in truths:
        return None
    return all((book[ATTR[w]] == w) != neg for w, neg in words(rest))


def judge_claim(stem, choice, book, spec):
    m = re.search(r'claims that .*? is (\w+), (\w+),? and (\w+)', stem)
    if m:
        claim = [m.group(1), m.group(2), m.group(3)]
    else:
        # a two-part claim ("is qualitative and ordinal"; CQ1 decision 2, Hala 2026-12-21)
        m = re.search(r'claims that .*? is (\w+) and (\w+)\b', stem)
        if not m:
            return None, 'cannot read the claim'
        claim = [m.group(1), m.group(2)]
    if not all(w in ATTR for w in claim):
        return None, 'cannot read the claim'
    claim_ok = all(book[ATTR[w]] == w for w in claim)
    c = low(choice)
    verdict = c.split(',')[0].strip()
    reason = c.split('because', 1)[1] if 'because' in c else ''
    r_ok = reason_ok(reason, book, spec)
    if r_ok is None:
        return None, 'cannot judge a general statement in the reason'
    if verdict == 'yes':
        return claim_ok and r_ok, ''
    if verdict == 'no':
        # "No" is right only when the claim is false and the reason states nothing false
        return (not claim_ok) and r_ok, ''
    return None, 'cannot read Yes/No'


def judge_lead(choice, book, var, spec):
    c = low(choice)
    parts = re.split(r'\bbecause\b|\u2014|—', c, maxsplit=1)
    head, reason = parts[0], (parts[1] if len(parts) > 1 else '')
    if 'neither' in head:
        w = words(head)
        attr = ATTR[w[0][0]] if w else None
        return (book.get(attr) == 'neither') if attr else None, ''
    stated = words(head)
    if not stated:
        return None, 'no classification word before "because"'
    head_ok = all((book[ATTR[w]] == w) != neg for w, neg in stated)
    if not head_ok:
        return False, ''
    r_ok = reason_ok(reason, book, spec)
    if r_ok is None:
        return None, 'cannot judge a general statement in the reason'
    return r_ok, ''


def judge_statement(choice, book, spec):
    c = low(choice)
    for pat, cond in spec.get('statements') or []:
        if re.search(pat, c):
            if cond is False:
                return False, ''
            return all(book.get(k) == v for k, v in cond.items()), ''
    return None, 'no statement in the spec matches this choice'


def judge_pair(choice, pair):
    c = low(choice)
    m = re.match(r'both variables are (\w+)', c) or re.match(r'.*? are both (\w+)', c)
    if m:
        return [m.group(1)] * 2 == pair, ''
    m = re.match(r'.*? are (\w+),? and .*? are (\w+)', c)
    if m:
        return [m.group(1), m.group(2)] == pair, ''
    return None, 'cannot read the pair'


def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice':
        return None
    mode = spec.get('parts', {}).get(lab)
    if not mode:
        return None
    stem = q.render(unit.get('questionStatement') or '', row)
    header = q.render(q.d.get('questionHeader') or '', row)
    table = spec.get('book', {})
    out = []
    var = None
    if mode == 'fixed':
        # concept part: the approved key (a person read it, spec 'fixed': {part: key start or [starts]}) is
        # keyed in every version, it is the only keyed choice, and no wrong choice starts with it
        want = spec['fixed'][lab]
        want = [low(w) for w in (want if isinstance(want, list) else [want])]
        for a in unit.get('answers') or []:
            txt = low(q.render(a.get('text') or '', row))
            keyed = (a.get('credit') or 0) >= 100
            hit = any(txt.startswith(w) for w in want)
            if keyed and not hit:
                out.append(('ERROR', 'wrong-key', 'the keyed choice is not the approved key (spec "fixed").', txt[:120]))
            if not keyed and hit:
                out.append(('ERROR', 'second-right', 'a choice graded wrong is the approved key.', txt[:120]))
        return out
    if mode != 'pair':
        var = find_var(stem, table) or find_var(header, table)
        if not var:
            return [('ERROR', 'cannot-read', 'the variable is not in the book table.', low(stem)[:80])]
        book = table[var]
    answers = unit.get('answers') or []
    truth = []
    for a in answers:
        txt = q.render(a.get('text') or '', row)
        if mode == 'statement':
            ok, why = judge_statement(txt, book, spec)
        elif mode == 'claim':
            ok, why = judge_claim(low(stem), txt, book, spec)
        elif mode == 'lead':
            ok, why = judge_lead(txt, book, var, spec)
        else:
            ok, why = judge_pair(txt, spec['pair'])
        if ok is None:
            out.append(('ERROR', 'cannot-read', 'a choice could not be judged: ' + why, low(txt)[:90]))
        truth.append((ok, (a.get('credit') or 0) >= 100, low(txt)))
    for ok, keyed, txt in truth:
        if keyed and ok is False:
            out.append(('ERROR', 'wrong-key', 'the keyed choice is false for %s by the book table.' % (var or 'the pair'), txt[:140]))
        if not keyed and ok:
            out.append(('ERROR', 'second-right', 'a choice graded wrong is true for %s by the book table.' % (var or 'the pair'), txt[:140]))
    return out


def check_version(q, row, spec):
    return []
