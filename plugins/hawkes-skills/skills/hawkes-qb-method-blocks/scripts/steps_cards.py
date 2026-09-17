"""Steps-driven method-block cards, CUSTOMIZED to the problem: the per-tool steps
(derived from the Function Finder's documented method for each tool, including the
extra 1- step where the tool has no direct tail) are written with THIS problem's
values already in them - no generic example + 'for this problem' line."""
import re
import method_blocks as mb   # sibling module in this scripts/ folder
import a11y                  # screen-reader labelling (3.1.CQ6 review, Aug 2026)

BG = {"ti": "#3a3a3c", "xl": "#217346", "ds": "#2f9e44", "r": "#276DC3",
      "mt": "#4b2e83", "rg": "#6f42c1", "sp": "#1f5fa6", "jmp": "#e36c0a", "hk": "#b8121b"}
# normalcdf is RUN-TOGETHER: a reader announces "normal" and drops the tail,
# and say_dotted() only handles DOTTED names. Same fix as HDR_INV's invNorm.
_NORMALCDF = ('<span aria-hidden="true">normalcdf</span>'
              '<span class="sr-only" style="position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);clip-path:inset(50%);white-space:nowrap;border:0;">normal cdf</span>')
HDR = {"ti": "TI-84 Plus &middot; " + _NORMALCDF, "xl": "Excel &middot; NORM.S.DIST",
       "ds": "Desmos &middot; normaldist", "r": "R &middot; pnorm",
       "mt": "Minitab &middot; Normal", "rg": "Rguroo &middot; Probability Calculator",
       "sp": "SPSS &middot; CDF.NORMAL", "jmp": "JMP &middot; Normal Distribution",
       "hk": "Hawkes &middot; Normal"}
TOOLKEYS = ["ti", "xl", "ds", "r", "mt", "rg", "sp", "jmp", "hk"]
G = 'color:#1e7e34;font-weight:600'
C = 'font-family:Consolas,monospace'

def _c(t):
    # Formulas/commands: label the static glyphs (parens, *, /, cell ranges,
    # x-bar) and leave {z}/{ans} refs in normal text flow, where the rendered
    # digits are announced correctly. See a11y.py for why this is per-symbol
    # rather than one aria-label on the whole string.
    return '<code style="%s">%s</code>' % (C, a11y.label_symbols(t))
def _g(t): return '<span style="%s">%s</span>' % (G, t)

# Customized steps per tail/tool. {z}=z-score ref, {phi}=left-area ref, {ans}=answer ref.
# CORRECTED 2026-08-30, same four faults as STEP['invnorm'] (see its note):
# <b> around an expression ref, bare numbers (0, 1, 1E99, infinity), argument
# lists composed as literal text, and the MIXED PIPELINE error that follows.
# Everything mathematical is now PASSED IN as a built reference.
#
#   {z} {phi} {ans}     the z-score, the left area, the answer
#   {one}               a built 1, for "subtract from 1"
#   {mu} {sd}           the standard normal's mean and SD, built
#   {e99} {ninf}        the TI bounds 1E99 / -1E99, built
#   {ncmd}              the TI DISTR entry, \text{normal}\text{cdf}\left(
#   {dnorm} {dargs}     normaldist(0,1) and the .cdf argument list
#   {xlargs} {rcmd}     the Excel argument list, the whole R command
#   {spargs} {jmp}      the SPSS argument list, the whole JMP formula
#   {sub}               the subtraction, as ONE expression (right/left)
#   {z1} {z2} {phi1} {phi2} {sub2}   the between-tail equivalents
#
# Dotted names (NORM.S.DIST, CDF.NORMAL) cannot enter the Builder -- every
# MathML variant speaks "period" -- so they keep the sr-only twin and only
# their ARGUMENTS are built. Where a leading "1 -" would otherwise sit as
# literal text, the step is reworded to "..., then subtract the result from
# {one}" (author's ruling, 2026-08-30).
STEP = {
 "right": {
  "ti": ["Press <b>2nd</b> then <b>VARS</b> to open DISTR and select <code style=\"%s\">{ncmd}</code>." % C,
         "Enter lower = {z}, upper = {e99} (for positive infinity), mean = {mu}, SD = {sd}.",
         "Press <b>ENTER</b>: the right-tail area is " + _g("{ans}") + "."],
  "xl": ["Type <code style=\"%s\">%s{xlargs}</code> and press <b>Enter</b>&mdash;this returns {phi}, the area to the <b>left</b>." % (C, a11y.say_dotted("=NORM.S.DIST")),
         "The question asks for the right tail, so subtract from {one}: {sub}."],
  # THE BUILDER IS THE METHOD, SUMMARIZED (2026-09-17). The card opened by
  # typing the expression while the Other Technologies panel and the Function
  # Finder card both build the distribution. Both routes work -- checked in
  # Desmos -- but one operation taught two ways across three surfaces is the
  # drift the sync exists to stop. OT's six steps fold into four here, and the
  # typed form stays last, which is where OT and the Finder put it.
  "ds": ["Click <b>+</b> above the expression list, choose <b>inference</b>, then <b>Probability Distribution</b>.",
         "Choose <b>Normal distribution</b>, fill in the mean and stdev, and click <b>Create Distribution</b>.",
         "Expand <b>Cumulative Probability</b>, click the <b>Right</b> region, and enter the bound {z}: %s." % _g("{ans}"),
         "To type it instead: <code style=\"%s\">{dnorm}%s{dargs}</code>." % (C, a11y.say_dotted(".cdf"))],
  "r":  ["Type <code style=\"%s\">{rcmd}</code> and press <b>Enter</b>: %s." % (C, _g("{ans}"))],
  "mt": ["Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Cumulative Distribution Function</b>.",
         "Set <b>Form of input</b> to <b>A single value</b> and enter the <b>Value</b> {z}.",
         "Set <b>Distribution</b> to <b>Normal</b>, Mean {mu}, Standard deviation {sd}, then click <b>OK</b>&mdash;this gives {phi}, the area to the left.",
         "For the right tail, subtract from {one}: {sub}."],
  "rg": ["Open the <b>Probability-Simulation</b> toolbox, then <b>Probability</b> then <b>Probability Calculator</b> then <b>Continuous</b>; select <b>Normal</b> as the distribution; set Mean {mu}, SD {sd}.",
         "Select <b>Values &rArr; Probability</b>, choose region <b>Above</b>, type {z}, and preview: %s." % _g("{ans}")],
  "sp": ["Compute Variable needs at least one case: in <b>Variable View</b> name a placeholder variable <code style=\"%s\">v</code>; in <b>Data View</b>, row 1, type any value." % C,
         "Choose <b>Transform</b> then <b>Compute Variable&hellip;</b> and enter <code style=\"%s\">p</code> as the <b>Target Variable</b>." % C,
         "In <b>Function group</b> choose <b>CDF &amp; Noncentral CDF</b>, then <b>Cdf.Normal</b> in <b>Functions and Special Variables</b>.",
         "Enter <code style=\"%s\">%s{spargs}</code> as the <b>Numeric Expression</b> and click <b>OK</b>." % (C, a11y.say_dotted("CDF.NORMAL")),
         "Read <code style=\"%s\">p</code> in <b>Data View</b>; it is the area to the left, so subtract from {one}: %s." % (C, _g("{ans}"))],
  "jmp":["In a new data table, type any value in row 1 of <b>Column 1</b>.",
         "Choose <b>Cols</b> then <b>New Columns&hellip;</b>, then open <b>Column Properties</b> then <b>Formula</b>.",
         "In the functions list choose <b>Probability</b> then <b>Normal Distribution</b>, enter <code style=\"%s\">{jmp}</code> and click <b>OK</b>: %s." % (C, _g("{ans}"))],
  "hk": ["Open <b>Continuous Distributions</b> then <b>Normal</b>; set Mean {mu}, SD {sd}, and choose the area to the <b>right</b> of {z}: %s." % _g("{ans}")],
 },
 "left": {
  "ti": ["Press <b>2nd</b> then <b>VARS</b> (DISTR) and select <code style=\"%s\">{ncmd}</code>." % C,
         "Enter lower = {ninf} (for negative infinity), upper = {z}, mean = {mu}, SD = {sd}.",
         "Press <b>ENTER</b>: the left-tail area is %s." % _g("{ans}")],
  "xl": ["Type <code style=\"%s\">%s{xlargs}</code> and press <b>Enter</b>&mdash;the area to the <b>left</b> is %s." % (C, a11y.say_dotted("=NORM.S.DIST"), _g("{ans}"))],
  "ds": ["Click <b>+</b> above the expression list, choose <b>inference</b>, then <b>Probability Distribution</b>.",
         "Choose <b>Normal distribution</b>, fill in the mean and stdev, and click <b>Create Distribution</b>.",
         "Expand <b>Cumulative Probability</b>, click the <b>Left</b> region, and enter the bound {z}: %s." % _g("{ans}"),
         "To type it instead: <code style=\"%s\">{dnorm}%s{dargs}</code>." % (C, a11y.say_dotted(".cdf"))],
  "r":  ["Type <code style=\"%s\">{rcmd}</code> and press <b>Enter</b>: %s." % (C, _g("{ans}"))],
  "mt": ["Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Cumulative Distribution Function</b>.",
         "Set <b>Form of input</b> to <b>A single value</b> and enter the <b>Value</b> {z}.",
         "Set <b>Distribution</b> to <b>Normal</b>, Mean {mu}, Standard deviation {sd}, then click <b>OK</b>&mdash;the cumulative (left) area is %s." % _g("{ans}")],
  "rg": ["Open the <b>Probability-Simulation</b> toolbox, then <b>Probability</b> then <b>Probability Calculator</b> then <b>Continuous</b>; select <b>Normal</b> as the distribution; set Mean {mu}, SD {sd}.",
         "Select <b>Values &rArr; Probability</b>, choose region <b>Below</b>, type {z}, and preview: %s." % _g("{ans}")],
  "sp": ["Compute Variable needs at least one case: in <b>Variable View</b> name a placeholder variable <code style=\"%s\">v</code>; in <b>Data View</b>, row 1, type any value." % C,
         "Choose <b>Transform</b> then <b>Compute Variable&hellip;</b> and enter <code style=\"%s\">p</code> as the <b>Target Variable</b>." % C,
         "In <b>Function group</b> choose <b>CDF &amp; Noncentral CDF</b>, then <b>Cdf.Normal</b> in <b>Functions and Special Variables</b>.",
         "Enter <code style=\"%s\">%s{spargs}</code> as the <b>Numeric Expression</b> and click <b>OK</b>." % (C, a11y.say_dotted("CDF.NORMAL")),
         "Read <code style=\"%s\">p</code> in <b>Data View</b> (widen <b>Decimals</b> in Variable View to see the full value): %s." % (C, _g("{ans}"))],
  "jmp":["In a new data table, type any value in row 1 of <b>Column 1</b>.",
         "Choose <b>Cols</b> then <b>New Columns&hellip;</b>, then open <b>Column Properties</b> then <b>Formula</b>.",
         "In the functions list choose <b>Probability</b> then <b>Normal Distribution</b>, enter <code style=\"%s\">{jmp}</code> and click <b>OK</b>: %s." % (C, _g("{ans}"))],
  "hk": ["Open <b>Continuous Distributions</b> then <b>Normal</b>; set Mean {mu}, SD {sd}, and choose the area to the <b>left</b> of {z}: %s." % _g("{ans}")],
 },
}


def _li_punctuation(steps):
    """Semicolon on every item, period on the last (SME 2026-08-14).

    The rule was documented in SKILL.md but never enforced here, which is how
    5.3.TB7-10/11-12/13-14/15-16 shipped 98 unpunctuated items. Punctuating at
    generation time means a new card cannot get it wrong. A trailing menu
    ellipsis is dropped -- "Function&hellip;;" reads badly.
    """
    out = []
    for i, s in enumerate(steps):
        s = re.sub(r'(?:&hellip;|…)\s*$', '', s.rstrip()).rstrip()
        s = s[:-1] if s.endswith(('.', ';')) else s
        out.append(s + ('.' if i == len(steps) - 1 else ';'))
    return out


def _stepcard(key, tail, refs):
    # label_prose() catches the menu separators and cell ranges living in the
    # step prose (outside _c); it never nests a label inside an existing one.
    steps = [a11y.label_prose(s).format(**refs) for s in STEP[tail][key]]
    steps = _li_punctuation(steps)
    ol = "".join("<li>%s</li>" % s for s in steps)
    return ('<div style="border:1px solid #e1e4e8;border-radius:8px;margin:6px 0;overflow:hidden">'
            '<div style="background:%s;color:#fff;font-weight:600;padding:7px 12px">%s</div>'
            '<ol style="margin:8px 0 8px;padding-left:22px;font-size:13px;line-height:1.55">%s</ol></div>'
            % (BG[key], _hdr_for(tail, key), ol))

def build_tech_steps(suf, tail, table_inner, refs, title="Find the Area"):
    S = suf
    keys = ["table"] + TOOLKEYS
    css = mb._tabcss(S, keys)
    inputs = "".join('<input type="radio" name="mp%s" class="qbx-r-%s-%s" id="qbx-%s-%s"%s>'
                     % (S, S, k, S, k, " checked" if k == "table" else "") for k in keys)
    bar = ('<div class="qbx-bar-%s"><span class="qbx-lbl">Show:</span>'
           '<label class="qbx-l-%s-table" for="qbx-%s-table">Table</label>'
           '<span class="qbx-grp">Technology Instructions:</span>' % (S, S, S))
    for k in TOOLKEYS:
        bar += '<label class="qbx-l-%s-%s" for="qbx-%s-%s">%s</label>' % (S, k, S, k, mb._LABELS[k])
    bar += "</div>"
    pans = '<div class="qbx-pan-%s qbx-p-%s-table"><span class="qbx-ph-%s">Table</span>%s</div>' % (S, S, S, table_inner)
    for k in TOOLKEYS:
        pans += '<div class="qbx-pan-%s qbx-p-%s-%s"><span class="qbx-ph-%s">%s</span>%s</div>' % (
            S, S, k, S, mb._LABELS[k], _stepcard(k, tail, refs))
    head = ('<div style="background:#1f4e78;color:#fff;font-weight:600;padding:8px 14px;'
            'border-top-left-radius:10px;border-top-right-radius:10px;">%s</div>' % title)
    return css + '<div class="qbx-w-%s">%s%s%s<div class="qbx-pans-%s">%s</div></div>' % (S, head, inputs, bar, S, pans)

STEP['between'] = {
 # Same contract as right/left; the between tail adds {z1} {z2} {phi1} {phi2}
 # {sub2} and needs TWO argument lists per tool ({xlargs1}/{xlargs2} etc.).
 'ti': ['Press <b>2nd</b> then <b>VARS</b> (DISTR) and select <code style="%s">{ncmd}</code>.' % C,
        'Enter lower = {z1}, upper = {z2}, mean = {mu}, SD = {sd}.',
        'Press <b>ENTER</b>: the area between is ' + _g('{ans}') + '.'],
 'xl': ['Type <code style="%s">%s{xlargs2}</code>&mdash;this returns {phi2}, the area left of the upper z.' % (C, a11y.say_dotted('=NORM.S.DIST')),
        'Type <code style="%s">%s{xlargs1}</code>&mdash;this returns {phi1}, the area left of the lower z.' % (C, a11y.say_dotted('=NORM.S.DIST')),
        'Subtract: {sub2}.'],
 'ds': ['Click <b>+</b> above the expression list, choose <b>inference</b>, then <b>Probability Distribution</b>.',
        'Choose <b>Normal distribution</b>, fill in the mean and stdev, and click <b>Create Distribution</b>.',
        'Expand <b>Cumulative Probability</b>, click the <b>Inner</b> region, and enter bounds {z1} and {z2}: ' + _g('{ans}') + '.',
        'To type it instead: <code style="%s">{dnorm}%s{dargs}</code>.' % (C, a11y.say_dotted('.cdf'))],
 'r':  ['Type <code style="%s">{rcmd}</code> and press <b>Enter</b>: ' % C + _g('{ans}') + '.'],
 'mt': ['Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Cumulative Distribution Function</b>.',
        'Set <b>Form of input</b> to <b>A single value</b>; set <b>Distribution</b> to <b>Normal</b>, Mean {mu}, Standard deviation {sd}.',
        'Run it twice: <b>Value</b> {z2} gives {phi2}; <b>Value</b> {z1} gives {phi1}.',
        'Subtract the two: {sub2}.'],
 'rg': ['Open the <b>Probability-Simulation</b> toolbox, then <b>Probability</b> then <b>Probability Calculator</b> then <b>Continuous</b>; select <b>Normal</b> as the distribution; set Mean {mu}, SD {sd}.',
        'Select <b>Values &rArr; Probability</b>, choose region <b>Between</b>, type {z1} and {z2}, and preview: ' + _g('{ans}') + '.'],
 'sp': ['Compute Variable needs at least one case: in <b>Variable View</b> name a placeholder variable <code style="%s">v</code>; in <b>Data View</b>, row 1, type any value.' % C,
        'Choose <b>Transform</b> then <b>Compute Variable&hellip;</b> and enter <code style="%s">p</code> as the <b>Target Variable</b>.' % C,
        'In <b>Function group</b> choose <b>CDF &amp; Noncentral CDF</b>, then <b>Cdf.Normal</b> in <b>Functions and Special Variables</b>.',
        'Enter <code style="%s">%s{spargs2}</code> as the <b>Numeric Expression</b>, click <b>OK</b>, and read the area left of the upper bound.' % (C, a11y.say_dotted('CDF.NORMAL')),
        'Repeat with <code style="%s">%s{spargs1}</code> for the lower bound, then subtract the second from the first: %s.' % (C, a11y.say_dotted('CDF.NORMAL'), _g('{ans}'))],
 'jmp':["In a new data table, type any value in row 1 of <b>Column 1</b>.",
         "Choose <b>Cols</b> then <b>New Columns&hellip;</b>, then open <b>Column Properties</b> then <b>Formula</b>.",
         "In the functions list choose <b>Probability</b> then <b>Normal Distribution</b>, enter <code style=\"%s\">{jmp}</code> and click <b>OK</b>: %s." % (C, _g("{ans}"))],
 'hk': ['Open <b>Continuous Distributions</b> then <b>Normal</b>; set Mean {mu}, SD {sd}, and choose the area <b>between</b> {z1} and {z2}: ' + _g('{ans}') + '.'],
}


# ---------------------------------------------------------------------------
# Inverse-normal (percentile -> cutoff value x).  Each tool takes the area to
# the LEFT of the cutoff and returns x directly (non-standard invNorm); the
# table method finds z first, then x = mu + z*sigma (shown in table_inner).
# Refs: {area}=left-tail area, {mu}=mean, {sd}=SD, {ans}=cutoff x.
# Steps transcribed from BEG_Function_Finder ("Inverse Normal").
# ---------------------------------------------------------------------------
# CORRECTED 2026-08-30. The previous templates emitted markup that FAILS
# validate_format_b.py in four ways, so anything generated from them had to be
# hand-corrected before it could ship -- which is why 6.4.CQ2 (the reviewed
# sibling) does not match this file's own output. The four faults were:
#
#   1. <b> wrapped an @Expression ref -- bold is for keystrokes and control
#      names only, and the reference is already emphasised.
#   2. bare &mu; / &sigma; -- a single-character symbol is <var> (ACCESSIBILITY
#      §3a), inside a card exactly as anywhere else.
#   3. a _c() formula composed the ARGUMENT LIST as literal text
#      ("({area}, {mu}, {sd})"), so the command was half Expression Builder and
#      half prose.
#   4. which tripped the MIXED PIPELINE hard error (§1a) -- the defect 5.2.CQ9
#      was failed for: some formulas built, one literal, in the same field.
#
# THE FORMULA REFS ARE NOW PASSED IN, not composed here. A command is ONE
# Expression Builder entry, so the caller supplies it:
#
#   {area} {mu} {sd} {ans}  values
#   {invn}                  the TI DISTR entry, e.g. \text{inv}\text{Norm}\left(
#   {args}                  the argument list as the tool takes it, e.g.
#                           \left({\variable[V][C]}\right) for NORM.S.INV
#   {spargs}                the 3-argument list for IDF.NORMAL
#   {dnorm}                 \text{normal}\text{dist}\left(0,1\right)
#   {rcmd}                  the whole R command, \text{qnorm}\left(...\right)
#   {jmp}                   the whole JMP formula
#
# Verified against 6.4.CQ2, CQ4 and CQ5: 0 errors, 0 warnings.
STEP['invnorm'] = {
 'ti': ["Press <b>2nd</b> then <b>VARS</b> to open <b>DISTR</b>; scroll to <code style=\"%s\">{invn}</code> and press <b>ENTER</b>." % C,
        "Enter area = {area}, <var>&mu;</var> = {mu}, <var>&sigma;</var> = {sd} (tail: <b>LEFT</b>).",
        "The <var>z</var>-score is " + _g("{ans}") + "."],
 'xl': ["In a cell, type <code style=\"%s\">%s{args}</code> and press <b>Enter</b>."
        % (C, a11y.say_dotted("=NORM.S.INV")),
        "The <var>z</var>-score with area {area} to its left is " + _g("{ans}") + "."],
 'ds': ["Click <b>+</b> above the expression list, choose <b>inference</b>, then <b>Probability Distribution</b>.",
        "Choose <b>Normal distribution</b>, fill in the mean and stdev, and click <b>Create Distribution</b>.",
        "Expand <b>Cumulative Probability</b>, click the <b>Left</b> region, switch <b>COMPUTE</b> from <b>Area</b> to <b>Bounds</b>, and type the area {area}.",
        "Read the bound: %s. To type it instead: <code style=\"%s\">{dnorm}%s{args}</code>."
        % (_g("{ans}"), C, a11y.say_dotted(".inversecdf"))],
 'r':  ["Type <code style=\"%s\">{rcmd}</code> and press <b>Enter</b>: %s." % (C, _g("{ans}"))],
 'mt': ["Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Inverse Cumulative Distribution Function</b>.",
        "Set Form of input to <b>A single value</b> and enter the Value {area}&mdash;the area to the left.",
        "Set Distribution to <b>Normal</b>, Mean {mu}, Standard deviation {sd}, then click <b>OK</b>: " + _g("{ans}") + "."],
 'rg': ["Open the <b>Probability-Simulation</b> toolbox, then <b>Probability</b> then <b>Probability Calculator</b> then <b>Continuous</b>; select <b>Normal</b> as the distribution; set Mean {mu}, SD {sd}.",
        "Select <b>Probability &rArr; Values</b>, <b>Lower Tail</b>, type area {area}, and preview: " + _g("{ans}") + "."],
 'sp': ["Compute Variable needs at least one case: in <b>Variable View</b> name a placeholder variable <code style=\"%s\">v</code>; in <b>Data View</b>, row 1, type any value." % C,
        "Choose <b>Transform</b> then <b>Compute Variable&hellip;</b> and enter <code style=\"%s\">x</code> as the <b>Target Variable</b>." % C,
        "In <b>Function group</b> choose <b>Inverse DF</b>, then <b>Idf.Normal</b> in <b>Functions and Special Variables</b>.",
        "Enter <code style=\"%s\">%s{spargs}</code> as the <b>Numeric Expression</b> and click <b>OK</b>." % (C, a11y.say_dotted("IDF.NORMAL")),
        "Read <code style=\"%s\">x</code> in <b>Data View</b> (widen <b>Decimals</b> in Variable View to see the full value): %s." % (C, _g("{ans}"))],
 'jmp':["In a new data table, type any value in row 1 of <b>Column 1</b>.",
        "Choose <b>Cols</b> then <b>New Columns&hellip;</b>, then open <b>Column Properties</b> then <b>Formula</b>.",
        "In the functions list choose <b>Probability</b> then <b>Normal Quantile</b>, enter <code style=\"%s\">{jmp}</code> and click <b>OK</b>: %s." % (C, _g("{ans}"))],
 'hk': ["Open <b>Continuous Distributions</b> then <b>Normal</b> (inverse); set Mean {mu}, SD {sd}, and enter the left area {area}: " + _g("{ans}") + "."],
}

# Operation-specific card headers (inverse-normal uses the inverse functions).
# invNorm is RUN-TOGETHER, not dotted, so say_dotted() leaves it alone and the
# voice drops the tail ("inv"). 6.4.CQ2 ships the twin here; carry it in the
# header string so the generator matches what was reviewed.
_INVNORM = ('<span aria-hidden="true">invNorm</span><span class="sr-only" '
            'style="position:absolute;width:1px;height:1px;padding:0;margin:-1px;'
            'overflow:hidden;clip:rect(0,0,0,0);clip-path:inset(50%);'
            'white-space:nowrap;border:0;">inv Norm</span>')
HDR_INV = {"ti": "TI-84 Plus &middot; " + _INVNORM, "xl": "Excel &middot; NORM.S.INV",
           "ds": "Desmos &middot; inversecdf", "r": "R &middot; qnorm",
           "mt": "Minitab &middot; Inverse Normal", "rg": "Rguroo &middot; Probability Calculator",
           "sp": "SPSS &middot; IDF.NORMAL", "jmp": "JMP &middot; Normal Quantile",
           "hk": "Hawkes &middot; Normal (inverse)"}
HDR_BY_OP = {"invnorm": HDR_INV}

def _hdr_for(op, key):
    # The panel header names the tool's function, so a dotted name lands here
    # too -- "Excel - NORM period S period DIST". say_dotted() twins it. The
    # header is the ONLY place the bare name appears outside a _c() formula, so
    # without this the fix would be half-applied, which is exactly what Elite
    # reported on 6.3.CQ4 ("not applied to all the areas"). 2026-08-21.
    return a11y.say_dotted(HDR_BY_OP.get(op, HDR)[key])
