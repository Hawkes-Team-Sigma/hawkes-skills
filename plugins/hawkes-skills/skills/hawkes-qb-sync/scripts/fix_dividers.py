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
import json, sys

DIV = '<br />\n<br />\n'
FLAT = '<br /><br />'

def fix(v):
    if isinstance(v, str):
        if v.lstrip().startswith('You were asked to') and DIV not in v and FLAT in v:
            return v.replace(FLAT, DIV, 1)
        return v
    if isinstance(v, dict): return {k: fix(x) for k, x in v.items()}
    if isinstance(v, list): return [fix(x) for x in v]
    return v

def repair_file(p):
    d = json.load(open(p, encoding='utf-8'))
    nd = fix(d)
    changed = json.dumps(nd, ensure_ascii=False) != json.dumps(d, ensure_ascii=False)
    if changed:
        open(p, 'w', encoding='utf-8').write(json.dumps(nd, indent=2, ensure_ascii=False))
    return changed

if __name__ == '__main__':
    print('repaired' if repair_file(sys.argv[1]) else 'no change', sys.argv[1])
