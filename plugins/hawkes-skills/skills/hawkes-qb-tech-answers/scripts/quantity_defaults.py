"""quantity_defaults.py -- what quantity is this step asking for, and at what
precision does the house grade it?

Sits in front of tech_answers.py: name the quantity, take its precision, THEN
compute the routes and set the band. The stem's own rounding instruction always
wins over the table.

See references/QUANTITY_DEFAULTS.md for the evidence behind each row.
"""
from __future__ import annotations
import re
from typing import Optional, Sequence

WORD = {"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8}

# Order matters. A margin-of-error step says "...to be used in constructing the
# confidence interval", so the more specific quantity has to match first.
QUANTITY_RULES = [
    ("sample-size",         r"(?:minimum )?sample size (?:required|needed)|how large (?:a|of a) sample"
                            r"|what is the minimum sample size",                 dict(dp=0, tol=0, answers=1)),
    ("critical-value",      r"critical value|value of .{0,8}for a .{0,24}distribution", dict(dp=3, answers=1)),
    ("test-statistic",      r"test statistic|chi-?square statistic|value of (?:the )?[zt]\b", dict(dp=3, answers=1)),
    ("confidence-interval-constructed",
                            r"construct (?:a|the)[^.?]{0,40}(?:confidence )?interval"
                            r"|construct (?:a|the)[^.?]{0,30}\d{2}%[^.?]{0,30}interval",
                                                                                 dict(dp="inherit", answers=1)),
    ("margin-of-error-from-interval",
                            r"(?:given|from)[^.?]{0,60}confidence interval[^.?]{0,60}margin of error"
                            r"|margin of error[^.?]{0,40}given[^.?]{0,30}confidence interval",
                                                                                 dict(dp="data", tol=0, answers=1)),
    ("centre-from-interval",
                            r"(?:given|from)[^.?]{0,60}confidence interval[^.?]{0,80}(?:sample mean|sample proportion|point estimate)"
                            r"|compute the sample (?:mean|proportion)",
                                                                                 dict(dp="data", tol=0, answers=1)),
    # A margin of error or standard error asked for on its own is reported like the
    # interval it builds: the decimal places of the given statistics (author,
    # 2026-10-16, "Confidence-interval questions" in SKILL.md). The interval part
    # tells the student to carry full precision, so nothing is lost downstream.
    ("margin-of-error",     r"margin of error",                                  dict(dp="data", answers=1)),
    ("standard-error",      r"standard error",                                   dict(dp="data", answers=1)),
    ("p-value",             r"p\s*-?\s*value",                                   dict(dp=4,  answers=1)),
    # df is usually an INPUT ("for a t-distribution with 12 degrees of freedom"),
    # not the thing being asked for. Only match when a step actually asks for it.
    ("degrees-of-freedom",  r"(?:find|calculate|determine|what (?:is|are))[^.?]{0,40}?degrees of freedom",
                                                                                 dict(dp=0, tol=0, answers=1)),
    ("confidence-interval", r"confidence interval|construct the .{0,24}interval", dict(dp="inherit", answers=1)),
    ("quartile",            r"quartile|percentile|five-?number|interquartile",   dict(dp="data+1", floor=2, answers=3)),
    ("z-score",             r"z\s*-?\s*score|standardi[sz]ed score",              dict(dp=2,  answers=1)),
    ("percentage",          r"what percent|by what percent|percent(?:age)? of the total"
                            r"|percent(?:age)? of (?:the )?(?:students|people|indoor|total|respondents|adults)",
                                                                                 dict(dp=2,  answers=1)),
    ("probability",         r"probability|areas? under|proportion of",           dict(dp=4,  answers=1)),
    ("relative-frequency",  r"relative frequency",                               dict(dp=4,  answers=1)),
    ("point-estimate-stated",
                            r"best point estimate",                              dict(dp="data", tol=0, answers=1)),
    ("point-estimate",      r"point estimate",                                   dict(dp="data+1", answers=1)),
    ("class-boundary",      r"class boundar|midpoint for the|class midpoint",    dict(dp="data+1", floor=1, answers=1)),
    ("cumulative-frequency",r"cumulative frequency|number of scores",            dict(dp=0, tol=0, answers=1)),
    ("descriptive",         r"standard deviation|variance|\brange\b|\bmean\b|\bmedian\b|\bmode\b",
                                                                                 dict(dp="data+1", answers=1)),
    ("count",               r"class width|number of classes|how many|sample size", dict(dp=0, tol=0, answers=1)),
    ("data-value",          r"minimum value|maximum value",                      dict(dp=None, tol=0, answers=1)),
]


def stated_rounding(statement: str) -> Optional[int]:
    """The rounding the stem promises the student, or None. This always wins."""
    t = re.sub(r"<[^>]+>", " ", statement or "")
    t = re.sub(r"\s+", " ", t)
    m = re.search(r"round(?:ed)?\s+(?:your\s+answers?\s+)?(?:to\s+)?(\w+)\s+decimal", t, re.I)
    if m and m.group(1).lower() in WORD:
        return WORD[m.group(1).lower()]
    if re.search(r"nearest (whole|integer)", t, re.I):
        return 0
    # Sample-size stems say "Round your answer up to the next integer" -- a stated
    # rounding of 0, and it outranks the table like any other. Seven of the twenty
    # cases in the live 8.1/8.2 lesson scrape word it exactly this way.
    if re.search(r"round(?:ed)?[^.?!]{0,30}\b(?:up|down)\b[^.?!]{0,40}next (?:integer|whole number)", t, re.I):
        return 0
    if re.search(r"one more decimal place than", t, re.I):
        return "data+1"
    return None


# A step often names its quantity only inside an expression reference -- the
# quartile steps say "Calculate the @Expression[38] value", and @Expression[38]
# is the LaTeX "Q_1". A text-only classifier is blind to every one of them.
LATEX_QUANTITY = [
    (r"Q_?\{?1\}?",            "first quartile"),
    (r"Q_?\{?2\}?",            "second quartile"),
    (r"Q_?\{?3\}?",            "third quartile"),
    (r"P_?\{?\d+\}?",          "percentile"),
    (r"IQR",                   "interquartile range"),
    (r"\\bar\s*\{?x\}?",      "mean"),
    (r"\\mu",                  "mean"),
    (r"\\sigma\s*\^?\s*2",    "variance"),
    (r"\\sigma",               "standard deviation"),
    (r"\bs\s*\^?\s*2\b",      "variance"),
    (r"\\hat\s*\{?p\}?",      "proportion of"),
]


def resolve(statement: str, expressions=None) -> str:
    """Substitute @Expression[n] with what the expression actually says, then
    translate the LaTeX names of quantities into words the table can match."""
    t = re.sub(r"<[^>]+>", " ", statement or "")
    if expressions:
        def sub(m):
            v = expressions.get(int(m.group(1)), "")
            for rx, word in LATEX_QUANTITY:
                if re.fullmatch(rx, str(v).strip()):
                    return " " + word + " "
            return " "
        t = re.sub(r"@Expression\[(\d+)\]", sub, t)
    return re.sub(r"\s+", " ", t)


def classify(statement: str, expressions=None) -> Optional[str]:
    """Name the quantity from the STEP's own statement (not the question's)."""
    t = resolve(statement, expressions)
    for name, rx, _ in QUANTITY_RULES:
        if re.search(rx, t, re.I):
            return name
    return None


def _data_decimals(data: Sequence) -> int:
    """Count the decimal places the data is PRINTED with.

    Pass the raw strings from the iteration table, never floats. float("1.90")
    is 1.9, so a caller that parses first loses the trailing zero and this
    returns 1 where the house grades at 2 -- the student types 32.10, the key
    says 32.1, and a correct answer is marked wrong. Live 8.2 case: a margin of
    error printed as 1.90 gives endpoints 32.10 and 35.90.
    """
    best = 0
    for v in data or ():
        s = str(v).strip()
        if re.fullmatch(r"-?\d+(\.\d+)?", s):
            best = max(best, len(s.split(".")[1]) if "." in s else 0)
    return best


# Quantities that are reported like the interval they build (SKILL.md,
# "Confidence-interval questions").
INTERVAL_FAMILY = {"margin-of-error", "standard-error"}


def precision_for(statement: str,
                  data: Optional[Sequence] = None,
                  inherited: Optional[int] = None,
                  expressions=None,
                  raw_data: bool = False):
    """Return (dp, quantity, source). `source` is 'stem', 'table' or 'fallback'.

    dp is None for a data value (graded exactly, no rounding).
    raw_data: the interval is computed from a raw data set, not from summary
    statistics. Its endpoints, margin of error and standard error then take ONE
    MORE decimal place than the data (author, 2026-10-16).
    Raises nothing -- an unmatched quantity returns (None, None, 'fallback') and
    the caller falls back to tech_answers.recommend_dp().
    """
    q = classify(statement, expressions)
    stem = stated_rounding(statement)

    if stem is not None and stem != "data+1":
        return stem, q, "stem"

    if q is None:
        return None, None, "fallback"

    rule = dict(next(r for n, _, r in QUANTITY_RULES if n == q))
    dp = rule.get("dp")

    if dp == "data":
        d = _data_decimals(data)
        if raw_data and q in INTERVAL_FAMILY:
            d += 1
        return d, q, "table"

    if dp == "data+1" or stem == "data+1":
        dp = _data_decimals(data) + 1
        floor = rule.get("floor")
        if floor is not None:
            dp = max(dp, floor)
        return dp, q, "table"

    if dp == "inherit":
        # An interval's endpoints carry the precision of the margin of error that
        # built them. When no earlier step supplied one -- a single-step question
        # that hands the student the margin of error outright -- the data's own
        # precision is the right fallback, not a blanket 4. Live 8.2 case: "the
        # margin of error ... is 1.90, construct a 98% confidence interval" is
        # graded at two places, matching the 1.90 it was given.
        if inherited is not None:
            return inherited, q, "table"
        d = _data_decimals(data)
        if raw_data:
            return d + 1, q, "table"
        return (d if d else 4), q, "table"

    return dp, q, "table"


def accepted_answers(statement: str, expressions=None) -> int:
    q = classify(statement, expressions)
    if q is None:
        return 1
    return dict(next(r for n, _, r in QUANTITY_RULES if n == q)).get("answers", 1)


def is_provisional(statement: str, expressions=None) -> bool:
    q = classify(statement, expressions)
    if q is None:
        return False
    return bool(dict(next(r for n, _, r in QUANTITY_RULES if n == q)).get("provisional"))
