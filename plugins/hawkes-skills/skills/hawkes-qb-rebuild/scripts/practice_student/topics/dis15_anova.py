"""One-way ANOVA from raw data (DIS 4e 15.1): critical value, F statistic, p-value, decision.

Spec:
  {"topic": "dis15_1_anova",
   "data": "A",          # the cell holding the data table the student sees (one column per group)
   "alpha": "B",         # optional fallback; the level is read from the text "significance level of 0.10"
   "decide": "cv" | "p", # how the decision screen's feedback says to decide
   "set": "VAR"}

Everything is worked out from the data table the student sees, never from key columns.

RIGHT routes
  critical value: technology (exact F quantile); Table H (4 places) at the listed denominator
    row, or the next smaller listed row when N - k is not a row (DIS 4e gives no instruction;
    see dis4_gate_common).
  F: exact; and from SST, SSE, MST, MSE rounded to four places as the Solution shows them.
  p-value: technology from the exact F; and from the F rounded to two places (the F the
    student typed in the step before).
WRONG (misconceptions; 'fb' is what the stored feedback should say)
  critical value: numerator and denominator swapped; k numerator df; another significance
    level; N - 1 denominator df; the mean of the two table rows around an unlisted N - k
    (interpolation, not taught in DIS 4e); the next LARGER listed row.
  F: SST / SSE; MSE / MST; MSE with N - 1.
  p-value: df swapped; doubled; left tail.
"""
import math
import re
from decimal import Decimal

from scipy import stats

from qrender import round_half_up
from topics import dis4_gate_common as G

TOPIC_NAMES = ('dis15_1_anova',)

FAMILY = {'cv': 'critical value', 'F': 'test statistic', 'p': 'p-value'}

TEXT_FAMILY = [('p', r'p-value'), ('cv', r'critical value'), ('F', r'value of the test statistic')]

ALPHAS = (0.10, 0.05, 0.025, 0.01, 0.005)


def family_of_text(question, prefix):
    for fam, pat in TEXT_FAMILY:
        if re.search(pat, question, re.I):
            return fam
    return None


def groups(cell):
    body = re.search(r'<tbody>(.*?)</tbody>', cell, re.S)
    if not body:
        raise ValueError('no data table in the data cell')
    cols = None
    for r in re.findall(r'<tr>(.*?)</tr>', body.group(1), re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)
        if cols is None:
            cols = [[] for _ in tds]
        for i, t in enumerate(tds):
            v = re.sub(r'<[^>]+>', '', t).replace('{,}', '').replace(',', '').replace('−', '-').strip()
            if v:
                cols[i].append(float(v))
    return cols


def alpha_of(q, row, spec):
    t = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), row)
    m = re.search(r'significance level of\s*(0?\.\d+)', t)
    if m:
        return float(m.group(1))
    sn = spec.get('set') or next(iter(q.sets))
    return float(q.cell(sn, spec['alpha'], row))


_cache = {}


def stats_of(q, row, spec):
    key = (getattr(q, 'path', id(q)), row, 'stats')
    if key in _cache:
        return _cache[key]
    sn = spec.get('set') or next(iter(q.sets))
    g = groups(q.cell(sn, spec.get('data', 'A'), row))
    k = len(g)
    N = sum(len(x) for x in g)
    allv = [v for x in g for v in x]
    gm = sum(allv) / N
    means = [sum(x) / len(x) for x in g]
    sds = [math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1)) for x, m in zip(g, means)]
    sst = sum(len(x) * (m - gm) ** 2 for x, m in zip(g, means))
    sse = sum((v - m) ** 2 for x, m in zip(g, means) for v in x)
    d1, d2 = k - 1, N - k
    mst, mse = sst / d1, sse / d2
    a = alpha_of(q, row, spec)
    s = dict(g=g, k=k, N=N, means=means, sds=sds, sst=sst, sse=sse, d1=d1, d2=d2, mst=mst, mse=mse,
             F=mst / mse, a=a)
    r4 = lambda x: G.rq(x, 4)
    s['F4'] = r4(r4(sst) / d1) / r4(r4(sse) / d2)
    s['F2'] = G.rq(s['F'], 2)
    s['cv'] = G.f_exact(a, d1, d2)
    s['cv_row'], s['cv_tab'] = G.f_table(a, d1, d2)
    s['p'] = stats.f.sf(s['F'], d1, d2)
    s['p2'] = stats.f.sf(s['F2'], d1, d2)
    _cache[key] = s
    return s


def quantities(q, row, spec):
    key = (getattr(q, 'path', id(q)), row)
    if key in _cache:
        return _cache[key]
    s = stats_of(q, row, spec)
    a, d1, d2, k, N = s['a'], s['d1'], s['d2'], s['k'], s['N']
    Q = {}

    def add(name, fam, kind, value, label, tags=(), fb=None):
        Q[name] = {'family': fam, 'kind': kind, 'value': G.D(value), 'label': label, 'tags': set(tags),
                   'feedback_expected': bool(fb), 'fb': fb}

    # critical value
    add('cv_tech', 'cv', 'right', s['cv'], 'the critical value from technology', ('tech',))
    if s['cv_row'] == d2:
        add('cv_tab', 'cv', 'right', s['cv_tab'], 'the Table H critical value', ('table',))
    else:
        add('cv_tab', 'cv', 'right', s['cv_tab'],
            f'the Table H value at the next smaller listed denominator row ({s["cv_row"]} for {d2})', ('table',))
        nb = G.f_neighbours(a, d1, d2)
        (lo, vlo), (hi, vhi) = nb
        add('cv_interp', 'cv', 'wrong', (vlo + vhi) / 2,
            f'the mean of the Table H rows {lo} and {hi} (interpolation; DIS 4e does not teach it)')
        add('cv_up', 'cv', 'wrong', vhi, f'the Table H value at the next larger row ({hi})', ('precision',))
    add('cv_swap', 'cv', 'wrong', G.f_exact(a, d2, d1), 'the critical value with the two df swapped',
        fb=r'swap')
    add('cv_k', 'cv', 'wrong', G.f_exact(a, k, d2), 'the critical value with k numerator df',
        fb=r'using k\b|\bk gives')
    for x in ALPHAS:
        if abs(x - a) > 1e-9:
            add(f'cv_a{x}', 'cv', 'wrong', G.f_exact(x, d1, d2), f'the critical value at the {x} level',
                fb=r'significance level')
    add('cv_nm1', 'cv', 'wrong', G.f_exact(a, d1, N - 1), 'the critical value with N - 1 denominator df',
        ('precision',), fb=r'N-1|N - 1')
    # F statistic
    add('F', 'F', 'right', s['F'], 'the F statistic')
    add('F4', 'F', 'right', s['F4'], 'the F statistic from the sums of squares and mean squares rounded to four places')
    add('F_ss', 'F', 'wrong', s['sst'] / s['sse'], 'SST / SSE (sums of squares, not mean squares)',
        fb=r'sums of squares')
    add('F_inv', 'F', 'wrong', s['mse'] / s['mst'], 'MSE / MST (the ratio inverted)', fb=r'revers|invert')
    add('F_nm1', 'F', 'wrong', s['mst'] / (s['sse'] / (N - 1)), 'MST over SSE / (N - 1)', fb=r'N-1|N - 1|N−1|total degrees')
    add('F_k', 'F', 'wrong', (s['sst'] / k) / s['mse'], 'MST with k in place of k - 1', ('precision',))
    # p-value
    add('p', 'p', 'right', s['p'], 'the p-value from technology')
    add('p2', 'p', 'right', s['p2'], 'the p-value from the F rounded to two places')
    for nm, Fv, how in (('', s['F'], ''), ('_2', s['F2'], ' (from the rounded F)')):
        add('p_swap' + nm, 'p', 'wrong', stats.f.sf(Fv, d2, d1), 'the p-value with the two df swapped' + how, fb=r'swap')
        add('p_double' + nm, 'p', 'wrong', 2 * stats.f.sf(Fv, d1, d2), 'the p-value doubled' + how,
            fb=r'doubled|right-tailed')
        add('p_left' + nm, 'p', 'wrong', stats.f.cdf(Fv, d1, d2), 'the left-tail area' + how, fb=r'left')
    _cache[key] = Q
    return Q


# --- decision ------------------------------------------------------------------------------

def _parse_choice(t):
    tl = t.lower()
    dec = 'ftr' if re.search(r'fail to reject', tl) else ('rej' if re.search(r'\breject', tl) else None)
    suff = None
    if re.search(r'not sufficient|insufficient', tl):
        suff = False
    elif re.search(r'sufficient', tl):
        suff = True
    m = re.search(r'at the (0?\.\d+) level', tl)
    return dec, suff, (float(m.group(1)) if m else None)


def truth(s, spec):
    """(decision by the method the question uses, every route agrees?)"""
    if spec.get('decide') == 'p':
        votes = {s['p'] < s['a'], s['p2'] < s['a']}
    else:
        votes = {s['F'] > s['cv'], s['F2'] > G.rq(s['cv_tab'], 2), s['F2'] > G.rq(s['cv'], 2)}
    rej = s['p'] < s['a'] if spec.get('decide') == 'p' else s['F'] > s['cv']
    return ('rej' if rej else 'ftr'), len(votes) == 1


def check_choice(q, row, unit, spec, lab):
    ans = unit.get('answers') or []
    texts = [q.render(a.get('text') or '', row) for a in ans]
    if not any(re.search(r'null hypothesis', t, re.I) for t in texts):
        return None
    s = stats_of(q, row, spec)
    right, agree = truth(s, spec)
    out = []
    if not agree:
        out.append(('WARN', 'routes-disagree', 'the table route and technology reach different decisions.',
                    f'F = {s["F"]:.4f}, critical value {s["cv"]:.4f} (table {s["cv_tab"]}), p = {s["p"]:.4f}'))
    method = r'critical value' if spec.get('decide') != 'p' else r'p-value|significance level'
    keyed = [i for i, a in enumerate(ans) if (a.get('credit') or 0) >= 100]
    for i, (a, t) in enumerate(zip(ans, texts)):
        dec, suff, lvl = _parse_choice(t)
        ok = dec == right and suff == (right == 'rej')
        if lvl is not None and abs(lvl - s['a']) > 1e-9:
            out.append(('ERROR', 'mc-level', f'choice {i + 1} states the {lvl} level; this version uses {s["a"]}.', t[:80]))
        if i in keyed and not ok:
            out.append(('ERROR', 'mc-key-wrong', 'the keyed choice is not the right decision and conclusion.',
                        f'keyed "{t[:90]}"; F = {s["F"]:.4f}, critical value {s["cv"]:.4f}, p = {s["p"]:.4f}'))
        if i not in keyed and ok:
            out.append(('ERROR', 'mc-two-right', f'choice {i + 1} is also the right decision but is graded wrong.', t[:90]))
        if i in keyed:
            continue
        fb = q.render(a.get('explainError') or '', row)
        if not fb.strip():
            continue
        if dec == 'rej' and suff is False:
            want = r'reject decision cannot be paired|rejecting the null hypothesis means there is sufficient'
        elif dec == 'ftr' and suff is True:
            want = r'fail-to-reject decision cannot be paired|failing to reject the null hypothesis means there is not sufficient'
        elif dec == 'rej':      # the wrong decision, stated consistently: rejected when it should not
            want = r'reject the null hypothesis only when|failing to reject means there is not sufficient'
        else:                   # failed to reject when it should
            want = r'you reject the null hypothesis when|rejecting means there is sufficient'
        if not re.search(want, fb, re.I):
            out.append(('ERROR', 'mc-feedback-mismatch', f'the feedback on choice {i + 1} does not fit that choice.',
                        f'"{t[:60]}" gets "{fb[:100]}"'))
        elif dec is not None and suff == (dec == 'rej') and not re.search(method, fb, re.I):
            out.append(('WARN', 'mc-feedback-method', f'the feedback on choice {i + 1} does not name the comparison '
                        'this question uses.', fb[:100]))
    return out


# --- per version ---------------------------------------------------------------------------

def check_version(q, row, spec):
    out = []
    try:
        s = stats_of(q, row, spec)
        Q = quantities(q, row, spec)
    except Exception as e:
        return [('ERROR', 'inputs', 'data', 'the calculator could not read the data table.', str(e))]
    # book conditions (DIS 4e 15.1, p. 753 note): largest sd no more than twice the smallest
    big, small = max(s['sds']), min(s['sds'])
    if big > 2 * small:
        out.append(('WARN', 'condition-variance', 'data', 'the largest sample standard deviation is more than twice '
                    'the smallest, so the book\'s equal-variance rule of thumb fails.',
                    f'sds {", ".join(f"{x:.3f}" for x in s["sds"])}'))
    stem = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), row).lower()
    if not re.search(r'normal', stem):
        out.append(('WARN', 'condition-normal', 'stem', 'the stem does not say the populations are approximately normal.'))
    if not re.search(r'equal variance', stem):
        out.append(('WARN', 'condition-variance-stated', 'stem', 'the stem does not state equal variances.'))
    if min(len(x) for x in s['g']) < 2:
        out.append(('ERROR', 'data', 'data', 'a group has fewer than two values.'))
    for st in q.steps:
        lab = f'Part {st.get("step", q.steps.index(st) + 1)}'
        if st.get('answerType') == 'freeResponse':
            fam = G.unit_family(q, row, st, Q)
            if fam:
                out += G.audit_stored(q, row, st, lab, Q, fam)
            out += _solution(q, row, st, lab, fam, s)
        else:
            out += _decision_solution(q, row, st, lab, s, spec)
    return out


def _solution(q, row, st, lab, fam, s):
    out = []
    sol = q.render(st.get('solution') or '', row)
    w = lab + ' solution'
    if fam == 'cv':
        G.said(sol, r'k-1\s*=\s*' + G.NUM, s['d1'], 0, w, 'k - 1', out)
        G.said(sol, r'N-k\s*=\s*' + G.NUM, s['d2'], 0, w, 'N - k', out)
        m = re.search(r'to its right:\s*' + G.NUM, sol)
        if m:
            v = Decimal(m.group(1))
            if v not in (round_half_up(G.D(s['cv']), 2), round_half_up(G.D(s['cv_tab']), 2)):
                out.append(('ERROR', 'text-number', w, 'the stated critical value is neither the technology nor the table value.',
                            f'{v} vs {s["cv"]:.4f} / table {s["cv_tab"]}'))
    elif fam == 'F':
        G.said(sol, r'k\s*=\s*' + G.NUM + r' groups', s['k'], 0, w, 'k', out)
        G.said(sol, r'N\s*=\s*' + G.NUM + r' observations', s['N'], 0, w, 'N', out)
        for nm, v in (('SST', s['sst']), ('SSE', s['sse'])):
            m = re.search(nm + r'\s*([=≈])\s*' + G.NUM, sol)
            if m:
                got = Decimal(m.group(2).replace(',', '').replace('−', '-'))
                want = round_half_up(G.D(v), 4)
                if got != want:
                    out.append(('ERROR', 'text-number', w, f'{nm} is stated as {got}; the data give {want}.'))
                exact = abs(float(want) - v) < 1e-9
                if (m.group(1) == '=') != exact:
                    out.append(('WARN', 'approx-sign', w, f'{nm} is shown with "{m.group(1)}" but the value is '
                                + ('exact.' if exact else 'rounded.'), f'{v:.6f}'))
        for nm, v in (('MST', s['mst']), ('MSE', s['mse'])):
            m = re.search(nm + r'=[^\n]*?[=≈]\s*' + G.NUM + r'\s*$', sol, re.M)
            if m:
                got = Decimal(m.group(1))
                if got != round_half_up(G.D(v), 4):
                    out.append(('ERROR', 'text-number', w, f'{nm} is stated as {got}; the data give {round_half_up(G.D(v), 4)}.'))
        G.said(sol, r'F=MST÷MSE\s*≈\s*' + G.NUM, s['F'], 2, w, 'F', out)
    elif fam == 'p':
        G.said(sol, r'which is approximately\s*' + G.NUM, s['p'], 4, w, 'the p-value', out)
        G.said(sol, r'\(\s*' + G.NUM + r'\s*from the rounded test statistic', s['p2'], 4, w,
               'the p-value from the rounded test statistic', out)
        two = round_half_up(G.D(s['p']), 4) != round_half_up(G.D(s['p2']), 4)
        if two and 'from the rounded test statistic' not in sol:
            out.append(('WARN', 'second-p-missing', w, 'the two p-value routes differ here but the Solution gives only one.'))
        if not two and 'from the rounded test statistic' in sol:
            out.append(('WARN', 'second-p-same', w, 'the Solution gives a second p-value that equals the first.'))
    return out


def _decision_solution(q, row, st, lab, s, spec):
    out = []
    sol = q.render(st.get('solution') or '', row)
    w = lab + ' solution'
    m = re.search(r'test statistic,\s*' + G.NUM + r',\s*is (greater|less) than the critical value,\s*' + G.NUM, sol)
    if m:
        F, rel, cv = Decimal(m.group(1)), m.group(2), Decimal(m.group(3))
        if F != round_half_up(G.D(s['F']), 2):
            out.append(('ERROR', 'text-number', w, f'the decision quotes F = {F}; the data give {round_half_up(G.D(s["F"]), 2)}.'))
        if cv not in (round_half_up(G.D(s['cv']), 2), round_half_up(G.D(s['cv_tab']), 2)):
            out.append(('ERROR', 'text-number', w, f'the decision quotes the critical value {cv}.', f'{s["cv"]:.4f}'))
        if (rel == 'greater') != (F > cv):
            out.append(('ERROR', 'text-relation', w, f'says {F} is {rel} than {cv}.'))
    m = re.search(r'p-value,\s*' + G.NUM + r',\s*is (greater|less) than the significance level,\s*' + G.NUM, sol)
    if m:
        p, rel, a = Decimal(m.group(1)), m.group(2), Decimal(m.group(3))
        if p not in (round_half_up(G.D(s['p']), 4), round_half_up(G.D(s['p2']), 4)):
            out.append(('ERROR', 'text-number', w, f'the decision quotes p = {p}.', f'{s["p"]:.6f}'))
        if (rel == 'less') != (s['p'] < float(a)):
            out.append(('ERROR', 'text-relation', w, f'says p = {p} is {rel} than {a}.'))
    right, _ = truth(s, spec)
    said_rej = re.search(r'so we (reject|fail to reject)', sol)
    if said_rej and (said_rej.group(1) == 'reject') != (right == 'rej'):
        out.append(('ERROR', 'text-decision', w, f'the Solution says "{said_rej.group(1)}"; the data say the opposite.'))
    return out


def load(q, row, spec):
    s = stats_of(q, row, spec)
    return {'number of groups': s['k'], 'number of data values': s['N']}
