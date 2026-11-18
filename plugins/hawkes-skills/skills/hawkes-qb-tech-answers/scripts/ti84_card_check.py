r"""
ti84_card_check.py -- check every TI-84 normalcdf technology card in Hawkes writer JSONs
against the number the TI-84 itself shows (rule approved by Hala 2026-11-18: a TI-84 card's
Result is the number the TI-84 shows).

The TI-84's normalcdf is Abramowitz & Stegun 26.2.17, not the exact normal area. The value
comes from tech_answers.ti84_normalcdf / ti84_show (imported, not copied); that model
reproduced all 34 TI-SmartView CE screens of the BEG4 Chapter 7 tool check (2026-11-18).
A follow-on step on the card (x 2, 1 - ..., a subtraction of two normalcdf results) is done
on the TI values, the way the calculator does it.

    python ti84_card_check.py FILE_OR_FOLDER [...] [--out report.json] [--dump]
    python ti84_card_check.py --self-test [CH7_FOLDER]

For every step and every version it:
  1. finds each TI card (class "qbx-pan-S qbx-p-S-ti", "qbx-p-S-ti qbx-pan-S", "pan-S p-S-ti"
     or "p-S-ti pan-S"; the card is that element, closed by its own end tag);
  2. fills it with the version's cells (variables[0].set; literal numbers when no versions);
  3. reads the typed lower, upper, mean, sd, any follow-on step, and the card's Result:
     the token it quotes and the column(s) that token comes from;
  4. computes ti84_show(ti84_normalcdf(...));
  5. compares it with the card (MATCH, FORMAT = same number written differently, DIFF);
  6. checks the TI value rounds half-up, at the step's DecimalAccuracy (or the key's own
     places), to one of the step's 100% answers. Multiple-choice steps: the numbers in the
     correct choice(s), as a probability or a percent.

A TI card that is not normalcdf (invNorm, binomcdf, ...) is listed as NOT_NORMALCDF
(needs a SmartView reading). A normalcdf card the parser cannot read is UNPARSED, with the
reason; nothing is skipped silently. It only reads files; it never edits them.
"""
from __future__ import annotations

import argparse
import html
import json
import math
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tech_answers import ti84_normalcdf, ti84_show  # noqa: E402

O, C = '\u27e6', '\u27e7'      # an @Expression value
VO, VC = '\u27ea', '\u27eb'    # an @Variable cell that holds MathML
PO, PC = '\u2039', '\u203a'    # a plain @Variable cell
TOK = re.compile('(%s([^%s]*)%s|%s([^%s]*)%s|%s([^%s]*)%s)' % (O, C, C, VO, VC, VC, PO, PC, PC))
NUM = r'[-+]?\d*\.?\d+(?:E[-+]?\d+)?'
VAR = re.compile(r'\\variable\[(\w+)\]\[([A-Z]+)\]')
ATVAR = re.compile(r'@Variable\.(\w+)\[([A-Z]+)\]')
ATEXP = re.compile(r'@Expression\[(\d+)\]')
CLS = re.compile(r'<(\w+)\b[^>]*\bclass="([^"]*)"')

QB = r'C:\Users\hassaf\GitHub\QB-source'
BUILD = r'C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\learn-screen\Other_Technologies\_build'
CH7 = os.path.join(QB, 'BEG4', 'json writer', 'Chapter 7')


# ------------------------------------------------------------------ cells and math
# latex()/mathml() follow qbchk_ch7_make.py (beg-evaluation), the Chapter 7 card parser.
def colidx(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n - 1


def cell(row, c):
    i = colidx(c)
    return str(row[i]).replace('\u2212', '-') if i < len(row) else ''


def _grp(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '{':
            d += 1
        elif s[j] == '}':
            d -= 1
            if d == 0:
                return s[i + 1:j], j + 1
    raise ValueError('unbalanced braces: ' + s)


def _arg(s, i):
    while i < len(s) and s[i] == ' ':
        i += 1
    if s[i] == '{':
        return _grp(s, i)
    if s[i] == '\\':
        m = re.match(r'\\[a-zA-Z]+', s[i:])
        return s[i:i + m.end()], i + m.end()
    return s[i], i + 1


def _toplevel_sum(x):
    d = 0
    for k, ch in enumerate(x):
        if ch == '(':
            d += 1
        elif ch == ')':
            d -= 1
        elif ch in '+-' and d == 0 and k > 0 and x[k - 1] not in 'eE(':
            return True
    return False


def _one_call(x):
    m = re.match(r'(sqrt)?\(', x)
    if not m:
        return False
    d = 0
    for k in range(m.end() - 1, len(x)):
        d += {'(': 1, ')': -1}.get(x[k], 0)
        if d == 0:
            return k == len(x) - 1
    return False


def _num_part(x):
    return '(' + x + ')' if _toplevel_sum(x) else x


def _den_part(x):
    return x if re.fullmatch(r'[\w.]+', x) or _one_call(x) else '(' + x + ')'


SYM = {'mu': '\u03bc', 'sigma': '\u03c3', 'le': '\u2264', 'ge': '\u2265', 'lt': '<', 'gt': '>',
       'approx': '\u2248', 'infty': '\u221e', 'pm': '\u00b1'}


def latex(s):
    """A LaTeX value -> the characters a student types (0.30/sqrt(36))."""
    out, i = '', 0
    while i < len(s):
        if s.startswith('{,}', i):
            i += 3
            continue
        m = re.match(r'\\(dfrac|tfrac|frac)', s[i:])
        if m:
            a, j = _arg(s, i + m.end())
            b, j = _arg(s, j)
            out += _num_part(latex(a)) + '/' + _den_part(latex(b))
            i = j
            continue
        if s.startswith('\\sqrt', i):
            a, j = _arg(s, i + 5)
            out += 'sqrt(' + latex(a) + ')'
            i = j
            continue
        m = re.match(r'\\(text|mathrm|textbf|minorm|operatorname|mathit)\s*', s[i:])
        if m:
            a, j = _arg(s, i + m.end())
            out += latex(a)
            i = j
            continue
        m = re.match(r'\\left\s*|\\right\s*', s[i:])
        if m:
            i += m.end()
            continue
        m = re.match(r'\\(cdot|times)(?![a-zA-Z])', s[i:])
        if m:
            out += '*'
            i += m.end()
            continue
        if s.startswith('\\\\', i):
            i += 2
            continue
        m = re.match(r'\\(,|;|!| |quad)', s[i:])
        if m:
            out += ' '
            i += m.end()
            continue
        m = re.match(r'\\([a-zA-Z]+)', s[i:])
        if m and m.group(1) in SYM:
            out += SYM[m.group(1)]
            i += m.end()
            continue
        if s[i] in '{}':
            i += 1
            continue
        out += s[i]
        i += 1
    return out


def _children(inner):
    d, start, parts = 0, None, []
    for m in re.finditer(r'<(/?)(\w+)\b[^>]*?(/?)>', inner):
        if m.group(3):
            continue
        if not m.group(1):
            if d == 0:
                start = m.start()
            d += 1
        else:
            d -= 1
            if d == 0:
                parts.append(inner[start:m.end()])
    return parts


def _mfrac(m):
    p = _children(m.group(1))
    if len(p) != 2:
        return m.group(0)
    return '<mi>' + _num_part(mathml(p[0])) + '/' + _den_part(mathml(p[1])) + '</mi>'


def mathml(s):
    """MathML -> the characters it shows, typed form (1100/sqrt(100))."""
    s = re.sub(r'<annotation.*?</annotation>', '', s, flags=re.S)
    for _ in range(8):
        s2 = re.sub(r'<mfrac>((?:(?!<mfrac>|</mfrac>).)*)</mfrac>', _mfrac, s, flags=re.S)
        s2 = re.sub(r'<msqrt>((?:(?!<msqrt>|</msqrt>|<mfrac>).)*)</msqrt>',
                    lambda m: '<mi>sqrt(</mi>' + m.group(1) + '<mi>)</mi>', s2, flags=re.S)
        if s2 == s:
            break
        s = s2
    return html.unescape(re.sub(r'<[^>]+>', '', s)).replace('\u2212', '-')


def render(seg, E, row):
    """Fill a card. Returns (text, prov): every filled value is a bracketed token in the text,
    and prov[k] says where the k-th token came from: ('expr', N, latex) or ('var', V, COL)."""
    seg = re.sub(r'<span class="sr-only"[^>]*>[^<]*</span>', '', seg)
    prov = []

    def var(m):
        v = cell(row, m.group(2))
        prov.append(('var', m.group(1), m.group(2)))
        if '<math' in v:
            return VO + mathml(v) + VC
        return PO + html.unescape(re.sub(r'<[^>]+>', '', v)) + PC

    def exp(m):
        n = int(m.group(1))
        src = E.get(n, '')
        prov.append(('expr', n, src))
        return O + latex(VAR.sub(lambda v: cell(row, v.group(2)), src)) + C

    seg = re.sub(r'@Variable\.\w+\[[A-Z]+\]|@Expression\[\d+\]',
                 lambda m: var(ATVAR.match(m.group(0))) if m.group(0).startswith('@V') else exp(ATEXP.match(m.group(0))),
                 seg)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', seg)).replace('\u2212', '-').replace('\u2009', ' ')
    t = re.sub(r'\s+', ' ', t)
    # no spaces inside a typed value
    t = re.sub(O + '([^' + C + ']*)' + C, lambda m: O + re.sub(r'\s+', '', m.group(1)) + C, t)
    # a sign typed in front of a cell (-@Variable.Table[A]) belongs to the value
    t = re.sub(r'(?<![\w.)])-\s*([' + O + VO + PO + '])', lambda m: m.group(1) + '-', t)
    return t, prov


def ev(expr):
    """Evaluate a typed expression (sqrt, implicit multiplication) as the TI-84 would."""
    e = expr.strip().replace('\u221a', 'sqrt').replace('^', '**').replace('+1E99', '1E99')
    e = e.replace('\u221e', '1E99').replace('~', '-')
    e = re.sub(r'(?<=[\d.)])\(', '*(', e)
    e = re.sub(r'\)(?=[\d.(s])', ')*', e)
    return float(eval(e, {'__builtins__': {}}, {'sqrt': math.sqrt}))


def places(s):
    s = s.split('E')[0].split('e')[0]
    return len(s.split('.')[1]) if '.' in s else 0


def round_half_up(s, dp):
    return Decimal(s).quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP)


# ------------------------------------------------------------------ card finding
def card_tool(classes):
    toks = classes.split()
    p = [re.fullmatch(r'(?:qbx-)?p-([\w-]+?)-(\w+)', t) for t in toks]
    p = [m for m in p if m]
    pan = [t for t in toks if re.fullmatch(r'(?:qbx-)?pan-[\w-]+', t)]
    return p[0].group(2) if p and pan else None


def elem_end(s, i, tag):
    d = 0
    for m in re.finditer(r'<(/?)' + tag + r'\b[^>]*?(/?)>', s[i:]):
        if m.group(2):
            continue
        d += -1 if m.group(1) else 1
        if d == 0:
            return i + m.end()
    return len(s)


def cards_in(s):
    out = []
    for m in CLS.finditer(s):
        tool = card_tool(m.group(2))
        if tool:
            out.append((m.start(), elem_end(s, m.start(), m.group(1)), tool))
    return out


# ------------------------------------------------------------------ card parsing
def _toks(t):
    """[(start, end, value)] of the bracketed tokens, in order (matches render's prov)."""
    return [(m.start(), m.end(), (m.group(2) if m.group(2) is not None else
                                  m.group(3) if m.group(3) is not None else m.group(4)))
            for m in TOK.finditer(t)]


def _tok_at(toks, pos):
    for k, (a, b, _) in enumerate(toks):
        if a <= pos < b:
            return k
    return None


V = '(?:%s([^%s]+)%s|%s([^%s]+)%s|%s([^%s]+)%s|(%s))' % (O, C, C, VO, VC, VC, PO, PC, PC, NUM)


def _g(m, base):
    """value of a V group starting at group index base; and its span."""
    for k in range(4):
        if m.group(base + k) is not None:
            return m.group(base + k), m.start(base + k)
    return None, None


def _sd_value(v):
    """'110 (the standard error)' -> '110'."""
    v = re.match(r'\s*([^\s(]+(?:\([^)]*\))?[^\s(]*)', v).group(1)
    return re.sub(r'\s+', '', v)


def parse_card(t):
    """-> dict(calls=[(lo, up, mu, sd)], op, result, result_pos, combine) or ValueError."""
    calls = []
    # Shape 1: Enter ⟦lower=..,upper=..,μ=..,σ=..⟧
    for m in re.finditer(O + r'lower=([^,]+),upper=([^,]+),\u03bc=([^,]+),\u03c3=([^' + C + ']+)' + C, t):
        calls.append(tuple(x.strip() for x in m.groups()))
    # Shape 2/3: lower = V (...)?, upper = V (...)?, mean|μ = V, (and)? (standard deviation|SD|σ) =? V
    if not calls:
        pat = (r'lower\s*=\s*' + V + r'(?:\s*\([^)]*\))?\s*,\s*upper\s*=\s*' + V + r'(?:\s*\([^)]*\))?\s*,\s*'
               r'(?:mean|\u03bc)\s*=\s*' + V + r'\s*,\s*(?:and\s+)?(?:standard deviation|SD|\u03c3)\s*=?\s*' + V)
        for m in re.finditer(pat, t):
            vals = [_g(m, 1 + 4 * k)[0] for k in range(4)]
            vals[3] = _sd_value(vals[3])
            calls.append(tuple(v.strip() for v in vals))
    # Shape 4: normalcdf (a, b, c, d) [= R]  (BEG3 code cards)
    shape4 = []
    if not calls:
        for m in re.finditer(r'normalcdf\s*\(\s*' + V + r'\s*,\s*' + V + r'\s*,\s*' + V + r'\s*,\s*' + V +
                             r'\s*\)(?:\s*=\s*' + V + ')?', t):
            vals = [_g(m, 1 + 4 * k)[0] for k in range(4)]
            res, rpos = _g(m, 17)
            calls.append(tuple(v.strip() for v in vals))
            shape4.append((res, rpos))
    if not calls:
        if re.search(r'normalcdf\s*\(\s*[^\d\s\-+' + O + VO + PO + ']', t):
            raise ValueError('normalcdf written with a placeholder argument (e.g. z), no numbers to check')
        raise ValueError('lower/upper/mean/sd not found')
    for c in calls:
        if any(not re.fullmatch(r'[-+~\d.E()sqrt/*\u221a ]+', x) for x in c):
            raise ValueError('an argument is not a number or expression: %r' % (c,))

    # follow-on step
    op = None
    if re.search(r'Multiply the result by ' + V.replace('(%s)' % NUM, r'(2)'), t) or \
            re.search(r'(?:Multiply|multiply) (?:it|the (?:area|result)) by 2\b', t):
        op = 'TIMES2'
    elif re.search(r'Subtract the (?:result|area) from ' + O + '?1' + C + '?', t) or re.search(r'\b1\s*-\s*Ans\b', t):
        op = 'ONEMINUS'

    # the Result
    toks = _toks(t)
    tail = t.rstrip(' .')
    last = None
    m = re.search(O + r'([^' + C + r']*=\s*(' + NUM + r'))' + C + r'\s*\.?\s*$', t.strip())
    if m and len(calls) >= 1:
        # ⟦0.9817-0.0183=0.9634⟧ / ⟦2*0.0183=0.0366⟧: a follow-on written out
        lhs = m.group(1).rsplit('=', 1)[0]
        nums = re.findall(NUM, lhs)
        if re.fullmatch(r'\s*2\s*[*\u00d7]\s*' + NUM + r'\s*', lhs) or re.fullmatch(r'\s*' + NUM + r'\s*[*\u00d7]\s*2\s*', lhs):
            op = 'TIMES2'
        elif re.fullmatch(r'\s*1\s*-\s*' + NUM + r'\s*', lhs):
            op = 'ONEMINUS'
        elif len(nums) == 2 and re.fullmatch(r'\s*' + NUM + r'\s*-\s*' + NUM + r'\s*', lhs) and len(calls) == 2:
            op = 'SUB'
        else:
            raise ValueError('follow-on step not understood: %r' % m.group(1))
        last = (m.group(2), m.start(2), lhs)
    if last is None:
        m = re.search(V + r'\s*\.?\s*$', t.strip())
        if m:
            val, pos = _g(m, 1)
            last = (val, pos, None)
    if last is None:
        m = None
        for m2 in re.finditer(r'\bis\s+' + V, t):
            m = m2
        if m:
            val, pos = _g(m, 1)
            last = (val, pos, None)
    if last is None:
        raise ValueError('Result not found')
    res = last[0].strip()
    if not re.fullmatch(NUM, res):
        raise ValueError('Result is not a number: %r' % res)
    if op is None and len(calls) > 1:
        raise ValueError('%d normalcdf calls but no follow-on step understood' % len(calls))
    if op is None and re.search(r'\b(Subtract|subtract|Multiply|Double|double|twice)\b', t):
        raise ValueError('follow-on wording not understood')
    return dict(calls=calls, op=op, result=res, result_pos=last[1], parts=[s[0] for s in shape4],
                parts_pos=[s[1] for s in shape4], combine=last[2])


def bound(x):
    v = ev(x)
    return None if abs(v) >= 1e99 else v


def ti_value(p):
    vals = []
    for lo, up, mu, sd in p['calls']:
        vals.append(ti84_normalcdf(bound(lo), bound(up), ev(mu), ev(sd)))
    # each call as the screen shows it; the follow-on works on the stored (14-digit) value,
    # which ti84_normalcdf's float stands for
    if p['op'] == 'TIMES2':
        v = 2 * vals[-1]
    elif p['op'] == 'ONEMINUS':
        v = 1 - vals[-1]
    elif p['op'] == 'SUB':
        # card writes bigger - smaller
        v = max(vals) - min(vals)
    else:
        v = vals[0]
    return v, vals


# ------------------------------------------------------------------ usage of a column
def _walk(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from _walk(v, path + '.' + k if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _walk(v, '%s[%d]' % (path, i))
    elif isinstance(o, str):
        yield path, o


def col_refs_in(text, E):
    """set of (V, COL) referenced in text, directly or through @Expression[N]."""
    refs = set(VAR.findall(text)) | set(ATVAR.findall(text))
    for n in ATEXP.findall(text):
        refs |= set(VAR.findall(E.get(int(n), '')))
    return refs


def usage(q, E, col, card_spans):
    """Where (V, COL) is used outside this TI card. card_spans: {(step, start, end)} of the
    TI card being checked (same card on every version)."""
    out = set()
    for si, st in enumerate(q.get('steps') or []):
        s = st.get('solution') or ''
        cs = cards_in(s)
        covered = []
        for a, b, tool in cs:
            if (si, a, b) in card_spans:
                covered.append((a, b))
                continue
            if col in col_refs_in(s[a:b], E):
                out.add('step %d %s card' % (si + 1, tool))
            covered.append((a, b))
        prose = s
        for a, b in sorted(covered, reverse=True):
            prose = prose[:a] + prose[b:]
        if col in col_refs_in(prose, E):
            out.add('step %d solution prose' % (si + 1))
        for ai, a in enumerate(st.get('answers') or []):
            key = (a.get('credit') or 0) >= 100 or a.get('isCorrect') in (True, 'True')
            txt = ' '.join(str(a.get(k) or '') for k in ('value', 'text', '_template'))
            if col in col_refs_in(txt, E):
                out.add('step %d %s' % (si + 1, 'KEY' if key else 'distractor'))
            if col in col_refs_in(str(a.get('explainError') or ''), E):
                out.add('step %d explainError' % (si + 1))
        for k in ('stepByStep', 'questionStatement', 'questionTemplate', 'hint', 'statement'):
            if col in col_refs_in(str(st.get(k) or ''), E):
                out.add('step %d %s' % (si + 1, k))
    for k in ('questionStatement', 'questionHeader', 'scenario'):
        if col in col_refs_in(str(q.get(k) or ''), E):
            out.add(k)
    return sorted(out)


# ------------------------------------------------------------------ keys
def step_keys(st, E, row):
    """[(text, kind)] numeric 100% answers; kind 'fr' or 'mc'."""
    out = []
    for a in st.get('answers') or []:
        if not ((a.get('credit') or 0) >= 100 or a.get('isCorrect') in (True, 'True')):
            continue
        if st.get('answerType') == 'multipleChoice' or 'text' in a and 'value' not in a:
            t, _ = render(str(a.get('text') or ''), E, row)
            for n in re.findall(r'(?<![\w.])\d*\.\d+|(?<![\w.])\d+(?![\w.])', TOK.sub(lambda m: ' ' + (m.group(2) or m.group(3) or m.group(4) or '') + ' ', t)):
                out.append((n, 'mc'))
        else:
            v = str(a.get('value') or '').strip()
            m = VAR.fullmatch(v)
            v = cell(row, m.group(2)) if m else v
            if '<math' in v:
                v = mathml(v)
            v = re.sub(r'[\s,{}]', '', html.unescape(re.sub(r'<[^>]+>', '', v)))
            if re.fullmatch(r'-?\d*\.?\d+', v):
                out.append((v, 'fr'))
    return out


def grade(ti_shown, keys, dp):
    """Does the TI value round (half-up) to a key? -> (ok, how) ; ok None when no numeric key."""
    if not keys:
        return None, 'no numeric key in this step'
    fr = [k for k, kind in keys if kind == 'fr']
    try:
        tv = Decimal(ti_shown)
    except InvalidOperation:
        return False, 'TI value %r is not a number' % ti_shown
    if fr:
        tries = []
        for k in fr:
            d = dp if dp is not None else places(k)
            r = round_half_up(ti_shown, d)
            tries.append('%s->%s vs %s' % (ti_shown, r, k))
            if r == Decimal(k).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP):
                return True, 'rounds to key %s at %d places' % (k, d)
        return False, '; '.join(tries)
    mc = [k for k, kind in keys if places(k) > 0]
    if not mc:
        return None, 'no decimal number in the correct choice (not a probability key)'
    for k in mc:
        d = places(k)
        if d == 0:
            continue
        if Decimal(k) < 1 and round_half_up(ti_shown, d) == Decimal(k):
            return True, 'rounds to %s in the correct choice' % k
        if round_half_up(str(tv * 100), d) == Decimal(k):
            return True, 'rounds to %s%% in the correct choice' % k
    return False, 'no number in the correct choice matches (%s)' % ', '.join(mc)


# ------------------------------------------------------------------ the check
def qname(path):
    b = os.path.basename(path)
    m = re.match(r'BEG_4e_(\d+)_(\d+)_(.*?)(?:_writer)?\.json$', b)
    return '%s.%s.%s' % m.groups() if m else b[:-5]


def check_file(path, dump=False):
    q = json.load(open(path, encoding='utf-8'))
    S = ((q.get('variables') or [{}])[0] or {}).get('set') or [[]]
    vname = ((q.get('variables') or [{}])[0] or {}).get('name') or ''
    E = {e['index']: e['value'] for e in q.get('expressions') or []}
    recs, cards, other = [], [], []
    for si, st in enumerate(q.get('steps') or []):
        s = st.get('solution') or ''
        md = st.get('metadata') or {}
        dp = int(md['DecimalAccuracy']) if str(md.get('DecimalAccuracy') or '').strip().isdigit() else None
        for a, b, tool in cards_in(s):
            if tool != 'ti':
                continue
            seg = s[a:b]
            raw = re.sub(r'<[^>]+>', ' ', seg)
            if 'normalcdf' not in raw:
                fn = re.search(r'\b(invNorm|invT|binomcdf|binompdf|poissoncdf|poissonpdf|tcdf|\w+cdf|\w+pdf|\w+Int|\w+Test)\b', raw)
                other.append(dict(file=path, question=qname(path), step=si + 1, function=fn.group(1) if fn else '?',
                                  text=render(seg, E, S[0])[0][:300]))
                continue
            card = dict(file=path, question=qname(path), step=si + 1, dp=dp, versions=len(S), checked=0,
                        diff=0, format_only=0, grade_fail=0, unparsed=0, result_cols=set(), result_literal=False)
            span = {(si, a, b)}
            for vi, row in enumerate(S):
                t, prov = render(seg, E, row)
                if dump and vi == 0:
                    print('[%s step %d] %s' % (qname(path), si + 1, t))
                rec = dict(file=path, question=qname(path), step=si + 1, version=vi + 1, card_text=t[:600])
                try:
                    p = parse_card(t)
                    v, vals = ti_value(p)
                except Exception as e:  # noqa: BLE001
                    rec.update(status='UNPARSED', reason=str(e))
                    card['unparsed'] += 1
                    recs.append(rec)
                    continue
                # which source the Result token came from
                toks = _toks(t)
                k = _tok_at(toks, p['result_pos'])
                if k is None:
                    src = dict(kind='literal')
                    card['result_literal'] = True
                else:
                    pv = prov[k]
                    if pv[0] == 'var':
                        cols = [(pv[1], pv[2])]
                    else:
                        lt = pv[2]
                        cols = VAR.findall(lt.rsplit('=', 1)[-1]) if p['combine'] is not None else VAR.findall(lt)
                    src = dict(kind=pv[0], ref=(pv[1] if pv[0] == 'expr' else pv[2]), cols=['%s[%s]' % c for c in cols])
                    if not cols:
                        card['result_literal'] = True
                    for c in cols:
                        card['result_cols'].add('%s[%s]' % c)
                    if not cols:
                        card.setdefault('result_literal_refs', set()).add('@Expression[%s]' % pv[1] if pv[0] == 'expr' else str(pv))
                shown = ti84_show(v)
                parts_shown = [ti84_show(x) for x in vals]
                card_val = p['result']
                if card_val == shown:
                    status = 'MATCH'
                elif float(card_val) == float(shown):
                    status = 'FORMAT'
                    card['format_only'] += 1
                else:
                    status = 'DIFF'
                    card['diff'] += 1
                part_note = None
                if p['parts']:
                    part_note = [dict(card=c, ti=x) for c, x in zip(p['parts'], parts_shown)]
                keys = step_keys(st, E, row)
                ok, how = grade(shown, keys, dp)
                tol = str(md.get('Tolerance') or '').strip()
                within_tol = None
                if ok is False and tol and any(kind == 'fr' for _, kind in keys):
                    d = dp if dp is not None else 4
                    entered = round_half_up(shown, d)
                    within_tol = any(abs(entered - Decimal(k)) <= Decimal(tol) for k, kind in keys if kind == 'fr')
                    how += '; Tolerance %s: student entry %s %s' % (tol, entered, 'is within it' if within_tol else 'is OUTSIDE it')
                if ok is False:
                    card['grade_fail'] += 1
                card['checked'] += 1
                rec.update(status=status, calls=[list(c) for c in p['calls']], op=p['op'], card=card_val,
                           ti=shown, ti_calls=parts_shown, card_parts=part_note, result_source=src,
                           keys=[k for k, _ in keys], dp=dp, tolerance=tol or None, grade_ok=ok,
                           within_tolerance=within_tol, grade=how)
                recs.append(rec)
            card['result_cols'] = sorted(card['result_cols'])
            card['result_literal_refs'] = sorted(card.get('result_literal_refs', ()))
            card['result_used_elsewhere'] = {c: usage(q, E, tuple(re.match(r'(\w+)\[([A-Z]+)\]', c).groups()), span)
                                             for c in card['result_cols']}
            cards.append(card)
    return recs, cards, other


def gather(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            for dp_, _, fs in os.walk(p):
                out += [os.path.join(dp_, f) for f in sorted(fs) if f.endswith('.json')]
        else:
            out.append(p)
    return out


def run(paths, dump=False):
    recs, cards, other, errors = [], [], [], []
    for f in gather(paths):
        try:
            r, c, o = check_file(f, dump)
        except Exception as e:  # noqa: BLE001
            errors.append(dict(file=f, error=str(e)))
            continue
        recs += r
        cards += c
        other += o
    return recs, cards, other, errors


def summary(recs, cards, other, errors):
    print('TI normalcdf cards: %d  versions checked: %d  DIFF: %d  FORMAT: %d  UNPARSED: %d  grading FAIL: %d'
          % (len(cards), sum(c['checked'] for c in cards), sum(c['diff'] for c in cards),
             sum(c['format_only'] for c in cards), sum(c['unparsed'] for c in cards),
             sum(c['grade_fail'] for c in cards)))
    for c in cards:
        ex = [r for r in recs if r['file'] == c['file'] and r['step'] == c['step'] and r.get('status') == 'DIFF'][:2]
        print('  %-28s step %d  versions %3d  checked %3d  diff %3d  fmt %2d  unparsed %2d  gradeFAIL %2d  Result %s%s'
              % (c['question'], c['step'], c['versions'], c['checked'], c['diff'], c['format_only'], c['unparsed'],
                 c['grade_fail'], ','.join(c['result_cols']) or '-', ' (literal)' if c['result_literal'] else ''))
        for col, use in c['result_used_elsewhere'].items():
            print('      %s also used in: %s' % (col, '; '.join(use) or 'nothing else (TI card only)'))
        for r in ex:
            print('      v%d %s%s: card %s -> TI %s' % (r['version'], 'normalcdf', tuple(r['calls'][0]),
                                                      r['card'], r['ti']) + (' (%s)' % r['op'] if r['op'] else ''))
    for r in recs:
        if r.get('status') == 'UNPARSED':
            print('  UNPARSED %s step %d v%d: %s' % (r['question'], r['step'], r['version'], r['reason']))
        elif r.get('grade_ok') is False:
            print('  GRADING FAIL %s step %d v%d: TI %s, %s' % (r['question'], r['step'], r['version'], r['ti'], r['grade']))
    for o in other:
        print('  NOT NORMALCDF (needs a SmartView reading): %s step %d %s' % (o['question'], o['step'], o['function']))
    for e in errors:
        print('  FILE ERROR %s: %s' % (e['file'], e['error']))


# ------------------------------------------------------------------ self-test
def self_test(folder=None):
    folder = folder or CH7
    rep = json.load(open(os.path.join(BUILD, 'qbchk_ch7_report.json'), encoding='utf-8'))
    sample = {r['slug']: r for r in json.load(open(os.path.join(BUILD, 'qbchk_ch7_sample.json'),
                                                   encoding='utf-8'))['rows']}
    screens = [r for r in rep if r.get('tool') == 'ti']
    recs, cards, _, _ = run([folder])
    by = {(r['question'], r['step'], r['version']): r for r in recs}
    bad = 0
    for s in screens:
        smp = sample[s['slug']]
        p = smp['inputs']
        # 1. the model, from the inputs the tool check typed
        lo, up = p['lower'], p['upper']
        v = ti84_normalcdf(bound(lo), bound(up), ev(p['mean']), ev(p['sd']))
        v = 2 * v if p.get('op') == 'TIMES2' else v
        model = ti84_show(v)
        # 2. this checker on the writer file
        key = (smp['question'].replace('BEG 4e ', ''), smp['part'], smp['version'])
        r = by.get(key)
        mine = r.get('ti') if r else None
        ok = model == s['tool_value'] and mine == s['tool_value']
        bad += not ok
        print('%s %-30s screen %-14s model %-14s checker %s' % ('ok ' if ok else 'BAD', s['slug'], s['tool_value'],
                                                                 model, mine if r else 'not found'))
    print('self-test: %d/%d SmartView screens reproduced by model and checker' % (len(screens) - bad, len(screens)))
    return bad == 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('paths', nargs='*')
    ap.add_argument('--out', default='ti84_card_check_report.json')
    ap.add_argument('--dump', action='store_true', help='print each card filled for its first version')
    ap.add_argument('--self-test', action='store_true')
    a = ap.parse_args(argv)
    if a.self_test:
        sys.exit(0 if self_test(a.paths[0] if a.paths else None) else 1)
    if not a.paths:
        ap.error('give writer files or folders')
    recs, cards, other, errors = run(a.paths, a.dump)
    json.dump(dict(cards=cards, versions=recs, not_normalcdf=other, errors=errors),
              open(a.out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    summary(recs, cards, other, errors)
    print('report: %s' % os.path.abspath(a.out))


if __name__ == '__main__':
    main()
