#!/usr/bin/env python3
"""Student data before a rebuild: the level of difficulty and the design-flaw check
(Hala 2026-11-19, BINDING: "check the lod and for any design flaws from students data so it would be
one of the checks for planning so it won't be skipped").

Reads QB-source tools/lod_analysis.json (Certify student results). A question is TRICKY (type 2 in the
analysis) when students answer it fast but miss it often: the sign of a design flaw (a second defensible
answer, a choice that tests another skill, two choices that look the same, a figure that cannot be read,
a key against the book). Every tricky question needs a design review BEFORE its proposal, whether or not
its level is held (in BEG3 2.3 only 1 of 4 tricky questions was "held", so the held note alone missed 3).

  student_data.py plan <QB-source> "<title> <lesson>"     e.g. "BEG3 2.3"
      the lesson's table: students, % missed, seconds, pattern, level now / new / objective, and
      DESIGN REVIEW REQUIRED for every tricky question. Paste it into the lesson plan.
  student_data.py record <writer folder> <question name> --finding "..." --evidence "..." \
                  --decision "..." --by <person>
      records the review in <folder>/_content_gate/design_review.json. The finding names the likely
      cause and the evidence for it (what was measured or read); the decision is the person's.
  student_data.py check <writer folder>
      what the gate runs: PASS when every tricky question in the folder has a recorded review with a
      finding, evidence and a decision by a person (not Claude).
"""
import argparse, datetime, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.abspath(os.path.join(HERE, '..', '..'))
SUB = '_content_gate'
NOT_A_PERSON = {'', 'claude', 'assistant', 'ai', 'agent', 'gate'}
TYPES = {0: 'quick, easy', 1: 'long, easy', 2: 'TRICKY: fast but often missed', 3: 'long, challenging',
         -1: 'under 100 students'}
NAMES = ['Low', 'Medium', 'High']


def qb_source(folder=None):
    if folder:
        cfg = os.path.join(folder, SUB, 'config.json')
        if os.path.exists(cfg):
            p = json.load(open(cfg, encoding='utf-8')).get('qb_source')
            if p:
                return p
        d = os.path.abspath(folder)
        while os.path.dirname(d) != d:
            if os.path.exists(os.path.join(d, 'tools', 'lod_analysis.json')):
                return d
            d = os.path.dirname(d)
    return os.environ.get('HAWKES_QB_SOURCE') or os.path.abspath(os.path.join(SKILLS, '..', '..', '..', '..', 'QB-source'))


def analysis(root):
    a = json.load(open(os.path.join(root, 'tools', 'lod_analysis.json'), encoding='utf-8'))
    return a, {o['k']: o.get('miss') for o in a['objectives']}


def level(m, cuts):
    return None if m is None else (0 if m < cuts[0] else (1 if m < cuts[1] else 2))


def find(a, pcid, name):
    for q in a['questions']:
        if (pcid and str(q['id']) == str(pcid)) or (name and q['name'] == name):
            return q
    return None


def review_path(folder):
    return os.path.join(folder, SUB, 'design_review.json')


def plan(root, lesson):
    a, obj = analysis(root)
    rows = [q for q in a['questions'] if (lesson + ' #') in q['where']]
    if not rows:
        print('no questions found for', lesson); return 1
    print('| Question | Students | Missed | Seconds | Pattern | Level (proposed) | Objective average | Design review |')
    print('|---|---|---|---|---|---|---|---|')
    n = 0
    for q in rows:
        om = obj.get(q['objectiveId'])
        tricky = q['type'] == 2
        n += tricky
        print('| %s | %s | %s%% | %s | %s | %s | %s | %s |' % (
            q['name'], format(q['students'], ','), q['missed'], q['timeSec'], TYPES.get(q['type'], q['type']),
            NAMES[q['proposed']] if q.get('proposed') is not None else '-',
            ('%s%% (%s)' % (om, NAMES[level(om, a['cuts'])])) if om is not None else '-',
            'REQUIRED before the proposal' if tricky else '-'))
    print('\n%d tricky question(s): each needs a design review recorded before its proposal (student_data.py record).' % n)
    return 0


def check(folder):
    """(status, detail) for the gate."""
    root = qb_source(folder)
    try:
        a, _ = analysis(root)
    except OSError:
        return 'FAIL', 'student data not found (QB-source tools/lod_analysis.json); set qb_source in config.json'
    rev = {}
    if os.path.exists(review_path(folder)):
        rev = json.load(open(review_path(folder), encoding='utf-8')).get('questions', {})
    need, missing = [], []
    for p in sorted(glob.glob(os.path.join(folder, '*.json'))):
        try:
            d = json.load(open(p, encoding='utf-8'))
        except ValueError:
            continue
        if not isinstance(d, dict) or 'steps' not in d:
            continue
        q = find(a, d.get('_problemCaseId'), d.get('name'))
        if q and q['type'] == 2:
            need.append(d.get('name'))
            r = rev.get(d.get('name')) or {}
            if not (r.get('finding') and r.get('evidence') and r.get('decision')
                    and (r.get('by') or '').strip().lower() not in NOT_A_PERSON):
                missing.append(d.get('name'))
    if missing:
        return 'FAIL', '%d tricky question(s) with no design review decided by a person, e.g. %s' % (len(missing), missing[0])
    return 'PASS', ('%d tricky question(s), all reviewed' % len(need)) if need else 'no tricky questions'


def record(folder, name, finding, evidence, decision, by):
    if (by or '').strip().lower() in NOT_A_PERSON:
        sys.exit('the decision is a person\'s: --by names who decided (never Claude)')
    p = review_path(folder)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'questions': {}}
    d['questions'][name] = {'finding': finding, 'evidence': evidence, 'decision': decision, 'by': by,
                            'date': datetime.date.today().isoformat()}
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('recorded', name)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    a1 = sp.add_parser('plan'); a1.add_argument('qb_source'); a1.add_argument('lesson')
    a2 = sp.add_parser('check'); a2.add_argument('folder')
    a3 = sp.add_parser('record'); a3.add_argument('folder'); a3.add_argument('name')
    for k in ('finding', 'evidence', 'decision', 'by'):
        a3.add_argument('--' + k, required=True)
    x = ap.parse_args()
    if x.cmd == 'plan':
        sys.exit(plan(x.qb_source, x.lesson))
    if x.cmd == 'check':
        s, d = check(x.folder); print(s, d); sys.exit(0 if s == 'PASS' else 1)
    record(x.folder, x.name, x.finding, x.evidence, x.decision, x.by)
