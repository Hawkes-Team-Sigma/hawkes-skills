"""Audit the Minitab instructor guide against the Minitab route list (Hala 2026-12-06).

  python audit_minitab_guide.py [--out report.md]    # report only, never edits the guide
  python audit_minitab_guide.py --accept             # after an approved guide update: save the
                                                     # route state the guide now reflects

Guide: beg-evaluation/stat-tools/instructor-guides/BEG4_Minitab_Instructor_Guide.html (+ its PDF).
Reads references/minitab_routes.json and minitab_where_used.json (run build_minitab_routes.py
first) and OT _build/tool_docs.py + tool_manifest.json. Checks:
  1. coverage    every Beginning Statistics operation with a Minitab card is in "Functions and
                 differences by section" (by card name, or a chapter row "One card for each ...")
  2. routes      dialogs an operation's card uses that its guide row does not name (advisory)
  2b. stale      dialogs or functions the guide names that no OT panel, QB question or FF card uses
  3. cards       every card the guide names exists in the Technology Instructions (Function Finder)
  4. sources     every Minitab Support link in Sources is quoted in tool_docs.py or on a Finder card
  5. versions    text naming a Minitab desktop version or release (advisory: the Web App is the tool)
  6. changes     the "Changes and updates" section exists, has the start-version row, and has a row
                 for every logged Minitab release that touches our routes
  7. since       route changes since the last approved guide update (references/guide_snapshot.json)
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


def leaf(route):
    """The name a guide uses for a route: the dialog (2-Sample t), the function (PERCENTILE),
    Graph Builder, TwoZTest.mac."""
    if route.startswith('Graph > Graph Builder'):
        return 'Graph Builder'
    if ': ' in route:
        return route.split(': ', 1)[1]
    return route.split(' > ')[-1]


def guide_rows(g):
    i = g.find('id="functions-and-differences-by-section"')
    ends = [k for k in (g.find('id="changes-and-updates"', i), g.find('id="sources"', i)) if k > 0]
    j = min(ends) if ends else len(g)
    rows, chap = [], None
    for m in re.finditer(r'<h3[^>]*>(.*?)</h3>|<tr>(.*?)</tr>', g[i:j], re.S):
        if m.group(1) is not None:
            chap = plain(m.group(1))
            continue
        cells = [plain(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', m.group(2), re.S)]
        if len(cells) >= 3:
            rows.append({'chapter': chap, 'section': cells[0], 'card': cells[1], 'tool': cells[2],
                         'diff': cells[3] if len(cells) > 3 else ''})
    return rows


def chapters_of(section):
    return {int(x) for x in re.findall(r'(\d+)\.\d+', section)}


def names_in(listed, route):
    nm = re.sub(r'\s*\([^)]*\)', '', leaf(route).replace('.mac', ''))
    if route.startswith('Calc: '):
        return re.search(r'(?<![A-Z])' + re.escape(nm) + r'(?![A-Z])', listed) is not None
    if route == 'Stat > Tables > Tally Individual Variables':
        nm = 'Tally'
    return re.search(r'(?<![A-Za-z0-9])' + re.escape(nm) + r'(?![A-Za-z0-9])', listed, re.I) is not None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--github', default=r'C:/Users/hassaf/GitHub')
    ap.add_argument('--out')
    ap.add_argument('--accept', action='store_true')
    a = ap.parse_args()
    G = a.github
    BUILD = os.path.join(G, 'beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build')
    GUIDE = os.path.join(G, 'beg-evaluation/stat-tools/instructor-guides/BEG4_Minitab_Instructor_Guide.html')
    g = open(GUIDE, encoding='utf-8').read()
    routes = json.load(open(os.path.join(REF, 'minitab_routes.json'), encoding='utf-8'))['operations']
    where = json.load(open(os.path.join(REF, 'minitab_where_used.json'), encoding='utf-8'))['routes']
    beg4 = [o for o in routes if o['beg4_chapters'] and o['ff_cards']]

    state = {o['operation']: {'cards': o['ff_cards'], 'routes': o['key_routes'], 'status': o['status']}
             for o in beg4}
    if a.accept:
        json.dump({'accepted': datetime.date.today().isoformat(), 'operations': state},
                  open(SNAP, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print('snapshot saved:', len(state), 'operations')
        return

    rows = guide_rows(g)
    L = ['# Minitab instructor guide audit (%s)' % datetime.date.today().isoformat(), '',
         'Guide: `%s`. Report only; the guide is changed only after Hala approves the fix list.' % GUIDE, '']
    n_find = 0

    # 1-3. coverage, routes, cards
    named, one_per_chapter = {}, set()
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
        listed = ' '.join(r['tool'] + ' ' + r['diff'] for r in hit)
        for f in o['key_routes']:
            if not names_in(listed, f):
                unlisted.append((o['operation'], hit[0]['section'], f))
    ff_cards = {norm(c) for o in routes for c in o['ff_cards']} | {norm(o['operation']) for o in routes}
    stale_cards = sorted({(r['section'], c.strip()) for r in rows for c in re.split(r';', r['card'])
                          if c.strip() and not c.lower().startswith('one card')
                          and not any(norm(c) == k or k.startswith(norm(c)) for k in ff_cards)})
    taught = [k for k, v in where.items() if v['ot'] or v['qb'] or v['ff']]
    stale = []
    for r in rows:
        for item in re.split(r';| with ', r['tool']):
            item = item.strip()
            if not item or item.lower() in ('graph menu',):
                continue
            # "Calc > Calculator: PERCENTILE", "Calculator: FACTORIAL", "Tally: cumulative percent"
            head, _, fn = item.partition(': ')
            parts = [head.split(' > ')[-1].strip()]
            if fn and head.split(' > ')[-1].strip() in ('Calculator',):
                parts += [x.strip() for x in fn.split(',')]
            for p in parts:
                p = re.sub(r'\s+macro$', '', p)
                if p in ('Calculator', 'Probability Distributions', 'Graph'):
                    continue
                if not any(names_in(p, k) or leaf(k).lower().startswith(p.lower()) for k in taught):
                    stale.append((r['section'], p))
    L += ['## 1. Operations missing from "Functions and differences by section" (%d)' % len(missing), '']
    L += ['- %s (ch %s): card %s, routes %s' % (o['operation'], ','.join(map(str, o['beg4_chapters'])),
          '; '.join(o['ff_cards']), '; '.join(o['key_routes']) or '-') for o in missing] or ['- none']
    L += ['', '## 2. Dialogs an operation\'s card uses that its guide row does not name (%d, advisory: the guide names the main route, not every helper)' % len(unlisted), '']
    L += ['- %s (%s): %s' % u for u in unlisted] or ['- none']
    L += ['', '## 2b. Dialogs or functions the guide names that no OT panel, QB question or Finder card uses (%d)' % len(stale), '']
    L += ['- %s: %s' % s for s in stale] or ['- none']
    L += ['', '## 3. Cards the guide names that the Technology Instructions do not have (%d)' % len(stale_cards), '']
    L += ['- %s: %s' % s for s in stale_cards] or ['- none']
    n_find += len(missing) + len(stale) + len(stale_cards)

    # 4. sources
    spec = importlib.util.spec_from_file_location('tool_docs', os.path.join(BUILD, 'tool_docs.py'))
    td = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td)

    def page(u):
        u = u.split('#')[0].split('?')[0].rstrip('/').lower()
        return re.sub(r'^https?://support\.minitab\.com/(?:en-us/)?', '', u)
    known = {page(v.get('url') or '') for v in td.DOCS.values() if 'minitab' in (v.get('url') or '')}
    known |= {page(u) for v in where.values() for u in v['minitab_support']}
    i = g.find('id="sources"')
    links = re.findall(r'href="(https://support\.minitab\.com[^"]+)"', g[i:])
    unknown = [u for u in links if page(u) not in known]
    L += ['', '## 4. Minitab Support links in Sources with no quoted source in tool_docs.py (%d of %d)' % (len(unknown), len(links)), '']
    L += ['- ' + u for u in unknown] or ['- none']
    n_find += len(unknown)

    # 5. versions
    vers = []
    for m in re.finditer(r'<(td|p|li)[^>]*>(.*?)</\1>', g, re.S):
        cell = plain(m.group(2))
        if re.search(r'Minitab (?:\d\d(?:\.\d+)?|Desktop|Statistical Software)\b|desktop', cell) and cell not in vers:
            vers.append(cell)
    L += ['', '## 5. Text naming a Minitab version or the desktop product (%d, advisory)' % len(vers), '',
          'Students use the Minitab Web App. A version is named only where a release changed what we '
          'teach (the 22.6 Welch df note in Requirements and its Changes row).', '']
    L += ['- ' + v.strip()[:200] for v in vers] or ['- none']

    # 6. changes section: start row + one row per release that changed what we teach (Hala 2026-12-06)
    i = g.find('id="changes-and-updates"')
    j = g.find('</section>', i) if i > 0 else -1
    rows6 = [plain(x) for x in re.findall(r'<tr><td>(.*?)</tr>', g[i:j], re.S)] if i > 0 else []
    base = [x for x in rows6 if re.search(r'Minitab \d+(?:\.\d+)*: the version the steps', x)]
    L += ['', '## 6. "Changes and updates" section', '']
    manifest = json.load(open(os.path.join(BUILD, 'tool_manifest.json'), encoding='utf-8'))
    touching = [r for r in manifest.get('releases', {}).get('mt', []) if r.get('affects') not in (None, '', '(?!x)x')]
    if i < 0:
        L.append('- **missing** (the guide always has it; Hala 2026-12-06)')
        n_find += 1
    elif not base:
        L.append('- **no start row**: the oldest row names the Minitab version the steps and screenshots were first made with')
        n_find += 1
    else:
        L.append('- present: start row "%s", %d update rows' % (base[-1][:90], len(rows6) - len(base)))
    for r in touching:
        short = '.'.join(r['version'].split('.')[:2])
        if not any(re.search(r'Minitab ' + re.escape(short) + r'\b', x) for x in rows6):
            L.append('- **no row for Minitab %s (%s)**: %s' % (r['version'], r['date'], r['changes'][:120]))
            n_find += 1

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
              '- changed: %s (routes %s -> %s)' % (k, '; '.join(o2[k]['routes']), '; '.join(state[k]['routes'])) for k in chg] or ['- none']
        n_find += len(add) + len(gone) + len(chg)
    else:
        L.append('- no snapshot yet: run `audit_minitab_guide.py --accept` after the next approved guide update.')

    L += ['', '**Findings: %d** (sections 1, 2b, 3, 4, 6, 7; sections 2 and 5 are advisory).' % n_find, '',
          'Next: write the fix list (exact new rows and cells), show it to Hala, apply only what she '
          'approves to the HTML, print the PDF (Edge headless `--print-to-pdf --no-pdf-header-footer`), '
          'log the edit in references/guide_changes.md (internal production log), then `--accept`. '
          'A Minitab release that changed steps, results or grading also gets one "Changes and updates" row.']
    out = '\n'.join(L) + '\n'
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(out)
    sys.stdout.reconfigure(encoding='utf-8')
    print(out)


if __name__ == '__main__':
    main()
