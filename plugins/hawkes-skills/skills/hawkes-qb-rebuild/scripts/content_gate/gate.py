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
  5. SIGN-OFF by a person (2026-11-17, BINDING): every part whose grading changed against the
     baseline (the copy students use now: _content_gate/config.json "baseline", or --baseline)
     needs a current sign-off in _content_gate/signoffs.json, recorded with signoff.py:
       math (computed part): the person approved the method AND worked one version by hand or on
         the TI-84, and it matched the key;  concept (word-choice part): every scenario read.
     No baseline = a new question: every part needs it. A sign-off covers the file as it is; any
     later change to data, answers or settings makes it "redo". Claude never records one from its
     own work, a record "by Claude" never counts, and no exception can cover a missing sign-off.
     Column letters do not count (2026-12-02): a record is current when its v1 fingerprint OR its fp_v2
     (letters replaced by the column values) matches; `signoff.py carry` adds fp_v2 to an older record.
Only findings listed in an exceptions file WITH an approver count as accepted (never sign-off ones).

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
GATE_VERSION = '1.5 (2026-12-02, sign-offs and version pairing independent of column letters)'
sys.path.insert(0, PS_DIR)
sys.path.insert(0, HERE)
NOT_A_PERSON = {'', 'claude', 'assistant', 'ai', 'agent', 'gate'}
CONCEPT_AT_WALK = False


def baseline_dir(folder, override=None):
    if override:
        return os.path.abspath(override)
    cfg = os.path.join(folder, SUB, 'config.json')
    if os.path.exists(cfg):
        b = json.load(open(cfg, encoding='utf-8')).get('baseline')
        if b:
            return b if os.path.isabs(b) else os.path.abspath(os.path.join(folder, b))
    return None


def signoff_findings(path, folder, base):
    """[(code, message)] for every part whose grading changed and has no current sign-off by a person,
    and a summary {kind: [parts]} of what this question needs."""
    import signoff as ms
    from key_changes import compare
    ms.STORE = os.path.join(folder, SUB, 'signoffs.json')
    q = json.load(open(path, encoding='utf-8'))
    o = os.path.join(base, os.path.basename(path)) if base else None
    if o and os.path.exists(o):
        _, parts = compare(q, json.load(open(o, encoding='utf-8')))
        basis = 'grading changed against the baseline'
    else:
        parts = set(range(len(q['steps'])))
        basis = 'new question (no baseline copy)' if base else 'no baseline set: every part'
    need = defaultdict(list)
    for i in sorted(parts):
        k = ms.step_kind(q, q['steps'][i])
        if k:
            need[k].append(i + 1)
    out = []
    entry = ms.load_store().get(ms.file_key(path)) or {}
    for kind, ps_ in need.items():
        fps = (ms.fingerprint(q, kind), ms.fingerprint_v2(q, kind))   # v2: column letters do not count (2026-12-02)
        recs = ms.checks(entry, kind)
        good = [c for c in recs if ms._rec_ok(c, kind) and (c.get('by') or '').strip().lower() not in NOT_A_PERSON]
        if any(ms.is_current(c, q, kind, fps) for c in good):
            continue
        what = ('method approved and one version worked by hand or on the TI-84' if kind == 'math'
                else 'every scenario read, keys confirmed')
        if good:
            out.append(('signoff-redo', '%s sign-off for Part(s) %s was given, but the question changed since: redo it (%s)'
                        % (kind, ps_, what)))
        else:
            out.append(('not-signed-off', '%s sign-off needed for Part(s) %s (%s; %s)' % (kind, ps_, basis, what)))
    return out, dict(need)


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
    # a question with no versions (RD with fixed values, 'variables': []) is one version with no cells
    V = (q.get('variables') or [{}])[0] or {}; S = V.get('set') or [[]]
    col = lambda c: sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(c))) - 1
    exprs = {e['index'] for e in q.get('expressions') or []}
    exval = {int(e['index']): e.get('value') or '' for e in q.get('expressions') or []
             if str(e.get('index', '')).lstrip('-').isdigit()}
    blob = json.dumps([q.get('questionHeader'), q.get('questionStatement'), q['steps']])
    for m in set(re.findall(r'@Expression\[(\d+)\]', blob)):
        if int(m) not in exprs:
            out.append(('ERROR', 'missing-expression', 'text', '@Expression[%s] is used but not defined' % m))
    width = len(S[0])
    for t, c in set(re.findall(r'@Variable\.(\w+)\[([A-Z]+)\]', blob)):
        if t != V.get('name') or col(c) >= width:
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
            # writer files store a one-box answer in 'value' with no textBoxes; reading only textBoxes made
            # every such answer the empty tuple, so all answers "collided" (BEG4 5.3.TB, 6.2.CQ2, 2026-11-18)
            boxes = a.get('textBoxes') or ([{'value': a['value']}] if a.get('value') not in (None, '') else [])
            for tb in boxes:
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
                    if m and tb['value'].startswith('-'): x = -x   # only a negated variable reference; a literal '-2.73' is already negative (TH9 review T2)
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
                # compare the feedback this version shows: a feedback sentence held in a cell is filled in
                # (8.5.CQ5, 2026-11-21: version 6 repeats a wrong pair and gets that pair's feedback from cell DP)
                fb = re.sub(r'@Variable\.(?:VAR|var)\[([A-Z]+)\]', lambda m: str(r[col(m.group(1))]), fb)
                # and so is an expression: the table and technology twins of one mistake show their own cells
                # (@Expression[141] = BD, [142] = BE); equal cells read the same (6.3.TB5, Ch6 walk 2026-12-05)
                fb = re.sub(r'@Expression\[(-?\d+)\]', lambda m: re.sub(
                    r'\\variable\[\w+\]\[([A-Z]+)\]', lambda c: str(r[col(c.group(1))]) if col(c.group(1)) < len(r) else c.group(0),
                    exval.get(int(m.group(1)), m.group(0))), fb)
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


def run(folder, specs_dir, exc_path, base_override=None):
    global CONCEPT_AT_WALK
    _cfg = os.path.join(folder, SUB, 'config.json')
    CONCEPT_AT_WALK = bool(os.path.exists(_cfg) and json.load(open(_cfg, encoding='utf-8')).get('concept_at_walk'))
    import practice_student as ps
    specs = load_specs(specs_dir)
    exc = load_exceptions(exc_path)
    base = baseline_dir(folder, base_override)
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
            e = None if source == 'signoff' else excepted(exc, name, source, text)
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
        # a crash is not a pass (2026-12-01); nor is a validator that is missing or cannot be opened
        # (6.3 walk T2, Hala 2026-12-05: python prints "can't open file" and exits 2 with no ERROR lines)
        err = r.stderr or ''
        if not os.path.isfile(VALIDATOR) or 'Traceback (most recent call last)' in err or "can't open file" in err:
            judge('validator', 'ERROR', 'validator-crash', 'validator',
                  'the validator crashed or could not be opened, nothing was checked: ' + (err.strip()[-200:] or VALIDATOR))
        import mathcheck
        for line in r.stdout.splitlines():
            m = re.match(r'ERROR\s+([^:]+):\s*(.*)', line)
            if m:
                judge('validator', 'ERROR', 'validator', m.group(1), m.group(2))
            m = re.match(r'WARN\s+([^:]+):\s*(.*)', line)
            if m and mathcheck.MATH_WARN.search(m.group(2)):
                # math must go through the Expression Builder: these warnings fail the gate (2026-11-17)
                judge('math', 'ERROR', 'math-as-text', m.group(1), m.group(2))
        for code, where, msg, vs in mathcheck.checks(json.load(open(p, encoding='utf-8'))):
            judge('math', 'ERROR', code, where, msg, vs)
        # 4 generic
        for level, code, where, msg in generic_checks(p):
            judge('generic', level, code, where, msg)
        # 5 sign-off by a person
        so, need = signoff_findings(p, folder, base)
        for code, msg in so:
            # a rebuild's concept read may be done in the Learn walk (config "concept_at_walk": true,
            # Hala 2026-11-19): it then blocks replacing the live questions, not the test upload
            src = 'concept' if (CONCEPT_AT_WALK and msg.startswith('concept ')) else 'signoff'
            judge(src, 'ERROR', code, 'sign-off', msg)
        results.append({'question': name, 'file': os.path.basename(p), 'sha256': sha(p),
                        'versions': rep.q.nver, 'status': 'PASS' if not fails else 'FAIL',
                        'signoff_needed': need, 'failures': fails, 'accepted_exceptions': accepted})
    import steps as stp
    sub = os.path.join(folder, SUB)
    os.makedirs(sub, exist_ok=True)
    shas = {r['file']: r['sha256'] for r in results}
    names = [r['question'] for r in results]
    non_so = sum(1 for r in results for f in r['failures'] if f['source'] not in ('signoff', 'concept'))
    co_n = sum(1 for r in results for f in r['failures'] if f['source'] == 'concept')
    so_n = sum(1 for r in results for f in r['failures'] if f['source'] == 'signoff')
    st = {'checks': {'status': 'PASS' if not non_so else 'FAIL',
                     'detail': '%d finding(s) open' % non_so if non_so else '%d questions, every version' % len(results)},
          'concept': {'status': 'PASS' if not co_n else 'FAIL',
                      'detail': ('%d concept read(s) to record in the Learn walk' % co_n) if co_n else
                                ('all concept reads recorded' if CONCEPT_AT_WALK else 'in the sign-off step')},
          'signoff': {'status': 'PASS' if not so_n else 'FAIL',
                      'detail': '%d sign-off(s) missing or redo' % so_n if so_n else 'all changed parts signed off'}}
    # a Question Changes row for EVERY question that differs from the copy students use now (skill: one row
    # per rebuilt question), not only those whose grading changed
    def differs(fn):
        if not base or not os.path.exists(os.path.join(base, fn)):
            return True
        a, b = json.load(open(os.path.join(folder, fn), encoding='utf-8')), json.load(open(os.path.join(base, fn), encoding='utf-8'))
        return json.dumps(a, sort_keys=True) != json.dumps(b, sort_keys=True)
    needed = [r['question'] for r in results if differs(r['file'])]
    qc_path = question_changes_path(folder)
    sys.path.insert(0, os.path.dirname(HERE))
    import student_data
    for k, (s, d) in (('design_review', student_data.check(folder)),
                      ('tool_check', stp.tool_check(sub, shas, names)), ('review', stp.review(sub, shas)),
                      ('question_changes', stp.question_changes(qc_path, needed)),
                      ('live_walk', stp.live_walk(sub, shas, names))):
        st[k] = {'status': s, 'detail': d}
    overall = 'PASS' if all(st[k]['status'] == 'PASS' for k in stp.UPLOAD) else 'FAIL'
    report = {'gate': GATE_VERSION, 'run_at': datetime.datetime.now().isoformat(timespec='seconds'),
              'folder': os.path.abspath(folder), 'baseline': base, 'question_changes_file': qc_path,
              'evidence_sha256': evidence_shas(folder, qc_path), 'steps': st, 'overall': overall,
              'overall_live': 'PASS' if overall == 'PASS' and all(st[k]['status'] == 'PASS' for k in stp.LIVE) else 'FAIL',
              'passed': sum(r['status'] == 'PASS' for r in results), 'total': len(results), 'questions': results}
    json.dump(report, open(os.path.join(folder, REPORT), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    write_md(report, os.path.join(sub, 'report.md'))
    print(stp.table(report))
    return 0 if overall == 'PASS' else 1


EVIDENCE = ('design_review.json', 'signoffs.json', 'tool_check.json', 'review.json', 'live_walk.json', 'exceptions.json', 'config.json')


def question_changes_path(folder):
    cfg = os.path.join(folder, SUB, 'config.json')
    if os.path.exists(cfg):
        p = json.load(open(cfg, encoding='utf-8')).get('question_changes')
        if p:
            return p if os.path.isabs(p) else os.path.abspath(os.path.join(folder, p))
    # default: QB-source next to the hawkes-skills repo
    return os.path.abspath(os.path.join(SKILLS, '..', '..', '..', '..', 'QB-source', 'tools', 'question_changes.json'))


def evidence_shas(folder, qc_path):
    out = {n: (sha(os.path.join(folder, SUB, n)) if os.path.exists(os.path.join(folder, SUB, n)) else None) for n in EVIDENCE}
    out['question_changes'] = sha(qc_path) if qc_path and os.path.exists(qc_path) else None
    return out


def write_md(rep, path):
    import steps as stp
    L = ['# Content gate report', '', stp.table(rep), '',
         'Baseline (the copy students use now): %s' % (rep.get('baseline') or 'none: every part needs a sign-off'), '']
    todo = [(r['question'], f['message']) for r in rep['questions'] for f in r['failures'] if f['source'] == 'signoff']
    if todo:
        L += ['## Sign-offs still needed (%d)' % len(todo), '']
        L += ['- %s: %s' % t for t in todo]
        L.append('')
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


def _staleness(folder, rep):
    files = {os.path.basename(f): f for f in glob.glob(os.path.join(folder, '*_writer.json'))}
    stale = [r['file'] for r in rep['questions'] if r['file'] not in files or sha(files[r['file']]) != r['sha256']]
    missing = sorted(set(files) - {r['file'] for r in rep['questions']})
    if stale or missing:
        return 'questions changed since the run: %s; not in the report: %s' % (stale[:5], missing[:5])
    if 'evidence_sha256' not in rep:
        return 'report is from gate %s, before the workflow steps' % rep.get('gate')
    now = evidence_shas(folder, rep.get('question_changes_file'))
    moved = [k for k, v in now.items() if rep['evidence_sha256'].get(k) != v]
    if moved:
        return 'evidence changed since the run: %s' % ', '.join(moved)
    return ''


def verify(folder, stage='upload'):
    p = os.path.join(folder, REPORT)
    if not os.path.exists(p):
        print('GATE: no content gate report in %s. Run: gate.py run "%s"' % (folder, folder)); return 2
    rep = json.load(open(p, encoding='utf-8'))
    why = _staleness(folder, rep)
    if why:
        print('GATE: report is stale (%s). Run: gate.py run "%s"' % (why, folder)); return 3
    key = 'overall' if stage == 'upload' else 'overall_live'
    if rep.get(key) != 'PASS':
        import steps as stp
        print('GATE: %s not allowed.\n%s' % (stage, stp.table(rep))); return 4
    print('GATE: PASS for %s, %d questions, run %s' % (stage, rep['total'], rep['run_at'])); return 0


def status(folder):
    """The table Claude pastes before saying anything is done, ready or next."""
    import steps as stp
    p = os.path.join(folder, REPORT)
    if not os.path.exists(p):
        print('Content gate status: %s\nNO REPORT: nothing has been checked. Run gate.py run first.' % folder); return 2
    rep = json.load(open(p, encoding='utf-8'))
    why = _staleness(folder, rep)
    print(stp.table(rep))
    if why:
        print('\nSTALE: %s. This table is out of date: run gate.py run before relying on it.' % why); return 3
    return 0 if rep.get('overall') == 'PASS' else 4


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['run', 'verify', 'status'])
    ap.add_argument('folder')
    ap.add_argument('--specs', default=None)
    ap.add_argument('--exceptions', default=None)
    ap.add_argument('--baseline', default=None, help='folder with the copy students use now (else _content_gate/config.json)')
    ap.add_argument('--stage', choices=['upload', 'live'], default='upload', help='verify: upload (default) or live (replace the live questions)')
    a = ap.parse_args()
    if a.cmd == 'run':
        sys.exit(run(a.folder, a.specs or os.path.join(a.folder, SUB, 'specs'),
                     a.exceptions or os.path.join(a.folder, SUB, 'exceptions.json'), a.baseline))
    if a.cmd == 'status':
        sys.exit(status(a.folder))
    sys.exit(verify(a.folder, a.stage))
