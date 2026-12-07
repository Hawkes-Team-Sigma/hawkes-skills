---
name: hawkes-tech-capture-ti
description: "Produce NEW TI-84 Plus CE screenshots for Hawkes stats lessons from TI-SmartView CE. Takes a chapter's examples (book PDF for screen count/type, BEG4 Other Technologies files for the numbers) and emits a ready-to-run ti_chNN_examples.csv plus the double-click .bat; the driver presses every calculator key, reads the answer back and takes each right screen with SmartView's own Screen Capture (exact 320x240 pixels). Use for \"make the TI screenshots for chapter 9\", \"TI-84 shots for 8.3.4\", \"the TI capture failed\", \"grey TI copies\", \"which keys for invT on SmartView\". Tool #7 of the nine-tool capture family; the widget it feeds is built by hawkes-other-technologies-widget."
---

# TI-84 Plus CE screenshot production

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

- `Other_Technologies/_build/docs/RUNBOOK_ti.md` — the full runbook and every SmartView quirk
- `Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md` — patterns shared by all nine tools
- the docstring and comments of `_build/ti_example_shots.py`
- `_build/docs/ti_reference/smartview_ce_keyboard_shortcuts.png` — TI's own key map

Most-skipped rules: **wait for the screen, never a fixed sleep** (SmartView drops keys pressed
while a menu is drawing); **verify the VALUE on screen** before keeping a frame; **read menu
positions off a real screen**, never from memory.

Learn something new about SmartView? **Write it back** into `RUNBOOK_ti.md`. The next chapter
must read it, not rediscover it.

**Examples in → spec CSV + runner out.** The driver (`ti_example_shots.py`) already exists and
presses every key itself. This skill writes its input. The capture runs on the user's Windows
machine from the batch file, never by taking over their screen.

## Source of truth

| What | Source |
|---|---|
| Numbers typed, answers expected | **BEG4 Other Technologies (OT) files** — always |
| How many screens per example, what each shows | the book's TI-83/84 Plus tab (BEG3 PDF is fine for this) |

BEG3 screens carry stale numbers (5.2.5 n=15→12; 6.3.1 1831→150/250/60; 7.3.3 n=74→174;
7.3.4 n=91→191; 8.3.4 new nitrate data). Never copy a number off a BEG3 screen. If the OT and
the book disagree on anything but the numbers, ask.

Two screens in the book (input, then output) → two rows, `<slug>_s1` and `<slug>_s2`.

## The pipeline

```
  book TI tab (count/type)  +  BEG4 OT files (numbers)
        |
        v
  ti_ch<NN>_examples.csv     slug, command, expect, enter, fresh, after, note
        |   python ti_example_shots.py ti_ch<NN>_examples.csv --selftest   (plan only)
        v
  Capture TI-84 Ch<NN> Examples (double-click me).bat   (user runs, SmartView open)
        |   each right screen: Ctrl+T (SmartView Screen Capture, 100%) x2 on blink-off
        |   order -> ti_shots/_work/capture_order.txt   (<slug>__a, <slug>__b)
        v
  user: Screen Capture window > Select All > Save into ti_shots/_work/saved > close window
        |   python ti_import_captures.py   (Claude runs it from the device shell)
        v
  ti_shots/ch<NN>/<slug>_ti.png   1280x960 (320x240 x4 nearest), less-black capture kept
        |   Make TI-84 grey copies (double-click me).bat
        v
  ti_shots/ch<NN>_grey/<slug>_ti.png   white -> book grey (233,233,233)
```

Logs, contact sheet, `_failed/`, `_checks/` go to `ti_shots/_work/ch<NN>/` (gitignored). The
chapter folders hold only book pictures, so they go to design as they are.

## Screen Capture rules (the picture method; do not go back to copying the window)

- Copying the SmartView window gives soft grey fringes (SmartView smooths its scaled screen),
  even maximized. That shipped once and was rejected. Only Screen Capture at **100%** is exact.
- Ctrl+T = Actions > Capture Screen. The window holds **44** (TI's limit). Each picture is
  captured twice, so **one chapter per run, 22 pictures max**. The user does one chapter at a
  time and saves once with the Save button at the bottom; do not try to save, rename, copy or
  delete captures from the script (all tried, all failed).
- Slider value 2 = 100%. A saved capture at 100% is 320x240.
- `pywinauto` flips the process DPI-aware on import: create `SmartViewCapture` **before**
  locating the screen.
- `find_window` must skip titles containing "screen capture", or keys go into that window.
- The capture window must sit beside SmartView, never over the calculator.
- Blink: learn the on/off ink levels for 1.3 s, fire Ctrl+T by SendInput right after the
  off edge. pywinauto's send_keys is too slow.
- Order file resets only on the first capture of a run when the window is empty.

## The spec

| Column | Meaning |
|---|---|
| `slug` | `ex_6_2_10a`, `ex_8_3_4_s1` |
| `command` | typed as the book writes it — tokens below |
| `expect` | required. `value`, `a\|b`, `has:x&y&z`, or `bottom:digits` |
| `enter` | `no` for input screens and the list editor (default yes) |
| `fresh` | `no` = continue from the previous row's screen, e.g. an `_s2` that only presses Calculate (default yes) |
| `after` | keys after ENTER, e.g. `[down*12]` to scroll 1-Var Stats |
| `note` | for people |

Tokens: `~` = (-); `E` = EE; `√(`; `{ }`; `normalcdf(` `invNorm(` `invT(` (DISTR 2/3/4);
`binompdf(` `binomcdf(` `poissonpdf(` `poissoncdf(` (DISTR, found by reading); `nPr` `nCr` `!`
(MATH > PROB); `[L1]`–`[L6]`; `[sto]` `[sq]` `[enter]` `[clear]` arrows; `[x*N]` repeats;
`[edit]`; `[L1head]` (cursor to the L1 heading); `[1-VarStats]`; `[ZInterval]` `[TInterval]` `[1-PropZInt]`; `[ClrAllLists]`.
Charts (2026-12-07, `ti_ch02_charts.csv`): `[Plot1]` `[window]` `[graph]` `[trace]` open a screen and wait for it;
`[SortD]` (STAT > 3:SortD( on the home screen); `[CellSheet]` (APPS > CelSheet, past the title and help);
`[csmenu:45]` (CellSheet MENU, then items in order: 4:Charts > 5:Bar); `[text:APT]` (a text cell: quote, then
2nd ALPHA letters); `[range:A1:A4]` (a range in a chart box); `[name:FRESH]` (a chart name box after `[clear]`:
CLEAR turns letters off there, so it presses 2nd ALPHA first; without it FRESH typed as "*^").
An unknown token stops the run before any key is pressed — always `--selftest` a new spec.

Which `expect` form:

- home-screen answer → the value, full precision (5 significant digits are compared)
- 1-Var Stats, intervals, input screens → `has:` with the values that prove the screen
- list editor → `bottom:` with the start of the line under the grid (`L1={4.85,…` → `bottom:4.85`)

Real rows:

```
ex_6_3_1,"normalcdf(~1E99,150,250,60)",0.04779035227,yes,yes,,P(X < 150)
ex_7_3_3,"normalcdf(0.073,0.093,0.083,√(0.083(1-0.083)/174))",0.367446171,yes,yes,,BEG4 n=174
ex_4_5_10,9!/(1!4!2!2!),3780,yes,yes,,TENNESSEE
ex_8_1_6_s1,"[ZInterval][right][enter][down][clear].36[down][clear]24.3[down][clear]431[down][clear].95[down]",has:431&24.3,no,yes,,input
ex_8_1_6_s2,,has:24.266&24.334,yes,no,,Calculate
ex_8_3_4_s1,"[ClrAllLists]{4.85,4.28,...}[sto][L1][enter][edit][L1head]",bottom:4.85,no,yes,,cursor on L1 heading
```

## SmartView rules that cost a day each

1. **MODE opens on row 2 (NORMAL).** CLASSIC = `up, right, enter`; STAT WIZARDS OFF = 11 downs,
   `right, enter`. Verified by status bar **CL** and normalcdf( pasting on the home screen.
2. **Keys pressed while a screen draws are lost.** Every menu waits (`press_until`, 3 tries);
   every row waits for `wait_stable` (screen quiet twice, < 150 changed pixels, 60 s cap)
   before ENTER and before the picture. Long commands were cut off without it.
3. **Focus:** after a toolbar click, keys go to the toolbar. The driver clicks the blue 2nd
   key **once** (double-click leaves 2nd on) then CLEAR × 2.
4. **binom/poisson menu letters vary by OS:** UP once (wraps to last page), read names, count
   lines. Order: binompdf, binomcdf, invBinom, poissonpdf, poissoncdf, geometpdf, geometcdf.
5. **MATH > PROB is right × 3** (tabs MATH NUM CMPLX PROB FRAC). Reading "nPr" failed.
6. **List editor remembers its cursor row, and only the first UP registers.** Use
   `[edit][L1head]`. **Lists survive between runs:** every list row starts with
   `[ClrAllLists]`, or another chapter's L2/L3 show up.
7. **The text reader misreads TI digits** (3/8, 4/9, 1/7, 5/6, 0/8 …). Look-alikes are
   tolerated; still, frames failed on misreads in every chapter. A failed frame that matches
   the OT **digit for digit by eye** is promoted: `_failed/<slug>.png` → `ch<NN>/<slug>_ti.png`,
   plus a line in `_capture.log`. Never promote without comparing.
8. **A run can skip the RAM reset** (already CLASSIC): lists and the random seed carry over. Start every random or list-editor row with `[ClrAllLists][clear]`, and run screens that must show the same draw as one `fresh=no` sequence (1.3.3, 2026-10-29). Random lists are checked with `has:` and by eye.

9. **normalcdf is not the exact area (2026-11-18).** The TI-84 uses the textbook
   approximation A&S 26.2.17, so its normalcdf differs from Excel/R/Desmos from about the
   7th decimal (0.4400510148 vs exact 0.4400510718). `expect` for a normalcdf row is the
   TI value from `hawkes-qb-tech-answers/scripts/tech_answers.py` (`ti84_show(ti84_normalcdf(...))`),
   never the exact area. invNorm, binomcdf, poissoncdf and the rest have no model yet:
   their `expect` comes from a SmartView read-off.

## After the run

- Zoom into every picture: only pure TI colours, no grey fringe. Then every tile of
  `_work/ch<NN>/_contact.png`: screen type and count as in the book, numbers match the
  OT, nothing cut off, cursor where the book has it.
- Rerun = only missing/failed frames. `--only <slug>` for one; `--force` for all.
- Make grey copies. Design picks white or grey; the older TI-84 Plus look was rejected.
- When she says "commit", Claude commits to main from the device shell (rebase onto
  origin/main if behind); she pushes in GitHub Desktop. `_capture.log` and `_work/` are
  gitignored: never `git add` them.

## Working with the user

- She runs the batch file. Do **not** take control of her computer to run or fix a capture.
- **Test any capture change on a few pictures first** (`--only`), before a chapter run.
- Look up a tool's menus on the vendor's site; never guess them.
- Short messages, one thing at a time, get to the point. When she says a run worked, believe it.

## Status (October 2026)

BEG4 ch3 12, ch4 20, ch5 13, ch6 21, ch7 9, ch8 13 (88) — all retaken with Screen Capture,
1280x960 exact pixels, checked by eye against the OT, grey copies made.

December 2026: BEG4 ch2 charts, 20 pictures (`ti_ch02_charts.csv`, 18: bar 2.2.3, Pareto 2.2.4, side-by-side
2.2.5, histograms 2.3.1 and 2.3.2, line graph 2.3.8; plus the pie 2.2.2 s1, s3), in `ti_shots/ch02` and `ch02_grey`.
Batch files: "Capture TI-84 Ch2 charts" and "Retake TI-84 2.2.5 side-by-side". No TI steps for the stacked bar
graph (2.2.6) or the stem-and-leaf plots (2.3.3-2.3.5): neither STAT PLOT nor CellSheet draws them.

## Chart route rule (Hala 2026-12-07)

STAT PLOT first, because it is on every TI-83/84 Plus; the CellSheet app only where STAT PLOT cannot draw
the chart (pie, side-by-side bar). Bar graph and Pareto = Histogram type over category numbers (SortD( first
for Pareto); line graph = xyLine. The Plot1 Type cursor always starts on the first icon: Histogram is
`[down][right][right][enter]`, xyLine `[down][right][enter]`.

## SmartView: Large Display ON, maximized (2026-12-07)

The runs that worked measured the Large Display screen (about 1255 x 941, scale 3.9). With Large Display
off the screen is 364 px and the run stops ("too small"); the driver now maximizes the window and sends
Ctrl+L once if the scale is too small. A run that logs "MODE did not change" had SmartView minimized or
behind another window: the driver now stops with "SmartView did not come to the front". Never toggle
Large Display or run a capture yourself to test: Hala runs the batch files.

## QB math sign-off specs (2026-11-01)

`ti_signoff_chNN_partK.csv` specs (slugs `so_<lesson>_<question>_p<part>`) type
QB questions' sign-off lines, written by QB-source `tools/ti_signoff/plan_chNN.py`.
The driver writes them to `ti_shots/signoff/chNN` and `ti_import_captures.py`
files `so_` captures there, never in the book's chapter folders. Their batch files
("Math Sign-off TI-84 ChNN part K") do not rebuild any panel. Same 22-picture limit.
See `hawkes-qb-rebuild`, "The sign-off".

## Family

Tool #7 of nine. Shared contract: `Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`.
The older guided script `ti_ff_shots.py` (a person presses keys) is for Function Finder cards,
not book examples.

## One list per chapter; the extra capture (2026-11-04)

Run a chapter's Finder screens as ONE list (`ti_ch10_ff_all.csv`, 31 screens) so SmartView
is set up and saved once. SmartView saved one MORE capture than the run took (a blank home
screen, last): check the contact sheet and move the stray file out of `_work/saved` before
`ti_import_captures.py`. A `has:{1` check failed on a correct list screen (the list prints
with spaces): look before retaking.
