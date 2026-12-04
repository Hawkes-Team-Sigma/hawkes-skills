---
name: hawkes-ot-walk
description: Multi-agent walk of the BEG4 Other Technologies (OT) learn-screen panels. One independent reviewer per tool (Excel, Desmos, Minitab, R, Rguroo, SPSS, JMP, Hawkes) checks its own panel against the tool itself and the vendor's documentation (math on the screenshot, steps vs screenshots, brief clear wording, a student's walk in the real tool, the top note, the route, accessibility and keyboard, data block, result vs book, screenshot currency, house style, cross-surface route match, display); then one merger agent audits every finding against its rule, finds patterns across tools, proposes fixes and ideas to make the panels better. Also owns the tool watch that stops screenshots going stale when a tool changes: the tool-version manifest, the monthly release-notes check and the five-example test set (canary). Triggers: walk the OT panels, review the Other Technologies tab, OT walk, check the tech panels for example X, independent tool reviewers, did a tool update change our screenshots, tool version manifest, canary run, release notes check, stale screenshots, Minitab changed its output.
---

# Hawkes OT walk: one reviewer per tool, one merger

Built 2026-12-03 at Hala's request. It copies the process of the two multi-agent pilots of that day (TH10 thread review, BEG4 7.1 QB walk) and the widget walk engine (`hawkes-widget-walk-lanes`). Read this file, then `references/REVIEWER.md`, `references/MERGER.md` and `references/TOOL_WATCH.md`.

Load with it:
- `hawkes-other-technologies-widget` (how the panels are built)
- the reviewer's own capture skill (`hawkes-tech-capture-<tool>`): the hand-walked routes and the gotchas
- `hawkes-tool-availability-note` (Hawkes reviewer)
- `hawkes-widget-accessibility` (every reviewer, check 7)

## The agents

| Agent | Panel | Live tool access |
|---|---|---|
| `excel` | Excel | Excel desktop (needs the screen) |
| `desmos` | Desmos (video, no pictures) | desmos.com, public, headless is fine |
| `minitab` | Minitab Web | app.minitab.com (Hala signs in) |
| `r` | R | RStudio on posit.cloud (Hala signs in) |
| `rguroo` | Rguroo | rguroo.com (sign-in each run) |
| `spss` | SPSS | SPSS 32 desktop (needs the screen) |
| `jmp` | JMP | JMP Student 19 desktop (JSL, needs the screen) |
| `hawkes` | Hawkes | Hawkes Stat Tool, hidden browser, no sign-in |
| `merger` | all eight | none; reads, re-checks, merges |

Reviewers never read each other's findings. TI-84 has its own tab and is not part of this walk.

## Every reviewer's checks (detail in `references/REVIEWER.md`)

Hala's checks (2026-12-03):
1. **Math matches the screenshot.** Every number in the steps and the Result line is what the screenshot (or video) shows, with the same decimals.
2. **Steps match the screenshots.** Every dialog, field, value and option named in a step is what the picture shows, in the same order. Every picture belongs to a step.
3. **Clear and brief.** No repetition, no over-explaining, one action per sub-step. Say it in fewer words when you can.
4. **Walk it as a student.** Follow the steps in the real tool from a fresh start. Flag a missing step, a menu path that is hard to find, a confusing or wrong instruction, or an output that differs.
5. **The note at the top.** When this tool does something a student must know (it differs from the book, it needs a conversion, it rounds or truncates, it reports a one-sided bound), a "Be aware!" note sits at the top and is worded like the other panels' notes. The brief's consistency list (top of `COMMON_BRIEF.md`) is checked item by item.
6. **The route is the right one.** The vendor's documentation shows this procedure computes what the example asks, and it is the tool's own procedure for the method (no formula detour while the tool has the procedure; memory no-claim-without-evidence).
7. **Accessible and keyboard-friendly.** Alt text says what the picture shows, including the values. The spoken text reads in order with no "times" or doubled words. The panel is reachable and usable by keyboard. Contrast and 200% zoom pass.

Added (approved 2026-12-03):

8. **Evidence first.** Start from what exists: the panel's pictures, the capture logs and `_build` driver files, the FF captures. Only what they don't prove goes to the live walk (memory tool-checks-use-existing-evidence).
9. **Data block.** Copy Data pastes into this tool as the steps say, and the numbers match the example.
10. **Result vs the book.** The Result line agrees with the book example's answer and rounding.
11. **Screenshot currency and quality.** Read `walk/<ex>/versions.md`. Pictures older than the tool's last logged release that touches this procedure are unverified until the live walk confirms them. Pictures are readable, cleanly cropped, and match the tool's current look.
12. **House style.** Key box for typed text and finishing buttons, menu path in one bold run, one action per sub-step, method sub-steps lettered, "Result:" line, no comparison with other tools (memory ot-no-tool-comparisons), the Hawkes availability note.
13. **Same route everywhere.** The menu path and controls match the Function Finder card and the QB tech blocks for the same method (`check_ot_ff_sync.py`; procedure, not wording).
14. **Display.** The panel fits the GT frame (740 px) and works at 375 and 320 px and at 200% zoom.

## Run it (main session)

0. **One lesson per walk** (Hala 2026-12-03: "run the widgets of one lesson at a time since they are basically using the same functions and methods"). A walk covers every OT example of one lesson together (e.g. 11.2: 11.2.1 and 11.2.2), never one example alone. Each tool reviewer walks its tool across all of that lesson's examples. The same route, note or picture problem is found once and fixed in every example of the lesson in one batch, with no carry-over from one example's walk to the next (pattern P6, OT walk 11.2.2). One merger and one fix list per lesson.
1. **Run folder.** `QB-source/Claude outputs/OT_walk_<lesson>_<YYYY-MM-DD>/` (e.g. `OT_walk_11.2_2026-12-04`).
2. **Skill copy.** Compare the repo `plugin.json` version with the installed copy; read the skills from `C:\Users\hassaf\GitHub\hawkes-skills\plugins\hawkes-skills\skills\` if the cache is older.
3. **Tool watch first** (`references/TOOL_WATCH.md`):
   ```powershell
   python "<skill>\scripts\tool_manifest.py" current
   python "<skill>\scripts\tool_manifest.py" stale
   ```
   Put the stale list for these examples in the brief.
4. **Freeze and split the panels:**
   ```powershell
   python "<skill>\scripts\prep_ot_walk.py" <run folder> 11.2.1 11.2.2
   ```
   (every example of the lesson; a chapter, `ch11`, only when Hala asks for one). This writes `walk/<ex>/<tool>/panel.md` (steps, Result, data block, pictures with alt text, spoken text), the pictures and video, `versions.md`, and `widgets/SHA256.txt`.
   `panel.md` also lists the tool's Sources lines; `versions.md` falls back to the newest `_build` capture log when the manifest has no version.
5. **Display check** (main session, headless Edge, no screen needed):
   ```powershell
   python "<skill>\scripts\display_check.py" <run folder> 11.2.1 11.2.2
   ```
   Every panel at 740, 375, 320 px and 200% zoom: sideways scroll, elements past the edge, notes not at the top, toggles and the shown view, video controls, console errors, Tab order, one screenshot per panel and size. Writes `walk/<ex>/display/display.md`; give each reviewer its rows for checks 7 and 14.
6. **Run the existing checks** for the chapters and save their output under `walk/checks/`:
   - `check_result_vs_picture.py chNN` (Tesseract 5.4.0, UB-Mannheim build, installed per user in `%LOCALAPPDATA%\Programs\Tesseract-OCR` on 2026-12-03; the script finds it there or on PATH. A row means look at that picture; values the steps compute by hand and RStudio's @/e zeros are already allowed for. Desmos videos are not read.)
   - `check_alt_numbers.py chNN` (advisory: Result values with 3+ decimals that no alt of the panel shows)
   - `check_ot_drift.py chNN` (also checks notes at the top, toggle wrap, spoken minus/negative, JMP Tab, Minitab trigger, key-box forms, Welch "smaller of")
   - `check_ot_ff_sync.py`
7. **Write `COMMON_BRIEF.md`** from `references/COMMON_BRIEF_TEMPLATE.md`: consistency list at the top, the book example text, the decision sources, the stale list.
8. **Phase A: all eight reviewers at once** (one message, Agent tool). Each gets the brief, its section of `REVIEWER.md`, its capture skill and the output format. Phase A covers everything that needs no screen or sign-in: checks 1-3, 5-14 from the material and sources, plus the live walk for Desmos and Hawkes (headless). Each reviewer ends Phase A with its **live-walk script**: the exact steps it wants run in the tool and what to read off the screen.
9. **Phase B: the live walks that need the screen or a sign-in**, one tool at a time. Tell Hala first in plain words: which tools, that the screen is busy, roughly how long, and where she must sign in (memory gui-captures-need-the-screen). Run each reviewer's live-walk script (prefer the existing driver in `_build`; walk by hand in the browser pane or desktop only when no driver exists; memory no-guessing-tool-steps). Send each reviewer its results by SendMessage; it finishes check 4 and 11.
10. **Save the returns.** Subagents cannot write findings files. Save each reviewer's checklist and findings as `checklist_<tool>.md` and `findings_<tool>.md`, word for word.
11. **Merger** once all eight findings files exist (`references/MERGER.md`). Save its `MERGED_FINDINGS.md`.
12. **Report to Hala** in a few lines: totals by severity, patterns across tools, the stale-screenshot list, the ideas, the decisions that are hers. Send `MERGED_FINDINGS.md`. Change nothing until she approves (memory propose-before-design-changes).
13. **After approval:** one batch of fixes in the widget files (patch in place; never a full rebuild that reverts later wording, memory ot-picture-swap-not-rebuild), `check_ot_drift.py`, then one check of the fixed items only (memory review-rounds-cap). Re-captures: record the version with `tool_manifest.py record`, then `tool_manifest.py build`. A disproved tool claim is git-grepped and fixed in every copy the same day (memory minitab-22-6-welch-df).
14. **The fix stage applies the approved list and nothing else** (Hala 2026-12-03, after the 11.2.2 walk drifted: "I did not say to do this one issue at a time"). Do not fix anything new on the spot or take it to Hala alone. That includes something a sweep turns up, something seen while fixing, a stale check or another surface (FF, guides, QB copies). Write it as one line in `NEW_FINDINGS.md` in the run folder: where, what the student sees, the evidence. A sweep the merger listed (a pattern across many panels) is run by independent agents like Phase A. Their returns go to the merger, which re-checks each item against its rule, finds contradictions between reviewers, and folds them into **one recommended list** with `NEW_FINDINGS.md`. Hala approves that list once, then the next batch is applied and checked once. Never a chain of single fix-and-report rounds.

## Binding rules for every reviewer

1. **Checklist first**, with quoted rules and their sources, numbered. A source it was told to load and didn't is a failure.
2. **Every finding:** quotes its rule (checklist number), is checked against the decisions (a reversal is dropped), names example, tool, step, picture and what the student sees (quoted), and gives one exact fix (new text, new picture needed, or new setting). No written rule → "Dropped (no rule)". The reviewer may raise a **JUDGMENT** item for "would mislead or lose a student" (check 4) for Hala to decide.
3. **Tool claims need evidence:** a vendor page (URL + quote) or a live run (screenshot path). Never from memory (memory no-claim-without-evidence).
4. **Severity:** MUST = wrong number, wrong route, a step that fails in the tool, picture contradicts the step, blocked keyboard or screen reader. SHOULD = a rule break. NIT = minor.
5. **Stay in your tool.** Notes about another tool go under "Cross-tool notes", one line each.
6. **Say what was not checked**, honestly (no sign-in, no Tesseract, video not opened...).

Findings table:

`ID | Example | Step / picture | What the student sees (quote) | Check # | Rule (quote + source) | Evidence (vendor URL, live screenshot, log) | Fix (exact) | Severity`

IDs: `<TOOL>-<n>`, e.g. `MT-3`.
