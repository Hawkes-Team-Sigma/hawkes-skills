"""dp_skips.py MODULE EXE...: count parts with no calculator, by case and question wording."""
import importlib, re, sys
from collections import Counter
import dp_core
mod = importlib.import_module(sys.argv[1])
c = Counter(); ex = {}
for rec in dp_core.load(set(sys.argv[2:])):
    for s in rec['seeds']:
        s['_exe'] = rec['exe']
        for i, p in enumerate(s['parts']):
            try:
                r = mod.handle(rec['exe'], s, p, i)
            except Exception as e:
                r = 'ERR'
            if r is None:
                ask = (p['qd'] + ' ' + p['desc']).strip() or p['q']
                k = (rec['book'], rec['exe'], rec['pcn'], re.sub(r'[\d.]+', '#', ask)[:90])
                c[k] += 1; ex.setdefault(k, p['key'][:50])
for k, v in c.most_common(40):
    print(v, k, '=>', ex[k])
