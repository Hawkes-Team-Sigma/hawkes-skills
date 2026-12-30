"""Check the voice reviewer's part of a walk (Hala 2026-12-30: the voice scan runs inside every walk).

  python voice_check.py <walk folder>                          BLOCKING: exit 1 when the packets were not all read
  python voice_check.py <walk folder> --accept [--declined P012 ...]   at the close: remember the passages that stay

Reads <walk>/voice/controls_key.json (written by voice_scan.py scan --controls) and the "## Voice scan" part of
<walk>/findings_voice.md:
  READ: P001 to P120, 120 passages
  P012 CHANGE | dash | VOICE-3
Fails when a passage was not read, a CHANGE line names no finding, more than 1 of the 6 planted sentences was missed,
or more than 1 real book passage was marked (that reader is too strict: run the voice lane again).
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_scan as vs


def load(walk):
    return json.load(open(os.path.join(walk, 'voice', 'controls_key.json'), encoding='utf-8'))


def check(walk):
    """(problems, ids marked CHANGE, finding ids that came from test passages)"""
    P = load(walk); f = os.path.join(walk, 'findings_voice.md')
    t = open(f, encoding='utf-8').read() if os.path.exists(f) else ''
    m = re.search(r'^#+ *Voice scan.*?(?=^#+ |\Z)', t, re.S | re.M | re.I)
    if not m: return ['findings_voice.md has no "## Voice scan" part'], set(), []
    part, read, bad = m[0], set(), []
    for a, b in re.findall(r'READ:?\W*P(\d+)\s*(?:to|-)\s*P(\d+)', part): read |= {f'P{i:03d}' for i in range(int(a), int(b) + 1)}
    change = dict(re.findall(r'^\W*(P\d+)\W+CHANGE\b(.*)$', part, re.M))
    miss = sorted(set(P) - read)
    if miss: bad.append(f'{len(miss)} of {len(P)} passages not read: {miss[0]} to {miss[-1]}')
    ghost = sorted(set(change) - set(P))
    if ghost: bad.append(f'no such passage: {ghost}')
    bad += [f'{i}: the CHANGE line names no finding' for i, r in change.items() if not re.search(r'[A-Z]+-?\d+', r)]
    ids = lambda s: [i for i in P if P[i]['src'] == s]
    missed, strict = [i for i in ids('planted') if i not in change], [i for i in ids('book') if i in change]
    if len(missed) > 1: bad.append(f'{len(missed)} of {len(ids("planted"))} planted sentences missed: run the voice lane again')
    if len(strict) > 1: bad.append(f'{len(strict)} of {len(ids("book"))} real book passages marked: too strict, run the voice lane again')
    test = [x for i, r in change.items() if i in P and P[i]['src'] in ('planted', 'book') for x in re.findall(r'[A-Z]+-?\d+', r)]
    print(f'voice scan: {len(P)} passages, {len(set(change) & set(ids("listed")) | set(change) & set(ids("sample")))} to change; '
          f'planted caught {len(ids("planted")) - len(missed)} of {len(ids("planted"))}, book passages marked {len(strict)} of {len(ids("book"))}')
    if test: print('from test passages, never content:', ', '.join(test))
    return bad, set(change), test


def test_text_in(walk, items):
    """Merged items built on a hidden test passage: they must never reach Hala."""
    n = lambda s: re.sub(r'\W+', ' ', str(s).lower()).strip()
    T = [n(x['text']) for x in load(walk).values() if x['src'] in ('planted', 'book')]
    return [it.get('id') for it in items if len(n(it.get('before'))) > 25 and any(n(it.get('before')) in t or t in n(it.get('before')) for t in T)]


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(); p.add_argument('walk'); p.add_argument('--accept', action='store_true')
    p.add_argument('--declined', nargs='*', default=[], help='passages whose change Hala declined: they stay as they are'); a = p.parse_args()
    bad, change, _ = check(a.walk)
    for b in bad: print('FAIL', b)
    if a.accept and not bad:
        P = load(a.walk); d = json.load(open(vs.ACCEPTED, encoding='utf-8')) if os.path.exists(vs.ACCEPTED) else {}
        new = {vs.key(x['text']): dict(file=os.path.basename(x['file']), text=x['text'][:120], walk=os.path.basename(os.path.normpath(a.walk)))
               for i, x in P.items() if x['src'] == 'listed' and (i not in change or i in a.declined)}
        d.update(new); json.dump(d, open(vs.ACCEPTED, 'w', encoding='utf-8', newline='\n'), indent=0, ensure_ascii=False, sort_keys=True)
        print(f'{len(new)} passages recorded as read and kept -> {vs.ACCEPTED}')
    sys.exit(1 if bad else 0)
