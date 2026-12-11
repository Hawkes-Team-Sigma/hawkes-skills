# Value-filled 9-tool Technology-Instructions widget.
# Scaffold cloned from BEG_4e_5_3_RD1 (mp-<suf> radio-pill pattern, proven on the
# student screen: class-based :checked selectors, @media print expands all panels).
_TOOLS=[("ti","TI-84","#3a3a3c"),("xl","Excel","#217346"),("ds","Desmos","#2f9e44"),
        ("r","R","#2066b0"),("mt","Minitab","#6aa84f"),("rg","Rguroo","#7b4fa3"),
        ("sp","SPSS","#cc3333"),("jmp","JMP","#d17a00"),("hk","Hawkes","#1f4e78")]
def _co(c): return f'<code style="font-family:Consolas,monospace">{c}</code>'
def _g(v):  return f'<span style="color:#1e7e34;font-weight:600">{v}</span>'
def _card(bg,htext,steps):
    lis="".join(f"<li>{s}</li>" for s in steps)
    return (f'<div style="border:1px solid #e1e4e8;border-radius:8px;margin:6px 0;overflow:hidden">'
            f'<div style="background:{bg};color:#fff;font-weight:600;padding:7px 12px">{htext}</div>'
            f'<ol style="margin:8px 0;padding-left:22px;font-size:13px;line-height:1.55">{lis}</ol></div>')

def mp_widget(suf,title,cards,table_html=None):
    """cards: dict tool_key -> inner card HTML. table_html: optional leading Table pill."""
    S=suf
    keys=([("tb","Table")] if table_html else [])+[(k,l) for k,l,_ in _TOOLS]
    css=["<style>",
      f".mp-{S}{{display:block;border:1px solid #d7dee6;border-radius:10px;overflow:hidden;background:#fff;margin:14px 0;max-width:660px;}}",
      # F1 (Hala 2026-12-10): radios out of sight but focusable; ring on the focused pill (below)
      f'.mp-{S}{{position:relative !important;}}.mp-{S} input[type="radio"]{{position:absolute !important;top:0 !important;left:0 !important;opacity:0 !important;width:1px !important;height:1px !important;margin:0 !important;}}',
      f".mp-{S} .bar-{S}{{display:flex;flex-wrap:wrap;gap:5px;background:#f2f5f8;border-bottom:1px solid #d7dee6;padding:8px 10px;align-items:center;}}",
      f".mp-{S} .bar-{S} label{{padding:5px 12px;border-radius:999px;font-size:13px;font-weight:600;color:#41506b;background:#fff;border:1px solid #d7dee6;cursor:pointer;user-select:none;}}",
      f".mp-{S} .bar-{S} label:hover{{background:#eef3f8;}}",
      f".mp-{S} .bar-{S} .grp{{font-weight:700;font-size:12px;color:#5b6b7b;margin:0 2px 0 8px;padding-left:10px;border-left:1px solid #cdd6df;text-transform:uppercase;letter-spacing:.4px;}}",
      f".mp-{S} .pan-{S}{{display:none !important;padding:14px 16px;}}",
      f".mp-{S} .ph-{S}{{display:none;}}"]
    for k,_ in keys:
        css.append(f".mp-{S} input.r-{S}-{k}:checked ~ .bar-{S} label.l-{S}-{k}{{background:#1f6fb2;color:#fff;border-color:#1f6fb2;}}")
        css.append(f".mp-{S} input.r-{S}-{k}:focus-visible ~ .bar-{S} label.l-{S}-{k}{{outline:3px solid #1f6fb2;outline-offset:2px;}}")
        css.append(f".mp-{S} input.r-{S}-{k}:checked ~ .pans-{S} .p-{S}-{k}{{display:block !important;}}")
    css.append(f"@media print{{.mp-{S} .pan-{S}{{display:block !important;border-top:1px solid #eef1f4;}}.mp-{S} .bar-{S}{{display:none !important;}}.mp-{S} .ph-{S}{{display:block;font-weight:700;margin:6px 0 4px;color:#1f6fb2;}}}}")
    css.append("</style>")
    # S6 (Hala 2026-12-10): one spoken line before the radios; the caption is aria-hidden
    say="Choose the table or the technology instructions for one tool:" if table_html else "Choose the technology instructions for one tool:"
    radios=f'<span class="sr-only">{say}&nbsp;</span>'+"".join(f'<input type="radio" name="mp{S}" class="r-{S}-{k}" id="mp-{S}-{k}"{" checked" if i==0 else ""}>' for i,(k,_) in enumerate(keys))
    bar=[f'<div class="bar-{S}">']
    if table_html: bar.append(f'<label class="l-{S}-tb" for="mp-{S}-tb">Table</label>')
    bar.append(f'<span class="grp" aria-hidden="true">Technology Instructions:</span>')
    for k,l,_ in _TOOLS: bar.append(f'<label class="l-{S}-{k}" for="mp-{S}-{k}">{l}</label>')
    bar.append("</div>")
    pans=[f'<div class="pans-{S}">']
    if table_html: pans.append(f'<div class="pan-{S} p-{S}-tb"><span class="ph-{S}">Table</span>{table_html}</div>')
    for k,l,_ in _TOOLS: pans.append(f'<div class="pan-{S} p-{S}-{k}"><span class="ph-{S}">{l}</span>{cards[k]}</div>')
    pans.append("</div>")
    head=f'<div style="background:#1f4e78;color:#fff;font-weight:600;padding:8px 14px;border-top-left-radius:10px;border-top-right-radius:10px;">{title}</div>'
    return "".join(css)+f'<div class="mp-{S}">'+head+radios+"".join(bar)+"".join(pans)+"</div>"

# ---- descriptive statistics (mean & sample SD of raw data) ----
def desc_cards(mean,sd,n,dataword):
    d="the "+dataword
    return {
     "ti":_card("#3a3a3c","TI-84 Plus &middot; 1-Var Stats",[f"Enter {d} into list <b>L1</b>.",f"Press <b>STAT</b> &rarr; <b>CALC</b> &rarr; <b>1-Var Stats</b>, List: <b>L1</b>, and press <b>ENTER</b>.",f"Read the sample mean {_g('x&#772; = '+mean)} and the sample standard deviation {_g('Sx = '+sd)}."]),
     "xl":_card("#217346","Excel &middot; AVERAGE / STDEV.S",[f"Enter {d} in a column, say <b>A1:A{n}</b>.",f"Type {_co('=AVERAGE(A1:A'+str(n)+')')} &rarr; {_g(mean)}.",f"Type {_co('=STDEV.S(A1:A'+str(n)+')')} &rarr; {_g(sd)}."]),
     "ds":_card("#2f9e44","Desmos &middot; mean / stdev",[f"Enter {d} as a list, {_co('L_1=[...]')}.",f"Type {_co('mean(L_1)')} &rarr; {_g(mean)}.",f"Type {_co('stdev(L_1)')} &rarr; {_g(sd)}."]),
     "r":_card("#2066b0","R &middot; mean / sd",[f"Store {d}: {_co('x <- c(...)')}.",f"{_co('mean(x)')} &rarr; {_g(mean)}.",f"{_co('sd(x)')} &rarr; {_g(sd)}."]),
     "mt":_card("#6aa84f","Minitab &middot; Descriptive Statistics",[f"Enter {d} in column <b>C1</b>.","Choose <b>Stat &rarr; Basic Statistics &rarr; Display Descriptive Statistics</b>; select <b>C1</b>.",f"Read {_g('Mean = '+mean)} and {_g('StDev = '+sd)}."]),
     "rg":_card("#7b4fa3","Rguroo &middot; Numerical Summaries",[f"Load {d} as a variable.","Choose <b>Statistics &rarr; Numerical Summaries</b> and select the variable.",f"Read {_g('Mean = '+mean)} and {_g('Std. Dev. = '+sd)}."]),
     "sp":_card("#cc3333","SPSS &middot; Descriptives",[f"Enter {d} in one variable column.","Choose <b>Analyze &rarr; Descriptive Statistics &rarr; Descriptives</b> and move the variable over.",f"Read {_g('Mean = '+mean)} and {_g('Std. Deviation = '+sd)}."]),
     "jmp":_card("#d17a00","JMP &middot; Distribution",[f"Enter {d} in a column.","Choose <b>Analyze &rarr; Distribution</b> and select the column.",f"In the Summary Statistics read {_g('Mean = '+mean)} and {_g('Std Dev = '+sd)}."]),
     "hk":_card("#1f4e78","Hawkes &middot; One-Variable Statistics",[f"Open the <b>One-Variable Statistics</b> tool and enter {d}.",f"Read the sample mean {_g(mean)} and the sample standard deviation {_g(sd)}."]),
    }
def desc_widget(suf,mean,sd,n,dataword):
    return mp_widget(suf,"Find the Mean and Standard Deviation",desc_cards(mean,sd,n,dataword))

# ---- one-sample t-interval (works from the DATA; does not restate Part (a) x-bar/s) ----
def tint_cards(n,df,tstar,lo,hi,conf,alpha):
    ci=f"({lo}, {hi})"; a=str(1-float(alpha)/2)
    return {
     "ti":_card("#3a3a3c","TI-84 Plus &middot; TInterval",[f"Enter the {n} values in list <b>L1</b>.",f"Press <b>STAT</b> &rarr; <b>TESTS</b> &rarr; <b>TInterval</b>; choose <b>Data</b>, List <b>L1</b>, C-Level <b>{conf}</b>; <b>Calculate</b>.",f"Read the interval {_g(ci)}."]),
     "xl":_card("#217346","Excel &middot; CONFIDENCE.T",[f"Enter the {n} values in <b>A1:A{n}</b>.",f"{_co('=CONFIDENCE.T('+alpha+', STDEV.S(A1:A'+n+'), '+n+')')} gives the margin of error <b>E</b>.",f"The interval is {_co('=AVERAGE(A1:A'+n+')')} &plusmn; E &rarr; {_g(ci)}."]),
     "ds":_card("#2f9e44","Desmos &middot; t-Interval from a list",[f"Enter the values as {_co('L_1')}.",f"{_co('mean(L_1) - tdist('+df+').inversecdf('+a+') * stdev(L_1)/sqrt('+n+')')} and the same with {_co('+')} &rarr; {_g(ci)}."]),
     "r":_card("#2066b0","R &middot; t.test",[f"With the {n} values in <b>x</b>: {_co('t.test(x, conf.level='+conf.replace('%','')+'/100)$conf.int')}.",f"Returns {_g(ci)}."]),
     "mt":_card("#6aa84f","Minitab &middot; 1-Sample t",[f"Enter the {n} values in column <b>C1</b>.","Choose <b>Stat &rarr; Basic Statistics &rarr; 1-Sample t</b>; select <b>C1</b>; Options: <b>"+conf+"</b> confidence.",f"Read the CI {_g(ci)}."]),
     "rg":_card("#7b4fa3","Rguroo &middot; One-Sample t-Interval",[f"Load the {n} values as a variable.","Choose <b>Statistics &rarr; Confidence Interval &rarr; One Sample t</b>; level <b>"+conf+"</b>.",f"Read {_g(ci)}."]),
     "sp":_card("#cc3333","SPSS &middot; One-Sample T Test",[f"Enter the {n} values in one column.","Choose <b>Analyze &rarr; Compare Means &rarr; One-Sample T Test</b>; set <b>"+conf+"</b> confidence in Options.",f"The confidence interval of the mean gives {_g(ci)}."]),
     "jmp":_card("#d17a00","JMP &middot; Distribution",[f"Enter the {n} values in a column.","Choose <b>Analyze &rarr; Distribution</b>; set the Confidence Interval to <b>"+conf+"</b>.",f"Read the lower and upper limits {_g(ci)}."]),
     "hk":_card("#1f4e78","Hawkes &middot; t-Interval",[f"Open the <b>t-Interval (mean, &sigma; unknown)</b> tool; enter the {n} values, level <b>{conf}</b>.",f"Read {_g(ci)}."]),
    }
def tint_widget(suf,n,df,tstar,lo,hi,conf,alpha,table_html):
    return mp_widget(suf,"Construct the Confidence Interval",tint_cards(n,df,tstar,lo,hi,conf,alpha),table_html)

# ---- paired t-interval on the differences (works from the two data columns) ----
def pairci_cards(n,df,tstar,lo,hi,conf,alpha):
    ci=f"({lo}, {hi})"; a=str(1-float(alpha)/2)
    return {
     "ti":_card("#3a3a3c","TI-84 Plus &middot; TInterval (differences)",["Store the 1990s values in <b>L1</b> and the 2010s values in <b>L2</b>; let <b>L3 = L2 &minus; L1</b>.",f"Press <b>STAT</b> &rarr; <b>TESTS</b> &rarr; <b>TInterval</b>; choose <b>Data</b>, List <b>L3</b>, C-Level <b>{conf}</b>.",f"Read {_g(ci)}."]),
     "xl":_card("#217346","Excel &middot; CONFIDENCE.T (differences)",["Compute each difference (2010s &minus; 1990s) in a column, say <b>D1:D"+n+"</b>.",f"{_co('=CONFIDENCE.T('+alpha+', STDEV.S(D1:D'+n+'), '+n+')')} gives the margin of error <b>E</b>.",f"The interval is {_co('=AVERAGE(D1:D'+n+')')} &plusmn; E &rarr; {_g(ci)}."]),
     "ds":_card("#2f9e44","Desmos &middot; t-Interval from the differences",[f"Enter the differences as {_co('L_1')}.",f"{_co('mean(L_1) - tdist('+df+').inversecdf('+a+') * stdev(L_1)/sqrt('+n+')')} and the same with {_co('+')} &rarr; {_g(ci)}."]),
     "r":_card("#2066b0","R &middot; t.test (paired)",[f"With <b>x</b> = 2010s and <b>y</b> = 1990s: {_co('t.test(x, y, paired=TRUE, conf.level='+conf.replace('%','')+'/100)$conf.int')}.",f"Returns {_g(ci)}."]),
     "mt":_card("#6aa84f","Minitab &middot; Paired t",["Enter the 2010s and 1990s values in two columns.","Choose <b>Stat &rarr; Basic Statistics &rarr; Paired t</b>; Options: <b>"+conf+"</b> confidence.",f"Read the CI for the mean difference {_g(ci)}."]),
     "rg":_card("#7b4fa3","Rguroo &middot; Paired t-Interval",["Load the two matched columns.","Choose <b>Statistics &rarr; Confidence Interval &rarr; Two Sample t (Dependent)</b>; level <b>"+conf+"</b>.",f"Read {_g(ci)}."]),
     "sp":_card("#cc3333","SPSS &middot; Paired-Samples T Test",["Enter the two matched columns.","Choose <b>Analyze &rarr; Compare Means &rarr; Paired-Samples T Test</b>; set <b>"+conf+"</b> confidence.",f"The confidence interval of the difference gives {_g(ci)}."]),
     "jmp":_card("#d17a00","JMP &middot; Matched Pairs",["Enter the two matched columns.","Choose <b>Analyze &rarr; Specialized Modeling &rarr; Matched Pairs</b>.",f"Read the <b>{conf}</b> confidence interval for the mean difference {_g(ci)}."]),
     "hk":_card("#1f4e78","Hawkes &middot; Two-Sample t-Interval (paired)",[f"Open the <b>Two-Sample t-Interval (paired)</b> tool; enter the two matched columns, level <b>{conf}</b>.",f"Read {_g(ci)}."]),
    }
def pairci_widget(suf,n,df,tstar,lo,hi,conf,alpha,table_html):
    return mp_widget(suf,"Construct the Confidence Interval",pairci_cards(n,df,tstar,lo,hi,conf,alpha),table_html)

# ---- paired t-test statistic + p-value (works from the two data columns) ----
def pairtest_cards(n,df,t,p):
    return {
     "ti":_card("#3a3a3c","TI-84 Plus &middot; T-Test (differences)",["Store the 1990s in <b>L1</b>, the 2010s in <b>L2</b>; let <b>L3 = L2 &minus; L1</b>.","Press <b>STAT</b> &rarr; <b>TESTS</b> &rarr; <b>T-Test</b>; choose <b>Data</b>, &mu;<sub>0</sub>=<b>0</b>, List <b>L3</b>, &mu; &gt; &mu;<sub>0</sub>.",f"Read {_g('t = '+t)} and {_g('p = '+p)}."]),
     "xl":_card("#217346","Excel &middot; Paired t-Test",["Enter the 2010s and 1990s values in two columns.","Choose <b>Data &rarr; Data Analysis &rarr; t-Test: Paired Two Sample for Means</b> (Hypothesized Mean Difference <b>0</b>).",f"Read {_g('t Stat = '+t)} and {_g('P(T&lt;=t) one-tail = '+p)}."]),
     "ds":_card("#2f9e44","Desmos &middot; test statistic and p-value from the differences",["Enter the differences as "+_co('L_1')+".",f"{_co('mean(L_1)/(stdev(L_1)/sqrt('+n+'))')} &rarr; {_g('t = '+t)}.",f"{_co('1 - tdist('+df+').cdf('+t+')')} &rarr; {_g('p = '+p)}."]),
     "r":_card("#2066b0","R &middot; t.test (paired)",[f"With <b>x</b> = 2010s and <b>y</b> = 1990s: {_co('t.test(x, y, paired=TRUE, alternative=&quot;greater&quot;)')}.",f"Read {_g('t = '+t)} and {_g('p-value = '+p)} in the output."]),
     "mt":_card("#6aa84f","Minitab &middot; Paired t",["Enter the two columns.","Choose <b>Stat &rarr; Basic Statistics &rarr; Paired t</b>; alternative <b>greater than</b>, difference <b>0</b>.",f"Read {_g('T-Value = '+t)} and {_g('P-Value = '+p)}."]),
     "rg":_card("#7b4fa3","Rguroo &middot; Paired t-Test",["Load the two matched columns.","Choose <b>Statistics &rarr; Hypothesis Test &rarr; Two Sample t (Dependent)</b>; alternative <b>greater than</b>.",f"Read {_g('t = '+t)} and {_g('p-value = '+p)}."]),
     "sp":_card("#cc3333","SPSS &middot; Paired-Samples T Test",["Enter the two matched columns.","Choose <b>Analyze &rarr; Compare Means &rarr; Paired-Samples T Test</b>; pair the variables.",f"Read {_g('t = '+t)}; halve the two-tailed <b>Sig.</b> for the one-tailed {_g('p = '+p)}."]),
     "jmp":_card("#d17a00","JMP &middot; Matched Pairs",["Enter the two matched columns.","Choose <b>Analyze &rarr; Specialized Modeling &rarr; Matched Pairs</b>.",f"Read the {_g('t-Ratio = '+t)} and the upper one-tailed {_g('Prob &gt; t = '+p)}."]),
     "hk":_card("#1f4e78","Hawkes &middot; Two-Sample t-Test (paired)",[f"Open the <b>Two-Sample t-Test (paired)</b> tool; enter the two matched columns, &mu;<sub>0</sub>=0, alternative &gt;.",f"Read {_g('t = '+t)} and {_g('p = '+p)}."]),
    }
def pairtest_widget(suf,n,df,t,p,table_html):
    return mp_widget(suf,"Compute the Test Statistic and p-value",pairtest_cards(n,df,t,p),table_html)

# ---- two-sample (independent, pooled) descriptive: mean & SD for each decade ----
def twodesc_cards(m1,s1,m2,s2,n):
    def two(a,b): return f"1990s &rarr; {_g(a)}, &nbsp;2010s &rarr; {_g(b)}"
    return {
     "ti":_card("#3a3a3c","TI-84 Plus &middot; 1-Var Stats",["Enter the 1990s values in <b>L1</b> and the 2010s values in <b>L2</b>.","Run <b>STAT &rarr; CALC &rarr; 1-Var Stats</b> on each list.",f"Means: {two('x&#772;='+m1,'x&#772;='+m2)}.<br>SDs: {two('Sx='+s1,'Sx='+s2)}."]),
     "xl":_card("#217346","Excel &middot; AVERAGE / STDEV.S",["Put the 1990s values in <b>A1:A"+n+"</b> and the 2010s in <b>B1:B"+n+"</b>.",f"{_co('=AVERAGE(A1:A'+n+')')}, {_co('=AVERAGE(B1:B'+n+')')} &rarr; {two(m1,m2)}.",f"{_co('=STDEV.S(A1:A'+n+')')}, {_co('=STDEV.S(B1:B'+n+')')} &rarr; SDs {two(s1,s2)}."]),
     "ds":_card("#2f9e44","Desmos &middot; mean / stdev",["Enter the decades as lists "+_co('L_1')+" and "+_co('L_2')+".",f"{_co('mean(L_1)')}, {_co('mean(L_2)')} &rarr; {two(m1,m2)}.",f"{_co('stdev(L_1)')}, {_co('stdev(L_2)')} &rarr; {two(s1,s2)}."]),
     "r":_card("#2066b0","R &middot; mean / sd",["Store the decades: "+_co('x1 <- c(...); x2 <- c(...)')+".",f"{_co('mean(x1)')}, {_co('mean(x2)')} &rarr; {two(m1,m2)}.",f"{_co('sd(x1)')}, {_co('sd(x2)')} &rarr; {two(s1,s2)}."]),
     "mt":_card("#6aa84f","Minitab &middot; Descriptive Statistics",["Enter the decades in columns <b>C1</b> and <b>C2</b>.","<b>Stat &rarr; Basic Statistics &rarr; Display Descriptive Statistics</b>; select both.",f"Read Means {two(m1,m2)} and StDevs {two(s1,s2)}."]),
     "rg":_card("#7b4fa3","Rguroo &middot; Numerical Summaries",["Load the two decades as variables.","<b>Statistics &rarr; Numerical Summaries</b>; select both.",f"Read Means {two(m1,m2)} and Std. Devs {two(s1,s2)}."]),
     "sp":_card("#cc3333","SPSS &middot; Descriptives",["Enter each decade in its own variable column.","<b>Analyze &rarr; Descriptive Statistics &rarr; Descriptives</b>; move both over.",f"Read Means {two(m1,m2)} and Std. Deviations {two(s1,s2)}."]),
     "jmp":_card("#d17a00","JMP &middot; Distribution",["Enter each decade in a column.","<b>Analyze &rarr; Distribution</b>; select both columns.",f"In Summary Statistics read Means {two(m1,m2)} and Std Devs {two(s1,s2)}."]),
     "hk":_card("#1f4e78","Hawkes &middot; One-Variable Statistics",["Open <b>One-Variable Statistics</b>; enter each decade&apos;s values.",f"Read the means {two(m1,m2)} and standard deviations {two(s1,s2)}."]),
    }
def twodesc_widget(suf,m1,s1,m2,s2,n,table_html=None):
    # Descriptive step: the mean/SD are what the student computes, so there is no
    # summary/stat table to show. Omit the Table tab (do NOT re-show the raw data).
    return mp_widget(suf,"Find the Mean and Standard Deviation for Each Decade",twodesc_cards(m1,s1,m2,s2,n))

# ---- two-sample (independent) t-interval, equal variances assumed (pooled) ----
def twosampci_cards(n1,n2,conf,alpha,lo,hi):
    ci=f"({lo}, {hi})"; cl=conf.replace('%','')
    return {
     "ti":_card("#3a3a3c","TI-84 Plus &middot; 2-SampTInt",["Enter the 1990s values in <b>L1</b> and the 2010s values in <b>L2</b>.",f"<b>STAT &rarr; TESTS &rarr; 2-SampTInt</b>; <b>Data</b>, List1 <b>L2</b>, List2 <b>L1</b>, C-Level <b>{conf}</b>, <b>Pooled: Yes</b>.",f"Read the interval for the difference {_g(ci)}."]),
     "xl":_card("#217346","Excel &middot; pooled t-interval",[f"With the 1990s in <b>A1:A{n1}</b> and 2010s in <b>B1:B{n2}</b>, the point estimate is {_co('=AVERAGE(B1:B'+n2+')-AVERAGE(A1:A'+n1+')')}.",f"Compute the pooled SE, then the margin of error {_co('=T.INV.2T('+alpha+','+str(int(n1)+int(n2)-2)+')*SE')}.",f"Point estimate &plusmn; margin of error &rarr; {_g(ci)}."]),
     "ds":_card("#2f9e44","Desmos &middot; from the two lists",["Enter the decades as "+_co('L_1')+" (1990s) and "+_co('L_2')+" (2010s).","Build the pooled SE and use "+_co('tdist('+str(int(n1)+int(n2)-2)+').inversecdf('+str(1-float(alpha)/2)+')')+" for the critical value.",f"mean(L_2)&minus;mean(L_1) &plusmn; margin of error &rarr; {_g(ci)}."]),
     "r":_card("#2066b0","R &middot; t.test (var.equal=TRUE)",[f"With <b>x2</b> = 2010s and <b>x1</b> = 1990s: {_co('t.test(x2, x1, var.equal=TRUE, conf.level='+cl+'/100)$conf.int')}.",f"Returns {_g(ci)} for the difference (2010s &minus; 1990s)."]),
     "mt":_card("#6aa84f","Minitab &middot; 2-Sample t",["Enter the two decades in columns <b>C1</b> (1990s) and <b>C2</b> (2010s).","<b>Stat &rarr; Basic Statistics &rarr; 2-Sample t</b>; check <b>Assume equal variances</b>; Options <b>"+conf+"</b>.",f"Read the CI for the difference {_g(ci)}."]),
     "rg":_card("#7b4fa3","Rguroo &middot; Two Sample t (Independent)",["Load the two decade columns.","<b>Statistics &rarr; Confidence Interval &rarr; Two Sample t (Independent)</b>; <b>equal variances</b>; level <b>"+conf+"</b>.",f"Read {_g(ci)}."]),
     "sp":_card("#cc3333","SPSS &middot; Independent-Samples T Test",["Enter the temperatures in one column and a decade group code in another.","<b>Analyze &rarr; Compare Means &rarr; Independent-Samples T Test</b>; set <b>"+conf+"</b> confidence.",f"Use the <b>Equal variances assumed</b> row: the CI of the difference is {_g(ci)}."]),
     "jmp":_card("#d17a00","JMP &middot; Fit Y by X",["Put temperature in <b>Y</b> and decade in <b>X</b>.","<b>Analyze &rarr; Fit Y by X</b>; from the red triangle choose <b>t Test</b> (pooled).",f"Read the <b>"+conf+"</b> confidence interval for the difference {_g(ci)}."]),
     "hk":_card("#1f4e78","Hawkes &middot; Two-Sample t-Interval (independent)",[f"Open <b>Two-Sample t-Interval (independent)</b>; enter the two decade samples, assume equal variances, level <b>{conf}</b>.",f"Read {_g(ci)}."]),
    }
def twosampci_widget(suf,n1,n2,conf,alpha,lo,hi,table_html):
    return mp_widget(suf,"Construct the Confidence Interval",twosampci_cards(n1,n2,conf,alpha,lo,hi),table_html)
