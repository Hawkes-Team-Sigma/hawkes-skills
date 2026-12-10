#!/usr/bin/env python3
"""Tolerance checks for a Format B question -- the gap found on 2026-08-27.

WHY THIS EXISTS
    BEG 4e 6.3.TB5 came back from Elite with `Tolerance = "0.0005"` on two
    four-decimal steps. Half of the last decimal place at 4 dp is 0.00005, so
    the live record accepted an answer rounded to THREE decimals on a question
    that says "round your answer to four decimal places."

    Nothing caught it. At the time this file was written the bank had:

      * 33 rules in RULES.json, none of which mentioned Tolerance;
      * one mention of "Tolerance" in validate_format_b.py -- inside a comment;
      * tech_answers.py, which computes the right number but has no json.load()
        and no open(): you feed it values by hand, so it never sees a question.

    That is the §8b failure in its worst form -- not a check that matches
    nothing, but a check nobody ever wrote. These are the parts that ARE
    derivable from the question file alone.

WHAT IT CANNOT DO
    It cannot tell whether the table read-off and the technology value diverge,
    because that needs to know what the question computes. That stays the job of
    `hawkes-qb-tech-answers` and its `tech_answers.py` engine. What this does is
    make the ARITHMETIC consequences checkable: a tolerance off the ladder, a
    distractor inside the accepted band, a stored answer that is the table value
    instead of the technology value, and a full-precision entry the tool card
    itself prints that grading would reject.

RULE IDS (for RULES.json / the reviewer checklist)
    tolerance-missing        NOTE   FR step grades with no Tolerance at all
    tolerance-redundant      NOTE   above 0 but below one unit (the retired
                                    half-ULP rung) -- adds nothing (2026-09-25)
    tolerance-ladder         WARN   wider than the 1-ULP table band

    THE RULE (2026-09-25, Elite live test on 3.3.RD1-3, author confirmed):
    Tolerance is "0" when every route rounds to the same displayed value and one
    full unit when a table read-off and technology can differ in the last place.
    QB reads the entry at DecimalAccuracy places before comparing, so the old
    half-ULP rung added nothing. The old too-tight ERROR said the opposite and is
    retired. The two relaxed findings are NOTES so the hundreds of half-ULP
    steps already in the bank do not trip the ratchet; fix them when opened.
    tolerance-collision      ERROR  a distractor sits inside the accepted band
    tolerance-answer-drift   WARN   correct answer's own tolerance != the step's
    answer-not-technology    ERROR  stored answer != round-half-up(full precision)
    full-precision-rejected  ERROR  the value a tool card prints would be marked wrong
"""
from __future__ import annotations

import math
import re
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

__all__ = ["check_tolerance"]

VAR_REF = re.compile(r"^\\variable\[(\w+)\]\[(\w+)\]$")
FR_TYPES = ("freeresponse", "fr")


# --------------------------------------------------------------------------- utils
def _num(x):
    """Parse a cell/answer to float. Accepts U+2212, thin spaces and 1{,}234."""
    if x is None:
        return None
    s = str(x).strip().replace("−", "-").replace(" ", "")
    s = s.replace("{,}", "").replace(",", "")
    if not s or s in ("-", "."):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _round_half_up(x, dp):
    """QB displays the answer half-up. Python's default is banker's rounding."""
    try:
        return float(Decimal(repr(float(x))).quantize(
            Decimal(1).scaleb(-dp), rounding=ROUND_HALF_UP))
    except (InvalidOperation, ValueError, TypeError):
        return None


def _col_index(letter):
    """'A'->0, 'Z'->25, 'AA'->26. Past 26 columns the names go Excel-style."""
    n = 0
    for ch in str(letter).upper():
        if not ("A" <= ch <= "Z"):
            return None
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def _decimals(x):
    s = str(x).strip().replace("−", "-")
    return len(s.split(".", 1)[1]) if "." in s else 0


def _fmt(x, dp):
    return f"{x:.{dp}f}"


def _var_columns(data):
    """{var name: [[row cells], ...]} for every variable that carries a set."""
    out = {}
    for v in data.get("variables", []) or []:
        if isinstance(v, dict) and v.get("name") and isinstance(v.get("set"), list):
            out[str(v["name"])] = v["set"]
    return out


def _resolve(value, varsets):
    """An answer value -> (label, [per-iteration floats]) or (label, None).

    Handles the two shapes that actually grade: a bare \\variable[NAME][COL]
    reference, and a literal number baked into the answer.
    """
    s = str(value or "").strip()
    m = VAR_REF.match(s)
    if m:
        name, col = m.group(1), m.group(2)
        rows = varsets.get(name)
        ci = _col_index(col)
        if rows is None or ci is None or ci >= len(rows[0]):
            return f"{name}[{col}]", None
        vals = [_num(r[ci]) for r in rows]
        return f"{name}[{col}]", (vals if all(v is not None for v in vals) else None)
    lit = _num(s)
    if lit is not None:
        return s, [lit]
    return s, None


def _steps_dp_tol(step):
    """(dp, tolerance, where_tol_came_from) for one step, or (None, ...)."""
    md = step.get("metadata") or {}
    dp = md.get("DecimalAccuracy")
    tol = md.get("Tolerance")
    src = "metadata"
    corrects = [a for a in step.get("answers", []) or []
                if isinstance(a, dict) and str(a.get("credit")) == "100"]
    if dp is None:
        per = [a.get("decimalAccuracy") for a in corrects]
        dp = next((x for x in per if x is not None), None)
        src = "answer"
    if tol is None:
        per = [a.get("tolerance") for a in corrects]
        tol = next((x for x in per if x is not None), None)
        src = "answer"
    try:
        dp = int(str(dp).strip()) if dp is not None else None
    except ValueError:
        dp = None
    return dp, tol, src


# --------------------------------------------------------------------------- check
def check_tolerance(data, errors, warnings, notes=None):
    varsets = _var_columns(data)

    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        atype = step.get("answerType") or data.get("answerType") or ""
        if str(atype).lower() not in FR_TYPES:
            continue          # an MC step grades by choice, not by tolerance

        answers = [a for a in step.get("answers", []) or [] if isinstance(a, dict)]
        if not answers:
            continue

        # A free-response step whose answers are TEXT does not grade by a
        # tolerance at all, so the ladder has nothing to say about it. BEG 4e
        # 3.3.CQ1 matches four boxplot statements to the letters "A"/"B" and was
        # reported as an exact-match risk on every run; there is no last decimal
        # place for the table and the technology to disagree about.
        # (2026-09-08.)
        _vals = []
        for _a in answers:
            for _tb in (_a.get("textBoxes") or []):
                if isinstance(_tb, dict):
                    _vals.append(_tb.get("value"))
            if _a.get("value") is not None:
                _vals.append(_a.get("value"))
        if _vals and not any(_resolve(v, varsets)[1] for v in _vals):
            continue

        dp, tol_raw, src = _steps_dp_tol(step)
        if dp is None:
            continue          # check_decimal_accuracy() owns the missing-dp case
        if dp <= 0:
            # DecimalAccuracy "0" is a SENTINEL, not "round to whole numbers".
            # 27 steps in the bank carry it alongside tolerances of 0, 0.0001
            # and 0.5 — three settings that cannot all mean zero decimals. A
            # first pass reported all 10 of the 0.0001 ones as "tighter than
            # half of 0.5", which is the check being wrong, not the questions.
            continue

        half = 0.5 * (10.0 ** -dp)
        one = 10.0 ** -dp
        tol = _num(tol_raw)

        # ---------------------------------------------------- the tolerance value
        NOTES = notes if notes is not None else warnings
        if tol_raw is None:
            NOTES.append(
                f"steps[{si}]: FR step grades to {dp} decimal places but no "
                f"Tolerance is set — set it explicitly: \"0\" when every route "
                f"rounds to the same value, \"{_fmt(one, dp)}\" when a table "
                f"read-off and technology can differ in the last place "
                f"[tolerance-missing]")
            tol = None
        elif tol is None:
            errors.append(
                f"steps[{si}]: metadata.Tolerance is {tol_raw!r}, which is not a "
                f"number [tolerance-missing]")
        elif tol == 0:
            pass          # the default rung (2026-09-25)
        elif tol < one * 0.999999:
            NOTES.append(
                f"steps[{si}]: Tolerance {tol_raw!r} is between 0 and one decimal "
                f"place at {dp} dp — the retired half-unit rung. QB already reads "
                f"the entry at {dp} decimals, so it adds nothing: set \"0\", or "
                f"\"{_fmt(one, dp)}\" if a table route differs in the last place "
                f"(Elite, 3.3.RD1, 2026-09-25) [tolerance-redundant]")
        elif tol > one * 1.000001:
            # a tolerance of t accepts anything inside a band 2t wide, which is
            # the rounding interval of round(-log10(2t)) decimal places
            asked = int(round(-math.log10(2 * tol)))
            warnings.append(
                f"steps[{si}]: Tolerance {tol_raw!r} is looser than one decimal "
                f"place at {dp} dp ({_fmt(one, dp)}) — it accepts an answer "
                f"rounded to about {max(asked, 1)} decimals on a question that "
                f"asks for {dp}. The rule is \"0\" (every route agrees) or "
                f"\"{_fmt(one, dp)}\" (a table route differs by one unit in the "
                f"last place) [tolerance-ladder]")

        # ------------------------------------------- per-answer drift on a CA
        for a in answers:
            if str(a.get("credit")) != "100":
                continue      # a distractor's own tolerance never grades
            at = _num(a.get("tolerance"))
            if at is not None and tol is not None and abs(at - tol) > tol * 1e-6:
                warnings.append(
                    f"steps[{si}]: the correct answer {a.get('value')!r} carries "
                    f"tolerance {a.get('tolerance')!r} but the step says "
                    f"{tol_raw!r} — QB grades on one of them and a round trip "
                    f"can swap which [tolerance-answer-drift]")

        if tol is None:
            continue
        # QB reads the entry at DecimalAccuracy places before comparing, so what
        # a student can type and have accepted reaches half a unit either side
        # even at Tolerance 0 (Elite's live test, 2026-09-25).
        accepted = max(tol, half)

        # -------------------------------------------------------- resolve values
        resolved = []
        for a in answers:
            label, vals = _resolve(a.get("value"), varsets)
            resolved.append((a, label, vals))

        corrects = [(a, l, v) for a, l, v in resolved
                    if str(a.get("credit")) == "100" and v]
        wrongs = [(a, l, v) for a, l, v in resolved
                  if str(a.get("credit")) != "100" and v]

        # ------------------------------------------------- collision, per iteration
        for ca, clab, cvals in corrects:
            for da, dlab, dvals in wrongs:
                n = min(len(cvals), len(dvals))
                worst, worst_it = None, None
                for r in range(n):
                    gap = abs(cvals[r] - dvals[r])
                    if worst is None or gap < worst:
                        worst, worst_it = gap, r + 1
                if worst is None:
                    continue
                if worst <= tol + 1e-12:
                    errors.append(
                        f"steps[{si}]: distractor {dlab} is INSIDE the accepted "
                        f"band of the correct answer {clab} in iteration "
                        f"{worst_it} (gap {worst:.6g} <= Tolerance {tol:g}) — a "
                        f"wrong answer scores 100 [tolerance-collision]")
                elif tol > 0 and worst < 2 * tol:
                    warnings.append(
                        f"steps[{si}]: Tolerance {tol:g} is more than half the "
                        f"distance to distractor {dlab} (gap {worst:.6g} in "
                        f"iteration {worst_it}) — house guardrail is to never "
                        f"widen past half that distance [tolerance-collision]")

        # ------------------------------- the full-precision twin the tool cards show
        # Only the answer shown as correct (isCorrect) must be the technology value. A second
        # 100% answer that is NOT shown as correct is the table / by-hand route accepted beside
        # it (dual-CA, hawkes-qb-tech-answers; author 2026-09-30), and differs from technology
        # by design, so holding it to the technology twin is a false error.
        shown = [c for c in corrects if c[0].get("isCorrect") is True] or corrects
        for ca, clab, cvals in shown:
            twin = _find_full_precision_twin(varsets, clab, cvals, dp, one)
            if not twin:
                continue
            tlab, tvals = twin
            # A table-directed question shows the table value; technology is accepted by another
            # 100% answer that is not shown (Hala 2026-11-24, 6.2.CQ2: "If this question stem and
            # objective says using table then it must only show table"). Then no student who used
            # technology is marked wrong, so neither error applies.
            def _takes_tech(vals):
                return all(_round_half_up(f, dp) is not None and abs(_round_half_up(f, dp) - v) <= 10.0 ** -(dp + 6)
                           for f, v in zip(tvals, vals))
            if any(_takes_tech(ov) for oa, olab, ov in corrects if olab != clab):
                continue
            for r, (full, stored) in enumerate(zip(tvals, cvals), start=1):
                want = _round_half_up(full, dp)
                if want is not None and abs(want - stored) > 10.0 ** -(dp + 6):
                    errors.append(
                        f"steps[{si}]: the stored answer {clab} is "
                        f"{_fmt(stored, dp)} in iteration {r}, but the "
                        f"full-precision column {tlab} rounds to "
                        f"{_fmt(want, dp)} — the table value was stored where "
                        f"the technology value belongs, so every student who "
                        f"used a calculator is marked wrong "
                        f"[answer-not-technology]")
                    break
            worst = max(abs(f - s) for f, s in zip(tvals, cvals))
            if worst > accepted * 1.000001:
                bad = max(range(len(tvals)),
                          key=lambda i: abs(tvals[i] - cvals[i])) + 1
                errors.append(
                    f"steps[{si}]: the full-precision value the technology card "
                    f"prints ({tlab} = {tvals[bad - 1]}) is {worst:.3g} from the "
                    f"stored answer in iteration {bad}, outside what QB accepts "
                    f"({accepted:g}) — a student who types what the tool showed them is "
                    f"marked wrong [full-precision-rejected]")


def _find_full_precision_twin(varsets, clab, cvals, dp, one):
    """The un-rounded column the tool cards display for this answer, if any.

    Identified positively: same variable, more decimals than the answer, and
    within one unit in the last place of the stored answer in EVERY iteration.
    That shape only fits the full-precision twin -- a distractor column sits
    orders of magnitude further away.
    """
    if "[" not in clab:
        return None
    name = clab.split("[", 1)[0]
    rows = varsets.get(name)
    if not rows or len(rows) != len(cvals):
        return None
    want_col = clab.split("[", 1)[1].rstrip("]")
    ncols = len(rows[0])
    best = None
    for ci in range(ncols):
        vals = [_num(r[ci]) for r in rows]
        if any(v is None for v in vals):
            continue
        letter = _letter(ci)
        if letter == want_col:
            continue
        nd = max(_decimals(r[ci]) for r in rows)
        if nd <= dp:
            continue                      # not a full-precision column
        # the most decimals wins: a tool's display one place longer than the answer (Excel's widened
        # column, 341.5150285) is itself rounded and would round the answer wrongly (F3, 2026-12-10)
        if all(abs(v - s) < one for v, s in zip(vals, cvals)) and (best is None or nd > best[0]):
            best = (nd, f"{name}[{letter}]", vals)
    return best[1:] if best else None


def _letter(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# --------------------------------------------------------------------------- CLI
def _main(argv=None):
    import argparse
    import json
    import pathlib
    import sys

    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="+", help="question .json file(s) or a directory")
    ap.add_argument("--quiet", action="store_true",
                    help="only print files that have a finding")
    args = ap.parse_args(argv)

    files = []
    for p in args.paths:
        path = pathlib.Path(p)
        if path.is_dir():
            files += sorted(x for x in path.rglob("*.json")
                            if ".bak" not in x.name)
        else:
            files.append(path)

    n_err = n_warn = n_files = 0
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception as exc:                       # noqa: BLE001
            print(f"SKIP  {f.name}: {exc}")
            continue
        if not isinstance(data, dict):
            continue
        errors, warnings = [], []
        check_tolerance(data, errors, warnings)
        if errors or warnings:
            n_files += 1
            print(f"\n=== {f.name}")
            for w in warnings:
                print(f"  WARN  {w}")
            for e in errors:
                print(f"  ERROR {e}")
        elif not args.quiet:
            print(f"ok    {f.name}")
        n_err += len(errors)
        n_warn += len(warnings)

    print(f"\n{len(files)} file(s) checked — {n_err} error(s), {n_warn} "
          f"warning(s) across {n_files} file(s).")
    return 1 if n_err else 0


if __name__ == "__main__":
    raise SystemExit(_main())
