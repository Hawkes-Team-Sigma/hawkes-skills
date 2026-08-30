"""Residual maths audit — shape-independent.

Strip everything legitimately marked up, then assert no maths remains.
SKILL.md: "Audit by what is LEFT, not by what matched."
"""
import json,re,sys,glob,collections,html

FIELDS=('questionStatement','questionTemplate','questionHeader','hint','solution',
        'explainError','stepByStep','instruction')

def strip(t):
    # the standard-normal / binomial LOOKUP table is a reference grid; its cells
    # are baked numerals, the same documented exception as SVG tick labels
    t=re.sub(r'<div class="zthl".*?</table>\s*</div>\s*</div>',' ',t,flags=re.S|re.I)
    t=re.sub(r'<table class="(?:qbx-)?zt".*?</table>',' ',t,flags=re.S|re.I)
    t=re.sub(r'<style\b.*?</style>',' ',t,flags=re.S|re.I)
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
 | \b(?:Step|Row|Column|Chapter|Lesson|Part|Table|Figure)\s+\d+\b
 | \b\d+\s*(?:decimal\s+)?places?\b        # "to 5 decimal places"
 | \bround(?:ed|ing)?\b[^.]{0,40}?\b\d+\b   # any rounding instruction
 | \bcolumn\s*\.\d+\b
 | \b(?:19|20)\d{2}\b               # years
 | (?:\b\w+|μ|σ|&mu;|&sigma;)\s*=\s*(?=EXPR)   # a FORM-FIELD LABEL before a ref
                                     # ("Enter area = EXPR, mu = EXPR"). 6.4.CQ2 ships
                                     # this and Elite reviewed it clean: it mirrors the
                                     # calculator's own screen, it is not a relation.
 | =\s*(?=NORM|CDF|IDF|invNorm|normalcdf|pnorm|qnorm)     # "type =NORM.S.INV" is the formula name
 | \d+\s*(?:–|-|—|to)\s*(?:to\s*)?\d+                 # a printed range, incl. the en-dash twin
 | \b\d+[\s-]*and[\s-]*(?:older|above|over|under|below)\b   # "60-and-older" band label
 | \bnegative\s+\d+(?:\.\d+)?\b     # the sr-only twin of a row label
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
