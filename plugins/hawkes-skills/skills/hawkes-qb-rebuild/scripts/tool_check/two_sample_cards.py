"""Tool check for two-sample t cards (BEG4 9.2, 2026-12-05): Excel, R and SPSS, headless, every version.

Shapes ci_cards.py SKIPs ("card states no Result value"):
  * pooled interval chain: Excel "<v> in B1 ... In B7 type =T.INV.2T(..)" ... "for the lower and upper limits: a and b";
    R "x1<-..; ..." then Type sp / tc / E / c(..) : "R returns a and b"; SPSS Compute Variable chain sp2, E, L, U,
    "read L and U in Data View: a and b".
  * Welch critical-t card: Excel "0.95 , in B1 ... df in B2; In B3 type =T.INV.2T(1-B1,B2) : value";
    R "qt(0.975, df) : R returns value"; SPSS "enter t as the Target Variable; ... IDF.T(..) ... read t: value".

Usage (from an empty output folder, or set TOOL_CHECK_OUT):
  python two_sample_cards.py jobs <writer file>=<block>:<step>:<key spec> ...
      key spec  "cols:19,20"  the tool's last values must round to these set columns (interval endpoints)
                "times:20"    the tool's value times this set column must round to one of the step's 100% keys
  python two_sample_cards.py excel
  python two_sample_cards.py r            (R bundled with SPSS)
  statisticspython3.bat two_sample_cards.py spss
  python two_sample_cards.py compare      -> two_sample_report.json + a printed table
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.environ.get('TOOL_CHECK_OUT', os.getcwd())
RSCRIPT = r'C:\Program Files\IBM\SPSS Statistics\R\bin\Rscript.exe'
TOK = re.compile(r'⟦([^⟧]*)⟧')
NUM = re.compile(r'^-?\d+(?:\.\d+)?$')


def clean(tok):
    t = tok.replace('\\mmlToken{mtext}{^}', '^').replace('\\lt', '<').replace('\\gt', '>')
    t = re.sub(r'\\[:,; ]', ' ', t)
    t = t.replace('\\', '')
    return re.sub(r'\s+', ' ', t).strip()


def card_values(text, marker):
    """Numbers stated after the last `marker` (': ', 'returns', 'Data View:')."""
    i = text.rfind(marker)
    return [clean(x) for x in TOK.findall(text[i:])] if i >= 0 else []


def panel(sol, blk, tool):
    m = re.search(r'<div[^>]*class="[^"]*qbx-p-%s-%s\b' % (blk, tool), sol)
    if not m:
        return None
    seg = sol[m.start():]
    nxt = re.search(r'<div[^>]*class="[^"]*qbx-p-%s-' % blk, seg[10:])
    return seg[:nxt.start() + 10] if nxt else seg


def make_jobs(specs):
    import dist_cards as dc
    jobs, skips = [], []
    for spec in specs:
        f, rest = spec.split('=', 1)
        blk, step, key = rest.split(':', 2)
        q = json.load(open(f, encoding='utf-8'))
        E = {e['index']: e['value'] for e in q['expressions']}
        st = q['steps'][int(step)]
        kind, cols = key.split(':')
        cols = [int(c) for c in cols.split(',')]
        for v, row in enumerate(q['variables'][0]['set'], 1):
            keys = dc.step_keys(st, row)[0]
            base = dict(q=os.path.basename(f), part=int(step) + 1, block=blk, v=v, kind=kind,
                        key=[row[c] for c in cols] if kind == 'cols' else keys,
                        mult=float(row[cols[0]]) if kind == 'times' else None)
            for tool in ('xl', 'r', 'sp'):
                seg = panel(st['solution'], blk, tool)
                if seg is None:
                    skips.append(dict(base, tool=tool, reason='no panel'))
                    continue
                t = dc.render(seg, E, row, unbraced=True)
                j = dict(base, tool=tool)
                if tool == 'xl':
                    j['cells'] = [(c, clean(x)) for x, c in re.findall(r'⟦([^⟧]+)⟧ ?,? in (B\d+)', t)]
                    j['formulas'] = [(c, clean(x)) for c, x in re.findall(r'[Ii]n (B\d+) type ⟦(=[^⟧]+)⟧', t)]
                    j['card'] = card_values(t, ': ')
                    j['widen'] = 'widen column' in t
                elif tool == 'r':
                    j['cmds'] = [clean(x) for x in re.findall(r'[Tt]ype ⟦([^⟧]+)⟧', t)]
                    j['card'] = card_values(t, 'returns')
                else:
                    found = []
                    for p in (r'enter (\w+) as the Target Variable[^⟦]*⟦([^⟧]+)⟧', r'Target Variable (\w+)\b[^⟦]*⟦([^⟧]+)⟧',
                              r'Compute (\w+) with ⟦([^⟧]+)⟧', r'and (\w+) with ⟦([^⟧]+)⟧'):
                        found += [(m.start(2), m.group(1), clean(m.group(2))) for m in re.finditer(p, t)]
                    seen, comp = set(), []
                    for pos, name, ex in sorted(found):
                        if pos not in seen:
                            seen.add(pos)
                            comp.append((name, ex))
                    j['computes'] = comp
                    m = re.search(r'read ((?:\w+ and )?\w+) in Data View', t)
                    j['read'] = m.group(1).split(' and ') if m else [comp[-1][0]]
                    j['decimals_step'] = 'Decimals' in t
                    j['card'] = card_values(t, ': ')
                if not j['card'] or not all(NUM.match(x) for x in j['card']):
                    skips.append(dict(base, tool=tool, reason='card values not read: %r' % j['card']))
                    continue
                jobs.append(j)
    json.dump(dict(jobs=jobs, skips=skips), open(os.path.join(OUT, 'two_sample_jobs.json'), 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    print(len(jobs), 'jobs;', len(skips), 'skips')
    for s in skips:
        print('SKIP', s['q'], 'part', s['part'], s['tool'], 'v%d' % s['v'], s['reason'])


def load(tool):
    return [j for j in json.load(open(os.path.join(OUT, 'two_sample_jobs.json'), encoding='utf-8'))['jobs']
            if j['tool'] == tool]


def run_excel():
    import win32com.client as W
    xl = W.DispatchEx('Excel.Application')
    xl.Visible = False
    xl.DisplayAlerts = False
    wb = xl.Workbooks.Add()
    ws = wb.Worksheets(1)
    res = []
    try:
        for j in load('xl'):
            ws.Cells.Clear()
            ws.Columns.ColumnWidth = ws.StandardWidth
            for c, v in j['cells']:
                ws.Range(c).Value = float(v)
            fulls, shown = [], []
            for c, f in j['formulas']:
                ws.Range(c).Formula2 = f
            for c, f in j['formulas']:
                fulls.append(ws.Range(c).Value)
                shown.append(ws.Range(c).Text.strip())
            n = len(j['card'])
            res.append(dict(j, fulls=fulls[-n:], shown=shown[-n:], version=xl.Version))
    finally:
        wb.Close(False)
        xl.Quit()
    json.dump(res, open(os.path.join(OUT, 'two_sample_excel.json'), 'w', encoding='utf-8'), indent=0)
    print('excel', len(res), 'jobs')


def run_r():
    jobs = load('r')
    lines = []
    for k, j in enumerate(jobs):
        lines.append('local({')
        lines += j['cmds'][:-1]
        lines.append('.v <- (%s); cat("J%d", format(.v, digits=15), "\\n")' % (j['cmds'][-1], k))
        lines.append('.s <- capture.output(print(%s)); cat("S%d", .s, "\\n")' % (j['cmds'][-1], k))
        lines.append('})')
    src = os.path.join(OUT, 'two_sample_r.R')
    open(src, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    out = subprocess.run([RSCRIPT, src], capture_output=True, text=True)
    full, shown = {}, {}
    for ln in out.stdout.splitlines():
        m = re.match(r'([JS])(\d+) (.*)', ln)
        if m:
            (full if m.group(1) == 'J' else shown)[int(m.group(2))] = m.group(3)
    res = []
    for k, j in enumerate(jobs):
        fl = [float(x) for x in full.get(k, '').split()]
        sh = re.sub(r'\[\d+\]', ' ', shown.get(k, '')).split()
        res.append(dict(j, fulls=fl, shown=sh))
    json.dump(res, open(os.path.join(OUT, 'two_sample_r.json'), 'w', encoding='utf-8'), indent=0)
    print('r', len(res), 'jobs', out.stderr.strip()[:300])


def run_spss():
    import spss
    res = []
    for j in load('sp'):
        spss.Submit(['NEW FILE.', 'DATA LIST FREE / v.', 'BEGIN DATA', '1', 'END DATA.'] +
                    ['COMPUTE %s = %s.' % (n, e) for n, e in j['computes']] + ['EXECUTE.'])
        names = [spss.GetVariableName(i).lower() for i in range(spss.GetVariableCount())]
        idx = [names.index(r.lower()) for r in j['read']]
        cur = spss.Cursor(idx)
        row = cur.fetchone()
        cur.close()
        fmts = [spss.GetVariableFormat(i) for i in idx]
        res.append(dict(j, fulls=list(row), formats=fmts))
    json.dump(res, open(os.path.join(OUT, 'two_sample_spss.json'), 'w', encoding='utf-8'), indent=0)
    print('spss', len(res), 'jobs')


def dp(s):
    return len(s.split('.')[1]) if '.' in s else 0


def rnd(x, k):
    from decimal import Decimal, ROUND_HALF_UP
    return str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP))


def compare():
    names = dict(xl='Excel', r='R', sp='SPSS')
    rows = []
    for tool, fn in (('xl', 'two_sample_excel.json'), ('r', 'two_sample_r.json'), ('sp', 'two_sample_spss.json')):
        p = os.path.join(OUT, fn)
        if not os.path.exists(p):
            continue
        for j in json.load(open(p, encoding='utf-8')):
            fulls = j['fulls']
            same = len(fulls) == len(j['card']) and all(rnd(f, dp(c)) == c for f, c in zip(fulls, j['card']))
            note = ''
            if tool == 'xl' and not j.get('widen'):
                if any(s != c and s.rstrip('0') == c.rstrip('0') for s, c in zip(j['shown'], j['card'])):
                    note = 'Excel shows %s at default width (trailing zero)' % j['shown']
                elif any(s != c for s, c in zip(j['shown'], j['card'])):
                    note = 'Excel shows %s at default width' % j['shown']
            if tool == 'sp':
                fd = [int(m.group(1)) for m in (re.search(r'\.(\d+)$', f) for f in j['formats']) if m]
                if fd and any(d < dp(c) for d, c in zip(fd, j['card'])) and not j['decimals_step']:
                    note = 'Data View shows %s (format %s); the card gives %s and has no Decimals step' % (
                        [rnd(f, fd[0]) for f in fulls], j['formats'][0], j['card'])
            if j['kind'] == 'cols':
                kd = dp(j['key'][0])
                got = [rnd(f, kd) for f in fulls]
                key_ok = got == j['key']
                key_txt = 'tool %s vs key %s' % (got, j['key'])
            else:
                kd = dp(j['key'][0])
                got = rnd(fulls[0] * j['mult'], kd)
                key_ok = got == j['key'][0]
                key_txt = 'tool t x SE = %s, technology key %s (all 100%% keys %s)' % (got, j['key'][0], j['key'])
            rows.append(dict(question=j['q'], part=j['part'], tool=names[tool], version=j['v'],
                             status='same' if same else 'DIFFERS', value=fulls, card_value=j['card'],
                             key=j['key'], key_check='KEY' if key_ok else 'KEY WRONG', key_detail=key_txt, note=note))
    json.dump(rows, open(os.path.join(OUT, 'two_sample_report.json'), 'w', encoding='utf-8'), indent=1)
    for r in rows:
        print('%s P%d %-5s v%-2d %-7s %-9s %s %s' % (r['question'], r['part'], r['tool'], r['version'], r['status'],
                                                     r['key_check'], r['key_detail'], r['note']))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'jobs':
        make_jobs(sys.argv[2:])
    elif mode == 'excel':
        run_excel()
    elif mode == 'r':
        run_r()
    elif mode == 'spss':
        run_spss()
    elif mode == 'compare':
        compare()
