#!/usr/bin/env python3
"""
remediate_house_rules.py -- apply the house rules the SME has been fixing by
hand, in bulk.

These are the rules that were documented but unenforced until 2026-08-13, so
roughly half the bank was authored without them. `validate_format_b.py` now
flags all three; this rewrites them.

  1. A single-character variable with no tag  ->  wrapped in <var>
        z-score  ->  <var>z</var>-score
     NVDA reads a bare letter as a word, not a variable. Scoped to a lone
     letter bound to a statistics suffix (-score/-value/-bar/-hat); a general
     "single letter" rule would hit every "a" and "I" in English.

  2. A tutor header's "for the following:"  ->  "for the following information."
     followed by a paragraph break rather than a single one. TUTOR_HEADER_
     STANDARD rule 1 wants a NOUN after the connector; a bare colon leaves the
     sentence hanging. The SME's own correction also doubled the <br />, which
     is the paragraph-spacing rule, so both are applied together.

  3. \\frac  ->  \\dfrac  in expression values, EXCEPT inside an exponent where
     \\frac is the house form.

WHAT IS PROTECTED FROM RULE 1

Everything where a bare letter is already correct or must not be touched:
MathML, SVG (its <text> is not HTML and <var> would not render), <style>
blocks, attribute values, and anything already inside <var>. Getting this
wrong corrupts markup silently, so the protection is done by masking regions
out before substituting rather than by lookarounds.

Usage:
    python remediate_house_rules.py --root <dir> [--glob PATTERN] [--apply]
"""

import argparse
import glob as globmod
import json
import os
import re
import sys

BARE_VAR = re.compile(r'(?<![>\w-])([A-Za-z])-(score|scores|value|values|bar|hat)\b')

# The hyphenated form above is only half of it. "the area to the left of z" has
# a bare variable too, and 88 of those sat in Chapter 6 untouched because no
# pattern matched them. Whitelisted, deliberately: a lone capital R is RStudio,
# F is Fahrenheit, S is NORM.S.DIST and B is "Team B" -- none of those are
# variables, and a general single-letter rule would wreck all four.
STANDALONE_VARS = 'zxn'
# ...but NOT when the letter is part of an equation. "z = @Expression[4]" is a
# mathematical string and belongs in the Expression Builder whole (§1a);
# tagging just the letter produces "<var>z</var> = @Expression[4]", which the
# validator correctly rejects as an equation in plain text. Wrapping it would
# swap one defect for another -- 6.2.RD1 failed exactly this way.
STANDALONE_VAR = re.compile(
    r'(?<![\w>/-])([' + STANDALONE_VARS + r'])'
    r'(?=[\s,.;:)]|$)'
    r'(?!\s*(?:=|&lt;|&gt;|<|>))')

# "for the following:" -- the COLON only. The break that follows is left exactly
# as it is.
#
# An earlier version also doubled the <br /> to match the SME's own correction.
# That broke CQ7 and CQ9: the Header/Body divider IS '<br />\n<br />\n', so a
# second break ends the Header early and any graph or table after it lands in
# the Body -- which validate_format_b then fails as "the graph/table must be IN
# the Header". Six errors per file, on questions that had none.
#
# The noun rule and the paragraph-spacing rule are separate concerns, and the
# break here is structural, not spacing. Only the noun is fixed.
FOLLOWING = re.compile(r'for the following:', re.I)
FOLLOWING_FIX = 'for the following information.'

FRAC = re.compile(r'\\frac\s*\{')
EXPONENT_CTX = re.compile(r'\^\s*\{?\s*\\frac')

# Regions rule 1 must never enter.
PROTECT = re.compile(
    r'<math\b.*?</math>'
    r'|<svg\b.*?</svg>'
    r'|<style\b.*?</style>'
    r'|<var>.*?</var>'
    # 2026-08-14: ACCESSIBLE TEXT IS PLAIN TEXT. A <title>, an sr-only
    # description and the visually-hidden table announcement are read by a
    # screen reader from their text content -- <var> there is inert at best and
    # swallows the value at worst (that is the 'mean (z = )' defect). The
    # standalone-variable rule was matching "with the mean at z = 0" inside all
    # three, which would have wrecked 6.2.CQ3-CQ6's descriptions wholesale.
    r'|<title\b[^>]*>.*?</title>'
    r'|<div[^>]*class="sr-only"[^>]*>.*?</div>'
    r'|<span[^>]*clip:\s*rect[^>]*>.*?</span>'
    r'|<[^>]+>',                 # any tag, so attribute values are safe
    re.S | re.I)


def wrap_bare_vars(text):
    """Wrap bare single-char variables, leaving protected regions alone."""
    out, last, n = [], 0, 0
    for m in PROTECT.finditer(text):
        seg = text[last:m.start()]
        seg, k = BARE_VAR.subn(r'<var>\1</var>-\2', seg)
        n += k
        seg, k = STANDALONE_VAR.subn(r'<var>\1</var>', seg)
        n += k
        out.append(seg)
        out.append(m.group(0))
        last = m.end()
    seg = text[last:]
    seg, k = BARE_VAR.subn(r'<var>\1</var>-\2', seg)
    n += k
    seg, k = STANDALONE_VAR.subn(r'<var>\1</var>', seg)
    n += k
    out.append(seg)
    return ''.join(out), n


def fix_following(text):
    if 'for the following:' not in text.lower():
        return text, 0
    return FOLLOWING.subn(FOLLOWING_FIX, text)


def walk(node, stats):
    if isinstance(node, str):
        # 2026-08-14: this used to early-out on `'<' not in node`, which skipped
        # every PLAIN-TEXT string -- and answer text is plain text. 6.2.CQ8's
        # distractor "A negative z-score cannot be used with the table" was
        # never processed by any run. Gate on the patterns instead of on markup.
        if (not BARE_VAR.search(node) and not STANDALONE_VAR.search(node)
                and 'for the following' not in node):
            return node
        s, n = wrap_bare_vars(node)
        stats['var'] += n
        s, n = fix_following(s)
        stats['following'] += n
        return s
    if isinstance(node, list):
        return [walk(v, stats) for v in node]
    if isinstance(node, dict):
        return {k: walk(v, stats) for k, v in node.items()}
    return node


def fix_expressions(doc, stats):
    for e in doc.get('expressions') or []:
        v = e.get('value')
        if not isinstance(v, str) or not FRAC.search(v) or EXPONENT_CTX.search(v):
            continue
        e['value'] = FRAC.sub(r'\\dfrac{', v)
        stats['frac'] += 1
    return doc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--glob', default='*.json')
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()

    rows = []
    for path in sorted(globmod.glob(os.path.join(args.root, args.glob))):
        if '.bak' in path:
            continue
        try:
            doc = json.load(open(path, encoding='utf-8'))
        except (json.JSONDecodeError, OSError):
            continue
        stats = {'var': 0, 'following': 0, 'frac': 0}
        out = walk(doc, stats)
        out = fix_expressions(out, stats)
        if not any(stats.values()):
            continue
        rows.append((os.path.basename(path), stats))
        if args.apply:
            json.dump(doc, open(path + '.pre_rules.bak', 'w', encoding='utf-8'),
                      ensure_ascii=False)
            json.dump(out, open(path, 'w', encoding='utf-8'),
                      ensure_ascii=False, indent=2)

    mode = 'APPLIED' if args.apply else 'DRY RUN'
    t = {k: sum(r[1][k] for r in rows) for k in ('var', 'following', 'frac')}
    print(f"[{mode}] {len(rows)} file(s)   "
          f"<var> {t['var']}   for-the-following {t['following']}   dfrac {t['frac']}")
    for name, s in rows:
        print(f"    {name:34} var={s['var']:4}  following={s['following']:3}  frac={s['frac']:3}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
