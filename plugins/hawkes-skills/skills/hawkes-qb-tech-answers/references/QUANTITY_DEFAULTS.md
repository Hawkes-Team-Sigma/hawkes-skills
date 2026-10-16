# Precision and tolerance by quantity

Measured from live questions, 23 September 2026. Chapters read off the platform: BEG 3e
3, 6, 8, 9, 10 and 11, plus BEG 2e chapter 8 (still in use). **392 free-response steps
that carry an ask**; the classifier names the quantity on **93%** of them, and where a
step also states its own rounding the table agrees with it **215 times out of 222**.

This file answers one question before any computing starts: **what quantity is this step
asking for, and what precision does the house grade it at?** Once the precision is fixed
the tolerance follows from the routes, and `TOLERANCE_DECIMALS.md` takes over.

Order of operations for a calculation step:

1. **Name the quantity** from the step's own statement (`scripts/quantity_defaults.py`).
2. **Take its precision** — unless the stem states a rounding, which always wins.
3. **Compute every route** (`tech_answers.py`) at that precision.
4. **Set the band** from the routes, by the rule below.
5. **Run the collision check** on every iteration. A hit stops the build.

---

## The band rule — one rule, every quantity

| The routes to this answer | Tolerance |
|---|---|
| All routes agree at `dp` | **`0`** — the decimal accuracy does the rounding (half a unit retired 2026-09-25, see SKILL.md) |
| A printed-table read-off is one of the routes | **one full unit** — `10^-dp` |
| Arithmetic only on values given in the stem | **`0`** — the precision does the work |
| Routes land on genuinely different numbers | **`0`**, and **one accepted answer per route**, each at credit 100 |

Never widen past half the distance to the nearest distractor, in any iteration. When that
is impossible the question changes, not the band.

---

## The table

| Quantity | Precision | Accepted answers | Standing |
|---|---|---|---|
| **Critical value** | **3** | 1 | Measured, 101 steps. 99 stems state three places; two state four and are exceptions to check. |
| **Test statistic** (z, t, chi-square, F) | **3**, or **2** where the stem says two | 1 | Measured, 122 steps. Chapters 9 and 10 are uniformly three; chapter 11 splits 25 at three and 12 at two, and the stems agree with the grading in every case. |
| **Margin of error, recovered from a given interval** | **matches the interval** | 1, band **0** | Measured. `(upper - lower) / 2` on numbers printed in the stem — exact, one route. BEG 3e 8.1 Serial #17 is the only such question in chapter 8. |
| **Margin of error, computed from a formula** | **matches the interval** (summary statistics: their decimal places; raw data: one more than the data) | 1, or 2 when the hand and technology routes round differently | **Author, 2026-10-16** (overrules the former house 4): reported like the interval it builds, as the book already does for the standard error in BEG 3e 9.2 Q1-5. The interval part tells the student to carry full precision, so the rounded margin is never reused. See "Confidence-interval questions" in SKILL.md. |
| **Standard error** | **matches the interval** (summary statistics: their decimal places; raw data: one more than the data) | 1 | Measured, and confirmed by the author 2026-10-16: BEG 3e 9.2 asks for it to the nearest whole number with whole-number statistics and to two places with two-place statistics, exactly the interval's rounding. Not a constant. |
| **Sample mean or proportion, recovered from a given interval** | **matches the interval** | 1, band **0** | Measured. The midpoint of two numbers printed in the stem -- exact, one route, the twin of the margin-of-error row above. BEG 3e 8.2 ESTPRO/16, 50 seeds. |
| **Minimum sample size** | **0**, band `0` | 1 | Measured. Seven live 8.1 cases; every stem says *round up to the next integer* and every answer is a whole number. Never rounds down -- the ceiling is the answer. |
| **Point estimate, computed from a data set** | **one more decimal place than the data** | 1 | Measured, 16 steps. |
| **Point estimate, stated in the stem** | **matches the data**, band `0` | 1 | Measured, 14 steps. *"The mean GPA for 127 residents is 1.6. What is the best point estimate for the mean GPA of all residents?"* The answer is 1.6. Adding a decimal place here invents precision the student was never given. |
| **Confidence interval endpoints** | **summary statistics: their decimal places; raw data: one more decimal place than the data** (the stem wins where it speaks) | 1 per endpoint, both in one step; a second pair when hand and technology differ | The book's reporting rule. Stems legitimately vary (whole numbers, 1, 2, 3) with what is being estimated. The margin of error and standard error follow the interval, not the other way round. |
| **p-value** | **4** | 1, or 2 for a two-sample test with unequal variances | Measured, 7 live steps in chapter 11; every stem states four and every one grades at four. |
| **z-score** | **2** | 1 | Six live steps. Stems say two most often, and two decimals is what the standard normal table carries. Thin evidence — the stem wins wherever it speaks. |
| **Percentage** | **2** | 1 | 33 live steps and **no house convention**: the grading runs 0, 1, 2 and 4 decimals, and only 6 of the 11 stems that state a rounding are graded at it. Two is the commonest where it is set. A percentage is not a probability — it does not take the 4-decimal row. |
| **Probability, area, proportion** | **4** | 1, with a one-unit band where a printed table is a route | Measured, 50 steps. |
| **Quartile, percentile** | **2, or one more place than the data — whichever is larger** | **up to 3** | Measured. Across 300 quartile values from live questions, none needs more than two places on integer data; interpolation lands on quarters. |
| **Mean, median, standard deviation, variance, range** | **one more decimal place than the largest number of decimal places in the data** | 1 | The book's own rule, written into 13 live stems. **Data-dependent — see below.** |
| **Degrees of freedom** | **0**, band `0` | 1 | Measured. The bank only ever asks for ANOVA degrees of freedom, which are whole numbers. **It never asks a student to compute the two-sample value** — see below. |
| **Class boundary, class midpoint** | **one more place than the data**, minimum 1 | 1 | Measured, 22 steps. Boundaries land on halves. |
| **Relative frequency** | **4** | 1 | Measured, 6 steps. It is a proportion. |
| **Cumulative frequency, class width, counts, sample size** | **0**, band `0` | 1 | Measured. Whole numbers, one route. A combination or permutation ("in how many ways...") is a count: BEG 4e 4.6.CQ1 grades two of these to four decimal places. |
| **Minimum, maximum, a data value** | **no rounding**, band `0` | 1 | Measured. Values from the data, graded exactly. |

### The stem always wins

When the step tells the student how to round, **that number is the precision**, and it
outranks this table. It is a promise to the student. Grading at a precision the student
was never told about is the worst defect of this kind: they follow the instruction exactly
and are still marked wrong.

If the stated precision cannot separate the correct answer from a distractor, change the
**distractors** or the scenario numbers. Do not quietly grade at a different precision.

### The two-sample degrees of freedom surfaces in the p-value

There is no objective anywhere in the framework asking a student to calculate the degrees
of freedom for a two-sample t, and no live question does. It is an intermediate, not an
answer box.

Where the split shows up is the **p-value**. BEG 3e 11.2.C5 and 11.2.C13 both say the
variances are unequal, take the degrees of freedom as the smaller of the two values, then
find the p-value with technology — and both already store two p-values at full credit.
So the two-accepted-answers rule belongs to the p-value and the test statistic of an
unequal-variance two-sample test, not to a degrees-of-freedom row.

Both of those questions carry a band of 0.003 on a four-decimal answer, and their two
accepted values sit as little as 0.0005 apart — so the band around one already reaches the
other. That is the shape to avoid: two answers held together by a band instead of kept
apart by precision.

### Degrees of freedom is usually an INPUT

*"Find the value of t for a t-distribution with 12 degrees of freedom"* is a **critical
value** question. Twelve live steps in chapter 8 read this way. Match the degrees-of-freedom
row only when a step actually asks for it.

### A trailing zero is part of the precision

Count the decimal places the data is **printed** with, from the strings in the
iteration table. `float("1.90")` is `1.9`, so any code that parses the number
before counting loses the trailing zero and grades one place short.

BEG 3e 8.2 ESTPRO/3 is the live case. The stem hands the student a margin of
error and asks for the interval:

| Seed | Margin of error, as printed | Graded endpoints |
|---|---|---|
| 1 | `1.90` | 32.10 and 35.90 |
| 2 | `1.4` | 23.6 and 26.4 |
| 3 | `2.30` | 28.70 and 33.30 |

The precision moves between one and two places **within the same question**,
and it moves with the printed form, not the value. A single `DecimalAccuracy`
on that step is wrong for one half of its seeds whichever number is chosen.

### The ask is not always the last sentence, and the scenario is not the ask

Two failures that look like classifier bugs and are really reading-order bugs:

1. **The last clause is usually the rounding instruction**, not the ask.
   *"...What is the minimum sample size required? Round your answer up to the
   next integer."* Reading the final sentence names no quantity at all.
2. **The scenario names quantities the step is not asking for.** A sample-size
   stem says *"they want to construct a 90% confidence interval"* before it asks
   for *n*; an interval stem says *"the margin of error is 1.90"* before it asks
   for the interval. Matching the first phrase that appears picks the input, not
   the output.

So a quantity named as an **input** -- something the stem *gives* the student --
never outranks one named in an **ask verb**. `construct the ... interval` beats a
margin of error mentioned earlier in the same sentence; `minimum sample size
required` beats a confidence interval mentioned earlier. The rules table is
ordered accordingly, most specific ask first.

### The quantity is often hidden inside an expression

A quartile step says *"Calculate the @Expression[38] value of the following data"*, and
`@Expression[38]` is the LaTeX `Q_1`. The word "quartile" never appears. Resolve the
expression references before naming the quantity — doing that took the quartile row from
invisible to 21 matched steps. The same applies to `\bar{x}`, `\sigma`, `s^2`, `\hat{p}`
and `P_{n}`.

### When a step carries no ask

Some steps state a scenario and no quantity — *"Consider the following frequency table..."*.
The ask lives in the answer boxes or in the question above. These are **flagged for an
author, never guessed at**: a default applied to a step whose quantity nobody identified is
the habit this file exists to replace.

### Why the descriptive-statistics row cannot be a constant

The book's rule — *round to one more decimal place than the largest number of decimal places
given in the data* — depends on the data, and iterated questions change their data every
iteration. A single `DecimalAccuracy` on the step is therefore wrong for any iteration whose
data carries a different number of decimals. These steps need the precision **computed per
iteration**, the same way the answer is.

---

## When a question cannot meet its row

When the collision check fails at a quantity's default precision, fix the question in this
order:

1. **Move the distractor.** Usually one distractor in one iteration, and the misconception
   it carries can nearly always be expressed by a value further away.
2. **Raise that question's precision by one place.** Record it as an exception on the
   question, with the iteration that forced it.
3. **Drop the iteration.**

Never lower the precision to make a collision go away — lowering widens the band and brings
more distractors inside it. Two live examples: at three places one question's two accepted
answers become the same number in 36 of 50 iterations, and at two places 31 of its 50
iterations accept a distractor.
