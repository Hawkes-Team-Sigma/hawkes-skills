"""Tool check for confidence-interval cards (BEG4 Chapter 8, 2026-11-21): critical values (z, t, chi-square),
z and t intervals (summary statistics or raw data), chi-square intervals for sigma, minimum sample sizes.

dist_cards.py reads cards whose Result is ONE plain number (Ch 5-7). The Ch 8 cards give an interval,
"(n)=134" or "z_{alpha/2} ~ 1.6449", so dist_cards prints SKIP for every Ch 8 card; this module reads them
and leaves dist_cards untouched (Ch 5-7 job files are byte-identical).

Each card is rendered per version (dist_cards.render: every @Variable / \\variable filled, each expression
one token) and parsed into the commands the card tells the student to type. Excel, R, SPSS, Desmos and JMP
run them; TI-84, Minitab, Rguroo and Hawkes get a per-tool list of the inputs and the card's Result (to be
checked from Hala's runs or existing captures).

  python ci_cards.py jobs <writer folder or files>   -> ci_jobs.json, ci_r.R, ci_desmos_run.js, ci_jmp.jsl,
                                                        ci_manual.json (TI/Minitab/Rguroo/Hawkes inputs)
  python ci_cards.py excel                           -> ci_excel.json   (Excel via COM, hidden)
  "<SPSS>/R/bin/Rscript.exe" ci_r.R > ci_r.txt
  statisticspython3.bat ci_cards.py spss             -> ci_spss.json    (SPSS batch Python)
  ci_desmos_run.js in the browser pane on desmos.com -> save the returned string as ci_desmos_out.json
  python ci_cards.py jmp                             -> ci_jmp_out.txt  (JMP automation, RunJSLFile)
  python ci_cards.py compare                         -> ci_report.json  (one row per tool/question/part/version)

Statuses as dist_cards.judge: same / rounded / narrow / WRONG (card vs tool), KEY WRONG (the tool's value,
rounded at the part's DecimalAccuracy, is none of the part's 100% answers). A card whose Result is an
intermediate value (a critical value on a part whose answer is the interval or the margin of error) is
compared with the card only: key 'n/a (card gives <quantity>)'. Every card that cannot be read prints SKIP
with the reason and gets a SKIP row in the report; nothing is dropped silently.
"""
import html, json, os, re, sys
from decimal import Decimal as D, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dist_cards as DC   # noqa: E402

OUT = os.environ.get('TOOL_CHECK_OUT') or os.getcwd()
NUM = r'-?\d+(?:\.\d+)?'
TOK = re.compile('⟦([^⟧]*)⟧')
AUTO = ('xl', 'r', 'sp', 'ds', 'jmp')
MANUAL = ('ti', 'mt', 'rg', 'hk')
TOOLNAME = {'xl': 'Excel', 'r': 'R', 'sp': 'SPSS', 'ds': 'Desmos', 'jmp': 'JMP', 'ti': 'TI-84', 'mt': 'Minitab',
            'rg': 'Rguroo', 'hk': 'Hawkes'}


def colidx(c):
    return DC.colidx(c)


def typeable(s):
    """A card token -> the characters the student types; None when LaTeX is left that cannot be typed."""
    s = re.sub(r'\\mmlToken\{mtext\}\{([^{}]*)\}', r'\1', s)
    s = re.sub(r'\\minorm\{([^{}]*)\}', r'\1', s)
    s = s.replace('\\:', '').replace('\\,', '').replace('\\ ', '').replace('\\lt', '<').replace('\\gt', '>')
    s = s.replace('{-', '-') if s.startswith('{-') else s
    s = re.sub(r'\s+', '', s)
    return None if ('\\' in s or '{' in s or '}' in s) else s


def nums_of(tok):
    s = re.sub(r'_\{[^{}]*\}|\^\{[^{}]*\}', '', tok)
    s = re.sub(r'\\[a-zA-Z]+', ' ', s)
    s = re.sub(r'\([a-zA-Z]\)', ' ', s)
    s = s.replace('{,}', '').replace('{', '').replace('}', '')
    return re.findall(NUM, s)


def result_of(t):
    """The card's Result values: the first token after 'Result:' that holds a relation or an interval."""
    i = t.rfind('Result:')
    if i < 0:
        return None
    for tk in TOK.findall(t[i:]):
        if re.search(r'\\approx|=|\(|~', tk):
            v = nums_of(tk)
            if v:
                return v
    m = re.search(r'Result:[^⟦]*~\s*⟦([^⟧]*)⟧', t[i:])
    return nums_of(m.group(1)) if m else None


def stated_of(t):
    """Cards with no 'Result:' line that state what the tool shows and then 'Rounding to N decimal places
    gives ...' (BEG4 thread TH9, 2026-12-03: one- and two-proportion z intervals, the pooled two-proportion z).
    Returns (values, kind, cut): the stated values (per step, 'Lower endpoint: ... and press Enter : a ;
    Upper endpoint: ... : b', or the one read token right before the rounding line), 'ci' or 'stat', and
    where the read values start (the manual rows' inputs stop there). None when the card has neither."""
    m = re.search(r'Rounding to \w+ decimal places gives ⟦', t)
    if not m:
        return None
    pre = t[:m.start()]
    lo = re.search(r'Lower endpoint:.*?and press Enter : ⟦([^⟧]*)⟧', pre)
    hi = re.search(r'Upper endpoint:.*?and press Enter : ⟦([^⟧]*)⟧', pre)
    if lo and hi:
        toks, cut = [lo.group(1), hi.group(1)], lo.start(1)
    else:
        r = re.search(r':\s*⟦([^⟧]*)⟧\s*;?\s*$', pre)
        if not r:
            return None
        toks, cut = [r.group(1)], r.start(1)
    vals = [v for tk in toks for v in nums_of(re.sub(r'(?<![\d.])\.(\d)', r'0.\1', tk))]
    if not vals:
        return None
    return vals, ('ci' if len(vals) == 2 else 'stat'), cut


def quantity(t):
    """What the card's Result is: 'n', 'ci', 'z', 't'."""
    i = t.rfind('Result:')
    s = t[i:i + 160].lower()
    if 'minimum sample size' in s:
        return 'n'
    if 'confidence interval (' in s or 'confidence interval for the mean' in s:
        return 'ci'
    if 'critical value' in s and 'z_' in s:
        return 'z'
    # the Result line since the C5/C7 one-expression form (2026-12-15): "Result: z -value ~1.959964"
    if re.search(r'\bz ?-value', s):
        return 'z'
    if 'critical t' in s:
        return 't'
    return '?'


# ---- data and keys ----------------------------------------------------------------------------------------

def data_of(q, row):
    """The data the student copies: the last column of the first data-table in the question (stem or a
    Set cell it references), each cell rendered for this version."""
    s = (q.get('questionStatement') or '')
    s = re.sub(r'@Variable\.\w+\[([A-Z]+)\]', lambda m: str(row[colidx(m.group(1))]) if row else '', s)
    E = {str(e['index']): str(e['value']) for e in q.get('expressions') or []}     # table cells held as expressions (TH1)
    s = re.sub(r'@Expression\[(\d+)\]', lambda m: DC.fill(DC.plain(E[m.group(1)]), row) if row else DC.plain(E[m.group(1)]), s)
    m = re.search(r'<table[^>]*class="[^"]*\bdata-table\b[^"]*"[^>]*>.*?<tbody>(.*?)</tbody>', s, re.S)
    if not m:
        return None
    out = []
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', m.group(1), re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
        if tds:
            v = html.unescape(re.sub(r'<[^>]+>', '', tds[-1])).replace('−', '-').replace('{,}', '').replace(',', '')
            v = re.sub(r'\s+', '', v)
            if v:
                out.append(v)
    return out


def keys_of(st, row):
    """Every 100% answer of the part: a tuple of its boxes' values (one box, or lower and upper)."""
    out = []
    for a in st.get('answers') or []:
        if not (a.get('isCorrect') or str(a.get('credit')) == '100'):
            continue
        vals = [b.get('value') for b in a.get('textBoxes') or []] or [a.get('value')]
        tup = []
        for v in vals:
            m = DC.VAR.fullmatch(str(v or '').strip())
            tup.append(str(row[colidx(m.group(1))]).replace('−', '-') if m and row else str(v or '').strip())
        if all(re.fullmatch(NUM, x) for x in tup):
            out.append(tup)
    dp = (st.get('metadata') or {}).get('DecimalAccuracy')
    return out, (int(dp) if dp not in (None, '') else None)


# ---- per-tool parsers: each returns a dict (the commands) or a SKIP reason (str) ----------------------------

def parse_xl(t, data):
    cells = dict(re.findall('in (B\\d+) type ⟦(%s)⟧' % NUM, t))
    forms = []
    for c, f in re.findall(r'[Cc]lick ([A-Z]\d+) ,? type (.*?) and press Enter', t):
        f = typeable(f.replace('⟦', '').replace('⟧', ''))
        if not f or not f.startswith('='):
            return 'Excel formula not typeable: %r' % f
        forms.append((c, f))
    if not forms:
        return 'no Excel formula found'
    m = re.search('type the ⟦(\\d+)⟧ values in ⟦A1:A(\\d+)⟧', t)
    # since 2026-12-18: Copy Data pasted at A1, 'the column names fill row 1, and the 22 values fill B2:B23'
    pasted = re.search('the ⟦(\\d+)⟧ values fill ⟦B2:B(\\d+)⟧', t)
    if pasted:
        if int(pasted.group(2)) != int(pasted.group(1)) + 1:
            return 'Excel range B2:B%s does not hold %s values' % (pasted.group(2), pasted.group(1))
        m = pasted
    if m:
        if not data or len(data) != int(m.group(1)):
            return 'card types %s data values, the question table has %s' % (m.group(1), len(data or []))
    need = set(re.findall(r'(?<![A-Z:])B\d+', ''.join(f for _, f in forms)))
    if pasted:
        rng = 'B2:B' + pasted.group(2)
        if any(r != rng for _, f in forms for r in re.findall(r'[A-Z]+\d+:[A-Z]+\d+', f)):
            return 'Excel formula range is not the pasted range %s' % rng
        need = set()
    if need - set(cells):
        return 'cells %s have no value in the card' % sorted(need - set(cells))
    return dict(cells=cells, formulas=forms, data=data if m else None, data_at='B2' if pasted else 'A1',
                cmd=['%s=%s' % kv for kv in sorted(cells.items())] + (['A1:A%d = data' % len(data)] if m else []) +
                ['%s: %s' % cf for cf in forms])


def parse_r(t, data):
    cmds = []
    # the data list typed as text (8.3.RD1 since daed9b8f): "type mass <- c( 4500, 4450, ... ) and press Enter"
    m = re.search(r'type (\w+) <- c\( ([-\d., ]+) \) and press Enter', t)
    if m:
        vals = [v.strip() for v in m.group(2).split(',')]
        if data and vals != data:
            return 'R data list on the card differs from the question table'
        cmds.append('%s <- c( %s )' % (m.group(1), m.group(2).strip()))     # exactly as the card has it typed
    for raw in re.findall(r'[Tt]ype (⟦[^⟧]+⟧(?: with the ⟦\d+⟧ [^,;]*? in place of the dots)?|t\.test\(.*?\)\$conf\.int)\s*,?\s*and press Enter', t):
        if raw.startswith('t.test'):
            c = typeable(raw.replace('⟦', '').replace('⟧', ''))
        else:
            c = typeable(TOK.search(raw).group(1).replace('\\ldots', '...'))
            if c and '...' in c:
                if not data:
                    return 'R data command but no data table'
                c = c.replace('...', ','.join(data))
        if not c:
            return 'R command not typeable: %r' % raw
        if c.startswith('install.packages'):      # 'if there is no package called BSDA': set-up, not a value
            continue
        dl = re.fullmatch(r'\w+<-c\(([-\d.,]+)\)', c)      # since 2026-12-18 the data line is one typed <code>
        if dl and data and dl.group(1).split(',') != data:
            return 'R data list on the card differs from the question table'
        cmds.append(c)
    if not cmds:
        return 'no R command found'
    return dict(cmds=cmds, cmd=list(cmds))


def parse_sp(t, data):
    low = t.lower()
    if 'Explore' in t and 'Confidence Interval for Mean' in t:
        m = re.search('Confidence Interval for Mean (?:to|with|is) ⟦(%s)⟧' % NUM, t)
        if not data or not m:
            return 'SPSS Explore card: no data table or no confidence level'
        return dict(explore=data, level=m.group(1), cmd=['EXAMINE x, %s%% CI (%d values)' % (m.group(1), len(data))])
    if 'One-Sample Proportions' in t:
        return sp_stated(t, data)
    if 'Power Analysis' in t and 'One-Sample Binomial Test' in t:     # 8.4 minimum n, since 2026-12-18
        v = re.search('Single power value is ⟦(%s)⟧ , Population proportion is ⟦(%s)⟧ , Null value is ⟦(%s)⟧ and '
                      'Significance level is ⟦(%s)⟧' % (NUM, NUM, NUM, NUM), t)
        h = re.search('type ⟦(%s)⟧ in Specify the half-width' % NUM, t)
        if not v or not h or 'Wald' not in t:
            return 'SPSS Power card: inputs, half-width or Wald step not found'
        return dict(power1=list(v.groups()) + [h.group(1)],
                    cmd=['POWER PROPORTIONS ONESAMPLE power %s p %s null %s alpha %s, Wald half-width %s' % (v.groups() + (h.group(1),))])
    exprs = []
    for e in re.findall(r'(?:type|with|so) ⟦([^⟧]*(?:IDF|SQRT|CDF)[^⟧]*)⟧', t):
        e = typeable(e)
        if not e:
            return 'SPSS expression not typeable'
        exprs.append(e)
    if len(exprs) == 1 and '(?,?,?)' in exprs[0]:
        a = re.search('row 1, type the area ⟦(%s)⟧' % NUM, t)
        # "the mean 0, and the standard deviation 1" or, since the 2026-12 voice pass, "the mean is 0, and the
        # standard deviation is 1"
        ms = (re.search('the mean (?:is )?⟦(%s)⟧ , and the standard deviation (?:is )?⟦(%s)⟧' % (NUM, NUM), t)
              # since 2026-12-15: "the column a, 0 for the mean, and 1 for the standard deviation"
              or re.search('⟦(%s)⟧ for the mean, and ⟦(%s)⟧ for the standard deviation' % (NUM, NUM), t))
        if not a or not ms:
            return 'SPSS ?-template: area, mean or standard deviation not found'
        exprs = [exprs[0].replace('(?,?,?)', '(%s,%s,%s)' % (a.group(1), ms.group(1), ms.group(2)))]
    if not exprs:
        return 'no SPSS expression found'
    # the Decimals step: "set Decimals for t to 6" / "for n enter the value: Decimals is 6" (2026-12 wording); the
    # number is kept, so the value is judged as Data View shows it after that step
    ds = re.search(r'set Decimals for (?:⟦\w+⟧|\w+) to ⟦?(\d+)⟧?|Decimals is ⟦?(\d+)⟧?', t)
    p = dict(exprs=exprs, cmd=list(exprs), widen='widen decimals' in low or bool(ds), op=None,
             dec=int(ds.group(1) or ds.group(2)) if ds else None)
    # "Read n in Data View (X) and round it up", or since 2026-11-21 "Read n in Data View (widen Decimals in
    # Variable View to see the full value), X, and round it up" (the student then sees X at the card's places)
    # and since Hala's option 2 (2026-11-21): "Read n in Data View, X (widen Decimals in Variable View to see the
    # full value), and round it up"
    m = re.search('Read n in Data View ?(?:\\( ⟦(%s)⟧ \\)|\\(widen Decimals in Variable View to see the full value\\) ?, ⟦(%s)⟧ ,'
                  '|, ⟦(%s)⟧ \\(widen Decimals in Variable View to see the full value\\) ?,'
                  # since 2026-12-15 (finish review 1): ", X (to see the full value, in Variable View for n enter the
                  # value: Decimals is 6), and round it up"
                  '|, ⟦(%s)⟧ \\(to see the full value, in Variable View for n enter the value: Decimals is ⟦\\d+⟧ ?\\) ?,'
                  ') ?and round it up' % (NUM, NUM, NUM, NUM), t)
    if m:
        p.update(op='CEIL', shown_card=m.group(1) or m.group(2) or m.group(3) or m.group(4))
    elif 'round it up' in t:
        return 'SPSS card rounds up but its Data View read step was not understood'
    return p


def parse_ds(t, data):
    # chi-square: Inner bounds of chisqdist(df) for the area, then sqrt(K / bound) for each endpoint
    # "degrees of freedom 24" or, since the 2026-12 voice pass, "degrees of freedom is 24"
    m = re.search('degrees of freedom (?:is )?⟦(\\d+)⟧ .*?Inner region.*?Enter ⟦(%s)⟧ as the area' % NUM, t)
    if 'chi^2 distribution' in t and m:
        k = re.search('Compute ⟦\\(n-1\\)s\\^\\{2\\}=[^⟧]*=(%s)⟧' % NUM, t)
        reads = re.findall('read ⟦(%s)⟧ and ⟦(%s)⟧' % (NUM, NUM), t)
        if not k:
            return 'Desmos chi-square card: (n-1)s^2 not found'
        df, a = m.group(1), m.group(2)
        lo, hi = '(1-%s)/2' % a, '(1+%s)/2' % a
        lines = ['q_{1}=\\operatorname{chisqdist}(%s).\\operatorname{inversecdf}(%s)' % (df, lo),
                 'q_{2}=\\operatorname{chisqdist}(%s).\\operatorname{inversecdf}(%s)' % (df, hi)]
        return dict(lines=lines, read=['q_{1}', 'q_{2}', '\\sqrt{%s/q_{2}}' % k.group(1), '\\sqrt{%s/q_{1}}' % k.group(1)],
                    parts_card=list(reads[0]) if reads else [], cmd=lines + ['sqrt(%s/q2)' % k.group(1), 'sqrt(%s/q1)' % k.group(1)])
    # several lines typed one after another (z=..., then ceil(...))
    # every "On the next line" in order, the last one read (8.1 minimum sample size since 2026-12-15: z=..., then
    # n=(z*s)*(z*s)/(E*E), then ceil(n); reading the middle line gave the unrounded n and a false KEY WRONG)
    first = re.search(r'Click an empty expression line and type ⟦([^⟧]+)⟧', t)
    nxts = re.findall(r'On the next line type ⟦([^⟧]+)⟧', t)
    if first and nxts:
        a = typeable(first.group(1)); bs = [typeable(x) for x in nxts]
        if not a or not all(bs):
            return 'Desmos line not typeable'
        return dict(lines=[latex(a)] + [latex(b) for b in bs], read=[latex(a).split('=')[0], latex(bs[-1])],
                    cmd=[a] + bs, parts_from=0)
    # menu routes since 2026-12-15 (item 7 dropped the typed line): the reader rebuilds what the menu computes
    if 'z-test for proportions' in t:
        return ds_stated(t, data)
    # 2026-12-18: Inner region, 'Enter 0.95 as the area', the second bound exported and named z, then n and ceil(n)
    inner = re.search('Inner region and switch COMPUTE from Area to Bounds ; Enter ⟦(%s)⟧ as the area' % NUM, t)
    shown = re.findall('The new line shows ⟦(%s)⟧ ; Click in front of that value and type ⟦(\\w+)=⟧' % NUM, t)
    nxts = [typeable(x) for x in re.findall(r'On the next line type ⟦([^⟧]+)⟧', t)]
    if inner and shown and nxts:
        if not all(nxts):
            return 'Desmos line not typeable'
        a = inner.group(1)
        ms = re.search('mean is ⟦(%s)⟧ and stdev is ⟦(%s)⟧' % (NUM, NUM), t)
        df = re.search('degrees of freedom is ⟦(\\d+)⟧', t)
        if 'Normal distribution' in t and ms and len(shown) == 1:
            bounds = ['normaldist(%s,%s).inversecdf((1+%s)/2)' % (ms.group(1), ms.group(2), a)]
        elif 'χ' in t and df and len(shown) == 2:
            bounds = ['chisqdist(%s).inversecdf((1%s%s)/2)' % (df.group(1), s, a) for s in '-+']
        else:
            return 'Desmos Inner Bounds card: distribution values not found'
        # the exported line holds the value as the card prints it; the menu's own bound is read beside it (parts)
        named = ['%s=%s' % (n, v) for v, n in shown]
        ends = nxts if len(shown) == 2 else nxts[-1:]
        return dict(lines=[latex(x) for x in named + nxts if '=' in x], read=[latex(x) for x in bounds + ends],
                    parts_card=[v for v, _ in shown], cmd=['menu: ' + b for b in bounds] + named + nxts)
    if 't-test' in t and 'Data tab' in t and 'y_1' in t:     # pasted table, list of data y_1
        cl = re.search('(?:make sure Confidence level is|replace the value in Confidence level with) ⟦(%s)⟧' % NUM, t, re.I)
        if not data or not cl:
            return 'Desmos t-test Data card: no data table or no confidence level'
        return dict(lines=['N=[%s]' % ','.join(data), r'T_{1}=\operatorname{ttest}(N)'], level=cl.group(1),
                    read=[r'T_{1}.\operatorname{conf}(%s).\operatorname{lower}' % cl.group(1),
                          r'T_{1}.\operatorname{conf}(%s).\operatorname{upper}' % cl.group(1)],
                    cmd=['y_1 = %d values; t-test Data tab (level %s)' % (len(data), cl.group(1))])
    if 'Probability Distribution' in t and 'Normal distribution' in t and 'Bounds' in t:
        ms = re.search('mean is ⟦(%s)⟧ and stdev is ⟦(%s)⟧' % (NUM, NUM), t)
        a = re.search('Type the area ⟦(%s)⟧' % NUM, t)
        if not ms or not a:
            return 'Desmos normal Bounds card: mean, stdev or area not found'
        e = '\\operatorname{normaldist}(%s,%s).\\operatorname{inversecdf}(%s)' % (ms.group(1), ms.group(2), a.group(1))
        return dict(lines=[], read=[e], cmd=['normaldist(%s,%s).inversecdf(%s)' % (ms.group(1), ms.group(2), a.group(1))])
    if 'z-test' in t and 'Stats tab' in t and 'Confidence Interval' in t:
        v = re.search('sample size is ⟦(\\d+)⟧ , mean is ⟦(%s)⟧ and pop stdev is ⟦(%s)⟧' % (NUM, NUM), t)
        cl = re.search('(?:make sure Confidence level is|replace the value in Confidence level with|set Confidence level to) ⟦(%s)⟧'
                       % NUM, t, re.I)
        if not v or not cl:
            return 'Desmos z-test Stats card: inputs or confidence level not found'
        n_, m_, s_ = v.groups(); c_ = cl.group(1)
        z = '\\operatorname{normaldist}(0,1).\\operatorname{inversecdf}(1-(1-%s)/2)' % c_
        return dict(lines=[], read=['%s-%s\\cdot%s/\\sqrt{%s}' % (m_, z, s_, n_), '%s+%s\\cdot%s/\\sqrt{%s}' % (m_, z, s_, n_)],
                    cmd=['z interval (Desmos z-test Stats) mean %s sd %s n %s c %s' % (m_, s_, n_, c_)])
    d = re.search(r'To enter the expression directly, type ⟦([^⟧]+)⟧', t)
    if d:
        e = typeable(d.group(1))
        if not e:
            return 'Desmos expression not typeable'
        cl = re.search('(?:set Confidence level to|Confidence level is) ⟦(%s)⟧' % NUM, t)  # 'is' form: 8.1 fixes 2026-12-05
        if e.startswith(('ztest', 'ttest')):
            if not cl:
                return 'Desmos test card: no confidence level'
            # the interval's three-dot read-out is Desmos's own T.conf(level).lower / .upper (2026-11-21)
            return dict(lines=['T_{1}=' + latex(e)], level=cl.group(1), cmd=[e + ' (level %s)' % cl.group(1)],
                        read=[r'T_{1}.\operatorname{conf}(%s).\operatorname{lower}' % cl.group(1),
                              r'T_{1}.\operatorname{conf}(%s).\operatorname{upper}' % cl.group(1)])
        return dict(lines=[], read=[latex(e)], cmd=[e])
    if 'ttest(N)' in t:
        cl = re.search('(?:set Confidence level to|Confidence level is) ⟦(%s)⟧' % NUM, t)  # 'is' form: 8.1 fixes 2026-12-05
        if not data:
            return 'Desmos ttest card: no data table'
        if not cl:
            return 'Desmos ttest card: no confidence level'
        return dict(lines=['N=[%s]' % ','.join(data), r'T_{1}=\operatorname{ttest}(N)'], level=cl.group(1),
                    read=[r'T_{1}.\operatorname{conf}(%s).\operatorname{lower}' % cl.group(1),
                          r'T_{1}.\operatorname{conf}(%s).\operatorname{upper}' % cl.group(1)],
                    cmd=['N=[%d values]; ttest(N) (level %s)' % (len(data), cl.group(1))])
    # menu route only (8.2 walk 2026-12-05 removed the typed line; desmos-menu-functions-only): t-distribution,
    # Cumulative Probability, Inner region, COMPUTE Bounds, "Area is 0.98": the bounds are the
    # (1 -/+ area)/2 quantiles; the card reads the upper one (the lower one with its sign changed)
    m = re.search('t-distribution .*?degrees of freedom (?:is )?⟦(\\d+)⟧ .*?Inner region.*?Area is ⟦(%s)⟧' % NUM, t)
    if m and 'Bounds' in t:
        df, a = m.group(1), m.group(2)
        e = 'tdist(%s).inversecdf((1+%s)/2)' % (df, a)
        return dict(lines=[], read=[latex(e)], cmd=['menu: t-distribution df %s, Inner, Bounds, area %s' % (df, a)])
    return 'Desmos card: no typed expression found'


def latex(e):
    """Typed Desmos text -> LaTeX for setExpression: functions as operatorname, ^2 as ^{2}."""
    e = re.sub(r'\b(normaldist|tdist|chisqdist|ztest|ttest)\b', r'\\operatorname{\1}', e)
    e = e.replace('.inversecdf', '.\\operatorname{inversecdf}')
    e = re.sub(r'\bceil\(', r'\\operatorname{ceil}(', e)
    e = re.sub(r'^sqrt\(([^()]*)\)$', r'\\sqrt{\1}', e)
    e = re.sub(r'\^(\d+)', r'^{\1}', e)
    return e


def parse_jmp(t, data):
    m = re.search(r'(?:Enter|Formula )\s*⟦([^⟧]*(?:Quantile|Ceiling)[^⟧]*)⟧', t)
    if m:
        f = typeable(m.group(1))
        if not f:
            return 'JMP formula not typeable'
        return dict(jsl=f, cmd=[f])
    if 'ConfidenceIntervalsForProportion' in t:
        return jmp_stated(t, data)
    if 'DistributionCalculator' in t and 'Leave Distribution on Normal' in t:
        # 8.1 critical z since 2026-12-15: Normal, Mean is 0 and Std. Dev. is 1, Left tail probability p
        ms = re.search('Mean is ⟦(%s)⟧ and Std\\. Dev\\. is ⟦(%s)⟧' % (NUM, NUM), t)
        p = re.search('Left tail probability and type ⟦(%s)⟧ in Probability' % NUM, t)
        if not ms or not p:
            return 'JMP normal Distribution Calculator: mean, std. dev. or probability not found'
        f = 'Normal Quantile(%s, %s, %s)' % (p.group(1), ms.group(1), ms.group(2))
        return dict(jsl=f, cmd=[f])
    if 'DistributionCalculator' in t:
        # "Set Distribution to t and DF to 9" or, since 2026-11-21, "Distribution is t and DF is 9"
        dist = re.search(r'(?:Set Distribution to|Distribution is) (t|Chi Square) and (?:enter the value: |make sure )?DF (?:to|is) ⟦(\d+)⟧', t)
        # "... Central probability and type 0.98 in Probability" or, since the 8.2 walk (2026-12-05),
        # "choose Central probability ; Probability is 0.98"
        p = re.search('Central probability (?:and type ⟦(%s)⟧ in Probability|; (?:enter the value: )?Probability is ⟦(%s)⟧)' % (NUM, NUM), t)
        if not dist or not p:
            return 'JMP Distribution Calculator: distribution, DF or probability not found'
        pv = p.group(1) or p.group(2)
        out = dict(calc=dist.group(1), df=dist.group(2), p=pv, cmd=['%s DF %s central %s' % (dist.group(1), dist.group(2), pv)])
        if dist.group(1) == 'Chi Square':
            k = re.search('Divide ⟦\\(\\d+-1\\)\\([^⟧]*\\)(?:\\^\\{2\\})?=(%s)⟧' % NUM, t)
            v = (re.search('⟦low=(%s)⟧ , ⟦high=(%s)⟧' % (NUM, NUM), t)
                 or re.search('low = ⟦(%s)⟧ , high = ⟦(%s)⟧' % (NUM, NUM), t))
            if not k or not v:
                return 'JMP chi-square card: (n-1)s^2 or the read values not found'
            out.update(K=k.group(1), parts_card=[v.group(1), v.group(2)])
        else:
            v = re.search('Read Value beneath the options: ⟦(%s)⟧' % NUM, t)
            out.update(parts_card=[v.group(1)] if v else [])
        return out
    if 'ConfidenceIntervalsForTheMean' in t:
        # "Enter Sample Average 67, ..." or, since the 2026-12 voice pass, "Enter Sample Average is 67, ...
        # and Sample Size is 85"
        xb = re.search('Sample Average (?:is )?⟦(%s)⟧ , Population Standard Deviation (?:is )?⟦(%s)⟧ and Sample Size (?:is )?⟦(\\d+)⟧'
                       % (NUM, NUM), t)
        # "Set Confidence Level to 0.95" or, since 2026-11-21 ("**Field** is value"), "Confidence Level is 0.95"
        # and since 2026-12-15 (item 1): "Replace the value in Confidence Level with 0.90"
        c = re.search('(?:Set Confidence Level to|Confidence Level is|Replace the value in Confidence Level with) ⟦(%s)⟧'
                      % NUM, t, re.I)
        if not xb or not c:
            return 'JMP CI calculator: inputs not found'
        return dict(zci=[xb.group(1), xb.group(2), xb.group(3), c.group(1)],
                    cmd=['z interval xbar %s sigma %s n %s c %s' % (xb.group(1), xb.group(2), xb.group(3), c.group(1))])
    if 'Sample Size Explorers' in t:
        c = (re.search('type ⟦(%s)⟧ in Confidence Level' % NUM, t)
             or re.search('(?:make sure Confidence Level is|replace the value in Confidence Level with) ⟦(%s)⟧' % NUM, t, re.I))
        sd = re.search('Std Dev value under its plot and type ⟦(%s)⟧' % NUM, t)
        e = re.search('type ⟦(%s)⟧ in Margin of Error' % NUM, t)
        if not (c and sd and e):
            return 'JMP sample size explorer: inputs not found'
        return dict(ss=[c.group(1), sd.group(1), e.group(1)], cmd=['explorer c %s sd %s E %s, round up' % (c.group(1), sd.group(1), e.group(1))])
    if 'Analyze › Distribution' in t and 'Confidence Interval › ⟦' in t:
        c = re.search('Confidence Interval › ⟦(%s)⟧' % NUM, t)
        if not data:
            return 'JMP Distribution card: no data table'
        return dict(dist=data, level=c.group(1), cmd=['Distribution, Confidence Interval %s (%d values)' % (c.group(1), len(data))])
    return 'JMP card shape not recognised'


def manual_inputs(tool, t, cut=None):
    """TI-84, Minitab, Rguroo, Hawkes: the card's typed values in order (for the batch files / captures)."""
    if cut is not None:
        return [x for x in (typeable(v) for v in TOK.findall(t[:cut])) if x]
    return [x for x in (typeable(v) for v in TOK.findall(t[:t.rfind('Result:')] if 'Result:' in t else t)) if x]


PARSE = dict(xl=parse_xl, r=parse_r, sp=parse_sp, ds=parse_ds, jmp=parse_jmp)


# ---- stated-result cards (BEG4 TH9, 2026-12-03): proportion intervals and the pooled two-proportion z -------
# Used only for cards that stated_of() reads (no 'Result:' line), so the Ch 8 jobs are untouched.

def xl_stated(t, data):
    """'in B1 type 147' or 'confidence level 0.95 in B1'; formulas 'Click B4 , type =...' or 'In B6 type =...',
    typed in card order (the same cell may be retyped: 8.4 lower then upper endpoint in B4)."""
    cells = dict(re.findall('in (B\\d+) type ⟦(%s)⟧' % NUM, t))
    cells.update({c: v for v, c in re.findall('⟦(%s)⟧ in (B\\d+)' % NUM, t)})
    forms = []
    for c, f in re.findall(r'(?:[Cc]lick|[Ii]n) ([A-Z]\d+) ?,? type ⟦(=[^⟧]*)⟧', t):
        f = typeable(f)
        if not f:
            return 'Excel formula not typeable'
        forms.append((c, f))
    if not forms:
        return 'no Excel formula found'
    need = set(re.findall(r'(?<![A-Z:])B\d+', ''.join(f for _, f in forms))) - {c for c, _ in forms}
    if need - set(cells):
        return 'cells %s have no value in the card' % sorted(need - set(cells))
    return dict(cells=cells, formulas=forms, data=None,
                cmd=['%s=%s' % kv for kv in sorted(cells.items())] + ['%s: %s' % cf for cf in forms])


def r_stated(t, data):
    """Every 'type <command> and press Enter' in order ('Type' too); '..., then z and press Enter' prints z."""
    cmds = []
    for m in re.finditer(r'[Tt]ype ⟦([^⟧]+)⟧ ,? ?and press Enter(?: , then (\w+) and press Enter)?', t):
        c = typeable(m.group(1))
        if not c:
            return 'R command not typeable: %r' % m.group(1)
        cmds.append(c)
        if m.group(2):
            cmds.append(m.group(2))
    if not cmds:
        return 'no R command found'
    return dict(cmds=cmds, cmd=list(cmds))


def sp_stated(t, data):
    if 'One-Sample Proportions' in t:
        rows = re.findall('⟦(\\d+)⟧ with ⟦(\\d+)⟧', t)
        c = re.search('Coverage Level is ⟦(%s)⟧' % NUM, t)
        if len(rows) != 2 or not c or 'tick Wald' not in t or 'Weight Cases' not in t:
            return 'SPSS One-Sample Proportions card: rows, Coverage Level or Wald step not found'
        return dict(prop1=rows, level=c.group(1),
                    cmd=['outcome/wt rows %s; WEIGHT BY wt; PROPORTIONS /ONESAMPLE outcome CITYPES=WALD, %s%%'
                         % (' '.join('%s:%s' % r for r in rows), c.group(1))])
    # Compute Variable chain: each target computed in card order (p1, p2, ..., L, U)
    found = []
    for rx in (r'enter (\w+) as the Target Variable , and in Numeric Expression type ⟦([^⟧]*)⟧',
               r'type (\w+) in Target Variable and ⟦([^⟧]*)⟧ in Numeric Expression',
               r'Compute (\w+)(?: , [^;⟦]*?,)? with (?:⟦([^⟧]*)⟧|([\w.+\-*/()]+))',
               r'and (\w+) with ⟦([^⟧]*)⟧'):
        for m in re.finditer(rx, t):
            found.append((m.start(), m.group(1), next(g for g in m.groups()[1:] if g is not None)))
    chain = []
    for _, name, e in sorted(found):
        e2 = typeable(e)
        if not e2:
            return 'SPSS expression not typeable: %r' % e
        chain.append((name, e2))
    rd = re.search(r'Read (\w+)(?: and (\w+))? in Data View', t)
    dec = re.search('Decimals is ⟦(\\d+)⟧', t)
    if not chain or not rd:
        return 'SPSS Compute card: no Compute steps or no Read step'
    read = [x for x in rd.groups() if x]
    if any(r not in [n for n, _ in chain] for r in read):
        return 'SPSS Compute card: read variable never computed'
    return dict(chain=chain, read=read, dec=int(dec.group(1)) if dec else None,
                cmd=['%s = %s' % ne for ne in chain] + ['read %s' % ', '.join(read)])


def ds_stated(t, data):
    if 'z-test for proportions' not in t:
        return 'Desmos card: not a z-test for proportions'
    xs = re.findall('successes is ⟦(\\d+)⟧ and sample size is ⟦(\\d+)⟧', t)
    if not xs:
        return 'Desmos proportion card: successes / sample size not found'
    line = r'T_{1}=\operatorname{zproptest}(%s)' % ','.join(v for p in xs for v in p)
    cl = re.search('Confidence level is (?:already )?⟦(%s)⟧' % NUM, t)
    nul = re.search('null hypothesis value is ⟦(%s)⟧' % NUM, t)
    if cl and not nul:
        return dict(lines=[line], level=cl.group(1), cmd=['zproptest(%s) (level %s)' % (','.join(v for p in xs for v in p), cl.group(1))],
                    read=[r'T_{1}.\operatorname{conf}(%s).\operatorname{lower}' % cl.group(1),
                          r'T_{1}.\operatorname{conf}(%s).\operatorname{upper}' % cl.group(1)])
    if nul and 'Both' in t:
        # 'Export Diagram' adds z_1 = T_1.null(h).score (desmos_live_shots.py export_diagram, 2026-11-03)
        return dict(lines=[line], cmd=['zproptest(%s), null %s, Both: score' % (','.join(v for p in xs for v in p), nul.group(1))],
                    read=[r'T_{1}.\operatorname{null}(%s).\operatorname{score}' % nul.group(1)])
    return 'Desmos proportion card: neither a confidence level nor a two-tailed null value'


def jmp_stated(t, data):
    """The Sample Index calculators (ConfidenceIntervalsForProportion.jsl, CITwoProportions.jsl,
    TestTwoSampleProportions.jsl) are dialogs no script fills; their own formulas (read from the shipped
    scripts, JMP 19) are run with JMP's functions by automation, with the card's inputs."""
    cl = re.search('Confidence Level is ⟦(%s)⟧' % NUM, t)
    if 'ConfidenceIntervalsForProportion' in t:
        m = re.search('Number of Successes is ⟦(\\d+)⟧ and Sample Size is ⟦(\\d+)⟧', t)
        if not m or not cl or 'Normal Approximation' not in t:
            return 'JMP one-proportion calculator: inputs not found'
        x, n, c = m.group(1), m.group(2), cl.group(1)
        return dict(jslv='q = Normal Quantile(1 - (1 - %s) / 2); p = %s / %s; se = Sqrt(p * (1 - p) / %s); '
                         'res = Char(p - q * se, 30, 15) || ";" || Char(p + q * se, 30, 15);' % (c, x, n, n),
                    shows_dp=None, cmd=['ConfidenceIntervalsForProportion formula: x %s n %s c %s' % (x, n, c)])
    s = dict((k, (x, n)) for k, x, n in re.findall('Sample ⟦(\\d)⟧ Count is ⟦(\\d+)⟧ ,? ?(?:and )?Sample ⟦\\d⟧ Size is ⟦(\\d+)⟧', t))
    if set(s) != {'1', '2'}:
        return 'JMP two-proportion calculator: Sample 1 / Sample 2 counts not found'
    (x1, n1), (x2, n2) = s['1'], s['2']
    if 'CITwoProportions' in t:
        if not cl:
            return 'JMP CITwoProportions: no confidence level'
        dp = re.search('Dec is ⟦(\\d+)⟧', t)
        return dict(jslv='p1 = %s / %s; p2 = %s / %s; se = Sqrt(p1 * (1 - p1) / %s + p2 * (1 - p2) / %s); '
                         'z = Normal Quantile(1 - (1 - %s) / 2); d = p2 - p1; '
                         'res = Char(Max(-1, d - z * se), 30, 15) || ";" || Char(Min(1, d + z * se), 30, 15);'
                         % (x1, n1, x2, n2, n1, n2, cl.group(1)),
                    shows_dp=int(dp.group(1)) if dp else 4,
                    cmd=['CITwoProportions formula (p2 - p1): %s/%s, %s/%s, c %s' % (x1, n1, x2, n2, cl.group(1))])
    if 'TestTwoSampleProportions' in t:
        h = re.search('Hypothesized Difference is ⟦(%s)⟧' % NUM, t)
        if not h or 'Use Pooled Estimate' not in t:
            return 'JMP TestTwoSampleProportions: hypothesized difference or pooled option not found'
        return dict(jslv='p1 = %s / %s; p2 = %s / %s; pp = (%s + %s) / (%s + %s); '
                         'noise = Sqrt(pp * (1 - pp) / %s + pp * (1 - pp) / %s); '
                         'res = Char((p2 - p1 - %s) / noise, 30, 15);' % (x1, n1, x2, n2, x1, x2, n1, n2, n1, n2, h.group(1)),
                    shows_dp=4, cmd=['TestTwoSampleProportions formula (pooled, p2 - p1 - %s): %s/%s, %s/%s' % (h.group(1), x1, n1, x2, n2)])
    return 'JMP card shape not recognised'


PARSE_STATED = dict(xl=xl_stated, r=r_stated, sp=sp_stated, ds=ds_stated, jmp=jmp_stated)


def qname(name):
    return 'BEG 4e ' + re.sub(r'^BEG_4e_(\d+)_(\d+)_', r'\1.\2.', name)


def make_jobs(files):
    jobs, manual, skips = [], [], []
    for f in files:
        q = json.load(open(f, encoding='utf-8'))
        name = os.path.basename(f).replace('_writer.json', '')
        rows = q['variables'][0]['set'] if q.get('variables') else [None]
        E = {e['index']: e['value'] for e in q['expressions']}
        for si, st in enumerate(q['steps']):
            s = st.get('solution') or ''
            idx = [(m.start(), m.group(1) or m.group(2), m.group(0)) for m in DC.CARD_ANY.finditer(s)] + [(len(s), None, '')]
            for (a, tool, cls), (b, _, _) in zip(idx, idx[1:]):
                if tool in (None, 'table'):
                    continue
                blk = re.search(r'pan-(\w+)', cls).group(1)
                sk = {}
                for i, row in enumerate(rows):
                    # @Variable.<set>[COL] cells in the card prose (e.g. 8.3.RD1's R data list, 2026-11-21) are
                    # filled for the version; dist_cards.render fills only @Variable.V[...] and \variable cells
                    seg_ = re.sub(r'@Variable\.\w+\[([A-Z]+)\]', lambda m: str(row[colidx(m.group(1))]) if row else '', s[a:b])
                    # braced thousands separators (4{,}874{,}900) are display only: the number is 4874900
                    t = DC.render(seg_, E, row).replace('{,}', '')
                    res = result_of(t)
                    stated = None if res else stated_of(t)      # TH9 cards: no 'Result:' line (2026-12-03)
                    keys, dp = keys_of(st, row)
                    base = dict(q=name, question=qname(name), part=si + 1, block=blk, tool=tool, v=i + 1,
                                card=res, kind=quantity(t), key=keys, dp=dp)
                    if stated:
                        base.update(card=stated[0], kind=stated[1])
                        if tool in MANUAL:
                            manual.append(dict(base, inputs=manual_inputs(tool, t, stated[2]), text=t[:1500]))
                            continue
                        p = PARSE_STATED[tool](t, data_of(q, row))
                        if isinstance(p, str):
                            sk.setdefault(p, []).append(i + 1)
                            continue
                        jobs.append(dict(base, **p))
                        continue
                    if not res:
                        if tool in MANUAL:
                            manual.append(dict(base, inputs=manual_inputs(tool, t), status='no Result on card', text=t[:600]))
                        else:
                            sk.setdefault('card states no Result value', []).append(i + 1)
                        continue
                    if tool in MANUAL:
                        manual.append(dict(base, inputs=manual_inputs(tool, t), text=t[:1500]))
                        continue
                    p = PARSE[tool](t, data_of(q, row))
                    if isinstance(p, str):
                        sk.setdefault(p, []).append(i + 1)
                        continue
                    jobs.append(dict(base, **p))
                for reason, vs in sk.items():
                    line = 'SKIP %s part %d %s %s: %d of %d versions: %s' % (name, si + 1, blk, tool, len(vs), len(rows), reason)
                    print(line)
                    skips.append(dict(question=qname(name), part=si + 1, block=blk, tool=tool, versions=vs, reason=reason))
    json.dump(dict(jobs=jobs, skips=skips), open(os.path.join(OUT, 'ci_jobs.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    json.dump(manual, open(os.path.join(OUT, 'ci_manual.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    write_r(jobs)
    write_desmos(jobs)
    write_jmp(jobs)
    from collections import Counter
    print(len(jobs), 'jobs:', dict(Counter(j['tool'] for j in jobs)), '| manual rows:', dict(Counter(m['tool'] for m in manual)),
          '| skipped cards:', len(skips))


# ---- R -------------------------------------------------------------------------------------------------------

def write_r(jobs):
    with open(os.path.join(OUT, 'ci_r.R'), 'w', encoding='utf-8') as fh:
        fh.write('options(digits = 7)\n')
        fh.write('if (nzchar(Sys.getenv("TOOL_CHECK_RLIB"))) .libPaths(c(Sys.getenv("TOOL_CHECK_RLIB"), .libPaths()))\n')
        for k, j in enumerate(x for x in jobs if x['tool'] == 'r'):
            for pi, c in enumerate(j['cmds']):
                if '<-' in c:
                    fh.write('try(%s)\n' % c if 'BSDA::' in c else '%s\n' % c)
                    continue
                if 'nsize(' in c:       # nsize prints a sentence ending in the sample size and returns nothing
                    fh.write('try(local({o <- capture.output(%s); n <- tail(regmatches(paste(o, collapse = " "), gregexpr("[0-9]+(?![0-9.]*[0-9])", paste(o, collapse = " "), perl = TRUE))[[1]], 1); '
                             'cat("P%d_%d", n, "|", n, "\\n"); cat("# ", o, "\\n")}))\n' % (c, k, pi))
                    continue
                fh.write('try(local({x <- %s; cat("P%d_%d", paste(format(as.numeric(x), digits = 15), collapse = ";"), "|", '
                         'sub("^\\\\[1\\\\] *", "", capture.output(print(x))[1]), "\\n")}))\n' % (c, k, pi))


# ---- Desmos ----------------------------------------------------------------------------------------------------

def write_desmos(jobs):
    """JavaScript for the browser pane on desmos.com: each UNIQUE calculation in its own blank calculator state,
    values read with Calc.HelperExpression (the page's own Desmos engine). The interval of a z / t test is
    Desmos's own T.conf(level).lower / .upper: what the three-dot button beside the interval adds to the list
    (checked on desmos.com 2026-11-21). The run goes in the background (window.__R) because a hidden pane is
    throttled and one call can time out; poll with ci_desmos_collect.js, save its string as ci_desmos_out.json."""
    dj = [dict(k=k, lines=j.get('lines'), read=j.get('read')) for k, j in enumerate(x for x in jobs if x['tool'] == 'ds')]
    groups = {}
    for x in dj:
        groups.setdefault(json.dumps([x['lines'], x['read']]), []).append(x['k'])
    U = [json.loads(g) for g in groups]
    json.dump(list(groups.values()), open(os.path.join(OUT, 'ci_desmos_groups.json'), 'w'))
    js = ('window.__U=%s;\nwindow.__R=[]; window.__done=false;\n' % json.dumps(U, separators=(',', ':')) +
          '(async()=>{ for (const [lines, read] of window.__U) { Calc.setBlank(); Calc.setExpressions(lines.map((l,i)=>({id:"l"+i, latex:l})));\n'
          ' const hs=read.map(r=>Calc.HelperExpression({latex:r}));\n'
          ' for (let t=0;t<300;t++){ await new Promise(r=>setTimeout(r,100)); if (hs.every(h=>typeof h.numericValue==="number")) break; }\n'
          ' window.__R.push(hs.map(h=>typeof h.numericValue==="number"? h.numericValue.toPrecision(17): null)); } window.__done=true; })();\n'
          'window.__U.length\n')
    open(os.path.join(OUT, 'ci_desmos_run.js'), 'w', encoding='utf-8').write(js)
    open(os.path.join(OUT, 'ci_desmos_collect.js'), 'w', encoding='utf-8').write(
        'JSON.stringify({done: window.__done, R: window.__R})\n')
    json.dump(dj, open(os.path.join(OUT, 'ci_desmos_jobs.json'), 'w'), indent=0)


# ---- JMP -------------------------------------------------------------------------------------------------------

def write_jmp(jobs):
    out = os.path.join(OUT, 'ci_jmp_out.txt').replace('\\', '/')
    js = ['Names Default To Here(1);', 'out = "";']
    for k, j in enumerate(x for x in jobs if x['tool'] == 'jmp'):
        if 'jsl' in j:
            js.append('v = Eval(Parse("%s")); out = out || "J%d " || Char(v, 30, 15) || "\\!N";' % (j['jsl'], k))
        elif 'jslv' in j:
            js.append('%s out = out || "J%d " || res || "\\!N";' % (j['jslv'], k))
        elif 'calc' in j:
            p, df = j['p'], j['df']
            fn = 't Quantile' if j['calc'] == 't' else 'ChiSquare Quantile'
            if j['calc'] == 't':
                js.append('out = out || "J%d " || Char(%s((1+%s)/2, %s), 30, 15) || "\\!N";' % (k, fn, p, df))
            else:
                js.append('out = out || "J%d " || Char(%s((1-%s)/2, %s), 30, 15) || ";" || Char(%s((1+%s)/2, %s), 30, 15) || "\\!N";'
                          % (k, fn, p, df, fn, p, df))
        elif 'zci' in j:
            xb, sd, n, c = j['zci']
            js.append('e = Normal Quantile(1-(1-%s)/2) * %s / Sqrt(%s); out = out || "J%d " || Char(%s - e, 30, 15) || ";" || Char(%s + e, 30, 15) || "\\!N";'
                      % (c, sd, n, k, xb, xb))
        elif 'ss' in j:
            c, sd, e = j['ss']
            js.append('out = out || "J%d " || Char((Normal Quantile(1-(1-%s)/2) * %s / %s)^2, 30, 15) || "\\!N";' % (k, c, sd, e))
        elif 'dist' in j:
            js.append(('dt = New Table("ci%d", Invisible, New Column("mass", Numeric, Continuous, Values({%s}))); '
                       'dd = dt << Distribution(Continuous Distribution(Column(:mass), Confidence Interval(%s))); '
                       'm = Report(dd)[Outline Box("Confidence Intervals")][Table Box(1)] << Get As Matrix; '
                       'out = out || "J%d " || Char(m) || "\!N"; dd << Close Window; Close(dt, NoSave);') % (k, ','.join(j['dist']), j['level'], k))
    js = js[:2] + ['Try(%s, out = out || "J%s ERROR " || Char(exception_msg) || "\!N");' % (x.rstrip().rstrip(';'), re.search(r'"J(\d+)', x).group(1))
                   if re.search(r'"J(\d+)', x) else x for x in js[2:]]
    js.append('Save Text File("%s", out);' % out)
    open(os.path.join(OUT, 'ci_jmp.jsl'), 'w', encoding='utf-8').write('\n'.join(js))


def run_jmp():
    import time
    import win32com.client as W
    target = os.path.join(OUT, 'ci_jmp_out.txt')
    if os.path.exists(target):
        os.remove(target)
    j = W.Dispatch('JMP.Application')
    j.RunJSLFile(os.path.join(OUT, 'ci_jmp.jsl'))
    for _ in range(300):
        if os.path.exists(target):
            break
        time.sleep(1)
    print('JMP output', os.path.exists(target))
    try:
        print(str(j.GetLogContents)[-2000:])
    except Exception as e:
        print('no log:', e)


# ---- Excel -----------------------------------------------------------------------------------------------------

def run_excel():
    import win32com.client as W
    jobs = json.load(open(os.path.join(OUT, 'ci_jobs.json'), encoding='utf-8'))['jobs']
    xl = W.DispatchEx('Excel.Application')
    xl.Visible = False
    xl.DisplayAlerts = False
    wb = xl.Workbooks.Add()
    ws = wb.Worksheets(1)
    res = []
    try:
        for j in [j for j in jobs if j['tool'] == 'xl']:
            ws.Cells.Clear()
            ws.Columns.ColumnWidth = ws.StandardWidth
            for r, v in enumerate(j.get('data') or []):
                (ws.Cells(r + 2, 2) if j.get('data_at') == 'B2' else ws.Cells(r + 1, 1)).Value = float(v)
            for c, v in j['cells'].items():
                ws.Range(c).Formula = v
            fulls, showns = [], []
            for c, f in j['formulas']:      # typed one after another; a cell retyped is read before the next formula
                ws.Range(c).Formula2 = f
                fulls.append(repr(ws.Range(c).Value))
                showns.append(ws.Range(c).Text.strip())
            res.append(dict(j, fulls=fulls, showns=showns, version=xl.Version))
    finally:
        wb.Close(False)
        xl.Quit()
    json.dump(res, open(os.path.join(OUT, 'ci_excel.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    print('excel', len(res), 'jobs, Excel', res[0]['version'] if res else '')


# ---- SPSS ------------------------------------------------------------------------------------------------------

def run_spss():
    import tempfile
    import spss
    jobs = [j for j in json.load(open(os.path.join(OUT, 'ci_jobs.json'), encoding='utf-8'))['jobs'] if j['tool'] == 'sp']
    exprs = [e for j in jobs if 'exprs' in j for e in j['exprs']]
    spss.Submit(['NEW FILE.', 'DATA LIST FREE / v.', 'BEGIN DATA', '1', 'END DATA.'])
    for k in range(0, len(exprs), 200):
        spss.Submit(['COMPUTE x%d = %s.' % (k + n, e) for n, e in enumerate(exprs[k:k + 200])] + ['EXECUTE.'])
    fmt = spss.GetVariableFormat(1) if exprs else None      # the format SPSS gives a new computed variable
    cur = spss.Cursor()
    row = cur.fetchone()
    cur.close()
    vals = list(row[1:])
    res, k = [], 0
    for j in jobs:
        if 'exprs' in j:
            got = vals[k:k + len(j['exprs'])]
            k += len(j['exprs'])
            res.append(dict(j, fulls=[repr(v) for v in got], new_var_format=fmt))
    for j in jobs:
        if 'explore' not in j:
            continue
        outf = os.path.join(tempfile.gettempdir(), 'ci_spss_oms_%d.txt' % os.getpid())
        outx = os.path.join(tempfile.gettempdir(), 'ci_spss_oms_%d.xml' % os.getpid())
        # the data typed into a new Data View column: SPSS's default new-variable format, F8.2
        spss.Submit(['NEW FILE.', 'DATA LIST FREE / x.', 'BEGIN DATA', ' '.join(j['explore']), 'END DATA.',
                     'OMS /SELECT TABLES /IF SUBTYPES=["Descriptives"] /DESTINATION FORMAT=TEXT OUTFILE="%s" /TAG="t".' % outf,
                     'OMS /SELECT TABLES /IF SUBTYPES=["Descriptives"] /DESTINATION FORMAT=OXML OUTFILE="%s" /TAG="x".' % outx,
                     'EXAMINE VARIABLES=x /PLOT NONE /STATISTICS DESCRIPTIVES /CINTERVAL %s /MISSING LISTWISE /NOTOTAL.' % j['level'],
                     'OMSEND TAG=["t" "x"].'])
        txt = open(outf, encoding='utf-8', errors='replace').read()
        xml = open(outx, encoding='utf-8', errors='replace').read()
        lo = re.search(r'Lower Bound\s+([-\d.,]+)', txt)
        hi = re.search(r'Upper Bound\s+([-\d.,]+)', txt)
        full = [re.search(r'text="%s".*?<cell[^>]*?number="([^"]+)"' % b, xml, re.S) for b in ('Lower Bound', 'Upper Bound')]
        res.append(dict(j, showns=[lo.group(1).replace(',', '') if lo else None, hi.group(1).replace(',', '') if hi else None],
                        fulls=[m.group(1) if m else None for m in full], data_format=spss.GetVariableFormat(0),
                        oms=txt[-1500:]))
    for j in jobs:          # TH9 Compute Variable chains: each target in card order, then the read variables
        if 'chain' not in j:
            continue
        spss.Submit(['NEW FILE.', 'DATA LIST FREE / v.', 'BEGIN DATA', '1', 'END DATA.'] +
                    ['COMPUTE %s = %s.' % tuple(ne) for ne in j['chain']] + ['EXECUTE.'])
        names = [spss.GetVariableName(i).lower() for i in range(spss.GetVariableCount())]
        cur = spss.Cursor([names.index(r.lower()) for r in j['read']])
        got = cur.fetchone()
        cur.close()
        res.append(dict(j, fulls=[repr(v) for v in got]))
    for j in jobs:          # TH9 One-Sample Proportions (Wald) on two weighted rows, read via OMS
        if 'prop1' not in j:
            continue
        outf = os.path.join(tempfile.gettempdir(), 'ci_spss_prop_%d.txt' % os.getpid())
        outx = os.path.join(tempfile.gettempdir(), 'ci_spss_prop_%d.xml' % os.getpid())
        spss.Submit(['NEW FILE.', 'DATA LIST FREE / outcome wt.', 'BEGIN DATA'] + ['%s %s' % tuple(r) for r in j['prop1']] +
                    ['END DATA.', 'WEIGHT BY wt.',
                     'OMS /SELECT TABLES /IF COMMANDS=["Proportions"] /DESTINATION FORMAT=TEXT OUTFILE="%s" /TAG="t".' % outf,
                     'OMS /SELECT TABLES /IF COMMANDS=["Proportions"] /DESTINATION FORMAT=OXML OUTFILE="%s" /TAG="x".' % outx,
                     'PROPORTIONS /ONESAMPLE outcome TESTVAL=0.5 TESTTYPES=NONE CITYPES=WALD /SUCCESS VALUE=LAST '
                     '/CRITERIA CILEVEL=%s /MISSING SCOPE=ANALYSIS USERMISSING=EXCLUDE.' % j['level'],
                     'OMSEND TAG=["t" "x"].', 'WEIGHT OFF.'])
        txt = open(outf, encoding='utf-8', errors='replace').read()
        xml = open(outx, encoding='utf-8', errors='replace').read()
        res.append(dict(j, oms=txt[-3000:], oxml=xml[-20000:]))
    for j in jobs:          # 8.4 minimum n: Power Analysis > One-Sample Binomial Test, Precision, Wald
        if 'power1' not in j:
            continue
        pw, p, p0, al, h = j['power1']
        outf = os.path.join(tempfile.gettempdir(), 'ci_spss_pow_%d.txt' % os.getpid())
        spss.Submit(['OMS /SELECT ALL /DESTINATION FORMAT=TEXT OUTFILE="%s" /TAG="t".' % outf,
                     'POWER PROPORTIONS ONESAMPLE /PARAMETERS TEST=NONDIRECTIONAL POWER=%s NULL=%s ALTERNATIVE=%s '
                     'SIGNIFICANCE=%s /PRECISION HALFWIDTH=%s CITYPES=WALD.' % (pw, p0, p, al, h), 'OMSEND TAG="t".'])
        res.append(dict(j, oms=open(outf, encoding='utf-8', errors='replace').read()))
    json.dump(res, open(os.path.join(OUT, 'ci_spss.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    print('spss', len(res), 'jobs; new computed variable format', fmt)


# ---- compare ---------------------------------------------------------------------------------------------------

def places(x):
    return len(x.split('.')[1]) if '.' in x else 0


def qz(v, k):
    return D(v).quantize(D(1).scaleb(-k), rounding=ROUND_HALF_UP)


def ceil_(x):
    i = x.to_integral_value(rounding='ROUND_CEILING')
    return D(int(i))


def key_status(j, tool_vals):
    """'KEY' when the tool's values, rounded at the part's places, are one 100% answer; 'n/a (...)' for an
    intermediate card; 'KEY WRONG' otherwise."""
    keys, dp = j['key'], j['dp']
    if not keys or dp is None:
        return 'n/a (part has no numeric key)'
    if len(keys[0]) != len(tool_vals):
        return 'n/a (card gives %s, key has %d value(s))' % (j['kind'], len(keys[0]))
    got = [qz(v, dp) for v in tool_vals]
    if any(all(g == D(k) for g, k in zip(got, kt)) for kt in keys):
        return 'KEY'
    if j['kind'] in ('z', 't') and j['kind'] != 'ci':
        return 'n/a (card gives the critical %s, key is %s)' % (j['kind'], ', '.join('/'.join(kt) for kt in keys))
    return 'KEY WRONG'


def row_out(j, tool, fulls, showns, note=''):
    """Compare the last len(card) tool values with the card's Result values."""
    card = j['card']
    n = len(card)
    fulls, showns = fulls[-n:], (showns or [None] * len(fulls))[-n:]
    if len(fulls) != n:
        return dict(base(j, tool), status='ERROR: tool gave %d value(s), card %d' % (len(fulls), n))
    sts = [DC.judge(c, f, s) for c, f, s in zip(card, fulls, showns)]
    rank = {'same': 0, 'rounded': 1, 'narrow': 2, 'WRONG': 3}
    st = max(sts, key=lambda x: rank[x])
    tv = [s if s not in (None, '') else f for f, s in zip(fulls, showns)]
    ks = key_status(j, tv)
    if ks == 'KEY WRONG':
        st = 'KEY WRONG'
    return dict(base(j, tool), value=', '.join(tv), tool_full=fulls, tool_shows=showns, card_value=card, key_check=ks,
                status=st, note=note)


def base(j, tool):
    return dict(question=j['question'], part=j['part'], block=j['block'], tool=TOOLNAME[tool], version=j['v'],
                key=['/'.join(k) for k in j['key']] or None, command=' ; '.join(j.get('cmd') or []))


def compare():
    jd = json.load(open(os.path.join(OUT, 'ci_jobs.json'), encoding='utf-8'))
    jobs, skips = jd['jobs'], jd['skips']
    out = []
    done = set()
    p = os.path.join(OUT, 'ci_excel.json')
    if os.path.exists(p):
        for r in json.load(open(p, encoding='utf-8')):
            out.append(row_out(r, 'xl', r['fulls'], r['showns']))
            done.add(('xl', r['q'], r['part'], r['block'], r['v']))
    p = os.path.join(OUT, 'ci_spss.json')
    if os.path.exists(p):
        for r in json.load(open(p, encoding='utf-8')):
            if 'chain' in r:        # TH9 Compute chain: Data View at the card's Decimals (or F8.2)
                f = [D(x) for x in r['fulls']]
                dec = r['dec'] if r.get('dec') is not None else 2
                out.append(row_out(r, 'sp', [str(x) for x in f], [str(qz(x, dec)) for x in f],
                                   note='Compute chain; Data View %s at %d decimals' % (', '.join(r['read']), dec)))
            elif 'prop1' in r:      # TH9 One-Sample Proportions: the Wald row's Lower / Upper (printed + OXML full)
                cells = [re.search(r'<category text="%s"><cell[^>]*?number="([^"]+)" text="([^"]+)"' % b, r['oxml'])
                         for b in ('Lower', 'Upper')]
                if None in cells:
                    out.append(dict(base(r, 'sp'), status='ERROR: Wald bounds not found'))
                else:
                    sh = [re.sub(r'^(-?)\.', r'\g<1>0.', m.group(2)) for m in cells]
                    out.append(row_out(r, 'sp', [str(D(m.group(1))) for m in cells], sh,
                                       note='One-Sample Proportions, Wald row: printed %s, full value from OMS OXML'
                                            % ' / '.join(m.group(2) for m in cells)))
            elif 'power1' in r:     # Sample Size Based on Confidence Interval, the Wald row's N
                m = re.search(r'Sample Size Based on Confidence Interval.*?Wald\s+([\d,]+)', r['oms'], re.S)
                out.append(row_out(r, 'sp', [m.group(1).replace(',', '')], None, note='Power Analysis, Precision, Wald row N') if m
                           else dict(base(r, 'sp'), status='ERROR: Wald row N not found'))
            elif 'explore' in r:
                sh, fu = r['showns'], r.get('fulls') or [None, None]
                if None in sh or None in fu:
                    out.append(dict(base(r, 'sp'), status='ERROR: Explore bounds not found'))
                else:
                    out.append(row_out(r, 'sp', [str(D(x)) for x in fu], sh,
                                       note='Explore Descriptives table: printed %s, full value from OMS OXML; data format %s'
                                            % (' / '.join(sh), r.get('data_format'))))
            else:
                f = [D(x) for x in r['fulls']]
                fmt = r.get('new_var_format') or 'F8.2'
                dec = int(re.search(r'\.(\d+)', fmt).group(1)) if re.search(r'\.(\d+)', fmt) else 2
                if r.get('op') == 'CEIL':
                    # with the Decimals step the student widens n to the card's places
                    shown_n = str(qz(f[-1], (r.get('dec') or places(r['shown_card'])) if r.get('widen') else dec))
                    st_mid = DC.judge(r['shown_card'], str(f[-1]), shown_n)
                    rr = row_out(r, 'sp', [str(ceil_(f[-1]))], [str(ceil_(f[-1]))],
                                 note='Data View shows n as %s (%s); card says %s: %s' % (
                                     shown_n, "after the card's Decimals step" if r.get('widen') else 'new variable format ' + fmt,
                                     r['shown_card'], st_mid))
                    if st_mid == 'WRONG':
                        rr['status'] = 'WRONG (Data View value)'
                    elif st_mid == 'narrow' and rr['status'] in ('same', 'rounded'):
                        rr['status'] = 'narrow'
                    out.append(rr)
                else:
                    sh = [None] * len(f) if r.get('widen') and not r.get('dec') else [str(qz(x, r.get('dec') or dec)) for x in f]
                    out.append(row_out(r, 'sp', [str(x) for x in f], sh,
                                       note='card has the Decimals step' if r.get('widen') else 'shown at %s' % fmt))
            done.add(('sp', r['q'], r['part'], r['block'], r['v']))
    p = os.path.join(OUT, 'ci_r.txt')
    if os.path.exists(p):
        got = {}
        for line in open(p, encoding='utf-8', errors='replace'):
            # a vector (TH9 9.4: c(lower, upper)) prints 'a; b': format() pads to a common width
            m = re.match(r'P(\d+)_(\d+) (\S+(?:; *\S+)*) \| (.*)$', line.strip())
            if m:
                got.setdefault(int(m.group(1)), {})[int(m.group(2))] = ([x.strip() for x in m.group(3).split(';')], m.group(4).split())
        for k, j in enumerate(x for x in jobs if x['tool'] == 'r'):
            g = got.get(k)
            if not g:
                out.append(dict(base(j, 'r'), status='ERROR: no R output'))
                continue
            fulls = [x for i in sorted(g) for x in g[i][0]]
            showns = [x for i in sorted(g) for x in g[i][1]]
            out.append(row_out(j, 'r', fulls, showns))
            done.add(('r', j['q'], j['part'], j['block'], j['v']))
    p = os.path.join(OUT, 'ci_desmos_out.json')
    if os.path.exists(p):
        dv = json.load(open(p, encoding='utf-8'))
        if isinstance(dv, str):
            dv = json.loads(dv)
        if 'R' in dv:   # ci_desmos_collect.js: results per unique calculation, mapped back to the jobs
            groups = json.load(open(os.path.join(OUT, 'ci_desmos_groups.json')))
            dv = {str(k): r for g, r in zip(groups, dv['R']) for k in g}
        for k, j in enumerate(x for x in jobs if x['tool'] == 'ds'):
            g = dv.get(str(k))
            if g is None:
                out.append(dict(base(j, 'ds'), status='ERROR: no Desmos output'))
                continue
            if isinstance(g, dict):
                if 'lower' in g:
                    out.append(row_out(j, 'ds', [g['lower'], g['upper']], None, note='desmos.com test, level %s' % j.get('level')))
                else:
                    out.append(dict(base(j, 'ds'), status='ERROR: Desmos test not read'))
                continue
            if None in g:
                out.append(dict(base(j, 'ds'), status='ERROR: Desmos did not evaluate'))
                continue
            vals = [str(D(x)) for x in g]
            r = row_out(j, 'ds', vals, None, note='desmos.com Calc.HelperExpression')
            if j.get('parts_card'):
                ps = [DC.judge(c, f, None) for c, f in zip(j['parts_card'], vals)]
                if 'WRONG' in ps:
                    r['status'] = 'WRONG (critical values)'
                r['parts'] = list(zip(j['parts_card'], vals[:2], ps))
            out.append(r)
            done.add(('ds', j['q'], j['part'], j['block'], j['v']))
    p = os.path.join(OUT, 'ci_jmp_out.txt')
    if os.path.exists(p):
        got = {}
        for line in open(p, encoding='utf-8', errors='replace'):
            m = re.match(r'J(\d+) (.*)$', line.strip())
            if m:
                got[int(m.group(1))] = m.group(2).strip()
        for k, j in enumerate(x for x in jobs if x['tool'] == 'jmp'):
            g = got.get(k)
            if g is None:
                out.append(dict(base(j, 'jmp'), status='ERROR: no JMP output'))
                continue
            if 'jslv' in j:         # TH9: the Sample Index calculator's own formula run with JMP's functions
                vs = [str(D(x.strip())) for x in g.split(';')]
                dpj = j.get('shows_dp')
                out.append(row_out(j, 'jmp', vs, [str(qz(D(x), dpj)) for x in vs] if dpj is not None else None,
                                   note='calculator formula from the shipped .jsl run by automation (window not driven)'
                                        + ('; calculator shows Round(., %d)' % dpj if dpj is not None else '')))
            elif 'jsl' in j or 'ss' in j:
                v = D(g)
                if 'ss' in j or re.search(r'Ceiling', j.get('jsl', '')):
                    full = str(ceil_(v)) if 'ss' in j else str(v)
                    out.append(row_out(j, 'jmp', [full], [full], note='JMP value %s' % g))
                else:
                    out.append(row_out(j, 'jmp', [str(v)], None))
            elif 'calc' in j:
                vs = [D(x) for x in g.split(';')]
                if j['calc'] == 't':
                    out.append(row_out(j, 'jmp', [str(vs[0])], [str(qz(vs[0], 4))], note='calculator shows 4 decimals (card)'))
                else:
                    sh = [qz(x, 4) for x in vs]          # the calculator's 4-decimal read-out, then the card's arithmetic
                    K = D(j['K'])
                    ends = [str((K / sh[1]).sqrt()), str((K / sh[0]).sqrt())]
                    r = row_out(j, 'jmp', ends, None, note='JMP quantiles %s; endpoints from the 4-decimal read-outs' % g)
                    ps = [DC.judge(c, str(f), str(s)) for c, f, s in zip(j['parts_card'], vs, sh)]
                    if 'WRONG' in ps:
                        r['status'] = 'WRONG (read-out values)'
                    out.append(r)
            elif 'zci' in j:
                vs = g.split(';')
                out.append(row_out(j, 'jmp', vs, None))
            elif 'dist' in j:
                ns = re.findall(NUM, g)
                out.append(dict(base(j, 'jmp'), status='ERROR: JMP Distribution read not parsed', raw=g) if len(ns) < 2 else
                           row_out(j, 'jmp', ns[:2] if len(ns) == 2 else ns[1:3], None, note='Distribution report matrix %s' % g))
            done.add(('jmp', j['q'], j['part'], j['block'], j['v']))
    for s in skips:
        for v in s['versions']:
            out.append(dict(question=s['question'], part=s['part'], block=s['block'], tool=TOOLNAME[s['tool']], version=v,
                            status='SKIP: ' + s['reason']))
    json.dump(out, open(os.path.join(OUT, 'ci_report.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    from collections import Counter
    c = Counter((o['tool'], o['status']) for o in out)
    for k in sorted(c):
        print(k, c[k])
    for o in out:
        if o['status'] not in ('same', 'rounded'):
            print(json.dumps({k: o.get(k) for k in ('question', 'part', 'tool', 'version', 'status', 'value', 'card_value', 'key', 'key_check', 'note')}, ensure_ascii=False))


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
    elif mode == 'jmp':
        run_jmp()
    elif mode == 'compare':
        compare()
