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
         "Expand <b>Cumulative Probability</b>, click the <b>Right</b> region, and enter the bound {z}: %s." % _g("{ans}"),],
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
         "Expand <b>Cumulative Probability</b>, click the <b>Left</b> region, and enter the bound {z}: %s." % _g("{ans}"),],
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


# The Hawkes card's availability note (hawkes-tool-availability-note, QB markup):
# first thing in the card body, under the coloured header, on every Hawkes card.
HK_NOTE = ('<span style="background:#edeff1; border-radius:4px; color:#5b636c; display:block; '
           'font-size:12.5px; line-height:1.45; padding:7px 12px"><span aria-hidden="true" '
           'style="color:#5a6572; font-weight:700; margin-right:6px">&#9432;</span>Available in select '
           "courses. If you don't see it in your course menu, use another technology above.</span>")


def _stepcard(key, tail, refs):
    # Each tool shows the value AS THAT TOOL DISPLAYS IT (ff_cards.precision(x, op)),
    # so refs may carry "_ans": {tool: ref}; a single "ans" is the fallback. The
    # 7.3 builders passed dict(refs, ans=refs["_ans"][k]) by hand; this does it here.
    if isinstance(refs.get("_ans"), dict) and key in refs["_ans"]:
        refs = dict(refs, ans=refs["_ans"][key])
    # label_prose() catches the menu separators and cell ranges living in the
    # step prose (outside _c); it never nests a label inside an existing one.
    steps = [a11y.label_prose(s).format(**refs) for s in STEP[tail][key]]
    steps = _li_punctuation(steps)
    ol = "".join("<li>%s</li>" % s for s in steps)
    return ('<div style="border:1px solid #e1e4e8;border-radius:8px;margin:6px 0;overflow:hidden">'
            '<div style="background:%s;color:#fff;font-weight:600;padding:7px 12px">%s</div>%s'
            '<ol style="margin:8px 0 8px;padding-left:22px;font-size:13px;line-height:1.55">%s</ol></div>'
            % (BG[key], _hdr_for(tail, key), HK_NOTE if key == "hk" else "", ol))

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
    # The house spacing before a panel (beg-authoring-rules §11c-ii): <br />&nbsp; right
    # before the widget's <div>, after its <style>.
    return css + '<br />&nbsp;\n<div class="qbx-w-%s">%s%s%s<div class="qbx-pans-%s">%s</div></div>' % (S, head, inputs, bar, S, pans)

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
        'Expand <b>Cumulative Probability</b>, click the <b>Inner</b> region, and enter bounds {z1} and {z2}: ' + _g('{ans}') + '.',],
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
        "Expand <b>Cumulative Probability</b>, click the <b>Left</b> region, switch <b>COMPUTE</b> from <b>Area</b> to <b>Bounds</b>, type the area {area}, and read the bound: %s." % _g("{ans}")],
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
# Elite, 6.4.CQ2/CQ3/CQ6/RD1/RD3, 2026-11-16: the bare header "inversecdf" is read as
# one word; it is spoken "inverse C D F".
_INVCDF = ('<span aria-hidden="true">inversecdf</span><span class="sr-only" '
           'style="position:absolute;width:1px;height:1px;padding:0;margin:-1px;'
           'overflow:hidden;clip:rect(0,0,0,0);clip-path:inset(50%);'
           'white-space:nowrap;border:0;">inverse C D F</span>')
HDR_INV = {"ti": "TI-84 Plus &middot; " + _INVNORM, "xl": "Excel &middot; NORM.S.INV",
           "ds": "Desmos &middot; " + _INVCDF, "r": "R &middot; qnorm",
           "mt": "Minitab &middot; Inverse Normal", "rg": "Rguroo &middot; Probability Calculator",
           "sp": "SPSS &middot; IDF.NORMAL", "jmp": "JMP &middot; Normal Quantile",
           "hk": "Hawkes &middot; Normal (inverse)"}
# ---------------------------------------------------------------- 7.3: the
# SAMPLING DISTRIBUTION OF THE PROPORTION.
#
# WHY THIS EXISTS AND IS NOT STEP['left'] (2026-09-18).
# STEP['left'] standardizes first and drives the STANDARD normal: Excel
# NORM.S.DIST, R pnorm(z). The shipped 7.3 Other Technologies panels
# (Example_7.3.1 ... 7.3.4) do NOT do that. They hand each tool the sampling
# distribution itself - mean = p, standard deviation = the standard error - and
# type the standard error as a SQUARE-ROOT EXPRESSION wherever the field accepts
# one, so nothing is rounded before the area is computed. Minitab's parameter
# box, JMP's Distribution Calculator and the Hawkes tool take a number only, so
# those three type the decimal in full and their step says so.
#
# The three surfaces that carry the nine tools (Other Technologies widget,
# Function Finder, QB technology block) must teach the SAME METHOD for an
# operation. Pointing a 7.3 question at STEP['left'] would teach a different
# procedure than the panel the student was shown on the learn screen.
#
# Ref shape follows STEP['left'] exactly: a dotted or run-together function NAME
# is a twinned <code> span, and every argument list, parameter and value is an
# @Expression ref the build script supplies.
#   {ncmd}                    the TI-84 function name, plain text in <code>
#   {p} {n} {bound}           population proportion, sample size, boundary
#   {ninf}                    negative infinity, braced
#   {se}                      the standard error as a DECIMAL (mt, jmp, hk)
#   {seti} {seds} {serg}      the standard error written as that tool takes it
#   {xlargs} {rcmd} {spargs}  the full argument list / command for that tool
#   {ans}                     the area, at that tool's own display precision
#
# Only the left tail is here. The right tail and the between case are the same
# method with the region changed; add them when their questions are built.
STEP['left-prop'] = {
 'ti': ['Press <b>2nd</b> then <b>VARS</b> (DISTR) and select <code style="%s">{ncmd}</code>.' % C,
        'Enter lower = {ninf} (for negative infinity), upper = {bound}, mean = {p}, and standard deviation {seti}, the standard error typed as an expression so it is not rounded first.',
        'Press <b>ENTER</b>: the area to the left is ' + _g('{ans}') + '.'],
 'xl': ['In column A type the labels and in column B the values: the boundary {bound} in row 1, the population proportion {p} in row 2, and the sample size {n} in row 3.',
        'Click <b>B4</b>, type <code style="%s">%s</code>{xlargs} and press <b>Enter</b>.' % (C, a11y.say_dotted('=NORM.DIST')),
        'An argument may itself be a formula, so the standard error is computed inside the formula and is not rounded first: the area to the left is ' + _g('{ans}') + '.'],
 'ds': ['Click <b>+</b> above the expression list, choose <b>inference</b>, then <b>Probability Distribution</b>.',
        'Choose <b>Normal distribution</b>, enter {p} as the mean and the standard error {seds} in the '
        '<span aria-hidden="true">stdev</span><span class="sr-only">S T dev</span> box&mdash;it accepts a formula, so it can be typed the way it is written.',
        'Click <b>Create Distribution</b>, expand <b>Cumulative Probability</b>, click the <b>Left</b> region and enter the bound {bound}: ' + _g('{ans}') + '.'],
 'r':  ['At the console, type <code style="%s">%s</code>{rcmd} and press <b>Enter</b>.' % (C, 'pnorm'),
        'R evaluates the square root itself, so the standard error is never rounded: ' + _g('{ans}') + '.'],
 'mt': ['Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Cumulative Distribution Function</b>.',
        'Set <b>Form of input</b> to <b>A single value</b> and enter the <b>Value</b> {bound}.',
        'Set <b>Distribution</b> to <b>Normal</b>, <b>Mean</b> {p}, <b>Standard deviation</b> {se}, the standard error. This field takes a number only, so type the decimal in full.',
        'Click <b>OK</b>: the cumulative area is ' + _g('{ans}') + '.'],
 'rg': ['Open the <b>Probability-Simulation</b> toolbox, then <b>Probability</b> then <b>Probability Calculator</b> then <b>Continuous</b>.',
        'Select <b>Normal</b> as the distribution and enter Mean {p} and standard deviation {serg}, the standard error&mdash;the parameter boxes accept a formula. Type <code style="%s">sqrt</code> in lower case.' % C,
        'Select <b>Values &rArr; Probability</b>, choose <b>Below</b> and type {bound}; check <b>Graph</b> to shade the region: ' + _g('{ans}') + '.'],
 'sp': ['In <b>Variable View</b> name a variable <code style="%s">z</code>; in <b>Data View</b>, row 1, type {bound}.' % C,
        'Choose <b>Transform</b> then <b>Compute Variable&hellip;</b> and enter <code style="%s">p</code> as the <b>Target Variable</b>.' % C,
        'In <b>Function group</b> choose <b>CDF &amp; Noncentral CDF</b>, then <b>Cdf.Normal</b> in <b>Functions and Special Variables</b>.',
        'Enter <code style="%s">%s</code>{spargs} as the <b>Numeric Expression</b> and click <b>OK</b>&mdash;an argument may itself be an expression, so nothing is rounded before the area is computed.' % (C, a11y.say_dotted('CDF.NORMAL')),
        'Read <code style="%s">p</code> in <b>Data View</b> (widen <b>Decimals</b> in Variable View to see the full value): ' % C + _g('{ans}') + '.'],
 'jmp':['Choose <b>Help</b> then <b>Sample Index</b>, set <b>Content Type</b> to <b>Tool</b> and <b>Tool Type</b> to <b>Teaching Modules</b>, then open <b>DistributionCalculator.jsl</b>.',
        'Leave <b>Distribution</b> on <b>Normal</b> and enter <b>Mean</b> {p} and <b>Std. Dev.</b> {se}, the standard error. This field takes a number only, so type the decimal in full.',
        'Leave <b>Input values and calculate probability</b> selected; under <b>Probability Options</b> choose <b>X &lt; q</b> and enter <b>Value</b> {bound}.',
        'Read <b>Probability</b> beneath the options: ' + _g('{ans}') + '.'],
 'hk': ['In the Hawkes courseware, open <b>Continuous Distributions</b> then <b>Normal</b>.',
        'Enter <b>Mean</b> {p} and <b>Standard deviation</b> {se}, the standard error.',
        'Pick the region to the left and enter {bound}; read the area: ' + _g('{ans}') + '.'],
}

# The RIGHT tail of the same sampling distribution, added 2026-09-18 for 7.3.TB9.
# Same method as STEP['left-prop'] with the region flipped, mirroring the shipped
# Example_7.3.1 panel, which is itself a right tail: the tools with a direct
# region (TI-84, Desmos, Rguroo, JMP, Hawkes) pick it, and the four that only
# give a cumulative area (Excel, R, Minitab, SPSS) subtract from one INSIDE the
# card, never as a blanket note after the widget.
#   {einf} positive infinity, {one} the number 1 -- both @Expression refs.
STEP['right-prop'] = {
 'ti': ['Press <b>2nd</b> then <b>VARS</b> (DISTR) and select <code style="%s">{ncmd}</code>.' % C,
        'Enter lower = {bound}, upper = {einf} (for positive infinity), mean = {p}, and standard deviation {seti}, the standard error typed as an expression so it is not rounded first.',
        'Press <b>ENTER</b>: the area to the right is ' + _g('{ans}') + '.'],
 'xl': ['In column A type the labels and in column B the values: the boundary {bound} in row 1, the population proportion {p} in row 2, and the sample size {n} in row 3.',
        'Click <b>B4</b>, type <code style="%s">%s</code>{xlargs} and press <b>Enter</b>, then subtract that cumulative area from {one} to turn it into the right tail.' % (C, a11y.say_dotted('=NORM.DIST')),
        'An argument may itself be a formula, so the standard error is computed inside the formula and is not rounded first: the area to the right is ' + _g('{ans}') + '.'],
 'ds': ['Click <b>+</b> above the expression list, choose <b>inference</b>, then <b>Probability Distribution</b>.',
        'Choose <b>Normal distribution</b>, enter {p} as the mean and the standard error {seds} in the '
        '<span aria-hidden="true">stdev</span><span class="sr-only">S T dev</span> box&mdash;it accepts a formula, so it can be typed the way it is written.',
        'Click <b>Create Distribution</b>, expand <b>Cumulative Probability</b>, click the <b>Right</b> region and enter the bound {bound}: ' + _g('{ans}') + '.'],
 'r':  ['At the console, type <code style="%s">%s</code>{rcmd} and press <b>Enter</b>, then subtract the result from {one} to give the right tail.' % (C, 'pnorm'),
        'R evaluates the square root itself, so the standard error is never rounded: ' + _g('{ans}') + '.'],
 'mt': ['Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Cumulative Distribution Function</b>.',
        'Set <b>Form of input</b> to <b>A single value</b> and enter the <b>Value</b> {bound}.',
        'Set <b>Distribution</b> to <b>Normal</b>, <b>Mean</b> {p}, <b>Standard deviation</b> {se}, the standard error. This field takes a number only, so type the decimal in full.',
        'Click <b>OK</b>, then subtract the cumulative result from {one}: ' + _g('{ans}') + '.'],
 'rg': ['Open the <b>Probability-Simulation</b> toolbox, then <b>Probability</b> then <b>Probability Calculator</b> then <b>Continuous</b>.',
        'Select <b>Normal</b> as the distribution and enter Mean {p} and standard deviation {serg}, the standard error&mdash;the parameter boxes accept a formula. Type <code style="%s">sqrt</code> in lower case.' % C,
        'Select <b>Values &rArr; Probability</b>, choose <b>Above</b> and type {bound}; check <b>Graph</b> to shade the region: ' + _g('{ans}') + '.'],
 'sp': ['In <b>Variable View</b> name a variable <code style="%s">z</code>; in <b>Data View</b>, row 1, type {bound}.' % C,
        'Choose <b>Transform</b> then <b>Compute Variable&hellip;</b> and enter <code style="%s">p</code> as the <b>Target Variable</b>.' % C,
        'In <b>Function group</b> choose <b>CDF &amp; Noncentral CDF</b>, then <b>Cdf.Normal</b> in <b>Functions and Special Variables</b>.',
        'Enter <code style="%s">%s</code>{spargs} as the <b>Numeric Expression</b>, subtract it from {one} because this is a right tail, and click <b>OK</b>&mdash;an argument may itself be an expression, so nothing is rounded before the area is computed.' % (C, a11y.say_dotted('CDF.NORMAL')),
        'Read <code style="%s">p</code> in <b>Data View</b> (widen <b>Decimals</b> in Variable View to see the full value): ' % C + _g('{ans}') + '.'],
 'jmp':['Choose <b>Help</b> then <b>Sample Index</b>, set <b>Content Type</b> to <b>Tool</b> and <b>Tool Type</b> to <b>Teaching Modules</b>, then open <b>DistributionCalculator.jsl</b>.',
        'Leave <b>Distribution</b> on <b>Normal</b> and enter <b>Mean</b> {p} and <b>Std. Dev.</b> {se}, the standard error. This field takes a number only, so type the decimal in full.',
        'Leave <b>Input values and calculate probability</b> selected; under <b>Probability Options</b> choose <b>X &gt; q</b> and enter <b>Value</b> {bound}.',
        'Read <b>Probability</b> beneath the options: ' + _g('{ans}') + '.'],
 'hk': ['In the Hawkes courseware, open <b>Continuous Distributions</b> then <b>Normal</b>.',
        'Enter <b>Mean</b> {p} and <b>Standard deviation</b> {se}, the standard error.',
        'Pick the region to the right and enter {bound}; read the area: ' + _g('{ans}') + '.'],
}

# Excel is the one header that changes: the sampling-distribution route uses
# NORM.DIST (mean and standard deviation), not the standard normal NORM.S.DIST.
# The area BETWEEN two boundaries of the same sampling distribution, added
# 2026-09-18 for 7.3.TB12. Same method as left-prop and right-prop with the
# region changed, which is what the file's own note anticipated.
#
# The two boundaries are p - d and p + d, so they are SYMMETRIC about the mean
# and there is only one |z|. Five tools take the region directly (TI-84,
# Desmos, Rguroo, JMP, Hawkes); the four that only return a cumulative area
# (Excel, R, Minitab, SPSS) subtract the lower from the upper INSIDE the card,
# never as a note after the widget.
#
# JMP's Distribution Calculator has BOTH regions -- its four are X <= q,
# X > q, q1 < X <= q2 and X <= q1 OR X > q2, confirmed at line 380 of its own
# source (hawkes-tech-capture-jmp). So the "outside" part needs no subtraction
# there either.
#
#   {lo} {hi}                 the two boundaries, p - d and p + d
#   {p} {n}                   the population proportion and the sample size
#   {se}                      the standard error as a DECIMAL (mt, jmp, hk)
#   {seti} {seds} {serg}      the standard error written as that tool takes it
#   {xlargs1} {xlargs2}       the two Excel argument lists, lower and upper
#   {rcmd1} {rcmd2}           the two R argument lists, lower and upper
#   {spargs}                  the SPSS argument list (one pass, both rows)
#   {sub}                     the subtraction written out, upper minus lower
#   {ans}                     the area between, at that tool's own precision
STEP['between-prop'] = {
 'ti': ['Press <b>2nd</b> then <b>VARS</b> (DISTR) and select <code style="%s">{ncmd}</code>.' % C,
        'Enter lower = {lo}, upper = {hi}, mean = {p}, and standard deviation {seti}, the standard error typed as an expression so it is not rounded first.',
        'Press <b>ENTER</b>: the area between the two boundaries is ' + _g('{ans}') + '.'],
 'xl': ['In column A type the labels and in column B the values: the lower boundary {lo} in row 1, the upper boundary {hi} in row 2, the population proportion {p} in row 3, and the sample size {n} in row 4.',
        'Click <b>B5</b>, type <code style="%s">%s</code>{xlargs2} and press <b>Enter</b> for the area below the upper boundary.' % (C, a11y.say_dotted('=NORM.DIST')),
        'Click <b>B6</b>, type <code style="%s">%s</code>{xlargs1} and press <b>Enter</b> for the area below the lower boundary.' % (C, a11y.say_dotted('=NORM.DIST')),
        'Subtract the second from the first, {sub}: the area between is ' + _g('{ans}') + '.'],
 'ds': ['Click <b>+</b> above the expression list, choose <b>inference</b>, then <b>Probability Distribution</b>.',
        'Choose <b>Normal distribution</b>, enter {p} as the mean and the standard error {seds} in the '
        '<span aria-hidden="true">stdev</span><span class="sr-only">S T dev</span> box&mdash;it accepts a formula, so it can be typed the way it is written.',
        'Click <b>Create Distribution</b>, expand <b>Cumulative Probability</b>, click the <b>Inner</b> region and enter the bounds {lo} and {hi}: ' + _g('{ans}') + '.'],
 'r':  ['At the console, type <code style="%s">%s</code>{rcmd2} and press <b>Enter</b> for the area below the upper boundary.' % (C, 'pnorm'),
        'Type <code style="%s">%s</code>{rcmd1} for the area below the lower boundary.' % (C, 'pnorm'),
        'R evaluates the square root itself, so neither area is rounded first. Subtract the second from the first, {sub}: the area between is ' + _g('{ans}') + '.'],
 'mt': ['Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Cumulative Distribution Function</b>.',
        'Set <b>Form of input</b> to <b>A single value</b>; set <b>Distribution</b> to <b>Normal</b>, <b>Mean</b> {p}, <b>Standard deviation</b> {se}, the standard error. This field takes a number only, so type the decimal in full.',
        'Run it twice: <b>Value</b> {hi} gives the area below the upper boundary, and <b>Value</b> {lo} gives the area below the lower one.',
        'Subtract the second from the first, {sub}: the area between is ' + _g('{ans}') + '.'],
 'rg': ['Open the <b>Probability-Simulation</b> toolbox, then <b>Probability</b> then <b>Probability Calculator</b> then <b>Continuous</b>.',
        'Select <b>Normal</b> as the distribution and enter Mean {p} and standard deviation {serg}, the standard error&mdash;the parameter boxes accept a formula. Type <code style="%s">sqrt</code> in lower case.' % C,
        'Select <b>Values &rArr; Probability</b>, choose <b>Between</b> and type {lo} and {hi}; check <b>Graph</b> to shade the region: ' + _g('{ans}') + '.'],
 'sp': ['In <b>Variable View</b> name a variable <code style="%s">z</code>; in <b>Data View</b>, row 1, type {hi} and in row 2 type {lo}.' % C,
        'Choose <b>Transform</b> then <b>Compute Variable&hellip;</b> and enter <code style="%s">p</code> as the <b>Target Variable</b>.' % C,
        'In <b>Function group</b> choose <b>CDF &amp; Noncentral CDF</b>, then <b>Cdf.Normal</b> in <b>Functions and Special Variables</b>.',
        'Enter <code style="%s">%s</code>{spargs} as the <b>Numeric Expression</b> and click <b>OK</b>&mdash;the function runs down the column, so one pass returns an area for each boundary.' % (C, a11y.say_dotted('CDF.NORMAL')),
        'Read <code style="%s">p</code> in <b>Data View</b> (widen <b>Decimals</b> in Variable View to see the full value): row 1 is the area below the upper boundary and row 2 the area below the lower one. Subtract the second from the first, {sub}: the area between is ' % C + _g('{ans}') + '.'],
 'jmp':['Choose <b>Help</b> then <b>Sample Index</b>, set <b>Content Type</b> to <b>Tool</b> and <b>Tool Type</b> to <b>Teaching Modules</b>, then open <b>DistributionCalculator.jsl</b>.',
        'Leave <b>Distribution</b> on <b>Normal</b> and enter <b>Mean</b> {p} and <b>Std. Dev.</b> {se}, the standard error. This field takes a number only, so type the decimal in full.',
        'Leave <b>Input values and calculate probability</b> selected; under <b>Probability Options</b> choose <b>q1 &lt; X &le; q2</b> with <b>Value 1</b> {lo} and <b>Value 2</b> {hi}.',
        'Read <b>Probability</b> beneath the options: ' + _g('{ans}') + '.'],
 'hk': ['In the Hawkes courseware, open <b>Continuous Distributions</b> then <b>Normal</b>.',
        'Enter <b>Mean</b> {p} and <b>Standard deviation</b> {se}, the standard error.',
        'Pick the region between the two boundaries and enter {lo} and {hi}; read the area: ' + _g('{ans}') + '.'],
}

HDR_PROP = dict(HDR, xl="Excel &middot; NORM.DIST")

# BOTH tails of the same sampling distribution, added 2026-09-18 for 7.3.TB12 --
# "differs from p by MORE than d". The two boundaries are symmetric about the
# mean, so the two tails are equal and the book finds ONE of them and doubles
# it, on the calculator as well as from the table:
#
#     2*normalcdf(-1E99, p - d, mu, sigma)          BEG 4e, Example 7.3.4
#
# That is the method here, in all nine tools. It is deliberately NOT "one minus
# the area between", which is what the shipped Other Technologies panel for
# 7.3.4 does -- same answer, different procedure, and the book is what the three
# surfaces have to agree with.
#
#   {ninf}                    negative infinity, braced
#   {lo}                      the LOWER boundary, p - d
#   {p} {n}                   the population proportion and the sample size
#   {se}                      the standard error as a DECIMAL (mt, jmp, hk)
#   {seti} {seds} {serg}      the standard error written as that tool takes it
#   {xlargs} {rcmd} {spargs}  the full argument list / command for that tool
#   {two}                     the number 2
#   {tail}                    the single-tail area, before doubling
#   {ans}                     the doubled area
STEP['twotail-prop'] = {
 'ti': ['Press <b>2nd</b> then <b>VARS</b> (DISTR) and select <code style="%s">{ncmd}</code>.' % C,
        'Enter lower = {ninf} (for negative infinity), upper = {lo}, mean = {p}, and standard deviation {seti}, the standard error typed as an expression so it is not rounded first.',
        'Multiply the result by {two}, since the two tails are the same size: the total area in the two tails is ' + _g('{ans}') + '.'],
 'xl': ['In column A type the labels and in column B the values: the lower boundary {lo} in row 1, the population proportion {p} in row 2, and the sample size {n} in row 3.',
        'Click <b>B4</b>, type <code style="%s">%s</code>{xlargs} and press <b>Enter</b> for the area below the lower boundary, {tail}.' % (C, a11y.say_dotted('=NORM.DIST')),
        'Multiply that area by {two}, since the two tails are the same size: the total area in the two tails is ' + _g('{ans}') + '.'],
 'ds': ['Click <b>+</b> above the expression list, choose <b>inference</b>, then <b>Probability Distribution</b>.',
        'Choose <b>Normal distribution</b>, enter {p} as the mean and the standard error {seds} in the '
        '<span aria-hidden="true">stdev</span><span class="sr-only">S T dev</span> box&mdash;it accepts a formula, so it can be typed the way it is written.',
        'Click <b>Create Distribution</b>, expand <b>Cumulative Probability</b>, click the <b>Left</b> region and enter the bound {lo}: the single tail is {tail}.',
        'Multiply by {two}, since the two tails are the same size: ' + _g('{ans}') + '.'],
 'r':  ['At the console, type <code style="%s">%s</code>{rcmd} and press <b>Enter</b> for the area below the lower boundary, {tail}.' % (C, 'pnorm'),
        'R evaluates the square root itself, so the standard error is never rounded. Multiply that area by {two}, since the two tails are the same size: ' + _g('{ans}') + '.'],
 'mt': ['Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Cumulative Distribution Function</b>.',
        'Set <b>Form of input</b> to <b>A single value</b> and enter the <b>Value</b> {lo}.',
        'Set <b>Distribution</b> to <b>Normal</b>, <b>Mean</b> {p}, <b>Standard deviation</b> {se}, the standard error. This field takes a number only, so type the decimal in full.',
        'Click <b>OK</b> for the single tail {tail}, then multiply by {two}: the total area in the two tails is ' + _g('{ans}') + '.'],
 'rg': ['Open the <b>Probability-Simulation</b> toolbox, then <b>Probability</b> then <b>Probability Calculator</b> then <b>Continuous</b>.',
        'Select <b>Normal</b> as the distribution and enter Mean {p} and standard deviation {serg}, the standard error&mdash;the parameter boxes accept a formula. Type <code style="%s">sqrt</code> in lower case.' % C,
        'Select <b>Values &rArr; Probability</b>, choose <b>Below</b> and type {lo}; check <b>Graph</b> to shade the region: the single tail is {tail}.',
        'Multiply by {two}, since the two tails are the same size: ' + _g('{ans}') + '.'],
 'sp': ['In <b>Variable View</b> name a variable <code style="%s">z</code>; in <b>Data View</b>, row 1, type {lo}.' % C,
        'Choose <b>Transform</b> then <b>Compute Variable&hellip;</b> and enter <code style="%s">p</code> as the <b>Target Variable</b>.' % C,
        'In <b>Function group</b> choose <b>CDF &amp; Noncentral CDF</b>, then <b>Cdf.Normal</b> in <b>Functions and Special Variables</b>.',
        'Enter <code style="%s">%s</code>{spargs} as the <b>Numeric Expression</b>, multiply the whole expression by {two}, and click <b>OK</b>&mdash;an argument may itself be an expression, so nothing is rounded before the area is computed.' % (C, a11y.say_dotted('CDF.NORMAL')),
        'Read <code style="%s">p</code> in <b>Data View</b> (widen <b>Decimals</b> in Variable View to see the full value): ' % C + _g('{ans}') + '.'],
 'jmp':['Choose <b>Help</b> then <b>Sample Index</b>, set <b>Content Type</b> to <b>Tool</b> and <b>Tool Type</b> to <b>Teaching Modules</b>, then open <b>DistributionCalculator.jsl</b>.',
        'Leave <b>Distribution</b> on <b>Normal</b> and enter <b>Mean</b> {p} and <b>Std. Dev.</b> {se}, the standard error. This field takes a number only, so type the decimal in full.',
        'Leave <b>Input values and calculate probability</b> selected; under <b>Probability Options</b> choose <b>X &le; q</b> and enter <b>Value</b> {lo} for the single tail {tail}.',
        'Multiply by {two}, since the two tails are the same size: ' + _g('{ans}') + '.'],
 'hk': ['In the Hawkes courseware, open <b>Continuous Distributions</b> then <b>Normal</b>.',
        'Enter <b>Mean</b> {p} and <b>Standard deviation</b> {se}, the standard error.',
        'Pick the region to the left and enter {lo} for the single tail {tail}, then multiply by {two}: ' + _g('{ans}') + '.'],
}

HDR_BY_OP = {"invnorm": HDR_INV, "left-prop": HDR_PROP, "right-prop": HDR_PROP,
             "between-prop": HDR_PROP, "twotail-prop": HDR_PROP}

def _hdr_for(op, key):
    # The panel header names the tool's function, so a dotted name lands here
    # too -- "Excel - NORM period S period DIST". say_dotted() twins it. The
    # header is the ONLY place the bare name appears outside a _c() formula, so
    # without this the fix would be half-applied, which is exactly what Elite
    # reported on 6.3.CQ4 ("not applied to all the areas"). 2026-08-21.
    return a11y.say_dotted(HDR_BY_OP.get(op, HDR)[key])


# ===========================================================================
# THE OTHER TECHNOLOGIES ROUTE (team rule, 2026-10-29: the OT panels are the
# source of truth). USE THESE FOR NEW QUESTIONS.
#
#   op              lesson   what the tools are given
#   left-z  right-z  between-z     6.2   a z-score; mean 0, SD 1 (Excel NORM.S.DIST)
#   left-x  right-x  between-x     6.3+  the value x, mu and sigma directly
#   invnorm-z  invnorm-x           6.4   the area to the left; returns z or x
#   left-binom right-binom between-binom
#                                  6.5   the corrected bound, mean np, and
#                                        sigma = sqrt(np(1-p)) typed as an expression
#                                        (6 decimals where the field takes a number)
#
# Transcribed from the OT panels (Content.Interactives Source/BEG4/
# Other_Technologies/ch06: 6.2.10a-f, 6.3.1-6.3.3c, 6.4.1-6.4.7, 6.5.3-6.5.5):
#   Excel     labels in column A, values in column B, then ONE formula of cell refs
#   Desmos    the Distribution builder with the mean and stdev filled in; read the
#             value with the caret (full precision)
#   Minitab   Calc > Probability Distributions > (Inverse) Cumulative Distribution
#             Function; a column of values for between
#   R         one command
#   Rguroo    Values => Probability (Probability => Values for the inverse)
#   SPSS      a variable named z (a for an area) holding the value, then
#             Compute Variable with CDF.NORMAL / IDF.NORMAL
#   JMP       the Distribution Calculator (the OT's first route); it prints 4 dp,
#             so pass ff_cards.precision(x, op)["jmp_calc"] as its answer
#   Hawkes    Continuous Distributions > Normal (or Normal (inverse)), the Region,
#             the values, Calculate; the availability note leads the card
#   TI-84     not in the OT panels; normalcdf / invNorm with the same values
#
# Every value is an @Expression ref the caller builds; nothing mathematical is
# composed here. Pass each tool's answer at its own display precision as
# refs["_ans"] = {tool: ref} (ff_cards.precision(x, "Normal Probability") or
# "Inverse Normal"; JMP takes "jmp_calc").
#
# Refs:
#   {x} | {x1} {x2}     the value, or the lower and upper values (corrected bounds
#                       for binom)
#   {mu} {sd}           the mean and SD (0 and 1, built, for the -z ops)
#   {area}              the area to the left (invnorm)
#   {n} {p}             binom: number of trials and probability of success
#   {seti} {seds} {serg} {sehk} {sesp}   binom: sigma as that tool types it
#   {sdx}               binom: sigma to 6 decimals (Minitab, JMP)
#   {ncmd} {invn}       the TI DISTR entry (normalcdf / invNorm)
#   {ninf} {e99}        the TI bounds -1E99 / 1E99
#   {one}               the number 1
#   {rcmd}              the whole R command
#   {xlargs} | {xlargs1} {xlargs2}   binom only: the Excel argument list(s), built,
#                       e.g. (B1,B2,SQRT(B3*B4*(1-B4)),TRUE)
#   {ans} or {_ans}     the result
# ===========================================================================
_REG = {"left": ("Left", "X &le; q", "Left tail", "Below", "the area to the left"),
        "right": ("Right", "X &gt; q", "Right tail", "Above", "the area to the right"),
        "between": ("Inner", "q1 &lt; X &le; q2", "Between two values", "Between",
                    "the area between")}
_ANS = _g("{ans}")


def _xl_cells(rows):
    return "In column A type the labels and in column B the values: %s." % "; ".join(
        "<b>A%d</b> %s and <b>B%d</b> %s" % (i + 1, lab, i + 1, val) for i, (lab, val) in enumerate(rows))


def _normal_ot(tail, kind):
    """Steps for one tail. kind: 'z' (standard), 'x' (raw) or 'binom'."""
    dsreg, jmpreg, hkreg, rgreg, what = _REG[tail]
    one = tail != "between"
    vals = "{x}" if one else "{x1} and {x2}"
    if kind == "binom":
        sd_ti, sd_ds, sd_rg, sd_hk, sd_num = "{seti}", "{seds}", "{serg}", "{sehk}", "{sdx}"
        sd_word = "the standard deviation"
    else:
        sd_ti = sd_ds = sd_rg = sd_hk = sd_num = "{sd}"
        sd_word = "the standard deviation"
    # ---- TI-84
    lo, hi = {"left": ("{ninf}", "{x}"), "right": ("{x}", "{e99}"), "between": ("{x1}", "{x2}")}[tail]
    ti = ['Press <b>2nd</b> then <b>VARS</b> (DISTR) and select <code style="%s">{ncmd}</code>.' % C,
          "Enter lower = %s, upper = %s, mean = {mu} and standard deviation %s%s." % (
              lo, hi, sd_ti, ", typed as an expression" if kind == "binom" else ""),
          "Press <b>ENTER</b>: %s is %s." % (what, _ANS)]
    # ---- Excel (labels in A, values in B, then formulas of cell refs, as the OT
    # panels lay it out). Two house rules shape it: a formula never opens with a
    # literal "1-" (author, 2026-08-30: the right tail subtracts in its own step,
    # from a built {one}), and a digit inside a formula is mathematics, so 6.5's
    # SQRT(B3*B4*(1-B4)) comes in BUILT as {xlargs} / {xlargs1} {xlargs2}, the
    # argument lists, the way the 7.3 proportion templates take theirs.
    if kind == "binom":
        if one:
            rows = [("x (continuity corrected)", "{x}"), ("mean", "{mu}"), ("n", "{n}"), ("p", "{p}")]
            calls = [("{xlargs}", "")]
        else:
            rows = [("lower (continuity corrected)", "{x1}"), ("upper (continuity corrected)", "{x2}"),
                    ("mean", "{mu}"), ("n", "{n}"), ("p", "{p}")]
            calls = [("{xlargs2}", " for the area below the upper value"),
                     ("{xlargs1}", " for the area below the lower value")]
        name = "=NORM.DIST"
    else:
        name = "=NORM.S.DIST" if kind == "z" else "=NORM.DIST"
        if kind == "z":
            rows = [("z", "{x}")] if one else [("z1 (lower)", "{x1}"), ("z2 (upper)", "{x2}")]
            args = ("(B1,TRUE)",) if one else ("(B2,TRUE)", "(B1,TRUE)")
        elif one:
            rows = [("x", "{x}"), ("mean", "{mu}"), ("standard deviation", "{sd}")]
            args = ("(B1,B2,B3,TRUE)",)
        else:
            rows = [("lower (x1)", "{x1}"), ("upper (x2)", "{x2}"), ("mean", "{mu}"), ("standard deviation", "{sd}")]
            args = ("(B2,B3,B4,TRUE)", "(B1,B3,B4,TRUE)")
        calls = [(_c(args[0]), "")] if one else [(_c(args[0]), " for the area below the upper value"),
                                                  (_c(args[1]), " for the area below the lower value")]
    n0 = len(rows) + 1
    xl = [_xl_cells(rows)]
    for k, (a, why) in enumerate(calls):
        xl.append("Click <b>B%d</b>, type %s%s and press <b>Enter</b>%s." % (n0 + k, _c(name), a, why))
    if kind == "binom":
        xl.append("The standard deviation is computed inside the formula, so it is not rounded first.")
    if one and tail == "left":
        xl[-1 if kind != "binom" else -2] = xl[-1 if kind != "binom" else -2].rstrip(".") + ": %s." % _ANS
    elif one:
        xl.append("This is the area to the left, so subtract it from {one}: %s." % _ANS)
    else:
        xl.append("Subtract the second from the first: %s." % _ANS)
    # ---- Desmos
    ds = ["Click <b>+</b> above the expression list, choose <b>inference</b>, then <b>Probability Distribution</b>.",
          "Choose <b>Normal distribution</b>, fill in the mean {mu} and the "
          '<span aria-hidden="true">stdev</span><span class="sr-only">S T dev</span> %s, and click '
          "<b>Create Distribution</b>." % sd_ds,
          "Expand <b>Cumulative Probability</b>, click the <b>%s</b> region and enter %s as the %s."
          % (dsreg, vals, "bound" if one else "bounds"),
          "Click the caret beside the probability to read it at full precision: %s." % _ANS]
    # ---- R
    r = ['At the console, type <code style="%s">{rcmd}</code> and press <b>Enter</b>: %s.' % (C, _ANS)]
    # ---- Minitab
    mt_sd = ("<b>Standard deviation</b> %s. This field takes a number only, so type the decimal in full"
             % sd_num if kind == "binom" else "<b>Standard deviation</b> {sd}")
    if one:
        mt = ["Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Cumulative Distribution Function</b>.",
              "Set <b>Form of input</b> to <b>A single value</b> and enter the <b>Value</b> {x}.",
              "Set <b>Distribution</b> to <b>Normal</b>, <b>Mean</b> {mu}, %s." % mt_sd,
              ("Click <b>OK</b>: the cumulative (left) area is %s." % _ANS) if tail == "left" else
              ("Click <b>OK</b>, then subtract the cumulative result from {one}: %s." % _ANS)]
    else:
        mt = ["In worksheet column <b>C1</b>, enter both values: {x1} and {x2}.",
              "Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Cumulative Distribution Function</b>.",
              "Set <b>Form of input</b> to <b>A column of values</b> and <b>Values in</b> to <b>C1</b>.",
              "Set <b>Distribution</b> to <b>Normal</b>, <b>Mean</b> {mu}, %s, and click <b>OK</b>." % mt_sd,
              "Subtract the area below the lower value from the area below the upper value: %s." % _ANS]
    # ---- Rguroo
    rg = ["Open the <b>Probability-Simulation</b> toolbox, then <b>Probability</b> then <b>Probability Calculator</b> then <b>Continuous</b>.",
          "Select <b>Values &rArr; Probability</b>.",
          "Select <b>Normal</b> as the distribution and enter the mean {mu} and the standard deviation %s%s." % (
              sd_rg, " (type <code style=\"%s\">sqrt</code> in lower case)" % C if kind == "binom" else ""),
          "Select <b>%s</b> and type %s; the area appears in the read-out above the distribution drop-down: %s."
          % (rgreg, vals, _ANS)]
    # ---- SPSS (variable z holds the value)
    sp = ['In <b>Variable View</b> name a variable <code style="%s">z</code>; in <b>Data View</b>, %s.'
          % (C, "row 1, type {x}" if one else "type {x1} in row 1 and {x2} in row 2"),
          'Choose <b>Transform</b> then <b>Compute Variable&hellip;</b> and enter <code style="%s">p</code> as the <b>Target Variable</b>.' % C,
          "In <b>Function group</b> choose <b>CDF &amp; Noncentral CDF</b>; in <b>Functions and Special Variables</b> choose <b>Cdf.Normal</b>.",
          'Replace the three question marks of <code style="%s">%s</code> in order: the column <code style="%s">z</code>, the mean {mu} and %s %s.'
          % (C, a11y.say_dotted("CDF.NORMAL(?,?,?)"), C, sd_word, "{sesp}" if kind == "binom" else "{sd}")]
    if tail == "right":
        sp.append("This is a right tail, so subtract the expression from {one}, then click <b>OK</b>.")
    else:
        sp.append("Click <b>OK</b>.")
    sp.append('Read <code style="%s">p</code> in <b>Data View</b> (widen <b>Decimals</b> in Variable View to see '
              "the full value)%s: %s." % (C, "; subtract the row 1 area from the row 2 area" if not one else "", _ANS))
    # ---- JMP (the Distribution Calculator)
    jmp = ["Choose <b>Help</b> then <b>Sample Index</b>, set <b>Content Type</b> to <b>Tool</b> and <b>Tool Type</b> to <b>Teaching Modules</b>, then open <b>DistributionCalculator.jsl</b>.",
           "Leave <b>Distribution</b> on <b>Normal</b> and enter <b>Mean</b> {mu} and <b>Std. Dev.</b> %s%s." % (
               sd_num, ", typed to six decimal places because this field takes a number only" if kind == "binom" else ""),
           "Leave <b>Input values and calculate probability</b> selected; under <b>Probability Options</b> choose <b>%s</b> and enter %s."
           % (jmpreg, "<b>Value</b> {x}" if one else "<b>Value 1</b> {x1} and <b>Value 2</b> {x2}"),
           "Read <b>Probability</b> beneath the options: %s." % _ANS]
    # ---- Hawkes
    hk = ["In the Hawkes courseware, open <b>Continuous Distributions</b> then <b>Normal</b>.",
          "Choose <b>%s</b> from <b>Region</b>." % hkreg,
          "Type {mu} in <b>Mean</b> and %s in <b>Standard deviation</b>, then %s, and click <b>Calculate</b>."
          % (sd_hk, "{x} in <b>x value</b>" if one else "{x1} in <b>Lower x value</b> and {x2} in <b>Upper x value</b>"),
          "Read the <b>Probability</b>: %s." % _ANS]
    return {"ti": ti, "xl": xl, "ds": ds, "r": r, "mt": mt, "rg": rg, "sp": sp, "jmp": jmp, "hk": hk}


def _invnorm_ot(kind):
    """Inverse normal, OT 6.4.1-6.4.7. kind: 'z' (standard) or 'x' (raw)."""
    res = "<var>z</var>-score" if kind == "z" else "value"
    if kind == "z":
        rows = [("area to the left", "{area}")]
        f = "=NORM.S.INV(B1)"
    else:
        rows = [("area to the left", "{area}"), ("mean", "{mu}"), ("standard deviation", "{sd}")]
        f = "=NORM.INV(B1,B2,B3)"
    return {
        "ti": ["Press <b>2nd</b> then <b>VARS</b> (DISTR) and select <code style=\"%s\">{invn}</code>." % C,
               "Enter area = {area}, mean = {mu}, standard deviation = {sd} (tail: <b>LEFT</b>).",
               "Press <b>ENTER</b>: the %s is %s." % (res, _ANS)],
        "xl": [_xl_cells(rows),
               "Click <b>B%d</b>, type %s and press <b>Enter</b>: %s." % (len(rows) + 1, _c(f), _ANS)],
        "ds": ["Click <b>+</b> above the expression list, choose <b>inference</b>, then <b>Probability Distribution</b>.",
               "Choose <b>Normal distribution</b>, fill in the mean {mu} and the "
               '<span aria-hidden="true">stdev</span><span class="sr-only">S T dev</span> {sd}, and click <b>Create Distribution</b>.',
               "Expand <b>Cumulative Probability</b>, click the <b>Left</b> region, switch <b>COMPUTE</b> from <b>Area</b> to <b>Bounds</b>, and type the area {area}.",
               "Click the caret beside the bound to read it at full precision: %s." % _ANS],
        "r": ['At the console, type <code style="%s">{rcmd}</code> and press <b>Enter</b>: %s.' % (C, _ANS)],
        "mt": ["Choose <b>Calc</b> then <b>Probability Distributions</b> then <b>Inverse Cumulative Distribution Function</b>.",
               "Set <b>Form of input</b> to <b>A single value</b> and enter the <b>Value</b> {area} (the area to the left).",
               "Set <b>Distribution</b> to <b>Normal</b>, <b>Mean</b> {mu}, <b>Standard deviation</b> {sd}.",
               "Click <b>OK</b>: %s." % _ANS],
        "rg": ["Open the <b>Probability-Simulation</b> toolbox, then <b>Probability</b> then <b>Probability Calculator</b> then <b>Continuous</b>.",
               "Select <b>Probability &rArr; Values</b>.",
               "Select <b>Normal</b> as the distribution and enter the mean {mu} and the standard deviation {sd}.",
               "Select <b>Lower Tail</b> and type the area {area}; the value appears in the read-out above the distribution drop-down: %s." % _ANS],
        "sp": ['In <b>Variable View</b> name a variable <code style="%s">a</code>; in <b>Data View</b>, row 1, type the area {area}.' % C,
               'Choose <b>Transform</b> then <b>Compute Variable&hellip;</b> and enter <code style="%s">x</code> as the <b>Target Variable</b>.' % C,
               "In <b>Function group</b> choose <b>Inverse DF</b>; in <b>Functions and Special Variables</b> choose <b>Idf.Normal</b>.",
               'Replace the three question marks of <code style="%s">%s</code> in order: the column <code style="%s">a</code>, the mean {mu} and the standard deviation {sd}, then click <b>OK</b>.'
               % (C, a11y.say_dotted("IDF.NORMAL(?,?,?)"), C),
               'Read <code style="%s">x</code> in <b>Data View</b> (widen <b>Decimals</b> in Variable View to see the full value): %s.' % (C, _ANS)],
        "jmp": ["Choose <b>Help</b> then <b>Sample Index</b>, set <b>Content Type</b> to <b>Tool</b> and <b>Tool Type</b> to <b>Teaching Modules</b>, then open <b>DistributionCalculator.jsl</b>.",
                "Leave <b>Distribution</b> on <b>Normal</b> and enter <b>Mean</b> {mu} and <b>Std. Dev.</b> {sd}.",
                "Select <b>Input probability and calculate values</b>; under <b>Percentile Options</b> choose <b>Left tail probability</b> and type {area} in <b>Probability</b>.",
                "Read <b>Value</b> beneath the options: %s." % _ANS],
        "hk": ["In the Hawkes courseware, open <b>Continuous Distributions</b> then <b>Normal (inverse)</b>.",
               "Choose <b>Left tail</b> from <b>Region</b>.",
               "Type {mu} in <b>Mean</b>, {sd} in <b>Standard deviation</b> and {area} in <b>Area in the left tail</b>, and click <b>Calculate</b>.",
               "Read the <b>%s</b>: %s." % ("x value", _ANS)],
    }


for _t in ("left", "right", "between"):
    for _k in ("z", "x", "binom"):
        STEP["%s-%s" % (_t, _k)] = _normal_ot(_t, _k)
STEP["invnorm-z"] = _invnorm_ot("z")
STEP["invnorm-x"] = _invnorm_ot("x")

_JMPCALC = "JMP &middot; Distribution Calculator"
HDR_Z = dict(HDR, jmp=_JMPCALC)
HDR_X = dict(HDR, xl="Excel &middot; NORM.DIST", jmp=_JMPCALC)
HDR_INV_Z = dict(HDR_INV, jmp=_JMPCALC)
HDR_INV_X = dict(HDR_INV, xl="Excel &middot; NORM.INV", jmp=_JMPCALC)
for _t in ("left", "right", "between"):
    HDR_BY_OP["%s-z" % _t] = HDR_Z
    HDR_BY_OP["%s-x" % _t] = HDR_X
    HDR_BY_OP["%s-binom" % _t] = HDR_X
HDR_BY_OP["invnorm-z"] = HDR_INV_Z
HDR_BY_OP["invnorm-x"] = HDR_INV_X
