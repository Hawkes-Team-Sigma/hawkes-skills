---
name: hawkes-tech-capture-r
description: "Produce NEW R (RStudio console) screenshots for Hawkes stats lessons. Takes a chapter's question list (PDF, Word, Excel, or an existing spec_chNN.csv) and emits a ready-to-run r_chNN.csv plus the double-click .bat, with the region-to-command translation done for you. Use for \"make the R screenshots for chapter 6\", \"which R command for a right-tail normal\", \"build r_ch07.csv\", \"R shots for DBS chapter 3\", \"the R console shows the wrong value\". Tool #2 of the nine-tool capture family; the widget it feeds is built by hawkes-other-technologies-widget."
---

# R screenshot production

> **NO CLAIM WITHOUT EVIDENCE (binding, Hala, 2026-11-04).** Every statement about what a
> tool does, cannot do, shows or rounds -- in a step, a "Be aware!" note, a Result line, an
> alt text, a plan or a reply -- must have one of two kinds of evidence BEFORE it is written:
> **(1) a source** (the vendor's own documentation, quoted and listed in `tool_docs.py`), or
> **(2) a test Hala has seen and approved** (a capture or probe of the live tool, shown to
> her). A screenshot of the default view is NOT evidence of a limit: "SPSS reports the p-value
> to three decimal places" shipped on 5 panels and 3 Finder cards from default-format captures,
> and was wrong (the Pivot Table window's Cell Format tab > Decimals shows more). Text already in a panel,
> a plan or an earlier session is not evidence either -- check it before copying it. When
> there is no evidence, do not write the claim: say it is unverified and ask. A source list
> under a note must actually support that note.
> Hawkes's own Stat Tool is ours: when a page lacks something a card needs (a raw-data input),
> add it to the tool and test it -- do not write a workaround note on Hala's behalf.

> **BATCH A TOOL FOR THE WHOLE CHAPTER (binding, Hala, 2026-11-04).** Run each tool ONCE
> per chapter: every card, both methods, both tails, in one spec and one run, then ONE
> combined preview. Never one card for one tool at a time ("running one function one tool at
> a time is stupid ... we used to run a whole tool batch for all the chapter"): on chapter 10
> it meant a fresh sign-in or SmartView setup per card. `_build/make_ch10_ff_bats.py` writes
> "Capture <Tool> Ch10 Finder (double-click me).bat" for all nine tools -- copy it for the
> next chapter. When Hala says to run to the end without asking, do not stop for approvals.



## STOP — the process is already established; do not re-derive it

Read BEFORE writing or debugging any capture code:

- `_build/CAPTURE_PLAYBOOK.md` — the patterns that transfer across all nine tools
- this tool's own script docstring — its hard-won rules
- the tool's map file where one exists (e.g. `rguroo_univariate_map.py`, `spss_spec.py`)

Most-skipped rules: **click for REAL** (SmartClient/`.click()` is a no-op on
`ImgButton`/`ToolStripButton` — use the `eventproxy` id or the accelerator);
**`insert_text` not `type`** into editor-like targets; **wait on conditions and
verify the VALUE**, never a fixed sleep or "the call returned".

Learn something new about the tool? **Write it back** into the playbook or the
map. The next chapter must read it, not rediscover it.

**Question list in → capture CSV + runner out.** The capture driver already exists
(`r_capture.py`, Playwright against the real RStudio console on posit.cloud). This skill
produces its input.

Works for any function, including ones nobody has captured before.

## The pipeline

```
  question list (PDF / Word / Excel)   OR   an existing spec_ch<NN>.csv
        |
        v
  spec_ch<NN>.csv        slug, function, region, params, expected
        |   python make_r_csv.py spec_ch06.csv --bat 06 --build build_ch6_otech.py
        v
  r_ch06.csv  +  Capture R Ch06 (double-click me).bat
        |   run on Windows, sign in to posit.cloud, open the RStudio project
        v
  r_shots/<slug>.png  ->  build_ch<NN>_otech.py inlines it into the widget
```

## The spec is shared — check before you write one

`spec_ch<NN>.csv` is **tool-neutral**. If Excel, Minitab or Rguroo already did this chapter,
that file exists — use it rather than re-reading the questions. Same spec means the answers
cannot disagree between tools.

| Column | What goes in it |
|---|---|
| `slug` | `ex_6_2_10b` |
| `function` | `normal`, `norminv`, `binomial`, `poisson`, `hypergeometric`, the counting and confidence-interval families — run `--functions` for the full list |
| `region` | `lt` `le` `gt` `ge` `eq` `between` `outside` — **as the lesson writes it** |
| `profile` | normal only: `z` `x` `xbar` `phat` `cc` (affects note wording only) |
| `params` | `key=value;key=value` |
| `expected` | the answer at full precision |
| `label` | optional wording override |

## The rule that matters most

**Read the region off the lesson, then let the generator pick the command.** An upper tail is
a complement — `1 - pnorm(-1.37)`, never the bare `pnorm`. That mistake shipped Example
6.2.10b as `0.0853` instead of `0.9147`. If the source is ambiguous about the tail, **ask**.

## Command map

| Function | R | Notes |
|---|---|---|
| normal, standard | `pnorm(z)` | `1 - pnorm(z)` for an upper tail |
| normal | `pnorm(x, mean, sd)` | |
| normal, between | `pnorm(hi, m, s) - pnorm(lo, m, s)` | wrap in `1 - (...)` for outside |
| inverse normal | `qnorm(area)` / `qnorm(area, mean, sd)` | |
| binomial | `dbinom(x, n, p)` / `pbinom(x, n, p)` | |
| poisson | `dpois(x, lambda=m)` / `ppois(x, lambda=m)` | keyword `lambda=` is the house style |
| hypergeometric | `dhyper(x, k, N-k, n)` / `phyper(...)` | see the trap below |
| combination / factorial | `choose(n, r)` / `factorial(n)` | a permutation is written `n!/(n-r)!` — R has no `nPr` |
| `invt` | `qt(area, df)` | `lower.tail=FALSE` for a right tail |
| `moe` | `qnorm(1-(1-c)/2) * sigma/sqrt(n)` | `qt(..., n-1)` when `s=` is given instead |
| `meanci` | `xbar -/+ <the moe expression>` | `side=lower\|upper` |
| `propmoe` | `qnorm(1-(1-c)/2) * sqrt(p*(1-p)/n)` | |
| `pointest` | `x/n` | |
| `minn` / `minnmean` | `ceiling(...)` | rounding up is part of the answer |
| `chisqcrit` | `qchisq(area, df, lower.tail=FALSE)` | |
| `varci` | `(n-1)*s2/qchisq(tail, n-1, lower.tail=FALSE)` | wrapped in `sqrt()` when `sd=yes` |

**Confidence intervals (chapter 8).** R has no `CONFIDENCE.NORM`/`CONFIDENCE.T`, so a
margin of error is written out as *critical value × standard error* — which is the
expression the lesson itself shows. Two things follow from that:

- `qnorm`, `qt` and `qchisq` all take the area to the **left** by default. The book states
  chi-square critical values as the area to the **right**, so those carry
  `lower.tail=FALSE` rather than being rewritten as `1 - area`: the number in the command
  then matches the number in the lesson.
- A `varci` interval is asymmetric — **one spec row per endpoint**, not one per interval.

**Two traps the generator handles:**

1. **Discrete boundaries.** `pbinom`/`ppois`/`phyper` are all `P(X <= k)`. So `P(X >= 4)`
   becomes `1 - pbinom(3, ...)` — the number drops by one, the note still reads `P(X >= 4)`.
   Continuous distributions are never shifted.
2. **Hypergeometric argument order.** R's `dhyper(x, m, n, k)` is x, successes-in-population,
   **failures**, draws. The spec carries `N` (population) and `k` (successes), so the second
   argument is `k` and the third is `N - k`. Getting this backwards is silent and wrong.

## Generate

```
cd BEG/<TITLE>/learn-screen/Other_Technologies/_build
python make_r_csv.py spec_ch06.csv --bat 06 --build build_ch6_otech.py
```

**It refuses to write unless every row verifies.** Each probability is computed twice — from
the region as stated, and by evaluating the generated R command — and must agree. Neither
route uses an answer key, so it works for functions never captured before.

## Capture

Double-click `Capture R Ch06 (double-click me).bat` on **Windows**. A browser opens; sign in
to posit.cloud, **open your RStudio project so the console is showing**, then press Enter.
This skill cannot run the capture — say so plainly.

## After the run

- Output: `r_shots/<slug>.png` plus a `<slug>.b64.txt` twin.
- **Look at the contact sheet** — `python make_contact_sheet.py <nn> output`. R has **no
  automatic value check** at capture time; the console output is the evidence.
- **Long commands get clipped.** The screenshot is a fixed-width crop, so a long command runs
  off the edge. Split it across short lines — that is what `Fix R cutoffs Ch3` did for
  3.3.4a/3.3.4b/3.3.8.
- `r_capture.py` uses `keyboard.insert_text`, not `type`, so RStudio's auto-close brackets
  don't double the parens on nested commands. Don't change that.
- 3.3.6 is skipped on purpose — a box plot from a five-number summary has no raw data.

### R QUEUES ITS WARNINGS — flush before clearing (2026-07-28)

R prints pending warnings at the **next top-level command**, not when they occur. Clearing
the console and typing immediately therefore puts the *previous* example's warnings above
this example's output, inside the shot. 3.3.8 came back twice as nothing but

```
Warning messages:
1: In doTryCatch(...) : display list redraw incomplete
2: In doTryCatch(...) : invalid graphics state
```

with its `IQR` and `quantile` results pushed out of frame — left over from an earlier
`boxplot` call. Retrying cannot fix it; it reproduces exactly.

`capture()` now sends a throwaway `invisible(NULL)` **before** `Ctrl+L`, so R prints and
drops whatever it is holding and the clear wipes it. Harmless when nothing is queued. If a
shot ever comes back as warnings, this is the mechanism — do not blame focus.

### Claims about R belong to R's documentation

A panel that says what a function does cites the vendor. `r_quantile_types` and
`r_fivenum_tukey` already exist in `tool_docs.py`; R's `quantile` page is also what sources
SPSS's and Minitab's interpolation type, so one link often settles an argument about three
tools. What does NOT count as a source: our own agreement check across the chapter's
examples. Run it, keep it in a code comment, cite the vendor.

### `--only`, and shot height from the command

- `python r_capture.py r_ch03.csv --headed --only ex_3_1_6,ex_3_1_7` re-shoots just those.
  Fixing three commands used to mean sitting through all seventeen and re-writing every
  PNG, which also bloats the diff.
- The shot used to be a fixed 604x178 box. It is now `178 + 20*newlines + 26*(statements-1)
  + 34*(table() calls - 1)`, because four `table()` outputs need ~12 lines and were simply
  cut off. Long single lines still wrap in the console, so **split a long command across
  short lines** — that also matches how a student types it.

## Environment notes

- Windows, a posit.cloud account, and the RStudio project opened by hand before the run.
- Cannot run in a Linux sandbox — the app is login-gated.
- Set the console theme once in Tools > Global Options > Appearance to match the house look.

## Adding a function the generator doesn't know

Add three things to `make_r_csv.py`: its `params` keys, its R command per region including the
complement form, and its direct-probability calculation in `_direct()`. Skip the third and the
row can't be verified — do all three or none.

## Family

Tool #2 of nine. Shares `spec_ch<NN>.csv` with `hawkes-tech-capture-excel`,
`hawkes-tech-capture-minitab` and `hawkes-tech-capture-rguroo`. Shared contract:
`Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`.

## Console height, and `scale` on a stem-and-leaf (BEG4 ch2, 2026-08-22)

**Size `extra_h` off what R PRINTS, not off the command.** The clip is
`178 + extra_h` px and the estimator counts newlines, `rbind`, statement count --
all properties of the COMMAND. A one-line `stem()` prints one row per stem, so
all three chapter-2 stem captures came back at the 178px minimum showing three
rows of a twelve-row plot. Rule of thumb: `20 * (stems + 4)`. Landed values --
a 4-stem plot `180`, a 12-stem plot `380`. Any `table()`, `summary()` or
`quantile()` row wants the same treatment.

**`scale` is PER EXAMPLE. There is no house default, and R's own default is
right about a third of the time.** `scale` multiplies the plot length: `2`
roughly doubles the rows (splitting each stem), `0.5` halves them. R derives its
default from the range and n, so three examples in ONE section came out three
different ways:

| Example | R's default | Ships with |
|---|---|---|
| magnitudes, n=18, 4 stems | exactly the book's plot | bare `stem(x)` |
| ACT scores, n=20 | SPLITS (`2 | 012344` then `2 | 566779`) | `scale = 0.5` |
| salaries/1000, n=30 | TWO-thousand stems (`40 | 79`, `42 | 57902`) | `scale = 2` |

The salary one is the warning: that example's whole interpretation question
rests on **stem 41 being empty and visible**, and the default merged 40 and 41
into one row and erased it, with no error anywhere. Write down the row layout the
book prints, capture, compare, adjust -- and do not carry a `scale` value from
one example to its neighbour.

**If a spec note and its command disagree, THAT is the bug.** The chapter shipped
`scale = 2` on all three rows while the note for one read "Row 49 must carry nine
leaves" -- which is what the DEFAULT produces. Both could not be true. Resolve it
before capturing, not after.

## Plot rows vs console rows, and the runner that did not exist

A stem-and-leaf PRINTS; it draws nothing. It is a CONSOLE row (`r_ch<NN>.csv`,
`r_capture.py`). Everything that draws -- pie, bar, Pareto, histogram, line -- is
a PLOT row (`r_graph.csv`, `r_graph_capture.py`), because the console is empty
for a plot call.

**Check the runner exists before assuming the chapter is uncaptured.** BEG4 ch2
had complete R specs and zero R captures for one reason: `Capture R (double-click
me).bat` passes `r_ch5.csv r_ch6.csv r_ch7.csv`, and `r_ch02.csv` was never
passed to anything by any bat. Meanwhile the PLOT bat would have captured all
eight chart rows, but its header still claimed it "only ever does ex_3_1_8b" --
written before those rows existed. One missing runner and one stale comment read
as "R cannot do this chapter".

## Base-R plot defaults that do not match a textbook figure

- **`barplot(legend.text=)` draws a stretched legend across the plot** and
  collides with its own labels. Use a separate `legend()` call, and prefer
  `pch = 15` markers over `fill =` boxes, which render as wide bars in a
  short-and-wide device. `horiz = TRUE` on the legend puts both entries on one
  line, which is what stops them overlapping.
- **`pie()` shrinks the circle to fit its labels.** Long category names give a
  thumbnail in a sea of white. Break the label across two lines (`"\n"` between
  name and percentage) and use `init.angle` to rotate equal slices apart -- two
  12.5% slices adjacent will otherwise print their labels on top of each other.
  A legend is NOT the answer: `pie()` centres in a square region, so a
  keyword-placed legend lands ON the circle. The Function Finder's own pie is
  labels-only, and its capture is a CONSOLE shot with no plot in it at all --
  there is no worked pie picture in the repo to copy.
- **`barplot(..., ylim = c(0, max))`** for anything the book draws from zero. A
  cumulative line added to a Pareto is clipped away entirely when `barplot` pins
  the y-axis to the tallest bar -- `cumsum` running to 857 against an axis
  stopping at 200 leaves one speck and no line, and nothing errors.

## Random samples: two methods (BEG4 1.3.3, 2026-10-29)

`scripts/r_ch01.csv` (run copy: `_build/r_ch01.csv`, run with `python r_capture.py r_ch01.csv --headed`)
shoots `sample(1:325, 10, replace = TRUE)` (Method 1, with replacement) and `sample(1:325, 10)`
(Method 2; R's help gives `replace = FALSE` as the default). Two changes to `_build/r_capture.py`
made that day apply to every chapter:

- **The console text is saved beside each picture** as `r_shots/<slug>.console.txt`. A random
  sample has no `expect` value, so this file is the record of what the picture shows; the
  builder writes the picture description from it.
- **With no keyboard** (stdin closed: a batch log, or an agent running it), `get_ready` watches
  for the RStudio console for up to 5 minutes instead of a fixed 60 seconds, so the operator
  has time to sign in and open the project.

## Hypothesis tests: two console shots, and `expect` as R prints (BEG4 ch10, 2026-11-03)

`make_ch10_r.py` writes two rows per example: `<slug>` ends on the p-value
(pnorm / pt / pchisq, or `prop.test(..., correct = FALSE)`, `chisq.test`),
`<slug>_rr` ends on the critical value (qnorm / qt / qchisq with
`lower.tail = FALSE` for a right tail, so alpha appears as the book states it).
Both start from the same given values and test statistic.

**`expect` must be what R PRINTS**: 7 significant figures with trailing zeros
dropped (`'%.7g'`: 2.824370 prints `2.82437`). A prefix of a longer string failed
three shots. In a test's printout (print.htest): statistic 5 significant figures,
p-value 4, `< 2.2e-16` below that. Runner: `Capture R Ch10 (double-click me).bat`.

## Warnings after a fresh sign-in (2026-11-04)

Right after sign-in, "invalid graphics state" warnings still printed under one answer
despite the flush. Look at every picture; retake that row with `--only`.
