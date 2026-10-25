"""Regression: fitting the line (FITMODEL), inference on the slope (REGANAL) and multiple
regression output (MULTREG). SCPLOT and INDIREG are concept questions and are skipped.

Routes. Technology: exact least squares from the data. By hand, as the solutions work:
the slope rounded to three (FITMODEL) or four (REGANAL) places before the intercept, the
prediction from the rounded b0 and b1, r rounded to four places before squaring, SSE from
four-place predictions and squares, s_e^2 and s_b1^2 rounded to three places, s_b1 to three,
and t from the table to three places."""
import math
import re

import numpy as np
from scipy import stats

from harness import key_numbers, rhu
from tabgrade import MINUS, cell_num, grade_num, pipe_rows

EXES = ['FITMODEL', 'REGANAL', 'MULTREG', 'SCPLOT', 'INDIREG']


def pairs(text):
    """(x, y) from the summation table (rows between the 'Summation' header and 'Sum'),
    else from two horizontal rows."""
    rows = pipe_rows(text)
    xs, ys, inside = [], [], False
    for r in rows:
        if 'summation' in r[0].lower():
            inside = True
            continue
        if inside:
            if r[0].strip().lower() == 'sum':
                break
            a, b = cell_num(r[1]), cell_num(r[2])
            if a is not None and b is not None:
                xs.append(a)
                ys.append(b)
    if xs:
        return np.array(xs), np.array(ys)
    num_rows = [[cell_num(c) for c in r[1:]] for r in rows if len(r) > 3 and all(cell_num(c) is not None for c in r[1:])]
    if len(num_rows) >= 2:
        return np.array(num_rows[0]), np.array(num_rows[1])
    raise ValueError('no x, y data')


def fit(x, y):
    n = len(x)
    Sxx = float(((x - x.mean()) ** 2).sum())
    Sxy = float(((x - x.mean()) * (y - y.mean())).sum())
    Syy = float(((y - y.mean()) ** 2).sum())
    b1 = Sxy / Sxx
    b0 = y.mean() - b1 * x.mean()
    r = Sxy / math.sqrt(Sxx * Syy)
    sse = float(((y - (b0 + b1 * x)) ** 2).sum())
    return dict(n=n, Sxx=Sxx, Sxy=Sxy, Syy=Syy, b1=b1, b0=b0, r=r, sse=sse, sx=float(x.sum()), sy=float(y.sum()))


def hand_variants(x, y):
    """Slope by the summation formula with (sum x)^2/n and (sum x)(sum y)/n rounded to k
    places, as some solutions do; k=None is unrounded."""
    n = len(x)
    sx, sy = float(x.sum()), float(y.sum())
    sxx, sxy, syy = float((x * x).sum()), float((x * y).sum()), float((y * y).sum())
    out = []
    for k in (None, 4, 3, 2):
        R = (lambda v: v) if k is None else (lambda v, k=k: rhu(v, k))
        Sxx = sxx - R(sx * sx / n)
        Sxy = sxy - R(sx * sy / n)
        Syy = syy - R(sy * sy / n)
        b1 = Sxy / Sxx
        r = Sxy / math.sqrt(Sxx * Syy) if Sxx * Syy > 0 else float('nan')
        out.append((k, b1, r))
    return out


def at_x(desc):
    m = re.search(r'x = (-?\d+(?:\.\d+)?)', desc.replace(MINUS, '-').replace('- ', '-'))
    return float(m.group(1)) if m else None


def grade_fitmodel(seed):
    p0 = seed['parts'][0]
    x, y = pairs((p0['q'] or '') + '\n' + (p0['qd'] or ''))
    f = fit(x, y)
    n = f['n']
    b1h = rhu(f['b1'], 3)
    b0h = (f['sy'] - b1h * f['sx']) / n
    b1h4 = rhu(f['b1'], 4)
    b0h4 = (f['sy'] - b1h4 * f['sx']) / n
    V = hand_variants(x, y)
    sx, sy = f['sx'], f['sy']

    def b0_of(b1):
        return (sy - rhu(b1, 3) * sx) / n
    slope_r = [('technology', f['b1'])] + [(f'sums/n to {k}', b1) for k, b1, _ in V[1:]]
    icpt_r = [('technology', f['b0']), ('rounded-slope', b0h), ('slope to 4', b0h4)] + \
        [(f'sums/n to {k}, rounded slope', b0_of(b1)) for k, b1, _ in V[1:]]
    r2_r = [('technology', f['r'] ** 2), ('r to 4 squared', rhu(f['r'], 4) ** 2), ('r to 3 squared', rhu(f['r'], 3) ** 2)] + \
        [(f'sums/n to {k}, r to 4 squared', rhu(r, 4) ** 2) for k, _, r in V[1:] if r == r] + \
        [(f'sums/n to {k}', r ** 2) for k, _, r in V[1:] if r == r]

    def yhat_r(xv):
        return [('technology', f['b0'] + f['b1'] * xv), ('rounded b0, b1', rhu(b0h, 3) + b1h * xv),
                ('b0 from rounded slope', b0h + b1h * xv)] + \
            [(f'sums/n to {k}, rounded b0, b1', rhu(b0_of(b1), 3) + rhu(b1, 3) * xv) for k, b1, _ in V[1:]]
    out = []
    for p in seed['parts']:
        desc, key = p['desc'] or p['qd'] or '', p['key']
        d = desc.lower()
        k = key.strip().lower()
        if 'at x = 0' in d and 'determine the value of the dependent' in d:
            out.append(('match', '') if k == 'b0' else ('mismatch', f'y^ at x=0: key {key}, should be b0'))
        elif 'not all points predicted' in d:
            out.append(('match', '') if k == 'false' else ('mismatch', f'not-all-points: key {key}, should be False'))
        elif 'all points predicted' in d:
            out.append(('match', '') if k == 'true' else ('mismatch', f'all-points: key {key}, should be True'))
        elif 'increased by one unit' in d and 'substitute' not in d:
            out.append(('match', '') if k == 'b1' else ('mismatch', f'one-unit change: key {key}, should be b1'))
        elif 'estimated slope' in d or ('increased by one unit' in d):
            out.append(grade_num(key, slope_r, 'slope'))
        elif 'y -intercept' in d or 'intercept' in d:
            g = grade_num(key, icpt_r, 'intercept')
            if g[0] in ('mismatch', 'off-by-one'):
                down = math.floor(abs(f['b1']) * 1000 + 1e-9) / 1000 * (1 if f['b1'] >= 0 else -1)
                if abs(abs(f['b1']) * 1000 % 1 - 0.5) < 1e-6 and key_numbers(key) and \
                        round((sy - down * sx) / n, 3) == key_numbers(key)[0][0]:
                    g = ('live-rounding', f'intercept: key {key} follows the slope {f["b1"]:.4f} rounded down to {down}')
            out.append(g)
        elif 'coefficient of determination' in d:
            out.append(grade_num(key, r2_r, 'r^2'))
        elif 'estimated value of y' in d:
            xv = at_x(desc)
            out.append(grade_num(key, yhat_r(xv), f'y^({xv})'))
        elif 'error prediction' in d:
            xv = at_x(desc)
            idx = [i for i in range(n) if abs(x[i] - xv) < 1e-9]
            if not idx:
                out.append(('skip', f'x = {xv} not in the data'))
                continue
            yo = float(np.mean(y[idx]))
            out.append(grade_num(key, [(n_, yo - v) for n_, v in yhat_r(xv)], f'error({xv})'))
        else:
            out.append(('skip', desc[:60]))
    return out


def ci_parts(key):
    m = re.search(r'Lower endpoint:\s*([^,]+),\s*Upper endpoint:\s*(.+)', key)
    return (m.group(1).strip(), m.group(2).strip()) if m else (None, None)


def worst(a, b):
    order = ['mismatch', 'unparsed', 'off-by-one', 'live-rounding', 'table-only', 'skip', 'match']
    return a if order.index(a[0]) <= order.index(b[0]) else b


def grade_reganal(seed):
    p0 = seed['parts'][0]
    x, y = pairs(p0['q'] or '')
    f = fit(x, y)
    n = f['n']
    # the b0, b1 the SSE part gives (four places)
    b0g = b1g = None
    for p in seed['parts']:
        m = re.search(r'b 0 = (-?\s?[\d.]+) and b 1 = (-?\s?[\d.]+)', (p['desc'] or '').replace(MINUS, '-'))
        if m:
            b0g, b1g = float(m.group(1).replace(' ', '')), float(m.group(2).replace(' ', ''))
    if b0g is None:
        b1g = rhu(f['b1'], 4)
        b0g = rhu((f['sy'] - b1g * f['sx']) / n, 4)
    yh4 = [rhu(b0g + b1g * xi, 4) for xi in x]
    sse_hand = sum(rhu(rhu(yi - h, 4) ** 2, 4) for yi, h in zip(y, yh4))
    sse_given = float(((y - (b0g + b1g * x)) ** 2).sum())
    se2_t = f['sse'] / (n - 2)
    se2_h = rhu(rhu(sse_hand, 3) / (n - 2), 3)
    sb2_t = se2_t / f['Sxx']
    sb2_h = rhu(se2_h / f['Sxx'], 3)
    out = []
    for p in seed['parts']:
        desc, key = p['desc'] or '', p['key']
        d = desc.lower()
        if 'sum of squared errors' in d:
            out.append(grade_num(key, [('technology', f['sse']), ('given b0, b1', sse_given), ('four-place table', sse_hand)], 'SSE'))
        elif 'variance of errors' in d:
            out.append(grade_num(key, [('technology', se2_t), ('given b0, b1', sse_given / (n - 2)),
                                       ('rounded SSE', rhu(sse_hand, 3) / (n - 2))], 's_e^2'))
        elif 'variance of slope' in d:
            out.append(grade_num(key, [('technology', sb2_t), ('rounded s_e^2', se2_h / f['Sxx'])], 's_b1^2'))
        elif 'confidence interval for the slope' in d:
            c = float(re.search(r'(\d+(?:\.\d+)?) % confidence', desc).group(1)) / 100
            tq = stats.t.ppf(1 - (1 - c) / 2, n - 2)
            lo_k, hi_k = ci_parts(key)
            if lo_k is None:
                out.append(('unparsed', key[:50]))
                continue
            me_t = tq * math.sqrt(sb2_t)
            sb_h = rhu(math.sqrt(sb2_h), 3)
            me_h = rhu(tq, 3) * sb_h
            me_h2 = rhu(tq, 3) * math.sqrt(sb2_h)
            r_lo = [('technology', f['b1'] - me_t), ('by hand', b1g - me_h), ('by hand, s_b1 unrounded', b1g - me_h2)]
            r_hi = [('technology', f['b1'] + me_t), ('by hand', b1g + me_h), ('by hand, s_b1 unrounded', b1g + me_h2)]
            out.append(worst(grade_num(lo_k, r_lo, 'CI lower'), grade_num(hi_k, r_hi, 'CI upper')))
        else:
            out.append(('skip', desc[:60]))
    return out


def equation_coefs(key):
    k = key.replace(MINUS, '-').replace(' ', '')
    k = k.split('=', 1)[1] if '=' in k else k
    terms = re.findall(r'([+-]?\d+(?:\.\d+)?)(x\d)?', k)
    out = {}
    for v, var in terms:
        out[var or 'b0'] = float(v)
    return out


def check_equation(key, coefs):
    got = equation_coefs(key)
    want = {'b0': coefs[0], **{f'x{i}': c for i, c in enumerate(coefs[1:], 1)}}
    if set(got) != set(want):
        return 'mismatch', f'equation terms: key {key}; computed {want}'
    bad = [k for k in want if rhu(float(want[k]), 3) != round(got[k], 3)]
    if not bad:
        return 'match', ''
    if all(abs(abs(float(want[k])) * 1000 % 1 - 0.5) < 1e-6 and abs(abs(float(want[k])) - abs(got[k])) <= 0.0005 + 1e-9 for k in bad):
        return 'live-rounding', f'equation: key {key}; ' + ', '.join(f'{k} = {float(want[k]):.4f}' for k in bad) + ' ends in 5, the key rounded down'
    if all(abs(want[k] - got[k]) <= 0.0015 for k in bad):
        return 'off-by-one', f'equation: key {key}; computed {want}'
    return 'mismatch', f'equation: key {key}; computed {want}'


def alpha_in(text):
    m = re.search(r'(\d*\.\d+) level', text)
    return float(m.group(1)) if m else None


def grade_multreg(seed):
    p0 = seed['parts'][0]
    rows = pipe_rows(p0['q'] or '')
    hdr = ' '.join(rows[0]).lower()
    out = []
    if 'significance f' in hdr:
        sig = None
        F = dfr = dfe = None
        for r in rows[1:]:
            if r[0].lower().startswith('regression'):
                dfr, F, sig = cell_num(r[1]), cell_num(r[4]), cell_num(r[5])
            if r[0].lower().startswith('residual'):
                dfe = cell_num(r[1])
        for p in seed['parts']:
            a = alpha_in(p['qd'] + ' ' + p['desc'])
            want = sig < a
            got = p['key'].strip().lower().startswith('yes')
            st = ('match', '') if got == want else ('mismatch', f'significance: key {p["key"]}; Significance F {sig} vs {a}')
            pf = stats.f.sf(F, dfr, dfe)
            if st[0] == 'match' and abs(pf - sig) > 5e-6:
                st = ('mismatch', f'table: Significance F {sig} but F {F} on ({dfr},{dfe}) gives {pf:.6f}')
            out.append(st)
        return out
    if 'coefficients' in hdr:
        coefs, pv = [], []
        for r in rows[1:]:
            if len(r) >= 5 and cell_num(r[1]) is not None:
                coefs.append(cell_num(r[1]))
                pv.append(cell_num(r[4]))
        for p in seed['parts']:
            d = (p['desc'] or '').lower()
            if 'regression equation' in d:
                out.append(check_equation(p['key'], coefs))
            elif 'eliminated' in d:
                a = alpha_in(d)
                drop = [i for i in range(1, len(pv)) if pv[i] > a]
                k = p['key'].replace(' ', '').lower()
                if not drop:
                    want = 'keepallvariables'
                elif len(drop) == 1:
                    want = f'x{drop[0]}'
                else:
                    want = f'x{max(drop, key=lambda i: pv[i])}'
                out.append(('match', '') if k == want else ('mismatch', f'eliminate: key {p["key"]}; p-values {pv[1:]} at {a}'))
            else:
                out.append(('skip', d[:60]))
        return out
    # raw data: x1 .. xk then y
    data = [[cell_num(c) for c in r] for r in rows[1:] if r and all(cell_num(c) is not None for c in r)]
    A = np.array(data)
    X = np.column_stack([np.ones(len(A)), A[:, :-1]])
    yv = A[:, -1]
    beta, *_ = np.linalg.lstsq(X, yv, rcond=None)
    k = X.shape[1] - 1
    nn = len(yv)
    sse = float(((yv - X @ beta) ** 2).sum())
    sst = float(((yv - yv.mean()) ** 2).sum())
    F = ((sst - sse) / k) / (sse / (nn - k - 1))
    pval = stats.f.sf(F, k, nn - k - 1)
    for p in seed['parts']:
        d = (p['desc'] or '').lower()
        if 'p -value' in d:
            out.append(grade_num(p['key'], [('technology', pval)], 'p-value'))
        elif 'statistically significant linear relationship' in d:
            a = alpha_in(d)
            if pval < a:
                out.append(check_equation(p['key'], list(beta)) if 'y^' in p['key'] else
                           ('mismatch', f'significance: key {p["key"]}; p {pval:.4f} < {a}'))
            else:
                out.append(('match', '') if 'not enough evidence' in p['key'].lower() else
                           ('mismatch', f'significance: key {p["key"][:50]}; p {pval:.4f} >= {a}'))
        else:
            out.append(('skip', d[:60]))
    return out


def grade_seed(rec, seed):
    e = rec['exe']
    if e == 'FITMODEL':
        return grade_fitmodel(seed)
    if e == 'REGANAL':
        return grade_reganal(seed)
    if e == 'MULTREG':
        return grade_multreg(seed)
    return [('skip', 'concept question')] * len(seed['parts'])
