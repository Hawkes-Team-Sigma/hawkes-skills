#!/usr/bin/env python3
"""Every spacing rule the house has written down, enforced.

WHY THIS EXISTS
---------------
The spacing rules are documented in four places and only ONE of them was ever
checked -- the count of Header/Body dividers. Everything else was left to
whoever was editing to remember, so on 2026-09-20 the author found four
different spacing defects on the rendered screen, one after another, in files
that were reading 0 errors:

    the list sat tight under the sentence that introduces it
    the answer boxes sat flush against each other
    the "You were asked ..." line ran straight into the scenario
    a blank line was missing before a centred expression

A rule nobody checks is a rule that is followed until someone forgets. These
are mechanical and they are all checkable, so they are checked here.

THE RULES, and where each is written down:

  ASKED   the "You were asked ..." line is followed by a PARAGRAPH break,
          <br /><br />, before the scenario.                    (bank: 1181 of
          1275 places already do this)
  LIST    a sentence ending in ":" that introduces a list is followed by a
          BLANK line, <br />&nbsp;, before the <ol>/<ul>.       (bank: 62 of 68)
  BOXES   a multi-box answer carries ";&nbsp;" (after a comma or semicolon)
          or "&nbsp;&nbsp;" (nothing between) in the suffix of every box
          but the last, so the boxes do not sit flush.          (SKILL.md 1484)
  DIV0    a centred <div> that follows prose has <br />&nbsp; in front of it.
  DIV2    ONE <br /> after </div>, never two -- a block-level <div> already
          breaks the line and a second break opens a two-line gap.
                                                                (SKILL.md 1651)
  NBSP    the failure mode <br /><br />&nbsp;<br /> -- the blank-line device
          with a paragraph break stacked in front of it.        (SKILL.md 267)

DELIBERATELY NOT CHECKED HERE: the Header/Body divider count, which
validate_format_b.py already owns. Both run; neither repeats the other.

A <div> that OPENS its field is left alone (nothing precedes it to space it
from), and so is a <div> directly under its own caption -- both settled
2026-08-13 and both written down in SKILL.md.

    python spacing_rules.py <file.json> [...]        exit 1 on a finding
"""
import json
import re
import sys

ASKED = re.compile(r'You were asked(?:(?!<br)[\s\S])*?<br\s*/?>\n(?!\s*(?:<br|&nbsp;))')
# INVERTED, like the technology-card guard. The first version of this rule
# began with a literal ":" and so could only ever see a lead-in that ends in a
# colon. Both lists the author photographed end in a FULL STOP -- "A binomial
# distribution requires three conditions." and "It has the following
# properties." -- so the check reported clean on the exact defect it was written
# for. Same mistake as the prose-maths rule anchored on a literal "P".
#
# So: match EVERY list, and subtract the ones that are allowed. What may sit in
# front of a list without the blank line is a block that already ends its own
# line, or the card chrome inside a technology panel.
LIST = re.compile(r'<(?:ol|ul)\b')
LIST_OK = re.compile(r'(?:&nbsp;|</p>|</div>|</table>|</ol>|</ul>|</span>|</li>)'
                     r'(?:<br\s*/?>)?\s*$')
DIV_OPEN = re.compile(r'([\s\S]{0,40})<div style="text-align:center"')
# Two breaks after </div> with NO newline between them is spacing, and one is
# enough. Two breaks WITH a newline between them is the Header/Body divider and
# must be left alone -- "correcting" it deletes the divider and blanks the
# Header, which is what broke CQ7 and CQ9 (SKILL.md 1651).
DIV_CLOSE = re.compile(r'</div>\s*<br\s*/?><br\s*/?>')
DIVIDER_SPLIT = re.compile(r'<br\s*/?>\s*\n\s*<br\s*/?>')
NBSP_BAD = re.compile(r'<br\s*/?>\s*<br\s*/?>\s*&nbsp;\s*<br\s*/?>')
# The blank-line device CLOSES with a break: <br />&nbsp;<br />. Left open, the
# non-breaking space joins the line below and indents it by one space -- which
# is what the author saw on 5.2.CQ3's scenario. Harmless in front of a block
# tag, which starts its own line anyway.
NBSP_OPEN = re.compile(r'<br\s*/?>\s*&nbsp;\s*\n(?!\s*(?:<div|<table|<ol|<ul|<p\b|<br))')

TUTOR = ('hint', 'solution', 'explainError', 'stepByStepHeader', 'instruction')

# THE DIVIDER IN THE WRONG PLACE. The existing rules check that there is exactly
# ONE divider, that the header opens "You were asked to", and that it carries
# every given -- and a header that swallows the whole working satisfies all
# three. 5.2.CQ1's part 3 read ask, scenario, "From Part 1 the expected value is
# 9", "9 > 4" ABOVE the line, with only the conclusion below it; the author saw
# it on screen. The header is the ask and the setup: no paragraph inside it may
# OPEN with a working sentence.
SEP_PARA = re.compile(r'<br\s*/?><br\s*/?>')
WORKING = re.compile(
    r'^(From (?:Part|Step) \d|Now we compare|Since |Substituting|First,'
    r'|We (?:know|have|can see)|Therefore|Applying|Using the formula)', re.I)


def fields(data):
    for k, v in data.items():
        if isinstance(v, str):
            yield k, v
    for si, s in enumerate(data.get('steps') or []):
        for k, v in s.items():
            if isinstance(v, str):
                yield f'steps[{si}].{k}', v
        for ssi, ss in enumerate(s.get('stepByStep') or []):
            for k, v in (ss or {}).items():
                if isinstance(v, str):
                    yield f'steps[{si}].stepByStep[{ssi}].{k}', v


class NotAQuestion(Exception):
    pass


def check(path):
    data = json.load(open(path, encoding='utf-8'))
    if not isinstance(data, dict):
        # A raw SCRAPE (a one-element array with a url field) saved into the
        # questions folder. It is not a writer question and has no fields to
        # check -- but it used to raise here, and a crash in the middle of a
        # run means every file after it is never looked at. Chapter 4 read
        # "clean" that way while 55 findings sat behind the crash.
        raise NotAQuestion(path)
    out = []
    for label, text in fields(data):
        if ASKED.search(text):
            out.append((label, 'ASKED',
                        'the "You were asked" line is followed by one break; '
                        'the house uses a paragraph break, <br /><br />'))
        for m in LIST.finditer(text):
            before = text[max(0, m.start() - 40):m.start()]
            if before.strip() and not LIST_OK.search(before):
                out.append((label, 'LIST',
                            'a list sits tight under the sentence that '
                            'introduces it; it needs <br />&nbsp; before it'))
        for m in DIV_OPEN.finditer(text):
            before = m.group(1)
            if not before.strip():
                continue                      # the <div> opens the field
            if 'qbx-ztcap' in before or '</caption>' in before:
                continue                      # a table under its own caption
            if re.search(r'<br\s*/?>\s*&nbsp;\s*$', before):
                continue
            if re.search(r'</div>\s*(?:<br\s*/?>\s*)?$', before):
                continue                      # div stacked on div; one <br />
                                              # between two blocks is the house
                                              # form (Elite 4.2.CQ3 2026-10-06,
                                              # 6.5.RD1 2026-11-17)
            if re.search(r'</table>\s*$', before):
                continue                      # a table already ends its block;
                                              # 33 in the bank sit this way
            out.append((label, 'DIV0',
                        'a centred expression runs into the text above it; '
                        'it needs <br />&nbsp; in front of the <div>'))
        if DIV_CLOSE.search(text):
            out.append((label, 'DIV2',
                        'two breaks after </div> -- a block-level <div> '
                        'already breaks the line, so this opens a gap two '
                        'lines tall. ONE <br />'))
        _head = DIVIDER_SPLIT.split(text, 1)
        if len(_head) > 1:
            for _p in SEP_PARA.split(_head[0])[1:]:      # skip the ask itself
                _t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', _p)).strip()
                if WORKING.match(_t):
                    out.append((label, 'SPLIT',
                                'the divider sits too late -- the header carries '
                                'the working, starting "%s"' % _t[:48]))
                    break
        if NBSP_OPEN.search(text):
            out.append((label, 'NBSP',
                        'a blank-line &nbsp; sits directly in front of prose '
                        'and indents it -- close it with <br />'))
        if NBSP_BAD.search(text):
            out.append((label, 'NBSP',
                        '<br /><br />&nbsp;<br /> -- a paragraph break stacked '
                        'in front of the blank-line device'))
    for si, s in enumerate(data.get('steps') or []):
        groups = [(f'steps[{si}]', s.get('answers') or [])]
        for ssi, ss in enumerate(s.get('stepByStep') or []):
            if isinstance(ss, dict):
                groups.append((f'steps[{si}].stepByStep[{ssi}]', ss.get('answers') or []))
        for where, answers in groups:
            for ai, a in enumerate(answers):
                tb = (a or {}).get('textBoxes') or []
                if len(tb) < 2:
                    continue
                if not all(b.get('suffix') for b in tb[:-1]):
                    out.append((f'{where}.answers[{ai}]', 'BOXES',
                                'the boxes sit flush -- every box but the last '
                                'needs ";&nbsp;" or "&nbsp;&nbsp;" in its suffix'))
    return out


def main(paths):
    bad = 0
    skipped = 0
    for p in paths:
        try:
            rows = check(p)
        except NotAQuestion:
            print(f'SKIP  {p.rsplit(chr(47), 1)[-1]} -- a raw scrape, not a writer question')
            skipped += 1
            continue
        name = p.rsplit('/', 1)[-1]
        if not rows:
            print(f'OK    {name}')
            continue
        bad += 1
        print(f'FOUND {name}: {len(rows)}')
        for label, rule, why in rows:
            print(f'   {rule:5} {label}: {why}')
    if skipped:
        print(f'({skipped} file(s) skipped -- see above; they are NOT checked)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
