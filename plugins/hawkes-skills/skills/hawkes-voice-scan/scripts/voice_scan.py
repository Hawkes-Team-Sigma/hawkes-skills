"""Final voice scan: compare BEG4 text with the authors' own text (the BEG3 chapters).

  python voice_scan.py baseline                          rebuild the book baseline from the chapter PDFs
  python voice_scan.py scan --chapter 11 --out <folder>  questions, thread questions, CYU, Explore, Read the Output
  python voice_scan.py scan --files <f> <f> --out <folder>   any .json (Format B), .html, .docx or .txt files

Read-only on content. Writes in <folder>: scan.json (every hit), summary.md (counts and lists),
packet_<n>.md (passages for the reader) and, with --controls, controls_key.json (never shown to the reader).

It does NOT say whether a person or an AI wrote a text; nothing can. It finds wording the authors rarely or never use.
"""
import argparse, collections, glob, hashlib, html, json, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASELINE = os.path.join(HERE, '..', 'references', 'book_baseline.json')
BOOK_GLOB = 'C:/Users/hassaf/Desktop/Book chapters/BEG3/BEG3 Chapter*.pdf'
QB = 'C:/Users/hassaf/GitHub/QB-source/BEG4/json writer'
LEARN = 'C:/Users/hassaf/GitHub/beg-evaluation/BEG/BEG4/learn-screen'

# (id, label, regex, why). "always": a written rule bans it, every hit is listed for the reader.
# "rate": the authors use it too, so it is listed only when we use it more than twice as often as the book.
PATTERNS = [
    ('dash', 'Long dash joining phrases', r'[^\W\d_][)"\u201d]? ?\u2014 ?["\u201c(]?[^\W\d_]', 'rate'),
    ('ai-word', 'Words common in AI writing',
     r"\b(delv\w+|crucial\w*|pivotal|seamless\w*|landscape(?! architect)|journey|unlock(?:s|ing)?|takeaways?|"
     r"key (?:insight|idea|point)|powerful|underscores? (?:the|that|how)|showcas\w+|nuanced?|holistic\w*|tapestry|"
     r"empower\w*|dives? in\w*|meticulous\w*|vital|leverag(?:e|es|ing) (?:the|this|your)|testament)\b", 'always'),
    ('not-but', '"Not just X but Y" contrast',
     r"\bnot (?:just|only|merely|simply)\b[^.;\n]{3,90}\bbut\b|\b(?:isn't|is not) (?:just|merely|simply)\b", 'rate'),
    ('chat', 'Chat phrases',
     r"\b(let's|here's|great (?:question|work)|nice work|you've got|worth noting|dive into|oops|awesome|"
     r"think of it (?:this way|as)|in short|put simply|the bottom line)\b", 'rate'),
    ('filler', 'Filler words', r'\b(basically|essentially|actually|simply|really|explicitly|precisely|directly)\b', 'rate'),
    ('linker', 'Stock linking words at the start of a sentence',
     r'(?:(?<=[.!?] )|^)(Moreover|Furthermore|Additionally|Ultimately|Overall|Importantly|Crucially|Notably)\b', 'rate'),
    ('idiom', 'Idioms the book does not use',
     r"\b(cherry-pick\w*|at a glance|under the hood|big picture|rule out|lands? in|drives? the|sets? off|zoom\w* in|"
     r"boils? down|hand in hand|red flags?|plugging in|calls for)\b", 'rate'),
    ('house-c11', 'Words the team rules avoid (C11: rather, sits)', r'\b(rather than|sits?)\b', 'always'),
    ('casual-term', 'Casual words in place of a book term',
     r'\b(group means?|the test rejects|spread within)\b', 'always'),
    ('bare-null', '"the null" / "the alternative" without "hypothesis"',
     r'\bthe (?:null|alternative)(?! hypothes| and alternative hypothes| or alternative hypothes)\b', 'rate'),
    ('caps', 'All-caps emphasis (C11)',
     r'\b(IS|ARE|NOT|DOES|DO|NO|ALL|ONLY|MUST|BOTH|NEVER|ALWAYS|EXCEPT|SAME|DECREASE|INCREASE|LESS|MORE|CANNOT|WITHIN|BETWEEN|EQUAL)\b', 'always'),
]
RX = [(i, l, re.compile(p, re.M if i in ('linker', 'caps') else re.I | re.M), k) for i, l, p, k in PATTERNS]
# Wording the house rules prescribe, or a tool prints: never a finding.
HOUSE = re.compile(r"(You may want to check your work and try again|You were asked to|The answer you submitted is incorrect|"
                   r"It appears you|You're on the right track|Both answers are accepted|Great job!|underscore|"
                   r"The table and technology may give)", re.I)


def words(t): return re.findall(r"[A-Za-z][A-Za-z']*", t)


def plain(t):
    t = re.sub(r'(?is)<(script|style|svg|annotation)\b.*?</\1>', ' ', t)
    t = re.sub(r'(?is)<math\b.*?</math>', ' # ', t)
    t = re.sub(r'(?i)<(?:br|/?(?:p|div|li|ul|ol|td|th|tr|table|h\d|button|label|option|section))\b[^>]*>', '\n', t)
    t = html.unescape(re.sub(r'<[^>]+>', '', t)).replace('\u2019', "'").replace('\u2018', "'")
    return re.sub(r' ?\n ?', '\n', re.sub(r'[ \t\xa0]+', ' ', t))


def question_units(path):
    """(place, paragraph) for one Format B question, filled with version 1's values."""
    d = json.load(open(path, encoding='utf-8-sig'))
    col = {}
    for v in d.get('variables') or []:
        rows = v.get('set') or []
        for i, cell in enumerate(rows[0] if rows else []):
            s, i = '', i + 1
            while i: i, r = divmod(i - 1, 26); s = chr(65 + r) + s
            col[v['name'], s] = str(cell)
    def fill(t):
        t = re.sub(r'@Variable\.(\w+)\[(\w+)\]', lambda m: col.get((m[1], m[2]), '#'), t)
        return plain(re.sub(r'@Expression\[\d+\]', '#', t))
    out = [('stem', fill(d.get('questionStatement') or ''))]
    for i, s in enumerate(d.get('steps') or [], 1):
        p = f"Part {i} "
        out.append((p + 'question', fill(s.get('questionStatement') or '')))
        for n, a in enumerate(s.get('answers') or [], 1):
            out += [(f'{p}choice {n}', fill(str(a.get('text') or ''))),
                    (f'{p}Explain Error {n}', fill(a.get('explainError') or ''))]
        for k, name in (('explainError', 'general error explanation'), ('hint', 'Hint'),
                        ('stepByStep', 'Step-By-Step'), ('solution', 'Solution')):
            v = s.get(k)
            out.append((p + name, fill(v if isinstance(v, str) else ' \n'.join(strings(v)))))
    # Wording that changes by version: every different long cell of the iteration table.
    for v in d.get('variables') or []:
        for cell in dict.fromkeys(str(c) for r in (v.get('set') or [])[1:] for c in r):
            if len(words(plain(cell))) >= 8: out.append(('wording of another version', fill(cell)))
    return out


def strings(o):
    if isinstance(o, str): return [o]
    if isinstance(o, dict): return [x for k, v in o.items() if k not in ('id', 'mathml') for x in strings(v)]
    if isinstance(o, list): return [x for v in o for x in strings(v)]
    return []


def js_tokens(js):
    """(kind, text, start) for strings and single characters; comments and regular expressions are skipped."""
    i, n, prev = 0, len(js), ''
    while i < n:
        c = js[i]
        if c in '"\'`':
            j = i + 1
            while j < n and js[j] != c and not (c != '`' and js[j] == '\n'): j += 2 if js[j] == '\\' else 1
            s = re.sub(r'\\u([0-9a-fA-F]{4})', lambda x: chr(int(x[1], 16)), js[i + 1:j])
            s = re.sub(r'\\x([0-9a-fA-F]{2})', lambda x: chr(int(x[1], 16)), s).replace('\\n', ' ')
            yield 's', re.sub(r'\$\{[^}]*\}', '#', re.sub(r'\\(.)', r'\1', s)); i = j + 1; prev = 's'; continue
        if js.startswith('//', i): i = js.find('\n', i); i = n if i < 0 else i; continue
        if js.startswith('/*', i): i = js.find('*/', i) + 2 or n; i = n if i < 2 else i; continue
        if c == '/' and (prev in '(,=:[!&|?{};+' or prev == ''):
            m = re.compile(r'/(?:[^/\\\[\n]|\\.|\[(?:[^\]\\\n]|\\.)*\])+/[a-z]*').match(js, i)
            if m: i = m.end(); prev = 'r'; continue
        if not c.isspace(): yield 'c', c; prev = c
        i += 1


def js_texts(js):
    """Texts as the student sees them: 'a' + x + 'b' becomes 'a # b'; a choice between short words becomes [reject/fail to reject]."""
    T = list(js_tokens(js)); out = []
    def chain(i):                                       # T[i] is a string; returns text, next index
        txt = '# ' if i and T[i - 1] == ('c', '+') else ''
        while True:
            txt += T[i][1]; i += 1
            while i < len(T) and T[i] == ('c', '+'):
                i += 1
                if i < len(T) and T[i][0] == 's': break
                depth, alts = 0, []
                while i < len(T):
                    k, v = T[i]
                    if k == 's':
                        s, i = chain(i); alts.append(s); out.append(s); continue
                    if v in '([{': depth += 1
                    elif v in ')]}':
                        if depth == 0: break
                        depth -= 1
                    elif depth == 0 and v in '+,;:?': break
                    i += 1
                w = [a for a in dict.fromkeys(plain(a).strip() for a in alts) if re.search('[a-z]{2}', a) and len(words(a)) < 9]
                txt += '[' + '/'.join(w) + ']' if len(w) > 1 else '#'
            else: return txt, i
    i = 0
    while i < len(T):
        if T[i][0] == 's': s, i = chain(i); out.append(s)
        else: i += 1
    return out


CODE = re.compile(r'[{};]\s*$|=>|===|&&|\|\||function\s*\(|\breturn\b|[a-z]\.\w+\(|\dpx\b|azurestatic|https?://|\[role|:focus|stroke[:=]|'
                  r'="#?|\w:\w+,|^[.#@][\w-]|^\W*(?:[MLCQAZ] ?#|[\w-]+: ?#)|sans-serif|monospace')


def html_units(path):
    raw = open(path, encoding='utf-8', errors='ignore').read()
    out = [('page text', plain(raw))]
    names = r'(?:aria-label|aria-description|alt|title|placeholder)="([^"]{12,})"'
    body = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', raw)
    out += [('screen-reader text', plain(x)) for x in re.findall(names, body)]
    for js in re.findall(r'(?is)<script\b(?![^>]*\bsrc=)[^>]*>(.*?)</script>', raw):
        if 'MathJax' in js[:3000] and len(js) > 500000: continue      # an inlined library, not our text
        js = re.sub(r'data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+', '', js)
        for s in js_texts(js):
            for p in [plain(s)] + [plain(x) for x in re.findall(names, s)]:
                p = '\n'.join(re.sub(r'\s+([.,;:?])', r'\1', x).strip() for x in p.split('\n') if not CODE.search(x.strip()))
                if len(words(p)) >= 4: out.append(('text shown by the script', p))
    return out


def docx_units(path):
    import docx
    d = docx.Document(path)
    return [('paragraph', p.text) for p in d.paragraphs] + \
           [('table cell', c.text) for t in d.tables for r in t.rows for c in r.cells]


def units(path):
    ext = os.path.splitext(path)[1].lower()
    raw = question_units(path) if ext == '.json' else html_units(path) if ext == '.html' else \
        docx_units(path) if ext == '.docx' else [('text', plain(open(path, encoding='utf-8', errors='ignore').read()))]
    seen, out = set(), []
    for place, text in raw:
        for para in text.split('\n'):
            para = para.strip()
            key = re.sub(r'\W+', ' ', para.lower())
            if len(words(para)) >= 3 and key not in seen:      # a repeated header or stem counts once per file
                seen.add(key); out.append((place, para))
    return out


def sentences(t): return [s.strip() for s in re.split(r'(?<=[.!?])["\u201d]? +(?=[A-Z"\u201c#])', t) if s.strip()]


def book_text():
    files = sorted(glob.glob(BOOK_GLOB))
    if len(files) != 12: sys.exit(f'expected 12 BEG3 chapter PDFs, found {len(files)}: {BOOK_GLOB}')
    ps = [(f, subprocess.Popen(['pdftotext', '-enc', 'UTF-8', f, '-'], stdout=subprocess.PIPE)) for f in files]
    out = {}
    for f, p in ps:
        t = p.communicate()[0].decode('utf-8', 'ignore').replace('\u2019', "'")
        if len(t) < 50000: sys.exit(f'almost no text read from {f}')
        out[f] = t
    return out


def book_paragraphs(t):
    return [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', t)]


def baseline():
    b = book_text()
    paras = [p for t in b.values() for p in book_paragraphs(t)]
    joined = '\n'.join(paras)
    n = len(words(joined))
    prose = [len(words(s)) for p in paras if len(words(p)) > 25 for s in sentences(p) if 3 < len(words(s)) < 90]
    d = {'source': 'BEG3 chapters 1-12 (published text)', 'words': n,
         'rates': {i: round(1e4 * len(rx.findall(joined)) / n, 2) for i, _, rx, _ in RX},
         'sentence_words': round(sum(prose) / len(prose), 1),
         'vocabulary': sorted({w.lower() for w in words(joined)})}
    json.dump(d, open(BASELINE, 'w', encoding='utf-8'), indent=0)
    print(f"book baseline: {n:,} words, {len(d['vocabulary']):,} different words, rates per 10,000: {d['rates']}")


def chapter_files(ch):
    g = [('Questions', f'{QB}/Chapter {ch}/BEG_4e_*.json'), ('Threads', f'{QB}/Threads/TH*/BEG_4e_{ch}_*.json'),
         ('Explore', f'{LEARN}/Interactives/ch{ch:02d}/*.html'), ('CYU', f'{LEARN}/Check_Your_Understanding/ch{ch:02d}/*.html'),
         ('Read the Output', f'{LEARN}/Read_the_Output/ch{ch:02d}/*.html')]
    return [(s, f.replace('\\', '/')) for s, p in g for f in sorted(glob.glob(p))]


def inflected(w, vocab):
    if w in vocab: return True
    return any(w.endswith(e) and (w[:-len(e)] + r) in vocab for e, r in
               (("'s", ''), ('s', ''), ('es', ''), ('ed', ''), ('ed', 'e'), ('ing', ''), ('ing', 'e'), ('ly', ''), ('d', ''), ('ies', 'y')))


ACCEPTED = 'C:/Users/hassaf/GitHub/QB-source/tools/voice_scan_accepted.json'


def key(t): return hashlib.sha1(re.sub(r'\W+', ' ', t.lower()).strip().encode()).hexdigest()[:16]


def quick(a):
    """No readers: every pattern the authors almost never use, minus the passages a voice reviewer already read and passed."""
    ok = json.load(open(ACCEPTED, encoding='utf-8')) if os.path.exists(ACCEPTED) else {}
    files = chapter_files(a.chapter) if a.chapter else [('Files', f) for f in expand(a.files)]
    if not files: sys.exit('no files to check')
    bad, empty, passed = [], [], 0
    for s, f in files:
        us = units(f)
        if sum(len(words(t)) for _, t in us) < 40: empty.append(f)
        for place, t in dict.fromkeys(us):
            m = [x for i, _, rx, k in RX if k == 'always' or i == 'dash' for x in rx.finditer(t) if not HOUSE.search(t[max(0, x.start() - 12):x.end() + 12])]
            if m and key(t) in ok: passed += 1
            elif m: bad.append((os.path.basename(f), place, sorted({x[0].strip() for x in m}), t))
    for f, place, w, t in bad: print(f'{f} | {place} | {w}\n    {t[:220]}')
    for f in empty: print('NOT READ (almost no text):', f)
    print(f'{len(files)} files: {len(bad)} passages to fix or have read, {passed} already read and kept')
    sys.exit(1 if bad or empty else 0)


def expand(fs): return [x.replace('\\', '/') for f in fs for x in (sorted(glob.glob(f)) if re.search(r'[*?]', f) else [f])]


def scan(a):
    base = json.load(open(BASELINE, encoding='utf-8')); vocab = set(base['vocabulary'])
    files = chapter_files(a.chapter) if a.chapter else [('Files', f) for f in expand(a.files)]
    if not files: sys.exit('no files to scan')
    os.makedirs(a.out, exist_ok=True)
    data = [(s, f, units(f)) for s, f in files]
    empty = [f for _, f, u in data if sum(len(words(t)) for _, t in u) < 40]
    total, hits = collections.Counter(), []
    for s, f, us in data:
        for place, t in us:
            total[s] += len(words(t))
            for i, _, rx, _ in RX:
                for m in rx.finditer(t):
                    if HOUSE.search(t[max(0, m.start() - 12):m.end() + 12]): continue
                    hits.append(dict(surface=s, file=f, place=place, kind=i, match=m[0], text=t))
    rate = lambda s, i: 1e4 * sum(h['surface'] == s and h['kind'] == i for h in hits) / max(total[s], 1)
    kind = {i: k for i, _, _, k in RX}
    for h in hits:
        h['list'] = kind[h['kind']] == 'always' or rate(h['surface'], h['kind']) > 2 * base['rates'][h['kind']]
    # words the book never uses, in explaining text of three or more files
    where = collections.defaultdict(set)
    for s, f, us in data:
        for place, t in us:
            if not f.endswith('.html') and re.search('Hint|Solution|Error|Step|paragraph', place):
                for w in re.findall(r"(?<![\w#'-])[a-z][a-z']{3,}(?![\w-])", t):
                    if not inflected(w, vocab): where[w].add(f)
    rare = sorted(((w, len(v)) for w, v in where.items() if len(v) >= 3), key=lambda x: (-x[1], x[0]))
    # full sentences repeated in three or more files, house wording left out
    rep = collections.defaultdict(set)
    for s, f, us in data:
        for _, t in us:
            for x in sentences(t):
                if len(words(x)) >= 8 and x[0].isupper() and not HOUSE.search(x): rep[x].add(f)
    rep = sorted(((x, len(v)) for x, v in rep.items() if len(v) >= 3), key=lambda x: -x[1])
    json.dump(dict(files=[f for _, f in files], too_little_text=empty, words=total, hits=hits, not_in_book=rare, repeated=rep),
              open(os.path.join(a.out, 'scan.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    L = ['# Voice scan summary', '', f'{len(files)} files, {sum(total.values()):,} words. Uses per 10,000 words (count).', '',
         '| Pattern | Book | ' + ' | '.join(total) + ' |', '|---' * (2 + len(total)) + '|']
    for i, l, _, _ in RX:
        L.append(f"| {l} | {base['rates'][i]} | " + ' | '.join(
            f"{rate(s, i):.1f} ({sum(h['surface'] == s and h['kind'] == i for h in hits)})" for s in total) + ' |')
    L += ['', '## Words the book never uses (in 3 or more files)', ', '.join(f'{w} ({n})' for w, n in rare) or 'none',
          '', '## Sentences repeated in 3 or more files'] + [f'- ({n}) {x}' for x, n in rep[:40]]
    if empty: L += ['', '## NOT SCANNED: almost no text could be read'] + [f'- {f}' for f in empty]
    open(os.path.join(a.out, 'summary.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    np = packets(a, data, hits)
    print('\n'.join(L[2:6 + len(RX)])); print(f'listed for the reader: {sum(h["list"] for h in hits)} hits, {np} packets')
    if empty: print('NOT SCANNED (almost no text):', *empty, sep='\n  '); sys.exit(1)


PLANTED = [
    "Understanding this idea unlocks a powerful way of thinking about data, and it is crucial for making sense of the results.",
    "The p-value isn't just a number\u2014it's a window into how surprising the sample really is.",
    "At its core, hypothesis testing is about weighing evidence, balancing risk, and drawing meaningful conclusions.",
    "Think of the test statistic as a referee: it doesn't pick a winner, it simply calls what it sees.",
    "This highlights the importance of carefully considering sample size when navigating real-world decisions.",
    "By examining both samples side by side, students gain valuable insight into the story the data are telling.",
]


def file_chapter(data):
    n = [int(m[1]) for _, f, _ in data for m in [re.search(r'(?<!\d)(\d+)[._]\d+', re.sub(r'BEG_?\d?e?_', '', os.path.basename(f)))] if m and 1 <= int(m[1]) <= 12]
    return collections.Counter(n).most_common(1)[0][0] if n else 11


def packets(a, data, hits):
    """Every listed passage plus a sample of the unlisted ones, so the reader can also catch what the patterns miss."""
    rnd = random.Random(a.seed); by = collections.OrderedDict()
    for h in hits:
        if h['list']:
            by.setdefault((h['surface'], h['file'], h['place'], h['text']), []).append(h['kind'])
    merged = collections.OrderedDict()                       # the same text in several files is read once
    for k, v in by.items():
        m = merged.setdefault(k[3], dict(file=k[1], place=k[2], text=k[3], why=set(), src='listed', also=[]))
        m['why'] |= set(v)
        if k[1] != m['file']: m['also'].append(k[1])
    items = [dict(m, why=sorted(m['why'])) for m in merged.values()]
    if a.all:                                                # every passage once, in the order of the page
        items, seen = [], {}
        for s, f, us in data:
            for p, t in us:
                if len(words(t)) < 5: continue
                if t in seen: seen[t]['also'] += [f] if f != seen[t]['file'] and f not in seen[t]['also'] else []; continue
                seen[t] = dict(file=f, place=p, text=t, why=sorted(merged[t]['why']) if t in merged else [], src='listed' if t in merged else 'sample', also=[])
                items.append(seen[t])
    for s, f, us in [] if a.all else data:
        pool = [(p, t) for p, t in us if t not in merged and len(words(t)) >= 14 and not HOUSE.search(t)]
        for p, t in rnd.sample(pool, min(a.sample, len(pool))):
            items.append(dict(file=f, place=p, text=t, why=[], src='sample'))
    if a.controls:
        b = book_text(); f = sorted(b, key=lambda x: int(re.search(r'Chapter (\d+)', x)[1]))[(a.chapter or file_chapter(data)) - 1]
        pool = [p for p in book_paragraphs(b[f]) if 25 <= len(words(p)) <= 90 and p[0].isupper() and p[-1] == '.'
                and len(re.findall(r'\d', p)) < 6]
        names = [x['file'] for x in items if x['src'] == 'sample']
        for p, src in [(p, 'book') for p in rnd.sample(pool, min(12, len(pool)))] + [(p, 'planted') for p in PLANTED]:
            i = rnd.randrange(len(items)); f = items[i]['file'] if a.all else rnd.choice(names)
            items.insert(i, dict(file=f, place='text shown by the script' if f.endswith('.html') else 'Part 1 Solution', text=p, why=[], src=src))
    sec = lambda f: re.search(r'(\d+[._]\d+)', os.path.basename(f))
    if not a.all: items.sort(key=lambda x: (sec(x['file'])[1].replace('_', '.') if sec(x['file']) else '', os.path.basename(x['file']),
                              hashlib.md5(x['text'].encode()).hexdigest()))
    for n, x in enumerate(items, 1): x['id'] = f'P{n:03d}'
    for old in glob.glob(os.path.join(a.out, 'packet_*.md')): os.remove(old)
    k = max(1, -(-len(items) // a.per_packet)); size = -(-len(items) // k)
    for i in range(k):
        with open(os.path.join(a.out, f'packet_{i + 1}.md'), 'w', encoding='utf-8') as o:
            for x in items[i * size:(i + 1) * size]:
                # The reader is not told which passages were listed: it judges every one the same way.
                o.write(f"### {x['id']} | {os.path.basename(x['file'])} | {x['place']}\n{x['text']}\n\n")
    json.dump({x['id']: x for x in items}, open(os.path.join(a.out, 'controls_key.json' if a.controls else 'passages.json'),
                                             'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    return k


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(); sp = p.add_subparsers(dest='cmd', required=True)
    sp.add_parser('baseline'); s = sp.add_parser('scan')
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument('--chapter', type=int); g.add_argument('--files', nargs='+')
    s.add_argument('--out', required=True); s.add_argument('--sample', type=int, default=3, help='unlisted passages per file')
    s.add_argument('--per-packet', type=int, default=110); s.add_argument('--seed', type=int, default=1)
    s.add_argument('--all', action='store_true', help='the readers get every passage, in page order (short files, widgets)')
    s.add_argument('--controls', action='store_true', help='mix in book passages and planted AI sentences to test the reader')
    q = sp.add_parser('quick', help='script only, before Elite: exit 1 when a passage still has wording the authors do not use')
    g = q.add_mutually_exclusive_group(required=True)
    g.add_argument('--chapter', type=int); g.add_argument('--files', nargs='+')
    a = p.parse_args()
    {'baseline': lambda a: baseline(), 'scan': scan, 'quick': quick}[a.cmd](a)
