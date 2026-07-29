---
name: hawkes-tech-capture-r
description: >
  Produce NEW R (RStudio console) screenshots for Hawkes stats lessons. Takes a chapter's
  question list (PDF, Word, Excel, or an existing spec_ch<NN>.csv) and emits a ready-to-run
  r_ch<NN>.csv plus the double-click .bat, with the region-to-command translation done for
  you. Use for "make the R screenshots for chapter 6", "which R command for a right-tail
  normal", "build r_ch07.csv", "R shots for DBS chapter 3", "the R console shows the wrong
  value". Tool #2 of the nine-tool capture family; the widget it feeds is built by
  hawkes-other-technologies-widget.
---

# R screenshot production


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
