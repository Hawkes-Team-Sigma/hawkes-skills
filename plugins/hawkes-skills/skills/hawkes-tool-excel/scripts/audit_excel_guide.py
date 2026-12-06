"""Audit the Excel instructor guide against the Excel route list (Hala 2026-12-06).

  python audit_excel_guide.py [--out report.md]      # report only, never edits the guide
  python audit_excel_guide.py --accept               # after an approved guide update: save the
                                                     # route state the guide now reflects

Guide: beg-evaluation/stat-tools/instructor-guides/BEG4_Excel_Instructor_Guide.html (+ its PDF).
Reads references/excel_routes.json and excel_where_used.json (run build_excel_routes.py first) and
OT _build/tool_docs.py. Checks:
  1. coverage    every Beginning Statistics operation with an Excel card is in "Functions and
                 differences by section" (by card name, or a chapter row "One card for each ...")
  2. functions   every Excel function the guide names is a route we teach; functions an operation's
                 card uses that its guide row leaves out
  3. cards       every card the guide names exists in the Technology Instructions (Function Finder)
  4. sources     every Microsoft link in Sources is a page in tool_docs.py or on a Finder card
  5. versions    text naming an Excel version other than Microsoft 365 (Excel 365 only, 2026-12-05)
  6. changes     the "Changes and updates" section exists
  7. since       routes that changed since the last approved guide update (references/guide_snapshot.json)
"""
import argparse, datetime, html, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))
SNAP = os.path.join(REF, 'guide_snapshot.json')


def plain(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def norm(card):
    """Card name without its parenthetical and extra spaces: 'Factorial  (n!)' -> 'factorial'."""
    return re.sub(r'\s+', ' ', re.sub(r'\([^)]*\)', '', card)).strip().lower()


def guide_rows(g):
    """Rows of 'Functions and differences by section': (chapter heading, section, card, excel, diff)."""
    i = g.find('id="functions-and-differences-by-section"')
    ends = [k for k in (g.find('id="changes-and-updates"', i), g.find('id="sources"', i)) if k > 0]
    j = min(ends) if ends else len(g)
    part = g[i:j]
    rows, chap = [], None
    for m in re.finditer(r'<h3[^>]*>(.*?)</h3>|<tr>(.*?)</tr>', part, re.S):
        if m.group(1) is not None:
            chap = plain(m.group(1))
            continue
        cells = [plain(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', m.group(2), re.S)]
        if len(cells) >= 3:
            rows.append({'chapter': chap, 'section': cells[0], 'card': cells[1], 'excel': cells[2],
                         'diff': cells[3] if len(cells) > 3 else ''})
    return rows


def chapters_of(section):
    return {int(x) for x in re.findall(r'(\d+)\.\d+', section)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--github', default=r'C:/Users/hassaf/GitHub')
    ap.add_argument('--out')
    ap.add_argument('--accept', action='store_true')
    a = ap.parse_args()
    G = a.github
    GUIDE = os.path.join(G, 'beg-evaluation/stat-tools/instructor-guides/BEG4_Excel_Instructor_Guide.html')
    g = open(GUIDE, encoding='utf-8').read()
    routes = json.load(open(os.path.join(REF, 'excel_routes.json'), encoding='utf-8'))['operations']
    where = json.load(open(os.path.join(REF, 'excel_where_used.json'), encoding='utf-8'))['routes']
    beg4 = [o for o in routes if o['beg4_chapters'] and o['ff_cards']]

    state = {o['operation']: {'cards': o['ff_cards'], 'routes': o['key_routes'], 'status': o['status']}
             for o in beg4}
    if a.accept:
        json.dump({'accepted': datetime.date.today().isoformat(), 'operations': state},
                  open(SNAP, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print('snapshot saved:', len(state), 'operations')
        return

    rows = guide_rows(g)
    L = ['# Excel instructor guide audit (%s)' % datetime.date.today().isoformat(), '',
         'Guide: `%s`. Report only; the guide is changed only after Hala approves the fix list.' % GUIDE, '']
    n_find = 0

    # 1-3. coverage, cards, functions
    named = {}   # normalized card -> rows
    one_per_chapter = set()
    for r in rows:
        if r['card'].lower().startswith('one card for each'):
            one_per_chapter |= chapters_of(r['section'])
            continue
        for c in re.split(r';|/(?= )', r['card']):
            if c.strip():
                named.setdefault(norm(c), []).append(r)
    missing, unlisted = [], []
    for o in beg4:
        cards = [norm(c) for c in o['ff_cards']] + [norm(o['operation'])]
        hit = [r for c in cards for r in named.get(c, [])] or [
            r for c in cards for k, rs in named.items() if k and (c.startswith(k) or k.startswith(c)) for r in rs]
        if not hit:
            if not set(o['beg4_chapters']) & one_per_chapter:
                missing.append(o)
            continue
        listed = ' '.join(r['excel'] + ' ' + r['diff'] for r in hit)
        for f in o['key_routes']:
            if ': ' in f and not f.startswith('ToolPak: '):
                continue
            if f.startswith('ToolPak: '):
                dlg = f.split(': ', 1)[1]
                if dlg in listed or ('ToolPak ' + dlg.split(':')[0]) in listed:
                    continue
                unlisted.append((o['operation'], hit[0]['section'], f))
                continue
            if not re.search(r'(?<![A-Z.])' + re.escape(f) + r'(?![A-Z0-9.])', listed):
                unlisted.append((o['operation'], hit[0]['section'], f))
    ff_cards = {norm(c) for o in routes for c in o['ff_cards']} | {norm(o['operation']) for o in routes}
    stale_cards = sorted({(r['section'], c.strip()) for r in rows for c in re.split(r';', r['card'])
                          if c.strip() and not c.lower().startswith('one card')
                          and not any(norm(c) == k or k.startswith(norm(c)) for k in ff_cards)})
    taught = {k for k, v in where.items() if v['ot'] or v['qb'] or v['ff']}
    # the Finder row's Excel syntax line (DATA syn.xl, e.g. =SLOPE(y, x)) also teaches a function
    ff = open(os.path.join(G, 'beg-evaluation/stat-tools/BEG_Function_Finder.html'), encoding='utf-8').read()
    m = re.search(r'var\s+DATA\s*=\s*', ff)
    for op in json.JSONDecoder().raw_decode(ff, m.end())[0]:
        taught |= set(re.findall(r'([A-Z][A-Z0-9.]*)\(', (op.get('syn') or {}).get('xl') or ''))
    stale_fns = []
    for r in rows:
        for f in re.findall(r'\b[A-Z][A-Z0-9]*(?:\.[A-Z0-9]+)*\b', r['excel']):
            if len(f) >= 3 and f not in taught and f not in ('LET',) + ('ROUNDUP',) and f.upper() == f:
                if f not in where:
                    stale_fns.append((r['section'], f))

    L += ['## 1. Operations missing from "Functions and differences by section" (%d)' % len(missing), '']
    L += ['- %s (ch %s): card %s, routes %s' % (o['operation'], ','.join(map(str, o['beg4_chapters'])),
          '; '.join(o['ff_cards']), ', '.join(o['key_routes']) or 'table route') for o in missing] or ['- none']
    L += ['', '## 2. Routes an operation\'s card uses that its guide row does not name (%d, advisory: the guide names the main route, not every helper)' % len(unlisted), '']
    L += ['- %s (%s): %s' % u for u in unlisted] or ['- none']
    L += ['', '## 2b. Functions the guide names that no OT panel, QB question or Finder card uses (%d)' % len(stale_fns), '']
    L += ['- %s: %s' % s for s in stale_fns] or ['- none']
    L += ['', '## 3. Cards the guide names that the Technology Instructions do not have (%d)' % len(stale_cards), '']
    L += ['- %s: %s' % s for s in stale_cards] or ['- none']
    n_find += len(missing) + len(stale_fns) + len(stale_cards)

    # 4. sources
    spec = importlib.util.spec_from_file_location('tool_docs', os.path.join(
        G, 'beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build/tool_docs.py'))
    td = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td)
    def page(u):
        # Microsoft serves one page under several URL forms; compare the page name only
        last = u.split('#')[0].split('?')[0].rstrip('/').rsplit('/', 1)[-1].lower()
        return re.sub(r'-[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$', '', last)
    known = {page(v.get('url', '')) for v in td.DOCS.values() if 'microsoft' in (v.get('url') or '')}
    known |= {page(u) for v in where.values() for u in v['microsoft']}
    i = g.find('id="sources"')
    links = re.findall(r'href="(https://support\.microsoft\.com[^"]+)"', g[i:])
    unknown = [u for u in links if page(u) not in known]
    L += ['', '## 4. Microsoft links in Sources with no quoted source in tool_docs.py (%d of %d)' % (len(unknown), len(links)), '']
    L += ['- ' + u for u in unknown] or ['- none']
    n_find += len(unknown)

    # 5. versions
    vers = []
    for m in re.finditer(r'<(td|p|li)[^>]*>(.*?)</\1>', g, re.S):
        cell = plain(m.group(2))
        if re.search(r'Excel (?:20\d\d|for the web)', cell) and cell not in vers:
            vers.append(cell)
    L += ['', '## 5. Text naming an Excel version other than Microsoft 365 (%d, advisory)' % len(vers), '',
          'Hawkes uses Microsoft 365 Excel only (Hala 2026-12-05). The approved 1.3.3 note "TAKE needs '
          'Excel 2024 or later, or Microsoft 365" stays unless Hala says otherwise.', '']
    L += ['- ' + v.strip() for v in vers] or ['- none']

    # 6. changes section: only instructor-facing changes after the guide's release (Hala 2026-12-06)
    has = 'id="changes-and-updates"' in g
    rel_p = os.path.join(REF, 'guide_release.json')
    released = json.load(open(rel_p, encoding='utf-8')).get('released') if os.path.exists(rel_p) else None
    i = g.find('id="changes-and-updates"')
    j = g.find('</section>', i) if i > 0 else -1
    rows6 = [plain(x) for x in re.findall(r'<tr><td>(.*?)</tr>', g[i:j], re.S)] if i > 0 else []
    # the first row (oldest, so last in a newest-first table) names the Excel version the guide is
    # written for; it must match the version on record (tool_manifest current xl)
    base = [x for x in rows6 if 'Microsoft 365 Excel, Version' in x]
    entries = len(rows6) - len(base)
    L += ['', '## 6. "Changes and updates" section', '']
    man = json.load(open(os.path.join(G, 'beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build/tool_manifest.json'),
                         encoding='utf-8')).get('current', {}).get('xl')
    if has and not base:
        L.append('- **no version row**: the first row names the Excel version the guide is written for (%s)' % man)
        n_find += 1
    elif has and man and man not in base[-1]:
        L.append('- **version row says "%s" but Excel on record is %s**: before release, update the row; '
                 'after release, add an entry for what the update changed' % (base[-1], man))
        n_find += 1
    if not has:
        L.append('- **missing** (the guide always has it; Hala 2026-12-06)')
        n_find += 1
    elif not released:
        L.append('- present; guide not released yet (references/guide_release.json), so no entries%s' % (
            '' if not entries else ' -- **%d entries: remove them; pre-release edits go only in '
            'references/guide_changes.md**' % entries))
        n_find += 1 if entries else 0
    else:
        L.append('- present, released %s, %d entries (instructor-facing changes since release only)' % (released, entries))

    # 7. since the last approved guide update
    L += ['', '## 7. Route changes since the last approved guide update', '']
    if os.path.exists(SNAP):
        old = json.load(open(SNAP, encoding='utf-8'))
        o2 = old['operations']
        add = [k for k in state if k not in o2]
        gone = [k for k in o2 if k not in state]
        chg = [k for k in state if k in o2 and (state[k]['cards'] != o2[k]['cards'] or state[k]['routes'] != o2[k]['routes'])]
        L += ['Snapshot: %s.' % old['accepted'], '']
        L += ['- new operation: ' + k for k in add] + ['- removed: ' + k for k in gone] + [
              '- changed: %s (routes %s -> %s)' % (k, ', '.join(o2[k]['routes']), ', '.join(state[k]['routes'])) for k in chg] or ['- none']
        n_find += len(add) + len(gone) + len(chg)
    else:
        L.append('- no snapshot yet: run `audit_excel_guide.py --accept` after the next approved guide update.')

    L += ['', '**Findings: %d** (sections 1, 2b, 3, 4, 6, 7; sections 2 and 5 are advisory).' % n_find, '',
          'Next: write the fix list (exact new rows and cells), show it to Hala, apply only what she '
          'approves to the HTML, print the PDF (Edge headless `--print-to-pdf --no-pdf-header-footer`), '
          'log the edit in references/guide_changes.md (internal production log), then `--accept`. '
          'After release only, an instructor-facing change also gets one "Changes and updates" line in the guide.']
    out = '\n'.join(L) + '\n'
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(out)
    sys.stdout.reconfigure(encoding='utf-8')
    print(out)


if __name__ == '__main__':
    main()
