#!/usr/bin/env python3
"""Convert a Hawkes QB *scraped* JSON (Format A, from the Collector) into a
*writer-input* (Format B) JSON that loads into the HQ Writer and matches the
repo's authored files.

Usage:  python3 scrape_to_writer.py scraped.json [out.json]

Notes
- The scrape is ~95% Format B already (it carries variables[].set). We:
  unwrap the [ ] array, infer _writerMode from step count, lift answerType +
  questionStatement to the top level, empty iterations[], drop scraper
  artifacts, and carry expressions. MathML: use the scrape's if present
  (updated collector), else generate it for simple expressions.
"""
import json, re, sys

def gen_mathml(value):
    """Minimal LaTeX->MathML for the simple expressions QB uses (variable refs,
    %, $, invisible-times). Anything it can't map is wrapped verbatim in <mtext>."""
    v = value.strip()
    toks = []
    i = 0
    simple = True
    while i < len(v):
        m = re.match(r'\\variable\[([^\]]+)\]\[([^\]]+)\]', v[i:])
        if m:
            toks.append(f'<mn>@Variable.{m.group(1)}[{m.group(2)}]</mn>'); i += m.end(); continue
        if v[i:i+2] == r'\%': toks.append('<mo>%</mo>'); i += 2; continue
        if v[i:].startswith(r'\unit{$}'): toks.append('<mo>$</mo>'); i += len(r'\unit{$}'); continue
        if v[i:].startswith(r'\invistimes'): toks.append('<mo>⁢</mo>'); i += len(r'\invistimes'); continue
        if v[i] in ' \t': i += 1; continue
        simple = False; break
    if not simple or not toks:
        return ('<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline">'
                f'<mtext>{value}</mtext></math>')
    return ('<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow>'
            + ''.join(toks) + '</mrow></math>')


_DIV_RE = re.compile(r'<br\s*/?>\s*\n\s*<br\s*/?>\s*\n')
_FLAT_RE = re.compile(r'<br\s*/?>[^\S\n]*<br\s*/?>')


def _fix_div(o):
    """Restore a Header/Body divider the join flattened.

    QB stores each tutor field as a separate Header and Content; the Collector
    joins them. When that join loses the newlines the writer cannot find the
    split and the Header swallows the body.

    The old test was `DIV not in o`, which only caught a field that lost its
    ONLY divider. A field with later paragraph dividers keeps one, so the test
    passed and the flattened FIRST break was left broken -- 5.3.TB7-10's hint
    and solution both failed this way (2026-08-11).

    Now: whichever of DIV/FLAT comes first is the boundary. Two guards --
    (a) a real divider already first means the field is fine, and (b) if only
    break tags separate the flat match from the next real divider they are one
    break run (a GEE header's `<br />&nbsp;` spacing does this), so inserting
    here would create a SECOND divider and empty the Body.
    """
    DIV = '<br />\n<br />\n'
    if isinstance(o, str):
        if not o.lstrip().startswith('You were asked to'):
            return o
        m = _FLAT_RE.search(o)
        if not m:
            return o
        dm = _DIV_RE.search(o)
        d = dm.start() if dm else len(o) + 1
        if d < m.start():
            return o
        gap = o[m.end():d] if dm else ''
        if dm and not re.sub(r'(?:<br\s*/?>|&nbsp;|&#160;|\s)+', '', gap):
            return o
        return o[:m.start()] + DIV + o[m.end():]
    if isinstance(o, dict): return {k: _fix_div(v) for k, v in o.items()}
    if isinstance(o, list): return [_fix_div(x) for x in o]
    return o

def convert(scraped):
    o = scraped[0] if isinstance(scraped, list) else scraped
    steps = o.get('steps', []) or []
    s0 = steps[0] if steps else {}
    wm = 'nativeSynthesis' if len(steps) <= 1 else 'multiStepMixed'
    exprs = []
    for e in o.get('expressions', []):
        ne = {'id': e.get('id', ''), 'index': e.get('index'), 'value': e.get('value', '')}
        ne['mathml'] = e.get('mathml') or gen_mathml(e.get('value', ''))
        exprs.append(ne)
    b = {
        'questionId': o.get('questionId'),
        'name': o.get('name', ''),
        'folder': o.get('folder', ''),
        'difficulty': o.get('difficulty', ''),
        'scenario': o.get('scenario', ''),
        'answerType': s0.get('answerType') or o.get('answerType') or 'multipleChoice',
        'questionStatement': s0.get('questionStatement') or o.get('questionStatement', ''),
        '_writerMode': wm,
        'variables': o.get('variables', []),
        'iterations': [],
        'expressions': exprs,
        'visuals': o.get('visuals', []),
        'steps': steps,
    }
    for k in ('objectiveId', 'objective', 'field', 'realData', 'dataSource', 'questionHeader'):
        if o.get(k) is not None:   # carry if the scrape happens to have it
            b[k] = o[k]
    # stash QB linkage for later sync-by-id (harmless extra keys)
    if o.get('_editUrl'): b['_editUrl'] = o['_editUrl']
    return _fix_div(b)

import os, subprocess
# Tags that live ONLY in the repo JSON — QB has no place for them, so a scrape
# never carries them back. Preserve the existing repo file's values on overwrite.
PRESERVE = ('objectiveId', 'objective', 'field', 'realData', 'dataSource')

def _load_tags(path):
    """Return the tags dict from a JSON file (or {} on any error)."""
    try:
        j = json.load(open(path, encoding='utf-8'))
        j = j[0] if isinstance(j, list) else j
        return j if isinstance(j, dict) else {}
    except Exception:
        return {}

def _git_head_tags(dst):
    """Recover the tags from the LAST COMMITTED version of dst — so a scrape that
    was already saved over the working file (stripping the tags) can still be
    re-tagged. This makes 'discard first' unnecessary."""
    d = os.path.dirname(os.path.abspath(dst)) or '.'
    try:
        top = subprocess.check_output(['git', '-C', d, 'rev-parse', '--show-toplevel'],
                                      text=True, stderr=subprocess.DEVNULL).strip()
        rel = os.path.relpath(os.path.abspath(dst), top).replace(os.sep, '/')
        blob = subprocess.check_output(['git', '-C', top, 'show', f'HEAD:{rel}'],
                                       text=True, stderr=subprocess.DEVNULL)
        j = json.loads(blob); j = j[0] if isinstance(j, list) else j
        return j if isinstance(j, dict) else {}
    except Exception:
        return {}

if __name__ == '__main__':
    src = json.load(open(sys.argv[1], encoding='utf-8'))
    out = convert(src)
    dst = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1].replace('.json', '_writer.json')
    # carry authored tags forward: prefer the working file, then fall back to the
    # last committed version (covers the case where the scrape was already saved
    # over the working file and stripped the tags — no 'discard first' needed).
    working = _load_tags(dst) if os.path.exists(dst) else {}
    committed = _git_head_tags(dst)
    for k in PRESERVE:
        v = working.get(k)
        if v in (None, ''):
            v = committed.get(k)
        if v not in (None, ''):
            out[k] = v
    missing = [k for k in ('objectiveId', 'field') if not str(out.get(k) or '').strip()]
    if missing:
        sys.stderr.write(f"WARNING: {os.path.basename(dst)} has no {', '.join(missing)} "
                         f"after conversion — nothing in the working file or git HEAD to preserve; re-tag it.\n")
    open(dst, 'w', encoding='utf-8').write(json.dumps(out, indent=2, ensure_ascii=False))
    print('wrote', dst)
