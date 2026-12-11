#!/usr/bin/env python3
"""
THE RULE REGISTRY — one place that answers "is this rule actually enforced?"

Why this exists. Rules were being missed for six distinct reasons, all of them
invisible without this report:

  1. the same rule written in two skills with different wording, so whoever read
     the looser one authored to the wrong standard (the SEP / SEP_PARA case:
     726 fields rewritten before the contradiction surfaced);
  2. documented but not enforced in the GENERATOR that emits the content
     (list punctuation shipped 98 wrong items from a generator whose own
     SKILL.md carried the rule);
  3. enforced only as a WARNING — "a warning that never blocks anything is a log
     line, not a rule";
  4. the gate not actually running (the ratchet baseline covered 102 of 445
     files, and `--update` silently dropped everything outside its --root);
  5. superseded tooling left runnable (F3 would strip 541 correct periods);
  6. a rule that lives only in a reviewer's email and no document at all
     (the banned generic tutor header, "You were asked to provide a numeric
     answer for the question shown." — 3.1.CQ6 review, Aug 2026, and no spec).
     NOTE: that exact string is the whole rule. A general-sounding opener such
     as "You were asked to solve the following problem." is NOT banned; it was
     briefly treated as such here and the resulting edits were reverted.

The registry cannot fix (6) by itself, but it makes (1)-(5) visible in one
table, and it gives a rule with no check a permanent, named home so nobody
assumes coverage that does not exist.

FAILURE MODE 7 — A KEYWORD THAT NO LONGER MATCHES ITS CHECK  (2026-09-10)

  A rule is bound to its checks by matching TOPICS keywords against check
  MESSAGE TEXT (see enforced_checks / build). Reword a message and the binding
  breaks silently: the check still runs, still blocks, still catches the defect
  — and the rule reports NONE, "not enforced at all".

  This is (5) inverted, and more dangerous than a missing check, because the
  report now LIES IN THE SAFE-LOOKING DIRECTION. It reads as a regression, and
  the obvious response — `rule_coverage_gate.py --update` — writes the false
  NONE into RULE_BASELINE.json, where by that file's own contract it can never
  be raised again without an explicit reviewable commit. One reworded sentence
  becomes a permanently recorded enforcement loss that never happened.

  Both live instances came from ONE commit (f0b6aad, which reworded checks
  while correcting the data-table guidance):

    unit-suffix-built  keyword "answer-box suffix"; the checks now say
                       "answer-box affix". Two ERROR checks, invisible.
    units-form         keyword "\\unit{" — unmatchable BY CONSTRUCTION, because
                       enforced_checks() strips {...} as f-string placeholders,
                       so \\unit{mpg} reaches the matcher as "\\unit}".

  RULES WHEN YOU TOUCH A CHECK MESSAGE
    - Move the keyword with the wording, in the same commit.
    - Never pick a keyword containing { or }: placeholder-stripping eats it.
      Anchor on stable prose the message will keep ("MIXES forms").
    - A rule that drops to NONE is a claim to VERIFY, not to baseline. Confirm
      the check function is gone before accepting the debt — grep for it. If it
      still exists, you have a keyword bug, not an enforcement loss.

WHAT IT READS  (all three, so drift between them is the headline output)
  authoring   hawkes-beg-authoring-rules/SKILL.md + references/
              hawkes-qb-authoring/SKILL.md + references/
  enforcement hawkes-beg-authoring-rules/scripts/validate_format_b.py
  review      qb-question-review/reference/review_rubric.md

WHAT IT WRITES
  RULES.json         machine-readable registry
  RULE_COVERAGE.md   the human report: gaps first

USAGE
  python rule_registry.py                 # rebuild both, print the summary
  python rule_registry.py --check         # exit 1 if a NEW unenforced rule appeared
"""
import re, json, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.join(HERE, "skills")
VALIDATOR = os.path.join(SKILLS, "hawkes-beg-authoring-rules/scripts/validate_format_b.py")
# Checks the validator CALLS but does not contain. A rule enforced from an
# imported module was invisible here and reported "not enforced at all" —
# which is exactly the false reassurance this registry exists to prevent.
VALIDATOR_MODULES = [
    os.path.join(SKILLS, "hawkes-beg-authoring-rules/scripts/tolerance_check.py"),
    os.path.join(SKILLS, "hawkes-beg-authoring-rules/scripts/tutor_shape_check.py"),
    os.path.join(SKILLS, "hawkes-beg-authoring-rules/scripts/solution_arith_check.py"),
]
RUBRIC = os.path.join(SKILLS, "qb-question-review/reference/review_rubric.md")
AUTHOR_DOCS = [
    "hawkes-beg-authoring-rules/SKILL.md",
    "hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md",
    "hawkes-beg-authoring-rules/references/TUTOR_HEADER_STANDARD.md",
    "hawkes-beg-authoring-rules/references/EXPRESSION_BUILDER_RULE.md",
    "hawkes-qb-authoring/SKILL.md",
    "hawkes-qb-authoring/references/HAWKES_TUTOR_RULES.md",
    "hawkes-qb-authoring/references/ANATOMY.md",
    # Third time this omission has bitten (see the tolerance and figure notes
    # below). The EE / GEE / SBS rules are authored HERE and nowhere else, so
    # every distractor and explain-error rule reported "not in any authoring
    # doc" while sitting in the doc that owns them. (2026-09-03.)
    "hawkes-qb-authoring/references/EE_GEE_SBS_RULES.md",
    "hawkes-qb-method-blocks/SKILL.md",
    # Tolerance is authored here, not in the two authoring skills. Without this
    # line all seven tolerance rules reported "not in any authoring doc" while
    # sitting in the doc that owns them. (2026-08-27.)
    "hawkes-qb-tech-answers/references/TOLERANCE_DECIMALS.md",
    # Same omission, same consequence: the figure rules are authored here and
    # nowhere else, so every one of them reported "not in any authoring doc".
    # (2026-09-02.)
    "hawkes-beg-authoring-rules/references/FIGURE_STANDARD.md",
    # Same omission, fourth time: the Hawkes-availability rule is authored here
    # and nowhere else, so without this line it reports "not in any authoring
    # doc" while sitting in the doc that owns it. (2026-09-03.)
    "hawkes-tool-availability-note/SKILL.md",
]

# Topics we care about tracking end to end. Each is matched against all three
# sources by keyword; a topic missing from any column is the finding.
TOPICS = [

    # --- Added 2026-11-23 (Hala: "why does this keep happening"). Elite reviews in the QB editor and
    # with a screen reader; our checks read the stored MathML and Learn. These rules had no check that
    # could see them, so Elite found them one question at a time.
    ("latex-lt-not-tag",
     "An expression's LaTeX writes \\lt, never '<' before a letter: QB's Expression Builder reads '<X' "
     "as an HTML tag and turns the next variable into typed text (Elite, 6.3.CQ3/CQ6, 2026-11-23)",
     ["before a letter in the LaTeX", "check_latex_tag_lt"]),
    ("number-variable-in-math",
     "A variable that holds a number is shown through a math expression, never as plain-text "
     "@Variable -- prose and screen-reader captions included; lookup-table cells are exempt "
     "(Elite, 6.3.CQ3, 2026-11-22)",
     ["but sits in", "check_text_variable_number"]),
    # --- Added 2026-12-05 (finish walk 7.2/9.2, R4): written rules with no registry entry.
    ("c10-length",
     "A wrong choice's explanation, everything before the closer, is at most 120 rendered characters: "
     "one 'Remember that X, not Y.' sentence (TCR C10, clarified 2026-12-05). It covers every step and "
     "Step-By-Step sub-step, multiple-choice wrong choices and free-response wrong answers alike, and a "
     "centred formula after the sentence counts (W12) (Hala 2026-12-05, BEG4 Ch5 walk CT1)",
     ["rule C10 length"]),
    ("bulk-upload-required-settings",
     "Every free-response step sets DecimalAccuracy and ShowPreviousStepAnswer in its own metadata; "
     "make_bulk.js refuses a file without them (2026-11-06; checked by the validator, Hala 2026-12-05, "
     "BEG4 Ch5 walk CT2)",
     ["make_bulk.js refuses the file"]),
    ("wrong-choice-true-reason",
     "A wrong choice with the right conclusion stays when its stated reason is false (24a1601a, the "
     "'..., and why?' ruling) and is replaced when its conclusion and reason are both true (Hala "
     "2026-12-05, BEG4 Ch5 walk CD1; reviewer check, adversary lane)",
     ["conclusion and its reason are both true"]),
    ("two-route-twins",
     "When the table and technology routes are both accepted, every listed mistake is stored from both "
     "routes with the same feedback, also when both routes give the same key (tech-answers, 2026-11-16; "
     "9.2.RD1 v6/v8, 2026-12-05). SUPERSEDED IN PART (Hala 2026-12-09, confirmed 2026-12-11, 9.2 walk R3): "
     "when the routes' wrong-answer values differ in only a few versions, drop those versions and the copy; when "
     "many differ, remove the technology copy and name the mistake in the general error explanation",
     ["gets only the general feedback"]),
    ("card-label-not-into-value",
     "In every technology card a field label never runs straight into its value: 'Mean is 216', "
     "'Value 1 is 7 and Value 2 is 9' (Elite, 6.3.CQ6/CQ7, 2026-11-23)",
     ["runs into its value", "check_card_label_value"]),
    ("split-function-one-arg-spoken",
     "A function name in pieces (inv + Norm) with one argument holds '(' in the name's text with "
     "aria-label '... open paren' and ')' labelled 'close paren'; otherwise Learn reads 'times' "
     "(Elite, 6.4.RD4, 2026-11-23)",
     ["function name in pieces", "check_split_function_name"]),
    ("function-mrow-paren-spoken",
     "A function name followed by an opening <mrow> holding '(' takes <mo>&#x2061;</mo> between them; "
     "Learn read 'NORM dot DIST times open paren' (7.3.RD1/RD2, Learn walk 2026-11-23)",
     ["followed by a group that opens", "check_function_mrow_paren"]),
    ("function-speech-not-times",
     "No function name reads 'times open paren' in Learn's speech engine; <mo>&#x2061;</mo> after the name "
     "(Learn read 'q norm times open paren', 8.1.RD1, Ch8 walk 2026-11-23)",
     ["times open paren' -- put", "check_function_speech"]),
    ("expression-four-digit-no-comma",
     "A number under 10,000 takes no comma inside an expression either ('6{,}010' shows '6,010'; Elite 2.2.RD2, "
     "Ch4 walk 2026-11-23)",
     ["comma separator, in an expression too", "check_expression_four_digit_comma"]),
    ("sronly-class-only",
     "An sr-only element uses class=\"sr-only\" alone, no inline style (Elite, 6.4.CQ5; Hala chose "
     "class-only 2026-11-23)",
     ["sr-only element also carries an inline style", "check_sronly_no_inline_style"]),
    ("variable-manager-clean",
     "The variable manager has no empty, repeated or unused columns; a column named only by "
     "expressions nothing shows is unused (Elite, 6.4.CQ5/RD2/RD4-RD6, 2026-11-23)",
     ["empty column", "repeats column", "not used anywhere the student sees", "check_variable_columns"]),

    # --- Added 2026-11-19 (BEG4 Elite notes of 2026-11-19). Five were rules already that no check
    # could see (hint symbols, card function split, header paraphrase, <br /><br />&nbsp;, legend);
    # five are new (Step-By-Step answers, description in a no-wrap row, invisible shading, caption
    # centred, normal-curve description model).
    ("hint-formula-symbols",
     "A hint that shows a formula says what each letter stands for, right after it (Elite, "
     "5.3.TB11-16, 2026-11-19; hint-gives-solution-formula)",
     ["never says what its letters stand for", "check_hint_formula_symbols"]),
    ("sbs-last-accepts-main",
     "The last Step-By-Step step accepts every value the main screen credits at 100% (table and "
     "technology) (Elite, 6.2.CQ2, 2026-11-19)",
     ["main screen credits at 100%", "check_sbs_last_accepts_main"]),
    ("card-function-one-expression",
     "In a technology card a function and its arguments are one expression (=NORM.S.DIST(z, TRUE)), "
     "never code text followed by an argument expression (Elite, 6.2.RD1, 2026-11-19)",
     ["write the function and its arguments as one expression", "check_card_function_one_expression"]),
    ("header-paraphrase-question-only",
     "The tutor header's opening line paraphrases the question only; it does not repeat a "
     "probability the setup below gives (Elite, 6.5.CQ3/CQ4, 2026-11-19)",
     ["paraphrase the question only", "check_header_paraphrase_repeats"]),
    ("no-double-break-nbsp",
     "'<br /><br />&nbsp;' before a centred block renders two blank lines; the lead is "
     "'<br />&nbsp;' (Elite, 6.5.CQ7/RD2/RD3, 2026-11-19)",
     ["before a <div> -- two blank lines", "check_double_break_nbsp"]),
    ("sr-desc-wraps",
     "A figure description inside a white-space:nowrap row carries white-space:normal (Elite, "
     "6.2.CQ2, 2026-11-19)",
     ["white-space:nowrap row", "check_sr_desc_in_nowrap"]),
    ("shaded-region-visible",
     "A shaded region too thin to see is outlined and pointed to by an arrow with its value "
     "(Elite, 6.2.CQ9, 2026-11-19)",
     ["the shaded region cannot be seen", "check_shaded_region_visible"]),
    ("legend-clear-of-lines",
     "A figure legend never crosses a line of the plot; below the axis when top-right does not "
     "fit (Elite, 6.5.CQ2_compare, 2026-11-19)",
     ["legend crosses a dashed line", "check_legend_clear_of_lines"]),
    ("caption-centered",
     "A visible table caption is centred above the table: <caption style=\"text-align:center\"> "
     "(Elite, 6.5.RD2/RD3, 2026-11-19)",
     ["visible table caption is not centred", "check_caption_centered"]),
    ("normal-figure-description",
     "A normal-curve description gives shape, axis, mean and standard deviation, labeled values, "
     "dashed mean line, marker, and what is shaded with its colour (Elite, 6.2.RD1, 2026-11-19). "
     "Checked on x-axis curves (a z-axis curve's standard deviation is 1)",
     ["never give the standard deviation", "check_normal_figure_description"]),

    # --- Added 2026-11-18 (BEG4 Ch5-6 Elite notes and the close review of passed questions).
    ("mathml-cell-raw-lt",
     "A cell inserted into MathML never holds a raw '<'; store '&lt;' (6.5.CQ1a/b, 2026-11-18)",
     ["holds a raw '<'", "check_mathml_cell_raw_lt"]),
    ("mtext-cell-no-latex",
     "A cell shown through <mtext> holds no LaTeX command; a sign goes in <mo> as &gt; / &lt; / = "
     "(5.2.CQ1_elite printed '\\gt' in 30 versions, 2026-11-18)",
     ["holds a LaTeX command", "check_mtext_cell_latex"]),
    ("one-before-plural",
     "A per-version number that is 1 in some version is not followed by a fixed plural unit "
     "(1 hour, 1 success; Elite 5.3.TB7-10, review 6.3.CQ6, 2026-11-18)",
     ["followed by the plural", "check_one_before_plural"]),
    ("card-field-is",
     "In a technology card each field is linked to its value with 'is' (Elite, 5.3 technology "
     "notes, 2026-11-18)",
     # keyword moved with the message (2026-11-19): it now reads "does not link a field to its value"
     ["sets a field 'to' its value", "does not link a field to its value", "check_card_field_is"]),
    ("card-scope-part-asks",
     "A technology card shows only what its part asks: a test-statistic part gives no critical value, "
     "p-value or P-value/Rejection Region method (Hala 2026-12-08, BEG4 Ch11)",
     ["but the part asks only for the test statistic", "check_card_scope"]),
    ("figure-shading-described",
     "A figure's description says exactly what is shaded (left tail, right tail, or between the "
     "mean and the marker) (review 6.2.CQ4/CQ5/CQ7, 6.2.RD1, 2026-11-18)",
     ["tail is shaded", "check_figure_shading_description"]),

    # --- Added 2026-11-09 (TH8 10.6): a formula column header and a solution sentence were
    # typed as an HTML twin; the residual-maths WARN listed it and was waved through.
    ("formula-not-html-twin",
     "A maths formula (a variable and an operator) is an Expression Builder expression in "
     "prose, answer choices and table headers; its aria-hidden/sr-only HTML twin is an error "
     "(TH8 10.6, 2026-11-09)",
     ["formula typed as HTML", "check_formula_twin"]),

    # --- Added 2026-11-06 from the 5.2 Elite review (5.2.CQ6/CQ7/CQ8/CQ10, 5.3.RD2/RD3,
    # 5.4.CQ7). Two were existing rules the files broke unchecked; three are new.
    ("r-header-spoken",
     "An R card header carries the function name read in parts (d binom, p pois); Chapter 5 "
     "shipped 16 bare headers two months after the 6.3.CQ4 rule (Elite, 5.2.CQ10, 2026-11-06)",
     ["R card header names", "check_r_header_spoken"]),
    ("one-minus-one-expression",
     "'1 - function(...)' in a technology card is ONE expression, the function name in an "
     "aria-label mrow; never an expression of '1-' then the name as HTML (Elite, 5.2.CQ7/CQ8, "
     "2026-11-06)",
     ["of a technology formula", "check_one_minus_split"]),
    ("fr-closer-names-quantity",
     "A free-response Solution closes by naming the quantity asked, never 'Therefore, the "
     "correct answer is' (ruling 2026-09-28; Elite again on 5.2.CQ6/CQ7/CQ8, 2026-11-06)",
     ["closes with the multiple-choice phrase", "check_fr_closer_names_quantity"]),
    ("gee-one-structure",
     "A free-response GEE uses one structure: for one formula, the definition, the formula centred "
     "and what each variable is; otherwise the list of mistakes. Never a list beside a centred "
     "formula or a 'Remember that' rule (Elite, 4.6.TB6 and six more, 2026-11-10; replaces "
     "gee-list-names-rule, 2026-11-06, which asked for the mixed shape)",
     ["mixes a list of mistakes", "check_gee_one_structure"]),
    ("answer-decimals-stored",
     "When the stem says 'Round your answer to N decimal places', every answer and distractor is "
     "stored with N places, trailing zeros included (10.00), 'if necessary' or not (Elite, "
     "5.2.CQ6, 2026-11-06). ADVISORY: grading is unaffected",
     ["trailing zeros included", "check_answer_decimals_stored"]),
    ("decision-cutoff-in-stem",
     "A judgment step whose answer turns on a cutoff ('safe to ignore', 'a good chance', "
     "'unlikely') states the cutoff in the stem and every opener; the Solution runs rule, earlier "
     "value, centred comparison, conclusion (Hala, 5.2.CQ8, 2026-11-06). NOT ENFORCED: needs a "
     "reader",
     ["states the cutoff in the stem"]),

    # --- Added 2026-11-04 from the 4.1 / 4.4 / 4.5 Elite review: two fixes that
    # were in the JSON but never reached the student's screen, one missed file,
    # and one layout note.
    ("figure-box-width",
     "A titled figure box (inline-block with a max-width) that holds a width:100% SVG sets "
     "width:100% itself; without it the portal shrinks the figure to the title bar and labels "
     "become unreadable (Elite, 4.1.CQ6/CQ7, 2026-11-04)",
     ["figure box"]),
    ("sbs-mc-settings",
     "A Step-By-Step multiple-choice sub-step carries the full settings block with "
     "ShowPreviousStepAnswer false (as 4.4.TB8); empty metadata after a free-response sub-step "
     "had the screen reader read that answer before every choice (Elite, 4.5.TB35-TB40, "
     "2026-11-04). WARN until Elite confirms",
     ["multiple-choice sub-step"]),
    ("complement-notation",
     "The complement is A^{\\complement} (A∁), read 'A complement' in the student portal; the "
     "intent=\"complement:postfix\" markup and spoken twins are retired (author 2026-11-03; "
     "4.4.TB3 missed, Elite 2026-11-04)",
     ["complement:postfix"]),
    ("fr-answer-mathml",
     "A free-response answer whose value is LaTeX with structure (a fraction, power or root) "
     "carries its MathML in textBoxes[].mathml with frPattern multipleAnswers; the writer sends "
     "none and the save fails with 400 'Answer Text Box MathML is required' (4.3.CQ1, 2026-11-04)",
     ["Text Box MathML is required", "check_fr_answer_mathml"]),
    ("ee-formula-centered",
     "A formula in an error explanation goes on its own centered line, as in the Solution, not "
     "at the end of the sentence (Elite, 4.1.CQ7/RD1, 2026-11-04; 4.6.RD1, 2026-11-05)",
     ["own centered line"]),

    # --- Added 2026-10-25 by the author, while rebuilding BEG 3e 3.2 case 23: the
    # live question asked for the CV of two unnamed data sets, some shaped like test
    # and IQ scores, and nothing said an interval variable was not allowed.
    # Author 2026-09-25, restated 2026-10-24; broken in BEG3 3.2 cases 2-4 because no
    # check read it (found 2026-10-25).
    ("static-text-in-iteration-table",
     "The iteration table holds only what varies (a word, phrase or number); text that is the same in every "
     "version stays in the question, with only the changing part as a variable (author, 2026-10-25). "
     "A column whose every cell is one whole figure (an <svg> or a QB graph) is exempt (author, 2026-10-28)",
     ["static text in the iteration table"]),
    ("hint-or-sbs",
     "A step has either a hint or a Step-By-Step, never both; never add a hint to a step with a Step-By-Step",
     ["a hint or a Step-By-Step, never both"]),
    ("cv-ratio-data",
     "The coefficient of variation needs ratio data: every data set in a question that computes "
     "a CV is a named ratio variable (prices, counts, weights, times) in every version; never "
     "temperatures in degrees F or C, calendar years, IQ or other standardized scores, z-scores, "
     "pH, ratings, or data with a negative value",
     ["needs ratio data"]),
    # BEG authors added to the BEG text (2026-10-25): CV should not be used when the
    # mean is close to zero, because a very small mean inflates the CV.
    ("cv-mean-near-zero",
     "The coefficient of variation is not used when the mean is close to zero: a very small mean "
     "inflates the CV to an uninformative value; a keyed CV above 100% is the warning sign",
     ["the mean is close to zero"]),
    ("empirical-rule-conditions",
     "The empirical rule needs a bell-shaped distribution: the stem says so in every version, the values "
     "asked about are 1, 2 or 3 standard deviations from the mean, the solution says 'approximately', and "
     "the values 3 standard deviations out are possible values of the variable",
     ["empirical rule needs a bell-shaped", "gives approximate percentages"]),
    ("chebyshev-minimum",
     "Chebyshev's Theorem gives a minimum for any shape: k is greater than 1 and the question asks for a "
     "minimum ('at least'), never an exact or approximate percentage",
     ["Chebyshev's Theorem gives a minimum"]),

    # --- Added 2026-10-19 from DIS 4e 16.1.12 (BEG3 10.5 case 46): two save
    # blockers that recurred daily, a Solution formula with the wrong column in
    # all 50 iterations, and a later part computing with a rounded answer.
    ("expression-mathml-required",
     "Every expression carries its MathML; an empty mathml fails the save with 400 'Expression "
     "MathML is required' (one per empty expression, numbered by array position)",
     ["Expression MathML is required"]),
    ("graph-metadata-string",
     "StartingGraph and StartingDesmosGraph in any step or Step-By-Step metadata are strings or "
     "absent, never QB's in-memory object (400 'Unexpected character encountered while parsing "
     "value'); writer v2.11.53 and collector v4.35 drop them",
     ["is an object, not a string"]),
    ("solution-arithmetic",
     "Each line of a tutor calculation evaluates to the next with the values it shows, in every "
     "iteration; a line fed from the wrong column (16.1.12: mean / 13 shown equal to the variance) "
     "is an error even when the key is right",
     ["does not evaluate to the next"]),
    ("full-precision-later-part",
     "A part that computes with an earlier part's answer uses a full-precision column for it, its "
     "key comes from that value, and its question says 'Use full precision, or at least six decimal "
     "places, in your calculations, not the rounded answer from the previous part.'; the earlier "
     "part keeps its own rounding",
     ["not the rounded answer from the previous part"]),

    # --- Added 2026-09-18 from the lesson 3.2 review (CQ2-CQ8, RD1, TB39,
    # TB40). Ten review notes; three already had a rule behind them. The rest
    # had nothing, and every one shipped through a gate reporting "0 errors,
    # ready to load" -- the same shape as the 2.1 entry above. The CO/MA
    # finding is NOT here: acronym-spoken-letters already owned it and was
    # widened instead, because a second entry for one rule is failure mode (1).
    ("question-trailing-spacing",
     "Nothing follows the question, so nothing needs spacing after it. A trailing break RUN, "
     "or a trailing &nbsp;, on questionStatement / questionHeader / questionTemplate is the "
     "defect; a single <br /> is the house form after the Copy Data div. DISTINCT from "
     "gee-header-nbsp, which is the one place the spacer belongs",
     ["trailing spacing after the question"]),
    ("tutor-header-comma",
     "The tutor header connector takes a comma: 'You were asked to <ask>, for the following "
     "information/data/graph.' It separates what the learner was asked to determine from the "
     "information given to answer it. The connector itself was already house ('for the "
     "following', never 'given the following'); the comma was in no document",
     # Keyword kept punctuation-free on purpose: the doc and the rubric set
     # `for the following` in backticks, so a keyword carrying quote marks
     # matched the check and neither document.
     ["comma before"]),
    ("list-lead-spacer",
     "<br />&nbsp; before a list, exactly as before a panel div. div-spacing has said this for "
     "<div> since 2026-08-11 and list-break-spacing covers only what FOLLOWS a list, so the "
     "lead-in was the uncovered half. SEP (with newlines) legitimately precedes a list that "
     "opens a body and is not this defect",
     ["spacer before a list"]),
    ("mc-closer-quoted",
     "Once a multiple-choice Solution carries a closer, the option is quoted VERBATIM so the "
     "student can match it against the choice on screen: Therefore, the correct answer is "
     "&ldquo;<option>&rdquo; -- WITH the colon after 'is' (settled 2026-10-14, matching Elite's "
     "3.2.CQ8 and 4.1 notes; this retires the no-colon rulings of 2026-09-16 and 2026-09-28). ADVISORY (NOTE) like its parent solution-closer -- that one is "
     "about WHETHER to carry a closer, this is about its shape once there is one. A select-all step with "
     "several correct choices closes in the plural: Therefore, the correct answers are: &ldquo;A&rdquo; and "
     "&ldquo;B&rdquo; (9.2 walk R6, Hala 2026-12-11)",
     ["closing statement quotes the option"]),
    ("expr-variable-chip",
     "An expression's LaTeX value references a variable as the Variable Manager chip "
     "\\variable[NAME][COL], never a hand-typed @Variable.NAME[COL]: typed text is not linked, "
     "and the Variable Manager does not open on it (Elite, 4.1.CQ7/RD1/RD2, 2026-10-05). The "
     "mathml side keeps <mn>@Variable.NAME[COL]</mn>",
     ["value types the variable as text", "link variables through the variable manager"]),
    ("rounding-instruction",
     "The answer-precision instruction is 'Round your answer to N decimal places.', never "
     "'Express your answer as a decimal.' (Elite, 4.1.CQ7/RD1/RD2, 2026-10-05). The 2.1 'Round "
     "up' wording still applies where the Solution rounds up",
     ["express your answer as a decimal"]),
    ("outcome-sequence-spoken",
     "An outcome made of several results (HHH, HHT) is read letter by letter in screen-reader "
     "text, 'H H T', to match the figure -- never 'heads, heads, tails' (Elite, 4.1.CQ6, "
     "2026-10-05)",
     ["outcome sequence"]),
    ("rule-first-tutor",
     "When the question turns on a definition or rule (sample space, classical probability), "
     "the Hint opens with it and the Solution runs Concept/Rule -> Apply -> Calculate/Reason -> "
     "Conclude. The Hint still gives nothing away. A Solution that shows a figure does not narrate "
     "how to build it (Elite, 4.1.CQ6/CQ7/RD1, 2026-10-05). NOT ENFORCED: needs a reader",
     ["concept/rule"]),
    ("prefix-equals",
     "A free-response answer box whose prefix names the quantity ends in an equal sign: "
     "'P(E or F) =', not 'P(E or F)' (Elite, 4.2.CQ3/CQ4, 2026-10-06)",
     ["answer-box prefix"]),
    ("block-to-block-gap",
     "Between two blocks (a centred calculation, a panel, a figure), the gap is ONE <br /> after the "
     "</div>; '</div><br />&nbsp;<div' renders two blank lines (Elite, 4.2.CQ3, 2026-10-06). NOTE, "
     "advisory, so the back catalogue does not trip the ratchet",
     ["block-to-block gap", "between two blocks"]),
    ("choices-distinguishable",
     "Misconception distractors that land within two units of the last decimal place of the correct value (two events sharing one "
     "card: 0.31 / 0.33 / 0.35) read as near-duplicates. Pick versions whose misconception values "
     "differ by at least 0.04 instead of inventing new distractors (Elite, 4.2.CQ3, 2026-10-06). "
     "NOT ENFORCED",
     ["answer choices must be distinguishable"]),
    # --- Added 2026-10-07 from Elite's 4.2.CQ11 notes (pasted onto CQ4-CQ10).
    # The 'state the earlier value' finding is NOT a new entry: it is
    # solution-references-previous-part, widened below and now WARN-enforced
    # (a second entry for one rule is failure mode 1). It was BROKEN by applying
    # the 2026-10-06 inequality note, which SKILL.md now amends.
    ("part-capitalized",
     "A back-reference to another part is capitalized Part N ('Part 1'), never 'part 1', in "
     "every field a student reads (Elite, 4.2.CQ11, 2026-10-07)",
     ["capitalized Part N"]),
    ("no-repeat-restated-sentence",
     "The Solution body does not repeat a sentence from the restated scenario (a decision rule "
     "already in the setup); it opens with what is new (4.2.CQ4-CQ10, 2026-10-07). NOT "
     "ENFORCED: needs a reader",
     ["a sentence from the restated scenario"]),
    ("hint-solution-same-words",
     "The Hint and Solution use the same words for the same quantity ('the total number of "
     "patients' in both), and a scenario verb is not swapped in a later part (Elite, 4.2.CQ11, "
     "2026-10-07). NOT ENFORCED: needs a reader",
     ["same words for the same quantity"]),
    ("hidden-description-preview",
     "A reviewer report that a figure's hidden description shows on screen is checked in the "
     "student preview first: QB's editor prints each version's raw cell, so it shows there and "
     "nowhere a student looks (4.2.CQ11, 2026-10-07). Review procedure, not a markup rule",
     ["student preview first"]),
    ("mc-gee-short-fallback",
     "On an MC step where EVERY incorrect option carries its own Error Explanation, the "
     "General Error Explanation body redirects and does not explain. TWO sentences are "
     "approved and a check may not demand one: §1's MC filler (SME 2026-08-05, scoped EXEMPT "
     "in the rubric 2026-08-24) and Elite's 'You may want to check your work and try again.' "
     "(3.2.TB40). The defect is a body that explains, not whichever of the two is used",
     ["general error explanation is the short fallback"]),
    ("abbrev-minorm",
     "Short forms set as maths go through \\minorm{} -- SD, CV, IQR, MAD -- the same way "
     "\\miitalic{df} carries degrees of freedom, so they are formatted and highlighted as the "
     "maths they are rather than typed as two capital letters in a sentence",
     ["short form goes through"]),
    ("subscript-label-size",
     "A word subscript carrying a VARIABLE placeholder renders at full size in <mtext>: "
     "MathJax applies scriptlevel to <mi> and not to a text token substituted after the row is "
     "sized, so the MathML subscript matched the body text while the HTML <sub> beside it "
     'shrank. Write <mi mathvariant="normal">. NOT \\text{SAT} from the Builder, which sizes '
     "correctly -- matching that flagged seven correct expressions in 3.3.RD1",
     ["word subscript renders at full size"]),
    ("thousands-separator",
     "A DISPLAY number over 9,999 carries a comma separator; the house form is 10{,}000. Two "
     "carve-outs measured on the bank, not reasoned: a value a grader compares against, or one "
     "shown as the number a TECHNOLOGY displays, stays bare; and a plain-comma cell pairs with "
     "<mn> (33 columns in BEG4) while the braced form pairs with <mtext> (14) -- two dialects, "
     "and value/mathml may not be split across them, which check_value_mathml_refs_agree "
     "rejects outright. ADVISORY: telling a display column from a tool-output column reads prose",
     ["number over 9,999"]),
    ("signed-number-token",
     "A sign INSIDE the number token is read 'minus 1 period 71'. The expression-side rules "
     "have said this since 2026-08-26; what had no check was hand-written MathML in a VARIABLE "
     "CELL, where 3.2.RD1's squared-deviation tables carried <mn>-1.71</mn> in every row. The "
     "sign is its own <mo> inside a braced ORD row",
     ["inside the number token"]),
    ("ordinal-spoken",
     "An ordinal stays plain HTML per the Expression Builder exception AND still takes §0's "
     "spoken twin. Two rules that look like one, which is why the second went unwritten: a "
     "numeric ordinal reads as the word ('fourth'), a VARIABLE one as 'i superscript t h'",
     ["ordinal takes a spoken form"]),
    ("runtogether-spoken",
     "stdev and stdevp take the sr-only twin, spoken 'S T dev' / 'S T dev p'. The split that "
     "repairs poissoncdf does not apply -- the pieces are not separate morphemes -- so the "
     "run-together debt the dotted-name rule parks is discharged with a twin here. Extended "
     "2026-09-29 (Elite, 3.2.RD1): a twin speaks every symbol the visible half shows, so "
     "stdev() is 'S T dev, open parenthesis, close parenthesis'",
     ["S T dev", "drops the parentheses"]),
    # --- Added 2026-09-29 from the Elite notes on 2.2.RD2, 3.2.CQ8 and 3.2.RD1.
    # list-order-type has no check: whether a list's items form a sequence is
    # read from their meaning, not their markup. Accepted as NONE in
    # RULE_BASELINE.json explicitly, with the reviewer item (19l) carrying it.
    ("list-order-type",
     "A list whose items have no sequence (definitions, options, causes) is an unordered "
     "list, <ul>; a sequence (technology steps, the steps of a method) is <ol>. OVERRULED "
     "inside a General Error Explanation, whose points stay <ol> by Elite's own standard "
     "(2.1.RD2, 2026-09-24). Elite, 2.2.RD2 hint, 2026-09-29",
     ["unordered list"]),
    ("parallel-calc-table",
     "Two calculations with the same steps (the lower and upper endpoint of an interval) go "
     "side by side in a two-column data-table under one lead-in, the way the book prints "
     "them, not as two stacked centred expressions under two lead-ins. Overrules 'separate "
     "expressions each get their own sentence' for that case. Elite, 3.2.CQ8, 2026-09-29",
     ["side by side in a two-column table"]),
    ("tech-list-name",
     "No one-letter list name in a technology step: sd(a) / a <- c(...) was reported as not "
     "heard clearly. Name the list for what it holds (denver, boston). x and y pass (Elite's "
     "own 3.2.CQ1); other letters are unruled, so the check fires on a and b only. Elite, "
     "3.2.RD1, 2026-09-29",
     ["one-letter list name"]),
    # --- Added 2026-09-09 from the 2.1.RD1 / 2.1.RD2 review. Every one of these
    # defects shipped through a gate that reported "0 errors, ready to load":
    # the raw <math> was a WARNING nobody reads, and the interval, the suffix and
    # the missing full stop had no check at all. The first one is worse than a
    # gap -- EXPRESSION_BUILDER_RULE actively told authors to write it. That is
    # failure mode (1) and (3) in this file's header, in one question.
    ("table-cell-expression",
     "Every numeric cell of a DATA table is an @Expression reference, static questions "
     "included. A table BAKED into a variable column is the exception and keeps the "
     "rendered MathML -- the old doc stated that one case as if it covered them all, "
     "which read as permission to type <math> into any table",
     ["data-table cell", "data-tables are not exempt"]),
    ("interval-bounds-built",
     "An interval is two expression references and a text dash. The 2026-09-03 audit only "
     "looked at variable-cell intervals; one typed into the table as a plain-text twin is "
     "the same defect and was invisible to it",
     ["interval bound", "an interval is two expressions"]),
    ("unit-suffix-built",
     "A UNIT in an answer box's prefix/suffix goes through the Expression Builder -- "
     "\\percent, not a typed '%'. Spacers and punctuation stay plain text",
     ["answer-box affix", "answer-box suffix"]),
    ("solution-full-stop",
     "A Solution ends with a full stop, never a blank, a bare value or an unpunctuated "
     "quote. DISTINCT from solution-closer, which is about whether to write a 'Therefore' "
     "closer at all and stays an editorial call. A check must resolve @Expression / "
     "@Variable refs first or it is 87% false positives",
     ["end with a full stop"]),
    ("static-question-variables",
     "A static question has an EMPTY Variable Manager -- a question is not dynamic because "
     "leftovers are listed there. DOCUMENTED-ONLY on purpose: the leftovers live in QB and "
     "the JSON cannot see them, so this is a post-save check, not a validator rule",
     ["empty variable manager"]),
    # --- Added 2026-09-02. Four of these are DOCUMENTED-ONLY on purpose: they
    # are judgment calls a validator cannot make (which step derives a value,
    # whether a reviewer's removal was deliberate). Registering them unenforced
    # is the honest state and is what the coverage table exists to show --
    # better than the §"why rules don't stick" failure mode of a rule that
    # lives only in a review thread.
    ("figure-at-deriving-step",
     "A Solution figure labelled with a DERIVED value sits at the step that derives it, "
     "never under Step 1 'Picture the distribution' where it pre-empts the working",
     ["derives it", "picture the distribution"]),
    ("math-in-svg-wrapped",
     "A bare <math> inside an <svg> draws nothing; wrapped as foreignObject -> XHTML div "
     "-> math it renders (verified in QB 2026-09-02). Judge each <math>, not the whole <svg>",
     ["foreignobject", "mathml numerals"]),
    ("figure-numbers-math",
     "The numbers drawn on a figure are Math: <foreignObject> -> XHTML div -> <math>, never plain "
     "<text>; words, the axis name and a lone year stay text (Elite 6.2/6.4 2026-08/09, 7.1.CQ8 "
     "2026-12-03; default since 2026-12-03). Fixer: svg_math_labels.py",
     ["drawn as plain text on a figure", "figure-numbers-math"]),
    ("table-highlight-single-lookup",
     "When Step 2 names ONE area, exactly one table row is highlighted -- table_highlight() "
     "defaults to both_tails=True and lights the mirror, whose cell holds 1-area",
     ["both_tails", "mirror row"]),
    # NB the keyword is deliberately NOT "hint only": that phrase also appears in
    # the ERROR "the Solution's technology sentence is PLAIN TEXT -- the link
    # belongs in the hint only", which is a DIFFERENT rule (if a Solution carries
    # the sentence it must be unlinked). Matching it reported this rule as
    # ERROR-enforced when nothing enforces it -- the false reassurance this file
    # exists to prevent. (2026-09-02.)
    ("tech-sentence-hint-only",
     "The 'You may also use technology' sentence goes linked in the hint (when the step has a "
     "hint; a Step-By-Step step has none) and plain in the Solution before the block (author, 2026-10-24)",
     ["in BOTH"]),
    # Added 2026-09-03 with the SME decision (W1 + T1). DOCUMENTED-ONLY on
    # purpose: the string ships from three generators — the Function Finder, the
    # OT learn-screen widget and the QB tech block — and the validator sees only
    # the third. A check here would pass a question whose OT panel is wrong and
    # report as coverage, which is the false reassurance this file exists to
    # prevent. Registered unenforced until one constant feeds all three.
    ("hawkes-availability-note",
     "The Hawkes card carries the availability note -- Hawkes ships with BEG4 only and a "
     "BEG4 instructor can hide it, while the 9-tool widget runs in BEG4, DBS and CLC. "
     "Approved string, slate tint, QB-only border, Hawkes last and never default-open",
     ["available in select courses", "hawkes tool availability note"]),
    # --- Added 2026-09-11 from the 2.2 Elite round (2.1.TB28, 2.2.RD1/RD2/
    # TB1-2/TB3/TB4). The dash rule is enforced; the other two are
    # DOCUMENTED-ONLY on purpose. Whether an option is a sentence or a noun
    # phrase is a prose judgment -- Elite asked for the period on TB3/TB4 and
    # passed RD1's "A pie chart" in the same round -- and the SVG one is an
    # unconfirmed diagnosis, which is exactly the thing this file exists to stop
    # being recorded as settled.
    ("dash-spacing-closed-up",
     "An en or em dash is set CLOSED UP -- no space either side, in a Solution body, a "
     "tutor header, an EE or a per-iteration variable cell. Text baked into an SVG label "
     "is exempt. Note the prose variable columns: _iter_text_fields yields only the cells "
     "carrying a table, an SVG or a highlight style, so a check that relies on it is blind "
     "to exactly the columns most of the debt lives in",
     ["set closed up", "spaced en/em dash"]),
    ("option-terminal-punctuation",
     "A CLAUSE-style option takes a terminal period; a short noun phrase does not. Where "
     "the options are variable-driven the period goes in the VARIABLE CELLS, and the "
     "Solution's closer then quotes the option verbatim so the answer's own period closes "
     "the sentence rather than stacking a second one outside the quotes",
     ["clause-style option", "terminal period"]),
    ("svg-font-size-inline",
     "CONFIRMED 2026-09-16 (2.2.TB7 student-view screenshot; the same portal override "
     "reproduced 2.4.TB19 and 2.4.TB21): a font-size PRESENTATION ATTRIBUTE loses to the "
     "portal stylesheet, so labels render larger than drawn and collide. Every text node "
     "carries an inline style as well, with room left for the label. Whether the portal "
     "keeps the inline style is not yet seen on a re-uploaded figure -- fix per question, "
     "do not sweep",
     ["presentation attribute", "attribute-only sizing"]),
    # --- Added 2026-09-16 from the second 2.2 review round (2.2.TB5/TB7/TB9-10,
    # 2.3.RD1, 2.4.RD1/TB19/TB21). All DOCUMENTED-ONLY: each is a judgment about
    # prose or about which cell a sentence lives in, and the one mechanical case
    # (the ask repeated through a variable) extends an existing check instead.
    ("review-note-find-by-content",
     "A review note's lesson number can be wrong -- three notes filed under 2.2 belonged to "
     "2.4. Find the question by a phrase the note quotes before editing anything",
     ["find the question by its content"]),
    ("ee-static-footer-not-in-variable",
     "The 'You may want to check your work and try again.' footer is static text in the "
     "answer's Error Explanation; a variable cell holds only the 'Remember that' sentence",
     ["never inside a variable cell"]),
    ("ee-no-pointing-at-other-option",
     "An Error Explanation says why the chosen option falls short without naming or "
     "comparing it to another answer choice",
     ["never points at another answer choice"]),
    ("hint-question-specific-solution-follows",
     "RETIRED 2026-12-05 (Hala, 9.2 walk): the Hint no longer turns the concept into steps for "
     "THIS question. The BINDING 'Hint and Step-By-Step levels' rule (2026-11-20) wins: the Hint "
     "body teaches in general form only, the Step-By-Step applies it. What still holds: the "
     "Solution walks the method in the order the Hint names it",
     ["the solution follows the hint"]),
    ("solution-references-previous-part",
     "A Solution that uses a value from an earlier part says so: 'From Part 1, we know "
     "that ...'. It states the earlier part's value BEFORE using it -- 'From Part 1, "
     "P(E or F) = 0.65.' then the inequality; the number never first appears inside a "
     "comparison (widened 2026-10-07, Elite, 4.2.CQ11)",
     ["from part 1, we know", "states the earlier part's value"]),
    # Added 2026-09-17 from the 2.4.TB27 review (Elite).
    ("select-all-one-gee",
     "A select-all (Checkbox) MC step has NO per-answer EEs; one General Error Explanation "
     "with a full body addresses the common mistakes across the incorrect choices, and the "
     "Solution takes each choice in turn before concluding",
     ["select-all step"]),
    ("gee-list-numbered-capitalized",
     "A General Error Explanation list is numbered (<ol>), each point capitalized, under "
     "the house opener 'You may have made a mistake in one of the following:'. EXCEPTION (9.2 walk R1, "
     "Hala 2026-12-11): a select-all (Checkbox) step's one GEE opens with Elite's 'It appears you made a "
     "mistake in one or more of the following areas:' (EE_GEE_SBS_RULES, Select-all step; Elite 2.4.TB27). CORRECTED "
     "2026-09-18: this entry used to quote 'It appears you made a mistake in one or more of "
     "the following areas:' -- the exact phrase ee-gee-wording bans at ERROR level and the "
     "review rubric has listed as out of standard since 2026-08-12. One rule prescribed what "
     "another blocked, which is failure mode (1) in this file's header, inside this file",
     ["numbered points (`<ol>`)"]),
    ("single-value-variable",
     "A variable holding a single value is typed into the Expression Builder instead; the "
     "variable is deleted. SCOPED 2026-09-18: NOT a column whose cells hold a whole baked "
     "TABLE. 3.3.TB6's two constant columns carry the data table itself, and typing them in "
     "moved 52 hand-written <math> cells out of the variable channel into six authored "
     "fields, where table-cell-expression fails them",
     ["a variable holding a single value"]),
    ("acronym-spoken-letters",
     "Letters read one at a time (SQL, CO2) get a spoken twin with spaces -- 'S Q L', "
     "'C O 2' -- including an sr-only half that is itself run together. EXTENDED 2026-09-18 "
     "(3.2.RD1): the '<place>, XX' state abbreviation is the same defect and is where it "
     "actually bites -- 'Denver, CO' and 'Boston, MA' were read as words. The check is scoped "
     "to that shape on purpose; a general two-capital rule fires on CSS hex, MathML entities "
     "and every variable-column letter in the file",
     ["read one at a time get a spoken twin", "letter pair is spoken"]),
    ("single-letter-variable-column-var",
     "A variable column whose cells are single letters (wedge labels) is wrapped as "
     "<var>@Variable...</var> wherever it is referenced; the var checks cannot see it",
     ["column that holds single letters"]),
    ("proofed-question-outranks-doc",
     "On a question that has already been reviewed the FILE is the standard and these docs "
     "are commentary: flag a discrepancy, do not act on it. Absence in a proofed file is "
     "evidence of intent, not a gap to fill",
     ["proofed question outranks", "absence in a proofed file"]),

    ("tutor-header-wording",  "Tutor header opens 'You were asked to' and names the ACTUAL question",
     ["you were asked to", "generic tutor restatement", "restate the actual"]),
    ("tutor-header-complete",  "Header is SELF-SUFFICIENT — the tutor screen hides the question, so it "
                               "carries the scenario, every given, the figure and the task (may paraphrase, may not lose)",
     ["header is missing", "self-sufficient", "tutor screen hides"]),
    ("single-step-no-header", "A SINGLE-step question carries no questionHeader — the scenario and "
                              "the ask live together in questionStatement, repeated verbatim in "
                              "steps[0]; questionHeader is the multi-step field",
     ["single-step question carries", "single-step question has no questionheader",
      "step 1 of 1"]),
    ("tutor-header-divider",  "Every tutor field carries exactly ONE Header/Body divider",
     ["header/body divider", "no header/body divider", "divider"]),
    # --- §1a's SHAPE half. Documented 2026-08-19, unenforced until 2026-08-27:
    # check_header_field() tests informational completeness and says so in its
    # own comment, so a setup split into two paragraphs kept every @Expression
    # reference and passed. 6.3.TB5 shipped that way in all nine tutor fields.
    ("tutor-shape-verbatim",  "§1a: the setup under the opener is questionHeader COPIED "
                              "as is — not re-typed, not re-paragraphed",
     ["tutor-shape-reworded", "tutor-shape-truncated", "tutor-shape-extra"]),
    ("tutor-shape-break",     "§1a: the opening paraphrase is followed by '<br /><br />', "
                              "then the setup",
     ["tutor-shape-no-break"]),
    ("sep-para",              "SEP_PARA (<br /><br />) is a paragraph break, never a divider",
     ["sep_para", "paragraph break"]),
    ("expr-refs-variable-only",
                              "An expression may reference a VARIABLE only — never another expression "
                              "(@Expression[N] resolves in field HTML, not inside the Builder; QB rejects the save)",
     ["not a valid expression reference", "@expression[", "text{expression}",
      "expression references an expression"]),
    ("split-reference",
                              "A reference is never cut in half by injected markup — "
                              "'@Variable.<br /><br />VAR[A]' ships a literal '@Variable.' to the student",
     ["split by injected markup", "split reference", "split_ref"]),
    ("citation-label-plain",
                              "Citation coordinates (journal year/volume/issue/page, 'Table 226.40') stay "
                              "PLAIN TEXT; a quoted statistic in the same source line is data and goes "
                              "through the Expression Builder",
     ["citation label", "citation coordinates", "journal volume", "table 226.40"]),
    ("figure-desc-from-data",
                              "A figure's alt text is derived from the DATA columns, never from the "
                              "existing description or from axis-label document order (left-tail figures "
                              "emit the boundary first)",
     ["mean and boundary swapped", "desc from document order", "figure description"]),
    ("gee-header-nbsp",       "GEE header ends with <br />&nbsp; before the divider",
     ["gee header", "&nbsp; before the divider"]),
    # Added 2026-08-24. The registry was SILENT on EE/GEE wording, so when the
    # reviewer rubric and the authoring docs disagreed there was nothing to name
    # a winner -- which is the exact failure this file exists to prevent. It cost
    # a false finding against BEG 4e 4.5.RD1/RD2/RD3 (all three step-3 GEEs) and
    # very nearly rewrote the house filler out of five questions.
    ("ee-gee-wording",        "Per-answer EEs and FR GEEs open 'Remember that…' and never carry "
                              "'The answer you submitted is incorrect.' / 'It appears you…'; the "
                              "MC-step GEE filler body IS that sentence and is EXEMPT",
     ["per-distractor ee", "safety-net sentence", "free-response general error explanation opens with"]),
    ("ee-redirect-separator", "A per-answer EE separates its closer with SEP_PARA (<br /><br />), "
                              "never the Header/Body divider — the writer turns the FIRST "
                              "<br />\\n<br />\\n into the divider, which would promote the diagnosis "
                              "into a Header. NO CHECK YET: adding one needs a bank-wide ratchet "
                              "re-bank first",
     ["redirect separator"]),
    # Added 2026-09-01 from the 6.4.RD5 review. All three were DOCUMENTED and
    # enforced by nothing -- the units rule and the <var> rule sat in
    # hawkes-qb-authoring the whole time while the SME fixed both by hand in QB.
    ("degree-unit",           "A degree unit after an expression is built in as "
                              "\\unitapplication\\unit{℉}, never typed as &deg;F prose "
                              "(§Units; ABBREV_UNIT listed letter-abbreviations only)",
     ["degree unit", "&deg;"]),
    ("var-in-answer-text",    "Single-character variables are <var> in EVERY field, answer "
                              "choices included — _iter_text_fields yielded answers[].EE "
                              "but not answers[].text, so choices were never checked (§3)",
     ["answer choices included"]),
    ("solution-closer",       "ADVISORY (NOTE, never blocks). Whether a Solution ends with "
                              "'Therefore, the correct answer is …' is an editorial judgment "
                              "call: Elite cut it from 6.2.CQ2 (2026-08-13), the 6.4.RD5 "
                              "reviewer asked for it (2026-09-01). Both readings are "
                              "defensible and no regex settles it — the author decides. "
                              "Its FORM is settled (Elite, 2.1.RD2, 2026-09-28): multiple "
                              "choice 'Therefore, the correct answer is: \"<option>\".' (colon, 2026-10-14); free "
                              "response names the quantity, no 'correct answer', no quotes",
     ["closer may read as a repeat", "author's call"]),
    ("list-markup",           "Lists use <ol>/<ul>, never &bull; or <br />-separated lines",
     ["hand-built bullet", "&bull;", "list markup"]),
    ("list-punctuation",      "List items end ';', the last ends '.' (SME 2026-08-14)",
     ["list punctuation", "items end", "semicolon"]),
    ("table-caption",         "Data table has a <caption>; summary never duplicates it",
     ["<caption>", "caption", "summary duplicates"]),
    ("table-width",           "Data table has no fixed width",
     ["fixed width", "width:"]),
    ("copy-data",             "Copy Data button: required, right-aligned, question statement only",
     ["copy data"]),
    # --- added 2026-09-04, all four found shipping in Chapter 3 with no check
    #     watching them. Each one is now wired into validate_format_b.py AND
    #     into ratchet.py's CATEGORIES, so existing debt is capped per file and
    #     a new file must be clean.
    ("html-in-expression",    "NEVER HTML inside an expression's value or mathml. The aria-hidden/sr-only twin is a PROSE pattern; in LaTeX the angle brackets and quotes break the parse ('Math input error') and the sr-only half prints on top of the visible text. 6 expressions on 3.3.TB6/TB8/TB5,7,9 — every Excel cell range in the chapter",
     ["html markup inside an expression", "no html inside an expression", "math input error", "sr-only half"]),
    ("prose-mathml",          "NEVER hand-written <math> in an authored field. An equation is an expression, a single-character variable is <var>, a sub/sup or x-bar is an aria-hidden/sr-only twin. 15 blocks on 3.1.RD1 + 3.2.RD1; 207 across the bank",
     ["hand-written <math>", "hand-written mathml", "raw mathml in a field", "inline <math> in prose"]),
    ("ask-repeated",          "§1a: the ask appears ONCE, in the opening paraphrase. Checked by comparing the STEM's own ask sentences against the text below the paraphrase — tutor_shape_check.py compared against questionHeader, which a single-step question does not have, so it could not see the repeat at all",
     ["the ask appears once", "ask is repeated", "repeated below a paraphrase"]),
    ("list-break-spacing",    "A list already carries its own bottom margin: '</ul><br /><br />' renders a SECOND blank line. One blank line between paragraphs, not two. NB the Header/Body divider ('<br />\\n<br />\\n', with newlines) legitimately follows a list and is not this defect",
     ["second blank line", "one blank line between paragraphs", "list's own bottom margin"]),
    ("highlight-announce",    "Highlighted lookup cell announced in real text INSIDE the <caption>, after the structure sentence (Elite 2026-08-30)",
     ["highlight announcement", "highlighted", "announce"]),
    ("no-math-in-table-cell", "NEVER <math> in a LOOKUP-table cell (<th> AND <td>) or a highlight announcement — MathJax speaks it as 'number minus 2 period 5' via aria-label on role=img; use the sr-only twin. SCOPE (2026-09-03): lookup = the student reads a published constant FROM it (z/t/chi-square, a Table F excerpt, at ANY size) → plain text; data = question data computed WITH → §4 Builder MathML in every numeric <td>. Splitting the two by TAG satisfies neither and is how 5.3.TB7-10/11-12/13-14/15-16 were fixed the wrong way",
     ["lookup-table cell", "lookup-table header", "highlight announcement", "number minus 2 period 5", "math in table", "negative row label", "silent minus", "lookup vs data", "table f excerpt"]),
    ("ee-names-misconception-only", "A per-distractor EE names the misconception and never gives the correct value. UPDATED 2026-11-05 (Elite): on a numerical question it ALSO points to the formula or rule that reaches the correct answer (centered); on a conceptual question why-incorrect is enough. Same for the STEM: 5.4.CQ7 named the correct distribution in a question whose objective was to recognise it. The condition that determines the model is a given and stays; the model's name is the answer",
     ["gives away the method", "prescribe the fix", "names the misconception", "so use the", "instead do"]),
    ("answer-choice-count", "One correct answer and THREE incorrect. MC: flat requirement (571 of 639 steps). FR: a step may carry NO anticipated wrong answers (34 do), but one that catches some must catch three -- 5.4.CQ7 stopped at one. Every added value needs its own EE and must clear the FR Tolerance against the correct answer and the other distractors in EVERY iteration",
     ["incorrect answer choice", "anticipated wrong answer", "three incorrect", "distractor count", "house practice is"]),
    ("dotted-function-name-twin", "A DOTTED function name (POISSON.DIST, CDF.POISSON, .cdf) is spoken 'period' by SRE in every MathML form — the Builder cannot fix it. The NAME leaves the Builder as plain text with an aria-hidden + sr-only twin ('POISSON dot DIST'); the ARGUMENTS stay in the Builder so no per-iteration value lands in the twin. Reference: Chapter 6 BEG_4e_6_3_TB5.json. Distinct from a RUN-TOGETHER name (poissoncdf), which IS fixed in the Builder by splitting into adjacent <mi> tokens. EXTENDED 2026-09-23 (Elite, 3.3.TB8): the TAIL inside the twin is spelled out letter by letter -- 'PERCENTRANK dot I N C', not 'dot INC', which is read as the word \"ink\". NOT A SWEEP: Elite asked for the OPPOSITE on POISSON.DIST and PDF.POISSON in 5.3 (2026-08-17) -- 'Poisson dot Dist'. Spelled: .INC/.EXC (3.3). Spoken as a word: .DIST/.POISSON (5.3). The line between them is unsettled -- 'INC' said whole is the different word 'ink', 'Dist' survives being said -- so follow the nearer precedent per name and say which one in the review note. A one-letter tail (.S .P) needs nothing. say_dotted() emits the un-spaced form either way",
     ["dotted function name", "as \\\"period\\\"", "reads as period", "POISSON.DIST", "CDF.POISSON", "function name twin"]),
    ("ztable-caption-structure", "The z-table <caption> carries the table's STRUCTURE, never a repeat of the visible .ztcap title",
     ["caption repeats title", "ztcap", "caption structure", "announced twice"]),
    ("bare-value-not-explorable", "A bare value expression stores QB's braced ORD shape so it is not announced as \"clickable math\"; longer formulas stay explorable",
     ["clickable math", "explorable", "mjx-texclass"]),
    ("shading-clause-once", "A figure description states what is shaded exactly ONCE -- never an opening clause plus a closing repeat",
     ["shaded more than once", "shading clause", "SHADE_CLAUSE"]),
    ("currency-in-expression", "Currency is \\unit{$}\\invistimes INSIDE the expression -- never a $ typed in prose ahead of the reference",
     ["currency symbol is split", "BARE_DOLLAR", "invistimes"]),
    ("abbrev-unit-built", "An ABBREVIATED unit goes through \\unitapplication\\unit{} -- typed after a reference it is prose",
     ["is typed after the expression", "ABBREV_UNIT", "unitapplication"]),
    ("rstyle-fn-split", "R/Python-style names (qnorm, dbinom, ppois) split after the LEADING letter -- <mi>q</mi><mi>norm</mi> in the Builder, the sr-only twin in a card header",
     ["is unsplit", "RSTYLE", "qnorm", "leading letter"]),
    ("figure-label-consistency", "A label drawn on a figure is formatted the same way wherever it is referenced: subscripts on the figure, Expression Builder in the prose, words in the sr-only description. A value marked on a figure is labelled in the question's own notation, P(E or F) = 0.45, never a worded label (Elite, 4.2.CQ11, 2026-10-07)",
     ["the question's own notation", "V1 and V2", "subscript in the solution text", "formatted the same way", "figure label", "plain text without subscripts"]),
    ("tech-card-steps-shape",  "Technology Instruction cards are <ol>/<li> steps matching the lesson's reviewed sibling — never prose; values as @Expression refs; result in green on the last step",
     ["technology instructions", "tech card", "steps format", "not consistent with previous cases"]),
    ("expression-builder",    "Every mathematical string goes through the Expression Builder",
     ["expression builder", "as plain text", "raw number"]),
    ("var-tag",               "Single-character variables are <var>, never <em>. EXTENDED 2026-09-23 (Elite, 3.3.TB8): a letter naming part of a TOOL's own surface counts -- a spreadsheet column (column <var>A</var>), a dialog's role box (<var>Y</var>, Columns). The tool's NAME does not: the R in \"R returns 79 values\" is a product, and tagging it italicises a product name",
     ["single character", "<var>", "carries no tag"]),
    ("dotted-names",          "Dotted function names (NORM.S.DIST) take a spoken twin, tutor-only",
     ["dotted", "norm.s.dist", "period"]),
    ("runtogether-names",     "Run-together names split before pdf/cdf/dist/Norm",
     ["run-together", "split before", "poissoncdf"]),
    ("aria-label-retired",    "No aria-label in content — retired 2026-08-13",
     ["aria-label"]),
    ("sronly-twin",           "Hidden glyph carries an sr-only spoken twin",
     ["sr-only", "spoken twin", "aria-hidden"]),
    ("textbox-size",          "FR steps set metadata.TextBoxSize, never Auto",
     ["textboxsize", "text box size"]),
    ("technology-link",       "Technology sentence: linked in the hint, plain in the Solution. A topic still in production keeps the NEAREST topic as a placeholder (2026-09-23) -- the link is repointed when the page ships, never removed. Removing it drops the hint into the Solution's shape and leaves nothing recording that a link is owed",
     ["technology link", "technology sentence"]),
    ("negative-braces",       "A negative number is one braced token, {-1.45}",
     ["negative", "braced", "{-"]),
    ("units-form",            "Full-form units plain text; abbreviated units via \\unit{}",
     ["unitapplication", "full unit name", "units"]),
    ("div-spacing",           "<br />&nbsp; before a panel <div>, single <br /> after",
     ["<div>", "div-spacing", "not preceded by"]),
    ("source-small",          "Source citation wrapped in <small>",
     ["source citation", "<small>"]),
    ("decimal-accuracy",      "Stated rounding matches metadata.DecimalAccuracy",
     ["decimal places", "decimalaccuracy"]),
    # --- Tolerance. Added 2026-08-27. Until this date the registry tracked 33
    # rules and NOT ONE of them mentioned Tolerance, so 6.3.TB5's "0.0005" on a
    # four-decimal step passed the validator, the ratchet and the pre-commit
    # hook. DecimalAccuracy was checked; the number that actually decides
    # whether a correct answer scores was not.
    # 2026-09-25: Elite's live test (3.3.RD1-3) showed QB reads the entry at
    # DecimalAccuracy places before comparing, so the half-ULP rung added nothing
    # and "0" is the default. tolerance-too-tight (ERROR: never below half a ULP)
    # said the opposite and is RETIRED, replaced by tolerance-redundant (NOTE).
    ("tolerance-missing",     "An FR step that grades to N decimals sets its Tolerance explicitly — "
                              "\"0\" when every route agrees, one unit when a table route differs",
     ["tolerance-missing"]),
    ("tolerance-redundant",   "A Tolerance between 0 and one unit (the retired half-ULP rung) adds "
                              "nothing, because QB reads the entry at DecimalAccuracy places",
     ["tolerance-redundant"]),
    ("tolerance-ladder",      "Tolerance is 0 (every route rounds to the same value) or one ULP "
                              "(a table route differs in the last place) — nothing wider",
     ["tolerance-ladder"]),
    ("tolerance-collision",   "The accepted band never reaches a distractor, in ANY iteration",
     ["tolerance-collision"]),
    ("tolerance-answer-drift", "A correct answer's own tolerance matches the step's — "
                               "QB grades on one of them and a round trip can swap which",
     ["tolerance-answer-drift"]),
    ("answer-not-technology", "The stored answer is round-half-up(full precision), not the "
                              "table value — storing the table value fails every calculator user",
     ["answer-not-technology"]),
    ("full-precision-rejected", "The un-rounded value a technology card prints is inside the "
                                "accepted band — the card must not show a rejected answer",
     ["full-precision-rejected"]),
    ("answer-order-lock",     "Answer order locked when several boxes form one answer",
     ["answer order", "locked"]),
    ("show-prev-step",        "ShowPreviousStepAnswer true when a part reuses an earlier answer",
     ["showpreviousstep"]),

    # --- Added 2026-09-23 from the 3.3.TB8 review. Eight notes; three were
    # already owned (solution-closer, dotted-function-name-twin, var-tag) and
    # were EXTENDED in place rather than duplicated -- failure mode (1). What
    # is new below is a NARROWING of an existing ruling, not just additions:
    # html-in-expression's "the speech cost is accepted here" (2026-09-04)
    # named 3.3.TB8 by file as a signed-off case, and Elite has now rejected
    # it. A rule that names the question it exempts is the shape to re-read
    # when that question comes back.
    ("tech-command-twin-when-static",
     "A Technology Instructions command with NO variable column in it leaves the Expression Builder "
     "and ships as <code> plus an sr-only twin, so a cell range is spoken 'A2 to A53'. One that "
     "carries a variable stays built and accepts the 'colon' reading (html-in-expression). NARROWS "
     "the 2026-09-04 note that named 3.3.TB6/TB8/TB5,7,9 as accepted. Mechanism: aria-hidden on an "
     "ancestor does NOT silence rendered MathML -- MathJax's own speech string is what the reader "
     "says -- so wrapping a built range in a twin is not a fix, the range has to leave the MathML",
     ["cell range", "A2 to A53", "A1 to A4", "carries its spoken twin"]),
    ("eqalign-variable-once",
     "Inside an \\eqalign the left-hand side is written on the FIRST line only; later lines start at "
     "the relation. Repeating 'P=' reads as two assertions rather than one derivation. The chain ends "
     "ON the result, with \\approx whenever ANY iteration does not divide evenly -- and the sentence "
     "that used to restate the result then goes",
     ["repeats its left-hand side", "name the variable ONCE"]),
    ("attached-panel-no-spacer",
     "Carve-out to div-spacing: a panel drawn with a border-top AGAINST the widget above it takes no "
     "<br />&nbsp; -- the spacer detaches the border from what it belongs to. Elite read it as 'two "
     "extra spaces after the Technology Instructions table' (3.3.TB8). New builds put the note INSIDE "
     "the widget container, where the question does not arise. NOT ENFORCED: the checker cannot tell "
     "an attached panel from a floating one without reading its border-top",
     ["attached panel", "border-top"]),
    ("realdata-links-in-tutors",
     "A real-data question's <ul> of DATA-SET LINKS is NOT source apparatus and STAYS in the hint, "
     "Solution and GEE. They are the data file the student works from, and the tutor screen hides the "
     "question, so a tutor without them strands the student. Only a source CITATION follows the "
     "appears-once rule. Reversed 2026-09-23 the same day it was written the other way: Elite's 'the "
     "source only needs to be in the question statement' was read as covering the links, and the "
     "author had already answered that point in writing the day before",
     ["data-set links stay in the tutors"]),

    # --- Elite, 4.5.TB35, 2026-10-29: ten notes on a question the validator had
    # passed with 0 errors. The Sep 22 chapter editing pass had ADDED <var> to
    # Builder values, and the Sep 25 header fix changed the Solution and GEE but
    # not the SBS header, because no rule named it.
    ("var-not-expression",
     "No <var> inside an Expression Builder value (r=n, not r=<var>n</var>), and a single variable "
     "is never an expression: an MC option or closer that is one variable is <var>n</var> in the HTML",
     ["inside an Expression Builder value", "single variable built as an expression",
      "holding `n`", "var-not-expression"]),
    ("fr-single-variable-plain",
     "A free-response answer that is a single variable is plain n, in the main step and the SBS: the "
     "answer box is already math, so <var> would mean adding it through the Builder",
     ["free-response answer that is a single", "fr-single-variable-plain"]),
    ("counting-notation-braced",
     "Counting notation is {}_{n}C_{r} / {}_{n}P_{r} with every subscript braced; never C_r",
     ["counting notation subscript unbraced", "every subscript braced", "counting-notation-braced"]),
    ("counting-notation-spoken",
     "nCr / nPr read 'n choose r' / 'n P r', not 'sub n C sub r': aria-label on an <mrow> INSIDE the "
     "MathML, which MathJax's speech engine reads (the one carve-out from the retired HTML aria-label). "
     "Re-add it after any Builder edit, which regenerates the MathML",
     ["counting notation not spoken", "counting-notation-spoken"]),
    ("formula-then-case-separate",
     "A general formula and the same formula for the question's case (nCr, then nCn) are two "
     "expressions with a sentence between; &= continuation rows stay in one \\eqalign. Paired "
     "statements (H0/Ha, np >= 10 / n(1-p) >= 10) are not covered by this ruling",
     ["the question's case share one", "formula-then-case-separate"]),
    ("sbs-header-matches-solution",
     "The SBS header opens with the Solution's 'You were asked to ...' sentence, word for word; "
     "a fix to one is a fix to both",
     ["SBS header opener differs", "sbs-header-matches-solution"]),
    ("display-expression-in-div",
     "A displayed expression in the SBS header sits in <br />&nbsp;<div style=\"text-align:center\">"
     "...</div><br />, as in the Solution, never on a bare <br /><br /> line",
     ["displayed expression not in a centred", "display-expression-in-div"]),

    # --- Added 2026-11-09 (Elite, BEG 4e Chapter 5 second round). Of 15 notes, one had a
    # WARN that shipped, six had no written rule and eight had a rule no check read.
    ("table-spacing",
     "A table is spaced like a centred div: <br />&nbsp; before <table> and a single <br /> after "
     "</table>; in a tutor header that ends with the table the <br /><br /> after it is the divider "
     "(Elite, 5.1.RD1, 5.1.CQ3, 5.2.RD1, 2026-11-09)",
     ["a table is spaced like a centred", "more than one <br /> after </table>"]),
    ("whole-table-iterative",
     "A table whose size changes by version is one variable column holding the whole table, not "
     "fixed headings plus a variable that adds the rest (Elite, 5.2.RD1, 2026-11-09)",
     ["partly fixed and partly a variable"]),
    ("tutor-header-no-table-above",
     "A tutor header that repeats the table never says 'the table above' (Elite, 5.2.RD1, 2026-11-09)",
     ["says 'the table above'"]),
    ("calculation-before-result",
     "Each calculation is displayed first and the sentence stating its result follows "
     "(Elite, 5.1.RD3, 2026-11-09)",
     ["is stated before the display"]),
    ("comparison-own-line",
     "A comparison the answer depends on is shown on its own centred line before the conclusion "
     "(Elite, 5.1.RD1/RD3, 2026-11-09)",
     ["comparison made only in the sentence"]),
    ("product-dot-not-times",
     "Substituted values are multiplied with \\cdot, as the book writes them, not \\times "
     "(Elite, 5.2.CQ6, 2026-11-09)",
     ["multiplied with"]),
    ("dfrac-display-size",
     "A \\dfrac's MathML carries displaystyle so the fraction renders at display size "
     "(Elite, 5.4.RD2, 2026-11-09)",
     ["without displaystyle"]),
    ("one-calculation-one-expression",
     "One continuous calculation is one \\eqalign expression, not two stacked in one div "
     "(Elite, 5.4.RD2, 2026-11-09)",
     ["one continuous calculation"]),
    ("fr-wrong-answers",
     "A free-response step carries incorrect answers with feedback, three from real mistakes; a "
     "multi-box step uses textBoxes[] per answer (Elite, 5.4.RD2, 2026-11-09)",
     ["free-response step with no incorrect answers"]),
    ("hint-technology-once",
     "A hint mentions technology once, as the link (Elite, 5.2.CQ11, 2026-11-09)",
     ["appears as plain text and as the link"]),

    # --- Added 2026-11-09 (Chapter 6 audit of Elite's notes): 37 of 295 items were missing
    # from the JSON, 25 of them Elite's own live edits that every sync reverted.
    ("software-name-html-twin",
     "A software name in plain HTML (an SPSS menu label Cdf.Normal, a JMP file name, a card title "
     "normaldist) takes the spoken twin, not only in MathML or <code> (Elite, 6.2.RD1, 6.3.CQ3, 2026-11-09)",
     ["a screen reader says 'period'", "reads the first word only"]),
    ("table-heading-var",
     "A single-letter variable in a table heading or caption is <var> (Elite, 6.2.CQ2, 2026-11-09)",
     ["single-letter variable in a table heading"]),
    ("tutor-opener-connector",
     "Every tutor opener ends ', for the following information.' (TUTOR_HEADER_STANDARD rule 1; "
     "Elite, Chapter 6, 2026-11-09)",
     ["tutor opener has no connector"]),
    ("solution-technology-once",
     "The Solution says 'technology' once outside the technology card (Elite, 6.4.CQ2, 2026-11-09)",
     ["appears more than once outside the"]),
    ("no-doubled-spacing",
     "No doubled spacing: one <br />&nbsp; before a figure div, no <br /><br /> before a card's "
     "<style>, nothing extra after the tutor divider (Elite, 6.2.RD1, 6.4.CQ3, 2026-11-09)",
     ["before a <div> -- use one", "before a technology card's <style>", "extra <br /> after the tutor divider"]),
    # Elite's notes of 2026-11-10 and 2026-11-11 (Chapters 4-5).
    ("hint-gives-solution-formula",
     "The hint gives the formula the Solution uses, centred, with what each letter stands for "
     "(Elite, 5.1.RD2, 4.6.RD1, 2026-11-10)",
     ["that the hint never gives"]),
    ("binomial-x-stated",
     "X is defined and named a binomial random variable before a binomial formula is used "
     "(Elite, 5.2.CQ6, 5.2.TB25, 2026-11-10/11)",
     ["never says X is a binomial random variable"]),
    ("probability-line-PE",
     "A probability line starts P(E) =, matching the formula, never a bare 'P =' (Elite, 4.6.TB6/TB13)",
     ["bare 'P ='"]),
    ("combination-worked",
     "A combination is worked from the formula through the substitution, not stated with its value; "
     "a count carried over from an earlier part is exempt (Elite, 4.6.TB13, 2026-11-11)",
     ["a combination goes straight to its value"]),
    ("distribution-calc-table",
     "The mean and variance of a distribution with many values are shown in a calculation table "
     "(x, P, xP, x^2P, Total row), not as long expanded sums (Elite, 5.1.RD2, 2026-11-11)",
     ["a sum written out term by term"]),
    ("expression-not-var-letters",
     "An expression such as N - n is built in the Builder, never written as tagged letters "
     "(Elite, 5.4.RD2, 2026-11-10)",
     ["is an expression written as tagged letters"]),
    ("ncr-spoken-one-way",
     "Combination notation is spoken one way in an item, 'n choose r', the TI-84 command included "
     "(Elite, 4.6.RD1/RD2, 2026-11-10)",
     ["spoken two ways"]),
    # Approved team content rules (2026-11-10), mechanical parts. The Chapter 7 pre-review audit
    # (2026-11-11) found 31 of 32 questions breaking a rule no check read.
    ("correct-option-not-longest",
     "D1: the correct option is never clearly the longest (30% and 15 characters over the next, in "
     "half the versions or more)",
     ["the correct option is clearly the longest"]),
    ("wrong-choice-opener",
     "C10: a wrong-choice explanation starts 'Remember that ...' (or a close form), not 'The answer "
     "you submitted is incorrect.'",
     ["a wrong-choice explanation opens"]),
    ("closing-line-both-answers",
     "B8: with two accepted answers the Therefore line gives both and says which is more accurate",
     ["two answers are accepted but the Therefore line gives one"]),
    ("constant-iteration-column",
     "D7: a column with the same value in every version belongs in the question",
     ["put it in the question; the table holds only what changes"]),
    # Hala's two rulings, 2026-11-09 (Elite's form wins in both).
    # units-always-math (2026-11-09) RETIRED 2026-12-01: settled rule units-form, settled_rules.py
    # 2026-11-16: reversed. Elite wants {,} in the code; it shows students the comma when the
    # expression holds the column in <mtext> (proven live on 4.6.TB6), the code when in <mn>.
    ("portal-mtext-edge-space",
     "An <mtext> never starts or ends with a plain space; the portal drops it, so write &#160; "
     "(Elite, 6.4.CQ6, 2026-11-16)",
     ["starts or ends with a plain space, which the portal drops"]),
    ("portal-unit-space",
     "A unit follows <mo rspace=\"thickmathspace\">&#x2062;</mo>; the bare OP-mrow form shows no space "
     "in the portal (Elite, 6.4.RD3, 2026-11-16)",
     ["the unit has no space before it in the portal"]),
    ("cell-braced-comma",
     "An iteration-table cell writes a big number 1{,}947{,}792, never the plain comma, and every "
     "expression holds that column as text, <mtext>@Variable.var[X]</mtext>, never <mn> "
     "(Elite 4.6.TB6/TB13; live test 2026-11-16)",
     ["plain-comma thousands separator -- a cell writes", "sit in <mn> -- students see the code"]),
    ("calculator-name-minorm",
     "A TI calculator command is read word part, then the abbreviation letter by letter: "
     "\\minorm{normal}\\text{c}\\text{d}\\text{f} (\"normal c d f\"), \\minorm{inv}\\text{Norm}; its HTML "
     "twin says \"normal C D F\"; R names still split (Hala 2026-11-17 on Elite 6.5.CQ2_compare, "
     "replacing the one-name form of 2026-11-09)",
     ["calculator command read as a word", "twin reads"]),
]


def read(path):
    try:
        return open(path, encoding="utf-8").read()
    except OSError:
        return ""


def enforced_checks():
    """(severity, message) for every check the validator can emit."""
    src = "\n".join([read(VALIDATOR)] + [read(p) for p in VALIDATOR_MODULES])
    out = []
    # NOTE added 2026-09-01: a third severity for judgment calls. Without it a
    # NOTES.append() rule reports as "not enforced at all", which is the exact
    # false reassurance this file exists to prevent — the check DOES run, it
    # just does not block.
    for sev, kind in (("ERROR", "errors"), ("WARN", "warnings"),
                      ("NOTE", "NOTES")):
        for m in re.finditer(r"%s\.append\((.*?)\)\n" % kind, src, re.S):
            parts = re.findall(r'f?"([^"]*)"', m.group(1)) or \
                    re.findall(r"f?'([^']*)'", m.group(1))
            if not parts:
                continue
            msg = re.sub(r"\s+", " ", " ".join(parts)).strip()
            msg = re.sub(r"\{[^}]*\}", "", msg).strip(": ").strip()
            if msg:
                out.append((sev, msg))
    return out


def rubric_items():
    s = read(RUBRIC)
    items = re.findall(r"^-\s+(\d+[a-z]?)\s+(.+?)(?=\n-\s+\d|\n\n|\Z)", s, re.M | re.S)
    return [(n, re.sub(r"\s+", " ", t).strip()) for n, t in items]


def doc_hits(keywords):
    hits = []
    for rel in AUTHOR_DOCS:
        body = read(os.path.join(SKILLS, rel)).lower()
        if any(k.lower() in body for k in keywords):
            hits.append(rel)
    return hits


def build():
    checks, rubric = enforced_checks(), rubric_items()
    reg = []
    for rid, statement, keys in TOPICS:
        ce = [m for sev, m in checks if sev == "ERROR"
              and any(k.lower() in m.lower() for k in keys)]
        cw = [m for sev, m in checks if sev == "WARN"
              and any(k.lower() in m.lower() for k in keys)]
        cn = [m for sev, m in checks if sev == "NOTE"
              and any(k.lower() in m.lower() for k in keys)]
        rb = [n for n, t in rubric if any(k.lower() in t.lower() for k in keys)]
        docs = doc_hits(keys)
        severity = ("ERROR" if ce else "WARN" if cw
                    else "NOTE" if cn else "NONE")
        reg.append(dict(id=rid, statement=statement, enforced=severity,
                        error_checks=len(ce), warn_checks=len(cw),
                        note_checks=len(cn),
                        reviewer_items=rb, documented_in=docs))
    return reg, checks, rubric


def report(reg, checks, rubric):
    L = []
    A = L.append
    unenf = [r for r in reg if r["enforced"] == "NONE"]
    warn_only = [r for r in reg if r["enforced"] == "WARN"]
    undoc = [r for r in reg if not r["documented_in"]]
    unrev = [r for r in reg if not r["reviewer_items"]]
    A("# Rule coverage — generated by `rule_registry.py`\n")
    A("A rule is only real if something fails when it is broken. This table is "
      "the answer to *is this rule enforced?* — the gaps are listed first "
      "because they are the ones that keep coming back from review.\n")
    A("| | count |")
    A("|---|---|")
    A("| tracked rules | %d |" % len(reg))
    A("| **not enforced at all** (manual review only) | **%d** |" % len(unenf))
    A("| enforced as a WARNING only (never blocks) | %d |" % len(warn_only))
    A("| ADVISORY only — a NOTE, deliberately not enforced | %d |"
      % sum(1 for r in reg if r["enforced"] == "NOTE"))
    A("| not in any authoring doc | %d |" % len(undoc))
    A("| not on the reviewer checklist | %d |" % len(unrev))
    A("| validator checks total | %d ERROR / %d WARN |"
      % (sum(1 for s, _ in checks if s == "ERROR"),
         sum(1 for s, _ in checks if s == "WARN")))
    A("| reviewer checklist items | %d |\n" % len(rubric))

    if unenf:
        A("## NOT ENFORCED — nothing fails when these break\n")
        for r in unenf:
            A("- **%s** — %s  \n  documented in: %s  \n  reviewer: %s"
              % (r["id"], r["statement"],
                 ", ".join(r["documented_in"]) or "**nowhere**",
                 ", ".join(r["reviewer_items"]) or "**not checked**"))
        A("")
    if warn_only:
        A("## WARNING ONLY — ratcheted, but never blocks a save\n")
        for r in warn_only:
            A("- **%s** — %s  (%d warn checks)" % (r["id"], r["statement"], r["warn_checks"]))
        A("")
    A("## Full registry\n")
    A("| rule | enforced | checks (E/W) | reviewer | authoring docs |")
    A("|---|---|---|---|---|")
    for r in sorted(reg, key=lambda x: (x["enforced"] != "NONE", x["enforced"] != "WARN", x["id"])):
        A("| `%s` | %s | %d/%d | %s | %d |"
          % (r["id"], r["enforced"], r["error_checks"], r["warn_checks"],
             ", ".join(r["reviewer_items"]) or "—", len(r["documented_in"])))
    return "\n".join(L)


if __name__ == "__main__":
    reg, checks, rubric = build()
    json.dump(reg, open(os.path.join(HERE, "RULES.json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    txt = report(reg, checks, rubric)
    open(os.path.join(HERE, "RULE_COVERAGE.md"), "w", encoding="utf-8").write(txt + "\n")
    unenf = [r["id"] for r in reg if r["enforced"] == "NONE"]
    print("tracked %d rules | unenforced: %d | warn-only: %d"
          % (len(reg), len(unenf), sum(1 for r in reg if r["enforced"] == "WARN")))
    if unenf:
        print("  unenforced:", ", ".join(unenf))
    if "--check" in sys.argv and unenf:
        sys.exit(1)
