#!/usr/bin/env python3
"""tech_answers.py -- the multi-technology answer / tolerance engine for Hawkes QB.

Purpose (the four jobs the QB author needs done for every calculation question):

  1. ACTUALLY COMPUTE the answer as each of the 9 technologies would produce it --
     TI-84, Excel, Desmos, R, Minitab, Rguroo, SPSS, JMP, Hawkes -- not a
     screenshot, the real number from each tool's own algorithm.
  2. DERIVE THE TOLERANCE that accepts every technology variant (and the by-hand /
     table value) for ALL iterations, at a sensible decimal accuracy.
  3. GUARD AGAINST COLLISION: prove the tolerance band around the correct answer
     never swallows a distractor, for every iteration.
  4. FLAG DUAL-CA: when a by-hand / table method and the technology method diverge
     by more than the tolerance can bridge (the classic 11.2 Welch-df case), emit
     TWO free-response correct answers, both credit 100, so a student using either
     route is accepted.

Design notes
------------
* Technologies that share an algorithm share a value. We compute *per method*, then
  report which of the 9 tools use each method. Most distribution lookups (normal,
  binomial, t, chi-square) agree to full float precision across TI/Excel/Desmos/R/
  Minitab/etc -- the only spread there is table-rounded vs full-precision.
* The genuine tool-to-tool numeric splits live in a handful of operations
  (percentile/quartile, two-sample-t df, sample-vs-population SD). Those are modeled
  explicitly.
* Rounding is HALF-UP to the display precision (the Hawkes house rule; Python's
  banker's rounding is NOT used for the displayed answer).
* Dependencies: numpy + scipy.stats (both standard). No pandas.

CLI
---
    python3 tech_answers.py percentile --data 12,15,17,21,24,28,30 --p 25
    python3 tech_answers.py two-sample-t-df --n1 12 --s1 4.2 --n2 15 --s2 6.8
    python3 tech_answers.py normal-cdf --mean 0 --sd 1 --lo -2.09 --hi 2.09 --dp 4
    python3 tech_answers.py binomial-upper --n 20 --p 0.35 --x 9 --dp 4
    python3 tech_answers.py plan --values 0.9634,0.9634,0.9633 --distractors 0.5,0.0366 --dp 4

Import
------
    from tech_answers import compute, plan_answer, MethodResult
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, field, asdict
from decimal import Decimal, ROUND_HALF_UP
from typing import Callable, Dict, List, Optional, Sequence

import numpy as np
from scipy import stats

# The nine technologies, in house order.
TOOLS = ["TI-84", "Excel", "Desmos", "R", "Minitab", "Rguroo", "SPSS", "JMP", "Hawkes"]

# House tolerance constants (see references/TOLERANCE_DECIMALS.md).
#   HALF_ULP(dp)          -- half of one unit in the last displayed place; the
#                            floor tolerance for a single-method (all tools agree)
#                            answer so rounding at the boundary is accepted.
#   TABLE_TECH_TOLERANCE  -- table-read vs full-precision technology can differ by
#                            0.0001; the confirmed binomial/normal cumulative band.
TABLE_TECH_TOLERANCE = {"Tolerance": "0.0001", "DecimalAccuracy": "4"}


# --------------------------------------------------------------------------- #
# rounding                                                                     #
# --------------------------------------------------------------------------- #
def round_half_up(x: float, dp: int) -> float:
    """Round HALF-UP to dp decimals (the displayed-answer rule)."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return x
    q = Decimal(1).scaleb(-dp)  # 10**-dp
    return float(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


def half_ulp(dp: int) -> float:
    """Half of one unit in the last displayed decimal place."""
    return 0.5 * (10 ** (-dp))


# --------------------------------------------------------------------------- #
# result model                                                                #
# --------------------------------------------------------------------------- #
@dataclass
class MethodResult:
    """One computational method and the tools that use it."""
    method: str                 # short label, e.g. "Welch (Satterthwaite df)"
    value: float                # full-precision value
    tools: List[str]            # which of the 9 technologies produce it
    note: str = ""              # human note (formula / caveat)

    def rounded(self, dp: int) -> float:
        return round_half_up(self.value, dp)


@dataclass
class ComputeResult:
    op: str
    inputs: Dict
    methods: List[MethodResult]
    # filled by summarize():
    dp_recommended: Optional[int] = None
    clusters: List[List[MethodResult]] = field(default_factory=list)

    def values(self) -> List[float]:
        return [m.value for m in self.methods]


# --------------------------------------------------------------------------- #
# quantile / percentile -- the biggest tool-to-tool split                     #
# --------------------------------------------------------------------------- #
def _hf_quantile(a: Sequence[float], p: float, htype: int) -> float:
    """Hyndman & Fan quantile, types 4-9 (p in [0,1]). Matches R's `type=`."""
    x = sorted(float(v) for v in a)
    n = len(x)
    if n == 0:
        return float("nan")
    if n == 1:
        return x[0]

    # (a, b) parameters for the generalized H&F definition.
    ab = {
        4: (0.0, 1.0),
        5: (0.5, 0.5),
        6: (0.0, 0.0),   # Excel PERCENTILE.EXC, Minitab, SPSS (weighted, "6"), JMP
        7: (1.0, 1.0),   # Excel PERCENTILE.INC, R default, NumPy 'linear', Desmos
        8: (1 / 3, 1 / 3),
        9: (3 / 8, 3 / 8),
    }[htype]
    aa, bb = ab
    h = (n + 1 - aa - bb) * p + aa  # 1-based fractional rank
    h = min(max(h, 1.0), float(n))
    lo = int(math.floor(h))
    frac = h - lo
    hi = min(lo + 1, n)
    return x[lo - 1] + frac * (x[hi - 1] - x[lo - 1])


def _textbook_quartile(a: Sequence[float], which: int) -> float:
    """TI-84 / Hawkes textbook (Moore & McCabe / Tukey) Q1 & Q3: median of the
    lower / upper half, EXCLUDING the overall median when n is odd."""
    x = sorted(float(v) for v in a)
    n = len(x)
    mid = n // 2
    if n % 2 == 0:
        lower, upper = x[:mid], x[mid:]
    else:
        lower, upper = x[:mid], x[mid + 1:]
    return float(np.median(lower if which == 1 else upper))


def op_percentile(data: Sequence[float], p: float) -> ComputeResult:
    """p is a percentile in 0..100. Models every quartile/percentile convention
    the 9 tools use. When p is 25 or 75 the textbook (median-of-halves) rule is
    included, because that is what TI-84 1-Var Stats and the Hawkes text report."""
    frac = p / 100.0
    methods: List[MethodResult] = []

    v7 = _hf_quantile(data, frac, 7)
    methods.append(MethodResult(
        "Inclusive / H&F-7 (linear)", v7,
        ["Excel", "R", "Desmos"],
        "Excel PERCENTILE.INC / QUARTILE.INC; R quantile() default (type 7); "
        "NumPy 'linear'."))

    v6 = _hf_quantile(data, frac, 6)
    methods.append(MethodResult(
        "Exclusive / H&F-6 (n+1 weighting)", v6,
        ["Excel", "Minitab", "SPSS", "JMP"],
        "Excel PERCENTILE.EXC / QUARTILE.EXC; Minitab default; SPSS HAVERAGE; "
        "JMP (rank = (n+1)p/100, per JMP Statistical Details for Quantiles). "
        "The Function Finder deliberately gives Excel users =QUARTILE.EXC."))

    if int(round(p)) in (25, 75):
        which = 1 if int(round(p)) == 25 else 3
        vt = _textbook_quartile(data, which)
        methods.append(MethodResult(
            "Textbook median-of-halves (Tukey)", vt,
            ["TI-84", "Hawkes"],
            "TI-84 1-Var Stats Q1/Q3; Hawkes textbook 'by hand' rule (median of "
            "the lower/upper half, excluding the overall median when n is odd)."))

    # Rguroo follows the linear (type 7) family; fold it into that method's tools.
    for m in methods:
        if m.method.startswith("Inclusive"):
            if "Rguroo" not in m.tools:
                m.tools.append("Rguroo")
    return _dedup(ComputeResult("percentile", {"p": p, "n": len(data)}, methods))


# --------------------------------------------------------------------------- #
# descriptive: mean / sd (sample vs population)                               #
# --------------------------------------------------------------------------- #
def op_stdev(data: Sequence[float]) -> ComputeResult:
    x = np.asarray(data, float)
    s = float(np.std(x, ddof=1))
    sigma = float(np.std(x, ddof=0))
    methods = [
        MethodResult("Sample SD (n-1)", s, list(TOOLS),
                     "Default across tools: Excel STDEV.S, R sd(), Desmos stdev(L), "
                     "TI Sx, Minitab/JMP/SPSS/Rguroo/Hawkes sample SD."),
        MethodResult("Population SD (n)", sigma, ["Excel", "Desmos", "TI-84"],
                     "Excel STDEV.P, Desmos stdevp(L), TI sigma-x. A live trap: pick "
                     "the same form on every tool or answers diverge by sqrt(n/(n-1))."),
    ]
    return _dedup(ComputeResult("stdev", {"n": len(data)}, methods))


# --------------------------------------------------------------------------- #
# two-sample independent t: degrees of freedom (the 11.2 dual-CA case)        #
# --------------------------------------------------------------------------- #
def op_two_sample_t_df(n1: int, s1: float, n2: int, s2: float) -> ComputeResult:
    a = s1 * s1 / n1
    b = s2 * s2 / n2
    welch = (a + b) ** 2 / (a * a / (n1 - 1) + b * b / (n2 - 1))
    pooled = n1 + n2 - 2
    conservative = min(n1 - 1, n2 - 1)
    methods = [
        MethodResult("Welch-Satterthwaite df", welch,
                     ["R", "Minitab", "JMP", "SPSS", "Rguroo", "Excel", "Hawkes"],
                     "Technology default (unequal variances). "
                     "df=(s1^2/n1+s2^2/n2)^2 / [ (s1^2/n1)^2/(n1-1) + (s2^2/n2)^2/(n2-1) ]. "
                     "Usually a non-integer; tools keep it full-precision."),
        MethodResult("Conservative df = min(n1-1, n2-1)", float(conservative),
                     ["TI-84", "Hawkes"],
                     "TI-84 / textbook 'by hand' rule. Integer, smaller => larger "
                     "critical t => wider CI / smaller test statistic region."),
        MethodResult("Pooled df = n1+n2-2", float(pooled),
                     ["Excel", "Minitab"],
                     "Only when equal variances are ASSUMED (pooled t). Different "
                     "procedure -- keep separate from the Welch answer."),
    ]
    return ComputeResult("two-sample-t-df", {"n1": n1, "s1": s1, "n2": n2, "s2": s2},
                         methods)


# --------------------------------------------------------------------------- #
# distribution lookups -- all tools agree to full precision; the only spread  #
# is table-rounded vs technology.                                             #
# --------------------------------------------------------------------------- #
_AS26217 = (0.319381530, -0.356563782, 1.781477937, -1.821255978, 1.330274429)


def ti84_phi(z: float) -> float:
    """The TI-84's normal left area: Abramowitz & Stegun 26.2.17 (not the exact area). Reproduces
    every digit of 34 TI-SmartView CE normalcdf screens (BEG4 7.2/7.3 tool check, 2026-11-18)."""
    if z == np.inf:
        return 1.0
    if z == -np.inf:
        return 0.0
    if z < 0:
        return 1.0 - ti84_phi(-z)
    t = 1.0 / (1.0 + 0.2316419 * z)
    poly = sum(b * t ** (i + 1) for i, b in enumerate(_AS26217))
    return 1.0 - math.exp(-z * z / 2.0) / math.sqrt(2.0 * math.pi) * poly


def ti84_normalcdf(lo: Optional[float], hi: Optional[float], mean: float = 0.0, sd: float = 1.0) -> float:
    """normalcdf(lo, hi, mean, sd) as the TI-84 computes it (None or |x| >= 1E99 = no bound)."""
    a = 0.0 if lo is None or lo <= -1e99 else ti84_phi((lo - mean) / sd)
    b = 1.0 if hi is None or hi >= 1e99 else ti84_phi((hi - mean) / sd)
    return b - a


def ti84_show(x: float) -> str:
    """A number written the way the TI-84 home screen (Normal Float) writes it: ten digits after
    the leading "0." for 0.001 <= |x| < 1 (0.4400510148, 0.0046612218), ten significant digits
    otherwise, trailing zeros dropped (0.105649839); below 0.001 it switches to E notation."""
    ax = abs(x)
    if ax == 0:
        return '0'
    if 0.001 <= ax < 1:
        s = ('%.10f' % x).rstrip('0').rstrip('.')
        return s
    if ax < 0.001:
        m, e = ('%.9e' % x).split('e')
        return m.rstrip('0').rstrip('.') + 'E' + str(int(e))
    return '%.10g' % x


def op_normal_cdf(mean: float, sd: float, lo: Optional[float], hi: Optional[float],
                  table_dp: int = 4) -> ComputeResult:
    """Area between lo and hi (use None for -inf / +inf)."""
    lo_z = -np.inf if lo is None else lo
    hi_z = np.inf if hi is None else hi
    full = float(stats.norm.cdf(hi_z, mean, sd) - stats.norm.cdf(lo_z, mean, sd))
    methods = [MethodResult(
        "Technology (full precision)", full, [t for t in TOOLS if t != "TI-84"],
        "Excel NORM.DIST; R pnorm; Desmos normaldist(mean,SD).cdf(lo,hi); "
        "Minitab/Rguroo/SPSS/JMP/Hawkes normal calculator."),
        MethodResult(
        "TI-84 normalcdf (its own approximation)", ti84_normalcdf(lo, hi, mean, sd), ["TI-84"],
        "A&S 26.2.17, as the TI-84 computes it; the TI card quotes ti84_show(this) (SKILL rule 7).")]
    # table-rounded: each z-area read from a 4-dp table, then subtracted.
    def area_left(z):
        if z == -np.inf:
            return 0.0
        if z == np.inf:
            return 1.0
        return round_half_up(float(stats.norm.cdf(z, mean, sd)), table_dp)
    tbl = area_left(hi_z) - area_left(lo_z)
    methods.append(MethodResult(
        "Standard-normal table (rounded read-off)", float(tbl),
        ["by hand"],
        f"Each tail area read to {table_dp} dp from the z-table, then combined. "
        "Can differ from technology by up to 0.0001."))
    return _dedup(ComputeResult(
        "normal-cdf", {"mean": mean, "sd": sd, "lo": lo, "hi": hi}, methods))


def op_inverse_normal(area: float, mean: float = 0.0, sd: float = 1.0) -> ComputeResult:
    v = float(stats.norm.ppf(area, mean, sd))
    methods = [MethodResult(
        "Technology (full precision)", v, list(TOOLS),
        "Excel NORM.INV; R qnorm; Desmos normaldist(mean,SD).inversecdf(area); "
        "TI invNorm.")]
    return ComputeResult("inverse-normal", {"area": area, "mean": mean, "sd": sd},
                         methods)


def _binom_variants(n: int, p: float, event: str, x: int,
                    table_dp: int = 4) -> ComputeResult:
    """event in {'equal','cdf','upper','atleast'}."""
    rv = stats.binom(n, p)
    if event == "equal":
        full = float(rv.pmf(x)); note = f"P(X={x})"
        tbl = round_half_up(full, table_dp)
    elif event == "cdf":
        full = float(rv.cdf(x)); note = f"P(X<={x})"
        tbl = round_half_up(full, table_dp)
    elif event == "upper":
        full = float(rv.sf(x)); note = f"P(X>{x}) = 1 - P(X<={x})"
        tbl = round_half_up(1 - round_half_up(float(rv.cdf(x)), table_dp), table_dp)
    elif event == "atleast":
        full = float(rv.sf(x - 1)); note = f"P(X>={x}) = 1 - P(X<={x-1})"
        tbl = round_half_up(1 - round_half_up(float(rv.cdf(x - 1)), table_dp), table_dp)
    else:
        raise ValueError(event)
    methods = [
        MethodResult("Technology (full precision)", full, list(TOOLS),
                     f"{note}. Excel BINOM.DIST; R pbinom/dbinom; "
                     "Desmos binomialdist(n,p).cdf/.pdf; TI binomcdf/binompdf."),
        MethodResult("Binomial table (rounded read-off)", float(tbl), ["by hand"],
                     "Cumulative value read from the rounded binomial table, then "
                     "combined. Table vs technology can differ by 0.0001."),
    ]
    return _dedup(ComputeResult(f"binomial-{event}",
                                {"n": n, "p": p, "x": x}, methods))


def op_t_critical(area: float, df: float, two_tail: bool = True) -> ComputeResult:
    if two_tail:
        v = float(stats.t.ppf(1 - area / 2, df)); note = "two-tailed critical t"
    else:
        v = float(stats.t.ppf(1 - area, df)); note = "one-tailed critical t"
    return ComputeResult("inverse-t", {"area": area, "df": df},
                         [MethodResult("Technology (full precision)", v, list(TOOLS),
                                       f"{note}; Excel T.INV.2T; R qt; Desmos "
                                       "tdist(df).inversecdf; TI invT.")])


def op_chisq_critical(area: float, df: float, tail: str = "right") -> ComputeResult:
    v = float(stats.chi2.ppf(1 - area, df)) if tail == "right" \
        else float(stats.chi2.ppf(area, df))
    return ComputeResult("chi-square-critical", {"area": area, "df": df, "tail": tail},
                         [MethodResult("Technology (full precision)", v, list(TOOLS),
                                       "Excel CHISQ.INV.RT; R qchisq; "
                                       "chisqdist(df).inversecdf.")])


# --------------------------------------------------------------------------- #
# helpers                                                                      #
# --------------------------------------------------------------------------- #
def _dedup(res: ComputeResult) -> ComputeResult:
    """Merge methods whose full-precision value is identical (share tools)."""
    merged: List[MethodResult] = []
    for m in res.methods:
        for e in merged:
            if abs(e.value - m.value) < 1e-12 and not (
                    "by hand" in m.tools or "by hand" in e.tools):
                for t in m.tools:
                    if t not in e.tools:
                        e.tools.append(t)
                e.method = e.method + " / " + m.method
                break
        else:
            merged.append(m)
    res.methods = merged
    return res


def _cluster(methods: List[MethodResult], gap: float) -> List[List[MethodResult]]:
    """Group methods whose values sit within `gap` of each other."""
    ordered = sorted(methods, key=lambda m: m.value)
    clusters: List[List[MethodResult]] = []
    for m in ordered:
        if clusters and abs(m.value - clusters[-1][-1].value) <= gap:
            clusters[-1].append(m)
        else:
            clusters.append([m])
    return clusters


def precision_for_step(statement: str, data=None, inherited=None, expressions=None,
                      values: Optional[Sequence[float]] = None, raw_data: bool = False):
    """THE precision for a calculation step. Ask this FIRST, before computing.

    Order: the stem's own rounding instruction, then the quantity's row in
    references/QUANTITY_DEFAULTS.md, then -- only for a quantity the house has
    not ruled on -- the magnitude fallback below, which is FLAGGED for an author.

    Returns (dp, quantity, source). source is 'stem', 'table' or 'fallback'.
    A 'fallback' result is not a default to ship: the quantity was not
    recognised, and an author has to name it.

    Why not magnitude first: a question's answers change magnitude across its
    own iterations, so the magnitude rule gives different precisions for one
    setting. Measured on the live bank, 130 of 316 steps would want more than
    one precision that way. The quantity does not change; the magnitude does.
    """
    try:
        from quantity_defaults import precision_for
    except ImportError:
        from .quantity_defaults import precision_for  # type: ignore
    dp, quantity, source = precision_for(statement, data=data,
                                         inherited=inherited, expressions=expressions,
                                         raw_data=raw_data)
    if source == "fallback" and values:
        return recommend_dp(values), None, "fallback"
    return dp, quantity, source


def recommend_dp(values: Sequence[float], lo: int = 2, hi: int = 4) -> int:
    """FALLBACK ONLY -- use precision_for_step() above.

    Picks 2-4 decimals from the magnitude of the computed values. Kept for a
    quantity QUANTITY_DEFAULTS.md does not name; unstable across iterations, so
    anything it returns should be raised with an author, not shipped quietly."""
    vals = [v for v in values if v is not None and not math.isnan(v)]
    if not vals:
        return hi
    mag = max(abs(v) for v in vals)
    # Areas / probabilities: 4 dp is the house default.
    if mag <= 1.5:
        base = 4
    elif mag < 100:
        base = 3
    else:
        base = 2
    return max(lo, min(hi, base))


# --------------------------------------------------------------------------- #
# the planner -- ties it together for the author                              #
# --------------------------------------------------------------------------- #
def plan_answer(values: Sequence[float],
                distractors: Sequence[float] = (),
                dp: Optional[int] = None,
                primary: Optional[float] = None,
                merge_ulps: float = 1.5) -> Dict:
    """Given EVERY legitimately-reachable value for the correct answer -- every
    technology's result AND the by-hand / table value -- plus the distractors,
    return the DecimalAccuracy, Tolerance, whether a second 100%-credit answer
    (dual-CA) is needed, and a collision verdict. This is exactly what the author
    encodes into the FR step's metadata.

    Decision rule (the heart of the skill):
      * Round every value to `dp`. Group the DISPLAYED values by adjacency.
      * Values within `merge_ulps` of each other = the SAME answer, covered by a
        single widened tolerance (the table-vs-technology 0.0001 case, and the
        exact-agreement 0.00005 case). One correct answer.
      * Values farther apart = genuinely different methods (Welch df vs the by-hand
        rule, Q1 median-of-halves vs linear). ONE 100% answer PER cluster -> dual
        (or triple) CA.

    `primary` is the value to STORE as the displayed answer (house rule: the
    technology full-precision value). Defaults to the first value.
    """
    vals = [float(v) for v in values]
    if not vals:
        raise ValueError("no values supplied")
    if dp is None:
        dp = recommend_dp(vals)
    if primary is None:
        primary = vals[0]

    place = 10 ** (-dp)
    ulp = half_ulp(dp)                       # 0.5 * place
    disp = sorted({round_half_up(v, dp) for v in vals})
    spread = max(vals) - min(vals)

    # Cluster displayed values: a gap > merge_ulps*place starts a new cluster.
    clusters: List[List[float]] = []
    for d in disp:
        if clusters and (d - clusters[-1][-1]) <= merge_ulps * place + 1e-12:
            clusters[-1].append(d)
        else:
            clusters.append([d])

    dual = len(clusters) > 1
    prim_disp = round_half_up(primary, dp)

    answers: List[Dict] = []
    for c in clusters:
        # Store the technology (primary) value if it belongs to this cluster,
        # else the cluster's own representative (its mid displayed value).
        stored = prim_disp if prim_disp in c else c[len(c) // 2]
        # Tolerance must reach every displayed value in the cluster from `stored`.
        # No half-ULP floor (retired 2026-09-25): QB reads the entry at
        # DecimalAccuracy places, so boundary rounding is already accepted and a
        # cluster that is one displayed value needs Tolerance 0.
        need = max(abs(x - stored) for x in c)
        answers.append({"value": stored, "credit": 100,
                        "covers": c, "_need": need})

    # Per-answer safe tolerance (shrink toward distractors only if it stays >= need).
    collisions: List[Dict] = []
    for a in answers:
        need = a.pop("_need")
        nearest = min((abs(float(x) - a["value"]) for x in distractors),
                      default=float("inf"))
        tol = need
        if nearest <= need + 1e-15:
            collisions.append({"answer": a["value"],
                               "distractor": _nearest_distractor(a["value"], distractors),
                               "gap": nearest})
        else:
            # keep a margin: never let the band reach halfway to a distractor.
            tol = min(max(need, need), nearest * 0.5)
            tol = max(tol, need)
        a["tolerance"] = _fmt(tol)

    step_tol = max((float(a["tolerance"]) for a in answers), default=0.0)
    # Re-verify collisions against the single step-level tolerance Hawkes applies.
    collisions = []
    for a in answers:
        for d in distractors:
            if abs(float(d) - a["value"]) <= step_tol + 1e-15:
                collisions.append({"answer": a["value"], "distractor": float(d),
                                   "gap": abs(float(d) - a["value"])})

    return {
        "decimal_accuracy": dp,
        "tolerance": _fmt(step_tol),
        "half_ulp": _fmt(ulp),
        "value_spread": spread,
        "dual_correct_answer": dual,
        "answers": answers,
        "step_metadata": {"DecimalAccuracy": str(dp), "Tolerance": _fmt(step_tol)},
        "frPattern": "multipleAnswers",
        "collision_free": len(collisions) == 0,
        "collisions": collisions,
        "note": _plan_note(dual, collisions, dp),
    }


def _nearest_distractor(answer: float, distractors: Sequence[float]):
    ds = list(distractors)
    if not ds:
        return None
    return min(ds, key=lambda d: abs(float(d) - answer))


def _fmt(x: float) -> str:
    s = ("%.10f" % x).rstrip("0").rstrip(".")
    return s if s else "0"


def _plan_note(dual: bool, collisions: List, dp: int) -> str:
    if collisions:
        return ("COLLISION: a distractor lands inside the tolerance band. Increase "
                "the decimal accuracy, choose distractors farther from the CA, or "
                "reject this iteration.")
    if dual:
        return ("Hand/table and technology land on different displayed values. Emit "
                "TWO free-response answers, BOTH credit 100 (frPattern "
                "'multipleAnswers'), so either route is accepted.")
    return ("Single correct answer covers every technology/hand variant within "
            f"tolerance at {dp} decimals; no distractor collision.")


# --------------------------------------------------------------------------- #
# op registry + summarize                                                     #
# --------------------------------------------------------------------------- #
def summarize(res: ComputeResult, dp: Optional[int] = None,
              distractors: Sequence[float] = ()) -> Dict:
    if dp is None:
        dp = recommend_dp(res.values())
    # Feed EVERY reachable value (technology AND table/by-hand) into the planner so
    # the tolerance covers the table read-off too. The stored (primary) answer is
    # the technology full-precision value: the first real-tool method, i.e. the
    # method with the most of the 9 tools attached.
    real = [m for m in res.methods if "by hand" not in m.tools]
    primary_method = max(real, key=lambda m: len(m.tools)) if real else res.methods[0]
    plan = plan_answer(res.values(), distractors=distractors, dp=dp,
                       primary=primary_method.value)
    return {
        "op": res.op,
        "inputs": res.inputs,
        "methods": [{"method": m.method, "value": m.value,
                     "rounded": m.rounded(dp), "tools": m.tools, "note": m.note}
                    for m in res.methods],
        "plan": plan,
    }


def compute(op: str, **kw) -> ComputeResult:
    if op == "percentile":
        return op_percentile(kw["data"], kw["p"])
    if op == "stdev":
        return op_stdev(kw["data"])
    if op == "two-sample-t-df":
        return op_two_sample_t_df(kw["n1"], kw["s1"], kw["n2"], kw["s2"])
    if op == "normal-cdf":
        return op_normal_cdf(kw.get("mean", 0.0), kw.get("sd", 1.0),
                             kw.get("lo"), kw.get("hi"), kw.get("table_dp", 4))
    if op == "inverse-normal":
        return op_inverse_normal(kw["area"], kw.get("mean", 0.0), kw.get("sd", 1.0))
    if op in ("binomial-equal", "binomial-cdf", "binomial-upper", "binomial-atleast"):
        return _binom_variants(kw["n"], kw["p"], op.split("-", 1)[1], kw["x"],
                               kw.get("table_dp", 4))
    if op == "inverse-t":
        return op_t_critical(kw["area"], kw["df"], kw.get("two_tail", True))
    if op == "chi-square-critical":
        return op_chisq_critical(kw["area"], kw["df"], kw.get("tail", "right"))
    raise ValueError(f"unknown op: {op}")


# --------------------------------------------------------------------------- #
# CLI                                                                         #
# --------------------------------------------------------------------------- #
def _floats(s: str) -> List[float]:
    return [float(x) for x in s.replace(" ", "").split(",") if x != ""]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="op", required=True)

    p = sub.add_parser("percentile"); p.add_argument("--data", required=True)
    p.add_argument("--p", type=float, required=True); p.add_argument("--dp", type=int)
    p.add_argument("--distractors", default="")

    p = sub.add_parser("stdev"); p.add_argument("--data", required=True)
    p.add_argument("--dp", type=int); p.add_argument("--distractors", default="")

    p = sub.add_parser("two-sample-t-df")
    for a in ("n1", "n2"):
        p.add_argument("--" + a, type=int, required=True)
    for a in ("s1", "s2"):
        p.add_argument("--" + a, type=float, required=True)
    p.add_argument("--dp", type=int); p.add_argument("--distractors", default="")

    p = sub.add_parser("normal-cdf")
    p.add_argument("--mean", type=float, default=0.0)
    p.add_argument("--sd", type=float, default=1.0)
    p.add_argument("--lo", type=float); p.add_argument("--hi", type=float)
    p.add_argument("--dp", type=int); p.add_argument("--distractors", default="")

    p = sub.add_parser("inverse-normal")
    p.add_argument("--area", type=float, required=True)
    p.add_argument("--mean", type=float, default=0.0)
    p.add_argument("--sd", type=float, default=1.0)
    p.add_argument("--dp", type=int); p.add_argument("--distractors", default="")

    for ev in ("equal", "cdf", "upper", "atleast"):
        p = sub.add_parser("binomial-" + ev)
        p.add_argument("--n", type=int, required=True)
        p.add_argument("--p", type=float, required=True)
        p.add_argument("--x", type=int, required=True)
        p.add_argument("--dp", type=int); p.add_argument("--distractors", default="")

    p = sub.add_parser("inverse-t")
    p.add_argument("--area", type=float, required=True)
    p.add_argument("--df", type=float, required=True)
    p.add_argument("--one-tail", action="store_true")
    p.add_argument("--dp", type=int); p.add_argument("--distractors", default="")

    p = sub.add_parser("chi-square-critical")
    p.add_argument("--area", type=float, required=True)
    p.add_argument("--df", type=float, required=True)
    p.add_argument("--tail", choices=["right", "left"], default="right")
    p.add_argument("--dp", type=int); p.add_argument("--distractors", default="")

    p = sub.add_parser("plan")
    p.add_argument("--values", required=True)
    p.add_argument("--distractors", default="")
    p.add_argument("--dp", type=int)

    args = ap.parse_args(argv)
    distr = _floats(getattr(args, "distractors", "") or "")

    if args.op == "plan":
        out = plan_answer(_floats(args.values), distractors=distr, dp=args.dp)
        print(json.dumps(out, indent=2)); return

    kw = {}
    if args.op in ("percentile", "stdev"):
        kw["data"] = _floats(args.data)
    if args.op == "percentile":
        kw["p"] = args.p
    if args.op == "two-sample-t-df":
        kw.update(n1=args.n1, s1=args.s1, n2=args.n2, s2=args.s2)
    if args.op == "normal-cdf":
        kw.update(mean=args.mean, sd=args.sd, lo=args.lo, hi=args.hi)
    if args.op == "inverse-normal":
        kw.update(area=args.area, mean=args.mean, sd=args.sd)
    if args.op.startswith("binomial-"):
        kw.update(n=args.n, p=args.p, x=args.x)
    if args.op == "inverse-t":
        kw.update(area=args.area, df=args.df, two_tail=not args.one_tail)
    if args.op == "chi-square-critical":
        kw.update(area=args.area, df=args.df, tail=args.tail)

    res = compute(args.op, **kw)
    print(json.dumps(summarize(res, dp=args.dp, distractors=distr), indent=2))


if __name__ == "__main__":
    main()
