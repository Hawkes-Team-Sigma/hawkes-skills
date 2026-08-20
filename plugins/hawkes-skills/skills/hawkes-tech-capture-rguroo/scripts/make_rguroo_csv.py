#!/usr/bin/env python3
r"""
make_rguroo_csv.py -- turn a chapter's QUESTION SPEC into the Rguroo capture CSV.

    python make_rguroo_csv.py spec_ch06.csv           -> rguroo_capture_ch06.csv
    python make_rguroo_csv.py spec_ch05.csv           -> rguroo_capture_ch05.csv (discrete shape)
    python make_rguroo_csv.py --functions

Reads the SAME spec file as make_excel_csv.py, make_r_csv.py and make_minitab_csv.py.

TWO SHAPES, PICKED FOR YOU
--------------------------
Rguroo has two Probability Calculators and the driver reads a different CSV for each.
This script looks at the functions in your spec and writes the right one:

  CONTINUOUS (normal, norminv) -> the Continuous calculator
      slug, mode, region, mean, sd, value, value2
      mode    vp = values to probability     pv = probability to values (inverse)
      region  Below | Above | Between | Outside   (vp)      LowerTail (pv)

  DISCRETE (binomial, poisson, hypergeometric) -> the Discrete calculator
      slug, dist, param1, param2, param3, region, value, include1
      dist    binom (n, p)  |  pois (mean)  |  hyper (successes, failures, draws)
      region  Equal | Below | Above
      include1  whether the boundary itself counts

A spec holding both kinds writes both files.

WHAT IT GETS RIGHT SO YOU DO NOT HAVE TO
----------------------------------------
1. Rguroo's discrete boundary is expressed by region + include1 together:
   `Below` + include = P(X <= v);  `Above` without include = P(X > v).
   So the lesson's `P(X >= 4)` becomes Above / 3 / include1=false, and `P(X < 10)`
   becomes Below / 9 / include1=true. The value drops by one; the meaning does not.
   Continuous bounds are never shifted.

2. HYPERGEOMETRIC ARGUMENTS. Rguroo wants successes, FAILURES, draws - so the
   failures field is N - k, not N.

Every row is verified before the file is written: the probability implied by the
generated row must equal the probability the lesson's region asks for.

PARTIAL COVERAGE IS A REAL ANSWER
---------------------------------
A chapter is not required to come out whole. Chapter 8 sends five examples to
build_ch08_otech.py's NOT_IN_RGUROO. Chapter 9 (two-sample intervals) reaches 10 of its
22 rows: 2 through the Continuous calculator (the critical F values of 9.5.1), 2 through
the one-population Proportion Inference dialog (the p-hats of 9.4.1), 4 through the TWO
population Mean Inference dialog and 2 through the TWO population Proportion Inference
dialog. The remaining 12 are listed with a reason each - 8 in NOT_IN_CALCULATOR below,
4 skipped for want of a sample mean. A short honest kit beats a long invented one, but
"we have not built it yet" is not a limitation of somebody else's product - see the
correction note on NOT_IN_CALCULATOR.
"""

import argparse
import csv
import math
import os
import re
import sys
from decimal import Decimal, InvalidOperation

# Student's t and the normal quantile come from the one module every
# adapter verifies against, so an Rguroo interval cannot disagree with
# the Excel or R one by using different maths.
from statfns import (_phi_inv, _t_inv, _t_cdf, _chisq_inv_rt,   # noqa: E402
                     _f_cdf, _f_inv_rt)

CONT_HEADER = ["slug", "mode", "region", "mean", "sd", "value", "value2"]
# Chapter 8 needs Student's t from the SAME Continuous calculator, and selecting a
# distribution RE-LABELS the parameter fields (t: DF, NCP, Center - read off the live
# picker with `rguroo_capture.py --probe-dists`). Rather than widen every chapter's file,
# this shape is used ONLY when a chapter actually holds a non-normal distribution; the
# driver falls back to mean/sd when param1/param2 are absent, so ch5/6/7 stay untouched.
CONT_HEADER_DIST = ["slug", "mode", "region", "dist",
                    "param1", "param2", "param3", "value", "value2"]

# Rguroo's INFERENCE procedures, which are a different dialog from the Probability
# Calculator and so a different file and a different run. Field names read off the live
# dialogs on 2026-07-26 with `rguroo_capture.py --probe-dialog`:
#   One Population Mean Inference   R83 Sample Mean   R84 Sample S.d.   R85 Pop. S.d.
#                                   R86 Sample Size   R510 Confidence Level
#                                   BA4 t-statistic   BA5 z-statistic
#   One Population Prop. Inference  R88 Sample Size   R89 # of Success
#                                   R77 Confidence Level   B11 Large Sample z
#
# These report the WHOLE INTERVAL, not the margin of error. That is a real difference
# from the Excel and R panels, which show E, and the widget needs to say so. It is also
# how the book's own TI-83/84 examples work (8.1.6 uses ZInterval directly).
# `label` is NOT decoration. Rguroo refuses to run an inference procedure without one:
# "Either select a dataset with a variable, or make sure that a LABEL, the sample mean,
# the sample size and at least one of population or sample standard deviation is
# specified." It also makes a far better screenshot than an empty box, so the spec names
# the quantity the lesson is estimating (unit=calls per month) rather than a placeholder.
CI_MEAN_HEADER = ["slug", "label", "xbar", "s", "sigma", "n", "level", "method",
                  "expect_lo", "expect_hi"]
# The proportion dialog wants BOTH the count and the proportion: setting only
# "# of Success" leaves "Prop. of Success" empty and Rguroo refuses to run.
# ...and it wants a Factor label and both category labels too, each refused one at a
# time ("Factor label is missing."). Naming the lesson's real categories rather than
# Yes/No also makes the finished panel readable.
CI_PROP_HEADER = ["slug", "label", "factor", "success", "failure",
                  "x", "n", "phat", "level", "method", "expect_lo", "expect_hi"]
# Variance Inference: Analytics > Analysis > Variance Inference > One Population.
# It is missing from the Rguroo User's Guide contents, which is why this was written off
# as impossible at first; Hawkes documents it, and the live dialog confirms:
#   RM1 Sample S.d.  RM2 Sample Size  RM3 Population Parameter {sigma, sigma2}
#   RM4 label        RM5 Confidence Level  BM8 Chi-Square
#
# RM3 maps straight onto the spec's sd=yes. NOTE that Rguroo takes the standard
# DEVIATION even when the lesson states a variance, so 8.5.2 enters sqrt(3.4) - a number
# that appears nowhere in the book. Worth a line in the widget text.
# `aliases` exists because a confidence interval reports BOTH endpoints, so the a/b
# pair of spec rows is ONE Rguroo run. Sending identical inputs twice makes Rguroo
# say "nothing changed" and re-capture the previous report, so the second slug ends
# up holding the wrong example's picture.
CI_VAR_HEADER = ["slug", "label", "sd", "n", "param", "level",
                 "expect_lo", "expect_hi", "aliases"]

# TWO-POPULATION inference. A separate dialog again, so a separate file and a separate
# run - the same rule that already splits Continuous from Discrete and mean from
# proportion.
#
# THESE TWO SHAPES WERE WRITTEN FROM THE VENDOR'S DOCUMENTATION, NOT FROM A PROBE.
# Every other shape above lists the app's internal field names (R83, RM1, ...) because
# somebody ran `rguroo_capture.py --probe-dialog` against the live dialog. Nobody has
# probed the two-population dialogs, so no field names appear here and none are guessed.
# What IS known is what the dialogs ask for, because Rguroo's User's Guide says so:
#
#   SS12.2.1, Confidence Interval for Difference of Two Population Means (Independent
#   Samples), Using summary statistics - "Use the `Analysis` dropdown menu and choose
#   Mean Inference -> One & Two Population. The Two Population Mean Inference dialog
#   will open ... Under the `Summary` tab enter the following information for
#   Populations 1 and 2: Label, Sample Mean, Sample Size, and one or both of Sample
#   S.d. and Pop S.d.. Click the `Population 1-2` tab, and in the `Confidence Interval`
#   tab enter the Confidence level, and select one or both of the methods t-statistic or
#   z-statistic, as appropriate."
#
#   The Assumptions section - Equal Variances / Unequal Variances, which is pooled vs
#   unpooled - is on the same dialog; SS12.2.2 step 7 and SS12.5.1 step 5 name it
#   explicitly. `assume` carries it.
#
#   SS11.2.1, Confidence Interval for Difference of Two Population Proportions, With
#   summary statistics - "In the **Population 1** section in the `Summary` tab, type in
#   a Label, Sample Size, and # of Successes for population 1 ... Click on the
#   `Confidence Interval` tab, type in a value for the Confidence Level, and select one
#   or more of the methods Large Sample z, Bootstrap (Percentile) or Wilson Score."
#
# So the columns below are the guide's own input list, one column per documented field.
# The driver cannot run them until someone probes the field names - see
# `Probe Rguroo Two-Population Dialogs (double-click me).bat`, which now names the real
# menu path from the guide - and rguroo_capture.py refuses these files loudly rather
# than falling through to the Probability Calculator with the wrong columns.
#
# These report the WHOLE INTERVAL, not the margin of error, exactly as the
# one-population procedures do. So expect_lo/expect_hi carry BOTH endpoints.
#
# `alt_lo`/`alt_hi`/`alt_why` exist for one real disagreement. When the variances are
# unequal the BOOK uses the conservative df = min(n1-1, n2-1); Rguroo, like most
# software, will use Welch's. The book's interval is the one every other adapter in
# this pipeline produces, so it stays in expect_lo/expect_hi; Welch's goes in alt_*, so
# whoever runs the capture knows what they are looking at instead of filing a bug.
CI_MEAN2_HEADER = ["slug", "unit",
                   "label1", "xbar1", "s1", "sigma1", "n1",
                   "label2", "xbar2", "s2", "sigma2", "n2",
                   "level", "method", "assume",
                   "expect_lo", "expect_hi", "alt_lo", "alt_hi", "alt_why"]
# `phat1`/`phat2` are carried even though SS11.2.1 does not list them: the ONE-population
# proportion dialog turned out to want both the count and the proportion (see
# CI_PROP_HEADER above), and a value the driver may not need costs nothing next to a run
# that dies halfway through on a missing field.
CI_PROP2_HEADER = ["slug", "response", "success", "failure", "poplabel",
                   "label1", "x1", "n1", "phat1",
                   "label2", "x2", "n2", "phat2",
                   "level", "method", "expect_lo", "expect_hi"]
# TWO-POPULATION VARIANCE. Unlike the two shapes above, this one IS probed: the field
# names below were read off the live dialog and are what rguroo_capture.py's setVarCI2
# types into.
#   R82  Pop 1 label   RM1  Pop 1 sample s.d.   RM2  Pop 1 sample size
#   R46  Pop 2 label   RM3  Pop 2 sample s.d.   RM4  Pop 2 sample size
#   R510 Confidence level        BA7  F Distribution (the textbook method)
#   RL10 ratio type - TRUE = sigma1^2/sigma2^2, FALSE = sigma1/sigma2
#
# `ratiotype` carries RL10, and it is also what kind_of() keys on to recognise the file.
# Like the one-population variance dialog, Rguroo takes standard DEVIATIONS even when
# the lesson states variances, so 9.5.2 enters sqrt(0.93) and sqrt(0.36) - numbers that
# appear nowhere in the book. The widget text says so.
#
# `side` is deliberately NOT a column. The report prints both Lower CL and Upper CL, so
# the a/b spec pair is one Rguroo run and _fold collapses them; keeping `side` would put
# a difference in the fold key and capture the same report twice (see _fold).
CI_VAR2_HEADER = ["slug", "label1", "s1", "n1", "label2", "s2", "n2",
                  "level", "ratiotype", "expect_lo", "expect_hi", "aliases"]
DISC_HEADER = ["slug", "dist", "param1", "param2", "param3", "region", "value", "include1"]
SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?$")
REGIONS = ["lt", "le", "gt", "ge", "eq", "between", "outside",
           "left", "right", "two", "twotail", "conf"]
DISCRETE = {"binomial": "binom", "poisson": "pois", "hypergeometric": "hyper"}
CONTINUOUS = {"normal", "norminv"}


# Rguroo's Probability Calculator takes a distribution and returns a probability or a
# quantile. It has NO expression field, so an example that is arithmetic on top of a
# critical value - a margin of error, an interval endpoint, a point estimate - cannot be
# done in it at all. Those are skipped with a note rather than failing the chapter; the
# widget leaves the Rguroo panel instructions-only. (Rguroo's separate Scientific
# Calculator applet could do them, but nothing drives it yet.)
#
# CHAPTER 9 (two-sample intervals) is mostly in this position, and for TWO separate
# reasons that are worth keeping apart:
#
#   (a) NO EXPRESSION FIELD. A difference, a ratio, a margin of error and an interval
#       endpoint are all arithmetic laid on top of a critical value. The Probability
#       Calculator returns the critical value and nothing else, so it cannot show the
#       number the lesson asks for. Same reason chapter 8's margins of error are not
#       in it either. Rguroo's own User's Guide SS25 lists what the calculator takes -
#       thirteen named distributions - and there is no expression box on the dialog.
#
#   (b) A CORRECTION, 2026-07-27. This list used to send every two-sample family here
#       as well, on the grounds that Rguroo's two-population procedures were a dialog
#       nobody had probed. That reasoning conflated two different things and the
#       conclusion was wrong. Rguroo's User's Guide documents BOTH intervals from
#       SUMMARY STATISTICS - SS12.2.1 for two means, SS11.2.1 for two proportions -
#       which is exactly the form chapter 9 states its examples in. What is unprobed is
#       the FIELD NAMES the driver types into, which blocks the capture RUN; it does not
#       make the procedure absent. Publishing "Rguroo cannot do this" because our driver
#       cannot yet reach it is the same mistake chapter 4 nearly shipped over
#       permutations (see docs/TECH_CAPTURE_PLAYBOOK.md, "Citing a tool's limitations").
#       So moe2z, moe2t and moe2prop are now GENERATED, with their expected endpoints
#       and their verification, and only the probe is outstanding.
#
# What genuinely stays out, and why:
#
#   diff2 / ratio2  A point estimate is a subtraction or a division. There is no Rguroo
#                   procedure whose output is that number alone, and the Probability
#                   Calculator has no expression field. (The two-population dialogs DO
#                   print the difference, but as part of an interval the lesson has not
#                   asked for at that point - 9.1.1a and 9.4.2a come before the interval.)
#
#   (c) A SECOND CORRECTION. `varratio` used to be listed here too, on the same kind of
#       reasoning as (b): the User's Guide's contents give two-population sections to
#       proportions (11), means (12) and medians (13) and nothing to variances, and
#       RGUROO_HANDOFF.md SS3 read the live Function Finder the same way. Both were
#       describing the DOCUMENTATION, not the app. The dialog exists - Analytics >
#       Analysis > Variance Inference > Two Population opens "Two Population Variance /
#       Std. Dev. Inference", which reports Var(X1)/Var(X2) and sigma1/sigma2 from
#       summary statistics - and rguroo_capture.py has driven it since setVarCI2 (its
#       fields are R82/R46/RM1/RM2/RM3/RM4/R510/BA7, recorded from the live dialog, not
#       guessed). So varratio is GENERATED below, as `ci_var2`. The guide omitting a
#       dialog is not the same as the product lacking it - the exact mistake (b) records.
#
# The chapter-9 family that goes through the CALCULATOR rather than a dialog is `fcrit`:
# a critical F value is a plain quantile of a named distribution, and F is on the
# calculator's list. It uses the same Continuous calculator as chapter 8's critical t.
NOT_IN_CALCULATOR = {
    "minn":     "minimum sample size - ArtofStat applet, no driver yet",
    "minnmean": "minimum sample size - ArtofStat applet, no driver yet",
    # A two-sample point estimate is the DIFFERENCE of the two sample statistics. Rguroo's
    # two-population procedures report that difference only as the MIDPOINT of a confidence
    # interval (SS11.2 for proportions, SS12.2 for means) - there is no output of the point
    # estimate on its own, and this example comes before the interval the lesson builds.
    "diff2":    ("two-sample point estimate (a difference). Rguroo's two-population "
                 "procedures report this difference only as the MIDPOINT of a confidence "
                 "interval (SS11.2 for proportions, SS12.2 for means); there is no output "
                 "of the point estimate alone, and this example precedes the interval the "
                 "lesson builds"),
    # NOTE: varratio was WRONGLY listed here as "not an Rguroo procedure", concluded from
    # the User's Guide's contents. That was an error: the guide OMITS the dialog, but the
    # app HAS it -- Analytics > Analysis > Variance Inference > Two Population opens "Two
    # Population Variance / Std. Dev. Inference", which reports Var(X1)/Var(X2) (and
    # sigma1/sigma2) from summary statistics. varratio (9.5.2/9.5.3) is now captured via
    # setVarCI2. ratio2 (9.5.1a) uses the SAME dialog but is a POINT ESTIMATE that states
    # only the two variances with no sample sizes -- and that dialog's F-based interval
    # needs both sizes to run, so it cannot be driven without inventing them.
    "ratio2":   ("point estimate for a ratio of two variances. Rguroo's Two Population "
                 "Variance dialog reports this ratio (Var(X1)/Var(X2)), but its F-based "
                 "interval needs both sample SIZES to run and this example states only the "
                 "two sample variances -- no sizes -- so it cannot be driven without "
                 "inventing them"),
}


class SpecError(Exception):
    pass


def parse_params(raw, slug):
    out = {}
    for part in (raw or "").split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise SpecError(f"{slug}: params entry {part!r} is not key=value")
        k, v = part.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def need(params, keys, slug, what):
    missing = [k for k in keys if k not in params]
    if missing:
        raise SpecError(f"{slug}: {what} needs {', '.join(missing)}")
    return [params[k] for k in keys]


def shift_down(value, slug):
    try:
        d = Decimal(str(value))
    except InvalidOperation:
        raise SpecError(f"{slug}: {value!r} is not a number")
    if d != d.to_integral_value():
        raise SpecError(f"{slug}: discrete boundary {value!r} is not a whole number")
    return str(int(d) - 1)


def minus(a, b, slug):
    try:
        return str(int(Decimal(str(a)) - Decimal(str(b))))
    except InvalidOperation:
        raise SpecError(f"{slug}: cannot compute {a} - {b}")


class Skip(Exception):
    """Not a defect: this tool genuinely cannot do this example."""


def _label(params, slug):
    """The quantity being estimated. Required by Rguroo, so refuse rather than send a
    blank and have the run die on a warning dialog halfway through."""
    u = (params.get("unit") or "").strip()
    if not u:
        raise SpecError(f"{slug}: Rguroo's inference procedures will not run without a "
                        f"label - add unit=<what is being measured> to the spec")
    return u


def _var_interval(params):
    """Both endpoints of the variance (or standard-deviation) interval, from the lesson."""
    n, c = float(params["n"]), float(params["c"])
    s2 = float(params["s"]) ** 2 if "s" in params else float(params["s2"])
    df = n - 1
    lo = df * s2 / _chisq_inv_rt((1 - c) / 2, df)          # chi2 with alpha/2 on the RIGHT
    hi = df * s2 / _chisq_inv_rt(1 - (1 - c) / 2, df)
    if (params.get("sd") or "").lower() in ("yes", "true", "1"):
        lo, hi = math.sqrt(lo), math.sqrt(hi)
    return lo, hi


def _two_var_sds(params):
    """The two SAMPLE STANDARD DEVIATIONS the dialog wants, whichever form the lesson
    states. `var1=/var2=` (9.5.2) are variances and get square-rooted; `sd1=/sd2=`
    (9.5.3) are already standard deviations. Mirrors make_excel_csv/make_r_csv's
    var1-or-sd1 rule so no two adapters read the same spec row differently."""
    by_var = "var1" in params or "var2" in params
    if by_var and ("sd1" in params or "sd2" in params):
        raise SpecError("give either var1=/var2= or sd1=/sd2=, not both")
    if by_var:
        s1 = math.sqrt(float(params["var1"]))
        s2 = math.sqrt(float(params["var2"]))
    else:
        s1, s2 = float(params["sd1"]), float(params["sd2"])
    return s1, s2


def _two_var_interval(params):
    """Both endpoints of the F-based interval for the ratio of two population variances
    (or standard deviations, with sd=yes).

        s1^2/s2^2 / F_(alpha/2)      to      s1^2/s2^2 / F_(1-alpha/2)

    with df1 = n1-1, df2 = n2-1 and F stated with the area to its RIGHT, exactly as the
    lesson and every F table print it."""
    n1, n2, c = float(params["n1"]), float(params["n2"]), float(params["c"])
    s1, s2 = _two_var_sds(params)
    df1, df2 = n1 - 1, n2 - 1
    ratio = (s1 * s1) / (s2 * s2)
    a = (1 - c) / 2
    lo = ratio / _f_inv_rt(a, df1, df2)
    hi = ratio / _f_inv_rt(1 - a, df1, df2)
    if (params.get("sd") or "").lower() in ("yes", "true", "1"):
        lo, hi = math.sqrt(lo), math.sqrt(hi)
    return lo, hi


def _pooled(params):
    return (params.get("pooled") or "").lower() in ("yes", "true", "1")


def _two_mean_se_df(params):
    """Standard error and degrees of freedom for a two-sample mean interval.

    df is None when the sigmas are known and the interval is a z one. When they are not,
    this returns the df THE LESSON USES: n1+n2-2 pooled, and the conservative
    min(n1-1, n2-1) unpooled. That second one is the book's choice, not the software's -
    see _welch_df."""
    n1, n2 = float(params["n1"]), float(params["n2"])
    if "sigma1" in params:
        se = math.sqrt(float(params["sigma1"]) ** 2 / n1
                       + float(params["sigma2"]) ** 2 / n2)
        return se, None
    s1, s2 = float(params["s1"]), float(params["s2"])
    if _pooled(params):
        df = n1 + n2 - 2
        sp2 = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / df
        return math.sqrt(sp2 * (1 / n1 + 1 / n2)), df
    return math.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2), min(n1 - 1, n2 - 1)


def _welch_df(params):
    """Welch-Satterthwaite df - what the SOFTWARE will use for unequal variances.

    The book uses min(n1-1, n2-1) instead, which is deliberately conservative and gives a
    WIDER interval. Chapter 9 flags the gap itself, quoting a TI-84's (-12.1, -1.9)
    against its own (-12.5, -1.5). Computed here so the capture CSV can carry both and
    nobody files the difference as a bug."""
    n1, n2 = float(params["n1"]), float(params["n2"])
    v1, v2 = float(params["s1"]) ** 2 / n1, float(params["s2"]) ** 2 / n2
    return (v1 + v2) ** 2 / (v1 ** 2 / (n1 - 1) + v2 ** 2 / (n2 - 1))


def _crit(c, df):
    """The two-sided critical value: normal when df is None, Student's t otherwise."""
    return _phi_inv(1 - (1 - c) / 2) if df is None else _t_inv(1 - (1 - c) / 2, df)


def _two_mean_interval(params, df=None):
    """Both endpoints of the two-sample mean interval, from the lesson's own numbers.

    Pass df to force one (used for the Welch alternative); otherwise the lesson's."""
    se, own_df = _two_mean_se_df(params)
    use_df = own_df if df is None else df
    centre = float(params["xbar1"]) - float(params["xbar2"])
    e = _crit(float(params["c"]), use_df) * se
    return centre - e, centre + e


def _two_prop_interval(params):
    """Both endpoints of the two-sample proportion interval, from the lesson's numbers.

    p-hat comes from x/n rather than the spec's own `p`, so a mistyped p cannot make the
    interval agree with itself; `p` is cross-checked separately in verify()."""
    n1, n2 = float(params["n1"]), float(params["n2"])
    p1, p2 = float(params["x1"]) / n1, float(params["x2"]) / n2
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    e = _phi_inv(1 - (1 - float(params["c"])) / 2) * se
    return p1 - p2 - e, p1 - p2 + e


def _direct_moe(params):
    c, n = float(params["c"]), float(params["n"])
    if "sigma" in params:
        return _phi_inv(1 - (1 - c) / 2) * float(params["sigma"]) / math.sqrt(n)
    return _t_inv(1 - (1 - c) / 2, n - 1) * float(params["s"]) / math.sqrt(n)


def _num(v):
    """A converted area written the way a person would: 0.975, not 0.9750000000000001."""
    return ("%.10f" % v).rstrip("0").rstrip(".")


def build_row(spec):
    """Returns ('cont'|'disc', row)."""
    slug = (spec.get("slug") or "").strip()
    if not SLUG_RE.match(slug):
        raise SpecError(f"{slug or '(blank)'}: slug should look like ex_6_2_10a")
    fn = (spec.get("function") or "").strip().lower()
    region = (spec.get("region") or "").strip().lower()
    params = parse_params(spec.get("params"), slug)
    if region and region not in REGIONS + ["inv"]:
        raise SpecError(f"{slug}: unknown region {region!r}")

    if fn == "normal":
        std = "mean" not in params
        mean = "0" if std else params["mean"]
        sd = "1" if std else params["sd"]
        if region in ("between", "outside"):
            lo, hi = need(params, ["lo", "hi"], slug, f"region {region}")
            return "cont", [slug, "vp", region.capitalize(), mean, sd, lo, hi]
        if region == "eq":
            raise SpecError(f"{slug}: a continuous normal has no P(X = x)")
        (x,) = need(params, ["x"], slug, "a one-bound normal")
        return "cont", [slug, "vp", "Above" if region in ("gt", "ge") else "Below",
                        mean, sd, x, ""]

    if fn == "norminv":
        std = "mean" not in params
        mean = "0" if std else params["mean"]
        sd = "1" if std else params["sd"]
        (area,) = need(params, ["area"], slug, "an inverse normal")
        return "cont", [slug, "pv", "LowerTail", mean, sd, area, ""]

    if fn == "invt":
        # Rguroo's inversecdf takes the area to the LEFT, so the region is converted
        # here. IParam1 is DF; NCP and Center stay 0 for the central t the book uses.
        a, df = need(params, ["area", "df"], slug, "a critical t-value")
        af = float(a)
        if region in ("lt", "le", "left"):
            left = a
        elif region in ("gt", "ge", "right"):
            left = _num(1 - af)
        elif region in ("two", "twotail", "outside"):
            left = _num(1 - af / 2)
        elif region in ("between", "conf"):
            left = _num(1 - (1 - af) / 2)
        else:
            raise SpecError(f"{slug}: region {region!r} not valid for invt")
        return "cont", [slug, "pv", "LowerTail", "t", df, "0", "0", left, ""]

    if fn == "fcrit":
        # Chapter 9's critical F. Same Continuous calculator as the critical t, and the
        # same conversion: Rguroo's inversecdf takes the area to the LEFT, while the
        # lesson (and every printed F table) states the area to the RIGHT.
        #
        # Selecting a distribution RE-LABELS the three parameter fields. For F they are,
        # read off the live picker with `rguroo_capture.py --probe-dists` and recorded in
        # rguroo_distributions.json:  IParam1 Num. DF   IParam2 Denom. DF   IParam3 NCP.
        # NCP is written explicitly as 0 rather than left blank, for the same reason the
        # mean dialog blanks the standard deviation it is not using: a value left over
        # from the previous row would silently make it a NON-CENTRAL F.
        a, df1, df2 = need(params, ["area", "df1", "df2"], slug, "a critical F-value")
        af = float(a)
        if not 0.0 < af < 1.0:
            raise SpecError(f"{slug}: area={a} must be strictly between 0 and 1")
        return "cont", [slug, "pv", "LowerTail", "f", df1, df2, "0", _num(1 - af), ""]

    if fn in ("moe", "meanci"):
        # The dialog builds the interval, so it needs the sample mean. Two of chapter 8's
        # margin-of-error examples never state one - the lesson asks for E and stops -
        # and no amount of spec work invents it.
        if "xbar" not in params:
            raise Skip(f"{slug}: the lesson gives no sample mean, and Rguroo's interval "
                       f"procedure cannot run without one")
        known = "sigma" in params
        if known == ("s" in params):
            raise SpecError(f"{slug}: give exactly one of sigma= or s=")
        c, n = need(params, ["c", "n"], slug, "a confidence interval")
        xbar = params["xbar"]
        sd = params["sigma"] if known else params["s"]
        e = _direct_moe(params)
        lo, hi = float(xbar) - e, float(xbar) + e
        return "ci_mean", [slug, _label(params, slug), xbar,
                           "" if known else sd, sd if known else "",
                           n, c, "z" if known else "t", _num(lo), _num(hi)]

    if fn in ("moe2z", "moe2t", "mean2ci"):
        # SS12.2.1: Two Population Mean Inference, Summary tab -> Label, Sample Mean,
        # Sample Size, and one or both of Sample S.d. and Pop S.d.; then Population 1-2 >
        # Confidence Interval > Confidence level + t-statistic / z-statistic.
        #
        # Like the one-population dialog, this one BUILDS THE INTERVAL, so it needs both
        # sample means. Two chapter-9 lessons (9.1.1b, 9.2.1) state only the spread and
        # ask for E, exactly as chapter 8's 8.1.3 and 8.3.1 did. Same skip, same reason.
        if "xbar1" not in params or "xbar2" not in params:
            raise Skip(f"{slug}: the lesson gives no sample means, and Rguroo's "
                       f"two-population interval procedure cannot run without them")
        known = "sigma1" in params
        if known != ("sigma2" in params):
            raise SpecError(f"{slug}: give sigma1= and sigma2= together, or neither")
        if known == ("s1" in params):
            raise SpecError(f"{slug}: give exactly one of sigma1/sigma2 or s1/s2")
        need(params, ["c", "n1", "n2"], slug, "a two-sample mean interval")
        if not known:
            need(params, ["s1", "s2"], slug, "a two-sample t interval")
        lo, hi = _two_mean_interval(params)

        # The Assumptions section, SS12.2.2 step 7 / SS12.5.1 step 5. Blank for a z
        # interval: with both population sigmas known there is nothing to pool.
        assume = ("" if known else
                  "Equal Variances" if _pooled(params) else "Unequal Variances")

        # Where the book and the software will part company. Only the unpooled t case:
        # the book's conservative df = min(n1-1, n2-1), Rguroo's (like everyone's)
        # Welch. expect_* stays on the book's method, which is what every other adapter
        # in this pipeline produces; alt_* records what Rguroo will actually show.
        alt_lo = alt_hi = alt_why = ""
        if not known and not _pooled(params):
            wdf = _welch_df(params)
            a_lo, a_hi = _two_mean_interval(params, df=wdf)
            if abs(a_lo - lo) > 5e-7 or abs(a_hi - hi) > 5e-7:
                alt_lo, alt_hi = _num(a_lo), _num(a_hi)
                alt_why = ("METHOD DISAGREEMENT: expect_lo/expect_hi use the book's "
                           "conservative df = min(n1-1, n2-1) = %g. Rguroo's Unequal "
                           "Variances option will use Welch's df = %.6f and return the "
                           "NARROWER alt_lo/alt_hi. Both are correct for their method; "
                           "the lesson says so itself." % (min(float(params["n1"]),
                                                              float(params["n2"])) - 1,
                                                           wdf))
        return "ci_mean2", [
            slug, _label(params, slug),
            params.get("pop1") or "Population 1", params["xbar1"],
            "" if known else params["s1"], params["sigma1"] if known else "",
            params["n1"],
            params.get("pop2") or "Population 2", params["xbar2"],
            "" if known else params["s2"], params["sigma2"] if known else "",
            params["n2"],
            params["c"], "z" if known else "t", assume,
            _num(lo), _num(hi), alt_lo, alt_hi, alt_why]

    if fn in ("moe2prop", "prop2ci"):
        # SS11.2.1: Two Population Proportion Inference, Summary tab -> Label, Sample
        # Size and # of Successes per population; Confidence Interval tab -> Confidence
        # Level + Large Sample z (the textbook's method).
        #
        # The dialog counts successes, so the spec must state x1/x2. A spec giving only
        # p-hat is not enough: 0.592105 x 76 is 45.0000 by luck, not by construction, and
        # rounding a p-hat back into a count is how a 44 becomes a 45 silently.
        need(params, ["c", "x1", "n1", "x2", "n2"], slug, "a two-sample proportion "
                                                          "interval")
        lo, hi = _two_prop_interval(params)
        p1 = float(params["x1"]) / float(params["n1"])
        p2 = float(params["x2"]) / float(params["n2"])
        return "ci_prop2", [
            slug, _label(params, slug),
            params.get("success") or "Yes", params.get("failure") or "No",
            params.get("poplabel") or "Population",
            params.get("pop1") or "Population 1", params["x1"], params["n1"], _num(p1),
            params.get("pop2") or "Population 2", params["x2"], params["n2"], _num(p2),
            params["c"], "z", _num(lo), _num(hi)]

    if fn == "varci":
        n, c = need(params, ["n", "c"], slug, "a variance interval")
        as_sd = (params.get("sd") or "").lower() in ("yes", "true", "1")
        # Rguroo wants the standard deviation; the lesson often states the variance.
        s2 = float(params["s"]) ** 2 if "s" in params else float(params["s2"])
        sd_in = params["s"] if "s" in params else _num(math.sqrt(s2))
        lo, hi = _var_interval(params)
        return "ci_var", [slug, _label(params, slug), sd_in, n,
                          "sigma" if as_sd else "sigma2", c, _num(lo), _num(hi), ""]

    if fn == "varratio":
        n1, n2, c = need(params, ["n1", "n2", "c"], slug, "a variance-ratio interval")
        as_sd = (params.get("sd") or "").lower() in ("yes", "true", "1")
        try:
            s1, s2 = _two_var_sds(params)
        except SpecError as exc:
            raise SpecError(f"{slug}: {exc}")
        lo, hi = _two_var_interval(params)
        # RL10: sigma1/sigma2 when the lesson asks for the ratio of STANDARD DEVIATIONS
        # (9.5.3, sd=yes), sigma1^2/sigma2^2 otherwise (9.5.2).
        return "ci_var2", [
            slug,
            params.get("pop1") or "Population 1", _num(s1), n1,
            params.get("pop2") or "Population 2", _num(s2), n2,
            c, "stddev" if as_sd else "variance", _num(lo), _num(hi), ""]

    if fn in ("pointest", "propmoe"):
        x, n = need(params, ["x", "n"], slug, "a proportion")
        c = params.get("c", "0.95")
        ph = float(x) / float(n)
        if fn == "propmoe":
            e = _phi_inv(1 - (1 - float(c)) / 2) * math.sqrt(ph * (1 - ph) / float(n))
            lo, hi = ph - e, ph + e
        else:
            lo = hi = ph                     # a point estimate has no interval
        return "ci_prop", [slug, _label(params, slug),
                           params.get("factor") or _label(params, slug),
                           params.get("success") or "Yes",
                           params.get("failure") or "No",
                           x, n, _num(ph), c, "z", _num(lo), _num(hi)]

    if fn in DISCRETE:
        if region in ("between", "outside"):
            raise SpecError(f"{slug}: {fn} between/outside is not one dialog - split the row")
        if region not in ("eq", "lt", "le", "gt", "ge"):
            raise SpecError(f"{slug}: region {region!r} not valid for {fn}")
        if fn == "binomial":
            x, n, p = need(params, ["x", "n", "p"], slug, fn)
            p1, p2, p3 = n, p, ""
        elif fn == "poisson":
            x, mean = need(params, ["x", "mean"], slug, fn)
            p1, p2, p3 = mean, "", ""
        else:
            x, draws, k, N = need(params, ["x", "n", "k", "N"], slug, fn)
            p1, p2, p3 = k, minus(N, k, slug), draws

        # region + include1 together carry the boundary; lt/ge also drop the value by one
        if region == "eq":
            rg, val, inc = "Equal", x, "true"
        elif region == "le":
            rg, val, inc = "Below", x, "true"
        elif region == "lt":
            rg, val, inc = "Below", shift_down(x, slug), "true"
        elif region == "gt":
            rg, val, inc = "Above", x, "false"
        else:                                   # ge
            rg, val, inc = "Above", shift_down(x, slug), "false"
        return "disc", [slug, DISCRETE[fn], p1, p2, p3, rg, val, inc]

    raise SpecError(f"{slug}: unknown function {fn!r}")


# ------------------------------------------------------------- verification

def _phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def _pmf(family, k, args):
    if family == "binomial":
        n, p = args
        return math.comb(int(n), int(k)) * p ** k * (1 - p) ** (int(n) - int(k))
    if family == "poisson":
        (mu,) = args
        return math.exp(-mu) * mu ** k / math.factorial(int(k))
    draws, kk, N = (int(a) for a in args)
    if k > kk or (draws - k) > (N - kk):
        return 0.0
    return math.comb(kk, int(k)) * math.comb(N - kk, draws - int(k)) / math.comb(N, draws)


def verify(specs, built):
    problems = []
    by_slug = {r[0]: (kind, r) for kind, r in built}
    for s in specs:
        slug = (s.get("slug") or "").strip()
        if slug not in by_slug:
            continue
        kind, row = by_slug[slug]
        fn = (s.get("function") or "").strip().lower()
        region = (s.get("region") or "").strip().lower()
        params = parse_params(s.get("params"), slug)
        if kind == "ci_var":
            # the last column is `aliases`, so the endpoints are -3 and -2
            lo, hi = float(row[-3]), float(row[-2])
            want_lo, want_hi = _var_interval(params)
            for got, want, side in ((lo, want_lo, "lower"), (hi, want_hi, "upper")):
                if abs(got - want) > 5e-7:
                    problems.append("%s: %s endpoint is %.10g but the lesson gives %.10g"
                                    % (slug, side, got, want))
            # A row that says sigma must be a standard-deviation interval, and one that
            # says sigma2 a variance interval. Getting this backwards is silent.
            as_sd = (params.get("sd") or "").lower() in ("yes", "true", "1")
            if row[4] != ("sigma" if as_sd else "sigma2"):
                problems.append("%s: Population Parameter is %r but sd=%r"
                                % (slug, row[4], params.get("sd", "")))
            continue
        if kind == "ci_var2":
            # THREE ROUTES, none sharing a path - the same rule as ci_mean2 below.
            #
            #  ROUTE 1 - FROM THE SPEC. Rebuild both endpoints from the params as the
            #            lesson states them.
            #  ROUTE 2 - FROM THE GENERATED ROW ALONE, never looking at the spec. Take
            #            the row's own two standard deviations, sizes and level, and go
            #            BACKWARDS: recover the two F quantiles the endpoints imply, then
            #            push them through the F CDF and check the area between them is
            #            the row's own confidence level. A round trip, so a swapped tail
            #            or a wrong level cannot cancel itself out.
            #  ROUTE 3 - AGAINST THE BOOK. The spec's `expected` is the ONE endpoint this
            #            a/b row asks for, named by its `side`.
            lo, hi = float(row[-3]), float(row[-2])
            want_lo, want_hi = _two_var_interval(params)
            for got, want, side in ((lo, want_lo, "lower"), (hi, want_hi, "upper")):
                if abs(got - want) > 5e-7:
                    problems.append("%s: %s endpoint is %.10g but the lesson gives %.10g"
                                    % (slug, side, got, want))
            as_sd = (params.get("sd") or "").lower() in ("yes", "true", "1")
            if row[8] != ("stddev" if as_sd else "variance"):
                problems.append("%s: ratiotype is %r but sd=%r"
                                % (slug, row[8], params.get("sd", "")))
            try:
                r_s1, r_n1 = float(row[2]), float(row[3])
                r_s2, r_n2 = float(row[5]), float(row[6])
                r_df1, r_df2 = r_n1 - 1, r_n2 - 1
                r_ratio = (r_s1 * r_s1) / (r_s2 * r_s2)
                # undo the square root the stddev rows carry, so both shapes are
                # compared on the variance scale the F interval actually lives on
                v_lo, v_hi = (lo * lo, hi * hi) if as_sd else (lo, hi)
                f_lo, f_hi = r_ratio / v_lo, r_ratio / v_hi
                area = _f_cdf(f_lo, r_df1, r_df2) - _f_cdf(f_hi, r_df1, r_df2)
                if abs(area - float(row[7])) > 1e-6:
                    problems.append("%s: the row's own endpoints leave an area of %.10g "
                                    "between them, but the row says the confidence level "
                                    "is %s" % (slug, area, row[7]))
            except (ValueError, ZeroDivisionError) as exc:
                problems.append(f"{slug}: could not verify the row on its own ({exc})")
            exp = (s.get("expected") or "").strip()
            if exp:
                side = (params.get("side") or "lower").lower()
                got = lo if side == "lower" else hi
                try:
                    ex = float(exp)
                except ValueError:
                    problems.append(f"{slug}: expected={exp!r} is not a number")
                    continue
                if abs(got - ex) > max(abs(ex) * 5e-3, 5e-9):
                    problems.append("%s: the %s endpoint is %.10g but the lesson gives %s"
                                    % (slug, side, got, exp))
            continue
        if kind in ("ci_mean2", "ci_prop2"):
            # TWO-POPULATION INTERVALS. Three checks, and the point of them is that no
            # two share a route, so a single mistake cannot make them all agree.
            #
            #  ROUTE 1 - FROM THE SPEC. Rebuild the interval from the params exactly as
            #            the lesson states them and compare both endpoints.
            #  ROUTE 2 - FROM THE GENERATED ROW ALONE, never looking at the spec. Take
            #            the row's own means, spreads, sizes and confidence level, and
            #            work BACKWARDS: recover the critical value the endpoints imply
            #            (half-width / standard error), then push it forward through the
            #            CDF and check the two-sided area it leaves is the row's own
            #            confidence level. A round trip through the CDF, so a wrong
            #            level, a wrong df or a one-tail/two-tail slip cannot cancel out
            #            the way it can when both sides call the same inverse.
            #  ROUTE 3 - AGAINST THE LESSON'S PUBLISHED ANSWER. The spec's `expected` is
            #            the margin of error, which is the interval's half-width. It was
            #            typed from the book, so this is the one route that does not
            #            come out of this file's arithmetic at all. Banded at 0.5% per
            #            the playbook, because from chapter 8 on the book reads 2-decimal
            #            critical values off a printed table and technology does not -
            #            9.1.2 is the book's z = 1.96 against the exact 1.959964.
            lo, hi = float(row[15]), float(row[16])   # both shapes put them here
            want_lo, want_hi = (_two_mean_interval(params) if kind == "ci_mean2"
                                else _two_prop_interval(params))
            for got, want, side in ((lo, want_lo, "lower"), (hi, want_hi, "upper")):
                if abs(got - want) > 5e-7:
                    problems.append("%s: %s endpoint is %.10g but the lesson gives %.10g"
                                    % (slug, side, got, want))

            # -- route 2, from the row --------------------------------------------
            try:
                if kind == "ci_mean2":
                    (_, _, _, xb1, s1, sg1, rn1,
                     _, xb2, s2, sg2, rn2, lvl, meth, assume) = row[:15]
                    n1, n2 = float(rn1), float(rn2)
                    if meth == "z":
                        row_se = math.sqrt(float(sg1) ** 2 / n1 + float(sg2) ** 2 / n2)
                        row_df = None
                    elif assume == "Equal Variances":
                        row_df = n1 + n2 - 2
                        sp2 = ((n1 - 1) * float(s1) ** 2
                               + (n2 - 1) * float(s2) ** 2) / row_df
                        row_se = math.sqrt(sp2 * (1 / n1 + 1 / n2))
                    else:
                        row_df = min(n1 - 1, n2 - 1)
                        row_se = math.sqrt(float(s1) ** 2 / n1 + float(s2) ** 2 / n2)
                    row_centre = float(xb1) - float(xb2)
                else:
                    (_, _, _, _, _, _, rx1, rn1, rp1,
                     _, rx2, rn2, rp2, lvl, meth) = row[:15]
                    n1, n2 = float(rn1), float(rn2)
                    q1, q2 = float(rx1) / n1, float(rx2) / n2
                    row_se = math.sqrt(q1 * (1 - q1) / n1 + q2 * (1 - q2) / n2)
                    row_centre, row_df = q1 - q2, None
                    # The row's own p-hat columns must be the counts' quotient. This is
                    # an internal-consistency check and it is worth exactly what it
                    # costs - the real check is the next one.
                    for stated, comp, who in ((rp1, q1, "1"), (rp2, q2, "2")):
                        if abs(float(stated) - comp) > 5e-9:
                            problems.append("%s: population %s carries p-hat %s but "
                                            "x/n is %.10g" % (slug, who, stated, comp))
                    # THE COUNT AGAINST THE LESSON'S OWN p-hat. The dialog is driven by
                    # # of Successes, but the lesson states the proportion too, so the
                    # spec says the same thing twice and the two have to agree.
                    #
                    # This check exists because its absence was demonstrated: changing
                    # x1 from 45 to 44 in 9.4.2b moved the interval by less than the
                    # 0.5% book band, so route 3 slept, and routes 1 and 2 both
                    # recomputed happily from the corrupted count. A wrong success count
                    # is the easiest thing to mistype in this whole file and it was the
                    # one thing nothing caught.
                    for key, comp, who in (("p1", q1, "1"), ("p2", q2, "2")):
                        if key in params:
                            if abs(float(params[key]) - comp) > 5e-6:
                                problems.append(
                                    "%s: the lesson states %s = %s for population %s, "
                                    "but the count it also states gives x/n = %.10g"
                                    % (slug, key, params[key], who, comp))
                half = (hi - lo) / 2.0
                if abs((lo + hi) / 2.0 - row_centre) > 5e-7:
                    problems.append("%s: the row's endpoints are centred on %.10g but "
                                    "its own inputs give %.10g"
                                    % (slug, (lo + hi) / 2.0, row_centre))
                got_crit = half / row_se
                area = (2 * _phi(got_crit) - 1 if row_df is None
                        else 2 * _t_cdf(got_crit, row_df) - 1)
                if abs(area - float(lvl)) > 1e-9:
                    problems.append("%s: the row's own half-width leaves a two-sided "
                                    "area of %.10g, but the row says the confidence "
                                    "level is %s" % (slug, area, lvl))
                if (meth == "z") != (row_df is None):
                    problems.append("%s: method is %r but the row's spreads say "
                                    "otherwise" % (slug, meth))
            except (ValueError, ZeroDivisionError) as exc:
                problems.append(f"{slug}: could not verify the row on its own ({exc})")

            # -- route 3, against the book ----------------------------------------
            exp = (s.get("expected") or "").strip()
            if exp:
                try:
                    ex = float(exp)
                except ValueError:
                    problems.append(f"{slug}: expected={exp!r} is not a number")
                    continue
                half = (hi - lo) / 2.0
                if abs(half - ex) > max(abs(ex) * 5e-3, 5e-9):
                    problems.append("%s: the interval's half-width is %.10g but the "
                                    "lesson's margin of error is %s" % (slug, half, exp))

            # -- and the alternative, if the row carries one ----------------------
            if kind == "ci_mean2" and row[17]:
                a_lo, a_hi = float(row[17]), float(row[18])
                w_lo, w_hi = _two_mean_interval(params, df=_welch_df(params))
                if abs(a_lo - w_lo) > 5e-7 or abs(a_hi - w_hi) > 5e-7:
                    problems.append("%s: alt endpoints (%.10g, %.10g) are not Welch's "
                                    "(%.10g, %.10g)" % (slug, a_lo, a_hi, w_lo, w_hi))
                if a_hi - a_lo >= hi - lo:
                    problems.append("%s: Welch's interval should be NARROWER than the "
                                    "book's conservative one, but it is not" % slug)
            continue
        if kind in ("ci_mean", "ci_prop"):
            # Rguroo reports the interval, so what has to be right is the interval:
            # check the endpoints against the lesson's own centre +/- margin of error.
            lo, hi = float(row[-2]), float(row[-1])
            if kind == "ci_mean":
                centre, e = float(params["xbar"]), _direct_moe(params)
            else:
                centre = float(params["x"]) / float(params["n"])
                e = 0.0 if fn == "pointest" else (
                    _phi_inv(1 - (1 - float(params["c"])) / 2)
                    * math.sqrt(centre * (1 - centre) / float(params["n"])))
            for got, want, side in ((lo, centre - e, "lower"), (hi, centre + e, "upper")):
                if abs(got - want) > 5e-7:
                    problems.append("%s: %s endpoint is %.10g but the lesson gives %.10g"
                                    % (slug, side, got, want))
            # A proportion row hands Rguroo the COUNT; make sure it still means p-hat.
            if kind == "ci_prop" and "p" in params:
                if abs(centre - float(params["p"])) > 5e-6:
                    problems.append("%s: x/n is %.7f but the spec's p-hat is %s"
                                    % (slug, centre, params["p"]))
            continue
        if fn == "norminv":
            continue
        if fn == "fcrit":
            # TWO INDEPENDENT ROUTES, which is the house rule.
            #
            #  ROUTE 1 - from the params AS THE LESSON STATES THEM: the F value with
            #            `area` to its right.
            #  ROUTE 2 - from what the generator actually produced, never looking at the
            #            spec: take the row's own distribution, degrees of freedom and
            #            LEFT-hand area, invert them, then push the answer back through
            #            the F CDF and check the right-hand tail it leaves. Route 2 is a
            #            round trip through the CDF, so a botched region conversion
            #            cannot cancel itself out.
            if row[3] != "f":
                problems.append("%s: expected the F distribution, got %r" % (slug, row[3]))
                continue
            if str(row[6]) != "0":
                problems.append("%s: the F non-centrality parameter must be 0, got %r"
                                % (slug, row[6]))
            try:
                d1, d2, left = float(row[4]), float(row[5]), float(row[7])
                want = _f_inv_rt(float(params["area"]), float(params["df1"]),
                                 float(params["df2"]))
            except (ValueError, KeyError) as exc:
                problems.append(f"{slug}: could not verify ({exc})")
                continue
            if (str(row[4]), str(row[5])) != (str(params["df1"]), str(params["df2"])):
                problems.append("%s: the lesson gives df1=%s df2=%s but the row carries "
                                "%s / %s" % (slug, params["df1"], params["df2"],
                                             row[4], row[5]))
            got = _f_inv_rt(1 - left, d1, d2)
            right = 1.0 - _f_cdf(got, d1, d2)
            if abs(right - (1 - left)) > 1e-9:
                problems.append("%s: the row's left-hand area %.10g leaves %.10g to the "
                                "right, not %.10g" % (slug, left, right, 1 - left))
            if abs(got - want) > 5e-7:
                problems.append("%s: the generated row means F = %.10g but the lesson's "
                                "area and df give %.10g" % (slug, got, want))
            # And against the answer the spec itself states. Only `fcrit` gets this:
            # for every other family the spec's `expected` is the margin of error or a
            # single endpoint, which is not what the Rguroo row carries.
            exp = (s.get("expected") or "").strip()
            if exp:
                try:
                    ex = float(exp)
                except ValueError:
                    problems.append(f"{slug}: expected={exp!r} is not a number")
                    continue
                if abs(want - ex) > max(abs(ex) * 5e-4, 5e-5):
                    problems.append("%s: the spec expects %s but area/df give %.6f"
                                    % (slug, exp, want))
            continue
        if fn == "invt":
            # An inverse row has no probability to compare, so check what CAN be wrong:
            # the left-hand area the region converts to, and the distribution itself.
            a = float(params["area"])
            want_left = (a if region in ("lt", "le", "left") else
                         1 - a if region in ("gt", "ge", "right") else
                         1 - a / 2 if region in ("two", "twotail", "outside") else
                         1 - (1 - a) / 2)
            if abs(float(row[7]) - want_left) > 1e-12:
                problems.append("%s: region %r means a left-hand area of %.10g, but the "
                                "row carries %s" % (slug, region, want_left, row[7]))
            if row[3] != "t" or str(row[4]) != str(params["df"]):
                problems.append("%s: expected dist t with DF %s, got %s / %s"
                                % (slug, params["df"], row[3], row[4]))
            continue
        try:
            if kind == "cont":
                m, sd = float(row[3]), float(row[4])
                cdf = lambda v: _phi((float(v) - m) / sd)
                rg = row[2]
                got = (cdf(row[5]) if rg == "Below" else
                       1 - cdf(row[5]) if rg == "Above" else
                       cdf(row[6]) - cdf(row[5]) if rg == "Between" else
                       1 - (cdf(row[6]) - cdf(row[5])))
                std = "mean" not in params
                mm = 0.0 if std else float(params["mean"])
                ss = 1.0 if std else float(params["sd"])
                if region in ("between", "outside"):
                    inner = (_phi((float(params["hi"]) - mm) / ss)
                             - _phi((float(params["lo"]) - mm) / ss))
                    want = inner if region == "between" else 1 - inner
                else:
                    z = (float(params["x"]) - mm) / ss
                    want = 1 - _phi(z) if region in ("gt", "ge") else _phi(z)
            else:
                args = ((float(params["n"]), float(params["p"])) if fn == "binomial"
                        else (float(params["mean"]),) if fn == "poisson"
                        else (float(params["n"]), float(params["k"]), float(params["N"])))
                v = int(float(row[6]))
                inc = row[7] == "true"
                cdf = lambda kk: sum(_pmf(fn, i, args) for i in range(0, max(kk, -1) + 1))
                rg = row[5]
                if rg == "Equal":
                    got = _pmf(fn, v, args)
                elif rg == "Below":
                    got = cdf(v) if inc else cdf(v - 1)
                else:
                    got = 1 - (cdf(v) if not inc else cdf(v - 1))
                x = int(float(params["x"]))
                want = (_pmf(fn, x, args) if region == "eq" else
                        cdf(x) if region == "le" else
                        cdf(x - 1) if region == "lt" else
                        1 - cdf(x - 1) if region == "ge" else 1 - cdf(x))
        except Exception as exc:                       # noqa: BLE001
            problems.append(f"{slug}: could not verify ({exc})")
            continue
        if abs(got - want) > max(abs(want) * 1e-9, 1e-12):
            problems.append(f"{slug}: REGION MISMATCH -- the lesson's region means {want:.10g} "
                            f"but the generated row means {got:.10g}")
    return problems


BAT = """@echo off
REM ============================================================================
REM  Capture REAL Rguroo screenshots for Chapter {nn}. Double-click me.
REM  Needs an Rguroo login. Generated by make_rguroo_csv.py.
REM ============================================================================
cd /d "%~dp0"

echo.
echo [1/3] Installing tools (first time only)...
python -m pip install --quiet playwright pillow
python -m playwright install chromium

echo.
echo [2/3] A browser opens. Sign in, then open this in Rguroo:
echo       {menu}
echo       ...then press Enter here.
echo.
python rguroo_capture.py {csv} --headed
if errorlevel 1 (
    echo.
    echo *** The capture failed - see above. Widgets NOT rebuilt.
    pause
    exit /b 1
)

echo.
echo [3/3] Rebuilding the Chapter {nn} widgets...
python {build}

echo.
echo Done. Now CHECK THE PICTURES:  python make_contact_sheet.py {n} output
pause
"""

BAT_NO_BUILD = """@echo off
REM ============================================================================
REM  Capture REAL Rguroo screenshots for Chapter {nn}. Double-click me.
REM  Needs an Rguroo login. Generated by make_rguroo_csv.py.
REM  Capture only -- {build} does not exist yet, so no widgets are rebuilt.
REM ============================================================================
cd /d "%~dp0"

echo.
echo [1/2] Installing tools (first time only)...
python -m pip install --quiet playwright pillow
python -m playwright install chromium

echo.
echo [2/2] A browser opens. Sign in, then open this in Rguroo:
echo       {menu}
echo       ...then press Enter here.
echo.
python rguroo_capture.py {csv} --headed
if errorlevel 1 (
    echo.
    echo *** The capture failed - see above.
    pause
    exit /b 1
)


echo.
echo Done. Now CHECK THE PICTURES:  python make_contact_sheet.py {n} output
pause
"""


def read_spec(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("slug") or "").strip()]
    if not rows:
        raise SpecError(f"{path}: no rows")
    return rows


def print_functions():
    print(__doc__.split("WHAT IT GETS RIGHT")[0].rstrip())
    print("\nFUNCTIONS AND THEIR params KEYS")
    print("-" * 74)
    print("  normal          one bound : x, mean, sd   (drop mean/sd for standard z)")
    print("                  two bounds: lo, hi, mean, sd")
    print("                  regions   : lt le gt ge between outside")
    print("  norminv         area, mean, sd")
    print("  binomial        x, n, p")
    print("  poisson         x, mean")
    print("  hypergeometric  x, n, k, N")
    print("                  regions: eq lt le gt ge   (lt/ge shift the value by 1)")
    print("  invt            area, df   regions: left right two conf")
    print("  fcrit           area (to the RIGHT), df1, df2")
    print()
    print("  ...and, through the INFERENCE dialogs rather than the calculator:")
    print("  moe / meanci    c, n, sigma= or s=, xbar   -> Mean Inference")
    print("  pointest        x, n, unit=                -> Proportion Inference")
    print("  propmoe         c, x, n, unit=             -> Proportion Inference")
    print("  varci           n, c, s= or s2=, sd=yes    -> Variance Inference")
    print("  moe2z / moe2t   c, n1, n2, xbar1, xbar2, unit=, and either")
    print("                  sigma1=+sigma2= (z) or s1=+s2=+pooled= (t)")
    print("                                             -> Mean Inference, One & Two")
    print("  moe2prop        c, x1, n1, x2, n2, unit=   -> Proportion Inference, Two")
    print("                  optional on both: pop1= pop2= poplabel= success= failure=")
    print()


def _widen(rows):
    """Put every continuous row on the wide shape, once any row needs it."""
    out = []
    for r in rows:
        if len(r) == len(CONT_HEADER_DIST):
            out.append(r)
        else:                       # slug, mode, region, mean, sd, value, value2
            out.append([r[0], r[1], r[2], "norm", r[3], r[4], "", r[5], r[6]])
    return out


def write_csv(path, header, rows):
    def field(v):
        v = str(v)
        return '"' + v.replace('"', '""') + '"' if any(c in v for c in ',"\n') else v
    with open(path, "w", newline="", encoding="utf-8") as fh:
        fh.write(",".join(header) + "\n")
        for r in rows:
            fh.write(",".join(field(c) for c in r) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--bat", metavar="NN")
    ap.add_argument("--build", metavar="SCRIPT")
    ap.add_argument("--functions", action="store_true")
    args = ap.parse_args()

    if args.functions or not args.spec:
        print_functions()
        return 0 if args.functions else 2

    try:
        specs = read_spec(args.spec)
    except (SpecError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1

    built, errors, seen, skipped = [], [], set(), []
    for s in specs:
        slug = (s.get("slug") or "").strip()
        if slug in seen:
            errors.append(f"{slug}: duplicate slug")
            continue
        seen.add(slug)
        fn_ = (s.get("function") or "").strip().lower()
        if fn_ in NOT_IN_CALCULATOR:
            skipped.append((slug, NOT_IN_CALCULATOR[fn_]))
            continue
        try:
            built.append(build_row(s))
        except Skip as e:
            skipped.append((slug, str(e).split(": ", 1)[-1]))
        except SpecError as e:
            errors.append(str(e))
    if errors:
        print(f"{len(errors)} problem(s) in {args.spec}:", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        print("\nNothing written.", file=sys.stderr)
        return 1

    problems = verify(specs, built)
    if problems:
        print(f"{len(problems)} region problem(s):", file=sys.stderr)
        for p in problems:
            print(f"  {p}", file=sys.stderr)
        print("\nNothing written.", file=sys.stderr)
        return 1
    print(f"verified {len(built)} row(s): every row means what the lesson's region asks for")
    if skipped:
        print(f"\n{len(skipped)} example(s) the Probability Calculator cannot express "
              f"(no expression field) - the Rguroo panel stays instructions-only:")
        for sl, why in skipped:
            print(f"  {sl:12s} {why}")
        print()

    cont = [r for k, r in built if k == "cont"]
    disc = [r for k, r in built if k == "disc"]
    m = re.search(r"(\d+)", os.path.basename(args.spec))
    nn = (args.bat or (m.group(1) if m else "")).zfill(2)
    base = args.out or f"rguroo_capture_ch{nn}.csv"
    stem, ext = os.path.splitext(base)

    written = []
    if cont and disc:
        _h = CONT_HEADER_DIST if any(len(r) == len(CONT_HEADER_DIST) for r in cont) else CONT_HEADER
        write_csv(base, _h, _widen(cont) if _h is CONT_HEADER_DIST else cont)
        written.append((base, len(cont), "Continuous",
                        "Probability-Simulation > Probability > Probability Calculator > Continuous"))
        d = stem + "_discrete" + ext
        write_csv(d, DISC_HEADER, disc)
        written.append((d, len(disc), "Discrete",
                        "Probability-Simulation > Probability > Probability Calculator > Discrete"))
        print("This chapter mixes continuous and discrete, so it needs two runs - "
              "one per calculator.")
    elif disc:
        write_csv(base, DISC_HEADER, disc)
        written.append((base, len(disc), "Discrete",
                        "Probability-Simulation > Probability > Probability Calculator > Discrete"))
    elif cont:
        _h = CONT_HEADER_DIST if any(len(r) == len(CONT_HEADER_DIST) for r in cont) else CONT_HEADER
        write_csv(base, _h, _widen(cont) if _h is CONT_HEADER_DIST else cont)
        written.append((base, len(cont), "Continuous",
                        "Probability-Simulation > Probability > Probability Calculator > Continuous"))

    # The inference procedures are a different dialog, so a different file and a
    # different run - the same reason Continuous and Discrete are already split.
    def _fold(rows):
        """Collapse rows whose Rguroo INPUTS are identical into one capture.

        A confidence interval reports both endpoints, so the a/b pair of spec rows is a
        single Rguroo run. Sending the same inputs twice makes Rguroo say "nothing
        changed" and re-capture the PREVIOUS report - which is how ex_8_5_3a came back
        byte-identical to ex_8_5_2a. The dropped slugs become aliases and the driver
        copies the images to them, so every slug still has its own file."""
        seen, out = {}, []
        for r in rows:
            key = tuple(r[1:-3])          # everything except slug, endpoints, aliases
            if key in seen:
                first = seen[key]
                first[-1] = (first[-1] + ";" + r[0]).strip(";")
            else:
                seen[key] = r
                out.append(r)
        return out

    for kind, header, label, menu, suffix in (
            ("ci_mean", CI_MEAN_HEADER, "Mean CI",
             "Analytics > Analysis > Mean Inference > One Population", "_ci_mean"),
            ("ci_prop", CI_PROP_HEADER, "Proportion CI",
             "Analytics > Analysis > Proportion Inference > One Population",
             "_ci_prop"),
            ("ci_var", CI_VAR_HEADER, "Variance CI",
             "Analytics > Analysis > Variance Inference > One Population",
             "_ci_var"),
            # The two-population menu paths are the guide's own, quoted in the header
            # comment above: SS12.2.1 step 1 and SS11.2.1 step 1. Note that Rguroo puts
            # ONE and TWO population means behind a single entry ("One & Two
            # Population") but splits the proportion ones ("Two Populations").
            ("ci_mean2", CI_MEAN2_HEADER, "Two-Mean CI",
             "Analytics > Analysis > Mean Inference > One & Two Population",
             "_ci_mean2"),
            ("ci_prop2", CI_PROP2_HEADER, "Two-Proportion CI",
             "Analytics > Analysis > Proportion Inference > Two Populations",
             "_ci_prop2"),
            # Probed, unlike the two above - setVarCI2 types into it by field name. Keep
            # the ONE-population Variance dialog closed during the run: RM1/RM2/RM3 name
            # fields in both, so an open one steals them.
            ("ci_var2", CI_VAR2_HEADER, "Two-Variance CI",
             "Analytics > Analysis > Variance Inference > Two Population",
             "_ci_var2")):
        rows_ = [r for k, r in built if k == kind]
        if kind in ("ci_var", "ci_var2"):
            rows_ = _fold(rows_)
        if rows_:
            path = stem + suffix + ext
            write_csv(path, header, rows_)
            written.append((path, len(rows_), label, menu))

    for path, n, label, menu in written:
        print(f"wrote {path}  ({n} rows, {label})")
    if len(written) > 1:
        print("\nThese are separate dialogs, so they are separate runs - open the one "
              "named on each .bat before pressing Enter.")

    if args.bat:
        for path, n, label, menu in written:
            suffix = "" if len(written) == 1 else " " + label
            name = f"Capture Rguroo Ch{nn}{suffix} (double-click me).bat"
            build = args.build or f"build_ch{nn}_otech.py"
            # A chapter is usually captured before its widget builder exists.
            tmpl = BAT if os.path.exists(build) else BAT_NO_BUILD
            # In a .bat these are punctuation to cmd, not to the reader:
            #   `>` redirects, so `echo Analytics > Analysis` writes a FILE called
            #       Analysis instead of printing the menu path;
            #   `&` separates commands, so Rguroo's own menu wording "One & Two
            #       Population" would print "Analytics > Analysis > Mean Inference >
            #       One" and then try to RUN `Two Population`, which fails with "'Two'
            #       is not recognized" in the middle of the instructions.
            # Both take a caret. Order matters: escape the caret-introducing characters
            # in one pass so an escape cannot be escaped again.
            esc = menu.replace(">", "^>").replace("&", "^&")
            with open(name, "w", newline="\r\n", encoding="ascii") as fh:
                fh.write(tmpl.format(nn=nn, n=int(nn), csv=os.path.basename(path),
                                     calc=label, menu=esc,
                                     build=build))
            print(f"wrote {name}  " + ("" if tmpl is BAT
                                       else f"(capture only - {build} does not exist yet)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
