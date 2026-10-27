#!/usr/bin/env python3
"""calc_iter_check.py - recompute a scraped Hawkes CALCULUS question in EVERY iteration.

The reviewer used to trust the answer column "by construction" and only looked for a
wrong answer that was textually identical to the correct one. This script does the math
instead, row by row, with a computer algebra system (SymPy), so Claude reports results
instead of reasoning through them.

Checks, per iteration:
  RECOMPUTE   the stem's own integral is evaluated (definite) or the correct answer is
              differentiated back to the integrand (indefinite) and compared with the key.
  CHAIN       every "a = b = c" in the Solution / Step-By-Step solutions is evaluated; each
              side must equal the one before it (catches a wrong intermediate number, a
              wrong antiderivative, a wrong bar evaluation, a final line that disagrees).
  FINAL       the last value in the solution must equal the correct answer.
  USUB        "u = g(x)" with "du = h(x) dx": h must be g'.
  COLLIDE     a wrong answer that equals the correct answer (numerically / as a function).
  DUPLICATE   two wrong answers that are equal but carry DIFFERENT explain errors (the student
              gets whichever QB finds first). Same value with the same EE is a deliberate
              form variant and is not flagged.
  UNDEFINED   a resolved answer or solution value that is division by zero, complex, etc.
  DISPLAY     resolved student-facing text with 1x, +-, --, ^{1}, 0x, \\frac{..}{1} ...
  KEYMATCH    the correct answer we resolve from the template equals the one QB printed.
  TOLERANCE   a wrong answer that falls inside the correct answer's tolerance band (QB checks
              the band BEFORE the explain-error answers, so it is graded correct, silently).
              Needs a scrape that carries the step's Tolerance (Collector v4.18 or later).
  RESTATE     a given quantity restated in the solution with a different value or unit.
  ROOTS       "x = a or x = b" that does not solve the equation above it.
  MARKUP      \\cos{(2x)+\\cos^2(2x)}: a function's braces that also take in the next term. It
              renders the same, but the MathML (and a screen reader) reads one argument.
  DESMOS_*    QB Desmos graphs (@DesmosGraph[n]), added 2026-10-26, in desmos_check.py:
              DESMOS_MISSING a placed graph absent from the scrape; DESMOS_VARS the graph's own
              copy of the variable table differs from QB's; DESMOS_MATH the graph contradicts a
              correct answer, makes a wrong one true, contradicts the tutor, or draws a dashed
              asymptote that is not one; DESMOS_VIEW a dashed line or labeled point off screen.
              Needs a scrape from Collector v4.36 or later (the `_desmosGraphs` key).

Usage:  python3 calc_iter_check.py question.json [more.json ...] [--json out.json]

Needs:  pip install sympy antlr4-python3-runtime==4.11
        (the LaTeX reader in SymPy needs exactly the 4.11 ANTLR runtime)

A clean run is a FLOOR, not a pass. It means nothing the calculator could read is
wrong. "solution_sides_checked: 196 of 364" says how much of the working it could
read; the rest, and every graph-only or text answer (NA, B, D, intervals read off a
graph), is still the reviewer's to check by reading.
"""
import json, os, re, sys, random, warnings, signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from contextlib import contextmanager
warnings.filterwarnings("ignore")

import sympy as sp
from sympy.core.function import AppliedUndef
from sympy.parsing.latex import parse_latex

X = sp.Symbol("x"); C = sp.Symbol("C")


class Timeout(Exception):
    pass


@contextmanager
def time_limit(sec):
    def h(*_):
        raise Timeout()
    old = signal.signal(signal.SIGALRM, h)
    signal.alarm(sec)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


# ------------------------------------------------------------------ resolving variables
def resolve(text, vals):
    def rep(m):
        key = f"{m.group(1)}[{m.group(2)}]"
        return vals.get(key, vals.get(f"var[{m.group(2)}]", m.group(0)))
    text = re.sub(r"\\variable\[([^\]]+)\]\[([A-Z]+)\]", rep, text)
    text = re.sub(r"@Variable\.([A-Za-z0-9_]+)\[([A-Z]+)\]", rep, text)
    return text


# ------------------------------------------------------------------ LaTeX normalising
def _match_brace(s, i):
    """s[i] == '{' -> index of matching '}'."""
    d = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            d += 1
        elif s[j] == "}":
            d -= 1
            if d == 0:
                return j
    return -1


def _unwrap_cmd(s, cmd, left, right):
    """\\cmd{X} -> left X right (brace-balanced)."""
    while True:
        i = s.find(cmd + "{")
        if i < 0:
            return s
        j = _match_brace(s, i + len(cmd))
        if j < 0:
            return s
        s = s[:i] + left + s[i + len(cmd) + 1:j] + right + s[j + 1:]


FUNCS = r"sin|cos|tan|sec|csc|cot|ln|log|arcsin|arccos|arctan"


def _func_args(s):
    """\\sec^{5}{(2x)} and \\tan{(2x)}: the braces are the function's argument. The LaTeX
    reader does not know that and reads tan{(2x)} [..]^2 as tan of the whole product."""
    out, i = "", 0
    for m in re.finditer(r"\\(" + FUNCS + r")\b(\^\{[^{}]*\}|\^\d)?\s*\{", s):
        if m.start() < i:
            continue
        j = _match_brace(s, m.end() - 1)
        if j < 0:
            continue
        out += s[i:m.end() - 1] + "(" + s[m.end():j] + ")"
        i = j + 1
    out += s[i:]
    return out if out != s else s


def norm(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = (s.replace("&nbsp;", " ").replace("&pi;", r"\pi ").replace("&minus;", "-")
           .replace("&le;", r"\le ").replace("&ge;", r"\ge ").replace("&lt;", "<")
           .replace("&gt;", ">").replace("&amp;", "&").replace("\u2212", "-")
           .replace("\u2264", r"\le ").replace("\u2265", r"\ge ").replace("\u200b", ""))
    s = re.sub(r"\\(displaystyle|textstyle|limits|,|;|!|quad)", " ", s)
    s = re.sub(r"\\[dt]frac", r"\\frac", s)
    s = s.replace(r"\left|", "|").replace(r"\right|", "|")
    s = s.replace(r"\left(", "(").replace(r"\right)", ")")
    s = s.replace(r"\left (", "(").replace(r"\right )", ")")
    s = s.replace(r"\left[", "[").replace(r"\right]", "]")
    s = s.replace(r"\left [", "[").replace(r"\right ]", "]")
    s = s.replace(r"\times", r"\cdot ").replace(r"\invistimes", "")
    s = _unwrap_cmd(s, r"\abs", "|", "|")
    s = _unwrap_cmd(s, r"\text", "", "")
    s = _unwrap_cmd(s, r"\mathrm", "", "")
    s = re.sub(r"\\unitapplication\\unit\{[^}]*\}(\^\{\d\})?(/\\unit\{[^}]*\}(\^\{\d\})?)?", "", s)
    s = re.sub(r"\\unit\{[^}]*\}", "", s)
    s = s.replace("{,}", "")
    s = re.sub(r"_\{\s*[a-z]\s*=", "_{", s)            # \int_{u=3}  -> \int_{3}
    s = re.sub(r"\^\{\s*[a-z]\s*=", "^{", s)
    s = re.sub(r"(?<![}c])\{\s*d([a-z])\s*\}", r" d\1 ", s)       # {dx} -> dx
    s = _func_args(s)                                     # \tan{(2x)} -> \tan((2x))
    s = re.sub(r"\{\^\{\d\}\}", "", s)                 # \unit{mm}{^{2}} leftovers
    s = re.sub(r"\\pi\s*(?=[(\[])", r"\\pi\\cdot ", s)       # \pi( ... )  is a product
    s = re.sub(r"(?<=[\d)\]])\s*(?=\()", r"\\cdot ", s)      # 2(3)(2) is a product
    s = re.sub(r"\s+", " ", s).strip()
    return s


def eval_bars(s, var_guess="x"):
    """[F]_{a}^{b}  ->  (F(b) - F(a)) computed, so the chain can be checked."""
    out, i = "", 0
    while True:
        m = re.search(r"\[", s[i:])
        if not m:
            return out + s[i:]
        st = i + m.start()
        d, j = 0, st
        while j < len(s):
            if s[j] == "[":
                d += 1
            elif s[j] == "]":
                d -= 1
                if d == 0:
                    break
            j += 1
        tail = s[j + 1:]
        lim = re.match(r"\s*_\{([^{}]*)\}\s*\^\{([^{}]*)\}|\s*_(\S)\s*\^\{([^{}]*)\}|\s*_\{([^{}]*)\}\s*\^(\S)", tail)
        if j >= len(s) or not lim:
            out += s[i:st + 1]
            i = st + 1
            continue
        lo = lim.group(1) or lim.group(3) or lim.group(5)
        hi = lim.group(2) or lim.group(4) or lim.group(6)
        inner = s[st + 1:j]
        F = parse(inner)
        a, b = parse(lo), parse(hi)
        if F is None or a is None or b is None:
            return None
        free = [v for v in F.free_symbols if v.name not in ("C", "pi")]
        v = sp.Symbol(var_guess) if not free else sorted(free, key=lambda z: z.name != var_guess)[0]
        val = sp.simplify(F.subs(v, b) - F.subs(v, a))
        out += s[i:st] + r" \cdot (" + sp.latex(val) + ")"
        i = j + 1 + lim.end()


_PCACHE = {}


def parse(latex):
    if latex in _PCACHE:
        return _PCACHE[latex]
    _PCACHE[latex] = r = _parse(latex)
    return r


def _parse(latex):
    if latex is None:
        return None
    t = latex.strip().rstrip(".").strip()
    if not t:
        return None
    try:
        with time_limit(5):
            e = parse_latex(t, strict=True)
    except Exception:
        return None
    e = e.subs({sp.Symbol("e"): sp.E, sp.Symbol("pi"): sp.pi})
    return e


# ------------------------------------------------------------------ numeric comparison
PTS = [0.3712, 0.8193, 1.2457, 0.5531, 1.0379]


_FCACHE = {}


def _compiled(e):
    k = sp.srepr(e)
    if k in _FCACHE:
        return _FCACHE[k]
    f = None
    try:
        with time_limit(20):
            ee = e
            if ee.has(sp.Integral):
                # definite integrals are evaluated numerically (quadrature), never
                # solved symbolically: sin^7 cos^8 took minutes per line that way
                f = ("quad", ee)
            else:
                f = sp.lambdify([X, C], ee, "mpmath")
    except Exception:
        f = None
    _FCACHE[k] = f
    return f


_ICACHE = {}


def _int_value(I):
    """A definite integral's value by mpmath quadrature on a compiled integrand
    (SymPy's own evalf walks the expression tree at every node: 100x slower)."""
    k = sp.srepr(I)
    if k in _ICACHE:
        return _ICACHE[k]
    import mpmath
    val = None
    try:
        if len(I.limits) == 1 and len(I.limits[0]) == 3:
            v, a, b = I.limits[0]
            fa = sp.lambdify(v, I.function, "mpmath")
            val = sp.Float(mpmath.quad(fa, [float(a), float(b)]).real, 15)
    except Exception:
        val = None
    if val is None:
        val = I.evalf(15)
    _ICACHE[k] = val
    return val


def num(e, xval=None):
    f = _compiled(e)
    if f is None:
        return None
    try:
        with time_limit(10):
            if isinstance(f, tuple):
                ee = f[1].subs({X: xval if xval is not None else 0, C: 0})
                if any(len(l) != 3 for i in ee.atoms(sp.Integral) for l in i.limits):
                    return None          # an indefinite integral has no single value
                ee = ee.xreplace({i: _int_value(i) for i in ee.atoms(sp.Integral)})
                v = complex(ee.evalf(15))
            else:
                v = complex(f(xval if xval is not None else 0, 0))
    except ZeroDivisionError:
        return complex(float("inf"))
    except Exception:
        return None
    return v


def _indefinite(e):
    return any(len(l) != 3 for i in e.atoms(sp.Integral) for l in i.limits)


def same(a, b, as_function=False, up_to_constant=False):
    """True / False / None (could not decide)."""
    if a is None or b is None:
        return None
    if (_indefinite(a) or _indefinite(b)) and (up_to_constant or as_function):
        # an antiderivative line: compare derivatives (d/dx of the integral is its integrand)
        try:
            with time_limit(5):
                da, db = sp.diff(a, X), sp.diff(b, X)
        except Exception:
            return None
        if _indefinite(da) or _indefinite(db):
            return None
        return same(da, db, as_function=True)
    hasx = a.has(X) or b.has(X)
    pts = PTS if (hasx or as_function) else [None]
    diffs = []
    for p in pts:
        va, vb = num(a, p), num(b, p)
        if va is None or vb is None:
            return None
        diffs.append(va - vb)
    if up_to_constant and hasx:
        return all(abs(d - diffs[0]) <= 1e-7 * max(1, abs(diffs[0])) for d in diffs)
    scale = max([1.0] + [abs(num(a, p) or 0) for p in pts])
    return all(abs(d) <= 1e-8 * scale for d in diffs)


def bad_value(e):
    if e is None:
        return None
    v = num(e, PTS[0] if e.has(X) else None)
    if v is None:
        return None
    if v != v or abs(v) == float("inf"):
        return "undefined (division by zero or infinity)"
    if abs(v.imag) > 1e-9 * max(1, abs(v.real)):
        return "not a real number (square root or log of a negative)"
    return None


# ------------------------------------------------------------------ answer shapes
TEXTY = re.compile(r"^(NA|DNE|[A-E](\s*,\s*[A-E])*|none|all)$", re.I)


def answer_kind(t):
    s = norm(t)
    if TEXTY.match(s.replace(" ", "")):
        return "text"
    if "∪" in s or "\\cup" in s or "\\infty" in s:
        return "interval"
    if re.search(r"[A-Za-z]", re.sub(r"\\[a-zA-Z]+", "", s)) is None and "," in s:
        return "list"
    if "," in s and not re.search(r"[\(\[]", s):
        return "list"
    return "expr"


def canon_text(t):
    s = norm(t).replace(" ", "")
    if answer_kind(t) == "list":
        parts = []
        for p in s.split(","):
            e = parse(p)
            parts.append(f"{float(sp.N(e)):.9g}" if e is not None and not e.free_symbols else p)
        return ",".join(sorted(parts))
    if answer_kind(t) == "text":
        return ",".join(sorted(x.strip().upper() for x in s.split(",")))
    return s


def equal_answers(a_tex, b_tex):
    ka, kb = answer_kind(a_tex), answer_kind(b_tex)
    if ka != "expr" or kb != "expr":
        return canon_text(a_tex) == canon_text(b_tex)
    ea, eb = parse(norm(a_tex)), parse(norm(b_tex))
    r = same(ea, eb)
    if r is None:
        return canon_text(a_tex) == canon_text(b_tex)
    # +C matters to QB as a distinct entry: only call it a collision if C usage matches.
    if r and (ea.has(C) != eb.has(C)):
        return False
    return r


# ------------------------------------------------------------------ display checks
DISPLAY = [
    (r"(?<![\d.}])1\s*([a-z](?![a-z])|\\(sin|cos|tan|sec|ln|sqrt|pi)\b)", "coefficient 1 shown"),
    (r"(?<![\w}])-1\s*([a-z](?![a-z])|\\(sin|cos|tan|sec|ln|sqrt|pi)\b)", "coefficient -1 shown"),
    (r"\+\s*-", "plus-minus '+ -'"),
    (r"-\s*-", "double minus '- -'"),
    (r"-\s*\+", "'- +'"),
    (r"\^\{\s*1\s*\}", "exponent 1 shown"),
    (r"(?<![\d.])0\s*[a-z](?![a-z])", "zero coefficient term shown"),
    (r"\\frac\{[^{}]+\}\{\s*1\s*\}", "denominator 1 shown"),
    (r"[+-]\s*0(?![\d.])", "'+ 0' / '- 0' term shown"),
]


def display_issues(t, solution=False):
    s = norm(t)
    s = re.sub(r"\\frac\{1\}", "", s)            # 1 as a numerator is fine
    s = re.sub(r"(\\int|\]|\|)\s*_\{[^{}]*\}\s*\^\{[^{}]*\}", r"\1", s)   # limits
    s = re.sub(r"(\\int|\]|\|)\s*_\S\s*\^\S", r"\1", s)
    s = re.sub(r"(\d)\s*,\s*", r"\1,", s)
    hits = []
    for pat, lab in DISPLAY:
        if solution and lab.startswith("'+ 0'"):
            continue          # F(b) - F(0) = ... - 0 is standard working
        m = re.search(pat, s)
        if m:
            hits.append(f"{lab}: \"...{s[max(0, m.start()-12):m.end()+12]}...\"")
    return hits


# ------------------------------------------------------------------ chains
def split_top(s, sep_re):
    parts, d, last = [], 0, 0
    for m in re.finditer(r"[{}]|" + sep_re, s):
        tok = m.group(0)
        if tok == "{":
            d += 1
        elif tok == "}":
            d -= 1
        elif d == 0:
            parts.append(s[last:m.start()])
            last = m.end()
    parts.append(s[last:])
    return parts


def equations(expr_latex):
    """Split an expression into separate equations, each a list of sides.

    In an \\eqalign a line that starts with '&=' continues the previous equation; any other
    line starts a new one. 'or', '\\Rightarrow', '\\quad' also separate equations."""
    s = norm(expr_latex)
    s = re.sub(r"\\begin\{(align\*?|aligned)\}|\\end\{(align\*?|aligned)\}", "", s)
    m = re.match(r"^\\eqalign\s*\{(.*)\}\s*$", s, re.S)
    if m:
        s = m.group(1)
    lines = [l.strip() for l in split_top(s, r"\\\\") if l.strip()]
    eqs = []
    for l in lines:
        cont = re.match(r"^&?\s*=", l) is not None
        l = l.replace("&", " ")
        pieces = re.split(r"\\quad\s*or\s*\\quad|\\quad|\bor\b|\\Rightarrow|\\implies|\\therefore", l)
        for j, pc in enumerate(pieces):
            sides = [p.strip() for p in split_top(pc, r"=|\\approx") if p.strip()]
            if not sides:
                continue
            if cont and j == 0 and eqs:
                eqs[-1].extend(sides)
            else:
                eqs.append(sides)
    return eqs


VALUE_SYMS = {"x", "y", "u", "t", "s", "v", "w", "r", "C", "pi", "theta"}


def is_label(side):
    """A side that names a quantity (V, f'(0), dA/dt, R_out) instead of computing it."""
    e = parse(side)
    if e is None:
        return True
    if e.atoms(AppliedUndef):
        return True
    names = {z.name for z in e.free_symbols}
    if names - VALUE_SYMS:
        return True
    return False


U = sp.Symbol("u")


def _align_u(ea, eb, udef):
    """Two lines on either side of a substitution: x on one, u on the other. If the u-line
    has no integral left and we know u = g(x), put g(x) back so they can be compared.
    Returns (ea, eb) or None when they cannot be compared."""
    ua, ub = ea.has(U), eb.has(U)
    if ua == ub:
        return ea, eb
    uside = ea if ua else eb
    if udef is None or uside.has(sp.Integral):
        return None
    if ua:
        return ea.subs(U, udef), eb
    return ea, eb.subs(U, udef)


def check_equation(sides, var_guess="x", udef=None):
    """Each side must equal the one before it. Returns (mismatches, final, n_parsed, n_sides)."""
    vals = []
    for sd in sides:
        txt = eval_bars(sd, var_guess) if "[" in sd else sd
        e = parse(txt) if txt is not None else None
        vals.append((sd, e, txt is not None and e is not None and not is_label(txt)))
    # a bare letter leading the line ("u = cos 0 = 1", "V = ...") names the quantity
    if len(vals) >= 2 and re.fullmatch(r"\s*d?[a-zA-Z]\s*", vals[0][0]):
        vals = vals[1:]
    usable = [(sd, e) for sd, e, ok in vals if ok]
    bad = []
    hasx = any(e.has(X) for _, e in usable)
    # a two-sided equation in x is an equation to SOLVE, not an identity
    if len(usable) == 2 and len(sides) == 2 and hasx:
        return bad, None, len(usable), len(sides)
    for (a, ea), (b, eb) in zip(usable, usable[1:]):
        dp = round_like(b)
        if dp is not None and not ea.has(X):
            va, vb = num(ea), num(eb)
            if va is not None and vb is not None and rhu(va.real, dp) != rhu(vb.real, dp):
                bad.append((a, b))
            continue
        al = _align_u(ea, eb, udef)
        if al is None:
            continue
        if same(al[0], al[1], up_to_constant=True) is False:
            bad.append((a, b))
    final = usable[-1][1] if usable else None
    return bad, final, len(usable), len(sides)


def check_roots(eqs):
    """'x = a or x = b' after equations in x: each root must satisfy the first equation."""
    roots = []
    for e in eqs:
        if len(e) == 2 and re.fullmatch(r"x", e[0].replace(" ", "")):
            r = parse(e[1])
            if r is not None and not r.free_symbols:
                roots.append((e[1], r))
    if not roots:
        return []
    first = next((e for e in eqs if len(e) == 2 and not re.fullmatch(r"x", e[0].replace(" ", ""))), None)
    if not first:
        return []
    L, Rr = parse(first[0]), parse(first[1])
    if L is None or Rr is None or not (L.has(X) or Rr.has(X)):
        return []
    bad = []
    for txt, r in roots:
        a, b = num(L.subs(X, r)), num(Rr.subs(X, r))
        if a is not None and b is not None and abs(a - b) > 1e-8 * max(1, abs(a)):
            bad.append((txt, f"{first[0]} = {first[1]}"))
    return bad


def rhu(v, dp):
    """Round half up, the way a person rounds (Python's round() gives 0.625 -> 0.62)."""
    from decimal import Decimal, ROUND_HALF_UP
    return float(Decimal(repr(v)).quantize(Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP))


def round_like(key_txt):
    m = re.fullmatch(r"-?\d+\.(\d+)", norm(key_txt).replace(" ", ""))
    return len(m.group(1)) if m else None


MISBRACE = re.compile(r"\\(" + FUNCS + r")\b(?:\^\{[^{}]*\}|\^\d)?\s*\{\s*(?:\\left)?\s*\([^()]*(?:\\right)?\s*\)\s*[+\-]")
UNIT_ASSIGN = re.compile(r"^\s*([a-zA-Z])\s*=\s*(-?[\d.]+)\s*\\unitapplication\\unit\{([^}]*)\}(.*)$")


# ------------------------------------------------------------------ main per question
def expr_map(q):
    return {e["index"]: e.get("value", "") for e in q.get("expressions", [])}


def refs(text):
    return [int(n) for n in re.findall(r"@Expression\[(\d+)\]", text or "")]


def step_answers(step):
    out = []
    for a in step.get("answers", []):
        t = a.get("_template") or a.get("text") or a.get("value") or ""
        out.append((bool(a.get("isCorrect")), t, a))
    return out


def col_letter(j):
    s = ""
    j += 1
    while j:
        j, r = divmod(j - 1, 26)
        s = chr(65 + r) + s
    return s


def build_iterations(q):
    """The writer-format scrape ("Copy as Writer", hawkes_writer_*.json) carries no
    iteration rows, only the variable table. Rebuild one row per table row, keyed the way
    the collector keys them (var[A], var[B], ...), so the same checks run."""
    iters = q.get("iterations") or []
    if iters and any(it.get("iterationValues") for it in iters):
        return iters
    vars_ = [v for v in (q.get("variables") or []) if v.get("set")]
    if not vars_:
        return iters
    n = max(len(v["set"]) for v in vars_)
    out = []
    for i in range(n):
        vals = {}
        for v in vars_:
            row = v["set"][i] if i < len(v["set"]) else []
            for j, cell in enumerate(row):
                vals[f"{v.get('name', 'var')}[{col_letter(j)}]"] = cell if cell is not None else ""
                vals.setdefault(f"var[{col_letter(j)}]", cell if cell is not None else "")
        out.append({"iteration": i + 1, "iterationValues": vals, "correctAnswers": []})
    return out


def check_question(q):
    E = expr_map(q)
    iters = build_iterations(q)
    findings = []          # dicts: check, step, iters, detail
    coverage = {}
    stats = {"sides": 0, "checked": 0}
    unit_seen = {}

    def add(check, step, it, detail):
        key = re.sub(r'"\.\.\..*?\.\.\."', "", detail)      # group by label, not by example
        key = re.sub(r"(evaluates to|resolves to|QB shows|ends at) .*", r"\1", key)
        if check == "MARKUP":
            key = "MARKUP"
            for f in findings:
                if f["check"] == "MARKUP" and f["step"] == step:
                    if it not in f["iters"]:
                        f["iters"].append(it)
                    e = re.match(r"@Expression\[(\d+)\]", detail).group(1)
                    if f"@Expression[{e}]" not in f["detail"]:
                        f["detail"] = f"@Expression[{e}], " + f["detail"]
                    return
        if check in ("RESTATE", "ROOTS", "CHAIN", "USUB"):
            key = re.sub(r"\d+(\.\d+)?", "#", key)
        for f in findings:
            if f["check"] == check and f["step"] == step and f["key"] == key:
                if it not in f["iters"]:
                    f["iters"].append(it)
                return
        findings.append({"check": check, "step": step, "iters": [it], "detail": detail, "key": key})

    for si, step in enumerate(q.get("steps", []), 1):
        stem = step.get("questionStatement", "")
        answers = step_answers(step)
        ca = [t for c, t, _ in answers if c]
        # numbered among the WRONG answers only, as the report app numbers them
        wrong = list(enumerate([t for c, t, _ in answers if not c], 1))
        wrong_ee = {k: re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&nbsp;", " ", a.get("explainError") or "")).strip()
                    for k, (c, t, a) in enumerate([x for x in answers if not x[0]], 1)}
        sol_texts = [step.get("solution", "")] + [s.get("solution", "") for s in step.get("stepByStep") or []]
        sol_refs = []
        for t in sol_texts:
            sol_refs += refs(t)
        stem_ints = [r for r in refs(stem) if "\\int" in E.get(r, "")]
        cov = coverage.setdefault(si, set())
        mc = step.get("answerType") == "multipleChoice"
        md = step.get("metadata") or {}
        tol_txt = md.get("Tolerance")
        ca_tols = [a.get("tolerance") for c, _, a in answers if c and a.get("tolerance") not in (None, "")]
        try:
            tol = max([float(tol_txt or 0)] + [float(t) for t in ca_tols])
            has_tol = tol_txt is not None or bool(ca_tols)
        except ValueError:
            tol, has_tol = 0.0, False
        if not mc and not has_tol:
            cov.add("tolerance: not in this scrape")

        for it in iters:
            n = it.get("iteration")
            v = it.get("iterationValues", {})
            R = lambda s: resolve(s, v)
            ca_r = [R(t) for t in ca]

            # KEYMATCH: our resolution vs what QB printed for this iteration
            printed = [c.get("text", "") for c in it.get("correctAnswers", [])]
            if si == 1 and printed and ca_r and not mc and len(q["steps"]) == 1:
                cov.add("keymatch")
                if not any(norm(p).replace(" ", "") == norm(ca_r[0]).replace(" ", "") for p in printed):
                    if not any(equal_answers(p, ca_r[0]) for p in printed):
                        add("KEYMATCH", si, n, f"QB shows {printed[0]!r}, template resolves to {ca_r[0]!r}")

            if mc:
                continue

            # COLLIDE / DUPLICATE / UNDEFINED / DISPLAY on answers
            for k, t in wrong:
                wr = R(t)
                for c in ca_r:
                    if equal_answers(c, wr):
                        add("COLLIDE", si, n, f"wrong answer {k} ({t}) equals the correct answer")
                cov.add("collide")
            if has_tol and tol > 0:
                cov.add("tolerance")
                for c in ca_r:
                    ec = parse(norm(c)) if answer_kind(c) == "expr" else None
                    vc = num(ec) if ec is not None and not ec.free_symbols else None
                    for k, t in wrong:
                        ew = parse(norm(R(t))) if answer_kind(R(t)) == "expr" else None
                        vw = num(ew) if ew is not None and not ew.free_symbols else None
                        if vc is not None and vw is not None and 0 < abs(vc - vw) <= tol + 1e-12:
                            add("TOLERANCE", si, n, f"wrong answer {k} ({t}) is inside the tolerance {tol:g} of the correct answer")
            for (k1, t1), (k2, t2) in [(a, b) for i, a in enumerate(wrong) for b in wrong[i + 1:]]:
                # the same mistake written two ways, with the same EE, is a deliberate form variant
                if wrong_ee.get(k1) == wrong_ee.get(k2):
                    continue
                if equal_answers(R(t1), R(t2)):
                    add("DUPLICATE", si, n, f"wrong answers {k1} and {k2} are equal ({t1} / {t2})")
            for k, (c, t, _) in enumerate(answers, 1):
                if answer_kind(R(t)) == "expr":
                    b = bad_value(parse(norm(R(t))))
                    if b:
                        add("UNDEFINED", si, n, f"answer {k} ({t}) is {b}")
            for k, (c, t, _) in enumerate(answers, 1):
                if c and t == (ca[0] if ca else None):     # the form students are shown
                    for h in display_issues(R(t)):
                        add("DISPLAY", si, n, f"correct answer: {h}")
            for r in refs(stem):
                for h in display_issues(R(E.get(r, ""))):
                    add("DISPLAY", si, n, f"stem @Expression[{r}]: {h}")
                m = UNIT_ASSIGN.match(R(E.get(r, "")).strip())
                if m:
                    unit_seen.setdefault((n, m.group(1)), (m.group(2), (m.group(3) + m.group(4)).replace(" ", ""), r))

            # RECOMPUTE from the stem's own integral
            for r in stem_ints:
                body = norm(R(E[r]))
                body = body.split("=")[0]
                e = parse(body)
                if e is None or not ca_r:
                    continue
                cov.add("recompute")
                key = parse(norm(ca_r[0]))
                if key is None:
                    continue
                integ = [a for a in e.atoms(sp.Integral)]
                definite = integ and all(len(lim) == 3 for i in integ for lim in i.limits)
                if definite:
                    ok = same(e, key)
                    if ok is False:
                        add("RECOMPUTE", si, n, f"@Expression[{r}] evaluates to {sp.nsimplify(sp.N(e.doit(), 15), [sp.pi, sp.sqrt(2), sp.sqrt(3)])}, key is {ca_r[0]}")
                elif integ:
                    integrand = integ[0].function * (e / integ[0]) if e != integ[0] else integ[0].function
                    integrand = sp.simplify(e.subs(integ[0], integ[0].function)) if e != integ[0] else integ[0].function
                    ok = same(sp.diff(key, X), integrand, as_function=True)
                    if ok is False:
                        add("RECOMPUTE", si, n, f"derivative of the key {ca_r[0]} is not the integrand of @Expression[{r}]")
                    if not key.has(C):
                        add("RECOMPUTE", si, n, "indefinite-integral key has no + C")

            # MARKUP: every expression the step uses anywhere (stem, answers, hint, solution,
            # Step-by-Step text and choices, explain errors), not only the solution
            cov.add("markup")
            for r in sorted(set(refs(json.dumps(step)))):
                mb = MISBRACE.search(R(E.get(r, "")))
                if mb:
                    add("MARKUP", si, n, f"@Expression[{r}]: the braces after \\{mb.group(1)} also take in the next term "
                        f"(\"{mb.group(0)[:40]}...\"); it looks right but the math underneath groups it as one argument")

            # CHAIN + ROOTS + FINAL + USUB in the solution
            last_val = None
            udef = None
            for r in sol_refs:
                raw = R(E.get(r, ""))
                if MISBRACE.search(raw):
                    continue          # reported once per question below; its lines cannot be compared
                for h in display_issues(raw, solution=True):
                    add("DISPLAY", si, n, f"solution @Expression[{r}]: {h}")
                eqs = equations(raw)
                for sides in eqs:
                    if len(sides) == 2 and re.fullmatch(r"u", sides[0].replace(" ", "")):
                        udef = parse(sides[1])
                    if len(sides) == 2 and re.fullmatch(r"du", sides[0].replace(" ", "")) and udef is not None:
                        rhs = parse(re.sub(r"\s*d\s*x\s*$", "", sides[1]).strip())
                        if rhs is not None:
                            cov.add("usub")
                            if same(sp.diff(udef, X), rhs, as_function=True) is False:
                                add("USUB", si, n, f"@Expression[{r}]: du = {sides[1]} but u = {sp.latex(udef)} gives du = ({sp.latex(sp.diff(udef, X))}) dx")
                    if len(sides) < 2:
                        continue
                    bad, final, used, total = check_equation(sides, udef=udef)
                    stats["sides"] += total
                    stats["checked"] += used
                    if used >= 2:
                        cov.add("chain")
                    for a, b in bad:
                        add("CHAIN", si, n, f"@Expression[{r}]: \"{a[:70]}\" is not equal to \"{b[:70]}\"")
                    # "x = pi/10" restates a limit or a point; it is not the answer
                    if re.fullmatch(r"\s*[xytu]\s*", sides[0]) and len(sides) == 2:
                        continue
                    if final is not None and not (final.free_symbols - {C}):
                        last_val = (r, final)
                rb = check_roots(eqs)
                if rb and re.search(r"extraneous|discard|reject", " ".join(sol_texts), re.I):
                    rb = []
                for txt, eq in rb:
                    cov.add("roots")
                    add("ROOTS", si, n, f"@Expression[{r}]: x = {txt} does not solve {eq[:80]}")
                # a quantity restated with a unit must keep its value and unit
                for sides in eqs:
                    m = UNIT_ASSIGN.match(R(E.get(r, "")).strip()) if len(eqs) == 1 else None
                    if m:
                        sym, val, unit = m.group(1), m.group(2), (m.group(3) + m.group(4)).replace(" ", "")
                        prevu = unit_seen.setdefault((n, sym), (val, unit, r))
                        if (prevu[0], prevu[1]) != (val, unit):
                            add("RESTATE", si, n, f"{sym} is {prevu[0]} {prevu[1]} in @Expression[{prevu[2]}] but {val} {unit} in @Expression[{r}]")
                    break
            if last_val and ca_r and answer_kind(ca_r[0]) == "expr":
                key = parse(norm(ca_r[0]))
                if key is not None and not key.has(X):
                    cov.add("final")
                    dp = round_like(ca_r[0])
                    fv, kv = num(last_val[1]), num(key)
                    if dp is not None and fv is not None and kv is not None:
                        wrong_final = rhu(fv.real, dp) != rhu(kv.real, dp)
                    else:
                        wrong_final = same(last_val[1], key) is False
                    if wrong_final:
                        add("FINAL", si, n, f"solution ends at @Expression[{last_val[0]}] = {sp.latex(last_val[1])}, key is {ca_r[0]}")
    # QB Desmos graphs (added 2026-10-26): the graph's own variable copy, its window, and
    # the answers and tutor text checked against the graph's function. See desmos_check.py.
    import desmos_check
    dz = desmos_check.check(q, iters, add, lambda tag: coverage.setdefault(1, set()).add(tag),
                            sys.modules[__name__])
    for f in findings:
        f.pop("key", None)
    cov = {k: sorted(v) for k, v in coverage.items()}
    cov["solution_sides_checked"] = f'{stats["checked"]} of {stats["sides"]}'
    if dz:
        cov["desmos_lines_read"] = dz
    return findings, cov


def fmt_iters(lst):
    lst = sorted(set(lst))
    out, i = [], 0
    while i < len(lst):
        j = i
        while j + 1 < len(lst) and lst[j + 1] == lst[j] + 1:
            j += 1
        out.append(str(lst[i]) if i == j else f"{lst[i]}-{lst[j]}")
        i = j + 1
    return ", ".join(out)


def main(argv):
    out_json = None
    if "--json" in argv:
        i = argv.index("--json"); out_json = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    allres = {}
    for path in argv:
        d = json.load(open(path, encoding="utf-8"))
        qs = d if isinstance(d, list) else [d]
        for q in qs:
            f, cov = check_question(q)
            n_it = len(build_iterations(q))
            allres[q.get("name")] = {"iterations": n_it, "findings": f, "coverage": cov}
            print(f"\n=== {q.get('name')}  ({n_it} iterations)  checked: {cov}")
            if not f:
                print("    no findings")
            for x in f:
                print(f"  [{x['check']}] step {x['step']} | iterations {fmt_iters(x['iters'])} | {x['detail']}")
    if out_json:
        json.dump(allres, open(out_json, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
