# When the example prints a SUMMARY and asks for a PLOT

Established building BEG4 3.3.6 on 2026-07-28. That example asked students to
draw a box plot but printed only a five-number summary, so **no tool could draw
it**. It shipped as the one steps-only example in ch3, the SPSS rig hard-skipped
it, and its panels quietly implied the tools could work from the five numbers —
all while the textbook's Technology callout promised box plot instructions.

This is a recurring shape, not a one-off. Any example that gives a summary and
asks for a graph hits it.

---

## 1. Find out what each tool ACTUALLY accepts — do not assume "raw only"

The instinct is that every tool needs raw data. **That is wrong**, and the
exceptions are the most valuable panels in the widget, because they answer the
question the book actually asked.

Verified against vendor docs for box plots:

| Tool | From a five-number summary? | Basis |
|---|---|---|
| **R** | **YES** — `bxp()` | manual page is titled *"Draw Box Plots from Summaries"* |
| **Desmos** | **YES**, by construction — `polygon()` | `boxplot(L)` needs a list; `polygon` does not |
| Excel | no | "Select your data … Insert Statistic Chart" |
| Minitab | no | "The worksheet must include at least one column of numeric or date/time data" |
| Rguroo | no | Guide §7.1: "a dataset and at least one numerical variable must be selected" |
| SPSS | no | `bin.quantile.letter` *"calculates the five statistics … used in box plots"* |
| JMP | no | Distribution and Graph Builder both take data-table columns |

`bxp()` takes `stats` as a 5-row matrix in the book's own order — lower whisker,
Q1, median, Q3, upper whisker — plus `n`. It has **no `range` argument**, so the
whiskers are the values you give it and no outlier rule is applied. It draws the
textbook's figure exactly:

```r
z <- list(stats = matrix(c(9, 15.8, 19.5, 23.6, 34), nrow = 5), n = 100)
bxp(z, horizontal = TRUE)
```

**Search for the summary-input function before writing "this tool cannot".**
SPSS's quote is the model for a real negative: the element *computes* the five
numbers, so it demonstrably will not accept them.

## 2. Raw-data panels must SAY they are raw-data panels

Every panel that needs the observations opens with the same first step, citing
its own vendor:

> **These steps use the raw data, not the five-number summary.** This tool
> cannot draw a box plot from 9, 15.8, 19.5, 23.6, 34 alone *(see …)* — it needs
> the 100 individual ages.

Without it, "enter the raw data into C1" reads as though the example supplied
some.

## 3. Build a dataset EVERY METHOD AGREES ON

Do not synthesize data that merely reproduces the book's quartiles under the
book's method — interpolating tools will then draw a visibly different box and
the panel has to explain it away.

**Put each quartile on a PLATEAU of identical values** spanning every position
any method could land on. With n = 100 the quartiles depend only on positions
25/26, 50/51 and 75/76, so making positions 24–27, 49–52 and 74–77 identical
forces exclude-the-median, Tukey hinges, and interpolation types 6 and 7 to
return the same values. Every tool then draws the identical box and the quartile
note's three-way split does not arise for that example.

Verified in five tools independently — Excel, R, Desmos, SPSS, Rguroo.

## 4. CHECK THE FENCES — a summary can imply an outlier the lesson has not taught

3.3.6's original maximum was 42. IQR = 7.8, so the upper fence is
23.6 + 1.5(7.8) = **35.3**, and 42 is past it. **Any** dataset with those five
numbers makes 42 an outlier, and every tool that draws a modified box plot by
default marks it as a point — in a lesson where outliers are not introduced
until 3.3.8.

**Do not switch outlier display off to hide it.** That shows students a plot
they cannot reproduce by using the tool normally. Either the data changes or the
lesson explains the point. Here the authors changed the maximum to 34, which
clears the fence by 1.3, and Excel then reported "Local minimum 9" with outlier
points still ENABLED — the tool finding nothing to flag, on its own.

Rule: **every value must satisfy Q1 − 1.5·IQR ≤ x ≤ Q3 + 1.5·IQR.** Re-check
whenever Q1 or Q3 move, because the fences move with them.

Also worth knowing when a later example genuinely needs whiskers at the
extremes: R `boxplot(x, range = 0)`, Rguroo's Outlier menu → **Extend**, JMP's
**quantile box plot**. **SPSS has none** — `OUTLIERS=OFF` hides the markers and
IBM never says the whiskers then extend, so do not claim it does.

## 5. Decimals may be forced by the summary

With n = 100, Q1 is the average of the 25th and 26th values, so whole-number
data can only produce a Q1 ending in .0 or .5. **15.8 and 23.6 are unreachable
from integer ages.** If an author wants whole-number data, the five-number
summary itself has to change. Raise it before building the dataset.

## 6. Capture settings: show the tool as it ships

Change only what is needed to match the book's orientation.

- Excel's mean ✕ **stays** — it is on by default.
- Rguroo's mean diamond **goes** — its defaults are all unchecked, and the
  book's box plot has no mean marker. Horizontal **on**, because it matches the
  book and is a documented option.

If a panel's caption has to explain away something we switched on, we switched
on the wrong thing.

## 7. Two capture traps that cost real time here

- **A converter that "skips what is already done" keeps the STALE asset.**
  `convert_live_videos.py` skips any slug whose `.mp4` exists, so re-recording
  3.3.6 produced a correct new GIF while the widget kept serving a video with
  the OLD numbers in it. The recorder reported success. **Delete the old output
  before reconverting, and check the timestamp of the file the builder reads.**
- **Know which asset the builder prefers.** ch3's Desmos panel takes the video
  whenever one exists, so a fresh still would have been ignored too.

## 8. Rguroo's "An error occured in svg … Execution halted" is often TRANSIENT

It failed with the correct dialog, with Show Mean off, vertically, with a factor
added, and on Rguroo's **own built-in dataset** — then worked later with no
change at all. If you hit it: change nothing, wait, retry. Numerical Summaries
was unaffected throughout, so do not assume Rguroo is down generally.
