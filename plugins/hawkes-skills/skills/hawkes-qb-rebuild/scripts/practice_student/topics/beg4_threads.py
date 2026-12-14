"""BEG 4e thread calculators (TH1-TH12): one real dataset carried across lessons, so a thread
question has one version and its inputs are constants. Built for TH9 (ISCHEMIA, 2026-12-03, TH9
multi-reviewer walk tool item T1): every answer screen of the 9 TH9 questions is judged here.

Inputs are literals in the spec (a number, or a string starting "=", as beg4_ch8 val() reads
them), and check_version confirms that each literal is a number the student sees in the stem, so
the spec cannot drift from the question. Nothing is read from a key.

Book method (BEG3/BEG4 8.4, 9.4, 11.4; critical values as beg4_ch8: table 1.96 for 95%, technology
the exact invNorm value; hawkes-qb-tech-answers: both are right routes, and the Solution's route
from the earlier part's six-place answers is right too):
  8.4   p-hat = x / n;  E = z sqrt(p-hat(1 - p-hat) / n);  p-hat -/+ E;  n p-hat >= 10, n(1 - p-hat) >= 10
  9.4   p-hat1 - p-hat2 -/+ z sqrt(p-hat1(1 - p-hat1)/n1 + p-hat2(1 - p-hat2)/n2); x and n - x >= 10 in each sample
  11.4  z = (p-hat1 - p-hat2) / sqrt(p-bar(1 - p-bar)(1/n1 + 1/n2)), p-bar = (x1 + x2)/(n1 + n2);
        two-tailed: reject H0 when |z| >= z(alpha/2) (1.96 at alpha = 0.05); n p-bar, n(1 - p-bar) >= 10
Wrong routes are the mistakes the questions store (each with its own Explain Error) and their twins
from the other critical value (hawkes-qb-tech-answers, "Wrong answers when two routes are accepted").

Multiple-choice screens are judged choice by choice: each rule is (pattern, truth, reason), the truth
computed from the scenario facts read from the stem or the part (the trial population, random
assignment, the counts, the table, the interval, the test statistics) or fixed by the book rule named
in the reason. Exactly the keyed choice must come out true; a choice no rule reads is an ERROR, so a
changed choice text forces a new reading. Each part's question is matched too, so rules cannot drift
onto another part.

Free-response topics (with their multiple-choice screens; "mc" names the thread's choice rules)
  th_prop_ci      {"x", "n", "cl", "mc"}                          8.4 P1-P3 (+ P4)
  th_two_prop_ci  {"x1", "n1", "x2", "n2", "cl", "mc"}            9.4 P1-P2 (+ P3)
  th_two_prop_z   {"x1", "n1", "x2", "n2", "x1_other", "x2_other", "alpha", "mc"}   11.4 P1 (+ P2-P5)
TH1 (NOAA city temperatures; TH1 multi-reviewer walk tool item 88, Hala 2026-12-13): the inputs are the
raw-data tables in the stem ("data": "stem"), read cell by cell for the version, never a key. Book method
(BEG3/BEG4 8.3, 9.2, 9.3, 11.3; t table as beg4_ch8, next smaller printed row; technology the exact t):
  8.3   x-bar = sum x / n; s with n - 1; E = t(alpha/2, n - 1) s / sqrt(n); x-bar -/+ E
  9.2   x-bar1 - x-bar2 -/+ t(alpha/2, n1 + n2 - 2) s_p sqrt(1/n1 + 1/n2), s_p^2 = ((n1-1)s1^2 + (n2-1)s2^2)/(n1+n2-2)
  9.3   d = y - x; d-bar; s_d; d-bar -/+ t(alpha/2, n - 1) s_d / sqrt(n)
  11.3  t = (d-bar - 0) / (s_d / sqrt(n)); right-tailed: reject H0 when t >= t(alpha, n - 1)
The TI-84 route of every interval (TInterval, 2-SampTInt Pooled:Yes) shows each endpoint to five
significant digits (8.3: (56.175, 57.945)); the student rounds that screen to the stem's places, so a
key set that rejects it is reported (TH1 8.3 P5, item 4). Six-place s (or s_d) is a precision route
(the parts allow "at least six decimal places"); 11.3's standard error rounded to four places before
dividing (8.077) is the accepted hand route.
  th_t_ci_data      {"data": "stem", "cl", "mc"}                      8.3  P2-P5 (+ P1, P6)
  th_pooled_ci_data {"data": "stem", "pop1", "pop2", "cl", "mc"}      9.2  P1-P2 (+ P3); pop1/pop2: words of each table's title
  th_paired_ci      {"data": "stem", "cl", "mc"}                      9.3  P2-P4 (+ P1, P5, P6); columns x then y
  th_paired_t       {"data": "stem", "alpha", "tail", "cl", "mc"}     11.3 P2 (+ P1, P3-P5); cl: the interval Part 4 quotes
Multiple-choice topics ({"mc"})
  th_questions    1.1  statistical question, population and sample, parameter or statistic, descriptive/inferential
  th_variables    1.2  qualitative/quantitative, discrete/continuous, level of measurement; data for a comparison
  th_design       1.3  experiment or observational study, confounding, placebo, conclusion from a placebo control
  th_sources      1.5  what a self-report survey shows, which source shows an effect, matching the conclusion to the data
  th_display      2.2  which display, reading a side-by-side bar graph, sample vs population
  th_hyp_errors   10.1 hypotheses, Type I and Type II errors and their consequences, which error is more serious
TH1 ("mc": "th1" picks the TH1 rules for the same topic names; judged from the stem and the part):
  th_questions    1.1  the question the records answer, population, sample, statistic and parameter
  th_variables    1.2  quantitative/continuous, the level from the temperature scale, why subtract and not divide
  th_wrangling    1.4  cleaning, transforming or organizing (read from the part), the missing-January mean
  th_display      2.3  why a line graph, what it shows, decade gap vs yearly changes; from the 30 values the
                       figure description lists

Run this file (python -m topics.beg4_threads from practice_student/) for its self-tests.
"""
import re
from decimal import Decimal, ROUND_HALF_UP

from scipy import stats

from .gate_common import D, numbers, render_safe
from .beg4_ch8 import val, level, z_tab, z_tech, t_tab, t_tech, fd, r, sqrt, stem, _choices, _clean, _q
from .beg4_poisson_normal import _part

TOPIC_NAMES = ('th_prop_ci', 'th_two_prop_ci', 'th_two_prop_z',
               'th_t_ci_data', 'th_pooled_ci_data', 'th_paired_ci', 'th_paired_t',
               'th_questions', 'th_variables', 'th_design', 'th_sources', 'th_display', 'th_hyp_errors', 'th_wrangling')
FAMILY = {'phat': 'sample proportion', 'me': 'margin of error', 'ci': 'confidence interval', 'z': 'test statistic',
          'mean': 'sample mean', 'sd': 'sample standard deviation', 'diff': 'point estimate of the difference',
          'dbar': 'mean of the paired differences', 't': 'test statistic'}
F = False
NUMERIC = ('th_prop_ci', 'th_two_prop_ci', 'th_two_prop_z')
TH1_DATA = ('th_t_ci_data', 'th_pooled_ci_data', 'th_paired_ci', 'th_paired_t')


def family_of_text(question, prefix):
    return None


def _w(name, fam, value, label, tags=()):
    """A stored mistake: it should get its own Explain Error."""
    n, it = _q(name, fam, 'wrong', value, label, tags)
    it['feedback_expected'] = True
    return n, it


def _other_level(cl):
    """The 'other confidence level' mistake: 90% for any other level, 95% for 90%."""
    return 0.95 if abs(cl - 0.90) < 1e-9 else 0.90


def _crits(cl):
    return [('table', z_tab(cl), 'the table z'), ('tech', z_tech(cl), 'the exact z (technology)')]


def _wrong_crits(cl):
    o = _other_level(cl)
    return [('lvl_tbl', z_tab(o), 'the %d%% critical value (table)' % round(o * 100)),
            ('lvl_tech', z_tech(o), 'the %d%% critical value (technology)' % round(o * 100))]


# --- free response ------------------------------------------------------------------------------

def prop_ci_routes(x, n, cl):
    p = x / n
    se = sqrt(p * (1 - p) / n)
    p6 = r(p, 6)
    se6 = sqrt(p6 * (1 - p6) / n)
    out = [_q('phat', 'phat', 'right', p, 'p-hat = x / n'),
           _w('phat_fail', 'phat', 1 - p, '1 - p-hat (the proportion without the trait)'),
           _w('phat_inv', 'phat', n / x, 'n / x (the fraction upside down)'),
           _w('phat_nx', 'phat', x / (n + x), 'x / (n + x)')]
    for nm, z, lab in _crits(cl):
        E, E6 = z * se, z * se6
        out += [_q('me_' + nm, 'me', 'right', E, 'E = z sqrt(p-hat(1 - p-hat)/n), ' + lab, (nm,)),
                _q('me6_' + nm, 'me', 'right', E6, 'E from the six-place p-hat, ' + lab, (nm, 'precision')),
                _q('ci_' + nm, 'ci', 'right', (p - E, p + E), 'p-hat -/+ E, ' + lab, (nm,)),
                _q('ci6_' + nm, 'ci', 'right', (p6 - r(E6, 6), p6 + r(E6, 6)),
                   'p-hat -/+ E from the six-place Part 1 and Part 2 answers, ' + lab, (nm, 'precision')),
                _q('ci_swap_' + nm, 'ci', 'wrong', (p + E, p - E), 'the endpoints swapped (%s)' % lab),
                _w('me_nosqrt_' + nm, 'me', z * p * (1 - p) / n, 'no square root (%s)' % lab),
                _w('ci_nosqrt_' + nm, 'ci', (p - z * p * (1 - p) / n, p + z * p * (1 - p) / n), 'no square root (%s)' % lab)]
    for nm, z, lab in _wrong_crits(cl):
        E = z * se
        out += [_w('me_' + nm, 'me', E, lab), _w('ci_' + nm, 'ci', (p - E, p + E), lab)]
    out += [_w('me_se', 'me', se, 'the standard error alone (no critical value)'),
            _w('ci_se', 'ci', (p - se, p + se), 'p-hat -/+ the standard error alone (no critical value)')]
    return out


def two_prop_ci_routes(x1, n1, x2, n2, cl):
    p1, p2 = x1 / n1, x2 / n2
    d = p1 - p2
    se = sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    a, b = r(p1, 6), r(p2, 6)
    se6 = sqrt(a * (1 - a) / n1 + b * (1 - b) / n2)
    out = [_q('phat', 'phat', 'right', (p1, p2), 'p-hat1 = x1/n1, p-hat2 = x2/n2'),
           _w('phat_swap', 'phat', (p2, p1), 'the two plans swapped'),
           _w('phat_fail', 'phat', (1 - p1, 1 - p2), 'the proportions who did not die (1 - p-hat)'),
           _w('phat_total', 'phat', (x1 / (n1 + n2), x2 / (n1 + n2)), 'each count divided by the total n1 + n2')]
    for nm, z, lab in _crits(cl):
        E, E6 = z * se, r(z * se6, 6)
        out += [_q('ci_' + nm, 'ci', 'right', (d - E, d + E), '(p-hat1 - p-hat2) -/+ E, ' + lab, (nm,)),
                _q('ci6_' + nm, 'ci', 'right', (a - b - E6, a - b + E6), 'from the six-place Part 1 answers, ' + lab, (nm, 'precision')),
                _q('ci_swap_' + nm, 'ci', 'wrong', (d + E, d - E), 'the endpoints swapped (%s)' % lab),
                _w('ci_rev_' + nm, 'ci', (-d - E, -d + E), 'p-hat2 - p-hat1, the order reversed (%s)' % lab)]
    for nm, z, lab in _wrong_crits(cl):
        E = z * se
        out.append(_w('ci_' + nm, 'ci', (d - E, d + E), lab))
    out.append(_w('ci_se', 'ci', (d - se, d + se), 'the standard error alone (no critical value)'))
    return out


def pooled_z(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    pb = (x1 + x2) / (n1 + n2)
    return (p1 - p2) / sqrt(pb * (1 - pb) * (1 / n1 + 1 / n2))


def two_prop_z_routes(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    pb = (x1 + x2) / (n1 + n2)
    w = 1 / n1 + 1 / n2
    a, b, c = r(p1, 6), r(p2, 6), r(pb, 6)
    z = (p1 - p2) / sqrt(pb * (1 - pb) * w)
    z6 = (a - b) / sqrt(c * (1 - c) * w)
    return [_q('z', 'z', 'right', z, 'the pooled z, full precision'),
            _q('z6', 'z', 'right', z6, 'the pooled z from the six-place p-hat1, p-hat2 and p-bar', ('precision',)),
            # not the book's route (11.4 pools), but a student who uses it is not making a mistake here
            _q('z_unpooled', 'z', 'other', (p1 - p2) / sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2), 'the unpooled z'),
            _w('z_rev', 'z', -z, 'p-hat2 - p-hat1, the order reversed'),
            _w('z6_rev', 'z', -z6, 'p-hat2 - p-hat1, the order reversed (six-place values)'),
            _w('z_nosqrt', 'z', (p1 - p2) / (pb * (1 - pb) * w), 'no square root over the denominator'),
            _w('z6_nosqrt', 'z', (a - b) / (c * (1 - c) * w), 'no square root over the denominator (six-place values)'),
            _w('z_addn', 'z', (p1 - p2) / sqrt(pb * (1 - pb) * (n1 + n2)),
               'n1 + n2 in the standard error in place of 1/n1 + 1/n2 (named in the general feedback)')]


def quantities(q, row, spec):
    t = spec['topic']
    v = lambda k: val(q, row, spec, k)
    if t == 'th_prop_ci':
        return dict(prop_ci_routes(v('x'), v('n'), level(v('cl'))))
    if t == 'th_two_prop_ci':
        return dict(two_prop_ci_routes(v('x1'), v('n1'), v('x2'), v('n2'), level(v('cl'))))
    if t == 'th_two_prop_z':
        return dict(two_prop_z_routes(v('x1'), v('n1'), v('x2'), v('n2')))
    if t in TH1_DATA:
        return dict(th1_routes(q, row, spec))
    return {}


def restrict(Q, text):
    return Q


# --- per-version checks ----------------------------------------------------------------------------

def _stem(q, row):
    return _clean(stem(q, row))


def _ptext(q, row, unit):
    return _clean(render_safe(q, unit.get('questionStatement') or '', row))


def check_version(q, row, spec):
    t = spec['topic']
    out = []
    if t in TH1_DATA:
        return th1_check_version(q, row, spec)
    if t not in NUMERIC:
        return out
    st = _stem(q, row)
    shown = {x.normalize() for x in numbers(st)}
    keys = [k for k in ('x', 'n', 'x1', 'n1', 'x2', 'n2', 'x1_other', 'x2_other') if k in spec]
    for k in keys:
        if val(q, row, spec, k).normalize() not in shown:
            out.append(('ERROR', 'input-not-shown', 'stem', 'the spec input %s = %s is not a number the stem shows.' % (k, val(q, row, spec, k))))
    if 'cl' in spec and (D(round(level(val(q, row, spec, 'cl')) * 100))).normalize() not in shown:
        out.append(('ERROR', 'input-not-shown', 'stem', 'the confidence level in the spec is not in the stem.'))
    if 'alpha' in spec and not re.search(r'(α\s*=\s*|level of significance,?\s*)%s' % re.escape(str(val(q, row, spec, 'alpha'))), st):
        out.append(('ERROR', 'input-not-shown', 'stem', 'the level of significance in the spec is not in the stem.'))
    v = lambda k: val(q, row, spec, k)
    ten = Decimal(10)
    if t == 'th_prop_ci':
        x, n = v('x'), v('n')
        if x < ten or n - x < ten:
            out.append(('ERROR', 'condition', 'stem', 'n p-hat or n(1 - p-hat) is below 10.', '%s, %s' % (x, n - x)))
    if t == 'th_two_prop_ci':
        for x, n in ((v('x1'), v('n1')), (v('x2'), v('n2'))):
            if x < ten or n - x < ten:
                out.append(('ERROR', 'condition', 'stem', 'a sample has fewer than 10 successes or failures.', '%s of %s' % (x, n)))
    if t == 'th_two_prop_z':
        for a, b in (('x1', 'x2'), ('x1_other', 'x2_other')):
            pb = (v(a) + v(b)) / (v('n1') + v('n2'))
            for n in (v('n1'), v('n2')):
                if n * pb < ten or n * (1 - pb) < ten:
                    out.append(('ERROR', 'condition', 'stem', 'n p-bar or n(1 - p-bar) is below 10.', '%s, %s' % (n, pb)))
    return out


# --- multiple choice -------------------------------------------------------------------------------

def _judge_why(choices, rules, what):
    """rules: [(pattern, truth, reason)]; truth is a bool or a function of the match. Exactly the keyed
    choice must be true; each finding names the reason the choice is true or false."""
    out = []
    for i, (txt, keyed) in enumerate(choices):
        hit = None
        for pat, truth, why in rules:
            m = re.search(pat, txt, re.I)
            if m:
                hit = (truth(m) if callable(truth) else truth, why)
                break
        if hit is None:
            out.append(('ERROR', 'cannot-read-choice', 'the calculator could not judge choice %d (%s).' % (i + 1, what), txt))
            continue
        v, why = hit
        if keyed and not v:
            out.append(('ERROR', 'key-false', 'the keyed choice is false: %s (%s).' % (why, what), txt))
        elif v and not keyed:
            out.append(('ERROR', 'unkeyed-true', 'a choice graded wrong is also true: %s (%s).' % (why, what), txt))
    return out


PCT = r'([\d.]+)\s*%'


def th9_facts(st):
    """Scenario facts of the TH9 stem (ISCHEMIA)."""
    m = re.search(r'in which (\d+) patients with (.+?)(?: \([^)]*\))? were (randomly assigned)', st)
    return {'N': int(m.group(1)) if m else None, 'pop': m.group(2) if m else None,
            'random': bool(m and m.group(3))}


def _pop_short(pop):
    """'stable heart disease and moderate or severe ischemia' -> 'stable heart disease and ischemia'."""
    return re.sub(r'\bmoderate or severe\s+', '', pop or '')


def _ci_routes_rounded(q, row, spec, dp=3):
    Q = quantities(q, row, spec)
    return sorted({(r(it['value'][0], dp), r(it['value'][1], dp)) for it in Q.values()
                   if it['family'] == 'ci' and it['kind'] == 'right'})


def _mc_prop_ci(q, row, unit, spec, part, pt, st):
    if part == 3 and re.search(r'correct interpretation of the confidence interval', pt):
        cl = Decimal(round(level(val(q, row, spec, 'cl')) * 100))
        x, n = val(q, row, spec, 'x'), val(q, row, spec, 'n')
        ivs = {(lo * 100, hi * 100) for lo, hi in _ci_routes_rounded(q, row, spec)}
        p_pct = r(x / n * 100, 1)

        def key(m):
            return D(m.group(1)) == cl and (D(m.group(2)), D(m.group(3))) in ivs and D(m.group(2)) > 0
        rules = [(r'^With (\d+)\s*%% confidence, %s to %s of such patients still have chest pain, so the procedure may not end it' % (PCT, PCT), key,
                  'the population proportion with the stated level, the interval computed from x and n; the lower endpoint is above 0'),
                 (r'^There is a \d+\s*% probability that exactly', F,
                  'a confidence level is not the probability for one interval, and the parameter is not known exactly (book 8.1/8.4)'),
                 (r'^With \d+\s*%% confidence, between %s and %s of the \d+ patients in the study still had' % (PCT, PCT), F,
                  'a confidence statement is about the population; the sample proportion is known exactly (%s%%), so '
                  'confidence about the sample is the sample-for-population mistake (TH9 8.4 P4, Hala 2026-12-03)' % p_pct),
                 (r'^Between %s and %s of the (\d+) patients in the study still had' % (PCT, PCT),
                  lambda m: D(m.group(1)) == D(m.group(2)) == p_pct,
                  'the interval estimates the population; exactly %s%% of the %s patients in the sample had it' % (p_pct, n)),
                 (r'^With (\d+)\s*%% confidence, a stent ends the chest pain of between %s and %s' % (PCT, PCT),
                  lambda m: (D(m.group(2)), D(m.group(3))) in {(100 - b, 100 - a) for a, b in ivs},
                  'the interval is for the proportion who STILL have pain; the proportion whose pain ends is 1 minus it')]
        return rules, 'intervals %s' % sorted(ivs)
    return None


def _mc_two_prop_ci(q, row, unit, spec, part, pt, st):
    if part == 2 and re.search(r'correct interpretation of the confidence interval', pt):
        ivs = _ci_routes_rounded(q, row, spec)
        has0 = all(lo < 0 < hi for lo, hi in ivs)
        below = all(hi < 0 for lo, hi in ivs)
        above = all(lo > 0 for lo, hi in ivs)
        rules = [(r'^The interval contains 0, so the data give no evidence that the proportions who die differ', has0,
                  'an interval for p1 - p2 that contains 0: not sufficient evidence of a difference (book 9.4)'),
                 (r'^The stent-first plan lowers the proportion who die, since the sample difference is negative', below,
                  'only an interval entirely below 0 shows p1 < p2; a negative sample difference alone does not'),
                 (r'^The two population proportions are exactly equal, since the interval contains 0', F,
                  'an interval containing 0 never shows that the proportions are equal'),
                 (r'^The medication-first plan lowers the proportion who die, since the upper endpoint is positive', above,
                  'only an interval entirely above 0 shows p1 > p2; a positive upper endpoint alone does not')]
        return rules, 'intervals %s' % ivs
    return None


def _mc_two_prop_z(q, row, unit, spec, part, pt, st):
    v = lambda k: val(q, row, spec, k)
    alpha = v('alpha')
    crit = z_tab(float(1 - alpha))      # two-tailed: z(alpha/2), the table value for level 1 - alpha
    z1 = pooled_z(v('x1'), v('n1'), v('x2'), v('n2'))
    z2 = pooled_z(v('x1_other'), v('n1'), v('x2_other'), v('n2'))
    rej1, rej2 = abs(r(z1, 2)) >= crit, abs(r(z2, 2)) >= crit
    texts = [_ptext(q, row, s) for s in q.steps]
    later_ns = len(texts) > 2 and bool(re.search(r'None of these differences was statistically significant', texts[2]))
    pain_relief = any(re.search(r'showed that a stent reduces chest pain', t) for t in texts)
    pain_left = any(re.search(r'still had it', t) for t in texts)
    what = 'z1 %s, z2 %s, critical %s; later results not significant: %s' % (r(z1, 4), r(z2, 4), crit, later_ns)
    if part == 1 and re.search(r'which conclusions are correct', pt):
        m = re.search(r'z\s*≈\s*([-\d.]+) for the other deaths', pt)
        if not m or D(m.group(1)) != r(z2, 2):
            return [('ERROR', 'shown-z-wrong', 'the part states a z for the other deaths that is not the pooled z from the table.',
                     '%s vs %s' % (m.group(1) if m else None, r(z2, 2)))]
        rules = [(r'^Reject H 0 in both tests', rej1 and rej2, 'reject H0 when |z| >= %s (two-tailed)' % crit),
                 (r'^Reject H 0 for cardiovascular deaths only; fail to reject it for other deaths', rej1 and not rej2,
                  'reject H0 when |z| >= %s (two-tailed)' % crit),
                 (r'^Reject H 0 for other deaths only, since only that test statistic is positive', F,
                  'a two-tailed test rejects for a large |z| of either sign'),
                 (r'^Fail to reject H 0 in both tests, since the statistics have opposite signs', F,
                  'the signs of two separate tests do not decide either test')]
        return rules, what
    if part == 2 and re.search(r'explain the significant results', pt):
        rules = [(r'^Either result could be a Type I error, so neither is a reliable finding without confirmation', later_ns and rej1 and rej2,
                  'both tests rejected H0, and the longer follow-up did not confirm either difference; rejecting a true H0 is a Type I error'),
                 (r'^The tests show that a stent first prevents cardiovascular deaths but causes more deaths from other causes', F,
                  'a significant difference is not a proof of cause, and the longer follow-up did not confirm it'),
                 (r'^The \d+\s*-?\s*year results show that the Part 2 differences were not real', F,
                  'failing to reject H0 never shows that H0 is true (book 10.1)'),
                 (r'^A stent first lowers the deaths from any cause, since it lowers cardiovascular deaths', F,
                  'the any-cause difference was not significant, and other-cause deaths went the other way')]
        return rules, what
    if part == 3 and re.search(r'Which recommendation do the results support', pt):
        rules = [(r'^Start with medication, since no survival benefit was shown, and consider a stent if pain continues', later_ns and pain_relief,
                  'no difference in deaths was confirmed, and ORBITA-2 showed a stent reduces chest pain'),
                 (r'^Get a stent now, since a stent first lowers cardiovascular deaths', not later_ns and rej1 and z1 < 0,
                  'the lower cardiovascular death rate was not confirmed by the longer follow-up'),
                 (r'^Never get a stent, since a stent does not help patients live longer', F,
                  'not finding a survival benefit does not show there is none, and a stent reduces chest pain'),
                 (r'^Choose either plan, since the trial proved the two plans have identical results', F,
                  'a test can never prove that two proportions are equal')]
        return rules, what
    if part == 4 and re.search(r'present the whole picture', pt):
        rules = [(r"^No; the proportions ignore follow-up time, and which patients' pain a stent relieves is still open", pain_left,
                  'the part states that many patients still had pain after every artery was opened: an open question'),
                 (r'^Yes; the trial randomly assigned over \d+ patients, so nothing is left to study', F,
                  'a large randomized trial still leaves the open question the part states'),
                 (r'^No; the trial should have let each patient choose a plan', F,
                  'letting patients choose brings confounding; random assignment is the strength of the trial (book 1.3)'),
                 (r'^Yes; both tests rejected the null hypothesis, so the question for the patient is fully answered', F,
                  'the rejections were not confirmed by the longer follow-up, and the pain question is open')]
        return rules, what
    return None


def _mc_questions(q, row, unit, spec, part, pt, st):
    f = th9_facts(st)
    pop, N = f['pop'], f['N']
    if part == 0 and re.search(r'Which question can .* answer using the trial data', pt):
        rules = [(r'^Among (patients .+?), does a stent first change the proportion who die\?$',
                  lambda m: f['random'] and pop is not None and pop.startswith(re.sub(r'^patients with ', '', m.group(1))),
                  'the trial randomly assigned patients with %s and counted deaths; a question about another group goes beyond its data' % pop),
                 (r'^Did the stent that a neighbor', F,
                  'one person outside the trial: the data answer a question about a group (book 1.1)'),
                 (r'^Why does a stent first lower', F,
                  'it assumes a lowering the data have not shown and asks for a mechanism that counts cannot give')]
        return rules, 'trial population: %s' % pop
    if part == 1 and re.search(r'Identify the population and the sample', pt):
        def ps(m):
            p_ok = re.fullmatch(r'All patients with %s' % re.escape(_pop_short(pop)), m.group(1).strip()) is not None \
                or re.fullmatch(r'All patients with %s' % re.escape(pop), m.group(1).strip()) is not None
            return p_ok and m.group(2).strip() == 'The %d patients in the trial' % N
        rules = [(r'^Population: (.+?); Sample: (.+)$', ps,
                  'population = all patients with %s (the group the question is about), sample = the %s patients in the trial' % (pop, N))]
        return rules, 'trial population: %s, N %s' % (pop, N)
    if part == 2 and re.search(r'parameter or a statistic', pt):
        m = re.search(r'(\d+) of the (\d+) stent-first patients, about %s' % PCT, pt)
        if not m:
            return [('ERROR', 'cannot-read-part', 'the calculator could not read the counts in this part.', pt[:200])]
        x, n, shown = D(m.group(1)), D(m.group(2)), D(m.group(3))
        if r(x / n * 100, 2) != shown:
            return [('ERROR', 'shown-value-wrong', 'the percentage shown is not x / n.', '%s vs %s' % (shown, r(x / n * 100, 2)))]
        is_stat = n <= N    # the counts come from trial patients, a sample of the population
        reasons = [(r'describes the stent-first patients in the sample', True, 'it is computed from the sample'),
                   (r'includes every stent-first patient who was followed', F, 'every followed patient is still a trial patient, so it describes the sample'),
                   (r'comes from a large randomized trial', F, 'size and design do not make a sample value a parameter'),
                   (r'describes all patients with', F, 'it is computed from the trial patients, not all patients')]

        def judge(m):
            for pat, ok, _ in reasons:
                if re.search(pat, m.group(3)):
                    return ok and (m.group(1).lower() == 'statistic') == is_stat and D(m.group(2)) == shown
            return None
        rules = [(r'^A (statistic|parameter), because %s (.+)$' % PCT, judge,
                  'a value computed from the sample (%s of %s trial patients) is a statistic (book 1.1)' % (x, n))]
        return rules, '%s/%s from a sample of %s' % (x, n, N)
    if part == 3 and re.search(r'descriptive and inferential', pt):
        sents = re.findall(r'“([^”]+)”', pt) or re.findall(r'"([^"]+)"', pt)
        if len(sents) != 2:
            return [('ERROR', 'cannot-read-part', 'the calculator could not read the two sentences.', pt[:200])]

        def kind(s):
            if re.search(r'\b\d+ of the \d+\b', s):
                return 'descriptive'      # reports counts from the sample
            if re.search(r'^For patients with', s) and not re.search(r'\d', s):
                return 'inferential'      # a claim about the whole population
            return None
        k1, k2 = kind(sents[0]), kind(sents[1])
        rules = [(r'^The first sentence is (descriptive|inferential), and the second is (descriptive|inferential)\.$',
                  lambda m: (m.group(1), m.group(2)) == (k1, k2), 'sentence 1 reports sample counts, sentence 2 generalizes to the population (book 1.1)'),
                 (r'^Both sentences are (descriptive|inferential), because', lambda m: k1 == k2 == m.group(1),
                  'sentence 1 is %s, sentence 2 is %s' % (k1, k2))]
        return rules, 'sentences: %s, %s' % (k1, k2)
    return None


def _mc_variables(q, row, unit, spec, part, pt, st):
    m = re.search(r'^Classify the (.+?)\.$', pt)
    if part in (0, 1, 2) and m:
        var = m.group(1)
        if re.search(r'\bnumber (who|of)\b', var):
            want, why = ('quantitative', 'discrete', 'ratio'), 'a count: whole numbers, a true zero'
        elif re.search(r'\btime\b|\byears\b', var):
            want, why = ('quantitative', 'continuous', 'ratio'), 'a measured amount of time: any value in a range, a true zero'
        elif re.search(r'\bplans?\b', var) and re.search(r'treatment plan of each patient \(([^)]+ or [^)]+)\)', st):
            want, why = ('qualitative', 'neither', 'nominal'), 'category names with no order'
        else:
            return [('ERROR', 'cannot-read-part', 'the calculator does not know this variable.', var)]
        rules = [(r'^(Qualitative|Quantitative); (neither|discrete|continuous); (nominal|ordinal|interval|ratio)$',
                  lambda mm: tuple(g.lower() for g in mm.groups()) == want, '%s is %s (book 1.2): %s' % (var, '; '.join(want), why))]
        return rules, var
    if part == 3 and re.search(r'Which data does this comparison need', pt):
        rules = [(r'^The number of patients who died and the number of patients in each plan$', True,
                  'a proportion is x / n for each plan, so both counts are needed'),
                 (r'mean number of years of follow-up', F, 'a mean follow-up time gives no proportion who died'),
                 (r'number of patients who died in each plan, compared directly', F, 'counts are not proportions; each must be divided by its plan size'),
                 (r'total number who died and the total of \d+ patients, with the plans combined', F,
                  'combining the plans removes the comparison between them')]
        return rules, 'proportion = x / n per plan'
    return None


def _mc_design(q, row, unit, spec, part, pt, st):
    f = th9_facts(st)
    if part == 0 and re.search(r'observational study or an experiment', pt):
        design = 'experiment' if f['random'] else 'observational study'

        def judge(m):
            return m.group(1).lower() == design and bool(re.search(r'\bassigned\b', m.group(2)))
        rules = [(r'^An? (experiment|observational study), because (.+)$', judge,
                  'the researchers assigned the plans (stem: randomly assigned), which makes it an experiment; observing, the condition or the size do not decide it (book 1.3)')]
        return rules, design
    if part == 1 and re.search(r'Why could this comparison be misleading', pt):
        chose = bool(re.search(r'who chose', pt))
        rules = [(r'^Patients who chose a stent may differ in health in ways that affect survival', chose,
                  'patients chose their own treatment, so a confounding variable such as health can explain a difference (book 1.3)'),
                 (r'fewer patients than the trial, so its death rates cannot be trusted', F, 'the bias does not depend on the size'),
                 (r'cannot be compared between two groups of different sizes', F, 'a rate divides by each group size'),
                 (r'knew which treatment they received, so they reported their health falsely', F, 'deaths are recorded, not self-reported')]
        return rules, 'patients chose: %s' % chose
    if part == 2 and re.search(r'Why did the researchers use a placebo procedure', pt):
        rules = [(r'^The placebo procedure lets both groups believe they had the treatment', True,
                  'a placebo is a fake treatment, so the control group believes it was treated (book 1.3)'),
                 (r'widens the narrowed arteries', F, 'a placebo has no active treatment'),
                 (r'compare a stent with medication', F, 'the control group had a placebo procedure, not medication'),
                 (r'removes the need to assign the plans by chance', F, 'random assignment is still needed')]
        return rules, 'placebo control'
    if part == 3 and re.search(r'What can the researchers conclude', pt):
        ctrl = bool(re.search(r'than in the placebo group', pt)) and bool(re.search(r'too large to be due to chance', pt))
        rules = [(r'^The stent itself, not the belief in it, reduced the chest pain', ctrl,
                  'both groups believed they were treated, and the difference is too large for chance'),
                 (r'^The belief in a stent, not the stent itself', F, 'the placebo group had the same belief'),
                 (r'lowers the proportion of patients who die', F, 'ORBITA-2 measured chest pain, not deaths'),
                 (r'^Chest pain ends for every patient', F, 'a group difference says nothing about every individual')]
        return rules, 'placebo-controlled and significant: %s' % ctrl
    return None


def _mc_sources(q, row, unit, spec, part, pt, st):
    f = th9_facts(st)
    m = re.search(r'Of the (\d+) patients who returned the survey, %s said' % PCT, st)
    self_sel = bool(m)
    if part == 0 and re.search(r'What does this survey show', pt):
        rules = [(r'^That these patients believe a stent saved their life, not that it did', self_sel,
                  'a survey records what patients believe, not what the stent did (book 1.5)'),
                 (r'^That a stent saves the lives of about \d+\s*%', F, 'a belief is not evidence of the outcome'),
                 (r'since \d+ patients is a large sample', F, 'a larger sample does not turn beliefs into evidence'),
                 (r'^That \d+\s*% of all stent patients believe', F, 'only those who returned the survey answered (self-selected), so it does not describe all stent patients')]
        return rules, 'survey of those who returned it: %s' % self_sel
    if part == 1 and re.search(r'Which source can show whether a stent first changes', pt):
        rules = [(r'^The ISCHEMIA trial, because it assigned the plans by chance and counted deaths', f['random'],
                  'only random assignment lets a difference in deaths be put down to the plan (book 1.3/1.5)'),
                 (r'^The survey, because the patients experienced', F, 'self-reported belief, not an outcome'),
                 (r'^Hospital records of patients who chose a stent', F, 'patients chose: observational, confounded'),
                 (r'^A larger survey of \d+ stent patients', F, 'a larger biased sample is still biased')]
        return rules, 'randomized trial: %s' % f['random']
    if part == 2 and re.search(r'match the trial.s data', pt):
        target = 'patients with ' + _pop_short(f['pop'])

        def judge(mm):
            old, new = mm.group(1), mm.group(2)
            if old == 'heart patients':
                return new == target or new == 'patients with ' + (f['pop'] or '')
            return F
        rules = [(r"^Replace '(.+?)' with '(.+?)'$", judge,
                  'the conclusion must name the trial population (%s); the survey cannot show an effect' % target)]
        return rules, 'trial population: %s' % f['pop']
    return None


def _mc_display(q, row, unit, spec, part, pt, st):
    m = re.search(r'Stent first \| ([\d.]+) \| ([\d.]+) \| Medication first \| ([\d.]+) \| ([\d.]+)', st)
    if not m:
        return [('ERROR', 'cannot-read-table', 'the calculator could not read the table of percentages.', st[-300:])]
    s6, s5, m6, m5 = (D(x) for x in m.groups())
    what = 'stent %s, %s; medication %s, %s' % (s6, s5, m6, m5)
    if part == 0 and re.search(r'Which display is most appropriate', pt):
        rules = [(r"^A side-by-side bar graph of the two plans' percentages", True,
                  'side-by-side bars compare two groups at each category (book 2.2)'),
                 (r'^A stacked bar graph with the two plans stacked at each time', s6 + m6 == 100,
                  'stacking needs parts of one whole; the plans at one time add to %s%%' % (s6 + m6)),
                 (r'^A pie chart for each plan, with a slice for each time', s6 + s5 == 100,
                  'a pie needs parts of one whole; one plan\'s times add to %s%%' % (s6 + s5)),
                 (r'^A Pareto chart of the four percentages', F,
                  'a Pareto chart orders one variable\'s categories by size and breaks the pairs of plans')]
        return rules, what
    if part == 1 and re.search(r'What does the graph show about the two plans', pt):
        nums = {x.normalize() for x in numbers(pt)}
        if not {s6.normalize(), s5.normalize(), m6.normalize(), m5.normalize()} <= nums:
            return [('ERROR', 'graph-values', 'the graph does not show the table\'s percentages.', what)]
        rules = [(r'^One time gives only part of the picture: stent first is higher early and lower later', s6 > m6 and s5 < m5,
                  'stent %s vs %s by 6 months, %s vs %s by 5 years' % (s6, m6, s5, m5)),
                 (r'^The stent-first percentage is lower at both times', s6 < m6 and s5 < m5, 'stent %s vs %s, %s vs %s' % (s6, m6, s5, m5)),
                 (r'^The 6\s*-?\s*month percentages alone show which plan is better', (s6 > m6) == (s5 > m5),
                  'the order of the plans changes between the times'),
                 (r'^The difference between the plans is the same at both times', s6 - m6 == s5 - m5,
                  'differences %s and %s' % (s6 - m6, s5 - m5))]
        return rules, what
    if part == 2 and re.search(r'show that the stent-first plan is better for such patients', pt):
        est = bool(re.search(r'The trial estimated', st))
        rules = [(r'^No; the graph describes only the sample, so a test is needed', est,
                  'the percentages describe the trial patients; a claim about all such patients needs inference (book 1.1)'),
                 (r'^Yes; the stent-first bar is shorter by 5\s*-?\s*years', F, 'a sample difference alone does not show a population difference'),
                 (r'^Yes; only the 5\s*-?\s*year percentages matter', F, 'a sample difference alone does not show a population difference'),
                 (r'^No; the graph should show the numbers of patients instead of percentages', F,
                  'percentages are the right way to compare groups; the reason is wrong')]
        return rules, what
    return None


# Type I / II: a decision and the truth, read from the choice ("Rejecting that the proportions are equal
# when they are equal"), and the consequence matched to the cell it describes
CONSEQ = [(r'for no real benefit|for a benefit that is not real$', ('reject', 'equal')),
          (r'miss a real benefit', ('fail', 'differ')),
          (r'for a real benefit|rests on a real difference', ('reject', 'differ')),
          (r'no plan is chosen for a benefit that is not real|no real benefit is missed', ('fail', 'equal'))]


def _cell_of(conseq):
    # the most specific phrase first: 'no plan is chosen for a benefit that is not real' is (fail, equal)
    for pat, cell in sorted(CONSEQ, key=lambda c: -len(c[0])):
        if re.search(pat, conseq):
            return cell
    return None


def _mc_hyp_errors(q, row, unit, spec, part, pt, st):
    two = bool(re.search(r'whether the proportion .* differs between', st))
    if part == 0 and re.search(r'null and alternative hypotheses', pt):
        def judge(m):
            h0, ha = m.group(1), m.group(2)
            h0_eq = bool(re.search(r'\bare equal\b', h0))
            ha_dir = ('ne' if re.search(r'\bdiffer\b', ha) else 'lt' if re.search(r'\blower\b', ha)
                      else 'eq' if re.search(r'\bequal\b', ha) else 'other')
            return h0_eq and ha_dir == ('ne' if two else None)
        rules = [(r'^H 0: (.+?) H a: (.+)$', judge,
                  'H0 states equality; the stem asks whether the proportions differ, so Ha is two-sided (book 10.1)')]
        return rules, 'two-sided: %s' % two
    m = re.search(r'Which statement describes a Type (I+) error', pt)
    if part in (1, 2) and m:
        want = ('reject', 'equal') if m.group(1) == 'I' else ('fail', 'differ')

        def judge(mm):
            dec = 'reject' if mm.group(1) == 'Rejecting' else 'fail'
            truth = 'equal' if mm.group(2) == 'are equal' else 'differ'
            return (dec, truth) == want and _cell_of(mm.group(3)) == want
        rules = [(r'^(Rejecting|Failing to reject) that the proportions are equal when they (are equal|differ), so (.+)$', judge,
                  'a Type %s error is %s H0 when the proportions %s, and its consequence must be that case (book 10.1)'
                  % (m.group(1), 'rejecting' if want[0] == 'reject' else 'failing to reject', 'are equal' if want[1] == 'equal' else 'differ'))]
        return rules, 'Type %s' % m.group(1)
    if part == 3 and re.search(r'Which error is more serious', pt):
        risk = bool(re.search(r'has its own risks', pt))
        rules = [(r'^A Type I error, because a false finding for a stent first could mean an unneeded procedure', risk,
                  'a Type I error finds a difference that is not there and would send the patient to a risky procedure for no benefit'),
                 (r'^A Type II error, because a missed difference could lead the patient into an unneeded procedure', F,
                  'a Type II error misses a difference, so it does not steer the patient to the procedure'),
                 (r'^Neither error, because the level of significance makes both errors equally likely', F,
                  'the level of significance is the probability of a Type I error only'),
                 (r'^A Type II error, because a Type II error is always more likely', F,
                  'beta is not always larger than alpha, and likelihood is not seriousness')]
        return rules, 'the procedure has its own risks: %s' % risk
    return None


# --- TH1: raw-data t intervals and the paired t test -------------------------------------------------

def sig(v, k=5):
    """v to k significant digits, half up: what a TI-84 statistics screen shows (TInterval '(56.175,57.945)')."""
    v = fd(v)
    if v == 0:
        return v
    return v.quantize(Decimal(1).scaleb(v.adjusted() - k + 1), ROUND_HALF_UP)


def _num_cell(s):
    s = re.sub(r'<[^>]+>', '', s).replace('−', '-').replace('&minus;', '-').replace('█', '')
    s = re.sub(r'\s+', '', s)
    try:
        return D(s)
    except Exception:
        return None


def stem_tables(q, row):
    """[(title, [[cell values]])]: every data table in the question statement, each data cell rendered for
    this version (the row label in <th> is left out)."""
    st = q.d.get('questionStatement') or ''
    out = []
    for m in re.finditer(r'(?:<p id="qbx-[\w-]+-title"[^>]*>(.*?)</p>\s*)?<table[^>]*\bdata-table\b[^>]*>(.*?)</table>', st, re.S):
        title = _clean(re.sub(r'<[^>]+>', ' ', render_safe(q, m.group(1) or '', row)))
        body = re.search(r'<tbody>(.*?)</tbody>', m.group(2), re.S)
        rows = []
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', body.group(1) if body else '', re.S):
            tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
            if tds:
                rows.append([_num_cell(q.render(td, row)) for td in tds])
        out.append((title, rows))
    return out


def _col(rows, j):
    return [rw[j] for rw in rows if len(rw) > j and rw[j] is not None]


def th1_data(q, row, spec):
    """The topic's data: 8.3 one column; 9.2 (Population 1, Population 2) by the title words pop1/pop2;
    9.3/11.3 (x, y) from the one two-column table."""
    tabs = stem_tables(q, row)
    t = spec['topic']
    if t == 'th_pooled_ci_data':
        pick = lambda w: [rows for title, rows in tabs if str(w).lower() in title.lower()]
        a, b = pick(spec.get('pop1', '')), pick(spec.get('pop2', ''))
        return (_col(a[0], 0) if len(a) == 1 else [], _col(b[0], 0) if len(b) == 1 else [])
    if not tabs:
        return [] if t == 'th_t_ci_data' else ([], [])
    rows = tabs[0][1]
    if t == 'th_t_ci_data':
        return _col(rows, 0)
    pairs = [rw for rw in rows if len(rw) >= 2 and rw[0] is not None and rw[1] is not None]
    return [p[0] for p in pairs], [p[1] for p in pairs]


def _msd(d):
    n = Decimal(len(d))
    xb = sum(d) / n
    ss = sum((x - xb) ** 2 for x in d)
    return n, xb, (ss / (n - 1)).sqrt(), (ss / n).sqrt()


def _tc(df, a, nm_suffix=''):
    return [('table' + nm_suffix, t_tab(int(df), a), 'the table t (df = %s)' % df),
            ('tech' + nm_suffix, t_tech(int(df), a), 'the exact t (technology, df = %s)' % df)]


def _ci_set(center, se_by, crits, lab0, tag0=()):
    """Right intervals center -/+ c se for each critical value and each standard error (full, six-place)."""
    out = []
    for nm, c, lab in crits:
        for snm, se, stag in se_by:
            e = c * se
            out += [_q('me_%s%s' % (nm, snm), 'me', 'right', e, 'E with %s%s' % (lab, stag and ', six-place s' or ''),
                       (nm,) + (('precision',) if stag else ()) + tag0),
                    _q('ci_%s%s' % (nm, snm), 'ci', 'right', (center - e, center + e), '%s with %s%s' % (lab0, lab, stag and ', six-place s' or ''),
                       (nm,) + (('precision',) if stag else ()) + tag0)]
    return out


def _wrong_ci(name, center, e, label, ci_fb=True):
    """A mistake for E and for the interval. E's twin always expects its own Explain Error; the interval's
    only when ci_fb (the question stores that mistake for the interval too)."""
    ci = (center - e, center + e)
    return [_w('me_' + name, 'me', e, label),
            _w('ci_' + name, 'ci', ci, label) if ci_fb else _q('ci_' + name, 'ci', 'wrong', ci, label)]


def t_data_routes(d, cl):
    """8.3: x-bar, s, E and the interval from one raw-data column."""
    n, xb, s, s0 = _msd(d)
    a = Decimal(1) - Decimal(repr(cl))
    srt = sqrt(n)
    out = [_q('mean', 'mean', 'right', xb, 'x-bar = sum x / n'),
           _w('mean_n1', 'mean', sum(d) / (n - 1), 'the sum divided by n - 1'),
           _q('mean_med', 'mean', 'wrong', sorted(d)[len(d) // 2] if len(d) % 2 else (sorted(d)[len(d) // 2 - 1] + sorted(d)[len(d) // 2]) / 2, 'the median'),
           _q('sd', 'sd', 'right', s, 's with n - 1'),
           _w('sd_n', 'sd', s0, 'the standard deviation dividing by n, not n - 1'),
           _q('sd_var', 'sd', 'wrong', s * s, 'the variance s squared')]
    crits = _tc(n - 1, float(a / 2))
    out += _ci_set(xb, [('', s / srt, ''), ('6', r(s, 6) / srt, '6')], crits, 'x-bar -/+ E')
    for nm, c, lab in crits:
        e = c * s / srt
        out += [_q('ci_swap_' + nm, 'ci', 'wrong', (xb + e, xb - e), 'the endpoints swapped (%s)' % lab)]
        out += _wrong_ci('nsqrt_' + nm, xb, c * s / n, 's divided by n, not sqrt(n) (%s)' % lab, ci_fb=False)
    for nm, z, lab in _crits(cl):
        out += _wrong_ci('z_' + nm, xb, z * s / srt, 'z in place of t (%s)' % lab)
    e = t_tech(int(n - 1), float(a / 2)) * s / srt
    out.append(_q('ci_ti', 'ci', 'right', (sig(xb - e), sig(xb + e)), 'the TI-84 TInterval screen (endpoints to five significant digits)', ('ti',)))
    return out


def pooled_routes(d1, d2, cl):
    """9.2: x-bar1 - x-bar2 and the pooled t interval from two raw-data columns."""
    n1, m1, s1, _ = _msd(d1)
    n2, m2, s2, _ = _msd(d2)
    a = Decimal(1) - Decimal(repr(cl))
    diff = m1 - m2
    w = sqrt(1 / n1 + 1 / n2)
    sp = lambda u, v: (((n1 - 1) * u * u + (n2 - 1) * v * v) / (n1 + n2 - 2)).sqrt()
    se, se6 = sp(s1, s2) * w, sp(r(s1, 6), r(s2, 6)) * w
    out = [_q('diff', 'diff', 'right', diff, 'x-bar1 - x-bar2'),
           _w('diff_rev', 'diff', -diff, 'x-bar2 - x-bar1, the populations swapped')]
    crits = _tc(n1 + n2 - 2, float(a / 2))
    out += _ci_set(diff, [('', se, ''), ('6', se6, '6')], crits, '(x-bar1 - x-bar2) -/+ E, pooled')
    for nm, c, lab in crits:
        e = c * se
        out += [_q('ci_swap_' + nm, 'ci', 'wrong', (diff + e, diff - e), 'the endpoints swapped (%s)' % lab),
                _q('ci_rev_' + nm, 'ci', 'wrong', (-diff - e, -diff + e), 'x-bar2 - x-bar1, the order reversed (%s)' % lab)]
    for nm, c, lab in _tc(min(n1, n2) - 1, float(a / 2), '_cons'):
        out += _wrong_ci('df_' + nm, diff, c * se, 'the conservative df, the smaller of n1 - 1 and n2 - 1, with the pooled s_p (%s)' % lab)
    for nm, z, lab in _crits(cl):
        out += _wrong_ci('z_' + nm, diff, z * se, 'z in place of t (%s)' % lab)
    # Welch (unpooled, Welch df): not the stem's equal-variance method, but not a mistake to report either
    v1, v2 = s1 * s1 / n1, s2 * s2 / n2
    sew = (v1 + v2).sqrt()
    dfw = float((v1 + v2) ** 2 / (v1 * v1 / (n1 - 1) + v2 * v2 / (n2 - 1)))
    ew = fd(stats.t.isf(float(a / 2), dfw)) * sew
    out.append(_q('ci_welch', 'ci', 'other', (diff - ew, diff + ew), 'the Welch interval (technology, unpooled)'))
    e = t_tech(int(n1 + n2 - 2), float(a / 2)) * se
    out.append(_q('ci_ti', 'ci', 'right', (sig(diff - e), sig(diff + e)),
                  'the TI-84 2-SampTInt screen, Pooled: Yes (endpoints to five significant digits)', ('ti',)))
    return out


def paired_ci_routes(x, y, cl):
    """9.3: d = y - x, d-bar, s_d and the paired t interval."""
    d = [b - a for a, b in zip(x, y)]
    n, db, sd, sd0 = _msd(d)
    a = Decimal(1) - Decimal(repr(cl))
    srt = sqrt(n)
    out = [_q('dbar', 'dbar', 'right', db, 'd-bar, the mean of d = y - x'),
           _w('dbar_rev', 'dbar', -db, 'd = x - y, the differences reversed'),
           _q('sd', 'sd', 'right', sd, 's_d with n - 1'),
           _w('sd_n', 'sd', sd0, 's_d dividing by n, not n - 1'),
           _q('sd_var', 'sd', 'wrong', sd * sd, 'the variance of the differences')]
    crits = _tc(n - 1, float(a / 2))
    out += _ci_set(db, [('', sd / srt, ''), ('6', r(sd, 6) / srt, '6')], crits, 'd-bar -/+ E')
    for nm, c, lab in crits:
        e = c * sd / srt
        out += [_q('ci_swap_' + nm, 'ci', 'wrong', (db + e, db - e), 'the endpoints swapped (%s)' % lab),
                _q('ci_rev_' + nm, 'ci', 'wrong', (-db - e, -db + e), 'd = x - y, the differences reversed (%s)' % lab)]
        out += _wrong_ci('nsqrt_' + nm, db, c * sd / n, 's_d divided by n, not sqrt(n) (%s)' % lab)
    for nm, z, lab in _crits(cl):
        out += _wrong_ci('z_' + nm, db, z * sd / srt, 'z in place of t (%s)' % lab)
    e = t_tech(int(n - 1), float(a / 2)) * sd / srt
    out.append(_q('ci_ti', 'ci', 'right', (sig(db - e), sig(db + e)), 'the TI-84 TInterval screen on the differences (five significant digits)', ('ti',)))
    return out


def paired_t_routes(x, y):
    """11.3: t = d-bar / (s_d / sqrt(n)), with the hand routes that round the standard error first."""
    d = [b - a for a, b in zip(x, y)]
    n, db, sd, _ = _msd(d)
    srt = sqrt(n)
    se = sd / srt
    return [_q('t', 't', 'right', db / se, 't = d-bar / (s_d / sqrt(n)), full precision'),
            _q('t6', 't', 'right', db / (r(sd, 6) / srt), 't from the six-place s_d', ('precision',)),
            _q('t_se6', 't', 'right', db / r(se, 6), 't from the standard error rounded to six places', ('precision',)),
            _q('t_se4', 't', 'right', db / r(se, 4), 't from the standard error rounded to four places (the hand route, 8.077)', ('precision', 'hand')),
            _w('t_nosqrt', 't', db / sd, 'd-bar / s_d, not divided by sqrt(n)'),
            _w('t_n', 't', db / (sd / n), 's_d divided by n, not sqrt(n)'),
            _q('t_rev', 't', 'wrong', -db / se, 'd = x - y, the differences reversed')]


def th1_routes(q, row, spec):
    t = spec['topic']
    data = th1_data(q, row, spec)
    if t == 'th_t_ci_data':
        return t_data_routes(data, level(val(q, row, spec, 'cl'))) if len(data) >= 2 else []
    x, y = data
    if len(x) < 2 or len(y) < 2:
        return []
    if t == 'th_pooled_ci_data':
        return pooled_routes(x, y, level(val(q, row, spec, 'cl')))
    if t == 'th_paired_ci':
        return paired_ci_routes(x, y, level(val(q, row, spec, 'cl')))
    return paired_t_routes(x, y)


def _right_ci(q, row, spec, dp=2, ti=False):
    """The intervals a student reports from the right routes, rounded to dp (the TI-84 screen only when ti)."""
    return sorted({(r(it['value'][0], dp), r(it['value'][1], dp)) for nm, it in th1_routes(q, row, spec)
                   if it['family'] == 'ci' and it['kind'] == 'right' and (ti or 'ti' not in it['tags'])})


def _paired_ci_for(q, row, spec):
    """11.3 quotes the 9.3 interval: the paired interval from the same table at spec 'cl'."""
    x, y = th1_data(q, row, spec)
    return sorted({(r(it['value'][0], 2), r(it['value'][1], 2)) for nm, it in paired_ci_routes(x, y, level(val(q, row, spec, 'cl')))
                   if it['family'] == 'ci' and it['kind'] == 'right' and 'ti' not in it['tags']})


IV = r'\(\s*([-−]?)\s*([\d.]+)\s*,\s*([-−]?)\s*([\d.]+)\s*\)'


def _intervals_in(text):
    return [(D(('-' if a else '') + b), D(('-' if c else '') + e)) for a, b, c, e in re.findall(IV, text)]


def _part_texts(q, row):
    return [_ptext(q, row, s) for s in q.steps]


def th1_check_version(q, row, spec):
    t = spec['topic']
    out = []
    st = _stem(q, row)
    data = th1_data(q, row, spec)
    cols = [data] if t == 'th_t_ci_data' else list(data)
    if any(len(c) < 2 for c in cols):
        return [('ERROR', 'data', 'stem', 'the calculator could not read the data table(s) in the stem.', str([len(c) for c in cols]))]
    if t != 'th_t_ci_data' and t != 'th_pooled_ci_data' and len(cols[0]) != len(cols[1]):
        out.append(('ERROR', 'data', 'stem', 'the paired columns have different lengths.', '%s, %s' % (len(cols[0]), len(cols[1]))))
    if not re.search(r'simple random sample', st):
        out.append(('ERROR', 'condition', 'stem', 'the stem does not say the data are a simple random sample.'))
    if not re.search(r'approximately normal', st):
        out.append(('ERROR', 'condition', 'stem', 'n is below 30 and the stem does not say the population (or the differences) is approximately normal.'))
    if t in ('th_t_ci_data', 'th_pooled_ci_data'):
        m = re.search(r"(\d+) mean annual temperatures", st)
        if not m or any(D(m.group(1)) != len(c) for c in cols):
            out.append(('ERROR', 'data-count', 'stem', 'the stem names a different number of values from the table.',
                        '%s vs %s' % (m.group(1) if m else None, [len(c) for c in cols])))
    if t == 'th_pooled_ci_data':
        if not re.search(r'population variances are equal', st):
            out.append(('ERROR', 'condition', 'stem', 'the pooled interval needs the stem to assume equal population variances.'))
        if not re.search(r'independent', st):
            out.append(('ERROR', 'condition', 'stem', 'the stem does not say the two samples are independent.'))
        for k, lab in (('pop1', 'Population 1'), ('pop2', 'Population 2')):
            if not re.search(r'%s\s*\(%s\)' % (re.escape(str(spec.get(k, ''))), lab), st):
                out.append(('ERROR', 'input-not-shown', 'stem', 'the stem does not name "%s" as %s.' % (spec.get(k), lab)))
    if t in ('th_paired_ci', 'th_paired_t'):
        said = [D(c) for c in re.findall(r'\b(\d+) (?:large U\.S\. )?cities\b', st)]
        if said and len(cols[0]) not in said:
            out.append(('ERROR', 'data-count', 'stem', 'the stem names a different number of cities from the table.'))
        x, y = cols
        n, db, sd, _ = _msd([b - a for a, b in zip(x, y)])
        # a d-bar or s_d the stem or a part quotes must be the one the table gives
        for where, txt in [('stem', st)] + [('Part %d' % (i + 1), p) for i, p in enumerate(_part_texts(q, row))]:
            for mm in re.finditer(r'd ¯\s*=\s*([-−]?\d+(?:\.\d+)?)', txt):
                if D(mm.group(1).replace('−', '-')) != r(db, len(mm.group(1).split('.')[-1]) if '.' in mm.group(1) else 0):
                    out.append(('ERROR', 'shown-value-wrong', where, 'the d-bar quoted is not the mean of y - x from the table.', '%s vs %s' % (mm.group(1), db)))
            for mm in re.finditer(r's d\s*[≈=]\s*(\d+(?:\.\d+)?)', txt):
                if D(mm.group(1)) != r(sd, len(mm.group(1).split('.')[-1])):
                    out.append(('ERROR', 'shown-value-wrong', where, 'the s_d quoted is not the sample standard deviation of y - x.', '%s vs %s' % (mm.group(1), sd)))
    if t == 'th_paired_t':
        if 'alpha' in spec and not re.search(r'α\s*=\s*%s' % re.escape(str(val(q, row, spec, 'alpha'))), st):
            out.append(('ERROR', 'input-not-shown', 'stem', 'the level of significance in the spec is not in the stem.'))
        if spec.get('tail') == 'right' and not (re.search(r'\bhigher\b', st) and re.search(r'd i\s*=\s*y i\s*−\s*x i', st)):
            out.append(('ERROR', 'tail', 'stem', 'the spec says right-tailed, but the stem does not test "higher" with d = y - x.'))
    if 'cl' in spec:
        cl = Decimal(round(level(val(q, row, spec, 'cl')) * 100))
        shown = {D(m) for p in _part_texts(q, row) for m in re.findall(r'(\d+)\s*% confidence interval', p)}
        if cl not in shown:
            out.append(('ERROR', 'input-not-shown', 'parts', 'no part asks for (or quotes) a %s%% confidence interval.' % cl, str(sorted(shown))))
    return out


def _shown_iv_check(pt, ivs, what):
    """An interval a part quotes must be one the right routes give (rounded as the part shows it)."""
    out = []
    for lo, hi in _intervals_in(pt):
        if (lo, hi) not in ivs:
            out.append(('ERROR', 'shown-value-wrong', 'the part quotes an interval no right route gives (%s).' % what, '(%s, %s) vs %s' % (lo, hi, ivs)))
    return out


def _mc_th1_t_ci(q, row, unit, spec, part, pt, st):
    d = th1_data(q, row, spec)
    n, xb, s, _ = _msd(d)
    if re.search(r'requirements for constructing a confidence interval', pt):
        rnd, nrm = bool(re.search(r'simple random sample', st)), bool(re.search(r'approximately normal', st))
        sig_known = bool(re.search(r'σ\s*=\s*[\d.]', st))
        rules = [(r'^No: n\s*=\s*(\d+) is less than 30, so the t-distribution cannot be used even for a normal population', F,
                  'with an approximately normal population the t-distribution needs no n >= 30 (book 8.3)'),
                 (r'^Yes: the sample is treated as random, σ is unknown, and the population is approximately normal', rnd and nrm and not sig_known,
                  'the stem: a simple random sample, sigma not given, approximately normal'),
                 (r'^No: σ must be known', F, 'the sigma-unknown interval uses s and t (book 8.3)'),
                 (r'^Yes: n\s*=\s*(\d+) is large enough for the t-distribution whatever', lambda m: int(m.group(1)) >= 30,
                  'n >= 30 is needed when the population is not normal; n = %s' % n)]
        return rules, 'n %s, random %s, normal %s' % (n, rnd, nrm)
    if re.search(r'show about using one city', pt):
        cl = level(val(q, row, spec, 'cl'))
        e = t_tech(int(n - 1), (1 - cl) / 2) * s / sqrt(n)
        e2 = r(e, 2)
        ivs = set(_right_ci(q, row, spec))
        extra = _shown_iv_check(pt, ivs, 'x-bar -/+ E')
        mm = re.search(r'margin of error of about ([\d.]+)', pt)
        if mm and D(mm.group(1)) != e2:
            extra.append(('ERROR', 'shown-value-wrong', 'the margin of error quoted is not E from the table.', '%s vs %s' % (mm.group(1), e2)))
        matters = re.search(r'rise of about 1\s*℉ would matter', st)
        rules = [(r"^The estimate of New York's 2010s mean is uncertain by about ([\d.]+) ℉, nearly", lambda m: D(m.group(1)) == e2 and bool(matters) and Decimal('0.5') <= e < 1,
                  'E = %s, just under the 1 degree the stem says matters' % e2),
                 (r"^About \d+ % of New York's yearly temperatures", F, 'a confidence interval estimates the mean, not where single years fall'),
                 (r'^The interval shows that the population mean is exactly', F, 'the point estimate is not the population mean'),
                 (r'^The margin of error shows that New York warmed', F, 'E measures the uncertainty of one estimate, not a change')]
        return rules, 'E %s, intervals %s' % (e2, sorted(ivs)), extra
    return None


def _mc_th1_pooled(q, row, unit, spec, part, pt, st):
    if re.search(r'conclude about New York', pt):
        ivs = _right_ci(q, row, spec)
        has0 = all(lo < 0 < hi for lo, hi in ivs)
        rules = [(r'^The point estimate is positive, so New York', F, 'a positive point estimate alone ignores the margin of error'),
                 (r"^The interval contains 0, so New York's mean annual temperature did not change", F,
                  'an interval containing 0 never shows that the means are equal (book 9.2)'),
                 (r'^Most of the interval is above 0', F, 'what matters is whether 0 is in the interval'),
                 (r"^It contains 0, so there is not sufficient evidence that New York's mean changed", has0,
                  'an interval for mu1 - mu2 that contains 0: not sufficient evidence of a difference')]
        return rules, 'intervals %s' % ivs, _shown_iv_check(pt, set(ivs), 'pooled interval')
    return None


def _mc_th1_paired_ci(q, row, unit, spec, part, pt, st):
    x, y = th1_data(q, row, spec)
    d = [b - a for a, b in zip(x, y)]
    n, db, sd, _ = _msd(d)
    if re.search(r'Why does the analyst pair', pt):
        # the data decide it: one table row per city holding both decades (the stem's prose may change)
        tabs = stem_tables(q, row)
        paired = len(x) == len(y) >= 2 and bool(tabs) and all(len(rw) == 2 for rw in tabs[0][1])
        rules = [(r'^Pairing gives the analyst twice as many', F, 'pairing gives one difference per city'),
                 (r'^Each city is compared with itself', paired, 'each row of the table is one city in both decades: paired data (book 9.3)'),
                 (r'^Two samples of the same size', F, 'equal sizes do not make samples paired'),
                 (r'^Pairing is needed because the 2010s come after', F, 'the order in time does not make samples dependent')]
        return rules, 'paired by city: %s' % paired
    ivs = _right_ci(q, row, spec)
    if re.search(r'correctly interprets', pt):
        cl = Decimal(round(level(val(q, row, spec, 'cl')) * 100))
        rules = [(r'^Each of the \d+ cities warmed by between ([\d.]+) ℉ and ([\d.]+) ℉',
                  lambda m: all(D(m.group(1)) <= v <= D(m.group(2)) for v in d), 'the city changes run from %s to %s' % (min(d), max(d))),
                 (r'^About \d+ % of U.S. cities warmed', F, 'the confidence level describes the method, not a share of cities'),
                 (r'^With (\d+) % confidence, the mean change for U.S. cities is positive, between ([\d.]+) ℉ and ([\d.]+) ℉',
                  lambda m: D(m.group(1)) == cl and (D(m.group(2)), D(m.group(3))) in ivs and D(m.group(2)) > 0,
                  'the interval for mu_d at the stated level, entirely above 0'),
                 (r'^With \d+ % confidence, the 2010s average', F, 'the interval is for a change, not a temperature')]
        return rules, 'intervals %s' % ivs, _shown_iv_check(pt, set(ivs), 'paired interval')
    if re.search(r'lie entirely above 0', pt):
        shown = _intervals_in(pt)
        ny = shown[0] if shown else None
        if not ny:
            return [('ERROR', 'cannot-read-part', 'the calculator could not read New York\'s interval in this part.', pt[:200])]
        extra = _shown_iv_check(pt, set(ivs) | {ny}, 'paired interval')
        ny_mid, ny_half = (ny[0] + ny[1]) / 2, (ny[1] - ny[0]) / 2
        e12 = (ivs[0][1] - ivs[0][0]) / 2
        levels = set(re.findall(r'(\d+)\s*% confidence', pt))
        smaller = 2 * e12 < ny_half
        rules = [(r'^The \d+ cities warmed by much more, on average, than New York', db > 2 * ny_mid,
                  'd-bar %s vs New York\'s point estimate %s' % (r(db, 2), ny_mid)),
                 (r'^The mean of the \d+ paired changes has a much smaller standard error', smaller,
                  'margins %s vs %s at the same level: the standard error of d-bar is much smaller' % (e12, ny_half)),
                 (r"^The \d+ changes vary less than New York's single years", smaller, 'the same reason, in other words'),
                 (r'^A higher confidence level was used', len(levels) > 1, 'both intervals are at %s' % sorted(levels)),
                 (r'^The \d+ cities are a census', F, 'the 12 cities are a sample')]
        return rules, 'New York %s, cities %s' % (ny, ivs), extra
    return None


def _mc_th1_paired_t(q, row, unit, spec, part, pt, st):
    x, y = th1_data(q, row, spec)
    n, db, sd, _ = _msd([b - a for a, b in zip(x, y)])
    tv = db / (sd / sqrt(n))
    alpha = float(val(q, row, spec, 'alpha'))
    tail = spec.get('tail', 'right')
    crit = t_tab(int(n - 1), alpha) if tail != 'two' else t_tab(int(n - 1), alpha / 2)
    rej = (tv >= crit) if tail == 'right' else (tv <= -crit) if tail == 'left' else (abs(tv) >= crit)
    what = 't %s, critical %s, reject %s' % (r(tv, 3), crit, rej)
    if re.search(r'null and alternative hypotheses', pt):
        want = {'right': '>', 'left': '<', 'two': '≠'}[tail]
        rules = [(r'^H\s*0\s*:\s*μ\s*d\s*([=<>≠])\s*0 and H\s*a\s*:\s*μ\s*d\s*([=<>≠])\s*0$',
                  lambda m: m.group(1) == '=' and m.group(2) == want,
                  'H0 is equality; the stem tests "higher" with d = y - x, so Ha: mu_d %s 0 (book 10.1, 11.3)' % want)]
        return rules, 'tail %s' % tail
    if re.search(r'which conclusion is correct', pt):
        rules = [(r'^Fail to reject H\s*0; there is not sufficient evidence', not rej, 'reject H0 when t >= %s (right-tailed)' % crit),
                 (r'^Reject H\s*0; there is sufficient evidence that the mean annual temperatures of U.S. cities were higher', rej,
                  'reject H0 when t >= %s (right-tailed)' % crit),
                 (r'^Reject H\s*0; the data prove', F, 'a test gives evidence about the mean, not proof about every city'),
                 (r'^Fail to reject H\s*0; the paired differences are too small to matter', F, 'the decision compares t with the critical value')]
        return rules, what
    if re.search(r'advise the planning board', pt):
        ivs = _paired_ci_for(q, row, spec)
        extra = _shown_iv_check(pt, set(ivs), 'the 9.3 paired interval')
        matters = bool(re.search(r'rise of about 1\s*℉ would matter', st))
        rules = [(r'^Plan for a hotter climate, because there is sufficient evidence that cities warmed, by about 1 ℉',
                  rej and all(lo > 0 for lo, hi in ivs) and matters and r(db, 0) == 1,
                  'H0 rejected, the interval is above 0, d-bar about 1 degree, the stem says 1 degree matters'),
                 (r'^Wait before planning', F, 'the 12 cities combined give strong evidence'),
                 (r'^Plan for a hotter climate, because the test proves', F, 'the test is about the mean change between two decades'),
                 (r'^Take no action', F, 'the stem says a rise of about 1 degree matters to the plans')]
        return rules, what, extra
    if re.search(r'whole picture', pt):
        yrs = re.search(r'from (\d{4}) to (\d{4})', st)
        last = yrs.group(2) if yrs else None
        air = bool(re.search(r'airport weather station of \d+ large U.S. cities', st))
        rules = [(r'^It does not: it describes large-city airports through (\d{4}); a next question', lambda m: m.group(1) == last and air,
                  'the data are large-city airport stations through %s' % last),
                 (r'^It does: with a p-value below', F, 'a small p-value cannot fix which cities and years were recorded'),
                 (r'^It does: NOAA checks', F, 'a trusted source does not change which cities and years are covered'),
                 (r'^It does not: no sample of', F, 'a sample can support a decision about a population')]
        return rules, 'records through %s, airports %s' % (last, air)
    return None


# --- TH1 concept questions (1.1, 1.2, 1.4, 2.3): same topic names as TH9, rules chosen by "mc": "th1" ----

def th1_facts(st):
    """Scenario facts of the TH1 stem: the population the question names, the number of cities studied,
    the years of the records, the temperature scale."""
    pop = re.search(r'Have (U\.S\. cities) really gotten warmer', st)
    n = re.search(r'weather station of (\d+) large U\.S\. cities', st)
    yrs = re.search(r'each year from (\d{4}) to (\d{4})', st)
    scale = re.search(r'in degrees (Fahrenheit|Celsius|Kelvin)', st)
    return {'pop': pop.group(1) if pop else None, 'N': int(n.group(1)) if n else None,
            'y0': int(yrs.group(1)) if yrs else None, 'y1': int(yrs.group(2)) if yrs else None,
            'scale': scale.group(1) if scale else None}


def _mc_th1_questions(q, row, unit, spec, part, pt, st):
    f = th1_facts(st)
    pop, N, y0, y1 = f['pop'], f['N'], f['y0'], f['y1']
    what = 'population %s, %s cities studied, records %s-%s' % (pop, N, y0, y1)
    if re.search(r'Which question must the analyst answer', pt):
        def change_q(m):
            a, b = int(m.group(2)), int(m.group(1))       # earlier decade, later decade
            return pop == 'U.S. cities' and y0 is not None and y0 <= a < b and b + 9 <= y1
        rules = [(r"^Were U\.S\. cities' mean annual temperatures higher in the (\d{4})s than in the (\d{4})s\?$", change_q,
                  'the board asks whether %s got warmer: a change over time in the population, inside the records %s-%s' % (pop, y0, y1)),
                 (r"^What was New York's mean annual temperature in \d{4}\?$", F, 'one city in one year shows neither the population nor a change'),
                 (r'^Which of the \d+ cities had the highest', F, 'comparing cities in one year says nothing about a change over time'),
                 (r'^Will U\.S\. cities be hotter in (\d{4})', lambda m: y1 is not None and int(m.group(1)) <= y1,
                  'the records end in %s, so they cannot answer a question about a later year' % y1)]
        return rules, what
    if re.search(r'Identify the population', pt):
        rules = [(r'^All (.+)$', lambda m: m.group(1) == pop, 'the population is the whole group the question is about: all %s (book 1.1)' % pop),
                 (r'^The (\d+) cities the analyst studied$', F, 'the cities studied are the sample'),
                 (r'^The mean annual temperatures', F, 'the temperatures are data, not the group studied'),
                 (r'^The years from', F, 'the years are when the data were recorded')]
        return rules, what
    if re.search(r'Identify the sample', pt):
        rules = [(r'^The (\d+) cities the analyst studied$', lambda m: int(m.group(1)) == N,
                  'the sample is the part of the population data are collected from: the %s cities (book 1.1)' % N),
                 (r'^All U\.S\. cities', F, 'the analyst collects records for only %s cities' % N),
                 (r'^The mean annual temperatures recorded', F, 'the temperatures are data, not the group studied'),
                 (r'^NOAA', F, 'NOAA is the source of the records')]
        return rules, what
    if re.search(r'Which describes these two values correctly', pt):
        rules = [(r'^The mean change for the (\d+) cities is a (statistic|parameter); the mean change for all U\.S\. cities is a (statistic|parameter)$',
                  lambda m: int(m.group(1)) == N and (m.group(2), m.group(3)) == ('statistic', 'parameter'),
                  'a value from the %s sample cities is a statistic; one for all %s is a parameter (book 1.1)' % (N, pop)),
                 (r'^Both are statistics', F, 'the group a value describes decides it, not the calculation'),
                 (r'^Both are parameters', F, 'a value computed from the sample is a statistic, wherever the records come from')]
        return rules, what
    return None


# a measured temperature: quantitative and continuous; the level from the scale (book 1.2: 0 degrees F or C
# is not an absence of heat, so differences are meaningful but ratios are not: interval; Kelvin is ratio)
SCALE_LEVEL = {'Fahrenheit': 'interval', 'Celsius': 'interval', 'Kelvin': 'ratio'}


def _mc_th1_variables(q, row, unit, spec, part, pt, st):
    f = th1_facts(st)
    lvl = SCALE_LEVEL.get(f['scale'])
    measured = bool(re.search(r'mean annual temperature', st))
    what = 'scale %s, level %s' % (f['scale'], lvl)
    if re.search(r'^Classify the variable mean annual temperature', pt):
        rules = [(r'^(Qualitative|Quantitative) and (discrete|continuous|nominal|ordinal|interval|ratio)$',
                  lambda m: measured and (m.group(1).lower(), m.group(2).lower()) == ('quantitative', 'continuous'),
                  'a temperature is a measurement that can take any value in a range: quantitative and continuous (book 1.2)')]
        return rules, what
    if re.search(r'level of measurement', pt) and re.search(r'Identify', pt):
        rules = [(r'^(Nominal|Ordinal|Interval|Ratio)$', lambda m: m.group(1).lower() == lvl,
                  'temperature in degrees %s: 0 is not an absence of heat, so the level is %s (book 1.2)' % (f['scale'], lvl))]
        return rules, what
    if re.search(r'which reason supports subtracting', pt):
        rules = [(r'^Temperature in °F is at the ratio level', lambda m: lvl == 'ratio', 'degrees %s are at the %s level' % (f['scale'], lvl)),
                 (r'^Differences in °F are meaningful, but ratios are not, because 0 ℉ is not an absence of heat', lvl == 'interval',
                  'the interval level: differences are meaningful, ratios are not'),
                 (r'^Dividing would be a problem only for', F, 'a ratio of interval data is meaningless at any temperature'),
                 (r'^Subtracting and dividing lead to the same conclusion', F, 'a ratio of degrees %s has no meaning' % f['scale'])]
        return rules, what
    return None


def _wrangle_kind(pt):
    """Book 1.4: cleaning finds missing, wrong or repeated values; transforming computes new values from the
    data; organizing arranges the data (sorting, tables)."""
    if re.search(r'\bno (high|low|value)\b.*\brecorded\b|\bmissing\b|\berrors?\b|\bduplicat', pt):
        return 'cleaning'
    if re.search(r'\baverages?\b|\bconverts?\b|\bcomputes?\b|\bcalculates?\b', pt):
        return 'transforming'
    if re.search(r'\bsorts?\b|\barranges?\b|\binto a table\b', pt):
        return 'organizing'
    return None


def _mc_th1_wrangling(q, row, unit, spec, part, pt, st):
    if re.search(r'Which part of data wrangling', pt):
        k = _wrangle_kind(pt)
        if k is None:
            return [('ERROR', 'cannot-read-part', 'the calculator cannot tell which wrangling step this part describes.', pt[:200])]
        rules = [(r'^(Organizing|Transforming|Cleaning) the data$', lambda m: m.group(1).lower() == k,
                  'the part describes %s the data (book 1.4)' % k)]
        return rules, k
    m = re.search(r"mean was ([\d.]+) ℉ over all (\d+) days, and ([\d.]+) ℉ without the January days", pt)
    if m and re.search(r'missing January', pt):
        full, part_mean = D(m.group(1)), D(m.group(3))
        diff = part_mean - full
        rules = [(r'^Nothing', diff == 0, 'without January the mean moves from %s to %s' % (full, part_mean)),
                 (r'^Make that year look warmer, by more than ([\d.]+) ℉', lambda mm: diff > D(mm.group(1)),
                  'leaving out the cold January days raises the mean by %s' % diff),
                 (r'^Make that year look cooler', diff < 0, 'without January the mean is %s, not lower than %s' % (part_mean, full))]
        return rules, 'mean %s, without January %s' % (full, part_mean)
    return None


def th1_line_values(st):
    """2.3: the yearly values the figure's description lists ('one per year from 1990 to 2019 ... In order, they
    are at 57.6, ..., 57.1 and 56.4 degrees'): {year: value}, or None when the description does not list them."""
    yrs = re.search(r'one per year from (\d{4}) to (\d{4})', st)
    m = re.search(r'In order, they are at (.+?) degrees', st)
    if not yrs or not m:
        return None
    vals = [D(x) for x in re.split(r',\s*(?:and\s+)?|\s+and\s+', m.group(1).strip()) if x.strip()]
    y0, y1 = int(yrs.group(1)), int(yrs.group(2))
    if len(vals) != y1 - y0 + 1:
        return None
    return {y0 + i: v for i, v in enumerate(vals)}


def _mc_th1_display(q, row, unit, spec, part, pt, st):
    V = th1_line_values(st)
    if not V:
        return [('ERROR', 'cannot-read-table', 'the calculator could not read the 30 yearly values from the figure description.', st[-300:])]
    ys = sorted(V)
    jumps = [V[b] - V[a] for a, b in zip(ys, ys[1:])]
    big = max(abs(j) for j in jumps)
    rng = max(V.values()) - min(V.values())
    steady = all(j >= 0 for j in jumps)
    alternate = all(a * b < 0 for a, b in zip(jumps, jumps[1:]))
    dec = lambda d0: [V[y] for y in ys if d0 <= y <= d0 + 9]
    d90, d10 = dec(1990), dec(2010)
    gap = sum(d10) / len(d10) - sum(d90) / len(d90) if len(d90) == 10 and len(d10) == 10 else None
    what = 'largest yearly change %s, range %s, decade gap %s' % (big, rng, gap if gap is None else r(gap, 2))
    if re.search(r'Why is a line graph an appropriate display', pt):
        rules = [(r'^The data are values of a quantitative variable recorded over time', len(V) >= 2,
                  'one measured value per year: a time series, shown by a line graph (book 2.3)'),
                 (r'^The data are counts of a qualitative variable', F, 'the values are temperatures, not counts of categories'),
                 (r'^The data show how one whole is divided into parts', F, 'yearly temperatures are not parts of a whole'),
                 (r'^The data show the shape of a distribution, so the order of the years does not matter', F,
                  'a line graph keeps the order in time')]
        return rules, what
    if re.search(r'describes what the line graph shows', pt):
        rules = [(r'^A steady rise in temperature', steady, 'the yearly changes include falls of up to %s' % -min(jumps)),
                 (r'^Large changes between neighboring years, but no steady climb', big >= 1 and not steady,
                  'neighboring years differ by up to %s degrees, and the values do not keep rising' % big),
                 (r'^About the same temperature every year', rng < 1, 'the values range over %s degrees' % rng),
                 (r'^Rises and falls that repeat on a regular schedule', alternate, 'the rises and falls do not alternate regularly')]
        return rules, what
    if re.search(r"records alone be unable to show whether the city warmed", pt):
        extra = []
        mm = re.search(r'the 2010s points lie less than ([\d.]+) ℉ above the 1990s points', pt)
        if mm and not (gap is not None and 0 < gap < D(mm.group(1))):
            extra.append(('ERROR', 'shown-value-wrong', 'the part says the 2010s lie less than %s above the 1990s, but the gap of the decade means is %s.'
                          % (mm.group(1), gap if gap is None else r(gap, 2))))
        rules = [(r'^The decade difference is small next to the rises and falls between single years', gap is not None and abs(gap) < big,
                  'a decade gap of %s against yearly changes of up to %s' % (gap if gap is None else r(gap, 2), big)),
                 (r'^The graph has no steady climb, which shows that', F, 'no steady climb does not show there was no warming'),
                 (r'^Ten years per decade are too few values to compute a mean', F, 'a mean can be computed from any number of values'),
                 (r'^The vertical axis starts at \d+ ℉, so the graph exaggerates every change', F,
                  'the axis break is marked, and it does not explain why one city cannot show the change')]
        return rules, what, extra
    return None


MC_TH1 = {'th_questions': _mc_th1_questions, 'th_variables': _mc_th1_variables, 'th_wrangling': _mc_th1_wrangling,
          'th_display': _mc_th1_display}


MC = {'th_prop_ci': _mc_prop_ci, 'th_two_prop_ci': _mc_two_prop_ci, 'th_two_prop_z': _mc_two_prop_z,
      'th_wrangling': lambda *a: None,          # TH1 only (MC_TH1); no TH9 rules
      'th_t_ci_data': _mc_th1_t_ci, 'th_pooled_ci_data': _mc_th1_pooled, 'th_paired_ci': _mc_th1_paired_ci,
      'th_paired_t': _mc_th1_paired_t,
      'th_questions': _mc_questions, 'th_variables': _mc_variables, 'th_design': _mc_design,
      'th_sources': _mc_sources, 'th_display': _mc_display, 'th_hyp_errors': _mc_hyp_errors}
THREADS = ('th9', 'th1')


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t not in MC:
        return None
    if spec.get('mc') not in THREADS:
        return [('ERROR', 'no-rules', 'the spec names no thread whose choices this topic knows ("mc": %s).' % spec.get('mc'))]
    part = _part(unit, q)
    pt = _ptext(q, row, unit)
    st = _stem(q, row)
    fn = MC_TH1.get(t, MC[t]) if spec.get('mc') == 'th1' else MC[t]
    res = fn(q, row, unit, spec, part, pt, st)
    if res is None:
        return [('ERROR', 'cannot-read-part', 'the calculator has no rules for this part of the question.', pt[:160])]
    if isinstance(res, list):
        return res
    rules, what = res[0], res[1]
    extra = res[2] if len(res) > 2 else []      # findings about values the part quotes (TH1)
    return extra + _judge_why(_choices(q, row, unit), rules, what)


# --- self-tests ------------------------------------------------------------------------------------

def _selftest():
    """The TH9 stored keys and mistakes (own_check.py of the TH9 grading reviewer, 2026-12-03) are what
    these routes give; and the judges read synthetic choices the right way."""
    def rq(routes, name, dp):
        v = dict(routes)[name]['value']
        return tuple(r(x, dp) for x in v) if isinstance(v, tuple) else r(v, dp)
    R = prop_ci_routes(Decimal(184), Decimal(436), 0.95)
    assert rq(R, 'phat', 6) == Decimal('0.422018')
    assert {rq(R, 'me_table', 6), rq(R, 'me_tech', 6)} == {Decimal('0.046359'), Decimal('0.046358')}
    assert rq(R, 'me_lvl_tbl', 6) == Decimal('0.038909') and rq(R, 'me_lvl_tech', 6) == Decimal('0.038905')
    assert rq(R, 'me_nosqrt_table', 6) == Decimal('0.001097') and rq(R, 'me_nosqrt_tech', 6) == Decimal('0.001096')
    assert rq(R, 'me_se', 6) == Decimal('0.023653')
    assert rq(R, 'ci_table', 3) == rq(R, 'ci_tech', 3) == rq(R, 'ci6_table', 3) == (Decimal('0.376'), Decimal('0.468'))
    assert rq(R, 'ci_lvl_tbl', 3) == (Decimal('0.383'), Decimal('0.461'))
    assert rq(R, 'ci_nosqrt_table', 3) == (Decimal('0.421'), Decimal('0.423'))
    assert rq(R, 'ci_se', 3) == (Decimal('0.398'), Decimal('0.446'))
    R = two_prop_ci_routes(Decimal(274), Decimal(2588), Decimal(283), Decimal(2591), 0.95)
    assert rq(R, 'phat', 6) == (Decimal('0.105873'), Decimal('0.109224'))
    assert rq(R, 'phat_total', 6) == (Decimal('0.052906'), Decimal('0.054644'))
    assert rq(R, 'ci_table', 3) == rq(R, 'ci_tech', 3) == (Decimal('-0.020'), Decimal('0.014'))
    assert rq(R, 'ci_rev_table', 3) == (Decimal('-0.014'), Decimal('0.020'))
    assert rq(R, 'ci_lvl_tbl', 3) == rq(R, 'ci_lvl_tech', 3) == (Decimal('-0.018'), Decimal('0.011'))
    assert rq(R, 'ci_se', 3) == (Decimal('-0.012'), Decimal('0.005'))
    R = two_prop_z_routes(Decimal(147), Decimal(2588), Decimal(196), Decimal(2591))
    assert rq(R, 'z', 2) == rq(R, 'z6', 2) == Decimal('-2.73') and rq(R, 'z_rev', 2) == Decimal('2.73')
    assert rq(R, 'z6_nosqrt', 2) == Decimal('-394.54') and rq(R, 'z_nosqrt', 2) == Decimal('-394.56')
    assert r(pooled_z(Decimal(112), Decimal(2588), Decimal(80), Decimal(2591)), 2) == Decimal('2.36')
    # TH1 (own_check.py of the TH1 grading reviewer, 2026-12-13, and the approved keys of items 4, 36, 56)
    P = lambda s: [Decimal(x) for x in s.split()]
    ny10 = P('57.9 56.8 58.5 56.0 54.6 56.8 58.7 57.8 57.1 56.4')
    ny90 = P('57.6 58.0 54.5 55.5 55.7 56.1 54.7 55.4 57.9 57.0')
    R = t_data_routes(ny10, 0.95)
    assert rq(R, 'mean', 2) == Decimal('57.06') and rq(R, 'mean_n1', 2) == Decimal('63.40')
    assert rq(R, 'sd', 6) == Decimal('1.236662') and rq(R, 'sd_n', 6) == Decimal('1.173201')
    assert rq(R, 'me_table', 4) == Decimal('0.8846') and rq(R, 'me_tech', 4) == Decimal('0.8847')
    assert rq(R, 'me_table', 2) == rq(R, 'me_tech', 2) == Decimal('0.88')
    assert rq(R, 'me_z_table', 4) == rq(R, 'me_z_tech', 4) == Decimal('0.7665') and rq(R, 'me_z_tech', 2) == Decimal('0.77')
    assert rq(R, 'me_nsqrt_table', 4) == Decimal('0.2797') and rq(R, 'me_nsqrt_tech', 2) == Decimal('0.28')
    assert rq(R, 'ci_table', 2) == rq(R, 'ci_tech', 2) == rq(R, 'ci_tech6', 2) == (Decimal('56.18'), Decimal('57.94'))
    assert dict(R)['ci_ti']['value'] == (Decimal('56.175'), Decimal('57.945'))
    assert rq(R, 'ci_ti', 2) == (Decimal('56.18'), Decimal('57.95'))        # the TI-84 answer item 4 accepts
    assert rq(R, 'ci_z_table', 2) == (Decimal('56.29'), Decimal('57.83'))
    R = pooled_routes(ny10, ny90, 0.95)
    assert rq(R, 'diff', 2) == Decimal('0.82') and rq(R, 'diff_rev', 2) == Decimal('-0.82')
    assert rq(R, 'ci_table', 2) == rq(R, 'ci_tech', 2) == rq(R, 'ci_ti', 2) == rq(R, 'ci_welch', 2) == (Decimal('-0.37'), Decimal('2.01'))
    assert dict(R)['ci_ti']['value'] == (Decimal('-0.37274'), Decimal('2.0127'))
    assert rq(R, 'ci_df_table_cons', 2) == (Decimal('-0.46'), Decimal('2.10'))
    assert rq(R, 'ci_z_table', 2) == rq(R, 'ci_z_tech', 2) == (Decimal('-0.29'), Decimal('1.93'))
    x = P('56.2 63.6 50.0 69.6 74.5 52.9 77.4 63.2 66.4 45.7 52.1 54.8')
    y = P('57.1 64.2 51.0 70.8 76.3 53.8 78.0 64.4 67.8 47.5 52.9 55.2')
    R = paired_ci_routes(x, y, 0.95)
    assert rq(R, 'dbar', 2) == Decimal('1.05') and rq(R, 'sd', 6) == Decimal('0.450252') and rq(R, 'sd_n', 6) == Decimal('0.431084')
    assert rq(R, 'ci_table', 2) == rq(R, 'ci_tech', 2) == rq(R, 'ci_ti', 2) == (Decimal('0.76'), Decimal('1.34'))
    assert dict(R)['ci_ti']['value'] == (Decimal('0.76392'), Decimal('1.3361'))
    assert rq(R, 'ci_z_table', 2) == (Decimal('0.80'), Decimal('1.30'))
    assert rq(R, 'ci_nsqrt_table', 2) == rq(R, 'ci_nsqrt_tech', 2) == (Decimal('0.97'), Decimal('1.13'))
    R = paired_t_routes(x, y)
    assert rq(R, 't', 3) == rq(R, 't6', 3) == rq(R, 't_se6', 3) == Decimal('8.078') and rq(R, 't_se4', 3) == Decimal('8.077')
    assert rq(R, 't_nosqrt', 3) == Decimal('2.332') and rq(R, 't_n', 3) == Decimal('27.984')
    assert sig(Decimal('-0.3727449')) == Decimal('-0.37274') and sig(Decimal('57.9446548')) == Decimal('57.945')
    # TH1 concept facts
    st1 = ('Have U.S. cities really gotten warmer, or ... the main airport weather station of 12 large U.S. cities. '
           'For each city and each year from 1990 to 2019, the analyst finds the mean annual temperature in degrees Fahrenheit (°F)')
    assert th1_facts(st1) == {'pop': 'U.S. cities', 'N': 12, 'y0': 1990, 'y1': 2019, 'scale': 'Fahrenheit'}
    assert _wrangle_kind('the analyst checks every station and every year for days with no high or no low recorded') == 'cleaning'
    assert _wrangle_kind('Next, the analyst averages each day\'s high and low') == 'transforming'
    V = th1_line_values('The 30 points, one per year from 1990 to 2019, are joined by line segments. In order, they are at '
                        '57.6, 58.0, 54.5, 55.5, 55.7, 56.1, 54.7, 55.4, 57.9, 57.0, 54.8, 57.1, 57.0, 54.2, 55.1, 56.3, 58.6, 57.0, '
                        '56.4, 54.9, 57.9, 56.8, 58.5, 56.0, 54.6, 56.8, 58.7, 57.8, 57.1 and 56.4 degrees.')
    assert [V[y] for y in range(1990, 2000)] == ny90 and [V[y] for y in range(2010, 2020)] == ny10 and V[2003] == Decimal('54.2')
    assert max(abs(V[y + 1] - V[y]) for y in range(1990, 2019)) == Decimal('3.5')
    # Type I/II cells
    assert _cell_of('a patient could choose a plan for no real benefit') == ('reject', 'equal')
    assert _cell_of('no plan is chosen for a benefit that is not real') == ('fail', 'equal')
    assert _cell_of('a patient could miss a real benefit') == ('fail', 'differ')
    assert _cell_of("the patient's choice rests on a real difference") == ('reject', 'differ')
    # the judge: a keyed false choice, an unkeyed true choice and an unread choice are each reported
    rules = [(r'^yes', True, 'r1'), (r'^no', F, 'r2')]
    assert _judge_why([('yes', True), ('no', False)], rules, 'w') == []
    codes = [f[1] for f in _judge_why([('yes', False), ('no', True), ('maybe', False)], rules, 'w')]
    assert codes == ['unkeyed-true', 'key-false', 'cannot-read-choice'], codes
    print('beg4_threads self-tests: OK')


if __name__ == '__main__':
    _selftest()
