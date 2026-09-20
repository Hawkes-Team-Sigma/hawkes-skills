#!/usr/bin/env python3
"""Audit Other Technologies widgets for the table-vs-technology rounding bug.

Every widget shows a technology answer in the prompt headline, the sr-only
summary, and each panel's Result line. That answer MUST equal the tool's
full-precision value rounded HALF-UP to the display precision -- not the
table-rounded value. This script recomputes each widget's answer straight from
the Excel formula embedded in its own steps (the ground truth the student would
type), rounds half-up, and flags any file whose displayed answer disagrees.

It found (and this repo has fixed) Example_5.2.6: shown 0.6562, correct 0.6563.

Usage:
    python3 audit_other_technologies_rounding.py <dir-of-widgets> [more dirs...]
    # default dir: current directory, searched recursively for
    #   Example_*_other_technologies_inline.html
Exit code 0 = all good; 1 = at least one mismatch (CI-friendly).
"""
import re, sys, glob, os, html, math
from fractions import Fraction as Fr
from decimal import Decimal, ROUND_HALF_UP
from statistics import NormalDist


def comb(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


def binom(k, n, p_str, cum):
    p = Fr(p_str); q = 1 - p
    pmf = lambda i: comb(n, i) * p**i * q**(n - i)
    return sum(pmf(i) for i in range(k + 1)) if cum else pmf(k)


def hyp(k, ns, Ks, Npop, cum):          # Excel: HYPGEOM.DIST(sample_s, n_sample, pop_s, n_pop, cum)
    pmf = lambda i: Fr(comb(Ks, i) * comb(Npop - Ks, ns - i), comb(Npop, ns))
    return sum(pmf(i) for i in range(k + 1)) if cum else pmf(k)


def pois(k, lam, cum):
    lam = float(lam)
    pmf = lambda i: math.exp(-lam) * lam**i / math.factorial(i)
    return sum(pmf(i) for i in range(k + 1)) if cum else pmf(k)


def phi(x, mu=0.0, sig=1.0):   return NormalDist(float(mu), float(sig)).cdf(float(x))
def invphi(p, mu=0.0, sig=1.0): return NormalDist(float(mu), float(sig)).inv_cdf(float(p))


def _args(s): return [a.strip() for a in s.split(',')]


def eval_call(name, argstr):
    a = _args(argstr); n = name.upper()
    if n == 'BINOM.DIST':   return binom(int(a[0]), int(a[1]), a[2], a[3].upper() == 'TRUE')
    if n == 'POISSON.DIST': return pois(int(a[0]), a[1], a[2].upper() == 'TRUE')
    if n == 'HYPGEOM.DIST': return hyp(int(a[0]), int(a[1]), int(a[2]), int(a[3]), a[4].upper() == 'TRUE')
    if n == 'NORM.S.DIST':  return phi(a[0])
    if n == 'NORM.DIST':    return phi(a[0], a[1], a[2])
    if n == 'NORM.S.INV':   return invphi(a[0])
    if n == 'NORM.INV':     return invphi(a[0], a[1], a[2])
    raise ValueError('unknown function ' + name)


def _find_calls(f):
    out = []
    for m in re.finditer(r'([A-Z][A-Z.]+)\(', f):
        start = m.end(); depth = 1; j = start
        while depth:
            if f[j] == '(': depth += 1
            elif f[j] == ')': depth -= 1
            j += 1
        out.append((m.group(1), f[start:j - 1]))
    return out


def eval_excel_formula(f):
    """Handle the observed shapes: =F(..), =1-F(..), =F1(..)-F2(..), =1-(F1(..)-F2(..))."""
    f = f.lstrip('=').replace(' ', '')
    vals = [eval_call(n, a) for n, a in _find_calls(f)]
    lead1 = f.startswith('1-')
    if len(vals) == 1: return (1 - vals[0]) if lead1 else vals[0]
    if len(vals) == 2:
        diff = vals[0] - vals[1]
        return (1 - diff) if lead1 else diff
    raise ValueError('unexpected formula shape: ' + f)


def round_half_up(value, dp):
    d = (Decimal(value.numerator) / Decimal(value.denominator)) if isinstance(value, Fr) \
        else Decimal(repr(float(value)))
    return d.quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP)


def result_span(t):
    """The inner HTML of the first `<span class="result">`, span-balanced.

    A regex cannot do this: the result span CONTAINS an sr-only span, so the
    first `</span>` is not the end of the result. Scan and count instead.
    """
    m = re.search(r'<span class="result">', t)
    if not m:
        return None
    i, depth = m.end(), 1
    for tag in re.finditer(r'<(/?)span\b[^>]*>', t[i:]):
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            return t[i:i + tag.start()]
    return None


def strip_sr_only(fragment):
    """Drop every sr-only span (the spoken twin) from a fragment."""
    out, depth, i = [], 0, 0
    for tag in re.finditer(r'<(/?)span\b([^>]*)>', fragment):
        if depth == 0:
            out.append(fragment[i:tag.start()])
        if tag.group(1):
            depth = max(0, depth - 1)
            if depth == 0:
                i = tag.end()
        else:
            if depth > 0:
                depth += 1
            elif 'sr-only' in tag.group(2):
                depth = 1
            else:
                i = tag.start()
    if depth == 0:
        out.append(fragment[i:])
    return ''.join(out)


def last_number(fragment):
    txt = html.unescape(re.sub(r'<[^>]+>', ' ', fragment))
    txt = txt.replace('−', '-').replace('≈', ' ').replace(',', '')
    nums = re.findall(r'-?\d*\.?\d+', txt)
    return nums[-1] if nums else None


def spoken_answer(t):
    """The number the sr-only twin states -- ONLY when the twin is a full restatement.

    Two arrangements exist and only one is comparable:

      ch05/06  Result: <math>z-value ≈ 0.63</math><span class="sr-only">z-value
               approximately equal to 0.63</span>
               -> the twin ends the result span and restates the ANSWER. Comparable.

      ch07     Result: <math>P(p-hat ≥ 0.68)</math><span class="sr-only">P p-hat
               greater than or equal to 0.68</span>) &asymp; 0.9965
               -> the twin covers only the STATEMENT; the answer is appended after
                  it in plain text. Its last number is the boundary 0.68, not the
                  answer, and comparing it reports drift on correct content.

    So: only compare when nothing but whitespace follows the final sr-only span.
    Returning None means "no comparable twin", never "the twin agrees".
    """
    span = result_span(t)
    if span is None:
        return None
    sr = list(re.finditer(r'<span[^>]*sr-only[^>]*>(.*?)</span>', span, re.S))
    if not sr:
        return None
    trailing = re.sub(r'<[^>]+>', '', span[sr[-1].end():])
    if html.unescape(trailing).strip():
        return None
    return last_number(' '.join(m.group(1) for m in sr))


def displayed_answer(t):
    """The answer the student sees, whatever markup generation built the widget.

    Two shapes exist, and BOTH must keep working -- a widget built before the
    MathML a11y conversion (e168a637, Aug 27 2026) still has to audit:

      current: <span class="result">Result: <math…><mn>0.63</mn></math>…
      legacy:  <p class="prompt">…<b>… 0.63</b>

    Returns the numeric string, or None.

    The rule for the result span is: strip every tag and take the LAST number in
    what is left. Do NOT take the last <mn> -- the MathML holds the *statement*,
    not always the value, and the two diverge:

        ch06  Result: <math>z-value &#8776; <mn>0.63</mn></math>…        -> 0.63
        ch07  Result: <math>P(p-hat &#8805; <mn>0.68</mn></math>…) &asymp; 0.9965

    In ch07 the answer is the trailing plain text and the <mn> is the boundary of
    the probability statement. Reading the last <mn> there reports 0.68 against a
    true value of 0.9965 -- a false MISMATCH on correct content. Last-number-in-
    the-text is right for both, because the answer is always stated last.

    The sr-only twin MUST be excluded before doing that. It restates the answer,
    so a widget whose visible value is wrong but whose spoken twin is right reads
    as correct if the twin is left in -- which is exactly what happened when this
    function was first written against a deliberately corrupted 5.2.6.
    """
    span = result_span(t)
    if span is not None:
        visible = last_number(strip_sr_only(span))
        if visible is not None:
            return visible

    pm = re.search(r'<p class="prompt">.*?<b>(.*?)</b>', t, re.S)
    if pm:
        disp = html.unescape(re.sub(r'<[^>]+>', '', pm.group(1))).strip()
        dm = re.search(r'(-?\d*\.?\d+)\s*$', disp)
        if dm:
            return dm.group(1)
    return None


_CELL_REF = re.compile(r'(?<![A-Za-z0-9.])\$?[A-Z]{1,3}\$?[0-9]{1,7}(?![A-Za-z0-9(])')

def _has_cell_refs(formula):
    """True if the formula refers to worksheet cells (B1, A1:A5, $C$2).

    Such a formula describes the picture, not a computation this script can
    carry out, so it is never the one to recompute the answer from."""
    return bool(_CELL_REF.search(formula))


def audit_file(path):
    t = re.sub(r'data:image/[^"]+', '', open(path, encoding='utf-8', errors='replace').read())
    kbds = [html.unescape(re.sub(r'<[^>]+>', '', k)).strip()
            for k in re.findall(r'<span class="kbd">(.*?)</span>', t, re.S)]
    # A panel may show the SAME formula twice: once against the labelled input
    # cells the screenshot shows (=BINOM.DIST(B1,B2,B3,FALSE)) and once typed
    # with the numbers in it. Only the second can be recomputed -- a cell
    # reference carries no value -- so prefer it and fall back to the first.
    # Without this, every chapter that moved to labelled cells reports
    # "not verifiable" and silently loses its only end-to-end answer check.
    formulas = [k for k in kbds if k.startswith('=')]
    formula = next((k for k in formulas if not _has_cell_refs(k)),
                   formulas[0] if formulas else None)
    dispnum = displayed_answer(t)
    if dispnum is None:
        # Does the widget claim to state a result AT ALL? That, not the presence
        # of a formula, is the discriminator. A graph widget -- pie chart,
        # histogram, dot plot, stem-and-leaf -- outputs a picture and never
        # writes "Result:". It may still carry formulas: Example_3.1.8b builds a
        # dot plot with =IF() and =COUNTIF() helpers and states no answer, so
        # "has a formula" wrongly flagged it as broken markup.
        if 'Result:' not in t:
            return ('NO-ANSWER', 'graph/visual widget — states no numeric answer',
                    None, None)
        # It says "Result:" but nothing here can read the number out of it. THAT
        # is the markup canary, and it must fail: an unaudited widget must never
        # read as a pass, which is how the MathML conversion blinded this gate
        # for a day while it printed PASS over 40 files.
        return ('UNREADABLE', 'states a Result but no locatable answer — the '
                'markup has moved; update displayed_answer()', None, None)
    dp = len(dispnum.split('.')[1]) if '.' in dispnum else 0
    if not formula:
        return ('SKIP', 'no Excel formula found', dispnum, None)
    try:
        correct = round_half_up(eval_excel_formula(formula), dp)
    except Exception as e:
        # "I cannot evaluate this function" is a known limitation of this
        # evaluator, NOT a defect in the widget and NOT a markup problem. It
        # must be counted separately from UNREADABLE: conflating the two once
        # reported 105 widgets as an "older markup generation" when the markup
        # was current and the formulas were simply outside the function table.
        if 'unknown function' in str(e).lower():
            return ('UNSUPPORTED', str(e), dispnum, None)
        return ('ERROR', str(e), dispnum, None)
    shown = Decimal(dispnum).quantize(Decimal(1).scaleb(-dp))
    if shown != correct:
        return ('MISMATCH', formula, dispnum, str(correct))

    # The spoken twin restates the answer. If it drifts from the visible value,
    # a screen-reader user is told a different number than the page displays.
    spoken = spoken_answer(t)
    if spoken is not None and spoken != dispnum:
        try:
            same = Decimal(spoken) == Decimal(dispnum)
        except Exception:
            same = False
        if not same:
            return ('TWIN-DRIFT', f'visible {dispnum}, sr-only says {spoken}',
                    dispnum, spoken)
    return ('OK', formula, dispnum, str(correct))


def main(argv):
    targets = argv[1:] or ['.']
    files = []
    for d in targets:
        files += glob.glob(os.path.join(d, '**', 'Example_*_other_technologies_inline.html'),
                           recursive=True) if os.path.isdir(d) else [d]
    files = sorted(set(files))
    bad = blind = verified = 0
    unsupported, noformula = [], []
    print(f"Auditing {len(files)} widget(s)\n")
    for f in files:
        status, info, shown, correct = audit_file(f)
        name = os.path.basename(f).replace('_other_technologies_inline.html', '')
        if status == 'MISMATCH':
            bad += 1
            print(f"  MISMATCH    {name}: shown {shown} -> should be {correct}   [{info}]")
        elif status == 'TWIN-DRIFT':
            bad += 1
            print(f"  TWIN-DRIFT  {name}: {info} — the page and the screen "
                  f"reader state different answers")
        elif status == 'UNREADABLE':
            blind += 1
            print(f"  UNREADABLE  {name}: {info}")
        elif status == 'ERROR':
            # The evaluator could not parse or compute this formula (cell
            # references like B1-B2, nested argument expressions). A limit of
            # this script, not a defect in the widget.
            unsupported.append((name, info[:44]))
        elif status == 'UNSUPPORTED':
            unsupported.append((name, info.replace('unknown function ', '')))
        elif status in ('SKIP', 'NO-ANSWER'):
            noformula.append((name, status))
        else:
            verified += 1

    unver = len(unsupported) + len(noformula)
    print(f"\nVERIFIED {verified} of {len(files)}"
          f"   |   {bad} wrong, {blind} unreadable, {unver} not verifiable")

    if unsupported:
        fns = sorted({fn for _, fn in unsupported})
        print(f"  not verifiable — formula uses a function this evaluator does "
              f"not implement ({len(unsupported)} widget(s)): {', '.join(fns)}")
    graphs = [n for n, s in noformula if s == 'NO-ANSWER']
    nofx = [n for n, s in noformula if s == 'SKIP']
    if graphs:
        print(f"  n/a — graph/visual widget, states no numeric answer "
              f"({len(graphs)}): {', '.join(graphs)}")
    if nofx:
        print(f"  not verifiable — answer stated but no Excel formula to "
              f"recompute it from ({len(nofx)}): {', '.join(nofx)}")

    # Only a wrong answer or an unreadable widget is a failure. "Not verifiable"
    # is an honest gap in THIS script, and blocking on it would just get the
    # gate switched off -- but it is never silent, and never counted as passing.
    if blind:
        print(f"FAIL: {blind} widget(s) could not be read at all — the markup "
              f"moved; fix displayed_answer().")
    elif bad:
        print(f"FAIL: {bad} widget(s) show a wrong answer.")
    else:
        print(f"PASS: no wrong answers among the {verified} verifiable widget(s)."
              + (f" {unver} could not be verified — see above; a PASS here does "
                 f"NOT mean all {len(files)} are correct." if unver else ""))
    return 1 if (bad or blind) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
