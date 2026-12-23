#!/usr/bin/env python3
"""elite_a11y_guard.py -- no change may undo an accessibility fix Elite asked for or Hala approved.

WHY (Hala 2026-12-14). Template walks rebuild templates and re-apply them to every block. A rebuild from an old
recipe, a copied block or a new builder step can silently take back a fix Elite approved (the A2 change of
2026-12-13 broke the 'table named once' rule the next day). Each rule below is one approved fix with its source, a
check, and a wrong and a right example.

HOW IT BLOCKS. For every staged tech-block template (tools/tech_block_templates/*.html, *.forms.json) and question
file (BEG3/BEG4 json writer), each rule is run on the HEAD copy and on the staged copy. A finding the staged copy
has and HEAD did not is an ERROR and the commit stops, naming the rule and Elite's note. Old debt never blocks;
only a step backwards does. A new file must have no finding.

    python elite_a11y_guard.py --selftest                 every wrong example is caught, every right one passes
    python elite_a11y_guard.py --repo <QB-source> FILE ... compare staged FILE with HEAD (pre-commit)
    python elite_a11y_guard.py --scan <QB-source>          list current findings on every template and question
    python elite_a11y_guard.py --doc                       print the rule list (references/ELITE_A11Y_RULES.md)

TO CHANGE OR DROP A RULE: quote its source line to Hala, get her words, change the rule, its examples, REQUIRED and
the reference page in ONE commit. Never weaken a check because a block fails it: fix the template.
"""
import argparse
import html as H
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_format_b as V  # noqa: E402


# ---------------------------------------------------------------- documents
def doc_from_template(text, name=""):
    """A template (HTML) or its forms.json as the pieces the rules read: html strings and MathML strings."""
    if name.endswith(".json"):
        try:
            d = json.loads(text)
        except ValueError:
            return {"html": [], "mathml": [], "q": None}
        mm = []
        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k in ("mml", "mathml") and isinstance(v, str):
                        mm.append(v)
                    else:
                        walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
        walk(d)
        return {"html": [], "mathml": mm, "q": None}
    mm = [H.unescape(m) for m in re.findall(r'data-mml="([^"]*)"', text)]
    q = {"steps": [{"solution": text, "answers": []}], "expressions": []}
    return {"html": [text], "mathml": mm, "q": q, "template": True}


def doc_from_question(text):
    try:
        d = json.loads(text)
    except ValueError:
        return {"html": [], "mathml": [], "q": None}
    q = d[0] if isinstance(d, list) and d else d
    if not isinstance(q, dict):
        return {"html": [], "mathml": [], "q": None}
    out = []
    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, str) and "<" in o:
            out.append(o)
    walk(q.get("steps"))
    walk(q.get("questionStatement"))
    mm = [e.get("mathml") or "" for e in q.get("expressions") or [] if isinstance(e, dict)]
    return {"html": out, "mathml": mm, "q": q}


def blocks(doc):
    """(code, html) for every tool-bar tech block in the document."""
    for s in doc["html"]:
        for code in sorted(set(re.findall(r'class="qbx-bar-([A-Za-z0-9]+)"', s))):
            yield code, s


# ---------------------------------------------------------------- rule checks (return a list of finding strings)
def r_panel_tabstop(doc):
    f = []
    for code, s in blocks(doc):
        for d in re.findall(r'<div [^>]*class="[^"]*qbx-pan-%s\b[^"]*"[^>]*>' % code, s):
            if 'tabindex="0"' not in d:
                f.append("block %s: a tool panel is not a Tab stop" % code)
                break
        if ".qbx-pan-%s:focus-visible" % code not in s:
            f.append("block %s: no focus ring on the panel" % code)
    return f


def r_choose_described(doc):
    f = []
    for code, s in blocks(doc):
        radios = re.findall(r'<input\b[^>]*class="qbx-r-%s-[a-z]+"[^>]*>' % code, s)
        if not re.search(r'<span class="sr-only" id="qbx-ch-%s">Choose ' % code, s):
            f.append("block %s: the hidden 'Choose ...' line has no id" % code)
        if any('aria-describedby="qbx-ch-%s"' % code not in r for r in radios):
            f.append("block %s: a tool radio is not described by the 'Choose ...' line" % code)
    return f


def r_radio_ring(doc):
    f = []
    for code, s in blocks(doc):
        for t in re.findall(r'<input\b[^>]*class="qbx-r-%s-([a-z]+)"' % code, s):
            if not re.search(r'input\.qbx-r-%s-%s:focus-visible ~ \.qbx-bar-%s label\.qbx-l-%s-%s\{outline:3px' % (code, t, code, code, t), s):
                f.append("block %s: tool %s has no focus ring" % (code, t))
        if not re.search(r'\.qbx-w-%s input\[type="radio"\]\{position:absolute !important' % code, s):
            f.append("block %s: the tool radios are not kept focusable" % code)
    return f


def r_forced_colors(doc):
    f = []
    for code, s in blocks(doc):
        for t in re.findall(r'<input\b[^>]*class="qbx-r-%s-([a-z]+)"' % code, s):
            if not re.search(r'input\.qbx-r-%s-%s:checked ~ \.qbx-bar-%s label\.qbx-l-%s-%s\{forced-color-adjust:none' % (code, t, code, code, t), s):
                f.append("block %s: tool %s not shown chosen in High Contrast" % (code, t))
    return f


def r_table_named_once(doc):
    f = []
    for s in doc["html"]:
        for d in re.findall(r'<div\b[^>]*tabindex="0"[^>]*>(?=\s*<table\b)', s):
            if 'role="region"' in d or "aria-label" in d:
                f.append("a table scroll box has a role or name of its own: %s" % d[:80])
    return f


def r_scrollbox_tabstop(doc):
    f = []
    for code, s in blocks(doc):
        m = re.search(r'<div class="qbx-pan-%s qbx-p-%s-table"[^>]*>' % (code, code), s)
        if not m:
            continue
        seg = s[m.end():]
        nxt = re.search(r'<div class="qbx-pan-%s qbx-p-%s-' % (code, code), seg)
        seg = seg[:nxt.start()] if nxt else seg
        for w in re.findall(r'<div\b([^>]*)>(?=\s*<table\b)', seg):
            if 'tabindex="0"' not in w:
                f.append("block %s: the table's scroll box is not reachable by keyboard" % code)
    return f


def r_caption_colour(doc):
    f = []
    for code, s in blocks(doc):
        m = re.search(r'<div class="qbx-pan-%s qbx-p-%s-table"[^>]*>' % (code, code), s)
        if not m:
            continue
        for c in re.findall(r"<caption\b([^>]*)>", s[m.end():m.end() + 200000][:200000]):
            if "color:" not in c:
                f.append("block %s: a table caption has no colour of its own (Learn greys it to 4.48:1)" % code)
                break
    return f


def r_link_underline(doc):
    f = []
    for code, s in blocks(doc):
        if "<a " in s and ".qbx-w-%s a{text-decoration:underline" % code not in s:
            f.append("block %s: a link in a card is told by colour alone" % code)
    return f


def r_bar_captions(doc):
    f = []
    for code, s in blocks(doc):
        bar = re.search(r'<div class="qbx-bar-%s">(.*?)</div>' % code, s, re.S)
        if bar and re.search(r'<span class="qbx-(?:lbl|grp)">', bar.group(1)):
            f.append("block %s: a bar caption ('Show:' / 'Technology Instructions:') is spoken" % code)
        if not re.search(r'<span class="sr-only"[^>]*>Choose (?:the|how) ', s):
            f.append("block %s: no spoken 'Choose ...' line before the tools" % code)
    return f


HIDDEN_CODE = re.compile(r'<span aria-hidden="true">((?:(?!</span>).)*?<code>(?:(?!</span>).)*?)</span>', re.S)


HIDDEN_IN_CODE = re.compile(r'<code[^>]*>\s*<span aria-hidden="true">((?:(?!</span>).)*?)</span>', re.S)   # A7, Ch8 walk 2026-12-15


def r_hidden_code_no_math(doc):
    f = []
    for s in doc["html"]:
        for m in list(HIDDEN_CODE.finditer(s)) + list(HIDDEN_IN_CODE.finditer(s)):
            if "@Expression[" in m.group(1) or "<math" in m.group(1) or 'class="qbx-math"' in m.group(1):
                f.append("math inside a hidden typed command: %s" % re.sub(r"<[^>]+>", "", m.group(1))[:70])
    return f


HIDDEN_RESULT = re.compile(r'Result:\s*<span aria-hidden="true">((?:(?!</span><span class="sr-only">).)*)</span>', re.S)


def r_result_no_hidden_math(doc):
    """Learn walk 2 item 3 (Hala 'Yes, apply all three' 2026-12-15): math inside an aria-hidden Result is a Tab stop
    NVDA does not read (team rule 67); the words stay text and each relation with its values is one expression."""
    f = []
    for s in doc["html"]:
        for m in HIDDEN_RESULT.finditer(s):
            if "@Expression[" in m.group(1) or "<math" in m.group(1) or 'class="qbx-math"' in m.group(1):
                f.append("math inside a hidden Result: %s" % re.sub(r"<[^>]+>", "", m.group(1))[:70])
    return f


STAR = re.compile(r'(?<!aria-label="times">)<mo>(?:\*|&#x0*2[aA];|&#0*42;|&ast;)</mo>')


def r_star_times(doc):
    return ["'*' read 'asterisk': %s" % m[:90] for m in doc["mathml"] if STAR.search(m)]


LONE_UPRIGHT = re.compile(r'<mi mathvariant="normal">\s*([A-Z]|@Variable\.(\w+)\[([A-Z]+)\])\s*</mi>')


def r_group_letter(doc):
    """One upright capital with no label is spoken as a unit: A 'amperes', B 'bytes', C 'Celsius' (others 'normal D').
    A unit from the Builder carries class="MathML-Unit" and is not matched; a variable counts only when every version
    holds one capital letter."""
    sets = {v.get("name"): v.get("set") or [] for v in ((doc.get("q") or {}).get("variables") or [])}
    out = []
    for m in doc["mathml"]:
        for tok, name, col in LONE_UPRIGHT.findall(m):
            if name:
                i = 0
                for ch in col:
                    i = i * 26 + ord(ch) - 64
                cells = [str(r[i - 1]) for r in sets.get(name, []) if len(r) >= i]
                if not cells or not all(re.fullmatch("[A-Z]", c) for c in cells):
                    continue
            out.append("upright letter %s has no spoken label" % tok)
    return out


DOTNAME = re.compile(r'(?<!">)<mtext>([A-Z][A-Z0-9]*(?:\.[A-Z0-9]+)+)</mtext>')


def r_dot_names(doc):
    f = ["'%s' read with 'period'" % n for m in doc["mathml"] for n in DOTNAME.findall(m)]
    for s in doc["html"]:
        for tw in re.findall(r'<span class="sr-only"[^>]*>([^<]*)</span>', s):
            for n in re.findall(r"\b[A-Z][A-Z0-9]*\.[A-Z][A-Z0-9.]*\b", tw):
                f.append("spoken twin says '%s' (read 'period')" % n)
            if re.search(r"\binversecdf\b", tw):      # C6, Ch8 walk 2026-12-15: Elite 6.4 note, 'inverse C D F'
                f.append("spoken twin says 'inversecdf' (say 'inverse C D F')")
    return f


# Elite 6.3.CQ3/CQ6/CQ7 2026-12-21 ('"multiplied by 100" ... Every number should be coded as math'). A number a
# student reads in a sentence is a math expression. Not numbers: names and labels (Part 1, TI-84, Value 2, row 1,
# Population 1), years (2026), dates and citations, ordinals (35<sup>th</sup>), table cells, code, figures, spoken twins.
# Minitab's dialog fields "Probability 1" and "Probability 2" are labels too (Hala 2026-12-21 'Yes, both', 8.3.TB9/TB10).
PN_DROP = re.compile(r"<(math|svg|style|code|td|th|kbd)\b.*?</\1>|<span[^>]*class=\"sr-only\"[^>]*>.*?</span>", re.S)
PN_NUM = re.compile(r"(?<![\w.,/:@\[#&-])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![.,]?\d|\w|\s*<sup|-[A-Za-z])")
PN_LABEL = re.compile(r"(?i)(\b(part|step|value|population|sample|group|table|example|figure|section|chapter|lesson|"
                      r"row|column|exercise|version|list|thread|level|option|data set|condition|tab|week|plot|graph|"
                      r"model|case|method|route|line|box|card|panel|stage|phase|round|question|problem|probability|"
                      r"jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec|january|february|march|april|june|july|"
                      r"august|september|october|november|december)\.?|\bTI|\bL|\bC|\bv|\bno\.|\bp\.|\bpp\.)\s*-?$")
# Minitab's Basic Statistics menu names "1 Proportion", "2 Proportions", "1 Variance", "2 Variances" are labels too
# (Hala 2026-12-23 'Yes, both', found on BEG 4e 9.4.RD1/RD2).
PN_MENU = re.compile(r"\s+(?:1 (?:Proportion|Variance)|2 (?:Proportions|Variances))\b")
PN_SKIP_KEYS = {"variables", "expressions", "visuals", "metadata", "objective", "objectiveId", "name", "folder",
                "questionId", "difficulty", "field", "source", "scenario", "id"}


PN_TEXT_KEYS = {"text", "explainError", "hint", "solution", "questionStatement", "questionHeader", "questionTemplate"}


def r_prose_numbers(doc):
    # Questions only (Hala 2026-12-21 'Yes, all as recommended', ch9 QB template sync D-GUARD): a template's numbers in
    # slot labels, math spans and typed values become math expressions in the question, where the rule is checked.
    q = doc["q"]
    if not isinstance(q, dict) or doc.get("template"):
        return []
    f = []

    def walk(o, key=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if k not in PN_SKIP_KEYS and not k.startswith("_"):
                    walk(v, k)
        elif isinstance(o, list):
            for v in o:
                walk(v, key)
        elif isinstance(o, str) and key in PN_TEXT_KEYS:
            t = PN_DROP.sub(" ", o)
            t = re.sub(r"<[^>]*>", " ", t)
            t = re.sub(r"&#?\w+;", " ", t)
            t = re.sub(r"https?://\S+|\S+\.(?:gov|org|com|edu)\S*|doi\S*", " ", t)
            for m in PN_NUM.finditer(t):
                n = m.group(1)
                pre = t[max(0, m.start() - 24):m.start()]
                post = t[m.end():m.end() + 12]
                if n in "12" and PN_MENU.match(" " + t[m.start():m.end() + 14]):
                    continue
                if re.fullmatch(r"(19|20)\d\d", n) or PN_LABEL.search(pre) or re.search(r"[A-Za-z]-$", pre) or \
                        re.match(r"(?i)\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(19|20)\d\d", post):
                    continue
                if re.search(r"(?i)accessed|retrieved|\(\d|vol|patterns|ostrich|journal|proceedings", t[max(0, m.start() - 60):m.end() + 10]):
                    continue
                f.append("plain number '%s' after '%s'" % (n, re.sub(r"\s+", " ", pre).strip()[-20:]))
    walk(q.get("steps"))
    walk(q.get("questionStatement"), "questionStatement")
    walk(q.get("questionHeader"), "questionHeader")
    return f


def r_list_endings(doc):
    """Elite 5.3.TB11-12: every list item but the last ends with ';', the last with '.'."""
    f = []
    for code, s in blocks(doc):
        for ol in re.findall(r"<ol\b[^>]*>(.*?)</ol>", s, re.S):
            if "<ol" in ol:
                continue
            items = re.findall(r"<li\b[^>]*>(.*?)</li>", ol, re.S)
            for i, it in enumerate(items):
                t = re.sub(r'<span class="sr-only"[^>]*>.*?</span>', "", it, flags=re.S)
                t = re.sub(r"<[^>]+>", "", t).replace("&nbsp;", " ").strip()
                if not t:
                    continue
                want = "." if i == len(items) - 1 else ";"
                if not (t.endswith(want) or (want == "." and t.endswith((".)", "?", ".”")))):
                    f.append("block %s: list item %d ends %r, not %r" % (code, i + 1, t[-12:], want))
    return f


def via(fn):
    def run(doc):
        if doc["q"] is None:
            return []
        out = []
        try:
            fn(doc["q"], out)
        except Exception as e:  # a crash is not a pass
            return ["check %s crashed: %s" % (fn.__name__, e)]
        return [re.sub(r"@Expression\[\d+\]", "@Expression[n]", str(x)) for x in out]
    return run


# ---------------------------------------------------------------- the rules
BLOCK = ('<style>.qbx-w-X{display:block}.qbx-w-X input[type="radio"]{position:absolute !important;}'
         '.qbx-w-X input.qbx-r-X-ti:focus-visible ~ .qbx-bar-X label.qbx-l-X-ti{outline:3px solid #1f6fb2;}'
         '/*a11y-2026-12-14*/.qbx-w-X a{text-decoration:underline;}.qbx-pan-X:focus-visible{outline:3px solid #1f6fb2;}'
         '@media (forced-colors: active){.qbx-w-X input.qbx-r-X-ti:checked ~ .qbx-bar-X label.qbx-l-X-ti{forced-color-adjust:none;}}'
         '</style><div class="qbx-w-X"><span class="sr-only" id="qbx-ch-X">Choose the technology instructions for one tool:&nbsp;</span>'
         '<input type="radio" name="mpX" class="qbx-r-X-ti" id="qbx-X-ti" checked aria-describedby="qbx-ch-X">'
         '<div class="qbx-bar-X"><span class="qbx-lbl" aria-hidden="true">Technology Instructions:</span>'
         '<label class="qbx-l-X-ti" for="qbx-X-ti">TI-84</label></div><div class="qbx-pans-X">'
         '<div class="qbx-pan-X qbx-p-X-ti" tabindex="0"><ol><li>Press <b>2nd</b>;</li><li>Read the value.</li></ol>'
         '<a href="https://x" target="_blank">x</a></div></div></div>')


def T(html):
    return doc_from_template(html)


def Q(sol, exprs=(), sets=None):
    q = {"steps": [{"solution": sol, "answers": []}],
         "expressions": [{"index": i, "value": v, "mathml": m} for i, (v, m) in enumerate(exprs)]}
    if sets:
        q["variables"] = [{"name": "V", "set": sets}]
    return doc_from_question(json.dumps(q))


def M(*mathml):
    return {"html": [], "mathml": list(mathml), "q": None}


RULES = [
    dict(id="kbd-panel-tabstop", kind="O keyboard",
         rule="Tab after choosing a tool lands at the top of its instructions: every tool panel is a Tab stop with a focus ring.",
         source="Elite 7.3.RD1/RD2 2026-12-14: 'focus moves only to each technology's name and does not go to that technology's instructions'; "
                "team rule (Finder round 3): 'After choosing a technology, Tab lands on the instructions'; Hala 'Yes, test then apply' 2026-12-14 (A)",
         check=r_panel_tabstop, right=[T(BLOCK)], wrong=[T(BLOCK.replace(' tabindex="0"><ol>', '><ol>'))]),
    dict(id="kbd-choose-described", kind="O keyboard / J speech",
         rule="Each tool radio is described by the block's hidden 'Choose ...' line, so its purpose is heard on every tool.",
         source="WCAG 1.3.1; NVDA heard only 'Table radio button checked 1 of 10' (7.3.RD1, 2026-12-14); Hala 2026-12-14 (B)",
         check=r_choose_described, right=[T(BLOCK)], wrong=[T(BLOCK.replace(' aria-describedby="qbx-ch-X"', ""))]),
    dict(id="kbd-radio-focus", kind="O keyboard",
         rule="The tool radios stay focusable (hidden, not removed) and the focused tool shows a 3px ring.",
         source="F1, Hala 'Yes, apply F1' 2026-12-10 (tested in Learn); WCAG 2.4.7",
         check=r_radio_ring, right=[T(BLOCK)], wrong=[T(BLOCK.replace("{outline:3px solid #1f6fb2;}.qbx-pan", "{}.qbx-pan").replace(":focus-visible ~", ":hover ~"))]),
    dict(id="forced-colours", kind="R colour",
         rule="In Windows High Contrast the chosen tool takes the system highlight colour.",
         source="Team rule 74 'Colour is never the only signal'; Hala 2026-12-14 (C)",
         check=r_forced_colors, right=[T(BLOCK)], wrong=[T(BLOCK.replace("forced-color-adjust:none;", ""))]),
    dict(id="table-named-once", kind="S tables",
         rule="A table's scroll box has no role or name of its own; the table is named once, by its caption.",
         source="Team rule 51 (QA round 6): 'The table is named ONCE, by its caption. The scroll area has no role or aria-label of its own'; Hala 2026-12-14 (D)",
         check=r_table_named_once,
         right=[T('<div class="qbx-ztwrap" tabindex="0"><table><caption>t</caption></table></div>')],
         wrong=[T('<div class="qbx-ztwrap" tabindex="0" role="region" aria-labelledby="c"><table><caption id="c">t</caption></table></div>')]),
    dict(id="table-scrollbox-tabstop", kind="O keyboard / S tables",
         rule="The scroll box round a block's table is reachable by keyboard (tabindex=\"0\").",
         source="A2, Ch5 walk, Hala 'Yes, apply all' 2026-12-13; axe scrollable-region-focusable",
         check=r_scrollbox_tabstop,
         right=[T(BLOCK.replace('<div class="qbx-pan-X qbx-p-X-ti"', '<div class="qbx-pan-X qbx-p-X-table" tabindex="0"><div class="w" tabindex="0"><table><caption style="color:#595959">t</caption></table></div></div><div class="qbx-pan-X qbx-p-X-ti"'))],
         wrong=[T(BLOCK.replace('<div class="qbx-pan-X qbx-p-X-ti"', '<div class="qbx-pan-X qbx-p-X-table" tabindex="0"><div class="w"><table><caption style="color:#595959">t</caption></table></div></div><div class="qbx-pan-X qbx-p-X-ti"'))]),
    dict(id="table-caption-colour", kind="R contrast",
         rule="A block table's caption carries its own colour (#595959, 7:1); Learn greys captions to 4.48:1.",
         source="A1, Ch5 walk, Hala 'Yes, apply all' 2026-12-13; WCAG 1.4.3",
         check=r_caption_colour,
         right=[T(BLOCK.replace('<div class="qbx-pan-X qbx-p-X-ti"', '<div class="qbx-pan-X qbx-p-X-table" tabindex="0"><div tabindex="0"><table><caption style="color:#595959">t</caption></table></div></div><div class="qbx-pan-X qbx-p-X-ti"'))],
         wrong=[T(BLOCK.replace('<div class="qbx-pan-X qbx-p-X-ti"', '<div class="qbx-pan-X qbx-p-X-table" tabindex="0"><div tabindex="0"><table><caption>t</caption></table></div></div><div class="qbx-pan-X qbx-p-X-ti"'))]),
    dict(id="link-underline", kind="N links / R colour",
         rule="A link in a card is underlined, not told by colour alone.",
         source="WCAG 1.4.1, axe link-in-text-block (9.1 Minitab); Hala 2026-12-14 (J)",
         check=r_link_underline, right=[T(BLOCK)], wrong=[T(BLOCK.replace(".qbx-w-X a{text-decoration:underline;}", ""))]),
    dict(id="bar-captions-silent", kind="J doubled speech",
         rule="The bar captions ('Show:', 'Technology Instructions:') are aria-hidden; one spoken 'Choose ...' line goes before the tools.",
         source="S6, NVDA read 'SHOW:TECHNOLOGY INSTRUCTIONS:' (Learn 2026-12-10); Hala 'Yes, apply S6' 2026-12-10",
         check=r_bar_captions, right=[T(BLOCK)], wrong=[T(BLOCK.replace('<span class="qbx-lbl" aria-hidden="true">', '<span class="qbx-lbl">'))]),
    dict(id="hidden-command-no-math", kind="O keyboard / K math",
         rule="A value inside an aria-hidden typed command is plain text; its spoken twin carries the math.",
         source="axe aria-hidden-focus, team rule 67; A3 (5.1.RD2, Hala 2026-12-13); H, Hala 'Yes, allow both' 2026-12-14",
         check=r_hidden_code_no_math,
         right=[T('<span aria-hidden="true"><code>=SUM(A1:A@Variable.V[B])</code></span><span class="sr-only">equals SUM of A1 to A @Expression[3]&nbsp;</span>')],
         wrong=[T('<span aria-hidden="true"><code>=SUM(A1:A@Expression[3])</code></span>'),
                T('<code style="font-family:Consolas,monospace"><span aria-hidden="true">(@Expression[5]*@Expression[2])^2</span><span class="sr-only">open parenthesis, @Expression[5] times @Expression[2], close parenthesis, squared</span></code>')]),
    dict(id="result-no-hidden-math", kind="O keyboard / K math",
         rule="A Result line has no math inside aria-hidden: its words are text and each relation with its values is one expression (an interval is spoken 'the interval from L to U').",
         source="team rule 67; Learn walk 2 (8.1.RD2, 8.3.RD1) item 3, Hala 'Yes, apply all three' 2026-12-15",
         check=r_result_no_hidden_math,
         right=[T('<p><span style="color:#1e7e34;font-weight:600">Result: confidence interval (mean) @Expression[4]</span></p>')],
         wrong=[T('<p><span style="color:#1e7e34;font-weight:600">Result: <span aria-hidden="true">confidence interval (mean) &asymp; (@Expression[4], @Expression[5])</span><span class="sr-only">confidence interval approximately from @Expression[4] to @Expression[5]</span></span></p>')]),
    dict(id="star-is-times", kind="C symbols",
         rule="A typed '*' is read 'times': <mrow aria-label=\"times\"><mo>*</mo></mrow>.",
         source="Elite 3.1.CQ6 2026-08-03 ('the multiplication symbol is read as \"star\" instead of \"times\"'), Elite 5.3.RD2; "
                "markup standards: '* is read times, never star or asterisk'; Hala 2026-12-14 (F)",
         check=r_star_times, right=[M('<math><mn>2</mn><mrow aria-label="times"><mo>*</mo></mrow><mn>3</mn></math>')],
         wrong=[M('<math><mn>2</mn><mo>*</mo><mn>3</mn></math>'), M('<math><mn>9</mn><mo>&#x0002A;</mo><mn>2</mn></math>')]),
    dict(id="dot-is-dot", kind="B period",
         rule="A '.' in a function name is spoken 'dot': <mrow aria-label=\"NORM dot S dot DIST\"> round the name; twins say 'dot'.",
         source="Elite 6.2.RD1 2026-08-19 ('should be read ... as \"Norm dot S dot dist\" rather than \"Norm period S period dist\"'), 19 notes; Hala 2026-12-14 (G); "
                "Desmos 'inversecdf' spoken 'inverse C D F' (Elite 6.4 note, C6 Ch8 walk, Hala 'Yes, apply all' 2026-12-15)",
         check=r_dot_names,
         right=[M('<math><mrow aria-label="T dot INV dot 2T"><mtext>T.INV.2T</mtext></mrow></math>'),
                T('<span class="sr-only">equals NORM dot DIST&nbsp;</span>'),
                T('<span class="sr-only">normaldist, open parenthesis, 0, comma, 1, close parenthesis, dot inverse C D F&nbsp;</span>')],
         wrong=[M('<math><mtext>T.INV.2T</mtext></math>'), T('<span class="sr-only">equals NORM.DIST&nbsp;</span>'),
                T('<span class="sr-only">normaldist, open parenthesis, 0, comma, 1, close parenthesis, dot inversecdf&nbsp;</span>')]),
    dict(id="list-endings", kind="M list dots",
         rule="In a card's step list every item but the last ends with ';' and the last with '.'.",
         source="Elite 5.3.TB11-12 2026-08-13 ('each line should end with punctuation according to our standard'), 21 notes",
         check=r_list_endings, right=[T(BLOCK)], wrong=[T(BLOCK.replace("<b>2nd</b>;</li>", "<b>2nd</b></li>"))]),
    dict(id="sronly-class-only", kind="Q sr-only form",
         rule="sr-only spans are class-only, never inline styles.",
         source="Elite ('use this format instead of adding inline CSS styles to the sr-only span'), 2 notes",
         check=via(V.check_sronly_no_inline_style),
         right=[doc_from_question(json.dumps({"steps": [{"solution": '<span class="sr-only">x</span>'}], "expressions": []}))],
         wrong=[doc_from_question(json.dumps({"steps": [{"solution": '<span class="sr-only" style="position:absolute">x</span>'}], "expressions": []}))]),
    dict(id="function-one-expression", kind="K math", rule="A card writes a function with its arguments as ONE expression.",
         source="Elite 6.2.RD1 2026-11-19 ('Code each function and its arguments as one whole math expression')",
         check=via(V.check_card_function_one_expression),
         right=[Q('<div class="qbx-pan-X">type @Expression[0]</div>', [(r"\text{=NORM.S.DIST}\left(1, TRUE\right)", "")])],
         wrong=[Q('<div class="qbx-pan-X">type <code>=NORM.S.DIST</code>@Expression[0]</div>', [(r"\left(1, TRUE\right)", "")])]),
    dict(id="label-value", kind="G run together", rule="No card field runs into its value: '<label> is <value>'.",
         source="Elite 6.3.CQ6 2026-11-23 ('the label and the value are read back-to-back with nothing between them')",
         check=via(V.check_card_label_value),
         right=[Q('<div class="qbx-pan-X"><b>Excel &middot; Normal</b><ol><li>Enter <b>Mean</b> is @Expression[0].</li></ol></div>', [("216", "")])],
         wrong=[Q('<div class="qbx-pan-X"><b>Excel &middot; Normal</b><ol><li>Enter Mean @Expression[0].</li></ol></div>', [("216", "")])]),
    dict(id="ncr-choose", kind="E notation", rule="nCr is spoken 'n choose r', one way everywhere.",
         source="Elite 4.5.TB35 2026-10-29 ('nCr should be read as \"n choose r\" not \"sub n C sub r\"')",
         check=via(V.check_ncr_spoken_one_way),
         right=[Q('<span class="sr-only">10 choose 3</span>')],
         wrong=[Q('<span class="sr-only">10 n C r 3</span> and 5 choose 2')]),
    dict(id="group-letter-spoken", kind="E notation",
         rule="A single upright capital that names a group is spoken as the letter, never as a unit ('amperes', 'bytes', 'Celsius'): "
              "<mi mathvariant=\"normal\" aria-label=\"A\">A</mi>; a letter from a variable is <mn>@Variable.V[A]</mn>, with no variable in the label.",
         source="Learn check of 3.2.CQ1 2026-12-22 ('SD sub amperes equals dollar sign', 'M sub bytes'); same engine reads 9.4.CQ1-CQ9 "
                "'p sub amperes minus p sub bytes'; Hala 'Yes, fix all ten' 2026-12-22",
         check=r_group_letter,
         right=[M('<math><msub><mi>p</mi><mi mathvariant="normal" aria-label="A">A</mi></msub></math>'),
                M('<math><mi mathvariant="normal">SD</mi><mn>5</mn><mi class="MathML-Unit" mathvariant="normal">A</mi></math>'),
                {"html": [], "mathml": ['<math><mn>@Variable.V[A]</mn></math>'], "q": {"variables": [{"name": "V", "set": [["A"], ["C"]]}]}}],
         wrong=[M('<math><msub><mi>p</mi><mi mathvariant="normal">A</mi></msub></math>'),
                {"html": [], "mathml": ['<math><mi mathvariant="normal">@Variable.V[A]</mi></math>'], "q": {"variables": [{"name": "V", "set": [["A"], ["C"]]}]}}]),
    dict(id="negatives", kind="D negatives", rule="A negative number is read 'negative', never 'minus ... period'.",
         source="Elite 3.2.RD1 2026-09-18 ('read as \"minus 1 period 3 6\" instead of \"negative 1 point 3 6\"'), 20 notes",
         check=via(V.check_signed_number_token),
         right=[Q('<math><mrow><mo>&#x2212;</mo><mn>1.71</mn></mrow></math>')],
         wrong=[Q('<math><mn>-1.71</mn></math>')]),
    dict(id="caption-values-math", kind="K math / H tables",
         rule="A number in a Table-tab caption sentence is a math expression, never a plain @Variable.",
         source="Elite 6.3.CQ3 2026-11-22; Hala 'Keep Elite's note' 2026-12-14 (fix E closed)",
         check=via(V.check_text_variable_number),
         right=[Q('<caption>Table. The row z = @Expression[0]</caption>', [(r"\variable[V][A]", "")], [["1.5"], ["2.1"]]),
                Q('<span aria-hidden="true"><code>=SUM(A1:A@Variable.V[A])</code></span>', [], [["1.5"], ["2.1"]])],
         wrong=[Q('<caption>Table. The row z = @Variable.V[A]</caption>', [], [["1.5"], ["2.1"]])]),
    dict(id="prose-numbers-math", kind="K math as plain text",
         rule="A number a student reads in a sentence (stem, answer, feedback, hint, Solution) is a math expression; "
              "labels (Part 1, TI-84, Value 2, Minitab's 2 Proportions), years, citation dates and ordinals stay plain. Checked on questions only, "
              "number by number (a template's numbers become math expressions in its questions).",
         source="Elite 6.3.CQ3/CQ6/CQ7 2026-12-21 ('Some numbers written in sentences are plain text instead of math, "
                "for example \"multiplied by 100\" ... Every number should be coded as math'); Hala 'Yes, all seven' 2026-12-21; questions only, compared by number: Hala 'Yes, all as recommended' 2026-12-21 (ch9 template sync D-GUARD); Minitab menu names 1 Proportion, 2 Proportions, 1 Variance, 2 Variances stay text: Hala 'Yes, both' 2026-12-23",
         check=r_prose_numbers,
         right=[Q('Remember, not the probability multiplied by @Expression[0].<br />In Part 1, TI-84 shows it; '
                  'enter <b>Value 2</b> is @Expression[0]. <b>Probability 1</b> and <b>Probability 2</b> are both @Expression[0]. Choose <b>1 Proportion</b>, <b>2 Proportions</b>, <b>1 Variance</b> or <b>2 Variances</b>. In 2026 (accessed 5 Dec. 2026), the 35<sup>th</sup> one.',
                  [("100", "<math><mn>100</mn></math>")]),
                doc_from_template('<li>Type <b>Sample 1</b> size 40 (slot label in a template).</li>', "9.2_x.html")],
         wrong=[Q('Remember, not the probability multiplied by 100.<br />'), Q('Compare the 2 proportions.<br />'), Q('A sample of 40 students.<br />')]),
]
REQUIRED = {"kbd-panel-tabstop", "kbd-choose-described", "kbd-radio-focus", "forced-colours", "table-named-once",
            "table-scrollbox-tabstop", "table-caption-colour", "link-underline", "bar-captions-silent",
            "hidden-command-no-math", "star-is-times", "dot-is-dot", "list-endings", "sronly-class-only",
            "function-one-expression", "label-value", "ncr-choose", "group-letter-spoken", "negatives", "caption-values-math", "result-no-hidden-math",
            "prose-numbers-math"}

# Elite's note kinds (Claude outputs/TB_walk_ch7_2026-12-14/a11y_checklist.md, 244 notes) and what covers each.
COVERAGE = {
    "A function names in full (51)": "dot-is-dot, function-one-expression; speech: validator check_function_speech, walk NVDA (nvda_judge S1)",
    "B '.' read period (19)": "dot-is-dot",
    "C symbols ('*', A1:A4, '›', parentheses) (18)": "star-is-times, hidden-command-no-math; walk nvda_judge S4/S5",
    "D negatives (20)": "negatives; walk nvda_judge S6",
    "E notation (nCr, complement) (26)": "ncr-choose, group-letter-spoken; walk NVDA",
    "F acronyms, ordinals (11)": "walk NVDA only (no static form)",
    "G words run together (5)": "label-value; walk nvda_judge S8",
    "H highlighted table order (37)": "caption-values-math, table-named-once; walk T1",
    "I figure alt text (57)": "validator alt-text checks (no figures in tech blocks)",
    "J doubled / phantom speech (30)": "bar-captions-silent, kbd-choose-described; walk nvda_judge S10",
    "K math as plain text (80)": "function-one-expression, caption-values-math, hidden-command-no-math, prose-numbers-math; commit gate (validator)",
    "L letters in <var> (64)": "commit gate (validator <var> checks)",
    "M list endings (21)": "list-endings",
    "N links (29)": "link-underline; validator new-tab checks",
    "O keyboard focus (2)": "kbd-panel-tabstop, kbd-radio-focus, table-scrollbox-tabstop, result-no-hidden-math; walk a11y_walk K1-K8",
    "P display (31)": "walk a11y_walk V2-V4 (reflow, zoom), Learn walk",
    "Q sr-only form (2)": "sronly-class-only",
    "R contrast, colour (0 Elite; team rule)": "table-caption-colour, forced-colours, link-underline; walk axe",
    "S tables (36)": "table-named-once, table-scrollbox-tabstop, table-caption-colour",
}


def run(rule, doc):
    try:
        return rule["check"](doc)
    except Exception as e:
        return ["check crashed: %s" % e]


def selftest():
    bad = []
    ids = {r["id"] for r in RULES}
    if REQUIRED - ids:
        bad.append("rules removed: %s (see TO CHANGE OR DROP A RULE)" % sorted(REQUIRED - ids))
    for r in RULES:
        for w in r["wrong"]:
            if not run(r, w):
                bad.append("%s: a wrong example passes" % r["id"])
        for g in r["right"]:
            got = run(r, g)
            if got:
                bad.append("%s: a right example is flagged: %s" % (r["id"], got[0]))
        if not r["wrong"] or not r["right"]:
            bad.append("%s: no wrong/right example (a check nobody tests can break silently)" % r["id"])
        if not callable(r["check"]):
            bad.append("%s: no check" % r["id"])
    return bad


def findings(text, name):
    doc = doc_from_question(text) if "json writer" in name.replace("\\", "/") else doc_from_template(text, name)
    out = {}
    for r in RULES:
        got = run(r, doc)
        if got:
            out[r["id"]] = got
    return out


def is_target(p):
    p = p.replace("\\", "/")
    if re.search(r"/(_build|_to_delete|_archive|sources)/|\.bak", p):
        return False
    return (p.startswith("tools/tech_block_templates/") and p.endswith((".html", ".forms.json"))) or \
           bool(re.match(r"BEG[34]/json writer/.*\.json$", p))


def compare(repo, files):
    blocked = []
    for p in files:
        if not is_target(p):
            continue
        try:
            new = subprocess.run(["git", "-C", repo, "show", ":" + p], capture_output=True).stdout.decode("utf-8")
        except Exception:
            continue
        old = subprocess.run(["git", "-C", repo, "show", "HEAD:" + p], capture_output=True)
        old = old.stdout.decode("utf-8") if old.returncode == 0 else None
        fn, fo = findings(new, p), (findings(old, p) if old is not None else {})
        for rid, items in fn.items():
            # prose-numbers-math is compared by the number alone, not the text before it (Hala 2026-12-21 D-GUARD):
            # joining two steps changes the 20 characters before a number that was already there.
            key = (lambda it: it.split("' after '")[0]) if rid == "prose-numbers-math" else (lambda it: it)
            before = [key(x) for x in fo.get(rid, [])]
            extra = []
            for it in items:
                if key(it) in before:
                    before.remove(key(it))
                else:
                    extra.append(it)
            if extra:
                r = next(x for x in RULES if x["id"] == rid)
                blocked.append((p, r, extra))
    return blocked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--repo")
    ap.add_argument("--scan")
    ap.add_argument("--doc", action="store_true")
    ap.add_argument("files", nargs="*")
    a = ap.parse_args()
    if a.doc:
        print("# Elite-approved accessibility rules the commit guard keeps\n")
        print("Generated by `elite_a11y_guard.py --doc`. A commit that makes a template or question fail one of these more than its")
        print("committed copy did is blocked. To change one: quote its source to Hala, get her words, change it in one commit.\n")
        print("| Rule | What must hold | Source |\n|---|---|---|")
        for r in RULES:
            print("| `%s` | %s | %s |" % (r["id"], r["rule"].replace("|", "/"), r["source"].replace("|", "/")))
        print("\n## Every kind of Elite note and what covers it\n\n| Elite note kind (notes) | Covered by |\n|---|---|")
        for k, v in COVERAGE.items():
            print("| %s | %s |" % (k, v))
        return 0
    bad = selftest()
    if bad:
        print("elite-a11y-guard: SELF-TEST FAILED")
        for b in bad:
            print("  " + b)
        return 1
    if a.selftest:
        print("elite-a11y-guard: %d rules, self-test passes" % len(RULES))
        return 0
    if a.scan:
        import glob
        tot = {}
        paths = glob.glob(os.path.join(a.scan, "tools", "tech_block_templates", "*")) + \
            glob.glob(os.path.join(a.scan, "BEG*", "json writer", "**", "*.json"), recursive=True)
        for p in paths:
            rel = os.path.relpath(p, a.scan).replace("\\", "/")
            if not is_target(rel):
                continue
            for rid, items in findings(open(p, encoding="utf-8").read(), rel).items():
                tot.setdefault(rid, []).append((rel, len(items)))
        for r in RULES:
            v = tot.get(r["id"], [])
            print("%-26s %4d files %5d findings" % (r["id"], len(v), sum(n for _, n in v)))
        return 0
    if not a.repo:
        ap.error("--repo needed with files")
    # The rule list is kept in QB-source too (tools/elite_a11y_required.txt): dropping a rule takes a change in both repos.
    req = os.path.join(a.repo, "tools", "elite_a11y_required.txt")
    if os.path.exists(req):
        want = {l.split("#")[0].strip() for l in open(req, encoding="utf-8")} - {""}
        gone = want - {r["id"] for r in RULES}
        if gone:
            print("elite-a11y-guard: BLOCKED -- rules in tools/elite_a11y_required.txt are gone from the guard: %s" % sorted(gone))
            return 1
    blocked = compare(a.repo, a.files)
    if not blocked:
        print("elite-a11y-guard: %d staged file(s), no approved accessibility fix undone" % len([f for f in a.files if is_target(f)]))
        return 0
    print("elite-a11y-guard: BLOCKED -- this change undoes an approved accessibility fix")
    for p, r, extra in blocked:
        print("  %s\n    rule %s: %s\n    source: %s" % (p, r["id"], r["rule"], r["source"]))
        for e in extra[:4]:
            print("      - " + e)
        if len(extra) > 4:
            print("      ... %d more" % (len(extra) - 4))
    print("Fix the template or builder (then re-apply), not the rule. To reverse a rule: Hala's words, one commit.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
