#!/usr/bin/env python3
"""settled_rules.py -- rules Elite and Hala have settled, with a test for each.

WHY (2026-12-01). The unit rule was settled on 2026-08-19 (Elite 6.2.CQ3) and then drifted: the skill held
the opposite rule beside it, the check that enforced the right one was deleted (1.71.87), and eleven
questions were changed the wrong way. Nothing compared the skills or the checks with what had been settled.

Each rule below has
  source  where it was settled (who, question, date)
  wrong   a small question the validator MUST flag, right  one it must NOT flag
  banned  text that contradicts the rule; it must appear in no skill document
The run fails if a wrong example passes, a right example is flagged, or a banned text comes back.

TO REVERSE A SETTLED RULE: quote to Hala the source line below and the newer Elite note, get Hala's words,
then change the rule, its source, its examples and every document in ONE commit. Never add a second version
beside the first, and never delete a check because a document disagrees with it.

Run by hawkes-skills .githooks/pre-commit and QB-source tools/check_house_rules.sh. Exit 1 = a rule drifted.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_format_b as V  # noqa: E402
import tech_card_prose as TC  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))


def q(text="", exprs=(), sets=(), suffix=""):
    a = {"text": "", "isCorrect": True}
    if suffix:
        a["suffix"] = suffix
    return {"questionStatement": text, "steps": [{"solution": "", "answers": [a]}],
            "expressions": [{"index": i, "value": v, "mathml": m} for i, (v, m) in enumerate(exprs)],
            "variables": [{"name": "VAR", "set": [list(r) for r in sets]}] if sets else []}


def card(html):
    """A question whose Solution holds one technology card with the given text."""
    return {"steps": [{"solution": "Technology Instructions " + html, "answers": []}], "expressions": []}


def hinted(hint_body, solution, exprs, answer_type="freeResponse"):
    """A one-step question with a tutor header, the given Hint body and Solution."""
    return {"steps": [{"answerType": answer_type,
                       "hint": "You were asked to find the probability.<br /><br />" + hint_body,
                       "solution": "You were asked to find the probability.<br /><br />" + solution,
                       "answers": []}],
            "expressions": [{"index": i, "value": v, "mathml": m} for i, (v, m) in enumerate(exprs)]}


def errs(fn):
    def run(data):
        out = []
        fn(data, out)
        return out
    return run


UNIT = '<math><mn>5</mn><mo rspace="thickmathspace">&#x2062;</mo><mi class="MathML-Unit" mathvariant="normal">%s</mi></math>'
VU = r'\variable[VAR][A]\unitapplication\unit{\variable[VAR][B]}'
RULES = [
    dict(id="units-form",
         rule="Full unit names are plain text; abbreviations go through \\unitapplication\\unit{}.",
         source="Elite 6.2.CQ3 2026-08-19; Elite 7.1.CQ4 2026-12-01; Hala 2026-12-01 'Yes, skill first'",
         check=errs(V.check_units_form),
         wrong=[q("@Expression[0]", [(r"5\unitapplication\unit{minutes}", UNIT % "minutes")]),
                q("@Expression[0]", [(VU, UNIT % "@Variable.VAR[B]")], [("5", "mg"), ("6", "grams")]),
                q("@Expression[0]", [(VU, UNIT % "@Variable.VAR[B]")], [("5", "beats per minute")]),
                q("@Expression[0]", [(VU, UNIT % "@Variable.VAR[B]")], [("5", "million dollars")]),
                q("@Variable.VAR[A]", [], [(UNIT % "hours",)])],
         right=[q("@Expression[0] minutes", [("5", "<math><mn>5</mn></math>")]),
                q("@Expression[0] @Variable.VAR[B]", [(r"\variable[VAR][A]", "")], [("5", "grams")]),
                q("@Expression[0]", [(VU, UNIT % "@Variable.VAR[B]")], [("5", "mg/dL"), ("6", "mmHg"), ("7", "℉")]),
                q("@Expression[0]", [(r"\unit{$}\invistimes 5", ""), ]),
                q("@Expression[0]", [(VU, UNIT % "@Variable.VAR[B]")], [("5", "\xa0thousand")]),
                q("", [(r"\unit{gallons}", UNIT % "gallons")], suffix=" @Expression[0]")],
         banned=["full words too", "full words included", "whole words too", "every unit goes in math",
                 "full-form units through \\unit{} are the house form"]),
    dict(id="years-plain",
         rule="A year is plain text, never an expression, even from a variable; a count in the year range is math.",
         source="Hala 2026-10-08 (1.5.RD1); Hala 2026-11-24 'yes year in text' (3.3.RD1_v1); Hala 2026-12-01 'Yes, save'",
         check=errs(V.check_year_in_math),
         wrong=[q("the penguins they weighed in @Expression[0].", [(r"\variable[VAR][A]", "")], [("2007",), ("2008",)]),
                q("for the 30 years from @Expression[0] to @Expression[1].", [("1995", ""), ("2024", "")]),
                q("based on @Expression[0] BRFSS data", [("2021", "")])],
         right=[q("the penguins they weighed in @Variable.VAR[A].", [], [("2007",), ("2008",)]),
                q("a mean of @Expression[0] calories", [(r"\variable[VAR][A]", "")], [("1950",), ("1980",)]),
                q("in @Expression[0] trials", [("2000", "")])],
         banned=["years go in math", "years are expressions"]),
    dict(id="latex-lt",
         rule="\\lt, never '<' before a letter, in an expression's LaTeX.",
         source="Elite 6.3.CQ3 2026-11-23; Hala 2026-11-23",
         check=errs(V.check_latex_tag_lt),
         wrong=[q("", [(r"P\left(\variable[V][C]<X\right)", "")])],
         right=[q("", [(r"P\left(\variable[V][C]\lt X\right)", "")])], banned=[]),
    dict(id="sronly-class-only",
         rule="An sr-only element carries class=\"sr-only\" and no inline style.",
         source="Elite 6.4.CQ5 2026-11-23; Hala 2026-11-23",
         check=errs(V.check_sronly_no_inline_style),
         wrong=[q('<span class="sr-only" style="position:absolute">fifth</span>')],
         right=[q('<span class="sr-only">fifth</span>')], banned=[]),
    dict(id="no-four-digit-comma",
         rule="A number under 10,000 takes no comma, in an expression too.",
         source="Elite 2.2.RD2 2026-09-25",
         check=errs(V.check_expression_four_digit_comma),
         wrong=[q("", [(r"6{,}010", "")])], right=[q("", [("6010", "")]), q("", [(r"12{,}500", "")])], banned=[]),
    dict(id="double-break-before-block",
         rule="One '<br />&nbsp;' before a centred block, never '<br /><br />&nbsp;'.",
         source="Elite 6.5.CQ7 2026-11-19",
         check=errs(V.check_double_break_nbsp),
         wrong=[q("x<br /><br />&nbsp;<div>y</div>")], right=[q("x<br />&nbsp;<div>y</div>")], banned=[]),
    dict(id="break-after-block",
         rule="A '<br />' follows a centred block's </div> before the next sentence, in a variable cell too.",
         source="Elite 7.1.CQ2, 7.1.CQ3 2026-12-01",
         check=errs(V.check_break_after_block_cell),
         wrong=[q("@Variable.VAR[A]", [], [('x<br />&nbsp;<div style="text-align:center"><math><mn>4</mn></math></div>The sample',)])],
         right=[q("@Variable.VAR[A]", [], [('x<br />&nbsp;<div style="text-align:center"><math><mn>4</mn></math></div><br />The sample',)])],
         banned=[]),
    dict(id="caption-centred",
         rule="A visible table caption is centred.",
         source="Elite 6.5.RD2, 6.5.RD3 2026-11-19",
         check=errs(V.check_caption_centered),
         wrong=[q("<table><caption>x</caption></table>")],
         right=[q('<table><caption style="text-align:center">x</caption></table>')], banned=[]),
    dict(id="source-line-form",
         rule="A source line follows the book's citation pattern: "
              "Source: Last, First. \"Title.\" Publisher. Day Mon. Year. URL (access date).",
         source="Hala 2026-12-03 (no format rule before)",
         check=errs(V.check_source_line_form),
         wrong=[q("<small><em>Source: Coles et al., PNAS, 2026; data: osf.io/ae385.</em></small>"),
                q("<small><em>Source: Pew Research Center, https://www.pewresearch.org/ (accessed 28 Jan. 2019).</em></small>"),
                q("<small><em>Sources: Hochman et al. &ldquo;Survival After Invasive or Conservative Management of "
                  "Stable Coronary Disease.&rdquo; 2023.</em></small>")],
         right=[q("<small><em>Source: Perrin, Andrew. &ldquo;5 Facts About Americans and Video Games.&rdquo; "
                  "17 Sep. 2018. http://www.pewresearch.org/ (28 Jan. 2019).</em></small>"),
                q("<p>No source here.</p>")],
         banned=[]),
    dict(id="screen-label-twin",
         rule="JMP's Probability Options label (X > q, X <= q, q1 < X <= q2) is ONE math expression. Any other "
              "screen label with a relation sign (Prob > |t|) keeps its on-screen text and carries a spoken twin. "
              "Literal text typed into a cell is in code formatting with a spoken twin.",
         source="Elite 2026-11-20 and 7.2.RD1/RD2/TB32 2026-12-09 (JMP label as math); Elite 7.2.RD1 2026-12-08 "
                "and Hala 'Yes, apply all' 2026-12-08 (spoken twin, typed cell text); authoring rules 7d",
         check=errs(TC.check_screen_labels),
         wrong=[card("under <b>Probability Options</b> choose <b>X &gt; q</b> and enter <b>Value</b>"),
                card("under <b>Probability Options</b> choose <b>q1 &lt; X &le; q2</b> and enter"),
                card("read <b>Prob &gt; |t|</b> in the report"),
                card('under <b>Probability Options</b> choose <b><span aria-hidden="true">X &gt; q</span>'
                     '<span class="sr-only">X greater than q&nbsp;</span></b> and enter <b>Value</b>'),
                card("In A1 type value and in B1 type @Expression[0]; in A2 type pop. mean (mu) and in B2 type "
                     "@Expression[1];")],
         right=[card("under <b>Probability Options</b> choose @Expression[3] and enter <b>Value</b>"),
                card('read <b><span aria-hidden="true">Prob &gt; |t|</span><span class="sr-only">Prob greater than '
                     'absolute t&nbsp;</span></b> in the report'),
                card("Choose <b>Stat &gt; Basic Statistics &gt; 1-Sample Z</b>"),
                card('In A2 type <code style="font-family:Consolas,monospace"><span aria-hidden="true">pop. mean '
                     '(mu)</span><span class="sr-only">pop dot mean, open parenthesis, mu, close parenthesis'
                     '</span></code> and in B2 type @Expression[1];'),
                card("In A1 type the data values and in B1 type @Expression[0];")],
         banned=[]),
    dict(id="hint-names-condition",
         rule="When the Solution checks a condition (n >= 30, np >= 10) before a calculation, the Hint names the "
              "condition in general form (hint rule part 5).",
         source="Elite 7.2.RD1 2026-12-08; Hala 'Yes, apply all' 2026-12-08",
         check=errs(V.check_hint_names_condition),
         wrong=[hinted("Use the <var>z</var>-score for a sample mean.",
                       "Because the sample size is large, @Expression[0], a normal approximation can be applied.",
                       [(r"n=40\ge 30", "")]),
                hinted("Use the <var>z</var>-score for a sample mean.",
                       "the sample size is large, @Expression[0].<br />Find P @Expression[1] next.",
                       [(r"n=100\ge 30", ""), (r"P\left(\bar{x}<3126\right)", "")])],
         right=[hinted("Recall that when the population is not normal, the distribution of sample means is "
                       "approximately normal when @Expression[1]. Use the <var>z</var>-score for a sample mean.",
                       "Because the sample size is large, @Expression[0], a normal approximation can be applied.",
                       [(r"n=40\ge 30", ""), (r"n\ge 30", "")]),
                hinted("Recall the conditions for a confidence interval for a population proportion.",
                       "the number of successes is @Expression[0]", [(r"n\hat{p}=138\ge 10", "")],
                       answer_type="multipleChoice")],
         banned=["It has at most these parts:"]),
    dict(id="tool-card-own-value",
         rule="A technology block carries all nine tools and each card shows the value exactly as that tool "
              "displays it, never rounded to the answer's decimals; the rounded answer is in the Therefore line.",
         source="hawkes-qb-tech-answers rule 6; Elite 7.2.RD1 2026-12-08 (asked for rounding); Hala 'Yes, apply all' "
                "2026-12-08 (team rule B9 revised)",
         check=errs(TC.check_screen_labels), wrong=[], right=[],
         banned=["No technology instructions are needed; the only technology content is this note",
                 "It never names a tool and never gives a tool's value"]),
]


def main():
    bad = []
    for r in RULES:
        for i, x in enumerate(r["wrong"]):
            if not r["check"](x):
                bad.append("%s: wrong example %d is no longer flagged" % (r["id"], i + 1))
        for i, x in enumerate(r["right"]):
            f = r["check"](x)
            if f:
                bad.append("%s: right example %d is flagged: %s" % (r["id"], i + 1, f[0][:160]))
    # the whole validator must run: a name error inside it passed both gates unseen (2026-12-01)
    for x in [q("@Expression[0]", [(r"\minorm{normal}(1)", "<math><mn>5</mn></math>")], [("5", "minutes")]), q("plain")]:
        try:
            V.run_checks(x)
        except Exception as ex:
            bad.append("the validator crashes: %s: %s" % (type(ex).__name__, ex))
    for p in glob.glob(os.path.join(ROOT, 'skills', '**', '*.py'), recursive=True):   # every script still compiles
        try:
            compile(open(p, encoding='utf-8-sig').read(), p, 'exec')
        except SyntaxError as ex:
            bad.append('%s does not compile: %s' % (os.path.relpath(p, REPO), ex))
    src = open(V.__file__, encoding="utf-8").read()
    for r in RULES:
        fn = r["check"].__closure__[0].cell_contents
        name = fn.__name__
        if fn.__module__ != V.__name__:
            # a check that lives outside the validator (tech_card_prose.py runs in the commit gate itself)
            continue
        if src.count("    %s(data, " % name) < 1 and src.count("    %s(q, " % name) < 1:
            bad.append("%s: the validator no longer calls %s" % (r["id"], name))
    docs = [p for base in (ROOT, os.path.join(REPO, "content_overrides"))
            for ext in ("*.md", "*.py", "*.json") for p in glob.glob(os.path.join(base, "**", ext), recursive=True)]
    for p in docs:
        if os.path.basename(p) == "settled_rules.py" or "_to_delete" in p:
            continue
        t = " ".join(open(p, encoding="utf-8", errors="replace").read().lower().split())
        for r in RULES:
            for b in r["banned"]:
                if b.lower() in t:
                    bad.append("%s: %s says '%s', against the settled rule (%s)"
                               % (r["id"], os.path.relpath(p, REPO), b, r["source"]))
    for b in bad:
        print("SETTLED RULE DRIFTED:", b)
    # Elite-approved accessibility fixes (elite_a11y_guard.py, Hala 2026-12-14): its checks must still catch each undo.
    import elite_a11y_guard as G
    for b in G.selftest():
        bad.append("elite-a11y-guard: " + b)
        print("SETTLED RULE DRIFTED: elite-a11y-guard:", b)
    print("settled rules: %d, %s" % (len(RULES), "%d problem(s)" % len(bad) if bad else "all hold"))
    return 1 if bad else 0


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    sys.exit(main())
