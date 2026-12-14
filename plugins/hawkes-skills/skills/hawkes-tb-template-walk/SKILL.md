---
name: hawkes-tb-template-walk
description: Walk one QB tech block TEMPLATE (the 9-tool Technology Instructions block in tools/tech_block_templates) as a student, in every real tool, for every question that uses it. Four checks (Hala 2026-12-10) - (1) a student who follows the steps in the real tool gets exactly what the panel says, starting from the stem's Copy Data; (2) an NVDA screen-reader walk; (3) a full keyboard and axe check; (4) the answer and the digits the tool shows match the panel, judged for that problem's rounding. Findings go on one page per fix as a template change naming every question on it, measured across all templates first; nothing changes before Hala's yes. Built from the pilots on 5.3_poisson_cumulative_ot and 8.3_t_interval_raw. Triggers - walk the template, walk the tech block template, template walk, walk 8.3_t_interval_raw, walk the templates in phases, tech block student walk, does the tech block work in the tool, NVDA on the tech block, check a template's steps in Minitab, phase walk of the tech block library.
---

# Tech block template walk

Built 2026-12-10 at Hala's request: "for each template I need you to walk each tool … 1. walk the steps in the tool
and make sure a student following the steps gets exactly what they are told from the panel 2. screenreader NVDA walk
3. accessibility and keyboard full check 4. answer and number of digits shown as the panel says … the walk need to
open the tool and walk as a student." Piloted on `5.3_poisson_cumulative_ot` and `8.3_t_interval_raw`
(`QB-source/Claude outputs/TB_walk_<template>_2026-12-10/FINDINGS.md`: read both before a first walk).

Load with it: `hawkes-qb-method-blocks` (how blocks and templates are built), the tool experts
(`hawkes-tool-<tool>`: route list and sources; a route claim needs a vendor source, memory evidence-rules),
`hawkes-beg-authoring-rules` §4 Copy Data, `hawkes-widget-accessibility` (keyboard and NVDA rules).
Read `references/TOOL_NOTES.md` (how each tool behaves for a student, learned in the pilots) and
`references/KNOWN_FINDINGS.md` (findings already raised: confirm and add questions to them, never raise them again).

## Binding rules (QB-source CLAUDE.md, "Tech blocks: the template is the source")

- **A walk changes nothing.** Every finding becomes a template change on its page, naming every question on the
  template, and waits for Hala's yes. Then template + all its blocks + the library change and commit together.
- **One fix, one page, one yes**: before a finding's page, search every template for the same problem
  (`scripts/reach.py`) and put them all on the same page.
- **A difference that belongs to one question** (its numbers, its column name, its decimals) is a slot
  (`SLOT_HAND` or a column), never literal text in the template. Template wording stays the same for every question.
- **Digits are judged per problem** (Hala 2026-12-10): as the student in THIS problem, does what the tool shows give
  the asked rounding, or what a later step needs? There is no general digit rule; a tool that shows more keeps it.
  Check 4 still records every place where the panel's number is not what the tool shows: the student must see the
  number they were told.
- **Recommend the fix** (memory recommend-dont-ask-design): every finding comes with the fix you pick and why. Ask
  Hala only what only she can decide.
- **Every finding quotes its rule** (memory findings-need-rule-check): Hala's check number, a house rule, or a
  vendor source.

## Phases

One phase = the templates of one chapter, in chapter order (the same functions sit together, so one walk finds
a problem once). Inside a phase, walk the templates with the most questions first. A template with no questions
is walked with its source question (`question` in its spec in `tools/tech_block_templates.json`); with neither it
waits. Record each template's walk state on the library page with the fix pages (the library is rebuilt by
`python tools/build_tech_block_library.py` after any template change).

## Run one template

0. **Screen and sign-ins.** TI-SmartView, Excel, SPSS and JMP need the screen; NVDA needs it idle. Ask Hala once
   for the screen and say plainly when it is free again. Minitab and Rguroo need her sign-in: start ONE walk window
   for both (`scripts/walk_window.py`, in the background) and ask her to sign in to both tabs once. Never use the
   browser pane for Minitab (it blocks the clipboard and typing). Never reload the walk window.
1. **Prepare.** Serve the library (`python -m http.server 8807` in `QB-source/tech_block_library`), then
   `python scripts/prep_tb_walk.py <template>`. It makes the run folder `Claude outputs/TB_walk_<template>_<date>/`
   with `questions.md` (questions, slots, rounding asked, Copy Data shape), the Copy Data clipboards
   (`clip_<q>.txt`, exactly as Learn copies; `clip_<q>__<column>.txt` = one column's numbers),
   `panels_full.txt` (every panel's text) and `walk.md` (the sheet to fill in).
2. **Check 1 and 4, tool by tool, as a student.** For each question (version 1; every version where the numbers
   change the display, e.g. a value under 1 in SPSS, or a column shared by tools):
   - Start where a student starts: a fresh sheet, data set or list as the student would find it (a used TI keeps
     its old lists). Put the stem's **Copy Data** on the clipboard (`scripts/setclip.py clip_<q>.txt`) and paste it
     exactly where the step says. Only when that fails, also try the readings alone, to learn the tool's number.
   - Follow every step word for word. A step that needs knowledge the panel doesn't give (a hidden toolbox, Tab
     or Enter to update, a box that refills itself) is a finding.
   - Read the number the tool shows by default, then after the panel's digits step if it has one. Compare with the
     panel's Result line and with the question's rounding.
   - Pictures of every result in the run folder. Desktop tools by screenshot; web tools by `scripts/w_do.py`
     (Minitab tab 0, Rguroo tab 1) or a Playwright script; Excel by COM in its own instance (`DispatchEx`, close
     without saving); R in webR or the R expert's route.
   - Fill the row in `walk.md`: steps pass/fail with what happened, shown vs panel, Copy Data paste, notes.
3. **Check 3: keyboard, axe, zoom, forced colours (strict; rebuilt 2026-12-14).** The old check recorded where
   focus went and left the call to the walker; it passed the Tab gap Elite found on 7.3.RD1 (Tab after choosing a
   tool skipped the start of the steps on every template, Ch3 to Ch7). Now:
   `python scripts/a11y_walk.py <QB-source>/tech_block_library/q/<template>.html a11y_<template>.json`.
   Every check has a written PASS rule (`references/A11Y_CHECKLIST.md`, built from all of Elite's accessibility
   notes, `hawkes-widget-accessibility` rules 1-87 and the QB rules): K1 Tab after EACH tool, by arrow and by click,
   lands where no panel text comes before it; K2 chooser one Tab stop, arrows wrap, one panel shown; K3 ring;
   K4 no Tab stop outside the shown panel, nothing focusable aria-hidden; K5 Shift+Tab back; K8 table box named
   once (rule 51); T2 no math in a lookup table or its highlight sentence; S2-S16 speech proxy (MathJax speech +
   text + sr-only) against fixed word rules; V1 axe; V2 200%; V3 320 px reflow; V4 text spacing; V5 forced
   colours; V6 24 px targets. A FAIL line is a finding; never pass one by judgement. Then confirm the keyboard
   results in Learn on one block (real keys in Hala's Learn tab; answer the step before opening the Solution).
4. **Check 2: NVDA, every panel, keyboard only.** When the screen is idle, from the run folder:
   `python scripts/nvda_panels.py <template>.html <question index> [downs]` (for each tool: arrow to it, Tab through
   its panel in focus mode, Escape and read down in browse mode), then
   `python scripts/nvda_merge.py <template>_marks_q<N>.txt <template>_q<N>.log heard_<template>_q<N>.txt` (in `nvda/`)
   and `python scripts/nvda_judge.py nvda/heard_<template>_q<N>.txt a11y_<template>.json`. The judge's fixed rules
   (first thing heard after Tab, chooser purpose, "period", "asterisk"/"star", "times" after a name, "minus" before a
   number, joined words, doubled reading, bar captions) decide; the log is never judged by ear. Rule 77 asks for
   Firefox as well as Chrome: run both when Firefox is installed, and say so when it is not.
   (`nvda_walk.py` is the older single-panel run: browse read-down of the default panel and Excel only. Not enough.)
5. **Findings.** For each problem: what the student did and got, the rule quoted, the reach
   (`python scripts/reach.py "<regex>" [--tool x] [--not "<regex>"]`, plus the questions on each template), and the
   recommended fix, saying which part is template wording and which part is a per-question slot or column. A problem
   already in `references/KNOWN_FINDINGS.md` is confirmed there with this template and its questions added, not
   raised again. Write `FINDINGS.md` in the run folder (shape: `references/FINDINGS_SHAPE.md`).
6. **Hand over.** Tell Hala: what passed, each new finding in a line with its reach and fix, what was left in the
   tools (unsaved sheets, data sets made on team accounts, a TI list changed), and that the screen is free. One
   message, every open decision in it (memory all-decisions-in-one-message).
7. **After her yes, per fix page** (QB-source CLAUDE.md): change the spec in `tools/tech_block_templates.json`,
   `python tools/make_tech_block_templates.py --only <name> --unlock`, re-apply to every block on it
   (`python tools/align_tech_blocks.py <ch> --book "<book>" --apply --only <sec.q>`), move any `SLOT_HAND` that
   moved, `python tools/check_tech_block_match.py`, rebuild the library, show the before/after page, commit together.
8. **Clean up.** Stop the walk window and the library server, close the tools without saving, update
   `references/KNOWN_FINDINGS.md` and `references/TOOL_NOTES.md` with anything new (in this repo, memory
   skill-edits-in-repo).
