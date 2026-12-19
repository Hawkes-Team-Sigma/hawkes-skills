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
    # a brace that names no column of this row stays as it is: the typed-name forms \text{SQRT}, \minorm{SD}
    # (C9, 2026-12-15) are tool words, not the columns SQRT and SD
    return re.sub(r'\{([A-Z]+)\}', lambda m: (str(row[colidx(m.group(1))]).replace('\u2212', '-')
                                              if colidx(m.group(1)) < len(row) else m.group(0)), t)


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


# ---- Program cards (BEG4 Ch 7, 2026-11-18): any step, either class order, no-version questions,
# function name in the card text, Excel worksheet cells, follow-on arithmetic (1 -, x 2, subtract). ----
CARD_ANY = re.compile(r'class="(?:qbx-)?(?:p-\w+-(\w+) (?:qbx-)?pan-\w+|pan-\w+ (?:qbx-)?p-\w+-(\w+))"')
TOK = re.compile('⟦([^⟧]*)⟧')
NUM = r'-?\d+(?:\.\d+)?'
FUNCS = r'pnorm|qnorm|ppois|dpois|pbinom|dbinom|pt|qt|pchisq|dhyper|phyper'


def html_text(h, lt_safe=False):
    """Card HTML -> text; screen-reader twins dropped, each <math> becomes one ⟦token⟧ with no inner spaces.
    lt_safe (Ch 5 JMP reader, 2026-12-02): a '<' inside a <math> (an @Variable cell holding 'q1 < X <= q2' as
    MathML) becomes '‹', so the tag strip that follows does not eat the text after it."""
    h = re.sub(r'<span class="sr-only"[^>]*>[^<]*</span>', '', h)
    un = (lambda x: html.unescape(x).replace('<', '‹')) if lt_safe else html.unescape
    h = re.sub(r'<math\b.*?</math>', lambda m: ' ⟦%s⟧ ' % un(re.sub(r'<[^>]+>', '', m.group(0))), h, flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>', ' ', h))


def render(seg, E, row, unbraced=False, lt_safe=False):
    """One version's card text: @Variable cells and @Expression values filled in, each expression a ⟦token⟧.
    unbraced: a braced number in a token ({-14}, {0.7000}) becomes the number typed (the program reader;
    ci_cards reads the braces itself, so its default render is unchanged)."""
    seg = re.sub(r'@Variable\.\w+\[([A-Z]+)\]', lambda m: str(row[colidx(m.group(1))]) if row else '', seg)
    # C9 typed names (2026-12-15): a command the student types sits in <code> (hidden from screen readers) with a
    # spoken copy beside it. Read the <code> as the typed token and drop the spoken copy; without this every R and
    # SPSS command on the C9 templates read as 'no command found' and the tool check went blind.
    seg = re.sub(r'<span aria-hidden="true">\s*<code[^>]*>(.*?)</code>\s*</span>\s*<span class="sr-only">.*?</span>',
                 # a typed '<' ('mass <- c(...)') stays escaped: the tag strip below would eat the command
                 lambda m: ' @@CODE%s@@ ' % html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).replace('<', '&lt;'), seg, flags=re.S)
    t = html_text(seg, lt_safe) if lt_safe else html_text(seg)
    t = re.sub(r'@@CODE(.*?)@@', lambda m: ' ⟦%s⟧ ' % m.group(1), t, flags=re.S)
    t = re.sub(r'@Expression\[(\d+)\]', lambda m: ' ⟦%s⟧ ' % html.unescape(fill(plain(E[int(m.group(1))]), row)) if row
               else ' ⟦%s⟧ ' % html.unescape(plain(E[int(m.group(1))])), t)
    t = t.replace('−', '-').replace('≈', '~')
    t = TOK.sub(lambda m: '⟦%s⟧' % (unbrace if unbraced else str)(re.sub(r'\s+', '', m.group(1))), t)
    return re.sub(r'\s+', ' ', t)


def unbrace(tok):
    """{-14} -> -14 inside a token (BEG4 Ch 6 braced negatives and braced cells, 2026-11-24)."""
    for _ in range(3):
        tok = re.sub(r'\{(-?\d+(?:\.\d+)?)\}', r'\1', tok)
    return tok


def step_keys(st, row):
    keys = []
    for a in st['answers']:
        if a.get('isCorrect') or str(a.get('credit')) == '100':
            m = VAR.search(a.get('value') or '')
            keys.append(str(row[colidx(m.group(1))]).replace('−', '-') if m else str(a.get('value') or '').strip())
    dp = (st.get('metadata') or {}).get('DecimalAccuracy')
    return keys, (int(dp) if dp not in (None, '') else None)


# ---- Multiple-choice keys (BEG4 Ch 6, 2026-11-24): the keyed choice gives the number (About 38.59%,
# $56, 0.0668 - about 6.7%) or is a statement ('The z-score still needs to be converted'). ----
UNITS = re.compile(r'\\unit\{[^{}]*\}|\\unitapplication|\\invistimes|\\,')


def is_mc(st):
    return bool(st.get('answers')) and not any('value' in a for a in st['answers'])


def choice_nums(text):
    """Numbers a rendered choice shows, in order: [(number, is_percent)]; only tokens that are one number."""
    out = []
    for tk in TOK.findall(text):
        pct = '\\percent' in tk
        v = UNITS.sub('', tk.replace('\\percent', ''))
        if re.fullmatch(NUM, v):
            out.append((v, pct))
    return out


def mc_info(st, E, row, sol_after):
    """The choices of an MC step for one version, and the value the Solution carries on from the cards
    (the first 'z ~ 1.645' / 'z = 1.28' after the card set), for a keyed choice that is a statement."""
    ch = []
    for a in st['answers']:
        t = render(a.get('text') or '', E, row, unbraced=True)
        ch.append(dict(text=re.sub(r'\s+', ' ', t).strip(), nums=choice_nums(t),
                       keyed=a.get('isCorrect') in (True, 'True') or str(a.get('credit')) == '100'))
    m = re.search(r'⟦z(?:~|=|\\approx)(%s)⟧' % NUM, sol_after)
    out = dict(choices=ch, carried=m.group(1) if m else None)
    if not m:   # Ch 5 (5.2.CQ10 Part 2): 'This gives ⟦0.5404⟧.' carries the cards' value into a statement key
        m = re.search('This gives ⟦(%s)⟧' % NUM, sol_after)
        if m:
            out.update(carried=m.group(1), carried_how='This gives')
    return out


AREA_FN = re.compile(r'pnorm|NORM\.S?\.?DIST|CDF\.|ppois|pbinom|pt\(|pchisq'
                     r'|dpois|dbinom|dhyper|phyper|PDF\.|POISSON\.DIST|BINOM\.DIST|HYPGEOM\.DIST', re.I)


def mc_judge(val, mc, area):
    """(ok, how). The tool's value must ROUND to the number in the keyed choice (a probability read as a
    percent when the choice is a percent), or SELECT it: the keyed choice is the one nearest to the tool's
    value, with no other choice as near. A statement key: the tool's value rounds to the value the Solution
    carries on (z ~ 1.645)."""
    val = D(val)
    keyed = [c for c in mc['choices'] if c['keyed']]
    if len(keyed) != 1:
        return False, '%d keyed choices' % len(keyed)
    kc = keyed[0]
    if not kc['nums']:
        c = mc['carried']
        if c is None:
            return False, 'keyed choice is a statement and the Solution carries no value from the cards'
        ok = q(val, places(c)) == D(c)
        if mc.get('carried_how'):
            return ok, 'keyed choice is a statement; the tool\'s value %s the Solution\'s \'%s %s\'' % (
                'rounds to' if ok else 'does NOT round to', mc['carried_how'], c)
        return ok, 'keyed choice is a statement; the tool\'s value %s the Solution\'s z ~ %s' % (
            'rounds to' if ok else 'does NOT round to', c)
    for num, pct in kc['nums']:
        v = val * 100 if (pct and area) else val
        if q(v, places(num)) == D(num):
            return True, 'rounds to the keyed choice %s%s' % (num, '%' if pct else '')
    # a sentence that happens to hold a number (6.4.RD3 'the lowest 5%', RD4 'the cumulative area should be 0.9500')
    # is a statement: when some choice gives no number, 'nearest' compares unlike things and proves nothing
    # (2026-11-30: it passed 42 values and failed 6 of 48 right ones)
    if any(not c['nums'] for c in mc['choices']):
        c = mc['carried']
        if c is None:
            return False, 'keyed choice is a statement and the Solution carries no value from the cards'
        ok = q(val, places(c)) == D(c)
        return ok, 'keyed choice is a statement; the tool\'s value %s the Solution\'s z ~ %s' % (
            'rounds to' if ok else 'does NOT round to', c)
    num, pct = kc['nums'][0]
    v = val * 100 if (pct and area) else val
    d = sorted((abs(v - D(c['nums'][0][0])), c['keyed'], c['nums'][0][0]) for c in mc['choices'] if c['nums'])
    if d and d[0][1] and (len(d) == 1 or d[1][0] > d[0][0]):
        return True, 'selects the keyed choice %s%s (nearest to the tool\'s %s; next nearest %s)' % (
            num, '%' if pct else '', v.normalize(), d[1][2] if len(d) > 1 else '-')
    return False, 'tool\'s %s does not round to or select the keyed choice %s (nearest: %s)' % (v, num, d[0][2] if d else '-')


# ---- Chapter 5 shapes (BEG4 5.1-5.4, 2026-12-02): binomial / Poisson / hypergeometric worksheet cards
# ('x (successes) ⟦0⟧ in row 1' or 'In row 1, the label is .. and the value is ⟦2⟧'; 'Click B4, type ⟦=..⟧';
# 'To enter the formula directly, type ⟦=..⟧ in an empty cell', run as a second Excel job), R 'type ⟦dbinom(..)⟧'
# or '⟦1-pbinom(..)⟧', SPSS '⟦PDF.BINOM(?,?,?)⟧' filled from 'Change the ?s: ..' / 'Replace the four question
# marks in order: ..' ('make the expression ⟦1-CDF..⟧' for a greater-than), and the expected-value cards of
# 5.1.CQ2 (SUMPRODUCT, sum(x*p), SPSS Weight Cases + mean). Only cards the earlier readers could not take reach
# this code, so the Ch 6 / Ch 7 jobs are unchanged. ----
def ch5_program(tool, t, low, card, ch5):
    p = dict(card=card, parts_card=[], op=None, **ch5)
    if tool == 'xl':
        cells = {}
        for c, v in re.findall('in (B\\d+) type ⟦(%s)⟧' % NUM, t):
            cells[c] = v
        # 'the sample size, ⟦61⟧ , in row 3' (BEG4 7.3 walk #47, 2026-12-03) as well as '⟦61⟧ in row 3'
        for v, r in re.findall('⟦(%s)⟧ ?,? in row (\\d+)' % NUM, t):
            cells['B' + r] = v
        for r, v in re.findall('[Ii]n row (\\d+), the label is [^⟦;]*?and the value is ⟦(%s)⟧' % NUM, t):
            cells['B' + r] = v
        forms = re.findall(r'Click (B\d+) ?,? type ⟦(=[^⟧]+)⟧ and press Enter', t)
        if len(forms) != 1:
            return 'Excel: %d worksheet formulas (Click Bn, type ..) found, expected 1' % len(forms)
        need = set(re.findall(r'B\d+', forms[0][1]))
        if need - set(cells):
            return 'cells %s have no value in the card' % sorted(need - set(cells))
        p.update(cells=cells, formulas=forms, autofit=[])
        p['cmd'] = ['%s=%s' % (c, v) for c, v in sorted(cells.items())] + ['%s: %s' % cf for cf in forms]
        m = re.search('To enter the formula directly, type ⟦(=[^⟧]+)⟧ in an empty cell', t)
        if m:
            p['direct'] = m.group(1)
        typed = [forms[0][1]] + ([m.group(1)] if m else [])
    elif tool == 'r':
        cmds = [tk for tk in re.findall('(?:type|Type) ⟦([^⟧]+)⟧', t) if re.search(r'\b(%s)\(' % FUNCS, tk)]
        if len(cmds) != 1:
            return 'R: %d commands found (type ⟦dbinom(..)⟧), expected 1' % len(cmds)
        p.update(cmds=cmds, cmd=list(cmds))
        typed = cmds
    else:
        tm = re.search(r'⟦((?:CDF|PDF)\.(?:BINOM|POISSON|HYPER))\((\?(?:,\?)*)\)⟧', t)
        if not tm:
            return 'SPSS: no CDF./PDF. ?-template found'
        nq = tm.group(2).count('?')
        fm = re.search(r'(?:Change the \?s:|Replace the \w+ question marks in order:)(.*?)(?: ; |$)', t[tm.end():])
        if not fm:
            return 'SPSS: no "Change the ?s" / "Replace the question marks" step'
        vals = []
        for tk in TOK.findall(fm.group(1)):
            mm = re.fullmatch(r'(?:\\lambda=)?(%s)' % NUM, tk)
            if not mm:
                return 'SPSS: a value for a ? is not a number: %r' % tk
            vals.append(mm.group(1))
        if len(vals) != nq:
            return 'SPSS: the template has %d ?s but the card gives %d values' % (nq, len(vals))
        e = '%s(%s)' % (tm.group(1), ','.join(vals))
        mm = re.search(r'make the expression ⟦([^⟧]+)⟧', t)
        if mm:   # the expression the student finally types is run; a mismatch with the filled template is noted
            if mm.group(1) != '1-' + e:
                p['note'] = 'the card\'s made expression %s is not 1-%s' % (mm.group(1), e)
            e = mm.group(1)
        elif 'subtract' in low:
            return 'SPSS follow-on step not understood'
        p.update(cmds=[e], cmd=[e])
        typed = [e]
    bad = [c for c in typed if '\\' in c or '{' in c]
    if bad:
        return 'typeset LaTeX left in the command (not typeable): %s' % bad[0]
    if tool != 'sp' and 'subtract' in low:
        # 'Subtracting the cumulative probability from ⟦1⟧ gives P(X≥9)' explains a command that already has 1-
        if not (re.search('subtracting the cumulative probability from ⟦1⟧ gives', low)
                and all(re.match(r'=?1-', c) for c in typed)):
            return '1 command, follow-on step not understood'
    return p


def ev_program(tool, t, card):
    """5.1.CQ2 expected value: Excel SUMPRODUCT of two typed ranges, R sum(x*p), SPSS Weight Cases + mean
    (the SPSS card gives no values: make_prog_jobs takes them from the same version's Excel card)."""
    p = dict(card=card, parts_card=[], op=None)
    if tool == 'xl':
        m = re.search(r'Type the outcomes ⟦([^⟧]+)⟧ into A1:A(\d+) and the probabilities ⟦([^⟧]+)⟧ into B1:B(\d+)', t)
        f = re.search(r'[Ii]n an empty cell,? type ⟦(=[^⟧]+)⟧', t)
        if not m or not f:
            return 'E(X) card: outcomes / probabilities ranges or the formula not found'
        xs, ps = ev_list(m.group(1)), ev_list(m.group(3))
        if len(xs) != int(m.group(2)) or len(ps) != int(m.group(4)) or len(xs) != len(ps):
            return 'E(X) card: %d outcomes into A1:A%s, %d probabilities into B1:B%s' % (len(xs), m.group(2), len(ps), m.group(4))
        cells = dict([('A%d' % (k + 1), v) for k, v in enumerate(xs)] + [('B%d' % (k + 1), v) for k, v in enumerate(ps)])
        p.update(cells=cells, formulas=[('D1', f.group(1))], autofit=[])
        p['cmd'] = ['%s=%s' % cv for cv in sorted(cells.items())] + ['D1: ' + f.group(1)]
        typed = [f.group(1)]
    elif tool == 'r':
        setup = ['%s<-%s' % a for a in re.findall(r'⟦(\w+)\\leftarrow(c\([^⟧]*\))⟧', t)]
        cmds = re.findall(r'Type ⟦(sum\([^⟧]+\))⟧', t)
        if len(setup) != 2 or len(cmds) != 1:
            return 'E(X) card: R assignments (x <- c(..), p <- c(..)) or sum(..) not found'
        p.update(setup=setup, cmds=cmds, cmd=setup + cmds)
        typed = setup + cmds
    else:
        m = re.search(r'enter each probability as a whole number out of ⟦(\d+)⟧', t)
        if not (m and 'Weight Cases' in t and re.search(r'Read the Mean', t)):
            return 'E(X) card: SPSS Weight Cases / Read the Mean steps not found'
        p.update(ev_sp=dict(scale=m.group(1)), cmds=[], cmd=['WEIGHT BY f (f = probability x %s); MEAN of x' % m.group(1)])
        return p
    bad = [c for c in typed if '{' in c or '\\' in c]
    if bad:
        return 'typeset LaTeX left in the command (not typeable): %s' % bad[0]
    return p


def ev_list(tok):
    return [v for v in tok.replace('{,}', '').split(',') if v != '']


def program(tool, t):
    """Parse one rendered card. Returns dict(cells, formulas | cmds, rows, op, card, parts_card) or a SKIP reason (str)."""
    low = t.lower()
    toks = TOK.findall(t)
    if not toks:
        return 'no values in card'
    # Ch 5 (2026-12-02): 'Read the result: ⟦0.3603967⟧ ; Rounded, the probability is ⟦0.3604⟧' - the card's
    # tool value is the read value; the rounded (or percent) line is checked against the tool's full value too
    m5 = re.search(r'⟦(%s)⟧ [.;]? ?(?:Rounded|Rounding)\b[^⟦]*⟦(%s)(\\percent)?⟧[^⟦]*$' % (NUM, NUM), t)
    ev = re.fullmatch(r'E\(X\)=(%s)' % NUM, toks[-1])   # 5.1.CQ2 'Read ⟦E(X)=28⟧'
    if ev:
        return ev_program(tool, t, ev.group(1))
    ch5 = {}
    if m5:
        ch5 = dict(card_rounded=m5.group(2), card_rounded_pct=bool(m5.group(3)))
        toks[-1] = m5.group(1)
    toks[-1] = UNITS.sub('', toks[-1])   # a Result with its unit (1317.475309 points, BEG4 6.4.RD2 2026-11-24)
    mcard = re.findall(NUM, toks[-1])
    if not mcard or not re.fullmatch(r'[-\d.=~]+', toks[-1]):
        return 'last value is not a number: %r' % toks[-1]
    card = mcard[-1]
    p = ch5_program(tool, t, low, card, ch5) if ch5 else None
    if p is not None:
        return p
    parts_card = []
    for tk in toks:
        m = re.fullmatch(r'(%s)-(%s)[=~](%s)' % (NUM, NUM, NUM), tk)
        if m:
            parts_card = [m.group(1), m.group(2)]
    m = re.search('boundary, ⟦(%s)⟧' % NUM, t)
    if m and not parts_card:
        parts_card = [m.group(1)]
    p = dict(card=card, parts_card=parts_card, op=None)
    if tool == 'xl':
        cells = {}
        for c, v in re.findall('in (B\\d+) type ⟦(%s)⟧' % NUM, t):
            cells[c] = v
        for v, r in re.findall('⟦(%s)⟧ ?,? in row (\\d+)' % NUM, t):   # also 'size, ⟦61⟧ , in row 3'
            cells['B' + r] = v
        forms = [(c, re.sub('[\\s⟦⟧]', '', f)) for c, f in re.findall(r'Click (B\d+) ,? type (.*?) and press Enter', t)]
        if not forms:   # Ch 6: 'In a cell, type ⟦=NORM.INV(..)⟧', 'In one cell ... In another cell, type ⟦..⟧'
            forms = [('D%d' % (k + 1), f) for k, f in
                     enumerate(re.findall(r'In (?:a|one|another) cell,? type ⟦(=[^⟧]+)⟧', t))]
        if not forms or not all(f.startswith('=') for _, f in forms):
            return 'no Excel formula found'
        need = set(re.findall(r'B\d+', ''.join(f for _, f in forms)))
        if need - set(cells):
            return 'cells %s have no value in the card' % sorted(need - set(cells))
        # a card that has the student widen a column ("Double-click the line between the B and C column
        # headings") is read after Excel's AutoFit of that column, as the student sees it (7.2.CQ5, 2026-11-18)
        p.update(cells=cells, formulas=forms,
                 autofit=re.findall(r'line between the\s+([A-Z])\s+and\s+[A-Z]\s+column headings', t))
        n = len(forms)
        p['cmd'] = ['%s=%s' % (c, v) for c, v in sorted(cells.items())] + ['%s: %s' % cf for cf in forms]
    elif tool == 'r':
        cmds = []
        for fn, tk in re.findall('(?:type|Type) (?:(%s) )?⟦([^⟧]+)⟧' % FUNCS, t):
            c = (fn or '') + tk
            if re.search(r'\b(%s)\(' % FUNCS, c):
                cmds.append(c)
        if len(cmds) == 1 and 'subtract the second from the first' in low:
            more = [tk for tk in toks if re.match(r'(%s)\(' % FUNCS, tk) and tk not in cmds]
            cmds += more[:1]
        if not cmds:
            return 'no R command found'
        p.update(cmds=cmds, cmd=list(cmds))
        n = len(cmds)
    else:
        rows = re.findall('row (?:1, )?type (?:the area )?⟦(%s)⟧' % NUM, t)
        m = re.search('type ⟦(%s)⟧ in row 1 and ⟦(%s)⟧ in row 2' % (NUM, NUM), t)
        if m:
            rows = [m.group(1), m.group(2)]
        m = re.search('in row 2 type ⟦(%s)⟧' % NUM, t)
        if m:
            rows = rows[:1] + [m.group(1)]
        m = re.search('type both bounds, ⟦(%s)⟧ and ⟦(%s)⟧ , in rows ⟦1⟧ and ⟦2⟧' % (NUM, NUM), t)
        if m:
            rows = [m.group(1), m.group(2)]
        ex = re.findall('Enter (CDF\\.NORMAL )?⟦([^⟧]+)⟧', t)
        m = re.search('IDF\\.NORMAL \\(\\?,\\?,\\?\\) in order: the column \\w+ , the mean is ⟦(%s)⟧ and the '
                      'standard deviation is ⟦(%s)⟧' % (NUM, NUM), t)
        if m and not ex:   # Ch 6 inverse cards: the template's three ? replaced by the column, mean, SD
            ex = [('', 'IDF.NORMAL(z,%s,%s)' % (m.group(1), m.group(2)))]
        if len(ex) != 1 or not rows:
            return 'SPSS expression or Data View rows not found (%d expressions, rows %s)' % (len(ex), rows)
        e = (ex[0][0].strip() + ex[0][1]) if ex[0][0] else ex[0][1]
        if '\\' in e or '{' in e:
            return 'typeset LaTeX left in the command (not typeable): %s' % e
        if not re.search(r'[CI]DF\.\w+\(', e) or not re.search(r'\(z,', e):
            return 'SPSS expression is not CDF.xxx(z, ...) or IDF.xxx(z, ...): %s' % e
        if re.search('subtract it from ⟦1⟧', t):
            e = '1-' + e
        elif re.search('multiply the whole expression by ⟦2⟧', t):
            e = '2*' + e
        elif 'subtract it' in low or 'multiply the whole' in low:
            return 'SPSS follow-on step not understood'
        if len(rows) == 2:
            if 'p(upper)-p(lower)' in low.replace(' ', '') or 'p\\left(\\text{upper}' in low:
                rows = sorted(rows, key=lambda v: -float(v))      # upper bound's row first
            elif 'subtract the second from the first' not in low:
                return 'two Data View rows but no subtraction order'
            p['op'] = 'SUB'
        p.update(cmds=[re.sub(r'\(z,', '((%s),' % v, e) for v in rows])
        p['cmd'] = list(p['cmds'])
        return p
    # Excel / R follow-on arithmetic the card has the student do on the shown value
    bad = [c for c in p['cmd'] if '\\' in c or '{' in c]
    if bad:
        return 'typeset LaTeX left in the command (not typeable): %s' % bad[0]
    if n == 2 and 'subtract the second from the first' in low:
        p['op'] = 'SUB'
    elif n == 1 and re.search('subtract (?:that cumulative area|the result|that area|it) from ⟦1⟧', t, re.I):
        p['op'] = 'ONEMINUS'
    elif n == 1 and re.search('multiply that area by ⟦2⟧', low):
        p['op'] = 'TIMES2'
    elif n != 1 or 'subtract' in low or 'multiply' in low:
        return '%d commands, follow-on step not understood' % n
    return p


def make_prog_jobs(f, q, name, legacy_tools):
    jobs, rows = [], (q['variables'][0]['set'] if q.get('variables') else [None])
    E = {e['index']: e['value'] for e in q['expressions']}
    for si, st in enumerate(q['steps']):
        s = st.get('solution') or ''
        idx = [(m.start(), m.group(1) or m.group(2)) for m in CARD_ANY.finditer(s)] + [(len(s), None)]
        for (a, tool), (b, _) in zip(idx, idx[1:]):
            if tool not in ('xl', 'r', 'sp') or (si == 0 and tool in legacy_tools):
                continue
            skips = {}
            last_card = [m.start() for m in CARD_ANY.finditer(s)][-1]
            for i, row in enumerate(rows):
                p = program(tool, render(s[a:b], E, row, unbraced=True))
                if isinstance(p, dict) and 'ev_sp' in p:   # 5.1.CQ2: the SPSS card's data are the Excel card's
                    xl = [(a2, b2) for (a2, t2), (b2, _) in zip(idx, idx[1:]) if t2 == 'xl']
                    px = program('xl', render(s[xl[0][0]:xl[0][1]], E, row, unbraced=True)) if xl else 'no Excel card'
                    if isinstance(px, str):
                        p = 'E(X) card: SPSS data taken from the Excel card, which was not read (%s)' % px
                    else:
                        n_ = len(px['cells']) // 2
                        p['ev_sp'].update(x=[px['cells']['A%d' % (k + 1)] for k in range(n_)],
                                          p=[px['cells']['B%d' % (k + 1)] for k in range(n_)])
                mc = mc_info(st, E, row, render(s[last_card:], E, row, unbraced=True)) if is_mc(st) else None
                keys, dp = ([c['text'] for c in mc['choices'] if c['keyed']], None) if mc else step_keys(st, row)
                if isinstance(p, dict) and 'direct' in p:   # Ch 5: the card's second Excel route, one formula in a cell
                    d_ = p.pop('direct')
                    pd = dict(p, cells={}, formulas=[('D1', d_)], cmd=['D1: ' + d_], route='direct')
                    p = [dict(p, route='worksheet'), pd]
                if isinstance(p, list):
                    if mc or not keys or dp is None:
                        if not mc:
                            skips.setdefault('nokey', [[], 'step has no 100% key or no DecimalAccuracy'])[0].append(i + 1)
                            continue
                    for pp in p:
                        if mc:
                            jobs.append(dict(pp, q=name, part=si + 1, tool=tool, v=i + 1, kind='prog', key=keys, dp=None,
                                             mc=mc, area=bool(AREA_FN.search(' '.join(pp['cmd'])))))
                        else:
                            jobs.append(dict(pp, q=name, part=si + 1, tool=tool, v=i + 1, kind='prog', key=keys, dp=dp))
                    continue
                if not isinstance(p, str) and mc:
                    jobs.append(dict(p, q=name, part=si + 1, tool=tool, v=i + 1, kind='prog', key=keys, dp=None, mc=mc,
                                     area=bool(AREA_FN.search(' '.join(p['cmd'])))))
                    continue
                if isinstance(p, str) or not keys or dp is None:
                    reason = p if isinstance(p, str) else 'step has no 100% key or no DecimalAccuracy'
                    skips.setdefault(re.sub(r':.*', '', reason), [[], reason])[0].append(i + 1)
                    continue
                jobs.append(dict(p, q=name, part=si + 1, tool=tool, v=i + 1, kind='prog', key=keys, dp=dp))
            for vs, reason in skips.values():   # one line per card and reason; a skip is never counted as checked
                print('SKIP', name, 'part', si + 1, tool, '%d of %d versions:' % (len(vs), len(rows)), reason[:160])
    return jobs


def make_jobs(files):
    jobs = []
    for f in files:
        q = json.load(open(f, encoding='utf-8'))
        name = os.path.basename(f).replace('_writer.json', '')
        E, C = cards(q)
        if is_mc(q['steps'][0]):   # Ch 6: the 5.3/6.2 reader needs a typed key; MC parts are read per version
            C = {}
        if not C:
            jobs += make_prog_jobs(f, q, name, set())
            continue
        # Ch 5 (2026-12-02): the program reader takes every Part 1 card first (it runs the worksheet and the
        # direct formula, checks the read and the rounded values, every 100% key); the 5.3/6.2 reader below only
        # gets a card the program reader could not read, and a card neither reads prints SKIP (never a crash)
        jobs_prog = make_prog_jobs(f, q, name, set())
        done = {j['tool'] for j in jobs_prog if j['part'] == 1}
        C = {t_: v_ for t_, v_ in C.items() if t_ in ('xl', 'r', 'sp') and t_ not in done}
        if C:
            print('LEGACY', name, 'part 1: the 5.3/6.2 reader tries', sorted(C))
        S = q['variables'][0]['set']
        kc, dp = key_col(q)
        for tool in ('xl', 'r', 'sp'):
            if tool not in C:
                continue
            try:
                legacy_jobs(jobs, name, tool, C[tool], E, S, kc, dp)
            except Exception as ex:
                print('SKIP', name, 'part 1', tool, 'all %d versions: the 5.3/6.2 reader failed: %r' % (len(S), ex))
        jobs += jobs_prog
    write_jobs(jobs)


def legacy_jobs(jobs, name, tool, ctool, E, S, kc, dp):
    if True:
        if True:
            exprs, text, seg = ctool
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
                return
            if tool != 'sp' or cmd[-1] != 'SUBTRACT6':
                cmd = cmd[-1:]
            for i, row in enumerate(S):
                jobs.append(dict(q=name, tool=tool, v=i + 1, cmd=[fill(c, row) for c in cmd],
                                 card=row[colidx(rc)], card_col=rc, key=row[colidx(kc)], dp=dp))


def write_jobs(jobs):
    json.dump(jobs, open(os.path.join(OUT, 'dist_jobs.json'), 'w'), indent=0)
    rj = [j for j in jobs if j['tool'] == 'r' and j.get('kind') != 'prog']
    with open(os.path.join(OUT, 'dist_r.R'), 'w') as fh:
        # full value at 15 digits; the shown value as the console prints it at R's default (7 significant digits)
        for k, j in enumerate(rj):
            fh.write('cat(%d, format(%s, digits=15), "|", capture.output(print(%s)), "\\n")\n' % (k, j['cmd'][0], j['cmd'][0]))
        for k, j in enumerate(x for x in jobs if x['tool'] == 'r' and x.get('kind') == 'prog'):
            for c in j.get('setup') or []:   # 5.1.CQ2: x <- c(..), p <- c(..) before sum(x*p)
                fh.write('%s\n' % c)
            for pi, c in enumerate(j['cmds']):
                fh.write('cat("P%d_%d", format(%s, digits=15), "|", capture.output(print(%s)), "\\n")\n' % (k, pi, c, c))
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
            if j.get('kind') == 'prog':   # type the card's values into column B, its formulas into the cells it names
                ws.Cells.Clear()
                for c, v in j['cells'].items():
                    ws.Range(c).Formula = v
                for c, f in j['formulas']:
                    ws.Range(c).Formula2 = f
                ws.Columns.ColumnWidth = ws.StandardWidth
                for col_ in j.get('autofit') or []:
                    ws.Columns(col_).AutoFit()
                res.append(dict(j, fulls=[repr(ws.Range(c).Value) for c, _ in j['formulas']],
                                showns=[ws.Range(c).Text.strip() for c, _ in j['formulas']]))
                continue
            ws.Range('D1').Formula2 = j['cmd'][0]
            res.append(dict(j, full=repr(ws.Range('D1').Value), shown=ws.Range('D1').Text.strip()))
    finally:
        wb.Close(False)
        xl.Quit()
    json.dump(res, open(os.path.join(OUT, 'dist_excel.json'), 'w'), indent=0)
    print('excel', len(res))


def run_spss():
    import spss
    alljobs = [j for j in json.load(open(os.path.join(OUT, 'dist_jobs.json'))) if j['tool'] == 'sp']
    jobs = [j for j in alljobs if 'ev_sp' not in j]
    evjobs = [j for j in alljobs if 'ev_sp' in j]
    exprs = []
    for j in jobs:
        exprs += j['cmds'] if j.get('kind') == 'prog' else [c for c in j['cmd'] if c != 'SUBTRACT6']
    spss.Submit(['NEW FILE.', 'INPUT PROGRAM.', 'COMPUTE v = 1.', 'END CASE.', 'END FILE.', 'END INPUT PROGRAM.', 'EXECUTE.'])
    spss.Submit(['COMPUTE x%d = %s.' % (k, e) for k, e in enumerate(exprs)] + ['EXECUTE.'])
    cur = spss.Cursor()
    row = cur.fetchone()
    cur.close()
    vals = list(row[1:])
    # Ch 5 (2026-12-02): a card that reads p in Data View at the widened Decimals gets the cell as SPSS formats it
    # (STRING(x, F24.d), d = the card's places): SPSS rounds the double with its own fuzz, so PDF.BINOM(2,6,0.3) =
    # 0.32413499999999984 shows .32414, which rounding the double half-up would call 0.32413
    fmt, k = {}, 0
    for j in jobs:
        n = len(j['cmds']) if j.get('kind') == 'prog' else len([c for c in j['cmd'] if c != 'SUBTRACT6'])
        if j.get('kind') == 'prog' and j.get('card_rounded') and n == 1:
            fmt[k] = places(j['card'])
        k += n
    shown_fmt = {}
    if fmt:
        spss.Submit(['STRING s%d (A24).' % i for i in fmt] +
                    ['COMPUTE s%d = STRING(x%d, F24.%d).' % (i, i, d) for i, d in fmt.items()] + ['EXECUTE.'])
        cur = spss.Cursor()
        row2 = cur.fetchone()
        cur.close()
        for i, s_ in zip(fmt, row2[1 + len(exprs):]):
            s_ = s_.strip()
            shown_fmt[i] = ('-0' + s_[1:] if s_.startswith('-.') else '0' + s_ if s_.startswith('.') else s_)
    res, k = [], 0
    for j in jobs:
        n = len(j['cmds']) if j.get('kind') == 'prog' else len([c for c in j['cmd'] if c != 'SUBTRACT6'])
        got = vals[k:k + n]
        k0, k = k, k + n
        if j.get('kind') == 'prog':   # SPSS shows a value at the Decimals the student sets: the card's places
            res.append(dict(j, fulls=[repr(v) for v in got], showns=[shown_fmt.get(k0)] if k0 in shown_fmt else [None] * n))
        elif j['cmd'][-1] == 'SUBTRACT6':   # what the card has the student do: two values shown at 6 places, subtracted
            q6 = [D(repr(v)).quantize(D('0.000001'), ROUND_HALF_UP) for v in got]
            res.append(dict(j, full=repr(got[0] - got[1]), shown=str(q6[0] - q6[1]), parts=[repr(v) for v in got]))
        else:
            res.append(dict(j, full=repr(got[0]), shown=None))
    for j in evjobs:   # 5.1.CQ2: x and f = probability x 100 (the card's 'whole number out of 100'), WEIGHT BY f, mean of x
        sc = D(j['ev_sp']['scale'])
        fs = [D(v) * sc for v in j['ev_sp']['p']]
        lines = ['%s %s' % (x, '{:f}'.format(f.normalize())) for x, f in zip(j['ev_sp']['x'], fs)]
        spss.Submit(['NEW FILE.', 'DATA LIST FREE / x f.', 'BEGIN DATA.'] + lines + ['END DATA.', 'WEIGHT BY f.',
                     'COMPUTE one = 1.', 'AGGREGATE /OUTFILE=* /BREAK=one /m=MEAN(x).', 'EXECUTE.'])
        cur = spss.Cursor()
        m = cur.fetchone()[-1]
        cur.close()
        spss.Submit(['WEIGHT OFF.'])
        res.append(dict(j, fulls=[repr(m)], showns=[None],
                        f_whole=all(f == f.to_integral_value() for f in fs), f_values=['{:f}'.format(f.normalize()) for f in fs]))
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


# ---- JMP (BEG4 Ch 6, 2026-11-24): JMP's own functions by automation (JMP.Application RunJSLFile, no dialog).
# Distribution Calculator cards (Mean, Std. Dev., 'X > q' / 'X < q' / 'q1 < X <= q2', Value) run as
# Normal Distribution(); Normal Quantile cards run the card's own formula. A separate job file, so the
# Excel / R / SPSS job file (dist_jobs.json) is unchanged. ----
def jmp_program(t):
    m = re.search('⟦(NormalQuantile\\(%s,%s,%s\\))⟧' % (NUM, NUM, NUM), t)
    toks = TOK.findall(t)
    last = UNITS.sub('', toks[-1]) if toks else ''
    card = last if re.fullmatch(NUM, last) else None
    if card is None:
        return 'last value is not a number'
    if m:
        f = m.group(1)
        return dict(cmds=['Normal Quantile' + f[len('NormalQuantile'):]], cmd=[f], card=card, parts_card=[], op=None)
    mm = re.search('Mean is ⟦(%s)⟧ and Std\\. Dev\\. is ⟦(%s)⟧' % (NUM, NUM), t)
    if not mm or 'Normal' not in t:
        return 'not a Normal Distribution Calculator or Normal Quantile card'
    mu, sd = mm.groups()
    nd = lambda v: 'Normal Distribution(%s, %s, %s)' % (v, mu, sd)
    # the option as text (X > q) or as a typeset token (⟦X\ltq⟧, 6.3.RD1)
    m1 = re.search(r'choose (?:X (>|<|≤|≥) q|⟦X\\(gt|lt|le|ge|geq|leq)q⟧) and enter Value is ⟦(%s)⟧' % NUM, t)
    m2 = re.search('choose q1 < X ≤ q2 and enter Value 1 is ⟦(%s)⟧ and Value 2 is ⟦(%s)⟧' % (NUM, NUM), t)
    if m1:
        right = (m1.group(1) or '') in ('>', '≥') or (m1.group(2) or '').startswith('g')
        e = ('1 - ' + nd(m1.group(3))) if right else nd(m1.group(3))
    elif m2:
        e = '%s - %s' % (nd(m2.group(2)), nd(m2.group(1)))
    else:
        return 'Probability Option not understood'
    return dict(cmds=[e], cmd=[e], card=card, parts_card=[], op=None)


def jmp_ch5(t):
    """Ch 5 Distribution Calculator cards (2026-12-02): Binomial (P(Success), N), Poisson (Mean), Hypergeometric
    (Population Size, Number of Items, Sample Size); X <= q, X > q, q1 < X <= q2; run with JMP's own
    Binomial / Poisson / Hypergeometric Distribution() (cumulative). The card's value is the Probability it reads;
    its 'Rounded ..' line is checked too. 5.1.CQ2 (Distribution with a Freq column) -> 'EV' (make_jmp adds data).
    Returns None when the card is not a Ch 5 shape."""
    toks = TOK.findall(t)
    if toks and re.fullmatch(r'E\(X\)=(%s)' % NUM, toks[-1]):
        if 'Distribution' in t and re.search(r'\bFreq\b', t) and 'Read the Mean' in t:
            return dict(ev_jmp=True, card=re.fullmatch(r'E\(X\)=(%s)' % NUM, toks[-1]).group(1), parts_card=[], op=None)
        return 'E(X) card: JMP Distribution / Freq / Read the Mean steps not found'
    mb = re.search('Set Distribution to Binomial and enter P\\(Success\\) is ⟦(%s)⟧ and N is ⟦(%s)⟧' % (NUM, NUM), t)
    mp = re.search('Set Distribution to Poisson (?:and enter|;) Mean is ⟦(%s)⟧' % NUM, t)
    mh = re.search('Set Distribution to Hypergeometric and enter Population Size is ⟦(%s)⟧ , Number of Items ⟦(%s)⟧ '
                   'and Sample Size is ⟦(%s)⟧' % (NUM, NUM, NUM), t)
    if not (mb or mp or mh):
        return None
    if mb:
        cdf = lambda k: 'Binomial Distribution(%s, %s, %s)' % (mb.group(1), mb.group(2), k)
    elif mp:
        cdf = lambda k: 'Poisson Distribution(%s, %s)' % (mp.group(1), k)
    else:
        cdf = lambda k: 'Hypergeometric Distribution(%s, %s, %s, %s)' % (mh.group(1), mh.group(2), mh.group(3), k)
    m5 = re.search(r'shades the region you chose: ⟦(%s)⟧ [.;]? ?(?:(?:Rounded|Rounding)\b[^⟦]*⟦(%s)(\\percent)?⟧)?' % (NUM, NUM), t)
    if not m5:
        return 'JMP: the Probability the card reads was not found'
    o1 = re.search(r'[Cc]hoose (?:X (<=|>) q with|⟦X(\\leq|>q|≤q)⟧ ;) Value is ⟦(%s)⟧' % NUM, t)
    o2 = re.search('Value 1 is ⟦(%s)⟧ and Value 2 is ⟦(%s)⟧' % (NUM, NUM), t)
    if o2:
        e = '%s - %s' % (cdf(o2.group(2)), cdf(o2.group(1)))
    elif o1:
        right = (o1.group(1) or o1.group(2)) in ('>', '>q')
        e = ('1 - ' + cdf(o1.group(3))) if right else cdf(o1.group(3))
    else:
        return 'JMP: Probability Option not understood'
    p = dict(cmds=[e], cmd=[e], card=m5.group(1), parts_card=[], op=None)
    if m5.group(2):
        p.update(card_rounded=m5.group(2), card_rounded_pct=bool(m5.group(3)))
    return p


def make_jmp(files):
    jobs = []
    for f in files:
        q_ = json.load(open(f, encoding='utf-8'))
        name = os.path.basename(f).replace('_writer.json', '')
        rows = q_['variables'][0]['set'] if q_.get('variables') else [None]
        E = {e['index']: e['value'] for e in q_['expressions']}
        for si, st in enumerate(q_['steps']):
            s = st.get('solution') or ''
            idx = [(m.start(), m.group(1) or m.group(2)) for m in CARD_ANY.finditer(s)] + [(len(s), None)]
            for (a, tool), (b, _) in zip(idx, idx[1:]):
                if tool != 'jmp':
                    continue
                last_card = [m.start() for m in CARD_ANY.finditer(s)][-1]
                skips = []
                for i, row in enumerate(rows):
                    p = jmp_program(render(s[a:b], E, row, unbraced=True))
                    if isinstance(p, str):   # Ch 5 shapes (only cards the Normal reader could not take)
                        p5 = jmp_ch5(render(s[a:b], E, row, unbraced=True, lt_safe=True))
                        p = p5 if p5 is not None else p
                    if isinstance(p, dict) and p.get('ev_jmp'):   # 5.1.CQ2: outcomes from the Excel card
                        xl = [(a2, b2) for (a2, t2), (b2, _) in zip(idx, idx[1:]) if t2 == 'xl']
                        px = program('xl', render(s[xl[0][0]:xl[0][1]], E, row, unbraced=True)) if xl else 'no Excel card'
                        if isinstance(px, str):
                            p = 'E(X) card: JMP data taken from the Excel card, which was not read (%s)' % px
                        else:
                            n_ = len(px['cells']) // 2
                            xs = ', '.join(px['cells']['A%d' % (k + 1)] for k in range(n_))
                            fs = ', '.join(px['cells']['B%d' % (k + 1)] for k in range(n_))
                            e = ('(dt = New Table("ev", Invisible, New Column("x", Numeric, Continuous, Set Values({%s})), '
                                 'New Column("f", Numeric, Continuous, Set Values({%s}))); '
                                 'dist = dt << Distribution(Y(:x), Freq(:f)); '
                                 'm = (Report(dist)[Outline Box("Summary Statistics")][Number Col Box(1)] << Get)[1]; '
                                 'dist << Close Window; Close(dt, NoSave); m)' % (xs, fs))
                            p = dict(p, cmds=[e], cmd=['Distribution(Y(x = {%s}), Freq(f = {%s})): Mean' % (xs, fs)])
                            p.pop('ev_jmp')
                    mc = mc_info(st, E, row, render(s[last_card:], E, row, unbraced=True)) if is_mc(st) else None
                    keys, dp = ([c['text'] for c in mc['choices'] if c['keyed']], None) if mc else step_keys(st, row)
                    if isinstance(p, str) or not (mc or (keys and dp is not None)):
                        skips.append((i + 1, p if isinstance(p, str) else 'no key'))
                        continue
                    jobs.append(dict(p, q=name, part=si + 1, tool='jmp', v=i + 1, kind='prog', key=keys, dp=dp, mc=mc,
                                     area='Distribution(' in p['cmds'][0]))
                if skips:
                    print('SKIP', name, 'part', si + 1, 'jmp', '%d of %d versions:' % (len(skips), len(rows)), skips[0][1])
    json.dump(jobs, open(os.path.join(OUT, 'dist_jmp_jobs.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    target = os.path.join(OUT, 'dist_jmp_out.txt').replace('\\', '/')
    L = ['out = "";'] + ['out = out || "J%d " || Char(%s, 30, 16) || "\\!N";' % (k, j['cmds'][0]) for k, j in enumerate(jobs)]
    L.append('Save Text File("%s", out);' % target)
    open(os.path.join(OUT, 'dist_jmp.jsl'), 'w', encoding='utf-8').write('\n'.join(L))
    print(len(jobs), 'JMP jobs')


def run_jmp():
    import time
    import win32com.client as W
    jobs = json.load(open(os.path.join(OUT, 'dist_jmp_jobs.json'), encoding='utf-8'))
    target = os.path.join(OUT, 'dist_jmp_out.txt')
    if os.path.exists(target):
        os.remove(target)
    W.Dispatch('JMP.Application').RunJSLFile(os.path.join(OUT, 'dist_jmp.jsl'))
    for _ in range(300):
        if os.path.exists(target):
            break
        time.sleep(1)
    got = dict(re.findall(r'J(\d+) (\S+)', open(target, encoding='utf-8', errors='replace').read()))
    res = [dict(j, fulls=[got[str(k)]], showns=[None]) for k, j in enumerate(jobs) if str(k) in got]
    json.dump(res, open(os.path.join(OUT, 'dist_jmp.json'), 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    print('jmp', len(res), 'of', len(jobs))


def finish_prog(r):
    """The card's follow-on arithmetic, done on what the tool shows (as the student does) and on the full value."""
    f = [D(x) for x in r['fulls']]
    s = [D(x) if x not in (None, '') and re.fullmatch(NUM, x) else None for x in r['showns']]
    if r['tool'] == 'sp' and r['parts_card']:   # SPSS: the student widens Decimals to the card's places
        s = [q(fv, places(pc)) for fv, pc in zip(f, r['parts_card'])]
    op = r['op']
    if op == 'SUB':
        full, shown = f[0] - f[1], (s[0] - s[1] if None not in s else None)
    elif op == 'ONEMINUS':
        full, shown = 1 - f[0], (1 - s[0] if s[0] is not None else None)
    elif op == 'TIMES2':
        full, shown = 2 * f[0], (2 * s[0] if s[0] is not None else None)
    else:
        full, shown = f[0], s[0]
    np_ = len(r['parts_card'])
    return dict(r, full=str(full), shown=None if shown is None else str(shown),
                part_fulls=[str(x) for x in f[:np_]], part_showns=[None if x is None else str(x) for x in s[:np_]])


def compare():
    rows = []
    for fn in ('dist_excel.json', 'dist_spss.json', 'dist_jmp.json'):
        p = os.path.join(OUT, fn)
        if os.path.exists(p):
            rows += json.load(open(p, encoding='utf-8'))
    rp = os.path.join(OUT, 'dist_r.txt')
    if os.path.exists(rp):
        alljobs = json.load(open(os.path.join(OUT, 'dist_jobs.json')))
        rj = [j for j in alljobs if j['tool'] == 'r' and j.get('kind') != 'prog']
        pj = [j for j in alljobs if j['tool'] == 'r' and j.get('kind') == 'prog']
        got = {}
        for line in open(rp, encoding='utf-8', errors='replace'):
            m = re.match(r'(\d+) (\S+) \| \[1\] (\S+)', line.strip())
            if m:
                rows.append(dict(rj[int(m.group(1))], full=m.group(2), shown=m.group(3)))
            m = re.match(r'P(\d+)_(\d+) (\S+) \| \[1\] (\S+)', line.strip())
            if m:
                got.setdefault(int(m.group(1)), {})[int(m.group(2))] = (m.group(3), m.group(4))
        for k, j in enumerate(pj):
            g = got.get(k, {})
            if len(g) == len(j['cmds']):
                rows.append(dict(j, fulls=[g[i][0] for i in range(len(g))], showns=[g[i][1] for i in range(len(g))]))
            else:
                print('MISSING R output for', j['q'], j['part'], 'v%d' % j['v'])
    out = []
    rank = {'same': 0, 'rounded': 1, 'narrow': 2, 'WRONG': 3}
    for r in rows:
        extra = {}
        if r.get('kind') == 'prog':
            r = finish_prog(r)
            card_ok = judge(r['card'], r['full'], r['shown'])
            parts = [(pc, pf, ps, judge(pc, pf, ps)) for pc, pf, ps in zip(r['parts_card'], r['part_fulls'], r['part_showns'])]
            for p in parts:
                if rank[p[3]] > rank[card_ok]:
                    card_ok = p[3]
            tool_val = r['shown'] if r['shown'] not in (None, '') else r['full']
            if r.get('mc'):
                key_ok, how = mc_judge(tool_val, r['mc'], r.get('area'))
                extra_key = dict(key_check=how)
            else:
                key_ok = any(q(D(tool_val), r['dp']) == D(k) for k in r['key'])
                extra_key = {}
            extra = dict(part=r['part'], op=r['op'], **extra_key,
                         parts=[dict(card=pc, tool_full=pf, tool_shows=ps, status=s) for pc, pf, ps, s in parts])
            if r.get('card_rounded'):   # Ch 5: the card's 'Rounded, the probability is ..' line, from the tool's value
                cr = r['card_rounded']
                fv = D(r['full']) * (100 if r.get('card_rounded_pct') else 1)
                ok = q(fv, places(cr)) == D(cr)
                extra.update(card_rounded=cr + ('%' if r.get('card_rounded_pct') else ''),
                             card_rounded_status='same' if ok else 'WRONG')
                if not ok:
                    card_ok = 'WRONG'
            for k_ in ('route', 'note'):
                if r.get(k_):
                    extra[k_] = r[k_]
            if 'f_whole' in r:   # 5.1.CQ2 SPSS: 'each probability as a whole number out of 100'
                extra.update(spss_weights=r['f_values'], weights_whole=r['f_whole'])
        else:
            card_ok = judge(r['card'], r['full'], r['shown'])
            tool_val = r['shown'] if r['shown'] not in (None, '') else r['full']
            key_ok = q(D(tool_val), r['dp']) == D(str(r['key']).replace('\u2212', '-'))
        st = card_ok if key_ok else 'KEY WRONG'
        out.append(dict(question='BEG 4e ' + re.sub(r'^BEG_4e_(\d)_(\d)_', r'\1.\2.', r['q']).replace('_compare', ''),
                        tool=r['tool'], version=r['v'], command=' ; '.join(r['cmd']), tool_shows=r['shown'],
                        tool_full=r['full'], card=r['card'], key=r['key'], status=st, **extra))
    json.dump(out, open(os.path.join(OUT, 'dist_report.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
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
    elif mode == 'jmpjobs':
        files = []
        for a in sys.argv[2:]:
            files += sorted(os.path.join(a, f) for f in os.listdir(a) if f.endswith('_writer.json')) if os.path.isdir(a) else [a]
        make_jmp(files)
    elif mode == 'jmp':
        run_jmp()
    elif mode == 'compare':
        compare()
