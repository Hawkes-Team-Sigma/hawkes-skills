---
name: beg4-widget-simplify
description: "Trim a BEG4 learn-screen CYU or Interactive: remove extras, one toggle per function, question and scenario in the order the question needs, definitions in a box, Instructions only for multi-step Interactives."
---

# BEG4 Learn-Screen Widget Simplify

> **Accessibility gate (binding).** Any change to a widget, by this skill or any other, ends with `python tools/a11y/audit_a11y.py <changed files>`. Any ERR blocks delivery: fix it, or tell the user in plain words which rule it breaks. The rules and codes are in `hawkes-widget-accessibility`, **Verify before delivering**.

Students told us the CYUs and Interactives were confusing: instructions everywhere, several ways to move around, questions buried under scenarios, and wording that over-explained. This skill is the revision standard Hala set while fixing chapters 1 and 2. Apply it to every remaining widget in `BEG/BEG4/learn-screen/{Check_Your_Understanding,Interactives}/chNN/`.

Use it with `hawkes-interactive-html`, which owns the design and file conventions (pure ASCII, scoped CSS, iframe resize, the choice block), and with `hawkes-widget-accessibility`, which owns every accessibility rule and check. Accessibility rules are never overruled by a design ruling.

## The first rule: trim, don't add

The goal is to make each widget simpler, so take things away. Hala stopped the chapter 5 work twice because things were added instead:
- **Don't add new scenarios, drop-down menus, boxes or buttons** that the widget didn't have. If a CYU drew a random scenario, keep one scenario, and let Start over bring new numbers.
- **One toggle per function.** Each job gets one control. A scenario menu plus a Next scenario button is two ways to do the same thing, so keep only one.
- **CYU vs. Interactive:**
  - Most CYUs need only a box around the definitions, so they aren't confused with the question.
  - CYUs get no Instructions box. Repetitive questions don't need one either: Binomial or Not, Poisson or Not, Hypergeometric or Not, and which distribution.
  - Instructions boxes are for examples and Interactives with several steps and toggles.

## How to work

1. **One widget at a time.** Audit it, fix it, test it, commit it, then move to the next one. Don't apply one edit to every file at once.
2. **Open the widget first.** Take a screenshot and list every item below that it breaks, then fix those items. Don't ask Hala to choose from a menu of fixes before the audit.
3. **Ask before rebuilding.** If the widget has to be redesigned rather than trimmed, say so in one line first.
   - **Interactives:** audit a whole chapter's Interactives first. List what you recommend for each one, and commit only after Hala approves ("all" means apply every recommendation).
4. **Flag conflicts; don't guess.** If a draft or directive seems to break a rule here or in `hawkes-interactive-html`, name the rule and ask before changing it. Teammates sometimes break a rule on purpose (for example, parts that build on each other's numbers). The exception is a wrong method graded as correct: fix that, then report it.
5. **Report in plain language.** Say what students will now see, in one or two short bullets per widget. Leave out file names, function names and internal terms.

## The standard (checklist)

### A. Layout, top to bottom (Interactives and multi-step examples; for CYUs see A-CYU)

1. **Title bar.** Keep the style C title bar (badge, family label, title under it); see "Title bar (style C)" in hawkes-interactive-html.
2. **Instructions box.** Use one only for Interactives and examples with several steps and toggles, never for CYUs. It sits on the same page, and there is never a separate start or intro screen.
   - Label it exactly `Instructions` and write it as a short bulleted list.
   - Each bullet says what to do, with no reasons or background.
   - Exploratory activities, where students follow steps and observe (for example Wealth and Health), may use a numbered list. Each step says what to do and what to observe.
3. **Drop-down menu.** Use one only where the widget already offers several scenarios, data sets or graphs to switch between. Don't add one to a widget that lacks it. When there is a menu, Instructions bullet 1 is "Choose a ... from the drop-down menu."
   - The menu sits right under the Instructions box, with a visible `<label for>`. Think Statistically widgets: the menu also sits right under the Instructions, reads "Choose a scenario" on opening, and nothing else shows until a scenario is chosen (see **Think Statistically layout** in hawkes-interactive-html).
   - It replaces arrows, tabs, and "Next scenario" screens. Don't also keep a Next scenario button: that is one toggle per function.
   - Students do not have to go through every item.
4. **Progress.** Step chips or a bar may show where students are. Think Statistically widgets use no bar: a row of numbered circles, one per question in the current scenario, turns each finished question into a green check mark, and the question opens "Question k of N."; a finished scenario gets "✓" in the Scenario menu, never a circle (decided 2026-10-10).
   - They are display only: `aria-hidden="true"` and never clickable.
   - Put progress above the work, not at the bottom.
5. **Question and scenario.** No fixed order: order them by what the question needs: the question first when it reads on its own, the scenario, graph or data first when the question cannot be understood without it (decided 2026-10-07).
6. **Choices, then feedback.** Feedback goes directly under the choices.
7. **One way forward.** A single bottom button (`Next step`, `Next question`, `Next claim`, and so on).
   - It stays hidden until the current part is answered correctly.
   - At the end the button follows the widget's type (see **Scenarios and the end button** in hawkes-interactive-html): `Try another` (Practice: new scenario, new numbers), `Try another scenario` (Think Statistically, and Discover when its steps end), `Play again` (Play). `Start over` is retired on Explore widgets (decided 2026-10-10). It is the only control there.
   - Remove every duplicate: prev/next arrows, clickable segments, top toggles, `New values`, `Reset`, and score counters. (This is for Interactives; a CYU pool keeps `Try another`, see A-CYU 8. A game keeps its score, streak and rounds; see **Widget types and figures** in hawkes-interactive-html.)

### A-CYU. Check Your Understanding layout

1. **Definitions box.** If the CYU states definitions or conditions, put them in a small labelled box, for example `Binomial Conditions` or `Discrete Distributions`. This is usually the only box a CYU needs.
2. **No Instructions box and no added menu.** An instruction line under the question, such as "Round to two decimal places.", can stay.
3. **Question and scenario.** No fixed order: order them by what the question needs: the question first when it reads on its own, the scenario, graph or data first when the question cannot be understood without it (decided 2026-10-07). In a multi-part CYU the scenario sits at the top, above the part tabs.
4. **Tabs.** Every multi-part CYU uses locked tabs (`Part a`, `Part b`, ...), with `Next part` kept alongside them. A single-part CYU has no tabs. Full rules, including linked parts, the completion note and Datum for three or more tabs: **Multi-part CYUs** in hawkes-interactive-html.
5. **Controls.** `Next part` appears only after a correct answer; `Reset` (new values for every part) shows on the last part. Drill-style CYUs keep `New values for Part x`; linked CYUs have no New values. Remove `Try this part again`, arrows and score counters.
6. **Lock a part** once it is answered correctly.
7. **Wrong answers** name the mistake or give the formula without the final value.
   - **Typed answers get a `Show answer` button.** It appears after any wrong Check, not after a set number of tries (CYU 6.2a waited for three and was labelled "Show me the answer"; both are superseded).
   - Choosing it fills the boxes with the correct values, shows the worked solution under `<b>Answer.</b>`, locks the part, and reveals Next.
   - Never reveal the worked values automatically, for example on a second wrong try. The reference is CYU 5.1a, 5.2b and 5.4b.
   - Multiple-choice parts don't need the button, since students keep selecting until they find the answer.
8. **Fixed-order pools.** Yes/No and which-distribution pools use a fixed order that mixes the answers. `Try another` steps through that order, and `Start over` appears at the end, or the order wraps with `Try another` to a new random start (2.2a, 2.2c; lesson 2.2 walk H1, Hala 2026-12-04). The label is `Try another`, never `Next scenario`: some pools change only the numbers, with no new scenario (decided 2026-10-07). `Try another` stays hidden until the correct answer is chosen, as in CYU 6.1a, so a student can't skip a question. When it is used, keyboard focus moves to the first choice of the new question (decided 2026-10-09).
9. **Feedback placement.** Feedback goes directly under the choices, as in Interactives (A.6). When figures appear with the feedback (CYU 2.2a's side-by-side graphs), the feedback comes first and the figures after it (lesson 2.2 walk, Hala 2026-12-04).

### B. Remove clutter

- **Setup sentences.** Remove ones that restate the task, such as "The same 760 answers, now shown as...".
- **Secondary buttons.** Remove ones students find confusing, such as "Lay the words out again", or a definitions drop-down they did not ask for.
- **Graphs in the stem.** Keep them out when the question doesn't need them. For example, in CYU 2.2a the side-by-side graphs appear only with the feedback.
- **Definitions.** When a definition is needed, put it in its own small labelled box, separate from the question. For example, 1.1a uses a box titled `Branches of Statistics`, and Elevation defines interval and ratio in one line each.
- **Take-away and summary paragraphs.** Remove them. The feedback carries the teaching.
- **Repeated labels.** Don't show the same words twice, such as a counter "Average winnings per game" plus a graph titled the same. Rename the graph, for example "Average after each game".
- **Guided steps.** Remove `Back` and any second reset control (`Clear`). `Check your thinking` stays, because it is the feedback.
  - Trim step text and reveals to three things: the action, the finding, and the book's rule or definition.
  - Keep the book's terms when trimming.

### C. Feedback

- **Correct answer.** Show feedback for the correct answer only.
  - Don't list what each wrong option would have meant.
  - Start with `<b>Correct.</b>` and follow with a one- or two-sentence reason.
- **Wrong answer.** Open with how close the student was: `<b>Almost there.</b>` (every step right, stopped short of the final answer), `<b>Almost.</b>` (right method, one slip, such as reversing the subtraction in a z-score; never "Close."), or `<b>Not quite.</b>` (wrong approach, badly misapplied formula, or several errors). Naming the problem also works, for example "2 to 3 classes is too few." Full rule: **Question integrity**, rule 3, in hawkes-interactive-html.
  - Give the specific reason that choice fails.
  - Don't reveal the answer. Let students try again. This includes the correct value and the step that is the task (for example, the correct table row).
- **Exception: Hala asks for "why the others are wrong."** For close-option items, the correct feedback may end with a short `Why not the others:` list, one line per option. The reference is 2.1 Step 3, number of classes.
- **Exception: a second answer that also works.** Don't mark it wrong.
  - Frame the question as which option is more direct or easier.
  - Use a neutral style (`.fb.alt`) with wording like "This works too, but there is a faster way...". The reference is CYU 2.2b.
- **Deciding questions.** When a classification rests on yes/no tests, show each test in the feedback as a row: check or cross, the test, then the reason. The reference is What Does Zero Mean: "Does 0 mean none at all?"
- **Semantic colours.** Correct is `#1f9d57` on `#effaf1`. Wrong is `#d14b4b` on `#fdeeee`. Never use the family colour for feedback.

### D. Question design

- **Yes/No judgments.** Items like "Is the claim supported?" use two choices, Yes and No, with the explanation in the feedback.
  - Mix the answers. At least a third should be Yes.
  - Mix the answers in every Yes/No set (Word Cloud Cautions, which used this, is being redesigned; see the note under Reference builds).
- **Matching and drag-to-sort.** Replace them with a drop-down menu under the scenario, or a `Sample size` menu under each graph when graphs are matched. The graph reference is CYU 7.1b part d.
  - Show one question per page.
  - The chosen graph appears when it is selected.
  - Flow: `Check`, then `Next question`; after the last question, What you found and `Try another scenario` (model: Interactive 2.2 Matching Graphs to Questions).
- **Close options.** Keep options close enough that students must think.
  - Where the answer is a judgment rather than one exact number, use ranges, for example `2 to 3`, `5 to 7`, `10 to 12`, `20 to 25` classes, in ascending order.
  - Then tell students the exact value to carry forward.
  - When the step has one answer the student carries forward, use exact numbers instead (Explore 2.1's number of classes since 3c031f243).
- **Students do the work.** Never hand them a value they are meant to compute.
  - For example, class width is its own step, and the range sentence is filled in: Lowest value [ ], highest value [ ], range [ ] - [ ] = [ ], [ ] values in all.
- **Distractor length.** Keep distractors about the same length as the correct answer. In an earlier version of 1.4 the correct answer was always the longest one.
- **Multi-step CYUs.** Students cannot move to step 2 until step 1 is correct.

### E. Language

- **Statistics vocabulary.** Use frequency, class, class boundary, class width, skewed, symmetric, tail, outlier, interval, ratio, variable, and data set.
- **No kid wording.** Drop words like "touching", "neighboring bars", "bumps", "tick" (use "select"), or "this isn't a K-5 book"-level phrasing.
- **Short prompts.** Ask the question. Don't explain the concept in the prompt.
- **Book language.** Follow the textbook's stems and terms when Hala shares screenshots.
- **Check every student-facing string.** That includes feedback text inside data arrays and figure descriptions. 2.4 had "tick more than one box" hidden inside one graph's explanation.
- **Verify factual claims.** Check any claim in a scenario or explanation against a primary source. 1.4 had a wrong calorie serving-size claim.
  - When a claim can't be confirmed, drop it or state it as a model ("Suppose..."). Cite only what the source supports. The reference is the Poisson Explorer shoebill scenario.
- **Book formulas and notation.** Use the book's form, for example E(X) = μ = Σ xᵢ · P(X = xᵢ) for a discrete random variable.
  - A binomial mean is μ = np; never give it the summation formula.
  - Watch for `text-transform: uppercase` turning a lowercase `n` into `N`.
- **Plain numbers.** No e-notation such as "3.69e-6". Write 3.69 × 10⁻⁶, with the exponent grouped in one `<mrow>`.
- **Statistics words, not odds.** Say "probability" unless the item is really about odds.

### F. Drag (when dragging stays)

- **One way to drag.** Allow either the bar or the person, never both. The reference is Elevation, where only the hiker moves.
- **Smooth drag.** Use pointer events with `setPointerCapture`, one DOM update per `requestAnimationFrame`, and `touch-action:none` on draggables.
  - Drop on the box with the largest overlap with the carried item, not the exact pointer pixel.
  - Settle the target before removing the ghost.
- **Correct-drop response.** On a correct drop, the box pulses green and a check mark pops in. Turn this off under `prefers-reduced-motion`.
- **Keyboard route.** Enter picks up, arrows move, and Enter drops. Alternatively, use a hidden range input for a slider-type drag.

### G. Figures

- **Axis labels never clip.** Measure the widest label with `ctx.measureText` and set the margin from it. On narrow plots, label every other tick so labels don't overlap. Check at phone width, about 380 px.

## Accessibility (keep while simplifying)

These are reminders of the rules simplifying most often touches. The full, current rules are in `hawkes-widget-accessibility`; where the two differ, that skill wins.

- **Focus after answering.** After an answer, focus moves to the feedback box (`tabindex="-1"`, then `.focus()`). Don't also write the feedback into a live region, or it is read twice.
- **Radiogroups.** Use `role="radiogroup"` labelled by the prompt.
  - Arrow keys move a roving tabindex, and Enter or Space commits.
  - Arrows never grade a choice.
- **Next and Start over.** After Next, focus goes to the new step heading or prompt (`tabindex="-1"`). The status message says only "Step n of N"; the prompt is read once, from focus (accessibility rule 9).
- **Focus rings.** Keep visible rings. Feedback focus uses a red outline, and green (`#186c3d`) when correct.
- **Headings.** Levels must not skip. The Instructions label is `h3` under an `h2`, or `h4` under an `h3` title. Never jump from h2 to h4.
- **Menus and hidden text.** The drop-down has a visible `<label for>`. The `.sr-only` rule must exist wherever sr-only spans are used.
- **Figures.** Name figures in the rendered DOM, and check the rendered DOM rather than the source.

## Reference snippets

Instructions box. Use the CYU family colours shown; for Interactives use `#0E7C90` / `#0A5C6C` with background `#f7fbfc`.

```html
<div class="inst">
  <h3>Instructions</h3>
  <ul>
    <li>Choose a data set from the drop-down menu.</li>
    <li>Answer each step, then choose <b>Next step</b>.</li>
  </ul>
</div>
<div class="scenrow"><label for="scen">Data set</label> <select id="scen"></select></div>
```

```css
#hw-x .inst { border:1px solid #cfd7da; border-left:5px solid #125A9B; border-radius:8px;
  background:#f5f8fb; padding:7px 12px; margin:0 0 8px; }
#hw-x .inst h3 { margin:0 0 2px; font-size:14px; font-weight:700; color:#0E4478; }
#hw-x .inst ul { margin:0; padding-left:20px; font-size:14px; color:#2b3540; }
#hw-x .inst li { margin:1px 0; }
```

One way forward:

```js
/* ONE way forward: shown only after a correct answer; Start over on the last part. */
elNext.hidden = !answeredCorrectly(cur);
elNext.innerHTML = (cur === parts.length - 1) ? 'Start over' : 'Next step &#9654;';
```

Drop-down replaces stepping through items:

```js
for (var i = 0; i < ITEMS.length; i++){
  var o = document.createElement('option'); o.value = String(i); o.textContent = ITEMS[i].name; sel.appendChild(o);
}
sel.addEventListener('change', function(){ go(parseInt(sel.value, 10)); });
/* in render: sel.value = String(cur); */
```

## Reference builds (chapters 1, 2, 5 and 7, all committed)

| Pattern | Widget |
|---|---|
| Definitions box, question first | CYU 1.1a, 1.2a |
| Correct-only feedback | CYU 1.3a |
| Next part + Start over (its data set menu was removed in 4965b8f51; the data set sits on top) | CYU 2.1a |
| Graph shown only with feedback | CYU 2.2a |
| "Works too, faster way" (not wrong) | CYU 2.2b |
| Multi-step, locked until correct, stats language | CYU 2.3a, 2.3b |
| Question before histogram, Start over | CYU 2.4a |
| Drag fixes, check-mark animation, progress on top | Interactive 1.1 Population and Sample |
| Single drag target, step-by-step animation | Interactive 1.2 Elevation; 1.2 True Zero |
| Check/cross deciding-question rows | Interactive 1.2 What Does Zero Mean |
| Start screen removed, scenario menu | Interactive 1.3 Anatomy of an Experiment |
| Claim menu, rewritten balanced choices | Interactive 1.4 What Are They Measuring |
| Sentence fill-ins, student computes width, range choices | Interactive 2.1 Building a Frequency Distribution |
| Observe-steps Instructions | Interactive 2.3 Doubling Scale (Wealth and Health) |
| Item menu instead of stepping, "select" wording, score removed | Interactive 2.4 Spot the Misleading Graph |
| Think Statistically layout: Instructions first, check-mark circles and "Question k of N.", chosen graph left and choices right, What you found, Try another scenario | Interactive 2.2 Matching Graphs to Questions |
| CYU trimmed: Next part only, question first, formula-first wrong feedback | CYU 5.1a, 5.2b, 5.4b |
| CYU trimmed: multi-part multiple choice, wrong answers without the value | CYU 5.2c, 5.3b, 5.4c |
| CYU conditions box, Try another over a fixed mixed order, no Instructions | CYU 5.2a, 5.3a, 5.4a, 5.4d |
| Show answer button for typed answers | CYU 5.1a, 5.2b, 5.4b |
| Graph matching with a menu under each graph | CYU 7.1b |
| Tabs, New values for one part, Datum's goal with a two-state picture (see Multi-part CYUs in hawkes-interactive-html for where the rules now differ) | CYU 6.5a |
| Balanced answer position, no part giving away another, wrong methods never graded right, MathML builder, lining digits, figure descriptions (copy these patterns only; see Question integrity in hawkes-interactive-html) | CYU 6.2b |
| Few buttons, counters in words, book E(X) formula, measured axis margin | Interactive 5.1 Three Coin Game |
| Stepped explorer: one-line steps, Next step at bottom, Start over on last step | Interactive 5.2 Binomial / 5.3 Poisson Explorer |
| Guided steps with Back and Clear removed, reveals trimmed to book rule | Interactive 7.1 Sampling Distribution of Means / Central Limit Theorem |
| One scale only, jargon replaced, renamed (Finder updated) | Interactive 7.3 Sampling Distribution of Proportions |

Open one of these before rebuilding a similar widget, and match it.

**Not a reference:** Interactive 2.2 Word Cloud Cautions (moved out; it became CYU 2.2c). Interactive 2.3 Choosing a Quantitative Graph is now built on the 2.2 model (Think Statistically layout).

## Edit, test, commit

The repo is `C:\Users\hassaf\GitHub\beg-evaluation`. It is mounted in the device shell as `$HOME/mnt/beg-evaluation`.

1. **Edit in place on the device.** Use a short Python read-modify-write that asserts each old string occurs exactly once before replacing it. Cut whole blocks by index between two unique anchors. Keep a backup copy outside `mnt/`.
   - Never re-type file content from tool output.
   - JS strings use `\uXXXX` and HTML uses entities. After editing, `grep -cP '[^\x00-\x7F]'` must print 0.
   - If you remove a `var` line, re-declare any loop variable it used.
2. **Test in the cloud.**
   - Stage the file with `device_stage_files`.
   - Run Playwright with `NODE_PATH=$(npm root -g)`.
   - Click through every step: wrong answers, the correct answer, Next, the last-part Start over, and a menu change.
   - Assert there are no `pageerror`s and that focus lands on the feedback. Take a screenshot and look at it.
3. **Run the checks.** Run the `check_contrast.py` script from `hawkes-interactive-html` (compare warnings against the original; keep pre-existing ones out of scope) and `node --check` on the extracted script.
4. **Run the audit on the device.** `python3 tools/a11y/audit_a11y.py <file>` must report 0 ERR.
5. **If you built in the cloud instead,** copy the file to a NEW unique `/mnt/user-data/outputs/<dir>/` every time. Reusing a staged path wrote a stale file once. Then call `device_commit_files` with the `expectedMtimeMs` from staging, and check the md5 on the device matches.
6. **Commit to main, never a branch, from the device shell with git.** Never click through Hala's apps to commit.
   - Write a one-line message that says what changed for students.
   - End the message with the session attribution lines.
   - If `.git/*.lock` blocks the commit, ask for delete permission once.
7. **Push.** `git push` has no credentials in the device shell, so remind Hala to push.
8. **Update the title elsewhere.** If a widget's title changes, update it in the BEG4 Interactives Finder too.

## Reply format

End with one short paragraph: it's committed to main, the accessibility check is clean, and Hala should push when ready.

For each widget, give two or three plain bullets on what students now see. Mention anything you removed; if you find yourself describing something you added, check the first rule before you ship it. Then add at most one open question: something Hala should confirm, such as a number range versus the book, or an optional Try again button.