"""Chi-square test for association (CHIAS) and goodness of fit (CHIGO).

The observed table comes from the stem's pipe table. Each part is graded by what it asks:
expected count of a named cell, test statistic, degrees of freedom, critical value, decision,
conclusion, hypotheses. By-hand route: expected counts rounded as the solution rounds them
(one place for CHIAS, two for CHIGO) and each term rounded (six places, or three)."""
import itertools
import re

from scipy import stats

from harness import key_numbers, rhu
from tabgrade import cell_num, decision_text, evidence_text, grade_num, pipe_rows

EXES = ['CHIAS', 'CHIGO']
SYN = {'men': 'male', 'man': 'male', 'males': 'male', 'women': 'female', 'woman': 'female',
       'females': 'female', 'democrats': 'democrat', 'republicans': 'republican',
       'independents': 'independent', 'favors': 'favor'}
STOP = {'the', 'a', 'an', 'of', 'to', 'and', 'who', 'are', 'is', 'have', 'had', 'in', 'with',
        'that', 'number', 'for', 'find', 'expected', 'value', 'round', 'your', 'answer', 'one',
        'two', 'decimal', 'place', 'places', 'on', 'were', 'which', 'has'}


def toks(s):
    s = s.lower().replace('$', ' ').replace(',', '').replace('–', ' ').replace('-', ' ').replace('+', ' ')
    s = s.replace('%', ' % ')
    return [SYN.get(w, w) for w in re.findall(r'[a-z]+|\d+(?:\.\d+)?|%', s)]


def stem_text(seed):
    p = seed['parts'][0]
    return p['q'] or p['qd'] or ''


def alpha_of(desc):
    m = re.search(r'(\d*\.\d+) level', desc)
    return float(m.group(1)) if m else None


# ---------------------------------------------------------------- CHIAS

def contingency(seed):
    rows = pipe_rows(stem_text(seed))
    header = rows[0]
    keep_cols = [j for j in range(1, len(header)) if not header[j].lower().startswith('total')]
    body = []
    for r in rows[1:]:
        if r[0].lower().startswith('total'):
            continue
        vals = [cell_num(r[j]) if j < len(r) else None for j in keep_cols]
        if all(v is not None for v in vals):
            body.append((r[0], vals))
    return [h for j, h in enumerate(header) if j in keep_cols], [b[0] for b in body], [b[1] for b in body]


def prefix_score(label, desc_toks):
    """Longest prefix of the label's words found contiguously in the part; a full label ranks
    above a partial one ("vaccinated" beats the "not" of "not vaccinated")."""
    lt = toks(label)
    dt = ' ' + ' '.join(desc_toks) + ' '
    best = 0
    for k in range(len(lt), 0, -1):
        if ' ' + ' '.join(lt[:k]) + ' ' in dt:
            best = k
            break
    return (best, best == len(lt))


def pick(labels, desc):
    dt = toks(desc)
    scores = [prefix_score(l, dt) for l in labels]
    top = max(scores)
    if top[0] == 0 or scores.count(top) > 1:
        return None
    return scores.index(top)


def chi_stat(obs, exp, e_round=None, t_round=None):
    s = 0.0
    for o, e in zip(obs, exp):
        if e_round is not None:
            e = rhu(e, e_round)
        t = (o - e) ** 2 / e
        if t_round is not None:
            t = rhu(t, t_round)
        s += t
    return s


def routes_stat(obs, exp, e_places):
    r = [('technology', chi_stat(obs, exp))]
    for er in (e_places, 1, 2):
        for tr in (6, 4, 3, None):
            r.append((f'by-hand (E to {er}, terms to {tr})', chi_stat(obs, exp, er, tr)))
    return r


def grade_common(desc, key, stat_routes, df, label_tests):
    """Statistic, df, critical value, decision and conclusion parts."""
    d = desc.lower()
    stat = stat_routes[0][1]
    a = alpha_of(desc)
    if 'test statistic' in d and 'value of' in d:
        return grade_num(key, stat_routes, 'statistic')
    if 'degrees of freedom' in d:
        return grade_num(key, [('technology', df)], 'df')
    if 'critical value' in d:
        return grade_num(key, [('technology', stats.chi2.ppf(1 - a, df))], 'critical value')
    if 'decision' in d or 'reject or fail' in d:
        crit = stats.chi2.ppf(1 - a, df)
        want = stat > crit
        hand = [v for n, v in stat_routes[1:]]
        got = decision_text(key)
        if got is None:
            return 'skip', key[:40]
        if got == want:
            return 'match', ''
        if any((h > crit) == got for h in hand):
            return 'table-only', f'decision {key} follows a by-hand statistic; technology {stat:.3f} vs {crit:.3f}'
        return 'mismatch', f'decision: key "{key}"; statistic {stat:.3f}, critical {crit:.3f}'
    if 'conclusion' in d:
        crit = stats.chi2.ppf(1 - a, df)
        want = stat > crit
        got = evidence_text(key)
        if 'refute' in key.lower() or 'reject' in key.lower():
            got = None if got is None else got   # "enough evidence to refute" = significant
        if got is None:
            return 'skip', key[:40]
        if got == want:
            return 'match', ''
        return 'mismatch', f'conclusion: key "{key[:70]}"; statistic {stat:.3f}, critical {crit:.3f}'
    return None


def grade_chias(rec, seed):
    cols, rlabels, O = contingency(seed)
    R, C = len(O), len(O[0])
    rt = [sum(r) for r in O]
    ct = [sum(O[i][j] for i in range(R)) for j in range(C)]
    n = sum(rt)
    E = [[rt[i] * ct[j] / n for j in range(C)] for i in range(R)]
    obs = [O[i][j] for i in range(R) for j in range(C)]
    exp = [E[i][j] for i in range(R) for j in range(C)]
    routes = routes_stat(obs, exp, 1)
    df = (R - 1) * (C - 1)
    out = []
    for p in seed['parts']:
        desc, key = p['desc'] or p['qd'] or '', p['key']
        d = desc.lower()
        if 'null and alternative' in d:
            k = key.replace('Display Answer', '')
            m = re.match(r'H0:(.*?)Ha:(.*)', k, re.S)
            ok = m and re.search(r'\bindependent', m.group(1)) and re.search(r'\bdependent', m.group(2)) \
                and not re.search(r'\bindependent', m.group(2))
            out.append(('match', '') if ok else ('mismatch', f'hypotheses: {key[:80]}'))
            continue
        if 'expected value' in d:
            i, j = pick(rlabels, desc), pick(cols, desc)
            if i is None or j is None:
                out.append(('skip', f'cell not identified: {desc[:70]}'))
                continue
            out.append(grade_num(key, [('technology', E[i][j])], f'E[{rlabels[i][:15]},{cols[j][:10]}]'))
            continue
        g = grade_common(desc, key, routes, df, None)
        out.append(g if g else ('skip', desc[:60]))
    return out


# ---------------------------------------------------------------- CHIGO

N_PATTERNS = [r'survey of (\d[\d,]*)', r'(\d[\d,]*) randomly selected', r'selects (\d[\d,]*)',
              r'sample of (\d[\d,]*)', r'study of (\d[\d,]*)', r'poll of (\d[\d,]*)']


def goodness(seed):
    text = stem_text(seed)
    rows = pipe_rows(text)
    lead = text.split('\n')[0]
    # horizontal: a label row and one count row; vertical: label | count (| count)
    if len(rows) >= 2 and len(rows[1]) > 3 and all(cell_num(c) is not None for c in rows[1][1:]):
        labels, cols = rows[0][1:], [[cell_num(c) for c in rows[1][1:]]]
    else:
        body = [r for r in rows[1:] if all(cell_num(c) is not None for c in r[1:]) and len(r) > 1]
        labels = [r[0] for r in body]
        cols = [[cell_num(r[j]) for r in body] for j in range(1, len(body[0]))]
    k = len(labels)
    pct_table = all(re.search(r'%', c) for r in rows[1:] for c in r[1:] if c)
    if len(cols) == 2 and pct_table:                       # hypothesized | observed proportions
        n = None
        for pat in N_PATTERNS:
            m = re.search(pat, lead)
            if m:
                n = float(m.group(1).replace(',', ''))
                break
        props = cols[0]
        obs = [p * n for p in cols[1]]
    else:
        obs = cols[0]
        n = sum(obs)
        pcts = [float(x) / 100 for x in re.findall(r'(\d+(?:\.\d+)?)\s*%', lead.split('\n')[0])]
        props = None
        for combo in itertools.combinations(range(len(pcts)), k):
            vals = [pcts[i] for i in combo]
            if abs(sum(vals) - 1) < 1e-9:
                props = vals
                break
        if props is None:
            props = [1 / k] * k
    exp = [p * n for p in props]
    return labels, obs, exp, props, n


def tok_score(label, desc):
    lt = set(toks(label)) - STOP
    dt = set(toks(desc)) - STOP
    return (len(lt & dt), -len(lt - dt))


def grade_chigo(rec, seed):
    labels, obs, exp, props, n = goodness(seed)
    k = len(labels)
    routes = routes_stat(obs, exp, 2)
    df = k - 1
    equal = all(abs(p - 1 / k) < 1e-9 for p in props)
    out = []
    for p in seed['parts']:
        desc, key = p['desc'] or p['qd'] or '', p['key']
        d = desc.lower()
        if 'what does the null hypothesis indicate' in d:
            says_equal = 'all thought to be equal' in key.lower() or 'are equal' in key.lower()
            out.append(('match', '') if says_equal == equal else
                       ('mismatch', f'null meaning: key "{key[:60]}" but the claimed proportions are {"equal" if equal else "not equal"}'))
            continue
        if 'terms of the expected proportions' in d:
            h0 = key.split('Ha:')[0]
            if equal:
                ok = h0.rstrip().endswith('1' + str(k))           # "=15" is 1/5 with the fraction flattened
            else:
                got = [v for v, _ in key_numbers(h0)]
                ok = all(any(abs(g - pp) < 1e-9 for g in got) for pp in props)
            out.append(('match', '') if ok else ('mismatch', f'H0 proportions: key "{h0[:80]}"; claimed {props}'))
            continue
        if 'null and alternative' in d:
            k2 = re.sub(r'H 0 :', 'H0:', re.sub(r'H a :', 'Ha:', key.replace('Display Answer', '')))
            m = re.match(r'\s*H0:(.*?)Ha:(.*)', k2, re.S)
            NULL = r'are precisely followed|are as per|are equally distributed|does not vary|not changed|no difference|do not differ|does not differ|are independent|are the same'
            ok = m and re.search(NULL, m.group(1)) and not re.search(NULL, m.group(2))
            out.append(('match', '') if ok else ('mismatch', f'hypotheses: {key[:100]}'))
            continue
        if 'expected value' in d:
            sc = [tok_score(l, desc) for l in labels]
            top = max(sc)
            if top[0] == 0 or sc.count(top) > 1:
                out.append(('skip', f'category not identified: {desc[:70]}'))
                continue
            i = sc.index(top)
            out.append(grade_num(key, [('technology', exp[i])], f'E[{labels[i][:20]}]'))
            continue
        if 'conclusion' in d:
            a = alpha_of(desc)
            crit = stats.chi2.ppf(1 - a, df)
            want = routes[0][1] > crit
            kk = key.lower()
            if 'not enough evidence' in kk or 'not sufficient' in kk or 'is not' in kk or 'cannot' in kk:
                got = False
            elif 'evidence' in kk or 'can be concluded' in kk or 'there is a' in kk:
                got = True
            else:
                got = None
            if got is None:
                out.append(('skip', key[:40]))
            else:
                out.append(('match', '') if got == want else
                           ('mismatch', f'conclusion: key "{key[:70]}"; statistic {routes[0][1]:.3f}, critical {crit:.3f}'))
            continue
        g = grade_common(desc, key, routes, df, None)
        out.append(g if g else ('skip', desc[:60]))
    return out


def grade_seed(rec, seed):
    return grade_chias(rec, seed) if rec['exe'] == 'CHIAS' else grade_chigo(rec, seed)
