"""Fundamentals of hypothesis testing (FUNDHYP): state H0 and Ha from a claim, and state the
conclusion from a given decision. No computation; the checks are the null value, the
direction of Ha, and that the conclusion follows the decision."""
import re

import twotest as tt
from harness import NUM, numbers, stem

EXES = ['FUNDHYP']
ROLES = []
OPTIONAL = []
source = tt.source

RIGHT = r'more than|over|greater than|above|exceeds?|in excess of|excess|higher|lengthens?|increased?|outperforms?|overfilled|too long|longer|larger|faster'
LEFT = r'insufficient|less than|under|below|fewer than|lower|shortens?|decreased?|reduces?|underfilled|too short|shorter|smaller|slower'
TWO = r'not perform|not at the|\babout\b|refute|dispute|different|differs|changed|\beither\b|underfilled or overfilled|not equal|incorrect|not working|not the same|disparity'


def values(text):
    """(value, before, after) for every number in the stem, percents as proportions."""
    out = []
    t = tt.signs(text) if hasattr(tt, 'signs') else text
    for m in NUM.finditer(t):
        v = numbers(m.group(0))
        if not v:
            continue
        out.append((v[0], t[max(0, m.start() - 60):m.start()].lower(), t[m.end():m.end() + 30].lower(), '%' in m.group(0)))
    return out


def claim(text):
    """(null value, tail) from the claim; None when it cannot be read."""
    vals = values(text)
    keep = []
    for v, b, a, pct in vals:
        if v < 1 and (re.search(r'^\s*(level|\))', a) or re.search(r'(at the|α =|at a|significance of)\s*$', b)):
            continue                                   # alpha
        if re.search(r'(sample of|tested on|testing|after testing|for a sample of|samples? of|information is gathered from|test on|performing the test on|randomly selects)\s*$', b):
            continue                                   # sample size
        if re.search(r'(found|revealed|revealed that|shows that|showed that|mean[^.]{0,40}(was|of)|found a mean[^.]{0,20}of|standard deviation[^.]{0,30}(of|be|is)|known to be|found that)\s*$', b) \
                and not re.search(r'(designed|produce|normally found is)[^.]{0,40}$', b):
            continue                                   # sample statistic or standard deviation
        if re.search(r'^\s*(years?|parts|hours of their use)', a) and re.search(r'first\s*$|the\s*$', b):
            continue                                   # "the first 1000 hours of their use"
        if re.search(r'^\s*(hours of their use)', a):
            continue
        keep.append((v, b, a, pct))
    if not keep:
        return None
    v, b, a, pct = keep[0]
    t = text.lower()
    m = re.search(r'(' + RIGHT + '|' + LEFT + r'|\babout\b|approximately|at least|at most|no more than|no less than)\s*$', b.strip())
    word = m.group(1) if m else ''
    if re.search(TWO, word + ' ' + t) and (word in ('', 'about', 'approximately') or re.search(r'refute|dispute', t)):
        tail = 'two'
    elif word and re.search(RIGHT, word):
        tail = 'right'
    elif word and re.search(LEFT, word):
        tail = 'left'
    else:
        q = ' '.join(s for s in re.split(r'(?<=[.?])\s+', t) if re.search(r'evidence|claim|hypothes|believes', s))
        if re.search(TWO, q):
            tail = 'two'
        elif re.search(RIGHT, q) and not re.search(LEFT, q):
            tail = 'right'
        elif re.search(LEFT, q) and not re.search(RIGHT, q):
            tail = 'left'
        else:
            return None
    return v, tail


def prepare(i, seed):
    return {'text': stem(seed)}


def plausible(i):
    return True


def score(i, seed):
    return 0


def grade(i, seed):
    text = i['text']
    out = []
    for p in seed['parts']:
        k = p['key']
        kind = tt.kind_of(p)
        if kind == 'hyp':
            c = claim(text)
            kt = tt.ha_tail(k.replace(' ', ''))
            kv = [v for v, _ in tt.eq_numbers(k)]
            if c is None:
                out.append(('skip', 'claim not read: ' + text[:80]))
                continue
            v, tail = c
            if kv and abs(kv[0] - v) < 1e-9 and kt == tail:
                out.append(('match', ''))
            else:
                out.append(('mismatch', f'key {k}; the claim reads as value {v}, {tail}-tailed'))
            continue
        if kind in ('conclusion', 'decision', 'decision+'):
            t = text.lower()
            if re.search(r'fail(s|ed)? to reject|not to reject|does not reject', t):
                rej = False
            elif re.search(r'reject(s|ed)? the null', t):
                rej = True
            else:
                out.append(('skip', 'decision not stated'))
                continue
            out.append(('match', '') if tt.says_reject(k) == rej else ('mismatch', f'key "{k[:60]}"; the stem says {"reject" if rej else "fail to reject"}'))
            continue
        out.append(('skip', k[:40]))
    return out
