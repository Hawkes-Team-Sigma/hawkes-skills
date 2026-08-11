#!/usr/bin/env python3
"""Repair the Header/Body divider in tutor fields of a writer JSON.

The QB Collector flattens '<br />\\n<br />\\n' (the divider) to '<br /><br />'
when it reads additional-step tutor fields, which makes the tutor Header render
blank. This restores the divider: in any tutor field that opens with
"You were asked to" and is missing the divider, the FIRST '<br /><br />'
(the Header/Body split) is turned back into '<br />\\n<br />\\n'. Paragraph
breaks elsewhere are left as-is.

Usage:  python3 fix_dividers.py question.json   (edits in place)
"""
import json, re, sys

DIV = '<br />\n<br />\n'
FLAT = '<br /><br />'

# The divider is whichever comes FIRST -- that is the rule in
# TUTOR_HEADER_STANDARD ("the divider is the FIRST <br />\n<br />\n") and it is
# what the writer's own split does. So we do not need to guess where the Header
# ends: we only need to know whether the first break in the field survived the
# scrape as a divider or was flattened to a paragraph break.
_DIV_RE = re.compile(r'<br\s*/?>\s*\n\s*<br\s*/?>\s*\n')
_FLAT_RE = re.compile(r'<br\s*/?>[^\S\n]*<br\s*/?>')


def _first(pat, s):
    m = pat.search(s)
    return m.start() if m else len(s) + 1


def fix(v):
    """Restore the Header/Body divider the Collector flattened.

    The original version only repaired a field where the divider was ENTIRELY
    absent (``DIV not in v``). That misses the common partial case: a field with
    several paragraph breaks keeps a later divider but loses the FIRST one, so
    ``DIV in v`` is true, the field is skipped, and the Header silently swallows
    the reasoning that should sit below the split. 5.3.TB7-10's hint, solution
    and GEE all failed this way (2026-08-11).

    Rule-driven, not heuristic: whichever of DIV/FLAT appears first IS the
    Header/Body boundary. If a true divider is first, the field is already
    correct and nothing is touched. If a flattened break is first, it is the
    divider and gets its newlines back. Paragraph breaks after the split are
    left alone.
    """
    if isinstance(v, str):
        if not v.lstrip().startswith('You were asked to'):
            return v
        m = _FLAT_RE.search(v)
        if not m:
            return v
        d = _first(_DIV_RE, v)
        if d < m.start():               # a real divider already comes first
            return v
        # SAME BREAK RUN? A GEE header ends '<br />&nbsp;' and the spacing run
        # before the divider can contain a bare '<br /><br />' that is NOT a
        # flattened divider -- 5.3.TB7-10's GEE reads
        #     ...&nbsp;<br /><br /><br />\n<br />\nRemember that...
        # Treating the first match as the divider inserts a SECOND one and
        # empties the Body. If only break tags separate this match from the
        # next true divider, the run already has its divider: leave it alone.
        gap = v[m.end():d] if d <= len(v) else ''
        if d <= len(v) and not re.sub(r'(?:<br\s*/?>|&nbsp;|&#160;|\s)+', '', gap):
            return v
        return v[:m.start()] + DIV + v[m.end():]
    if isinstance(v, dict): return {k: fix(x) for k, x in v.items()}
    if isinstance(v, list): return [fix(x) for x in v]
    return v


def report(path):
    """Show the proposed split for each tutor field without writing anything."""
    d = json.load(open(path, encoding='utf-8'))
    out = []

    def walk(o, p=''):
        if isinstance(o, dict):
            for k, x in o.items(): walk(x, f'{p}.{k}' if p else k)
        elif isinstance(o, list):
            for i, x in enumerate(o): walk(x, f'{p}[{i}]')
        elif isinstance(o, str) and o.lstrip().startswith('You were asked to'):
            dv, fl = _first(_DIV_RE, o), _first(_FLAT_RE, o)
            if fl < dv:
                m = _FLAT_RE.search(o)
                strip = lambda s: re.sub(r'<[^>]+>', ' ', s)
                strip = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()
                out.append((p, strip(o[:m.start()])[-80:], strip(o[m.end():])[:80]))
    walk(d)
    return out

def repair_file(p):
    d = json.load(open(p, encoding='utf-8'))
    nd = fix(d)
    changed = json.dumps(nd, ensure_ascii=False) != json.dumps(d, ensure_ascii=False)
    if changed:
        open(p, 'w', encoding='utf-8').write(json.dumps(nd, indent=2, ensure_ascii=False))
    return changed

if __name__ == '__main__':
    print('repaired' if repair_file(sys.argv[1]) else 'no change', sys.argv[1])
