"""One-way ANOVA table completion (ANOVA) and the regression ANOVA table (ANOVAREG).

The part's table gives some of SS, DF, MS and F for the two sources and the total; the part
asks for a missing cell or for a value built on the table (critical F, significance, r^2, the
variance of y). Every way the given cells determine the asked value is computed (SS from
SST - SSE or from MS x DF, ...), since the given cells are rounded and the routes can differ
in the last place; the first route that uses only the given cells directly is the primary."""
import re

from scipy import stats

from tabgrade import cell_num, grade_num, pipe_rows

EXES = ['ANOVA', 'ANOVAREG']
NAMES = ['SSA', 'DFA', 'MSA', 'F', 'SSE', 'DFE', 'MSE', 'SST', 'DFT']


def table(text):
    rows = pipe_rows(text)
    hdr = [h.lower() for h in rows[0]]
    col = {}
    for j, h in enumerate(hdr):
        if h in ('ss',):
            col['SS'] = j
        elif h in ('df',):
            col['DF'] = j
        elif h in ('ms',):
            col['MS'] = j
        elif h in ('f', 'test statistic'):
            col['F'] = j
    vals = {}
    for r in rows[1:]:
        lab = r[0].lower()
        src = 'A' if ('among' in lab or 'regression' in lab or 'treatment' in lab) else 'E' if ('error' in lab or 'residual' in lab) else 'T' if 'total' in lab else None
        if src is None:
            continue
        for c, j in col.items():
            if j < len(r):
                v = cell_num(r[j])
                if v is None:
                    continue
                if c == 'F':
                    if src == 'A':
                        vals['F'] = v
                else:
                    vals[c + src] = v
    return vals


def solve(given, rounds=3):
    """Candidate values for every cell: {name: [(route, value), ...]}."""
    cand = {k: [('given', v)] for k, v in given.items()}

    def add(name, route, v):
        if v is None:
            return
        if name.startswith('DF'):
            v = round(v)
        lst = cand.setdefault(name, [])
        if all(abs(v - w) > 1e-9 for _, w in lst) and len(lst) < 6:
            lst.append((route, v))

    rels = [
        ('SST', ('SSA', 'SSE'), lambda a, b: a + b), ('SSA', ('SST', 'SSE'), lambda t, e: t - e),
        ('SSE', ('SST', 'SSA'), lambda t, a: t - a),
        ('DFT', ('DFA', 'DFE'), lambda a, b: a + b), ('DFA', ('DFT', 'DFE'), lambda t, e: t - e),
        ('DFE', ('DFT', 'DFA'), lambda t, a: t - a),
        ('MSA', ('SSA', 'DFA'), lambda s, d: s / d), ('SSA', ('MSA', 'DFA'), lambda m, d: m * d),
        ('DFA', ('SSA', 'MSA'), lambda s, m: s / m),
        ('MSE', ('SSE', 'DFE'), lambda s, d: s / d), ('SSE', ('MSE', 'DFE'), lambda m, d: m * d),
        ('DFE', ('SSE', 'MSE'), lambda s, m: s / m),
        ('F', ('MSA', 'MSE'), lambda a, e: a / e), ('MSA', ('F', 'MSE'), lambda f, e: f * e),
        ('MSE', ('MSA', 'F'), lambda a, f: a / f),
    ]
    for _ in range(rounds):
        for tgt, src, fn in rels:
            if 'given' in [r for r, _ in cand.get(tgt, [])]:
                continue
            if all(s in cand for s in src):
                for ra, a in cand[src[0]][:2]:
                    for rb, b in cand[src[1]][:2]:
                        try:
                            add(tgt, f'{tgt} from {src[0]},{src[1]}', fn(a, b))
                        except ZeroDivisionError:
                            pass
    return cand


def first(cand, name):
    return cand[name][0][1] if name in cand else None


def alpha_of(desc):
    m = re.search(r'(\d*\.\d+)\s*(level|\?)', desc)
    return float(m.group(1)) if m else None


ASK = [  # (pattern in the part text, cell)
    (r'sum of squares of sample means|sum of squares among|sum of squared regression|how much of the variation', 'SSA'),
    (r'variation of the individual measurements|sum of squares of experimental error|sum of squared error', 'SSE'),
    (r'degrees of freedom among treatments|degrees of freedom among regression', 'DFA'),
    (r'degrees of freedom (of|among) experimental error|degrees of freedom among error', 'DFE'),
    (r'mean square among|mean squared regression', 'MSA'),
    (r'mean square of the experimental error|mean squared error|estimated variance of the error terms', 'MSE'),
    (r'f -value|value of the test statistic', 'F'),
    (r'total variability', 'SST'),
]


def grade_seed(rec, seed):
    out = []
    for p in seed['parts']:
        text = p['q'] if rec['exe'] == 'ANOVAREG' else p['qd']
        desc, key = p['desc'] or '', p['key']
        d = desc.lower()
        given = table(text)
        cand = solve(given)
        done = False
        for pat, cell in ASK:
            if re.search(pat, d):
                rs = [(r, v) for r, v in cand.get(cell, [])]
                out.append(grade_num(key, rs, cell, True) if rs else ('unparsed', f'{cell} not determined'))
                done = True
                break
        if done:
            continue
        if 'proportion of the variation' in d:
            rs = [(f'{ra}/{rb}', a / b) for ra, a in cand.get('SSA', [])[:3] for rb, b in cand.get('SST', [])[:3]]
            out.append(grade_num(key, rs, 'r^2', True))
            continue
        if 'variance of the dependent variable' in d:
            rs = [(f'{ra}/{rb}', a / b) for ra, a in cand.get('SST', [])[:3] for rb, b in cand.get('DFT', [])[:3]]
            out.append(grade_num(key, rs, 'variance of y', True))
            continue
        a = alpha_of(desc)
        dfa, dfe = first(cand, 'DFA'), first(cand, 'DFE')
        if 'critical value' in d:
            out.append(grade_num(key, [('technology', stats.f.ppf(1 - a, dfa, dfe))], 'critical F'))
            continue
        if 'significant' in d:
            crit = stats.f.ppf(1 - a, dfa, dfe)
            fs = [v for _, v in cand.get('F', [])]
            want = fs[0] > crit
            got = key.strip().lower().startswith('yes')
            if got == want:
                out.append(('match', ''))
            elif any((f > crit) == got for f in fs):
                out.append(('table-only', f'significance: key {key} follows another F route; F {fs}, critical {crit:.4f}'))
            else:
                out.append(('mismatch', f'significance: key {key}; F {fs[0]:.3f}, critical {crit:.4f}'))
            continue
        out.append(('skip', desc[:60]))
    return out
