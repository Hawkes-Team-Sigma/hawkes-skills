"""Shared helpers for the confidence-interval, estimation and critical-value calculators
(ci_one.py, ci_two.py, crit.py)."""
import math
import re

from scipy import stats

from harness import half_step, numbers, rhu

# z critical values as the z table gives them (the BEG/DBS keys use these)
ZTABLE = {0.70: 1.04, 0.75: 1.15, 0.80: 1.28, 0.85: 1.44, 0.88: 1.555, 0.90: 1.645, 0.92: 1.75, 0.95: 1.96,
          0.96: 2.05, 0.98: 2.33, 0.99: 2.575, 0.995: 2.81, 0.998: 3.08, 0.999: 3.27}


def part_text(p):
    return (p.get('desc') or '') + ' ' + (p.get('qd') or '')


def all_text(seed):
    """The stem plus every part's own text, each once."""
    p0 = seed['parts'][0]
    out = [p0.get('q') or '']
    for p in seed['parts']:
        for t in (p.get('qd'), p.get('desc')):
            if t and t not in out and t not in out[0]:
                out.append(t)
    return '\n'.join(out)


def strip_copy(text):
    """Drop the 'Copy Data ...' blocks: they repeat the numbers."""
    out = []
    skipping = False
    for line in (text or '').split('\n'):
        if line.strip().startswith('Copy Data'):
            skipping = True
            continue
        if skipping:
            # the copy block is numbers and short labels; prose ends it
            if re.search(r'[a-z]{4,}.*[a-z]{4,}', line) and not re.match(r'^[A-Za-z ]{0,25}[\d.\s\-−]+$', line):
                skipping = False
            else:
                continue
        out.append(line)
    return '\n'.join(out)


CONF_PATS = [
    (r'(\d+(?:\.\d+)?)\s*%\s*(?:confidence|level of confidence|confident)', 'pct'),
    (r'(?:confidence level|level of confidence)(?: of)?\s*(\d+(?:\.\d+)?)\s*%', 'pct'),
    (r'\bc\s*=\s*(0?\.\d+)', 'dec'),
    (r'α\s*=\s*(0?\.\d+)', 'alpha'),
]


def conf_level(text):
    for pat, kind in CONF_PATS:
        m = re.search(pat, text)
        if m:
            v = float(m.group(1))
            return {'pct': v / 100, 'dec': v, 'alpha': 1 - v}[kind]
    return None


def drop_conf(text):
    """Remove the confidence level (and alpha) from the text so the role search does not see it."""
    for pat, _ in CONF_PATS:
        text = re.sub(pat, lambda m: m.group(0).replace(m.group(1), 'CONF'), text)
    return text


def z_tech(c):
    return stats.norm.ppf(1 - (1 - c) / 2)


def z_table(c):
    c = round(c, 4)
    if c in ZTABLE:
        return ZTABLE[c]
    return rhu(z_tech(c), 2)


def z_table_alt(c):
    """The other common table reading (2.576 for 99 %, 1.645 kept)."""
    return rhu(z_tech(c), 3)


def t_tech(c, df):
    return stats.t.ppf(1 - (1 - c) / 2, df)


# ---------------------------------------------------------------- keys

LABELS = [r'p\s*\^\s*[12]\s*=', r'F\s*1\s*[−-]\s*α\s*/\s*2\s*=', r'F\s*α\s*/\s*2\s*=', r'x\s*‾\s*d\s*=', r'd\s*‾\s*=',
          r'\bsd\s*=', r'\bE\s*=', r'[μσ]\s*[12]?\s*=']


def key_values(key):
    """Alternatives (split on ' or '), each a list of (value, places)."""
    k = (key or '').replace('−', '-').replace(' ', ' ')
    alts = []
    for a in re.split(r'\s+or\s+', k):
        for lab in LABELS:
            a = re.sub(lab, ' ', a)
        vals = []
        for m in re.finditer(r'(?<![\w.])-?\s?\d[\d,]*(?:\.\d+)?', a):
            s = m.group(0).replace(' ', '').rstrip(',')
            if re.match(r'^-?\d{1,3}(,\d{3})+(\.\d+)?$', s) or ',' not in s:
                txt = s.replace(',', '')
            else:
                txt = s.split(',')[0]
            try:
                v = float(txt)
            except ValueError:
                continue
            pl = len(txt.split('.')[1]) if '.' in txt else 0
            vals.append((v, pl))
        if vals:
            alts.append(vals)
    return alts


def same(q, kv, kp):
    if q is None or (isinstance(q, float) and math.isnan(q)):
        return False
    return rhu(round(float(q), 10), kp) == round(kv, kp)


def _match_all(vals, kvals):
    return len(vals) == len(kvals) and all(same(q, kv, kp) for q, (kv, kp) in zip(vals, kvals))


def judge(cands, key, tech='tech'):
    """cands: {route: value or tuple of values}; the first route is technology.
    Returns (status, note)."""
    alts = key_values(key)
    if not alts:
        return 'skip', 'no numeric key: ' + (key or '')[:40]
    norm = {}
    for r, v in cands.items():
        if v is None:
            continue
        norm[r] = tuple(v) if isinstance(v, (tuple, list)) else (v,)
    if tech not in norm:
        return 'skip', 'not computed'
    tv = norm[tech]
    for kv in alts:
        if _match_all(tv, kv):
            return 'match', ''
    for r, v in norm.items():
        if r == tech:
            continue
        for kv in alts:
            if _match_all(v, kv):
                return 'table-only', f'key {key} is the {r} value; technology gives {fmt(tv)}'
    close = lambda q, a, p: p >= 5 and abs(q - a) <= 10 * 10 ** -p
    for r, v in norm.items():
        if r == tech:
            continue
        for kv in alts:
            if len(kv) == len(v) and all(same(q, a, p) or close(q, a, p) for q, (a, p) in zip(v, kv)):
                return 'table-only', f'key {key} is the {r} value to within 0.00001 (six-place key); technology gives {fmt(tv)}'
    twice = lambda q, a, p: rhu(rhu(round(float(q), 10), p + 1), p) == round(a, p)
    for r, v in norm.items():
        for kv in alts:
            if len(kv) == len(v) and all(same(q, a, p) or twice(q, a, p) for q, (a, p) in zip(v, kv)) and \
                    not all(same(q, a, p) for q, (a, p) in zip(v, kv)):
                return 'live-rounding', f'key {key} rounds the {r} value {fmt(v)} twice (one more place first)'
    for kv in alts:
        if len(kv) == len(tv) and all(same(q, a, p) or half_step(q, a, p) for q, (a, p) in zip(tv, kv)):
            return 'live-rounding', f'key {key}; technology {fmt(tv)} sits on a rounding boundary'
    for kv in alts:
        if len(kv) == len(tv) and all(abs(q - a) <= 1.5 * 10 ** -p + 1e-12 for q, (a, p) in zip(tv, kv)):
            # an off-by-one that another route explains is still that route
            return 'off-by-one', f'key {key}; technology {fmt(tv)}'
    other = '; '.join(f'{r} {fmt(v)}' for r, v in norm.items() if r != tech)
    return 'mismatch', f'key {key}; technology {fmt(tv)}' + (f'; {other}' if other else '')


def fmt(v):
    return ', '.join(f'{x:.8g}' for x in v)


def best_score(cands, key):
    """1 when any route reproduces the key (used by the role search)."""
    st, _ = judge(cands, key)
    return int(st in ('match', 'table-only'))


# ---------------------------------------------------------------- data

def data_rows(text):
    """Rows of a '|' table: [(label, [numbers])]."""
    rows = []
    for line in (text or '').split('\n'):
        if '|' not in line:
            continue
        cells = [c.strip() for c in line.split('|')]
        label = cells[0]
        vals = []
        for c in cells[1:]:
            if c == '':
                continue
            try:
                vals.append(float(c.replace('−', '-').replace('$', '').replace(',', '').replace(' ', '')))
            except ValueError:
                vals = None
                break
        if vals:
            rows.append((label, vals))
    return rows


def data_list(text):
    """A line of comma-separated numbers ('529.3 , 529.7 , 502')."""
    for line in strip_copy(text).split('\n'):
        s = line.replace('$', '').replace('−', '-')
        if re.match(r'^[\s\d.,\-]+$', s) and s.count(',') >= 2:
            v = [float(x.replace(' ', '')) for x in s.split(' , ') if x.strip()]
            if len(v) >= 3:
                return v
        m = re.search(r':\s*([\d.,\s$\-−]+)$', line)
        if m and m.group(1).count(',') >= 2:
            try:
                return [float(x.replace('$', '').replace('−', '-').strip()) for x in m.group(1).split(' , ') if x.strip()]
            except ValueError:
                pass
    return None


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def places_asked(text):
    """Decimal places the part asks for, from 'Round your answer(s) to ...'."""
    t = (text or '').lower()
    words = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}
    m = re.search(r'round[^.]*?to (one|two|three|four|five|six) decimal place', t)
    if m:
        return words[m.group(1)]
    if re.search(r'nearest (whole number|integer)', t):
        return 0
    if re.search(r'nearest tenth', t):
        return 1
    if re.search(r'nearest hundredth', t):
        return 2
    return None
