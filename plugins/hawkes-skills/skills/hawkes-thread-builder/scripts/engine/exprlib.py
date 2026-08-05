# Canonical MathML builders cloned from the shipped BEG_4e_8_3_TH2.json expression set.
M='<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline">'
MB='<math xmlns="http://www.w3.org/1998/Math/MathML" display="block">'
def bare(x): return {"value":f"{x}","mathml":f'{M}<mrow><mn>{x}</mn></mrow></math>'}
def eq_n(n): return {"value":f"n = {n}","mathml":f'{M}<mrow><mi>n</mi><mo>&#x0003D;</mo><mn>{n}</mn></mrow></math>'}
def barvar(sym,v):  # \bar{x}= v  (sym 'x' or 'd')
    return {"value":f"\\bar{{{sym}}} = {v}","mathml":f'{M}<mrow><mover><mrow><mi>{sym}</mi></mrow><mo stretchy="true">&#x000AF;</mo></mover><mo>&#x0003D;</mo><mn>{v}</mn></mrow></math>'}
def s_simple(v): return {"value":f"s = {v}","mathml":f'{M}<mrow><mi>s</mi><mo>&#x0003D;</mo><mn>{v}</mn></mrow></math>'}
def s_sub(v):  # s_d = v
    return {"value":f"s_d = {v}","mathml":f'{M}<mrow><msub><mi>s</mi><mi>d</mi></msub><mo>&#x0003D;</mo><mn>{v}</mn></mrow></math>'}
def df_eq(d): return {"value":f"df = n - 1 = {d}","mathml":f'{M}<mrow><mi>d</mi><mi>f</mi><mo>&#x0003D;</mo><mi>n</mi><mo>&#x02212;</mo><mn>1</mn><mo>&#x0003D;</mo><mn>{d}</mn></mrow></math>'}
def tcrit(a,df,tc): return {"value":f"t_{{{a},\\,{df}}} \\approx {tc}","mathml":f'{M}<mrow><msub><mi>t</mi><mrow><mn>{a}</mn><mo>&#x0002C;</mo><mspace width="0.167em" /><mn>{df}</mn></mrow></msub><mo>&#x02248;</mo><mn>{tc}</mn></mrow></math>'}
def se_formula(den='n',sub=''):  # SE = s_(d)/sqrt(n)
    num = f'<msub><mi>s</mi><mi>d</mi></msub>' if sub=='d' else '<mi>s</mi>'
    val = "\\dfrac{s_d}{\\sqrt{n}}" if sub=='d' else "\\dfrac{s}{\\sqrt{n}}"
    return {"value":f"\\text{{SE}} = {val}","mathml":f'{MB}<mrow><mtext>SE</mtext><mo>&#x0003D;</mo><mstyle displaystyle="true" scriptlevel="0"><mfrac><mrow>{num}</mrow><mrow><msqrt><mrow><mi>n</mi></mrow></msqrt></mrow></mfrac></mstyle></mrow></math>'}
def se_calc(num,den,val): return {"value":f"\\text{{SE}} = \\dfrac{{{num}}}{{\\sqrt{{{den}}}}} \\approx {val}","mathml":f'{MB}<mrow><mtext>SE</mtext><mo>&#x0003D;</mo><mstyle displaystyle="true" scriptlevel="0"><mfrac><mrow><mn>{num}</mn></mrow><mrow><msqrt><mrow><mn>{den}</mn></mrow></msqrt></mrow></mfrac></mstyle><mo>&#x02248;</mo><mn>{val}</mn></mrow></math>'}
def me_formula(): return {"value":"\\text{ME} = t^* \\cdot \\text{SE}","mathml":f'{MB}<mrow><mtext>ME</mtext><mo>&#x0003D;</mo><msup><mi>t</mi><mo>&#x0002A;</mo></msup><mo>&#x000B7;</mo><mtext>SE</mtext></mrow></math>'}
def me_calc(a,b,c): return {"value":f"\\text{{ME}} = {a} \\cdot {b} \\approx {c}","mathml":f'{MB}<mrow><mtext>ME</mtext><mo>&#x0003D;</mo><mn>{a}</mn><mo>&#x000B7;</mo><mn>{b}</mn><mo>&#x02248;</mo><mn>{c}</mn></mrow></math>'}
def lower(m,e,L): return {"value":f"\\text{{Lower}} = {m} - {e} \\approx {L}","mathml":f'{MB}<mrow><mtext>Lower</mtext><mo>&#x0003D;</mo><mn>{m}</mn><mo>&#x02212;</mo><mn>{e}</mn><mo>&#x02248;</mo><mn>{L}</mn></mrow></math>'}
def upper(m,e,U): return {"value":f"\\text{{Upper}} = {m} + {e} \\approx {U}","mathml":f'{MB}<mrow><mtext>Upper</mtext><mo>&#x0003D;</mo><mn>{m}</mn><mo>&#x0002B;</mo><mn>{e}</mn><mo>&#x02248;</mo><mn>{U}</mn></mrow></math>'}
def interval(L,U): return {"value":f"({L},\\, {U})","mathml":f'{M}<mrow><mo stretchy="false">&#x00028;</mo><mn>{L}</mn><mo>&#x0002C;</mo><mspace width="0.167em" /><mn>{U}</mn><mo stretchy="false">&#x00029;</mo></mrow></math>'}
def pct(p): return {"value":f"{p}\\percent","mathml":f'{M}<mrow><mn>{p}</mn><mi>&#x00025;</mi></mrow></math>'}  # \percent, never \% (QB editors, 2026-08-05)
def tstat_formula(): return {"value":"t = \\dfrac{\\bar{d}}{\\text{SE}}","mathml":f'{MB}<mrow><mi>t</mi><mo>&#x0003D;</mo><mstyle displaystyle="true" scriptlevel="0"><mfrac><mrow><mover><mrow><mi>d</mi></mrow><mo stretchy="true">&#x000AF;</mo></mover></mrow><mrow><mtext>SE</mtext></mrow></mfrac></mstyle></mrow></math>'}
def tstat_calc(d,se,t): return {"value":f"t = \\dfrac{{{d}}}{{{se}}} \\approx {t}","mathml":f'{MB}<mrow><mi>t</mi><mo>&#x0003D;</mo><mstyle displaystyle="true" scriptlevel="0"><mfrac><mrow><mn>{d}</mn></mrow><mrow><mn>{se}</mn></mrow></mfrac></mstyle><mo>&#x02248;</mo><mn>{t}</mn></mrow></math>'}
def alpha(a): return {"value":f"\\alpha = {a}","mathml":f'{M}<mrow><mi>&#x003B1;</mi><mo>&#x0003D;</mo><mn>{a}</mn></mrow></math>'}
def hyp(op):  # H0/H1: mu_d op 0 ; op in ('=','>')
    o = '&#x0003D;' if op=='=' else '&#x0003E;'
    sub='0' if op=='=' else '1'
    return {"value":f"H_{sub}\\!: \\mu_d {op} 0","mathml":f'{M}<mrow><msub><mi>H</mi><mn>{sub}</mn></msub><mo>:</mo><msub><mi>&#x003BC;</mi><mi>d</mi></msub><mo>{o}</mo><mn>0</mn></mrow></math>'}
def diff_formula(): return {"value":"d = \\text{2010s average} - \\text{1990s average}","mathml":f'{M}<mrow><mi>d</mi><mo>&#x0003D;</mo><mtext>2010s\\u00a0average</mtext><mo>&#x02212;</mo><mtext>1990s\\u00a0average</mtext></mrow></math>'.replace('\\u00a0','&#160;')}
def entry(i,e): return {"id":"","index":i,"value":e["value"],"mathml":e["mathml"]}

# ---- two-sample (independent) builders for 9.2 (shipped MathML vocabulary only:
#      no msubsup; mover as <mover><mrow><mi>x</mi></mrow><mo stretchy>; block fractions in mstyle) ----
def _barsub(num):  # x-bar with subscript `num`
    return (f'<msub><mover><mrow><mi>x</mi></mrow><mo stretchy="true">&#x000AF;</mo></mover>'
            f'<mrow><mn>{num}</mn></mrow></msub>')
def _nsub(num): return f'<msub><mi>n</mi><mrow><mn>{num}</mn></mrow></msub>'
def _ssq(num):  # s_num squared, via msup(msub(...),2)
    return f'<msup><mrow><msub><mi>s</mi><mrow><mn>{num}</mn></mrow></msub></mrow><mrow><mn>2</mn></mrow></msup>'
def barvar_sub(sub,v):  # \bar{x}_sub = v
    return {"value":f"\\bar{{x}}_{sub} = {v}","mathml":f'{M}<mrow>{_barsub(sub)}<mo>&#x0003D;</mo><mn>{v}</mn></mrow></math>'}
def s_num(sub,v):  # s_sub = v
    return {"value":f"s_{sub} = {v}","mathml":f'{M}<mrow><msub><mi>s</mi><mrow><mn>{sub}</mn></mrow></msub><mo>&#x0003D;</mo><mn>{v}</mn></mrow></math>'}
def eq_nsub(sub,n):
    return {"value":f"n_{sub} = {n}","mathml":f'{M}<mrow>{_nsub(sub)}<mo>&#x0003D;</mo><mn>{n}</mn></mrow></math>'}
def df2(d):  # df = n1 + n2 - 2 = d
    return {"value":f"df = n_1 + n_2 - 2 = {d}","mathml":f'{M}<mrow><mi>d</mi><mi>f</mi><mo>&#x0003D;</mo>{_nsub(1)}<mo>&#x0002B;</mo>{_nsub(2)}<mo>&#x02212;</mo><mn>2</mn><mo>&#x0003D;</mo><mn>{d}</mn></mrow></math>'}
def diffmeans(v):  # \bar{x}_2 - \bar{x}_1 = v
    return {"value":f"\\bar{{x}}_2 - \\bar{{x}}_1 = {v}","mathml":f'{M}<mrow>{_barsub(2)}<mo>&#x02212;</mo>{_barsub(1)}<mo>&#x0003D;</mo><mn>{v}</mn></mrow></math>'}
def sp_formula():
    num=(f'<mo stretchy="false">&#x00028;</mo>{_nsub(1)}<mo>&#x02212;</mo><mn>1</mn><mo stretchy="false">&#x00029;</mo>{_ssq(1)}'
         f'<mo>&#x0002B;</mo><mo stretchy="false">&#x00028;</mo>{_nsub(2)}<mo>&#x02212;</mo><mn>1</mn><mo stretchy="false">&#x00029;</mo>{_ssq(2)}')
    den=f'{_nsub(1)}<mo>&#x0002B;</mo>{_nsub(2)}<mo>&#x02212;</mo><mn>2</mn>'
    return {"value":"s_p = \\sqrt{\\dfrac{(n_1-1)s_1^2 + (n_2-1)s_2^2}{n_1+n_2-2}}",
            "mathml":f'{MB}<mrow><msub><mi>s</mi><mrow><mi>p</mi></mrow></msub><mo>&#x0003D;</mo><msqrt><mrow><mstyle displaystyle="true" scriptlevel="0"><mfrac><mrow>{num}</mrow><mrow>{den}</mrow></mfrac></mstyle></mrow></msqrt></mrow></math>'}
def sp_calc(v):
    return {"value":f"s_p \\approx {v}","mathml":f'{M}<mrow><msub><mi>s</mi><mrow><mi>p</mi></mrow></msub><mo>&#x02248;</mo><mn>{v}</mn></mrow></math>'}
def se2_formula():
    inner=(f'<mstyle displaystyle="true" scriptlevel="0"><mfrac><mn>1</mn><mrow>{_nsub(1)}</mrow></mfrac></mstyle>'
           f'<mo>&#x0002B;</mo><mstyle displaystyle="true" scriptlevel="0"><mfrac><mn>1</mn><mrow>{_nsub(2)}</mrow></mfrac></mstyle>')
    return {"value":"\\text{SE} = s_p\\sqrt{\\dfrac{1}{n_1}+\\dfrac{1}{n_2}}",
            "mathml":f'{MB}<mrow><mtext>SE</mtext><mo>&#x0003D;</mo><msub><mi>s</mi><mrow><mi>p</mi></mrow></msub><msqrt><mrow>{inner}</mrow></msqrt></mrow></math>'}
def se2_calc(v):
    return {"value":f"\\text{{SE}} \\approx {v}","mathml":f'{M}<mrow><mtext>SE</mtext><mo>&#x02248;</mo><mn>{v}</mn></mrow></math>'}
