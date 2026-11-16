"""Measures of dispersion for one data set: sample variance, sample standard deviation,
range, and the population versions (BEG 3.2, DBS 4.2, DIS 4.2).

Spec (one entry per question in the spec file):
  {"topic": "one_var_spread",
   "data": "A:G",          # the columns that hold the data values
   (or "data_list": "H",   # one column holding the whole list, comma separated: a varying n)
   "set": "var"}           # optional; the first Set otherwise

Every route gives the same value here (the book's formula and every technology), so
the RIGHT answer per quantity is one value; technology only shows more digits. Known
misconceptions are WRONG answers: dividing by n in place of n - 1 (and the reverse for a
population question), the sum of squared deviations not divided, the variance in place
of the standard deviation, the mean absolute deviation, squaring the data values in place
of their deviations, and the range subtracted in reverse.
"""
import math
import re
from decimal import Decimal

from qrender import col_index, col_letter, shown_data  # noqa: F401

FAMILY = {'var': 'sample variance', 'sd': 'sample standard deviation', 'range': 'range',
          'pvar': 'population variance', 'psd': 'population standard deviation', 'mean': 'mean',
          'ss': 'sum of the squared deviations',
          'rps': 'range, population variance and population standard deviation',
          'rvs': 'range, sample variance and sample standard deviation',
          'hilo': 'largest and smallest data value', 'meann': 'mean and number of data values',
          'dev3': 'deviations of the first three data values', 'sq3': 'squared deviations of the first three data values'}

TEXT_FAMILY = [
    # a point estimate for a population parameter is the SAMPLE statistic (BEG3 8.5 case 13)
    ('var', r'point estimate for the population variance'),
    ('sd', r'point estimate for the population standard deviation'),
    ('pvar', r'population variance'),
    ('psd', r'population standard deviation'),
    ('var', r'sample variance|\bvariance\b'),
    ('sd', r'sample standard deviation|standard deviation'),
    ('range', r'\brange\b'),
    ('mean', r'\bmean\b'),
]

# What an answer box's label says it asks for (the label is read first: a Step-By-Step
# instruction often names other quantities on the way, "the sum of the squared deviations is
# 171.6 ... the population variance").
LABEL_FAMILY = [
    ('hilo', lambda p: 'largest' in p and 'smallest' in p),
    ('rps', lambda p: 'range' in p and 'population variance' in p),
    ('rvs', lambda p: 'range' in p and 'variance' in p),
    ('meann', lambda p: re.search(r'\\mu\s*=|\u03bc\s*=|\\bar\{x\}\s*=|x\u0304\s*=|x\u203e\s*=|x\s*\u00af\s*=', p) and re.search(r'\bn\s*=', p)),
    ('sq3', lambda p: len(re.findall(r'\)\^2\s*=|\)\s*2\s*=', p)) >= 3),
    ('dev3', lambda p: len(re.findall(r'-\s*[\d.]+\s*=', p)) >= 3),
    ('ss', lambda p: '\\sum' in p or '\u2211' in p),
    ('pvar', lambda p: re.search(r'\\sigma\^2|\u03c3\s*2|\u03c3\u00b2', p)),
    ('psd', lambda p: re.search(r'\\sigma|\u03c3', p)),
    ('var', lambda p: re.search(r'\bs\^2', p)),
    ('sd', lambda p: re.search(r'^\s*s\s*(=|\\approx|\u2248)', p)),
    ('range', lambda p: 'range' in p),
]


def family_of_text(question, prefix):
    p = (prefix or '').lower()
    if p.strip():
        for fam, test in LABEL_FAMILY:
            if test(p):
                return fam
    t = (prefix + ' ' + question).lower()
    for fam, pat in TEXT_FAMILY:
        if re.search(pat, t):
            return fam
    return None


def D(x):
    # exact for data-built values (an exact half at the rounding place stays a half: 0.00725 -> 0.0073)
    return x if isinstance(x, Decimal) else Decimal(repr(float(x)))


def _num(v):
    return float(str(v).replace('{,}', '').replace(',', '').replace('−', '-').replace('{', '').replace('}', '').strip())


def data(q, row, spec):
    sn = spec.get('set') or next(iter(q.sets))
    if spec.get('data_list'):            # one cell holds the whole list, "1.2, 2.3, ..." (a varying sample size)
        cells = [x for x in str(q.cell(sn, spec['data_list'], row)).split(',') if x.strip()]
    else:
        a, b = spec['data'].split(':')
        cells = [q.cell(sn, col_letter(i), row) for i in range(col_index(a), col_index(b) + 1)]
    # exact decimals, so the variance of two-decimal data is exact (floats turned 0.00725 into 0.0072499...)
    return [Decimal(repr(_num(c))) for c in cells]


_cache = {}


def quantities(q, row, spec):
    # keyed by the file, not id(q): Python reuses an id once a question is freed, so a batch run handed one
    # question another's cached answers (BEG 2e 8.5.26 got PCN12b's interval, 2026-11-16)
    key = (getattr(q, 'path', id(q)), row)
    if key in _cache:
        return _cache[key]
    x = data(q, row, spec)
    n = len(x)
    m = sum(x) / n
    ss = sum((v - m) ** 2 for v in x)
    Q = {}

    def add(name, fam, kind, value, label, fb=False):
        Q[name] = {'family': fam, 'kind': kind, 'value': D(value), 'label': label, 'tags': set(),
                   'feedback_expected': fb}

    add('var', 'var', 'right', ss / (n - 1), 'the sample variance')
    add('var_n', 'var', 'wrong', ss / n, 'the variance divided by n (the population variance)', fb=True)
    add('var_ss', 'var', 'wrong', ss, 'the sum of the squared deviations, not divided', fb=True)
    add('var_raw', 'var', 'wrong', sum(v * v for v in x) / (n - 1), 'the squared data values in place of the squared deviations')
    add('sd', 'sd', 'right', math.sqrt(ss / (n - 1)), 'the sample standard deviation')
    add('sd_var', 'sd', 'wrong', ss / (n - 1), 'the sample variance (no square root)', fb=True)
    add('sd_n', 'sd', 'wrong', math.sqrt(ss / n), 'the standard deviation divided by n (the population value)', fb=True)
    add('sd_mad', 'sd', 'wrong', sum(abs(v - m) for v in x) / n, 'the mean absolute deviation', fb=True)
    add('range', 'range', 'right', max(x) - min(x), 'the range')
    add('range_rev', 'range', 'wrong', min(x) - max(x), 'the range subtracted in reverse', fb=True)
    add('range_sum', 'range', 'wrong', max(x) + min(x), 'the largest plus the smallest value')
    add('pvar', 'pvar', 'right', ss / n, 'the population variance')
    add('pvar_s', 'pvar', 'wrong', ss / (n - 1), 'the variance divided by n - 1 (the sample variance)', fb=True)
    add('psd', 'psd', 'right', math.sqrt(ss / n), 'the population standard deviation')
    add('psd_s', 'psd', 'wrong', math.sqrt(ss / (n - 1)), 'the standard deviation divided by n - 1 (the sample value)', fb=True)
    add('mean', 'mean', 'right', m, 'the mean')
    add('ss', 'ss', 'right', ss, 'the sum of the squared deviations')
    add('ss_raw', 'ss', 'wrong', sum(v * v for v in x), 'the sum of the squared data values')
    add('psd_rounded', 'psd', 'wrong', math.sqrt(float(round(D(ss / n), 1))),
        'the square root of the rounded population variance')
    Q['psd_rounded']['tags'].add('precision')  # a rounding slip, not a wrong method

    def addt(name, fam, kind, values, label, fb=False):
        Q[name] = {'family': fam, 'kind': kind, 'value': tuple(D(v) for v in values), 'label': label, 'tags': set(),
                   'feedback_expected': fb}

    r, pv, ps, sv, sd = max(x) - min(x), ss / n, math.sqrt(ss / n), ss / (n - 1), math.sqrt(ss / (n - 1))
    addt('rps', 'rps', 'right', (r, pv, ps), 'the range, population variance and population standard deviation')
    addt('rps_s', 'rps', 'wrong', (r, sv, sd), 'the range with the sample variance and sample standard deviation', fb=True)
    addt('rps_rev', 'rps', 'wrong', (-r, pv, ps), 'the range subtracted in reverse')
    addt('rvs', 'rvs', 'right', (r, sv, sd), 'the range, sample variance and sample standard deviation')
    addt('rvs_p', 'rvs', 'wrong', (r, pv, ps), 'the range with the population variance and population standard deviation', fb=True)
    addt('hilo', 'hilo', 'right', (max(x), min(x)), 'the largest and the smallest data value')
    addt('hilo_rev', 'hilo', 'wrong', (min(x), max(x)), 'the smallest and the largest data value swapped')
    addt('meann', 'meann', 'right', (m, n), 'the mean and the number of data values')
    addt('meann_n1', 'meann', 'wrong', (m, n - 1), 'the mean with n - 1 for the number of data values')
    addt('dev3', 'dev3', 'right', tuple(v - m for v in x[:3]), 'the first three deviations')
    addt('dev3_rev', 'dev3', 'wrong', tuple(m - v for v in x[:3]), 'the first three deviations subtracted in reverse')
    addt('sq3', 'sq3', 'right', tuple((v - m) ** 2 for v in x[:3]), 'the first three squared deviations')
    addt('sq3_abs', 'sq3', 'wrong', tuple(abs(v - m) for v in x[:3]), 'the first three deviations not squared')
    _cache[key] = Q
    return Q


def check_choice(q, row, unit, spec, lab):
    return None


def _shown(q, row):
    return shown_data(q, row)


def check_version(q, row, spec):
    """A version whose sample variance and standard deviation round to the same value lets
    a student who forgets the square root be graded right."""
    out = []
    shown = [Decimal(repr(_num(t))) for t in _shown(q, row)]
    x = data(q, row, spec)
    if shown and sorted(shown) != sorted(x):
        out.append(('ERROR', 'data-not-shown', 'stem',
                    'the data table does not show the data the answers are worked out from.',
                    f'it shows {len(shown)} values, the answers use {len(x)}'))
    Q = quantities(q, row, spec)
    v, s = Q['var']['value'], Q['sd']['value']
    # compare at the decimal places the question grades to (BEG asks for one): at fewer places the
    # two can match without any harm, since the student's answer is rounded to the asked places
    places = sorted({int(str((st.get('metadata') or {}).get('DecimalAccuracy') or 1)) for st in q.steps
                     if str((st.get('metadata') or {}).get('DecimalAccuracy') or '').isdigit()} - {0}) or [1]
    for p in places[:1]:
        qv = Decimal(1).scaleb(-p)
        if round(v, p) == round(D(s), p) and v != 0:
            out.append(('WARN', 'var-equals-sd', 'data',
                        'the sample variance and standard deviation are equal at %d decimal places, so the '
                        'missing square root cannot be told apart.' % p, f'{v.quantize(qv)} and {s.quantize(qv)}'))
            break
    return out


def load(q, row, spec):
    """What makes one version more work than another (see check_load in the practice student)."""
    x = data(q, row, spec)
    n = len(x)
    m = sum(x) / n
    return {'number of data values': n,
            'mean is a whole number': m == m.to_integral_value()}
