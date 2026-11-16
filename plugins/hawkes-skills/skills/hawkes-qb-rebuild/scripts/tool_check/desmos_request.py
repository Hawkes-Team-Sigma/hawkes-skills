"""Desmos step 2 of 3: from desmos_jobs.json (make_desmos_jobs.py), write the unique calculations and the
JavaScript to run on https://www.desmos.com/calculator in the browser pane (the pane must be VISIBLE: a hidden
pane does not evaluate). The page's Calc object is the real Desmos engine; a local page with the public API
key could not evaluate chisqdist (API v1.10), and desmos.com blocks fetches to localhost, so the values come
back as the script's return value: save that string to desmos_all.txt and run desmos_compare.py.

    python desmos_request.py            -> desmos_req.json, desmos_run.js
"""
import json

jobs = json.load(open('desmos_jobs.json'))
Q, ST, M = set(), set(), set()
for x in jobs:
    if x['kind'] == 'int':
        c = float(x['c'])
        Q.add((x['df'], repr(round((1 - c) / 2, 10))))
        Q.add((x['df'], repr(round((1 + c) / 2, 10))))
    elif x['kind'] == 'cv':
        a = float(x['area'])
        Q.add((x['df'], repr(round(1 - a, 10))))
        Q.add((x['df'], repr(a)))
    elif x['kind'] == 'stat':
        ST.add((x['fn'], x['data']))
    else:
        M.add(x['L'])
req = dict(q=sorted(Q), st=sorted(ST), m=sorted(M))
json.dump(req, open('desmos_req.json', 'w'))

q = ';'.join(a + ',' + b for a, b in req['q'])
st = '|'.join(('S' if f == 'stdev' else 'V') + d.replace(' ', '') for f, d in req['st'])
m = '|'.join(x[2:].replace('n[1-chisqdist(n-1).cdf((n-1)(1+', '').replace(')<=(1-', ';').replace(')/2]', '')
             for x in req['m'])
js = r'''// run in the browser pane on https://www.desmos.com/calculator (pane visible); returns one comma list
const Q="%s", M="%s", ST="%s";
Calc.setBlank();
const ex=[];
if (Q) Q.split(';').forEach((s,i)=>{const [df,p]=s.split(','); ex.push({id:'q'+i, latex:'q_{'+i+'}=\\operatorname{quantile}(\\operatorname{chisqdist}('+df+'),'+p+')'});});
ex.push({id:'nn', latex:'n=\\left[2...5000\\right]'});
if (M) M.split('|').forEach((s,i)=>{const [a,c]=s.split(';'); const d=a.split(')')[0]; const sq=a.includes('^2'); ex.push({id:'m'+i, latex:'m_{'+i+'}=\\min\\left(n\\left[1-\\operatorname{chisqdist}(n-1).\\operatorname{cdf}\\left((n-1)(1+'+d+')'+(sq?'^{2}':'')+'\\right)\\le\\frac{1-'+c+'}{2}\\right]\\right)'});});
if (ST) ST.split('|').forEach((s,i)=>ex.push({id:'s'+i, latex:'s_{'+i+'}=\\operatorname{'+(s[0]==='S'?'stdev':'var')+'}\\left(\\left['+s.slice(1)+'\\right]\\right)'}));
Calc.setExpressions(ex);
const names=(Q?Q.split(';').map((_,i)=>'q_{'+i+'}'):[]).concat(M?M.split('|').map((_,i)=>'m_{'+i+'}'):[]).concat(ST?ST.split('|').map((_,i)=>'s_{'+i+'}'):[]);
const hs=names.map(n=>Calc.HelperExpression({latex:n}));
for (let t=0;t<60;t++){ await new Promise(r=>setTimeout(r,500)); if (hs.every(h=>typeof h.numericValue==='number')) break; }
hs.map(h=>h.numericValue.toPrecision(17)).join(',')
''' % (q, m, st)
open('desmos_run.js', 'w').write(js)
print(len(req['q']), 'quantiles,', len(req['m']), 'minimum sample sizes,', len(req['st']), 'statistics -> desmos_run.js')
print('Order of the returned list: quantiles, then minimum sample sizes, then statistics.')
