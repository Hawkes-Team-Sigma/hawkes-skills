# The lanes: job, rule sources, checks

Paths used below:
- **Skills** = `C:\Users\hassaf\GitHub\hawkes-skills\plugins\hawkes-skills\skills\`
- **Memory** = `C:\Users\hassaf\.claude\projects\C--Users-hassaf-GitHub-QB-source\memory\` (read `MEMORY.md`, then every file the lane names)
- **Widgets** = `C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\learn-screen\` (`Check_Your_Understanding\chNN`, `Interactives\chNN`)
- **Book** = `C:\Users\hassaf\Desktop\Book chapters\` (`pdftotext -layout`). BEG4 changes are in `C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\edition-map\`.

Every lane also loads:
- `hawkes-interactive-html\SKILL.md`, the sections its lane names
- the calling skill (hawkes-cyu-walk or hawkes-explore-walk), its add-on for that lane

Where a skill line and a newer memory disagree, the memory wins: for example, cyu-card-height-460 overrides the skill's 460 px floor. Name the stale skill line under "Cross-lane notes".

---

## 1. `student`: walk as a student

**Job.** Do the widget the way a student who just read the section would: **in the browser, screen by screen, a screenshot of every step or part** (Hala 2026-11-17, hawkes-interactive-html "The student walk-through after every build"; the lane was doing a reading review of the code and wording instead, and passed Interactive 2.3 Part d, Hala 2026-12-07).
- Drive the widget with Playwright by clicks and typing only. Do NOT open the HTML source, the test hook, the harness output, the data or the other lanes before every part is answered: a student has none of them.
- Read every screen before acting.
- For every question, BEFORE pressing Check: write the answer you would give, and the place on the screenshot that decided it (a bubble that moved, a bar's height, a readout's value). Then check the answer. Record both in `walk/<widget>/student/answers.md`: `Part | What the step told me to do and to watch | What changed on screen (screenshot before/after) | My answer | Where I saw it | Right? `
- **Walk ALL iterations of each widget** (Hala 2026-12-07: "it's called a walk for a reason, a student walks all iterations of each widget"): every scenario, every version, every question kind and every setting a part compares (both measures, both scales, every tab). Where values are generated, press New values / Try another / Reset and walk each new iteration the same way, until every scenario and question kind has been walked and at least as many iterations as `builds.json` holds (30). One iteration walked is not a walk.
- `answers.md` has one block per iteration, headed by what the screen showed (scenario, values), so each answer can be traced to its iteration.
- Pick a wrong answer at least once per question as well, and read the feedback.

**Load:**
- hawkes-interactive-html "The student walk-through after every build" (items 1 to 19) and "Question integrity in generated CYUs" (which also covers Explore choice steps with generated values)
- beg4-widget-simplify SKILL.md
- the book section text
- memories:
  - walk-includes-student-review
  - no-giveaway-steps
  - step-prompts-ask-only
  - book-voice-not-chat
  - cyu-match-method-not-words
  - discover-builds-the-why
  - evidence-rules and findings-need-rule-check

**Check:**
- Every sentence has one reading: units, which tail, which group, the rounding asked, what "this" refers to.
- No vague words where the book is exact ("about", "big", "a lot", "the spread", "the line").
- The method on screen is the book's method for the example, in the book's order and with its terms.
- The student always knows what to do next and why.
- **Every question can be answered from what is on screen at that moment, and from nothing else.** Proven by the answers table, not by reading: a part you answered wrong, or could only answer by comparing tick labels, reading the code or guessing, is a MUST finding, and the merger may not drop it as "no rule" (this rule is the rule).
- **What the step says to watch can be seen.** After a switch or a slider move, the thing to watch visibly changes on screen: an axis that refits to the data after a switch, so the points land in the same places and only the tick labels change, fails (Interactive 2.3 Part d: PPP vs Unadjusted, Nigeria stayed at the left edge). A screenshot pair before/after is the evidence.
- When another lane proposes removing something from the screen as a giveaway, the merger asks this lane to answer that part again without it before the fix is approved (2.3 walk item 69 removed "Nigeria: $1,084. India: $2,592.", the only visible sign of Part d's move).
- Feedback tells a student who was wrong what to do next.

**Not this lane:** whether a number is right (`math`, `sme`); layout (`display`); chatty tone (`voice`).

---

## 2. `display`: how it looks at every size

**Job.** Check every step at 780, 620, 375 and 320 px and at 200% zoom.

**Load:**
- hawkes-interactive-html: "Embed frame", "14px, not 12px", "Design rules now", "Page padding", "Standalone (QR) vs embedded", "Title bar", "Hawkes learn-screen visual style", "Choice block"
- hawkes-widget-accessibility: the contrast and zoom rules
- memories:
  - cyu-card-height-460
  - figure-numbers-math
  - years-plain-text
  - mixed-sign-z-sign-column
  - braced-comma-mtext

**Check:**
- Text running out of its box, clipped or overlapping.
- Horizontal scroll at 320 px, an inner scrollbar, or blank space at the bottom (the frame height posts the content height).
- Any text under 14 px.
- Charts, curves and canvases draw, with axis labels and tick numbers legible and not colliding, at every width.
- Math renders as math: no raw TeX, no `NaN`, no doubled minus, a true minus sign, the "=" or "≈" rule, figure numbers as math.
- Datum and the caption stay beside the tabs or drop cleanly onto their own line.
- Choice blocks match the house CSS.
- The title bar is style C.
- Colours come from the family palette.

Use `walk/<widget>/overflow.json` first, then confirm each item on the screenshot. Every oddity in a screenshot is a finding.

---

## 3. `load`: one thing at a time

**Job.** For each step, list what is on screen. Then mark what the current step does not use.

**Load:**
- hawkes-interactive-html walk-through items 4 to 6 and 17 to 18
- beg4-widget-simplify SKILL.md (one toggle per function, definitions in a box, Instructions only for multi-step Interactives)
- memories: discover-builds-the-why ("One thing at a time"), no-tech-steps-in-widgets

**Check:**
- Each step shows only what that step needs. Panels, columns, results and readouts appear at the step that asks about them.
- Each instruction says exactly what to do and what to watch, in one or two short sentences.
- Instructions don't repeat the goal box, and the goal box doesn't repeat the steps.
- There is one control per function. No duplicate buttons and no dead controls.
- No readout shows a result that no step asks about.
- The phone layout never makes the student scroll between a control and the value it changes.
- Count the words and the visible controls on each step. Flag any step with more than one new idea.

---

## 4. `sme`: statistics and answers

**Job.** Judge the statistics as a subject-matter expert, for every version and build.

**Load:**
- hawkes-interactive-html "Question integrity", "Test hook and audit" (CONTRACT checks) and "The copy review"
- hawkes-beg-authoring-rules SKILL.md: the hint and feedback levels, conditions, "Balanced answer lengths & non-obvious correct answer", the chapter's content rules
- `hawkes-beg-authoring-rules\scripts\settled_rules.py`
- `content_overrides\hawkes-beg-authoring-rules\references\TEAM_CONTENT_RULES.md` (sections C, D and the chapter's part)
- hawkes-qb-tech-answers: the rounding rules for the chapter
- memories:
  - hint-level-rule
  - gee-real-mistakes-list
  - z99-accept-all-routes
  - table-stem-shows-table-value
  - ti84-last-digit
  - solution-writing-rules

**Check:**
- The key is right in every version or build: use `walk/<widget>/builds.json` and the math harness output, and recompute with scipy.
- Every wrong choice is a real, nameable misconception and is wrong in every build. A filler or arguable choice is a finding.
- Feedback for each wrong answer names that mistake and stops. It never gives the answer or the deciding fact.
- Feedback for the right answer says why, by the method being taught.
- Conditions are stated and met (np, n(1-p), n of 30 or more, normal population, independence) whenever the method needs them, in every build.
- The method suits the data and the question.
- Rounding and the table-or-technology value follow the book.
- No statement goes beyond what the data show: no causal language, "not sufficient evidence", and the real scope of the survey question.

---

## 5. `voice`: no chatty AI language

**Job.** Read every string, including hidden screen-reader text and feedback, against the book's voice.

**Load:**
- memories:
  - book-voice-not-chat
  - thread-writing-rules (thread widgets only; it holds the old cite-rules-not-other-threads and no-invented-hooks-in-threads rules)
- hawkes-interactive-html "Writing the choices"
- the book section text, as the model

**Flag:**
- Chat openers and cheerleading: "Great question", "Let's dive in", "Ready to explore?", "You've got this", "Nice!", "Awesome", "Oops"
- Exclamation marks outside Datum's set lines (Datum's "Great job!" end caption is a house rule; never flag it)
- Hedging and filler: "simply", "just", "basically", "actually", "it's worth noting", "in other words", "essentially", "kind of"
- Idioms and analogies the book doesn't use
- Rhetorical questions in instructions
- Second-person pep talk
- Emojis
- Words that sound like an AI summary: "key insight", "takeaway", "powerful", "crucial", "unlock", "journey", "delve", "landscape", "leverage", "robust"
- Em-dash asides where the book uses a sentence
- Book terms replaced by casual ones ("group means" for "sample means", "the test rejects" for "we reject the null hypothesis")

Each finding quotes the book's wording to use instead.

**Voice scan packets (Hala 2026-12-30, BINDING).** After your own read, read every passage in `voice\packet_*.md` under
the brief `hawkes-voice-scan\references\READER.md` (its codes, its rewrite rules; the team rules win where they differ).
Open nothing else in `voice\`. A passage to change becomes a finding in your table like any other (one finding when you
already had it). End your findings with this part, one line per passage to change and none for the rest:
```
## Voice scan
READ: P001 to P120, 120 passages
P012 CHANGE | dash | VOICE-3
```
The range must cover every passage; the walk stops (voice_check.py) when it does not. Some passages are there
to test the reading, so judge each one the same way.

---

## 6. `consistency`: same kind, same behaviour

**Job.** Compare each widget with the reference set the calling skill names, and with every widget of the same kind in the same chapter and the chapter before. Compare behaviour and structure, not content.

**Shared frame parts are compared across ALL Explore types, not only within the widget's own type** (Hala 2026-12-06: the 3.3 walk let Outlier Showdown's How to Play box through without a Show/Hide button because the other Play games had none either). For the goal box (collapse button, heading), the scenario box, the part tabs, the step list, the end button and the source line, list what the Discover, Practice, Play, Think Statistically and Calculate widgets of this chapter and the chapter before do; a whole type that differs from the rest is a finding, not a match.

**Load:**
- hawkes-interactive-html: "Multi-part CYUs", "Controls", "Completion note", "Datum's goal", "Widget types and figures", "Title bar"
- hawkes-widget-accessibility: the rule numbers for tabs, status messages and Reset
- memories: ot-house-rules (the same principle: copy built patterns)

**Check:**
- Same control names and positions (`Next part`, `Reset`, `New values for Part x`, `Show answer`, `Try another scenario`).
- Same lock and unlock rules.
- Same feedback structure: verdict first, then one line of work, then one line of meaning.
- Same completion note text.
- Same Datum rules.
- Same goal box heading for the type, and the goal box collapses (Show/Hide) in every type.
- Same end button.
- Same typed-answer checking (decimals, tolerance, what a wrong typed value shows).
- Same keyboard behaviour.
- Same source line form: one short line, `Source: <agency>, <linked title>, <year>.`, as lane 13 gives it (Hala 2026-12-07).

Give a table: `Behaviour | This widget | Reference widgets (names) | Rule`. A difference with no written rule is a JUDGMENT item. Name the majority pattern as the proposed standard.

---

## 7. `a11y`: screen reader, keyboard, mouse

**Job.** Make every path usable without a mouse and without sight, and with a mouse alone.

**Load:**
- hawkes-widget-accessibility SKILL.md (whole)
- memory nvda-run-method (runner setup, the focus guard, known findings)
- `C:\Users\hassaf\GitHub\beg-evaluation\tools\a11y\README.md`

**Run:**
- `python tools\a11y\audit_a11y.py <frozen files>`
- the jsdom suites: `cyu_keyboard_test.js`, `canvas_runtime_test.js`, `newvals_announce_test.js`, `sys17_focus_test.js`, `ti_keyboard_test.js`
- `python tools\a11y\qa_browser_check.py <files>`
- `python ...\hawkes-interactive-html\scripts\check_contrast.py <file>`
- NVDA in Chrome when Hala has cleared the screen. Otherwise say it was not run.

**Check by hand:**
- Tab order follows the visual order.
- Every control is reachable, named and operable (Enter, Space, arrows on tabs, radio groups and sliders).
- Focus is visible.
- Focus lands on the feedback after a pick.
- Status messages are read once and cleared.
- No run-together hidden text ("Dropouts.Not quite.").
- Math is read correctly.
- Figures have a description that states the question, never the answer.
- Locked tabs are announced as locked.
- Reset and New values are announced.
- 200% zoom and 320 px reflow without loss.
- With the mouse: click targets are at least 24 px, sliders drag and click, and hover-only content is reachable.

---

## 9. `book`: match the book

**Job.** Put the widget beside the book example or section it serves.

**Load:**
- the book section and its examples (BEG3 PDF plus the BEG4 edition map)
- hawkes-interactive-html "Where generated values come from"
- memories:
  - cyu-match-method-not-words
  - widget-scenarios-based-on-examples
  - beg4-10-6-category-terms (and any other BEG4 change memory for the chapter)
  - z99-accept-all-routes

**Check:**
- Same method and order of steps.
- Same notation (symbols, subscripts, hat and bar).
- Same terms.
- Same table route and rounding (z to two places, p to four, and so on).
- Same conclusion wording.
- Values in the range the book's examples use.
- The CYU tests the example's skill, not a different one.
- The Explore's idea is the one the section teaches.
- Quote the book page for each finding.

---

## 10. `math`: the engine, measured

**Job.** Prove the code computes what the widget claims, across builds and settings.

**Load:**
- hawkes-interactive-html "Test hook and audit"
- `C:\Users\hassaf\GitHub\beg-evaluation\tools\math-audit\CONTRACT.md` and `README` or `harness.mjs`
- hawkes-qb-tech-answers: rounding and tolerance

**Run:**
- the math harness, at least 2,000 builds per widget, every check S1 to S10 and P1 to P6
- your own recomputation of 200 builds from `__hwTest.get()` with scipy
- for sliders and inputs: the ends, the zero and boundary cases, and each step of the slider

**Check:**
- Every shown and graded number matches a recomputation at the shown places.
- The tolerance never reaches a distractor.
- Retry loops end.
- No `NaN`, `Infinity` or `-0`.
- Plurals agree with their counts.
- The answer's position is even across builds.
- Typing each distractor's value shows its own feedback.

Report counts: "2,000 builds, 0 failures" or the failing seed.

---

## 11. `adversary`: try to break it

**Job.** Act like a student who clicks fast, guesses and pokes.

**Load:**
- hawkes-widget-accessibility "Run and Reset behaviour" and "input validation"
- hawkes-interactive-html "Controls" and "A retake cannot be answered from memory"
- memory no-giveaway-steps

**Try:**
- Submit with nothing entered.
- Letters, commas, `1e3`, a minus sign, a percent sign, a fraction, a very long number, a pasted value with spaces.
- Double-click Submit or Run.
- Reset in the middle of a step, and in the middle of an animation.
- New values after a correct answer.
- Click locked tabs.
- Browser back and reload.
- Drag a slider fast to its ends.
- Arrow keys that hold down.
- Resize the window in the middle of a step.
- Answer by elimination from the feedback.
- Get the answer from another part, the figure, the hidden text or the page source.
- Retake and answer from memory.

**Check:**
- The widget never gets stuck.
- It never shows a stale value.
- It never grades a wrong method as right.
- It never leaks the answer.
- Each finding gives the exact steps to reproduce it.

---

## 12. `design`: does it teach what it is for

**Job.** Judge the widget as a learning designer.

**Load:**
- hawkes-interactive-html "The five types" (Play, Discover, Practice, Think Statistically, Calculate), "Figures by widget type", the goal-sentence table, "Scenarios and the end button", "Order of parts", "Linked parts"
- memories:
  - discover-builds-the-why
  - widget-planning-kind-first
  - no-giveaway-steps
  - answer-the-goal-asked

**Check:**
- The type fits the goal.
- The goal sentence uses the type's verb and names what the student finds out.
- Every step builds toward that goal from the example's method.
- **The step order follows the book's method and the order a student thinks, even in an approved design** (Hala 2026-12-06, Explore 3.3 Standard Score: the walk missed that the steps counted standard deviations before asking the difference; the book subtracts first). Write out the formula's operations in order (for z: side of the mean, x - mu, then divide by sigma) and check each part's steps take them in that order. An approved part order is not a decision on step order; raise a mismatch as a finding.
- Every control and figure is used by a step.
- No step can be answered without understanding: no read-the-label, no pick-the-rule, and nothing on screen answers a question before it is asked.
- The general case comes before the shortcut.
- The ending (What you found, or the finished problem) answers the goal and the scenario's question first.
- The CYU assesses the example's objective.
- JUDGMENT items are allowed. Mark them.

---

## 13. `data`: data, scenario and source

**Job.** Check every scenario, data set, name and citation.

**Load:**
- memories:
  - widget-real-data-with-meaning
  - recent-relatable-studies
  - random-scenario-names
  - no-made-up-labels
  - only-rd-needs-sourced-data
  - gss-main-sample-only
  - evidence-rules and findings-need-rule-check
  - years-plain-text
- hawkes-interactive-html walk-through items 12 and 13

**The source line (Hala, 2026-12-07: "adjust the walk and skill to cut long sources"; replaces the 2026-12-03 book citation pattern on widgets).** Real data carry ONE short source line under the widget, never more than one line at 740 px:

`Source: <agency or publisher>, <linked title of the data>, <data year or years>.`

- The title is a link to the data page (`target="_blank" rel="noopener"`, the arrow and "(opens in a new tab)" twin as on every outside link). No typed-out URL, no access date, no list of variables, no notes about how names are written.
- A design or chart credit the licence requires goes in the same line, one short sentence: `Chart design based on <linked name>, CC BY.`
- Models: `Source: World Bank, World Development Indicators, 2024. Chart design based on Gapminder, CC BY.` (Interactive 2.3, Hala 2026-12-07) and `Source: National Center for Health Statistics, National Health and Nutrition Examination Survey, August 2021&ndash;August 2023.` (Explore 3.3, Hala 2026-12-06).
- With a person as author: `Source: Perrin, Andrew, <linked title>, Pew Research Center, 2018.`
- What the full citation adds (URL, access date, variables, file names, sample notes) goes in the instructor guide, not on the widget.
- The link opens and supports the numbers. Open it and check.
- Invented data have no source line and no "made-up" label.

**Finding (lane 13, SHOULD):** a source line that runs past one line at 740 px, types out a URL, carries an access date, lists variables or explains names. Fix: the short form above, with the cut parts moved to the instructor guide.

**Check:**
- The data are real where real data are available.
- The numbers match the cited source.
- GSS uses the main sample only.
- The case is recent and something students meet.
- The scenario says who is asking and what decision the result informs, and the closing feedback says what it means for that decision, without overstating it.
- Names are varied and not stereotyped. Never flag an existing name only for being that name.
- Years are plain text.
- Contexts are realistic: the values are possible and the units are right.

---

## 14. `build`: build health

**Job.** Check the file as code and as a house widget.

**Load:**
- hawkes-interactive-html "HTML build rules", "Output location & naming", "Naming", "Never put about:blank in srcdoc", "Finder modal", "Technology Instructions button", "Test hook and audit"
- the hawkes-widget-invariants skill, if installed
- memories:
  - widget-file-name-matches-title
  - no-tech-steps-in-widgets
  - content-interactives-sync (published copy differences)

**Check:**
- `walk/<widget>/console.txt` has no errors or warnings and no failed requests.
- No outside dependency the house rules don't allow (CDN, fonts, analytics).
- Self-contained.
- The Explore file name equals the title; the CYU keeps its name.
- The test hook is present and last.
- No TI, Excel or R steps inside the widget (the CYU's Technology Instructions button is allowed).
- The Finder link uses the hosted URL.
- `widget_renames.json` and the redirect are current after a rename.
- Live versus repo: when the widget is live on the Azure host, the live copy equals the repo copy.
- DBS2 copies are generated from BEG4. Never raise a DBS2 file finding; raise it on BEG4.
