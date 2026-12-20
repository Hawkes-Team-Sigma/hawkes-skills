---
name: hawkes-tech-capture-jmp
description: >
  Produce NEW JMP screenshots (pre-filled launch dialog + report output) for Hawkes stats
  lessons. JMP is the ONE tool in the nine-tool family that is NOT GUI-automated: synthetic
  clicks cannot cast a column into a role, and JSL does the whole job instead — build the
  table, run the platform, Save Picture the report, Relaunch Analysis, Save Picture the
  dialog. Use for "make the JMP screenshots for chapter 6", "which JMP path for the
  population standard deviation", "build jmp_ch07.jsl", "JMP shots for DBS", "the JMP
  screenshot shows the wrong statistic", "Show All Modes isn't appearing", "Save Picture
  wrote nothing", "how do I find the JSL for a red-triangle option". Tool #7 of the
  nine-tool capture family; the widget it feeds is built by hawkes-other-technologies-widget.
---

# JMP screenshot production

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


## STOP — the process is established; do not re-derive it

Read BEFORE writing or debugging any capture code:

- `_build/CAPTURE_PLAYBOOK.md` — the patterns that transfer across all nine tools
- `_build/jmp_shots_capture.py` — its docstring carries the hard-won rules
- this file, in full, before proposing GUI automation for JMP

Most-skipped rule: **a silently-ignored JSL option looks EXACTLY like a working one.**
JMP accepts a misplaced or misspelled option, runs, reports nothing, and produces a
report without it. Twice in one afternoon that cost a full capture round. Always verify
the *artefact*, never that the call returned.

## JMP is not GUI-automatable — and does not need to be

Every other desktop tool here is driven with pywinauto. **Do not do this for JMP.**

Verified 2026-08-04, JMP Student Edition 19, on the author's machine. To cast a column
into the `Y, Columns` role in the Distribution launch dialog, all three of these were
tried and all three FAILED — the column highlights, and the role stays `required`:

1. click the column, then click the `Y, Columns` button
2. `left_click_drag` from the column to the role box
3. slow drag — `mouse_down`, four intermediate `mouse_move`s, `mouse_up`

JMP draws its launch dialogs with its own toolkit, not Win32 controls. pywinauto has
nothing to grab. Synthetic input also stopped changing JMP's window z-order entirely
later in the same session.

**This is not a limitation. JSL is strictly better**, and JMP ends up the most robust
capture in the family rather than the most fragile:

| need | JSL |
|---|---|
| the data | `New Table( ..., New Column( ..., Set Values( [...] ) ) )` |
| run the platform | `Distribution( Continuous Distribution( ... ) )` |
| the OUTPUT png | `(d << Report) << Save Picture( path, "png" )` |
| the DIALOG, pre-filled | `d << Relaunch Analysis` |
| the DIALOG png | `Window( "Distribution" ) << Save Picture( path, "png" )` |

`Relaunch Analysis` is the key discovery: it reopens the launch window with the roles
already cast, so the "Dialog" half of the Dialog/Output toggle needs **zero** clicks.
Both saved PNGs are chrome-free — no title bar, no OS decoration, and no "Student
Edition" watermark (that label appears only in the on-screen header, not in the file).

## The two silent failures

Both produce no error and no file. Both cost a full round trip.

### 1. Paths — JSL runs on Windows; the generator may not

The first generated JSL wrote to `/sessions/<id>/mnt/dev/...` because it was generated
inside a Linux sandbox where the repo is mounted. JMP accepted the string, logged
nothing, and wrote nothing. `jmp_shots_capture.to_windows()` translates. **Always emit
`C:/...` with forward slashes** — JSL string literals treat backslash as an escape.

### 2. `Save Picture` races the report window

Running 17 examples back to back, each opening with `Close All( Reports )`, fires
`Save Picture` before the new report window is realised. JMP logs

```
JMP was unable to save an image to ex_3_3_4b_output.png. Status code was "Win32Error".
```

and writes nothing — while a *single* save to the same folder succeeds, so the
destination is not the problem. The only safe form saves, **checks the file exists**,
retries, and reports per file:

```jsl
SaveShot = Function( {rep, path},
    {saved = 0, a = 0},
    For( a = 1, a <= 6 & saved == 0, a++,
        Try( rep << Save Picture( path, "png" ) );
        If( File Exists( path ), saved = 1, Wait( 0.8 ) )
    );
    If( saved == 0, Print( "SAVE FAILED  -> " || path ),
                    Print( "saved (" || Char( a - 1 ) || " try) -> " || path ) );
    saved
);
```

After every run, read the Log. Every capture prints `saved (N try)` or `SAVE FAILED`.

## THE ESCAPE HATCH: make JMP write its own JSL

When a red-triangle option's JSL is not obvious, **do not guess**. Set it by hand, then:

> red triangle ▸ **Save Script ▸ To Script Window**

JMP emits the exact script for the report as it stands, including the option's real name
and nesting. This resolved `Show All Modes` after two wrong guesses and is the documented
way to extend the capture to any option this skill does not yet cover.

## Option nesting — the trap that ate two rounds

`Show All Modes` is a red-triangle option **on Summary Statistics**, but its JSL lives
INSIDE `Customize Summary Statistics(...)`, not beside it:

```jsl
Customize Summary Statistics( Median( 1 ), Mode( 1 ), Show All Modes( 1 ) )   // works
Customize Summary Statistics( Mode( 1 ) ), Show All Modes( 1 )                // IGNORED
```

**The student's click is elsewhere:** Summary Statistics red triangle > Show All Modes. The Customize window has Mode
and Median but no Show All Modes, and Mode does not have to be ticked first (19.2.2 live, OT walk 3.1, 2026-12-19).
Where nothing repeats, JMP opens an alert ("District 2 has no mode."), so a script never asks for it in that column.

A reference line's label can be missing: at the default Graph Builder size the line at 80 beside one at 79.5 shows no
"Mode" label, before and after Done (same walk, `phaseB/jmp/J6_done.jpg`).

The same class of error hid `Mode` and `Variance` earlier: `Summary Statistics(...)` at
the `Distribution(...)` level is ignored; it must sit inside `Continuous Distribution(
Column(:x), ... )`. Both failures produced a valid-looking report with the default
statistics and no warning.

## JMP has NO population standard deviation — and the documented route is Corrected SS

**Settled 2026-08-04 (Hala), verified in Student Edition 19 with EVERY summary statistic
switched on — all 34. Do not reopen.**

JMP 19 Help documents `Std Dev` as *"the square root of the **sample** variance"* and
`Variance` as *"The **sample** variance"*. There is no population option anywhere in
`Customize Summary Statistics`.

**Do NOT teach `s × √((n−1)/n).`** That factor appears nowhere in JMP or its Help — its
only source is a JMP staffer's reply on community.jmp.com. It is our arithmetic wearing
the tool's name.

The documented route uses two statistics JMP itself prints:

> **Corrected SS** — *"the corrected sum of squares or sum of squares of deviations from
> the mean"* = Σ(x − x̄)²

so **σ = √(Corrected SS ÷ N)**, which is the textbook's own definition applied to JMP's
own output. Tick `Corrected SS` via Customize Summary Statistics; `N` is already ticked (OT walk 3.2). Verified on
BEG 3.2.3: Corrected SS 2776.9167, N 12, σ = 15.2122; JMP's Std Dev 15.88858 is *s*.

This mirrors the rule in `hawkes-tech-capture-spss`, with the opposite answer: **confirm
absence against the tool's own menus before claiming it**, and when the tool genuinely
lacks a statistic, reach for another statistic it *does* document rather than inventing a
conversion. (SPSS *does* have a population procedure. JMP does not. Both were settled by
looking, not reasoning.)

### Every untested absence claim about JMP so far has been WRONG

That rule has now been paid for five times. Three of the five claims were false:

| claim | verdict |
|---|---|
| JMP has no population standard deviation | **true** — Corrected SS ÷ N is the documented route |
| "No operations in this view are available for JMP" on all 21 ch6 examples | **false** — JMP does all four regions and the inverse, twice over |
| JSL cannot open the Formula Editor pre-filled | **false** — `Set Selected` + `Main Menu( "Column Info" )` |
| the Applets menu is missing | **false** |
| the Stem and Leaf stem cannot be controlled | **true** — bare Boolean; settled four ways 2026-08-23 |

The pattern is always the same: something was accepted silently or looked absent, nobody
put it in front of the tool, and the claim shipped to students as "not available".
**Before writing that JMP cannot do something, open JMP.** If that is not possible in the
moment, write "unverified" — never "unavailable".

## Stem and Leaf takes NO arguments — the stem cannot be controlled

**Settled 2026-08-23 (Hala), JMP Student Edition 19. Four independent lines of evidence.
Do not reopen.**

`Stem and Leaf` is a bare Boolean. There is no stem increment, stem unit, split-stem or
number-of-stems option — documented or hidden — and JMP chooses the split itself.

| evidence | result |
|---|---|
| Help, 18.2 and 19.0 | four sentences, no option, no red-triangle sub-menu |
| `Show Properties` on the platform object | `Stem and Leaf [Boolean](Shows or hides a stem-and-leaf plot.)` — flat, no subtable |
| 20 candidate option names, judged by PNG hash | 20/20 byte-identical; every one accepted without error |
| JMP's own `Save Script ▸ To Script Window` | emits `Stem and Leaf( 1 )` and nothing else |

The `Show Properties` line is the decisive one: siblings in the same dump DO carry
controls — `Histogram Options` has `Set Bin Width [Numeric]`, `Display Options` has
`Set Quantile Increment [Numeric]`. A stem control would sit beside them. The
Stem-and-Leaf outline box dumps a message set byte-identical to the report's, i.e.
generic `OutlineBox` messages only.

**Rescaling the column is NOT a lever.** ×0.1 / ×1 / ×10 / ×100 give visually identical
plots; only the legend line changes (`4|1 represents 4.1 / 41 / 410`). JMP normalises to
leading digits regardless of magnitude. This was asserted as the workaround BEFORE it was
tested, and it is wrong. The PNG hashes differed — which is what fooled the automated
check — but the pictures do not. **Hashing tells you where to look, not what the answer
is**; a differing hash still has to be opened and read.

**JMP's split is finer than BEG's and cannot be reconciled.** On `41…75` JMP repeats each
stem about five times with blank stem rows between — roughly increment 2 within each
decade — where the textbook wants one line per decade, or a 4L/4H split. Ship JMP's plot
as it comes and let the panel name the convention difference, exactly as the quartile
interpolation and the four-modes tie are handled. **Do not hand-build a stem-and-leaf in
a `Table Box` and label it JMP** — same species of fabricated artefact as the retired ch5
Method-2 picture.

Probes live in `scripts/`: `jmp_stemleaf_probe.jsl` (Show Properties + preferences +
rescale) and `jmp_stemleaf_probe2.jsl` (one PNG per candidate, hashed outside JMP).
Probe 1's text extraction silently returned `<<NO TEXT EXTRACTED>>` on every run, so its
SAME/DIFFERS column compared identical failure strings and proved nothing. **A comparison
whose two sides both failed reads as agreement.** Probe 2 exists because of that: it
judges by the picture, which cannot fail silently in the same way.

## Report framing

- **`Horizontal Layout( 1 )`** puts the graph beside the statistics. Without it a report
  is only as wide as its widest element — 226×494 for a compact report, 269×743 for a
  quartile one. Every other tool ships landscape (R 3.39, Excel 1.44, SPSS 1.14) into a
  short, wide GT frame. JMP emits `Vertical( 0 )` alongside it; match that.
- **`Histogram( 0 )` does NOT remove the box plot.** It removes the bars only. A
  mean/median/mode/variance/SD panel showing a box plot is answering a question it was
  not asked. Add `Outlier Box Plot( 0 )` for every single-statistic example; keep the box
  plot ONLY for the quartile / five-number / box-plot / IQR examples.
- **Do not apply `Horizontal Layout` to a multi-column report.** 3.1.6 runs four
  districts side by side; making each one horizontal too gave 2512×245, a ribbon that
  shrinks to unreadable. Left vertical, the set is 1268×539.
- Compact = `Histogram(0) + Quantiles(0) + Outlier Box Plot(0)`, leaving Summary
  Statistics. Full = everything, for the examples where the Quantiles table IS the answer.

## Known disagreements — report them, do not hide them

Both are real convention differences, not bugs. A panel that contradicts what the student
sees on screen reads as an error in the panel.

- **Quartiles interpolate.** JMP uses p(n+1), so on `2,4,4,5,7,9,12,15` it gives Q3 =
  11.25 where the textbook's exclusion method gives 10.5. Its IQR is therefore wider and
  its outlier threshold higher — on BEG 3.3.8 the threshold is 49.6875 and the book's
  outlier at 49.6 is **not** flagged.
- **Modes when everything ties.** JMP prints no mode when every value occurs once, but
  when every value ties at a higher count it reports them ALL: on `2,2,3,3,4,4,5,5` it
  lists **four** modes and says *"the smallest of 4 modes with a count of 2"*, where the
  textbook calls this no mode. Say both, and name whose convention is whose.

`Show All Modes` also removes the need for the old workaround — never tell a student to
"read the frequency listing" to find a second mode. JMP prints an All Modes table with
every mode and its count.

## Two routes, and which chapter uses which

JMP has TWO ways to reach a discrete probability, and BEG uses both. They cannot
disagree: the calculator is a SAS-authored wrapper around the same functions the
formula column calls (read its source, 2026-08-04).

| | Distribution Calculator | formula column |
|---|---|---|
| where | Help > Sample Index > Tool > Teaching Modules > `DistributionCalculator.jsl` | Cols > New Column > Formula |
| strength | shades the region on a graph; `X > q` is direct, so no "1 −" step | shows the arithmetic; any precision |
| weakness | NO equality option (see below) | placeholder row; typed argument order |

**ch3** uses the Distribution PLATFORM (not the calculator) — descriptive
statistics of real data. **ch5.2–5.4** ship BOTH methods behind a
Calculator/Formula toggle so students and instructors can choose.
**ch5.1** uses the platform: the calculator only knows NAMED distributions and
cannot take an arbitrary user-supplied pmf.

**ch4 (counting) uses the formula column and NOTHING ELSE.** No platform, no
calculator — a one-row table and a formula. JMP has two of the four operations
natively and lacks the other two:

| operation | formula | notes |
|---|---|---|
| factorial | `Factorial(n)` | editor renders it as `n !` |
| combination | `NChooseK(n, r)` | editor renders the binomial coefficient, stacked in tall parens |
| permutation | `Factorial(n)/Factorial(n - r)` | **no native nPr** — write it as the lesson derives it |
| distinguishable perm. | `Factorial(N)/(Factorial(n1)*Factorial(n2)*...)` | no native multinomial either |

**The editor does not echo what you typed**, so a panel that quotes the typed
text next to the screenshot contradicts its own picture. Say what it RENDERS.

**Stored counts can be fractionally short; the display is not.** JMP's docs say
NChooseK "is implemented by using LGamma functions. The result is not always an
exact integer". `65!/63!` is STORED as `4159.99999999997` (live 19.2.2, OT walk 4.5),
but the column's default format, Best 12, shows `4160`. Live 19.2.2 (OT walk 4.5):
the default Best 12 shows 4160, 2.7557319e-6 and 0.0021978022; no format is set,
in the driver or in a step (the old Fixed Dec step and its note were removed,
F10/F23). Verify the STORED value against an independent computation.
**Tolerance is a relative 1e-9, not an absolute one** — an absolute 0.5 hides the very drift it targets on
integer counts, and a flat 1e-6 RELATIVE gives ±46 on a 46-million count.

**The calculator has no P(X = x).** Its four regions are `X <= q`, `X > q`,
`q1 < X <= q2`, `X <= q1 OR X > q2` — confirmed at line 380 of its source, not
by clicking. An equality is reached as `q1 = x−1, q2 = x`, so a student
answering "exactly 6" types 5 and 6, and the panel must say why. For **x = 0**
use `X <= 0` instead: `q1 = −1` is ugly and may be rejected outright.

## Driving the calculator: Eval(Parse(...)), never Include()

`Include()` runs the calculator in its OWN `Here` namespace, so its handlers are
unreachable and `Combo Box << Set(i,1)` changes only the visible label — the
readout silently stays on the previous distribution. Load the source TEXT and
evaluate it in YOUR script instead, which makes every internal callable. The
file on disk is never modified:

```jsl
CALC = Convert File Path( "$SAMPLE_SCRIPTS/InteractiveDemos/DistributionCalculator.jsl", absolute );
Eval( Parse( Load Text File( CALC ) ) );
```

**Sequencing is not optional.** Derived from the source; getting it wrong
produces plausible wrong numbers, not errors:

1. `Distribution#` and `parmVal[d]`, THEN `changeDist`. `changeDist` rebuilds the
   parameter panel FROM `parmVal` — set it after and the boxes show DEFAULTS
   beside a correct answer. A capture like that is worse than no capture.
2. `changeProbOpts#` contains **`ProbOpts# = 1;`** — it hard-resets the region.
   Set `ProbOpts#` AFTER calling it, never before.
3. `changeinputs#` branches on `ProbOpts# < 3` for one input box or two, so the
   region must already be set when it runs.

Getting (2) wrong made Poisson pmf return P(X<=5)=0.7851 and hypergeometric
complement return 1−0.2412=0.7588. Both are plausible probabilities and both
screenshot perfectly. **Never judge a calculator capture by looking at it** —
compute and compare in the same script.

## Corrected SS is sigma-squared when the weights are probabilities

ch5.1 asks for E(X) and sigma of a discrete random variable. Put the outcomes in
`Y, Columns` and the probabilities in `Freq` — **as probabilities**, not scaled.
Then:

* `Mean` is E(X), because Freq weights each outcome by its probability;
* `N` reads **1**, so `Std Dev`, `Std Err Mean` and the confidence limits show
  a **dot** (missing) — correct, since those divide by N−1 = 0. Say so; do not
  engineer around it;
* `Corrected SS` = Σf(x−μ)², which with N = 1 **IS sigma-squared**.
  Investment Plan B: 745036, so sigma = 863.1547.
* **Freq values below 1 are used, although the Help says otherwise** (OT walk 5.1,
  JMP-1, 2026-12-13). JMP 19.1 Help (assign a preselected analysis role to a column)
  says of a Freq value: "If it is less than 1 or is missing, then JMP does not use it
  to calculate any analyses." Live in JMP 19.2.2 with Freq 0.3, 0.1, 0.2, 0.2, 0.2 the
  report gives Mean 322, N 1 and Corrected SS 745036: every row was used, and N is the
  sum of Freq, as the Distribution launch page says ("The sum of this variable is
  included in the overall count appearing in the Summary Statistics report"). Cite
  `tool_docs` `jmp_distribution_freq_fraction` (the live test) with the launch page,
  never the role-assignment line alone. Evidence: QB-source
  `Claude outputs/OT_walk_5.1_2026-12-13/phaseB/jmp/`.

Two earlier versions of that panel were worse and both shipped: multiplying s²
by **99/100**, and scaling the probabilities by 100 to force `Std Dev` to
compute. Both are the same species of undocumented fudge as the
`sqrt((n−1)/n)` removed from 3.2.3. The general rule holds in both chapters:
**when JMP lacks a statistic, reach for another statistic it DOES document
rather than inventing a conversion.**

## Rounding ties

BEG's `build_ch5_otech.py` carries a ROUNDING GUARD requiring half-UP. JMP
computes a value a tiny bit below the tie, then rounds it for display (JMP rounds a
true tie up). 5.2.6 is P(X>2) for Binomial(6, 0.5) = **0.65625** exactly; JMP's
Distribution Calculator computes 0.65624999999999956 and so shows 0.6562, while the
textbook shows 0.6563 (OT walk 5.2, live: `jmp_live_5_2.txt`; the earlier
"half-to-even" claim was disproved there). Report the difference in the panel — do
not adjust either side to hide it.

## Capturing a DATA TABLE, and who runs the captures

`dt << Save Picture` does not work. **`Window( "<table name>" ) << Save Picture`
DOES** — it saves the real data table: the placeholder row, the computed column,
and the formula marker beside it in the Columns panel.

I first assumed data tables could not be captured, never tested the alternative,
and substituted a `New Window( Table Box( ... ) )` holding the formula text and
the answer. That is an artefact the capture author invented, not a picture of
JMP doing the method, and it rendered 238x36 beside the calculator's 806x507.
**A fabricated image labelled as a method is worse than no image.** If a panel
offers two methods, both must show the tool doing the work.

Size the window before saving — a one-row table in a default window is mostly
dead space: `Window( n ) << Size Window( 620, 240 )` (JMP enforces a minimum).

**EVERY route gets its own `.bat`.** The ch5 calculator route had none, so the
captures got driven from a script window by hand instead of by the operator —
which is not how the other eight tools work and not how this one should either.
The skill generates and verifies; the operator runs. One runner per route, each
naming its verification file.

## Verify BOTH routes, not just the interesting one

When a chapter ships two methods, both need a MATCH/MISMATCH log. ch5 shipped
with only the calculator verified; the formula route had no check at all, so
half the pipeline was unproven while being described as done.

Doing it revealed something the panels needed: on **5.2.6** the two methods
disagree in the last digit. P(X>2) for Binomial(6, 0.5) is exactly **0.65625**.
The formula column keeps full precision (0.656250, matching the textbook's
0.6563 under half-up); the calculator computes a value a tiny bit below the tie
(0.65624999999999956) and, at four places, shows 0.6562. Not a different
answer — a value just under the tie — and a real reason a student might prefer
one route on tie cases.

## Per-step images for the Function Finder

The OT widget wants ONE end-state picture per example. The Function Finder wants
a picture PER STEP — that is the point of its step list. `jmp_ff_steps.py` makes
them, one set per DISTRIBUTION shared across the operations that use it, since
the steps differ by distribution and not by pmf/cdf/complement.

**`Main Menu()` is what makes the dialogs reachable.** `Column << Formula Editor`
is accepted but opens nothing enumerable, which made the formula-route dialogs
look uncapturable. `Main Menu( "Column Info" )` and `Main Menu( "New Columns" )`
fire the real menu commands, and those windows DO appear in `Get Window List`
and DO respond to `Save Picture`. Column Info is the prize: it renders the
formula in JMP's own notation, which documents the argument order better than
any sentence can.

## A save log is NOT verification

Three times in one day a capture passed its automated check and was still wrong:

1. `ProbOpts#` was silently reset, so Poisson pmf returned P(X<=5)=0.7851 —
   a plausible probability, a perfect screenshot.
2. Method 2's picture was a `Table Box` I built rather than JMP doing the work.
   Both routes were described as captured; only one was.
3. Intermediate calculator stages showed a Binomial parameter panel beside a
   *Normal Distribution* curve, because `changeDist` rebuilds the panel but not
   the graph. Every file saved; every final value matched.

The pattern: **the check verified the number being looked for, not the picture a
student will see.** Before accepting any capture run:

- **hash every file and look for duplicates.** Two identical images mean a stage
  never advanced. That is how the Poisson collision surfaced — lambda = 4 is the
  calculator's DEFAULT mean, so "choose the distribution" and "enter the
  parameters" rendered byte-identical. When picking demonstration values, check
  them against the tool's defaults.
- **open the intermediate stages, not just the last one.** Only the end state is
  ever verified numerically.
- **redraw before every save** when a stage is captured mid-sequence.

## After the run

1. **Read the Log.** Count `saved` lines against expected: one output per example, plus
   one dialog per example that has a launch dialog.
2. **Measure the PNGs.** Portrait output means a layout option was ignored.
3. **Open the shots and read them against the panel text.** This is where the real errors
   were found — every one of the ch3 corrections (the mode workaround, the σ conversion,
   the stray box plot, a 4-mode/no-mode conflict) came from looking at a finished panel,
   not from checking that JMP produced a number. Verifying that a number appeared is not
   verifying that it is the right number, or that the rest of the picture belongs there.
4. **Refresh the snapshots** so the Function Finder and QB pick the changes up:
   `ot_snapshot.py --build-dir <_build>` then `ff_snapshot.py --ff <BEG_Function_Finder.html>`.
   Then `three_way.py --qb "<QB-source>/BEG4/json writer" --ch <N>`.

## Evidence tier

JMP moved **C → A** in `ot_snapshot.py` on 2026-08-04. It was tier C on the stated
grounds that it had "never been captured" — true until this pipeline existed. Tier is per
TOOL but evidence is per tool+example, so `_evidence()` still returns `vendor-doc` for any
example with no shot on disk. Chapters beyond the captured ones stay honest automatically.

The promotion matters: at tier C the reconciler reports `PROVISIONAL` and never acts. At
tier A the same row becomes `DRIFT` and is actionable — which is how the Function Finder's
missing JMP `syn` entry surfaced at all.

## THE PRE-FILLED DIALOG: `Set Selected` + `Main Menu`, never `<< Column Info`

Until 2026-08-04 this file said formula-column routes *had* no dialog shot, because
`Cols ▸ New Column ▸ Formula` "cannot be opened pre-filled from JSL". **That was never
tested, and it is false.** It cost 3.3.10, all 17 of ch5 and all 21 of ch6 their dialog
shot.

```jsl
Column( dt, "p" ) << Set Selected( 1 );
Main Menu( "Column Info" );          // the window IS enumerable and saveable
```

**Six plausible forms are accepted SILENTLY and open nothing**, including the two anyone
reaches for first — `Column( dt, "p" ) << Column Info` and `<< Formula Editor`. They
return without error. Only `Main Menu` fires the real menu command. `Main Menu( "New
Columns" )` works the same way and gives the New Columns dialog.

Use **Column Info**, not `Main Menu( "Formula" )`. The Formula Editor does open and does
hold the right formula, but **the left third of its saved PNG is a black slab**. Column
Info is the better picture anyway: it shows the whole setup — name, data type, modeling
type, format, and Column Properties ▸ Formula with the formula in JMP's own notation —
and its title bar reads `'p' in table '6.2.10c'`, so every shot self-identifies.

Probe before believing any of this changed: `jmp_probe_formula_dialog.jsl` judges each
candidate by a **window-list diff and whether a PNG lands**, never by whether the message
returned.

## Two things that make a run look successful when it is not

- **Every route's `.bat` must name its OWN `.jsl`.** The generator hardcoded
  `jmp_ch03.jsl`, so `Capture JMP Ch05`, `Ch5_1` and `Ch06` all silently re-ran chapter 3
  — overwriting ch3's shots with identical ones and printing a Log full of
  `saved (1 try)`. A perfect-looking run that produced nothing for the chapter on the tin.
- **`SaveShot` must DELETE the target before saving.** It took `File Exists` as proof it
  had just written the file, so on any RE-RUN a failed `Save Picture` found the previous
  run's PNG and reported `saved`. It could not tell "written now" from "was already
  there" — the one thing it exists to catch — and re-runs are routine.

## Hash the output: the bug is two things sharing one picture

The reason to hash captures is **not** corruption. It is that two examples which should
differ come out byte-identical, and every one of them looks perfectly fine on screen.
Three instances in one day:

- ch3's launch dialogs were **4 distinct images across 17 examples**: 13 tables named
  their column `"Data"`, and `Relaunch Analysis` photographs names and roles, never
  values. Naming each column after its own quantity took it to 16.
- the ch3 FF descriptive and box-plot sets shared a dataset, so their two launch-dialog
  shots were identical — the same mistake, made again three hours later.
- 5.1.3 / 5.1.4 legitimately share one dialog, because `jsl_for_disc` always names its
  columns `Outcome` and `f`. Sometimes identical IS the truth; hashing tells you where to
  look, not what the answer is.

**A colon in a table name breaks `Window( ... )`.** `Window( "Descriptive Statistics: One
Variable" )` does not resolve; `SaveShot` logs FAIL for that one file while the rest of
the run writes fine. Keep table names short and punctuation-free.

## Known gaps

- **`ff_snapshot` tracks step TEXT, not images.** A duplicated, swapped or broken step
  image passes the drift check silently. One such duplicate (Excel steps 11/12 of
  Descriptive Statistics: One Variable, the ToolPak result shown twice) was found by eye,
  not by the checker.
- **THE FUNCTION FINDER AND THE OT WIDGET READ DIFFERENT IMAGE STORES.**

      stat-tools/img/<tool>/      what the Function Finder renders
      _build/<tool>_shots/        what the Other-Technologies widget renders

  Nothing links them. Commit `9f24288` fixed the clipped R shots for the discrete random
  variable in the OT store; the FF went on showing the superseded `weighted.mean(...)`
  one-liner for five days, **next to its own step text telling the student to type
  `mu <- sum(x*p)`**. A fix in a `*_shots` folder does NOT reach the Function Finder.
  `sync_ff_images.py` records each tracked FF image's source hash so this shows up as
  DRIFT; as of 2026-08-04 it reports 47 tracked and **388 untracked** hand-placed images.
  JMP's are generated straight into `stat-tools/img/jmp` by `jmp_ff_steps.py`, so for JMP
  the generator IS the link.

## Calculator and explorer display (OT walk 8.5, live 2026-12-18)

- **DF redraws only when focus leaves the box.** The Distribution Calculator's Chi Square opens with DF 4;
  typing 74 in DF changes nothing on screen until Tab (or a click elsewhere). A step that types DF ends with Tab
  (`phaseB/jmp/P2_chisq_defaults.jpg`, `P2_8_5_4.jpg`; OT walk 8.5 JMP-6 / F49).
- **The Sample Size Explorer rounds what it shows.** After typing 0.092971 in Relative Size the box shows 0.093,
  while the profiler keeps 0.092971 and gives Sample Size 1336.2673 (Lower Bound, 0.995). A step says so; an alt
  reads the box as shown (`phaseB/jmp/P4_explorer_0.092971.jpg`; OT walk 8.5 JMP-1).

## Environment

Windows with JMP installed (developed against **JMP Student Edition 19**, which runs JSL
in full — `File ▸ New ▸ Script`, Ctrl+R to run). No Python packages needed: the generator
emits JSL and JMP does the rest. **This skill cannot run the capture** — generate the
`.jsl`, then the operator double-clicks
`Capture JMP Ch<NN> (double-click me).bat` and presses Ctrl+R. Say so plainly.

## Family

Tool #7 of nine. Unlike the Excel/R/Minitab/Rguroo/SPSS skills, the generator lives in
`Other_Technologies/_build/jmp_shots_capture.py` rather than in this skill, because it
imports `build_ch<NN>_otech.py` to read the `EX` table directly — JMP has no CSV spec of
its own. Shots land in `_build/jmp_shots/<slug>_output.png` and `<slug>_dialog.png`. The
widget is built by `hawkes-other-technologies-widget`; downstream consistency is checked
by `hawkes-qb-method-blocks/scripts/three_way.py`.

## Random samples: two methods (BEG4 1.3.3, 2026-10-29)

`scripts/jmp_random_ch01.py` (run copy: `_build/`) writes `jmp_random_ch01.jsl` with `//!` on
line 1, launches JMP with it, waits for the DONE file and checks the values it logs. It RAN on
this machine from the script itself (no Ctrl+R). `--no-run` re-checks the last run only.
`scripts/probe_133.jsl` is the probe that found the window and control facts below.

- **Method 1, with replacement:** a 10-row table, Store ID with the formula
  `Random Integer(1, 325)` (JMP Help: "If you specify two arguments, the integers are between
  and include the values of the two arguments"). It repeats (one capture drew 12 twice).
  **Rows > Add Rows keeps the IDs already drawn and draws one for the new row** (tested), so
  that is the book's "generate another number" step. Pictures: the table and Column Info.
- **Method 2, without replacement:** a pasted column of 1..325 (tested: `Main Menu("Paste")`
  of a newline list gives 325 numeric rows in Column 1), then **Tables > Subset**, Rows
  **Random - sample size** = 10. JMP Help says a random sample of the whole table "is a
  random shuffle of the rows", which implies no repeats; the capture checks 10 distinct.
  The new table keeps file order, so IDs read smallest to largest.
- **`Window("Subset")` and `Window("Store ID")` resolve to NOTHING** although those are the
  exact titles in `Get Window List()`. Take the window FROM the list
  (`wl[i] << Get Window Title == "Subset"`); Save Picture and XPath then work.
- **The Subset dialog is drivable from JSL:** its 8 radios are separate one-item RadioBoxes
  (the 5th is "Random - sample size : "), its NumberEditBoxes are [sampling rate, sample size
  (default half the table), preview size]; `rb[5] << Set(1)`, `nb[2] << Set(10)`, then click
  the ButtonBox named "OK". Verified by the RESULT (10 rows, all different), not by the call.
- **Crop the Subset dialog's Preview off**: it is its own random draw and never matches the
  new table, which would confuse a student comparing the two.
- **JSL's newline escape is `\!n`**, not `\n`; a `"\n"` in Save Text File is written as a
  literal backslash-n. The reader accepts both.
- Force-closing JMP (`taskkill`) was refused by the session's safety check; scripts close
  their own leftover windows at the start instead.

**OT walk 1.3 (Hala 2026-12-05).** Live checks A2, B1 and B2/B3 are recorded in
`QB-source/Claude outputs/OT_walk_1.3_2026-12-05/` (`reach/`, `walk/1.3.3/`).
- **The student's route and names (F19):** File > New > Data Table gives "Untitled" with
  Column 1; the driver uses `New Table()` with no name, `Add Rows`, and renames Column 1 to
  Store ID. Method 2 sets Column 1 to 1..325 (`Set Values`) and keeps that name, so the
  pictures show "Untitled", "Subset of Untitled 2" and "Column 1". No Fixed Dec format.
- **No fixed seed (W1):** three fresh launches the same evening drew three different Method 1
  samples, so JMP gets no seed step (unlike SPSS, which starts at 2,000,000).
- **JMP 19 crashes when another program reads its windows.** Five crash records of
  2026-12-05 (`%TEMP%/JMPCrashReports/19/*.jer`) all fault in RPCRT4.dll with
  UIAutomationCore.dll loaded, at times when a UI Automation script (the SPSS driver's window
  search) was running with JMP open. Run JMP alone: close SPSS first; the Ch01 batch file runs
  SPSS before JMP and closes it.
- **After a crash, JMP opens a "JMP quit unexpectedly / Send Report to JMP" window** that blocks
  the script after its first picture. Click Cancel (do not send) and close JMP before a run.
- Ch01 pictures go into the widget with `swap_ch01_pictures.py`, never `build_ch01_otech.py`
  (superseded: it re-made the widget and undid the walk's fixes).

## Hypothesis tests (BEG4 ch10, 2026-11-03)

Runner `Capture JMP Ch10 (double-click me).bat`; generator `make_ch10_jmp.py` (its
docstring lists every route); per-example check in `jmp_ch10_verify.txt`. All 16 kept.

- **10.2-10.4: Help > Sample Index > Tool > Calculators**, `TestMean.jsl` /
  `TestProportion.jsl`, Summary Statistics. Drive them through their OWN source: load
  the text up to `makeinputchoice`, `Eval( RunSummaryStats )`, set `statistic`
  (1 z, 2 t), `alternative` (1 two-tailed, 2 less, 3 greater) and `parmVal`, then
  `changeSummary; changeInference`. One window holds the inputs, the critical value(s)
  and the p-value, so one picture serves both methods. Results are rounded to 4
  decimals, and the p-value is computed from the ROUNDED z.
- **10.5:** no one-variance test takes summary data (Test Std Dev needs rows; no
  calculator ships) -> one-row formula table, `ChiSquare Quantile` and `ChiSquare
  Distribution`, pictures of the table and Column Info.
- **10.6: `Test Probabilities( Test( Hypothesized ), p1, f, p2, f, ... )`**, sent to the
  platform, values in SORTED level order (day names sort Sunday..Saturday). Two silent
  traps, both caught by probing: positional values inside `Nominal Distribution(...)`
  are ignored (Hypoth Prob "."), and without the `f` flags only the FIRST value is
  fixed while the rest are filled from the sample (10.6.2 gave p = 0.9952, not 0.5662).
  The form came from JMP's own Scripting Index text, read out of `jmp.exe`.
- **10.7:** `Contingency( Y(), X(), Freq() )`, then `Mosaic Plot( 0 )` and
  `Contingency Table( Total %( 0 ), Col %( 0 ), Row %( 0 ) )` (both honoured).
- **10.6/10.7 critical value:** JMP prints none -> one-row table with `ChiSquare
  Quantile( 1 - alpha, df )`.
- Column Info windows are titled with the column name ALONE (`p`).
  `Window( name ) << Size Window( w, h )` widens a data-table window, but JMP keeps it
  ~556 px tall: crop the picture afterwards (`make_ch10_jmp.py --crop`).
- Probe before capture: five short probe runs (`jmp_ch10_probe*.jsl`) each logging the
  text JMP shows, then the capture written from them. It worked first time.

## Two raw categorical columns; Contingency options; chi-square formula columns (2026-11-04)

Fit Y by X with no Freq counts the rows itself. Counts only: `Contingency Table(Total %(0),
Col %(0), Row %(0))` and `Mosaic Plot(0)` (Contingency Table / Contingency Analysis red
triangles; sourced in tool_docs). ChiSquare Quantile and ChiSquare Distribution take / give
the area to the LEFT (JMP's wording in tool_docs). Scripts: `make_jmp_ch10_ff_{a,c,cp}.py`.

Custom Quantiles opens with **Compute smoothed empirical likelihood quantiles** ticked; clear it to get the plain
quantiles (3.3.1, OT walk 3.3, 2026-12-19). JMP has no setting for the textbook's quartile method.
