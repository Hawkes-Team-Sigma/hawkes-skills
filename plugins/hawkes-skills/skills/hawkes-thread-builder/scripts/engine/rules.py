import re
# Shared finalize() enforcing thread-wide solution/GEE conventions.
SEP="<br />\n<br />\n"; P="<br /><br />"

def _steps(q):
    return q.get("steps") or ([q] if q.get("answers") else [])

_MB='<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline">'
def _mathify_str(s):
    """Rule 7: convert leftover inline math entities (&radic;n, &sigma;) to expression-builder MathML."""
    if "&radic;" in s:
        def _sq(m):
            g=m.group(1)
            inner=f'<mn>{g}</mn>' if g.isdigit() else f'<mi>{g}</mi>'
            return f'{_MB}<msqrt><mrow>{inner}</mrow></msqrt></math>'
        s=re.sub(r'&radic;\s*([A-Za-z0-9]+)', _sq, s)
    if "&sigma;" in s:
        s=s.replace("&sigma;", f'{_MB}<mrow><mi>&#x03C3;</mi></mrow></math>')
    # QB strict rule: no spaces around em dashes
    s=re.sub(r'\s*&mdash;\s*', '&mdash;', s)
    s=re.sub(r'\s*—\s*', '—', s)
    # Multi-step questions use "step 1/2/3…", not "Part (a)/(b)/(c)"
    for pat,rep in (("Part (a)","step 1"),("Part (b)","step 2"),("Part (c)","step 3"),("Part (d)","step 4")):
        s=s.replace(pat,rep)
    return s
def mathify_all(o):
    if isinstance(o,dict): return {k:mathify_all(v) for k,v in o.items()}
    if isinstance(o,list): return [mathify_all(v) for v in o]
    if isinstance(o,str): return _mathify_str(o)
    return o

def listify_mistakes(gee):
    """Turn a crowded 'Common mistakes: a; b; c.' run-on into a clean <ul> list."""
    key="Common mistakes:"
    i=gee.find(key)
    if i==-1 or "<ul>" in gee: return gee
    before=re.sub(r'(<br\s*/>\s*)+$','',gee[:i].rstrip()).rstrip()
    after=gee[i+len(key):]
    m=re.search(r'<br\s*/>\s*<br\s*/>\s*You may want', after)
    if m:
        listpart=after[:m.start()]; tail=after[m.start():]
    else:
        listpart=after; tail=""
    listpart=listpart.strip()
    listpart=re.sub(r'\.\s*$','',listpart)
    # protect HTML entities (&minus; &ndash; &#8722; …) so their ';' isn't a split point
    ents=[]
    def _prot(m): ents.append(m.group(0)); return f"\x00E{len(ents)-1}\x00"
    protected=re.sub(r'&(?:#\d+|[a-zA-Z]+);', _prot, listpart)
    items=[re.sub(r'^(or|and)\s+','',x.strip()) for x in re.split(r';\s*',protected) if x.strip()]
    items=[re.sub(r'\x00E(\d+)\x00', lambda m: ents[int(m.group(1))], it) for it in items]
    lst="<ul>"+"".join(f"<li>{it}</li>" for it in items)+"</ul>"
    tail=re.sub(r'^<br\s*/>\s*<br\s*/>\s*','',tail)
    out=before+P+"Common mistakes:"+lst
    if tail: out+=P+tail
    return out

def finalize(q):
    for st in _steps(q):
        ans=st.get("answers",[]); at=st.get("answerType")
        # ---- Rule 1: solution ends with "Therefore, the correct answer is ..." ----
        sol=st.get("solution","")
        if at=="multipleChoice":
            corr=[a["text"] for a in ans if a.get("isCorrect")]
            if len(corr)==1:
                tail=f'Therefore, the correct answer is: &ldquo;{corr[0]}&rdquo;.'
            else:
                tail='Therefore, the correct answers are: '+", ".join(f'&ldquo;{c}&rdquo;' for c in corr[:-1])+f' and &ldquo;{corr[-1]}&rdquo;.'
        else:  # freeResponse
            parts=[((a.get("prefix","").strip()+" ") if a.get("prefix","").strip() else "")+str(a.get("value","")) for a in ans]
            if len(parts)==1:
                tail='Therefore, the correct answer is '+parts[0]+'.'
            else:
                tail='Therefore, the correct answer is:<ul>'+"".join(f'<li>{p}</li>' for p in parts)+'</ul>'
        if sol and "Therefore, the correct answer" not in sol:
            # Place the tail right after the worked solution, BEFORE any
            # "You can also use technology/construct…" alternative-method block,
            # so it never dangles below the technology tool box.
            cut=-1
            for lead in ("You can also use technology","You can also construct"):
                k=sol.find(lead)
                if k!=-1:
                    cut=k if cut==-1 else min(cut,k)
            if cut!=-1:
                head=sol[:cut].rstrip()
                # strip a trailing <br /><br /> that separated prose from the tech block
                head=re.sub(r'(<br\s*/>\s*)+$','',head).rstrip()
                st["solution"]=head+P+tail+P+sol[cut:]
            else:
                st["solution"]=sol+P+tail
        # ---- Rule 2: MC general Explain Error is just the generic sentence ----
        if at=="multipleChoice":
            gee=st.get("explainError","")
            if SEP in gee:
                st["explainError"]=gee.split(SEP,1)[0]+SEP+"The answer you submitted is incorrect."
        else:
            # ---- Rule 3: FR general Explain Error lists the common misconceptions ----
            st["explainError"]=listify_mistakes(st.get("explainError",""))
    return mathify_all(q)
