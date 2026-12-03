"""BEG 4e Chapter 7 calculators (7.1 sampling distribution of sample means, 7.2 probabilities
for sample means, 7.3 sample proportions), built for the 2026-11-18 Chapter 7 gate folder.

Book method (BEG3 7.1 to 7.3): CLT for n >= 30 (any population; a normal population at any n);
mu_xbar = mu, sigma_xbar = sigma / sqrt(n), z = (xbar - mu) / (sigma / sqrt(n));
p-hat = x / n, np >= 10 and n(1 - p) >= 10, mu_phat = p, sigma_phat = sqrt(p(1 - p) / n),
z = (p-hat - p) / sigma_phat. Table route: z rounded to 2 places, 4-place areas. Technology: the
exact z.

Every value is worked out from the version's own inputs (mu, sigma, n, x, p, x-bar), never from
the key columns. An input can be a cell column ("B") or a literal for a question with no
versions: a number (185, 49.6) or a string that starts with "=" ("=0.042").

Free-response topics (each gives right routes and real misconceptions as wrong routes)
  se_mean      {"mu", "sd", "n"}                          sigma / sqrt(n)
  which_dist   {"mu", "sd", "n", "quantity"}             mean and sd of the distribution chosen
  graph_se     {"n", "graph"}                            mu and SE read off the graph's axis marks
  se_scale     {"sd", "n1", "n2", "se1"}                 SE for a new sample size
  mean_between {"mu", "sd", "n", "lo", "hi", "quantity"} P(lo < X or X-bar < hi)
  mean_tail    {"mu", "sd", "n", "x", "event", "mc"}     P(X-bar < x) / P(X-bar > x)
  mean_n_change {"mu", "sd", "n1", "n2", "x"}            P(X-bar > x) at the new n
  prop         {"p" or "x"+"N", "n", "event", "cut", "count", "margin", "n2", "mc"}
               p-hat, np and n(1 - p), and P(p-hat < / > / <= / >= cut), P(|p-hat - p| < margin)
Multiple-choice topics judge every choice true or false in every version from the inputs and
the choice text (concept wording is judged from the text plus the cells):
  clt_change, clt_claim, clt_two_districts, se_interpret, mean_sd_compare, se_claim,
  clt_sizes, single_vs_mean_claim, single_vs_mean_compare, mean_prob_interpret,
  se_compare_claim, z_formula, prop_conditions_cq1, and the "mc" judges of the topics above.
"""
import math
import re
from decimal import Decimal, ROUND_HALF_UP

from .gate_common import D, dcell, cell, render_safe
from .beg4_poisson_normal import _judge, _part

TOPIC_NAMES = ('ch7_se_mean', 'ch7_which_dist', 'ch7_graph_se', 'ch7_se_scale', 'ch7_mean_between', 'ch7_mean_tail',
               'ch7_mean_n_change', 'ch7_prop', 'ch7_clt_change', 'ch7_clt_claim', 'ch7_clt_two_districts',
               'ch7_se_interpret', 'ch7_mean_sd_compare', 'ch7_se_claim', 'ch7_clt_sizes',
               'ch7_single_vs_mean_claim', 'ch7_single_vs_mean_compare', 'ch7_mean_prob_interpret',
               'ch7_se_compare_claim', 'ch7_z_formula', 'ch7_prop_conditions_cq1')
FAMILY = {'se': 'standard error of the mean', 'mean': 'mean of the distribution', 'sd': 'standard deviation of the distribution',
          'sigma': 'population standard deviation', 'se2': 'standard error for the new sample size',
          'p': 'probability', 'p1': 'probability for the first sample size', 'p2': 'probability for the second sample size',
          'p_out': 'probability of missing by more', 'phat': 'sample proportion', 'ppop': 'population proportion',
          'npq': 'np and n(1 - p)', 'z': 'standard score'}
Q4 = Decimal('0.0001')


# --- numbers --------------------------------------------------------------------------------

def r(v, dp):
    v = D(repr(float(v)) if not isinstance(v, Decimal) else v)
    return v.quantize(Decimal(1).scaleb(-dp), ROUND_HALF_UP)


def r2(v):
    return r(v, 2)


def r4(v):
    return r(v, 4)


def phi(z):
    return Decimal(repr(0.5 * (1 + math.erf(float(z) / math.sqrt(2)))))


def sqrt(v):
    return D(v).sqrt()


def table_left(z):
    """The book's table: z to 2 places, the 4-place area to its left."""
    return r4(phi(r2(z)))


def num(s):
    """First number in a piece of text (thousands commas and {,} allowed)."""
    m = re.search(r'-?\d[\d,{}]*(?:\.\d+)?', s)
    return D(m.group(0).rstrip(',')) if m else None


def same(shown, v):
    """A shown number agrees with a value when the value rounds to it at the places shown."""
    if shown is None:
        return False
    e = shown.as_tuple().exponent
    return r(v, max(0, -e)) == shown


def val(q, row, spec, key):
    v = spec[key]
    if isinstance(v, (int, float)):
        return D(repr(v))
    if isinstance(v, str) and v.startswith('='):
        return D(v[1:])
    return dcell(q, row, spec, key)


def txt(q, row, spec, key):
    v = spec[key]
    if isinstance(v, str) and v.startswith('='):
        return v[1:]
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', str(cell(q, row, spec, key) or ''))).strip()


def family_of_text(question, prefix):
    return None


def _q(name, fam, kind, value, label, tags=()):
    value = tuple(D(v) for v in value) if isinstance(value, tuple) else D(value)
    return name, {'family': fam, 'kind': kind, 'value': value, 'label': label, 'tags': set(tags),
                  'feedback_expected': False}


# --- normal-curve routes ---------------------------------------------------------------------

def tail_routes(fam, z_of, event, what, wrong_sds):
    """Right: technology (exact z) and the table. Wrong: each wrong standard deviation and the other tail.
    z_of(sd_name) -> z; event 'lt'/'le' (left) or 'gt'/'ge' (right)."""
    left = event in ('lt', 'le')
    out = []

    def p(z, tech):
        a = phi(z) if tech else table_left(z)
        return a if left else 1 - a
    z = z_of('right')
    out += [_q(fam + '_tech', fam, 'right', p(z, True), what + ' by technology (exact z)'),
            _q(fam + '_table', fam, 'right', p(z, False), what + ' from the table (z to 2 places)'),
            _q(fam + '_other_tail_tech', fam, 'wrong', 1 - p(z, True), 'the other tail (missing complement or extra one), technology'),
            _q(fam + '_other_tail_table', fam, 'wrong', 1 - p(z, False), 'the other tail (missing complement or extra one), table')]
    for nm, lab in wrong_sds:
        zw = z_of(nm)
        if zw is None:
            continue
        out += [_q('%s_%s_tech' % (fam, nm), fam, 'wrong', p(zw, True), lab + ', technology'),
                _q('%s_%s_table' % (fam, nm), fam, 'wrong', p(zw, False), lab + ', table')]
    return out


def diff_as_z(fam, d, event):
    """The difference between the two proportions used as the standard score (never divided by the standard
    deviation): technology reads the exact difference, the table the difference to 2 places."""
    left = event in ('lt', 'le')
    tech, table = phi(d), table_left(d)
    lab = 'the difference p-hat - p used as z (not standardized)'
    return [_q(fam + '_diff_tech', fam, 'wrong', tech if left else 1 - tech, lab + ', technology'),
            _q(fam + '_diff_table', fam, 'wrong', table if left else 1 - table, lab + ', table')]


MEAN_WRONG_SDS = [('sigma', 'sigma in place of sigma / sqrt(n)'), ('sigma_n', 'sigma / n in place of sigma / sqrt(n)')]


def mean_sds(sd, n):
    return {'right': sd / sqrt(n), 'sigma': sd, 'sigma_n': sd / n}


# --- free response ------------------------------------------------------------------------

def quantities(q, row, spec):
    t = spec['topic']
    v = lambda k: val(q, row, spec, k)
    if t in ('ch7_se_mean', 'ch7_se_interpret'):
        mu, sd, n = v('mu'), v('sd'), v('n')
        return dict([
            _q('se', 'se', 'right', sd / sqrt(n), 'sigma / sqrt(n)'),
            _q('se_sd_n', 'se', 'wrong', sd / n, 'sigma / n'),
            _q('se_sigma', 'se', 'wrong', sd, 'sigma itself'),
            _q('se_mu', 'se', 'wrong', mu / sqrt(n), 'mu / sqrt(n)'),
            _q('se_sd_rootn', 'se', 'wrong', sd * sqrt(n), 'sigma times sqrt(n)'),
        ])
    if t == 'ch7_which_dist':
        mu, sd, n = v('mu'), v('sd'), v('n')
        is_mean = _is_mean(txt(q, row, spec, 'quantity'))
        Q = [_q('mean', 'mean', 'right', mu, 'mu (the mean of either distribution)'),
             _q('mean_mu_rootn', 'mean', 'wrong', mu / sqrt(n), 'mu / sqrt(n)'),
             _q('mean_sigma', 'mean', 'wrong', sd, 'sigma in place of mu'),
             _q('mean_mu_n', 'mean', 'wrong', mu / n, 'mu / n'),
             _q('sd_mu_rootn', 'sd', 'wrong', mu / sqrt(n), 'mu / sqrt(n)'),
             _q('sd_sd_n', 'sd', 'wrong', sd / n, 'sigma / n')]
        if is_mean:
            Q += [_q('sd', 'sd', 'right', sd / sqrt(n), 'sigma / sqrt(n) for a sample mean'),
                  _q('sd_sigma', 'sd', 'wrong', sd, 'sigma for a sample mean')]
        else:
            Q += [_q('sd', 'sd', 'right', sd, 'sigma for one observation'),
                  _q('sd_se', 'sd', 'wrong', sd / sqrt(n), 'sigma / sqrt(n) for one observation')]
        return dict(Q)
    if t == 'ch7_graph_se':
        mu, se = _graph(q, row, spec)
        n = v('n')
        if mu is None:
            return {}
        return dict([
            _q('se', 'se', 'right', se, 'the spacing of the axis marks'),
            _q('se_3', 'se', 'wrong', 3 * se, 'three spacings (the distance to the last mark)'),
            _q('se_6', 'se', 'wrong', 6 * se, 'the whole axis width'),
            _q('se_mark', 'se', 'wrong', mu + se, 'the mark one standard error above the mean'),
            _q('se_sigma', 'se', 'wrong', se * sqrt(n), 'sigma in place of the standard error'),
            _q('sigma', 'sigma', 'right', se * sqrt(n), 'SE times sqrt(n)'),
            _q('sigma_div', 'sigma', 'wrong', se / sqrt(n), 'SE / sqrt(n)'),
            _q('sigma_n', 'sigma', 'wrong', se * n, 'SE times n'),
            _q('sigma_se', 'sigma', 'wrong', se, 'the standard error itself'),
        ])
    if t == 'ch7_se_scale':
        sd, n1, n2, se1 = v('sd'), v('n1'), v('n2'), v('se1')
        return dict([
            _q('se2', 'se2', 'right', sd / sqrt(n2), 'sigma / sqrt(new n)'),
            _q('se2_ratio_n', 'se2', 'wrong', se1 * n1 / n2, 'the SE scaled by n1 / n2 (no square root)'),
            _q('se2_same', 'se2', 'wrong', se1, 'the SE unchanged'),
            _q('se2_up', 'se2', 'wrong', se1 * sqrt(n2 / n1), 'the SE scaled up by sqrt(n2 / n1)'),
            _q('se2_sd_n', 'se2', 'wrong', sd / n2, 'sigma / new n'),
        ])
    if t == 'ch7_mean_between':
        mu, sd, n, lo, hi = (v(k) for k in ('mu', 'sd', 'n', 'lo', 'hi'))
        is_mean = _is_mean(txt(q, row, spec, 'quantity'))
        s_right = sd / sqrt(n) if is_mean else sd
        s_wrong = sd if is_mean else sd / sqrt(n)
        out = []
        for nm, s, kind, lab in (('p', s_right, 'right', ''), ('p_wsd', s_wrong, 'wrong',
                                 ('sigma in place of sigma / sqrt(n)' if is_mean else 'sigma / sqrt(n) for one value'))):
            z1, z2 = (lo - mu) / s, (hi - mu) / s
            tech, table = phi(z2) - phi(z1), table_left(z2) - table_left(z1)
            if kind == 'right':
                out += [_q('p_tech', 'p', 'right', tech, 'the area between by technology'),
                        _q('p_table', 'p', 'right', table, 'the 4-place table areas subtracted'),
                        _q('p_upper', 'p', 'wrong', table_left(z2), 'the area left of the upper z only'),
                        _q('p_sum', 'p', 'wrong', table_left(z2) + table_left(z1), 'the two table areas added'),
                        _q('p_comp', 'p', 'wrong', 1 - tech, '1 minus the area between'),
                        _q('p_comp_table', 'p', 'wrong', 1 - table, '1 minus the area between, table')]
            else:
                out += [_q('p_wsd_tech', 'p', 'wrong', tech, lab + ', technology'),
                        _q('p_wsd_table', 'p', 'wrong', table, lab + ', table')]
        return dict(out)
    if t == 'ch7_mean_tail':
        mu, sd, n, x = v('mu'), v('sd'), v('n'), v('x')
        sds = mean_sds(sd, n)
        return dict(tail_routes('p', lambda k: (x - mu) / sds[k], spec['event'], 'the tail area', MEAN_WRONG_SDS))
    if t == 'ch7_mean_n_change':
        mu, sd, n1, n2, x = v('mu'), v('sd'), v('n1'), v('n2'), v('x')
        sds = mean_sds(sd, n2)
        sds['n1'] = sd / sqrt(n1)
        return dict(tail_routes('p', lambda k: (x - mu) / sds[k], 'gt', 'P(x-bar > x) at the new n',
                                MEAN_WRONG_SDS + [('n1', 'the original sample size')]))
    if t == 'ch7_prop':
        return _prop_quantities(q, row, spec)
    return {}


def _prop_p(q, row, spec):
    if 'p' in spec:
        return val(q, row, spec, 'p')
    return val(q, row, spec, 'x') / val(q, row, spec, 'N')


def _cut(q, row, spec):
    """The cut-off proportion: given, or the count over n ("at least 70 of the 100")."""
    if 'cut' in spec:
        return val(q, row, spec, 'cut')
    return val(q, row, spec, 'count') / val(q, row, spec, 'n')


def _prop_quantities(q, row, spec):
    v = lambda k: val(q, row, spec, k)
    p, n = _prop_p(q, row, spec), v('n')
    out = []
    if 'N' in spec:
        x, N = v('x'), v('N')
        out += [_q('ppop', 'ppop', 'right', x / N, 'x / N'),
                _q('ppop_inv', 'ppop', 'wrong', N / x, 'N / x'),
                _q('ppop_comp', 'ppop', 'wrong', 1 - x / N, '1 - x / N'),
                _q('ppop_pct', 'ppop', 'wrong', 100 * x / N, 'the percentage in place of the proportion')]
    if 'count' in spec:
        k = v('count')
        out += [_q('phat', 'phat', 'right', k / n, 'x / n'),
                _q('phat_p', 'phat', 'wrong', p, 'the population proportion p'),
                _q('phat_comp', 'phat', 'wrong', 1 - k / n, '1 - x / n'),
                _q('phat_inv', 'phat', 'wrong', n / k, 'n / x'),
                _q('phat_diff', 'phat', 'wrong', (n - k) / n, '(n - x) / n'),
                _q('phat_pct', 'phat', 'wrong', 100 * k / n, 'the percentage 100x / n in place of the proportion'),
                _q('phat_hundred', 'phat', 'wrong', k / 100, 'the count divided by 100 in place of n')]
    if spec.get('npq'):
        out += [_q('npq', 'npq', 'right', (n * p, n * (1 - p)), 'np and n(1 - p)'),
                _q('npq_p', 'npq', 'wrong', (p, 1 - p), 'p and 1 - p'),
                _q('npq_swap', 'npq', 'wrong', (n * (1 - p), n * p), 'the two values in the wrong boxes'),
                _q('npq_pct', 'npq', 'wrong', (100 * n * p, 100 * n * (1 - p)), 'the percentage in place of p')]
        if 'cut' in spec:
            c = val(q, row, spec, 'cut')
            out += [_q('npq_cut', 'npq', 'wrong', (n * c, n * (1 - c)), 'the cut-off proportion used as p')]
    if spec.get('z'):
        k = v('count')
        ph = k / n
        s = sqrt(p * (1 - p) / n)
        out += [_q('z', 'z', 'right', (ph - p) / s, '(p-hat - p) / sqrt(p(1 - p) / n)'),
                _q('z_sign', 'z', 'wrong', (p - ph) / s, 'p - p-hat (sign flipped)'),
                _q('z_no_n', 'z', 'wrong', (ph - p) / sqrt(p * (1 - p)), 'sqrt(p(1 - p)) without n'),
                _q('z_no_sub', 'z', 'wrong', ph / s, 'p-hat / sigma (p not subtracted)'),
                _q('z_no_root', 'z', 'wrong', (ph - p) / (p * (1 - p) / n), 'p(1 - p) / n without the square root'),
                _q('z_rounded', 'z', 'wrong', (r4(ph) - p) / s, 'the rounded previous answer (p-hat to 4 places)',
                   tags=('precision',))]
    s = sqrt(p * (1 - p) / n)
    if 'cut' in spec or ('count' in spec and 'event' in spec):
        cut = _cut(q, row, spec)
        sds = {'right': s, 'no_n': sqrt(p * (1 - p)), 'pq_n': p * (1 - p) / n}
        wrong = [('no_n', 'sqrt(p(1 - p)) without n'), ('pq_n', 'p(1 - p) / n without the square root')]
        if 'N' in spec:
            pr = r4(p)
            sds['rounded'] = sqrt(pr * (1 - pr) / n)
            fam = 'p'
            z_of = lambda k: (cut - (pr if k == 'rounded' else p)) / sds[k]
            out += tail_routes(fam, z_of, spec['event'], 'the tail area', wrong)
            out += diff_as_z(fam, cut - p, spec['event'])
            # the rounded previous answer is a precision slip, kept apart from the method errors
            zr = z_of('rounded')
            left = spec['event'] in ('lt', 'le')
            out += [_q('p_rounded', 'p', 'wrong', phi(zr) if left else 1 - phi(zr),
                       'the rounded previous answer (p to 4 places)', tags=('precision',))]
        else:
            fams = [('p', n)] + ([('p2', v('n2'))] if 'n2' in spec else [])
            if 'n2' in spec:
                fams = [('p1', n), ('p2', v('n2'))]
            for fam, nn in fams:
                sd = {'right': sqrt(p * (1 - p) / nn), 'no_n': sqrt(p * (1 - p)), 'pq_n': p * (1 - p) / nn}
                out += tail_routes(fam, lambda k, sd=sd: (cut - p) / sd[k], spec['event'], 'the tail area', wrong)
                out += diff_as_z(fam, cut - p, spec['event'])
            if 'n2' in spec:
                o1 = dict(out)
                # each part answered with the other sample size
                out += [_q('p1_other_n', 'p1', 'wrong', o1['p2_tech']['value'], 'the answer for the other sample size'),
                        _q('p2_other_n', 'p2', 'wrong', o1['p1_tech']['value'], 'the answer for the other sample size')]
    if 'margin' in spec:
        m = v('margin')
        z = m / s
        within_t, within_tb = phi(z) - phi(-z), table_left(z) - table_left(-z)
        zn = m / sqrt(p * (1 - p))
        out += [_q('w_tech', 'p', 'right', within_t, 'the area within the margin by technology'),
                _q('w_table', 'p', 'right', within_tb, 'the table areas subtracted'),
                _q('w_one', 'p', 'wrong', phi(z), 'the area left of the upper z only'),
                _q('w_half', 'p', 'wrong', phi(z) - Decimal('0.5'), 'only one half of the area within'),
                _q('w_no_n', 'p', 'wrong', phi(zn) - phi(-zn), 'sqrt(p(1 - p)) without n'),
                _q('o_tech', 'p_out', 'right', 1 - within_t, '1 minus the area within, technology'),
                _q('o_table', 'p_out', 'right', 1 - within_tb, '1 minus the area within, table'),
                _q('o_one', 'p_out', 'wrong', 1 - phi(z), 'one tail only'),
                _q('o_within', 'p_out', 'wrong', within_t, 'the area within in place of the area outside'),
                _q('o_no_n', 'p_out', 'wrong', 1 - (phi(zn) - phi(-zn)), 'sqrt(p(1 - p)) without n'),
                # the same mistakes read from the table (z to 2 places, 4-place areas)
                _q('w_one_table', 'p', 'wrong', table_left(z), 'the area left of the upper z only, table'),
                _q('w_half_table', 'p', 'wrong', table_left(z) - Decimal('0.5'), 'only one half of the area within, table'),
                _q('w_no_n_table', 'p', 'wrong', table_left(zn) - table_left(-zn), 'sqrt(p(1 - p)) without n, table'),
                _q('o_one_table', 'p_out', 'wrong', 1 - table_left(z), 'one tail only, table'),
                _q('o_no_n_table', 'p_out', 'wrong', 1 - (table_left(zn) - table_left(-zn)), 'sqrt(p(1 - p)) without n, table')]
    return dict(out)


def check_version(q, row, spec):
    t = spec['topic']
    out = []
    if t in ('ch7_mean_between',):
        is_mean = _is_mean(txt(q, row, spec, 'quantity'))
        head = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), row)
        n = val(q, row, spec, 'n')
        if (not is_mean or n < 30) and 'normally distributed' not in head:
            out.append(('ERROR', 'normal-needed', 'stem', 'the probability is for %s, so the population must be stated '
                        'to be normal, and the stem does not say so.' % ('one value' if not is_mean else 'a mean with n < 30'),
                        'n = %s' % n))
    if t == 'ch7_prop' and ('cut' in spec or 'margin' in spec or 'event' in spec):
        p, n = _prop_p(q, row, spec), val(q, row, spec, 'n')
        for nn in [n] + ([val(q, row, spec, 'n2')] if 'n2' in spec else []):
            if min(nn * p, nn * (1 - p)) < 10:
                out.append(('ERROR', 'np-condition', 'versions', 'np or n(1 - p) is below 10, so the normal '
                            'approximation the key uses does not apply.', 'n = %s, p = %s' % (nn, p)))
    return out


# --- multiple choice ------------------------------------------------------------------------

def _clean(s):
    s = s.replace('⁢', ' ').replace(' ', ' ').replace('\xa0', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def _choices(q, row, unit, safe=False):
    out = []
    for a in unit.get('answers') or []:
        raw = a.get('text') or ''
        t = render_safe(q, raw, row) if safe else q.render(raw, row)
        # an empty unit slot (house unit form: '489 visitors', '19.3 hours') renders as a hole mark; the judge
        # reads the words and numbers, and the practice student's unfilled check still reports any real gap
        t = t.replace('█', ' ')
        out.append((_clean(t), (a.get('credit') or 0) >= 100))
    return out


def _rules(rules):
    """truth from an ordered list of (regex, value-or-function(match)); the first rule that matches decides."""
    def truth(s):
        for pat, res in rules:
            m = re.search(pat, s, re.I)
            if m:
                return res(m) if callable(res) else res
        return None
    return truth


def _is_mean(quantity):
    s = quantity.lower()
    return 'mean' in s and 'one randomly selected' not in s and 'first' not in s


def _graph(q, row, spec):
    raw = str(cell(q, row, spec, 'graph') or '')
    ticks = []
    # tick labels are <tspan> text, or (since the figure-numbers-as-math change, QB-source f06fc2a9)
    # MathML <mn> inside a <foreignObject>
    for a, b in re.findall(r'<tspan[^>]*>([^<]*)</tspan>|<foreignObject[^>]*>.*?<mn>([^<]*)</mn>.*?</foreignObject>', raw, re.S):
        try:
            ticks.append(D((a or b).strip()))
        except Exception:
            pass
    if len(ticks) != 7:
        return None, None
    gaps = {ticks[i + 1] - ticks[i] for i in range(6)}
    if len(gaps) != 1:
        return None, None
    return ticks[3], gaps.pop()


def check_choice(q, row, unit, spec, lab):
    t = spec['topic']
    part = _part(unit, q)
    v = lambda k: val(q, row, spec, k)
    ch = _choices(q, row, unit, safe=(t == 'ch7_z_formula'))
    out = []
    F = False

    if t == 'ch7_clt_change':
        shape = txt(q, row, spec, 'shape').lower()
        n1, n2 = v('n1'), v('n2')
        up = n2 > n1
        if 'normal' in shape and 'not' not in shape:
            out.append(('ERROR', 'shape', 'the population is normal, so the sample size does not change the shape.', shape))
        rules = [[(r'makes the sampling distribution more normally shaped', up),
                  (r'makes the sampling distribution less normally shaped', not up),
                  (r'no effect on the normality', F),
                  (r'smaller sample makes the sampling distribution look more like the population', True),
                  (r'^For an? ([\w-]+) population, larger samples give a more normal', lambda m: m.group(1).lower() in shape)],
                 [(r'makes the spread smaller', up), (r'makes the spread larger', not up),
                  (r'cluster more tightly around the population mean', up), (r'spread farther from the population mean', not up),
                  (r'smaller sample size gives a larger standard error', True), (r'does not affect the spread', F)],
                 [(r'did not affect the center; it is still equal to the population mean', True),
                  (r'moved the center|changed the center|made the center depend', F)]]
        return out + _judge(ch, _rules(rules[part]), 'n from %s to %s, %s population' % (n1, n2, shape))

    if t == 'ch7_clt_claim':
        n, pop = v('n'), txt(q, row, spec, 'pop').lower()
        normal = 'normally distributed' in pop
        rules = [(r'population is normally distributed, so the sample size does not matter', normal),
                 (r'sample size is large enough for the Central Limit Theorem', n >= 30),
                 (r'sample size is too small to apply the (?:CLT|Central Limit Theorem)', (not normal) and n < 30),
                 (r'population distribution must also be normal', F),
                 (r'sample this small may not have a mean close to the population mean', F),
                 (r'same shape as the population distribution', F)]
        return _judge(ch, _rules(rules), 'n = %s, %s' % (n, pop))

    if t == 'ch7_clt_two_districts':
        n = v('n')
        pa, pb = txt(q, row, spec, 'popA').lower(), txt(q, row, spec, 'popB').lower()

        def label(pop):
            if pop == 'normal':
                return 'normal'
            return 'approximately normal' if n >= 30 else 'normal approximation not applicable'
        both_non = pa != 'normal' and pb != 'normal'

        def n_is(m):
            return D(m.group(1)) == n

        def one_normal(x):
            pop = {'A': pa, 'B': pb}
            return pop[x] == 'normal' and pop['B' if x == 'A' else 'A'] != 'normal'

        def reason(s):
            # short key reasons (7.1.CQ3, 2026-12-03, so the key is not the longest choice)
            rr = [(r'With n\s*=\s*(\d+)\s*,? the Central Limit Theorem applies to both\b',
                   lambda m: n_is(m) and n >= 30 and both_non),
                  (r'^Only District ([AB])\W+s population is normal, and n\s*=\s*(\d+) is less than 30',
                   lambda m: one_normal(m.group(1)) and D(m.group(2)) == n and n < 30),
                  (r'^District ([AB])\W+s population is normal, and n\s*=\s*(\d+) is at least 30',
                   lambda m: one_normal(m.group(1)) and D(m.group(2)) == n and n >= 30),
                  (r'^The sample size is less than 30', n < 30 and both_non),
                  (r'With n\s*=\s*(\d+)\s*,? the Central Limit Theorem makes both sampling distributions approximately normal',
                   lambda m: n_is(m) and n >= 30 and both_non),
                  (r'District ([AB])\W+s population is normal(?:, so its sampling distribution of sample means is normal for '
                   r'any sample size)?; with n\s*=\s*(\d+)\s*,? the Central Limit Theorem makes District ([AB])\W+s approximately normal',
                   lambda m: ({'A': pa, 'B': pb}[m.group(1)] == 'normal' and {'A': pa, 'B': pb}[m.group(3)] != 'normal'
                              and m.group(1) != m.group(3) and D(m.group(2)) == n and n >= 30)),
                  (r'sample size is too small for the Central Limit Theorem to apply', n < 30),
                  (r'With n\s*=\s*(\d+)\s*,? only a normal population gives a normal sampling distribution',
                   lambda m: n_is(m) and n < 30),
                  (r'always normally distributed, whatever the sample size', F),
                  (r'applies only to certain types of population', F),
                  (r'exactly normal', F),
                  (r'keeps the same shape as the population', F)]
            return _rules(rr)(s)

        def truth(s):
            m = re.search(r'District A\s*:\s*(.+?)\s*District B\s*:\s*(.+?)\s*Reason:\s*(.+)$', s)
            if not m:
                return None
            rs = reason(m.group(3))
            if rs is None:
                return None
            return m.group(1).lower() == label(pa) and m.group(2).lower() == label(pb) and rs
        return _judge(ch, truth, 'n = %s, A %s, B %s' % (n, pa, pb))

    if t == 'ch7_se_interpret':
        mu, sd, n = v('mu'), v('sd'), v('n')
        se = sd / sqrt(n)
        if 'se_shown' in spec and not same(v('se_shown'), se):
            out.append(('ERROR', 'se-cell', 'the standard error shown is not sigma / sqrt(n).', '%s vs %s' % (v('se_shown'), se)))
        rules = [(r'^Means of samples of ([\d,]+) .*typically differ from the population mean by about ([\d.,{}]+)',
                  lambda m: D(m.group(1)) == n and same(D(m.group(2)), se)),
                 (r'^Individual .*typically differ from the population mean', F),
                 (r'^Every mean of a sample', F),
                 (r'is measured with an error of about', F)]
        return out + _judge(ch, _rules(rules), 'SE = %s' % r(se, 4))

    if t == 'ch7_mean_sd_compare':
        mu, sd, n = v('mu'), v('sd'), v('n')
        se = sd / sqrt(n)
        rules = [[(r'sampling distribution is approximately normal, and the population distribution is skewed to the right', n >= 30),
                  (r'^Both distributions are skewed', F), (r'^Both distributions are approximately normal', F),
                  (r'shapes cannot be compared', F)],
                 [(r'equal to the population mean, so it is ([\d.,{}]+)', lambda m: same(D(m.group(1)), mu)),
                  (r'divided by the square root of', F), (r'population mean divided by', F), (r'^It is greater than', F)],
                 [(r'smaller: ([\d.,{}]+) divided by the square root of ([\d,{}]+), or ([\d.,{}]+)',
                   lambda m: D(m.group(1)) == sd and D(m.group(2)) == n and same(D(m.group(3)), se)),
                  (r'equal to the population standard deviation', F), (r'^It is larger than', F),
                  (r'smaller: [\d.,{}]+ divided by [\d,{}]+, or', F)]]
        return _judge(ch, _rules(rules[part]), 'mu %s, sigma %s, n %s' % (mu, sd, n))

    if t == 'ch7_se_claim':
        sd, n, se = v('sd'), v('n'), v('se')
        ok = same(se, sd / sqrt(n))
        if not ok:
            out.append(('ERROR', 'se-cell', 'the standard error in the stem is not sigma / sqrt(n).', '%s vs %s' % (se, sd / sqrt(n))))
        rules = [(r'^Yes\. The standard error describes how sample means vary, but individual .* vary by about ([\d.,{}]+)',
                  lambda m: D(m.group(1)) == sd and ok),
                 (r'^No\.', F), (r'should be [\d.,{}]+ divided by', F), (r'only when the population distribution', F)]
        return out + _judge(ch, _rules(rules), 'sigma %s, SE %s' % (sd, se))

    if t == 'ch7_which_dist':
        is_mean = _is_mean(txt(q, row, spec, 'quantity'))
        rules = [(r'^The sampling distribution of sample means', is_mean), (r'^The population distribution of', not is_mean),
                 (r'in the researcher.s sample', F), (r'^No distribution describes it', F)]
        return _judge(ch, _rules(rules), 'the quantity is %s' % ('a sample mean' if is_mean else 'one observation'))

    if t == 'ch7_graph_se':
        mu, se = _graph(q, row, spec)
        if mu is None:
            return [('ERROR', 'cannot-read-graph', 'the calculator could not read seven equally spaced axis marks.', '')]
        desc = re.search(r'centered at ([\d.,]+)', str(cell(q, row, spec, 'graph')))
        if desc and D(desc.group(1).rstrip('.')) != mu:
            out.append(('ERROR', 'graph-desc', 'the graph description gives a different center from the axis.', desc.group(1)))
        rules = [(r'cannot be determined', F), (r'^-?[\d.,{}]+', lambda m: same(D(m.group(0)), mu) and D(m.group(0)) == mu)]
        return out + _judge(ch, _rules(rules), 'mu = %s from the graph' % mu)

    if t == 'ch7_se_mean':
        mu, sd, n = v('mu'), v('sd'), v('n')
        se = sd / sqrt(n)
        mc = spec.get('mc')
        if mc == 'school':
            rules = [(r'^Use several years of scores, since a mean of (\d+) students. scores has a standard error of ([\d.,]+)',
                      lambda m: D(m.group(1)) == n and same(D(m.group(2)), se) and se > 0),
                     (r'^Use several years of scores, since the mean score of a small school varies (?:a lot|widely) from year to year',
                      n < 30 and se > 0),
                     (r'^Reward the 50 largest increases', F), (r'^Reward only large schools', F),
                     (r'^Rank schools by their mean scores', F)]
        elif mc == 'tuna':
            rules = [(r'^Keep eating it, since the mean of (\d+) cans typically differs from ([\d.]+) ?ppm by only about ([\d.]+)',
                      lambda m: D(m.group(1)) == n and D(m.group(2)) == mu and same(D(m.group(3)), se)),
                     (r'^Stop eating it', F), (r'^Switch to albacore', F),
                     (r'^Keep eating it, since light tuna is a Best Choice', F)]
        else:
            return None
        return _judge(ch, _rules(rules), 'SE = %s' % r(se, 4))

    if t == 'ch7_clt_sizes':
        n, ns, nb = v('n'), v('n_small'), v('n_big')
        rules = [[(r'^Approximately normal, because the sample size of ([\d,{}]+) is at least 30', lambda m: D(m.group(1)) == n and n >= 30),
                  (r'^Skewed to the', F), (r'^Exactly normal', F), (r'cannot be determined', F)],
                 [(r'^Yes, because a sample size of ([\d,{}]+) is too small', lambda m: D(m.group(1)) == ns and ns < 30),
                  (r'approximately normal for any sample size', F), (r'depends on the number of samples', F),
                  (r'smaller sample size gives a smaller standard error', F)],
                 [(r'closer to normal, with a smaller standard error', nb > n), (r'exactly normal', F),
                  (r'same standard error', F), (r'would be skewed', F)]]
        return _judge(ch, _rules(rules[part]), 'n %s, then %s and %s' % (n, ns, nb))

    if t == 'ch7_se_scale':
        sd, n1, se1 = v('sd'), v('n1'), v('se1')
        if not same(se1, sd / sqrt(n1)):
            out.append(('ERROR', 'se-cell', 'the given standard error is not sigma / sqrt(n).', '%s vs %s' % (se1, sd / sqrt(n1))))
        rules = [[(r'^It decreases as the sample size increases', True), (r'^It increases', F), (r'stays the same', F),
                  (r'decreases only until', F)],
                 [(r'^Means of larger samples are less likely to be (?:very different|far) from the population mean', True), (r'population less variable', F),
                  (r'exactly equal to the population mean', F), (r'satisfy the Central Limit Theorem', F),
                  (r'a normal distribution always has a smaller spread', F)]]
        return out + _judge(ch, _rules(rules[part]), 'SE falls as n grows')

    if t == 'ch7_single_vs_mean_claim':
        mu, x, n = v('mu'), v('x'), v('n')
        right_tail = txt(q, row, spec, 'dir').lower() in ('more than', 'longer than')
        rel = txt(q, row, spec, 'rel').lower()
        toward = (right_tail and x < mu) or (not right_tail and x > mu)
        claim_ok = (rel == 'less than' and toward) or (rel == 'greater than' and not toward)
        side = 'above' if x > mu else 'below'
        rules = [(r'^The claim is (correct|incorrect) because sample means vary less than single values, and .* is (above|below) the mean',
                  lambda m: (m.group(1) == 'correct') == claim_ok and m.group(2) == side),
                 (r'based on the same population', F),
                 (r'cannot be judged unless', F if n >= 30 else None),
                 (r'probabilities cannot be found for the mean', F),
                 # 7.2.CQ1 choice 4 (2026-12-03 multi-review #1): the variability reason with a stated direction;
                 # right only if both the direction and the verdict are right
                 (r'^The claim is (correct|incorrect) because sample means vary less, so a sample mean is (more|less) likely than one',
                  lambda m: (m.group(2) == 'more') == toward and (m.group(1) == 'correct') == claim_ok)]
        return _judge(ch, _rules(rules), 'x %s vs mean %s, %s tail, claim "%s"' % (x, mu, 'right' if right_tail else 'left', rel))

    if t == 'ch7_single_vs_mean_compare':
        p = v('p')
        given, asked = txt(q, row, spec, 'given').lower(), txt(q, row, spec, 'asked').lower()
        g_single, a_single = 'single' in given, 'single' in asked
        if g_single == a_single:
            return [('ERROR', 'cannot-read-scenario', 'the given and the asked events are both single values or both means.',
                     '%s / %s' % (given, asked))]
        away = p < Decimal('0.5')
        less = (not away) if a_single else away
        rules = [(r'^(Less|Greater) than', lambda m: (m.group(1).lower() == 'less') == less and p != Decimal('0.5')),
                 (r'^Equal to', p == Decimal('0.5')), (r'Cannot be determined', F)]
        return _judge(ch, _rules(rules), 'given %s for %s' % (p, 'one value' if g_single else 'a mean'))

    if t == 'ch7_mean_between':
        is_mean = _is_mean(txt(q, row, spec, 'quantity'))
        rules = [(r'^The sampling distribution of sample means, whose standard deviation is the standard error', is_mean),
                 (r'^The distribution of individual values, whose standard deviation is the population standard deviation', not is_mean),
                 (r'^The sampling distribution of sample means, whose standard deviation is the population', F),
                 (r'^The distribution of individual values, whose standard deviation is the standard error', F)]
        return _judge(ch, _rules(rules), 'the quantity is %s' % ('a sample mean' if is_mean else 'one value'))

    if t == 'ch7_mean_prob_interpret':
        mu, sd, n, x, pk = v('mu'), v('sd'), v('n'), v('x'), v('p')
        right_tail = txt(q, row, spec, 'dir').lower().startswith('more')
        z = (x - mu) / (sd / sqrt(n))
        tech, table = (1 - phi(z), 1 - table_left(z)) if right_tail else (phi(z), table_left(z))
        if pk not in (r4(tech), r4(table)):
            out.append(('ERROR', 'p-cell', 'the stated probability is not the tail area for these inputs.',
                        '%s vs %s (technology) / %s (table)' % (pk, r4(tech), r4(table))))
        rules = [(r'^In many random samples of ([\d,]+) .* about ([\d.]+) ?% of samples have a mean',
                  lambda m: D(m.group(1)) == n and D(m.group(2)) in (100 * r4(tech), 100 * r4(table))),
                 (r'of all the individual', F), (r'in the sample that is taken', F), (r'^The probability that the mean', F),
                 (r'% of the [\w\s-]+ in each sample have', F)]
        return out + _judge(ch, _rules(rules), 'P = %s' % r4(tech))

    if t == 'ch7_mean_tail':
        mu, sd, n, x = v('mu'), v('sd'), v('n'), v('x')
        z = (x - mu) / (sd / sqrt(n))
        left = spec['event'] in ('lt', 'le')
        tech = phi(z) if left else 1 - phi(z)
        table = table_left(z) if left else 1 - table_left(z)
        mc = spec.get('mc')
        if mc == 'stop':
            if (tech < Decimal('0.05')) != (table < Decimal('0.05')):
                unusual = None
            else:
                unusual = tech < Decimal('0.05')
            rules = [(r'^Stop the line, because if the machine were working correctly, this sample mean would be unusual', unusual),
                     (r'^Keep the line running, because if the machine were working correctly, this sample mean would not be unusual',
                      None if unusual is None else not unusual),
                     (r'^Stop the line, because any sample mean below the target', F),
                     (r'^Keep the line running, because the sample mean is less than one standard deviation', F),
                     (r'^Keep the line running, because the plant.s rule applies to single', F)]
        elif mc == 'boat':
            rules = [(r'^Lower the limit to fewer than (\d+) passengers, since nearly every trip', lambda m: D(m.group(1)) == n and tech > Decimal('0.95')),
                     (r'^Keep the limit at', F), (r'^Lower the limit only for trips', F)]
        elif mc == 'births':
            rules = [(r'^If each month.s births were a random sample of U\.S\. births, about ([\d.]+)% of months would have a mean below',
                      lambda m: D(m.group(1)) in (100 * r4(tech), 100 * r4(table))),
                     (r'of all the individual babies', F), (r'of the \d+ babies born at the hospital', F),
                     (r'of the babies born each month would weigh', F),
                     (r'chance that the babies born at this hospital', F)]
        else:
            return None
        return _judge(ch, _rules(rules), 'P = %s' % r4(tech))

    if t == 'ch7_se_compare_claim':
        mu, sd, n, xb = v('mu'), v('sd'), v('n'), v('xbar')
        se = sd / sqrt(n)
        if 'se' in spec and not same(v('se'), se):
            out.append(('ERROR', 'se-cell', 'the standard error cell is not sigma / sqrt(n).', '%s vs %s' % (v('se'), se)))
        if 'diff' in spec and not same(v('diff'), mu - xb):
            out.append(('ERROR', 'diff-cell', 'the distance quoted is not mu - x-bar.', '%s vs %s' % (v('diff'), mu - xb)))
        rules = [(r'^Yes; a sample mean varies by the standard error of the mean, so it should be compared with ([\d.,{}]+)',
                  lambda m: same(D(m.group(1)), se) and xb != mu),
                 (r'^No;', F), (r'divided by the sample size, not by (?:the|its) square root', F),
                 (r'too small for the Central Limit Theorem', n < 30)]
        return out + _judge(ch, _rules(rules), 'SE = %s' % r(se, 4))

    if t == 'ch7_z_formula':
        if part == 2:
            rules = [(r'one value or about a sample mean', True), (r'normal or skewed', F), (r'at least 30', F),
                     (r'above or below the population mean', F)]
            return _judge(ch, _rules(rules), 'one value or a mean')
        want_bar = part == 1

        def truth(s):
            m = re.search(r'z = \((x ¯|x)\s*[−-]\s*μ / (.+)\)$', s)
            if not m:
                return None
            den = re.sub(r'\s+', '', m.group(2))
            bar = m.group(1) != 'x'
            ok_den = '(σ/sqrt(n))' if want_bar else 'σ'
            return bar == want_bar and den == ok_den
        return _judge(ch, truth, 'about %s' % ('a sample mean' if want_bar else 'one value'))

    if t == 'ch7_mean_n_change':
        mu, sd, n1, n2, x = v('mu'), v('sd'), v('n1'), v('n2'), v('x')
        p1 = 1 - phi((x - mu) / (sd / sqrt(n1)))
        p2 = 1 - phi((x - mu) / (sd / sqrt(n2)))
        rules = [[(r'^Lower$', p2 < p1), (r'^Higher$', p2 > p1), (r'^The same$', p2 == p1),
                  (r'cannot be determined', F if min(n1, n2) >= 30 else None)],
                 [(r'larger sample makes the standard error smaller,? (?:so )?less area lies to the right of (?:\$\s*)?([\d.,{}]+)',
                   lambda m: n2 > n1 and x > mu and D(m.group(1)) == x),
                  (r'standard error of the mean larger', F), (r'population standard deviation smaller', F),
                  (r'makes each sample mean smaller', F),
                  (r'moves the mean of the sampling distribution', F)]]
        if part > 1:
            return None
        return _judge(ch, _rules(rules[part]), 'P %s at n = %s, %s at n = %s' % (r4(p1), n1, r4(p2), n2))

    if t == 'ch7_prop_conditions_cq1':
        p, n = v('p'), v('n')
        npv, nq = n * p, n * (1 - p)
        if 'np' in spec and (not same(v('np'), npv) or not same(v('nq'), nq)):
            out.append(('ERROR', 'npq-cells', 'np or n(1 - p) in the cells does not follow from n and p.', '%s %s' % (v('np'), v('nq'))))
        met = min(npv, nq) >= 10
        rules = [[(r'expected counts of successes and failures are large enough', True),
                  (r'only if the population distribution', F), (r'for any sample size', F),
                  (r'only when the sample proportion equals', F),
                  (r'if the sample proportion is close to the true population proportion', F)],
                 [(r'^No, because one of the expected counts is less than 10', not met),
                  (r'^Yes, because both expected counts are at least 10', met),
                  (r'sample size is greater than 30', F), (r'population distribution of .* is not normal', F),
                  # 7.3 #4 (2026-12-03): a Yes with a true but beside-the-point reason is defensible where the
                  # conditions are met, so it may stand only in the versions where they fail
                  (r'^Yes, because the population distribution of .* does not need to be normal', met),
                  (r'^No, because the sample is less than [\d.]+ ?%', F)]]
        return out + _judge(ch, _rules(rules[part]), 'np %s, n(1 - p) %s' % (npv, nq))

    if t == 'ch7_prop':
        return _prop_choice(q, row, unit, spec, part, ch)
    return None


def _prop_choice(q, row, unit, spec, part, ch):
    v = lambda k: val(q, row, spec, k)
    p, n = _prop_p(q, row, spec), v('n')
    mc = spec.get('mc')
    F = False
    s = sqrt(p * (1 - p) / n)
    npv, nq = n * p, n * (1 - p)
    met = min(npv, nq) >= 10

    def tail(nn=None):
        nn = n if nn is None else nn
        z = (_cut(q, row, spec) - p) / sqrt(p * (1 - p) / nn)
        left = spec['event'] in ('lt', 'le')
        return (phi(z), table_left(z)) if left else (1 - phi(z), 1 - table_left(z))

    def hundred(m_num, prob):
        return D(m_num) in (r(100 * prob[0], 0), r(100 * prob[1], 0))
    if mc == 'cq2':
        if part == 1:
            rules = [(r'^(Yes|No), because n\s*p\s*=\s*([\d.,]+) and n\s*\(\s*1\s*[-−]\s*p\s*\)\s*=\s*([\d.,]+), and '
                      r'(one of them is less than|both are at least) 10',
                      lambda m: (m.group(1) == 'Yes') == met and same(D(m.group(2)), npv) and same(D(m.group(3)), nq)
                      and (m.group(4).startswith('both')) == met),
                     (r'^No, because one of n\s*p and n\s*\(\s*1\s*[-−]\s*p\s*\) is less than 10', not met),
                     (r'^Yes, because both n\s*p and n\s*\(\s*1\s*[-−]\s*p\s*\) are at least 10', met),
                     (r'because the sample is random and each', F), (r'large enough for the Central Limit Theorem', F),
                     (r'only one of the two quantities', F), (r'normal model is never appropriate', F),
                     (r'population is not normally distributed', F), (r'population proportion is not one-half', F),
                     (r'too small a part of the whole population', F),
                     (r'^Yes, because the sample is a random sample', F),
                     (r'^No, because the sample is less than [\d.]+ ?% of the population', F)]
        elif part == 2:
            rules = [(r'^The (binomial distribution|normal approximation), since (?:the requirements in Part 2 are|'
                      r'one of the requirements in Part 2 is) (not met|met)',
                      lambda m: (m.group(1) == 'normal approximation') == met and (m.group(2) == 'met') == met),
                     (r'^The normal approximation, since the sample is random', F),
                     (r'^The binomial distribution, since a normal model can be used only when the population is normal', F),
                     (r'only after replacing the population proportion', F), (r'^Neither', F),
                     (r'normal approximation is used only when a requirement fails', F),
                     (r'with the sample proportion in place of the population proportion', F),
                     (r'^The normal approximation, after more .* are added to the sample', F)]
        else:
            return None
        return _judge(ch, _rules(rules), 'np %s, n(1 - p) %s' % (r(npv, 2), r(nq, 2)))
    if mc == 'charter':
        pr = tail()
        rules = [(r'^Survey the planned (\d+) students, since a shortfall happens in about (\d+) samples in 100',
                  lambda m: D(m.group(1)) == n and hundred(m.group(2), pr) and pr[0] < Decimal('0.05')),
                 (r'^Raise the sample size', F), (r'^Lower the sample size', F), (r'^Drop the separate report', F)]
        return _judge(ch, _rules(rules), 'P = %s' % r4(pr[0]))
    if mc == 'exempt':
        pr = tail()
        rules = [(r'^Adopt the rule, since a county at the national rate would give a sample above ([\d.]+)% in fewer than 1 sample in 100',
                  lambda m: D(m.group(1)) == 100 * _cut(q, row, spec) and pr[0] < Decimal('0.01') and pr[1] < Decimal('0.01')),
                 (r'^Lower the cut-off', F), (r'^Raise the cut-off', F), (r'^Decide without a sample', F),
                 (r'^Reject the rule, since a county at the national rate could still give', F)]
        return _judge(ch, _rules(rules), 'P = %s' % r4(pr[0]))
    if mc == 'within':
        m_ = v('margin')
        z = m_ / s
        w = (phi(z) - phi(-z), table_left(z) - table_left(-z))
        rules = [(r'^About (\d+) samples in every 100 (?:land|are) within ([\d.]+) ?(%?) of the population proportion, '
                  r'and the other (\d+) (?:miss|differ from it) by more',
                  lambda m: hundred(m.group(1), w) and D(m.group(1)) + D(m.group(4)) == 100
                  and D(m.group(2)) == (100 * m_ if m.group(3) else m_)),
                 # 7.3 #40: the per-unit reading is wrong unless its rate happens to equal the population's (v28)
                 (r'^About (\d+) out of every 100 .*, and the other (\d+)', lambda m: D(m.group(1)) == 100 * p),
                 (r'two probabilities are equal', r4(w[0]) == r4(1 - w[0])),
                 (r'each of those shows that the true proportion', F),
                 (r'larger sample would not change that rate', F)]
        return _judge(ch, _rules(rules), 'within %s' % r4(w[0]))
    if mc == 'tail_decision':
        pr = tail()
        unusual = pr[0] < Decimal('0.05')
        if part == 1:
            rules = [(r'^In about (\d+) of every 100 samples of (\d+)', lambda m: hundred(m.group(1), pr) and D(m.group(2)) == n),
                     (r'no matter how many are sampled', F), (r'^The probability that the claim', F),
                     (r'chosen one at a time', F)]
        else:
            rules = [(r'^Keep .* since a sample below .* is not unusual', not unusual),
                     (r'^Adjust .* since a sample below .* would be unusual if the claim were true', unusual),
                     (r'^Cut ', F if not unusual else None), (r'^Hold ', F), (r'^Rewrite the claim', F)]
        return _judge(ch, _rules(rules), 'P = %s' % r4(pr[0]))
    if mc == 'two_n':
        n2, cut = v('n2'), _cut(q, row, spec)
        rules = [(r'^The standard deviation of the sample proportion is smaller, so sample proportions are closer to ([\d.]+) ?% and fewer fall below ([\d.]+) ?%',
                  lambda m: n2 > n and cut < p and D(m.group(1)) == 100 * p and D(m.group(2)) == 100 * cut),
                 (r'^The standard deviation of the sample proportion is smaller, so fewer samples fall below ([\d.]+) ?%',
                  lambda m: n2 > n and cut < p and D(m.group(1)) == 100 * cut),
                 (r'^A larger sample has more .* in it, so more of them', F),
                 (r'same chance of exceeding', F), (r'larger sample varies more', F), (r'raises the population proportion', F)]
        return _judge(ch, _rules(rules), 'n %s to %s, cut %s below p %s' % (n, n2, cut, p))
    return None
