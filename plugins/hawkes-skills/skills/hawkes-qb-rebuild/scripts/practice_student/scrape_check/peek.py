"""peek.py MODULE STATUS [EXE] [N]: print versions of a status with their text."""
import sys, json
sys.path.insert(0, '.')
import importlib, harness
T = importlib.import_module(sys.argv[1]); want = sys.argv[2]
exes = [sys.argv[3]] if len(sys.argv) > 3 and sys.argv[3] != '-' else T.EXES
lim = int(sys.argv[4]) if len(sys.argv) > 4 else 12
n = 0
for rec in harness.load(set(exes)):
    res = harness.run_case(rec, T)
    for r in res['results']:
        if r.get('status') == 'unparsed':
            if want == 'unparsed' and n < lim:
                s = [x for x in rec['seeds'] if x['seed'] == r['seed']][0]
                print(rec['book'], rec['exe'], rec['pcn'], r['seed'], '|', harness.src(T, s)[:300].replace('\n', ' / ')); n += 1
            continue
        for k, (st, note) in enumerate(r['parts']):
            if st == want and n < lim:
                s = [x for x in rec['seeds'] if x['seed'] == r['seed']][0]
                p = s['parts'][k]
                print(rec['book'], rec['exe'], rec['pcn'], r['seed'], 'part', k + 1, '|', note[:160])
                print('    ', (p['q'] or '')[:260].replace('\n', ' / '), '| D:', (p['desc'] or '')[:150])
                n += 1
