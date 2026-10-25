"""Binomial (BINDIST), Poisson (POSDIST) and hypergeometric (HYPDIST) probabilities.

The distribution's parameters come from the text before "probability"; the event
(exactly, less than, at least, between ...) and its counts from the text after it."""
import re

from scipy import stats

from harness import key_numbers, match_value, numbers, rhu

EXES = ['BINDIST', 'POSDIST', 'HYPDIST']
ROLES = ['a', 'b', 'c']          # BINDIST: n, p ; POSDIST: lam ; HYPDIST: successes, failures, draws
OPTIONAL = ['b', 'c']
CONTEXT = {}


def full(seed):
    p = seed['parts'][0]
    t = p['q'] or p['qd'] or ''
    if p['desc'] and p['desc'] not in t:
        t = t + ' ' + p['desc']
    return t


def split(seed):
    t = full(seed)
    i = t.lower().rfind('probability')
    return (t[:i], t[i:]) if i >= 0 else (t, '')


def source(seed):
    b, a = split(seed)
    extra = re.findall(r'out of \d+ [a-z]+', a)
    if not a:
        b = re.sub(r'P \( X [^)]*\)', ' ', b)      # notation: the event is not an input
    b = re.sub(FACES, ' rolled', b, flags=re.I)        # the die faces set p, they are not inputs
    return b + ' ' + ' '.join(extra)


NOTATION = {'=': 'eq', '≤': 'le', '<': 'lt', '≥': 'ge', '>': 'gt', '<=': 'le', '>=': 'ge'}


def the_event(seed, i=None):
    b, a = split(seed)
    m = re.search(r'P \( X (=|≤|<=|<|≥|>=|>) (\d+) \)', full(seed))
    if m:
        return NOTATION[m.group(1)], (int(m.group(2)),)
    m = re.search(r'P \( (\d+) (≤|<) X (≤|<) (\d+) \)', full(seed))
    if m:
        lo, hi = int(m.group(1)), int(m.group(4))
        return 'range', (lo + (m.group(2) == '<'), hi - (m.group(3) == '<'))
    t = full(seed).lower()
    if re.search(r'standard deviation', t) and not a:
        return 'sd', ()
    if re.search(r'variance', t) and not a:
        return 'var', ()
    if re.search(r'expected value|expected number|mean of the number|mean number', t) and not a:
        return 'mean', ()
    return event(a, i, b)


FACES = r'((?:\d+\s*,?\s*)+(?:or\s*\d+))\s*(?:is|are|will be) rolled'


def implied_p(text):
    t = text.lower()
    m = re.search(FACES, t)
    if m and re.search(r'\bdie\b|\bdice\b', t):
        return len(re.findall(r'\d+', m.group(1))) / 6
    if re.search(r'true or false|true-false|true/false|fair coin|heads|even number|odd number', t):
        return 0.5
    m = re.search(r'(\d+) (possible )?(answers|choices|options|answer choices)', t)
    if m and re.search(r'guess', t):
        return 1 / int(m.group(1))
    m = re.search(r'(four|five|three|two) (possible )?(answers|choices|options)', t)
    if m:
        return 1 / {'two': 2, 'three': 3, 'four': 4, 'five': 5}[m.group(1)]
    if re.search(r'\bdie\b|\bdice\b', t):
        return 1 / 6
    return None


def prepare(i, seed):
    i = dict(i)
    exe = seed.get('_exe')
    if exe == 'BINDIST':
        n, p = i['a'], i['b']
        ip = implied_p(full(seed))
        if p is None or (ip is not None and p > 1 and re.search(r'%d (possible )?(answers|choices|options)' % p, full(seed).lower())):
            p = ip
        if p is not None and p > 1:
            p = p / 100 if p < 100 else None
        if n is None or p is None or n != int(n) or not 0 < p < 1:
            # the parameters may be listed p first
            if i['b'] is not None and i['b'] == int(i['b']) and 0 < i['a'] < 1:
                n, p = i['b'], i['a']
            else:
                return None
        b_, a_ = split(seed)
        if re.search(r'\bkills?\b', b_.lower()) and re.search(r'surviv|live\b', a_.lower()):
            p = 1 - p
        return {'n': int(n), 'p': p, 'a': i['a'], 'b': i['b'], 'c': i['c']}
    if exe == 'POSDIST':
        if i['a'] is None or i['a'] <= 0:
            return None
        return {'lam': i['a'] * scale(*split(seed)), 'a': i['a'], 'b': i['b'], 'c': i['c']}
    if exe == 'HYPDIST':
        if i['c'] is None or any(v is None or v != int(v) or v < 0 for v in (i['a'], i['b'], i['c'])):
            return None
        K, F = int(i['a']), int(i['b'])
        txt = full(seed).lower()
        if re.search(r'%d out of %d' % (K, F), txt) or (F > K and re.search(
                r'(\bof (the )?|fleet of |shipment of |total of |group of |class of |lot of |batch of |box of |contains |consists of )%d\b' % F, txt)):
            F = F - K                                   # "10 out of 18 patients", "5 of the 21 bottles": the total
        if F < 0 or i['c'] > K + F:
            return None
        return {'K': K, 'F': F, 'n': int(i['c']), 'a': i['a'], 'b': i['b'], 'c': i['c']}
    return None


MIN = {'minute': 1, 'hour': 60, 'half an hour': 30, 'half hour': 30, 'day': 1440, 'week': 10080,
       'month': 43200, 'year': 525600}
ADVERB = {'hourly': 'hour', 'daily': 'day', 'weekly': 'week', 'monthly': 'month', 'yearly': 'year', 'annually': 'year'}


def unit_minutes(word):
    word = word.strip().rstrip('s')
    return MIN.get(word)


def scale(before, after):
    """How many rate periods the question's interval spans ("2 cars per half an hour ...
    in any hour" is 2 periods)."""
    b = before.lower()
    a = after.lower()
    m = re.search(r'per (\d[\d,]*(?:\.\d+)?) ([a-z]+)', b)
    if m:
        unit = m.group(2).rstrip('s')
        m2 = re.search(r'(\d[\d,]*(?:\.\d+)?)[ -](?:[a-z]+ )?%ss?\b' % unit, a)
        if m2:
            return float(m2.group(1).replace(',', '')) / float(m.group(1).replace(',', ''))
        return 1.0
    m = re.search(r'per (half an hour|half hour|minute|hour|day|week|month|year)', b)
    rate = MIN[m.group(1)] if m else None
    if rate is None:
        for adv, unit in ADVERB.items():
            if re.search(r'\b' + adv + r'\b', b):
                rate = MIN[unit]
    if rate is None:
        return 1.0
    a = after.lower()
    m = re.search(r'(?:over|in|during|for) (?:a period of |any |a |an |one |the next )?(\d+(?:\.\d+)?)?[ -]?(seven-day )?(half an hour|half hour|minute|hour|day|week|month|year)s?', a)
    if not m:
        return 1.0
    count = float(m.group(1)) if m.group(1) else 1.0
    return count * MIN[m.group(3)] / rate


def plausible(i):
    return True


FRACTIONS = {'half': 2, 'a third': 3, 'one third': 3, 'a fourth': 4, 'one fourth': 4, 'a quarter': 4, 'a fifth': 5}


WORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8,
         'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12}
DENOM = {'half': 2, 'halves': 2, 'third': 3, 'fourth': 4, 'quarter': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8}


def fraction_words(t):
    """'three-fifths of' -> '3/5 of', 'a third of' -> '1/3 of'."""
    def rep(m):
        num = 1 if m.group(1) in ('a', 'one') else WORDS[m.group(1)]
        return '%d/%d of' % (num, DENOM[m.group(2).rstrip('s') if m.group(2) not in DENOM else m.group(2)])
    return re.sub(r'\b(a|one|two|three|four|five)[ -](half|halves|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?) of', rep, t)


def event(text, i=None, before=''):
    """(kind, counts) from the question sentence."""
    t = fraction_words(text.lower())
    t = re.sub(r'\bno one\b', 'none', t)
    t = re.sub(r'\b(%s)\b' % '|'.join(WORDS), lambda m: str(WORDS[m.group(1)]), t)
    text = t
    bl = before.lower()
    n = (i or {}).get('n')
    if n and re.search(r'\b(every|all)\b', t) and not re.search(r'at least|at most|more|less|fewer', t):
        return 'eq', (n,)
    m = re.search(r'(\d+) or (less|fewer),? the [a-z ]*passes', bl)
    if m and re.search(r'\bpass', t):
        return 'le', (int(m.group(1)),)
    if m and re.search(r'\bfail', t):
        return 'gt', (int(m.group(1)),)
    m = re.search(r'(\d+) or more,? the [a-z ]*fails', bl)
    if m and re.search(r'\bfail', t):
        return 'ge', (int(m.group(1)),)
    if m and re.search(r'\bpass', t):
        return 'lt', (int(m.group(1)),)
    m = re.search(r'at least (\d+)[^.]*required', bl)
    if m and re.search(r'\bfail', t):
        return 'lt', (int(m.group(1)),)
    m = re.search(r'(\d+)/(\d+) of the', t)
    if m and n:
        k = n * int(m.group(1)) / int(m.group(2))
        for kind, pat in (('eq', 'exactly'), ('ge', 'at least|no less than'), ('le', 'at most|no more than'),
                          ('lt', 'less than|fewer than'), ('gt', 'more than|greater than')):
            if re.search(pat, t):
                if kind == 'eq':
                    return ('eq', (int(k),)) if k == int(k) else None
                if kind in ('gt', 'le'):
                    return kind, (int(k),)
                return kind, (int(k) + (k != int(k)),)
    if i is not None:
        for word, d in FRACTIONS.items():
            if re.search(word + r' of the', t) and n:
                k = n / d
                for kind, pat in (('eq', 'exactly'), ('ge', 'at least|no less than'), ('le', 'at most|no more than'),
                                  ('lt', 'less than|fewer than'), ('gt', 'more than|greater than')):
                    if re.search(pat, t):
                        if kind == 'eq':
                            return ('eq', (int(k),)) if k == int(k) else None
                        if kind in ('gt', 'le'):
                            return kind, (int(k),)          # more than 4.5 = at least 5 = more than 4
                        return kind, (int(k) + (k != int(k)),)
        if re.search(r'will pass|passes|to pass', t):
            m = re.search(r'at least (\d+)[^.]*required', before.lower())
            if m:
                return 'ge', (int(m.group(1)),)
    if re.search(r'\bno\b [a-z ]*(are|is|will|were)|\bnone\b', t) and not re.search(r'no more|no less', t):
        return 'eq', (0,)
    nums = [int(v) for v in numbers(text) if v == int(v)]
    cw = re.search(r'exactly|at least|no less than|at most|no more than|less than|fewer than|more than|greater than|between', t)
    if cw:
        after = [int(v) for v in numbers(text[cw.end():]) if v == int(v)]
        if after and not re.search(r'or more|or fewer|or less', t):
            nums = after[:2] if 'between' in t[cw.start():cw.end()] or 'but more' in t else after[:1]
    m = re.search(r'less than (\d+)\s*but more than (\d+)', t)
    if m:
        return 'open', (int(m.group(2)), int(m.group(1)))
    if 'between' in t and len(nums) >= 2:
        inclusive = 'inclusive' in t or 'both' in t
        return ('closed' if inclusive else 'open'), tuple(sorted(nums[-2:]))
    if not nums:
        return None
    k = nums[-1]
    if re.search(r'exactly', t):
        return 'eq', (k,)
    if re.search(r'at least|no less than|or more', t):
        return 'ge', (k,)
    if re.search(r'at most|no more than|or fewer|or less', t):
        return 'le', (k,)
    if re.search(r'less than|fewer than', t):
        return 'lt', (k,)
    if re.search(r'more than|greater than', t):
        return 'gt', (k,)
    return None


def dist(i, seed):
    exe = seed.get('_exe')
    if exe == 'BINDIST':
        return stats.binom(i['n'], i['p'])
    if exe == 'POSDIST':
        return stats.poisson(i['lam'])
    if exe == 'HYPDIST':
        return stats.hypergeom(i['K'] + i['F'], i['K'], i['n'])


def prob(i, seed, ev):
    D = dist(i, seed)
    kind, ks = ev
    if kind == 'mean':
        return D.mean()
    if kind == 'sd':
        return D.std()
    if kind == 'var':
        return D.var()
    if kind == 'range':
        return D.cdf(ks[1]) - D.cdf(ks[0] - 1)
    if kind == 'eq':
        return D.pmf(ks[0])
    if kind == 'ge':
        return D.sf(ks[0] - 1)
    if kind == 'le':
        return D.cdf(ks[0])
    if kind == 'lt':
        return D.cdf(ks[0] - 1)
    if kind == 'gt':
        return D.sf(ks[0])
    if kind == 'closed':
        return D.cdf(ks[1]) - D.cdf(ks[0] - 1)
    if kind == 'open':
        return D.cdf(ks[1] - 1) - D.cdf(ks[0])


def rounded_terms(i, seed, ev, kp):
    """The by-hand route: each P(X = k) rounded to the answer's places, then added
    (or taken from 1 for a right tail)."""
    D = dist(i, seed)
    kind, ks = ev
    T = lambda lo, hi: round(sum(rhu(round(float(D.pmf(k)), 12), kp) for k in range(max(lo, 0), hi + 1)), 10)
    if kind == 'le':
        return T(0, ks[0])
    if kind == 'lt':
        return T(0, ks[0] - 1)
    if kind == 'ge':
        return round(1 - T(0, ks[0] - 1), 10)
    if kind == 'gt':
        return round(1 - T(0, ks[0]), 10)
    if kind in ('closed', 'range'):
        return T(ks[0], ks[1])
    if kind == 'open':
        return T(ks[0] + 1, ks[1] - 1)
    return None


def score(i, seed):
    ev = the_event(seed, i)
    kn = key_numbers(seed['parts'][0]['key'])
    if ev is None or not kn:
        return 0
    v = round(float(prob(i, seed, ev)), 12)
    return int(match_value(v, kn[0][0], kn[0][1]) or match_value(rounded_terms(i, seed, ev, kn[0][1]), kn[0][0], kn[0][1]))


def grade(i, seed):
    ev = the_event(seed, i)
    p = seed['parts'][0]
    kn = key_numbers(p['key'])
    if not kn:
        return [('skip', 'not a numeric answer: ' + p['key'][:30])]
    if ev is None:
        return [('skip', 'event not read: ' + split(seed)[1][:80])]
    v = round(float(prob(i, seed, ev)), 12)        # 7/32 must round as 0.21875, not 0.2187499...
    kv, kp = kn[0]
    if match_value(v, kv, kp):
        return [('match', '')]
    t = rounded_terms(i, seed, ev, kp)
    if t is not None and match_value(t, kv, kp):
        return [('table-only', f'key {p["key"]} adds the probabilities rounded to {kp} places; exact {v:.5f}')]
    if rhu(rhu(v, kp + 1), kp) == round(kv, kp):
        return [('live-rounding', f'key {p["key"]} rounds {v:.{kp + 2}f} twice (to {kp + 1} places, then {kp}); once gives {rhu(v, kp)}')]
    if abs(v - kv) <= 1.5 * 10 ** -kp:
        return [('off-by-one', f'key {p["key"]}; exact {v:.5f}')]
    return [('mismatch', f'key {p["key"]}; {ev} gives {v:.5f}')]
