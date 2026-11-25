"""Desmos tool check for normal-distribution cards (BEG4 Chapter 7, 2026-11-18).

Each card says: Choose Normal distribution, enter <mean> as the mean and <sd> in the stdev box, click the
Left / Right / Inner / Outer region, enter the bound(s), read the area at full precision: <Result>.
This builds, per card and version, the same distribution in the real Desmos engine on desmos.com (the
browser pane must be VISIBLE; a hidden pane does not evaluate) and compares Desmos's area with the card's
Result and with every 100% key of that part.

    python desmos_dist.py jobs <writer files or folder>   -> desmos_dist_jobs.json, desmos_dist_run.js
        run desmos_dist_run.js with the browser javascript tool on https://www.desmos.com/calculator and
        save the returned string as desmos_dist_out.json
    python desmos_dist.py compare                          -> desmos_dist_report.json (+ tool_check rows)

Regions as Desmos computes them: Left = cdf(b), Right = 1 - cdf(b) (written cdf(b, infinity)), Inner =
cdf(a, b), Outer = 1 - cdf(a, b).

Chapter 6 shapes (2026-11-24): card classes without the qbx- prefix; 'enter the mean is <m> and the stdev is <s>';
'click the Right region and enter <b> : <Result>'; inverse cards ('click the Left region, and switch COMPUTE from
Area to Bounds ; Type the area <p> ... at full precision: <x>' -> normaldist(m,s).inversecdf(p), tested on
desmos.com 2026-11-24: 55.86600769062061 for 6.4.CQ2 v1); a typeset square-root stdev; multiple-choice keys
(dist_cards.mc_info / mc_judge: the Desmos value must round to or select the keyed choice).
"""

import html, json, os, re, sys
from decimal import Decimal as D, ROUND_HALF_UP

OUT = os.environ.get('TOOL_CHECK_OUT') or os.getcwd()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dist_cards as DC   # noqa: E402  (multiple-choice keys, Ch 6)
CARD = re.compile(r'class="(?:(?:qbx-)?pan-\w+ (?:qbx-)?p-\w+-(\w+)|(?:qbx-)?p-\w+-(\w+) (?:qbx-)?pan-\w+)"')
VAR = re.compile(r'\\variable\[\w+\]\[([A-Z]+)\]')
ATV = re.compile(r'@Variable\.\w+\[([A-Z]+)\]')


def colidx(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n - 1


def cell(row, c):
    return str(row[colidx(c)]).replace('\u2212', '-') if colidx(c) < len(row) else ''


def mathml_text(s):
    """MathML in a cell -> the characters it shows (1100/sqrt(100))."""
    s = re.sub(r'<mi>sqrt</mi>', 'sqrt', s)
    return html.unescape(re.sub(r'<[^>]+>', '', s))


def plain(latex, row):
    """A card's LaTeX value filled for one version -> the text the student types (49.6/sqrt(40))."""
    t = VAR.sub(lambda m: cell(row, m.group(1)), latex)
    for _ in range(4):
        t = re.sub(r'\\text\{([^{}]*)\}', r'\1', t)
    for _ in range(3):   # a typeset \sqrt{15(0.05)(1-0.05)} (Ch 6 6.5.CQ2) is typed as sqrt(...)
        t = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', t)
    t = re.sub(r'\\left\s*\(', '(', t)
    t = re.sub(r'\\right\s*\)', ')', t)
    t = t.replace('{,}', '').replace('{', '').replace('}', '')
    return re.sub(r'\s+', '', t)


def to_desmos(expr):
    """Typed text -> Desmos LaTeX: sqrt(...) -> \\sqrt{...}, * -> \\cdot."""
    out, i = '', 0
    while i < len(expr):
        if expr.startswith('sqrt(', i):
            j, depth = i + 5, 1
            while depth:
                depth += {'(': 1, ')': -1}.get(expr[j], 0)
                j += 1
            out += '\\sqrt{' + to_desmos(expr[i + 5:j - 1]) + '}'
            i = j
        else:
            out += '\\cdot ' if expr[i] == '*' else expr[i]
            i += 1
    return out


def keys_of(step, row):
    out = []
    for a in step.get('answers') or []:
        if (a.get('credit') or 0) >= 100 or a.get('isCorrect') in (True, 'True'):
            v = str(a.get('value') or '')
            m = VAR.fullmatch(v.strip())
            out.append(cell(row, m.group(1)) if m else v.strip())
    return [k for k in out if re.fullmatch(r'-?[\d.]+', k)]


def make_jobs(files):
    jobs, skips = [], []
    for f in files:
        q = json.load(open(f, encoding='utf-8'))
        S = ((q.get('variables') or [{}])[0] or {}).get('set') or [[]]
        E = {e['index']: e['value'] for e in q.get('expressions') or []}
        name = 'BEG 4e ' + re.sub(r'^BEG_4e_(\d+)_(\d+)_(.*?)(_elite)?_writer\.json$', r'\1.\2.\3', os.path.basename(f))
        for si, st in enumerate(q['steps']):
            s = st.get('solution') or ''
            idx = [(m.start(), m.group(1) or m.group(2)) for m in CARD.finditer(s)] + [(len(s), None)]
            for (a, tool), (b, _) in zip(idx, idx[1:]):
                if tool != 'ds':
                    continue
                seg = s[a:b]
                dp = int((st.get('metadata') or {}).get('DecimalAccuracy') or 4)
                for vi, row in enumerate(S):
                    t = ATV.sub(lambda m: mathml_text(cell(row, m.group(1))), seg)
                    t = re.sub(r'@Expression\[(\d+)\]', lambda m: '\u27e6' + plain(E[int(m.group(1))], row) + '\u27e7', t)
                    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
                    m_mean = (re.search(r'enter \u27e6([^\u27e7]+)\u27e7 as the mean', t)
                              or re.search(r'enter the mean is \u27e6([^\u27e7]+)\u27e7', t))
                    m_sd = (re.search(r'as the mean and [^\u27e6;]*?\u27e6([^\u27e7]+)\u27e7 in the stdev', t)
                            or re.search(r'as the mean and [^;]*? ([\d.]+/sqrt\([^;]*?\)) in the stdev', t)
                            or re.search(r'as the mean and ([\d.]+) as the stdev', t)
                            # Ch 6 after d320d03e: 'enter ⟦48⟧ as the mean and ⟦15⟧ as the stdev'
                            or re.search(r'as the mean and ⟦([^⟧]+)⟧ as the stdev', t)
                            # 'the stdev S T dev is' (the screen-reader twin is in the card text)
                            or re.search(r'and the stdev\b[^\u27e6;]*? is \u27e6([^\u27e7]+)\u27e7', t))
                    m_reg = re.search(r'click the (Left|Right|Inner|Outer) region and enter (?:the bounds? )?'
                                      r'\u27e6([^\u27e7]+)\u27e7(?: and \u27e6([^\u27e7]+)\u27e7)?', t)
                    m_inv = re.search(r'click the (Left) region, and switch COMPUTE from Area to Bounds ; Type the area '
                                      r'\u27e6([-\d.]+)\u27e7', t)
                    if m_inv and not m_reg:
                        m_reg = m_inv
                    m_res = (re.search(r'at full precision: \u27e6([-\d.]+)\u27e7', t)
                             # a Result with its unit (1317.47530851 points, 6.4.RD2 2026-11-24)
                             or re.search(r'at full precision: \u27e6([-\d.]+)\\unitapplication\\unit\{?[^{}\u27e7]*\}?\u27e7', t)
                             or re.search(r'region and enter [^:]*?\u27e7 ?: \u27e6([-\d.]+)\u27e7', t))
                    if not (m_mean and m_sd and m_reg and m_res):
                        skips.append((name, si + 1, vi + 1, 'card not understood: %s' % t[t.find('Choose Normal'):][:160]))
                        continue
                    j = dict(q=name, part=si + 1, v=vi + 1, mean=m_mean.group(1), sd=m_sd.group(1),
                             region=m_reg.group(1), b1=m_reg.group(2), b2=None if m_reg is m_inv else m_reg.group(3),
                             card=DC.unbrace(m_res.group(1)), keys=keys_of(st, row), dp=dp)
                    if m_reg is m_inv:
                        j['inverse'] = True
                    if DC.is_mc(st):   # Ch 6: the keyed choice, as dist_cards reads it
                        last = [m.start() for m in DC.CARD_ANY.finditer(s)][-1]
                        j['mc'] = DC.mc_info(st, E, row, DC.render(s[last:], E, row, unbraced=True))
                        j['keys'] = [c['text'] for c in j['mc']['choices'] if c['keyed']]
                    jobs.append(j)
    for j in jobs:
        dist = 'normaldist(%s,%s)' % (to_desmos(j['mean']), to_desmos(j['sd']))
        if j.get('inverse'):
            j['latex'] = '%s.inversecdf(%s)' % (dist, j['b1'])
        elif j['region'] == 'Left':
            j['latex'] = '%s.cdf(%s)' % (dist, j['b1'])
        elif j['region'] == 'Right':
            j['latex'] = '%s.cdf(%s,\\infty)' % (dist, j['b1'])
        elif j['region'] == 'Inner':
            j['latex'] = '%s.cdf(%s,%s)' % (dist, j['b1'], j['b2'])
        else:
            j['latex'] = '1-%s.cdf(%s,%s)' % (dist, j['b1'], j['b2'])
        # Desmos LaTeX names its functions with \operatorname (tested on desmos.com 2026-11-18: the bare
        # 'normaldist(..).cdf(..)' gives NaN, the operatorname form gives 0.8185946141203637 for 7.2.CQ3 v1)
        j['latex'] = j['latex'].replace('normaldist(', '\\operatorname{normaldist}(').replace('.cdf(', '.\\operatorname{cdf}(').replace(
            '.inversecdf(', '.\\operatorname{inversecdf}(')
    json.dump(jobs, open(os.path.join(OUT, 'desmos_dist_jobs.json'), 'w', encoding='utf-8'), indent=0)
    uniq = sorted({j['latex'] for j in jobs})
    js = ('(async () => { const L = %s; const out = {}; Calc.setBlank();\n'
          'const hs = L.map((l, i) => { const h = Calc.HelperExpression({latex: l}); return h; });\n'
          'for (let t = 0; t < 300; t++) { if (hs.every(h => typeof h.numericValue === "number" && !isNaN(h.numericValue))) break;'
          ' await new Promise(r => setTimeout(r, 100)); }\n'
          'L.forEach((l, i) => { out[l] = hs[i].numericValue; }); return JSON.stringify(out); })()') % json.dumps(uniq)
    open(os.path.join(OUT, 'desmos_dist_run.js'), 'w', encoding='utf-8').write(js)
    for sk in skips:
        print('SKIP', *sk)
    print(len(jobs), 'jobs,', len(uniq), 'unique Desmos calculations,', len(skips), 'skips')


def q_(v, k):
    return D(v).quantize(D(1).scaleb(-k), rounding=ROUND_HALF_UP)


def compare():
    jobs = json.load(open(os.path.join(OUT, 'desmos_dist_jobs.json'), encoding='utf-8'))
    got = json.load(open(os.path.join(OUT, 'desmos_dist_out.json'), encoding='utf-8'))
    if isinstance(got, str):
        got = json.loads(got)
    rows = []
    for j in jobs:
        v = got.get(j['latex'])
        if not isinstance(v, (int, float)):
            st = 'ERROR: Desmos gave no value'
        else:
            pl = len(j['card'].split('.')[1]) if '.' in j['card'] else 0
            card_ok = q_(repr(v), pl) == D(j['card'])
            if j.get('mc'):
                key_ok, how = DC.mc_judge(repr(v), j['mc'], not j.get('inverse'))
                j['key_check'] = how
            else:
                key_ok = any(q_(repr(v), j['dp']) == D(k) for k in j['keys'])
            st = ('same' if card_ok else 'WRONG (card %s)' % j['card']) if key_ok else 'KEY WRONG'
        rows.append(dict(question=j['q'], part=j['part'], tool='ds', version=j['v'], command=j['latex'],
                         tool_full=repr(v), card=j['card'], key=j['keys'], status=st,
                         **({'key_check': j['key_check']} if j.get('key_check') else {})))
    json.dump(rows, open(os.path.join(OUT, 'desmos_dist_report.json'), 'w', encoding='utf-8'), indent=1)
    from collections import Counter
    print(Counter(r['status'] for r in rows))
    for r in rows:
        if r['status'] != 'same':
            print(r)


if __name__ == '__main__':
    if sys.argv[1] == 'jobs':
        files = []
        for a in sys.argv[2:]:
            files += sorted(os.path.join(a, f) for f in os.listdir(a) if f.endswith('_writer.json')) if os.path.isdir(a) else [a]
        make_jobs(files)
    else:
        compare()
