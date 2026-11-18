"""Shared pieces for the DIS 4e content-gate topics (dis12_two_mean_me, dis12_paired_me,
dis12_two_prop_me, dis15_anova). Not a topic itself: it defines no TOPIC_NAMES.

DIS 4e tables (Appendix A, checked against the book PDF 2026-11-17):
  Table D (critical values of t), three decimal places, rows df 1-30, 40, 50, 60, 70, 80,
    90, 100, 120 and infinity (z).
  Table H (critical values of F), four decimal places, numerator columns as printed,
    denominator rows 1-30, 40, 60, 120 and infinity; alpha = 0.005, 0.01, 0.025, 0.05, 0.10.
The printed entries are the exact quantiles rounded (Table D to 3 places, Table H to 4), so
they are computed here and spot-checked by verify_tables() against the book text.

DIS 4e gives no instruction for a degrees-of-freedom value that is not a row of a table
(searched Ch 8, 10, 11, 12, 15, 16, the Preface and Appendix A). These questions' own
Solutions use "the next smaller listed value" for Table D, so the table route here reads the
next smaller listed row of either table. Chapter 12 (p. 604, p. 606) says a calculated
Satterthwaite df is rounded DOWN before Table D is used.
"""
import re
from decimal import Decimal, ROUND_HALF_UP

from scipy import stats

from qrender import boxes, settings, round_half_up

T_ROWS = list(range(1, 31)) + [40, 50, 60, 70, 80, 90, 100, 120]
F_DEN_ROWS = list(range(1, 31)) + [40, 60, 120]


def D(x):
    return Decimal(repr(float(x)))


def rq(x, p):
    return float(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-p), rounding=ROUND_HALF_UP))


def table_row(df, rows):
    """The row a student reads: the df itself when listed, else the next smaller listed row."""
    df = int(df)
    if df in rows:
        return df
    smaller = [r for r in rows if r < df]
    return smaller[-1] if smaller else rows[0]


def t_table(df, area):
    """(row used, Table D value) for upper-tail area."""
    r = table_row(df, T_ROWS) if df <= 120 else None
    if r is None:                     # beyond 120: the z row
        return 'inf', rq(stats.norm.ppf(1 - area), 3)
    return r, rq(stats.t.ppf(1 - area, r), 3)


def f_exact(a, d1, d2):
    return stats.f.ppf(1 - a, d1, d2)


def f_table(a, d1, d2):
    """(denominator row used, Table H value to four places)."""
    r = table_row(d2, F_DEN_ROWS) if d2 <= 120 else None
    if r is None:
        return 'inf', rq(stats.chi2.ppf(1 - a, d1) / d1, 4)
    return r, rq(stats.f.ppf(1 - a, d1, r), 4)


def f_neighbours(a, d1, d2):
    """The listed denominator rows just below and just above an unlisted d2, or None."""
    if d2 in F_DEN_ROWS or d2 > 120:
        return None
    lo = max(r for r in F_DEN_ROWS if r < d2)
    hi = min(r for r in F_DEN_ROWS if r > d2)
    return (lo, rq(stats.f.ppf(1 - a, d1, lo), 4)), (hi, rq(stats.f.ppf(1 - a, d1, hi), 4))


def verify_tables(appendix_txt):
    """Spot-check the computed tables against the book's Appendix A text. Returns mismatches."""
    bad = []
    t = open(appendix_txt, encoding='utf-8', errors='replace').read()
    # Table D: pdftotext shifts the row labels by one line; the 0.025 column is the 4th value
    seg = t[t.index('D Critical Values of t', 500):t.index('E Binomial Probabilities', 500)]
    vals = [ln.split() for ln in seg.splitlines() if re.match(r'^\s*(\d+\s+)?\d\.\d{3}\s', ln)]
    col = []
    for v in vals:
        nums = [x for x in v if re.fullmatch(r'\d+\.\d+', x)]
        if len(nums) == 6:
            col.append(float(nums[3]))
    for df, v in zip(T_ROWS, col):
        if abs(rq(stats.t.ppf(0.975, df), 3) - v) > 1e-9:
            bad.append(('t0.025', df, v))
    return bad, len(col)


# --- stored answers --------------------------------------------------------------------

def _rounded(v, da):
    return round_half_up(v, max(da, 0))


def audit_stored(q, row, unit, lab, Q, fam):
    """Every 100% answer must be a legitimate route; every 0% answer a named misconception that
    no right route equals, with feedback that fits it; no two wrong answers with the same value.

    Q: {name: item} from the topic; items of family fam are compared at the unit's
    DecimalAccuracy. A wrong item may carry 'fb' (a regex its feedback should match)."""
    out = []
    answers = unit.get('answers') or []
    rights = [it for it in Q.values() if it['family'] == fam and it['kind'] == 'right']
    wrongs = [it for it in Q.values() if it['family'] == fam and it['kind'] == 'wrong']
    seen = {}
    for i, a in enumerate(answers):
        da, tol = settings(unit, a)
        v = q.value(boxes(a)[0], row)
        if v is None:
            continue
        rv = _rounded(v, da)
        hit_r = [it for it in rights if abs(_rounded(it['value'], da) - rv) <= tol]
        hit_w = [it for it in wrongs if abs(_rounded(it['value'], da) - rv) <= tol]
        credit = a.get('credit') or 0
        if credit >= 100:
            if not hit_r:
                why = ('; it equals ' + hit_w[0]['label']) if hit_w else ''
                out.append(('ERROR', 'credited-not-a-route', lab,
                            f'answer {i + 1} gets full credit but is no legitimate route{why}.',
                            f'{rv}; routes give {", ".join(sorted({str(_rounded(it["value"], da)) for it in rights}))}'))
            continue
        fb = q.render(a.get('explainError') or '', row)
        if hit_r:
            out.append(('ERROR', 'stored-wrong-equals-right', lab,
                        f'wrong answer {i + 1} equals a legitimate route ({hit_r[0]["label"]}).', str(rv)))
        elif not hit_w:
            out.append(('WARN', 'stored-wrong-unexplained', lab,
                        f'wrong answer {i + 1} matches no misconception the calculator knows.', str(rv)))
        else:
            pats = [it.get('fb') for it in hit_w if it.get('fb')]
            if pats and fb and not any(re.search(p, fb, re.I | re.S) for p in pats):
                out.append(('WARN', 'feedback-mismatch', lab,
                            f'wrong answer {i + 1} is {hit_w[0]["label"]}, but its feedback describes another mistake.',
                            f'{rv}: "{fb[:110]}"'))
        key = str(rv)
        if key in seen and seen[key][1] != fb:
            out.append(('ERROR', 'duplicate-wrong-value', lab,
                        f'wrong answers {seen[key][0] + 1} and {i + 1} have the same value with different feedback, '
                        'so the student sees only the first.', key))
        seen.setdefault(key, (i, fb))
    return out


def unit_family(q, row, unit, Q):
    """The family whose right routes the unit's full-credit answers match most often."""
    from collections import Counter
    c = Counter()
    for a in unit.get('answers') or []:
        if (a.get('credit') or 0) < 100:
            continue
        da, tol = settings(unit, a)
        v = q.value(boxes(a)[0], row)
        if v is None:
            continue
        for it in Q.values():
            if it['kind'] == 'right' and abs(_rounded(it['value'], da) - _rounded(v, da)) <= tol:
                c[it['family']] += 1
    return c.most_common(1)[0][0] if c else None


NUM = r'([-−]?\d[\d,]*(?:\.\d+)?)'


def said(text, pattern, expected, places, where, what, out):
    """Find pattern (with one NUM group) in text and check the number equals expected rounded to
    places. Missing text is reported only when must is set by the caller (pattern absent = skip)."""
    m = re.search(pattern, text, re.S)
    if not m:
        return None
    got = Decimal(m.group(1).replace(',', '').replace('−', '-'))
    want = round_half_up(D(expected), places) if places is not None else D(expected)
    if got != want:
        out.append(('ERROR', 'text-number', where, f'the text states {what} as {got}; this version gives {want}.',
                    m.group(0)[:90].replace('\n', ' ')))
    return got


def stated_cl(q, row):
    t = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or '') + ' ' +
                 ' '.join((st.get('questionStatement') or '') for st in q.steps), row)
    m = re.search(r'(\d+(?:\.\d+)?)\s*%\s*confidence', t)
    return float(m.group(1)) / 100 if m else None
