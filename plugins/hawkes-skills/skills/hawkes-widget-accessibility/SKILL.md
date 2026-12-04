---
name: hawkes-widget-accessibility
description: Accessibility rules for Hawkes learn-screen Check Your Understanding (CYU) and Explore the Concept (Interactive) widgets, and the Technology Instructions window a CYU opens. Use this WHENEVER building, editing, fixing, reviewing or testing any Hawkes widget HTML, together with hawkes-interactive-html (design and build), even when the request never mentions accessibility. Also trigger on screen reader, NVDA, JAWS, VoiceOver, keyboard, focus, Tab order, arrow keys, aria, sr-only, spoken twin, live region, status message, announced twice, contrast, retired grey, accessibility test sheet, reviewer findings, systematic issue, audit_a11y, jsdom suite, QA checklist, definition of done, focus map, handoff summary, Run and Reset behaviour, input validation, 200% zoom, 320 px.
---

# Hawkes Widget Accessibility

These rules apply to Check Your Understanding and Explore the Concept widgets, and to the Technology Instructions window a CYU opens. Other Technologies widgets follow their own skill, `hawkes-other-technologies-widget`. Use them together with `hawkes-interactive-html`, which holds the design and build rules: that skill says what a widget shows; this one says how it is announced, focused and navigated, and how it is tested.

**Accessibility rules are never overruled.** They come from real testing with screen-reader users. When a design ruling meets an accessibility rule, the accessibility rule stands and the design ruling is adjusted to fit it. If a directive or draft seems to break a rule here, point to the rule and fix it; tell Hala what changed.

**Never invent an instructional decision.** Input ranges, formulas, rounding, step behaviour, what a Reset clears: when the spec does not say, ask before building (rule 65). Every finished widget ends with the definition of done and the handoff summary (rules 77 and 78).

**How this skill is kept.** It is maintained separately from the design skill so that findings from accessibility testing can be added without touching design rules. Keep the rule numbers stable: other skills refer to rules by number. Add new rules at the end, and when a new rule replaces part of an older one, mark both (as rounds 2 and 3 do).

## Contrast

- **Colour contrast is a build rule, not a review note.** Text (including captions, hints, instruction lines and `::placeholder`) needs **4.5:1** against the surface it actually sits on; icons, chart axes, meaningful strokes and control borders need **3:1**. Disabled controls and `aria-hidden` decoration are exempt — do not darken them.
- **Never use these greys** — they are retired and each one shipped a real failure: `#8a96a3` (3.01:1), `#7a7f84` (4.04), `#9aa0a6` (2.64), `#b0a898` (2.36), `#6a6f76` (4.43), `#777` (4.48). Approved replacements in order: `#6d7681`, `#70757a`, `#71757a`, `#7a7469`, `#676c73`, `#757575`.

## Verify before delivering

**Every change to a widget ends with the audit, however small, even a one-word edit
or a change made by another skill.** Run `python tools/a11y/audit_a11y.py <changed files>`
from the beg-evaluation repo. **Any ERR blocks delivery:** fix it, or stop and tell the
user in plain words which accessibility rule the change would break and why. Never
deliver, commit or publish a widget with an ERR. The round 5 checks (2026-10-23) stop
the retest fixes from drifting back:

| Code | Rule | What it catches |
|---|---|---|
| `r9-once` | 9 | feedback sent to the status message AND focused, so it is read twice |
| `r32-join` | 32, 63 | hidden feedback text, or a "From Part a" line, with no hidden `&nbsp;`, so Chrome joins it to the next word |
| `r32-verdict` | 32 | a hidden ", correct" or ", not correct" after a choice, instead of its own sentence |
| `r49-join` | 49 | a displayed math line that does not start and end with a hidden `&nbsp;` |
| `r52-status` | 52 | a CYU that sends the progress line to the status message |
| `r61-label` | 61 | a box inside its label with other text, or a box with a visible label and an aria-label |
| `r61-ac` | 61 | a typed box (HTML or built in script) without `autocomplete="off"` |
| `r62-part` | 62 | a part change (Next part, Back, a tab) that focuses the tab, not the part |
| `r63-carry` | 63 | a "From Part a" line as its own paragraph outside the question |
| `r64-note` | 64 | the closing line outside the feedback box, or `hwNoteInFb` defined after the script that calls it |
| `r69-clear` | 69 | a CYU or Explore with a hidden status region and no `@hw-live-clear` script, so a status message stays in the page |
| `ot-headings` | OT | an Other Technologies panel with an h2 title or h3 tool names (must be h4 and h5) |

The helpers these rules use are in `assets/round5_helpers.js`; copy them, do not
rewrite them.

Run these on every finished widget, after the build checks in `hawkes-interactive-html` (pure ASCII, `node --check`).

- `python scripts/check_contrast.py file.html` → `all clear` (the script ships with `hawkes-interactive-html`).
- `grep -n "aria-label" file.html` → only interactive controls. Any hit on a `<math>`, `<span>`, `<code>`, `<canvas>` or `<svg>` breaks rule 2.
- `grep -n "sr-only" file.html` → the CSS rule is present, not just the spans.
- **Gate on the audit.** `python tools/a11y/audit_a11y.py <file-or-dir>` exits 1
  on any ERR, so it can fail a build. It is the ONE audit in the repo -- do not
  add a second one beside it. Chapters 2-6 are at 0 ERR as of 2026-08-27; keep
  them there.
- **Then the five jsdom suites** in `tools/a11y/` (Node.js 18+, `npm install
  --no-save --no-package-lock jsdom` once): `ti_keyboard_test.js` (every
  dialog: focus in, contained, Escape, focus back), `cyu_keyboard_test.js`
  (arrows move, Enter commits, group named; rule 31), `newvals_announce_test.js`
  (the regenerate control announces), `canvas_runtime_test.js` (figures named;
  description hidden, never live; rule 3), `sys17_focus_test.js` (an answer
  sends focus to the feedback). Pass absolute paths. Each was written against
  a real defect and fails on a planted one, so a pass means something. Run one
  against a known-bad file before trusting a green result.
- **Then the browser checks:** `python tools/a11y/qa_browser_check.py <files>`
  (Playwright and Chromium) for rules 66 to 75: nothing focused on load, Tab
  stops, keyboard traps, tabs vs toggles, 320 px and 200% zoom in light and
  dark, percent spacing. **Any ERR blocks delivery**, the same as the audit.
  Its WARN lines are the judgement items (status text on load, extra live
  regions, table scope, number-box step, 1 to 4 px overflow): look at each one.
- **Check the RENDERED DOM, not the source, for anything a script sets up.** Two
  findings in Aug 2026 were phantom: canvases that look unnamed in the HTML are
  converted on `DOMContentLoaded`, and a figure's `<title>` is built in JS. Both
  were "fixed" before anyone loaded the page.
- Extract the script and `node --check` it after any a11y edit — the canvas rewiring is the step most likely to break syntax. It flags any pair under its floor, any retired grey, and warns when a colour passes on white but would fail on the page bg `#eef0ea`. It cannot judge text sitting on a screenshot or tell decorative from meaningful, so eyeball the built widget too.

## Focus must land on what was just revealed (BEG4 testing, systematic 17)

Three findings in the BEG4 accessibility spreadsheet are the same defect wearing
different clothes, and all three are about a widget revealing content without
sending focus to it:

- **Systematic 17.** "After selecting the first radio-button option, feedback is
  displayed, but focus does not move directly to the feedback. Users have to
  navigate through the remaining radio-button options before reaching the
  feedback."
- **3.1 Learn 14 / 3.3 Learn 9.** A revealed "Next Step" button that cannot be
  reached directly with Tab; selecting a step "jumps straight to the math
  instead of reading content in order".
- **"Another Example" does not behave as expected.** A button named for an
  action has to perform it.

So, for any widget that reveals content in response to an answer or a step:

| Event | Focus goes to |
|---|---|
| An answer is selected | the **feedback panel** (`tabindex="-1"`), never the advance button — jumping past the feedback IS systematic 17 |
| An advance button reveals a new question | the **new question**, so Tab from there enters the answers (an Interactive's question step: its first answer choice, with the group named by the question; see rule 9) |
| An advance button reveals a summary | the **top of the revealed block**, so it reads in order |
| A part opens in an Explore widget (Next part, Back to the part before, a tab) | the newly selected **tab** (rule 50, round 4) |
| A part opens in a CYU by Next part; a screen opens (Start, Back to the cover, Reset part) | its **heading** (`tabindex="-1"`), never the whole panel; see rule 11. A CYU tab chosen by click or Enter keeps focus (rule 31) |
| The student changes a `<select>` | **nowhere** — they are working in that control; announce in the live region instead |

Two consequences worth writing down:

- **Do not also announce the focused text in the live region.** Focusing it is
  what reads it; doing both makes a screen reader say it twice.
- **Give every script-focused block a visible ring.** `el.focus()` is a `:focus`
  without `:focus-visible` in most browsers, so a `:focus-visible`-only rule
  leaves a sighted keyboard user with no idea where they were sent.

Reference build: `Interactive_1.2_What_Does_Zero_Mean` (ch01).

## Verifying behaviour: the source will lie to you

**Static source cannot answer any of this.** Across the BEG4 corpus, 37 widgets
declare `role="radiogroup"` and only 4 contain `role="radio"` &mdash; the rest build
their options at runtime. A grep-based check reports them clean.

The repo's suites have a matching blind spot: `cyu_keyboard_test.js` skipped
**35 of 36 Interactives**, because it recognises one choice structure, and jsdom
has no canvas so a canvas widget throws before the code under test runs. A green
run over a directory can mean "nothing was tested".

So, when checking a behavioural rule across widgets:

- **Count what was tested, not what passed.** `28 passed, 15 skipped` is not a
  clean sweep.
- **Drive it in a real browser** (Playwright) when jsdom skips or the widget
  draws to canvas.
- **Wait a tick before asserting.** A widget that moves focus from a
  `MutationObserver` or a `setTimeout(0)` reports a false FAIL if you read
  `document.activeElement` synchronously.
- **Target the answer group.** Some widgets mark their FIGURES `role="radio"`
  too (`CYU_2.2b`), and a disabled figure button is not the thing under test.
- **Read the file before reporting a defect.** Two of the findings in the 2026-09
  pass were already fixed &mdash; `CYU_2.1a` and `CYU_2.3b` both guard a blank answer
  with "Fill in every cell first" &mdash; and were reported as open because the grep
  looked for wording they do not use.

`tools/a11y/sys17_focus_test.js` is the fifth behavioural suite, alongside the
four in `tools/a11y/README.md`. It drives each widget, clicks an answer and
asserts focus lands in the feedback:

```
node tools/a11y/sys17_focus_test.js <files>
```

Prove a suite can fail before you trust it. Copy a widget, reintroduce the
defect &mdash; for A2, add `commit(j)` to the arrow branch &mdash; and confirm the suite
catches it. Three times in the August pass a suite passed only because it was
reading the wrong path.

## ACCESSIBILITY — the eight things a widget must ship (BINDING)

These are the ones a self-contained widget gets wrong most often.

**1. `.sr-only` must be DEFINED in the widget.** These files carry their own CSS,
so an undefined `.sr-only` does not hide anything — every spoken twin becomes
VISIBLE on the page. The skeleton ships the rule; do not delete it.

**2. Spoken twins, never `aria-label`.** `aria-label` is retired for content
(2026-08-13). Use:

```html
<span aria-hidden="true">VISUAL</span><span class="sr-only">SPOKEN</span>
```

Interactive controls (`<button>`, `<select>`, `role="tablist"`, `role="radio"`)
are OUT of scope and keep their `aria-label` — that is their accessible name,
not a visual/spoken pair.

**3. Canvas figures are named like SVGs, and they update.** A canvas is a real
graphic: `role="img"` + `aria-labelledby` pointing at real text.

```html
<canvas id="plot" role="img" aria-labelledby="plot-desc"></canvas>
<div class="sr-only" id="plot-desc" hidden>Starting description.</div>
```

Then call `hwDesc(canvas, '...')` from the draw function (the helper is in the
skeleton). This is the part that gets missed: **an explorer's description goes
stale the moment a slider moves.** A fixed name is only half a fix. `hwDesc`
debounces 250 ms so a redraw writes the settled value, not every pixel.

**The description is NEVER a live region and never page text** (round 2,
2026-10-06, issues 18, 22 and 42; replaces the `aria-live="polite"` this rule
used to ship). It is `hidden`: `aria-labelledby` still reads hidden text, so
the graph keeps its current name, but nothing announces it. As a live region
it was read over the part heading, after every answer choice, and before
"checked" on every press of Show normal curve; as visible sr-only text it was
read a second time after the graph when reading down the page. What a run or a
slider changes is said in ONE short line through the status message
("Run complete. Experiments run: 551."; round 4 adds one short line about the
graph, rule 55); the full description is heard when the
student reaches the graph.

Never write `canvas.setAttribute('aria-label', ...)`. If the canvas has been
converted to `aria-labelledby`, that call updates an attribute nothing reads,
and the description silently freezes at its initial value.

*(QA round 6, 2026-11-20.)* An SVG figure is named the same way: `role="img"` + `aria-labelledby` on the SVG itself, never a separate hidden line beside an aria-hidden SVG, so a mouse click or a touch screen reader reads it (6.2b #24).

**4. Visible keyboard focus.** WCAG 2.4.7. The skeleton ships a scoped
`:focus-visible` rule. Widgets built before 2026-08 mostly lacked one.

**5. "New values" must be ANNOUNCED.** The control silently replaces the whole
question. A sighted student sees the swap; a screen-reader student hears nothing
and goes on answering a question that is no longer on the page — the same defect
class as the stale canvas description in 3. Re-announce in the live region, set
LAST so it queues after `clearFb()` and after focus has moved:

```js
elNewVals.addEventListener('click', function(){
  build(); elAns.value = ''; clearFb(); render(); elAns.focus();
  elFbLive.textContent = 'New values. ' + spoken(q.ctx) + ' ' + spoken(q.prompt) + ' ' + q.round;
});
```

MC widgets do the same with the scenario and the current part's prompt
(`'New question. ' + spoken(elPrompt.innerHTML)`).

*(2026-11-30.)* New values must give different values in every part it redraws. If no other values are left, the message says so; never announce new values over the old question (5.3b and 5.4c left it unchanged and said "New values").

**6. The rounding / selection instruction must be REFERENCED, not just printed.**
*(For a choice group this is replaced by rule 31, round 3: no hidden instruction; the group is named by its question.)*
`.instr` sits above the answer control, so a student who tabs straight to it hears
"Your answer" and nothing about how to round. Point at that real text — a
description living in the document, not an ARIA attribute carrying content:
`aria-describedby="instr"` on the `<input>`, or on the `role="radiogroup"` in an MC
widget.

**7. Arrow keys MOVE; Enter or Space COMMITS.** In a CYU the choice list is a
radiogroup, and the plain ARIA radio pattern selects on arrow. Do NOT use it
here: selecting reveals the answer, so a student arrowing through the options to
read them gets graded on whichever one they passed over. Use the APG variant for
a radiogroup whose selection carries a consequence — focus moves, the roving tab
stop follows, and Space/Enter selects.

```js
d.addEventListener("keydown", function (e) {
  var k = e.key, n = choices.length, j;
  if (k === " " || k === "Enter") { e.preventDefault(); pick(i); return; }   // commit
  if (k === "ArrowRight" || k === "ArrowDown") j = (i + 1) % n;
  else if (k === "ArrowLeft" || k === "ArrowUp") j = (i - 1 + n) % n;
  else return;
  e.preventDefault();
  for (var q = 0; q < elChoices.children.length; q++) {                      // move only
    elChoices.children[q].setAttribute("tabindex", q === j ? "0" : "-1");
  }
  elChoices.children[j].focus();
});
```

*History (Aug 2026): 31 widgets across chapters 2–6 shipped the selecting form.
It is the defect the reviewer logged as systematic issue 19.*

*(QA round 6, 2026-11-20.)* This is for choices that are graded. Choices that only switch what is shown, such as the option chips on a Function Finder card, select at once on an arrow key (Hala, 2026-11-20; rule 65 (g)).

**8. A dialog takes focus, gives it back, and marks the rest INERT.** The
Technology Instructions partial does all three — if you paste it unmodified you
inherit them. Opening without moving focus leaves a reader on the question
behind the overlay with no way to reach Close; closing without restoring drops
them at the top of the widget.

`aria-modal="true"` only *promises* the background is unreachable; nothing
enforces it. **`inert` on the card is what enforces it** — it removes the
background from the tab order and the accessibility tree, and unlike a Tab trap
it also stops the mouse and the screen-reader virtual cursor and keeps holding
once focus is inside the Function Finder iframe (whose keydown events fire in
another document, where a trap cannot see them).

```js
function open(){ lastFocus = document.activeElement;
  ov.hidden = false;
  if (card) { card.inert = true; }
  document.getElementById('ti-close').focus(); }
function close(){ ov.hidden = true;
  if (card) { card.inert = false; }
  if (lastFocus) { lastFocus.focus(); } }
```

Put the overlay on the widget root, not inside `.card`, or `inert` hides the
dialog along with everything else.

## ACCESSIBILITY — the chapter 6 review (2026-10-05, BINDING)

The accessibility reviewers tested CYU 6.5a, the Technology Instructions window
it opens, and `Interactive_6.5_How_n_and_p_Shape_a_Binomial_Distribution` (then `Interactive_6.5_Simulating_a_Binomial`) (sheet:
`BEG4_Ch6_Interactives_Accessibility_Test_1.xlsx`). Every finding below was a
real defect, fixed in those files (beg-evaluation 028a34d2). Build new widgets
this way from the start. Where a rule here touches an older rule in this skill,
the note says which one stands.

**9. Feedback is read ONCE.** Focus moves to the feedback panel (systematic 17)
and the status region does NOT also get the feedback text. CYU 6.5a did both, so
NVDA read every explanation twice. The status region carries only what nothing
else says aloud: "Part b is now unlocked.", "All five parts answered."
*(Round 4: in a CYU these lines are read at the end of the feedback, not in the
status region; see rule 52.)* CYU 6.2b is the reference. (Restates "Do not also announce the focused text"
under **Focus must land on what was just revealed**; no change to that rule.)
The same holds for Next part, Next scenario, Try another, New values and Start over: when
focus moves to the prompt or the part heading, the status message carries only
what focus does not read ("New values.", "Part b of 3.", the scenario line),
never the prompt again. Rule 5 still stands: when focus goes to an answer box,
the prompt is not focused, so the status message does read it. The 2026-10-05
sweep found this repeat in 36 CYUs and 2 Interactives.
*(Round 5, 2026-10-23: the Discover and Practice rebuilds brought the repeat
back in 8 Explore widgets (3.3, 4.3, 4.5, 4.6, 5.1, 5.4, 6.1, 6.5): each wrote
the feedback to the status message AND focused it. A rebuilt widget is checked
for this before it ships. The same holds for a send-off or Try another: when
focus lands on the box that holds the new text, the status message says only
"New scenario.")*

Round 2 (2026-10-06) settled the remaining cases:
- **Nothing is announced when the cover page or a part opens.** Focus goes to
  the heading (rule 11; for a part change in an Explore widget, the tab, rule 50) and the status
  message is empty. Never leave a resting
  message such as "Experiments run: 0." on a page with nothing run: a reader
  arrowing down hears it as content.
- **A new question step in an Interactive:** the status message says only
  "New step."; focus goes to the first answer choice, and the choice group is
  `aria-labelledby` the step's question, so the question is read once, from
  there.
- **A part's summary** is read once, from focus. The status message says only
  "Part a complete." (the last part: "Part d complete. Great job!").
- **The unlock message also says how many parts are left**, the count the
  caption beside Datum shows: "Part c is now unlocked. 3 parts remain." ("1 part
  remains." for one; corpus since beg-evaluation 66866c58f)
- *(Replaced by rule 31, round 3: the group is named by its question, and nothing is announced on a tab switch.)*
- **In a CYU the answer group is named "Answer choices"**
  (`aria-label="Answer choices"` on the `role="radiogroup"`), never
  `aria-labelledby` the prompt: focus already went to the prompt, so naming the
  group after it read the whole question a third time. `aria-describedby="instr"`
  stays (rule 6). The group is named after the question only where focus skips
  the question, as in the Interactive step above.
- On a part TAB switch the tab keeps focus, so there the status message reads
  the new question once.

**10. Decorative symbols never go into a button's name.** NVDA reads the wrench
as "wrench", the play arrow as "play button", the circle arrow on Start over, the
bar chart icon, and the Back/Next arrows. Wrap every one:

```html
<button class="ti-btn"><span class="ti-ic" aria-hidden="true">&#128295;</span>Technology Instructions</button>
<button class="next">Next part <span aria-hidden="true">&#9654;</span></button>
<button class="next"><span aria-hidden="true">&#8635; </span>Start over</button>
```

This includes labels set from script (`elNext.innerHTML = "Next part <span aria-hidden=\"true\">&#9654;</span>"`).
`assets/tech_instructions_button.html` ships the hidden wrench.

**11. When a part or screen opens, focus goes to its HEADING, never to a whole
panel, and the text is not ALSO sent to the status region.** Focusing the left
column made NVDA read the whole column as plain text ("Got it" was not announced
as a button) inside a large red focus box, and the same text was also written to
the hidden status message, so it was read twice. Give the heading
`tabindex="-1"`, call `heading.focus()`, and put the part letter in a spoken twin
so the heading names the part: `<span class="sr-only">Part a: </span>p = 0.5`. The
heading takes a visible `:focus` ring (the rule under **Focus must land** stands;
only the panel loses its ring, because the panel is no longer focused). Back to a
cover page focuses the cover's heading the same way.
*(Round 4 sent focus to the newly selected tab on a part change; round 5,
rule 62, sends it back into the part's content. The cover, Start, Reset part and a CYU's Next part still focus a heading.)*

The heading ADDS to its tab; it never repeats it (round 2, issue 41). A tab
"a. p = 0.5" over a heading "p = 0.5" was read twice. Write the heading as the
part's setting: a. Flipping a fair coin, p = 0.5; b. Rolling a die: p moves away
from 0.5. The part panel (`role="tabpanel"`) carries NO `aria-labelledby` /
`aria-label` naming it after its tab, or the tab name is read again on entry.
*(Replaced by rule 30, round 3: with short tab names, the part panel is
`aria-labelledby` its tab.)*

**12. A locked tab says why.** *(Replaced by rule 30, round 3: "Part c, locked".)* "Part b, Move p, tab, unavailable" tells a student
nothing. Name the reason in the tab's label and remove it the moment the part
unlocks:

```js
tab.setAttribute('aria-label', baseName + (unlocked ? '' : ', locked until Part ' + prevLetter + ' is complete'));
```

**13. A control with nothing to do is disabled, and focus never falls to the page.**
- "Reset part" is disabled when a part opens and enabled after the student's
  first action (Got it), the same as "Next".
- A Run button whose step is finished is disabled and leaves the Tab order;
  Reset part enables it again. Exception: a free-exploration step whose text
  invites repeating ("repeat as often as you'd like") keeps its Run buttons live.
- If the control that has focus becomes disabled, move focus to the newest
  step's first live control in the same render, or focus drops to the page.
- If disabling leaves a plot-clearing button with no way to refill the plot
  while questions about the plot are on screen, hide that button too.
- Style it: `button.hx-btn[disabled]{opacity:.42; cursor:not-allowed;}`.

**14. Going back to a part restores it.** The steps stayed checked while the plot
reset to "Experiments run: 0", so a student was asked about an empty plot. Save a
part's run state (counts, total, last experiment, n, p, per-n progress) when
leaving it, flush any batch still animating first, and restore it on return,
the same as Back/Next keep every answer. Only "Reset part" clears it.

**15. Notation.** Probability is a capital P, written in MathML from the
builder: `M.eq(M.mi('P'), M.par(M.txt('heads')), M.op('='), M.num(0.5))`, and a
fraction is `M.frac(M.num(1), M.num(6))`, never the text "1/6" (read "1 slash 6").
Never put `text-transform:uppercase` on any label that can hold a variable or a
symbol: it turned "p = 0.5" into "P = 0.5", which means probability. (Extends the
uppercase note under **14px, not 12px** in `hawkes-interactive-html`: that one drops caps for size, this one
for meaning.)

Round 2 (issues 24, 28, 30 to 32), everywhere maths appears, feedback included:
- A minus is the MathML minus from the builder (`M.op('-')`, spoken "minus"),
  never a typed hyphen: "n(1 - p)" in feedback was shorter than the label above
  it and could be read "dash".
- Every fraction is set at display size:
  `<mstyle displaystyle="true"><mfrac>...</mfrac></mstyle>`, or the 1 and the 6
  shrink below the text around them.
- An expression never breaks across two lines: wrap the visible `<math>` in
  `<span class="hx-nw">` with `white-space:nowrap; display:inline-block;`.
  *(Rule 49: a multi-step chain is split between steps, one per line; each step
  stays unbroken.)*

**16. Straight apostrophes only.** `'` in HTML and `\'` in JavaScript strings.
Never `&#8217;`, `&rsquo;` or `\u2019`. Same decision as the Other Technologies
widgets.

*(QA round 6, 2026-11-20.)* Straight double quotes too, not only apostrophes: no curly quotes in feedback or step text ("at least 32," in feedback; "more than 100" in TI-84 step 2; 6.5a #62, #79).

**17. Numbers in a figure description match the page.** "probability of success
0.50" next to a page that says 0.5 reads as a different value. Format the
description the way the visible text writes it (0.5, 0.167; a slider's own
two-place reading, 0.30, where the slider shows that).

The same goes for WORDING (round 2, issues 37 and 39). The result line above the
graph uses the description's phrase: "Experiment 551 (the last of the 500 just
run)", never "Experiment #551 (last of 500 run)". The hidden page heading
(`<h2 class="sr-only">`) names the widget by its VISIBLE title, never a draft
title or a claim the first part contradicts.

**18. Cover and intro text: one body size, one ink colour, the full card width.**
The objective sentence, the intro line and the question list share one size
(15px) and the dark ink `#1F2A37`; a list in the grey helper colour looks fainter
than the line introducing it. Headings and labels a student reads stay at the
14px floor. No `max-width` narrower than the card on a cover block.

**19. A scrolling container leaves room for the focus outline.** A list with
`overflow-y:auto` clips anything past its edge, which cut off the left side of
the focus ring on "Got it". Give it at least `padding:4px 10px 4px 5px`.
A segmented button group (`overflow:hidden` with rounded ends) clips the ring
the same way; draw its ring inside the button: `.seg button:focus-visible{outline-offset:-4px;}`.

**20. A dot plot turns into bars before the dots merge, and it always has a count
axis.** After 500+ experiments the stacks became thin solid lines with no scale.
Draw dots while each one shows (a dot step of 4px or more); past that, draw each
column as one bar at the height its dots would have had, so the normal curve and
any exact-probability bars stay on the same scale. Always draw a count axis on
the left ("Number of experiments"; shrink to fit, then "Experiments" on a phone)
and keep its top label clear of the caption. Say "adds 1 at x = k" in the caption
and "bar graph" in the canvas description once the bars show, and never write
"dots" in text a student reads at a stage where the plot shows bars.

Round 2 (issues 17, 33 and 36):
- The count axis always ends on a LABELLED number above the tallest bar AND the
  top of the normal curve (and any exact-probability bar); the dashed mean line
  stops at that number. An axis ending at 200 under a 220 bar has no scale for it.
- Leave room under an axis title for descenders: the p in "flips" was cut off.
- A normal curve is drawn smoothly (a point every 2 pixels) and only from 0 to
  n, with room on the right: past n it shows impossible values.

## ACCESSIBILITY — the chapter 6 review, round 2 (2026-10-06, BINDING)

The reviewers re-tested the same three screens after rules 9 to 20 went in
(sheet: `BEG4_Ch6_Interactives_Accessibility_Test_2.xlsx`). Rules 3, 9, 11, 15,
17 and 20 above were extended from it; these are new. Build every widget this
way.

**21. The status message carries spoken WORDS only, and anything shown to praise
is also said.** Never send `innerHTML` to it: NVDA read raw
`<span aria-hidden="true"><math ...` and doubled "approximately". Send the
spoken form (`spoken(...)`, the sr-only twin), never the visual markup. A
visible "Great job!" beside Datum goes into the last part's message.

**22. A step list says which steps are finished.** A tick and grey text tell
only a sighted student. A finished step starts with hidden text, and the
current step is marked:

```html
<li><span class="sr-only">Completed: </span>Watch 5 flips become one dot.</li>
<li aria-current="step">Run 50 experiments.</li>
```

*(QA round 6, 2026-11-20.)* Completed items in the Objective list are marked like completed steps (`<span class="sr-only">Completed: </span>`; 6.5 #53).

**23. A control appears only when it first does something, and its arrival is
announced.** "Show normal curve" and the plot's Reset sat under an empty graph,
doing nothing. Show them after the first run of the part (from the start only
where the graph already has something to act on, such as part d's exact bars),
and add one line to the run's announcement: "You can now turn on Show normal
curve under the graph." A control that appears away from the current step is
otherwise never found by a screen-reader student. (Same rule as the house
preference: controls appear one at a time, only on the step that needs them.)

**24. A wrong or empty answer box stays marked until it is right.** On Check,
set `aria-invalid="true"` and `aria-describedby="hx-fb"` on each box that is
wrong or empty; remove both when it is right. Going back to the box then reads
the problem again, not just the name and value. Keep the box's own description
first (`aria-describedby="<step text id> hx-fb"`), point at the message that
explains THIS fault (the "Enter a number" line for an empty box, the feedback
for a wrong one), and re-apply the mark whenever the step re-renders: a box
built in script (`createElement('input')`) needs it as much as one in the markup.

*(QA round 6, 2026-11-20.)* A typed box is described by its step text at all times, in the markup, not only after Check (6.5 #52).

*(2026-11-30, NVDA in Chrome.)* In a typed CYU, focus moves to the feedback first and the feedback's id is added to the box's `aria-describedby` after that (`setTimeout(link, 0)` when the box still has focus). Added while the box has focus, the feedback is read there and again from the panel. References: `markAns()` in 4.2a and 4.3a.

**25. A number box accepts only digits and one decimal point**, in every
browser: filter on `beforeinput` and on paste (`inputmode="decimal"` alone does
not stop letters on a computer), and keep the caret where it was. A box whose
parser takes a fraction or a percent (`1/3`, `75%`) must still take those
characters: mark it `data-frac` and keep one slash. Check the parser before
filtering, or the filter blocks an answer the hint itself suggests.

**26. Count words agree with the count.** 1 head, 2 heads; 1 one, 2 ones;
1 success. Build the word from the number (`k === 1 ? 'head' : 'heads'`) in the
result line, the caption and the status message alike, and write digits that
are outcomes as words where the sentence needs it ("count ones", "Number of ones
in 5 rolls").

**27. A graph description says what the graph SHOWS, not only what is drawn.**
After listing the parts, it ends with where most results fall and the tallest
bar: "Most experiments fall between 1 and 4. The tallest bar is at 2." (name two
bars when they are within 10 percent of each other). In free exploration it
also gives the shape: "The bars follow the normal curve closely." Without it a
screen-reader student hears the same text for every graph and cannot answer the
questions about it. It updates after every run and slider change (rule 3).

**28. Control labels look like the page.** Slider and checkbox labels use the
page font and ink (`font-family:var(--serif); color:var(--ink)`) and stay on one
line (`white-space:nowrap`); a light grey sans-serif label breaking into
"Probability of / success p" reads as a different, fainter kind of text.

## ACCESSIBILITY — the chapter 6 review, round 3 (2026-10-07, BINDING)

The reviewers tested CYU 6.2b, CYU 6.5a again, the Technology Instructions
window, and `Interactive_6.4_Inverse_Normal_Explorer_Find_z_from_an_Area` (then `Interactive_6.4_Inverse_Normal`) (sheet:
`BEG4_Ch6_Interactives_Accessibility_Test_3.xlsx`). The fixes are in
beg-evaluation e2a7b51b, e7d04d57, dbd3697e, 450afa15 and 88e644e4; the visible
ones were decided by Hala on 2026-10-07. Where a rule here replaces part of an
older rule, both say so. Build every widget this way.

**29. Part tabs move with Left/Right only.** A Part tab strip is horizontal, so
Left/Right Arrow and Home/End move between tabs and Up/Down are NOT handled:
they belong to the screen reader, so Down Arrow reads on into the part. The
choice list (rule 7) keeps all four arrows; only the tab strip changes.

```js
if (k === "ArrowRight") { j = (i + 1) % n; }
else if (k === "ArrowLeft") { j = (i - 1 + n) % n; }
else if (k === "Home") { j = 0; }
else if (k === "End") { j = n - 1; }
else { return; }
```

**30. A tab's name is what the tab shows plus its state, and the part is named by
its tab.** `"Part c"`, `"Part c, answered correctly"`, `"Part c, locked"`. No
topic words that are not on the tab ("Part a, area to the left" was heard but
never shown), and no "locked until Part b is answered correctly" (every pass
over the strip was slow). The topic goes in the visible part heading under the
tabs (an `<h3>` with `tabindex="-1"`, so H jumps to it). The part area
(`role="tabpanel"`) is `aria-labelledby` the current tab, set on every render.
*Replaces rule 12's "a locked tab says why" and rule 11's "the part panel
carries NO aria-labelledby": with the short tab names the panel name is one
word, not a repeat.*

**31. A choice group has no hidden instruction, and it is named by its
question.** Never ship a visually hidden "Select the best answer from the
choices provided below." (or "Select the graph..."): the question already says
what to do, the options are announced as a group of choices, and sighted and
screen-reader students must get the same text. (The reviewers asked once to show
it and once to remove it; removed, decided 2026-10-07.) Name the
`role="radiogroup"` by the question (`aria-labelledby="prompt"`, or the part
heading and the prompt: `aria-labelledby="ph pq"`), so tabbing into the options
reads what is asked. On a tab switch nothing is sent to the status message.
*Replaces rule 6 for choice groups (a rounding instruction above an answer BOX
is visible text and stays referenced) and, in rule 9 round 2, the "Answer
choices" name and "on a part TAB switch the status message reads the new
question".*

**32. The feedback says which answer was chosen.** The options are rebuilt on a
pick, so "checked" is never announced. Start the feedback with hidden text, read
once with the result:

```js
elFb.innerHTML = '<span class="sr-only">You selected ' + choiceName + '.&nbsp;</span><b>Correct.</b> ' + reason;
```

*(QA round 6, 2026-11-20.)* "You selected ..." uses the choice's own name ("Area 0.2119"), and the hidden text ends with `&nbsp;` INSIDE the span, so the words never run together (6.2b #25, #29; 6.5a #73). Chrome drops a plain space beside hidden text, inside or outside the span (NVDA 2026.1.1, 2026-11-30: "You selected Dropouts.Not quite."). Drop a period the choice already ends with. The audit checks this: `r32-join`.

*(2026-11-30 and 2026-12-01, NVDA in Chrome.)* The same joining happens after "Correct.", "Not quite." and "Answer." when the text that follows starts with math or hidden text, inside a heading, and before "Choose another answer." Put `<span class="sr-only">&nbsp;</span>` there too. Text in its own paragraph, list or div is read separately and needs nothing. A hidden verdict after a choice is its own sentence (`<span class="sr-only">&nbsp;Not correct.</span>`), never ", not correct" (Explore 9.5).

**33. The next part unlocks on the correct answer, and the part then locks.**
- A correct answer unlocks the next part at once (not when Next part is
  pressed), and the student hears once: "Part c is now unlocked. 3 parts remain."
  (the count is the parts not yet answered correctly). *(Round 4: read at the
  end of the feedback, not from the status message; rule 52.)*
- Once a part is answered correctly its choices lock: each option gets
  `aria-disabled="true"` (still read, cannot be changed) and `pick()` returns at
  once when the part is solved. In a drill-style CYU, New values for Part x clears the
  part and unlocks them; in a linked CYU a solved part stays locked until Reset
  ("Try this part again" was removed on 2026-10-07; see **Multi-part CYUs** in `hawkes-interactive-html`). Wrong answers never lock: a student can try every option and
  read why each one is wrong until the right one is picked. (Before this, a
  wrong pick after the right one showed "Not quite" beside a tab that said
  "answered correctly".)
- **Explore widgets follow the same rule** (decided 2026-10-09). Every checked
  question or step locks on its correct answer (or Show answer): choices get
  `aria-disabled="true"` and the handler returns once the step is solved; a typed
  answer box turns `readOnly` with `aria-readonly="true"` and its Check button goes.
  Lock with `aria-disabled`, never the native `disabled` attribute, which drops the
  option out of the reading order. Try another, Try another scenario, Start over, New game, Play again or a new round unlocks.
  A phrase picked inside a passage (Explore 1.1, 1.3) that turns into labelled text once
  it is right also counts as locked: it is no longer a control, and it is still read.

```css
#hw-cyu .choice[aria-disabled="true"] { cursor: default; }
#hw-cyu .choice[aria-disabled="true"]:not(.sel) { opacity: .6; }
```

**34. Counts and names are built from the data, never typed.** "All five parts
answered" was "All four" after a fifth part was added. Build the number word
from `parts.length`. The same holds for the table's name: one name everywhere.
The question says "Use the Standard Normal Table to find ...", the button says
"Standard Normal Table", and the table's caption is "Standard Normal Table" with
"Cumulative area to the left of z" under it. *(Round 4: the name is in the
table's caption, not the pop-up's title bar; rule 51.)*

**35. Generated values must fit the words of the question.** A "two tails" part
drew two negative z-values, so its "right tail" held most of the curve. When a
part's wording carries a meaning (tails, below the mean, at least), the
generator enforces it: two tails take one bound below the mean and one above it
(each 0.50 to 2.50 from 0, never the same distance unless the part is about
equal tails). Test the generator over 500 builds before shipping.

**36. The Standard Normal Table pop-up** (and any table pop-up like it):
- one Tab stop: the first value cell is `tabindex="0"`, the rest `-1`; the arrow
  keys move cell to cell, Page Up/Down ten rows, Home/End the row's ends; the
  current value is highlighted (`td:focus{outline:3px solid #1f5fa6;
  outline-offset:-3px; background:#fff3c4}`) and its z row and column headers
  get a `.hl` tint;
- the table is `role="grid"`; the scrolling area is `role="region"` with
  `aria-label="Standard normal table, scrollable"`; *(Round 4: the grid is named
  by its own visible `<caption>`, not `aria-labelledby` the pop-up title and
  subtitle; rule 51.)*
- pop-up `max-width:720px`, cell padding `3px 5px`; vertical scrolling stays.
  *(Round 4: the table fills its area and scrolls sideways only when the screen
  is too narrow; rule 51.)*

**37. Minus signs.** Every negative number a student reads, in a graph label
too, uses the minus sign (U+2212), never a hyphen
(`zs(z).replace('-', '−')`). In MathML the minus is held to its number:
`<mo form="prefix" lspace="0" rspace="0">&#8722;</mo><mn>1.60</mn>`, or
"x = − 1.60" shows a gap. (Extends rule 15.)

**38. A single letter in prose is `<var>`, never MathML.** z, x, μ, σ in
instructions, titles and box labels are `<var>z</var>`, `<var>&#956;</var>`: it
looks the same and is read inside the sentence. MathML is for expressions.

*(QA round 6, 2026-11-20.)* A letter with a mark is a spoken twin: `<span aria-hidden="true">x̄</span><span class="sr-only">x bar</span>`, and "p hat" the same; NVDA read "x̄" as "x" (Technology Instructions).

**39. Number boxes: `step="any"`, their own arrow steps, and no silent fixes.**
- `step="0.1"` with `min="0.0001"` made the browser call σ = 1 and an area of
  0.7357 "invalid entry". Use `step="any"` and handle Up/Down Arrow in script with
  a useful step (0.01 for an area, 0.1 for a mean or standard deviation).
- Exception (2026-10-29): a box whose value has a fixed precision may use that
  precision as its step, when `min` (if any) is a whole number of steps, so
  every value written to that precision is valid and the arrows move by one
  unit of it: a z-score `step="0.01"` with `min="-4"`, an area
  `step="0.0001"` with `min="0"`, a t-value `step="0.001"`, degrees of freedom
  `step="1"`. The browser checks still list these as `r72-step` warnings, to be
  confirmed against this exception. A mean, a standard deviation or anything
  the student types freely stays `step="any"`.
- A value that cannot be used is never changed or replaced in silence (an area
  of 95 became 0.9999; an empty mean was used as 0; σ = 0 was used as 1). Mark
  the box `aria-invalid="true"`, show a message linked to it with
  `aria-describedby` ("Enter an area between 0 and 1, for example 0.95.",
  "Enter a mean.", "Standard deviation must be greater than 0."), keep the
  previous result, and show no value that depends on the bad box.
- Labels match one another: "μ =", "σ =", "Area =".
- An optional box says what it is for, in one line beside it ("Optional: enter
  μ and σ to change z into an x-value (x = μ + zσ).").

**40. A result is read once.** When a status line mirrors the visible result in
words and stays on the page, the visible result line is `aria-hidden="true"`;
otherwise NVDA reads both. A second result that is part of the answer (x beside
z) has the same size, weight and colour as the first: smaller grey text reads as
a side note.

**41. A draggable line is also a keyboard slider.** The plot gets
`role="slider"`, `tabindex="0"`, a visible `:focus-visible` outline,
`aria-label` ("Red line position, z"), `aria-valuemin/max/now`, and an
`aria-valuetext` with what the student needs ("z = 0.63, area 0.7357"); the
figure description moves to `aria-describedby`. Left/Right Arrow move 0.01,
Shift + arrow or Page Up/Down 0.1, Home/End to the ends. Without it the line
moved only with a mouse, and Enter on the "clickable" graphic made it jump.

*(QA round 6, 2026-11-20.)* Every range slider has `aria-valuetext` with its meaning ("p equals 0.30", "z equals 1.28"); the status line after the student stops (rule 47) says only what changed in the figure, never the value again (6.4; 6.5 Part d).

**42. Labels on a plot stay inside it and never collide.** Clamp each label's x
so the whole label fits (leave the axis letter its corner); give the axis room
for the largest value (±3.8 for z up to 3.72); write labels in one format on both
sides ("z = −3.60", "z = 3.60"); when two lines are too close for two labels,
show one ("z = ±0.06"); hide a tick label a value label covers.

**43. Descriptions say what is shown, in plain words.** "...and it is the area
0.9000 that was entered" was wrong when the line was dragged. End with the fact:
"The shaded area is 0.9000." (Extends rule 17.)

**44. The title is read once.** A widget has ONE accessible title: either the
visible `<h3 class="hx-name">` (the skeleton's form, with the label
"Explore the Concept" `aria-hidden`), or a hidden `<h2 class="sr-only">` with
the whole visible title block `aria-hidden`. Never both readable.

**45. Esc closes the Technology Instructions window from anywhere in it.** Esc
pressed inside the Finder (an iframe) never reached the dialog. The Finder posts
`{hwFinder:'close'}` to its parent when Esc is pressed with none of its own
pop-ups open; every widget with the dialog listens and closes it, returning
focus. `assets/tech_instructions_button.html` ships the listener:

```js
window.addEventListener('message', function(e){
  if (!ov.hidden && e.source === frame.contentWindow && e.data && e.data.hwFinder === 'close') close();
});
```

### The Technology Instructions window (Function Finder) the CYU opens

The reviewers tested it inside the CYU, so its rules are recorded here. They are
built into `stat-tools/BEG_Function_Finder.html`; keep them when editing it.

- **The technology buttons are a full tab set** (round 2, issues 3, 16 and 42;
  replaces the toggle-button pattern of round 1, which NVDA and JAWS did not
  switch into focus mode for, so the arrow keys never reached it, and which read
  "not pressed" then "pressed" on every click): `role="tablist"` named
  "Technology", each button `role="tab"` with `aria-selected` and
  `aria-controls`, the instructions list `role="tabpanel"` labelled by the
  selected tab. Only the selected tab is a Tab stop; Left/Right and Home/End
  move; one Tab press from the selected tab goes into its instructions. Never
  `aria-pressed` on a tab.
- **Every dialog makes the page behind it inert and keeps Tab inside.** That
  covers the "Which textbook are you using?" pop-up (focus goes to the first
  textbook; Up/Down also move; after a choice focus goes to the title) and the
  Steps viewer (Esc or Close returns focus to the Steps button). A Tab trap's
  list of stops must include `summary`, or Tab escapes from a "Be aware!"
  heading. Never make the video dialogs inert: they open from inside Steps.
- **A step with no picture has no `<figure>`** (`fig.hidden = !step.img`), or
  NVDA reads an empty figure.
- **A button a tool does not have is not shown** (`visibility:hidden`, which keeps
  the column alignment), never a grey "unavailable" button with no reason.
- **Every step screenshot gets alt text that says what is on it**, checked
  against the picture itself, not the step text.
- **Decorative dashes around method titles** are wrapped in `aria-hidden`.

Round 2 (2026-10-06; issue numbers from the CYU sheet):
- **The Steps viewer:** the hidden step message is cleared once it has been
  announced, or Down Arrow finds a second copy of the step (17). A card with one
  step hides the "Step 1 of 1" counter and the Back and Next buttons (36). The
  video's Pause/Play button has no `aria-pressed`; its label alone says Pause or
  Play (37).
- **A badge never stands alone in a name.** Minitab's "2" is `aria-hidden` and
  the button is named "Steps, 2 versions: Desktop and Web app" (28); a tooltip
  is not read.
- **The title is not repeated** in the compact window: the dark-mode button
  moves into the toolbar (12).
- **Search** has a visible label, "Search operations"; the result count is
  announced once typing stops ("Showing 3 of 120 operations."), and an empty
  result says why and how to widen the search (13).
- **Dark mode** sets `color-scheme: dark`, and the open dropdown lists use the
  dark colours, with a blue highlight and white text on the selected option (10).
- **Captions and pictures:** a caption starts with a short title of what the
  picture shows, then the credit ("TI-84 DISTR menu. Screenshot: Hawkes
  Learning"); a Desmos recording is credited as a screen recording (11).
  *(Round 4: the Hawkes credit is removed; a caption names only what the
  picture shows. See rule 60.)* A
  picture sits on the step whose result it shows, never on the step before (18,
  19, 30).
- **How the steps are marked up:** a single letter is one `<var>`, with no
  MathML and no second spoken copy (23, 32, 39). OK and other on-screen buttons
  are `<kbd class="kbd">` (31). An inequality's letters are italic with real
  subscripts, spoken "q sub 1" (21).
- **How the steps sound:** a menu arrow `›` is hidden and spoken "then" (33). A
  tool's short label keeps its form and is spoken with the full one: "stdev, the
  standard deviation", "Std. Dev., the standard deviation", "SD, the standard
  deviation" (20, 24, 34). A closing bracket right before a colon is hidden, or
  ")" and ":" are read as "sad face" (22). TI-84 command names are spoken letter
  by letter where the letters are an abbreviation: "normal C D F", "binom P D F",
  "inverse norm" (40).
- **Line breaks:** an option stays on one line with its expression ("Left for
  P(X<x)"), and a command such as `normaldist(mean, SD).cdf(lower, upper)` never
  breaks (35).

Round 3 (2026-10-07; issue numbers from the 6.5a CYU sheet):
- **After choosing a technology, Tab lands on the instructions:** the tab panel
  (`#list`) is focusable (`tabindex="0"`, with a focus outline), so the screen
  reader switches to reading the cards (51).
- **Each card title is a heading** (`<h4 class="cname">`, under the page's h3),
  so H jumps card to card; Copy and Steps are `aria-describedby` the card title
  and the row's syntax or menu path, so a bare "Steps" says which operation it
  is for (51).
- **Focus moves before a button is disabled.** On the last step focus goes to
  Back BEFORE Next is disabled (and to Next before Back on the first step), or
  NVDA says "Next, button, unavailable" in the middle of the step (46).
- **Dark mode:** a brand colour too close to the dark chips is replaced there
  (TI-84's grey becomes `#c8ccd2` with dark text on the selected chip and the
  row label) (47); every button sets its own text colour (Pause and Enlarge were
  white on white) (52).
- **Nothing looks focused when it is not.** The Textbook dropdown has a thin
  border like the other dropdowns; its focus ring is a separate 3 px outline (50).
- **Esc** with none of the Finder's own pop-ups open asks the host to close its
  dialog (rule 45).
- **A choice set on a merged card is named by what it chooses** (`reglab`:
  "Which tail for Chi-Square Probability").

*(QA round 6, 2026-11-20.)* When focus leaves the technology tab list, the Tab stop returns to the selected tab; the four dropdowns have visible labels like Search, and Chapter follows the chosen Section.

## ACCESSIBILITY — further findings (2026-10-07, BINDING)

From the same chapter 6 test sheets, findings fixed in a widget that no earlier rule covered.

**46. A result waits for the button state.** When a toggle button (one with
`aria-pressed`) changes a result, announce the result about half a second after
the press, so the screen reader says "pressed" first and then the result.
Announcing straight away made NVDA read the result before the button's new
state: "Between, toggle button, not pressed ... Area equals 0.7357 ... pressed".
*(Interactive 6.4, issue 8.)*

**47. An explorer says what changed, once, after the student stops.** In an
explorer (a widget where the student changes values and watches the figure
respond; see **Widget types and figures** in `hawkes-interactive-html`), each
change is announced in the status message:
- once, after typing or dragging stops (about half a second), never on every
  keystroke or slider step;
- in one short line: the value that changed, and what a sighted student would see
  change in the figure, including how it compares where comparing is the point:
  "Curve 2: mean 10, standard deviation 3. It is centred 5 to the right of curve
  1, and wider and flatter.";
- never the full figure description. That stays on the figure and is heard when
  the student reaches it (rule 3).
*(Interactive 6.1, decided 2026-10-07. Extends rule 3.)*

**48. Nothing moves on its own for more than five seconds.** A button that pulses
to draw attention (the Technology Instructions and Standard Normal Table buttons)
pulses twice when the widget opens, under five seconds in all, then stops; under
`prefers-reduced-motion` it does not pulse at all. An endless pulse beside the
question fails WCAG 2.2.2 (moving content must stop or be pausable) and distracts
students with attention difficulties.

```css
#hw-cyu .ti-btn{ animation: tiPulse 2.4s ease-in-out 2;  /* 2 x 2.4 s = 4.8 s, under the 5 s limit */ }
@media (prefers-reduced-motion: reduce){ #hw-cyu .ti-btn{ animation:none; } }
```
*(CYU 6.2b and 6.5a pulsed forever; decided 2026-10-07.)*

*(QA round 6, 2026-11-20.)* A recording never autoplays or loops, with or without reduced motion; it starts paused with Play, as the OT recordings do (Technology Instructions, Desmos). Rule 60 follows this.

**49. Displayed math is read in order, fits a phone, and is easy to find when
magnified.** (Decided Oct 2026; layout in **Displayed math** in
`hawkes-interactive-html`.)
- **Each line has its own spoken twin**, next to it, so a worked solution is read
  step by step in the order it is shown.
- **A line that begins with "=" is spoken "equals ...".** Confirm this in the
  spoken twin. If the `M` builder does not voice a leading equals sign, report it;
  never patch the builder's output by hand.
- **Never align steps with a table a screen reader can reach.** If alignment uses
  `<mtable>`, it lives only inside the `aria-hidden` visual MathML; otherwise a
  screen reader announces "table, 3 rows".
- **Check names and descriptions built from displayed math.** A prompt that names
  a choice group (rule 31) and feedback that describes a wrong box (rule 24) are
  read as one string, with the spoken twins joined together. Start and end every
  displayed line with a hidden `<span class="sr-only">&nbsp;</span>`, in the
  helper that builds the line (never by editing the builder's output): Chrome
  drops a plain space between lines (10.4a was read "0.283422z equals",
  2026-11-30; the audit checks this: `r49-join`), and check the name or description in the rendered accessibility tree,
  never the source, so that no two words run together ("sigmaequals").
- **No sideways scrolling at 320 px (WCAG 1.4.10).** Breaking at each equals sign
  is how a long chain fits. Never wrap displayed math in a scrolling box: a
  scrollable area has to be a Tab stop, which adds a stop to every feedback panel.
  If one step alone is too wide at 320 px, rewrite or split it, and flag it.
- **Left-aligned, never centred.** A screen-magnifier user follows the left edge;
  centred lines are lost off-screen at high zoom.
- **Check at 320 px wide and at 200% zoom** before delivering. 320 px is the
  width WCAG measures reflow at; a step that fits at 380 px can still overflow
  at 320 px.

*Changes rule 15, round 2: "an expression never breaks across two lines" now
means a single step never breaks. A multi-step chain is split between steps, one
step per line, as above.*

## ACCESSIBILITY — the chapter 6 review, round 4 (2026-10-13, BINDING)

The reviewers re-tested CYU 6.2b, CYU 6.5a, the Technology Instructions window,
`Interactive_6.5_How_n_and_p_Shape_a_Binomial_Distribution` (then `Interactive_6.5_Simulating_a_Binomial`) and `Interactive_6.4_Inverse_Normal_Explorer_Find_z_from_an_Area` (then `Interactive_6.4_Inverse_Normal`)
(sheet: `BEG4_Ch6_Interactives_Accessibility_Test_4.xlsx`). The fixes are in
beg-evaluation 054e1076, b3b40eae, e720c3c5 and 6b17ca17 to e3ff1f64; the
visible ones were decided by Hala on 2026-10-13. Where a rule here replaces part
of an older rule, both say so. Build every widget this way.

**50. In an Explore widget, when the PART changes, focus goes to the newly
selected tab.** *(Replaced by rule 62, round 5: focus now goes into the part's
content. The notes below on rebuilt tabs still apply.)* Next part, Back to the part before, and choosing a tab (click or
Enter) all move focus to the new tab, so NVDA says "Part b, Move p, tab, selected, 2 of 4" and the
student knows the part changed. Down Arrow then reads the heading, the set-up and
the first control; Tab goes to the first control.
- The status message stays empty on a part change: the tab already says the
  part's name, and a message with it was read twice. (Rule 9's "Part b of 3."
  on Next part does not apply here.)
- **Rebuilt tabs drop focus.** A render that rebuilds the tab buttons
  (`innerHTML = ''`) removes the tab that was clicked, and focus falls to the
  page. Focus the selected tab again after the rebuild, and keep focus on a tab
  that had it whenever the tabs are rebuilt later:
  ```js
  var had = document.activeElement && /^hx-tab\d+$/.test(document.activeElement.id || '')
            ? document.activeElement.id : null;
  elTabs.innerHTML = '';
  /* ... build the tab buttons ... */
  if (had && document.getElementById(had)) document.getElementById(had).focus();
  ```
- Back on Part a still goes to the Objective cover and focuses its heading
  (`tabindex="-1"` on the heading, never the whole cover). Reset part stays on
  the same tab and focuses the part's heading.
*Replaces rule 11 for part changes in Explore widgets. A CYU's Next part still
focuses the part heading (rule 11); a CYU tab chosen by click or Enter already
keeps focus on the tab. Applied to every multi-part
Explore widget on 2026-10-13 (e720c3c5).*

**51. A table pop-up: the table names itself once and fills its area.** The
standard for every reference table (Standard Normal, t, chi-square, critical
z-values, minimum sample size):
- A real, visible `<caption>` inside the table: the name in bold, then one line
  on how to read it. No heading above the table and no hidden caption repeating
  the name.
  ```html
  <caption class="ztcap"><span class="zt-name">Standard Normal Table</span><span class="sr-only">. </span>Cumulative area to the left of <var>z</var></caption>
  ```
- The title bar shows no text for the table panel; the dialog is named with
  `aria-label`, set for each panel when it opens (`title.textContent =
  isTable ? '' : p.title; modal.setAttribute('aria-label', p.title);`). A
  pop-up with two tables keeps the pair's name in the bar ("Minimum Sample Size
  Tables"), and each table captions itself.
- The grid is named by its caption; no `aria-labelledby` pointing at the bar.
- The table fills its area: `table.zt{width:100%}`, `.ztwrap{min-width:0;
  overflow:auto}`, so there is no blank strip after the last column, and a
  screen too narrow for the table scrolls sideways, never cuts a digit off. A
  table of about three columns also takes `table-layout:fixed`, so one long
  heading does not take half the width.
- Two header rows (the t table's one-tail and two-tail rows): pin the whole
  `thead` (`thead{position:sticky; top:0; z-index:2}`), never each `th` at
  `top:0`, or the second row slides over the first once the table scrolls. Add
  `scroll-padding-top` (56px for two rows) on the scroll area, so a cell
  reached with the arrow keys stops below the headers.
*Replaces, in rule 36, "aria-labelledby the pop-up title and the subtitle" and
"fits without a sideways scrollbar", and in rule 34, "the pop-up title is
Standard Normal Table". Rule 36's keyboard and highlight rules stand.*

*(QA round 6, 2026-11-20.)* The table is named ONCE, by its caption. The scroll area has no role or aria-label of its own; the table is already one Tab stop (rule 36). This wins over any older wording in rule 36 (6.2b #23: name read three times).

**52. In a CYU, the progress line is read at the end of the feedback.** Nothing
is sent to the status message when an answer is picked, so nothing can be read
before the result. The progress line ("Part c is now unlocked. 3 parts remain.",
and on the last part "Both parts answered." in a two-part CYU or "All five parts
answered. Datum is free. Great job!" with more; corpus since beg-evaluation
66866c58f) goes at the
end of the feedback as hidden text, added before the feedback takes focus:
```js
elFb.insertAdjacentHTML('beforeend', '<span class="sr-only">&nbsp;' + progress + '</span>');
elLive.textContent = '';
elFb.focus();
```
The line goes before the closing note when there is one: use `hwProgInFb(elFb, progress)` from `assets/round5_helpers.js`, after render() and before focus moves (2026-11-30).
The visible completion note under the feedback is read once, from the page.
*Replaces, for CYUs, "the status region carries ... Part b is now unlocked" in
rule 9 and "the status message says once" in rule 33.*

**53. A wrong answer says what to do next; a near miss opens with "Almost."**
- Every wrong-answer feedback in a choice question ends with a visible line,
  read with the feedback: "Choose another answer." ("Choose another graph." when
  the choices are graphs or pictures). Leave it off when the feedback already
  says to try again. The choices stay active until the correct one is picked
  (rule 33).
- The near-miss opener is **"Almost."**, never "Close.": "Close." read like the
  pop-up's Close button. (The opener list is in `hawkes-interactive-html`,
  **Question integrity** rule 3.)
*Applied to 51 choice CYUs and 24 openers on 2026-10-13 (b3b40eae).*

**54. Focus moves first; the message follows.** When one action both moves
focus and sends a status message (a run that opens answer boxes, Reset, a new
step), move focus first and set the message about 150 ms later. Set the other
way round, the focus move cut the message off.
```js
target.focus();
setTimeout(function(){ elLive.textContent = msg; }, 150);
```
*(Extends rule 5, which already sets the message last.)*

*(QA round 6, 2026-11-20.)* When a run opens a step with an answer box, focus goes to the step's instruction (`tabindex="-1"`), not the empty box; the student Tabs to the box, which is described by its step text (rule 24; 6.5 #44, reopened).

**55. A run's message ends with one short line about the graph.** "Run
complete. 551 experiments. Most fall between 1 and 4; the tallest bars are at 2
and 3." Build it from the same counts as the bars (rule 27's wording, short),
never the full description, and never the shape when a part asks about the
shape. *(Extends rule 3's one-line message.)*

**56. A control that changes the figure lets its own state be read first, and
the figure follows its control.**
- A checkbox such as Show normal curve redraws the graph just after the change
  (about 120 ms), so the screen reader says "checked" before anything else.
- The curve is drawn only while its checkbox is on screen; Reset part also
  unchecks it.
- The graph's Reset is disabled whenever the graph is empty (the start of a part,
  just after Reset) and enabled after the next run. After Reset, focus moves to
  the first Run button and the status message says "Graph cleared." *(Extends
  rule 13.)*
- A Run button whose step is finished stays on screen, greyed and disabled, in
  every part (rule 13).

**57. A wrong typed answer is stated like a right one, with the student's
values.** "Not yet: np = 2.5 is correct, but n(1 − p) = 3 is not." then the
hint. The wrong box stays marked invalid and linked to this message (rule 24).

**58. Number boxes have limits where the figure still reads.** Choose limits
from the figure: outside them, axis labels run together or all read the same
(Interactive 6.4: a mean from −100,000 to 100,000, a standard deviation from
0.01 to 100,000). Put the limits on the box (`min`, `max`), and when a value is
outside them do not use it: mark the box invalid with a message that names the
allowed range ("Enter a mean between −100,000 and 100,000.", "Enter a standard
deviation of at least 0.01.", "Enter a standard deviation no greater than
100,000."), and keep the last result (rule 39).
*(QA checklist, 2026-10-29: the 6.4 limits above were approved on 2026-10-13.
On a new widget, propose limits from the figure and have them confirmed before
shipping; never pick them yourself. See rule 65.)*

**59. The type tag is a label, and it is read as its own sentence.** The
Explore type (Discover, Play, Practice, Think Statistically, Calculate) is a
small square-cornered label in white capitals on a darker band, never a white
rounded pill, which looked like a button. The visible tag is `aria-hidden`; the
hidden page heading ends with it as a sentence: "Explore the Concept: How n and
p Shape a Binomial Distribution. Activity type: Discover." (Look in
`hawkes-interactive-html`, **Type tag**. Extends rule 44.)

*(QA round 6, 2026-11-20.)* A badge that is not a control ("Steps" on a Finder card) is not styled like a button (rule 68).

**60. The Technology Instructions window, round 4** (built into
`stat-tools/BEG_Function_Finder.html`):
- **The Steps button is outlined** like Copy (blue border, blue text), never
  filled, so it does not look like the selected technology; the same in dark
  mode.
- **The step text and its screenshot are one Tab stop**: a group
  (`role="group"`, `tabindex="0"`, a focus outline) labelled by the step counter
  and described by the step text, so NVDA reads "Step 2 of 6, grouping" and the
  step, and the arrow keys and Page Down scroll a tall screenshot.
- **TI-84 screenshot descriptions follow the screen line by line**, top to
  bottom, and name the highlighted item: "TI-84 normal C D F entry screen, line
  by line: normal C D F, highlighted. lower: negative 1 E 99. upper: 0.84. mu: 0.
  sigma: 1. Paste." Write each one from its own screenshot.
- **Every TI-84 formula on a card has a spoken version** ("normal C D F, open
  parenthesis, lower, comma, upper, ..."); the card looks the same and Copy
  copies the formula as shown.
- **With reduced motion on, a recording has no native player controls** (they
  took every Tab press); Play starts it and "Enlarge, with controls" opens it
  with full controls.
- **A caption names only what the picture shows** ("Rguroo Continuous
  Distributions Calculator", "Desmos screen recording"); no Hawkes credit.
  Pictures from a vendor's site (Minitab Web app) keep their source and date.
  *Replaces the credit in round 2's **Captions and pictures**.*
- **Every screenshot is served with the Finder** (`img/www2/...`), never from
  www2.hawkeslearning.com, so nothing depends on the external site and Chrome
  asks for no local network access.

*(QA round 6, 2026-11-20.)* Every tool's formula on a card has a spoken version, not only TI-84 (Excel, Desmos, R); maths inside step text (√(np(1−p)), P(X ≤ x)) has one too; card menu paths use › spoken "then" (">" was read "greater"); each caption is different (TI-84 steps 3 to 5 and Excel steps 2 to 4 repeated); every version of a Steps card has its screenshots (Minitab Desktop had none); on open, the Steps viewer focuses the step group (6.5a #60, #68, #74, #80).

## ACCESSIBILITY — round 5, systematic issues (2026-10-23, BINDING)

**61. A typed box has ONE name, from ONE label, and no autocomplete.**
- Tie the label to the box with `for`/`id`: `<label for="c2mu"><span
  class="sr-only">Curve 2 mean </span><var>&#956;</var></label><input id="c2mu"
  ...>`. Never wrap the box inside its label together with hidden text: NVDA
  read "Curve 2 mean μ Curve 2 mean μ" in Explore 6.1.
- Never a visible label AND an `aria-label` on the same box. When the box needs
  a spoken name that differs from what is shown, the visible label gets
  `aria-hidden="true"` (Explore 4.4).
- Every typed box (`type="text"` or `"number"`, in the HTML or built in script)
  carries `autocomplete="off"`, or the screen reader adds "has auto complete".
  "Spin button" and "editable" are how a number box is announced and stay
  (rule 39 keeps `type="number"` for its arrow steps).

**62. When the PART changes, focus goes into the part's content** (replaces
rule 50). The round 5 sheet: "the active panel content is not read after
selecting a part". Next part, Back to the part before, and choosing a tab
(click or Enter) all move focus into the part:
- to its heading when the part has one that names it (Explore 1.3, 6.5
  Simulating a Binomial; rule 11), and nothing is announced;
- otherwise to the What you found box when the part is finished, or else to the
  current step, and the status message then says only the part's name, once:
  "Part b, Change σ." The shared `hwEnterPart(tab)` helper at the end of the
  widget does this (Explore 2.3 to 8.5).
- Never focus the whole panel (rule 11). Arrow keys on the tab row still only
  move between tabs.
- **CYUs too:** choosing a part's tab (click, Enter or Space) moves focus to
  the part's question, or its heading where it has one, exactly where Next
  part sends it (the shared `cyuEnterPart()` helper). Nothing is announced
  (rule 31 stands). Replaces "the tab keeps focus" in rules 9 and 31.

*(QA round 6, 2026-11-20.)* After focus moves from a tab into the part, check with NVDA that it is back in browse mode, so Down Arrow reads on: focus the heading, never the answer group (6.2b #26).

**63. An earlier part's answer is read with the next part's question.** A
"From Part a: ..." line goes INSIDE the question element, as
`<span class="carry">` on its own line (`.prompt .carry{display:block}`), ending
with `<span class="sr-only">&nbsp;</span>` inside it, or Chrome joins it to
"Part b." (9.3a and 11.6a, NVDA 2026-12-01; audit `r32-join`), never
as a separate paragraph above it: focus goes to the question when the part
opens, so a line above it was skipped (CYU 6.2a, round 5). CYU 2.2b and 8.1b
are the references.

**64. The solution and the closing message are one group.** In a multi-part
CYU, once every part is answered, the closing line ("Select any tab to ...,
or select Reset to start over with new values.") goes INSIDE the last part's
feedback box, under the solution and after the hidden progress line, never as
a separate paragraph below it (round 5, 6.2b). The shared `hwNoteInFb(show)`
helper does this; it is defined BEFORE the widget's own script, because
render() calls it on load. Do not give the feedback box a group role or a
name: NVDA would then read only the name on focus and skip the solution
(rule 9).

## ACCESSIBILITY — the QA checklist (2026-10-29, BINDING)

QA's *Accessibility and Functional Requirements for Interactive Learning
Screens* (October 2026, written from the Chapter 6 testing) is the checklist
QA tests every CYU, Explore and Other Technologies screen against. Most of it is
already a rule above; this table shows where each section lives. Rules 65 to 78
are what the checklist adds. Other Technologies widgets follow this section too,
alongside their own skill.

| Checklist section | Rules |
|---|---|
| 1 Keyboard accessibility | 4, 7, 8, 29, 41, 45 |
| 2 Tab order | 13, 29, 36, 67 |
| 3 Focus management | **Focus must land**, 11, 54, 62, 66 |
| 4 Buttons, toggles, control names | 10, 13, 30, 46, 68, 83, 85 |
| 5 Tabs, options, part navigation | 29, 30, 33, 62, 68; FF tabs under rule 45 |
| 6 Announcements, dynamic content | 3, 9, 21, 47, 52, 54, 69, 84, 86, 87 |
| 7 Graphs and sliders | 3, 27, 41, 42, 47, 55, 56, 70 |
| 8 Images, SVGs, alt text | 3, 60; FF alt text and empty figures under rule 45 |
| 9 Tables | 36, 51, 71 |
| 10 MathML and symbols | 15, 37, 38, 49 |
| 11 Inputs and validation | 24, 25, 39, 57, 58, 72 |
| 12 Dialogs and enlarged views | 8, 45; FF dialogs under rule 45 |
| 13 Run, Reset, state | 13, 14, 23, 33, 56, 73, 79, 80 |
| 14 Layout, zoom, contrast | **Contrast**, 19, 49, 74 |
| 15 Content and wording | 16, 17, 26, 34, 43, 75, 81, 82 |
| 16 Decisions needing confirmation | 65 |
| 17 Reuse and regressions | 76 |
| Rules that pull against each other | **Rule conflicts** (after rule 87) |
| Definition of done, required output | 77, 78 |

**65. Never invent an instructional decision: ask first.** These need an
approved answer before they are built, and are never chosen to make a build
go through:
- the purpose and valid range of each input (μ, σ, z, x, area, n, p);
- whether a calculation uses rounded or unrounded values, and the formula and
  rounding of each displayed result;
- when a control appears (Show normal curve), and how sliders and graph
  controls behave;
- what each Reset clears (rule 73), whether a finished Run button is greyed or
  hidden, whether a retry such as "Try this part again" is offered;
- how state behaves when a student moves between parts;
- whether choosing an option acts at once or needs a separate button.

When the spec is silent, write down the observed behaviour, why the expected
behaviour is unclear, and the decision needed and from whom (Hala for design,
the subject-matter expert for the maths), then ask and wait. Meanwhile fix
confirmed defects without changing unrelated behaviour. Record the decision in
this skill or in `hawkes-interactive-html`, dated, so the next screen reuses it.
An assumption is not an approved requirement.

*(QA round 6, 2026-11-20.)* Decided by Hala (SME), 2026-11-20: (a) after "all parts complete" an Explore widget stays in free exploration: Run, sliders and Clear graph stay usable, with no more guided steps or step messages (6.5 #58); (b) the graph-only "Clear graph" is hidden while guided Run steps are in progress and shown only in free exploration (rule 79); (c) number-box limits stay as rule 58 says, set for each widget where the figure still reads, with a message naming the range; (d) axis range as rule 70 says.

*(QA round 6, 2026-11-20.)* Decided by Hala, 2026-11-20, for the Technology Instructions window (Function Finder): (e) opened from a CYU (compact=1) it follows the CYU's theme, which is light; the sun button still switches, and a choice made there is not saved for the next CYU; (f) its step examples keep their own numbers and do not take the CYU's values: the Finder is shared by every example and chapter (6.5a Technology Instructions item 20, closed as by design); (g) the option chips on a Finder card (A value x or z, A sample mean, ...) select at once on an arrow key, the standard radio pattern: nothing is graded, so no commit step is needed. Rule 7's move-then-commit stays for CYU answer choices, where a selection is graded.

**66. Write the focus map before building.** A short table, one row per action
that changes the screen (Start, Next part, Back, choosing a tab, Run, Reset part,
the graph's Reset, New values, Check, opening and closing each dialog): where
focus lands and what the status message says. Build from it, test against it,
and put it in the handoff summary (rule 78). Nothing takes focus and nothing is
announced when the page first loads (round 2), unless the requirements say so.

**67. Every Tab stop earns its place.**
- No positive `tabindex` anywhere; the DOM order is the visual order.
- Hidden, decorative and disabled controls never take focus: nothing focusable
  inside `hidden`, `display:none` or `aria-hidden="true"`.
- A grouped control (a tab row, a choice list, a table grid, a slider) is one
  Tab stop, with arrow keys inside it (rules 7, 29, 36, 41).
- Content the student must examine, such as a screenshot or a tall step, is
  reachable (rule 60's step group).

**68. Tabs switch content; toggles change a setting.** Use `role="tablist"` /
`tab` / `tabpanel` only where the choice switches a panel of content (parts, the
Finder's technologies; rules 29 and 30). Mutually exclusive settings (Left,
Between, Right) are buttons with `aria-pressed`, or native radios; an on/off
setting is a native checkbox (Show normal curve). Never `aria-pressed` on a tab.
The same kind of control uses the same pattern on every screen. Name a control
by what it does: "Clear graph", not "Reset", when only the graph clears. Never
style plain text to look like a button. Native `<button>` and `<input>` come
before ARIA roles.

**69. One status region, and each message is heard once.** A widget has one
`role="status"` region for non-urgent messages. A validation error the student
must fix now may use `role="alert"`; a message goes to one of the two, never
both. Check with NVDA Speech Viewer after Run, Reset, an input change, a part
change and a graph update: each message is heard once, complete, not cut off
(rule 54), and true to the current state (counts, steps, results).

*(2026-11-30, NVDA in Chrome.)* Clear a passing message about 3 seconds after setting it, or a student reading down the page meets it again (Explore 1.5). Leave text that mirrors a visible result (rule 40). The 3 seconds is not confirmed with a real voice: nobody has yet listened to check that a long message is not cut off.

*(2026-12-03, NVDA 2026.1.1 in Chrome, CYU 7.1a.)* A 50-word Reset message was queued whole, nothing was spoken when it was cleared 3 s later, and reading down no longer met it; without the clear it was read again. (Silent voice: the log shows what NVDA queued, so a real-voice cut-off is still not literally heard.) Every BEG4 CYU and Explore now carries the shared `@hw-live-clear` script before `</body>`: a MutationObserver on each hidden status region clears its text 3 s after it last changed. A new widget copies that script; the audit's `r69-clear` check fails a widget without it. No hidden status region in BEG4 is the only spoken copy of a visible result (hidden slider readouts are spoken by the slider's `aria-valuetext`); a widget that ever needs one leaves that region out of the script, so rule 40 still holds.

**70. Every graph has a written spec before it is built.** For each graph, write
down: the controls and parameters that change it; their valid values and step
sizes; how the graph responds; what a screen reader gets (the name, the
description, the one-line change message; rules 3, 27, 47, 55); and the keyboard
interaction (rule 41). A missing value is a rule 65 question. Keep the graph the
same size across comparable modes and parts. Test each mode at the minimum, the
maximum and two closely spaced values, by keyboard and with NVDA (rule 42).

*(QA round 6, 2026-11-20.)* Axis range (decided by Hala, 2026-11-20): for a binomial with n of 20 or less, the x-axis runs from 0 to n with every value labelled, never cut short (6.5 Part d stopped at 14); with μ = 0 and σ = 1 the z-axis is labelled −3 to 3 (6.4 retest R4).

**71. A data table is a real table.** `<table>` with `<th scope="col">` and
`<th scope="row">`, and a visible `<caption>` where the table has a name (rule
51); never a grid of `<div>`s that looks like a table and loses its headers. Test
with NVDA's table keys (Ctrl+Alt+arrows): each cell is read with its headers. Use
one name for a table everywhere (rule 34). Aligned maths (rule 49) is not a data
table.

**72. Every number box is tested with the same cases:** empty, 0, a negative, a
decimal, a very small value (0.0001), a very large value, and pasted
non-numeric text. For each: nothing is changed in silence, a clear message is
linked to the box, `aria-invalid` is set and then cleared once it is fixed, the
previous valid result stays, nothing is computed from the bad value, and a valid
value never shows an "invalid" message. Rules 24, 25, 39 and 58.

*(QA round 6, 2026-11-20.)* Each box has its own message line; two boxes never share one, and every box's error can show at the same time (6.4 #4).

**73. Each Reset has a named scope, and state never leaks between parts.**
Write down what each Reset control clears (the whole part, or only the graph:
rule 56) and get it confirmed (rule 65); the control's name says it. After any
reset, the answers, graph, step list, options, checkboxes and counters agree. A
setting does not carry into another part unless the design says so. A finished
Run behaves the same way in every comparable part (rule 56). Test this sequence:
finish every part, Run and Reset in each, go back to earlier parts, change
settings, and repeat the activity.

**74. Every screen works at 320 px, at 200% zoom, and in dark mode.** Rule 49's
reflow check covers the whole widget, not only displayed maths: no clipped
controls, labels, slider values or focus rings, no overlap, and no page jump
when the mode changes. The contrast floors under **Contrast** hold in dark mode
too. Colour is never the only signal: a right or wrong mark has a word, and a
curve's colour has a label.

*(QA round 6, 2026-11-20.)* Graph text stays at least 12 px at 320 px (SVG viewBox labels shrank to about 8 px); the Finder's Steps viewer fits its screenshot with one scroll area (6.5a #64).

**75. Words agree everywhere.** The same term for the same thing in visible
text, accessible names and status messages; percentages with no space ("95%");
an abbreviation spelled out in spoken text where it would be unclear. Proofread
instructions, labels, buttons, feedback, captions and descriptions. Do not change
maths or instructional content without review (rule 65).

*(QA round 6, 2026-11-20.)* One notation per quantity in every tool: the symbols the tool prompts (TI-84 `normalcdf(lower, upper, μ, σ)`, not `mean, SD`); one number format (the same decimals for x and z; no space before %; 6.4 retest R5).

**76. Fix once, everywhere, and retest the latest build.**
- Reuse the shared, tested pieces (the skeleton, `assets/round5_helpers.js`,
  `assets/tech_instructions_button.html`); never write a second version.
- A confirmed fix goes into every affected file in the same pass. The audit
  lists them.
- Changing shared code: list the screens it reaches and retest them.
- Test the latest build, never assume an earlier fix is still there. The round 5
  rebuilds brought rule 9's double reading back into 8 widgets.
- Keep the change to the fix; nothing unrelated.

**77. Definition of done.** A screen is not done because its code exists or an
issue is marked fixed. Before handoff, confirm:
- the approved functional requirements are implemented;
- every control works by keyboard, and Tab order and focus follow the focus map;
- announcements are correct, complete and not repeated;
- inputs and error messages behave as in rule 72;
- graphs, images, SVGs, tables and maths are accessible;
- Run, Reset, navigation and part state follow the approved design;
- the layout works at 320 px and at 200% zoom, with contrast and dark mode checked;
- the content and terms are consistent;
- the screen was retested after the latest change;
- open design questions are written down and assigned.

The audit and the jsdom and browser suites (**Verify before delivering**) do not
replace keyboard and screen-reader testing: they cannot judge focus behaviour,
maths speech, live announcements or the learning flow. Claude cannot run NVDA,
so whatever was not tested by hand is reported as **not verified**, never as
passed.

*(QA round 6, 2026-11-20.)* Also: NVDA is tested in Firefox AND Chrome, with a Speech Viewer log for each speech finding; a "Partially fixed" or "Reopened" finding blocks release; the abuse paths are tested (a button pressed twice, Reset in the middle of a step, acting after completion). A number at the end of a sentence is checked by ear: "z = 2.18." was read "2 point 1 eh" (6.2b #27); recheck with another voice and with JAWS before changing anything, and if it is the voice, a hidden pause in the spoken twin fixes it.

**78. The handoff summary.** Every build or fix ends with a short summary:
- files and components changed;
- the accessibility and functional checks run;
- the issues fixed;
- the tests run and their results (audit, suites, browser checks);
- the focus map (rule 66);
- the checklist items that still fail or were not verified;
- the design or maths questions waiting on a decision (rule 65);
- the related screens that need a regression test.

## ACCESSIBILITY — QA retest findings, round 6 (2026-11-20, BINDING)

QA retested all five chapter 6 screens on the 11/09 build (CYU 6.2b, CYU 6.5a and its Technology Instructions window, OT 6.2.10a, Interactive 6.4, Interactive 6.5). Each rule below comes from a defect that rules 1 to 78 did not cover. Added by Hala from QA's proposals v2.

**79. Guided steps count their own runs; the graph's Clear graph never breaks them.** In Interactive 6.5 Parts a and b, step 2 was complete at `total >= 51` and step 3 at `total >= 551`. The graph's clear set the total back to 0 without touching the steps, so after a clear, Run 50 gave only 50, the step stayed open, and Run 50 could be pressed again and again; the steps and the graph no longer agreed (6.5 #50).

- Each guided step records what was run in that step, and its gate reads that record:

```js
stepRuns[stepIdx] = (stepRuns[stepIdx] || 0) + m;   // in add(m) and runOne()
gates: [ function(){ return stepRuns[0] >= 1; }, function(){ return stepRuns[1] >= 50; }, ... ]
```

- The graph-only clear ("Clear graph", rule 68) is hidden while guided Run steps are in progress and shown only in free exploration, including after all parts are complete (Hala, 2026-11-20; rules 13, 65, 73).
- While the graph is empty, Show normal curve and the dashed mean line are hidden (6.5 #51; rule 56).

**80. A Run button cannot be pressed again while its run is animating.** Disable every Run button when one is pressed, and enable them again when the batch has finished drawing; move focus as rule 13 says. Extra presses queued extra batches, so the count jumped and the result was announced late (6.5 Part d).

**81. The text says what the screen checks and does.** A step, a note or a closing line never promises something the screen does not do:

- if a step says "run 50, then 500", the gate requires that order; otherwise the step says "run 50 or 500" (6.5 #57);
- the closing note does not say "practice that part again" when the parts are locked (rule 33); it says "review", or the tab unlocks the part (6.5a #63).

This takes rule 75 from words to behaviour.

**82. Calculator keys are shown as keys.** A negative number on a TI-84 uses the (−) key; the subtraction key gives ERROR: SYNTAX. Show it as a key and say it: `(−)1E99`, "Use the (−) key, not the minus key. Type E with 2nd then , (EE)." (Technology Instructions, TI-84 step 4 showed `-1E99`.) Typed spreadsheet and R code keep the character a student types (`1-p`); rules 15 and 37 apply to displayed maths.

**83. Copy keeps focus and says it worked.** After Copy, focus stays on the Copy button and the status message says "Copied to clipboard.", cleared after 3 seconds (rule 69). Use `navigator.clipboard.writeText()`; if a hidden textarea fallback is needed, return focus to the button afterwards. In the Function Finder, focus fell to the page after Copy and nothing was announced. (The OT widgets already do this, OT #18 and #28.)

**84. A tab change says what changed.** Choosing a technology announces it ("Excel selected."), not the result count. "Showing 1 of 67 operations." was announced on every tool change; the count is announced only for search results.

**85. Links and buttons say when they open something new.** A link with `target="_blank"` ends with hidden text: `<span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span>`; NVDA read "↗" as "north east arrow" (rule 10). A button that opens a dialog (Technology Instructions, Steps, Standard Normal Table) has `aria-haspopup="dialog"`.

**86. A window that loads says so.** The Technology Instructions window stayed blank for 5 to 7 seconds while about 2.7 MB loaded (6.5a #81). Show "Loading instructions…" in the window (in the status region, rule 69), and move focus as rule 8 says once it is ready.

**87. An operator is spoken once, in words.** A spoken twin says "times", never "asterisk times" (6.5a #15); "sqrt" is spoken "the square root of", never as one word (6.5a #69, #75: 44 steps).

### Rule conflicts (check before every fix)

Several reopened or new issues came from one rule meeting another. Each line says which rule wins, so a fix for one issue does not create a new one.

| Rules | Side effect seen | Issue | Resolution |
|---|---|---|---|
| 36 vs 51 | Table name read three times; "Table.Cumulative" run together | 6.2b #23 | 51 wins: the caption is the only name; the scroll area has no role or label. |
| 50 → 62 | After choosing a part tab, reading jumps to the answers and Down Arrow stops | 6.2b #26 | 62 wins: focus the part heading (`tabindex="-1"`), never the answer group. |
| 6, 9 (round 2) → 31 | Question read three times; hidden instruction for screen readers only | 6.5a #44, #48; 6.2b #1 | 31 wins for choice groups. The older wording in 6 and 9 round 2 is superseded and is not rebuilt. |
| 9 vs 52 (with 32, 49) | "You selected 0.2454.Not quite." words run together | 6.2b #25; 6.5a #73 | 52 for CYUs, 9 for Explore widgets; the space is `&nbsp;` INSIDE the hidden span (Chrome drops a plain one, 2026-11-30). |
| 54 + 24 | The empty np box is read before its instruction | 6.5 #44 | Focus the step instruction; describe the box by its step text at all times. |
| 13, 23, 56, 73 vs 79 | Graph clear during guided steps lets Run repeat; curve and mean line on an empty graph | 6.5 #50, #51 | Rule 79. |
| 40, 46, 9 (round 2), 69 | Result read twice; status message filled on load; result before "pressed" | 6.4 #6, #8 | Status message empty on load, cleared after it is read, set 0.5 s after the toggle; visible result line `aria-hidden`. Test the three together. |
| 41 vs 47 | The value read twice | 6.4; 6.5 Part d | `aria-valuetext` gives the value; the line after stopping says only what changed. |
| 15, 37 vs Finder round 2 vs 82 | Excel `1-p` is right as typed; TI-84 `-1E99` hides the (−) key | Technology Instructions | Displayed maths uses −; typed code keeps `-`; TI-84 negatives show (−). A hyphen check skips `<code>`. |
| 48 vs 60 | Desmos recording autoplays and loops without reduced motion | Technology Instructions | 48 wins: never autoplay. |
| 33 vs 64 | Closing note promises practice; the tab shows a locked part | 6.5a #63 | Rule 81. |
| 1 (shared `.sr-only` CSS) | A shared change reaches every widget | All screens | Rule 76: list the screens and retest them. |
