---
name: hawkes-qb-tech-answers
description: "Guarantee calculation accuracy for a Hawkes QB question across all 9 technologies (TI-84, Excel, Desmos, R, Minitab, Rguroo, SPSS, JMP, Hawkes). ALWAYS use when a BEG/DBS/CLC answer comes from a formula or function: it computes the answer as each tool produces it, sets Tolerance and DecimalAccuracy so every technology and the table are accepted in every iteration with no distractor collision, adds a second 100% answer when the table or hand route differs (e.g. 11.2 Welch df), sets decimal places from the quantity asked, and checks every part against the chapter's rounding rules from the book. Triggers: technology answer, tolerance, decimal accuracy, rounding rules, round z to two places, six decimal places, full precision, table vs technology, dual correct answer, Welch df, percentile method, collision with distractor, how many decimals, the stem says round to N places, math sign-off."
---

# Hawkes QB Tech Answers -- accuracy & tolerance across the 9 technologies

Use this WITH `hawkes-qb-authoring` (which owns the Format B JSON),
`hawkes-qb-method-blocks` (which owns the *instructions* block), and
`hawkes-beg-authoring-rules` (which owns the house conventions the tolerance
ladder is written against, and the validator that gates delivery — run
`hawkes-beg-authoring-rules/scripts/validate_format_b.py` after writing these
settings). This skill owns one
thing and owns it completely: **the answer VALUE of a calculation question, and the
Tolerance / DecimalAccuracy / dual-answer settings that make it correct for every
technology and every iteration.**

The nine technologies, in house order:
**TI-84, Excel, Desmos, R, Minitab, Rguroo, SPSS, JMP, Hawkes.**

There are **55 functions** mapped to topics in the BEG Function Finder
(`BEG/BEG4/tools/BEG_Function_Finder.html`). The full catalog, the copy-ready
Excel/R/Desmos syntax, and the operations where tools numerically diverge are in the
bundled references -- read them, don't reconstruct from memory.

**Excel:** the route for an Excel tech card comes from `hawkes-tool-excel`
(`references/excel_routes.json`: the Function Finder operation's route, its Microsoft source and
where else it is used). Use that route; if the operation has no row or is `gap`, stop and source it
there first.

**Minitab:** the same from `hawkes-tool-minitab` (`references/minitab_routes.json`): the dialog and
form of input the Function Finder card and OT panels use, with Web App menu names (never the desktop
"Calc > Probability Distributions > Normal" form).

**R:** the same from `hawkes-tool-r` (`references/r_routes.json`): the function and the arguments
that change the answer (`correct = FALSE`, `var.equal`, `lower.tail`), typed exactly (R is case
sensitive: `sqrt`, never `SQRT`; quirks in `references/r_quirks.md`).

**Desmos:** the same from `hawkes-tool-desmos` (`references/desmos_routes.json`): Desmos's own menu
(+ > inference > Probability Distribution or the test, Cumulative Probability, Export Diagram), never
a typed formula the menu can do (Hala 2026-12-03); quirks in `references/desmos_quirks.md`.

**Rguroo:** the same from `hawkes-tool-rguroo` (`references/rguroo_routes.json`): the dialog the
route list names for the operation (Probability Calculator > Continuous or Discrete with the
distribution, Mean / Proportion / Variance Inference, ...); quirks in `references/rguroo_quirks.md`.

**SPSS:** the same from `hawkes-tool-spss` (`references/spss_routes.json`): the menu path or the
Compute Variable function the route list names for the operation (Analyze > Compare Means and
Proportions > ..., CDF.NORMAL / IDF.T / PDF.BINOM ...); quirks in `references/spss_quirks.md`.

**TI-84:** the same from `hawkes-tool-ti84` (`references/ti84_routes.json`): the command the route list
names for the operation (DISTR 2:normalcdf(, STAT TESTS 4:2-SampTTest, STAT CALC 1:1-Var Stats ...);
quirks in `references/ti84_quirks.md` (no inverse chi-square or F, last-digit differences, Welch df).

## The rule (non-negotiable)

For EVERY question whose answer is produced by one of the 55 functions:

1. **Compute the answer in each technology for real.** Do the actual math with each
   tool's own algorithm -- never eyeball a screenshot, never assume all nine agree.
   Use `scripts/tech_answers.py`. Most distribution lookups (normal, binomial, t,
   chi-square, inverse-normal) agree to full float precision across all nine tools;
   the ones that genuinely split are catalogued in `references/METHOD_DIFFERENCES.md`
   (percentile/quartile, two-sample-t df, sample vs population SD).
2. **Set Tolerance + DecimalAccuracy from the actual spread**, on the FR **step**'s
   `metadata`, so every technology variant AND the by-hand / table value are accepted
   for ALL iterations.
3. **Prove no collision.** The tolerance band around the correct answer must never
   swallow a distractor -- for every iteration. The engine checks this; if it fails,
   raise the decimal accuracy, move the distractor, or reject the iteration.
4. **Dual-CA when hand and technology truly differ.** If the by-hand / table method
   lands on a different displayed number than technology (not just 1-ULP jitter),
   emit **two** free-response answers, both `credit: 100`, via
   `frPattern: "multipleAnswers"`. The 11.2 two-sample-t df is the canonical case.
5. **Recommend 2-4 decimals** (never more than 4 without a reason). Probabilities and
   areas default to **4**; large test statistics / df to **2-3**.
6. **Full precision in the tool cards, rounded everywhere else.** The Technology
   Instructions cards (the "box") display each tool's **full-precision** result -- the
   un-rounded value the tool actually shows (TI-84 ~10 digits; Excel / R / Desmos ~15).
   The **solution prose** and the **accepted FR answer** use the ROUNDED value
   (`DecimalAccuracy`, 2-4 dp). Implementation for an iterated question: bake a
   full-precision column per step/iteration (computed from the same displayed z the
   card instructs, so the box matches its own steps), add one bare-variable expression
   for it, and reference that expression **only inside the widget** -- keep the rounded
   `@Expression` in the solution sentence and the rounded `\variable` as the answer
   `value`. Never round the number printed inside a tool card to the answer's decimals;
   that is the single most-missed step.
7. **TI-84 cards quote the TI-84's own value (author, 2026-11-18).** A TI-84 card's Result is
   the number the calculator shows, never the exact value a computer gives.
   - **normalcdf:** the TI-84 uses the textbook approximation Abramowitz & Stegun 26.2.17,
     not the exact normal area, so it differs from the exact value from about the 7th
     decimal place: `normalcdf(3.38, 3.53, 3.5, 0.84/√(49))` shows 0.4400510148, the exact
     area is 0.4400510718. Work the card value with that formula
     (`scripts/tech_answers.py`: `ti84_normalcdf`, written with `ti84_show`): 1 − φ(z)·(b1·t +
     b2·t² + b3·t³ + b4·t⁴ + b5·t⁵), t = 1/(1 + 0.2316419·z), by symmetry for negative z,
     written the TI-84 way (10 significant digits, trailing zeros dropped). A card that
     doubles a tail or subtracts from 1 does that step on the TI value.
   - **Evidence:** TI-SmartView CE, BEG4 7.2 and 7.3, 34 screens; the formula reproduces
     every digit of all 34 (2026-11-18, `ti_shots/signoff/toolcheck`).
   - **Grading:** the key is unchanged. Check that the TI value rounds to a 100% answer in
     every version; if not, add it as an extra 100% answer ("accept the TI value", BEG3 9.1).
     In BEG4 Chapter 7 it rounds to a key in all 504 versions.
   - **Every other tool gives the exact normal area** (probe of 15 z values from 0.5 to 6 and
     -1.25, -3, 2026-11-18, `QB-source/Claude outputs/normal_cdf_probe_2026-11-18`): Excel
     NORM.S.DIST (and the old NORMSDIST), R pnorm (Cody 1993, R's own source), SPSS CDF.NORMAL,
     Desmos and JMP Normal Distribution() match the exact value to about 1e-16; Hawkes to every
     digit it shows (Decimal places 10); Minitab matches exact to all 10 places with Table Options >
     Custom 10 (and the 7.2.CQ5 card's Custom 7 shows 0.1056498, rerun 2026-11-18); Rguroo (5
     significant digits) agrees with exact at what it prints, and z = -3 tells them apart from the TI-84 formula (exact
     0.00134990, Rguroo 0.0013499; A&S 26.2.17 gives 0.00134997). The TI-84 screens matched
     A&S 26.2.17 in the far tails too (z = 3 to 6). Only R publishes its method; for the rest
     this probe is the evidence. Minitab prints 1.00000 for z of 4.5 and above.
   - **Other TI functions** (invNorm, tcdf, binomcdf, poissoncdf, ...) need their own TI-84
     reading before a card may quote them; until then read the value off SmartView. invNorm
     differs in the 10th digit (BEG3 9.1); Poisson CDF in the last digit (BEG4 5.3: 20 of 50
     screens, and 14-digit decimal arithmetic does NOT reproduce them, so there is no model).
   - **Written as the screen shows it:** no trailing zeros (0.324135, never 0.3241350; the
     TI-84 drops them), no rounding to fewer digits than the screen.
8. **Every tool's SCREEN value must round to the key (tool check, 2026-11-18).** A card shows
   what the student sees on that tool's screen (rule 6), and the student then rounds THAT
   number to the answer's places. When a tool shows few digits the two roundings can split:
   Rguroo shows 5 significant digits, so the exact 0.4932455 appears as **0.49325**, which a
   student rounds to 0.4933 while the key is 0.4932 (BEG4 5.3.TB13-14 v5; 6.2.CQ2 v4: 0.84895).
   - When choosing versions, round each tool's DISPLAYED value (TI-84 10 significant, Excel at
     the card's places, Rguroo and SPSS 5 significant, Minitab/Hawkes 6 places, JMP 4 places)
     to the answer's places; every one must give the key. If one does not, pick other numbers
     for that version (or drop it). Never let a card say "Rounding gives <key>" under a screen
     value that rounds to something else.
   - Multiple choice is the exception only when the key is still the one nearest choice; say so
     in the review, do not leave it unchecked.
   - The tool check (`hawkes-qb-rebuild/scripts/tool_check/dist_cards.py compare`) reports
     `KEY WRONG` for this case.

Reference question for the value-filled 9-tool layout: **BEG 4e 6.2.28**
(`BEG_4e_6.2.28_RD_table_tech_tabs.json`) -- it stores the technology answer with
`DecimalAccuracy: "4"`, `Tolerance: "0.00005"`. That half-unit tolerance is now
retired (see "The tolerance rule" below); the question is due a `"0"` when it is
next opened. This skill produces those numbers from the actual computation
instead of by hand.

## Step 0 -- name the quantity and take its precision

**Before computing anything**, read the step's own statement and name what it asks for.
The precision comes from that, not from the size of the answer:

```python
from quantity_defaults import precision_for
dp, quantity, source = precision_for(statement, data=..., expressions=...)
```

`source` tells you where the number came from: `stem` (the rounding the question
promises the student -- always wins), `table` (the quantity's row in
`references/QUANTITY_DEFAULTS.md`), or `fallback` (the quantity is not one the house has
ruled on -- **raise it with the author, do not ship it quietly**).

Two things that trip a text-only reader, both handled by the module:

- The quantity is often inside an expression reference. A quartile step says
  *"Calculate the @Expression[38] value"* and that expression is `Q_1`; the word
  "quartile" never appears. Pass `expressions=` so they resolve.
- *"the value of t for a t-distribution with 12 degrees of freedom"* is a **critical
  value**. The degrees of freedom is the input, not the ask.

`tech_answers.precision_for_step()` wraps this and falls back to `recommend_dp()` only for
an unnamed quantity. Do not call `recommend_dp()` first: a question's answers change
magnitude across its own iterations, so the magnitude rule gives different precisions for
one setting -- measured on the live bank, 130 of 316 steps would want more than one.

## Step 0b -- ask which method(s) the answer can come from

Before setting the answer, confirm with the author (tappable options):

> **How can a student legitimately reach this answer?**
> - Technology only (all nine agree)
> - Table / by-hand only
> - Both -- and they land on the same value (table jitter <= 0.0001)
> - Both -- and they land on DIFFERENT values (needs dual 100% answers)

Then run the engine and let it confirm or correct the choice from the real numbers.

## The engine -- `scripts/tech_answers.py`

Dependency-light (numpy + scipy.stats). Two ways in.

**A. Compute a known operation** (it knows each tool's algorithm):

```
python3 tech_answers.py percentile --data 12,15,17,21,24,28,30 --p 25 --dp 2
python3 tech_answers.py two-sample-t-df --n1 12 --s1 4.2 --n2 15 --s2 6.8
python3 tech_answers.py normal-cdf --lo -2.09 --hi 2.09 --dp 4
python3 tech_answers.py binomial-upper --n 6 --p 0.5 --x 2 --dp 4
python3 tech_answers.py inverse-t --area 0.05 --df 15
```

Each prints every method, which of the 9 tools use it, the rounded value, AND a
`plan` block: `decimal_accuracy`, `tolerance`, `dual_correct_answer`, the
100%-credit `answers`, `step_metadata` (paste straight into the FR step), and a
`collision_free` verdict. Pass `--distractors 0.5,0.0366` to run the collision check.

Operations the CLI computes directly: `percentile`, `stdev`, `two-sample-t-df`,
`normal-cdf`, `inverse-normal`, `binomial-equal|cdf|upper|atleast`, `inverse-t`,
`chi-square-critical`. For any of the other 55 functions, compute the value(s)
yourself (scipy / the tool's own formula from `references/FUNCTION_CATALOG.md`), then
use the planner:

**B. Plan the tolerance from values you already have** -- feed EVERY reachable value
(each technology's result and the table / by-hand value) plus the distractors:

```
python3 tech_answers.py plan --values 0.9634,0.9634,0.9633 --distractors 0.5,0.0366 --dp 4
```

Or import:

```python
from tech_answers import compute, summarize, plan_answer
res = compute("percentile", data=[12,15,17,21,24,28,30], p=25)
print(summarize(res, dp=2, distractors=[10, 30]))

plan = plan_answer(values=[0.65625, 0.6562],   # technology + table
                   primary=0.65625,             # the value to STORE (technology)
                   distractors=[0.3438], dp=4)
# -> single answer 0.6563, Tolerance 0.0001, covers {0.6562, 0.6563}
```

## How the planner decides (so you can trust or override it)

It rounds every value to `dp`, then groups the displayed values:

- **All within ~1 ULP** (e.g. table 0.6562 vs technology 0.6563) -> **one** correct
  answer (store the technology value), Tolerance widened to reach the table value
  (typically `0.0001`). This is the documented table-vs-technology band.
- **Exactly equal after rounding** (e.g. a pure normal area) -> **one** answer,
  Tolerance **`0`**. The decimal accuracy already absorbs the student's rounding
  (see "The tolerance rule" below).
- **Farther apart** (Q1 = 15 vs 16; Welch df 23.68 vs conservative 11) -> **one
  100% answer per cluster** = dual (or triple) CA.

Then it verifies the step-level Tolerance touches no distractor, for the values you
gave. Feed it every iteration's values (or the worst-case pair) to cover all
iterations at once.

## Writing the result into Format B (see `hawkes-qb-authoring`)

- Put `DecimalAccuracy` and `Tolerance` (both **strings**) on the FR **step**'s
  `metadata` -- Hawkes applies them to every answer in that step. Defaults if absent
  are `Tolerance:"0"`, `DecimalAccuracy:"6"`, which will reject valid technology
  answers -- always set them explicitly for a calculation question.
- Store the **technology full-precision value, rounded HALF-UP** to DecimalAccuracy,
  as the correct answer's `value`. Not the table value. (`round_half_up` in the
  engine; Python's default banker's rounding is wrong for the displayed answer.)
- **Dual-CA reaches the Step-By-Step too** (Elite, 6.2.CQ2, 2026-11-19): the last Step-By-Step
  sub-step that asks for the step's answer accepts every value the main screen credits at 100%.
  Its own route (the table subtraction, say) stays `isCorrect: true`; the other is `credit: 100`,
  `isCorrect: false`. Validator: `check_sbs_last_accepts_main`.
- **Dual-CA:** two `answers` entries, both `credit: 100`, but **only the first `isCorrect: true`** (Elite, 3.3.TB5,7,9, 2026-09-25: *"we mark only one answer as 'Show as Correct Answer'. For alternate answers, we select 'Credit as 100'"* — `isCorrect` drives Show as Correct Answer; the alternate is still accepted at full credit and is not displayed). Supersedes the earlier "both `isCorrect: true`". Under
  `frPattern: "multipleAnswers"`. Example shape (matches 6.2.28):
  ```json
  "frPattern": "multipleAnswers",
  "answers": [
    { "value": "23.68", "isCorrect": true,  "credit": 100 },
    { "value": "11",    "isCorrect": false, "credit": 100 }
  ],
  "metadata": { "DecimalAccuracy": "2", "Tolerance": "0" }
  ```
  Add the method-difference note (below): one generic sentence, last in the Solution.
- **Iterated question:** run the engine on each iteration's inputs (or feed all
  iterations' values into `plan`), and use ONE step-level Tolerance that clears the
  collision check for every row. If one iteration collides, fix or drop that row.

## The method-difference note (author, 2026-09-30)

**Every** free-response part whose answer can be found both by a table (or the textbook's
hand method) and by technology carries ONE note, LAST in the Solution, after the final
answer sentence ("Therefore, ..."). Which note depends on one question, computed for EVERY
iteration with this skill's engine: do all routes round to the same answer?

**1. Same rounded answer — one answer box, Tolerance "0".** Technology shows more digits
than the table, so what the student sees looks different although the rounded answer is
the same. The note says exactly that:

> *"Note: Technology may show more decimal places than the table, but both give the same
> answer when rounded."* ("may show", not "gives": a tool can show the exact value, as
> Excel shows 8 for a variance of 8; author, 2026-10-25.)

**Few differing versions: drop them first (author, 2026-11-17).** Before adding a second
100% answer, count the versions where the routes actually round differently. When it is
only one or a few (for example 1 of 40, 2 of 49), propose dropping those versions (or
changing their numbers) so the part has one answer and one box; drop a row by matching its
values, not only its position, then check the removed box equals the key in every remaining
version. A version-specific note that was true only for a dropped version goes with it.

**2. Different rounded answers — a second 100% answer, Tolerance "0".** In at least one
iteration a route rounds to a different answer. That route's value becomes a second answer
at credit 100 (dual-CA above: only the first is shown as correct), and the note says the
answers may differ, WHY, and that both are accepted:

> *"Note: The table and technology may give slightly different answers because [reason].
> Both answers are accepted."*

| Reason (the words that fill [reason]) | Where |
|---|---|
| the table uses <var>z</var>-scores rounded to two decimal places | a normal area read at a z-score that is not exact (7.3) |
| the areas in the table are already rounded before they are subtracted | an area between two exact z-scores (6.2.CQ2, 6.3.TB5, 7.2.CQ3) |
| the probabilities in the table are already rounded before they are added | a Poisson or binomial sum of table values (5.3.TB11-14) |
| the table does not list every number of degrees of freedom | a t or chi-square value whose df is not a table row |

Two variants of the same sentence: when the routes are METHODS (3.3 percentiles), *"Note:
The textbook's method and technology may give different answers because technologies use
different methods to find percentiles. All of these answers are accepted."*; when the only
difference is between technologies (8.5.CQ5), *"Note: Answers found with different
technologies may differ slightly because some technologies round the endpoints to a
different number of decimal places. All of these answers are accepted."*

**Wording rules.** The note never names a tool and never gives a tool's value; anything
about one technology belongs in that tool's card. Word the reason so it does not read as a
rounding instruction: the validator flags "rounded to four decimal places" in a Solution as
a repeated rounding instruction, which is why the area and probability reasons say "already
rounded". For the Welch vs conservative degrees of freedom (11.2) the reason is "technology
finds the degrees of freedom with a different formula than the textbook".

**The one exception** (author, 2026-09-30): a part that teaches a counting method and tells
the student NOT to use a built-in function (3.3 percentile of a value, TB5,7,9 Part 2 and
TB8) keeps only the technology block's own warning and has no note; the function's answer
is not accepted.

**Every accepted route must actually be accepted and checked against every distractor** at
Tolerance 0 (`tolerance_check.py` holds only the answer shown as correct to the technology
twin; the second answer is the other route by design).

This OVERRULES, for any question with a table or hand route: the "one full unit of
Tolerance when a table read-off and technology can differ" rung below (the second answer
replaces it); the earlier "no note when every route agrees" (2026-09-21); and the retired
note forms ("The table gives X and technology gives Y; either is accepted.", "Each
method-consistent value is accepted as correct.", "Answers found with the table or with
technology may differ slightly..."). The binomial and Welch cases follow the same two
notes.

## When the hand and technology answers differ: which one shows, and the closing line
## (author, 2026-10-15 and 2026-10-17)

- **The technology answer is the one shown as correct** (first in `answers`,
  `isCorrect: true`); it is the more accurate one. The hand (table/book) answer is
  the extra accepted answer at credit 100.
- **The closing line gives both** when they differ in that iteration and says which
  is more accurate; when they match it gives the one answer.

## Two Solution views when the methods use different formulas (author, 2026-10-15/16)

When the book's hand method and technology use different formulas (conservative df
against Welch's df in the two-sample t), the Solution gets two views, with the hand
view open by default. For the two-sample t the view tabs are named **"Conservative
Degrees of Freedom"** and **"Welch's Degrees of Freedom"**, not "By Hand" and
"Technology". When they agree (pooled n1 + n2 - 2), the book solution comes first,
then the technology lead-in and the tech block. When tools differ only in dropping,
rounding or keeping decimals (Welch df truncated or kept), choose iterations so
every tool gives the same rounded answer; each card shows its own full-precision
value and says why it differs.

## Confidence-interval questions (author, 2026-10-16)

A multi-part interval question (critical value, standard error or margin of error, then
the interval) follows five rules. They come from the BEG 3e 9.2 code-based questions,
whose margin-of-error steps asked for six decimal places, a leftover from intermediate
working, while the book already rounds the standard error like the interval.

1. **Report every computed earlier quantity like the interval.** The standard error and
   the margin of error (E) take the interval's decimal places. The interval is rounded:
   - **from summary statistics:** to the same decimal places as the given statistics;
   - **from raw data:** to one more decimal place than the data (whole-number data gives
     endpoints, E and the standard error to one decimal place). In code, pass
     `raw_data=True` to `precision_for()` / `precision_for_step()`.

   **The critical value is the exception:** it stays at three decimal places, as the t and z tables print it (t = 2.473 rounded like a whole-number
   interval would be 2, which is useless).
2. **The interval part tells the student to keep full precision.** Its statement reads,
   for example: *"Construct the 98% confidence interval. Use full precision, or at least
   six decimal places, in your calculations, not the rounded answers from the previous
   parts. Round your answers to the nearest integer."*
3. **The interval Solution uses the full-precision values from the earlier parts**, not
   their rounded answers and not the whole formula again. It opens with one sentence that
   repeats the ask, then lists the values as bullets:

   > *Use the full-precision values from the previous parts, not the rounded answers:*
   > - *Point estimate: -17*
   > - *Margin of error: E = 24.3843768 (approximately)*
   >
   > *Subtract the margin of error from the point estimate for the lower endpoint, and add
   > it for the upper endpoint.*

   The earlier part's Solution must therefore show that full-precision value before its
   rounded answer, so the interval part has something to point back to.
4. **The final answer sentence ("Therefore, ...") gives the hand answer, and the
   technology answer too when it differs** in that iteration. Each route is its own 100%
   answer (dual-CA, Tolerance 0).
5. **The last note** in the interval Solution is always:

   > *"Note: The hand calculation and technology may give slightly different answers
   > because technology keeps all of its decimal places. The more decimal places you keep
   > in the intermediate steps, the closer your hand answer will be to the technology
   > answer. Both answers are accepted."*

**What this overrules.** The former house default of four decimal places for a margin of
error computed from a formula, and "one more decimal place than the data" for the standard
error (both rows now read "matches the interval" in `references/QUANTITY_DEFAULTS.md` and
`scripts/quantity_defaults.py`). For the **interval part only**, rule 5's note replaces
notes 1 and 2 of "The method-difference note" above. The earlier parts keep those notes.

## A later part that uses an earlier part's answer (author, 2026-10-19)

The confidence-interval rules above are one case of a general rule: **whenever a part
computes with an earlier part's answer, the earlier answer is an intermediate value for
that part, and the book's rule applies: keep at least six decimal places.** Any question
type, not only intervals. Source: DIS 4e 16.1.12 (BEG3 10.5 case 46), whose Part 2
chi-square multiplied Part 1's variance rounded to three places (2.590 for 2.589505), so
the key was off by up to 0.003 in 36 of 50 iterations, and its Step-By-Step told students
to keep six places for the mean but rounded the variance to three and then used it.

1. **The earlier part keeps its own rounding.** Part 1 asks for the variance to three
   places, so its answer, its Solution's closing line and its own Step-By-Step part stay at
   three places. In that part the intermediate value is what it computes FROM (the mean,
   the sum of squares), which is the one shown to six places.
2. **The later part's question carries the note:** *"Use full precision, or at least six
   decimal places, in your calculations, not the rounded answer from the previous part."*
   (plural, "answers from the previous parts", when it uses several).
3. **Its Solution and its Step-By-Step say what to use:** *"Use the full-precision value of
   the sample variance from the previous part, not the rounded answer: s² ≈ 2.589505."*
   (Step-By-Step: *"Use the full-precision value of the sample variance, s² ≈ 2.589505, not
   the rounded answer from the previous part."*), and the formula line shows that value.
4. **Store the full-precision value in its own column** (six places), and compute the later
   part's key from it, never from the rounded answer column.
5. **Tolerance 0** when every route then rounds the same; check the distractors at 0.

The interval-specific pieces (bullets of values, the closing note) stay in the section
above; this section is what every other multi-part calculation follows.

## The tolerance rule (Elite, 3.3.RD1/RD2/RD3, 2026-09-25; author confirmed)

> **Overruled in part (author, 2026-09-30):** where a table or hand route rounds to a
> different answer, that route is a second 100% answer and the Tolerance stays "0" (see
> "The method-difference note" above). The one-unit rung below is kept only for a question
> with no second route to add.

**Two settings only:**

| every route to the answer | Tolerance |
|---|---|
| rounds to the SAME displayed value (one route, or several that agree) | **`0`** |
| can land one unit apart in the last place (table read-off vs technology) | **one full unit**, `10^-dp` (`0.0001` at 4 dp) |
| lands on genuinely different values | one 100% answer per route (dual-CA), Tolerance `0` |

**Why the half unit is gone.** Elite tested it live in QB: with `DecimalAccuracy`
`2` and no tolerance, an answer of 2.69 already accepts entries from about 2.685
to 2.694, because QB reads the entry at the stated decimal places before
comparing. A half-unit tolerance (`0.005` at 2 dp, `0.00005` at 4 dp) therefore
adds nothing. The legacy BEG3 bank agrees: of about 350 scraped free-response
answers carrying settings, the SME authors used the half unit on exactly one;
they used `0` on about 80 single-route answers and one full unit or wider on the
rest. **This supersedes** the half-unit rung of the old ladder everywhere in this
skill, `references/TOLERANCE_DECIMALS.md`, `references/QUANTITY_DEFAULTS.md`,
`references/METHOD_DIFFERENCES.md`, the review rubric and the checker, and the
author's earlier ruling that "half a unit stays."

**What a band actually buys, tested live 2026-09-25 (Hala).** The open question
above is now answered, in both directions.

Rounding happens first. On `BEG 4e 3.3.RD1` step 1 (`DecimalAccuracy 2`,
`Tolerance 0`), an entry of `0.78899` was accepted against a correct answer of
`0.79`, and `0.574` was rejected against `0.58`. So QB rounds the entry to the
stated places and then applies the band.

Which means the band is counted in WHOLE STEPS of the last place, never in
fractions of one. Rounded entries are multiples of `10^-dp`, so any tolerance
below one full unit accepts exactly the set that `0` accepts: `0.005` at 2 dp is a
no-op, and so is every other half-unit value. That is the arithmetic reason the
half unit never did anything.

And a band of one full unit or more DOES widen, by that many steps on each side.
On the live `BEG 3e 6.4.32` (`DecimalAccuracy 1`, `Tolerance 0.1`, correct `74.3`
from the table, technology `74.2`), an entry of `74.4` was accepted. No route
reaches `74.4`. In four of that question's fifty iterations the value one step up
is a listed distractor, so the band is scoring a wrong answer 100 today.

**A band is symmetric; route divergence usually is not.** That is the trap in
6.4.32. The table rounds up and technology rounds down, so the band is needed on
the low side only, but it opens the high side by the same step and the distractor
walks in. When the two routes sit one step apart, do NOT reach for a band. Store
both as accepted answers at credit 100 and leave the tolerance at `0`.

Still true, restated in the units that matter: the band must be smaller than the
distance from the correct rounded value to the nearest distractor's rounded value,
in every iteration.

### Earlier history: Tolerance ZERO on a single-route answer (Elite, 2026-09-10)

`tolerance_check.py` treats a missing tolerance as `tolerance-missing` and the
half-a-ULP value as the floor — at 1 dp that floor is exactly **0.05**. That ladder
exists because 6.3.TB5 shipped with a tolerance that accepted 3-decimal answers on
a 4-decimal question, so do not weaken it in general.

But the ladder is about **route divergence**: the band exists so a student who read
a table and a student who used a calculator both land inside it. When there is only
ONE route to the answer, there is nothing to diverge, and a band on top of
`decimalAccuracy` only widens what is accepted.

**Ruling on 2.1.RD3 Step 1** (class width = range ÷ classes, rounded up, 1 dp):
Elite asked for the 0.05 to be removed because the accuracy setting already rounds
the entry before comparison. It was set to `0` in both places — `metadata.Tolerance`
and the correct answer's own `tolerance` — and Hala confirmed keeping it.

So the shape of the rule:

| the answer can be reached by | tolerance |
|---|---|
| a table read-off AND technology | one full unit — the 1-ULP table band (the half-ULP rung is retired, see above) |
| **arithmetic only, one route** | **`0` is correct**; `decimalAccuracy` is doing the work |

`validate_format_b.py` still emits `tolerance-missing` as a WARN on the zero case,
and its own message carries the carve-out — *"Fine if only one route reaches this
answer"*. **On a single-route question that WARN is expected and should not be
"fixed" back to 0.05.** Set it to zero deliberately, and leave a reviewer no reason
to reverse it.

## A tool's displayed decimals must not double-round (author, 2026-11-15)

A card's Result is what the tool SHOWS, and a student rounds that shown value to the stem's
places. When the tool's default display carries only one or two places more than the stem asks
for, rounding the display can land one unit off the key (Minitab 1 Variance shows the interval
to about three significant figures: 30.25 for 30.246, which rounds to 30.3, not 30.2). Fix it in
the card, never in the key:

- **Minitab:** the tool has the setting. **A Minitab card that reads a Stat output table**
  (Display Descriptive Statistics, 1-Sample Z/t, 1 Variance, 2-Sample t, Paired t, 2 Variances, a test's Test table, ANOVA,
  Chi-Square tables) **gets the step, before the read step, unless the captures show at least
  two more places than the key in every version; when in doubt, add it** (Hala 2026-11-21,
  Minitab decimal-places audit, `QB-source/Claude outputs/Minitab_decimal_places_audit_2026-11-21.html`).
  Minitab picks an output table's places from the data (Hala's 1 Variance capture: (327, 551)
  by default, (326.5268, 551.1692) at Custom 4; 11.3.TH1's T-Value 8.08 by default), so one
  version's capture does not tell the default for another. 1/2 Proportions print 6 places. QB wording, as approved in 7.2.CQ5 / 8.5.CQ5: "In the output,
  click the arrow at the top-right of the <table> table and choose **Table Options**;" then
  "Under **Column Options**, set **Decimal places** to **Custom**, N, and press **Enter**;". OT panels use one step:
  "In the output, click the arrow at the top-right of the <table> table, choose **Table
  Options**, and under **Column Options** set **Decimal places** to **Custom**, N and press **Enter**." (The table keeps its old places until Enter: OT walk 11.6 F3, 2026-12-05.) Name the
  table when the output has more than one (Estimation for Difference, Test). Pick N = the
  key's places + 2, at least 4; the card's Result then shows the value at N places, and the
  build asserts it rounds to the key in EVERY version (6 was needed for the BEG3 8.5 intervals
  at three places). In OT and the Function Finder, OK stays in the step that filled the dialog
  ("click **OK** in both dialogs"), never its own step. Cards that read Calc > Probability
  Distributions or the Calculator (about 6 significant figures) do not need it, unless the
  integer part leaves fewer than key + 2 decimals (5.1.4: 863.155; there a Format Column step
  sets the decimals; check: OT `_build/mt1_reach.py`). Where it is:
  OT 8.3.4, 8.5.4, 8.5.5, 9.2.1, 9.3.3, 9.3.4, 9.5.2, 9.5.3 and all Ch 10-11 tests; the Function
  Finder's t-Interval, CI for a standard deviation and variance, two-sample t-intervals and
  every test card; QB 7.2.CQ5, 8.5.CQ5, 8.5.RD1, 9.2.TH1, 9.3.TH1, 11.3.TH1 and the BEG3 8.5 and
  9.2 rebuilds; the Technology Answers templates built from them. Never write that Minitab
  "shows N decimal places": it is a default.
- **Other tools:** widen the display the tool's own documented way (SPSS Variable View
  Decimals, Excel cell format) before falling back to accepting the tool's answer as an extra
  100% answer (the TI-84 last-digit and JMP four-decimal cases, where no setting exists).
- **SPSS Frequencies (tested in SPSS 2026-11-16, BEG3 8.5):** the Statistics table prints the
  standard deviation to the data variable's Decimals plus 3 (typed data defaults to 2, so
  .41662) and the variance to 3 places whatever the Decimals (.002 for 0.002020; Descriptives,
  Means and Explore print it the same). A card whose Result needs more ends with the 5.1 card's
  step: "To see the decimals, double-click the table to open it in the **Pivot Table** window,
  select the **Variance** (or **Std. Deviation**) cell, and set **Decimals** to 6 on the **Cell
  Format** tab of the side panel." (SPSS 32 has no Cell Properties; OT walk 11.2.2, 2026-12-03.)
- **JMP Distribution (tested on 203 versions, 2026-11-16):** Summary Statistics shows 7 decimal
  places and the Confidence Intervals table 6, trailing zeros dropped (0.416619, 0.275458). A
  card's JMP Result uses those rules, not a count of significant figures.
- **Desmos:** shows 12 significant digits of its own double arithmetic; an endpoint the student
  divides in Desmos uses the critical value as Desmos displays it.

A build that asserts "every tool's Result rounds to the technology key" catches this; never drop
a tool from that assertion to make it pass. The **tool check** (`hawkes-qb-rebuild`, Finishing
a lesson) runs the cards in the real tools and catches a Result that is right but shown with
digits the tool does not print.

## Wrong answers when two routes are accepted (author, 2026-11-16)

When the table answer and the technology answer are both 100%, a student can make the SAME
mistake from either route, and the two give different numbers. Store each mistake from BOTH
routes, with the same feedback:

- Each listed mistake that uses the critical values (endpoints swapped, no square root or
  square roots taken, n in place of n − 1, α in place of α/2, s in place of s², the other
  confidence level) gets a twin from the other route's critical values.
- A mistake only one route can make keeps one entry (the row for df = n, the farther row, one
  row alone at a halfway df: the table only).
- Where both routes give the same numbers at the question's decimals, or the twin would equal a
  correct box or another listed mistake (a different feedback), the twin slot repeats the
  mistake. The validator does not flag two equal wrong answers.
- **This applies whenever both routes are accepted, also when they give the same key**
  (clarified 2026-12-05, 9.2.RD1 finish walk). The key can agree while a mistake does not: in
  9.2.RD1 the pooled key was the same from the table t and technology's t, but the averaged-
  variance mistake gave 47.45 / 47.44 (v6) and the z mistake 59.87 / 59.86 (v8). Compute every
  mistake from both routes in every version; add the twin column wherever they differ.

**Why:** in the BEG3 8.5 live test (2026-11-16) a student who forgot the square root after
reading the table got only the general feedback, because the stored mistake held the
technology numbers (21.9043, 72.3469 against the table's 21.9045, 72.3436). The build scripts,
the validator and the practice student all passed it. The practice student (`variance_ci`)
now works each mistake from the other route as well and reports "(the same mistake from the
other route) gets only the general feedback"; that note on a question with two accepted routes
is a defect to fix, not background.

## Guardrails learned the hard way

- **Compare the ROUNDED values, not the raw ones.** QB rounds the entry to
  `DecimalAccuracy` before it applies the band, so the only comparison that means
  anything is between values already rounded to that many places. A distractor
  `0.004` from the correct answer at 2 dp looks safe on the raw numbers and is the
  very same number on screen; no tolerance setting separates those.
- **Never widen tolerance so far that it reaches a distractor.** Measured in whole
  steps of the last place: the band must be smaller than the gap between the correct
  rounded value and the nearest distractor's rounded value, in every iteration. A fat
  tolerance that accepts every technology is worthless if it also accepts a wrong
  answer. If you cannot fit both, the decimal accuracy is too low or the distractor
  is too close -- fix one of those, don't ship the collision.
- **A one-sided divergence needs two answers, not a band.** A band opens both sides
  equally. If the table rounds up and technology rounds down, a band wide enough for
  technology also accepts the step above the correct answer, which is where
  distractors live. Store both routes at credit 100 with the band at `0`.
- **The displayed answer is the technology value, not the table value.** Classic bug:
  binomial `P(X>2)`, n=6, p=0.5 = `0.65625`; table -> `0.6562`, technology ->
  `0.6563`. Store `0.6563`. Then check the step above and below: if neither is a
  distractor in any iteration, `Tolerance 0.0001` accepts the table `0.6562` too and
  is fine. If one of them IS a distractor, the band cannot be used -- store `0.6562`
  as a second answer at credit 100 and set the band to `0`. Storing only `0.6562`
  marks technology users wrong either way.
- **Pooled df is a different procedure, not a co-valid answer.** For an unequal-
  variance two-sample t, the two accepted answers are Welch (all tech) and the
  conservative `min(n1-1,n2-1)` hand rule. `n1+n2-2` (pooled) belongs only to an
  equal-variances question -- don't add it as a third 100% answer unless the item
  explicitly assumes equal variances.
- **Quartiles are not universal.** Excel `QUARTILE.EXC` (the form the Function Finder
  hands out), Excel `.INC` / R default, and the TI-84 / textbook median-of-halves
  rule give three different Q1/Q3 on the same data -> different IQR, fences, whiskers.
  Decide which the question expects and set the accepted answer(s) accordingly.
- **Sample vs population SD** differ by sqrt(n/(n-1)). Tools default to sample (n-1);
  keep the question consistent and don't accept the population value by accident.

## Bundled references

- `references/QUANTITY_DEFAULTS.md` -- **read this first.** What precision the house
  grades each quantity at, how many answers it accepts, and the evidence behind every
  row. Measured from six chapters read live off the platform.
- `references/FUNCTION_CATALOG.md` -- all 55 operations: slug, name, topic/chapter,
  and the copy-ready Excel / R / Desmos syntax. The canonical map of what exists.
- `references/METHOD_DIFFERENCES.md` -- the operations where the 9 tools produce
  DIFFERENT numbers (not just different notation), with the nature of each split and
  which tools land where. Read before setting any tolerance.
- `references/TOLERANCE_DECIMALS.md` -- the tolerance ladder, decimal-place policy,
  dual-CA policy, and the collision rule, with the exact Format B metadata to write.

## Deliverable checklist

- [ ] Named the quantity and took its precision from `QUANTITY_DEFAULTS.md` BEFORE
      computing -- and never shipped a `fallback` precision without an author's say-so.
- [ ] Ran `tech_answers.py` (or `plan`) on the real inputs -- for every iteration.
- [ ] `collision_free: true` for every iteration.
- [ ] `DecimalAccuracy` 2-4; `Tolerance` set from the actual spread (both strings) on
      the step `metadata`.
- [ ] Correct answer = technology value, rounded HALF-UP.
- [ ] Dual-CA added (both `credit: 100`) iff the engine flagged
      `dual_correct_answer: true` and both routes are legitimate for the item.
- [ ] Solution names the accepted values when there are two.
- [ ] Method OK'd by a person BEFORE the iterations were built (method card,
      `hawkes-qb-authoring` intake item 6), and the TI-84 or hand check of one
      iteration asked for after the build (`hawkes-qb-rebuild`, "The sign-off").
      This skill's engine checks the arithmetic on every iteration; it cannot
      check the setup it was given.
