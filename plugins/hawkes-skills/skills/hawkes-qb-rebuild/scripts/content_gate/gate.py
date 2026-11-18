#!/usr/bin/env python3
"""Content gate: nothing is "fixed" or "ready" until this passes for every question.

Checks EVERY version of EVERY question in a folder of writer (Format B) files:
  1. Practice student with topic calculators (hawkes-qb-rebuild): every correct answer
     recomputed from the version's own data by the book route and each technology route;
     every stored 100% answer must be a legitimate route, every wrong answer a real,
     distinct misconception; multiple-choice keys and distractors judged true/false;
     text, endings and same-work checks.
  2. COVERAGE: every answer screen must have been checked by a calculator. A screen no
     calculator checked is a FAIL, not a pass ("not checked" is never "clean").
  3. The house validator (validate_format_b.py): every ERROR fails the question.
  4. Generic per-version checks that need no calculator: an unfilled @Variable or
     @Expression, two wrong answers with the same value but different feedback, a wrong
     answer equal to a correct one, a free-response step with no 100% answer.
Only findings listed in an exceptions file WITH an approver count as accepted.

The report is tied to the exact files: it stores each file's SHA-256, so editing any
file after the run makes the report stale. Build tools call `gate.py verify <folder>`
and refuse to build when the report is missing, stale or not PASS.

usage:
  gate.py run <writer folder> [--specs DIR] [--exceptions FILE]
      defaults: <folder>/_content_gate/specs/*.json and <folder>/_content_gate/exceptions.json;
      the report goes to <folder>/_content_gate/report.json and report.md
  gate.py verify <writer folder>          exit 0 only for a fresh, all-PASS report
"""
import argparse, glob, hashlib, json, os, re, subprocess, sys, datetime
from decimal import Decimal, ROUND_HALF_UP
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.abspath(os.path.join(HERE, '..', '..', '..'))   # .../skills
PS_DIR = SKILLS + '/hawkes-qb-rebuild/scripts/practice_student'
VALIDATOR = SKILLS + '/hawkes-beg-authoring-rules/scripts/validate_format_b.py'
SUB = '_content_gate'                     # report, specs and exceptions live here, next to the files
REPORT = SUB + '/report.json'
GATE_VERSION = '1.0 (2026-11-17)'
sys.path.insert(0, PS_DIR)


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def load_specs(d):
    specs = {}
    for f in sorted(glob.glob(os.path.join(d, '*.json'))):
        for k, v in json.load(open(f, encoding='utf-8')).items():
            if k in specs and specs[k] != v:
                raise SystemExit('spec for %r is defined twice (%s)' % (k, f))
            specs[k] = v
    return specs


def load_exceptions(path):
    if not path or not os.path.exists(path):
        return []
    ex = json.load(open(path, encoding='utf-8'))
    return [e for e in ex if (e.get('approved_by') or '').strip()]


def excepted(exc, qname, source, text):
    for e in exc:
        if e['question'] in (qname, '*') and e['source'] == source and re.search(e['match'], text):
            return e
    return None


def generic_checks(path):
    """Per-version checks that need no topic calculator."""
    q = json.load(open(path, encoding='utf-8'))
    out = []
    V = q['variables'][0]; S = V['set']
    col = lambda c: sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(c))) - 1
    exprs = {e['index'] for e in q.get('expressions') or []}
    blob = json.dumps([q.get('questionHeader'), q.get('questionStatement'), q['steps']])
    for m in set(re.findall(r'@Expression\[(\d+)\]', blob)):
        if int(m) not in exprs:
            out.append(('ERROR', 'missing-expression', 'text', '@Expression[%s] is used but not defined' % m))
    width = len(S[0])
    for t, c in set(re.findall(r'@Variable\.(\w+)\[([A-Z]+)\]', blob)):
        if t != V['name'] or col(c) >= width:
            out.append(('ERROR', 'missing-variable', 'text', '@Variable.%s[%s] points at no column' % (t, c)))
    for si, st in enumerate(q['steps']):
        if st.get('answerType') != 'freeResponse':
            continue
        ans = st.get('answers') or []
        if not any(int(a.get('credit') or 0) == 100 for a in ans):
            out.append(('ERROR', 'no-correct-answer', 'Part %d' % (si + 1), 'no answer has 100% credit'))
        da = st.get('metadata', {}).get('DecimalAccuracy')
        def val(a, r):
            vals = []
            for tb in a.get('textBoxes') or []:
                refs = re.findall(r'\\variable\[\w+\]\[([A-Z]+)\]', tb['value'])
                if len(refs) > 1 or ',' in tb['value']:
                    # a list in one box (e.g. a five-number summary): compare the whole filled-in list
                    vals.append(re.sub(r'\s+', '', re.sub(r'-?\\variable\[\w+\]\[([A-Z]+)\]',
                                                          lambda m: ('-' if m.group(0).startswith('-') else '') + str(r[col(m.group(1))]),
                                                          tb['value'])))
                    continue
                m = refs
                v = r[col(m[-1])] if m else tb['value']
                try:
                    x = float(str(v).replace('{,}', '').replace(',', ''))
                    if tb['value'].startswith('-'): x = -x
                    vals.append(float(Decimal(repr(x)).quantize(Decimal(1).scaleb(-int(da)), ROUND_HALF_UP)) if da not in (None, '') else x)
                except ValueError:
                    vals.append(str(v))
            return tuple(vals)
        dup, coll = defaultdict(list), defaultdict(list)
        for vi, r in enumerate(S):
            right = {val(a, r) for a in ans if int(a.get('credit') or 0) == 100}
            seen = {}
            for a in ans:
                if int(a.get('credit') or 0) != 0:
                    continue
                v = val(a, r); fb = re.sub(r'\s+', ' ', a.get('explainError') or '')
                if v in right:
                    coll[str(v)].append(vi + 1)
                if v in seen and seen[v] != fb:
                    dup[str(v)].append(vi + 1)
                seen.setdefault(v, fb)
        for v, vs in coll.items():
            out.append(('ERROR', 'wrong-equals-right', 'Part %d' % (si + 1),
                        'a 0%% answer equals a correct answer %s (versions %s)' % (v, vs[:10])))
        if dup:
            vs = sorted({x for l in dup.values() for x in l})
            out.append(('ERROR', 'duplicate-wrong-values', 'Part %d' % (si + 1),
                        'two wrong answers have the same value but different feedback (versions %s%s)'
                        % (vs[:10], ' ...' if len(vs) > 10 else '')))
    return out


def run(folder, specs_dir, exc_path):
    import practice_student as ps
    specs = load_specs(specs_dir)
    exc = load_exceptions(exc_path)
    files = sorted(glob.glob(os.path.join(folder, '*_writer.json')))
    if not files:
        raise SystemExit('no *_writer.json files in ' + folder)
    results = []
    for p in files:
        name = json.load(open(p, encoding='utf-8')).get('name') or os.path.basename(p)
        fails, accepted = [], []
        def judge(source, level, code, where, msg, versions=None):
            text = '%s %s %s %s' % (code, where, msg, versions or '')
            if level != 'ERROR':
                return
            e = excepted(exc, name, source, text)
            item = {'source': source, 'code': code, 'where': where, 'message': msg, 'versions': versions}
            if e:
                item['exception'] = {k: e[k] for k in ('reason', 'approved_by', 'date') if k in e}
                accepted.append(item)
            else:
                fails.append(item)
        # 1-2 practice student + coverage
        rep = ps.run(p, specs)
        for level, code, where, msg, vs in rep.items:
            judge('practice', level, code, where, msg, [v + 1 for v in sorted(set(vs))])
        unchecked = [lab for lab, ok, _ in rep.coverage if not ok]
        if not rep.coverage or unchecked or not (specs.get(os.path.basename(p)) or specs.get(name)):
            judge('coverage', 'ERROR', 'not-checked', 'grading',
                  'answer screens not checked by a calculator: %s' % (', '.join(unchecked) or 'all (no topic spec)'))
        # 3 validator
        r = subprocess.run([sys.executable, VALIDATOR, p], capture_output=True, text=True, encoding='utf-8', errors='replace')
        for line in r.stdout.splitlines():
            m = re.match(r'ERROR\s+([^:]+):\s*(.*)', line)
            if m:
                judge('validator', 'ERROR', 'validator', m.group(1), m.group(2))
        # 4 generic
        for level, code, where, msg in generic_checks(p):
            judge('generic', level, code, where, msg)
        results.append({'question': name, 'file': os.path.basename(p), 'sha256': sha(p),
                        'versions': rep.q.nver, 'status': 'PASS' if not fails else 'FAIL',
                        'failures': fails, 'accepted_exceptions': accepted})
    overall = 'PASS' if all(r['status'] == 'PASS' for r in results) else 'FAIL'
    report = {'gate': GATE_VERSION, 'run_at': datetime.datetime.now().isoformat(timespec='seconds'),
              'folder': os.path.abspath(folder), 'overall': overall,
              'passed': sum(r['status'] == 'PASS' for r in results), 'total': len(results), 'questions': results}
    os.makedirs(os.path.join(folder, SUB), exist_ok=True)
    json.dump(report, open(os.path.join(folder, REPORT), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_md(report, os.path.join(folder, SUB, 'report.md'))
    print('content gate: %s (%d of %d questions pass)' % (overall, report['passed'], report['total']))
    for r in results:
        if r['status'] == 'FAIL':
            print('  FAIL %s: %d finding(s)' % (r['question'], len(r['failures'])))
    return 0 if overall == 'PASS' else 1


def write_md(rep, path):
    L = ['# Content gate report', '', 'Gate %s, run %s. **%s**: %d of %d questions pass.' % (
        rep['gate'], rep['run_at'], rep['overall'], rep['passed'], rep['total']), '']
    for r in rep['questions']:
        L.append('## %s: %s (%d versions)' % (r['question'], r['status'], r['versions']))
        for f in r['failures']:
            L.append('- FAIL [%s] %s %s: %s %s' % (f['source'], f['code'], f['where'], f['message'],
                                                  ('versions %s' % f['versions']) if f.get('versions') else ''))
        for f in r['accepted_exceptions']:
            L.append('- accepted [%s] %s: %s (exception: %s, approved by %s)' % (
                f['source'], f['code'], f['message'][:160], f['exception'].get('reason'), f['exception'].get('approved_by')))
        L.append('')
    open(path, 'w', encoding='utf-8').write('\n'.join(L))


def verify(folder):
    p = os.path.join(folder, REPORT)
    if not os.path.exists(p):
        print('GATE: no content gate report in %s. Run: gate.py run "%s"' % (folder, folder)); return 2
    rep = json.load(open(p, encoding='utf-8'))
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(folder, '*_writer.json'))}
    stale = [r['file'] for r in rep['questions'] if r['file'] not in files or sha(files[r['file']]) != r['sha256']]
    missing = sorted(set(files) - {r['file'] for r in rep['questions']})
    if stale or missing:
        print('GATE: report is stale. Changed since the run: %s; not in the report: %s' % (stale[:10], missing[:10])); return 3
    if rep['overall'] != 'PASS':
        print('GATE: report says FAIL (%d of %d pass). Fix or get an approved exception first.' % (rep['passed'], rep['total'])); return 4
    print('GATE: PASS, %d questions, run %s' % (rep['total'], rep['run_at'])); return 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['run', 'verify'])
    ap.add_argument('folder')
    ap.add_argument('--specs', default=None)
    ap.add_argument('--exceptions', default=None)
    a = ap.parse_args()
    if a.cmd == 'run':
        sys.exit(run(a.folder, a.specs or os.path.join(a.folder, SUB, 'specs'),
                     a.exceptions or os.path.join(a.folder, SUB, 'exceptions.json')))
    sys.exit(verify(a.folder))
