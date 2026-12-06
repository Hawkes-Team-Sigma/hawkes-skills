"""Audit the SPSS instructor guide against the SPSS route list.

  python audit_spss_guide.py [--out report.md]    # report only, never edits the guide
  python audit_spss_guide.py --accept             # after an approved guide update: save the route
                                                    # state the guide now reflects

Guide: beg-evaluation/stat-tools/instructor-guides/BEG4_SPSS_Instructor_Guide.html (+ its PDF).
Reads references/spss_routes.json and spss_where_used.json (run build_spss_routes.py first) and
OT _build/tool_docs.py + tool_manifest.json. Checks:
  1. coverage    every Beginning Statistics operation with a SPSS card is in "Functions and
                 differences by section"
  2. routes      routes an operation's card uses that its guide row does not name (advisory)
  2b. stale      routes (dialogs, menus) the guide names that no OT panel, QB question or FF card uses
  3. cards       every card the guide names exists in the Technology Instructions (Function Finder)
  4. sources     every IBM link in Sources is quoted in tool_docs.py
  5. versions    text naming a SPSS version or month (advisory)
  6. changes     the "Changes and updates" section exists, has the start row, and has a row for every
                 logged SPSS release that touches our routes
  7. since       route changes since the last approved guide update (references/guide_snapshot.json)
"""
import argparse, datetime, html, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))
SNAP = os.path.join(REF, 'guide_snapshot.json')
# words the guide uses for a route, where they differ from the route name
WORDS = {}


def route_words(route):
    """What a guide cell writes for a route: a function or command by its name; a dialog by its menu
    path, where the guide may write Compare Means and Proportions, Scatter/Dot > Simple Dot and the like."""
    if ': ' in route:
        return route.split(': ', 1)[1]
    return route


def plain(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def norm(card):
    return re.sub(r'\s+', ' ', re.sub(r'\([^)]*\)', '', card)).strip().lower()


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


def card_names(cell):
    parts = [c.strip() for c in cell.split(';') if c.strip()]
    pre = parts[0].split(': ', 1)[0] + ': ' if parts and ': ' in parts[0] else ''
    return [parts[0]] + [c if (': ' in c or not pre) else pre + c for c in parts[1:]] if parts else []


def guide_words(route, text):
    """Does a guide cell name this route? Paths match with any spacing around '>'."""
    t = re.sub(r'\s*(?:>|›|&gt;)\s*', ' > ', text)
    w = WORDS.get(route) or route_words(route)
    if not re.match(r'\w', w):
        return w in t
    return re.search(r'(?<![\w])' + re.escape(w) + r'(?![\w])', t, re.I) is not None


def article_of(u):
    """An IBM Docs page is its topic, whatever version the link names (30.0.0, 32.0.0, cd)."""
    u = (u or '').split('#')[0].replace('https://', 'http://').rstrip('/').lower()
    m = re.search(r'ibm\.com/docs/en/spss-statistics/[^?]*\?topic=(.+)$', u)
    return 'ibm:' + m.group(1) if m else u


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--github', default=r'C:/Users/hassaf/GitHub')
    ap.add_argument('--out')
    ap.add_argument('--accept', action='store_true')
    a = ap.parse_args()
    G = a.github
    BUILD = os.path.join(G, 'beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build')
    GUIDE = os.path.join(G, 'beg-evaluation/stat-tools/instructor-guides/BEG4_SPSS_Instructor_Guide.html')
    g = open(GUIDE, encoding='utf-8').read()
    routes = json.load(open(os.path.join(REF, 'spss_routes.json'), encoding='utf-8'))['operations']
    where = json.load(open(os.path.join(REF, 'spss_where_used.json'), encoding='utf-8'))['routes']
    beg4 = [o for o in routes if o['beg4_chapters'] and o['ff_cards']]
    state = {o['operation']: {'cards': o['ff_cards'], 'routes': o['key_routes'], 'status': o['status']} for o in beg4}
    if a.accept:
        json.dump({'accepted': datetime.date.today().isoformat(), 'operations': state},
                  open(SNAP, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        print('snapshot saved:', len(state), 'operations')
        return

    rows = guide_rows(g)
    L = ['# SPSS instructor guide audit (%s)' % datetime.date.today().isoformat(), '',
         'Guide: `%s`. Report only; the guide is changed only after Hala approves the fix list.' % GUIDE, '']
    n_find = 0
    named = {}
    for r in rows:
        for c in card_names(r['card']):
            named.setdefault(norm(c), []).append(r)
            named.setdefault(norm(c.split(': ', 1)[-1]), []).append(r)
    missing, unlisted = [], []
    for o in beg4:
        cards = [norm(c) for c in o['ff_cards']] + [norm(o['operation'])]
        hit = [r for c in cards for r in named.get(c, [])] or [
            r for c in cards for k, rs in named.items() if k and (c.startswith(k) or k.startswith(c)) for r in rs]
        if not hit:
            missing.append(o)
            continue
        listed = ' '.join(r['tool'] + ' ' + r['diff'] for r in hit)
        for f in o['key_routes']:
            if not guide_words(f, listed):
                unlisted.append((o['operation'], hit[0]['section'], f))
    t = open(os.path.join(G, 'beg-evaluation/stat-tools/BEG_Function_Finder.html'), encoding='utf-8').read()
    m = re.search(r'(?:const|var|let)\s+STEPS\s*=\s*', t)
    all_rg = json.JSONDecoder().raw_decode(t, m.end())[0].get('sp', {})
    ff_cards = {norm(c) for c in all_rg} | {norm(o['operation']) for o in routes}
    stale_cards = sorted({(r['section'], c) for r in rows for c in card_names(r['card'])
                          if not any(norm(c) == k or k.startswith(norm(c)) for k in ff_cards)})
    import importlib.util as _iu
    _sp = _iu.spec_from_file_location('build_spss_routes', os.path.join(HERE, 'build_spss_routes.py'))
    _b = _iu.module_from_spec(_sp)
    _sp.loader.exec_module(_b)
    stale = []
    for r in rows:
        for route in _b.CATALOG:
            used = where.get(route, {})
            if guide_words(route, r['tool']) and not (used.get('ot') or used.get('qb') or used.get('ff')):
                if (r['section'], route) not in stale:
                    stale.append((r['section'], route))
    L += ['## 1. Operations missing from "Functions and differences by section" (%d)' % len(missing), '']
    L += ['- %s (ch %s): card %s, routes %s' % (o['operation'], ','.join(map(str, o['beg4_chapters'])),
          '; '.join(o['ff_cards']), ', '.join(o['key_routes']) or '-') for o in missing] or ['- none']
    L += ['', '## 2. Routes an operation\'s card uses that its guide row does not name (%d, advisory)' % len(unlisted), '']
    L += ['- %s (%s): %s' % u for u in unlisted] or ['- none']
    L += ['', '## 2b. Routes the guide names that no OT panel, QB question or Finder card uses (%d)' % len(stale), '']
    L += ['- %s: %s' % s for s in stale] or ['- none']
    L += ['', '## 3. Cards the guide names that the Technology Instructions do not have (%d)' % len(stale_cards), '']
    L += ['- %s: %s' % s for s in stale_cards] or ['- none']
    n_find += len(missing) + len(stale) + len(stale_cards)

    spec = importlib.util.spec_from_file_location('tool_docs', os.path.join(BUILD, 'tool_docs.py'))
    td = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(td)
    known = {article_of(v.get('url')) for k, v in td.DOCS.items() if k.startswith('spss') and v.get('url')}
    i = g.find('id="sources"')
    links = [u for u in re.findall(r'href="(https?://[^"]+)"', g[i:]) if ('ibm.com' in u or 'IBMPredictiveAnalytics' in u)]
    unknown = [u for u in links if article_of(u) not in known]
    L += ['', '## 4. SPSS guide links in Sources with no quoted source in tool_docs.py (%d of %d)' % (len(unknown), len(links)), '']
    L += ['- ' + u for u in unknown] or ['- none']
    n_find += len(unknown)

    vers = []
    for m in re.finditer(r'<(td|p|li)[^>]*>(.*?)</\1>', g, re.S):
        cell = plain(m.group(2))
        if re.search(r'(?i)\bversion\b|as of \w+ \d{4}', cell) and cell not in vers:
            vers.append(cell)
    L += ['', '## 5. Text naming a SPSS version or month (%d, advisory)' % len(vers), '']
    L += ['- ' + v[:200] for v in vers] or ['- none']

    i = g.find('id="changes-and-updates"')
    j = g.find('</section>', i) if i > 0 else -1
    rows6 = [plain(x) for x in re.findall(r'<tr><td>(.*?)</tr>', g[i:j], re.S)] if i > 0 else []
    base = [x for x in rows6 if re.search(r'SPSS.*the version the steps', x)]
    L += ['', '## 6. "Changes and updates" section', '']
    manifest = json.load(open(os.path.join(BUILD, 'tool_manifest.json'), encoding='utf-8'))
    touching = [r for r in manifest.get('releases', {}).get('sp', []) if r.get('affects') not in (None, '', '(?!x)x')]
    if i < 0:
        L.append('- **missing** (the guide always has it)')
        n_find += 1
    elif not base:
        L.append('- **no start row**: the oldest row names the SPSS version the steps were first made with')
        n_find += 1
    else:
        L.append('- present: start row "%s", %d update rows' % (base[-1][:90], len(rows6) - len(base)))
    for r in touching:
        if not any(r.get('date', '')[:7] in x or r['version'] in x for x in rows6):
            L.append('- **no row for SPSS %s (%s)**: %s' % (r['version'], r['date'], r['changes'][:120]))
            n_find += 1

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
        L.append('- no snapshot yet: run `audit_spss_guide.py --accept` after the next approved guide update.')

    L += ['', '**Findings: %d** (sections 1, 2b, 3, 4, 6, 7; sections 2 and 5 are advisory).' % n_find, '',
          'Next: write the fix list (exact new rows and cells), show it to Hala, apply only what she '
          'approves to the HTML, print the PDF (Edge headless `--print-to-pdf --no-pdf-header-footer`), '
          'log the edit in references/guide_changes.md (internal production log), then `--accept`. '
          'A SPSS change that altered steps, results or grading also gets one "Changes and updates" row.']
    out = '\n'.join(L) + '\n'
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(out)
    sys.stdout.reconfigure(encoding='utf-8')
    print(out)


if __name__ == '__main__':
    main()
