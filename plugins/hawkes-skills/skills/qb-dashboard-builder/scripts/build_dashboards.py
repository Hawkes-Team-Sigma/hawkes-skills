#!/usr/bin/env python3
"""Build two showcase HTML dashboards from a question-bank JSON (auto-detect schema)."""
import json,re,os,sys,argparse,datetime,collections

def L(s): return (s or "").lower() if isinstance(s,str) else ""
def first(d,*keys,default=None):
    for k in keys:
        if isinstance(d,dict) and k in d and d[k] not in (None,""): return d[k]
    return default

# ---------- text-mode classifiers ----------
CAT={"mean":[r"\bmean\b(?!\s+squ)",r"\baverage\b"],"median":[r"\bmedian\b"],"mode":[r"\bmode\b"],
"sd":[r"\bvarianc",r"standard deviation",r"\bdeviation"],"pos":[r"percentile",r"quartile",r"\biqr\b",r"z-?score"],
"emp":[r"empirical rule",r"chebyshev"],"freq":[r"\bfrequency\b",r"class width",r"midpoint"],
"prob":[r"\bprobability\b",r"binomial",r"poisson",r"expected value",r"combination",r"permutation",r"how many ways"],
"ci":[r"confidence interval",r"margin of error"],"ts":[r"test statistic",r"p-?value",r"\bz-?test",r"\bt-?test",r"chi-?square"],
"reg":[r"regression",r"correlation",r"least[- ]squares",r"\bslope\b"],"prop":[r"percent",r"proportion"]}
def has(p,t): return any(re.search(x,t) for x in p)
def cats(t): return {c for c,p in CAT.items() if has(p,t)}
REASON=[r"\bcompare\b",r"\bevaluate\b",r"\bjustify\b",r"which (is|was|brand|sample|graph|best)",r"explain why",r"conclude",r"interpret",r"determine which"]
KW=[r"reject the null",r"fail to reject",r"sufficient evidence",r"\bconclude\b",r"interpret the confidence",r"in context",r"good fit"]
COMPUTE=[r"\bcalculate\b",r"\bcompute\b",r"\bconstruct a (confidence|frequency|histogram)",r"how many",r"what is the (probability|mean|value)"]
MAJ=[("Finance",[r"\bstock\b",r"invest",r"\bbank\b",r"savings",r"portfolio",r"dividend",r"\bbond\b"]),
("Medicine / Pre-Med",[r"\bdrug\b",r"placebo",r"clinical trial",r"medication",r"\bdiagnos"]),
("Nursing / Allied Health",[r"\bpatient",r"\bnurse",r"hospital",r"glucose",r"blood pressure"]),
("Public Health",[r"\bdisease",r"\bvaccine",r"\bsmok",r"obesity",r"\bdiabet",r"\bvitamin\b"]),
("Biology",[r"\bplant",r"\bspecies",r"\bgene\b",r"\bcorn\b",r"\banimal",r"newborn bab"]),
("Engineering",[r"\bmachine",r"\bbolt\b",r"manufactur",r"\bengineer",r"caliper",r"\bdefect"]),
("Computer Science",[r"\bcomputer\b",r"software",r"\balgorithm",r"\bnetwork\b",r"\blaptop"]),
("Political Science",[r"\belection",r"\bvote",r"senator",r"\bpoll\b",r"political",r"electoral"]),
("Criminal Justice / Criminology",[r"\bcrime",r"robber",r"\bpolice",r"\bprison",r"criminal"]),
("Communications / Journalism",[r"newspaper",r"magazine",r"\bnews\b",r"broadcast",r"circulation",r"television"]),
("Education",[r"\bstudent",r"\bschool",r"\bexam\b",r"\bgpa\b",r"\bteacher",r"univers",r"\bsat\b",r"\bact\b",r"\bcollege",r"\bquiz\b"]),
("Transportation",[r"\bflight",r"\bairline",r"\bairport",r"\baircraft",r"\bpassenger",r"\bcarrier\b",r"\barrival",r"\bdepartur",r"\bon-time\b",r"\bdelay(ed|s)?\b",r"\btrain\b",r"\btransit\b",r"\bcommut",r"\btraffic\b",r"\bvehicle",r"\bdriver\b",r"\bfreight\b",r"\bshipping\b"]),
("Environmental Science",[r"rainfall",r"\bclimate",r"pollut",r"\bweather",r"wind speed",r"temperature"]),
("Agriculture / Food Science",[r"\bcrop",r"\bfarm",r"\bpizza",r"\bcoffee",r"restaurant",r"grocery",r"\bmilk\b",r"\bfood\b"]),
("Psychology",[r"personality",r"\bbehavior",r"anxiety",r"\biq\b",r"psycholog",r"questionnaire"]),
("Sociology",[r"\bsociety",r"\bsocial\b",r"\bcommunity",r"\bhousehold",r"\bpoverty",r"census"]),
("Business / Management",[r"\bcompany",r"\bbusiness",r"\bmanager",r"\bemployee",r"\bsales\b",r"\bcustomer",r"\bproduct\b",r"\bstore\b",r"advertis"])]
def field_text(t):
    best=None;bc=0
    for n,p in MAJ:
        c=sum(1 for x in p if re.search(x,t))
        if c>bc: bc=c;best=n
    return best or "General"

BLOOM={"remember":1,"understand":2,"apply":3,"analyze":4,"evaluate":5,"create":6}
# 2026 GAISE College Report, Recommendation 1: five stages. Audits tagged before 2026-10-21 carry the four 2016 stages; map them
# to the nearest stage ("analyze data" -> Data Analysis; an audit with the new column gives the exact stage).
STAGES=["Understand Research Context","Data Gathering","Data Investigation","Data Analysis","Communicating Results"]
GAISE={**{s.lower():s for s in STAGES},"formulate statistical questions":"Understand Research Context","collect data":"Data Gathering",
       "analyze data":"Data Analysis","interpret results":"Communicating Results"}
def map_qt_know(v):
    v=L(v); return "procedural" if "procedural" in v else ("conceptual" if "conceptual" in v else ("mixed" if "mixed" in v else None))
def map_cog(v):
    v=L(v); return v if v in ("understanding","application","reasoning") else None

def get_text(q):
    parts=[first(q,"question_text","CleanText","ObjectiveName","question_name","name",default="")]
    for s in (q.get("steps") or []):
        if isinstance(s,dict): parts.append(s.get("questionStatement",""))
    its=q.get("iterations")
    if isinstance(its,list):
        for x in its[:3]:
            if isinstance(x,str): parts.append(re.split(r"correct answer",x,flags=re.I)[0])
    return " ".join(str(p) for p in parts if p)

def udl_score(q,text):
    prov=first(q,"UDL Score","udl_score","udl")
    if isinstance(prov,(int,float)): return int(prov)
    t=(text or "").strip()
    if not t: return 0
    n=len(t); words=t.split(); sents=[x for x in re.split(r"[.!?]",t) if x.strip()]
    avg=len(words)/max(1,len(sents)); vis=bool(re.search(r"graph|histogram|\bchart|figure|\bplot\b|\btable\b|\bpie\b|boxplot|stem-and-leaf|dot plot|heat map",t,re.I))
    u=9
    if n>400:u-=1
    if n>900:u-=1
    if avg>24:u-=1
    if vis:u-=1
    if n<220 and not vis and avg<=17:u+=1
    return max(4,min(10,u))

def chap_of(q):
    ch=first(q,"Chapter","chapter")
    if ch is not None:
        m=re.search(r'\d+',str(ch))
        if m: return int(m.group())
    nm=str(first(q,"Lesson Prefix","name","question_name","section",default=""))
    m=re.search(r'(\d+)\.',nm)
    return int(m.group(1)) if m else 0

def steps_of(q):
    mp=first(q,"MaxPart","maxPart","steps_count")
    if isinstance(mp,(int,float)): return int(mp)
    st=q.get("steps")
    if isinstance(st,list) and st: return len(st)
    return 1

def sys_lod(q):
    v=first(q,"LOD","system_lod","lod_system")
    if v in (0,1,2,"0","1","2"): return int(v)
    d=L(first(q,"difficulty",default=""))
    return {"low":0,"medium":1,"high":2}.get(d,None)

def normalize(q,idx):
    text=get_text(q); low=L(text)
    ch=chap_of(q)
    section=str(first(q,"Lesson Prefix","section",default="")) or None
    if not section:
        m=re.search(r'(\d+\.\d+)',str(first(q,"name","question_name",default="")))
        section=m.group(1) if m else f"{ch}.0"
    # cognitive
    cog=map_cog(first(q,"Question type","cognitive_type","Cognitive Type"))
    if not cog:
        if has(KW,low) or has(REASON,low): cog="reasoning"
        elif cats(low) or has(COMPUTE,low): cog="application"
        else: cog="understanding"
    C={"understanding":0,"application":1,"reasoning":2}[cog]
    # question type
    qt=map_qt_know(first(q,"Kowledge Type","Knowledge Type","question_type","Question Type"))
    if not qt:
        comp=bool(cats(low)) or has(COMPUTE,low)
        qt="mixed" if (comp and (has(KW,low) or has(REASON,low))) else ("procedural" if comp else "conceptual")
    # steps -> S*
    steps=steps_of(q); S=0 if steps<=1 else (1 if steps<=3 else 2)
    # M*
    knw=L(first(q,"Kowledge Type","Knowledge Type","question_type",default=qt))
    M=0 if ("conceptual" in knw or qt=="conceptual") else 1
    if M and ch>=8: M=2
    # K
    verb=L(first(q,"FinalVerb","FirstVerb",default="")); g_raw=L(first(q,"GAISE",default=""))
    K=1 if ((("interpret" in g_raw or "communicating" in g_raw) and C==2) or has(KW,low) or any(v in verb for v in["conclude","interpret","evaluate","justify"])) else 0
    base=round(0.25*C+0.30*S+0.20*M+(0.30 if K else 0),2); slod=0 if base<=0.45 else (1 if base<=1.0 else 2)
    # bloom
    bl=first(q,"Bloom's level","bloom","Bloom Level")
    if isinstance(bl,(int,float)) and 1<=bl<=6: bloom=int(bl)
    else: bloom=BLOOM.get(L(bl), {0:2,1:3,2:4}.get(C,3))
    # gaise
    gz=GAISE.get(g_raw)
    if not gz:
        if K: gz="Communicating Results"
        elif cats(low): gz="Data Analysis"
        elif re.search(r"sampl|populat|bias|survey",low) and ch==1: gz="Data Gathering"
        else: gz="Data Analysis"
    # field
    fld=first(q,"Scenario Field","field_major","field")
    fld=str(fld) if fld else field_text(low)
    # objective
    obj=first(q,"ObjectiveName","objective","skill_objective",default="")
    if not obj:
        st0=(q.get("steps") or [{}])[0].get("questionStatement","") if q.get("steps") else first(q,"question_text",default="")
        obj=re.sub(r"\s+"," ",str(st0)).split(".")[0][:90] or "(objective unavailable)"
    qid=str(first(q,"BaseCase","ProblemCaseID","question_name","name",default=f"Item {idx}"))
    return {"question_id":qid,"chapter":("Appendix" if ch==0 else f"Ch {ch}"),"section":section,
      "objective_id":first(q,"ObjectiveID","objective_id",default=""),"skill_objective":obj,
      "main_objective":first(q,"MainObjective",default=""),"sub_objective":first(q,"SubObjective",default=""),
      "cognitive_type":cog,"question_type":qt,"bloom":bloom,"gaise":gz,"field_major":fld,"steps":steps,
      "udl_score":udl_score(q,text),"real_data":(str(first(q,"Real Data","real_data",default="")).strip().lower()=="yes"),"data_source":first(q,"Data Source","data_source",default=""),"struct_lod":slod,"struct_breakdown":{"C":C,"S":S,"M":M,"K":K,"base":base},"system_lod":sys_lod(q)}

# ---------- HTML template ----------
def build_html(qs,product,primary,outpath,generated,nfields,nsec,estimated,has_system):
    title=f"{product} — Question Bank Overview"
    plabel="Structural" if primary=="struct" else "System"
    other="System" if primary=="struct" else "Structural"
    data=json.dumps({"questions":qs,"primary":primary,"product":product},ensure_ascii=False).replace("</","<\\/")
    foot=(f"{product} &middot; {len(qs):,} items across {nsec} sections &middot; {nfields} academic fields &middot; "
          f"aligned to GAISE &amp; Bloom's Taxonomy &middot; {generated}")
    note=("Structural LOD is a transparent, formula-based difficulty rating computed per item from cognitive demand, steps, "
          "computation load, and interpretation." if primary=="struct" else
          "System LOD is the curriculum-sequence (topical) difficulty tag.")
    if estimated: note+=" Some fields were inferred from question text; difficulty is an estimate."
    css=open(os.path.join(os.path.dirname(__file__),"showcase.css")).read()
    js=open(os.path.join(os.path.dirname(__file__),"showcase.js")).read()
    html=("<!DOCTYPE html><html lang=en><head><meta charset=UTF-8>"
      "<meta name=viewport content='width=device-width, initial-scale=1.0'>"
      f"<title>{product} — Question Bank Overview</title>"
      "<link href='https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap' rel=stylesheet>"
      "<script src='https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js'></script>"
      f"<style>{css}</style></head><body>"
      f"<div class=nav><span class=brand>HAWKES <span>LEARNING</span></span><span class=tag>{product}</span></div>"
      f"<div class=hero><h1>{product} — Question Bank Overview</h1>"
      "<p>A standards-aligned, professionally evaluated question bank. Every item is classified by cognitive demand, "
      "question type, Bloom's level, and GAISE component, with a transparent difficulty rating.</p>"
      "<div class=kpis id=kpis></div></div>"
      "<div class=wrap><div class=controls>"
      "<input type=search id=q placeholder='Search objective or topic...'>"
      "<select id=fch><option value=''>All chapters</option></select>"
      "<select id=fsec><option value=''>All sections</option></select>"
      "<select id=ffld><option value=''>All academic fields</option></select>"
      "<select id=fcog><option value=''>All cognitive levels</option><option>understanding</option><option>application</option><option>reasoning</option></select>"
      "<select id=fqt><option value=''>All question types</option><option>conceptual</option><option>procedural</option><option>mixed</option></select>"
      "<select id=fdiff><option value=''>All difficulty</option><option value=0>Easy</option><option value=1>Medium</option><option value=2>Hard</option></select>"
      "<label style='font-size:12px;color:var(--text2);display:flex;align-items:center;gap:5px'><input type=checkbox id=freal> Real data only</label>"
      "</div><div class=vizrow>"
      f"<div class=vizcard><h3>Difficulty ({plabel} LOD)</h3><div class=cwrap><canvas id=diffCanvas></canvas></div></div>"
      "<div class=vizcard><h3>Cognitive Level</h3><div class=cwrap><canvas id=cogCanvas></canvas></div></div>"
      "<div class=vizcard><h3>Question Type</h3><div class=cwrap><canvas id=qtCanvas></canvas></div></div>"
      "<div class=vizcard><h3>Bloom's Level</h3><div class=cwrap><canvas id=bloomCanvas></canvas></div></div>"
      "</div><div id=cards></div>"
      f"<footer>{foot}<br>{note}</footer></div>"
      f"<script>const DATA={data};const OTHER_LABEL='{other}';\n{js}</script></body></html>")
    open(outpath,"w",encoding="utf-8").write(html)
    return outpath

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True);ap.add_argument("--product",required=True);ap.add_argument("--outdir",default=".")
    a=ap.parse_args()
    raw=json.load(open(a.input,encoding="utf-8"))
    if isinstance(raw,dict):
        raw=raw.get("questions") if isinstance(raw.get("questions"),list) else [raw]
    qs=[normalize(q,i) for i,q in enumerate(raw,1) if isinstance(q,dict)]
    # clean item labels per section
    cnt=collections.Counter()
    for q in qs: cnt[q["section"]]+=1; q["display_id"]=f"{q['section']} · Item {cnt[q['section']]}"
    has_system=any(q["system_lod"] is not None for q in qs)
    for q in qs:
        if q["system_lod"] is None: q["system_lod"]=q["struct_lod"]  # fallback
    estimated=not any(("MaxPart" in r or "LOD" in r or "ObjectiveName" in r) for r in raw if isinstance(r,dict))
    nfields=len(set(q["field_major"] for q in qs)); nsec=len(set(q["section"] for q in qs))
    gen=datetime.datetime.now().strftime("%B %Y")
    safe=re.sub(r'[^A-Za-z0-9]+','_',a.product).strip('_')
    json.dump({"meta":{"product":a.product},"questions":qs},open(os.path.join(a.outdir,"evaluations.json"),"w"),ensure_ascii=False)
    f1=build_html(qs,a.product,"struct",os.path.join(a.outdir,f"{safe}_Showcase_Structural.html"),gen,nfields,nsec,estimated,has_system)
    f2=build_html(qs,a.product,"system",os.path.join(a.outdir,f"{safe}_Showcase_System.html"),gen,nfields,nsec,(estimated or not has_system),has_system)
    print("WROTE:",f1);print("WROTE:",f2)
    print(f"questions={len(qs)} system_lod_available={has_system} estimated={estimated}")

if __name__=="__main__": main()
