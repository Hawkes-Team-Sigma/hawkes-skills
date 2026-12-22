"""Concept screens of BEG4 lesson 1.3. The key columns are never read as keys: each choice is judged
right or wrong from what the student sees, then compared with its credit.
Computed: TB42 (is the relative in the changed population?), TB43 (is the claimed feature true of the five
numbers?), TB44 (does the sample's spacing line up with the defect: gcd). Cue rules from the book: the others.
Spec: {"topic": "beg4_1_3", "kind": "population"|"digits"|"interval"|"cues",
       "cues": {"<part>": [[<words in the stem or question>, <regex a right choice must match>], ...]}}"""
import re
from math import gcd
from .gate_text_common import norm, wording_checks
TOPIC_NAMES = ('beg4_1_3',)
FAMILY = {}
def family_of_text(question, prefix): return None
def quantities(q, row, spec): return {}
def _low(t):
    t = norm(t).lower()
    for a, b in (('\u2019', "'"), ('\u201c', '"'), ('\u201d', '"')): t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()

def _population(part, stem, ques, c, allq):
    if part == 1: return 'only the people who meet every condition in the second question' in c
    m = re.search(r'changed to .* over the age of (\d+)', stem); lim = int(m.group(1))
    group = stem[m.start():m.end()]
    p2 = allq[1]; age = int(re.search(r'(\d+) ?-year-old', p2).group(1))
    rel = re.search(r'-year-old (\w+)', p2).group(1)
    male = {'uncle', 'brother', 'father', 'grandfather'}; female = {'aunt', 'grandmother', 'mother', 'sister'}
    out = []
    if re.search(r'\b(wom[ae]n|female)\b', group) and rel in male: out.append('not a woman')
    if re.search(r'\b(men|male)\b', group) and rel in female: out.append('not a man')
    if age <= lim: out.append('too young')
    if not out: raise ValueError('the relative may be inside the population')
    if part == 3 and 'age' in ques.split('based on')[-1].split() and out == ['too young']:
        raise ValueError('Part 3 asks about the deciding condition')
    if part == 3: return c == 'no, because one condition that defines the population is still not met.'
    return c.startswith('no, because') and any(o in c for o in out) and 'population' in c

def _digits(part, stem, ques, c, allq):
    if part == 2: return 'random process' in c
    lo, hi = map(int, re.search(r'between (\d+) and (\d+)', stem).groups())
    x = [int(n) for n in re.findall(r'\d+', stem.split('writes down')[1])]
    if len(x) != 5: raise ValueError('not five numbers')
    gaps = [b - a for a, b in zip(x, x[1:])]; s = ''.join(map(str, x))
    # ordinary features: each must be TRUE of the list, and none of them suggests a person's choice
    nodd = sum(n % 2 for n in x); above = sum(n > 50 for n in x); below = sum(n < 50 for n in x)
    plain = {'three odd numbers and only two even': nodd == 3, 'three even numbers and only two odd': nodd == 2,
             'gaps between the numbers are not all equal': len(set(gaps)) > 1, 'includes a number that is less than 10': min(x) < 10,
             'none of the numbers is less than 10': min(x) >= 10, 'more numbers above 50 than below 50': above > below,
             'more numbers below 50 than above 50': below > above, 'includes a number that is greater than 40': max(x) > 40}
    for k, true in plain.items():
        if k in c:
            if not true: raise ValueError('the statement is false of the list')
            return False
    if 'evenly' in c: return max(gaps) - min(gaps) <= 0.1 * (hi - lo) and x[0] - lo < 20 and hi - x[-1] < 20
    if 'odd' in c: return all(n % 2 for n in x) and not any(n % 5 == 0 for n in x)
    if 'either end' in c: return min(x) - lo >= 20 and hi - max(x) >= 20
    if 'multiple of 5' in c: return all(n % 5 == 0 for n in x)
    if 'counting pattern' in c: return s in '1234567890'
    if 'same digit' in c: return len({n % 10 for n in x}) == 1
    if 'day of the month' in c: return max(x) <= 31
    if 'matching digits' in c: return all(n % 11 == 0 for n in x)
    raise ValueError('feature not known: ' + c)

def _every(s):
    m = re.search(r'every (\d+) ?(?:th|rd|nd|st)', s)
    if not m: raise ValueError('no spacing in: ' + s[:60])
    return int(m.group(1))

def _interval(part, stem, ques, c, allq):
    d = _every(stem)
    if part == 1: return gcd(_every(c), d) == d and re.search(r'starting with an? [a-z ]+ without an error', c) is not None
    k = _every(ques); mixes = gcd(k, d) == 1
    if gcd(k, d) not in (1, d): raise ValueError('spacing partly aligned with the defect')
    if part == 2: return mixes and c.startswith('possibly;') and 'may still not be representative' in c
    return (not mixes) and c.startswith('no;') and 'all errors or no errors' in c
KIND = {'population': _population, 'digits': _digits, 'interval': _interval}

def check_choice(q, row, unit, spec, lab):
    if unit.get('answerType') != 'multipleChoice': return None
    part = int(re.search(r'\d+', lab).group())
    stem = _low(q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), row))
    allq = [_low(q.render(s.get('questionStatement') or '', row)) for s in q.steps]
    ques = allq[part - 1]
    if spec['kind'] == 'cues':
        hit = [r for w, r in spec['cues'].get(str(part), []) if w.lower() in stem + ' ' + ques]
        if len(hit) != 1:
            return [('ERROR', 'concept-statement', 'the statement matches %d of the rules (needs 1).' % len(hit), ques[:90])]
        judge = lambda c: bool(re.search(hit[0], c))
    else:
        judge = lambda c: KIND[spec['kind']](part, stem, ques, c, allq)
    out, seen, nkey = [], set(), 0
    for a in unit.get('answers') or []:
        c = _low(q.render(a.get('text') or '', row)); keyed = (a.get('credit') or 0) >= 100; nkey += keyed
        if keyed != bool(a.get('isCorrect')): out.append(('ERROR', 'concept-credit', 'credit and isCorrect disagree.', c[:90]))
        if c in seen: out.append(('ERROR', 'concept-repeat', 'a choice is offered twice.', c[:90]))
        seen.add(c)
        try: right = judge(c)
        except (ValueError, AttributeError) as e:
            out.append(('ERROR', 'concept-unread', 'a choice or stem could not be judged.', '%s: %s' % (e, c[:80]))); continue
        if right and not keyed: out.append(('ERROR', 'concept-second-right', 'a choice marked wrong is right.', c[:90]))
        if keyed and not right: out.append(('ERROR', 'concept-wrong-key', 'the keyed choice is not right.', c[:90]))
    if nkey != 1: out.append(('ERROR', 'concept-keys', 'the screen does not have exactly one keyed choice.', str(nkey)))
    return out

def check_version(q, row, spec): return list(wording_checks(q, row))
