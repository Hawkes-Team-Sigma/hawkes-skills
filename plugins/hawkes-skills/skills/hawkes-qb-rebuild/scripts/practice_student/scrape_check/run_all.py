"""Run every topic calculator against the scrapes and write RESULTS.md.

Usage (from this folder):
    HAWKES_SCRAPES=/path/to/compact_scrapes.jsonl python3 run_all.py [module ...]

Each module writes report_<module>.json beside it (status counts per problem case and,
under "issues", every version that is live-rounding, off-by-one or mismatch). A run of
every module also rewrites RESULTS.md, one row per module."""
import ast
import os
import subprocess
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))

# module -> how it is run
MODULES = {
    'test_mean1': 'harness', 'test_prop1': 'harness', 'samp': 'harness', 'normal': 'harness',
    'discrete': 'harness', 'test_two_mean': 'harness', 'test_two_prop': 'harness',
    'test_paired': 'harness', 'test_var1': 'harness', 'test_var2': 'harness', 'test_fund': 'harness',
    'crit': 'harness', 'ci_one': 'harness', 'ci_two': 'harness',
    'chisq': 'tabgrade', 'anova': 'tabgrade', 'regress': 'tabgrade',
    'describe': 'self', 'prob': 'self', 'control': 'self',
}
ORDER = ['match', 'table-only', 'live-rounding', 'off-by-one', 'mismatch', 'skip', 'unparsed']


def command(module, how):
    if how == 'harness':
        return [sys.executable, 'harness.py', module]
    if how == 'tabgrade':
        return [sys.executable, 'tabgrade.py', module]
    return [sys.executable, module + '.py']


def total(output):
    for line in reversed(output.splitlines()):
        if line.startswith('TOTAL'):
            return Counter(ast.literal_eval(line[len('TOTAL'):].strip()))
    return None


def main(names):
    rows = []
    for m in names or MODULES:
        p = subprocess.run(command(m, MODULES[m]), cwd=HERE, capture_output=True, text=True)
        t = total(p.stdout)
        print(m, dict(t) if t else 'FAILED\n' + p.stderr[-800:], flush=True)
        rows.append((m, t))
    if names:                                   # a partial run leaves RESULTS.md alone
        return
    keys = ORDER + sorted({k for _, t in rows if t for k in t} - set(ORDER))
    out = ['# Scrape check results', '',
           'Every live version of every numeric topic, graded by the topic calculators.', '',
           '| Module | ' + ' | '.join(keys) + ' |', '|---|' + '---|' * len(keys)]
    for m, t in rows:
        out.append(f'| {m} | ' + ' | '.join(f'{t.get(k, 0):,}' if t else '—' for k in keys) + ' |')
    open(os.path.join(HERE, 'RESULTS.md'), 'w').write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
