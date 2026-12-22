"""Shared helpers for the content-gate topics (2026-11-17): plain text of every field one
version shows, number parsing, ordinal suffixes, and the article check ("a ice cream
shop"). No TOPIC_NAMES here, so this module registers no topic."""
import re
from decimal import Decimal, InvalidOperation

MINUS = '−'


def norm(t):
    """Rendered text on one line: math pieces that the renderer splits over lines
    ("Q\\n1", "62\\n−\\n40") joined, minus signs plain, spaces single."""
    t = (t or '').replace('\xa0', ' ')
    t = t.replace(MINUS, '-').replace('–', '-')
    t = re.sub(r'\s*\n\s*', ' ', t)
    t = re.sub(r'\bQ (\d)\b', r'Q\1', t)
    t = re.sub(r'(\d) (st|nd|rd|th)\b', r'\1\2', t)
    t = re.sub(r'(\d) %', r'\1%', t)
    t = t.replace('{,}', ',')          # 24{,}500 is 24,500 (BEG4 1.1 walk, GRADING-5)
    t = re.sub(r'\{\s*(-?\d)', r'\1', t).replace('}', '')
    t = re.sub(r'\s+', ' ', t)
    # a unary minus split from its number by the renderer ("between - 2 and 2")
    t = re.sub(r'\b(between|than|is|of|and|to|be|=|≈) - (\d)', r'\1 -\2', t)
    t = re.sub(r'([=≈]) - (\d)', r'\1 -\2', t)
    return t.strip()


def dec(s):
    if s is None:
        return None
    s = str(s).replace('{,}', '').replace(',', '').replace(MINUS, '-').replace('{', '').replace('}', '').strip()
    s = re.sub(r'<[^>]+>', '', s).strip()
    try:
        return Decimal(s)
    except InvalidOperation:
        return None


def ordinal(n):
    n = int(n)
    if 10 <= n % 100 <= 20:
        suf = 'th'
    else:
        suf = {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return '%d%s' % (n, suf)


def bad_ordinals(text):
    """Ordinals with the wrong suffix ("22th", "11st")."""
    out = []
    for m in re.finditer(r'(?<![\d.])(\d+)(st|nd|rd|th)\b', text):
        if ordinal(m.group(1)) != m.group(0):
            out.append(m.group(0))
    return out


# "a" before a vowel sound, "an" before a consonant sound; the usual exceptions
A_BEFORE_VOWEL = re.compile(r'\b(a)\s+((?!one\b|once\b|uni|use|usu|eu|ewe)[aeiouAEIOU]\w*)')
AN_BEFORE_CONS = re.compile(r'\b(an)\s+((?!hour|honest|honor|heir|x\b)[b-df-hj-np-tv-zB-DF-HJ-NP-TV-Z]\w*)')


def article_slips(text):
    out = []
    for m in A_BEFORE_VOWEL.finditer(text):
        out.append('a ' + m.group(2))
    for m in AN_BEFORE_CONS.finditer(text):
        out.append('an ' + m.group(2))
    return out


def all_fields(q):
    """(where, raw html) of every student-facing field in the question."""
    out = []
    for k in ('questionHeader', 'questionStatement'):
        if q.d.get(k):
            out.append((k.replace('question', '').lower() or k, q.d[k]))
    for lab, unit, sbs in q.parts():
        for k in ('questionStatement', 'hint', 'solution', 'explainError'):
            if unit.get(k):
                out.append(('%s %s' % (lab, {'questionStatement': 'question', 'explainError': 'general feedback'}.get(k, k)), unit[k]))
        for i, a in enumerate(unit.get('answers') or []):
            if a.get('text'):
                out.append(('%s choice %d' % (lab, i + 1), a['text']))
            if a.get('explainError'):
                out.append(('%s answer %d feedback' % (lab, i + 1), a['explainError']))
    return out


def wording_checks(q, row):
    """Article slips and wrong ordinal suffixes in every field one version shows."""
    out = []
    for where, raw in all_fields(q):
        t = norm(q.render(raw, row))
        for s in sorted(set(article_slips(t))):
            msg = ('uses "a" before a vowel sound; it should be "an".' if s.startswith('a ')
                   else 'uses "an" before a consonant sound; it should be "a".')
            out.append(('WARN', 'article', where, msg, '"%s"' % s))
        for s in sorted(set(bad_ordinals(t))):
            out.append(('ERROR', 'ordinal-suffix', where, 'shows an ordinal with the wrong suffix.', s))
    return out


def unit_where(q, unit):
    for lab, u, sbs in q.parts():
        if u is unit:
            return lab
    return 'question'
