#!/usr/bin/env python3
"""Recompute every numeric line of a tutor calculation, per iteration.

Added 2026-10-19 after DIS 4e 16.1.12 (BEG3 10.5 case 46) shipped a Part 1
Solution reading "s^2 = 77.221429 / 13 = 2.590" in all 50 iterations: the
formula pointed at the MEAN column instead of the sum of squared deviations,
and 77.221429 / 13 is 5.940. The key came from its own column, so no grader,
validator or answer-key scan noticed. Only arithmetic on the shown values
catches a wrong column reference.

For each expression used in a solution / Step-By-Step / hint / error
explanation that holds a chain ("a = b \\approx c", or an \\eqalign), the
variable references are filled in from each iteration row and every pair of
neighbouring fully-numeric segments is evaluated. A pair that disagrees by
more than the rounding of the numbers shown (half a unit in the last place of
each side, or 0.1 percent when both sides are expressions) is reported.
Segments with symbols left in them (s^2, \\bar{x}, n) are skipped.

    python solution_arith_check.py question.json [more.json ...]
"""
import json, math, re, sys

VAR = re.compile(r'\\variable\[([^\]]+)\]\[([A-Z]+)\]')


def _col(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n - 1


def _brace(s, i):
    d = 0
    for j in range(i, len(s)):
        if s[j] == '{':
            d += 1
        elif s[j] == '}':
            d -= 1
            if d == 0:
                return s[i + 1:j], j + 1
    raise ValueError("unbalanced")


def _tex2py(t):
    for a in ('\\left', '\\right', '\\displaystyle', '\\,', '\\;', '\\:'):
        t = t.replace(a, '')
    t = re.sub(r'(\d)\{,\}(\d)', r'\1\2', t)
    out, i = '', 0
    while i < len(t):
        if t.startswith('\\dfrac', i) or t.startswith('\\frac', i):
            i = t.index('{', i); a, i = _brace(t, i); b, i = _brace(t, i)
            out += '((' + _tex2py(a) + ')/(' + _tex2py(b) + '))'; continue
        if t.startswith('\\sqrt', i):
            i = t.index('{', i); a, i = _brace(t, i)
            out += 'sqrt(' + _tex2py(a) + ')'; continue
        if t[i] == '^':
            i += 1
            if t[i] == '{':
                a, i = _brace(t, i)
            else:
                a, i = t[i], i + 1
            out += '**(' + _tex2py(a) + ')'; continue
        if t.startswith('\\cdot', i):
            out += '*'; i += 5; continue
        if t.startswith('\\times', i):
            out += '*'; i += 6; continue
        if t[i] == '{':
            a, i = _brace(t, i); out += '(' + _tex2py(a) + ')'; continue
        out += t[i]; i += 1
    return out


def _evaluate(seg):
    s = seg.strip().rstrip('.').strip()
    if not s or s.count('{') != s.count('}'):
        return None
    if re.search(r'\\(?!dfrac|frac|sqrt|cdot|times|left|right|displaystyle)[a-zA-Z]+', s):
        return None
    p = _tex2py(s).replace('−', '-')
    p = re.sub(r'\)\s*(?=[\d(])', ')*', p)
    p = re.sub(r'(?<=\d)\s*\(', '*(', p)
    if re.search(r'[A-Za-z_]', p.replace('sqrt', '')):
        return None
    if not re.search(r'[-+*/]', p.lstrip('-( ')) and 'sqrt' not in p:
        return ('num', float(p.replace('(', '').replace(')', '').replace(' ', '')), s)
    return ('expr', eval(p, {'__builtins__': {}, 'sqrt': math.sqrt}), s)


def _value(seg):
    try:
        return _evaluate(seg)
    except Exception:
        return None


def _slack(seg):
    """How far an expression can move when each decimal it shows is off by half a unit in its
    last place (the shown values are rounded: "\\sqrt{12.666667/2}" stands for the exact
    sum of squares 12.666...). Without it a correct full-precision result on the rounding
    boundary read as wrong, and a fix to "make the line evaluate" put a wrong value in its
    place (DIS 4e 10.3.Bonus3 v10 s = 2.516611, 2026-11-17)."""
    try:
        s = seg.strip().rstrip('.').strip()
        p = _tex2py(s).replace('\u2212', '-')
        p = re.sub(r'\)\s*(?=[\d(])', ')*', p)
        p = re.sub(r'(?<=\d)\s*\(', '*(', p)
        env = {'__builtins__': {}, 'sqrt': math.sqrt}
        base = eval(p, env)
        tot = 0.0
        for m in re.finditer(r'(?<![\w.])\d+\.(\d+)', p):
            h = 0.5 * 10 ** -len(m.group(1))
            q = p[:m.start()] + repr(float(m.group(0)) + h) + p[m.end():]
            tot += abs(eval(q, env) - base)
        return tot
    except Exception:
        return 0.0


def _places(s):
    # U+2212 is how the bank writes a negative; without this, "−0.17" had no
    # decimal places and fell to a 0.1% tolerance (6.2.RD1, 2026-10-28)
    s = s.replace('−', '-')
    m = re.fullmatch(r'\s*-?\(?\s*-?\d+(?:\.(\d+))?\s*\)?\s*', re.sub(r'[{}]', '', s.replace('{,}', '')))
    return len(m.group(1) or '') if m else None


def _split0(line):
    out, cur, d, i = [], '', 0, 0
    while i < len(line):
        c = line[i]
        if c in '({[':
            d += 1
        elif c in ')}]':
            d -= 1
        if d == 0 and c == '=':
            out += [cur, '=']; cur = ''; i += 1; continue
        if d == 0 and line.startswith('\\approx', i):
            out += [cur, '\\approx']; cur = ''; i += 7; continue
        cur += c; i += 1
    out.append(cur)
    return out


def chain_problems(latex, row):
    """[(left, relation, right, left value, right value)] that do not agree."""
    v = VAR.sub(lambda m: '{' + (str(row[_col(m.group(2))]).strip() if _col(m.group(2)) < len(row) else '?') + '}', latex)
    v = re.sub(r'<br\s*/?>', '', v).replace('&amp;', '').replace('&', '').strip()
    k = v.find('\\eqalign')
    if k >= 0:
        try:
            v, _ = _brace(v, v.index('{', k))
        except Exception:
            return []
    segs, rels = [], []
    breaks = set()          # segment positions where a new calculation starts (no comparison across them)
    for line in re.split(r'\\\\(?:\[[^\]]*\])?', v):
        parts = [p for p in _split0(line) if p in ('=', '\\approx') or p.strip()]
        # a row with its own left side ("1.17/3.28 approx 0.36 \\ 1.17/3.56 approx 0.33") is a new
        # calculation, unless it restates an earlier left side ("p-hat approx 0.200" under
        # "p-hat = 569/2845"), which continues the chain (3.2.TH5, 2026-12-16)
        if segs and parts and parts[0] not in ('=', '\\approx'):
            if any(parts[0].strip() == s.strip() for s in segs) and _value(parts[0]) is None:
                parts = parts[1:]
            else:
                breaks.add(len(segs))
                rels.append('|')      # keeps rels[i] in step with the pair (i, i+1)
        for p in parts:
            if p in ('=', '\\approx'):
                rels.append(p)
            else:
                segs.append(p)
    vals = [_value(s) for s in segs]
    # A minimum sample size rounds UP: "n = ... \approx 1067.111111 \approx 1068"
    # is right (BEG3 Example 8.4.5 writes it so), and read as rounding it is
    # 0.89 off. Accepted ONLY on a line whose left-hand side is the bare "n"
    # and only when the next value is exactly the ceiling of the one before
    # it -- any other step on such a line is still checked (8.4.CQ3,
    # 2026-10-30).
    n_line = bool(segs) and re.fullmatch(r'\s*n\s*', segs[0]) is not None
    bad = []
    for i in range(len(vals) - 1):
        a, b = vals[i], vals[i + 1]
        if not a or not b or (i + 1) in breaks:
            continue
        x, y = a[1], b[1]
        if (n_line and b[0] == 'num' and y == int(y) and x > 0
                and y == math.ceil(x - 1e-9)):
            continue
        da, db = _places(a[2]), _places(b[2])
        tol = 1e-9 + (0.5 * 10 ** -db if db is not None else 0) + (0.5 * 10 ** -da if da is not None else 0)
        if a[0] == 'expr' and (b[0] == 'expr' or db is None):
            tol = max(tol, 1e-3 * abs(x))
        if a[0] == 'expr':
            tol += _slack(a[2])
        if b[0] == 'expr':
            tol += _slack(b[2])
        if abs(x - y) > tol * 1.0001 + 1e-12:
            bad.append((a[2].strip()[:70], rels[i] if i < len(rels) else '=', b[2].strip()[:70], x, y))
    return bad


def _rounded_input(text):
    """A number shown to six or more places whose last digit is not 0: a value already rounded."""
    return re.search(r'(?<![\d.])\d+\.\d{5,}[1-9](?!\d)', text) is not None


def _judge(segs, rels):
    """[(left, relation, right, x, y, problem, relation index)] for a chain of segments and relations."""
    if len(rels) != len(segs) - 1:
        return []
    n_line = bool(segs) and re.fullmatch(r'\s*n\s*', segs[0]) is not None
    vals = [_value(x) for x in segs]
    # a restated symbol (p-hat on the next line) carries the value of the segment before it
    for i in range(1, len(vals)):
        if vals[i] is None and segs[i].strip() and any(segs[i].strip() == segs[j].strip() for j in range(i)):
            if vals[i - 1] is not None:
                vals[i] = vals[i - 1]
    # an expression is exact when none of its inputs is a rounded value, or when it equals, exactly, an exact
    # expression before it (6.630625 = 2.575^2 is exact because the line above shows 2.575^2)
    exact_src = [v is not None and v[0] == 'expr' and not _rounded_input(s) for v, s in zip(vals, segs)]
    for i in range(1, len(vals)):
        if (not exact_src[i] and vals[i] and vals[i][0] == 'expr' and exact_src[i - 1] and vals[i - 1]
                and abs(vals[i][1] - vals[i - 1][1]) <= 1e-11 * max(1.0, abs(vals[i][1]))):
            exact_src[i] = True
    out = []
    for i in range(len(vals) - 1):
        a, b = vals[i], vals[i + 1]
        if not a or not b or a[0] != 'expr':
            continue
        x, y = a[1], b[1]
        if n_line and b[0] == 'num' and y == int(y) and y == math.ceil(x - 1e-9):
            continue
        exact = abs(x - y) <= 1e-11 * max(1e-4, abs(y))   # small variances (0.0000188...) too: BEG 4e 9.5.RD1, 2026-12-28
        rel = rels[i]
        if b[0] == 'num':
            if rel == '=' and not exact:
                out.append((a[2].strip()[:70], '=', b[2].strip()[:70], x, y, "uses '=' before a rounded value", i))
            elif rel == '\\approx' and exact and exact_src[i]:
                out.append((a[2].strip()[:70], '\\approx', b[2].strip()[:70], x, y, "uses approx before an exact value", i))
        elif b[0] == 'expr' and rel == '\\approx' and exact and exact_src[i]:
            out.append((a[2].strip()[:70], '\\approx', b[2].strip()[:70], x, y, "uses approx between two exact forms", i))
    return out


def _chain(latex, row):
    def fill(m):
        c = str(row[_col(m.group(2))]).strip() if _col(m.group(2)) < len(row) else '?'
        return ' ' + c + ' ' if c in ('=', '\u2248') else '{' + c + '}'   # a per-version sign cell is a relation
    v = VAR.sub(fill, latex)
    v = re.sub(r'\\worknote\{.*?\}\}|\\quad', ' ', v)     # side notes ("Rounded to three decimal places")
    v = re.sub(r'<br\s*/?>', '', v).replace('&amp;', '').replace('&', '').replace('\u2248', '\\approx ').strip()
    k = v.find('\\eqalign')
    if k >= 0:
        try:
            v, _ = _brace(v, v.index('{', k))
        except Exception:
            return [], []
    segs, rels = [], []
    for line in re.split(r'\\\\(?:\[[^\]]*\])?', v):
        parts = [p for p in _split0(line) if p in ('=', '\\approx') or p.strip()]
        # a line that restates the left side ("p-hat approx 0.200" under "p-hat = 569/2845") continues the chain
        if parts and parts[0] not in ('=', '\\approx') and segs and _value(parts[0]) is None \
                and any(parts[0].strip() == s.strip() for s in segs):
            parts = parts[1:]
        for p in parts:
            if p in ('=', '\\approx'):
                rels.append(p)
            else:
                segs.append(p)
    return segs, rels


def sign_problems(latex, row):
    """[(left, relation, right, left value, right value, problem, relation index)]: '=' before a rounded value,
    approx before an exact one (or between two exact forms of the same number)."""
    segs, rels = _chain(latex, row)
    return _judge(segs, rels)


_MO = {'\u22c5': '*', '\u00d7': '*', '\u00b7': '*', '\u2212': '-', '-': '-', '+': '+', '(': '(', ')': ')', '/': '/'}


def _mml_lin(el):
    """A MathML element as a LaTeX-like string _value can read; relations become '=' / '\\approx'."""
    tag = el.tag.split('}')[-1]
    kids = list(el)
    txt = (el.text or '').strip()
    if tag == 'mn':
        return txt
    if tag == 'mo':
        t = txt.replace('&#x2248;', '\u2248')
        if t in ('=',):
            return ' = '
        if t == '\u2248':
            return ' \\approx '
        return _MO.get(t, ' \\sym ')
    if tag in ('mi', 'mtext', 'ms'):
        return ' \\sym ' if txt else ''
    if tag == 'mfrac' and len(kids) == 2:
        return '\\dfrac{' + _mml_lin(kids[0]) + '}{' + _mml_lin(kids[1]) + '}'
    if tag == 'msqrt':
        return '\\sqrt{' + ''.join(_mml_lin(k) for k in kids) + '}'
    if tag == 'msup' and len(kids) == 2:
        return '{' + _mml_lin(kids[0]) + '}^{' + _mml_lin(kids[1]) + '}'
    if tag in ('msub', 'mover', 'munder', 'msubsup', 'mtable', 'mtr', 'mtd'):
        return ' \\sym '
    return ''.join(_mml_lin(k) for k in kids)


def cell_sign_problems(cell):
    """Problems in the MathML calculations a cell holds (each <math> on its own)."""
    import xml.etree.ElementTree as ET
    out = []
    for k, m in enumerate(re.finditer(r'<math\b.*?</math>', str(cell), flags=re.S)):
        x = re.sub(r'xmlns="[^"]*"|<!--.*?-->', '', m.group(0), flags=re.S).replace('&#x2248;', '\u2248')
        x = re.sub(r'&#x([0-9A-Fa-f]+);', lambda h: chr(int(h.group(1), 16)), x).replace('&nbsp;', ' ')
        try:
            root = ET.fromstring(re.sub(r'&(?!amp;|lt;|gt;|quot;|#)', '&amp;', x))
        except ET.ParseError:
            continue
        lin = _mml_lin(root)
        if '=' not in lin and 'approx' not in lin:
            continue
        segs, rels = [], []
        for p in _split0(lin):
            if p in ('=', '\\approx'):
                rels.append(p)
            elif p.strip():
                segs.append(p)
        segs = [sg if '\\sym' not in sg else 'SYM' for sg in segs]
        for pr in _judge(segs, [r.strip() for r in rels]):
            out.append((k,) + pr)
    return out


def check_signs(q):
    """[(expression index, problem, versions (1-based), first example)] for = / approx, per version."""
    ex = {e.get('index'): str(e.get('value', '')) for e in q.get('expressions') or [] if isinstance(e, dict)}
    rows = []
    for var in q.get('variables') or []:
        if isinstance(var, dict) and var.get('set'):
            rows = var['set']; break
    if not rows:
        rows = [[]]
    blob = json.dumps([q.get('questionHeader'), q.get('questionStatement'), q.get('steps')])
    used = {int(m) for m in re.findall(r'@Expression\[(\d+)\]', blob)}
    out = {}
    for i in sorted(used):
        v = ex.get(i, '')
        if '=' not in v and 'approx' not in v:
            continue
        for it, row in enumerate(rows, 1):
            for a, rel, b, x, y, prob, _ri in sign_problems(v, row):
                key = (i, prob)
                if key not in out:
                    out[key] = ([], (a, rel, b, x, y))
                if it not in out[key][0]:
                    out[key][0].append(it)
    # calculations a version's cells hold as their own MathML (shown through @Variable in the text)
    shown = set(re.findall(r'@Variable\.\w+\[([A-Z]+)\]', blob))
    for c in sorted(shown):
        ci = _col(c)
        for it, row in enumerate(rows, 1):
            if ci < len(row) and '<math' in str(row[ci]):
                for k, a, rel, b, x, y, prob, _ri in cell_sign_problems(row[ci]):
                    key = ('cell ' + c, prob)
                    if key not in out:
                        out[key] = ([], (a, rel, b, x, y))
                    if it not in out[key][0]:
                        out[key][0].append(it)
    return [(i, prob, its, ex1) for (i, prob), (its, ex1) in out.items()]


def check_question(q):
    """[(expression index, iterations off, iterations, first iteration, problem)]."""
    ex = {e.get('index'): str(e.get('value', '')) for e in q.get('expressions') or [] if isinstance(e, dict)}
    rows = []
    for var in q.get('variables') or []:
        if isinstance(var, dict) and var.get('set'):
            rows = var['set']; break
    if not rows:
        rows = [[]]
    used = set()
    for s in q.get('steps') or []:
        blob = json.dumps({k: s.get(k) for k in ('solution', 'stepByStep', 'hint', 'explainError')})
        used |= {int(m) for m in re.findall(r'@Expression\[(\d+)\]', blob)}
    out = []
    for i in sorted(used):
        v = ex.get(i, '')
        if '=' not in v and 'approx' not in v:
            continue
        hits = []
        for it, row in enumerate(rows, 1):
            p = chain_problems(v, row)
            if p:
                hits.append((it, p[0]))
        if hits:
            out.append((i, len(hits), len(rows), hits[0][0], hits[0][1]))
    return out


def main(paths):
    n = 0
    for path in paths:
        q = json.load(open(path, encoding='utf-8-sig'))
        q = q[0] if isinstance(q, list) else q
        for i, k, of, it, (a, rel, b, x, y) in check_question(q):
            n += 1
            print(f"{path}: @Expression[{i}] -- {k} of {of} iterations: '{a}' {rel} '{b}' "
                  f"evaluates to {x:.6g}, not {y:.6g} (first: iteration {it})")
    return 1 if n else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
