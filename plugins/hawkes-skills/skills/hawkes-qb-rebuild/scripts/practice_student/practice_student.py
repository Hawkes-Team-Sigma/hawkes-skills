#!/usr/bin/env python3
"""Practice student: take every version of a Format B question, part by part, and check it.

For every version it reads every screen with that version's words and numbers (stem,
each part, Step-By-Step, hints, feedback, solution) and

  * GRADING (topic calculator): enters each correct answer the way each legitimate route
    produces it (table, TI-84, Excel, ...) and each known wrong answer (a real
    misconception). Every correct one must be graded correct; every wrong one must be
    graded wrong, ideally with its own feedback.
  * TEXT: unfilled values, negative zero, repeated words, gendered wording, number
    agreement around filled-in words, repeated or nearly repeated versions, duplicate
    choices, missing feedback.
  * ENDINGS: the solution ends on the answer the key accepts; the last Step-By-Step
    step lands on the same answer as the part.
  * SAME WORK: every version asks for the same amount of work (the same number of data
    values, the same kind of numbers), so every student is graded on the same task.

Usage:
  practice_student.py QUESTION.json [...] [--spec SPECS.json] [--json OUT.json] [--quiet]

A topic calculator runs when the spec file names the question's topic and where its
inputs are (see topics/). Without one, only the text and ending checks run, and the
report says the grading was not checked.
"""
import argparse

import json
import os
import re
import sys
from collections import Counter
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qrender import Question, settings, accepts, boxes, round_half_up, asked_places, key_places, DATA_TABLE, given_fields, shown_data  # noqa: E402
import topics  # noqa: E402

LEVELS = ('ERROR', 'WARN', 'NOTE')


class Report:
    def __init__(self, q):
        self.q = q
        self.items = []          # (level, code, where, message, versions)
        self._agg = {}
        self.coverage = []       # (unit label, checked by calculator?, quantity)

    def add(self, level, code, where, msg, version=None, example=None):
        """Same finding in many versions is reported once, with the versions listed and
        the first version's numbers as the example."""
        key = (level, code, where, msg)
        if key in self._agg:
            if version is not None:
                self._agg[key][4].append(version)
            return
        if example:
            msg_shown = f'{msg} For example, version {version + 1 if version is not None else ""}: {example}.'
        else:
            msg_shown = msg
        item = [level, code, where, msg_shown, [] if version is None else [version]]
        self._agg[key] = item
        self.items.append(item)

    def counts(self):
        c = Counter(i[0] for i in self.items)
        return {lv: c.get(lv, 0) for lv in LEVELS}


def vlist(vs):
    vs = sorted(set(v + 1 for v in vs))
    if not vs:
        return ''
    if len(vs) > 8:
        return f'versions {", ".join(map(str, vs[:8]))}, ... ({len(vs)} in all)'
    return ('version ' if len(vs) == 1 else 'versions ') + ', '.join(map(str, vs))


# --- generic text checks -------------------------------------------------------------

SPOUSE = re.compile(r"\b(wife|wife's|husband|husband's|boyfriend|girlfriend|fianc[eé]e?)\b", re.I)
PRONOUN = re.compile(r'\b(he|she|him|her|his|hers|himself|herself)\b', re.I)
# Case-sensitive: "of X" followed by a header "x (travelers)" is not a repeat (BEG4 Ch5 walk 5.1-T3, Hala 2026-12-05).
DOUBLED = re.compile(r'\b(\w+)\s+\1\b')
# Left out of the repeated-word check (BEG4 Ch5 walk 5.3-T1, Hala 2026-12-05): math reads one token a line, so
# e^(-lambda) lambda^x reads "lambda lambda"; the tech-block tab bar is followed by its own card heading
# and each panel's tool-name label by the card heading ("Excel" then "Excel . POISSON.DIST"). 129 false WARNs in 5.3.
_DOUBLED_SKIP = (re.compile(r'<math\b.*?</math>', re.S), re.compile(r'@Expression\[\d+\]'),
                 re.compile(r'<div class="qbx-bar[^"]*">.*?</div>', re.S),
                 re.compile(r'<span class="qbx-ph[^"]*">[^<]*</span>'),     # each panel's tool-name label
                 re.compile(r'<(\w+)[^>]*\brole="tablist"[^>]*>.*?</\1>', re.S))


def doubled_source(raw):
    # the field without math and without the tech-block tab bar, for the repeated-word check
    s = str(raw or '')
    for rx in _DOUBLED_SKIP:
        s = rx.sub(' # ', s)
    return s
NEGZERO = re.compile(r'(?<![\w.])[-−]\s?0(?:\.0+)?(?![\d.]*[1-9])(?!\d)')
NUMWORD = re.compile(r'(\d[\d,.]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|'
                     r'thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|'
                     r'sixty|seventy|eighty|ninety|hundred|thousand|[a-z]+-(one|two|three|four|five|six|seven|eight|nine))')
def negative_zero(t):
    """A minus sign in front of a zero, not a subtraction of zero ("5 - 0 = 5" is fine)."""
    for m in NEGZERO.finditer(t):
        before = t[:m.start()].rstrip()
        if before and (before[-1].isalnum() or before[-1] in ')]}'):
            continue                   # a binary minus ("5 - 0", "\right)-0"): zero is being subtracted (TH9 review T3)
        return True
    return False


DOUBLESIGN = re.compile(r'(?<![<>\-])(--|\+\s?-|-\s-|\u2212\s?\u2212)\s?\d')
SINGULAR_VERB = re.compile(r'\s+(is|was|has|does)\b')


def looks_plural(phrase):
    w = re.sub(r'<[^>]+>', '', phrase).strip().split()
    if not w:
        return False
    last = w[-1].lower().strip('.,;:')
    if len(last) < 4 or not last.endswith('s'):
        return False
    return not last.endswith(('ss', 'us', 'is', 'ics', "'s", '’s', 'ous', 'ys'))


NOT_NAMES = {'The', 'A', 'An', 'In', 'On', 'At', 'If', 'For', 'To', 'Since', 'Then', 'Use', 'Let', 'Population',
             'Sample', 'Remember', 'Note', 'Therefore', 'We', 'You', 'It', 'This', 'That', 'Find', 'Construct',
             'Round', 'Assume', 'Using', 'Given', 'Determine', 'Calculate', 'Interpret', 'After', 'When', 'Group',
             'SAT', 'Excel', 'Step', 'Part', 'Enter', 'First', 'Next', 'Read', 'Table', 'Internet'}


try:                                   # pip install english-words
    from english_words import get_english_words_set
    _WORDS = get_english_words_set(['web2', 'gcide'], lower=False)
except Exception:                      # without it, fall back to "capitalized mid-sentence"
    _WORDS = None


IRREGULAR = {'feet', 'men', 'women', 'children', 'people', 'teeth', 'mice', 'geese', 'data'}


def is_name(word, prev):
    if prev in ('Mr', 'Mrs', 'Ms', 'Dr'):
        return True
    if word in NOT_NAMES or word.isupper() or not word[0].isupper():
        return False
    if _WORDS is not None:
        w = word.lower()
        if w in IRREGULAR:
            return False
        roots = [w] + [w[:-len(e)] for e in ('s', 'es', 'ed', 'd', 'ing', 'ly') if w.endswith(e)]
        roots += [r + 'e' for r in roots[1:]]
        return not any(r in _WORDS for r in roots)
    return bool(prev) and prev[0].islower()


def named_before(text, pos, q):
    """Is a person named in the text before this pronoun, or anywhere in the stem?"""
    stem = q.render((q.d.get('questionHeader') or '') + ' ' + (q.d.get('questionStatement') or ''), 0)
    for src in (text[:pos], stem):
        words = [re.sub(r"['\u2019]s$", '', w) for w in re.findall(r"[A-Za-z][A-Za-z'\u2019]*", src)]
        for i, w in enumerate(words):
            if is_name(w, words[i - 1] if i else ''):
                return True
    return False


def text_fields(q, unit, is_sbs):
    """(label, raw html) of every student-facing field of one gradable unit."""
    out = [('question', unit.get('questionStatement') or unit.get('instruction') or unit.get('text'))]
    for k in ('hint', 'solution', 'explainError'):
        if unit.get(k):
            out.append((k, unit[k]))
    if not is_sbs and unit.get('stepByStepHeader'):
        out.append(('Step-By-Step header', unit['stepByStepHeader']))
    for i, a in enumerate(unit.get('answers') or []):
        for k in ('text', 'prefix', 'suffix'):
            if a.get(k):
                out.append((f'answer {i + 1} {k}', a[k]))
        for b in a.get('textBoxes') or []:
            for k in ('prefix', 'suffix'):
                if b.get(k):
                    out.append((f'answer {i + 1} box {k}', b[k]))
        if a.get('explainError'):
            out.append((f'answer {i + 1} feedback', a['explainError']))
    return [(k, v) for k, v in out if v]


def unit_slot_groups(q):
    """{expression index: set of columns} for the house unit form (Elite 6.2.CQ7, BEG4 Ch 7 2026-11-24): a value's
    unit is split over alternative columns, a math unit in \\unit{\\variable[V][X]} or a percent in
    \\mmlToken{mo}{\\variable[V][X]} inside the expression, or a counted noun typed as text right after it
    ('@Expression[8]@Variable.VAR[N]'). Each version fills the slot it needs and leaves the others empty."""
    # the operator slot may carry attributes: \mmlToken{mo}[rspace="thickmathspace"]{...} (1d7d327e)
    unit = re.compile(r'\\(?:unit|mmlToken\{mo\}(?:\[[^\]]*\])?)\{\\variable\[\w+\]\[([A-Z]+)\]\}')
    groups = {}
    for e in q.d.get('expressions') or []:
        cols = set(unit.findall(e.get('value') or ''))
        if cols and str(e.get('index', '')).lstrip('-').isdigit():
            groups[int(e['index'])] = cols
    blob = json.dumps([q.d.get('questionHeader'), q.d.get('questionStatement'), q.d.get('scenario'), q.steps])
    for i, c in re.findall(r'@Expression\[(\d+)\]@Variable\.\w+\[([A-Z]+)\]', blob):
        if int(i) in groups:
            groups[int(i)].add(c)
    return groups


def unit_slot_filled_elsewhere(q, groups, name, row):
    """An empty unit-slot cell is no gap when, in this version, every unit group that holds it has another
    slot filled (the unit is shown there). A version whose slots are ALL empty is still a gap."""
    m = re.fullmatch(r'\w+\[([A-Z]+)\]', name)
    if not m:
        return False
    col = m.group(1)
    mine = [cols for cols in groups.values() if col in cols]
    if not mine:
        return False
    V = (q.d.get('variables') or [{}])[0] or {}
    vname = V.get('name')
    def filled(c):
        v = q.cell(vname, c, row)
        return v is not None and str(v).strip() != ''
    return all(any(filled(c) for c in cols if c != col) for cols in mine)


SIGN_CELL = {'−', '-', '+', '&#x2212;', '&minus;'}
SIGN_WORD = {'negative'}


def sign_column(q, name):
    """A mixed-sign SIGN column is no gap when it is empty (2026-11-12 house form,
    memory mixed-sign-z-sign-column): its cells are only a sign or empty, it is
    never empty in every version, and the question uses it only as the <mo> before
    a magnitude, <mo>@Variable.var[M]</mo><mn>@Variable.var[L]</mn>, where an
    empty <mo> is silent. 4.2.CQ2 var[M] was reported as a gap (2026-12-03).
    Also the '1' of a right tail's '1-' next to such a sign (6.2.RD1, 2026-12-14)."""
    m = re.fullmatch(r'(\w+)\[([A-Z]+)\]', name)
    if not m:
        return False
    vname, col = m.groups()
    vals = [q.cell(vname, col, r) for r in range(q.nver)]
    vals = [('' if v is None else str(v).strip()) for v in vals]
    ref = re.escape('@Variable.%s[%s]' % (vname, col))
    blob = json.dumps(q.d, ensure_ascii=False)
    # the sign as a WORD (" negative" or empty) for a screen-reader caption, 'z =@Variable.VAR[AK] @Expression[31]'
    # (6.2.RD1 walk A35, Hala 2026-12-05): empty is silent for a positive value. Only that word, never every
    # version empty, and used only right before a magnitude expression.
    if all(v in SIGN_WORD or v == '' for v in vals) and any(vals) and not all(vals):
        uses = re.findall(ref + r'(\s*@Expression\[\d+\])?', blob)
        return bool(uses) and all(u for u in uses)
    # the '1' of a '1-' that only a right tail has (6.2.RD1 AK, Ch6 walk C1, Hala 'Yes, fix the gate' 2026-12-14):
    # '=<mn>@Variable.VAR[AK]</mn><mo>@Variable.VAR[AL]</mo>NORM.DIST(...)' is '=1-NORM.DIST' for a right tail and
    # '=NORM.DIST' for a left tail. Silent when empty, like the sign: only '1' or empty, never every version empty,
    # used only as the <mn> right before a sign column's <mo>, and empty in exactly the versions the sign is empty.
    if all(v in ('1', '') for v in vals) and any(vals) and not all(vals):
        uses = re.findall(r'<mn[^>]*>\s*' + ref + r'\s*</mn>\s*<mo[^>]*>\s*@Variable\.%s\[([A-Z]+)\]' % re.escape(vname), blob)
        if not uses or len(uses) != len(re.findall(ref, blob)):
            return False
        for sc in set(uses):
            sv = [('' if v is None else str(v).strip()) for v in (q.cell(vname, sc, r) for r in range(q.nver))]
            if not sign_column(q, '%s[%s]' % (vname, sc)) or [v == '' for v in sv] != [v == '' for v in vals]:
                return False
        return True
    if not all(v in SIGN_CELL or v == '' for v in vals) or all(v == '' for v in vals):
        return False
    uses = re.findall(r'(<mo[^>]*>\s*)?' + ref, blob)
    return bool(uses) and all(u for u in uses)


def source_column(q, name):
    """A real-data SOURCE column is no gap when it is empty in the invented versions
    (BEG4 Ch2 walk, 2.2.TB5 A24, Hala 'Yes, plus all C' 2026-12-05; memory no-made-up-labels:
    only real data get a source line). Every filled cell is a source line, at least one
    version is filled and at least one is empty."""
    m = re.fullmatch(r'(\w+)\[([A-Z]+)\]', name)
    if not m:
        return False
    vname, col = m.groups()
    vals = [q.cell(vname, col, r) for r in range(q.nver)]
    vals = [('' if v is None else str(v).strip()) for v in vals]
    filled = [v for v in vals if v]
    return bool(filled) and len(filled) < len(vals) and all(re.search(r'Source:', v) for v in filled)


def alt_route_column(q, name):
    """A second-route clause column is no gap when it is empty in the versions where the two routes agree
    (4.2.RD1 var[W], BEG4 Ch4 walk, Hala 2026-12-05): every filled cell starts ", or " and names the other
    route's value; some versions are filled and some empty; the question accepts a second answer at credit 100
    (isCorrect false), and a version is empty exactly when that answer equals the key, so the empty clause hides
    nothing. (5.3.TB11/TB12 column K is never empty and needs no exemption.)"""
    m = re.fullmatch(r'(\w+)\[([A-Z]+)\]', name)
    if not m:
        return False
    vname, col = m.groups()
    vals = [q.cell(vname, col, r) for r in range(q.nver)]
    vals = [('' if v is None else str(v)) for v in vals]
    filled = [v for v in vals if v.strip()]
    if not filled or len(filled) == len(vals) or not all(v.startswith(', or ') for v in filled):
        return False
    ref = lambda a: re.fullmatch(r'\\variable\[(\w+)\]\[([A-Z]+)\]', (a.get('value') or '').strip())
    num = lambda x: re.sub(r'<[^>]+>', '', str(x or '')).strip()
    for st in q.d.get('steps', []):
        ans = st.get('answers') or []
        key = [ref(a) for a in ans if a.get('isCorrect')]
        alt = [ref(a) for a in ans if not a.get('isCorrect') and a.get('credit') == 100]
        if len(key) != 1 or not key[0] or not alt or not all(alt):
            continue
        ok = True
        for r, v in enumerate(vals):
            k = num(q.cell(*key[0].groups(), r))
            a = [num(q.cell(*x.groups(), r)) for x in alt]
            try:
                same = all(Decimal(k) == Decimal(y) for y in a)
            except Exception:
                ok = False
                break
            if same != (not v.strip()) or (v.strip() and not any(y in v for y in a)):
                ok = False
                break
        if ok:
            return True
    return False


def check_text(q, rep):
    top = [('stem', q.d.get('questionStatement')), ('header', q.d.get('questionHeader')),
           ('scenario', q.d.get('scenario'))]
    fields = [(w, None, False, k, v) for w, v in [(t[0], t[1]) for t in top] for k in [''] if v]
    for lab, unit, sbs in q.parts():
        for k, v in text_fields(q, unit, sbs):
            fields.append((lab, unit, sbs, k, v))
    seen_pron = set()
    units = unit_slot_groups(q)
    for where, unit, sbs, k, raw in fields:
        place = f'{where} {k}'.strip()
        # number agreement around a filled-in word: "@X is" where X is plural
        for m in re.finditer(r'(@Variable\.\w+\[[A-Z]+\]|@Expression\[\d+\])((?:\s*</?\w+[^>]*>)*)' + SINGULAR_VERB.pattern, raw):
            for row in range(q.nver):
                filled = q.render(m.group(1), row)
                if looks_plural(filled):
                    rep.add('WARN', 'agreement', place,
                            f'"{filled} {m.group(3)}": a plural word is followed by "{m.group(3)}".', row)
        for row in range(q.nver):
            miss = []
            t = q.render(raw, row, miss)
            for mm in miss:
                if unit_slot_filled_elsewhere(q, units, mm, row):
                    continue
                if sign_column(q, mm):
                    continue
                if source_column(q, mm):
                    continue
                if alt_route_column(q, mm):
                    continue
                rep.add('ERROR', 'unfilled', place, f'{mm} has no value, so the student sees a gap.', row)
            # A reference typed inside a Set cell is not filled in by QB: the student sees the raw code
            # (8.1.TB31 v2/4/6/8, 2026-11-21: "last @Variable.VAR[A]'s mean"; no earlier check caught it).
            m3 = re.search(r'@(?:Variable|Expression)\S*', t)
            if m3:
                rep.add('ERROR', 'raw-reference', place,
                        f'shows "{m3.group(0)[:40]}" as text: a reference inside a Set cell is not filled in.', row)
            if negative_zero(t):
                rep.add('ERROR', 'negative-zero', place, 'shows a negative zero.', row)
            m2 = DOUBLESIGN.search(t)
            if m2:
                rep.add('ERROR', 'double-sign', place, 'shows two signs in a row (a minus in front of a negative value).',
                        row, t[max(0, m2.start() - 30):m2.end() + 8].replace('\n', ' '))
            for m in DOUBLED.finditer(re.sub(r'[\d.,]+', '#', q.render(doubled_source(raw), row))):
                if m.group(1) not in ('#', 'that', 'had'):
                    rep.add('WARN', 'doubled-word', place, f'repeats the word "{m.group(1)}".', row)
            s = SPOUSE.search(t)
            if s:
                rep.add('WARN', 'inclusive', place, f'uses "{s.group(1)}"; use a neutral relationship.', row)
            if row == 0:
                for p in PRONOUN.finditer(t):
                    key = (where, p.group(1).lower())
                    if key in seen_pron:
                        continue
                    seen_pron.add(key)
                    if named_before(t, p.start(), q):
                        rep.add('NOTE', 'pronoun', place,
                                f'uses "{p.group(1)}" for a named person; check it is not a generic he or she.')
                    else:
                        rep.add('WARN', 'pronoun', place,
                                f'uses "{p.group(1)}" with no named person before it; make it neutral.')


def check_versions(q, rep):
    rows = next(iter(q.sets.values()), [])
    first = Counter(json.dumps(r, ensure_ascii=False) for r in rows)
    for r, n in first.items():
        if n > 1:
            idx = [i for i, x in enumerate(rows) if json.dumps(x, ensure_ascii=False) == r]
            rep.add('ERROR', 'repeat-version', 'versions', f'versions {", ".join(str(i + 1) for i in idx)} are identical.')
    # nearly the same version: every cell the same once the numbers are masked, so only
    # the counts or measurements change ("4 out of 27 students" vs "4 out of 24")
    def mask(c):
        t = re.sub(r'<[^>]+>', ' ', str(c))
        t = re.sub(r'[-\u2212]?\d[\d,{}.]*', '#', t)
        return ' '.join(NUMWORD.sub('#', w) if NUMWORD.fullmatch(w.lower().strip('.,;:')) else w for w in t.split())
    masked = [tuple(mask(c) for c in r) for r in rows]
    pairs, groups = [], {}
    for i, m in enumerate(masked):
        groups.setdefault(m, []).append(i)
    for idx in groups.values():
        for j in range(1, len(idx)):
            if rows[idx[0]] != rows[idx[j]]:
                pairs.append((idx[0], idx[j]))

    # In a question whose parts are all multiple choice, the numbers rarely change the
    # answer, so a version that differs only in its numbers is the same question again.
    # Where a part asks for a number, the numbers are the question and nothing is reported.
    numbers_matter = any(u.get('answerType') == 'freeResponse' for _, u, _ in q.parts())
    # A question built by changing the numbers of a few scenarios is kept as built (author,
    # 2026-10-25), so that is a NOTE. One stray repeat among distinct scenarios (1.3.PCN6,
    # "ten weeks" vs "five weeks") is a slip, so that is a WARN.
    if pairs and not numbers_matter:
        shown = '; '.join(f'{i + 1} and {j + 1}' for i, j in pairs[:12]) + (' ...' if len(pairs) > 12 else '')
        stray = len(pairs) <= max(1, len(rows) // 10)
        rep.add('WARN' if stray else 'NOTE', 'near-repeat' if stray else 'number-only-versions', 'versions',
                f'{len(pairs)} version(s) repeat another version\'s scenario with only a number changed '
                f'({len(groups)} different scenarios in {len(rows)} versions): {shown}.')


# --- the same work in every version ------------------------------------------------------
# Every version of one question must ask for the same amount of work and the same kind of
# thinking, so every student who gets the question is graded on the same task (author,
# 2026-10-25). A student given 6 data values does less work than one given 8. Versions
# that differ are regrouped into their own question, or their numbers are changed.
#   ERROR  a different number of data values shown (more steps)
#   WARN   negatives or decimals given in some versions only; anything the topic's load()
#          reports differently across versions (for example, a mean that is a whole number
#          in some versions and has decimals in others)

def number_shape(q, row):
    nums = []
    for f in given_fields(q):
        nums += numbers_in(q.render(f, row))
    places = max((max(0, -n.as_tuple().exponent) for n in nums), default=0)
    return {'negative numbers': any(n < 0 for n in nums), 'decimal places in the numbers given': places}


def report_spread(rep, level, code, what, values, explain):
    groups = {}
    for i, v in enumerate(values):
        groups.setdefault(v, []).append(i)
    if len(groups) < 2:
        return
    def say(v):
        return {True: 'yes', False: 'no'}.get(v, str(v)) if isinstance(v, bool) else str(v)
    shown = '; '.join(f'{say(v)} in {vlist(vs)}' for v, vs in sorted(groups.items(), key=lambda g: -len(g[1])))
    rep.add(level, code, 'versions', f'not every version asks for the same work. {what}: {shown}. {explain}')


def check_load(q, rep, topic, spec):
    rows = range(q.nver)
    has_load = topic is not None and hasattr(topic, 'load')
    if not has_load and any(DATA_TABLE.search(f) for f in given_fields(q)):
        report_spread(rep, 'ERROR', 'load-data-size', 'Number of data values shown', [len(shown_data(q, r)) for r in rows],
                      'A version with more values takes more steps; regroup the versions by size.')
    # negatives and decimals change the work only where the student calculates; in an all-choice question
    # (true or false, which statement) the number is part of what is judged, not arithmetic
    calculates = any(u.get('answerType') == 'freeResponse' for _, u, _ in q.parts())
    shapes = [number_shape(q, r) for r in rows] if calculates else []
    for k in shapes[0] if shapes else []:
        report_spread(rep, 'WARN', 'load-numbers', k.capitalize(), [s[k] for s in shapes],
                      'Check that every version asks for the same kind of work; change the numbers or regroup if not.')
    if has_load:
        loads = [topic.load(q, r, spec) for r in rows]
        for k in loads[0] if loads else []:
            lv = 'ERROR' if k.startswith('number of') else 'WARN'
            report_spread(rep, lv, 'load-topic', k[0].upper() + k[1:], [l[k] for l in loads],
                          'Check that every version asks for the same kind of work; change the numbers or regroup if not.')


def check_choices(q, rep):
    for lab, unit, sbs in q.parts():
        if unit.get('answerType') != 'multipleChoice':
            continue
        ans = unit.get('answers') or []
        if not any((a.get('credit') or 0) >= 100 for a in ans):
            rep.add('ERROR', 'no-key', lab, 'no choice gets full credit.')
        for row in range(q.nver):
            texts = [re.sub(r'\s+', ' ', q.render(a.get('text') or '', row)).strip().lower() for a in ans]
            c = Counter(texts)
            for t, n in c.items():
                if n > 1 and t:
                    rep.add('ERROR', 'duplicate-choice', lab, f'two choices read the same: "{t[:70]}".', row)
        if not sbs:
            for i, a in enumerate(ans):
                if (a.get('credit') or 0) == 0 and not (a.get('explainError') or '').strip() and not (unit.get('explainError') or '').strip():
                    rep.add('WARN', 'no-feedback', lab, f'wrong choice {i + 1} has no feedback.')


# --- endings ---------------------------------------------------------------------------

NUM = re.compile(r'(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?')


def numbers_in(text):
    out = []
    for m in NUM.finditer(text.replace('{,}', ',')):
        try:
            out.append(Decimal(m.group(0).replace(',', '').replace('−', '-')))
        except Exception:
            pass
    return out


def primary(unit):
    ans = [a for a in unit.get('answers') or [] if (a.get('credit') or 0) >= 100]
    for a in ans:
        if a.get('isCorrect'):
            return a
    return ans[0] if ans else None


def check_endings(q, rep):
    for st in q.steps:
        lab = f'Part {st.get("step", q.steps.index(st) + 1)}'
        key = primary(st)
        if key is None:
            continue
        sb = st.get('stepByStep') or []
        if isinstance(sb, dict):
            sb = sb.get('Steps') or []
        for row in range(q.nver):
            sol = q.render(st.get('solution'), row)
            tail = sol[-600:]
            if st.get('answerType') == 'freeResponse':
                vals = [q.value(b, row) for b in boxes(key)]
                got = numbers_in(tail)
                for v in vals:
                    if v is not None and not any(abs(g - v) == 0 for g in got) and not any(abs(abs(g) - abs(v)) == 0 for g in got):
                        rep.add('WARN', 'solution-end', lab, 'the solution does not end on the keyed answer.', row, f'keyed {v}')
                if sb:
                    last = sb[-1]
                    lk = primary(last)
                    if last.get('answerType') == 'freeResponse' and lk is not None:
                        lv = [q.value(b, row) for b in boxes(lk)]
                        answers = st.get('answers') or []
                        ans_vals = [(a, [q.value(b, row) for b in boxes(a)]) for a in answers]
                        hit = grade(st, ans_vals, lv, [settings(st, a) for a in answers])
                        if len(lv) == len(vals) and None not in lv and \
                                max([(answers[i].get('credit') or 0) for i in hit], default=0) < 100:
                            rep.add('ERROR', 'sbs-end', lab,
                                    'the last Step-By-Step step lands on an answer the part grades wrong.', row,
                                    f'Step-By-Step gives {", ".join(map(str, lv))}, the part is keyed {", ".join(map(str, vals))}')
            else:
                kt = re.sub(r'\s+', ' ', q.render(key.get('text') or '', row)).strip()
                if kt and re.sub(r'\W', '', kt[:60].lower()) not in re.sub(r'\W', '', tail.lower()):
                    rep.add('WARN', 'solution-end', lab, 'the solution does not end on the keyed choice.', row)


# --- grading -----------------------------------------------------------------------------

def unit_text(q, unit, row):
    t = q.render(unit.get('questionStatement') or unit.get('instruction') or unit.get('text') or '', row)
    pre = ' '.join(q.render((a.get('prefix') or '') + ' ' + ' '.join((b.get('prefix') or '') for b in a.get('textBoxes') or []), row)
                   for a in (unit.get('answers') or [])[:1])
    return t, pre


def grade(unit, ans_vals, student, da_tol):
    """Credits the student would get, and which answers accepted it."""
    hits = []
    for i, (a, vals) in enumerate(ans_vals):
        if vals is None or any(v is None for v in vals) or len(vals) != len(student):
            continue
        da, tol = da_tol[i]
        if all(accepts(s, v, da, tol) for s, v in zip(student, vals)):
            hits.append(i)
    return hits


def check_grading(q, rep, topic, spec):
    for lab, unit, sbs in q.parts():
        if unit.get('answerType') != 'freeResponse':
            judged = False
            if topic is not None:
                for row in range(q.nver):
                    res = topic.check_choice(q, row, unit, spec, lab)
                    if res is None:
                        continue
                    judged = True
                    for lv, code, msg, *ex in res:
                        rep.add(lv, code, lab, msg, row, ex[0] if ex else None)
            rep.coverage.append((lab, judged, 'multiple choice'))
            continue
        answers = unit.get('answers') or []
        da_tol = [settings(unit, a) for a in answers]
        if topic is None:
            rep.coverage.append((lab, False, ''))
            continue
        # which quantity does this unit ask for? text first, then the keyed values
        texts = unit_text(q, unit, 0)
        fam_text = topic.family_of_text(*texts)
        nbox = len(boxes(answers[0])) if answers else 1
        match = Counter()
        def allq(row):
            Q = dict(topic.quantities(q, row, spec))
            if hasattr(topic, 'extra'):
                Q.update(topic.extra(q, row, spec, unit))
            return Q
        for row in range(q.nver):
            Q = allq(row)
            key = primary(unit)
            kv = [q.value(b, row) for b in boxes(key)] if key else None
            if not kv or any(v is None for v in kv):
                continue
            p = key_places(kv)
            for name, item in Q.items():
                val = item['value'] if isinstance(item['value'], tuple) else (item['value'],)
                if len(val) != len(kv):
                    continue
                if all(round_half_up(v, p) == k for v, k in zip(val, kv)):
                    match[name] += 1
        # a key the core cannot read (a list in one box) counts as checked only when the topic
        # says it grades that screen itself, version by version, in check_version
        covered = topic.covers(q, unit, spec) if not match and hasattr(topic, 'covers') else None
        if covered:
            rep.coverage.append((lab, True, covered))
            continue
        if not match:
            rep.coverage.append((lab, False, fam_text or ''))
            rep.add('NOTE', 'unchecked', lab,
                    f'the calculator has no quantity that matches this key ({texts[1] or texts[0][-60:]}); its grading was not checked.')
            continue
        Q0 = allq(0)
        # several quantities can share the key's value (the population variance is also "the sample
        # variance divided by n"): prefer the one the screen asks for, then a correct route
        top = max(match.values())
        name = sorted([k for k, v in match.items() if v == top],
                      key=lambda k: (Q0[k]['family'] != fam_text, Q0[k]['kind'] != 'right'))[0]
        fam = Q0[name]['family']
        rep.coverage.append((lab, True, Q0[name]['label']))
        if Q0[name]['kind'] == 'wrong':
            rep.add('ERROR', 'key-is-misconception', lab,
                    f'the key matches a wrong answer: {Q0[name]["label"]}.')
        if fam_text and fam_text != fam:
            rep.add('ERROR', 'asks-other-quantity', lab,
                    f'the part asks for the {topic.FAMILY[fam_text]}, but its key is the {topic.FAMILY[fam]}.')
        # now take the part, version by version, the way a student would
        for row in range(q.nver):
            text = ' '.join(unit_text(q, unit, row))
            Q = allq(row)
            if hasattr(topic, 'restrict'):
                Q = topic.restrict(Q, text)
            places = asked_places(text)
            ans_vals = [(a, [q.value(b, row) for b in boxes(a)]) for a in answers]
            key = primary(unit)
            kv = [q.value(b, row) for b in boxes(key)] if key else []
            if places is None:
                # the question says nothing about rounding: the student types the value as worked out, and Learn
                # rounds it to the step's DecimalAccuracy; so round to that, never to fewer places
                # than it (a key of 95 at one decimal place still accepts 99.7 as the 99.7 answer)
                places = key_places(kv)
                md_da = str((unit.get('metadata') or {}).get('DecimalAccuracy') or '')
                if md_da.isdigit() and not re.search(r'\bround', text, re.I):
                    places = max(places, int(md_da))
            for qn, item in Q.items():
                if item['family'] != fam:
                    continue
                val = item['value'] if isinstance(item['value'], tuple) else (item['value'],)
                if len(val) != nbox:
                    continue
                student = [v if places == 'exact' else round_half_up(v, places) for v in val]
                hit = grade(unit, ans_vals, student, da_tol)
                credit = max([(answers[i].get('credit') or 0) for i in hit], default=0)
                shown = ', '.join(map(str, student))
                if item['kind'] == 'other':
                    continue
                if item['kind'] == 'right':
                    if credit < 100:
                        rep.add('ERROR', 'right-graded-wrong', lab,
                                f'{item["label"]} is graded wrong.', row, shown)
                else:
                    # a wrong answer that equals ANY legitimate route at this precision cannot be told apart
                    legit = [n for n, it in Q.items() if it['kind'] in ('right', 'other') and it['family'] == fam]
                    same_as_right = any(
                        [round_half_up(v, places) if places != 'exact' else v
                         for v in (Q[n]['value'] if isinstance(Q[n]['value'], tuple) else (Q[n]['value'],))] == student
                        for n in legit)
                    if credit > 0 and not same_as_right:
                        rep.add('ERROR', 'wrong-graded-right', lab,
                                f'{item["label"]} gets credit.', row, f'{shown} gets {credit}%')
                    elif credit > 0 and same_as_right:
                        # the mistake rounds to the correct answer, so a student who made it is graded
                        # correct. This is what the practice student exists to catch (author,
                        # 2026-10-25, BEG3 3.2.PCN31): report it, never skip it. Only a mistake that
                        # equals the correct value exactly, before rounding (all values equal, so
                        # dividing by n or n - 1 gives 0), is not a grading problem.
                        exact = any(abs(float(a) - float(b)) < 1e-12
                                    for n in legit for a, b in zip(val, Q[n]['value'] if isinstance(Q[n]['value'], tuple) else (Q[n]['value'],)))
                        # Exact equality is exempt only when the topic marks the quantity 'degenerate' (all values
                        # equal, so dividing by n or n - 1 gives 0). Without the mark the exemption hid 5.1.CQ2's
                        # plain mean = E(X) in 7 versions (BEG4 Ch5 walk 5.1-T1, Hala 2026-12-05).
                        degenerate = item.get('degenerate', False)
                        if (not exact or not degenerate) and 'precision' not in item.get('tags', ()):  # a rounding slip is not a wrong method
                            rep.add('ERROR', 'mistake-rounds-to-key', lab,
                                    f'{item["label"]} rounds to the correct answer, so a student who makes this mistake '
                                    f'is graded correct. Change this version\'s data.', row, f'{shown} gets {credit}%')
                    elif credit == 0 and not hit and not sbs and item.get('feedback_expected'):
                        rep.add('NOTE', 'general-feedback', lab,
                                f'{item["label"]} gets only the general feedback.', row)
    if topic is not None:
        for row in range(q.nver):
            for lv, code, where, msg, *ex in topic.check_version(q, row, spec):
                rep.add(lv, code, where, msg, row, ex[0] if ex else None)


# --- driver --------------------------------------------------------------------------------
TOOL_NAMES = {'ti': 'TI-84', 'xl': 'Excel', 'ds': 'Desmos', 'r': 'R', 'mt': 'Minitab', 'rg': 'Rguroo',
              'sp': 'SPSS', 'jmp': 'JMP', 'hk': 'Hawkes', 'tbl': 'Table', 'table': 'Table'}


CARD_REL = re.compile(r'^\s*([^=]+?)\s*(?:=|\\approx)\s*\{?(\\variable\[\w+\]\[[A-Z]+\])\}?\s*$')


def _lhs_key(s):
    """A relation's left side reduced for comparison: n, \\left(n\\right) and {n} are the same quantity."""
    return re.sub(r'\\left|\\right|\\displaystyle|\\,|\\:|\\ |[\s{}()]', '', s or '')


def answer_quantity(key, E):
    """The quantity the answer box asks for, from a prefix expression 'X=' ('E=', 'n=', 't_{\\alpha/2}='), or None."""
    refs = re.findall(r'@Expression\[(\d+)\]', str(key.get('prefix') or ''))
    if len(refs) != 1:
        return None
    m = re.fullmatch(r'\s*([^=]+?)\s*=\s*', (E.get(int(refs[0])) or {}).get('value') or '')
    return _lhs_key(m.group(1)) if m else None


def card_values(q, unit, key, E):
    """[(tool, [value refs])]: what each technology card in this unit's Solution shows as 'X = value' or
    'X ~ value'. When the answer box names its quantity in a prefix ('E =', 'n ='), only a relation for THAT
    quantity is the card's answer; a card that finds a critical value on the way to E, or shows an input typed
    into the tool ('(1 - c)/2 = 0.05', 'E = 0.03'), shows no answer and is not graded (BEG4 Ch 8, 2026-11-21:
    once those relations went through the Expression Builder they were read as answers and reported as graded
    wrong). Without such a prefix every relation counts, as before."""
    sol = unit.get('solution') or ''
    want = answer_quantity(key, E)
    cards = []
    for m in re.finditer(r'<div class="qbx-pan-[\w-]+ qbx-p-[\w]+-(\w+)">', sol):
        # the panel ends at its own closing </div>; text after the widget is not on the card
        depth, pos = 1, m.end()
        for t in re.finditer(r'<div\b|</div>', sol[m.end():]):
            depth += 1 if t.group(0) != '</div>' else -1
            if depth == 0:
                pos = m.end() + t.start()
                break
        refs = [E.get(int(r)) for r in re.findall(r'@Expression\[(\d+)\]', sol[m.end():pos])]
        rels = [CARD_REL.match(e['value']) for e in refs if e and CARD_REL.match(e['value'])]
        vals = [r.group(2) for r in rels if want is None or _lhs_key(r.group(1)) == want]
        if vals:
            cards.append((m.group(1), vals))   # a card may show several values; one must be the answer
    return cards


def check_tech_cards(q, rep):
    """Every technology card's final value must grade as correct (author, 2026-10-25): the
    value a card shows, rounded as the stem asks (to the places the key shows) and entered in
    the answer box, is graded exactly as Learn does. A card whose number does not match the
    answer key is an ERROR."""
    E = {int(e['index']): e for e in (q.d.get('expressions') or []) if str(e.get('index', '')).lstrip('-').isdigit()}
    for lab, unit, sbs in q.parts():
        sol = unit.get('solution') or ''
        if 'qbx-p-' not in sol or unit.get('answerType') != 'freeResponse':
            continue
        key = primary(unit)
        if not key or len(boxes(key)) != 1:
            continue
        da, tol = settings(unit, key)
        cards = card_values(q, unit, key, E)
        if not cards:
            continue
        bad = {}
        for row in range(q.nver):
            kv = q.value(boxes(key)[0], row)
            if kv is None:
                continue
            for tool, refs in cards:
                vs = [q.value(r, row) for r in refs]
                vs = [v for v in vs if v is not None]
                # the student rounds the card's value as the stem asks, to the places the key shows
                # (one more place than the data, per version, in 3.2: author, 2026-10-25)
                kp = key_places([kv])
                # a part with several 100% answers (table and technology) accepts the card when any one of them
                # does, as Learn grades it; checking only the first key reported every table card as wrong
                keys = [(q.value(boxes(a)[0], row), settings(unit, a)) for a in unit.get('answers') or []
                        if (a.get('credit') or 0) >= 100 and len(boxes(a)) == 1]
                keys = [(k, s) for k, s in keys if k is not None] or [(kv, (da, tol))]
                if vs and not any(accepts(round_half_up(v, kp), k, d, t) for v in vs for k, (d, t) in keys):
                    bad.setdefault(tool, []).append((row, vs[-1], kv))
        for tool, hits in bad.items():
            row, v, kv = hits[0]
            rep.add('ERROR', 'tech-card-grades-wrong', lab,
                    'the %s card shows a value that is graded wrong (the student entering it is marked wrong).'
                    % TOOL_NAMES.get(tool, tool), row, '%s against the key %s; %d version(s)' % (v, kv, len(hits)))
        rep.coverage.append((lab + ' technology cards', True, '%d cards' % len(cards)))


def run(path, specs):
    q = Question(path)
    rep = Report(q)
    spec = specs.get(os.path.basename(path)) or specs.get(q.name)
    topic = topics.get(spec.get('topic')) if spec else None
    check_text(q, rep)
    check_versions(q, rep)
    check_load(q, rep, topic, spec)
    check_choices(q, rep)
    check_endings(q, rep)
    check_grading(q, rep, topic, spec)
    check_tech_cards(q, rep)
    if topic is None:
        rep.add('NOTE', 'no-calculator', 'grading',
                'no topic calculator for this question, so correct and wrong answers were not tried.')
    return rep


def print_report(rep, quiet=False):
    c = rep.counts()
    checked = sum(1 for _, ok, _ in rep.coverage if ok)
    print(f'== {rep.q.name}: {c["ERROR"]} errors, {c["WARN"]} warnings, {c["NOTE"]} notes; '
          f'{rep.q.nver} versions; calculator checked {checked} of {len(rep.coverage)} answer screens')
    unchecked = [lab for lab, ok, _ in rep.coverage if not ok]
    if unchecked and not quiet:
        print('   not checked by the calculator: ' + ', '.join(unchecked))
    for lv in LEVELS:
        if quiet and lv == 'NOTE':
            continue
        for level, code, where, msg, vs in rep.items:
            if level == lv:
                print(f'  {level:5} {where}: {msg} {("(" + vlist(vs) + ")") if vs else ""}')


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--spec', default=None)
    ap.add_argument('--json', default=None)
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args(argv)
    specs = json.load(open(a.spec, encoding='utf-8')) if a.spec else {}
    out, bad = [], 0
    for p in a.paths:
        rep = run(p, specs)
        print_report(rep, a.quiet)
        bad += rep.counts()['ERROR']
        out.append({'name': rep.q.name, 'file': p, 'versions': rep.q.nver,
                    'coverage': rep.coverage,
                    'findings': [{'level': l, 'code': c, 'where': w, 'message': m,
                                  'versions': [v + 1 for v in sorted(set(vs))]} for l, c, w, m, vs in rep.items]})
    if a.json:
        json.dump(out, open(a.json, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
