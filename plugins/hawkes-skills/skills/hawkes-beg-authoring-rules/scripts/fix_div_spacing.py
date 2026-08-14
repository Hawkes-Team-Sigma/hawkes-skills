#!/usr/bin/env python3
"""
fix_div_spacing.py -- add the missing '<br />&nbsp;' before a top-level panel.

WHY A SECOND ATTEMPT AT THIS

An earlier auto-fix for div spacing broke 6.2.CQ7 and CQ9: the Header/Body
divider IS '<br />\\n<br />\\n', so a rewrite that treats every double break as a
paragraph break moves the divider and the writer then splits the tutor in the
wrong place. remediate_house_rules.py has deliberately never touched this.

Two things make it tractable now:

1. TOP-LEVEL ONLY. The rule is about the spacing before a content PANEL. A
   <div> nested inside another is a widget's own structure (the scrollable
   z-table is <div class="zthl"><div class="ztwrap">...) and nothing should
   precede it. Counting every div made this ~80% false positives -- 744
   openings in Chapter 6, 605 of them nested. Depth-aware, it is 108 real ones.

2. THE AMBIGUOUS CASE IS LEFT ALONE. Of those, 76 are preceded by plain text or
   a single <br /> -- unambiguous, no divider can be involved. The 20 preceded
   by TWO <br /> are exactly the case that broke CQ7/CQ9, so this script skips
   them and lists them for a human.

Never guesses. Run --apply only after reading the dry run.
"""
import argparse
import glob as globmod
import json
import os
import re
import sys

DIV_OR_CLOSE = re.compile(r'<div\b[^>]*>|</div\s*>', re.I)
SKIP_TAG = re.compile(r'class="sr-only"|display:\s*inline-block', re.I)
ALREADY = re.compile(r'<br\s*/?>\s*&nbsp;\s*$', re.I)
TWO_BR = re.compile(r'<br\s*/?>\s*<br\s*/?>\s*$', re.I)
ONE_BR = re.compile(r'(<br\s*/?>)(\s*)$', re.I)

LEAD = '<br />&nbsp;\n'


def fix_text(text):
    """Return (new_text, fixed, skipped_ambiguous)."""
    if not text or '<div' not in text:
        return text, 0, 0
    out, depth, last, fixed, amb = [], 0, 0, 0, 0
    for m in DIV_OR_CLOSE.finditer(text):
        if m.group(0).startswith('</'):
            depth = max(0, depth - 1)
            continue
        top = (depth == 0)
        depth += 1
        if not top or SKIP_TAG.search(m.group(0)):
            continue
        pre = text[:m.start()]
        if not pre.strip():
            continue                      # opens the field
        tail = pre[-40:]
        if ALREADY.search(tail):
            continue
        if TWO_BR.search(tail):
            amb += 1                      # the CQ7/CQ9 trap -- leave it
            continue
        out.append(text[last:m.start()])
        seg = text[last:m.start()]
        if ONE_BR.search(seg):
            # '...<br />\n' -> '...<br />&nbsp;\n'
            out[-1] = ONE_BR.sub(r'\1&nbsp;\2', seg)
        else:
            out[-1] = seg.rstrip() + '\n' + LEAD if seg.endswith('\n') else seg + LEAD
        last = m.start()
        fixed += 1
    out.append(text[last:])
    return ''.join(out), fixed, amb


FIELDS = ('solution', 'explainError', 'hint', 'stepByStepHeader')


def fix_doc(doc):
    f = a = 0
    if doc.get('questionHeader'):
        doc['questionHeader'], x, y = fix_text(doc['questionHeader']); f += x; a += y
    for st in doc.get('steps', []):
        for k in FIELDS:
            if st.get(k):
                st[k], x, y = fix_text(st[k]); f += x; a += y
        for sb in st.get('stepByStep', []):
            if sb.get('instruction'):
                sb['instruction'], x, y = fix_text(sb['instruction']); f += x; a += y
    return f, a


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--glob', default='*.json')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()

    rows, tf, ta = [], 0, 0
    for path in sorted(globmod.glob(os.path.join(args.root, args.glob))):
        if '.bak' in path:
            continue
        try:
            doc = json.load(open(path, encoding='utf-8'))
        except (json.JSONDecodeError, OSError):
            continue
        f, a = fix_doc(doc)
        if not (f or a):
            continue
        rows.append((os.path.basename(path), f, a))
        tf += f; ta += a
        if args.apply and f:
            json.dump(doc, open(path, 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=2)

    print(f"[{'APPLIED' if args.apply else 'DRY RUN'}] "
          f"{len(rows)} file(s)   fixed={tf}   left for a human={ta}")
    for n, f, a in rows:
        print(f"    {n:36} fixed={f:3}  ambiguous={a:3}")
    if ta:
        print("\nambiguous = a top-level <div> preceded by TWO <br />. That is "
              "either a paragraph break or the Header/Body divider, and only a "
              "human can tell. Rewriting them blind is what broke CQ7 and CQ9.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
