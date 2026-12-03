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
| 1 | `student` | Walks the widget as a student. Language is clear, nothing is vague or can be read two ways, and it follows the book's method and voice. |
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
| 13 | `data` | Real data carry a book-style source line. Invented data have no label. Cases are recent and relatable, names are drawn by script, and every statistic is tied to a decision. |
| 14 | `build` | Console errors, outside dependencies, file name, test hook, house invariants, no tech steps. |
| 8 | `merger` | Runs after every lane has reported. It audits each finding against its rule, dedupes, resolves conflicts and proposes the fixes. It also recommends enhancements that would make the widget better, when there are any. Before anything reaches Hala, it checks every proposed change against the accessibility rules (MERGER step 7): a change that conflicts is rewritten or dropped, never sent as is. |

`references/LANES.md` gives each lane its job, the rule sources to load and what it checks.
`references/MERGER.md` gives the merger's job.

## Run it (main session)

1. **Run folder.** Create `QB-source/Claude outputs/<BOOK>_<widget ids>_walk_<YYYY-MM-DD>/`.
2. **Check the skill copy.** Compare the repo's `plugin.json` version with the installed copy. If the installed copy is older, read the skills from the repo path (`C:\Users\hassaf\GitHub\hawkes-skills\plugins\hawkes-skills\skills\`).
3. **Freeze the widgets.** Copy each widget into `widgets/`, write `SHA256.txt`, and record the `beg-evaluation` commit.
4. **Capture the walk material** (see "Walk material" below):
   ```powershell
   python "<skill>\scripts\capture_walk.py" <run folder>\widgets <run folder>\walk
   ```
   then run the math harness. Every lane reads the same material, so one lane's browser session can't change what another sees.
5. **Write `COMMON_BRIEF.md`** from `references/COMMON_BRIEF_TEMPLATE.md`. Fill in:
   - the widgets
   - the run folder
   - the book section text (`pdftotext -layout`)
   - the decision sources (git log of each widget, earlier walk folders, settled rules)
   - the consistency reference set from the calling skill
6. **Launch the lanes** with the Agent tool, in one message so they run in parallel, in two waves of about six to seven. Each prompt gives:
   - the common brief path
   - its lane's section of `LANES.md`
   - the calling skill's add-on for that lane
   - the output format

   Lanes are read-only for the widget files.
   - **Subagents can't write findings files** (the harness blocks it; TH10 and 7.1 pilots). Each lane returns its checklist and findings in its final message. The main session saves them as `checklist_<lane>.md` and `findings_<lane>.md`, word for word.
   - **The a11y lane needs Hala's screen for NVDA.** Before that run, tell Hala in plain words that the screen will be busy (memories gui-captures-need-the-screen, nvda-run-method). Without NVDA, the lane does the jsdom, browser and accessibility-tree checks and says NVDA was not run.
7. **Launch the merger** once every `findings_<lane>.md` exists. It reads all of them and returns `MERGED_FINDINGS.md`, which the main session saves.
8. **Report to Hala** in a few lines:
   - totals by severity
   - the conflicts and how they were resolved
   - the enhancements recommended
   - the decisions that are hers

   Send `MERGED_FINDINGS.md`. Fix nothing until she approves (memory propose-before-design-changes).
9. **After approval:** one batch of fixes in the `beg-evaluation` widget files, then every gate:
   - `audit_a11y.py`
   - jsdom suites
   - `qa_browser_check.py`
   - `check_contrast.py`
   - math harness

   Then one re-capture and a check of the fixed items only. One review per widget set, one batch of fixes, one check (memories review-rounds-cap, fix-all-findings-before-checks).

## Walk material (same for every lane)

`scripts/capture_walk.py` loads each widget in headless Chrome (Playwright) at the sizes the house rules test: 780, 620, 375 and 320 px wide, plus 200% zoom at 780. For each widget it saves:
- `walk/<widget>/<width>_load.png` and `.txt`: the screenshot, and the visible text including hidden screen-reader text
- `walk/<widget>/a11y_tree.txt`: the accessibility tree at 780 px
- `walk/<widget>/console.txt`: console errors and warnings, and failed requests
- `walk/<widget>/overflow.json`: elements whose content is wider or taller than their box, and text under 14 px
- `walk/<widget>/builds.json`: 30 builds from the test hook (`__hwTest` or `__cyuTest`) when the widget has one

The script captures the loaded state only. Lanes that need to walk steps (`student`, `load`, `display`, `a11y`, `adversary`, `design`) drive the widget themselves with Playwright from the frozen copy. They screenshot every step at 780 and 375 px, into `walk/<widget>/<lane>/`.

Math harness: `C:\Users\hassaf\GitHub\beg-evaluation\tools\math-audit\harness.mjs` against `CONTRACT.md` checks S1 to S10 and P1 to P6. Save its output in `walk/math_harness.txt`.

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
