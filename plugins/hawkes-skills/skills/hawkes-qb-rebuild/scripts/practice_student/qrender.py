"""Render a Format B question one version at a time, the way a student sees it.

Every @Variable / \\variable / @Expression reference is filled in from that version's
row, and each piece of student-facing text (stem, step question, answer prefixes, hint,
Step-By-Step, feedback, solution) comes back as plain text with the version's numbers.
"""
import html as _html
import json
import re
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation


def load(path):
    d = json.load(open(path, encoding='utf-8'))
    return d[0] if isinstance(d, list) else d


def col_index(letters):
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def col_letter(i):
    s, i = '', i + 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


class Question:
    def __init__(self, path):
        self.path = path
        self.d = load(path)
        self.name = self.d.get('name', path)
        self.sets = {}
        for v in self.d.get('variables') or []:
            if v.get('type') == 'Set':
                self.sets[v['name']] = v.get('set') or []
        self.nver = max((len(r) for r in self.sets.values()), default=1) or 1
        self.expr = {}
        for e in self.d.get('expressions') or []:
            self.expr[int(e.get('index', len(self.expr)))] = e
        self.steps = self.d.get('steps') or []

    # -- cells -------------------------------------------------------------
    def cell(self, setname, letters, row):
        rows = self.sets.get(setname)
        if rows is None:
            # a single Set is sometimes referenced under another name
            if len(self.sets) == 1:
                rows = next(iter(self.sets.values()))
            else:
                return None
        if not rows:
            return None
        r = rows[row % len(rows)]
        i = col_index(letters)
        if not isinstance(r, list):
            r = [r]
        return r[i] if i < len(r) else None

    def _sub_vars(self, s, row, missing):
        def rep(m):
            v = self.cell(m.group(1), m.group(2), row)
            if v is None or str(v).strip() == '':
                missing.append(f'{m.group(1)}[{m.group(2)}]')
                return '\u2588'          # a visible hole
            return str(v)
        s = re.sub(r'@Variable\.(\w+)\[([A-Z]+)\]', rep, s)
        s = re.sub(r'\\variable\[(\w+)\]\[([A-Z]+)\]', rep, s)
        return s

    # -- expressions -------------------------------------------------------
    def expr_text(self, idx, row, missing):
        e = self.expr.get(idx)
        if e is None:
            missing.append(f'Expression[{idx}]')
            return '\u2588'
        m = e.get('mathml') or ''
        if not m:
            return self._sub_vars(e.get('value') or '', row, missing)
        return mathml_to_text(self._sub_vars(m, row, missing))

    def render(self, s, row, missing=None):
        """Student-facing text of one field for one version."""
        if missing is None:
            missing = []
        if s is None:
            return ''
        s = str(s)
        s = re.sub(r'@Expression\[(\d+)\]', lambda m: ' ' + self.expr_text(int(m.group(1)), row, missing) + ' ', s)
        s = self._sub_vars(s, row, missing)
        return html_to_text(s)

    def value(self, raw, row, missing=None):
        """Numeric value of an answer value (a variable, a literal, or a braced negative)."""
        if missing is None:
            missing = []
        if raw is None:
            return None
        s = self._sub_vars(str(raw), row, missing)
        s = s.replace('{', '').replace('}', '').replace('\\minus', '-').replace('\u2212', '-')
        s = s.replace(',', '').replace('\\,', '').strip()
        try:
            return Decimal(s)
        except InvalidOperation:
            return None

    # -- walking the question --------------------------------------------------
    def parts(self):
        """Yield (label, step-like dict, is_sbs) for every gradable unit."""
        for st in self.steps:
            n = st.get('step', self.steps.index(st) + 1)
            yield f'Part {n}', st, False
            sb = st.get('stepByStep') or []
            if isinstance(sb, dict):
                sb = sb.get('Steps') or []
            for s in sb:
                yield f'Part {n} SBS {s.get("sbsStep", sb.index(s) + 1)}', s, True


# --- text conversion -------------------------------------------------------------

def mathml_to_text(m):
    m = re.sub(r'<mo>\s*&#x203E;\s*</mo>|<mo>\s*\u203e\s*</mo>|<mo>\s*&#xAF;\s*</mo>|<mo>\s*\u00af\s*</mo>', '\u0304', m)
    m = re.sub(r'<mo>\s*(&#x2212;|\u2212|-)\s*</mo>', '-', m)
    m = re.sub(r'<mfrac>', '(', m)
    m = re.sub(r'</mfrac>', ')', m)
    m = re.sub(r'<msqrt>', 'sqrt(', m)
    m = re.sub(r'</msqrt>', ')', m)
    m = re.sub(r'<(mo|mi|mn|mtext)[^>]*>', '', m)
    m = re.sub(r'</(mo|mi|mn|mtext)>', '', m)
    m = re.sub(r'<mspace[^>]*/>', ' ', m)
    m = re.sub(r'<[^>]+>', '', m)
    return _html.unescape(m).replace('\xa0', ' ').strip()


def html_to_text(s):
    s = re.sub(r'<span class="sr-only">[^<]*</span>', '', s)        # read once, as seen
    s = re.sub(r'<br\s*/?>|</p>|</li>|</tr>|</h\d>|</div>', '\n', s)
    s = re.sub(r'</t[dh]>', ' | ', s)
    s = re.sub(r'<li[^>]*>', '\u2022 ', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = _html.unescape(s).replace('\xa0', ' ')
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r' *\n[ \n]*', '\n', s)
    s = re.sub(r' ([,.;:)])', r'\1', s)
    s = re.sub(r'\( ', '(', s)
    return s.strip()


# --- grading ---------------------------------------------------------------------

def round_half_up(x, dp):
    q = Decimal(1).scaleb(-dp) if dp > 0 else Decimal(1)
    return Decimal(x).quantize(q, rounding=ROUND_HALF_UP)


def settings(unit, ans=None):
    """(DecimalAccuracy, Tolerance) that grade this answer; writer defaults 6 and 0."""
    md = unit.get('metadata') or {}
    da = md.get('DecimalAccuracy', unit.get('decimalAccuracy'))
    tol = md.get('Tolerance', unit.get('tolerance'))
    if ans is not None:
        da = ans.get('decimalAccuracy', da) if ans.get('decimalAccuracy') not in (None, '') else da
        tol = ans.get('tolerance', tol) if ans.get('tolerance') not in (None, '') else tol
    da = int(str(da)) if da not in (None, '') else 6
    tol = Decimal(str(tol)) if tol not in (None, '') else Decimal(0)
    return da, tol


def accepts(student, key, da, tol):
    """How Learn grades a free-response box: the student's answer and the key are both
    rounded to DecimalAccuracy places, half up (away from zero), and then must agree
    within the Tolerance. DecimalAccuracy 0 rounds to a whole number.

    Confirmed in Learn on 2026-10-25 (BEG 3e 9.2.PCN9 and PCN6, practice mode):
      7.394 for 7.39 at 2 places: right      -21.405 for -21.41: right
      -21.415 for -21.41: wrong (so half up, away from zero; not half even, not cut off)
      -31.4 for -31 at 0 places: right       30.66 for 31: right
      -0.34 for 0 at 0 places: right"""
    s, k = Decimal(str(student)), Decimal(str(key))
    s, k = round_half_up(s, max(da, 0)), round_half_up(k, max(da, 0))
    return abs(s - k) <= tol


def boxes(ans):
    """Value(s) of one free-response answer: one box, or one per text box."""
    tb = ans.get('textBoxes')
    if tb:
        return [b.get('value') for b in tb]
    return [ans.get('value')]


# --- precision the student is told to use ------------------------------------------

WORDN = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}


def asked_places(text):
    """Decimal places the text tells the student to round to; None if it does not say."""
    t = text.lower()
    if re.search(r'exact answer|do not round', t):
        return 'exact'
    if re.search(r'nearest (whole number|integer|dollar\b)', t):
        return 0
    m = re.search(r'round[^.]*?\b(one|two|three|four|five|six|\d)\s+decimal place', t)
    if m:
        w = m.group(1)
        return WORDN.get(w, int(w) if w.isdigit() else None)
    if re.search(r'nearest (tenth)', t):
        return 1
    if re.search(r'nearest (hundredth|cent)', t):
        return 2
    if re.search(r'nearest thousandth', t):
        return 3
    return None


def key_places(vals):
    out = 0
    for v in vals:
        if v is None:
            continue
        e = v.as_tuple().exponent
        out = max(out, -e if isinstance(e, int) and e < 0 else 0)
    return out


# --- the data a version shows -----------------------------------------------------

# a data table, or a data list (a basic table: the house form for a short list, 2026-10-25). Matching only
# "data-table" made the data-not-shown check pass silently on every question with a list.
DATA_TABLE = re.compile(r'<table[^>]*class="[^"]*\b(?:data-table|basic)\b[^"]*"[^>]*>(.*?)</table>', re.S)
TABLE_CELL = re.compile(r'<td[^>]*>(.*?)</td>', re.S)


def given_fields(q):
    """The question the student reads before answering: the stem and each part's question."""
    out = []
    for f in [q.d.get('questionStatement')] + [st.get('questionStatement') for st in q.steps]:
        if f and f not in out:
            out.append(f)
    return out


def shown_data(q, row):
    """The values in the question's data tables, as one version shows them."""
    vals = []
    for f in given_fields(q):
        for t in DATA_TABLE.findall(f):
            for c in TABLE_CELL.findall(t):
                v = q.render(c, row).replace('\u2588', '').strip()
                if v:
                    vals.append(v)
    return vals
