---
name: hawkes-tech-capture-excel
description: "Produce NEW Excel screenshots for Hawkes stats lessons - both the worksheet-formula path and the Data Analysis ToolPak path. Takes a chapter's question list (PDF, Word, Excel, or an existing build_chNN_otech.py) and emits a ready-to-run capture CSV plus the double-click .bat, with the region-to-formula translation done for you. Use for \"make the Excel screenshots for chapter 6\", \"which Excel formula for a right-tail normal\", \"build functions_ch07.csv\", \"Excel shots for DBS chapter 3\", \"the Excel screenshot shows the wrong value\", \"generate the Capture Excel bat\", \"capture the Data Analysis ToolPak output\", \"highlight the mean row in the ToolPak table\". Tool #1 of the nine-tool capture family (Excel, R, Minitab, Rguroo, Desmos, SPSS, JMP, Hawkes, TI-84); the widget it feeds is built by hawkes-other-technologies-widget."
---

# Excel screenshot production

> **Route first:** which Excel route a capture shows comes from `hawkes-tool-excel` (the route
> list keyed to the Function Finder's operations, with each route's Microsoft source and quirks).
> After a capture run, rerun its `build_excel_routes.py` so the row and the where-used index
> pick up the new panel.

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
(`excel_func_shots.py`, real desktop Excel over COM). This skill produces its input, because
hand-typing that input is where every wrong image has come from.

Works for any function, including ones nobody has captured before. That is the point — it is
built for the next title, not for the existing library.

## Excel has THREE capture paths — pick by the shape of the example

| | parameter form | data form | ToolPak form |
|---|---|---|---|
| lesson gives you | named parameters (x, mean, sd) | a column of data | a column of data |
| driver | `excel_func_shots.py` | `excel_data_shots.py` | `excel_toolpak_shots.py` |
| spec | `functions_ch<NN>.csv` | `functions_ch<NN>_data.csv` | `toolpak_ch<NN>.csv` |
| generator | `make_excel_csv.py` | hand-written | hand-written |
| output | `excel_shots/<slug>.png` | `excel_shots/<slug>.png` | `excel_shots/<slug>_toolpak.png` |

The first two are **Method 1** in the lesson (worksheet functions). The third is **Method 2**
(the Data Analysis ToolPak summary table). A descriptive-statistics example can carry both;
the widget then shows a Functions / ToolPak toggle.

## The pipeline

```
  question list (PDF / Word / Excel / build_ch<NN>_otech.py)
        |   you read it, one row per example
        v
  spec_ch<NN>.csv        slug, function, region, params, expected
        |   python make_excel_csv.py spec_ch06.csv --bat 06
        v
  functions_ch06.csv  +  Capture Excel Ch06 (double-click me).bat
        |   run on Windows with desktop Excel
        v
  excel_shots/<slug>.png  ->  build_ch<NN>_otech.py inlines it into the widget
```

Everything downstream of the spec is generated. You never hand-write a formula.

## Step 1 — Read the question list into a spec

One spec row per example. Columns:

| Column | What goes in it |
|---|---|
| `slug` | `ex_6_2_10b` — `ex_<chapter>_<section>_<item>[letter]`, lowercase |
| `function` | `normal`, `norminv`, `binomial`, `poisson`, `hypergeometric`, the counting and confidence-interval families — see the function table below |
| `region` | `lt` `le` `gt` `ge` `eq` `between` `outside` — **as the lesson writes it** |
| `profile` | normal only: `z` `x` `xbar` `phat` `cc` (blank = inferred) |
| `params` | `key=value;key=value` — see the function table below |
| `expected` | the answer at full precision. Required. |
| `label` | optional override of the result wording (`two tails`, `z-value`) |
| `labels` | optional `;`-separated overrides of the input labels in column A |

```
slug,function,region,profile,params,expected,label,labels
ex_6_2_10b,normal,ge,z,x=-1.37,0.9146565,,
ex_6_3_1,normal,lt,x,x=150;mean=250;sd=60,0.0477904,,
ex_5_2_7,binomial,ge,,x=4;n=8;p=0.2,0.0562816,,
ex_6_4_4,norminv,,,area=0.05,-1.6448536,-z value,area to left (one tail)
```

A worked example ships as `hawkes-tech-capture-excel/scripts/spec_example.csv`. Every
capture skill ships a file of that name in the shared spec format; they differ only in
which example rows they carry, so take the one from the skill you are working in.

### Reading the region correctly is the whole job

**Record the region as the lesson states it.** `P(X >= 4)` is `region=ge, x=4` — do not
pre-convert it to `P(X <= 3)`, and do not infer the region from the numbers. If the source
document is ambiguous about the tail, **ask**. This is the one judgement the generator cannot
make for you, and it is exactly what went wrong on 2026-07-15: a spec carrying only `mode=cdf`
with no region shipped every right tail as its complement, and Example 6.2.10b went out as
`0.0853` instead of `0.9147`.

### Function reference

| function | `params` keys | regions |
|---|---|---|
| `normal` (one bound) | `x`, `mean`, `sd` — omit `mean`/`sd` for standard z | `lt le gt ge` |
| `normal` (two bounds) | `lo`, `hi`, `mean`, `sd` | `between outside` |
| `norminv` | `area`, `mean`, `sd` — omit `mean`/`sd` for standard z | none; `label` required |
| `binomial` | `x`, `n`, `p` | `eq lt le gt ge` |
| `poisson` | `x`, `mean` | `eq lt le gt ge` |
| `hypergeometric` | `x`, `n`, `k`, `N` | `eq lt le gt ge` |
| `combination` | `n`, `r` (+ optional `favorable`) | none |
| `permutation` | `n`, `r` (+ optional `favorable`) | none |
| `factorial` | `n` (+ optional `favorable`) | none |
| `special_permutation` | `n`, `groups=1\|4\|2\|2` | none |
| `invt` | `area`, `df` | `left right two between conf` |
| `moe` | `c`, `n`, and exactly one of `sigma=` (z) or `s=` (t) | none |
| `meanci` | `xbar`, `c`, `side=lower\|upper`, one of `E=` / `sigma=` / `s=` (+ `n=` unless `E=`) | none |
| `propmoe` | `c`, `p`, `n` | none |
| `pointest` | `x`, `n` | none |
| `minn` | `p`, `c`, `E` — proportion, ROUNDUP | none |
| `minnmean` | `sigma`, `c`, `E` — mean, ROUNDUP | none |
| `chisqcrit` | `area` (to the **right**), `df` | none |
| `varci` | `n`, `c`, `side=lower\|upper`, one of `s2=` or `s=`; add `sd=yes` for a std-dev interval | none |

**Counting (chapter 4).** A count has no region. Add `favorable=1` to turn it into a
probability — `=B3/PERMUT(B1,B2)` — which is how 4.4.5 and 4.4.6 are stated.
`special_permutation` writes the group factorials into the formula rather than into cells
(`=FACT(B1)/(FACT(1)*FACT(4)*FACT(2)*FACT(2))`), because a word like TENNESSEE has four
letter-groups and the parameter form holds only four inputs. Note `groups` uses **pipes**,
not commas — a comma would break the CSV field.

**Confidence intervals (chapter 8).** A `varci` interval is asymmetric, so it is **one spec
row per endpoint** (`ex_8_5_2a` lower, `ex_8_5_2b` upper), not one row for the whole interval.

**Expect the book and the technology to disagree here, and record both.** The book reads
critical values off a 2-decimal table; Excel computes them exactly. Put the book's answer in
`expected` — the generator's 0.5% band lets it through as a note, and the gap becomes the
widget's method-disagreement note. Integer answers (`minn`, `minnmean`, counting) are checked
**exactly**, because a 0.5% band on 4121 is ±20 and hid the 4118-vs-4121 gap in 8.4.5.

Normal profiles control how the quantity is named in the worksheet and label:

| profile | input labels | label symbol |
|---|---|---|
| `z` | `z` | `z` |
| `x` | `x`, `mean`, `standard deviation` | `X` |
| `cc` | `x (cc)`, `mean`, `standard deviation` | `X` (continuity correction) |
| `xbar` | `sample mean (x-bar)`, `pop. mean (mu)`, `standard error` | `X-bar` |
| `phat` | `sample prop (p-hat)`, `pop. proportion (p)`, `standard error` | `p-hat` |

`python make_excel_csv.py --functions` prints this at the terminal.

## Step 2 — Generate

```
cd BEG/<TITLE>/learn-screen/Other_Technologies/_build
python make_excel_csv.py spec_ch06.csv --bat 06
```

Writes `functions_ch06.csv` and `Capture Excel Ch06 (double-click me).bat`.

**It refuses to write anything unless every row verifies.** For each row it computes the
probability two independent ways — directly from the region as stated, and by evaluating the
Excel formula it just generated — and requires agreement. A region error or a botched discrete
boundary makes them disagree. Neither side uses an answer key, so this works for functions that
have never been captured.

It also handles the discrete boundary shift, which is easy to get wrong by hand: Excel's
cumulative is always `P(X <= k)`, so a lesson's `P(X >= 4)` becomes `1 - P(X <= 3)` — the number
in the worksheet is 3 while the label still reads `P(X >= 4)`. Continuous distributions are not
shifted.

**What this skill does and does not verify.** `functions_ch<NN>.csv` has no
`expected` column and `excel_func_shots.py` has no comparison logic, so the Excel
shots are captured **unverified** — whatever the formula returns is what gets
photographed. (The shared `spec_ch<NN>.csv` path used by SPSS, JMP and the desc
captures does compare against `expected` and re-runs on a mismatch; Excel's does
not.) Two consequences:

- Run `validate_excel_csv.py` before capturing. It is the only pre-capture check
  Excel has, and it reports the missing-`expected` gap.
- The value a student finally reads is gated downstream by
  `hawkes-other-technologies-widget/scripts/audit_other_technologies_rounding.py`,
  which recomputes the answer from this formula and checks the widget's TEXT.
  That is a different surface from the screenshot: Example_5.2.6 had a correct
  Excel picture (0.65625) beside a headline rounded half-even to 0.6562 instead
  of the house half-up 0.6563. For Excel, that auditor is the only value check
  in the pipeline — do not treat a captured shot as a verified one.

Cross-check the file:

```
python validate_excel_csv.py functions_ch06.csv
```

## Step 3 — Capture

Double-click the `.bat` on **Windows with desktop Excel** (Excel for the web will not work).
Excel opens, works through every row, and the widgets rebuild.

This skill cannot run the capture — say so plainly rather than implying otherwise.

## Step 4 — Check the pictures

```
python make_contact_sheet.py <nn> output
```

Look at every tile: labels right, answer visible and not cut off, value matching the lesson.
A value check is not a picture check — a correct number can still sit in a stale or clipped
frame. A missing image is acceptable (the panel falls back to instructions-only). A wrong image
is not.

## Data-form examples

When the lesson hands you a **column of data** rather than named parameters (descriptive
statistics, weighted mean, quartiles), it's the other Excel script:

- input `functions_ch<NN>_data.csv`, driver `excel_data_shots.py`
- columns `slug, data1..data4, r1_label, r1_formula, exp1, ... r5_label, r5_formula, exp5`
- `data1..data4` are semicolon-separated values, one worksheet column each (A–D)
- `rK_formula` references the ranges directly (`=AVERAGE(A1:A7)`); the range must match the
  number of values in `dataK`
- `expK` is verified before the screenshot and aborts the run on mismatch — always fill it in

Formulas seen in use: `AVERAGE`, `MEDIAN`, `MODE.SNGL`, `MODE.MULT`, `MIN`, `MAX`,
`QUARTILE.EXC(range,k)`, `SUMPRODUCT(x,w)/SUM(w)`, and IQR/fence arithmetic referencing earlier
result cells (`=D2-D1`, `=D1-1.5*D3`, `=D2+1.5*D3`).

**`QUARTILE.EXC`, not `QUARTILE.INC`** — they disagree and EXC is the lesson standard. When a
lesson deliberately shows both, the row label must say which is which.

`make_excel_csv.py` covers the parameter form only. Write the data form by hand for now, or
extend the generator when a title needs it in volume.

## ToolPak form — Method 2 for descriptive statistics

Ch3's descriptive-statistics examples teach **two** Excel routes, so both are captured. The
ToolPak driver runs the real `Data ▸ Data Analysis ▸ Descriptive Statistics` and highlights the
row the lesson asks about.

```
toolpak_ch<NN>.csv  ->  excel_toolpak_shots.py  ->  excel_shots/<slug>_toolpak.png
runner: "Capture Excel ToolPak Ch3 (double-click me).bat"
```

**Spec columns** — `slug, data1..data4, labels, highlight, expect, note`

- `data1..data4` — semicolon-separated, one worksheet column each. A header from `labels` goes
  in row 1 so the ToolPak names each output block; this is what makes a four-column example
  (3.1.6, four districts) readable.
- **`highlight`** — the output rows to fill, bold and box, named exactly as the ToolPak writes
  them: `Mean`, `Standard Error`, `Median`, `Mode`, `Standard Deviation`, `Sample Variance`,
  `Kurtosis`, `Skewness`, `Range`, `Minimum`, `Maximum`, `Sum`, `Count`. A question about the
  mean highlights only the Mean row. Names are validated when the CSV is read, so a typo fails
  **before** Excel opens.
- `expect` — `Label=value` checks verified before the screenshot; `Label@N=value` targets block
  *N* of a multi-column example; `NA` means an `#N/A` cell. A mismatch aborts the run.

**Capture the tool's LIMITS, don't hide them.** The ToolPak is sample-only and reports no
quartiles, so it is used for mean / median / mode / variance / SD examples and deliberately NOT
for quartile, five-number, box-plot, IQR or weighted-mean ones. Two Ch3 examples exist to show
the boundary, and their `note` column says so:

- **3.1.6** — highlights Mode across four blocks; District 3's second mode is visibly absent,
  demonstrating "one mode per column" instead of asserting it.
- **3.2.3** — highlights Standard Deviation, which is the *sample* s. The example asks for the
  population σ, so the shot deliberately shows the wrong answer and the panel says why.

### The two findings that cost an afternoon — do not rediscover them

**ADD-INS DO NOT LOAD IN A COM AUTOMATION INSTANCE.** Excel started by
`EnsureDispatch("Excel.Application")` does not load registered add-ins at all. Open Excel by
hand and *Data Analysis* is on the Data tab; let a script open it and the button is absent.
`AddIns(i).Installed` reports the **registry** setting, so it reads `True` throughout and hides
this — and assigning `True` when it already reads `True` loads nothing.

One cause, four different-looking errors, each of which sends you somewhere useless:

| Symptom | The wrong conclusion it invites |
|---|---|
| `Sorry, we couldn't find …\Documents\ATPVBAEN.XLAM` | OneDrive moved the add-in |
| `Cannot run the macro …` | macro security is blocking VBA |
| `DISP_E_BADPARAMCOUNT` at 9 arguments | pywin32 caps `Run`'s arguments |
| `Method 'Run' of object '_Application' failed` | the `Descr` signature is wrong |

Fix: `RegisterXLL` the `.xll` and toggle `Installed = False` then `True` on **both** add-ins
(`ANALYS32.XLL` and `ATPVBAEN.XLAM`). The toggle *is* the load — do not optimise it away.
**Diagnostic worth reaching for early: open the app by hand and compare it with the automated
one.** No property on the add-in object reveals the difference.

**`Descr` takes FIVE arguments**, not the eleven every published example shows:
`Descr(InpRng, OutRng, Grouping, Labels, Summary)` — confirmed on Excel 16.0 build 20228.0. The
11-argument form returns `DISP_E_BADPARAMCOUNT` under both early and late binding. Verify a
signature by running it and reading the sheet, not by trusting documentation.

`probe_toolpak.py` walks seven stages (modules → COM → add-in inventory → force-load → macro
reachable → argument order → output shape) and prints a verdict. **Run it before debugging the
driver.** Two rules it enforces, both learned the hard way: never call an ATP macro with no
arguments to "test" it (it fails inside VBA and raises a modal box that hangs the run until a
human clicks End), and an add-in's VB project lives in `VBE.VBProjects`, never in `Workbooks`.

`excel_toolpak_ui.py` is the fallback for machines where VBA is blocked by policy: it drives the
real dialog with pywinauto while COM still writes the data, verifies, highlights and captures.
Try the macro route first — it is faster and has no UI timing.

## Legibility rules the driver now enforces

Three defects were found only by *looking at the pictures* — the value check cannot see any
of them. `excel_func_shots.py` handles all three; don't undo them:

1. **The formula bar is clipped by the WINDOW, not by a column.** Only ~33 characters fit at
   the default 560pt, so every between/two-tail formula (42–54 chars) came out cut —
   `ex_6_2_10c` shipped reading `=NORM.S.DIST(B2,TRUE)-NORM.S.DIST` and stopping. The window
   now widens past 33 characters (~264pt to the bar, ~9pt/char, capped at 820).
2. **Small answers default to scientific notation**, which contradicts the panel text: the
   widget says `≈ 0.0000005` beside a picture reading `4.81678E-07`. Answers below 1e-4 get a
   plain decimal format.
3. **Column A clipped long labels** at a fixed 24 characters. It now sizes to the longest
   label, floored at 24 so existing chapters keep their layout, capped at 46.

For the ToolPak driver the equivalent is the **label column**: `AutoFit` leaves it too tight
for "Standard Deviation", which is the whole point of the shot, so its width is floored at 19.

When you add a function whose formula is long or whose answer is tiny, these apply
automatically — but check the contact sheet anyway.

## Environment notes

- **Picture size: `--zoom 120`** (Hala 2026-12-13, OT walk 4.5). `excel_func_shots.py` sets no zoom by
  default, and the December runs came out with the grid 1.2x smaller than the August pictures (row height
  24 px vs 29 px); Hala found the older ones clearer. The ch04 bats pass `--zoom 120`; give it to every new
  bat. Sheet zoom does not change the ribbon, which follows the screen setting of the run.
- **Excel 365 only** (Hala 2026-12-05). Hawkes writes and captures for Microsoft 365 Excel. Do not add
  forms, notes or tests for Excel 2021, 2019 or older (OT walk 1.3 idea I7, dropped).
- Windows + desktop Excel. No login, no browser.
- Run on a local folder. OneDrive Files On-Demand placeholders read back empty and cause
  "image file is truncated" during base64 inlining.
- `MODE.MULT` spills downward; formula rows are spaced (`rstep=4`) so a spill never collides.
- `PrintWindow` can return a blank frame; the driver tries three render modes then BitBlt.
- `excel_data_shots.py` sets per-monitor DPI awareness first — don't mix virtualized and
  physical coordinates on a scaled display.
- Excel failing to come to the foreground is harmless.
- A module that reads `sys.argv` at import time will swallow the *caller's* flags when another
  driver imports it. Guard it with `if __name__ == "__main__"`.

## Adding a function the generator doesn't know

Add it to the registry in `make_excel_csv.py`:

1. Its `params` keys and input labels.
2. Its Excel formula per region, including the complement form for upper tails.
3. Its direct-probability computation in `_direct()`, so the verification still has two
   independent routes.

Without step 3 the row cannot be verified, which defeats the guard. Do all three or none.

## Known gaps

1. `excel_func_shots.py` has no expected-value check of its own. The spec's `expected` is
   recorded and used by the generator's verification, but nothing re-reads the cell at capture
   time the way `excel_data_shots.py` does. Porting `check()` from `excel_data_shots.py`
   (lines 152–164) would close it.
2. The data form and the ToolPak form have no generator — both specs are hand-written.

## Family

Tool #1 of nine, and the template for the rest: **one spec, thin per-tool adapters, verify
before capture.** The same `spec_ch<NN>.csv` should feed R, Minitab, Rguroo, Desmos and SPSS
adapters as they are built — that is what stops nine hand-typed CSVs producing nine different
wrong answers. The widget these feed is built by `hawkes-other-technologies-widget`.

## Random samples: two methods (BEG4 1.3.3, 2026-10-29)

`scripts/excel_random_ch01.py` (run copy: `_build/excel_random_ch01.py`) takes both Excel
pictures for a simple random sample of 10 IDs from 1 to 325. Author's decision: students
learn BOTH methods.

- **Method 1, with replacement:** `=RANDBETWEEN(1,325)` in A2, filled to A11. It can repeat,
  so the book's rule (1.3.3 Note: ignore a repeat, generate another number) applies; the
  script fills one more row while column A holds fewer than 10 different IDs.
- **Method 2, without replacement:** `=TAKE(SORTBY(SEQUENCE(325),RANDARRAY(325)),10)`.
- Both pictures are shot at ONE width (the longer formula's), so the Method 1 / Method 2
  toggle does not change size. The script sets DPI awareness itself; without it the window
  came out narrower than asked and the Method 2 formula was cut off in the formula bar.
- Every RANDBETWEEN cell redraws on any recalculation (Microsoft: "A new random integer
  number is returned every time the worksheet is calculated"), so the panel tells the
  student to read the whole list again after filling another row.
- The IDs on each picture go to `excel_random_ch01_log.json`; the builder writes the alt
  text from it.

## Hypothesis tests: two sheets per example (BEG4 ch10, 2026-11-03)

`make_ch10_excel.py` writes the chapter's cards once and splits each into TWO
specs: `functions_ch10*.csv` ends on the p-value (P-value Method, `<slug>.png`),
`functions_ch10*_rr.csv` ends on the critical value (Rejection Region Method,
`<slug>_rr.png`). Each method's answer is the SELECTED cell, so the formula bar
shows that method's formula. A rejection-region sheet must not carry the p-value
or the other way round. Runner: `Capture Excel Ch10 (double-click me).bat`.

- Excel has no one-sample test for summary data, so 10.2-10.5 are the book
  formula with NORM.S.DIST / T.DIST / CHISQ.DIST (p-value) and NORM.S.INV / T.INV /
  T.INV.2T / CHISQ.INV / CHISQ.INV.RT (critical value). 10.6-10.7 use CHISQ.TEST
  with expected counts as formulas, never typed numbers.
- A two-tailed p-value doubles the tail the statistic falls in, as the book does
  (`=2*NORM.S.DIST(B5,TRUE)` when z < 0); the short formula also keeps the frame narrow.
- `excel_data_shots.py` now takes `data1..data8`, a `headers` row (data start in
  row 2; `{r}` is the real row) and `below=1` (results under the table, value in
  the last data column, column D at least). Without `below` a 4x4 table plus its
  expected table came out 1346 px wide and unreadable at 500.
- After a COM crash an orphaned Excel blocks the next run ("can not automate the
  makepy process"). Close only the Excel the crashed run opened (start time vs log).

## Left-tail critical value sheet (2026-11-04)

`functions_ff_chi_crit_left.csv` (=CHISQ.INV(B1,B2), 0.025, df 10 -> 3.246973). The `exp`
column must be a plain number: `np.float64(...)` written into it failed the value check.
