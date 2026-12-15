"""Residual maths audit — shape-independent.

Strip everything legitimately marked up, then assert no maths remains.
SKILL.md: "Audit by what is LEFT, not by what matched."
"""
import json,re,sys,glob,collections,html

FIELDS=('questionStatement','questionTemplate','questionHeader','hint','solution',
        'explainError','stepByStep','instruction')

_FIG_DESC_OPEN = re.compile(
    r'(?is)(?:</svg\s*>|<img\b[^>]*>)\s*(?:<br\s*/?>\s*|&nbsp;\s*|</div\s*>\s*)*'
    # </div> allowed: svg_math_labels wraps the <svg> in its own div, so the description
    # follows the wrapper's close tag (TH9 2.2 bar graph, 2026-12-03).
    r'(<div\b(?=[^>]*\bid\s*=)(?=[^>]*\bclass\s*=\s*"[^"]*\bsr-only\b)[^>]*>)')
_DIV_TAG = re.compile(r'(?is)<div\b[^>]*>|</div\s*>')


def _drop_figure_descriptions(t):
    """Blank each sr-only figure description (see the call site for why)."""
    while True:
        m = _FIG_DESC_OPEN.search(t)
        if not m:
            return t
        start = m.start(1)
        depth, end = 0, None
        for tag in _DIV_TAG.finditer(t, start):
            depth += -1 if tag.group(0).startswith('</') else 1
            if depth == 0:
                end = tag.end()
                break
        if end is None:
            return t[:start] + ' ' + t[start:].replace('<div', ' <div ', 0)
        t = t[:start] + ' ' + t[end:]


def strip(t):
    # Ordinals are the documented Expression Builder exception and are written
    # 50<sup>th</sup>. Tag stripping below inserts a space, so "50 th" no longer
    # matches EXEMPT's \b\d+(?:st|nd|rd|th)\b and every correct ordinal was
    # reported as residue (found 2026-09-08 across 3.3.CQ3/TB37/TB38/TB40).
    # Rejoin the digits and the suffix BEFORE anything else runs.
    t = re.sub(r'(\d+)\s*<sup>\s*(st|nd|rd|th)\s*</sup>', r'\1\2', t, flags=re.I)
    # the standard-normal / binomial LOOKUP table is a reference grid; its cells
    # are baked numerals, the same documented exception as SVG tick labels
    t=re.sub(r'<div class="zthl".*?</table>\s*</div>\s*</div>',' ',t,flags=re.S|re.I)
    t=re.sub(r'<table class="(?:qbx-)?zt".*?</table>',' ',t,flags=re.S|re.I)
    # The t-table and the chi-square table are the same kind of reference grid
    # and share one markup family: <div class="qbx-tthl"> holding a visible
    # <span class="qbx-ttcap"> title and <table class="qbx-tt">, whose sr-only
    # <caption> names the highlighted row and column ("df = 9", "0.975 and
    # 0.025"). Both are the table, not prose. Without this, 8.2.RD1/RD2,
    # 8.3.RD1/TB21-22 and 8.5.CQ5/RD1 reported every printed cell as residue
    # (2026-10-30). Only the table and its own title go; the prose around the
    # panel ("In the table, the critical values are ...") stays audited.
    t=re.sub(r'<table class="qbx-tt".*?</table>',' ',t,flags=re.S|re.I)
    t=re.sub(r'<span class="qbx-ttcap">.*?</span>',' ',t,flags=re.S|re.I)
    t=re.sub(r'<style\b.*?</style>',' ',t,flags=re.S|re.I)
    # A technology command that carries its spoken twin sits OUTSIDE the
    # Builder by rule, not by oversight: a cell range cannot be spoken
    # "A2 to A53" from inside MathML, so a command with no variable in it
    # ships as <code> plus an sr-only twin (SKILL.md 2, the variable-or-not
    # table; Elite, 3.3.TB8, 2026-09-23). Its arguments travel with it, so
    # neither half is residue -- otherwise the corrected question reports the
    # literal "102" the ruling put there.
    t=re.sub(r'<span[^>]*aria-hidden="true"[^>]*>\s*<code\b.*?</code>\s*</span>\s*'
             r'<span[^>]*class="[^"]*\bsr-only\b[^"]*"[^>]*>.*?</span>',' ',t,flags=re.S|re.I)
    # the other tag order, <code><span aria-hidden>typed</span><span sr-only>twin</span></code>, the same
    # command (A7, Ch8 tech block walk, Hala 2026-12-15)
    t=re.sub(r'<code\b[^>]*>\s*<span[^>]*aria-hidden="true"[^>]*>.*?</span>\s*'
             r'<span[^>]*class="[^"]*\bsr-only\b[^"]*"[^>]*>.*?</span>',' ',t,flags=re.S|re.I)
    # §11 Group B: a figure's DESCRIPTION lives in a <div class="sr-only"
    # id="..."> placed straight after the graphic, and the id is what the
    # <svg>/<img> points at with aria-describedby. Its numbers ARE the drawing
    # -- "first quartile about 15, median about 18" is the spoken twin of the
    # tick labels the <svg> strip below already exempts for exactly this reason,
    # so a rule that exempts the picture but not its description asks the author
    # to build maths that only a screen reader ever hears. Seven hits across
    # 3.3.CQ1 (an <img> + img-desc) and 3.3.CQ3 (an inline <svg>), 2026-09-08.
    #
    # Deliberately narrow, and NOT a general sr-only exemption:
    #   * <div> only -- an sr-only SPAN in prose is a spoken twin of visible
    #     text and can legitimately hide unbuilt maths, so it stays audited;
    #   * the div must carry an id (that is what aria-describedby binds to);
    #   * it must FOLLOW an <svg> or <img>, so a bare sr-only div is unaffected.
    # Runs BEFORE the <svg> strip below, which would eat the anchor.
    # A technology card's command spelled glyph by glyph: an aria-hidden
    # operator or bracket with its spoken sr-only twin right after it
    # ("=" / "equals", "/" / "divided by"). The spoken half carries it; the
    # glyph is the calculator's own keystroke, not unbuilt maths (3.1.CQ7,
    # 2026-09-25, rebuilt to the 3.1.CQ6 card shape).
    # Widened to any digit-free visible half ("X = [ … ]" / "X equals the list
    # of scores"): with no digit in it, the only thing it can carry is an
    # operator the twin already speaks.
    t=re.sub(r'<span[^>]*aria-hidden="true"[^>]*>[^<\d]*</span>\s*'
             r'(?=<span[^>]*class="[^"]*\bsr-only\b)',' ',t,flags=re.I)
    # A twinned sub/superscript: <span aria-hidden><var>s</var><sup>2</sup></span>
    # <span class="sr-only">s squared</span>. The authoring rule (validate §2/§3)
    # names this twin as THE form for a sub/sup in prose, so its digit is not
    # unbuilt maths; flagging it would contradict the rule (3.2.RD1, 2026-09-25).
    t=re.sub(r'<span[^>]*aria-hidden="true"[^>]*>\s*(?:<var>[^<]*</var>|[A-Za-z]+)\s*'
             r'<su[bp]>[^<]{1,6}</su[bp]>\s*</span>\s*'
             r'<span[^>]*class="[^"]*\bsr-only\b[^"]*"[^>]*>[^<]*</span>',' ',t,flags=re.I)
    # A technology formula typed as code in <samp> (Excel: =QUARTILE.INC(A1:R1,3)) is the command
    # as the student types it, the same rule as the <code> card above: its arguments are not
    # unbuilt maths (Arkansas Tech 4.3 technology notes, 2026-11-17).
    t=re.sub(r'<samp\b.*?</samp>',' ',t,flags=re.S|re.I)
    t=_drop_figure_descriptions(t)
    t=re.sub(r'<svg\b.*?</svg>',' ',t,flags=re.S|re.I)          # §7: tick labels exempt
    t=re.sub(r'<math\b.*?</math>',' ',t,flags=re.S|re.I)
    t=re.sub(r'<small><em>Source:.*?</em></small>',' ',t,flags=re.S|re.I)
    t=re.sub(r'Source:[^<]*',' ',t,flags=re.I)                   # citation coordinates
    t=re.sub(r'@Expression\[\d+\]',' EXPR ',t)
    t=re.sub(r'@Variable\.\w+\[\w+\]',' VAR ',t)
    t=re.sub(r'<[^>]+>',' ',t)
    t=html.unescape(t)   # &#39; &#269; &ndash; are text, not digits                                   # tags: attrs hold px/colours
    return t

# things that are legitimately digits in prose
EXEMPT=re.compile(r"""
   \b\d+(?:st|nd|rd|th)\b            # ordinals: the documented Builder exception
 | \bTI-\d+\b | \bTI-\d+\s*Plus\b
 | \b[A-Z]{3,}-\d+\b                # a named designation, "COVID-19" (4.4.RD3)
 | \b\d:\d-Var\s+Stats\b | \b\d-Var\s+Stats\b | \bL\d\b   # TI menu item and list names
 | \b(?:[0-9A-F]\s*[:,]\s*)?[12]-?\s*(?:Prop|Samp)\s*[ZTF]\s*(?:Test|Int)\b   # TI test names and their
                                  # spoken twins, "2-PropZTest" / "6, 2 Prop Z Test" (TH9 2026-12-03)
 | \b(?:Steps|Parts)\s+\d+(?:\s*,\s*\d+)*(?:\s*,?\s*and\s+\d+)?\b   # "Steps 1, 2 and 4" (labels)
 | \b(?:Step|Row|Column|Chapter|Lesson|Part|Table|Figure)\s+\d+\b
 | \bValue\s+\d+\b(?=\s+(?:is\s+)?EXPR)   # a dialog's own NUMBERED FIELD LABEL, and only
                                  # ("Value 1 is <ref>": the house card form, Elite 97f0cf11)
                                  # when the field's contents follow it as a built
                                  # ref. JMP's two-boundary option really is
                                  # captioned "Value 1" / "Value 2", the same class
                                  # as Row/Column above. The lookahead is what keeps
                                  # this off real mathematics: "a value 1 more than"
                                  # and chapter 4-5's "values 0 and 1" stay audited,
                                  # and those 13 files were checked before and after.
 | \b(?:Sample|Population|Probability)\s+[12]\b   # a tool's own numbered group or box
                                  # name, the same class as Value 1: Rguroo's "Label is
                                  # Population 1", Desmos's "+ SAMPLE 2 (optional)",
                                  # Minitab's "Probability 2" box (BEG4 Ch8/Ch9 tech
                                  # blocks, Hala 'Yes, fix all seven' 2026-12-07)
 | \b[12]-Sample\s+[ZTzt]\b         # Minitab's 1-Sample Z / 2-Sample t menu items
 | \b\d+\s*(?:decimal\s+)?places?\b        # "to 5 decimal places"
 | \bround(?:ed|ing)?\b[^.]{0,40}?\b\d+\b   # any rounding instruction
 | \bcolumn\s*\.\d+\b
 | \b(?:1[6-9]|20)\d{2}\s*(?:&ndash;|–|—|-)\s*\d{2}\b   # a season label, "2024-25"
                                  # (SME ruling on 5.3.RD3: a season is a date
                                  # label, not two bounds to build). This sits
                                  # BEFORE the plain year so the year half does
                                  # not get eaten first, leaving "-25" as residue.
 | \b(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2}\b   # a calendar date, "May 27"
 | \b(?:1[6-9]|20)\d{2}\b            # years, incl. historic records (1851, the
                                  # start of the NOAA hurricane database, 5.3.RD2)
 | (?:\b\w+|μ|σ|&mu;|&sigma;)\s*=\s*(?=EXPR)   # a FORM-FIELD LABEL before a ref
                                     # ("Enter area = EXPR, mu = EXPR"). 6.4.CQ2 ships
                                     # this and Elite reviewed it clean: it mirrors the
                                     # calculator's own screen, it is not a relation.
 | =\s*(?=NORM|CDF|IDF|invNorm|normalcdf|pnorm|qnorm)     # "type =NORM.S.INV" is the formula name
 | \d+\s*(?:–|-|—|to)\s*(?:to\s*)?\d+                 # a printed range, incl. the en-dash twin
 | \b\d+[\s-]*and[\s-]*(?:older|above|over|under|below)\b   # "60-and-older" band label
 | \bnegative\s+\d+(?:\.\d+)?\b     # the sr-only twin of a row label
 | (?<![\w.,$&;−-])\b\d\b(?![.,]\d)(?=\s+(?!(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|inch(?:es)?|feet|foot|pounds?|ounces?|miles?|percent|degrees?|grams?|kilograms?|liters?|meters?|dollars?|cents?|kg|g|mg|cm|mm|km|lb|oz|ml|mL)\b)[a-z])
                                  # a whole number under 10 in a sentence ("2 of every",
                                  # "1 sample"): plain text by the author's ruling of
                                  # 2026-10-25 (SKILL.md, rulings on the conflicts).
                                  # A value WITH a unit ("2 hours") is still audited.
""",re.I|re.X)

MATHS=re.compile(r'(?<![\w.])\d+(?:[.,]\d+)?(?![\w])|(?:&minus;|&#8722;|−|&times;|×|&plusmn;|±)|(?<=\s)=(?=\s)')

def audit(path):
    q=json.load(open(path,encoding='utf-8'))
    if not isinstance(q,dict): return []
    hits=[]
    def walk(o,where,key=None):
        # The field marker is the IMMEDIATE key, never inherited: stepByStep is a
        # list of dicts whose numeric metadata (sbsStep, decimalAccuracy) is
        # stored as strings, and an inherited marker read those as prose --
        # 8 phantom hits in 6.2.CQ2 alone.
        if isinstance(o,dict):
            for k,v in o.items(): walk(v, where if k not in FIELDS else f'{where}.{k}', k)
        elif isinstance(o,list):
            for v in o: walk(v,where,key)
        elif isinstance(o,str) and key in FIELDS:
            r=EXEMPT.sub(' ',strip(o))
            for m in MATHS.finditer(r):
                ctx=re.sub(r'\s+',' ',r[max(0,m.start()-45):m.end()+30]).strip()
                hits.append((where,m.group(0),ctx))
    for si,st in enumerate(q.get('steps') or []): walk(st,f'steps[{si}]')
    return hits

if __name__=='__main__':
    files=sorted(glob.glob(sys.argv[1]))
    tot=collections.Counter(); shown=0
    for f in files:
        h=audit(f)
        if h:
            tot[f]=len(h)
            if shown<int(sys.argv[2] if len(sys.argv)>2 else 6):
                print(f'--- {f.split("/")[-1]}  ({len(h)})')
                seen=set()
                for w,tok,c in h:
                    if c[:45] in seen: continue
                    seen.add(c[:45]); print(f'    [{tok}] …{c[:105]}')
                    if len(seen)>=4: break
                shown+=1
    print(f'\nfiles with residue: {len(tot)}   total hits: {sum(tot.values())}')
