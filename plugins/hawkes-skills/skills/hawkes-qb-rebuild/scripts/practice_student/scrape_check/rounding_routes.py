import json,sys,re
sys.path.insert(0,'.')
from collections import Counter, defaultdict
import harness, importlib
mod=importlib.import_module(sys.argv[1]); exes=set(sys.argv[2:]) or set(mod.EXES)
by=defaultdict(Counter); tot=Counter()
for rec in harness.load(exes):
    for s in rec['seeds']:
        s['_exe']=rec['exe']
        try: g=mod.grade_seed(rec,s)
        except Exception as e: continue
        for st,n in g:
            lab=re.sub(r"\(.*?\)","",n.split(":")[0]) if n else ""
            tot[(rec['exe'],lab if st!='match' else '', st)]+=0
            if st=='table-only':
                m=re.search(r'is the (.*?) value',n); by[(rec['book'],rec['exe'],rec['pcn'])][lab+' <- '+(m.group(1) if m else '?')]+=1
            if st in ('off-by-one','live-rounding','mismatch'):
                print(st,rec['book'],rec['exe'],rec['pcn'],s['seed'],n[:150])
agg=Counter()
for k,c in by.items():
    for r,v in c.items(): agg[(k[1],r)]+=v
for k,v in sorted(agg.items()): print(v,k)
