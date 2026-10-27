#!/usr/bin/env python3
"""desmos_check.py - check the QB Desmos graphs of a scraped calculus question, in EVERY iteration.

Added 2026-10-26. A question that embeds a QB Desmos graph (@DesmosGraph[n] in a stem, a
solution, an explain error or a Step-by-Step) used to come back from the scraper with the
placeholder only, so nothing checked the graph against the answers. Collector v4.36 writes
every graph to `_desmosGraphs` (index, size, viewport, and the full expression list). The
graph carries its OWN copy of the variable table, as Desmos lists:

    v_{varA}=[1,-2,3,...][v_{varIndex}]

and QB sets v_{varIndex} to the iteration number. So the graph a student sees in iteration
k is drawn from the graph's copy, not from QB's variable table, and the two can drift apart.

Checks, per iteration (each is a calculator finding, merged like the others):
  DESMOS_MISSING  @DesmosGraph[n] is placed in the question but the scrape has no graph n.
  DESMOS_VARS     the graph's copy of a variable column differs from QB's variable table, or
                  the graph's list / iteration slider has a different number of iterations.
  DESMOS_MATH     the graph contradicts the answers: a correct limit statement that is false
                  for the graph's function, a wrong one that is true, an "increases/decreases
                  without bound ... from the left/right" sentence that the graph contradicts,
                  or a dashed vertical line drawn where the function has no vertical asymptote.
  DESMOS_VIEW     a dashed vertical line or a labeled point that falls outside the graph's
                  window in some iteration (the student cannot see it).

What it reads: function definitions f(x)=..., dashed vertical lines x=..., labeled points
P=(a,b), and limit statements \\lim_{x\\to a^{-}} f(x) = L in answers and tutor text. A
graph line it cannot parse is counted, never guessed: the coverage line says how many it read.
"""
import re
import sympy as sp

X = sp.Symbol("x")
INF_WORDS = {"∞": sp.oo, "\\infty": sp.oo, "inf": sp.oo, "+∞": sp.oo, "+\\infty": sp.oo,
             "−∞": -sp.oo, "-∞": -sp.oo, "-\\infty": -sp.oo, "−\\infty": -sp.oo, "-inf": -sp.oo}


# ------------------------------------------------------------------ helpers
def _norm_cell(s):
    s = str(s if s is not None else "").strip().replace("−", "-").replace("\\infty", "∞")
    s = re.sub(r"\s+", "", s)
    return s


def _same_cell(a, b):
    a, b = _norm_cell(a), _norm_cell(b)
    if a == b:
        return True
    try:
        return abs(float(a) - float(b)) < 1e-9
    except ValueError:
        return a.lower() == b.lower()


def _split_list(body):
    out, depth, cur = [], 0, ""
    for ch in body:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [c.strip() for c in out]


def _to_value(s):
    """A limit's right-hand side or a cell: +-infinity, a number, or None (DNE / text)."""
    t = _norm_cell(s).replace("{", "").replace("}", "").replace("\\left", "").replace("\\right", "")
    t = t.replace("\\displaystyle", "")
    if t in ("∞", "+∞"):
        return sp.oo
    if t == "-∞":
        return -sp.oo
    if re.fullmatch(r"(?i)dne|doesnotexist|\\text\(dne\)", t):
        return "DNE"
    try:
        return sp.nsimplify(float(t), rational=True)
    except ValueError:
        return None


def _strip_html(t):
    t = re.sub(r"<[^>]+>", " ", t or "")
    t = t.replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", t).strip()


# ------------------------------------------------------------------ the graph's own variables
def graph_lists(graph, var_names):
    """{'var[A]': ['1','-2',...]} from the graph's v_{varA}=[...][v_{varIndex}] lines."""
    out, slider_max = {}, None
    for e in graph.get("expressions", []):
        lt = e.get("latex") or ""
        if re.match(r"v_\{varIndex\}\s*=", lt):
            try:
                slider_max = int(float((e.get("slider") or {}).get("max")))
            except (TypeError, ValueError):
                pass
            continue
        m = re.match(r"v_\{(\w+?)([A-Z]+)\}\s*=\s*\[(.*)\]\s*\[\s*v_\{varIndex\}\s*\]\s*$", lt)
        if m and m.group(1) in var_names:
            out[f"{m.group(1)}[{m.group(2)}]"] = _split_list(m.group(3))
    return out, slider_max


def _subst(latex, lists, k):
    """Put iteration k's values (from the GRAPH's lists) into a Desmos LaTeX line."""
    def rep(m):
        key = f"{m.group(1)}[{m.group(2)}]"
        vals = lists.get(key)
        if not vals or k - 1 >= len(vals):
            raise KeyError(key)
        v = vals[k - 1].replace("−", "-")
        return "(" + v + ")"
    return re.sub(r"v_\{(\w+?)([A-Z]+)\}", rep, latex)


def _parse(cic, latex):
    t = re.sub(r"\\operatorname\{round\}", r"\\operatorname{rnd}", latex)
    e = cic.parse(t)
    if e is None:
        e = cic.parse(cic.norm(t))
    if e is None:
        return None
    try:
        return sp.nsimplify(e, rational=True)
    except Exception:
        return e


# ------------------------------------------------------------------ limits
LIM = re.compile(
    r"\\lim_\{\s*x\s*(?:\\to|→|\\rightarrow)\s*(?P<a>.+?)\s*(?:\^\{?\s*(?P<side>[+-])\s*\}?)?\s*\}"
    r"\s*\{?\s*(?P<f>[a-zA-Z])\s*\\left\s*\(\s*x\s*\\right\s*\)\s*\}?\s*=\s*(?P<L>.+?)\s*\.?\s*$")


def _limit(cic, f, a, side):
    try:
        with cic.time_limit(8):
            if side in ("+", "-"):
                return sp.limit(f, X, a, dir=side)
            lo, hi = sp.limit(f, X, a, dir="-"), sp.limit(f, X, a, dir="+")
            return lo if lo == hi else "DNE"
    except Exception:
        return None


def _fmt(v):
    return {sp.oo: "∞", -sp.oo: "−∞"}.get(v, str(v))


# ------------------------------------------------------------------ main entry
def check(q, iters, add, cov, cic):
    """Run every Desmos check. `add(check, step, iteration, detail)` records a finding;
    `cov(tag)` records that a check ran. Returns the number of graph lines read / total."""
    text_all = []
    for st in q.get("steps", []):
        text_all.append(st.get("questionStatement", ""))
        text_all.append(st.get("solution", ""))
        text_all.append(st.get("explainError", ""))
        text_all.append(st.get("hint", ""))
        text_all.append(st.get("stepByStepHeader", ""))
        for a in st.get("answers", []):
            text_all.append(a.get("explainError", ""))
        for s in st.get("stepByStep") or []:
            text_all += [s.get("instruction", ""), s.get("solution", "")]
    placed = sorted({int(n) for n in re.findall(r"@DesmosGraph\[(\d+)\]", " ".join(text_all))})
    graphs = q.get("_desmosGraphs")
    if not placed and not graphs:
        return None
    if graphs is None:
        cov("desmos: not in this scrape")
        return None
    cov("desmos")
    by_index = {g.get("index", 0): g for g in graphs}
    for n in placed:
        if n not in by_index:
            add("DESMOS_MISSING", 1, 1, f"@DesmosGraph[{n}] is placed in the question, but there is no Desmos graph {n}")

    var_names = {v.get("name", "var") for v in q.get("variables") or []}
    table = {}
    for v in q.get("variables") or []:
        for i, row in enumerate(v.get("set") or []):
            for j, cell in enumerate(row):
                table.setdefault(f"{v.get('name', 'var')}[{cic.col_letter(j)}]", {})[i + 1] = cell
    n_it = len(iters)
    E = cic.expr_map(q)
    read = total = 0

    for gi, g in sorted(by_index.items()):
        lists, smax = graph_lists(g, var_names)
        gl = f"Desmos graph {gi}"

        # ---- DESMOS_VARS: the graph's copy of the table
        if lists:
            if smax is not None and smax != n_it:
                add("DESMOS_VARS", 1, 1, f"{gl}: its iteration slider runs 1 to {smax}, QB has {n_it} iterations")
            for key, vals in sorted(lists.items()):
                if len(vals) != n_it:
                    add("DESMOS_VARS", 1, 1, f"{gl}: its list for {key} has {len(vals)} values, QB has {n_it} iterations")
                for k in range(1, n_it + 1):
                    qb = table.get(key, {}).get(k)
                    gv = vals[k - 1] if k - 1 < len(vals) else None
                    if qb is not None and gv is not None and not _same_cell(qb, gv):
                        add("DESMOS_VARS", 1, k, f"{gl}: shows {key} = {gv}, QB's table has {qb}")

        vp = g.get("viewport") or {}
        exprs = [e for e in g.get("expressions", []) if e.get("type") == "expression" and e.get("latex")]
        funcs_tex = {}
        dashed = []
        points = []
        for e in exprs:
            lt = e["latex"]
            if re.match(r"v_\{", lt):
                continue
            m = re.match(r"^([a-zA-Z])\\left\(x\\right\)\s*=\s*(.+)$", lt) or re.match(r"^([a-zA-Z])\(x\)\s*=\s*(.+)$", lt)
            if m:
                funcs_tex[m.group(1)] = m.group(2)
                continue
            m = re.match(r"^x\s*=\s*(.+)$", lt)
            if m and (e.get("lineStyle") or "").upper() == "DASHED":
                dashed.append(m.group(1))
                continue
            m = re.match(r"^([A-Za-z](?:_\{\w+\})?)\s*=\s*\\left\((.+)\\right\)\s*$", lt) or \
                re.match(r"^([A-Za-z](?:_\{\w+\})?)\s*=\s*\((.+)\)\s*$", lt)
            if m and e.get("showLabel"):
                parts = _split_list(m.group(2))
                if len(parts) == 2:
                    points.append((m.group(1), parts))

        for k in range(1, n_it + 1):
            vals_k = {key: vals for key, vals in lists.items()}
            funcs = {}
            for name, tex in funcs_tex.items():
                total += 1
                try:
                    e = _parse(cic, _subst(tex, vals_k, k))
                except KeyError:
                    e = None
                if e is not None and e.free_symbols <= {X}:
                    funcs[name] = e
                    read += 1
            one_f = list(funcs.values())[0] if len(funcs) == 1 else None

            # ---- dashed vertical lines: asymptotes, and on screen
            asym = []
            for tex in dashed:
                total += 1
                try:
                    a = _parse(cic, _subst(tex, vals_k, k))
                except KeyError:
                    a = None
                if a is None or a.free_symbols:
                    continue
                read += 1
                asym.append(a)
                cov("desmos_view")
                if vp and not (float(vp.get("xmin", -1e9)) <= float(a) <= float(vp.get("xmax", 1e9))):
                    add("DESMOS_VIEW", 1, k, f"{gl}: the dashed line x = {a} is outside the window "
                        f"(x from {vp.get('xmin')} to {vp.get('xmax')})")
                if funcs:
                    cov("desmos_math")
                    lims = [_limit(cic, f, a, s) for f in funcs.values() for s in "-+"]
                    if lims and None not in lims and not any(l in (sp.oo, -sp.oo) for l in lims):
                        add("DESMOS_MATH", 1, k, f"{gl}: the dashed line x = {a} is drawn as an asymptote, "
                            f"but the function has no vertical asymptote there")

            # ---- labeled points on screen
            for name, (ax, ay) in points:
                total += 1
                try:
                    px = _parse(cic, re.sub(r"\\operatorname\{round\}\\left\(|\\operatorname\{round\}\(", "(", _subst(ax, vals_k, k)).split(",")[0] + ")")
                    py = _parse(cic, re.sub(r"\\operatorname\{round\}\\left\(|\\operatorname\{round\}\(", "(", _subst(ay, vals_k, k)).split(",")[0] + ")")
                except KeyError:
                    continue
                if px is None or py is None or px.free_symbols or py.free_symbols:
                    continue
                read += 1
                cov("desmos_view")
                if vp and not (float(vp["xmin"]) <= float(px) <= float(vp["xmax"])
                               and float(vp["ymin"]) <= float(py) <= float(vp["ymax"])):
                    add("DESMOS_VIEW", 1, k, f"{gl}: the labeled point {name} = ({px}, {py}) is outside the window")

            # ---- the answers and the tutor against the graph's function
            if not funcs:
                continue
            itv = (iters[k - 1] if k - 1 < len(iters) else {}).get("iterationValues", {})
            R = lambda s: cic.resolve(s, itv)

            def lim_ok(latex):
                m = LIM.search(R(latex).replace("\\displaystyle", ""))
                if not m:
                    return None
                f = funcs.get(m.group("f")) or one_f
                a = _parse(cic, m.group("a").strip("{} "))
                L = _to_value(m.group("L"))
                if f is None or a is None or a.free_symbols or L is None:
                    return None
                got = _limit(cic, f, a, m.group("side") or "")
                if got is None:
                    return None
                side = {"-": "left", "+": "right"}.get(m.group("side"), "both sides")
                return got == L, f"limit of {m.group('f')}(x) as x approaches {a} from the {side} is {_fmt(got)}" \
                    if side != "both sides" else f"limit of {m.group('f')}(x) as x approaches {a} is {_fmt(got)}"

            def words_ok(text):
                """'... decrease without bound as x approaches a from the left' and
                'from the left, the function values (of f) increase without bound'."""
                t = _strip_html(R(text))
                t = re.sub(r"@Expression\[(\d+)\]", lambda m: " {" + R(E.get(int(m.group(1)), "")) + "} ", t)
                res = []
                pats = [r"(?P<dir>increase|decrease)s?\s+without bound\s+as\s+x\s+approaches\s+\{(?P<a>[^}]*)\}\s+from the\s+(?P<side>left|right)",
                        r"approaches\s+(?:the vertical asymptote\s+)?\{(?P<a>[^}]*)\}\s+from the\s+(?P<side>left|right),?\s+the function values(?:\s+of\s+\{[^}]*\})?\s+(?P<dir>increase|decrease)s?\s+without bound"]
                for p in pats:
                    for m in re.finditer(p, t):
                        if one_f is None:
                            continue
                        a_tex = re.sub(r"^\s*x\s*=\s*", "", m.group("a"))
                        a = _parse(cic, a_tex)
                        if a is None or a.free_symbols:
                            continue
                        got = _limit(cic, one_f, a, "-" if m.group("side") == "left" else "+")
                        if got is None:
                            continue
                        want = sp.oo if m.group("dir") == "increase" else -sp.oo
                        res.append((got == want, f"the graph's function {'increases' if got == sp.oo else 'decreases' if got == -sp.oo else 'tends to ' + _fmt(got)}"
                                    f" as x approaches {a} from the {m.group('side')}, the text says it {m.group('dir')}s without bound"))
                return res

            for si, st in enumerate(q.get("steps", []), 1):
                groups = [("answer", st.get("answers", []))] + \
                         [(f"Step-by-Step {j} answer", s.get("answers", [])) for j, s in enumerate(st.get("stepByStep") or [], 1)]
                for label, answers in groups:
                    for ai, a in enumerate(answers, 1):
                        t = a.get("_template") or a.get("text") or a.get("value") or ""
                        correct = bool(a.get("isCorrect"))
                        for r in cic.refs(t) or []:
                            res = lim_ok(E.get(r, ""))
                            if res is None:
                                continue
                            cov("desmos_math")
                            ok, why = res
                            if correct and not ok:
                                add("DESMOS_MATH", si, k, f"{gl}: {label} {ai}, marked correct (@Expression[{r}]), is false for the graph: {why}")
                            if not correct and ok:
                                add("DESMOS_MATH", si, k, f"{gl}: {label} {ai}, marked wrong (@Expression[{r}]), is true for the graph: {why}")
                        for ok, why in words_ok(t):
                            cov("desmos_math")
                            if correct and not ok:
                                add("DESMOS_MATH", si, k, f"{gl}: {label} {ai}, marked correct, contradicts the graph: {why}")
                            if not correct and ok:
                                add("DESMOS_MATH", si, k, f"{gl}: {label} {ai}, marked wrong, matches the graph: {why}")
                tutor = [("solution", st.get("solution", ""))] + \
                        [(f"Step-by-Step {j} instruction", s.get("instruction", "")) for j, s in enumerate(st.get("stepByStep") or [], 1)] + \
                        [(f"Step-by-Step {j} solution", s.get("solution", "")) for j, s in enumerate(st.get("stepByStep") or [], 1)]
                for label, t in tutor:
                    for r in cic.refs(t):
                        res = lim_ok(E.get(r, ""))
                        if res is None:
                            continue
                        cov("desmos_math")
                        if not res[0]:
                            add("DESMOS_MATH", si, k, f"{gl}: the {label} states @Expression[{r}], which is false for the graph: {res[1]}")
                    for ok, why in words_ok(t):
                        cov("desmos_math")
                        if not ok:
                            add("DESMOS_MATH", si, k, f"{gl}: the {label} contradicts the graph: {why}")
    return f"{read} of {total}"
