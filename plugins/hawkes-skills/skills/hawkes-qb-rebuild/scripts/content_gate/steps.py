"""The rebuild workflow as gate steps (author, 2026-11-17, BINDING).

Every step the hawkes-qb-rebuild skill requires is a gate step with PASS, FAIL or NOT RUN, and
NOT RUN counts as FAIL. Evidence lives in <folder>/_content_gate/ and is tied to the exact files
(SHA-256 per file), so any change to a question makes that step's evidence stale (FAIL).

  stage "upload" (make_bulk.js refuses until all PASS):
    design_review     every question the student data marks tricky (fast but often missed) has a design
                      review decided by a person, recorded before its proposal (design_review.json,
                      ../student_data.py; Hala 2026-11-19)
    checks            calculators, validator, generic per-version checks   (gate.py run)
    signoff           a person's sign-off on every part whose grading changed  (signoffs.json)
    tool_check        the Solutions' technology values run in the real tools    (tool_check.json)
    review            a fresh independent review of these exact files           (review.json)
    question_changes  a Question Changes row for every question that changed (any change, not only grading;
                      BEG4 Ch5 walk 5.3-T2, Hala 2026-12-05)
  stage "live" (replace the live questions only when all PASS):
    live_walk         every question walked in Learn as a student              (live_walk.json)

Evidence formats (each written by the step's own script or by Claude from that step's output):
  tool_check.json  {"run_at", "files": {file: sha}, "results": [{"question","tool","version","value","key","status"}],
                    "no_technology": [question names with no technology value]}
                   PASS: fresh, every question covered (in results or no_technology), no status
                   containing WRONG, SKIP or ERROR.
  review.json      {"run_at", "reviewer": "fresh agent ...", "files": {file: sha},
                    "findings": [{"question","text","status": "open"|"approved","approved_by"}]}
                   PASS: fresh (the review read these exact files) and every finding approved by a
                   person. A finding fixed in the files makes the review stale: review again.
  live_walk.json   {"run_at", "files": {file: sha}, "questions": {name: {"correct": bool, "mistake": bool,
                    "routes": bool|null, "display": bool, "notes": str}}}
                   PASS: fresh, every question present with correct and mistake true, routes not false, and
                   display true (every number and sign of one version's stem and Solution read on screen, no blank).
                   From 2026-12-21 (run_at on or after RUNNER_FROM, Hala 2026-12-21) the walk also carries the QB
                   Chapter Runner's run in Learn (QB-source tools/Hawkes_QB_Chapter_Runner_v0.4+):
                     "runner": {"reports": [path of each QB_run_*.html, absolute or relative to _content_gate/],
                                "explained": {"<question>|<KIND>": "why this finding is not a fault"}}
                   PASS also needs: every question in a report of runner 0.4 or later, run on these exact files
                   (its sha256; a copy under another name, such as the repo file, counts when its sha256 equals
                   that question's gate copy, Hala 2026-12-21), 0 failed checks, no error, and every finding either Learn's seed draw
                   (VERSION_NOT_SERVED, VERSIONS_LOOK_SAME: listed, not failed) or explained. The runner grades every
                   version and answer; the walk by hand still records display, routes and the look.
"""
import json, os

UPLOAD = ['design_review', 'checks', 'signoff', 'tool_check', 'review', 'question_changes']
LIVE = UPLOAD + ['concept', 'live_walk']
LABEL = {'design_review': 'Student data: design review of every tricky question (planning)',
         'checks': 'Calculators, validator, per-version checks',
         'signoff': 'Sign-off by a person (method + TI-84 or hand; concept)',
         'tool_check': 'Tool check of the technology values',
         'review': 'Fresh independent review of these files',
         'question_changes': 'Question Changes rows',
         'concept': 'Concept reads (rebuild: in the Learn walk, before replacing live)',
         'live_walk': 'Learn walk after the upload (before replacing live)'}
NOT_A_PERSON = {'', 'claude', 'assistant', 'ai', 'agent', 'gate'}


def _load(path):
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else None


def _fresh(ev, shas):
    """'' when the evidence covers exactly these files as they are now, else why not."""
    got = ev.get('files') or {}
    stale = [f for f, s in shas.items() if got.get(f) != s]
    if stale:
        return 'stale or missing for %d file(s), e.g. %s' % (len(stale), stale[0])
    return ''


def tool_check(sub, shas, names):
    ev = _load(os.path.join(sub, 'tool_check.json'))
    if ev is None:
        return 'NOT RUN', 'no tool_check.json'
    why = _fresh(ev, shas)
    if why:
        return 'FAIL', 'tool check ' + why
    res = ev.get('results') or []
    covered = {r.get('question') for r in res} | set(ev.get('no_technology') or [])
    missing = sorted(set(names) - covered)
    bad = [r for r in res if any(w in str(r.get('status', '')).upper() for w in ('WRONG', 'SKIP', 'ERROR'))]
    if missing:
        return 'FAIL', '%d question(s) not covered, e.g. %s' % (len(missing), missing[0])
    if bad:
        return 'FAIL', '%d value(s) wrong or skipped, e.g. %s %s v%s: %s' % (
            len(bad), bad[0].get('question'), bad[0].get('tool'), bad[0].get('version'), bad[0].get('status'))
    return 'PASS', '%d values checked' % len(res)


def review(sub, shas):
    ev = _load(os.path.join(sub, 'review.json'))
    if ev is None:
        return 'NOT RUN', 'no review.json'
    why = _fresh(ev, shas)
    if why:
        return 'FAIL', 'review ' + why + ' (fixed since: review again)'
    open_ = [f for f in ev.get('findings') or []
             if not (f.get('status') == 'approved' and (f.get('approved_by') or '').strip().lower() not in NOT_A_PERSON)]
    if open_:
        return 'FAIL', '%d finding(s) not fixed or approved, e.g. %s: %s' % (len(open_), open_[0].get('question'), str(open_[0].get('text'))[:80])
    return 'PASS', 'reviewer %s, %d finding(s), all approved' % (ev.get('reviewer'), len(ev.get('findings') or []))


def question_changes(path, needed):
    if not path or not os.path.exists(path):
        return 'NOT RUN', 'Question Changes file not found (%s)' % path
    d = json.load(open(path, encoding='utf-8'))
    rows = d if isinstance(d, list) else d.get('rows') or []
    have = {r.get('name'): r for r in rows}
    missing = [n for n in needed if n not in have]
    empty = [n for n in needed if n in have and not have[n].get('changes')]
    if missing:
        return 'FAIL', '%d changed question(s) have no row, e.g. %s' % (len(missing), missing[0])
    if empty:
        return 'FAIL', '%d row(s) list no changes, e.g. %s' % (len(empty), empty[0])
    return 'PASS', '%d row(s)' % len(needed)


RUNNER_FROM = '2026-12-21'
RUNNER_INFO = {'VERSION_NOT_SERVED', 'VERSIONS_LOOK_SAME'}


def _runner_data(path):
    import re
    html = open(path, encoding='utf-8').read()
    m = re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S)
    return json.loads(m.group(1)) if m else None


def runner_check(sub, ev, shas, names):
    """'' when the runner reports cover these questions on these files with nothing open, else why not."""
    rn = ev.get('runner') or {}
    paths = rn.get('reports') or []
    if not paths:
        return 'no runner report in live_walk.json "runner" (run the QB Chapter Runner in Learn on these questions)'
    by_q, find = {}, []
    for p in paths:
        fp = p if os.path.isabs(p) else os.path.join(sub, p)
        if not os.path.exists(fp):
            return 'runner report not found: %s' % p
        d = _runner_data(fp)
        if not d:
            return 'not a runner report: %s' % p
        try:
            ver = tuple(int(x) for x in str(d.get('version', '0')).split('.'))
        except ValueError:
            ver = (0,)
        if ver < (0, 4):
            return 'runner %s in %s; 0.4 or later records the files it ran on' % (d.get('version'), os.path.basename(fp))
        for r in d.get('results') or []:
            by_q[r['q'].strip()] = r
        find += d.get('findings') or []
    sha_of = dict(shas)
    # The question's own gate copy: gate.py builds shas and names from the same results, in the same order.
    sha_of_q = {n: s for (f, s), n in zip(shas.items(), names)}
    expl = rn.get('explained') or {}
    miss, stale, bad, open_, info = [], [], [], [], 0
    for n in names:
        r = by_q.get(n)
        if not r:
            miss.append(n); continue
        # A run on the repo copy (BEG_4e_1_4_CQ1.json) of the gate's CQ1_writer.json counts only when the
        # bytes are the same: its sha256 equals this question's gate copy (Hala 2026-12-21 "ok fix the gate then").
        same_name = r.get('file') in sha_of and r.get('sha256') == sha_of[r.get('file')]
        same_bytes = r.get('sha256') and r.get('sha256') == sha_of_q.get(n)
        if not (same_name or same_bytes):
            stale.append(n); continue
        if r.get('fails') or r.get('error') or r.get('unsure'):
            bad.append('%s (%s failed, %s unmatched%s)' % (n, r.get('fails'), r.get('unsure'), ', ' + r['error'] if r.get('error') else ''))
    for f in find:
        q = f.get('q', '').strip()
        if q not in names:
            continue
        if f.get('kind') in RUNNER_INFO:
            info += 1
        elif not str(expl.get('%s|%s' % (q, f.get('kind')), '')).strip():
            open_.append('%s %s' % (q, f.get('kind')))
    if miss or stale or bad or open_:
        parts = []
        if miss: parts.append('%d not in a runner report, e.g. %s' % (len(miss), miss[0]))
        if stale: parts.append('%d run on other files (run again), e.g. %s' % (len(stale), stale[0]))
        if bad: parts.append('%d with failed checks, e.g. %s' % (len(bad), bad[0]))
        if open_: parts.append('%d findings not explained, e.g. %s' % (len(open_), open_[0]))
        return 'runner: ' + '; '.join(parts)
    return ''


def live_walk(sub, shas, names):
    ev = _load(os.path.join(sub, 'live_walk.json'))
    if ev is None:
        return 'NOT RUN', 'no live_walk.json (walk the uploaded questions in Learn)'
    why = _fresh(ev, shas)
    if why:
        return 'FAIL', 'walk ' + why
    Q = ev.get('questions') or {}
    miss = [n for n in names if n not in Q]
    # display: every number and sign of one version's stem and Solution is on screen (no blank where Learn
    # dropped a cell: words, 27{,}000, sums, sign cells shown through <mtext>; ATU walk 2026-11-18)
    bad = [n for n in names if n in Q and not (Q[n].get('correct') and Q[n].get('mistake') and Q[n].get('routes') is not False
                                               and Q[n].get('display') is True)]
    if miss or bad:
        return 'FAIL', '%d not walked, %d with a problem, e.g. %s' % (len(miss), len(bad), (miss or bad)[0])
    if str(ev.get('run_at', ''))[:10] >= RUNNER_FROM:
        why = runner_check(sub, ev, shas, names)
        if why:
            return 'FAIL', why
        return 'PASS', '%d questions walked; runner: every version and answer graded, 0 failed' % len(names)
    return 'PASS', '%d questions walked' % len(names)


def table(rep, stage='live'):
    """The status table Claude pastes before saying anything is done, ready or next."""
    st = rep.get('steps') or {}
    L = ['Content gate status: %s, run %s' % (rep.get('folder'), rep.get('run_at')), '',
         '| Step | Status | Detail |', '|---|---|---|']
    for k in (LIVE if stage == 'live' else UPLOAD):
        s = st.get(k) or {'status': 'NOT RUN', 'detail': ''}
        L.append('| %s | %s | %s |' % (LABEL[k], s['status'], str(s.get('detail', '')).replace('|', '/')))
    up = all((st.get(k) or {}).get('status') == 'PASS' for k in UPLOAD)
    lv = up and all((st.get(k) or {}).get('status') == 'PASS' for k in LIVE)
    L += ['', 'Upload allowed: %s.  Replace live allowed: %s.' % ('YES' if up else 'NO', 'YES' if lv else 'NO')]
    return '\n'.join(L)
