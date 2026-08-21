"""Steps-driven method-block cards, CUSTOMIZED to the problem: the per-tool steps
(derived from the Function Finder's documented method for each tool, including the
extra 1- step where the tool has no direct tail) are written with THIS problem's
values already in them - no generic example + 'for this problem' line."""
import re
import method_blocks as mb   # sibling module in this scripts/ folder
import a11y                  # screen-reader labelling (3.1.CQ6 review, Aug 2026)

BG = {"ti": "#3a3a3c", "xl": "#217346", "ds": "#2f9e44", "r": "#276DC3",
      "mt": "#4b2e83", "rg": "#6f42c1", "sp": "#1f5fa6", "jmp": "#e36c0a", "hk": "#b8121b"}
HDR = {"ti": "TI-84 Plus &middot; normalcdf", "xl": "Excel &middot; NORM.S.DIST",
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
STEP = {
 "right": {
  "ti": ["Press <b>2nd</b> then <b>VARS</b> to open DISTR and select %s." % _c("normalcdf("),
         "Enter lower = <b>{z}</b>, upper = <b>1E99</b> (for +&infin;), mean = <b>0</b>, SD = <b>1</b>.",
         "Press <b>ENTER</b>: the right-tail area is " + _g("{ans}") + "."],
  "xl": ["Type %s and press Enter&mdash;this returns {phi}, the area to the <b>left</b>." % _c("=NORM.S.DIST({z}, TRUE)"),
         "The question asks for the right tail, so subtract from 1: {sub}."],
  "ds": ["On an empty expression line, type %s." % _c("normaldist(0, 1)"),
         "Click <b>Cumulative Probability</b>, set <b>Region: Right</b>, and enter the bound <b>{z}</b>&mdash;the shaded area is %s." % _g("{ans}"),
         "Shortcut: %s." % _c("normaldist(0,1).cdf({z}, &infin;) = {ans}")],
  "r":  ["Type %s and press Enter: %s." % (_c("pnorm({z}, lower.tail=FALSE)"), _g("{ans}"))],
  "mt": ["Choose <b>Calc &rsaquo; Probability Distributions &rsaquo; Normal</b>; select <b>Cumulative probability</b>, Mean <b>0</b>, SD <b>1</b>.",
         "Enter <b>Input constant {z}</b> and click OK&mdash;this gives {phi}, the area to the left.",
         "For the right tail, subtract from 1: {sub}."],
  "rg": ["Open <b>Probability Calculator &rsaquo; Continuous &rsaquo; Normal</b>; set Mean <b>0</b>, SD <b>1</b>.",
         "Choose region <b>Above</b>, type <b>{z}</b>, and preview: %s." % _g("{ans}")],
  "sp": ["In <b>Transform &rsaquo; Compute Variable</b>, enter %s: %s." % (_c("1 - CDF.NORMAL({z}, 0, 1)"), _g("{ans}"))],
  "jmp": ["Add a formula column (<b>Normal Distribution</b>): %s = %s." % (_c("1 - Normal Distribution({z}, 0, 1)"), _g("{ans}"))],
  "hk": ["Open <b>Continuous Distributions &rsaquo; Normal</b>; set Mean <b>0</b>, SD <b>1</b>, and choose the area to the <b>right</b> of <b>{z}</b>: %s." % _g("{ans}")],
 },
 "left": {
  "ti": ["Press <b>2nd</b> then <b>VARS</b> (DISTR) and select %s." % _c("normalcdf("),
         "Enter lower = <b>-1E99</b> (for &minus;&infin;), upper = <b>{z}</b>, mean = <b>0</b>, SD = <b>1</b>.",
         "Press <b>ENTER</b>: the left-tail area is %s." % _g("{ans}")],
  "xl": ["Type %s and press Enter&mdash;the area to the <b>left</b> is %s." % (_c("=NORM.S.DIST({z}, TRUE)"), _g("{ans}"))],
  "ds": ["On an empty expression line, type %s." % _c("normaldist(0, 1)"),
         "Click <b>Cumulative Probability</b>, set <b>Region: Left</b>, and enter the bound <b>{z}</b>: %s." % _g("{ans}"),
         "Shortcut: %s." % _c("normaldist(0,1).cdf(-&infin;, {z}) = {ans}")],
  "r":  ["Type %s and press Enter: %s." % (_c("pnorm({z})"), _g("{ans}"))],
  "mt": ["Choose <b>Calc &rsaquo; Probability Distributions &rsaquo; Normal</b>; select <b>Cumulative probability</b>, Mean <b>0</b>, SD <b>1</b>.",
         "Enter <b>Input constant {z}</b> and click OK&mdash;the cumulative (left) area is %s." % _g("{ans}")],
  "rg": ["Open <b>Probability Calculator &rsaquo; Continuous &rsaquo; Normal</b>; set Mean <b>0</b>, SD <b>1</b>.",
         "Choose region <b>Below</b>, type <b>{z}</b>, and preview: %s." % _g("{ans}")],
  "sp": ["In <b>Transform &rsaquo; Compute Variable</b>, enter %s: %s." % (_c("CDF.NORMAL({z}, 0, 1)"), _g("{ans}"))],
  "jmp": ["Add a formula column (<b>Normal Distribution</b>): %s = %s." % (_c("Normal Distribution({z}, 0, 1)"), _g("{ans}"))],
  "hk": ["Open <b>Continuous Distributions &rsaquo; Normal</b>; set Mean <b>0</b>, SD <b>1</b>, and choose the area to the <b>left</b> of <b>{z}</b>: %s." % _g("{ans}")],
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
 'ti': ['Press <b>2nd</b> then <b>VARS</b> (DISTR) and select <code style="%s">normalcdf(</code>.' % C,
        'Enter lower = <b>{z1}</b>, upper = <b>{z2}</b>, mean = <b>0</b>, SD = <b>1</b>.',
        'Press <b>ENTER</b>: the area between is ' + _g('{ans}') + '.'],
 'xl': ['Type <code style="%s">=NORM.S.DIST({z2}, TRUE)</code> = {phi2} (area left of the upper z).' % C,
        'Type <code style="%s">=NORM.S.DIST({z1}, TRUE)</code> = {phi1} (area left of the lower z).' % C,
        'Subtract: {sub2}.'],
 'ds': ['On an expression line, type <code style="%s">normaldist(0, 1)</code>.' % C,
        'Click <b>Cumulative Probability</b>, set <b>Region: Inner</b>, and enter bounds <b>{z1}</b> and <b>{z2}</b>: ' + _g('{ans}') + '.',
        'Shortcut: <code style="%s">normaldist(0,1).cdf({z1}, {z2}) = {ans}</code>.' % C],
 'r':  ['Type <code style="%s">pnorm({z2}) - pnorm({z1})</code> and press Enter: ' % C + _g('{ans}') + '.'],
 'mt': ['Choose <b>Calc &rsaquo; Probability Distributions &rsaquo; Normal</b>; select <b>Cumulative probability</b>, Mean <b>0</b>, SD <b>1</b>.',
        'Input constant <b>{z2}</b> gives {phi2}; Input constant <b>{z1}</b> gives {phi1}.',
        'Subtract the two: {sub2}.'],
 'rg': ['Open <b>Probability Calculator &rsaquo; Continuous &rsaquo; Normal</b>; set Mean <b>0</b>, SD <b>1</b>.',
        'Choose region <b>Between</b>, type <b>{z1}</b> and <b>{z2}</b>, and preview: ' + _g('{ans}') + '.'],
 'sp': ['In <b>Transform &rsaquo; Compute Variable</b>, enter <code style="%s">CDF.NORMAL({z2}, 0, 1) - CDF.NORMAL({z1}, 0, 1)</code>: ' % C + _g('{ans}') + '.'],
 'jmp':['Formula column: <code style="%s">Normal Distribution({z2}, 0, 1) - Normal Distribution({z1}, 0, 1)</code> = ' % C + _g('{ans}') + '.'],
 'hk': ['Open <b>Continuous Distributions &rsaquo; Normal</b>; set Mean <b>0</b>, SD <b>1</b>, and choose the area <b>between</b> {z1} and {z2}: ' + _g('{ans}') + '.'],
}


# ---------------------------------------------------------------------------
# Inverse-normal (percentile -> cutoff value x).  Each tool takes the area to
# the LEFT of the cutoff and returns x directly (non-standard invNorm); the
# table method finds z first, then x = mu + z*sigma (shown in table_inner).
# Refs: {area}=left-tail area, {mu}=mean, {sd}=SD, {ans}=cutoff x.
# Steps transcribed from BEG_Function_Finder ("Inverse Normal").
# ---------------------------------------------------------------------------
STEP['invnorm'] = {
 'ti': ["Press <b>2nd</b> then <b>VARS</b> to open <b>DISTR</b>; scroll to %s and press <b>ENTER</b>." % _c("invNorm("),
        "Enter area = <b>{area}</b>, &mu; = <b>{mu}</b>, &sigma; = <b>{sd}</b> (tail: <b>LEFT</b>).",
        "The cutoff is " + _g("{ans}") + "."],
 'xl': ["In a cell, type %s and press <b>Enter</b>." % _c("=NORM.INV({area}, {mu}, {sd})"),
        "The value with area <b>{area}</b> to its left is " + _g("{ans}") + "."],
 'ds': ["On an empty expression line, type %s." % _c("normaldist({mu}, {sd}).inversecdf({area})"),
        "Desmos returns the value whose cumulative area to the left equals <b>{area}</b>: " + _g("{ans}") + "."],
 'r':  ["Type %s and press <b>Enter</b>: %s." % (_c("qnorm({area}, {mu}, {sd})"), _g("{ans}"))],
 'mt': ["Choose <b>Calc &rsaquo; Probability Distributions &rsaquo; Normal</b>; select <b>Inverse cumulative probability</b>, Mean <b>{mu}</b>, SD <b>{sd}</b>.",
        "Choose <b>Input constant {area}</b> and click OK: " + _g("{ans}") + "."],
 'rg': ["Open <b>Probability Calculator &rsaquo; Continuous &rsaquo; Normal</b>; set Mean <b>{mu}</b>, SD <b>{sd}</b>.",
        "Select <b>Probability &rArr; Values</b>, <b>Lower Tail</b>, type area <b>{area}</b>, and preview: " + _g("{ans}") + "."],
 'sp': ["In <b>Transform &rsaquo; Compute Variable</b>, enter %s: %s." % (_c("IDF.NORMAL({area}, {mu}, {sd})"), _g("{ans}"))],
 'jmp':["Add a formula column (<b>Normal Quantile</b>): %s = %s." % (_c("Normal Quantile({area}, {mu}, {sd})"), _g("{ans}"))],
 'hk': ["Open <b>Continuous Distributions &rsaquo; Normal</b> (inverse); set Mean <b>{mu}</b>, SD <b>{sd}</b>, and enter the left area <b>{area}</b>: " + _g("{ans}") + "."],
}

# Operation-specific card headers (inverse-normal uses the inverse functions).
HDR_INV = {"ti": "TI-84 Plus &middot; invNorm", "xl": "Excel &middot; NORM.INV",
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
