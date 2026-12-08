"""BUILD the TI-84 instructor guide's "Functions and differences by section" tables from the skill.

  python build_ti84_guide_rows.py --seed     # one time: copy today's rows into references/guide_rows.json
  python build_ti84_guide_rows.py --check    # exit 1 if the guide's tables differ from what the skill builds
  python build_ti84_guide_rows.py --write    # rewrite the tables in the guide, then run the evidence gate

Why (Hala 2026-12-07): the guide was hand-written; the expert must be its source. The guide shows only
what it showed before (section, card, TI-84 route, difference). The evidence is internal and stays here:
  references/guide_rows.json      the rows: chapter, section, cards, the TI-84 cell (layout only)
  references/guide_evidence.json  the difference cells, each with its approved evidence
  references/ti84_routes.json     every route a row's cards teach (gate G1/G2)
A difference is printed only when guide_evidence.json has an APPROVED entry for that row; a row's
difference cannot be typed into the guide by hand. --write restores the old guide if the gate fails.
"""
import html, importlib.util, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.normpath(os.path.join(HERE, '..', 'references'))
G = r'C:/Users/hassaf/GitHub'
GUIDE = os.path.join(G, 'beg-evaluation/stat-tools/instructor-guides/BEG4_TI-84_Instructor_Guide.html')
ROWS = os.path.join(REF, 'guide_rows.json')
EVID = os.path.join(REF, 'guide_evidence.json')
HEAD = ('<div class="tw"><table><thead><tr><th scope="col">Section</th><th scope="col">Technology Instructions card'
        '</th><th scope="col">TI-84</th><th scope="col">Difference from the textbook</th></tr></thead><tbody>')

sp = importlib.util.spec_from_file_location('audit_ti84_guide', os.path.join(HERE, 'audit_ti84_guide.py'))
A = importlib.util.module_from_spec(sp)
sp.loader.exec_module(A)


def span(g):
    i = g.index('id="functions-and-differences-by-section"')
    a = g.index('<h3', i)
    b = g.index('</section>', a)
    return a, b


def seed():
    """Copy today's rows into guide_rows.json and each difference cell's HTML into its evidence entry,
    keeping the guide's own markup (italic k, entities) so a rebuild is byte-identical."""
    g = open(GUIDE, encoding='utf-8').read()
    a, b = span(g)
    evid_doc = json.load(open(EVID, encoding='utf-8'))
    evid = evid_doc['rows']
    out = []
    for m in re.finditer(r'<h3 id="([^"]+)">(.*?)</h3>|<tr><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>',
                         g[a:b], re.S):
        if m.group(1):
            out.append({'chapter_id': m.group(1), 'chapter_html': m.group(2), 'rows': []})
            continue
        sec, cards, tool, diff = (html.unescape(A.plain(x)) for x in m.group(3, 4, 5, 6))
        out[-1]['rows'].append({'section_html': m.group(3), 'cards_html': m.group(4), 'tool_html': m.group(5)})
        if diff:
            hit = [e for e in evid if e['cell'] == 'diff' and e['section'] == sec and A.plain(e['card']) == A.plain(cards)]
            if len(hit) != 1:
                sys.exit('no single evidence entry for %s %s' % (sec, cards))
            hit[0]['html'] = m.group(6)
    json.dump({'about': 'Layout of the TI-84 guide table: chapter headings, rows, cards and the TI-84 cell, as HTML. '
                        'Differences come from guide_evidence.json (approved entries only; html = the cell as printed). '
                        'Seeded 2026-12-07 from the guide Hala approved that day.', 'chapters': out},
              open(ROWS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(evid_doc, open(EVID, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('seeded %d chapters, %d rows' % (len(out), sum(len(c['rows']) for c in out)))


def esc(t):
    return html.escape(t, quote=False)


def build():
    spec = json.load(open(ROWS, encoding='utf-8'))['chapters']
    evid = json.load(open(EVID, encoding='utf-8'))['rows']
    used, parts = set(), []
    for ch in spec:
        parts.append('<h3 id="%s">%s</h3>\n' % (ch['chapter_id'], ch['chapter_html']))
        body = []
        for r in ch['rows']:
            sec, cards = html.unescape(A.plain(r['section_html'])), html.unescape(A.plain(r['cards_html']))
            hit = [k for k, e in enumerate(evid) if e['cell'] == 'diff' and e['section'] == sec
                   and A.plain(e['card']) == A.plain(cards) and e.get('approved') and e.get('action', 'keep') == 'keep']
            if len(hit) > 1:
                sys.exit('two approved differences for %s %s' % (sec, cards))
            diff = (evid[hit[0]].get('html') or esc(evid[hit[0]]['text'])) if hit else ''
            used.update(hit)
            body.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                        % (r['section_html'], r['cards_html'], r['tool_html'], diff))
        parts.append(HEAD + ''.join(body) + '</tbody></table></div>\n')
    orphan = [e for k, e in enumerate(evid) if e['cell'] == 'diff' and e.get('approved') and k not in used]
    for e in orphan:
        print('WARN approved difference with no row: %s %s' % (e['section'], e['card']))
    return ''.join(parts)


def rows_of(fragment):
    return [(r['section'], r['card'], r['tool'], r['diff'])
            for r in A.guide_rows('<h2 id="functions-and-differences-by-section">' + fragment)]


def main():
    arg = (sys.argv[1:] or ['--check'])[0]
    if arg == '--seed':
        return seed()
    g = open(GUIDE, encoding='utf-8', newline='').read()
    a, b = span(g)
    new = build()
    if '\r\n' in g[a:b]:   # keep the guide's line endings
        new = new.replace('\n', '\r\n')
    old_rows, new_rows = rows_of(g[a:b]), rows_of(new)
    diffs = [(o, n) for o, n in zip(old_rows, new_rows) if o != n]
    if len(old_rows) != len(new_rows):
        print('row count: guide %d, built %d' % (len(old_rows), len(new_rows)))
    for o, n in diffs:
        print('DIFFERS\n  guide: %s\n  built: %s' % (' | '.join(o), ' | '.join(n)))
    same = not diffs and len(old_rows) == len(new_rows)
    if arg == '--check':
        print('guide table matches the skill' if same else 'guide table differs from the skill')
        exact = g[a:b] == new
        print('byte-identical' if exact else 'same text, different markup')
        sys.exit(0 if same and exact else 1)
    if arg == '--write':
        open(GUIDE, 'w', encoding='utf-8', newline='').write(g[:a] + new + g[b:])
        r = subprocess.run([sys.executable, os.path.join(HERE, 'gate_ti84_guide.py')])
        if r.returncode:
            open(GUIDE, 'w', encoding='utf-8', newline='').write(g)
            sys.exit('gate failed: guide restored')
        print('guide table written from the skill; gate PASS')


if __name__ == '__main__':
    main()
