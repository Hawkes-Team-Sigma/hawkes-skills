---
name: hawkes-tech-capture-spss
description: "Produce NEW SPSS screenshots (filled Compute Variable dialog + Data Editor result) for Hawkes stats lessons. Takes a chapter's question list (PDF, Word, Excel, or an existing spec_chNN.csv), writes the shared spec that spss_spec.py reads, and emits the double-click .bat. Use for \"make the SPSS screenshots for chapter 6\", \"which SPSS expression for a right-tail normal\", \"SPSS shots for DBS\", \"the SPSS output shows the wrong value\", \"the Data Editor is showing a stale frame\". Tool #5 of the nine-tool capture family; the widget it feeds is built by hawkes-other-technologies-widget."
---

# SPSS screenshot production

> **NO CLAIM WITHOUT EVIDENCE (binding, Hala, 2026-11-04).** Every statement about what a
> tool does, cannot do, shows or rounds -- in a step, a "Be aware!" note, a Result line, an
> alt text, a plan or a reply -- must have one of two kinds of evidence BEFORE it is written:
> **(1) a source** (the vendor's own documentation, quoted and listed in `tool_docs.py`), or
> **(2) a test Hala has seen and approved** (a capture or probe of the live tool, shown to
> her). A screenshot of the default view is NOT evidence of a limit: "SPSS reports the p-value
> to three decimal places" shipped on 5 panels and 3 Finder cards from default-format captures,
> and was wrong (the Pivot Table window's Cell Format tab > Decimals shows more).
> SPSS 32.0.0.0 (134), live 2026-12-03 (OT walk 11.2.2): double-clicking an output table opens a
> SEPARATE Pivot Table window (it may open on the other monitor). Neither its Format menu nor
> its right-click menu has Cell Properties, and Edit > Options > Pivot Tables has no edit-mode
> choice. Decimals is set on the side panel's Cell Format tab, with the cells selected
> (Ctrl+click the second); it applies at once. Never write the old "Format > Cell Properties" route. Text already in a panel,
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

**Question list in → shared spec + runner out.** The driver already exists
(`spss_shots_capture.py`, pywinauto against real desktop SPSS). This skill produces its input.

SPSS ships **two** images per example: the filled **Transform › Compute Variable** dialog
(the input) and the **Data Editor** showing the answer (the result).

## SPSS is wired differently from the other tools

For Excel, R, Minitab and Rguroo the CSV *is* the instruction set. For SPSS it is not.

`spss_shots_capture.py` takes a CSV path but **only reads the chapter number out of the
filename** — `chapter_of()` regexes `ch0?(\d+)` and never opens the file. That is why the
existing chapter files each have a different shape: nothing consumes them.

The real instructions come from **`spss_spec.py`**, which now reads the shared
`spec_ch<NN>.csv` — the same file that drives the other four tools — falling back to parsing
the `EX` table out of `build_ch<NN>_otech.py` when no spec exists. Both paths were checked
against each other across ch5/6/7: **all 46 examples produce identical expressions, data
values and expected results.**

```
  question list   OR   an existing spec_ch<NN>.csv
        |   write / reuse spec_ch<NN>.csv        <- the shared, tool-neutral spec
        |   python make_spss_csv.py spec_ch06.csv --bat 06 --build build_ch6_otech.py
        v
  spss_capture_ch06.csv (a human record) + Capture SPSS Ch06 (double-click me).bat
        |   run on Windows with desktop SPSS
        v
  spss_shots/<slug>_dialog.png + <slug>_output.png  ->  inlined into the widget
```

Run `python make_spss_csv.py spec_ch06.csv --show` to print every resolved expression and
expected value without writing anything. **Read that before spending a capture run.**

## The expression is decided by the region

| Lesson asks | SPSS expression | Target |
|---|---|---|
| left tail | `CDF.NORMAL(z,m,s)` | `p` |
| **right tail** | `1 - CDF.NORMAL(z,m,s)` | `p` |
| between / two tails | `CDF.NORMAL(z,m,s)` with **two data rows** | `p` |
| inverse normal | `IDF.NORMAL(a,m,s)` | `x` |
| discrete, exactly | `PDF.BINOM/POISSON/HYPER(...)` | `p` |
| discrete, cumulative | `CDF.…(...)` | `p` |
| discrete, upper tail | `1 - CDF.…(...)` | `p` |
| combination / permutation / factorial | `RND(EXP(LNGAMMA(…)))` — see below | `c` |
| critical t (`invt`) | `IDF.T(1-(1-c)/2, df)` | `t` |
| critical chi-square (`chisqcrit`) | `IDF.CHISQ(1-(area), df)` | `chisq` |
| margin of error (`moe`, `propmoe`) | `IDF.NORMAL(…)*sd/SQRT(n)`, or `IDF.T(…)` when `s` is given | `E` |
| interval endpoint (`meanci`, `varci`) | `xbar ± E`, or `(n-1)*s2/IDF.CHISQ(…)` | `endpoint` |
| point estimate (`pointest`) | `x/n` | `phat` |
| minimum sample size (`minn`, `minnmean`) | raw value, **not** rounded — see below | `n` |

**Every SPSS inverse function takes the area to the LEFT.** `IDF.T(prob, df)` and
`IDF.CHISQ(prob, df)` both want the cumulative probability
([IBM](https://www.ibm.com/docs/en/spss-statistics/32.0.0?topic=functions-inverse-distribution)),
while the textbook states t criticals as a tail area and chi-square criticals as the area
to the **right**. The generator converts in one place. **Parenthesise the converted area** —
`area_right` is itself an expression, so `"1-" + "1-(1-0.95)/2"` reads as
`1-1-(1-0.95)/2 = -0.025`, a different critical value entirely. That exact bug was
generated on 2026-07-26 and is why the expression evaluator below exists.

**SPSS has no ceiling function.** `TRUNC` rounds toward zero, so the only exact idiom is
`TRUNC(e) + (e > TRUNC(e))` — which repeats the whole expression three times and is
illegible in the cropped dialog
([IBM](https://www.ibm.com/support/pages/ceiling-or-round-upwards-function-spss-data-transformations)).
So a minimum-sample-size example shows the **raw** value and the widget text carries the
round-up, the way the lesson does: "47.734281 … so at least 48." Excel's `ROUNDUP` and R's
`ceiling()` are single tokens, so those panels show the integer. The difference is
deliberate and belongs in the widget's method note.

**Counting has no built-in function in SPSS.** No `nCr`, `nPr` or factorial. The Function
Finder's documented route is a log-gamma expression, since `LNGAMMA(n+1)` is `ln(n!)`,
wrapped in `RND()` to land on the exact integer:

```
C(7,3)      RND(EXP(LNGAMMA(7+1) - LNGAMMA(3+1) - LNGAMMA(7-3+1)))       = 35
P(18,3)     RND(EXP(LNGAMMA(18+1) - LNGAMMA(18-3+1)))                    = 4896
9!/(1!4!2!2!)  RND(EXP(LNGAMMA(9+1) - LNGAMMA(1+1) - LNGAMMA(4+1)
                      - LNGAMMA(2+1) - LNGAMMA(2+1)))                    = 3780
```

A `favorable` in the spec turns the count into a probability: `1/RND(EXP(...))`.

**A right tail must be the complement.** On 2026-07-15 a hand-made CSV carrying only
`mode=cdf` with no region shipped every right tail as the bare CDF — Example 6.2.10b went out
as `0.0853` instead of `0.9147`. Deriving the expression from the region is what prevents it.

**Between and two-tail examples get two data rows.** SPSS shows both raw CDFs and the widget
text does the combining. Discrete lower bounds shift as everywhere else: `P(X >= 4)` becomes
`1 - CDF.BINOM(3,…)`.

**Hypergeometric argument order is SPSS's own:**
`PDF.HYPER(quantity, total N, sample n, successes k)` — not the same order as R's `dhyper`.

## The expression is evaluated before anything is written

`spss_spec.verify()` parses the generated SPSS expression and computes it the way SPSS
would; `make_spss_csv.py` writes nothing if it disagrees with the expected value.

This exists because SPSS was for a long time the one tool **without** a second route.
Excel and R compute the answer twice — from the region, and by evaluating the command
they just generated — so a typo in the command text cannot survive. SPSS's `expected` was
computed *alongside* the expression from the same variables, so the expression text itself
was never checked. The first ch8 run produced `IDF.CHISQ(1-1-(1-0.95)/2,14)` and nothing
objected; it was caught by reading the output. Don't rely on that.

SPSS and Python agree on `**` and on operator precedence, so the evaluator only has to
rename the dotted function names. If you add an SPSS function, add it to `_SPSS_FNS` in
the same commit — an unknown name makes `verify()` fail loudly, which is the right way
round.

## SPSS DOES report a population sigma — never write that it doesn't

**Settled 2026-07-28 (Hala), verified in SPSS 31 on the author's machine. Do not reopen.**

`Analyze › Descriptive Statistics › **Population Descriptives**` is a real procedure. Its
dialog says *"Statistics are calculated assuming a population rather than a sample"* and its
output table carries the footnote *"Standard Deviation and Variance use N, not N-1, in the
denominator."* The status bar shows it running as `STATS POP DESCRIPTIVES`.

So the following sentences are **banned** from any panel, lead, or step:

* "SPSS Base has no population-σ option"
* "SPSS computes only the sample standard deviation"
* anything else that treats *the DESCRIPTIVES procedure divides by n−1* as *SPSS cannot do
  population sigma*. The n−1 fact is true of **DESCRIPTIVES only** and is not evidence about
  SPSS as a whole.

This is a specific instance of the general rule already in
`SPSS_builtin_vs_formula_AUDIT.md`: **confirm absence against SPSS's own menus before
claiming it.** A panel that says SPSS *can't* do something is a claim requiring a screenshot,
not an assumption.

### The weighting caveat (also verified, same day)

Population Descriptives counts **weighted** cases. For a discrete probability distribution
the tempting move is `Data › Weight Cases` by `P(x)`, but weights summing to 1 collapse the
procedure to N = 1: it prints Mean correctly and **SD = 0**. Plain DESCRIPTIVES under the
same weights prints SD as blank (`.`), since n−1 = 0.

Two routes work. Measured on the 5.1 Plan B distribution
(1500/800/−100/−250/−690 at .3/.1/.2/.2/.2 — μ = 322, σ² = 745,036, σ = 863.15):

| Route | What SPSS prints |
|---|---|
| Weight by an **integer** count, `P(x)×100`, then Population Descriptives | N = 100, Mean 322.0000, SD **863**, Variance **745036**, with the N-not-N−1 footnote |
| `Transform › Compute Variable` + `Data › Aggregate` on the definition | σ = **863.1546790697482**, full precision |

Section 5.1 ships the **Population Descriptives** route (two dialogs: Weight Cases, then
the procedure), because a discrete random variable needs the population sigma and this is
the procedure that reports it. Two things about it are settled by measurement:

* **It prints the SD rounded.** The output shows `863`, not `863.15`, while Mean shows
  `322.0000` and Variance shows the exact `745036`. Changing the variable's **Decimals**
  (already 2) and its **Width** (tried 12) does NOT change it — it is how the procedure
  formats that column. So a panel using this route must tell the student to take the square
  root of the Variance for the stated value, rather than promising decimals that never
  appear.
* **It cannot be captured through OMS.** The procedure is an extension command that runs a
  plain DESCRIPTIVES internally; an active OMS request intercepts THAT sample-statistics
  table while the population table the student sees escapes to the Viewer. Proved by a
  capture run on 2026-07-28: the OMS dump and the exported PDF both held
  `867.50309288 / 752561.616` (the n-1 values, and no footnote) while the Viewer showed
  `863 / 745036` with the footnote. A value check written against the population numbers
  therefore FAILS on a correct run, and — worse — a check written only against the Mean
  PASSES and ships the wrong table, which is exactly what happened to Example 5.1.3 that
  day. Photograph the Viewer for this procedure; do not trust the OMS/PDF route.

## Chapter 3 is a separate path

Chapter 3 answers come from **Analyze** procedures and land in pivot tables, not from Compute
Variable. It has its own `spss_spec_ch03.py` and `spss_ch03_capture.py`, and the shared spec
does not apply. Don't try to route ch3 through this flow.

Procedures the ch3 engine drives: Frequencies, Descriptives, Explore, Weight Cases, Compute
Variable, Paired-Samples T Test, the two Proportions dialogs, and — added 2026-07-28 —
**Population Descriptives** (`proc="popdesc"`). 3.2.3 (population SD) uses it; so does
section 5.1 via `SPSS_SPEC=spss_spec_ch5_1`.

### Explore: tick the boxes AND set the radio

`Explore: Statistics` needs Descriptives and Percentiles ticked — and its Percentiles radio
defaults to **Default (5,10,25,50,75,90,95)**, so the table came out seven columns wide
where every ch3 lesson reads three. `fill_dialog` now also sends **Alt+Q** for
**Quartiles (25,50,75)**.

That accelerator was READ OFF the rendered label at 4x zoom, not inferred — the underline
sits under the Q, and its neighbours are Def(**a**)ult = Alt+A and Cus(**t**)om = Alt+T, so
nothing collides. Same rule as everywhere else in this engine: zoom the label.

A ticked checkbox is not the whole state of a dialog. If a table has more columns or rows
than the lesson quotes, look for a radio or a dropdown that nobody set.

### The Percentiles table prints TWO quartile rows

**Weighted Average(Definition 1)** and **Tukey's Hinges**. Panels must say which to read —
the Weighted Average row, since that is the one SPSS builds its Interquartile Range from.

Weighted Average is type-6 interpolation: R's `quantile` documentation names type 6 as the
type "used by Minitab and by SPSS", and Microsoft documents `QUARTILE.EXC` on the same
`(n+1)p` positions. **Cite those**, not our own agreement check. (For the record the check
holds — SPSS's Weighted Average row equals `QUARTILE.EXC` to the digit on 3.3.3, 3.3.4a,
3.3.4b, 3.3.5 and 3.3.8, and differs from the textbook on 3.3.4a and 3.3.8, which is
exactly where it decides whether a borderline value is an outlier — but a check we ran is
not a source, and it does not belong in student copy.)

Related: do not cite our own screenshots to the student. A `tool_docs` entry with an empty
URL renders as a parenthetical with nothing to click, next to the very screenshot it cites.

IBM's docs ARE fetchable at `ibm.com/docs/en/spss-statistics/<version>?topic=<slug>` — the
mode behaviour was sourced that way on 2026-07-28 (`spss_frequencies_mode`: *"If several
values share the greatest frequency of occurrence, each of them is a mode. The Frequencies
procedure reports only the smallest of such multiple modes."*). Try that URL shape before
concluding a claim cannot be sourced.

### Audit the panels, not just the pictures

A review of the built ch3 widgets before commit found four things the captures could never
reveal, all in generated text:

- the same dialog step written three ways across five examples (checkbox order, a missing
  clause, "Continue" vs "click Continue") — put shared wording in ONE constant;
- a step saying "read the Weighted Average row" followed by one saying "read both rows",
  with the lead stating the two-row fact a third time;
- steps that clicked OK **before** opening the sub-dialog they then told you to use;
- a Result line asserting a convention where five sibling panels cited one.

None of these break a capture, so nothing in the rig complains. Read the rendered panels.

### Adding Population Descriptives took four engine fixes — each from a real failure

Anyone wiring another example to this procedure inherits all four, so they are listed with
the symptom that produced them:

| Symptom in the log / picture | Cause | Fix, now in the engine |
|---|---|---|
| checks fail with the n−1 values on a correct run; a Mean-only check PASSES and keeps the wrong table | the extension runs a plain DESCRIPTIVES internally and OMS intercepts *that* table; the population table escapes to the Viewer | spec sets `picture="viewer"`; `picture_syntax` writes no PDF and instead **swallows** the internal table into a scratch file so it never reaches the Viewer |
| kept image is the whole window with two or three tables stacked and the outline pane | the Viewer accumulates across the verify pass, the picture pass and any retry | `last_block()` keeps the newest band of content, measuring ink only in the middle 20–85% of the width (the outline pane and window border have ink on every row, so a full-width scan makes the screenshot one unbroken block) |
| `dialog attempt N failed: window rect empty (0x0)` | this dialog's buttons are **Run** / Paste / Reset / Cancel, so the engine's habitual `Alt+R` reset presses **Run** and closes it | `fill_dialog` skips the reset for `popdesc`; nothing needs resetting anyway, as the dialog has no Statistics sub-dialog |
| dialog photographs with the variable highlighted in the SOURCE list and "Variables to Summarize" empty and outlined red | `Alt+End`/`Home`/`Space` select correctly but the following `Tab` does not reach this dialog's move-arrow | click the measured `arrow` from `spss_ch03_coords.json`, as Frequencies/Descriptives already do; keyboard stays as the fallback |

`MENU_KEYS["popdesc"] = ["%a", "e", "{DOWN}", "{DOWN}", "{ENTER}"]`, observed with
`probe_popdesc_open.py` (Frequencies and Descriptives as controls at 0 and 1). Do not
re-derive it from a screenshot of the menu: that scan also showed **Load Extension** at
leaf 4, where the rendered menu shows Normality Analysis.

The probe WRITES its findings to `spss_popdesc_menu.txt` and `spss_popdesc_syntax.txt`. It
used to only print them, and the first run's result was lost with the console window.

## THE RULE: keyboard accelerators, never pixel coordinates

**This is settled. Do not reopen it.** Every dialog interaction goes through a documented
keyboard accelerator. Pixel coordinates are forbidden for reaching controls, because they
are wrong on any display that differs from the one they were measured on — which is every
other machine.

If an accelerator is unknown, **read it off the rendered label at 5x zoom**. Do not infer
it from a full-size screenshot, do not count Tab presses, and do not fall back to a click.

## Driving the dialog

The dialog is opened and filled entirely by keyboard accelerators. All three were read off
the rendered labels at 5x zoom, not inferred:

| Action | Keys |
|---|---|
| Open Compute Variable | `Alt+T` then `C` — **send as one call**, e.g. `send_keys("%tc")` |
| Target Variable | `Alt+T` |
| Numeric Expression | `Alt+E` — the **e** in "Num**e**ric" |

**Why not pixel coordinates.** The shipped `TARGET_XY`/`EXPR_XY` constants were measured on
a 150%-scaled display. On a 100% display the same dialog is 745x618 rather than ~1118x927,
so `EXPR_XY` lands outside the expression box and the formula is typed over the target name.
Accelerators do not depend on DPI, resolution or window size. Do not reintroduce coordinates
for these fields.

**Three wrong turns, so nobody repeats them:**

1. `Alt+R`, misread from an unzoomed screenshot. No such accelerator, so focus stayed in
   Target Variable and the following `Ctrl+A`/`Backspace` wiped the target and typed the
   formula into it. Zoom the label before trusting an underline.
2. `{TAB 3}`, mapped from an **empty** dialog. Once a target name is typed the focus order
   shifts and the expression lands on a control that swallows it.
3. Sending `Alt` and the menu letter as separate events — Alt is released first, so the
   letter is taken as **cell data entry** and lands in the Data Editor.

## `+` is Shift: escape before typing

`send_keys` treats `+ ^ % ~ ( ) { }` as modifiers or syntax. The old code escaped only the
parentheses, which was fine while every expression looked like `CDF.NORMAL(z,0,1)`. The
chapter-4 counting work introduced the first expressions containing `+`, and
`LNGAMMA(18+1)` went in as `LNGAMMA(18!)` — `+1` read as Shift+1. Use
`escape_for_send_keys()`; it escapes braces first so the added ones aren't double-escaped.

**Neither failure was caught by the value check**, because the answer comes from pasted
syntax rather than from the dialog: SPSS computed 4896 correctly while the picture showed
nonsense. `dialog_has_expression()` now guards that specific hole.

## Formats: only what a step names (OT walk 4.5, 2026-12-12)

`FORMATS` was hard-coded to `F8.5`, then the spec carried `tgt_fmt` `F12.0` for counts and
`F10.8` for probabilities. Neither was a step, so the pictures showed `1.0000` and `5040`
where a student sees `1.00` and `5040.00` (F15). Now a spec row carries `fmt_scope`:
`"none"` = the picture shows SPSS's default F8.2 (the value is written to the verify CSV
at F24.12 first, then the display goes back to F8.2, so a count wider than 8 characters
cannot break the value check; what F8.2 shows for 134596 or 46695600 is unverified until
the retake), `"tgt"` = only
the target, with the format the panel step names (ch04 probabilities: Width 10, then
Decimals 8, F7). Rows without `fmt_scope` (other chapters) keep the old line until their
own walk retakes them. Every FORMATS set (or "no FORMATS") is written to
`_build/capture_audit/spss_<date>.jsonl`, and `check_driver_actions.py` lists any a step
does not name. Live facts: `hawkes-tool-spss/references/spss_quirks.md`.

## After the run — the traps that actually bite

SPSS is the most fragile of the drivers. These rules each came from a shipped-wrong image:

1. **The frozen-frame trap.** The Data Editor does not repaint when only the computed column
   changed and the window isn't focused, so `PrintWindow` returns a stale bitmap — a whole
   chapter once froze on the first example's value. The driver forces `WM_PAINT`, hashes each
   crop against the previous example's, and **fails rather than saving** a duplicate.
2. **A correct CSV value does not mean a correct picture.** The value check is necessary and
   not sufficient — every frozen-frame bug passed it. Always finish with
   `python make_contact_sheet.py <nn> output` **and** `… dialog`, and look at every tile.
3. **Flaky paste.** The clipboard occasionally drops the leading `1 - ` of a right-tail
   expression, so SPSS computes the base CDF. The value-verify catches it and re-runs.
4. **Fresh per example.** Each runs `NEW FILE` and is shot from the newest Data Editor. Do not
   reintroduce dataset reuse — that is what made ch5 stale.
5. **No UIA.** Screenshot by window handle. SPSS's UIA throws `COMError -2147220991`, and
   the dialog fields are Java-painted, so pywinauto cannot address them as controls. That
   is *why* the accelerators above matter — it does not mean "use coordinates".
6. **Prove the tab, every time (2026-12-05, OT walk 1.3).** Ctrl+T did not switch SPSS 32 off
   Variable View, a dataset made by Select Cases opens on **Overview**, and the old dark-strip
   Variable View guess misread a frame with a black margin. `spss_shots_capture.ensure_data_view`
   now reads the tab strip with Tesseract (`find_tab`, `tab_selected`: the selected tab's fill
   is grey 198, the others 244), clicks the Data View label and reads the frame again; a frame
   still on another tab is refused.
7. **Never force-close SPSS unless it will not exit.** After a `taskkill` the next launch opens
   Error Reporting Service, then Session Management (restore points), then Welcome, and each
   takes the syntax paste: the data never loads and Compute Variable "cannot open".
   `spss_capture.kill_all_spss` asks SPSS to exit first (`exit_spss_gently`: the save questions
   open INSIDE the window in UIA's tree), and `dismiss_stray_dialogs` clears all three windows.
   A driver proves its data loaded (SPSS writes the rows to a CSV) before the first dialog.
8. **JMP open at the same time crashes JMP.** The window search above uses UI Automation, and
   JMP 19 crashes when another program reads its windows (crash records 2026-12-05). Run SPSS
   drivers with JMP closed.

A missing image is fine — the panel falls back to instructions-only. A wrong image is not.

## Environment

Windows with a licensed desktop IBM SPSS Statistics. `pip install pywinauto pillow`. First run
on a new PC: `Probe SPSS Ch3 Dialogs` to measure control positions into `spss_ch03_coords.json`.

This skill cannot run the capture — say so plainly.

## Family

Tool #5 of nine. Shares `spec_ch<NN>.csv` with the Excel, R, Minitab and Rguroo skills. Shared
contract: `Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`. The `spss_shots/` captures
also feed the Function Finder images at `stat-tools/img/spss/<func>_dlg.png` and `_out.png`.

## Harvesting syntax SPSS refuses to be guessed (BEG4 ch2, 2026-08-22)

`spss_graph_capture.py` REFUSES two kinds outright -- `pareto` and `histrel` --
because both would produce a plausible-looking chart of the wrong thing if a
close guess were wrong: an unsorted Pareto, or a percent histogram whose axis
still counts. The refusal is the design working. The fix is never to guess
harder; it is to make SPSS write the command itself.

**Build it in the dialog, press PASTE instead of OK.** SPSS writes the exact
command into a syntax window. That is stronger evidence than any manual page --
and IBM's docs are JavaScript-rendered, so they cannot be read by a fetch anyway.

Harvested and now in `spss_graph.csv`'s `gpl` column:

```
GRAPH
  /TEMPLATE="C:\...\_build\pareto_zero_base.sgt"
  /PARETO (NOCUM SIMPLE)=VALUE(count) BY class.
```

`NOCUM` is what drops the cumulative line. Analyze > Quality Control > Pareto
Charts > Simple > **Values of individual cases**; Values = the count column,
Category Labels Variable = the label column, **Display cumulative line
UNTICKED**.

```
GGRAPH
  /GRAPHDATASET NAME="graphdataset" VARIABLES=midpoint MISSING=LISTWISE REPORTMISSING=NO
  /GRAPHSPEC SOURCE=INLINE.
BEGIN GPL
  SOURCE: s=userSource(id("graphdataset"))
  DATA: midpoint=col(source(s), name("midpoint"))
  GUIDE: axis(dim(1), label("Years of Service"))
  GUIDE: axis(dim(2), label("Frequency Percent"))
  ELEMENT: interval(position(summary.percent.count(bin.rect(midpoint), base.all(acrossPanels()))),
    shape.interior(shape.square))
END GPL.
```

`summary.percent.count(...)` is the Histogram Percent statistic (Chart Builder >
Simple Histogram, Element Properties > Statistic = **Histogram Percent**). It
binned to the book's six classes on the first run without an explicit bin width;
`bin.rect(midpoint, binStart(...), binWidth(...))` is the documented fix if a
future dataset does not.

## A truncated axis is fixed by a CHART TEMPLATE, and BOTH halves fail silently

SPSS started a Pareto's count axis at **140**, so the tallest bar read as five
times the shortest. Legacy `GRAPH` has no axis-range option, so:

1. Chart Editor > click the axis > **Scale** tab > untick Auto on Minimum, set 0
2. **File > Save Chart Template**
3. reference it with `/TEMPLATE="<file>.sgt"`

Two traps, each of which returns the OLD chart with no error at all:

- **Tick the template tree's CHILDREN, not the parent.** "Axes > Scale axes" at
  the parent level saves only `<setAxisScale method="linear" role="y"/>` -- the
  axis TYPE. Press **Expand All** and tick beneath it. A template that works
  carries `<setAxisInterval ... min="0.0" role="y"/>`. The `.sgt` is plain XML:
  grep it for that line before spending another run.
- **`/TEMPLATE` needs an ABSOLUTE path.** The rig writes one `.sps` per example
  into `.spss_sps/` and launches SPSS with it, so a bare filename resolves
  against SPSS's working directory and is ignored without complaint.

Save the template with scale-axes only, so it forces the baseline and overrides
nothing else -- not colours, not fonts.

## The dialogs are worth capturing while you are in them

The Function Finder's SPSS image slots for these operations were empty. Ten
screenshots taken during the harvest now live in `stat-tools/img/spss/` under
the existing `*_menu.png` / `*_dlg.png` convention: the Quality Control menu
path, the Simple/Stacked chooser, the filled Define dialog, the Chart Editor
Scale tab before and after, Save Chart Template, and the Chart Builder histogram
with its Statistic list open. Harvesting syntax and photographing the dialog are
the same trip -- do both.

## Random samples: two methods (BEG4 1.3.3, 2026-10-29)

`scripts/spss_random_ch01.py` (run copy: `_build/`) captures five pictures; it closes any
running SPSS first. `spss_random_test_ch01.py` is the syntax-only test that proved both
methods before any dialog work.

- **SPSS has no random-integer function** (IBM's random-variable list is RV.BERNOULLI to
  RV.WEIBULL plus UNIFORM). **Method 1, with replacement:** Compute Variable
  `Pick = TRUNC(RV.UNIFORM(1,326))`, read rows 1-10. Over 325 rows it gave 205 distinct
  values, so it does repeat: the book's keep-going rule applies (read the next row).
- **Method 2, without replacement:** **Data > Select Cases > Random sample of cases >
  Sample... > Exactly 10 cases from the first 325 cases**, Output **Copy selected cases to a
  new dataset** (named StoreSample). IBM: "Sampling is performed without replacement". The
  new dataset lists the IDs SMALLEST TO LARGEST (file order is kept); the panel says so.
- **Accelerators, read at 6x zoom with `probe_spss_selectcases.py`:** Data menu Alt+D, Select
  Cases `S`; Random sample of cases Alt+D; Sample... Alt+S; Copy selected cases Alt+O;
  "Dataset name" ALSO underlines an s (clashes with Sample...), so reach it with TAB after
  Alt+O; OK = Enter. Random Sample box: Exactly Alt+E, then TAB, TAB; Continue Alt+C.
- **Probe trap:** `find_data_hwnd` re-maximizes the window, which CLOSES an open menu.
  Measure the window before opening the menu, and grab only the SPSS area, never the screen.
- A pasted column of 1..325 fills `VAR00001` (verified); the panel renames it StoreID.
- SPSS starts every session at `SET SEED=2000000` (IBM SET reference), so a fresh session
  repeats the same draws; that is why two runs gave identical numbers.

## Hypothesis tests: both methods (BEG4 ch10, 2026-11-03)

Spec `spss_spec_ch10.py`, run with `SPSS_SPEC=spss_spec_ch10` on the ch3 engine
(`spss_ch03_capture.py`). Runner: `Capture SPSS Ch10 (double-click me).bat`. Every
example has two specs: `<slug>_rr` (Rejection Region Method) and `<slug>` (P-value
Method). The panel has one tab row: Rejection Region: Dialog / Output, P-value:
Dialog / Output (the widget toggle does not nest).

- **Rejection Region** is always Compute Variable with `IDF.NORMAL` / `IDF.T` /
  `IDF.CHISQ`. All take the area to the LEFT: a right tail at alpha is `IDF.T(1-alpha,df)`,
  a two-tailed test `IDF.T(1-alpha/2,df)`.
- **P-value Method** uses SPSS's own procedure wherever it has one:
  - 10.2, 10.3, 10.5 (summary data, no procedure takes it): Compute Variable with
    `CDF.NORMAL` / `CDF.T` / `CDF.CHISQ`; a two-tailed p-value doubles the tail the
    statistic falls in, as the book does.
  - 10.4: `PROPORTIONS /ONESAMPLE outcome TESTVAL=p0 TESTTYPES=SCORE CITYPES=NONE` on
    weighted counts. The Score test is the book's z (no continuity correction). Read
    One-Sided p or Two-Sided p to match the test.
  - 10.6: legacy `NPAR TESTS /CHISQUARE=category /EXPECTED=EQUAL|values`.
  - 10.7: `CROSSTABS /STATISTICS=CHISQ`; read the Pearson Chi-Square row.
- **PROPORTIONS and NPAR use `picture=None` (the OMS PDF).** A Viewer crop gave a
  13 px strip on 10.4.2 and the counts table without Test Statistics on 10.6.1.
  CROSSTABS crops fine (`viewer_wide`).
- **The engine warms up first** (`NEW FILE. EXECUTE.`, dismiss stray dialogs). After
  SPSS was force-killed the first job of each run failed to write its verify file.
- **Procedure dialogs** (kinds `prop1t`, `chisq`, `xtabs`; added 2026-11-03). Menus,
  read off the title bar: Crosstabs `Alt+A, e, c`; legacy Chi-square `Alt+A, n, l, c`.
  The pictured frame is One-Sample Proportions > **Tests** (Score only + Test Value),
  the **Chi-square Test** dialog, and **Crosstabs: Statistics** (Chi-square ticked).
  - Checkboxes TOGGLE and a fresh Tests sub-dialog ticks Mid-p AND Score, so
    `_ticked()` reads each box off the picture and presses only the wrong ones.
    Score (Continuity Corrected)'s key is c, which is Continue: never press it.
  - Crosstabs and Chi-square have no source-list label (no access key). After Reset
    the list has focus. In Crosstabs, after the first move focus sits in Row(s):
    Shift+Tab TWICE to the list (once lands on the arrow, and Space moves the variable
    BACK), then Tab Tab is the Column(s) arrow.
  - Chi-square expected values: Alt+V, Tab, number, Alt+A for EACH value (Add drops
    focus from the box).
  - A frame is kept only if the syntax the dialog pastes matches the spec's
    `paste_re` (`_paste_re_check`, which Continues out of a sub-dialog first).
  - Twenty blind Tab-count tries all failed; one run photographing every keystroke
    (`probe_ch10_steps.py`) found the walk. Photograph first.

## Crosstabs on raw data; IDF.CHISQ grids (2026-11-04)

Two categorical columns as numeric codes with VALUE LABELS, no Weight Cases. For a 2x2 table
Chi-Square Tests adds Continuity Correction and Fisher's Exact rows: steps read the Pearson
row and say nothing about the others. Critical values: a `_grid` spec per tail,
`IDF.CHISQ(1-area,df)` / `IDF.CHISQ(area,df)` (IBM's wording in tool_docs).
