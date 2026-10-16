---
name: hawkes-tech-capture-ti
description: >
  Produce NEW TI-84 Plus CE screenshots for Hawkes stats lessons from TI-SmartView CE. Takes
  a chapter's examples (book PDF for screen count/type, BEG4 Other Technologies files for the
  numbers) and emits a ready-to-run ti_ch<NN>_examples.csv plus the double-click .bat; the
  driver presses every calculator key, reads the answer back and keeps only right frames.
  Use for "make the TI screenshots for chapter 9", "TI-84 shots for 8.3.4", "the TI capture
  failed", "grey TI copies", "which keys for invT on SmartView". Tool #7 of the nine-tool
  capture family; the widget it feeds is built by hawkes-other-technologies-widget.
---

# TI-84 Plus CE screenshot production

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
        |
        v
  ti_shots/ch<NN>/<slug>_ti.png  (+ _contact.png, _capture.log, _failed/)
        |   Make TI-84 grey copies (double-click me).bat
        v
  ti_shots/ch<NN>_grey/<slug>_ti.png   white -> book grey (233,233,233)
```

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
`[edit]`; `[1-VarStats]`; `[ZInterval]` `[TInterval]` `[1-PropZInt]`; `[ClrAllLists]`.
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
ex_8_3_4_s1,"{4.85,4.28,...}[sto][L1][enter][edit][left*6][right][left][up]",bottom:4.85,no,yes,,cursor on L1 heading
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
6. **List editor remembers its cursor row, and only the first UP registers.** To land on the
   L1 heading after long data: `[edit][left*6][right][left][up]`.
7. **The text reader misreads TI digits** (3/8, 4/9, 1/7, 5/6, 0/8 …). Look-alikes are
   tolerated; still, frames failed on misreads in every chapter. A failed frame that matches
   the OT **digit for digit by eye** is promoted: `_failed/<slug>.png` → `ch<NN>/<slug>_ti.png`,
   plus a line in `_capture.log`. Never promote without comparing.

## After the run

- Look at `_contact.png`, every tile: screen type and count as in the book, numbers match the
  OT, nothing cut off, cursor where the book has it.
- Rerun = only missing/failed frames. `--only <slug>` for one; `--force` for all.
- Make grey copies. Design picks white or grey; the older TI-84 Plus look was rejected.
- The user commits to main and pushes in GitHub Desktop. Give her a COMMIT batch file, never
  run git from a sandbox against her repo.

## Working with the user

- She runs the batch file. Do **not** take control of her computer to run or fix a capture.
- Short messages, one thing at a time, get to the point. When she says a run worked, believe it.

## Status (October 2026)

BEG4 ch3 12, ch4 20, ch5 13, ch6 21, ch7 9, ch8 13 — all captured, all checked, grey copies made.

## Family

Tool #7 of nine. Shared contract: `Other_Technologies/_build/docs/TECH_CAPTURE_PLAYBOOK.md`.
The older guided script `ti_ff_shots.py` (a person presses keys) is for Function Finder cards,
not book examples.
