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
Multiple-choice topics ({"mc"})
  th_questions    1.1  statistical question, population and sample, parameter or statistic, descriptive/inferential
  th_variables    1.2  qualitative/quantitative, discrete/continuous, level of measurement; data for a comparison
  th_design       1.3  experiment or observational study, confounding, placebo, conclusion from a placebo control
  th_sources      1.5  what a self-report survey shows, which source shows an effect, matching the conclusion to the data
  th_display      2.2  which display, reading a side-by-side bar graph, sample vs population
  th_hyp_errors   10.1 hypotheses, Type I and Type II errors and their consequences, which error is more serious

Run this file (python -m topics.beg4_threads from practice_student/) for its self-tests.
"""
import re
from decimal import Decimal

from scipy import stats

from .gate_common import D, numbers, render_safe
from .beg4_ch8 import val, level, z_tab, z_tech, fd, r, sqrt, stem, _choices, _clean, _q
from .beg4_poisson_normal import _part

TOPIC_NAMES = ('th_prop_ci', 'th_two_prop_ci', 'th_two_prop_z',
               'th_questions', 'th_variables', 'th_design', 'th_sources', 'th_display', 'th_hyp_errors')
FAMILY = {'phat': 'sample proportion', 'me': 'margin of error', 'ci': 'confidence interval', 'z': 'test statistic'}
F = False
NUMERIC = ('th_prop_ci', 'th_two_prop_ci', 'th_two_prop_z')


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


MC = {'th_prop_ci': _mc_prop_ci, 'th_two_prop_ci': _mc_two_prop_ci, 'th_two_prop_z': _mc_two_prop_z,
      'th_questions': _mc_questions, 'th_variables': _mc_variables, 'th_design': _mc_design,
      'th_sources': _mc_sources, 'th_display': _mc_display, 'th_hyp_errors': _mc_hyp_errors}
THREADS = ('th9',)


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    if t not in MC:
        return None
    if spec.get('mc') not in THREADS:
        return [('ERROR', 'no-rules', 'the spec names no thread whose choices this topic knows ("mc": %s).' % spec.get('mc'))]
    part = _part(unit, q)
    pt = _ptext(q, row, unit)
    st = _stem(q, row)
    res = MC[t](q, row, unit, spec, part, pt, st)
    if res is None:
        return [('ERROR', 'cannot-read-part', 'the calculator has no rules for this part of the question.', pt[:160])]
    if isinstance(res, list):
        return res
    rules, what = res
    return _judge_why(_choices(q, row, unit), rules, what)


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
