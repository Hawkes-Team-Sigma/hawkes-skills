"""Shared: read each 8.5 tech question's tool panels, as text with {COL} placeholders."""
import json, re, html, glob, os, sys

# The writer files to check: the command-line arguments (files or folders), or the TOOL_CHECK_FILES
# environment variable (one path per line) for scripts run by another program (SPSS's Python, JMP).
import glob as _glob


def _expand(items):
    out = []
    for it in items:
        if os.path.isdir(it):
            out += sorted(_glob.glob(os.path.join(it, '*_writer.json')))
        else:
            out += sorted(_glob.glob(it)) or [it]
    return out


TECH = _expand([a for a in sys.argv[1:] if not a.startswith('-')] or
               [x for x in os.environ.get('TOOL_CHECK_FILES', '').splitlines() if x.strip()])


def path(name):
    return name


def label(name):
    return os.path.basename(name).replace('_writer.json', '')


def colidx(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n - 1


def text_of(seg, E):
    seg = re.sub(r'<math[\s\S]*?</math>', '', seg)
    seg = re.sub(r'@Expression\[(\d+)\]', lambda m: '\u27e6' + E[int(m.group(1))].replace('<', '\u2039').replace('>', '\u203a') + '\u27e7', seg)
    seg = re.sub(r'<br\s*/?>|</li>|</p>|</pre>|</div>', '\n', seg)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', seg))
    # latex bits
    t = re.sub(r'\\variable\[VAR\]\[(\w+)\]', r'{\1}', t)
    t = re.sub(r'@Variable\.VAR\[(\w+)\]', r'{\1}', t)
    t = re.sub(r'\\text\{((?:[^{}]|\{\w+\})*)\}', r'\1', t)
    t = t.replace('\\mmlToken{mtext}{^}', '^').replace('\\percent', '%').replace('&#160;', ' ').replace('\u00a0', ' ')
    t = re.sub(r'[ \t]+', ' ', t)
    t = t.replace('‹', '<').replace('›', '>')
    return re.sub(r'\n\s*\n+', '\n', t)


def load(name):
    q = json.load(open(path(name), encoding='utf-8'))
    E = {e['index']: html.unescape(re.sub(r'<[^>]+>', '', e.get('mathml') or e['value'])) for e in q['expressions']}
    S = q['variables'][0]['set'] if q['variables'] else []
    out = {}
    for si, st in enumerate([q['steps'][0]] + [x for x in q['steps'][0].get('stepByStep', [])]):
        for field in ('solution', 'instruction'):
            sol = st.get(field) or ''
            idx = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(r'class="qbx-pan-(\w+) qbx-p-\w+-(\w+)"', sol)]
            if not idx:
                continue
            idx.append((len(sol), '', 'end'))
            for (a, blk, k), (b, _, _) in zip(idx, idx[1:]):
                out.setdefault((blk, k), text_of(sol[a:b], E))
    return q, S, out


def val(S, row, col):
    return S[row][colidx(col)]


def colname(i):
    s = ''
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s
