"""Tool check for t cards that work on the question's DATA (BEG4 thread TH1, 2026-12-13).

ci_cards.py SKIPs these cards: their Result line has a token in its label ("critical t for a [0.95] confidence
interval ~ [2.262157]"), they stand on the data table instead of typed numbers ("x <- c(...) with the 1990s
values"), or they name a procedure ci_cards has no runner for (pooled two-sample t interval, paired t interval,
paired t statistic). Shapes read:

  crit   critical t:          Excel B1/B2 + =T.INV.2T(1-B1,B2); R qt(..); SPSS IDF.T(..) (Decimals step);
                              JMP Distribution Calculator central probability (Round(.,4), as the calculator shows)
  ci1    one-sample t interval from data: Excel AVERAGE/CONFIDENCE.T chain; R t.test(..)$conf.int;
                              SPSS Explore Descriptives; JMP Distribution > Confidence Interval
  pooled two-sample t interval, equal variances: Excel pooled-variance chain; R t.test(.., var.equal = TRUE);
                              SPSS Independent-Samples T Test (Equal variances assumed row); JMP Oneway Pooled t
  pairci paired t interval:   Excel =B1-A1 fill down + CONFIDENCE.T chain; R t.test(.., paired = TRUE)$conf.int;
                              SPSS Paired-Samples T Test; JMP Matched Pairs
  pairt  paired t statistic:  Excel ToolPak t-Test: Paired Two Sample for Means (ATPVBAEN Pttestm, hidden);
                              R t.test(.., paired = TRUE, alternative = ..); SPSS Paired-Samples T Test; JMP Matched Pairs

The card's stated value is the token after '~' on the Result line, or the value(s) read right before
'Rounding to N decimal places gives' / 'The value of the test statistic is'. Which data series goes where (and so
the sign of a difference) is read from the card ("the 2010s values (Population 1) in A1:A10", "y <- c(...) with
the 2010s values", "Variable1 y2010s", "Column 1", group codes); a card whose placement cannot be read is a SKIP.
The data are the question's data-table(s), rendered. JMP runs the real platforms by automation (Distribution,
Oneway, Matched Pairs: report text read back); the calculator windows are not driven.

Usage (from an empty output folder, or set TOOL_CHECK_OUT):
  python data_t_cards.py jobs <writer files or folder>   -> data_t_jobs.json, data_t_manual.json (TI/Minitab/Rguroo/
                                                            Hawkes/Desmos: inputs, the card's value, the keys)
  python data_t_cards.py excel                           -> data_t_excel.json
  python data_t_cards.py r                               -> data_t_r.json   (R bundled with SPSS)
  statisticspython3.bat data_t_cards.py spss             -> data_t_spss.json
  python data_t_cards.py jmp                             -> data_t_jmp.json (JMP open, no dialog)
  python data_t_cards.py compare                         -> data_t_report.json + a printed table
"""
import html
import json
import os
import re
import subprocess
import sys
from decimal import Decimal as D, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.environ.get('TOOL_CHECK_OUT') or os.getcwd()
RSCRIPT = r'C:\Program Files\IBM\SPSS Statistics\R\bin\Rscript.exe'
ATP = r'C:\Program Files\Microsoft Office\root\Office16\Library\Analysis\ATPVBAEN.XLAM'
TOK = re.compile('⟦([^⟧]*)⟧')
NUM = r'-?\d*\.?\d+'
AUTO = ('xl', 'r', 'sp', 'jmp')
TOOLNAME = {'xl': 'Excel', 'r': 'R', 'sp': 'SPSS', 'ds': 'Desmos', 'jmp': 'JMP', 'ti': 'TI-84', 'mt': 'Minitab',
            'rg': 'Rguroo', 'hk': 'Hawkes'}


def qname(name):
    return 'BEG 4e ' + re.sub(r'^BEG_4e_(\d+)_(\d+)_', r'\1.\2.', name)


def untok(s):
    """Card prose -> what is typed: tokens unwrapped, LaTeX spacing dropped, spaces removed."""
    s = TOK.sub(lambda m: m.group(1), s)
    s = re.sub(r'\\[:,; ]', '', s).replace('\\lt', '<').replace('\\gt', '>')
    return re.sub(r'\s+', '', s)


def nums(tok):
    s = re.sub(r'\\[:,;]', ' ', tok)
    s = re.sub(r'^[a-zA-Z\\_{}]+=', '', s.strip())        # t=8.0784 -> 8.0784
    s = s.replace('\\approx', ' ')
    out = []
    for x in re.findall(NUM, s):
        x = ('-0' + x[1:]) if x.startswith('-.') else ('0' + x if x.startswith('.') else x)
        out.append(x)
    return out


# ---- data ----------------------------------------------------------------------------------------------------

def tables(q):
    """Every data-table in the question (stem, then each step), rendered: [(header, rows)]."""
    import dist_cards as DC
    E = {e['index']: e['value'] for e in q['expressions']}
    src = (q.get('questionStatement') or '') + ''.join(st.get('questionStatement') or '' for st in q['steps'])
    out = []
    for m in re.finditer(r'<table[^>]*class="[^"]*\bdata-table\b[^"]*"[^>]*>(.*?)</table>', src, re.S):
        rows = []
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', m.group(1), re.S):
            cells = []
            for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', tr, re.S):
                c = re.sub(r'@Expression\[(\d+)\]', lambda k: DC.plain(E[int(k.group(1))]), c)
                c = html.unescape(re.sub(r'<[^>]+>', '', c)).replace('−', '-').replace('{,}', '')
                cells.append(re.sub(r'\s+', ' ', c).strip())
            rows.append(cells)
        out.append((rows[0], rows[1:]))
    return out


def series_of(q):
    """Named data series with the names a card may use for each.
    One table, one value column: 'data'. Two tables of years: named by decade (2010s, 1990s).
    One table, two value columns '1990s average, x' / '2010s average, y': aliases decade, letter, Sample 1/2."""
    tb = tables(q)
    ser = []
    if len(tb) == 1 and len(tb[0][0]) == 2:
        ser.append(dict(names=['data'], values=[r[1] for r in tb[0][1]]))
    elif len(tb) == 2 and all(len(h) == 2 for h, _ in tb):
        for h, rows in tb:
            dec = rows[0][0][:3] + '0s'
            ser.append(dict(names=[dec], values=[r[1] for r in rows]))
    elif len(tb) == 1 and len(tb[0][0]) == 3:
        for k in (1, 2):
            h = tb[0][0][k]
            nm = [x.strip() for x in re.split(r'[ ,]+', h) if re.fullmatch(r'\d{4}s|[a-z]', x.strip())]
            ser.append(dict(names=nm + ['Sample %d' % k], values=[r[k] for r in tb[0][1]]))
    for s in ser:
        s['values'] = [float(v) for v in s['values']]
    return ser


def find_series(ser, label):
    lab = untok(label).replace('Sample', 'Sample ').strip()
    for s in ser:
        for n in s['names']:
            if re.search(r'(?<![\w])%s(?![\w])' % re.escape(n), lab) or re.search(r'(?<![\w])%s(?![\w])' % re.escape(n.replace(' ', '')), untok(label)):
                return s
    return None


# ---- the card ------------------------------------------------------------------------------------------------

def card_values(t):
    """(values the card says the tool shows, how they were read)."""
    i = t.rfind('Result:')
    if i >= 0:
        r = t[i:]
        m = re.search(r'~\s*\(\s*⟦([^⟧]*)⟧\s*,\s*⟦([^⟧]*)⟧\s*\)', r)
        if m:
            return nums(m.group(1)) + nums(m.group(2)), 'Result'
        m = re.search(r'~\s*⟦([^⟧]*)⟧', r)
        if m:
            return nums(m.group(1)), 'Result'
        return None, 'Result line not read'
    m = re.search(r'(?:Rounding to \w+ decimal places gives|The value of the test statistic is) ⟦', t)
    if not m:
        return None, 'no Result line and no rounding line'
    pre = t[:m.start()].rstrip(' ;')
    masked = TOK.sub(lambda m: '#' * len(m.group(0)), pre)       # a ':' inside a token is LaTeX spacing
    k = masked.rfind(':')
    if k < 0 or len(pre) - k > 200:
        return [], 'card states only the rounded value'
    vals = [v for tk in TOK.findall(pre[k:]) for v in nums(tk)]
    return vals, 'read before the rounding line'


def rounded_stated(t):
    m = re.search(r'(?:Rounding to \w+ decimal places gives|The value of the test statistic is) ⟦([^⟧]*)⟧', t)
    return nums(m.group(1)) if m else None


def kind_of(t, ser):
    r = t[t.rfind('Result:'):] if 'Result:' in t else t
    if 'critical t' in r:
        return 'crit'
    if len(ser) == 1:
        return 'ci1'
    if 'test statistic' in t or 'T-Value' in t or 't Stat' in t or 't-Ratio' in t:
        return 'pairt'
    two_tables = len(ser) == 2 and ser[0]['names'] != [] and 'Sample 1' not in ser[0]['names']
    return 'pooled' if two_tables else 'pairci'


def keys_of(st):
    out = []
    for a in st.get('answers') or []:
        if not (a.get('isCorrect') or str(a.get('credit')) == '100'):
            continue
        vals = [b.get('value') for b in a.get('textBoxes') or []] or [a.get('value')]
        tup = [str(v or '').strip().replace('−', '-') for v in vals]
        if all(re.fullmatch(NUM, x) for x in tup):
            out.append(tup)
    dp = (st.get('metadata') or {}).get('DecimalAccuracy')
    return out, (int(dp) if dp not in (None, '') else None)


def level_of(t):
    m = re.search(r'(?:C-Level is|[Cc]onfidence [Ll]evel(?: \(\s*c\s*\))?(?: is)?(?: already)?|Confidence Interval for Mean is|'
                  r'conf\.level = |Confidence Interval ›|confidence level) ⟦(%s)⟧' % NUM, t)
    if not m:
        return None
    v = float(m.group(1))
    return v / 100 if v > 1 else v


# ---- per-tool parsers: dict or SKIP reason ---------------------------------------------------------------------

def p_xl(t, kind, ser):
    if kind == 'pairt':
        if 't-Test: Paired Two Sample for Means' not in t:
            return 'Excel paired card: not the ToolPak paired tool'
        cols = {}
        for lab, c in re.findall(r'the ((?:Sample ⟦\d⟧|\d{4}s)[^;]*?) (?:values|averages)[^;]*? in column ([A-Z])', t):
            s = find_series(ser, lab)
            if s is None:
                return 'Excel: series %r not found' % lab
            cols[c] = s['values']
        v1 = re.search(r'column ([A-Z]) as the Variable ⟦1⟧ Range', t)
        v2 = re.search(r'column ([A-Z]) as the Variable ⟦2⟧ Range', t)
        hd = re.search(r'⟦(%s)⟧ as the Hypothesized Mean Difference' % NUM, t)
        al = re.search(r'⟦(%s)⟧ as Alpha' % NUM, t)
        if not (v1 and v2 and hd and al) or v1.group(1) not in cols or v2.group(1) not in cols:
            return 'Excel ToolPak card: ranges, difference or alpha not read'
        return dict(toolpak=dict(var1=cols[v1.group(1)], var2=cols[v2.group(1)], diff=float(hd.group(1)),
                                 alpha=float(al.group(1))),
                    cmd=['Pttestm Var1 col %s, Var2 col %s, diff %s, alpha %s' % (v1.group(1), v2.group(1), hd.group(1), al.group(1))])
    cells, data = {}, {}
    for c, v in re.findall(r'in (B\d+) type ⟦(%s)⟧' % NUM, t):
        cells[c] = v
    for lab, col in re.findall(r'(?:[Tt]ype )?the ((?:⟦\d+⟧|\d{4}s)[^;]*?) (?:values|averages)[^;]*? in ([A-Z])1:[A-Z]\s*⟦?\s*\d+', t):
        if re.fullmatch(r'⟦\d+⟧', lab.strip()) and len(ser) == 1:
            data[col] = ser[0]['values']
            continue
        s = find_series(ser, lab)
        if s is None:
            return 'Excel: series %r not found' % lab
        data[col] = s['values']
    forms = []
    for m in re.finditer(r'(?:[Cc]lick|[Ii]n) ([A-Z]\d+) ,? ?type (⟦=[^⟧]*⟧|=.*?(?= and press Enter))'
                         r'(?: and fill down to ([A-Z])(\d+))?', t):
        f = untok(m.group(2))
        forms.append((m.group(1), f, int(m.group(4)) if m.group(4) else None))
    if not forms:
        return 'no Excel formula found'
    if kind != 'crit' and not data:
        return 'Excel: data placement not read'
    return dict(cells=cells, data=data, formulas=forms,
                cmd=['%s=%s' % kv for kv in sorted(cells.items())] + ['data col %s' % c for c in sorted(data)] +
                    ['%s: %s%s' % (c, f, ' (fill down to row %d)' % n if n else '') for c, f, n in forms])


def p_r(t, kind, ser):
    cmds = []
    for seg in t.split(';'):
        m = re.search(r'[Tt]ype (.*?) and press Enter', seg) or re.search(r'[Tt]ype (.*?<- c\(\.\.\.\).*)', seg)
        if not m:
            continue
        c = m.group(1)
        c = re.sub(r'\s*with the .*$', '', c)
        cmds.append(c)
    assign = {}
    for var, lab in re.findall(r'(\w+) <- c\(\.\.\.\) with the ((?:Sample ⟦\d⟧|\d{4}s)[^,;]*?) (?:values|averages)', t):
        s = find_series(ser, lab)
        if s is None:
            return 'R: series %r not found' % lab
        assign[var] = s['values']
    lines = []
    for var, vals in assign.items():
        lines.append('%s <- c(%s)' % (var, ','.join(repr(v) for v in vals)))
    typed_data = None
    for c in cmds:
        c2 = untok(c) if '<-' in c else TOK.sub(lambda m: m.group(1), c)
        if '<-c(...)' in c2.replace(' ', ''):
            continue
        if '<-' in c2:
            vals = [float(x) for x in re.search(r'c\(([^)]*)\)', c2).group(1).split(',')]
            typed_data = vals
        lines.append(re.sub(r'\s+', ' ', c2).strip())
    if not lines or not any(re.search(r'\b(qt|t\.test)\(', x) for x in lines):
        return 'no R command found'
    return dict(lines=lines, typed_data=typed_data, cmd=list(lines))


def p_sp(t, kind, ser):
    if kind == 'crit':
        m = re.search(r'enter (\w+) as the Target Variable ; In Numeric Expression type (IDF\.T.*?) ; Click OK', t)
        if not m:
            return 'SPSS IDF.T card not read'
        dec = re.search(r'set Decimals for \w+ to ⟦(\d+)⟧', t)
        return dict(expr=untok(m.group(2)), dec=int(dec.group(1)) if dec else None, cmd=['COMPUTE %s = %s' % (m.group(1), untok(m.group(2)))])
    if kind == 'ci1':
        if 'Explore' not in t:
            return 'SPSS card: not Explore'
        return dict(explore=ser[0]['values'], level=level_of(t), cmd=['EXAMINE /STATISTICS DESCRIPTIVES /CINTERVAL %s' % level_of(t)])
    if kind == 'pooled':
        m = re.search(r'⟦(\d)⟧ for the (\d{4}s) and ⟦(\d)⟧ for the (\d{4}s)', t)
        g = re.search(r'enter ⟦(\d)⟧ for Group ⟦1⟧ and ⟦(\d)⟧ for Group ⟦2⟧', t)
        if not (m and g) or 'Equal variances assumed' not in t:
            return 'SPSS Independent-Samples card: codes, groups or row not read'
        code = {m.group(1): find_series(ser, m.group(2)), m.group(3): find_series(ser, m.group(4))}
        return dict(groups=[code[g.group(1)]['values'], code[g.group(2)]['values']], level=0.95,
                    cmd=['T-TEST GROUPS=decade(%s %s) (codes %s=%s, %s=%s), Equal variances assumed row'
                         % (g.group(1), g.group(2), m.group(1), m.group(2), m.group(3), m.group(4))])
    m = re.search(r'move (\w+) into Variable1 and (\w+) into Variable2', t)
    if not m:
        return 'SPSS Paired card: Variable1 / Variable2 not read'

    def by_name(v):
        dec = re.search(r'\d{4}s', v)
        if dec:
            return find_series(ser, dec.group(0))
        return find_series(ser, v[0])
    a, b = by_name(m.group(1)), by_name(m.group(2))
    if a is None or b is None:
        return 'SPSS Paired card: variable names not matched to the data'
    return dict(pairs=[a['values'], b['values']], level=0.95,
                cmd=['T-TEST PAIRS=%s WITH %s (PAIRED)' % (m.group(1), m.group(2))])


def p_jmp(t, kind, ser):
    if kind == 'crit':
        p = re.search(r'Probability ⟦(%s)⟧|type ⟦(%s)⟧ in Probability' % (NUM, NUM), t)
        df = re.search(r'DF is ⟦(\d+)⟧', t)
        if not (p and df):
            return 'JMP Distribution Calculator card not read'
        pv = p.group(1) or p.group(2)
        return dict(jsl='res = Char(Round(t Quantile(1-(1-%s)/2, %s), 4), 30, 15);' % (pv, df.group(1)),
                    cmd=['Distribution Calculator t, DF %s, central %s (Round(., 4))' % (df.group(1), pv)])
    if kind == 'ci1':
        lv = level_of(t)
        return dict(jslv=('dt = New Table("d", Invisible, New Column("y", Numeric, Continuous, Values({%s}))); '
                          'dd = dt << Distribution(Continuous Distribution(Column(:y), Confidence Interval(%s))); '
                          'res = Report(dd)[Outline Box("Confidence Intervals")] << Get Text; dd << Close Window; Close(dt, NoSave);')
                    % (','.join(repr(v) for v in ser[0]['values']), lv), cmd=['Distribution, Confidence Interval %s' % lv])
    if kind == 'pooled':
        if 'Pooled t' not in t:
            return 'JMP card: not Pooled t'
        a, b = ser
        vals = a['values'] + b['values']
        labs = [a['names'][0]] * len(a['values']) + [b['names'][0]] * len(b['values'])
        return dict(jslv=('dt = New Table("d", Invisible, New Column("temperature", Numeric, Continuous, Values({%s})), '
                          'New Column("decade", Character, Nominal, Values({%s}))); '
                          'ow = dt << Oneway(Y(:temperature), X(:decade), Means/Anova/Pooled t(1)); '
                          'ob = Report(ow)[Outline Box("Pooled t Test")]; m = ob[Number Col Box(1)] << Get As Matrix; '
                          'f = ob[Number Col Box(1)] << Get Format; '
                          'res = (ob[Text Box(1)] << Get Text) || "|" || Char(m[4], 30, 15) || ";" || Char(m[3], 30, 15) || "|" || Char(f); '
                          'ow << Close Window; Close(dt, NoSave);')
                    % (','.join(repr(v) for v in vals), ','.join('"%s"' % x for x in labs)),
                    cmd=['Oneway temperature by decade, Means/Anova/Pooled t'])
    if 'Matched Pairs' not in t:
        return 'JMP card: not Matched Pairs'
    order = []
    for lab in re.findall(r'the ((?:Sample ⟦\d⟧|\d{4}s)[^;]*?) (?:values|averages) in (?:Column ⟦\d⟧|one column|another)', t):
        s = find_series(ser, lab)
        if s is None:
            return 'JMP: series %r not found' % lab
        order.append(s)
    if len(order) != 2:
        return 'JMP Matched Pairs: column order not read'
    note = '' if 'Column ⟦1⟧ and click Y, Paired Response , click Column ⟦2⟧' in t else \
        'card does not say which column is cast first; run in the order the columns are typed'
    return dict(jslv=('dt = New Table("d", Invisible, New Column("C1", Numeric, Continuous, Values({%s})), '
                      'New Column("C2", Numeric, Continuous, Values({%s}))); '
                      'mp = dt << Matched Pairs(Y(:C1, :C2)); res = Report(mp) << Get Text; mp << Close Window; Close(dt, NoSave);')
                % (','.join(repr(v) for v in order[0]['values']), ','.join(repr(v) for v in order[1]['values'])),
                order=[o['names'][0] for o in order], order_note=note,
                cmd=['Matched Pairs Y(%s, %s)' % (order[0]['names'][0], order[1]['names'][0])])


PARSE = dict(xl=p_xl, r=p_r, sp=p_sp, jmp=p_jmp)


def make_jobs(files):
    import dist_cards as DC
    jobs, manual, skips = [], [], []
    for f in files:
        q = json.load(open(f, encoding='utf-8'))
        name = os.path.basename(f).replace('_writer.json', '')
        if q.get('variables'):
            print('SKIP %s: has versions (data_t_cards reads questions with no versions only)' % name)
            continue
        E = {e['index']: e['value'] for e in q['expressions']}
        ser = series_of(q)
        for si, st in enumerate(q['steps']):
            s = st.get('solution') or ''
            idx = [(m.start(), m.group(1) or m.group(2), m.group(0)) for m in DC.CARD_ANY.finditer(s)] + [(len(s), None, '')]
            for (a, tool, cls), (b, _, _) in zip(idx, idx[1:]):
                if tool in (None, 'table'):
                    continue
                blk = re.search(r'pan-(\w+)', cls).group(1)
                t = DC.render(s[a:b], E, None).replace('{,}', '')
                t = re.sub(r'<div.*$', '', t)
                card, how = card_values(t)
                keys, dp = keys_of(st)
                kind = kind_of(t, ser)
                base = dict(q=name, question=qname(name), part=si + 1, block=blk, tool=tool, v=1, kind=kind,
                            card=card, card_read=how, rounded=rounded_stated(t), key=keys, dp=dp)
                if kind == 'crit' and len(ser) == 1:
                    import statistics
                    v = ser[0]['values']
                    base['mult'] = statistics.stdev(v) / len(v) ** 0.5     # t x s/sqrt(n): the margin of error
                if tool not in AUTO:
                    manual.append(dict(base, text=t[:2500]))
                    continue
                p = PARSE[tool](t, kind, ser)
                if isinstance(p, str):
                    print('SKIP %s part %d %s %s: %s' % (name, si + 1, blk, tool, p))
                    skips.append(dict(base, reason=p))
                    continue
                jobs.append(dict(base, **p))
    json.dump(dict(jobs=jobs, skips=skips, series={}), open(os.path.join(OUT, 'data_t_jobs.json'), 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    json.dump(manual, open(os.path.join(OUT, 'data_t_manual.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    from collections import Counter
    print(len(jobs), 'jobs', dict(Counter(j['tool'] for j in jobs)), '| manual', dict(Counter(m['tool'] for m in manual)),
          '| skips', len(skips))


def load(tool):
    return [j for j in json.load(open(os.path.join(OUT, 'data_t_jobs.json'), encoding='utf-8'))['jobs'] if j['tool'] == tool]


# ---- Excel (COM, hidden) ---------------------------------------------------------------------------------------

def run_excel():
    import win32com.client as W
    xl = W.DispatchEx('Excel.Application')
    xl.Visible = False
    xl.DisplayAlerts = False
    res = []
    try:
        atp = None
        wb = xl.Workbooks.Add()
        ws = wb.Worksheets(1)
        for j in load('xl'):
            ws.Cells.Clear()
            ws.Columns.ColumnWidth = ws.StandardWidth
            if 'toolpak' in j:
                if atp is None:
                    xl.RegisterXLL(os.path.join(os.path.dirname(ATP), 'ANALYS32.XLL'))
                    atp = xl.Workbooks.Open(ATP)
                    atp.RunAutoMacros(1)
                tp = j['toolpak']
                for i, (x, y) in enumerate(zip(tp['var1'], tp['var2'])):
                    ws.Cells(i + 1, 1).Value = x
                    ws.Cells(i + 1, 2).Value = y
                n = len(tp['var1'])
                ws.Activate()
                xl.Run('ATPVBAEN.XLAM!Pttestm', ws.Range('A1:A%d' % n), ws.Range('B1:B%d' % n), ws.Range('E1'), False,
                       tp['alpha'], tp['diff'])
                full = shown = None
                for r in range(1, 20):
                    if str(ws.Cells(r, 5).Value or '').strip() == 't Stat':
                        full, shown = ws.Cells(r, 6).Value, ws.Cells(r, 6).Text.strip()
                res.append(dict(j, fulls=[full], showns=[shown], version=xl.Version))
                continue
            for c, v in j['cells'].items():
                ws.Range(c).Value = float(v)
            for col, vals in j['data'].items():
                for i, v in enumerate(vals):
                    ws.Range('%s%d' % (col, i + 1)).Value = v
            for c, f, fill in j['formulas']:
                ws.Range(c).Formula2 = f
                if fill:
                    ws.Range(c).AutoFill(ws.Range('%s:%s%d' % (c, re.match(r'[A-Z]+', c).group(0), fill)))
            n = len(j['card'] or [1])
            last = [c for c, _, _ in j['formulas']][-n:]
            res.append(dict(j, fulls=[ws.Range(c).Value for c in last], showns=[ws.Range(c).Text.strip() for c in last],
                            version=xl.Version))
        wb.Close(False)
    finally:
        xl.Quit()
    json.dump(res, open(os.path.join(OUT, 'data_t_excel.json'), 'w', encoding='utf-8'), indent=0)
    print('excel', len(res), 'jobs, Excel', res[0]['version'] if res else '')


# ---- R ---------------------------------------------------------------------------------------------------------

def run_r():
    jobs = load('r')
    src = []
    for k, j in enumerate(jobs):
        src.append('local({')
        src += j['lines'][:-1]
        last = j['lines'][-1]
        src.append('.v <- (%s)' % last)
        src.append('if (is.list(.v)) { cat("J%d", format(unname(.v$statistic), digits=15), "\\n") } else '
                   '{ cat("J%d", format(as.numeric(.v), digits=15), "\\n") }' % (k, k))
        src.append('.s <- capture.output(print(.v)); cat(paste0("S%d ", .s), sep="\\n")' % k)
        src.append('})')
    p = os.path.join(OUT, 'data_t_r.R')
    open(p, 'w', encoding='utf-8').write('\n'.join(src) + '\n')
    out = subprocess.run([RSCRIPT, p], capture_output=True, text=True)
    full, shown = {}, {}
    for ln in out.stdout.splitlines():
        m = re.match(r'([JS])(\d+) ?(.*)', ln)
        if m:
            if m.group(1) == 'J':
                full[int(m.group(2))] = m.group(3)
            else:
                shown.setdefault(int(m.group(2)), []).append(m.group(3))
    res = []
    for k, j in enumerate(jobs):
        sh = shown.get(k, [])
        if j['kind'] == 'pairt':
            m = re.search(r't = (%s)' % NUM, ' '.join(sh))
            showns = [m.group(1)] if m else []
        elif j['kind'] == 'crit':
            showns = re.sub(r'\[\d+\]', ' ', sh[0] if sh else '').split()
        else:
            showns = re.sub(r'\[\d+\]', ' ', sh[0] if sh else '').split()
        res.append(dict(j, fulls=[float(x) for x in full.get(k, '').split()], showns=showns, printed=sh))
    json.dump(res, open(os.path.join(OUT, 'data_t_r.json'), 'w', encoding='utf-8'), indent=0)
    ver = subprocess.run([RSCRIPT, '-e', 'cat(R.version.string)'], capture_output=True, text=True).stdout
    print('r', len(res), 'jobs', ver, out.stderr.strip()[:500])


# ---- SPSS (statisticspython3.bat data_t_cards.py spss) ----------------------------------------------------------

def run_spss():
    import tempfile
    import spss
    res = []
    tmp = tempfile.gettempdir()

    def oms(cmds, sub):
        outf = os.path.join(tmp, 'data_t_oms_%d.txt' % os.getpid())
        outx = os.path.join(tmp, 'data_t_oms_%d.xml' % os.getpid())
        spss.Submit(['OMS /SELECT TABLES /IF SUBTYPES=["%s"] /DESTINATION FORMAT=TEXT OUTFILE="%s" /TAG="t".' % (sub, outf),
                     'OMS /SELECT TABLES /IF SUBTYPES=["%s"] /DESTINATION FORMAT=OXML OUTFILE="%s" /TAG="x".' % (sub, outx)] +
                    cmds + ['OMSEND TAG=["t" "x"].'])
        return (open(outf, encoding='utf-8', errors='replace').read(), open(outx, encoding='utf-8', errors='replace').read())

    def numcells(xml):
        """every number cell of the table in order: (text shown, full number), whatever the attribute order"""
        out = []
        for tag in re.findall(r'<cell\b[^>]*>', xml):
            nm = re.search(r'\bnumber="([^"]+)"', tag)
            tx = re.search(r'\btext="([^"]*)"', tag)
            if nm:
                out.append((tx.group(1) if tx else nm.group(1), nm.group(1)))
        return out

    for j in load('sp'):
        if 'expr' in j:
            spss.Submit(['NEW FILE.', 'DATA LIST FREE / v.', 'BEGIN DATA', '1', 'END DATA.',
                         'COMPUTE t = %s.' % j['expr'], 'EXECUTE.'])
            fmt = spss.GetVariableFormat(1)
            cur = spss.Cursor([1])
            v = cur.fetchone()[0]
            cur.close()
            res.append(dict(j, fulls=[v], showns=[('%.' + str(j['dec'] or int(fmt.split('.')[-1])) + 'f') % v], new_var_format=fmt))
        elif 'explore' in j:
            out = {}
            for fmt in ('F8.2', 'F4.1'):     # typed into Data View (F8.2) / pasted with names (width from the data)
                spss.Submit(['NEW FILE.', 'DATA LIST FREE / x.', 'BEGIN DATA', ' '.join(repr(v) for v in j['explore']),
                             'END DATA.', 'FORMATS x (%s).' % fmt])
                txt, xml = oms(['EXAMINE VARIABLES=x /PLOT NONE /STATISTICS DESCRIPTIVES /CINTERVAL %g /MISSING LISTWISE /NOTOTAL.'
                                % (j['level'] * 100)], 'Descriptives')
                lo = re.search(r'Lower Bound\s+([-\d.,]+)', txt)
                hi = re.search(r'Upper Bound\s+([-\d.,]+)', txt)
                full = [re.search(r'text="%s".*?<cell[^>]*?number="([^"]+)"' % b, xml, re.S) for b in ('Lower Bound', 'Upper Bound')]
                out[fmt] = dict(showns=[lo.group(1) if lo else None, hi.group(1) if hi else None],
                                fulls=[float(m.group(1)) if m else None for m in full])
            res.append(dict(j, fulls=out['F8.2']['fulls'], showns=out['F8.2']['showns'], by_format=out))
        elif 'groups' in j:
            a, b = j['groups']
            data = ['%r 1' % v for v in a] + ['%r 2' % v for v in b]
            spss.Submit(['NEW FILE.', 'DATA LIST FREE / temperature decade.', 'BEGIN DATA'] + data + ['END DATA.'])
            txt, xml = oms(['T-TEST GROUPS=decade(1 2) /MISSING=ANALYSIS /VARIABLES=temperature /ES DISPLAY(FALSE) /CRITERIA=CI(.95).'],
                           'Independent Samples Test')
            # SPSS 31 puts Levene's test in its own table: this one holds two rows of 8 cells (t, df, one-sided p,
            # two-sided p, mean difference, standard error, lower, upper), Equal variances assumed first
            cs = numcells(xml)
            ok = len(cs) == 16 and xml.find('Equal variances assumed') < xml.find('Equal variances not assumed')
            cs = cs[6:8] if ok else []
            res.append(dict(j, fulls=[float(c[1]) for c in cs], showns=[c[0] for c in cs], oms=txt[-2500:]))
        else:
            a, b = j['pairs']
            spss.Submit(['NEW FILE.', 'DATA LIST FREE / va vb.', 'BEGIN DATA'] + ['%r %r' % xy for xy in zip(a, b)] + ['END DATA.'])
            txt, xml = oms(['T-TEST PAIRS=va WITH vb (PAIRED) /ES DISPLAY(FALSE) /CRITERIA=CI(.9500) /MISSING=ANALYSIS.'],
                           'Paired Samples Test')
            cs = numcells(xml)
            # columns: Mean, Std. Deviation, Std. Error Mean, Lower, Upper, t, df, One-Sided p, Two-Sided p
            vals = cs[:9]
            if len(vals) < 9:
                open(os.path.join(OUT, 'data_t_spss_debug.xml'), 'w', encoding='utf-8').write(xml)
            if j['kind'] == 'pairt':
                res.append(dict(j, fulls=[float(vals[5][1])], showns=[vals[5][0]], oms=txt[-2500:]))
            else:
                res.append(dict(j, fulls=[float(vals[3][1]), float(vals[4][1])], showns=[vals[3][0], vals[4][0]], oms=txt[-2500:]))
    json.dump(res, open(os.path.join(OUT, 'data_t_spss.json'), 'w', encoding='utf-8'), indent=0)
    print('spss', len(res), 'jobs')


# ---- JMP (automation) -------------------------------------------------------------------------------------------

def run_jmp():
    import time
    import win32com.client as W
    jobs = load('jmp')
    target = os.path.join(OUT, 'data_t_jmp_out.txt').replace('\\', '/')
    if os.path.exists(target):
        os.remove(target)
    lines = ['Names Default To Here(1); out = "";']
    for k, j in enumerate(jobs):
        body = j.get('jsl') or j.get('jslv')
        lines.append('Try(%s out = out || "J%d<<" || res || ">>J%d\\!N", out = out || "J%d<<ERROR " || Char(exception_msg) || ">>J%d\\!N");'
                     % (body, k, k, k, k))
    lines.append('Save Text File("%s", out);' % target)
    src = os.path.join(OUT, 'data_t_jmp.jsl')
    open(src, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    app = W.Dispatch('JMP.Application')
    app.RunJSLFile(src)
    for _ in range(180):
        if os.path.exists(target):
            break
        time.sleep(1)
    txt = open(target, encoding='utf-8', errors='replace').read() if os.path.exists(target) else ''
    res = []
    for k, j in enumerate(jobs):
        m = re.search(r'J%d<<(.*?)>>J%d' % (k, k), txt, re.S)
        body = m.group(1) if m else ''
        fulls, showns = [], []
        if j['kind'] == 'crit':
            fulls = [float(body)] if re.fullmatch(NUM, body.strip()) else []
            showns = ['%.4f' % fulls[0]] if fulls else []      # the calculator shows Round(., 4)
        elif j['kind'] == 'ci1':
            mm = re.search(r'Mean\s+(%s)\s+(%s)\s+(%s)' % (NUM, NUM, NUM), body)
            showns = [mm.group(2), mm.group(3)] if mm else []
        elif j['kind'] == 'pooled':
            # Pooled t Test: title (which difference), Number Col Box(1) Lower/Upper CL Dif, its format (Fixed Dec 8, 4)
            parts = body.split('|')
            if len(parts) == 3:
                fulls = [float(x) for x in parts[1].split(';')]
                dec = re.search(r'"Fixed Dec", \d+, (\d+)', parts[2])
                showns = [('%.' + dec.group(1) + 'f') % x for x in fulls] if dec else [repr(x) for x in fulls]
                j = dict(j, jmp_difference=parts[0])
        else:
            if j['kind'] == 'pairt':
                mm = re.search(r't-Ratio\s+(%s)' % NUM, body)
                showns = [mm.group(1)] if mm else []
            else:
                lo = re.search(r'Lower 95%%\s+(%s)' % NUM, body)
                hi = re.search(r'Upper 95%%\s+(%s)' % NUM, body)
                showns = [lo.group(1), hi.group(1)] if lo and hi else []
        if j['kind'] in ('pairt', 'pairci'):
            mm = re.search(r'Difference: (\S+)', body)
            j = dict(j, jmp_difference=mm.group(1) if mm else None)
        res.append(dict(j, fulls=fulls or [float(x) for x in showns], showns=showns, report=body[:3000]))
    json.dump(res, open(os.path.join(OUT, 'data_t_jmp.json'), 'w', encoding='utf-8'), indent=0)
    try:
        log = str(app.GetLogContents)[-1500:]
    except Exception as e:
        log = 'no log: %s' % e
    print('jmp', len(res), 'jobs;', sum(1 for r in res if not r['showns']), 'not read;', log.encode('ascii', 'replace').decode())


# ---- compare -----------------------------------------------------------------------------------------------------

def dp_of(s):
    return len(s.split('.')[1]) if '.' in s else 0


def rnd(x, k):
    return str(D(repr(float(x))).quantize(D(1).scaleb(-k), rounding=ROUND_HALF_UP))


def judge(card, full, shown):
    """same / rounded / narrow / WRONG for one value."""
    c = card
    if shown is not None and shown.replace(',', '') == c:
        return 'same'
    s = (shown or '').replace(',', '')
    if s and re.fullmatch(NUM, s) and dp_of(s) < dp_of(c):
        if rnd(c, dp_of(s)) == rnd(s, dp_of(s)) and rnd(full, dp_of(c)) == c:
            return 'narrow'
    if rnd(full, dp_of(c)) == c:
        return 'same' if (not s or dp_of(s) >= dp_of(c)) else 'narrow'
    return 'WRONG'


def compare():
    rows = []
    for tool, fn in (('xl', 'data_t_excel.json'), ('r', 'data_t_r.json'), ('sp', 'data_t_spss.json'), ('jmp', 'data_t_jmp.json')):
        p = os.path.join(OUT, fn)
        if not os.path.exists(p):
            continue
        for j in json.load(open(p, encoding='utf-8')):
            fulls = [x for x in j['fulls'] if x is not None]
            showns = j.get('showns') or [None] * len(fulls)
            card = j['card'] or []
            note = ''
            if not fulls:
                status = 'NOT READ'
            elif card:
                n = len(card)
                if len(fulls) < n:
                    status = 'NOT READ'
                else:
                    sts = [judge(c, f, s) for c, f, s in zip(card, fulls[:n], (showns + [None] * n)[:n])]
                    status = 'WRONG' if 'WRONG' in sts else ('narrow' if 'narrow' in sts else 'same')
                    if status == 'same' and any(dp_of(c) < 6 and s and dp_of(str(s)) > dp_of(c) for c, s in zip(card, showns)):
                        status = 'rounded'
            else:
                status = 'same' if j.get('rounded') and len(fulls) >= len(j['rounded']) and \
                    all(rnd(f, dp_of(r)) == r for f, r in zip(fulls, j['rounded'])) else 'WRONG'
                note = 'card states only the rounded value %s; compared with that' % j.get('rounded')
            # key
            dp = j['dp'] if j['dp'] is not None else (dp_of(j['key'][0][0]) if j['key'] else 2)
            if j['kind'] == 'crit':
                t_used = float(showns[0]) if showns and showns[0] else fulls[0]
                got = [rnd(t_used * j['mult'], dp)]
                key_detail = 'tool t (as shown, %s) x s/sqrt(n) = %s' % (showns[0] if showns else fulls[0], got[0])
            else:
                got = [rnd(f, dp) for f in fulls[:len(j['key'][0])]] if j['key'] else []
                key_detail = 'tool %s at %d places' % (got, dp)
            key_check = 'KEY' if got in j['key'] else 'KEY WRONG'
            if tool == 'jmp' and j.get('jmp_difference'):
                note = (note + '; ' if note else '') + 'JMP reports the difference %s' % j['jmp_difference']
            if tool == 'jmp' and j.get('order_note'):
                note = (note + '; ' if note else '') + j['order_note'] + ' (%s first)' % j['order'][0]
            if tool == 'sp' and 'by_format' in j:
                bf = j['by_format']
                note = (note + '; ' if note else '') + 'Explore prints %s with the data at F8.2, %s at F4.1' % (
                    bf['F8.2']['showns'], bf['F4.1']['showns'])
            if tool == 'xl' and showns and card and any(s != c for s, c in zip(showns, card)):
                note = (note + '; ' if note else '') + 'Excel shows %s at default width' % showns
            rows.append(dict(question=j['question'], tool=TOOLNAME[tool], version=1, value=', '.join(str(s) for s in showns),
                             full=fulls, key=['/'.join(k) for k in j['key']], status=status, part=j['part'],
                             block=j['block'], card=card, key_check=key_check, key_detail=key_detail, note=note,
                             cmd=j.get('cmd')))
    json.dump(rows, open(os.path.join(OUT, 'data_t_report.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for r in rows:
        print('%-18s P%d %-6s %-8s %-9s card %-28s tool %-30s %s %s' % (r['question'], r['part'], r['tool'], r['status'],
              r['key_check'], r['card'], r['value'], r['key_detail'], r['note']))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'jobs':
        import glob
        fs = []
        for a in sys.argv[2:]:
            fs += sorted(glob.glob(os.path.join(a, '*_writer.json'))) if os.path.isdir(a) else sorted(glob.glob(a))
        make_jobs(fs)
    elif mode == 'excel':
        run_excel()
    elif mode == 'r':
        run_r()
    elif mode == 'spss':
        run_spss()
    elif mode == 'jmp':
        run_jmp()
    elif mode == 'compare':
        compare()
