"""Descriptive statistics: MEASURE, MEASDISP, MEASREL, APPLYSTD, FREQDIST, DRNDVAR.

Usage: python3 describe.py [EXE ...]   (writes report_describe.json)"""
import math
import re
import statistics as st
import sys
from collections import Counter
from fractions import Fraction

import dp_core
from dp_core import copy_list, copy_rows, dp, nums, ordinal, rhu

EXES = ['MEASURE', 'MEASDISP', 'MEASREL', 'APPLYSTD', 'FREQDIST', 'DRNDVAR']
TF = ('true or false', 'Decide if the following statement')


# ---------- the textbook's methods ----------

def approx_pct(x, p):
    """The book's percentile ('approximation method'): L = p n; a whole L averages the
    L-th and (L+1)-th values, otherwise round L up."""
    x = sorted(x)
    L = p * len(x)
    if abs(L - round(L)) < 1e-9:
        L = int(round(L))
        if L >= len(x):
            return x[-1]
        return (x[L - 1] + x[L]) / 2
    return x[math.ceil(L) - 1]


def five(x):
    x = sorted(x)
    return [x[0], approx_pct(x, .25), st.median(x), approx_pct(x, .75), x[-1]]


def modes(x):
    c = Counter(x)
    top = max(c.values())
    if top == 1 or len(set(c.values())) == 1 and len(c) > 1:
        return []                       # every value equally often: no mode
    return sorted(v for v, k in c.items() if k == top)


def svar(x):
    return st.variance(x)


def pvar(x):
    return st.pvariance(x)


def labeled(key, values):
    """Order computed values by the labels in the key ('Sample variance: 18.66, Sample
    standard deviation: 4.32'); values maps a label regex to the value."""
    out = []
    for lab in re.findall(r'([A-Za-z][A-Za-z ]*?)\s*:\s*-?[\d$]', key):
        for pat, v in values.items():
            if re.search(pat, lab, re.I):
                out.append(v)
                break
        else:
            out.append(None)
    return out


def money_or_none(v):
    return v


# ---------- frequency tables ----------

def classes_from(q):
    """[(lower, upper, freq)] from the Copy Data rows, or class limits written in the table."""
    rows = copy_rows(q)
    if rows and all(len(r) == 3 for r in rows):
        return [tuple(r) for r in rows]
    found = re.findall(r'\n\s*(-?[\d.]+)\s*[–‑-]\s*(-?[\d.]+)[^|\n]*\|\s*(\d*)\s*\|', q)
    if found:
        return [(float(a), float(b), float(c) if c else None) for a, b, c in found]
    return None


def fill_freq(classes, data):
    if data is None:
        return classes
    out = []
    for lo, hi, f in classes:
        out.append((lo, hi, f if f is not None else sum(1 for v in data if lo <= v <= hi)))
    return out


def unit(classes):
    """Half the gap between one class's upper limit and the next lower limit."""
    if len(classes) > 1:
        return (classes[1][0] - classes[0][1]) / 2
    return 0.5


def which_class(text):
    m = re.search(r'\b(first|second|third|fourth|fifth|sixth|seventh|eighth)\b class', text)
    return ordinal(m.group(1)) if m else None


def freq_part(q, ask, key):
    data = None
    if 'Copy Data' in q:
        vals = []
        for ln in q.split('Copy Data', 1)[1].split('\n'):
            if re.search(r'[A-Za-z|]', ln):
                if vals:
                    break
                continue
            v = nums(ln)
            if len(v) != 1:
                vals = []
                break
            vals.append(v[0])
        data = vals or None
    if data:
        found = re.findall(r'\n\s*(-?[\d.]+)\s*[–‑-]\s*(-?[\d.]+)[^|\n]*\|', q)
        cl = [(float(a_), float(b_), None) for a_, b_ in found] or None
    else:
        cl = classes_from(q)
    if cl is None:
        return None
    cl = fill_freq(cl, data)
    a = ask.lower()
    k = which_class(a)
    u = unit(cl)
    n = sum(c[2] for c in cl if c[2] is not None)
    if 'class width' in a:
        return {'tech': cl[1][0] - cl[0][0]}
    if 'lower class boundary' in a and k:
        return {'tech': cl[k - 1][0] - u}
    if 'upper class boundary' in a and k:
        return {'tech': cl[k - 1][1] + u}
    if 'midpoint' in a and k:
        return {'tech': (cl[k - 1][0] + cl[k - 1][1]) / 2}
    if 'relative frequency' in a and k:
        return {'frac': Fraction(int(cl[k - 1][2]), int(n))}
    if 'cumulative frequency' in a and k:
        return {'tech': sum(c[2] for c in cl[:k])}
    if re.search(r'frequency of (the )?\w+ class', a) and k:
        return {'tech': cl[k - 1][2]}
    if 'frequency of each class' in a:
        return {'tech': [c[2] for c in cl]}
    m = re.search(r'interval that contains the score, (-?[\d.]+)', ask)
    if m:
        v = float(m.group(1))
        for lo, hi, f in cl:
            if lo - u <= v < hi + u:
                return {'tech': [lo, hi]}
        return ('mismatch', f'{v} is in no class')
    m = re.search(r'number of scores between (-?[\d.]+) and (-?[\d.]+)', ask)
    if m:
        lo, hi = float(m.group(1)), float(m.group(2))
        return {'tech': sum(c[2] for c in cl if c[0] >= lo - u - 1e-9 and c[1] <= hi + u + 1e-9)}
    return None


def grouped(cl):
    mids = [(a + b) / 2 for a, b, f in cl]
    fr = [f for a, b, f in cl]
    n = sum(fr)
    mean = sum(m * f for m, f in zip(mids, fr)) / n
    var = sum(f * (m - mean) ** 2 for m, f in zip(mids, fr)) / (n - 1)
    return mean, var


# ---------- distributions ----------

def prob_table(q):
    rows = copy_rows(q)
    if rows and all(len(r) == 2 for r in rows):
        return [r[0] for r in rows], [r[1] for r in rows]
    m = re.search(r'x \|(.*)\n\s*P \( X = x \)[^|]*\|(.*)', q)
    if m:
        xs = [nums(c)[0] for c in m.group(1).split('|') if nums(c)]
        ps = []
        for c in m.group(2).split('|'):
            v = nums(c)
            if len(v) == 2 and '.' not in c:
                ps.append(v[0] / v[1])          # '1 8' is 1/8 with the bar lost
            elif v:
                ps.append(v[0])
        return xs, ps
    return None


def plans(q):
    rows = copy_rows(q)
    if not rows or not all(len(r) == 4 for r in rows):
        return None
    A = [(r[0], r[1]) for r in rows]
    B = [(r[2], r[3]) for r in rows]
    return A, B


def moments(pairs):
    E = sum(x * p for x, p in pairs)
    V = sum(p * (x - E) ** 2 for x, p in pairs)
    return E, V


# ---------- empirical rule ----------

EMP = {-3: .15, -2: 2.5, -1: 16, 0: 50, 1: 84, 2: 97.5, 3: 99.85}


def empirical(text):
    t = text.replace('−', '-')
    m = re.search(r'mean of \$?\s*(-?[\d.,]+)[^.]*?standard deviation of \$?\s*([\d.,]+)', t)
    if not m:
        return None
    mu, sd = float(m.group(1).replace(',', '')), float(m.group(2).replace(',', ''))
    q = t[m.end():]
    k = lambda v: round((v - mu) / sd, 6)
    m2 = re.search(r'between \$?\s*(-?[\d.,]+)[^\d$]*and \$?\s*(-?[\d.,]+)', q)
    if m2:
        a, b = k(float(m2.group(1).replace(',', ''))), k(float(m2.group(2).replace(',', '')))
        if a in EMP and b in EMP:
            return EMP[b] - EMP[a]
        return None
    m2 = re.search(r'(no more than|no less than|at most|at least|greater than|more than|above|less than|below|exceed) \$?\s*(-?[\d.,]+)', q)
    if m2:
        z = k(float(m2.group(2).replace(',', '')))
        if z not in EMP:
            return None
        return 100 - EMP[z] if m2.group(1) in ('greater than', 'more than', 'above', 'no less than', 'at least', 'exceed') else EMP[z]
    return None


def chebyshev(text):
    t = text.replace('−', '-')
    m = re.search(r'mean of \$?\s*(-?[\d.,]+)[^.]*?standard deviation of \$?\s*([\d.,]+)', t)
    if not m:
        return None
    mu, sd = float(m.group(1).replace(',', '')), float(m.group(2).replace(',', ''))
    q = t[m.end():]
    m2 = re.search(r'at least ([\d.]+) ?%', q)
    if m2 and 'range' in q:
        p = float(m2.group(1)) / 100
        kk = round(math.sqrt(1 / (1 - p)), 1)     # 88.9 % is k = 3
        return [mu - kk * sd, mu + kk * sd]
    m2 = re.search(r'between \$?\s*(-?[\d.,]+)[^\d$]*and \$?\s*(-?[\d.,]+)', q)
    if m2:
        kk = (float(m2.group(2).replace(',', '')) - mu) / sd
        return (1 - 1 / kk ** 2) * 100
    return None


# ---------- the dispatcher ----------

def handle(exe, seed, p, i):
    q = p['q'] or ''
    qd = p['qd'] or ''
    desc = p['desc'] or ''
    ask = (qd + ' ' + desc).strip()
    full = q + ' ' + ask
    key = p['key']
    if any(w in full for w in TF) or key in ('True', 'False'):
        return ('skip', 'true/false')
    if (key.startswith('Display') and 'Lower Class Limit' not in key) or key.startswith('Correct Answer') or not key.strip():
        return ('skip', 'table or graph answer')
    global SEED
    SEED = seed
    fn = globals().get('h_' + exe)
    return fn(q, ask, full, key) if fn else None


def h_MEASURE(q, ask, full, key):
    a = ask.lower()
    x = copy_list(q)
    if 'mean, median, and mode' in a and x:
        mo = modes(x)
        mean, med = st.mean(x), st.median(x)
        if 'No mode' in key or 'No Mode' in key:
            return {'tech': [mean, med]} if not mo else ('mismatch', f'key says no mode; modes {mo}')
        kn = dp_core.parse_key(key)[0]
        if len(kn) != 2 + len(mo):
            return ('mismatch', f'key {key!r}; modes {mo}')
        ok = dp_core.same(mean, *kn[0]) and dp_core.same(med, *kn[1])
        ok_mo = sorted(round(v, 6) for v, _ in kn[2:]) == [round(v, 6) for v in mo]
        if ok and ok_mo:
            return ('match', '')
        return {'tech': [mean, med] + [v for v, _ in kn[2:]]} if ok_mo else ('mismatch', f'key {key!r}; modes {mo}')
    if re.search(r'unimodal, bimodal', a) and x:
        mo = modes(x)
        if key.strip() == 'No Mode':
            return ('match', '') if not mo else ('mismatch', f'key No Mode; modes {mo}')
        kn = [v for v, _ in dp_core.parse_key(re.sub(r'Mode \d+ =', 'Mode =', key))[0]]
        kind = {1: 'Unimodal', 2: 'Bimodal'}.get(len(mo), 'Multimodal')
        if sorted(kn) == mo and key.startswith(kind):
            return ('match', '')
        return ('mismatch', f'key {key!r}; modes {mo}')
    if 'mean of the given data' in a and x:
        return {'tech': st.mean(x)}
    if 'median of the given data' in a and x:
        return {'tech': st.median(x)}
    if 'weights and data values' in a:
        rows = copy_rows(q)
        return {'tech': sum(w * v for w, v in rows) / sum(w for w, v in rows)}
    m = re.search(r'([\d.]+) % trimmed mean', a)
    if m and x:
        x = sorted(x)
        k = int(round(float(m.group(1)) / 100 * len(x)))
        return {'tech': st.mean(x[k:len(x) - k])}
    m = re.search(r'(two|three)-period moving average for year (\d+)', a)
    if m:
        rows = copy_rows(q)
        w = 2 if m.group(1) == 'two' else 3
        yrs = [r[0] for r in rows]
        j = yrs.index(float(m.group(2)))
        return {'tech': st.mean(r[1] for r in rows[j - w + 1:j + 1])}
    if 'Estimate the mean' in full or 'equal to the midpoint' in full:
        cl = classes_from(q)
        if cl:
            return {'tech': grouped(cl)[0]}
    m = re.search(r'placed (\d+) charges[^$]*\$ ([\d.]+)|mean cost for each item[^$]*\$ ([\d.]+) \. He bought a total of (\d+)', full)
    if m and x:
        n, mean = (int(m.group(1)), float(m.group(2))) if m.group(1) else (int(m.group(4)), float(m.group(3)))
        return {'tech': n * mean - sum(x)}
    if 'Calculate the GPA' in full:
        g = re.findall(r'\b([ABCDF]) \( (\d+) hours\)', full)
        pts = {'A': 4, 'B': 3, 'C': 2, 'D': 1, 'F': 0}
        return {'tech': sum(pts[c] * int(h) for c, h in g) / sum(int(h) for c, h in g)}
    if 'weighted average balance' in full:
        days = {'January': 31, 'February': 28, 'March': 31, 'April': 30, 'May': 31, 'June': 30, 'July': 31,
                'August': 31, 'September': 30, 'October': 31, 'November': 30, 'December': 31}
        bal = re.findall(r'(January|February|March|April|May|June|July|August|September|October|November|December) \| \$ ([\d.,]+)', q)
        if bal:
            return {'tech': sum(days[mn] * float(b.replace(',', '')) for mn, b in bal) / sum(days[mn] for mn, b in bal)}
    return None


def h_MEASDISP(q, ask, full, key):
    a = ask.lower()
    m = re.findall(r'([A-Z][\w\' ]+?): Standard deviation of stock prices = \$ ([\d.,]+)', full)
    if m and 'stable' in full:
        return pick(key, [w.strip() for w, v in m], [float(v.replace(',', '')) for w, v in m], False)
    x = copy_list(q)
    if not x:
        return None
    if 'range, population variance, and population standard deviation' in a:
        return {'tech': labeled(key, {'range': max(x) - min(x), 'variance': pvar(x), 'deviation': math.sqrt(pvar(x))})}
    if 'sample variance' in a:
        return {'tech': svar(x)}
    if 'sample standard deviation' in a:
        return {'tech': math.sqrt(svar(x)), 'square root of the rounded variance': math.sqrt(rhu(svar(x), 1))}
    if 'value of the range' in a:
        return {'tech': max(x) - min(x)}
    return None


def h_APPLYSTD(q, ask, full, key):
    a = full.lower()
    if 'empirical rule' in a:
        v = empirical(full)
        return {'tech': v} if v is not None else None
    if 'chebyshev' in a:
        v = chebyshev(full)
        return {'tech': v} if v is not None else None
    m = re.search(r'has the (larger|smaller) spread', a)
    if m:
        rows = copy_rows(q)
        A = [r[0] for r in rows]
        B = [r[1] for r in rows if len(r) > 1]
        cv = lambda d: math.sqrt(svar(d)) / st.mean(d)
        return pick(key, ['Data Set A', 'Data Set B'], [cv(A), cv(B)], m.group(1) == 'larger')
    if 'coefficient of variation' in a:
        rows = copy_rows(q)
        A = [r[0] for r in rows]
        B = [r[1] for r in rows if len(r) > 1]
        cv = lambda d: math.sqrt(svar(d)) / st.mean(d) * 100
        cvr = lambda d: rhu(math.sqrt(svar(d)), dp(d) + 1) / rhu(st.mean(d), dp(d) + 1) * 100
        return {'tech': [cv(A), cv(B)], 'rounded mean and s': [cvr(A), cvr(B)]}
    if 'frequency distribution' in a and ('standard deviation' in a or 'variance' in a):
        cl = classes_from(q.split('Copy Data')[0]) if False else None
        rows = copy_rows(q)
        cl = [tuple(r) for r in rows] if rows and all(len(r) == 3 for r in rows) else None
        if not cl:
            return None
        mean, var = grouped(cl)
        sd = math.sqrt(var)
        r = dp(nums(q.split('Copy Data')[1])) + 1
        return {'tech': labeled(key, {'mean': mean, 'variance': var, 'deviation': sd}),
                'live: variance = rounded sd squared': labeled(key, {'mean': mean, 'variance': rhu(sd, r) ** 2, 'deviation': sd})}
    m = re.search(r'composed of (\d+) [^.]*? of whom (\d+)', full)
    if m:
        return {'tech': Fraction(int(m.group(2)), int(m.group(1)))}
    m = re.search(r'A sample of (\d+) [^.]*\. (\d+) of those surveyed', full)
    if m:
        return {'tech': Fraction(int(m.group(2)), int(m.group(1)))}
    return None


def h_FREQDIST(q, ask, full, key):
    if key.startswith('Display Answer') and 'Lower Class Limit' in key:
        return check_table(q, ask, key)
    return freq_part(q, ask, key)


def check_table(q, ask, key):
    """A finished frequency table in the key: every column must follow from the raw data,
    the first class and the class width."""
    head = [h.strip() for h in key.split('\n')[0].replace('Display Answer', '').split('|') if h.strip()]
    rows = []
    for ln in key.split('\n')[1:]:
        cells = [c.strip() for c in ln.split('|')]
        if len(cells) >= len(head) and nums(cells[0]):
            rows.append(dict(zip(head, cells)))
    data = copy_list(q)
    m = re.search(r'class width of ([\d.]+)', ' '.join(p_['desc'] for p_ in SEED['parts']) + ' ' + ask)
    if not rows or not data or not m:
        return None
    w = float(m.group(1))
    lo0 = nums(rows[0]['Lower Class Limit'])[0]
    hi0 = nums(rows[0]['Upper Class Limit'])[0]
    u = (lo0 + w - hi0) / 2
    n = len(data)
    cum = 0
    for j, r in enumerate(rows):
        lo, hi = lo0 + j * w, hi0 + j * w
        f = sum(1 for v in data if lo - u <= v < hi + u)
        cum += f
        want = {'Lower Class Limit': lo, 'Upper Class Limit': hi, 'Frequency': f, 'Lower Class Boundary': lo - u,
                'Upper Class Boundary': hi + u, 'Midpoint': (lo + hi) / 2, 'Cumulative Frequency': cum}
        for col, v in want.items():
            if col in r and nums(r[col]) and abs(nums(r[col])[0] - v) > 1e-6:
                return ('mismatch', f'class {j + 1} {col}: key {r[col]}, calculator {v}')
        if 'Relative Frequency' in r and nums(r['Relative Frequency']):
            parts = nums(r['Relative Frequency'])
            got = Fraction(int(parts[0]), int(parts[1])) if len(parts) == 2 else Fraction(parts[0]).limit_denominator(1000)
            if got != Fraction(f, n):
                return ('mismatch', f'class {j + 1} relative frequency: key {r["Relative Frequency"]}, calculator {Fraction(f, n)}')
    if cum != n:
        return ('mismatch', f'the classes hold {cum} of the {n} values')
    return ('match', '')


def h_DRNDVAR(q, ask, full, key):
    a = ask.lower()
    if 'plan' in a:
        pl = plans(q)
        if not pl:
            return None
        (EA, VA), (EB, VB) = moments(pl[0]), moments(pl[1])
        if 'higher payout' in a:
            best = 'Plan A' if EA > EB else 'Plan B'
        else:
            best = 'Plan A' if VA < VB else 'Plan B'
        return ('match', '') if key.strip() == best else ('mismatch', f'key {key}; E {EA:.0f}/{EB:.0f}, var {VA:.3g}/{VB:.3g}')
    if 'discrete probability distribution' in a and 'Determine whether' in ask:
        t = prob_table(q)
        if not t:
            return None
        ps = t[1]
        ok = all(0 <= v <= 1 for v in ps) and abs(sum(ps) - 1) < 1e-9
        return ('match', '') if key.startswith('Yes') == ok else ('mismatch', f'key {key[:40]}; sum {sum(ps)}')
    t = prob_table(q)
    if not t:
        return None
    pairs = list(zip(*t))
    E, V = moments(pairs)
    if 'expected value' in a:
        return {'tech': E}
    if 'standard deviation' in a:
        return {'tech': math.sqrt(V), 'hand': math.sqrt(rhu(V, 6))}
    if 'variance' in a:
        return {'tech': V}
    m = re.search(r'P \( X (≤|<|≥|>|=) (-? ?[\d.]+) \)', ask.replace('−', '-'))
    if m:
        k = float(m.group(2).replace(' ', ''))
        op = {'≤': lambda x: x <= k, '<': lambda x: x < k, '≥': lambda x: x >= k, '>': lambda x: x > k, '=': lambda x: x == k}[m.group(1)]
        return {'tech': sum(p for x, p in pairs if op(x))}
    return None


def boxes(text):
    """[(max, min, q1, q2, q3)] for each box plot written into the text."""
    return [tuple(map(float, b)) for b in re.findall(
        r'([\d.]+) ","boxminvaltext":" ([\d.]+) ","q1valtext":" ([\d.]+) ","q2valtext":" ([\d.]+) ","q3valtext":" ([\d.]+) "', text)]


def stem_leaf(q):
    m = re.search(r'Key: (\d+) \| (\d+) = ([\d.]+)', q)
    rows = copy_rows(q)
    if not m or not rows:
        return None
    a, b, v = int(m.group(1)), int(m.group(2)), float(m.group(3))
    if abs(v - (a * 10 + b)) < 1e-9:
        f = lambda st_, lf: st_ * 10 + lf
    elif abs(v - (a + b / 10)) < 1e-9:
        f = lambda st_, lf: st_ + lf / 10
    elif abs(v - (a * 100 + b * 10)) < 1e-9:
        f = lambda st_, lf: st_ * 100 + lf * 10
    else:
        return None
    return [f(r[0], lf) for r in rows for lf in r[1:]]


def pick(key, names, values, want_max):
    """key names the option with the largest (or smallest) value."""
    if len(set(values)) < len(values):
        return ('skip', 'tie: ' + key[:30])
    best = names[values.index(max(values) if want_max else min(values))]
    return ('match', '') if key.strip().startswith(best) else ('mismatch', f'key {key[:50]!r}; calculator picks {best} ({values})')


def h_MEASREL(q, ask, full, key):
    t = full.replace('−', '-')
    t = re.sub(r'(z -score (?:for a motel is|of)) - ', r'\1 -', t)
    a = ask.lower()
    sl = stem_leaf(q)
    if sl and 'quartile' in a:
        j = {'first': .25, 'second': .5, 'third': .75}
        m = re.search(r'(first|second|third) quartile', a)
        if m:
            return {'tech': approx_pct(sl, j[m.group(1)]) if m.group(1) != 'second' else st.median(sl)}
    bx = boxes(full)
    if len(bx) == 2 and 'Data Set A and Data Set B' in full:
        names = ['Data Set A', 'Data Set B']
        if 'largest value' in a:
            return pick(key, names, [b[0] for b in bx], True)
        if 'smallest value' in a:
            return pick(key, names, [b[1] for b in bx], False)
        m = re.search(r'(largest|smallest) variation', a)
        if m:
            iqr = [b[4] - b[2] for b in bx]
            rng = [b[0] - b[1] for b in bx]
            r1 = pick(key, names, iqr, m.group(1) == 'largest')
            r2 = pick(key, names, rng, m.group(1) == 'largest')
            if r1[0] == 'match' and r2[0] == 'match':
                return r1
            if r1[0] == 'match' or r2[0] == 'match':
                return ('skip', 'the IQR and the range disagree on the larger spread')
            return r1
    if len(bx) == 1 and 'best description of the distribution' in a:
        mx, mn, q1, q2, q3 = bx[0]
        if abs((q2 - q1) - (q3 - q2)) < 1e-9 and abs((q1 - mn) - (mx - q3)) < 1e-9:
            shape = 'symmetric'
        elif (q3 - q2) + (mx - q3) > (q2 - q1) + (q1 - mn):
            shape = 'skewed right'
        else:
            shape = 'skewed left'
        return ('match', '') if shape in key else ('mismatch', f'key {key!r}; box {bx[0]} looks {shape}')
    m = re.findall(r'(\w+) got a score of ([\d.]+) ; this version has a mean of ([\d.]+) and a standard deviation of ([\d.]+)', t)
    if m:
        return pick(key, [w for w, *_ in m], [(float(x) - float(mu)) / float(sd) for w, x, mu, sd in m], True)
    m = re.search(r'popcorn is supposed to be ([\d.]+) ounces with an allowable deviation of ([\d.]+).*?potato chips is supposed to be ([\d.]+) ounces with an allowable deviation of ([\d.]+).*?popcorn [^.]*weight of ([\d.]+).*?potato chips [^.]*weight of ([\d.]+)', t)
    if m:
        pm, pd, cm, cd, pw, cw = map(float, m.groups())
        zp, zc = abs((pw - pm) / pd), abs((cw - cm) / cd)
        return pick(key, ['The popcorn', 'The potato chip'], [zp, zc], False)
    m = re.search(r'x = (-?[\d.]+) , where (?:μ|x ‾) = (-?[\d.]+) , (?:σ|s) = ([\d.]+)', t)
    if m:
        x, mu, s = map(float, m.groups())
        return {'tech': (x - mu) / s}
    m = re.search(r'sample mean is (-?[\d.]+) and the sample standard deviation is ([\d.]+)\s*\. Calculate the z -score given that x = (-?[\d.]+)', t)
    if m:
        mu, s, x = map(float, m.groups())
        return {'tech': (x - mu) / s}
    x = copy_list(q)
    if x and 'Copy Data' in q:
        x = [v for v in x]
        if 'five-number summary' in a:
            return {'tech': five(x), '_listed': True}
        if 'interquartile range' in a:
            f = five(x)
            return {'tech': f[3] - f[1]}
        if 'outlier' in a:
            f = five(x)
            iqr = f[3] - f[1]
            out = sorted(v for v in x if v < f[1] - 1.5 * iqr or v > f[3] + 1.5 * iqr)
            if key.startswith('No'):
                return ('match', '') if not out else ('mismatch', f'key {key}; outliers {out}')
            kn = [v for v, _ in dp_core.parse_key(key)[0]]
            return ('match', '') if sorted(kn) == out else ('mismatch', f'key {key}; outliers {out}')
        m = re.search(r'represents the (\d+) (?:st|nd|rd|th)', ask)
        if m:
            return {'tech': approx_pct(x, int(m.group(1)) / 100)}
        m = re.search(r'percentile of an? [a-z ]*?(-?[\d.]+)', ask)
        if m:
            v = float(m.group(1))
            below = sum(1 for u in x if u < v)
            eq = sum(1 for u in x if u == v)
            return {'tech': (below + eq) / len(x) * 100}     # the keys count the value itself
        if 'box plot' in a:
            return ('skip', 'graph answer')
    # a box plot given by its five numbers
    bp = re.findall(r'"boxminvaltext":" ([\d.]+) ","q1valtext":" ([\d.]+) ","q2valtext":" ([\d.]+) ","q3valtext":" ([\d.]+) "', full)
    if bp and 'players' in full:
        mx = float(re.match(r'\s*([\d.]+)', p_desc_first(full)).group(1)) if p_desc_first(full) else None
        lo, q1, q2, q3 = map(float, bp[0])
        n = int(re.search(r'has (\d+) players', full).group(1))
        if 'interquartile range' in a or 'interquartile range' in t.lower():
            return {'tech': q3 - q1}
        if 'median weight' in t.lower():
            return {'tech': q2}
        pts = [lo, q1, q2, q3, mx]
        m = re.search(r'(less than or equal to|at most|greater than or equal to|at least|more than|less than) (\d+) pounds', t)
        if m and float(m.group(2)) in pts:
            j = pts.index(float(m.group(2)))
            share = .25 * j if m.group(1) in ('less than or equal to', 'at most', 'less than') else .25 * (4 - j)
            return {'tech': share * 100} if 'percentage' in t.lower() else {'tech': share * n}
        m = re.search(r'between (\d+) and (\d+) pounds', t)
        if m:
            pts = [lo, q1, q2, q3, mx]
            a_, b_ = float(m.group(1)), float(m.group(2))
            share = sum(.25 for j in range(4) if pts[j] >= a_ and pts[j + 1] <= b_)
            if 'percentage' in t.lower():
                return {'tech': share * 100}
            return {'tech': share * n, 'whole': math.floor(share * n), 'up': math.ceil(share * n)}
    return h_MEASREL_words(t, a, key)


def p_desc_first(full):
    m = re.search(r'\?\s+([\d.]+) ","boxmin', full)
    return m.group(1) if m else None


def h_MEASREL_words(t, a, key):
    # lottery
    m = re.search(r'sample of (\d+) residents[^.]*\. (\d+) of the residents responded with \$ 0 \. The mean expenditure for the remaining residents was \$ ([\d.]+) \. The largest expenditure was \$ ([\d.]+)', t)
    if m:
        n, z, mean, big = int(m.group(1)), int(m.group(2)), float(m.group(3)), float(m.group(4))
        if 'range' in a:
            return {'tech': big}
        if 'median' in a or 'mode' in a:
            return {'tech': 0 if z > n / 2 else None}
        if 'mean of the' in a:
            return {'tech': (n - z) * mean / n}
        if 'did not purchase any' in a:
            return {'tech': Fraction(z, n)}
    # motels and salaries: mean and standard deviation with z-scores and percentiles
    m = re.search(r'mean (?:rate is computed to be|salary at [^$]*is) \$ ([\d,.]+) (?:and|with) the standard deviation (?:is|of) \$ ([\d,.]+)', t) or \
        re.search(r'mean salary [^$]*\$ ([\d,.]+) with a standard deviation of \$ ([\d,.]+)', t)
    if m:
        mu, sd = float(m.group(1).replace(',', '')), float(m.group(2).replace(',', ''))
        m2 = re.search(r'z -score for a [a-z]+ charging \$ ([\d,.]+)', t)
        if m2:
            return {'tech': (float(m2.group(1).replace(',', '')) - mu) / sd}
        m2 = re.search(r'z -score (?:for a motel is|of) (-?[\d.]+)', t)
        if m2:
            return {'tech': mu + float(m2.group(1)) * sd}
        m2 = re.search(r'How many motels charged (at least |less than )?\$ ([\d,.]+)( or less)?', t)
        if m2:
            price = m2.group(2)
            n = int(re.search(r'sample of (\d+) motels', t).group(1))
            pm = re.search(r'\$ %s per night which is the (\d+) ' % re.escape(price), t)
            if pm:
                pc = int(pm.group(1)) / 100
                return {'tech': n * (1 - pc) if m2.group(1) == 'at least ' else n * pc}
    # television hours
    m = re.search(r'([A-Z][a-z-]+(?:-[a-z]+)?) of the families in the sample turned on the television for ([\d.]+) hours or less[^.]*\. The (\d+) (?:st|nd|rd|th) [a-z ]+ percentile of the data is ([\d.]+)', t)
    if m:
        cnt = words_to_int(m.group(1))
        pct = int(m.group(3))
        if 'how many families are in the sample' in a:
            return {'tech': cnt / (pct / 100)}
        if 'fiftieth percentile' in a or '50 th' in a:
            return {'tech': float(re.search(r'median is ([\d.]+)', t).group(1))}
    # supermarket
    m = re.search(r'sample of (\d+) of its customers.*?the (\d+) (?:st|nd|rd|th) [a-z ]+ and (\d+) (?:st|nd|rd|th) [a-z ]+ percentiles were computed to be ([\d.]+) minutes and ([\d.]+) minutes.*?range of the data was ([\d.]+) minutes and the fastest anyone was checked out was ([\d.]+) minutes', t)
    if m:
        n, p1, p2, v1, v2, rg, fast = int(m.group(1)), int(m.group(2)), int(m.group(3)), float(m.group(4)), float(m.group(5)), float(m.group(6)), float(m.group(7))
        if 'longest time' in a:
            return {'tech': fast + rg}
        m2 = re.search(r'how many customers waited ([\d.]+) minutes or less', a)
        if m2:
            v = float(m2.group(1))
            pc = p1 if v == v1 else p2 if v == v2 else None
            return {'tech': n * pc / 100} if pc else None
        if 'what percentage of the customers were checked out between' in a:
            return {'tech': abs(p1 - p2)}
    # long-distance calls
    m = re.search(r'total of (\d+) long distance calls[^.]*\. ([A-Z][a-z-]+) of the calls were less than or equal to (\d+) minutes', t)
    if m:
        n, cnt, mins = int(m.group(1)), words_to_int(m.group(2)), int(m.group(3))
        m2 = re.search(r'calls of (\d+) minutes in duration correspond to approximately what percentile', a)
        if m2 and int(m2.group(1)) == mins:
            return {'tech': cnt / n * 100}
        m2 = re.search(r'percentage of the calls were greater than (\d+) minutes', a)
        if m2 and int(m2.group(1)) == mins:
            return {'tech': 100 - round(cnt / n * 100), 'exact': (n - cnt) / n * 100}
    return None


WORDS = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
         'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12}


def words_to_int(w):
    w = w.lower()
    if w.isdigit():
        return int(w)
    return sum(WORDS.get(part, 0) for part in w.split('-'))


# fractions-only keys (relative frequency '19' = 1/9)
_grade = dp_core.grade_part


def grade_part(routes, key, listed=False):
    if isinstance(routes, dict) and 'frac' in routes:
        fr = routes['frac']
        d = re.sub(r'\D', '', key)
        if dp_core.fraction_ok(d, fr) and d:
            return 'match', ''
        return 'mismatch', f'key {key!r}; relative frequency {fr}'
    return _grade(routes, key, listed)


dp_core.grade_part = grade_part

if __name__ == '__main__':
    dp_core.run(sys.modules[__name__], sys.argv[1:] or EXES, 'describe')
