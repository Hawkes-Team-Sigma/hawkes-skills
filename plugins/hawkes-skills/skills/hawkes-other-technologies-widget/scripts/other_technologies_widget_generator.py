import re
# =============================================================================
# ROOT-CAUSE FIX (rounding): the displayed technology answer is now DERIVED from
# a single exact value, never hand-typed per panel.
#
# THE RULE: a technology (Excel/Desmos/R/Minitab/Rguroo/SPSS/JMP/Hawkes) computes
# the FULL-PRECISION value. What we display must be that value rounded HALF-UP to
# the example's display precision -- NOT the table-rounded value.
#   e.g. binomial P(X>2), n=6, p=0.5  ->  exact 0.65625  ->  display 0.6563
#        (the table method would show 0.6562; the Table tab keeps that, this
#         widget must not.)
#
# Set ANSWER_EXACT (the tool's full-precision output) and ANSWER_DP (display
# decimals) ONCE below. The prompt headline, the sr-only summary, and every
# panel's Result line are built from ANS, so they cannot drift apart or inherit
# the table rounding. A build-time self-check (bottom of file) fails loudly if a
# hand-typed answer literal is ever reintroduced.
# =============================================================================
from decimal import Decimal, ROUND_HALF_UP


def round_half_up(value, dp):
    """Round value to dp decimals using round-half-up (the course convention).

    Accepts a float, int, str, or Decimal. Use str() on floats so we round the
    intended value, not its binary approximation."""
    return Decimal(str(value)).quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP)


def fmt_answer(value, dp):
    """Display string for an answer: full-precision value, rounded half-up."""
    return f"{round_half_up(value, dp):.{dp}f}"


# --- Single source of truth for THIS example's answer -------------------------
ANSWER_EXACT = 0.630144572   # e.g. qnorm(0.7357); paste the tool's full-precision value
ANSWER_DP    = 2             # display decimals for this example
ANS = fmt_answer(ANSWER_EXACT, ANSWER_DP)   # -> "0.63"

PANELS=[
 ("xl","Excel","#217346","Excel &middot; Function",
  'The function <span class="mono">NORM.S.INV</span> returns the <i>z</i>-value that has a given area to its left on the standard normal curve.',
  ['Click an empty cell.',
   'Type <span class="kbd">=NORM.S.INV(0.7357)</span> and press <span class="kbd">Enter</span>. (The single argument is the area to the left.)',
   'For a non-standard normal, use <span class="mono">=NORM.INV(area,&nbsp;&mu;,&nbsp;&sigma;)</span> instead.'],
  'Result: z &asymp; %s'%ANS,
  "Microsoft Excel",["fx  =NORM.S.INV(0.7357)","A1 cell value:"],"= %s"%ANS),
 ("ds","Desmos","#2f9e44","Desmos &middot; inverse cdf",
  'Define the standard normal distribution, then ask for the value at a cumulative area with <span class="mono">inversecdf</span>.',
  ['In an expression line, type <span class="kbd">normaldist(0,1)</span> to set mean 0 and SD 1.',
   'Append <span class="mono">.inversecdf(0.7357)</span> &rarr; <span class="kbd">normaldist(0,1).inversecdf(0.7357)</span>.',
   'Desmos evaluates the line immediately.'],
  'Result: z &asymp; %s'%ANS,
  "Desmos",["1  normaldist(0,1)","   .inversecdf(0.7357)"],"= %s"%ANS),
 ("mt","Minitab","#4b2e83","Minitab &middot; menu",
  'Use the Inverse Cumulative Distribution Function for the Normal distribution (web Minitab).',
  ['Choose <b>Calc &rsaquo; Probability Distributions &rsaquo; Inverse Cumulative Distribution Function&hellip;</b>',
   'Set <b>Form of input</b> to <b>A single value</b>.',
   'Set <b>Distribution</b> Normal, <b>Mean</b> 0, <b>Standard deviation</b> 1.',
   'Enter the <b>Value</b> <span class="kbd">0.7357</span> (the area to the left); click <b>OK</b>.'],
  'Session window: z &asymp; %s'%ANS,
  "Inverse Cumulative Distribution",["A single value 0.7357","Normal  Mean 0  SD 1"],"x = %s"%ANS),
 ("r","R","#276DC3","R &middot; console",
  'The quantile function <span class="mono">qnorm</span> returns the <i>z</i>-value for a left-tail area.',
  ['At the console, type <span class="kbd">qnorm(0.7357)</span> and press <span class="kbd">Enter</span>.',
   'Mean 0 and SD 1 are the defaults; to be explicit use <span class="mono">qnorm(0.7357, mean = 0, sd = 1)</span>.'],
  'Result: z &asymp; %s'%ANS,
  "R Console",["> qnorm(0.7357)"],"[1] %s"%ANS),
 ("rg","Rguroo","#6f42c1","Rguroo &middot; menu",
  'Use the Probability Calculator to solve for a value from a left-tail area.',
  ['Open the <b>Probability Calculator</b> and choose <b>Continuous &rsaquo; Normal</b>.',
   'Set <b>Mean</b> 0 and <b>Standard deviation</b> 1.',
   'Enter a left-tail probability of <span class="kbd">0.7357</span> and solve for the quantile (value).'],
  'Result: z &asymp; %s'%ANS,
  "Probability Calculator",["Normal  Mean 0  SD 1","P(left) = 0.7357"],"value = %s"%ANS),
 ("sp","SPSS","#1f5fa6","SPSS &middot; Compute",
  'The inverse-distribution function <span class="mono">IDF.NORMAL</span> returns the value for a given area.',
  ['Choose <b>Transform &rsaquo; Compute Variable&hellip;</b>',
   'In <b>Numeric Expression</b>, enter <span class="kbd">IDF.NORMAL(0.7357, 0, 1)</span> (area, mean, SD).',
   'Name the target variable and click <b>OK</b>.'],
  'Computed value: z &asymp; %s'%ANS,
  "Compute Variable",["Numeric Expression:","IDF.NORMAL(0.7357,0,1)"],"= %s"%ANS),
 ("jmp","JMP","#e36c0a","JMP &middot; formula",
  'Use the <span class="mono">Normal Quantile</span> formula function.',
  ['Choose <b>Cols &rsaquo; New Formula Column</b> (or open the Formula editor on a column).',
   'Under <b>Probability</b>, pick <b>Normal Quantile</b> and enter <span class="kbd">Normal Quantile(0.7357, 0, 1)</span> (area, mean, SD).',
   'Click <b>OK</b> to evaluate.'],
  'Result: z &asymp; %s'%ANS,
  "Formula Editor",["Normal Quantile","(0.7357, 0, 1)"],"= %s"%ANS),
 ("hk","Hawkes","#b8121b","Hawkes &middot; menu",
  'Use the Inverse Normal tool to find a value from an area.',
  ['Open <b>Statistical Tools</b> and choose <b>Inverse Normal</b>.',
   'Enter the area to the left <span class="kbd">0.7357</span>, <b>Mean</b> 0, and <b>Standard deviation</b> 1.',
   'Read the returned <i>z</i>-value.'],
  'Result: z &asymp; %s'%ANS,
  "Inverse Normal",["Area left 0.7357","Mean 0   SD 1"],"z = %s"%ANS),
]

_SHOT_SEQ=[0]

def shot_svg(key,color,title,lines,result):
    parts=['<rect x="4" y="4" width="232" height="152" rx="8" fill="#ffffff" stroke="#cdd6df"/>',
           '<rect x="5" y="5" width="230" height="24" rx="6" fill="%s"/>'%color,
           '<circle cx="222" cy="17" r="4" fill="#ffffff" opacity="0.55"/>',
           '<text x="14" y="21" font-family="system-ui,Arial,sans-serif" font-size="12" font-weight="600" fill="#ffffff">%s</text>'%title]
    y=54
    for ln in lines:
        parts.append('<text x="16" y="%d" font-family="Consolas,monospace" font-size="12" fill="#24323f">%s</text>'%(y,ln))
        y+=22
    ry=y-2
    parts.append('<rect x="14" y="%d" width="150" height="22" rx="4" fill="#eaf6ec" stroke="#bfe3c6"/>'%ry)
    parts.append('<text x="22" y="%d" font-family="Consolas,monospace" font-size="12" font-weight="600" fill="#1e7e34">%s</text>'%(ry+15,result))
    # Official accessible-SVG shape (2026-08-13): role="img" + aria-labelledby,
    # a short <title id>, the graphics inside <g aria-hidden>, and the full
    # description as real text in a trailing sr-only div. An aria-label on the
    # <svg> is retired -- see ACCESSIBILITY_MARKUP_STANDARDS.md 4b.
    _SHOT_SEQ[0]+=1
    did,tid='otDesc%d'%_SHOT_SEQ[0],'otTitle%d'%_SHOT_SEQ[0]
    desc='%s reference illustration showing %s with the result %s'%(
        title,'; '.join(lines) if lines else 'the entered command',result)
    return ('<svg viewBox="0 0 240 160" xmlns="http://www.w3.org/2000/svg" '
            'role="img" aria-labelledby="%s %s">'
            '<title id="%s">%s reference illustration</title>'
            '<g aria-hidden="true">%s</g></svg>'
            '<div class="sr-only" id="%s">%s</div>'
            %(did,tid,tid,title,''.join(parts),did,desc))

CSS='''#hw-otech{font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:#1F4A3C;max-width:518px;height:480px;margin:0 auto;padding:8px 4px;box-sizing:border-box;display:flex;flex-direction:column;overflow:hidden}
#hw-otech *{box-sizing:border-box}
/* This widget is self-contained -- it cannot rely on the host page defining
   .sr-only, so it ships its own. Without this rule every spoken twin renders
   VISIBLY. See ACCESSIBILITY_MARKUP_STANDARDS.md 0, caveat 1. */
#hw-otech .sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
#hw-otech .prompt{font-family:Georgia,"Times New Roman",serif;color:#222;font-size:14px;margin:0 0 8px;line-height:1.4;flex:0 0 auto}
#hw-otech .prompt b{color:#1F4A3C}
#hw-otech .bar{display:flex;flex-wrap:wrap;gap:5px;align-items:center;background:#f2f5f8;border:1px solid #d7dee6;border-radius:8px;padding:7px 9px;flex:0 0 auto}
#hw-otech .bar .lbl{font-size:11px;font-weight:600;color:#5b6b7b;text-transform:uppercase;letter-spacing:.4px;margin-right:2px}
#hw-otech .chip{font-family:inherit;font-size:12.5px;font-weight:600;color:#41506b;background:#fff;border:1px solid #d7dee6;border-radius:999px;padding:4px 9px;cursor:pointer}
#hw-otech .chip:hover{background:#EDF5F1}
#hw-otech .chip[aria-selected="true"]{background:#3A7664;color:#fff;border-color:#3A7664}
#hw-otech .panels{margin-top:10px;flex:1 1 auto;min-height:0;overflow-y:auto}
#hw-otech .pan{display:none}
#hw-otech .pan[aria-hidden="false"]{display:block}
#hw-otech .card{border:1px solid #d0d7de;border-radius:8px;overflow:hidden;background:#fff}
#hw-otech .badge{display:block;color:#fff;padding:7px 14px;font-weight:600;font-size:14px;letter-spacing:.3px;flex:0 0 auto}
#hw-otech .body{padding:14px 16px 16px}
#hw-otech .steps-col{}
#hw-otech .shot{margin-top:14px;text-align:center}
#hw-otech .shot img{max-width:470px;width:100%;margin:0 auto;border:1px solid #d0d7de;border-radius:8px;display:none}
#hw-otech .shot svg{max-width:470px;width:100%;height:auto;margin:0 auto;border:1px solid #d0d7de;border-radius:8px;display:block;background:#fff}
#hw-otech .shot .cap{display:block;margin-top:5px;font-size:11px;color:#6d7681;text-align:center}
#hw-otech .lead{font-family:Georgia,"Times New Roman",serif;font-size:13.5px;color:#333;margin:0 0 8px;line-height:1.45}
#hw-otech ol.steps{margin:4px 0 8px;padding-left:20px}
#hw-otech ol.steps li{font-family:Georgia,"Times New Roman",serif;font-size:13.5px;color:#333;line-height:1.5;margin:5px 0}
#hw-otech .mono{font-family:Consolas,"SFMono-Regular",Menlo,monospace;font-size:12.5px}
#hw-otech .kbd{font-family:Consolas,monospace;background:#eef2f6;border:1px solid #dde3ea;border-radius:4px;padding:1px 5px;font-size:12px;color:#24323f}
#hw-otech .result{display:block;margin-top:6px;color:#1e7e34;font-weight:600;font-size:13.5px}
@media (max-width:420px){#hw-otech{height:auto;overflow:visible}}'''


# --- Accessibility: every emitted chip gets a spoken twin ---------------------
# BINDING (ACCESSIBILITY_MARKUP_STANDARDS.md s1, and this skill's own
# ACCESSIBILITY section). A .mono/.kbd chip is silent-to-useless without one:
# NVDA reads "=NORM.S.INV(0.7357)" as "equals NORM dot S dot INV 0.7357" with
# the parentheses dropped entirely. The panel data below is written in plain
# <span class="mono">/<span class="kbd"> and this function does the labelling
# at render time, so an author never has to hand-write a twin.
import speech

CHIP = re.compile(r'<span class="(mono|kbd)">([\s\S]*?)</span>')


def twin_chips(html):
    """Wrap every .mono/.kbd chip as aria-hidden visual + sr-only spoken.

    Idempotent: a chip already inside an aria-hidden wrapper is left alone, so
    hand-written twins in the panel data are not double-wrapped.
    """
    def one(m):
        cls, inner = m.group(1), m.group(2)
        if html[max(0, m.start() - 26):m.start()].endswith(
                '<span aria-hidden="true">'):
            return m.group(0)
        spoken = speech.speak_text(inner)
        if not spoken:
            return m.group(0)
        return ('<span aria-hidden="true"><span class="%s">%s</span></span>'
                '<span class="sr-only">%s</span>' % (cls, inner, spoken))
    return CHIP.sub(one, html)


def shot_alt(label, title, lines, result):
    """Real alt text: what the shot shows and the value the tool displays.

    alt="Excel screenshot" says nothing. The generator already holds the mock
    screenshot's title, its lines and its result, so the honest description is
    free -- and it stays correct when the answer changes, because it is built
    from the same ANS source.
    """
    def spoken(x):
        # A trailing colon is a label separator in a mock screenshot ("A1 cell
        # value:"), not the range colon of A1:A4, so it must not read "to".
        x = re.sub(r":\s*$", "", (x or "").strip())
        return speech.speak_text(x) or x

    parts = [spoken(x) for x in lines if x]
    body = ", ".join(p for p in parts if p)
    res = spoken(result)
    if res:
        body = "%s, showing %s" % (body, res) if body else "showing %s" % res
    if not body:
        return "%s screenshot" % label
    return "%s, %s: %s." % (label, title, body) if title else "%s: %s." % (label, body)


PREFIX="Example_6.4.1"
chips=''.join('\n    <button class="chip" role="tab" data-k="%s" aria-selected="%s">%s</button>'
              %(k,'true' if i==0 else 'false',lbl) for i,(k,lbl,_,_,_,_,_,_,_,_) in enumerate(PANELS))
def pan(i,p):
    k,lbl,color,badge,lead,steps,res,stitle,slines,sres=p
    li=''.join('\n            <li>%s</li>'%twin_chips(s) for s in steps)
    lead=twin_chips(lead)
    # House rule: Excel, Desmos, R, and Minitab carry a screenshot; every other
    # tool is step-by-step instructions only (no .shot block, no image, no mock SVG).
    # Extensions as shipped: Excel/R/Minitab are PNG, Desmos is an animated GIF.
    SHOT_EXT={'xl':'png','ds':'gif','r':'png','mt':'png'}
    ext=SHOT_EXT.get(k)
    if ext:
        svg=shot_svg(k,color,stitle,slines,sres)
        alt=shot_alt(lbl,stitle,slines,sres).replace('"','&quot;')
        img='<img src="%s_%s.%s" alt="%s" onload="this.style.display=\'block\';this.parentNode.querySelector(\'svg\').style.display=\'none\'">'%(PREFIX,k,ext,alt)
        shot='<div class="shot">%s%s<span class="cap">%s &mdash; drop in %s_%s.%s</span></div>'%(img,svg,lbl,PREFIX,k,ext)
    else:
        shot=''
    return ('\n    <div class="pan" data-k="%s" aria-hidden="%s">'
            '\n      <div class="card"><span class="badge" style="background:%s">%s</span>'
            '\n        <div class="body">'
            '\n          <div class="steps-col">'
            '\n          <p class="lead">%s</p>'
            '\n          <ol class="steps">%s\n          </ol>'
            '\n          <span class="result">%s</span>'
            '\n          </div>%s'
            '\n        </div></div>\n    </div>'%(k,'false' if i==0 else 'true',color,badge,lead,li,res,shot))
panels=''.join(pan(i,p) for i,p in enumerate(PANELS))

# Answer-bearing prose, built from the single ANS source (never hand-typed here):
SR_H2=('Step-by-step instructions in several technologies for finding a z-value '
       'given an area of 0.7357 to its left; the answer is z is about %s.'%ANS)
PROMPT=('Find the <i>z</i>-value with an area of 0.7357 to its left. Choose a '
        'technology for step-by-step instructions. &nbsp; <b>z &asymp; %s</b>'%ANS)

SCRIPT='''(function(){
  var root=document.getElementById('hw-otech');
  var tabs=root.querySelectorAll('.chip');
  var pans=root.querySelectorAll('.pan');
  function show(k){
    tabs.forEach(function(t){t.setAttribute('aria-selected', t.getAttribute('data-k')===k ? 'true':'false');});
    pans.forEach(function(p){p.setAttribute('aria-hidden', p.getAttribute('data-k')===k ? 'false':'true');});
    postHeight();
  }
  tabs.forEach(function(t){t.addEventListener('click',function(){show(t.getAttribute('data-k'));});});
  function postHeight(){
    if(window.parent===window) return;
    var h=root.getBoundingClientRect().height+12;
    window.parent.postMessage({type:'hw-resize',height:Math.ceil(h)},'*');
  }
  window.addEventListener('resize',postHeight);
  postHeight();
})();'''
HTML='''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Example 6.4.1: Finding a z-Value Given the Area to Its Left &mdash; Other Technologies</title>
<style>
%s
</style>
</head>
<body>
<div id="hw-otech">
  <h4 class="sr-only" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">%s</h4>
  <p class="prompt">%s</p>
  <div class="bar" role="tablist" aria-label="Other technologies">
    <span class="lbl">Show:</span>%s
  </div>
  <div class="panels">%s
  </div>
</div>
<script>
%s
</script>
<script>
/* GT CMS auto-resize (GT note 2026-12-03; Embed block requested). Inside a frame:
   natural page height, then GT's message with GT's measure. The 'hw-resize' /
   hwExplorer messages above still serve the Finders. */
(function () {
  if (window.parent === window) return;
  var st = document.createElement('style');
  st.textContent = 'html,body{height:auto!important;min-height:0!important}';
  document.head.appendChild(st);
  var last = -1;
  function sendHeight(force) {
    var h = Math.ceil(document.documentElement.getBoundingClientRect().height);
    if (!force && h === last) return;
    last = h;
    window.parent.postMessage({ type: 'widget:resize', height: h }, '*');
  }
  window.addEventListener('load', function () { sendHeight(true); });
  if (window.ResizeObserver) {
    new ResizeObserver(function () { sendHeight(false); }).observe(document.documentElement);
  } else {
    setInterval(function () { sendHeight(false); }, 500);
  }
  window.addEventListener('message', function (event) {
    if (event.data && event.data.type === 'widget:request-height') sendHeight(true);
  });
  sendHeight(true);
})();
</script>
</body>
</html>
'''%(CSS,SR_H2,PROMPT,chips,panels,SCRIPT)

# --- Build-time self-check: the answer must appear and must be the ANS value ---
# Guards against a future author re-typing a table-rounded value into any panel.
assert ('&asymp; %s'%ANS) in PROMPT, "prompt answer is not the derived ANS"
assert HTML.count('&asymp; %s'%ANS) >= len(PANELS), (
    "a panel Result does not match the single ANS source -- do not hand-type answers")

import sys as _sys
_out = _sys.argv[1] if len(_sys.argv) > 1 else '/tmp/otech_full.html'
open(_out, 'w').write(HTML)
print('built bytes:', len(HTML), ' ANS =', ANS, ' ->', _out)
