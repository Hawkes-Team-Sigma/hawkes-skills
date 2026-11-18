"""Tool check for distribution cards (BEG4 5.3 Poisson TB7-16, 6.2.CQ2 normal area between; 2026-11-18).

panels.py reads the 8.5 interval cards only. This reads any card set marked
class="(qbx-)p-<set>-<tool> (qbx-)pan-<set>" and, for Excel, R and SPSS, takes the card's own command
(the formula / expression the card tells the student to type), fills in each version's cells, runs it in
the real tool, and compares the tool's value with the card's Result cell and with the key.

  python dist_cards.py jobs  <writer files...>      -> dist_jobs.json   (what to run)
  python dist_cards.py excel                        -> dist_excel.json  (Excel via COM, hidden)
  "<SPSS>/Rscript.exe" dist_r.R  (written by 'jobs') -> dist_r.txt
  statisticspython3.bat dist_cards.py spss          -> dist_spss.json   (SPSS batch Python)
  python dist_cards.py compare <writer folder>      -> dist_report.json + tool_check rows

Run in an empty output folder. Results: same (the tool shows the card's value), rounded (the card gives the
tool's value rounded), WRONG (the card's value is not the tool's value), and KEY / KEY WRONG (the tool's
value rounds / does not round to the answer key at the step's decimal places).
"""
import html, json, os, re, sys
from decimal import Decimal as D, ROUND_HALF_UP

OUT = os.environ.get('TOOL_CHECK_OUT') or os.getcwd()
CARD = re.compile(r'class="(?:qbx-)?p-\w+-(\w+) (?:qbx-)?pan-\w+"')
VAR = re.compile(r'\\variable\[\w+\]\[([A-Z]+)\]')


def colidx(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n - 1


def cards(q):
    E = {e['index']: e['value'] for e in q['expressions']}
    s = q['steps'][0]['solution']
    idx = [(m.start(), m.group(1)) for m in CARD.finditer(s)] + [(len(s), None)]
    out = {}
    for (a, tool), (b, _) in zip(idx, idx[1:]):
        seg = s[a:b]
        exprs = [E[int(i)] for i in re.findall(r'@Expression\[(\d+)\]', seg)]
        text = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'@Expression\[(\d+)\]', lambda m: ' \u27e6%s\u27e7 ' % m.group(1), seg)))
        out[tool] = (exprs, re.sub(r'\s+', ' ', text), seg)
    return E, out


def plain(latex):
    """LaTeX of a typed command -> the characters the student types (cells left as {COL})."""
    t = VAR.sub(lambda m: '{%s}' % m.group(1), latex)
    for _ in range(4):
        t = re.sub(r'\\text\{([^{}]*)\}', r'\1', t)
    t = t.replace('\\left(', '(').replace('\\right)', ')').replace('\\left (', '(').replace('\\right )', ')')
    t = t.replace('\\ ', '').replace('\\,', '')
    return re.sub(r'\s+', '', t)


def fill(t, row):
    return re.sub(r'\{([A-Z]+)\}', lambda m: str(row[colidx(m.group(1))]).replace('\u2212', '-'), t)


def result_col(seg, E):
    """The card's Result cell: the bare variable after the last 'Read ...' / 'read p ...' / 'Subtract ...'."""
    cut = max([m.start() for m in re.finditer(r'\b[Rr]ead\b|Subtract the second', seg)] or [0])
    for i in re.findall(r'@Expression\[(\d+)\]', seg[cut:]):
        m = re.fullmatch(r'\s*\\variable\[\w+\]\[([A-Z]+)\]\s*', E[int(i)])
        if m:
            return m.group(1)
    return None


def key_col(q):
    a = [x for x in q['steps'][0]['answers'] if x.get('isCorrect')][0]
    return VAR.search(a['value']).group(1), int(q['steps'][0]['metadata'].get('DecimalAccuracy', 4))


def make_jobs(files):
    jobs = []
    for f in files:
        q = json.load(open(f, encoding='utf-8'))
        S = q['variables'][0]['set']
        E, C = cards(q)
        kc, dp = key_col(q)
        name = os.path.basename(f).replace('_writer.json', '')
        for tool in ('xl', 'r', 'sp'):
            if tool not in C:
                continue
            exprs, text, seg = C[tool]
            rc = result_col(seg, E)
            cmds = [plain(e) for e in exprs]
            if tool == 'xl':
                cmd = [c for c in cmds if c.startswith('=') and '{' in c]
            elif tool == 'r':
                cmd = [c for c in cmds if re.search(r'(pois|norm)\(', c)]
            else:
                cmd = [c for c in cmds if re.search(r'(CDF|PDF)\.\w+\(', c) and '?' not in c]
                if not cmd:   # only the ?-template: build it from "the first ? is .. the mean, lambda = .."
                    fn = re.search(r'((?:CDF|PDF)\.\w+)\(\?,\?\)', ''.join(cmds)).group(1)
                    a1 = VAR.search(exprs[[i for i, c in enumerate(cmds) if '?' in c][0] + 1]).group(1)
                    lam = VAR.search([e for e in exprs if e.startswith('\\lambda')][0]).group(1)
                    cmd = ['%s({%s},{%s})' % (fn, a1, lam)]
                if cmd and cmd[-1].startswith('CDF.NORMAL(z,'):   # two rows: upper first, then lower, then subtract
                    rows = re.findall(r'row 1 is \u27e6(\d+)\u27e7 and row 2 is \u27e6(\d+)\u27e7', text)[0]
                    r1, r2 = (VAR.search(E[int(i)]).group(1) for i in rows)
                    cmd = [cmd[-1].replace('(z,', '({%s},' % r1), cmd[-1].replace('(z,', '({%s},' % r2), 'SUBTRACT6']
            if not cmd or rc is None:
                print('SKIP', name, tool, cmds[:3], rc)
                continue
            if tool != 'sp' or cmd[-1] != 'SUBTRACT6':
                cmd = cmd[-1:]
            for i, row in enumerate(S):
                jobs.append(dict(q=name, tool=tool, v=i + 1, cmd=[fill(c, row) for c in cmd],
                                 card=row[colidx(rc)], card_col=rc, key=row[colidx(kc)], dp=dp))
    json.dump(jobs, open(os.path.join(OUT, 'dist_jobs.json'), 'w'), indent=0)
    rj = [j for j in jobs if j['tool'] == 'r']
    with open(os.path.join(OUT, 'dist_r.R'), 'w') as fh:
        # full value at 15 digits; the shown value as the console prints it at R's default (7 significant digits)
        for k, j in enumerate(rj):
            fh.write('cat(%d, format(%s, digits=15), "|", capture.output(print(%s)), "\\n")\n' % (k, j['cmd'][0], j['cmd'][0]))
    print(len(jobs), 'jobs:', {t: sum(j['tool'] == t for j in jobs) for t in ('xl', 'r', 'sp')})


def run_excel():
    import win32com.client as W
    jobs = json.load(open(os.path.join(OUT, 'dist_jobs.json')))
    xl = W.DispatchEx('Excel.Application')
    xl.Visible = False
    xl.DisplayAlerts = False
    wb = xl.Workbooks.Add()
    ws = wb.Worksheets(1)
    res = []
    try:
        for j in [j for j in jobs if j['tool'] == 'xl']:
            ws.Range('D1').Formula2 = j['cmd'][0]
            res.append(dict(j, full=repr(ws.Range('D1').Value), shown=ws.Range('D1').Text.strip()))
    finally:
        wb.Close(False)
        xl.Quit()
    json.dump(res, open(os.path.join(OUT, 'dist_excel.json'), 'w'), indent=0)
    print('excel', len(res))


def run_spss():
    import spss
    jobs = [j for j in json.load(open(os.path.join(OUT, 'dist_jobs.json'))) if j['tool'] == 'sp']
    exprs = []
    for j in jobs:
        exprs += [c for c in j['cmd'] if c != 'SUBTRACT6']
    spss.Submit(['NEW FILE.', 'INPUT PROGRAM.', 'COMPUTE v = 1.', 'END CASE.', 'END FILE.', 'END INPUT PROGRAM.', 'EXECUTE.'])
    spss.Submit(['COMPUTE x%d = %s.' % (k, e) for k, e in enumerate(exprs)] + ['EXECUTE.'])
    cur = spss.Cursor()
    row = cur.fetchone()
    cur.close()
    vals = list(row[1:])
    res, k = [], 0
    for j in jobs:
        n = len([c for c in j['cmd'] if c != 'SUBTRACT6'])
        got = vals[k:k + n]
        k += n
        if j['cmd'][-1] == 'SUBTRACT6':   # what the card has the student do: two values shown at 6 places, subtracted
            q6 = [D(repr(v)).quantize(D('0.000001'), ROUND_HALF_UP) for v in got]
            res.append(dict(j, full=repr(got[0] - got[1]), shown=str(q6[0] - q6[1]), parts=[repr(v) for v in got]))
        else:
            res.append(dict(j, full=repr(got[0]), shown=None))
    json.dump(res, open(os.path.join(OUT, 'dist_spss.json'), 'w'), indent=0)
    print('spss', len(res))


def places(x):
    return len(x.split('.')[1]) if '.' in x else 0


def q(v, k):
    return D(v).quantize(D(1).scaleb(-k), rounding=ROUND_HALF_UP)


def judge(card, full, shown):
    """same: the tool shows the card's value; rounded: the card gives the tool's value rounded;
    narrow: the card's value IS the tool's value, but at the tool's default display (Excel's default column
    width) fewer digits show than the card gives (cosmetic, as run_excel.py); WRONG: the card's value is not
    the tool's value at the card's places."""
    card = card.strip()
    if shown not in (None, '') and shown == card:
        return 'same'
    if q(D(full), places(card)) != D(card):
        return 'WRONG'
    if shown in (None, '') or places(shown) >= places(card):
        return 'rounded' if shown not in (None, '') and places(shown) > places(card) else 'same'
    return 'narrow'


def compare():
    rows = []
    for fn in ('dist_excel.json', 'dist_spss.json'):
        p = os.path.join(OUT, fn)
        if os.path.exists(p):
            rows += json.load(open(p))
    rp = os.path.join(OUT, 'dist_r.txt')
    if os.path.exists(rp):
        rj = [j for j in json.load(open(os.path.join(OUT, 'dist_jobs.json'))) if j['tool'] == 'r']
        for line in open(rp, encoding='utf-8', errors='replace'):
            m = re.match(r'(\d+) (\S+) \| \[1\] (\S+)', line.strip())
            if m:
                rows.append(dict(rj[int(m.group(1))], full=m.group(2), shown=m.group(3)))
    out = []
    for r in rows:
        card_ok = judge(r['card'], r['full'], r['shown'])
        tool_val = r['shown'] if r['shown'] not in (None, '') else r['full']
        key_ok = q(D(tool_val), r['dp']) == D(str(r['key']).replace('\u2212', '-'))
        st = card_ok if key_ok else 'KEY WRONG'
        out.append(dict(question='BEG 4e ' + re.sub(r'^BEG_4e_(\d)_(\d)_', r'\1.\2.', r['q']).replace('_compare', ''),
                        tool=r['tool'], version=r['v'], command=' ; '.join(r['cmd']), tool_shows=r['shown'],
                        tool_full=r['full'], card=r['card'], key=r['key'], status=st))
    json.dump(out, open(os.path.join(OUT, 'dist_report.json'), 'w'), indent=1, ensure_ascii=False)
    from collections import Counter
    print(Counter((o['tool'], o['status']) for o in out))
    for o in out:
        if o['status'] not in ('same', 'rounded'):
            print(o)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'jobs':
        files = []
        for a in sys.argv[2:]:
            files += sorted(os.path.join(a, f) for f in os.listdir(a) if f.endswith('_writer.json')) if os.path.isdir(a) else [a]
        make_jobs(files)
    elif mode == 'excel':
        run_excel()
    elif mode == 'spss':
        run_spss()
    elif mode == 'compare':
        compare()
