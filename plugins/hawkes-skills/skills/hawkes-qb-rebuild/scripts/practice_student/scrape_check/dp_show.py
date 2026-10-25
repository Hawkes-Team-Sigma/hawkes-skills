"""dp_show.py EXE PCN [BOOK] [nseeds]: print the full text of a case."""
import json, sys
exe, pcn = sys.argv[1], sys.argv[2]
book = sys.argv[3] if len(sys.argv) > 3 else None
ns = int(sys.argv[4]) if len(sys.argv) > 4 else 1
from harness import SCRAPES
for line in open(SCRAPES, encoding='utf-8'):
    r = json.loads(line)
    if r['exe'] == exe and str(r['pcn']) == pcn and (book is None or r['book'] == book):
        for s in r['seeds'][:ns]:
            print('=====', r['book'], exe, pcn, 'seed', s['seed'])
            for i, p in enumerate(s['parts']):
                if i == 0 or p['q'] != s['parts'][0]['q']:
                    print('Q:', repr(p['q'])); print('QD:', repr(p['qd']))
                print(f'  [{i+1}] D:', repr(p['desc'])); print('      K:', repr(p['key']))
        break
