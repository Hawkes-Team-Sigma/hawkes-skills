---
name: hawkes-ot-walk
description: Multi-agent walk of the BEG4 Other Technologies (OT) learn-screen panels. One independent reviewer per tool (Excel, Desmos, Minitab, R, Rguroo, SPSS, JMP, Hawkes) checks its own panel against the tool itself and the vendor's documentation (math on the screenshot, steps vs screenshots, brief clear wording, a student's walk in the real tool, the top note, the route, accessibility and keyboard, data block, result vs book, screenshot currency, house style, cross-surface route match, display); then one merger agent audits every finding against its rule, finds patterns across tools, proposes fixes and ideas to make the panels better. Also owns the tool watch that stops screenshots going stale when a tool changes: the tool-version manifest, the monthly release-notes check and the five-example test set (canary). Triggers: walk the OT panels, review the Other Technologies tab, OT walk, check the tech panels for example X, independent tool reviewers, did a tool update change our screenshots, tool version manifest, canary run, release notes check, stale screenshots, Minitab changed its output.
---

# Hawkes OT walk: one reviewer per tool, one merger

Built 2026-12-03 at Hala's request. It copies the process of the two multi-agent pilots of that day (TH10 thread review, BEG4 7.1 QB walk) and the widget walk engine (`hawkes-widget-walk-lanes`). Read this file, then `references/REVIEWER.md`, `references/MERGER.md`, `references/TOOL_WATCH.md` and `references/ELITE_OT_NOTES.md`.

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
3. **Clear and brief.** No repetition, no over-explaining. OK, Continue and Run are never their own step; actions on one dialog screen share a line; no heading over a panel's only data list (Hala 2026-12-19; `check_short_steps.py`). Say it in fewer words when you can.
4. **Walk it as a student.** Follow the steps in the real tool from a fresh start. Flag a missing step, a menu path that is hard to find, a confusing or wrong instruction, or an output that differs.
5. **The note at the top.** When this tool does something a student must know (it differs from the book, it needs a conversion, it rounds or truncates, it reports a one-sided bound), a "Be aware!" note sits at the top and is worded like the other panels' notes. The brief's consistency list (top of `COMMON_BRIEF.md`) is checked item by item.
6. **The route is the right one.** The vendor's documentation shows this procedure computes what the example asks, and it is the tool's own procedure for the method (no formula detour while the tool has the procedure; memory no-claim-without-evidence).
7. **Accessible and keyboard-friendly.** Alt text says what the picture shows, including the values. The spoken text reads in order with no "times" or doubled words. The panel is reachable and usable by keyboard. Contrast and 200% zoom pass. Elite's own OT notes (`references/ELITE_OT_NOTES.md`, rules E1-E19) are checked every walk by `check_elite_ot_notes.py --live` over every widget; their fixes reach every widget it lists, not only the lesson (Hala 2026-12-15).

Added (approved 2026-12-03):

8. **Evidence first.** Start from what exists: the panel's pictures, the capture logs and `_build` driver files, the FF captures. Only what they don't prove goes to the live walk (memory tool-checks-use-existing-evidence).
9. **Data block.** Copy Data pastes into this tool as the steps say, and the numbers match the example.
10. **Result vs the book.** The Result line agrees with the book example's answer and rounding.
11. **Screenshot currency and quality.** Read `walk/<ex>/versions.md`. Pictures older than the tool's last logged release that touches this procedure are unverified until the live walk confirms them. Pictures are readable, cleanly cropped, and match the tool's current look.
12. **House style.** Key box for typed text and finishing buttons, menu path in one bold run, one line per dialog screen (OK joins it), method sub-steps lettered, "Result:" line, no comparison with other tools (memory ot-no-tool-comparisons), the Hawkes availability note.
13. **Same route everywhere.** The menu path and controls match the Function Finder card and the QB tech blocks for the same method (`check_ot_ff_sync.py`; procedure, not wording).
14. **Display.** The panel fits the GT frame (740 px) and works at 375 and 320 px and at 200% zoom.
15. **Same tool, same chapter, same look** (Hala 2026-12-05). The panel is built like the other panels of the same tool in the chapter and in chapters with the same functions (ch8-ch11 for inference): the same data step (a summary Copy block where a sibling has one, not typed labels), the same top-note wording for the same tool behaviour, the same route and step order for the same method. `check_same_tool_look.py chNN` lists the outliers; the reviewer reads its own tool's rows.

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
   - `scripts/check_short_steps.py chNN` of this skill (button-only steps, a heading over the only data list or repeating its first line, lists over 10 steps). Run it again after every fix batch; it must report 0 to fix.
   - `check_result_vs_picture.py chNN` (Tesseract 5.4.0, UB-Mannheim build, installed per user in `%LOCALAPPDATA%\Programs\Tesseract-OCR` on 2026-12-03; the script finds it there or on PATH. A row means look at that picture; values the steps compute by hand and RStudio's @/e zeros are already allowed for. Desmos videos are not read.)
   - `check_alt_numbers.py chNN` (advisory: Result values with 3+ decimals that no alt of the panel shows)
   - `check_ot_drift.py chNN` (also checks notes at the top, toggle wrap, spoken minus/negative, JMP Tab, Minitab trigger, key-box forms, Welch "smaller of")
   - `check_ot_ff_sync.py` and `check_ot_ff_sync.py --sc` (each Finder row's route summary against its Steps card)
   - `check_same_tool_look.py chNN` (check 15: same tool, same chapter, same look)
   - `ot_old_forms.py` (every approved old form, over OT, Finder, QB templates, INSTR pages and writer JSONs), `check_driver_actions.py chNN` (a driver sets what no step names), `check_alt_numbers.py --ocr chNN` (each picture's printed numbers against its alt), `check_instr_age.py` (INSTR pages that lag the Finder), `check_kbd_wrap.py chNN` (headless Edge at 320 px: no key box splits inside a name or number, and Copy gives the typed text; walk 4.6 T2), `python "<skill>\scripts\check_elite_ot_notes.py" --live --out walk/checks/elite_notes.txt` (Elite's 2026-09 OT accessibility notes E1-E19 over EVERY widget, static and keyboard; `references/ELITE_OT_NOTES.md`)
7. **Write `COMMON_BRIEF.md`** from `references/COMMON_BRIEF_TEMPLATE.md`: consistency list at the top, the book example text, the decision sources, the stale list.
8. **Phase A: all eight reviewers at once** (one message, Agent tool). Each gets the brief, its section of `REVIEWER.md`, its capture skill and the output format. Phase A covers everything that needs no screen or sign-in: checks 1-3, 5-14 from the material and sources, plus the live walk for Desmos and Hawkes (headless). Each reviewer ends Phase A with its **live-walk script**: the exact steps it wants run in the tool and what to read off the screen.
9. **Phase B: the live walks that need the screen or a sign-in**, one tool at a time. Tell Hala first in plain words: which tools, that the screen is busy, roughly how long, and where she must sign in (memory gui-captures-need-the-screen). Run each reviewer's live-walk script (prefer the existing driver in `_build`; walk by hand in the browser pane or desktop only when no driver exists; memory no-guessing-tool-steps). Send each reviewer its results by SendMessage; it finishes check 4 and 11.
10. **Save the returns.** Subagents cannot write findings files. Save each reviewer's checklist and findings as `checklist_<tool>.md` and `findings_<tool>.md`, word for word.
**One walk, one list, one batch (BINDING; matches hawkes-widget-walk-lanes 1.76.6; Hala 2026-12-03: "independent agents will run their check then report to one merger where it checks all findings and decides what to change and recommends changes and fix at once"; after the 11.2.2 walk drifted: "I did not say to do this one issue at a time").** A walk ends with ONE fix list that covers every panel a finding reaches: other examples, the Function Finder, guides and QB copies, not only the lesson walked. Hala answers it once, and everything she approves is fixed in one batch. Nothing is left over to be picked up later one item at a time: no sweeps run after approval, no single follow-up proposals. (11.2.2: the merger's patterns P4/P5 were swept after approval, one at a time. Each sweep turned up new items, the FF typing traps, OT boxes P4 missed and a stale check, and each became its own fix-and-report round.)

11. **Merger** once all eight findings files exist (`references/MERGER.md`). It returns a draft `MERGED_FINDINGS.md`.
11b. **Measure the reach (before anything goes to Hala).** For every pattern in the draft, measure across EVERY OT panel and every OT copy: the Function Finder, INSTR pages, guides and builders. QB copies (tech-block templates, writer JSONs, thread questions) and Learn are measured by grep only and go in the list as "Logged for QB" (see "OT only" below), never fixed or live-checked in this walk. Use a grep, a check script or a headless live run (e.g. typing every Desmos box on desmos.com), and save the output in `reach/`. **Excel routes (Hala 2026-12-06):** for every Excel function, ToolPak dialog, chart or menu route a finding changes, run `python "<skills>\hawkes-tool-excel\scripts\excel_impact.py" <route> --out reach/excel_<route>.md`. Its OT panels (walked or not, chapters not walked yet included) and FF cards are the fix's reach; its QB files go in "Logged for QB". **Minitab routes** the same way: `python "<skills>\hawkes-tool-minitab\scripts\minitab_impact.py" "<dialog or route>" --out reach/minitab_<dialog>.md`. **R functions** the same way: `python "<skills>\hawkes-tool-r\scripts\r_impact.py" <function or package> --out reach/r_<function>.md`. **Desmos routes** the same way: `python "<skills>\hawkes-tool-desmos\scripts\desmos_impact.py" "<route or menu>" --out reach/desmos_<route>.md`. **Rguroo dialogs** the same way: `python "<skills>\hawkes-tool-rguroo\scripts\rguroo_impact.py" "<dialog or distribution>" --out reach/rguroo_<route>.md`. **SPSS routes** the same way: `python "<skills>\hawkes-tool-spss\scripts\spss_impact.py" "<menu path, function or command>" --out reach/spss_<route>.md`. A fix that reaches a Function Finder **TI-84** card: `python "<skills>\hawkes-tool-ti84\scripts\ti84_impact.py" "<command>" --out reach/ti84_<command>.md` (book screens and QB files go in "Logged for QB"). A route fixed in this walk is fixed in every panel that uses it, in this batch, not when that chapter's walk comes. When the measurement needs a live run that needs no screen, run it now. When it needs a new check (memory hawkes-tool-is-ours), build it now and run it everywhere; the tool change is part of this walk. Send the measured lists back to the merger (SendMessage). It audits each newly found panel against its rule like any finding, settles contradictions (MERGER.md step 5), writes the exact fix for each panel and returns the final `MERGED_FINDINGS.md`. No item may say "not measured", "probably" or "the others may". When the reach is too large for one batch, the merger proposes the split as a decision for Hala and never splits on its own.
12. **Report to Hala ONCE** in a few lines: totals by severity (counting every panel the patterns reach), the patterns, the stale-screenshot list, the ideas, the decisions that are hers, each with a recommendation. Send `MERGED_FINDINGS.md`, which she can approve in one answer. Change nothing until she approves (memory propose-before-design-changes).
13. **After approval:** one batch of ALL approved items: the lesson's panels, every OT panel and OT copy the approved patterns reach, the approved ideas and the tool checks (QB/Learn items stay "Logged for QB"). Patch in place; never a full rebuild that reverts later wording (memory ot-picture-swap-not-rebuild). Then `check_ot_drift.py` and one check of the fixed items only (memory review-rounds-cap). Re-captures: record the version with `tool_manifest.py record`, then `tool_manifest.py build`; re-run the Finder copy scripts (`sync_ff_images.py`, `stat-tools/automation/wire_excel_finder_gaps.py`) and `_build/check_ff_image_copies.py`, which fails a Finder picture copy that is not byte-identical to its source shot (OT walk 5.3 T7; copies the Finder keeps apart on purpose are listed in its KEEP_APART). A disproved tool claim is git-grepped and fixed in every copy the same day (memory minitab-22-6-welch-df). Items Hala declines are recorded as declined and not brought back. Items that wait on an outside step (Hala's screen, an NVDA ear test, a sign-in) are named in the report with what they wait for.
14. **The check after the batch only confirms** (matches hawkes-qb-rebuild "One review, one fix batch, one check"). It confirms the fixes landed and the numbers and pictures match. Anything new it notices, or anything seen while fixing, is not fixed on the spot and not brought to Hala as a new round or a single item. Write it as one line in `NEW_FINDINGS.md` in the run folder: where, what the student sees, the evidence. The next lesson's walk reads it in its brief (step 7), so its reviewers and merger fold it into that walk's one list.
15. **Close the walk.** Before writing "Applied", check that every approved item landed (OT walk 5.3 T8, Hala 2026-12-14: nine approved 5.2 items did not land although the 5.2 commit message named some of them). For each approved item take one short, distinctive piece of its NEW text (a phrase of the new step, the new alt ending, the new value, the new check name) and grep it in every file the item names (widgets, builder strings, Finder, INSTR, drivers, checks); count the hits against the reach the merged list gave. Write the result as a table in `MERGED_FINDINGS.md` (item, grep string, files, hits, expected) and list every item with 0 hits, or fewer hits than its reach, under "Did not land". Such an item is fixed in the same batch, or named with what it waits for; it is never written "Applied". Then append "Applied" to `MERGED_FINDINGS.md`: what was fixed (commits), what Hala declined, what waits on an outside step, the "Logged for QB" lines, and the `NEW_FINDINGS.md` lines handed to the next walk.
15b. **No drift between the OT pages and the QB tech block templates (BINDING, Hala 2026-12-19: "we want to make sure they dont drift"; "Yes, add it").** After the batch is committed and before the walk is recorded, run in QB-source `python tools/check_ot_drift.py` for EVERY chapter, not only the walked one: a reach edit changes pages of other chapters (the 3.1 walk changed 8.3.4 two hours after the Chapter 8 templates were synced).
    - For each change it lists, read the template's card for the same tool and method. Either it does not apply (say why in the record: "ToolPak method; the template uses CONFIDENCE.T"), or the template is behind.
    - A walked page that is "never recorded" has no baseline: compare every tool's procedure on it with its templates first.
    - A template that is behind is fixed by the QB-source CLAUDE.md template process (one before/after page, Hala's yes, every block on it, the tech block checks), here or in the QB session that owns it. This is the one QB item an OT walk waits for; every other QB finding is still only logged.
    - Then record the chapter: `python tools/check_ot_drift.py chNN --synced`, and commit `tools/ot_sync_baseline.json`. `--synced` states that every listed change was compared; never run it to empty the list.
    - The walk does not close while a walked page is listed as changed or never recorded. A page no template is built from is not listed and needs nothing.
16. **Commit everything, then the walk is recorded.** Every fix of the batch, every reach edit and the records are committed and pushed BEFORE Hala records the walk on the beg-evaluation tracker (`tools/Record widget walks (double-click me).pyw`, which hashes each widget into `tools/widget_walks.json`). A widget edited after the recording shows "Walk again" (ch11 2026-12-05: the 11.5 I1/I2 fixes landed after the recording, so 11.5.1-11.5.3 had to be re-recorded). Before saying a section is closed, check every widget of the walk is "current" (sha256 of the file with CRLF->LF equals its recorded hash). If one is not, re-record that walk's entry (the recorder only lists unrecorded walks, so overwrite the existing entry's `recorded` with new hashes, `by: "Hala"`, and a `how` line quoting her approval in the session), run `node scripts/build_index.mjs`, and commit `tools/widget_walks.json` and `index.html` by pathspec. Then rerun `python "<skills>\hawkes-tool-excel\scripts\build_excel_routes.py"`: it reads `widget_walks.json`, so the walked panels' Excel routes move from "built, not walked" to "walked". Rerun `python "<skills>\hawkes-tool-minitab\scripts\build_minitab_routes.py"` and `python "<skills>\hawkes-tool-r\scripts\build_r_routes.py"` and `python "<skills>\hawkes-tool-desmos\scripts\build_desmos_routes.py"` and `python "<skills>\hawkes-tool-rguroo\scripts\build_rguroo_routes.py"` and `python "<skills>\hawkes-tool-spss\scripts\build_spss_routes.py"` and `python "<skills>\hawkes-tool-ti84\scripts\build_ti84_routes.py"` too. Commit the builders' three reference files in hawkes-skills and say in the close how the counts moved (e.g. "Excel walked 10 -> 14 operations, 14 -> 20 of 164 panels; Minitab walked 8 -> 11, 14 -> 20 of 164").

**Read after the batch (Hala 2026-12-19: "why those were not checked after fixing?").** After every fix batch, a reader who did not write the fixes reads each changed panel top to bottom as a student, on the rendered page, before Hala sees the before/after page.

## Section closed before the next (BINDING, Hala 2026-12-05)

"The section need to be complete before we move on." A walk for the next lesson or chapter does not start, and is not offered, until steps 13-16 are done for the current one: Applied written, every edit committed and pushed, every widget "current" on the tracker. When Hala asks where a section stands, answer for that section only; do not offer or start the next walk. Items that wait on an outside step are run in the same close (tell Hala first, memory capture-runs), or recorded as "Waits on: ..." with the exact check, never left as an open point after "Yes all" (memory approved-means-fix-not-open).

## OT only; everything else is logged (BINDING, Hala 2026-12-05)

"Any other findings gets logged." An OT walk checks and fixes the OT panels and their OT copies (Function Finder, INSTR pages, guides, builders, the Hawkes Stat Tool when a panel needs it). A finding that belongs to QB (tech-block templates, writer JSONs, thread questions), Learn, GT book text or any other surface is written in the record as "Logged for QB" (or "Logged for <surface>"): where, what the student sees, the evidence, the proposed fix. No sign-in, no Learn or NVDA run, no reach batch and no commit for it in the OT walk (ch11 close: an NVDA-in-Learn run was set up to decide a QB spacing item; Hala: "I don't understand why are we checking qb?"). Its own QB walk or session picks it up.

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
