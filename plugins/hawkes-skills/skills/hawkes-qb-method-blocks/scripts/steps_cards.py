"""Steps-driven method-block cards, CUSTOMIZED to the problem: the per-tool steps
(derived from the Function Finder's documented method for each tool, including the
extra 1- step where the tool has no direct tail) are written with THIS problem's
values already in them - no generic example + 'for this problem' line."""
import method_blocks as mb   # sibling module in this scripts/ folder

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

def _c(t): return '<code style="%s">%s</code>' % (C, t)
def _g(t): return '<span style="%s">%s</span>' % (G, t)

# ---------------------------------------------------------------------------
# MT_WEB_NOTE -- Minitab is the WEB APP (author decision, 31 Jul 2026).
#
# The course is moving to Minitab web, and Chapter 6's Other Technologies
# widgets are the SOURCE OF TRUTH for its routes: their step text was written
# against real screenshots of the web app ("Cumulative Probability" and
# "Inverse Cumulative Probability" dialogs, each with a Distribution dropdown).
# These constants are transcribed from those widgets so every generated card
# says the same thing the learn screen does.
#
# The desktop route these replaced -- Calc > Probability Distributions >
# Normal, radio "Cumulative probability", field "Input constant" -- is gone.
# It survived as long as it did because ff_drift.py checks a card against the
# Function Finder's ROUTE field only, and the FF's route field was already
# correct while its numbered STEPS still described desktop. Do not reintroduce
# it; if Minitab web changes, recapture the screenshot first and update the OT
# widget, then this file.
# ---------------------------------------------------------------------------
MT_CDF_OPEN = ("Choose <b>Calc &rsaquo; Probability Distributions &rsaquo; "
               "Cumulative Distribution Function&hellip;</b>")
MT_INV_OPEN = ("Choose <b>Calc &rsaquo; Probability Distributions &rsaquo; "
               "Inverse Cumulative Distribution Function&hellip;</b>")
MT_STD_SETUP = ("Set <b>Form of input</b> to <b>A single value</b>; set <b>Distribution</b> "
                "to <b>Normal</b>, Mean <b>0</b>, Standard deviation <b>1</b>.")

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
  # Minitab WEB APP route -- see MT_WEB_NOTE at the top of this module.
  "mt": [MT_CDF_OPEN,
         MT_STD_SETUP,
         "Enter the <b>Value {z}</b> and click <b>OK</b>&mdash;this gives {phi}, the area to the left.",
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
  "mt": [MT_CDF_OPEN,
         MT_STD_SETUP,
         "Enter the <b>Value {z}</b> and click <b>OK</b>&mdash;the cumulative (left) area is %s." % _g("{ans}")],
  "rg": ["Open <b>Probability Calculator &rsaquo; Continuous &rsaquo; Normal</b>; set Mean <b>0</b>, SD <b>1</b>.",
         "Choose region <b>Below</b>, type <b>{z}</b>, and preview: %s." % _g("{ans}")],
  "sp": ["In <b>Transform &rsaquo; Compute Variable</b>, enter %s: %s." % (_c("CDF.NORMAL({z}, 0, 1)"), _g("{ans}"))],
  "jmp": ["Add a formula column (<b>Normal Distribution</b>): %s = %s." % (_c("Normal Distribution({z}, 0, 1)"), _g("{ans}"))],
  "hk": ["Open <b>Continuous Distributions &rsaquo; Normal</b>; set Mean <b>0</b>, SD <b>1</b>, and choose the area to the <b>left</b> of <b>{z}</b>: %s." % _g("{ans}")],
 },
}

def _stepcard(key, tail, refs):
    steps = [s.format(**refs) for s in STEP[tail][key]]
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
 'mt': [MT_CDF_OPEN,
        MT_STD_SETUP,
        'Run it twice: <b>Value {z2}</b> gives {phi2}; <b>Value {z1}</b> gives {phi1}.',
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
 'mt': [MT_INV_OPEN,
        "Set <b>Form of input</b> to <b>A single value</b>; set <b>Distribution</b> to <b>Normal</b>, "
        "Mean <b>{mu}</b>, Standard deviation <b>{sd}</b>.",
        "Enter the <b>Value {area}</b> &mdash; the area to the <b>left</b> of the cutoff &mdash; and "
        "click <b>OK</b>: " + _g("{ans}") + "."],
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
    return HDR_BY_OP.get(op, HDR)[key]
