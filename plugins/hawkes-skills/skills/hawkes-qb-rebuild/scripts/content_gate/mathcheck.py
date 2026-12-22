"""Math through the Expression Builder: checks the gate fails on (2026-11-17, Hala: "I still see some numbers not in
expression builder"). The house validator reports these only as warnings, and it reads the TEMPLATE, so a number that
reaches the student through a version's cell is invisible to it. Three sources:

1. validator warnings of the math kinds (MATH_WARN): numbers/operators left in prose, sub/superscripts typed as HTML,
   short forms typed as letters (IQR), single letters with no tag (p-value, y-hat), maths as plain text in a prefix,
   numeric columns used raw in tutor prose, an operator in prose between expressions, a value's unit as plain text
   (not 'degrees' of freedom, which is not a unit).
2. numbers placed in prose: an @Variable outside every expression, MathML, table and code whose cell is a number in
   any version (the student sees a plain number; 54000 with no comma).
3. split cells: a <mtext>@Variable</mtext> that is a direct child of an element needing a fixed number of children
   (mfrac, msub, msup, msubsup, mover, munder, munderover, mroot) while its cell holds more than one token in some
   version ('13+19+22'): Learn splits it, the element breaks and MathJax prints its name in yellow ('mfrac').
   Also any of those elements with the wrong number of children in the stored MathML.
"""
import json, re
import xml.etree.ElementTree as ET

MATH_WARN = re.compile(r"remain in prose|typed as HTML|typed as letters|carries no tag|maths as plain text|"
                       r"NUMERIC column used raw|operator sits in prose between expression|as plain text — a symbol|"
                       r"unit word '(?!degrees)|calculation line does not evaluate|the calculation ends .* if it is rounded|before a rounded value|before an exact value|between two exact forms")
ARITY = {'mfrac': 2, 'msub': 2, 'msup': 2, 'msubsup': 3, 'mover': 2, 'munder': 2, 'munderover': 3, 'mroot': 2}
# a number needs a digit: a separator cell (',' between two expressions, 7.2.CQ3 2026-12-03) is not one
NUM = re.compile(r'^\s*-?(?=[\d,{}]*\d)[\d,{}]+(\.\d+)?\s*%?\s*$')
ONE = re.compile(r'^-?\d+(\.\d+)?$')
VAR = re.compile(r'@Variable\.\w+\[([A-Z]+)\]')


def rows(q):
    """The version table; a question with no versions (an RD question with fixed values: 'variables': [])
    is one version with no cells, so its @Expression checks still run (crashed with IndexError, BEG4 Ch 7
    RD questions, 2026-11-18)."""
    v = (q.get('variables') or [{}])[0] or {}
    return v.get('set') or [[]]


def col(c):
    return sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(c))) - 1


def _fields(q):
    yield 'questionHeader', q.get('questionHeader') or ''
    yield 'questionStatement', q.get('questionStatement') or ''
    for i, st in enumerate(q['steps']):
        for k in ('questionStatement', 'questionTemplate', 'hint', 'solution', 'explainError'):
            yield 'Part %d %s' % (i + 1, k), st.get(k) or ''
        for j, a in enumerate(st.get('answers') or []):
            yield 'Part %d answer %d feedback' % (i + 1, j + 1), a.get('explainError') or ''
            if st.get('answerType') != 'freeResponse':
                yield 'Part %d choice %d' % (i + 1, j + 1), a.get('text') or ''


def numbers_in_prose(q):
    S = rows(q)
    out = []
    for where, s in _fields(q):
        # math, tables, code, scripts (the QML graph settings) and SVG drawings are not prose; nor is a hidden typed
        # command (Fix H, Hala 2026-12-14: a value in it is plain typed text, its spoken twin carries the math)
        prose = re.sub(r'<math.*?</math>|<table.*?</table>|<samp>.*?</samp>|'
                       r'<span aria-hidden="true"><code\b[^>]*>.*?</code></span>|<code\b[^>]*><span aria-hidden="true">.*?</span>|<script.*?</script>|<svg.*?</svg>|<graph.*?</graph>',
                       ' ', s, flags=re.S)
        seen = set()
        for m in VAR.finditer(prose):
            c = m.group(1)
            if c in seen:
                continue
            seen.add(c)
            # a cell placed right after 'Source:'/'Sources:' in the text is the citation itself (one source line per
            # version, BEG4 3.3.RD1, Ch3 walk 2026-12-05): its years and report titles are citation text, never a
            # quantity, like a source line written inside a cell (exempt below)
            if re.search(r'Sources?:\s*(?:<[^>]+>\s*)*$', prose[:m.start()]):
                continue
            vals = [r[col(c)] for r in S if col(c) < len(r)]
            nums = [i + 1 for i, v in enumerate(vals) if NUM.match(str(v))]
            # years stay plain text (Hala 2026-11-24; validator 1.71.83): a column of years only is not math
            if nums and all(re.fullmatch(r'(1[89]|20)\d\d', str(vals[i - 1]).strip()) for i in nums):
                nums = []
            if nums:
                out.append((where, 'column %s is a number (e.g. %r) placed as plain text; build it as an expression'
                            % (c, vals[nums[0] - 1]), nums))
                continue
            # a text cell with a number in its prose ('Table D does not list 42 degrees of freedom', '13 patients'):
            # the number reaches the student as plain text; inline MathML in the cell (<math><mn>42</mn></math>) fixes it
            def bare(v):
                # a figure's description (<div id=.. class="sr-only"> after the <svg>) is the spoken copy of the
                # drawing: exempt like the tick labels (house rule §11 Group B)
                # either attribute order: our figures write class before id (BEG4 6.2/6.5, 2026-11-18)
                # a picture (<img aria-describedby=..>) followed by its description counts too (DIS 4e 3.4.8)
                t = re.sub(r'(</svg>|</graph>|</span>|<img\b[^>]*>)\s*<div\b(?=[^>]*\bid="[^"]+")(?=[^>]*\bclass="[^"]*sr-only[^"]*")[^>]*>.*?</div>',
                           r'\1', str(v), flags=re.S)
                # a name with a number in it in the house spoken form, <span aria-hidden="true">PM2.5</span>
                # <span class="sr-only">P M 2.5</span> (like CO2 "C O 2"): a name, not a quantity; the shown copy is
                # already exempt (a digit after a letter), so drop its spelled-out twin (6.2.CQ8 v4, Ch6 walk 2026-12-05)
                t = re.sub(r'(<span aria-hidden="true">\s*[A-Z][A-Za-z]*\d[\d.]*\s*</span>)\s*<span class="sr-only">[^<]*</span>',
                           r'\1', t)
                # a source line in a cell (real-data versions only, 2.2.TB5 column M, BEG4 Ch2 walk 2026-12-05):
                # its dates and report numbers are citation text, like a fixed source line, never a quantity
                # "Sources:" (two cited sources, 5.1.RD1 v3-v5, BEG4 Ch5 walk 2026-12-05) is the same citation text
                t = re.sub(r'Sources?:.*?(?=</small>|</em>|</p>|$)', ' ', t, flags=re.S)
                # a <style> block is CSS (nth-child(10)), never shown as text
                t = re.sub(r'(\d)<sup>(st|nd|rd|th)</sup>', r'\1\2', t)   # 5<sup>th</sup> is an ordinal too
                t = re.sub(r'<style.*?</style>|<math.*?</math>|<table.*?</table>|<samp>.*?</samp>|'
                           r'<span aria-hidden="true"><code\b[^>]*>.*?</code></span>|<code\b[^>]*><span aria-hidden="true">.*?</span>|<script.*?</script>|<svg.*?</svg>|<graph.*?</graph>|'
                           r'<[^>]+>|&[a-z#0-9]+;', ' ', t, flags=re.S)
                t = re.sub(r'\b\d+(\.\d+)?(st|nd|rd|th)\b', ' ', t)   # ordinals stay plain (house rule), 2.5th too
                # a group label ('Layout 1', 'App 2', 'Drug A') is a name, not a quantity (9.2 walk item 43, 2026-12-11)
                t = re.sub(r'\b(?:Layout|App|Setting|Font|Model|Method|Plan|Drug|Chair|Brand|Group)\s+\d\b', ' ', t)
                # a calendar date stays plain like its year: a day or day range right after a month name ('May 27',
                # 'May 10-16'), BEG4 3.1.RD1 / 3.2.RD1. Before the
                # under-10 rule, which would take the '1' out of 'November 1 to 7, 2021' and leave the 7 (BEG4 1.1.RD1)
                t = re.sub(r'\b(January|February|March|April|May|June|July|August|September|October|November|December|'
                           # entities are already spaces here (May&nbsp;10&ndash;16), and a spoken copy may follow
                           # ('10 to 16'), so the day list takes spaces, dashes and 'to' between days
                           r'Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\.?\s+\d{1,2}(?:\s*(?:[–—-]|to)?\s*\d{1,2}\b)*\b',
                           r'\1 ', t)
                # a whole number under 10 before a word stays plain, unless the word is a unit (house rule,
                # residual_maths_audit 1.71.88)
                t = re.sub(r'(?<![\w.,$&;−-])\b\d\b(?![.,]\d)(?=\s+(?!(?:seconds?|minutes?|hours?|days?|weeks?|months?|'
                           r'years?|inch(?:es)?|feet|foot|pounds?|ounces?|miles?|percent|degrees?|grams?|kilograms?|liters?|'
                           r'meters?|dollars?|cents?|kg|g|mg|cm|mm|km|lb|oz|ml|mL)\b)[a-z])', ' ', t)
                # years stay plain text (Hala 2026-11-24): a 4-digit year after a year word or a comma, so a count
                # such as '1500 patients' is still caught
                t = re.sub(r'(\b(?:in|since|from|to|of|by|for|during|and|through|until|before|after|between|year|years|'
                           r'January|February|March|April|May|June|July|August|September|October|November|December|'
                           r'Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec|spring|summer|fall|autumn|winter|the)\.?\s+|,\s*|\(\s*|'
                           r'[a-z]-)'
                           r'(1[89]|20)\d\d(?![\w]|[.,]\d)', r'\1 ', t, flags=re.I)
                # the citation form puts the day first ('21 July 2023', source-line-form, BEG4 1.3.RD1)
                t = re.sub(r'\b\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December|'
                           r'Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\b', ' ', t)
                t = re.sub(r'\b(Part|Step|Table|Example|Chapter|Section)\s+\d+', ' ', t)   # labels, not math
                # a number that is part of a name ('Order 52', 'Station 14', 'Seedling 27'): a capitalised noun
                # followed by its ID number, not a quantity (BEG4 3.3.TB40)
                t = re.sub(r'\b(Order|Station|Seedling|Casting|Batch|Lot|Unit|Room|Store|Route|Gate|Plot|Bin|'
                           r'Sample|Specimen|Patient|Item|Case|Ward|Line|Machine|Truck|Bus|Flight|Shift|Team|Group|'
                           r'Building|Site|Box|Bed|Lane|Field|Tank|Well|Pump)\s+#?\d+\b', ' ', t)
                return re.search(r'(?<![\w.])\d+(\.\d+)?(?![\w])', t)
            txt = [i + 1 for i, v in enumerate(vals) if not NUM.match(str(v)) and bare(v)]
            if txt:
                ex = bare(vals[txt[0] - 1]).group(0)
                out.append((where, 'column %s is text with a plain number in it (e.g. %r in %r); put the number in '
                            'MathML inside the cell' % (c, ex, re.sub(r'<[^>]+>', '', str(vals[txt[0] - 1]))[:60]), txt))
    return out


def structure(q):
    S = rows(q)
    out = []
    for e in q.get('expressions') or []:
        x = re.sub(r'xmlns="[^"]*"|<!--.*?-->', '', e.get('mathml') or '', flags=re.S)
        if not x:
            continue
        try:
            root = ET.fromstring(re.sub(r'&(?!amp;|lt;|gt;|quot;|#)', '&amp;', x))
        except ET.ParseError as err:
            out.append(('expression %s' % e['index'], 'MathML does not parse (%s)' % err, None))
            continue
        # a cell holding a LaTeX command ('6\text{, }16') inside the MathML renders BLANK in Learn (seen 2026-11-17,
        # 10.3.Bonus3 tutor setup); a plain subscript cell ('Q_{3}') renders correctly, so only commands fail
        for mt in root.iter('mtext'):
            m = mt.text and re.fullmatch(r'\s*@Variable\.\w+\[([A-Z]+)\]\s*', mt.text)
            if m:
                c = m.group(1)
                vals = [r[col(c)] for r in S if col(c) < len(r)]
                bad = [i + 1 for i, v in enumerate(vals) if re.search(r'\\[a-zA-Z]+', str(v))]
                if bad:
                    out.append(('expression %s' % e['index'], 'column %s holds a LaTeX command (e.g. %r); Learn shows the '
                                'formula blank: put plain values in the cell or show the data another way' % (c, vals[bad[0] - 1][:40]), bad))
        for el in root.iter():
            n = ARITY.get(el.tag)
            if n is None:
                continue
            kids = list(el)
            if len(kids) != n:
                out.append(('expression %s' % e['index'], '%s has %d parts (needs %d)' % (el.tag, len(kids), n), None))
            for ch in kids:
                m = None
                m = ch.tag == 'mtext' and ch.text and re.fullmatch(r'\s*@Variable\.\w+\[([A-Z]+)\]\s*', ch.text)
                if m:
                    c = m.group(1)
                    vals = [r[col(c)] for r in S if col(c) < len(r)]
                    bad = [i + 1 for i, v in enumerate(vals)
                           if str(v).strip() and not ONE.match(str(v).strip().replace('{,}', '')) and NUM.match(str(v)) is None
                           and re.search(r'[+\-*/×,\s()]', str(v).strip()[1:] if str(v).strip().startswith('-') else str(v))]
                    if bad:
                        out.append(('expression %s' % e['index'], 'column %s (e.g. %r) splits inside %s in Learn: '
                                    'wrap it in a group ({...} / <mrow>)' % (c, vals[bad[0] - 1], el.tag), bad))
    # only expressions the question shows
    used = set(int(i) for i in re.findall(r'@Expression\[(\d+)\]', json.dumps([q.get('questionHeader'), q.get('questionStatement'), q['steps']])))
    return [o for o in out if int(o[0].split()[-1]) in used]


def checks(q):
    """[(code, where, message, versions)] for the gate."""
    return ([('number-in-prose', w, m, v) for w, m, v in numbers_in_prose(q)] +
            [('math-structure', w, m, v) for w, m, v in structure(q)])
