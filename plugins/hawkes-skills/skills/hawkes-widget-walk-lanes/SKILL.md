---
name: hawkes-widget-walk-lanes
description: Shared engine for the multi-agent walk of Hawkes learn-screen widgets (Check Your Understanding and Explore the Concept). Holds the 13 independent review lanes (student, display, screen load, SME, voice, consistency, accessibility, book match, math engine, adversary, learning design, data and scenario, build health), the common brief, the walk material capture and the merger that audits, dedupes and turns every finding into one fix list. Do not run it alone; hawkes-cyu-walk and hawkes-explore-walk load it and add their widget-specific checks. Triggers: widget walk lanes, merge widget findings, widget review agents, multi-agent widget review, widget merger.
---

# Hawkes widget walk: the shared lanes

Two skills run this engine:
- **hawkes-cyu-walk** for Check Your Understanding widgets
- **hawkes-explore-walk** for Explore the Concept widgets

Each one adds its own checks to the lanes below. Read this file, then the calling skill, then `references/LANES.md`.

The process copies the two 2026-12-03 pilots: the TH10 thread review and the BEG4 7.1 nine-reviewer QB walk (`QB-source/Claude outputs/QB_multireview_pilot_7_1_2026-12-03/`).

## The lanes

Every lane is an independent agent. Lanes never read each other's files.

| # | Lane key | Checks |
|---|---|---|
| 1 | `student` | Walks EVERY iteration of the widget (every scenario, version, question kind and setting; 30+ generated iterations) as a student in the browser, screen by screen, and answers every part from the screenshots before Check (no code, data or key). Language is clear, nothing is vague or can be read two ways, there is enough on screen to solve each part, what it is told to watch visibly changes, and it follows the book's method and voice. |
| 2 | `display` | Text that overflows its box, small fonts, graphs that don't render, math that renders wrong, layout at every frame size. |
| 3 | `load` | Each screen shows only what the student needs for that step. Instructions are simple and easy to follow. |
| 4 | `sme` | Answers are right in every version. Wrong answers are real misconceptions. Feedback follows the rules. The statistics and method are appropriate, and conditions are met. |
| 5 | `voice` | No chatty AI language. Book voice, plain words. |
| 6 | `consistency` | Similar widgets behave the same way, so students know what to expect. |
| 7 | `a11y` | Screen reader, keyboard and mouse: reading order, focus, names, announcements, contrast, zoom. |
| 9 | `book` | Same method, terms, notation, numbers and rounding as the book example or section. |
| 10 | `math` | Runs the widget's code across many builds and settings, and recomputes every number shown or graded. |
| 11 | `adversary` | Tries to break it: wrong order, bad input, double Submit, Reset in the middle, fast slider, answering after the answer is shown. |
| 12 | `design` | The widget teaches what it is for. The interaction leads to the idea, every control has a purpose, there are no giveaways. |
| 13 | `data` | Real data carry one short source line (agency, linked title, year). Invented data have no label. Cases are recent and relatable, names are drawn by script, and every statistic is tied to a decision. |
| 14 | `build` | Console errors, outside dependencies, file name, test hook, house invariants, no tech steps. |
| 8 | `merger` | Runs after every lane has reported. It audits each finding against its rule, dedupes, resolves conflicts and proposes the fixes. It also recommends enhancements that would make the widget better, when there are any. Before anything reaches Hala, it checks every proposed change against the accessibility rules (MERGER step 7): a change that conflicts is rewritten or dropped, never sent as is. |

`references/LANES.md` gives each lane its job, the rule sources to load and what it checks.
`references/MERGER.md` gives the merger's job.

## Run it (main session)

**One walk, one list, one batch (BINDING; Hala 2026-12-03: "independent agents will run their check then report to one merger where it checks all findings and decides what to change and recommends changes and fix at once").** A walk ends with ONE fix list for its lesson, and Hala answers it once. Everything she approves is fixed in one batch. Nothing is left over to be picked up later one item at a time: no "what's next" list of systemic items, no single follow-up proposals, no one-widget-at-a-time rounds. (7.1a, 2026-12-03: the walk's systemic items were left out of the batch; they were then taken one by one, a tool check was built alone, and it found 11 more widgets that were offered as one proposal each.)

**Two kinds of work, never mixed (BINDING; Hala 2026-12-03: "each agent must focus only in its lesson"; "same issue or same lesson?" -> by lesson for anything that needs judgment, by problem for pure code fixes).**
- **Lesson walk** (this skill, steps 1-10): everything that needs judgment, meaning content, wording, distractors and misconceptions, the method against the book, display, accessibility and teaching. Every agent works on ONE lesson and its OWN check only: it never opens another lesson's widgets and never does another lane's check. The merger works on that lesson only. Lessons go one at a time.
- **Code sweep** (section "Code sweeps" below): a pure code problem with the same fix in every widget, where nothing a student sees or hears changes and no content is judged (examples: the page shell, `meta.retries`, a helper function swapped for a correct one). One script finds every widget, applies the same fix and runs one check, as one item for Hala to approve. No agents.
- When a lesson walk finds a problem that may also be in other lessons: if it is a pure code problem, it goes to the code sweep list (`CODE_SWEEP_LIST.md` in the same folder); if it needs judgment, it goes to `CARRY_FORWARD.md` in the walks folder `QB-source/Claude outputs/BEG4_widget_walks/`, and each later lesson's lanes check it in their own lesson. It is not chased into other lessons now.

1. **Run folder.** One lesson per walk: every CYU and Explore of that lesson together (see the calling skill's Scope). Create `QB-source/Claude outputs/<BOOK>_<lesson>_widgets_walk_<YYYY-MM-DD>/`.
2. **Check the skill copy.** Compare the repo's `plugin.json` version with the installed copy. If the installed copy is older, read the skills from the repo path (`C:\Users\hassaf\GitHub\hawkes-skills\plugins\hawkes-skills\skills\`).
3. **Freeze the widgets.** Copy each widget into `widgets/`, write `SHA256.txt`, and record the `beg-evaluation` commit.
4. **Capture the walk material** (see "Walk material" below):
   ```powershell
   python "<skill>\scripts\capture_walk.py" <run folder>\widgets <run folder>\walk
   ```
   then run the math harness, and write the voice lane's packets (Hala 2026-12-30: the voice scan runs inside every walk):
   ```powershell
   python "<hawkes-voice-scan>\scripts\voice_scan.py" scan --files "<run folder>\widgets\*.html" --all --controls --per-packet 230 --out "<run folder>\voice"
   ```
   Only the `voice` lane opens `voice/`. Every lane reads the same material, so one lane's browser session can't change what another sees.
5. **Write `COMMON_BRIEF.md`** from `references/COMMON_BRIEF_TEMPLATE.md`. Fill in:
   - the widgets
   - the run folder
   - the book section text (`pdftotext -layout`)
   - the decision sources (git log of each widget, earlier walk folders, settled rules)
   - the consistency reference set from the calling skill
   - every `CARRY_FORWARD.md` item (walks folder), as a list each lane checks in this lesson only; the merger marks the lesson in its "Checked in" column after the batch
6. **Launch the lanes** with the Agent tool, in one message so they run in parallel, in two waves of about six to seven. Each prompt gives:
   - the common brief path
   - its lane's section of `LANES.md`
   - the calling skill's add-on for that lane
   - the output format

   Lanes are read-only for the widget files.
   - **Subagents can't write findings files** (the harness blocks it; TH10 and 7.1 pilots). Each lane returns its checklist and findings in its final message. The main session saves them as `checklist_<lane>.md` and `findings_<lane>.md`, word for word, with `scripts/save_lane.py <run folder> <lane> <agent jsonl>`. The task `.output` file is empty; the report is in `C:\Users\hassaf\.claude\projects\<project>\<session id>\subagents\agent-<agent id>.jsonl`. The merger's list is saved the same way (`--merged`, `--draft` for the draft).
   - **The a11y lane needs Hala's screen for NVDA.** Before that run, tell Hala in plain words that the screen will be busy (memories gui-captures-need-the-screen, nvda-run-method). Without NVDA, the lane does the jsdom, browser and accessibility-tree checks and says NVDA was not run.
6b. **Check the voice lane (BLOCKING).** `python "<hawkes-voice-scan>\scripts\voice_check.py" "<run folder>"` must pass: every passage read, the hidden test passages judged right. It prints the finding IDs that came from test passages; delete those rows from `findings_voice.md`. If it fails, run the voice lane again.
7. **Launch the merger** once every `findings_<lane>.md` exists. It reads all of them and returns a draft `MERGED_FINDINGS.md`.
7b. **Measure the reach inside the lesson (before anything goes to Hala).** For every item the draft says may reach more than one widget, the main session measures it across every widget OF THIS LESSON (harness, grep or script) and saves it in `reach/`. When the measurement needs a new audit check (memory hawkes-tool-is-ours), build it now and run it on this lesson's widgets; the tool change is part of this walk. Send the results back to the merger (SendMessage), which audits each finding against its rule, writes the exact fix per widget and returns the final `MERGED_FINDINGS.md`. No item may say "not measured" or "probably" about this lesson.
   - Other lessons are not measured or fixed here. A pure code problem goes to the code sweep list; anything that needs judgment goes to `CARRY_FORWARD.md` (see "Two kinds of work").
8. **Report to Hala ONCE** in a few lines:
   - totals by severity
   - what went to the code sweep list and to `CARRY_FORWARD.md`
   - the conflicts and how they were resolved
   - the enhancements recommended
   - the decisions that are hers

   Send `MERGED_FINDINGS.md`. It holds every widget fix, systemic fix, enhancement and decision, so she can approve the whole walk in one answer.
   - **Her yes to the walk is the approval (BINDING; Hala 2026-12-04, lesson 2.3: "What i thought i approved 2.3 changes what is this?").** When Hala says yes to walking a lesson ("yes 2.3"), that yes covers fixing it: do not stop for a second approval. Go straight into step 9 with the merger's recommended option for every decision, and send `MERGED_FINDINGS.md` as the record with the report. Stop and ask first only for an item that reverses one of her own rulings or a recorded decision, or a problem outside every written rule. If she has not said yes to the lesson's walk itself (for example a walk started on someone else's request), report and wait as before (memory propose-before-design-changes).
9. **After approval:** one batch of ALL approved items for this lesson: every widget fix, the approved enhancements and the tool checks.
   - **How (worked 2026-12-03, lesson 2.1):** one agent per widget file plus one agent for the tool files, all launched at once. Each edits only its own files, runs that file's gates and reports; none commits. The main session then runs the gates once over both widgets, commits by named files with a count check, pushes, and syncs.
   - **New tool checks are WARN** when they flag any widget outside this lesson, so CI's PASS/FAIL verdicts stay the same (run the harness over every widget before and after and compare). The widgets they flag are listed in `CODE_SWEEP_LIST.md` or `CARRY_FORWARD.md`, not fixed.
   - **NVDA ear tests** of the changed behaviours run after the push, on Hala's screen with her go-ahead. Runner to copy: `QB-source/Claude outputs/BEG4_2.1_widgets_walk_2026-12-03/nvda_2026-12-03/nv21.py` (memory nvda-run-method: `{SPACE}`, not " "; only focus visible buttons). Items Hala declines are recorded as declined; they are not brought back as "next". Items that wait on an outside step (an NVDA ear test on Hala's screen, a GT capture) are named in the report with what they wait for. Then every gate, run once over every widget changed:
   - `audit_a11y.py`
   - jsdom suites
   - `qa_browser_check.py`
   - `check_contrast.py`
   - math harness

   Then one re-capture and a check of the fixed items only. One review per widget set, one batch of fixes, one check (memories review-rounds-cap, fix-all-findings-before-checks).
   - **Hala's one answer covers the whole fix (BINDING; Hala 2026-12-04: "One decision on fix unless new issues come up").** When the check finds an approved item only partly met, or a measured gap left behind (a pie at 100.1%, a loose phrase, 12 px text, a guessing rate still high), fix it at once in the same batch and re-check. Never report it back to Hala as an "open point", "still open" or "known". Ask her only about a NEW issue: a regression the fixes caused or a problem no lane raised, and then send its fix in one question. What waits only on an outside step (NVDA on her screen, the VPN, a GT capture) is named as waiting, not as open. (Lesson 2.2, 2026-12-04: five measured leftovers were listed as open after "Yes all".)
10. **Close the walk.** Run `voice_check.py "<run folder>" --accept` (with `--declined P012 ...` for a change Hala declined), then `voice_scan.py quick --files` on the fixed widgets: it must end with 0 passages to fix. Append "Applied" to `MERGED_FINDINGS.md`: what was fixed (commits), what Hala declined, what waits on an outside step. Add the walk's Code sweep and Carry forward lines to the two files in the walks folder, and mark this lesson in the "Checked in" column of each carry-forward item its lanes checked. Then sync Content.Interactives once for every changed widget (memory content-interactives-sync).

## Code sweeps (pure code problems, all widgets, no agents)

For a problem that is pure code and has the same fix in every widget (see "Two kinds of work"):
1. **Script.** One script finds every widget that has the problem (all CYUs and Explores) and lists them with the evidence.
2. **One item for Hala:** the problem, the exact fix, the widget list and the check that proves it. If the fix changes any number, word or sound a student meets in some widget, those widgets leave the sweep and go to their lesson walk.
3. **After her yes:** the script applies the fix to every widget at once, then the gates run once (harness, `audit_a11y.py`, `qa_browser_check.py`, the jsdom suites), then one Content.Interactives sync.
4. **Record** it in `QB-source/Claude outputs/<BOOK>_code_sweep_<name>_<date>/` with the script, the list and the results.

## Walk material (same for every lane)

`scripts/capture_walk.py` loads each widget in headless Chrome (Playwright) at the sizes the house rules test: 780, 620, 375 and 320 px wide, plus 200% zoom at 780. For each widget it saves:
- `walk/<widget>/<width>_load.png` and `.txt`: the screenshot, and the visible text including hidden screen-reader text
- `walk/<widget>/a11y_tree.txt`: the accessibility tree at 780 px
- `walk/<widget>/console.txt`: console errors and warnings, and failed requests
- `walk/<widget>/overflow.json`: elements whose content is wider or taller than their box, and text under 14 px at load (`small_text`, now with `::before`/`::after` text such as `counter()` step numbers, and visible `aria-hidden` twins marked `aria_hidden`), plus `hidden_small_text`: text under 14 px in parts not shown at load, such as a payoff (lesson 6.1 walk T5)
- `walk/<widget>/small_text_states.json`: text under 14 px that appears only after interaction, per width and state: each `<select>` option, each choice answered, and a forward walk (Show answer / Continue / Next / Try another / Check, else the next choice, else "1" typed in empty boxes; never Start over; up to 25 clicks). The load scan missed Explore 6.1's step circles (12 px, `::before`), `.payh` (12.5 px, finished state) and CYU 6.1a's N/A (12.88 px, after an answer) (lesson 6.1 walk T5). `--small-text-only` runs just these scans at 780 and 320 px over a whole folder, for a gate run
- `walk/<widget>/svg_text.json`: graph (SVG) text in rendered px at each width, at load, after each `<select>` option and after each choice is answered (three loads); `under_12` lists the states under 12 px (lesson 2.2 walk L2)
- `walk/<widget>/builds.json`: 30 builds from the test hook (`__hwTest` or `__cyuTest`) when the widget has one

Screenshots and text are of the loaded state only. Lanes that need to walk steps (`student`, `load`, `display`, `a11y`, `adversary`, `design`) drive the widget themselves with Playwright from the frozen copy. They screenshot every step at 780 and 375 px, into `walk/<widget>/<lane>/`.

Math harness: `C:\Users\hassaf\GitHub\beg-evaluation\tools\math-audit\harness.mjs` against `CONTRACT.md` checks S1 to S18 and P1 to P7 (S12, added 2026-12-03: the answer's rank when the numeric choices are sorted by value, per question kind since 2026-12-04; S15 Yes/No verdict streaks and P7 axis top against the tallest bar, WARN, 2026-12-04; S15 across Start over, through the hook's optional `next()` or a modelled random restart of a fixed cycle, and S18, a word or phrase that predicts a Yes/No key, WARN, lesson 6.1 walk T3/T4, 2026-12-05). Save its output in `walk/math_harness.txt`.

`check_contrast.py` (hawkes-interactive-html) resolves `var(--x)` and `var(--x, fallback)` colours from the file's own declarations since the lesson 6.1 walk (T1): Explore 6.1's tabs (4.46:1) and `.payh` (4.49:1) were set through `var(--accent)` and passed unseen. A finding that exists only through a `var()` prints as `WARN  var` and does not fail the run.

## Binding rules for every lane (copied from the pilots)

1. **Checklist first.** Before reviewing, the lane writes its checklist: every rule that applies, quoted, with file and section, numbered. A rule source it was told to load and didn't load is a failure.
2. **Every finding:**
   - quotes the rule it breaks (checklist number)
   - is checked against the decisions already made (a finding that reverses one is dropped)
   - names the widget, the step or part, the build or version, the screen size and what the student sees, quoted
   - gives one concrete fix: exact new text or exact setting

   Findings with no written rule go under "Dropped (no rule)". Exception: the `student`, `sme` and `design` lanes may raise a "would mislead or lose a student" item marked **JUDGMENT**, for Hala to decide.
3. **Every visual oddity is a finding**, never a side note.
4. **Severity:**
   - **MUST:** wrong answer or key, wrong statistics, broken display, a giveaway, blocked keyboard or screen-reader path
   - **SHOULD:** a rule break
   - **NIT:** minor
5. **Stay in the lane.** Anything for another lane goes under "Cross-lane notes", one line each.
6. **Say what was not checked.** Name each gap in the material honestly.

Findings table:

`ID | Widget | Step/Part | Build/Version | Size | What the student sees (quote) | Rule (# + quote + source) | Fix (exact) | Severity`

IDs are `<LANE>-<n>`, for example `A11Y-3`.
