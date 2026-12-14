---
name: hawkes-interactive-html
description: "Build a self-contained, Hawkes-conformant interactive HTML widget (Explore the Concept Interactive or Check Your Understanding) for a Stats Learn Screen example, name it by the house convention, and make a print-ready QR code for its hosted URL. Use WHENEVER building or recreating an interactive HTML for a BEG/DBS/CLC lesson: normal-curve explorers, slider or canvas widgets, Example X.Y.Z interactives, GT CMS embeds, a widget plus QR, or only the HTML or only the QR. Always use it with hawkes-widget-accessibility. Also owns the shared choice-block CSS, the title bar, and the frame and sizing rules. Triggers: build the explorer, make a widget and QR, interactive for lesson 6.x, CYU, title bar, how wide is the widget, max-width, frame size, widget height, it looks squished, font too small, GT Dimensions control, the embed crops it, renders on a phone, QR code scan, standalone widget, white space at the bottom, inner scrollbar, collapse breakpoint."
---

# Hawkes Interactive HTML + QR

> **Accessibility gate (binding).** Any change to a widget, by this skill or any other, ends with `python tools/a11y/audit_a11y.py <changed files>`. Any ERR blocks delivery: fix it, or tell the user in plain words which rule it breaks. The rules and codes are in `hawkes-widget-accessibility`, **Verify before delivering**.

Produce a Hawkes Stats "Learn Screen" interactive as a **single self-contained HTML file**, named to convention, plus a **print-ready QR code** pointing to where it will be hosted, plus the **embed snippet** for the GT CMS. These conventions were hard-won; follow them exactly to avoid the failure modes called out below.

## When a draft or directive conflicts with a rule

The rules in this skill (and in `beg4-widget-simplify`) are defaults. Hala or a teammate may break one on purpose, and that will usually be stated in the directive or clear from the teammate's first draft. So when a draft or directive appears to break a rule and the intent is not clear, point to the specific rule and ask before changing anything. Do not silently "fix" it, and do not silently let it through. Rules marked **no exceptions** are the one case to fix first and then report.

**Every build also applies `hawkes-widget-accessibility`.** That skill holds the numbered accessibility rules; "Accessibility rule N" in this skill means rule N there; "**Question integrity**, rule N" means a rule in this skill. Design and build rules live here; how a widget is announced, focused and navigated lives there.

**Accessibility rules are never overruled.** They come from real testing with screen-reader users. When a design ruling meets an accessibility rule, the accessibility rule stands and the design ruling is adjusted to fit it.

## Deliverables (per interactive)

1. The widget HTML (self-contained, responsive, embeddable) — named + filed per **Output location & naming** below.
2. `<name>_QR.svg` and `.png` — print QR (run `scripts/make_qr.py`), when a QR is requested.
3. The embed snippet (iframe + resize listener) for pasting into the GT CMS — see "Embed snippet" below.

Build in `/mnt/user-data/outputs/` first, then save the final HTML into the content repo at the
designated folder below, and present it.

## Output location & naming

**Finding the content repo:** save into the connected folder that contains the top-level
`BEG/`, `DBS/`, and `DIS/` product folders (the content repo, e.g. `beg-evaluation`). If no such
folder is connected, ask the user to connect it before saving — never leave the final file in the
scratch/outputs folder.

Save every learn-screen widget into the content repo, keyed by product family, version, type,
and chapter — **never at the repo root**:

    <FAMILY>/<VERSION>/learn-screen/<TYPE>/ch<NN>/

- `<FAMILY>/<VERSION>` = e.g. `BEG/BEG4`, `DBS/DBS2`, `DIS/DIS4`
- `ch<NN>` = `ch` + two-digit chapter from the number (6.1.1 -> `ch06`; 5.1 -> `ch05`)
- `<TYPE>`, folder, and filename depend on which of the three learn-screen types it is:

| Type | Folder | Filename |
|------|--------|----------|
| Worked-example interactive | `Interactives/ch<NN>/` | `Example_<chapter.section.activity>_<descriptor>.html` |
| Section-level interactive (not tied to one example; former lessons/tools) | `Interactives/ch<NN>/` | `Interactive_<section>_<Name>.html` |
| Check Your Understanding | `Check_Your_Understanding/ch<NN>/` | `CYU_<section><letter>_<Topic>.html` |

Examples:
`BEG/BEG4/learn-screen/Interactives/ch06/Example_6.1.1_explorer.html`,
`BEG/BEG4/learn-screen/Interactives/ch05/Interactive_5.1_The_Three_Coin_Game.html`,
`BEG/BEG4/learn-screen/Check_Your_Understanding/ch06/CYU_6.4a_z_from_Area.html`.

## Naming

Filename pattern per type is in the **Output location & naming** table above. General rules:
- **An Explore widget's file name and title say the same thing (decided 2026-11-06, needed by the automation).** After the prefix (`Interactive_10.1_`), the file name is the widget's title, word for word, with spaces as underscores and punctuation dropped: "Which Type of Error Is It?" is `Interactive_10.1_Which_Type_of_Error_Is_It.html`. No shortening, no other words. The `<title>` and the on-page title (the second line of the title bar) carry the same title with its normal spelling and punctuation; the "Explore the Concept:" label before it is not part of the match. **Check Your Understanding widgets are exempt**: their file names stay as they are (Hala, 2026-11-06).
- **When an Explore widget's title changes, rename the file to match** (git mv), then in the same commit: update every reference to the old name in both repos (`git grep` the old stem, including the Finder, `_build/instructor_guide_data.json`, `_build/explore_gaise.json`, `index.html` and any thread guide); add the pair to `BEG/BEG4/learn-screen/widget_renames.json` (old file name -> new file name), which the GT Section Header Fixer (1.6.0 and later) reads to point GT's embeds at the new name; and add a 301 redirect from the old URL to the new one at the top of `routes` in beg-evaluation's `staticwebapp.config.json`, so GT keeps working until the fixer has run. Never leave a stub file at the old name: the Finder and guide builders would list it as a widget.
- Otherwise keep the file name **stable**: the hosted URL and the QR are derived from it.
- **Worked-example interactive:** `Example_<chapter>.<section>.<example>_<short-descriptor>.html`, e.g. `Example_6.1.1_explorer.html`.
- **Section-level interactive** (former lessons/tools, not tied to one example): `Interactive_<section>_<Name>.html`, e.g. `Interactive_6.2_Find_Area_Under_the_Standard_Normal_Curve.html` (the title is "Find Area Under the Standard Normal Curve").
- **Check Your Understanding widgets:** section-level, named `CYU_<section><letter>_<Topic>.html`, e.g. `CYU_6.4a_z_from_Area.html`. `<letter>` is `a/b/c` for the 1st/2nd/3rd CYU in that section — always include it (start at `a`) so adding a second never forces a rename. The title bar reads `Check Your Understanding` with the CYU's own title under it, never an example number (see **Title bar (style C)**).

## Check Your Understanding (MC) widgets — ALWAYS ITERATED

A "Check Your Understanding" (CYU) is the multiple-choice practice widget that follows a worked Example. Reference build: `Example_6.3.3_check_understanding.html`. Required format:

- **Card / header:** royal-blue card (`#125A9B` border + header bar) — the Check Your Understanding family colour; the header is the style C title bar: check badge, the label `Check Your Understanding`, and the CYU's title under it, never the example number. See **Title bar (style C)**. Completed-segment bars use the light tint `#8FB4D4`.
- **Feedback colours are semantic, not brand.** Correct feedback stays green (`#1f9d57` on `#effaf1`, border `#bfe6cb`) and incorrect stays red (`#d14b4b` on `#fdeeee`, border `#f0c4c4`). Never repaint these to the family colour — they signal right/wrong, not identity.
- **Structure:** a short `.context` line stating the distribution, locked tabs for a multi-part CYU (see **Multi-part CYUs** below), one MC question per part (`Part a.`, `Part b.`, ...), a 2-column `.choices` grid, and a feedback panel.
- **Figures:** only when the figure does one of the three jobs in **Figures by widget type** below; otherwise a CYU is text and choices.
- **Size:** `max-width:740px` — the standard width every learn-screen widget targets — and a **flexible height: no `min-height` floor** on the card (see the Height row under **Embed frame** below). The card is as tall as the page on screen, grows when feedback opens, and posts its height to the frame on every change, like the chapter 10 hypothesis-testing CYUs. Never set a floor to clear the tallest state: 1.5b copied 1.4b's 520px and 4.6a was raised to 630px, and both showed a large blank space (Hala 2026-11-30 and 2026-12-01: "the widgets should have flexible height"). Check every scenario at 320, 340 and 375 px too, not only the first one drawn (one 9.4a table was too wide at 320 and 340 px, 2026-12-01). Never a fixed `height`, and nothing a student reads below **14px** (see the Type row under **Embed frame**).
- **MC + EE + solution (all three required):** every choice carries feedback. The **correct** choice's feedback contains the full worked **solution** (e.g. `z = (x - μ)/σ = (54 - 60)/4 = -1.5`). Every **distractor** carries an **error explanation (EE)** that names the specific mistake (reversed subtraction order, forgot to divide by σ, divided by the mean, etc.). It names the mistake and stops: it never states the correct value (see **Question integrity**, rule 3).
- **Assess the example's exact objective, do not copy it.** Use the same skill the Example teaches and the same abstract style (e.g. "Consider a normal distribution with a mean of μ = … and a standard deviation of σ = …"). Do NOT reuse the example's exact numbers and do NOT invent a real-world scenario unless the Example itself uses one.
- **Standard Normal Table and Technology Instructions buttons:** which one a CYU carries follows the method the book section teaches; see **Technology Instructions button** below.
- **Technology Instructions button (whenever the CYU uses a calculator function):** add the Function Finder popup — a `Technology Instructions` button in the header that opens the hosted Function Finder filtered to the exact function the CYU practices. Include it for any CYU whose answer comes from a tool function (normal area, inverse normal, binomial / Poisson / hypergeometric probability, 1-Var stats, etc.); OMIT it for concept-only CYUs with no computation ("normal / Poisson / hypergeometric or not?", identify-the-distribution, pure z-score conversion). See **Technology Instructions button (Function Finder popup)** below.

**ITERATION IS MANDATORY — never hardcode the numbers.** A CYU must regenerate fresh values (mean, standard deviation, x-values, etc.) on every page load, and, in a drill-style CYU, expose a **"New values"** control that rebuilds the current part on demand (a linked CYU has none; Reset rebuilds everything -- see **Multi-part CYUs**). The prompts, all four choices, the per-distractor error explanations, the worked solution, and the figure must ALL be derived from the generated values — nothing static. Generate so answers stay clean (e.g. pick σ and integer deviations that yield a ≤ 2-decimal z), keep the four displayed choices distinct, and balance where the correct answer falls among them (see **Question integrity**, rules 1 and 2). Verify with a many-iteration loop that the displayed answer always equals the recomputed value and every part always has four distinct options. For values sampled from N(μ,σ) for a **non-negative** quantity, also keep **σ ≤ μ/3** so the curve never crosses 0 — after choosing μ and σ, resample when `sigma * 3 > mu` (e.g. `if (sigma * 3 > mu) return genVals();`). This is exempt for pure standard-normal (z) drills and quantities that can legitimately be negative (returns, temperature changes, z-scores).

### Choice block — the house CSS, copied verbatim (BINDING)

Every CYU uses the SAME choice block, whatever the answers are — one-word labels,
percentages, decimals, or stacked MathML fractions. Reference build:
`CYU_3.2b_Coefficient_of_Variation.html`. Copy these rules as they stand:

```css
#hw-cyu .choices { display: grid; grid-template-columns: 1fr 1fr; gap: 7px 10px; }
@media (max-width: 430px) { #hw-cyu .choices { grid-template-columns: 1fr; } }
#hw-cyu .choice {
  display: flex; align-items: center; gap: 11px; border: 1px solid #125A9B; border-radius: 8px;
  padding: 8px 14px; font-size: 14px; background: #fff; cursor: pointer; transition: background .12s, border-color .12s;
}
```

Choice text is **14px**, the floor for anything a student reads (see the Type row under **Embed frame**). This block said 13.5px until Oct 2026, while the reference build and the chapter 6 CYUs already used 14px.

**CYU type (decided 2026-10-08; reference CYU 6.3a).** Every CYU sets its text the same way:

- Scenario, question and choices: the serif font at 14px, regular weight. Bold only the part label ("Part a.") and a key term or value inside the question. Never bold a whole scenario or question. Choices are never bold or coloured, except the Yes/No tiles below.
- Definitions or requirements box: 14px serif text under a bold heading.
- Feedback: the plain (sans) font at 14px, with "Correct." or "Not quite." in bold.
- Part tabs, buttons, links and the caption next to the character: the plain font at 14px.

Three sanctioned variants, nothing else:

- **Sentence-length answers, or three of them** — one column:
  `#hw-cyu .choices { display: flex; flex-direction: column; gap: 8px; }` (reference: `CYU_5.4d`).
- **Three short answers side by side** — `grid-template-columns: repeat(3, 1fr)` with the
  one-column media query moved to `max-width: 560px` (reference: `CYU_3.3b`).
- **Two-word Yes/No answers** -- two tiles side by side, each taking half the row, the
  label bold and centred in its tile (reference: `CYU_6.1a`, finalized by the SME; used
  by 8.3a, 8.4a, 8.5a). Approved Oct 2026. Copy it as it stands:

  ```css
  #hw-cyu .choices { display: flex; gap: 10px; }
  #hw-cyu .choice {
    flex: 1; display: flex; align-items: center; justify-content: center; gap: 9px; border: 1px solid #125A9B; border-radius: 8px;
    padding: 9px 14px; font-size: 14px; font-weight: 700; background: #fff; cursor: pointer; transition: background .12s, border-color .12s;
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color: #0c5d6c;
  }
  ```

  This is the one exception to the two rules below: `flex: 1` here only splits the row's
  WIDTH between the two tiles (the row is horizontal, so it cannot take the card's
  height), and the centred label is allowed only for this two-word Yes/No layout.

**Feedback never answers another question (decided 2026-10-12).** A wrong answer never gives the correct value ("The answer is the gap between the two tops: 15" was removed from CYU 2.2b); it names the error and restates what the question asks; it never names the row, class or step that IS the task (Question integrity 3; lesson 2.1 walk H2, Hala 2026-12-03: "include the first class as well" handed the student both rows of the answer). In a linked multi-part CYU, a part's feedback never answers a later part: CYU 2.2b's Part a feedback is about reading the counts from either graph, and only Part b says which graph shows the answer more directly. When a question shows two displays of the same data, the scenario says so ("Both graphs below display the same data.") and the question says which to use ("Using either graph, ...").

**Checklist feedback in condition CYUs (decided 2026-10-12).** In a yes-or-no requirement check (is the condition met), the checklist with its marks and the reason on each row shows with BOTH answers, and a wrong answer names the correct one ("Not quite. The answer is No: at least one requirement is not met, ..."), as in 6.1a, 7.3a and the chapter 8 requirement CYUs. In a which-type or which-method check with three or more choices (4.1a types of probability, 5.4d which distribution, 1.3a which sampling method), a wrong pick never names the right answer ("Not quite. This study does not use stratified sampling.", never "This is convenience sampling, not stratified sampling."), the correct answer shows its full checklist of ticks; a wrong choice keeps its explanation and then lists, with crosses, only the conditions of the CHOSEN type that the scenario does not meet ("This scenario does not meet these conditions for a binomial distribution:"). It never names the right type, and it never marks a condition whose answer depends on reading the scenario a certain way. The same holds with two choices (1.2a, qualitative or quantitative; 2026-11-30): a wrong pick says what the chosen term means and what to check ("Not quite. Quantitative data consist of counts or measurements. Decide whether these values count or measure something."), and its closing sentence does not name the answer either. Yes-or-no requirement checks keep the rule above.

**Never add flex growth to the choice block.** `flex: 1 0 auto` on `.choices` (or
`flex: 1 1 auto` on `.choice`) makes the block absorb the card's leftover height, so a
button holding one fraction stretches to the height of a paragraph. The slack is
supposed to fall BETWEEN the choices and the action row — `.actions { margin-top: auto }`
in the skeleton already does that, which is why the reference builds look right without
touching `.choices`.

**Never centre or cap the choice block, and never centre inside a tile** (except the Yes/No variant above). No
`max-width` / `margin: 0 auto` on `.choices`, no `justify-content: center` on `.choice`.
The tiles run the full card width, flush left under the prompt, radio dot on the left
edge. A centred, narrowed block floats away from the left-aligned prompt above it and
reads as a different component.

*History (Aug 2026): 4.1a and 4.1b were the only two widgets in the corpus that added the
growth, and every attempt to fix the resulting tall tiles by centring or capping the block
made it look more wrong, not less. Both are back on the house rule.*

## Question integrity in generated CYUs (BINDING, Oct 2026)

These rules also apply to every Explore choice step that offers generated values; rule 1 (rank by value) included (lesson 2.1 walk H13, Hala 2026-12-03: Explore 2.1 step 5's right start was always the middle value).

Reference build: `CYU_6.2b_Standard_Normal_Area.html` (ch06). A CYU that draws random values can quietly become guessable, or grade a wrong method as right, and nothing on screen shows it. These eight rules prevent that. The reference build's own comments explain each decision; open it before building or rebuilding a similar widget.

The goal behind all eight: a poorly designed question, or an unlucky random draw, must never let a student build a misconception or be told a wrong method is correct.

### 1. The correct answer's position is balanced

Sort the four choices from smallest to largest. The correct answer must be about equally likely to be 1st, 2nd, 3rd or 4th. Shuffling the display order is not enough: a student who compares the values still sees the pattern.

*What this prevents:* an earlier 6.2b drew distractors blindly. Over 6000 builds the answer was never the smallest or the largest value (positions 0/42/58/0 %), so a student could discard the two outer choices and guess between the middle two without reading the question.

How:
- Choose the position first, at random among the positions the distractor pool can actually fill, then take (position - 1) distractors from below the answer and (4 - position) from above. Copy `pack()` from the reference build.
- Every distractor is still a real misconception. The pool needs enough of them to fill either side: aim for five or six candidates per part, not three. If a pool cannot reach a position, add another real misconception (one already used in a sibling part is fine). Never invent a value to fill a gap.
- A "slip" distractor (the neighbouring table row, an off-by-one count) slips in a random direction, never always away from zero, or it sits on the same side of the answer every time.

Verify: the team's audit checks the split across thousands of builds (contract check S4) and expects it to be even. **Never invent a distractor that isn't a real misconception just to even the split.** When a part's real misconceptions genuinely cannot fill every position evenly, record a waiver in the widget's test file saying why. **The waiver wins when the book teaches the size check** that rules the position out (Example 6.2.3: "our answer should be a value less than 0.5000", so a positive z's left area is never among the two smallest): record it in the test file with the book's words (lesson 6.2 walk H1, Hala 2026-12-05). Otherwise a position at or near 0 % is a defect, not a waiver.

### 2. One part never gives away another, and a wrong method is never graded right

**(a) Related values across parts -- default on, exceptions allowed.** Random values must not make one part's answer follow from another's: the same z in a "left of" part and a "right of" part, or the same pair in a "between" part and a "two tails" part, turns the second answer into 1 minus the first. Guard with a redraw loop that takes the sibling part's values as input, so the guard also holds when one part is regenerated on its own.
- *Exception:* parts that are meant to build on each other ("use your answer from part a"). This will be stated in the directive or clear from the teammate's draft.
- If a draft looks like it breaks this rule and the intent is not clear, flag it and ask before changing it.

**(b) A wrong method is never graded correct -- no exceptions.** Each distractor stands for a mistake. If a mistake happens to produce the correct value, a student who made it is told "Correct" and the misconception is reinforced.
- Compare values **as displayed** (rounded to the shown decimals, as strings), and drop any distractor that matches the answer (contract checks S10 and P3).
- When a misconception only exists in some cases, generate it only in those cases, and check its feedback is true in every case where it appears. In 6.2b, "you doubled the right tail" is the right method when the two bounds are symmetric, so that distractor is offered only when they are not.
- If you find this defect in an existing widget, fix it and tell Hala; it does not need a ruling first.

### 3. Wrong-answer feedback names the mistake and stops

- **Correct:** `<b>Correct.</b>`, a one-sentence reason, then the worked solution in MathML (Question integrity rule 4).
- **Wrong:** an opening word that says how close the student was, then what that number actually is ("That is the area to the right of z."). Giving the formula without its final value is also allowed (beg4-widget-simplify, A-CYU 7).
  - `<b>Almost there.</b>` The student took every step correctly but stopped short of the final answer (no mistake, just not finished).
  - `<b>Almost.</b>` The student was on the right track and made one slip in the right method, for example reversing the subtraction in the z-score numerator and getting the opposite sign. Never "Close.": it read like the pop-up's Close button (decided 2026-10-13, accessibility rule 53).
  - `<b>Not quite.</b>` Everything else: a wrong approach, a badly misapplied formula, or an answer that comes from several errors or a misconception.
  - All three are still marked wrong (red feedback, accessibility rules unchanged); only the opening word differs. None of them may reveal the correct value. The purpose is that wrong-answer feedback tells the student how near they were, so not every message opens the same way.
  - **Every wrong answer in a choice question ends with what to do next:** a visible last line, `<span class="fb-next">Choose another answer.</span>` ("Choose another graph." when the choices are graphs or pictures), read with the feedback. Leave it off when the feedback already says to try again (accessibility rule 53).
- **Never** state the correct value, and never give away the step that IS the task (for a table lookup, the correct row).
- This covers every feedback string, including fallback text for filler distractors (contract check S8).

*What this prevents:* old 6.2b feedback ended "... = 0.0082". A student guessed, read the answer in the feedback, and picked it on the next click without doing any work.

### 4. Math is built once, with the MathML builder

Math generated at runtime is built with the `M` builder (source `stat-tools/automation/assets/mml_builder.js`, pasted between the `@mml-builder` markers; refresh it with `cyu_interactive_mathml.py`, never hand-edit it). Each expression is written once as a list of tokens, and the builder produces both the visible MathML (`aria-hidden`) and the sr-only spoken twin from that list, so what a sighted student sees and what a screen reader says can never drift apart.

```js
// P(z < 0.75) = 0.7734
M.eq(M.mi("P"), M.par(M.mi("z"), M.op("<"), M.num("0.75")), M.op("="), M.num("0.7734"))
```

- Spoken wording comes from the house symbol table: "divided by" (never "slash"), "times", parentheses voiced, "x bar".
- **Use only the book's notation.** A normal probability is `P(z < a)`. Never `Φ` -- the book never defines it, so a student would meet an unexplained symbol.

### 5. Digits that read as digits (Georgia)

Georgia draws "old-style" numbers: its 0 is a small oval that reads as a lowercase "o" ("a mean of o"). Georgia has no other digit style to switch to, so every widget whose text uses Georgia borrows the digits only from a Times-family face. Letters stay in Georgia, and no markup changes are needed: every digit picks it up, including numbers generated at runtime. MathML is unaffected (it uses its own math font).

```css
@font-face {
  font-family: "HwLiningDigits";
  src: local("Times New Roman"), local("Times"), local("Liberation Serif"), local("Tinos");
  unicode-range: U+0030-0039;
  size-adjust: 106%;
}
#hw-cyu { font-family: "HwLiningDigits", Georgia, "Times New Roman", serif; }
```

SVG text in a figure uses `font-family="HwLiningDigits, Georgia, serif"`.

### 6. A figure's description states the question, never the answer

- The SVG is named on itself: `role="img"` + `aria-labelledby` pointing at the description text, never an `aria-hidden` SVG beside a separate sr-only line, so a mouse click or a touch screen reader reads it (accessibility rule 3, round 6). Canvas figures follow the same rule.
- The description says what is drawn -- the curve, its mean and standard deviation, the shaded region and its bounds -- using the same number format as the page.
- It never includes the value the student is asked to find.
  - Exception: when the figure itself shows that value by design (2.2b's stacked bars show each total), accessibility rule 27 wins and the description keeps it, so a screen-reader student gets what a sighted student sees (lesson 2.2 walk C9, Hala 2026-12-04).
- Build it with a function from the same data that draws the figure (`figDesc(fig)` in the reference), so the description cannot drift from the picture.

### 7. Where generated values come from

Follow the book where the section's exercises give guidance on ranges. Otherwise use judgment, within limits that keep every build sensible:
- values stay within the table;
- answers are never trivially 0 or 1;
- paired values are far enough apart to read as different;
- a standard deviation is at most a third of the mean, for quantities that can't go negative (see **ITERATION IS MANDATORY** above);
- the words of the question always hold (accessibility rule 35).

When a range or an edge case isn't clear, ask.

*Example (6.2b):* z-values between 0.30 and 2.50 from 0, and paired cutoffs at least 0.40 apart.

### 8. A retake cannot be answered from memory (decided 2026-10-12, CYU 7.2a)

A student who retakes a CYU must still have to read each question. Two patterns break this even when the values change:

- **Mirrored parts in a fixed order.** When two parts ask the same kind of question about two cases (one individual value and a sample mean; a left tail and a right tail), deal them in a random order on every build, and give the part letters to the order dealt. In 7.2a the individual part was always Part a, so a student could pick the sigma formula from the letter alone. Each mirrored part still offers both methods among its choices.
- **A concept question whose right answer never changes.** Ask it in more than one way, chosen at random, with the right answer worded differently each way (7.2a Part c asks either why the sample mean is *less likely* or why the individual value is *more likely*). Wording follows the book's own section text; check it against the book before building.

- **An Explore part with one fixed setting and a fixed answer** (no Try another) takes its setting from a small pool in a fixed order that alternates the answers, the next one remembered in the browser (localStorage in try/catch; a random pick without it), and the choices shuffle. Explore 6.5 Normal Approximation, part c: four clinics alternating conditions not met and met (decided 2026-10-12).

This does not override "Order of parts" below: a general method still comes before its shortcut. Random order applies only to parts that mirror each other with no shortcut between them.

## Test hook and audit (BINDING, Oct 2026)

Source: the team's widget invariant contract (`CONTRACT.md`). The test tools themselves are build tools and live outside the published widgets; what follows is what the WIDGET must include and satisfy.

The principle behind it: **a widget is not correct because its code looks correct. It is correct because it was measured** across thousands of builds. Bugs that are wrong in a third of builds are invisible to anyone who tries the widget a few times.

### The hook: every widget that generates values

Every CYU or Interactive that generates values ends its script with a test hook named `__hwTest` (older CYUs use `__cyuTest`; both are accepted). A widget with fixed content and no generator has none.

```js
window.__hwTest = {
  build: build,                 // regenerate one fresh iteration
  get:   function () {          // the model AFTER build(), never the DOM
    return { S: S, D: D, parts: parts, N: N };
  },
  meta:  { id: "CYU_2.1a", kind: "cyu", retries: lastRetryCount }
};
```

- `get()` returns the data the grader uses, never text scraped from the page.
- Each choice set is an array of objects with a boolean `correct`; add `caption` wherever a choice shows explanatory text.
- Typed-answer parts carry `answer` and `tol`.
- The hook adds nothing visible and changes no behaviour. It is the last statement in the script, after `build()` and `render()`.
- `meta.retries` reports how many times the generator's rejection loop ran.
- Optional: `probe(v)`, which types a value into the real grader and returns the feedback, so the audit can confirm every distractor's own explanation is reachable.

### What must hold in every build

The team's audit checks these across thousands of builds (contract check numbers in brackets):

- Exactly one correct option per choice set [S1]; every displayed option distinct [S2]; no distractor within the grading tolerance of the answer [S3].
- The answer's position is even across builds [S4] (**Question integrity**, rule 1).
- No student-facing text contains `NaN`, `undefined`, `null`, `Infinity`, `-0`, an empty value or a doubled space [S5]; plural words agree with their counts [S6] (accessibility rule 26).
- Generator retry loops always end within budget, and `build()` never fails [S7].
- Filtering distractors always leaves enough real ones, each still carrying its own explanation [S8]; typing a distractor's value shows that distractor's explanation [S9].
- The correct answer never equals a named misconception [S10], and every distractor is wrong for the reason its feedback gives, in every build [P3] (**Question integrity**, rule 2b).
- A caption that explains why an option might be chosen is either always right or always wrong, never sometimes [P1]; a caption that names an operation ("rounded up", "the complement") is literally true in every build [P2].
- Every step offers at least one option that is graded correct [P4]; an option the widget's own text endorses is never graded wrong [P5]; the content drawn at the answer's position comes from the same source as its correctness flag [P6].

**The gate:** no widget ships until the team's audit reports zero failures. A deliberate exception gets a written waiver in the widget's test file saying why; nothing passes silently.

### The copy review (a person, not a tool)

No automated check can tell whether feedback teaches the right thing. Whenever a widget's wording changes, list its distinct messages (the generated numbers stripped out; usually a page of text, not thousands of builds) and read them for:

1. **Does the feedback use the method the item is teaching?** A correct explanation that solves the problem another valid way undercuts the item (CYU 2.2b once explained a stacked-bar total by adding, in a question about reading the bar height).
2. Does the correct answer's feedback explain why, not only restate what?
3. Does each distractor's message name the specific error that produces that value?
4. Is anything asserted about the scenario that isn't true of every scenario it appears in?
5. Read the prompt and the feedback together: some defects are invisible in either alone.

### The student walk-through after every build (BINDING, Hala 2026-11-17)

After the gates pass and before the widget is committed or shown to Hala, walk it **as a student, screen by screen, in the browser** (take a screenshot of every step or part), then read it as a reviewer. This is a required check for every Explore and CYU build, not something to wait to be asked for. A fresh-eyes reader (a subagent given the files, the book's method for the section, and this list, not the build notes) catches what the builder no longer sees; apply what it finds before asking for approval.

**Goal and order (Explore)**
1. The Objective says plainly what the student will find out, in words a student who has just read the section understands, and ties it to the scenario's own question (11.4: "which sample a follow-up survey should enlarge"), not abstract wording ("how the sample sizes weight that estimate").
2. The numbered questions under the Objective match the step questions, word for word in meaning, and follow a logical teaching order: each step builds on the one before.
3. "What you found" answers the Objective and the scenario's question first (what it means for the person or group in the story), then explains why. A student who reads only that box knows what the activity was for.

**Instructions and screen load**
4. Every step's instruction says exactly what to do (the value to set, the button to choose) **and what to watch** ("Watch the two terms under the square root, and the test statistic."). **What it says to watch visibly changes on screen**: after a switch, points that move must move on the screen, so an axis keeps one range across the settings it compares instead of refitting to each (Interactive 2.3 Part d, Hala 2026-12-07: the income axis refit for PPP and Unadjusted, the bubbles stayed put and only the tick labels changed). Answer each question from the screenshot before pressing Check, in every iteration (every scenario, version and setting; New values / Try another until each scenario and question kind is walked); a question you could not answer from the screen in any iteration fails this walk.
5. **Each step shows only what that step needs.** List what is on screen at each step; anything the current question does not use is hidden until its step (11.4: step 1 the test, step 2 the number line without the test, steps 3-4 the 1/n terms and the test, the last step everything). Never reveal every panel at the first click.
6. A question never names a number the student has not been shown yet, and the wait line says what opens the question.

**Answers and feedback (Explore and CYU)**
7. Every number on screen and in feedback matches the route the book teaches. When a p-value is shown beside a z rounded to two places, show the **table** value for that z (11.4: 0.0910, not technology's 0.0914), or label which route it is.
8. Exactly one defensible answer per question: no distractor that is true, partly true or arguable (11.4 Q2: "older adults are a larger part of the population" is roughly why the sample is larger, so it was replaced). No absolutes ("always", "whatever") that mark a distractor; the correct answer is not the longest or the only one with specific numbers.
9. Statements about the data say no more than the data show: the survey question's real scope ("at their present or most recent job", not "ever"), no causal language, "not sufficient evidence" (never "no evidence" or "no difference").
10. Use the book's wording for conclusions ("there is (not) sufficient evidence at the 0.05 level of significance to ..."), plain voice, no idioms, subject-verb agreement ("a greater proportion ... has"). Explore verdict words are the CYUs': "Correct." for a right answer, "Not quite." for a wrong one, never "Not a match." (lesson 2.2 walk H9, Hala 2026-12-04).
11. Feedback for a two-tailed test never says "the direction of the alternative hypothesis".

**Scenarios (real data in every widget; invented data in Explores too, lesson 2.1 walk H7, Hala 2026-12-03)**
12. Each scenario says who is asking and why the answer matters, and the closing feedback says what the result means for that decision, without overstating it.
    Real data are always cited on screen with ONE short source line under the widget, never more than one line at 740 px (Hala 2026-12-07, replacing the 2026-12-03 book citation pattern): `Source: <agency or publisher>, <linked title of the data>, <data year>.` The title links to the data page; no typed URL, no access date, no list of variables, no notes about names. A licence credit joins the same line: `Chart design based on <linked name>, CC BY.` Model: `Source: World Bank, World Development Indicators, 2024. Chart design based on Gapminder, CC BY.` (Interactive 2.3). The full citation, sample notes and what-if notes go in the instructor guide. Invented data carry no source line and no "made-up" label.
13. With fixed real data the generator cannot redraw, check that the table route and technology give the same rounded answer for every scenario (z to two places, p to four); drop or replace a scenario where they differ.

**Clarity read (added 2026-11-17 from Explore 9.5 What Shapes the F-Distribution?; the fresh-eyes reader found all five)**
14. **Never contradict the procedure the student just read.** When the widget sets something up differently from the book's method, the scenario says so and says what the book does. 9.5: the book puts the larger sample variance in the numerator; the simulation keeps the new press in the numerator, so the scenario says "The new press's sample variance is always in the numerator, so the ratio can be less than 1. When you build a confidence interval later in this section, you will put the larger sample variance in the numerator."
15. **Explain notation that reads backwards, where it first appears.** 9.5: F<sub>0.975</sub> is the LOWER critical value, so the step says "F<sub>0.975</sub> (lower) and F<sub>0.025</sub> (upper). Each subscript is the area under the curve to the right of that value."
16. **Measure the choice lengths.** Count the characters of every choice in every question; the correct answer must not be the longest in most questions (9.5 shipped with it longest in all four). Move the reason into the feedback and shorten the correct choice, or lengthen the distractors, until the longest choice varies.
17. **Nothing on screen answers a question before it is asked, including the figure.** A curve, label or heading that shows the property the step asks about waits until the step's action (9.5: the F-curve's skew answered "What do the ratios look like?" at load; the curve now appears with the first draw). A free-exploration step never asks a question that the What you found box beside it answers.
18. **Check the phone layout step by step.** On a phone the figure sits above the steps; when a step asks the student to watch a value that changes with a control, repeat that value under the control (visual only, `aria-hidden`, shown below 620px), so the student never scrolls up and down to see the result.
19. **"=" when exact, "≈" only when rounded (GT comment BEG-1281, 2026-11-20).** A generated value is shown with "≈" (spoken "approximately") only when rounding to the shown places changed it; when it is exact, use "=" (spoken "which equals"): 5/10 = 1/2 = 0.5000, but 4/9 ≈ 0.4444. Never hard-code either sign in front of a computed value. Decide per build: for a fraction, `(fav * 10 ** dp) % tot === 0`; for any other value, compare the value with its rounded form. The visible sign and the spoken word come from the same test. "Approximately" about meaning ("approximately normal", "approximately independent", long-run frequency) is not rounding and stays. Model: Explore 4.3 Two Draws, `isExact4()`.

**How the fresh-eyes read is run.** A subagent that did not build the widget gets: the widget file, this checklist (items 1 to 19), and the book section's own text (`pdftotext -layout` of the chapter PDF in `C:\Users\hassaf\Desktop\Book chapters\`). It drives the widget with Python Playwright, screenshots every step at 780 px and 375 px, verifies every number (critical values, table values) with scipy, and reports problems only, most serious first, with the exact text, where it is, and a fix in the book's voice. The builder applies the fixes, reruns every gate (audit, QA browser check, contrast, self-check), and then reports.

**Before any widget build, check the installed skill is current.** The installed plugin copy (`AppData\Roaming\Claude\rpm\...\skills`) can lag the hawkes-skills repo; on 2026-11-17 it was 1.69.4 against the repo's 1.71.20 and had no walk-through section, so the 9.5 build skipped it. Compare the `version` in `plugins/hawkes-skills/.claude-plugin/plugin.json` with the installed one, and if the installed copy is older, copy the repo's `skills/` folders over it before building.

Report the walk-through to Hala in a few lines: what was changed and anything left as is, with the reason.


## Multi-part CYUs: tabs, controls, completion and Datum (BINDING, Oct 2026)

Reference builds: `CYU_6.5a_Continuity_Correction.html` (drill style, two-state Datum) and `CYU_6.2b_Standard_Normal_Area.html` (drill style, Datum showing progress part by part). Copy their structure, but follow this section where they differ from it: both were built before these rulings.

There are two kinds of multi-part CYU:

- **Drill style (unlinked).** Each part asks the same skill in a different form, and no part needs another part's answer. Examples: area to the left, right, between and in the tails (6.2b); fewer than, at most, exactly and at least for binomial or Poisson probabilities.
- **Linked.** A later part needs an earlier part's answer on purpose. Example: CYU 6.2a, where part a converts x to z and part b asks what that z means. This will be stated in the directive or clear from the draft; if it is not, ask.

### Tabs: every multi-part CYU

- Every CYU with two or more parts uses tabs labelled `Part a`, `Part b`, and so on. A single-part CYU has no tabs.
- A tab is locked until the student reaches it: the part before it was answered correctly, or (for a typed answer) opened with Show answer. Once open it stays open, and every tab is open once the student reaches the last part. A tab's name is what it shows plus its state: "Part c", "Part c, answered correctly", "Part c, locked" (accessibility rule 30). Arrow keys follow accessibility rule 29.
- An answered tab shows a check. A part opened with Show answer unlocks the next tab but gets no check, because the student did not solve it.
- Going back to a part shows it as answered, with its feedback.
- `Next part` stays alongside the tabs. Tabs plus Next is a deliberate exception to "one toggle per function": the tabs are for going back to practise, Next is the path forward.

*Why tabs everywhere:* students meet the same structure in every CYU. Linked CYUs used to skip tabs so part a's answer stayed on screen for part b; the carry-forward line below does that job inside a tab.

### Setup line

What every part uses (the distribution, its values, and a short scenario if the Example has one) goes once, in a `.context` line above the tabs. Within each part, the question comes first, then anything specific to that part.
- Setup only: no question, and no hint about how to answer.
- It may state facts the CYU isn't practising (6.5a states that the normal-approximation conditions are met, because it practises the continuity correction, not checking conditions). It never states something a part asks for.
- One to three sentences.
- A single-part CYU orders the question and scenario by what the question needs (beg4-widget-simplify, A-CYU 3).
- A real-world scenario appears only when the Example itself uses one.
- When New values or Reset changes its numbers, the change is announced (accessibility rule 5).

### Order of parts

Put the general method before any shortcut. When one part has a shortcut that only works in a special case (doubling a tail when the bounds are symmetric, a complement, a known value), place the general case first and the special case after it, so the shortcut is something students discover rather than a habit they apply where it fails. In 6.2b, part d (two tails, unequal cutoffs: find each tail and add) comes before part e (equal cutoffs: one tail, doubled). The same applies to binomial and Poisson parts where a complement is the shortcut.

### Linked parts

- The later part shows the earlier answer in one line above its question, for example `From part a: z = −1.50` (built with the `M` builder; a true minus sign, accessibility rule 37). Because a part stays locked until the one before it is answered, the value shown is always correct.
- No `New values` button: new numbers in one part would no longer match the value carried into the next. `Reset` rebuilds the whole chain.

### Controls

| Control | Drill style | Linked |
|---|---|---|
| `New values for Part x` | Yes. Changes only the part on screen, so a student can keep practising one skill. | None |
| `Try this part again` (multiple choice) | Removed: students keep selecting until they are right, so it only cleared the red mark. | Removed |
| `Next part` | After a correct answer, on every part but the last | Same |
| `Reset` (formerly `Start over`) | On the last part, in place of Next part. New values for every part, back to part a, later tabs locked again. | Same |

### Completion note

The first time every part is answered, a plain line appears inside the last part's feedback box, under the solution (accessibility rule 64; beg-evaluation 04386f7cf), and stays on the last tab:

- Drill style: **"Select any tab to review a part, and New values to practice it again. Select Reset to start over with new values."** (QA round 6, 2026-11-20, accessibility rule 81: a solved part is locked, so the tab alone cannot practise it.)
- Linked: **"Select any tab to review a part, or select Reset to start over with new values."**

Screen readers: focus lands on the feedback as usual, and the feedback ends, in hidden text, with "All N parts answered." ("Both parts answered." for two parts) + Datum's finishing caption (if Datum is there); the visible completion note is read once from the page. Nothing goes to the status message on a pick (accessibility rule 52, round 4; this replaces the status-message form). If a solved part is cleared (New values), the announcement can fire again when everything is answered again.

### Datum's goal (three or more tabs)

Every CYU with three or more tabs, drill style or linked, has Datum, the puppet character. Always call the character Datum, never "the puppet" or "the mascot", in anything a student reads or hears and in these skills. Datum is gender-neutral (decided 2026-10-09): never he, him, his, she or her; repeat the name or use "the" ("Datum has the pretzel"). CYUs with fewer tabs do not have him.

- **Always Datum, in light royal blue** (body `#4A8BD0`, dark `#2A64A6`, mouth and brows `#0A2A47`; decided 2026-10-09, replacing slate grey). The same character and the same color in every CYU. Copy `mascot()` from 6.5a. Datum takes another color only when the color means something, such as a parameter or a statistic in a game (3.1 Mean vs. Median Showdown); in a CYU it is only there to motivate, so it is always this blue.
- **One fixed reward per CYU, from this list only:** an apple, a pretzel, an ice cream cone, a cup of coffee, a walk in the park, or being freed from the cage. The cage is for five-part CYUs only (one lock per part); once freed, Datum steps out at full size. Rewards rotate in book order so neighboring CYUs differ. No other rewards (no lemonade, balloon, or unnamed drink, snack or treat).
- **Placement:** the right end of the tab row, a drawing about 90 x 62, the caption to its left. On narrow frames both drop onto their own line under the tabs; set that breakpoint by measuring with every tab showing its check.
- **Picture:** either two states (waiting, then has it, as in 6.5a) or progress part by part (one padlock per part, as in 6.2b), whichever suits the scenario. No animation.
- **Caption:** real text, 14px, and it names Datum and what Datum gets, so a screen-reader student gets the same story a sighted student sees:
  - Start: "Answer all four parts to give Datum a pretzel." (or "...to take Datum for a walk in the park.", "...to free Datum from the cage.")
  - Partway: "4 to go!", "3 to go!", ...
  - End: "Datum has the pretzel." (or "Datum is out in the park.", "Datum is free.") with **"Great job!" always on its own line underneath**. Build the end caption as two block-level spans rather than one string, so "Great job!" never wraps onto the line above it. The end caption is bold, `#15622f`. The status message says the same words once.
  - The number word comes from the part count, never typed in (6.2b shipped "All four parts" on a five-part CYU).
  - If the 14px caption runs taller than the picture beside the tabs, widen the caption box; never shrink the text. Check at 740px and about 380px.
- **Screen readers:** the picture is `aria-hidden`: the tabs already say which parts are answered and the caption says how many are left, so a description would repeat them and interrupt feedback each time it changed. The caption changing is not announced on its own. The count is spoken once per part, inside the unlock message ("Part c is now unlocked. 3 parts remain.", accessibility rule 33), and finishing is announced once, with the completion note.

## Widget types and figures (BINDING, Oct 2026)

### The five types: why each Explore widget exists (BINDING, decided 2026-10-09; Calculate added 2026-10-10)

Every Explore the Concept widget has exactly one type, chosen by its **goal**, never at random. Each type has one **main recommendation** from the **2026 GAISE College Report** (numbers below are the 2026 report's, not the 2016 report's); how every widget is built (accessibility, scaffolds that fade, feedback that never locks, Datum's touch of play) answers UDL Guidelines 3.0. The Learn Screen Instructor Guide explains this to instructors (see **GAISE 2026 alignment and citations** below).

| Type | GAISE recommendation | Goal for the student | Layouts it uses | Model |
|---|---|---|---|---|
| **Play** | 8. Employ evidence-based pedagogies that actively engage students (active learning) | Build quick intuition and motivation through a game | game | 3.1 Mean vs. Median Showdown, 3.3 Outlier Showdown, 4.2 Addition Rule Arena |
| **Discover** | 6. Incorporate software/apps to explore concepts and work with data | Change a value, sample or setting and see how a concept behaves and why | explorer, guided discovery | 5.3 Poisson Explorer |
| **Practice** | 3. Focus on conceptual understanding | Work a problem by making every decision yourself | step-by-step problem | 4.6 From Counting to Probability |
| **Think Statistically** | 1. Teach statistics and data science as iterative processes of gleaning insights from data to inform evidence-based decisions | Apply a concept to a real situation: choose, match, identify or spot a problem, and say why | Think Statistically layout (one judgment at a time) | 2.2 Matching Graphs to Questions |
| **Calculate** | 6. Incorporate software/apps to explore concepts and work with data | Use the widget as a calculator to find or calculate answers; there are no checked questions | calculator | 3.2 Coefficient of Variation |

**Calculate (decided 2026-10-10).** A widget whose students only enter or change values and read the results is a calculator, not one of the other four types. Every type tag is a verb, so its tag is **Calculate**. It has **no goal sentence**: the box at the top is headed **How to Use This Tool** and holds only the short steps (as **How to Play** does for a game). It has no checked questions, no "What you found", no Datum send-off and no end button. A Scenario menu, when it has one, lists real situations named by the situation ("Clinic wait times"), never by the result ("Same SD, different CV"), each with a one-sentence description and question shown above the data, and the readout ends with that situation's answer. A calculator may open on its first situation, because it needs values to show. The calculators: 3.2 Coefficient of Variation, 4.3 Conditional Probability, 6.2 Normal Area, 6.3 Standardizing a Normal Distribution, 6.4 Inverse Normal, 8.2 t-Values and Areas. (5.4 Drawing Kings was moved to Discover on 2026-10-10: students answer checked questions in parts.)
- **The distribution calculators look the same (decided 2026-10-10; model 6.2 Normal Area).** Normal area, inverse normal and t share one layout: the four region buttons stacked on the left (Left, Right, Between, Two tails), the curve on the right with only a thin edge at each cut value and its value under the axis (no tall vertical lines, no second comparison curve), then one row per value (a box, and a slider where the value can slide: df, the t- or z-value), an Area box that finds the cut value when an area is typed (6.4 and 8.2 only; model 6.2 finds areas and has none), and one result line at the bottom in the P( ) form. The first How to Use step names the buttons ("Choose where the area is: Left of z, Right of z, Between, or Two tails"), never "Pick a region". When a mean and standard deviation can be entered (6.4), the axis, the marker and the result change to x-values (axis from mu - 3 sigma to mu + 3 sigma, P(X < x) with z in brackets), so the picture always matches the numbers.
- **Two tails is shown as step lines (decided 2026-12-05, Hala, lesson 6.3 walk H4; Explore 6.2 and 6.3).** A calculator result that adds parts is not one total line. Two tails is one step per `.hx-disp` line, each with its hidden `&nbsp;` ends, split at every "=" and "≈" so each line fits at 320 px (rule 49; Hala 2026-12-05 "Yes, apply both" after the three-line form clipped at 375 and 320): `P(z < z1 or z > z2)`; `= P(z < z1) + P(z > z2)`; `≈ L + R`, each tail to six decimal places ("=" only when both tails are exact at six places); `= S`, their sum at six places; then the total T, rounded half up to four places from that six-place sum S, with its percent at two places, `≈ T (P%)` ("=" only when exact, walk-through item 19). Where the calculator takes x (6.3), the X statement comes first and the z statement follows as `≈ P(z < z1 or z > z2)`. Below 400 px the lines lose their left indent. Example z1 = -1.41, z2 = 1.20: "≈ 0.079270 + 0.115070", "= 0.194340", "≈ 0.1943 (19.43%)". Six places follow the book's Memory Booster (BEG3 6.5, p. 337: leave intermediate calculations to at least six decimal places). The figure name, the status message and the phone echo give the same T as the readout. Rounding T from the shown six-place sum keeps the steps adding up on screen; in 1,193 of 243,951 z-pairs (0.49%, all half cases) T is 0.0001 from a one-step technology total (-3.49 and -2.02: 0.000242 + 0.978308 = 0.978550 reads 0.9786, where one step gives 0.9785), which the route sentence ("Areas ... may vary slightly") covers. 6.4 and later Explores follow the same pattern for any result that adds parts: each part to six places, the six-place sum, then the four-place probability from that sum.

- **GAISE 2026 alignment and citations (BINDING, decided 2026-10-12; overrules the older rule that GAISE 3 is in every widget, that GAISE 6 is the CYUs, and that multivariable thinking is never claimed).** Every recommendation claimed for a widget, Explore or CYU, cites the 2026 GAISE College Report page for that recommendation. Source of truth, one page per recommendation (two-digit number): `https://asacollegegaise.org/recommendations/recommendation-01` to `-10`. The report's statements:
  1. Teach statistics and data science as iterative processes of gleaning insights from data to inform evidence-based decisions.
  2. Emphasize effective written and oral communication of results from data, with attention to the scope and limitations of conclusions.
  3. Focus on conceptual understanding. (The site's page for 3 repeats 2's statement in its heading; quote 3 by these words only, which also keeps the report's "rather than" phrase out of anything we write.)
  4. Integrate real data with a context and purpose throughout the course. Select data that are meaningful and engaging to the students.
  5. Encourage multivariate thinking. (The report's word is "multivariate"; use it in labels.)
  6. Incorporate software/apps to explore concepts and work with data.
  7. Emphasize responsible and ethical conduct in the collection and use of data and in their analysis.
  8. Employ evidence-based pedagogies that actively engage students in the learning process.
  9. Use a variety of formative and summative assessments to improve teaching and learning.
  10. Implement inclusive strategies that create learning environments where all students are valued.
  - **How a recommendation is claimed.** Only when the widget asks students to do that work, and each claim carries **two quotes, both copied exactly**: the line from the widget that supports it (a question, a choice, feedback, or the ending), in `evidence`, and the line from that recommendation's own page on asacollegegaise.org (or recommendation 10's table of practices) that justifies it, in `quote` (the guide shows it as "GAISE: ..."). Check every `quote` against the page's text before committing; the build warns about a claim with no quote. The reading behind these tests, recommendation by recommendation with quotes, is the doc "GAISE 2026 Recommendations: What Each One Asks" (https://claude.ai/code/artifact/65a4e52d-b7cd-4fd0-b64a-c038b42f9423).
  - **A change made to fill a GAISE gap uses only the lesson's own concept (decided 2026-10-12).** Real data replaces an invented setting only where the widget already has one, and it carries the same idea. A new question asks only what that section of the book teaches. No change brings in a concept from another chapter or lesson to earn a tag: for example, splitting a 4.3 two-way table by a third variable is stratification, which 4.3 does not teach, so it is not added for recommendation 5. A recommendation that does not fit a lesson stays unclaimed there; recommendation 5 is planned for the chapters whose lessons are about more than one variable (two samples, regression).
  - **The tests (BINDING, approved 2026-10-12; replace every earlier test for 1 to 10).** The site publishes no examples or assessments for any recommendation, so each test rests on the main page text. A claim must pass its test; a widget whose type's main recommendation fails its test gets a wording or design change proposed, not a claim anyway.
    1. **1, the investigative process:** the student works through part of the process in context, linking a question to data or data to a conclusion: choosing a question the data can answer, judging how the data were collected or which variables answer the question, choosing a display or summary for the question, reaching a decision from the result, or posing the next question a result raises. One isolated step does not count: a calculation with nothing concluded, an ending that states the decision, real data alone, Other Technologies steps, Calculate tools. Page: "Students should learn about the iterative nature of how data is collected, what kinds of variables are in question," / "it is important for students to engage in the process of making decisions with data".
    2. **2, scope and limits of conclusions:** a question or its feedback asks students to judge what a result can and cannot claim in context (evidence or proof, how far it generalizes, cause, limits from how or where the data were collected), or to choose how a result is best stated for a named audience. An interpretation choice earns 2 only when its options differ in what they claim (sample or population, one interval or the method, cause); a definition-only check belongs to 3. Endings, "What you found" lines, calculations, look-ups and requirement checks that stop at the requirements do not count. The guide line says a choice question supports the "scope and limitations of conclusions" part, not written or oral communication. Page: "with attention to the scope and limitations of conclusions", "Inferences, visualizations, and analyses should be presented as evidence, not definitive proof, of conclusions", "Effective communication starts with understanding and conveying the provenance of the data".
    3. **3, conceptual understanding:** the question or its feedback asks what a value, graph or comparison means: why, whether, which is more, what it implies, or what a given value says in context. A calculation whose feedback only walks through steps, any table look-up ("manual formulas, algebraic manipulations, and the use of distribution tables are not a priority"), and a z-score or test statistic with no question about its meaning do not count. A question that only names a variable's type or role is not counted (open question, left as is 2026-10-12). A requirement check (is the condition met, yes or no) counts when each row gives the reason the condition is or is not met, as in the condition-check CYUs. Page: "Focusing on conceptual understanding changes the presentation of topics in the classroom and the types of questions we ask in the classroom and in assessments", "students can use technology to compute the standard deviation or simply interpret a provided standard deviation value".
    4. **4, real data:** the data are real, the source is cited, the widget says who collected the data and why, and a question is asked of the data. Realistic invented contexts, simulations of a made-up population, one real number with no context or question, and a real-sounding topic with made-up numbers do not count; messy data and a topic chosen for relevance are not required. Page: "Real data refers to datasets from genuine, practical situations", "providing clear context for each dataset, including its origins and purpose."
    5. **5, multivariate thinking:** a question asks students to reason about a variable beyond the ones analyzed: read or build a display of more than two variables, name a possible confounding variable or say how it could change a conclusion, or decide what to stratify, measure or control, and why. Naming a sampling method ("stratified"), a definition, an ending that mentions other factors, a single scatterplot or two-way table do not count. Page: "Provide opportunities for students to interpret and create data visualizations that display more than two variables", "Ask students to identify potential confounding variables", "how they might employ stratification in random sampling."
    6. **6, software and apps:** students use software or an app (a tool inside the widget, a question that cannot be answered without one, or a question that tells students to use technology, as CYU 6.2c does: "Using technology, find the area ..."), or a question asks them to read or choose between screen captures of software output. A graphing calculator alone ("beyond graphing calculators") and a Technology Instructions button alone do not count; algorithmic question generation is not a reason to claim 6. Other Technologies panels count under 6 in their own tab, the TI-84 panel only beside the software panels. Page: "Using technology to create graphs, provide summary statistics, and handle much of the inferential analysis allows instructors to spend significantly more time on interpretation", "Statistical software should be used to simulate sampling from data frames so that statistical concepts may be developed.", "Use screen captures of statistical output to interpret results."
    7. **7, ethics at every stage:** a question, choice or feedback asks students to judge whether data were collected fairly and from the right people (bias, nonresponse, consent, privacy), whether a graph or statistic gives a misleading picture, whether a conclusion claims more than the data support (cause, people outside the sample, only the striking result), or what a failed condition does to the conclusion. A scenario about people that asks only for a calculation, diverse names alone (that is 10), a requirement check whose feedback only ticks the requirements, and an ending do not count. Page: "Is there reason to question the accuracy of the data based on how and from whom they were collected?", "students should be able to discuss the ethics of data representation", "Presentation of results should include statements related to causality and the generalizability of the results.", "students consider the limitations of inference and the assumptions underlying the modelling method". Never quote the page's "Good statistical practice is fundamentally based on ..." sentence: the page credits it to the ASA 2022 guidelines, but it is from the 2018 version.
    8. **8, active learning:** the student acts before being told: predicts and then tests with technology, uses a simulation or on-screen control to build the idea, or decides a reasoning question before the explanation appears; choosing which real variables to explore also counts. A checked question that repeats a method just shown earns 9, not 8. Learning from peers is not claimed for a widget a student uses alone. This line is stricter than the page, which also counts simple polls; the guide says it is our line. Page: "students can construct their own understandings and connections", "asking students to make predictions and then use technology to test their understanding", "consider placing the lecture after students have experienced some productive struggle with a new concept."
    9. **9, formative assessment:** the widget asks students to answer and gives feedback that is timely, specific to the task, and says what to do next (it names the error and the fix). A right or wrong signal alone, a score or streak alone, and a widget with no checked answer (Discover simulations without questions, Calculate tools, Other Technologies panels) do not count. 9 is the main recommendation of every CYU whose feedback meets this. Page: "Formative Assessment can be described as assessment to assist learning", "non-evaluative", "timely", "specific to the cognitive task being assessed.", "It is important to note that not all feedback is helpful, and some may be detrimental." The page never mentions reattempts; they belong to 10.
    10. **10, inclusive strategies:** recommendation 10 is about inclusion, and a widget earns it for two kinds of reason, both named in its evidence line. **Access:** keyboard use and screen-reader text for every control and figure (quote "students with different visual and / or auditory abilities" or "by considering possible accessibility needs as they relate to the design of the course"). **Inclusive practice** (table of practices): another try without penalty, because choices stay open after a wrong answer until the correct one is chosen ("Reattempts without penalty"); feedback that names the error and the fix ("Providing specific, actionable feedback"); and feedback with no score or grade ("Pairing grades with feedback is less effective than just giving feedback"). CYUs and Explore widgets with checked questions claim both kinds; Calculate tools claim access only; Play games that keep score or streaks claim access, and their feedback where it names the fix, but never the no-penalty or no-grade practices, and a game's score, streak or timer never earns 10. Never write that a widget meets "the standard": neither GAISE page names one (the technical steps come from Dogucu, Johnson and Ott 2023). Other inclusive features also earn it when present: more than one way to see the idea, varied people and fair data, nothing to install. Cite the table of practices, `https://asacollegegaise.org/recommendations/rec-10/rec-10-table-of-practices` (Dogucu, Johnson and Ott 2023; CAST 2024, UDL Guidelines 3.0).
  - The main recommendation of an Explore widget is its type's (table above), and it must pass its test.
  - **Every new or updated widget updates its write-up in the same commit, and its GAISE tags are approved first (decided 2026-10-12).** Before committing, show the designer the recommended tags: for each recommendation claimed, the line from the widget (`evidence`) and the line from that recommendation's page (`quote`), and for each one left out, the reason (the test it fails, from the rules above). Wait for the designer's approval; commit the write-up with only the approved tags. Until the tags are approved, leave the widget without a write-up, so the guide shows it as "write-up coming". Explore: its entry in `BEG/BEG4/learn-screen/Interactives/_build/instructor_guide_data.json` (goal, parts, scenarios, what students do, big idea, when and how to use it, discuss afterward, watch for, data, and `gaise` as a list of `{rec, evidence, quote}`). CYU: its entry, keyed by the CYU's id (for example `"6.3a"`), in `BEG/BEG4/learn-screen/Interactives/_build/cyu_guide_data.json` (checks, format, when, watch_for, and `gaise` as a list of `{rec, evidence, quote}`; 10 is added by the build). Other Technologies widgets need no write-up and no tag approval: the guide builds their tab from the widgets themselves. When a widget's wording changes, re-check that every quoted evidence line still appears in it word for word. On every push `scripts/build_instructor_guide.py` rebuilds `BEG/BEG4/learn-screen/BEG4_Learn_Screen_Instructor_Guide.html` (tabs: Explore the Concept, Check Your Understanding, Other Technologies), links each claimed recommendation to its page above, and refreshes `explore_gaise.json` for the showcase. A widget with no write-up still appears, marked "write-up coming", with only its type's main recommendation (or 9 for a CYU) and 10. The Other Technologies tab is built from the widgets themselves and needs no write-up.
- **An added step changes the goal too (decided 2026-10-10).** When a question or step is added to a widget (for example a GAISE scope or data-collection question), the Objective or goal sentence, and the Objective's question list in a Discover widget, are updated in the same edit so they name what the new step asks. A step the goal does not mention is a step students were not told about.
- **No GAISE numbers on the widget (decided 2026-10-10).** Students see only the type tag (Discover, Play, Practice, Think Statistically, Calculate). GAISE recommendation numbers mean nothing to students, add clutter and would be read aloud by screen readers; the GAISE alignment is shown to instructors only, in the Learn Screen Instructor Guide.
- **Type tag (changed 2026-10-13, accessibility rule 59).** The banner is unchanged ("Explore the Concept" and the title). The type sits on the right as a small square-cornered label in white capitals on a darker band, never a white rounded pill (it looked like a button): `.hx-type{background:rgba(0,0,0,.2); color:#fff; border-radius:3px; padding:3px 8px; font:700 14px/1.2 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; letter-spacing:.06em; text-transform:uppercase; white-space:nowrap;}`. The visible tag is `aria-hidden`; the screen-reader heading ends with it as its own sentence ("Explore the Concept: Spot the Misleading Graph. Activity type: Think Statistically."). All 44 Explore widgets were changed to this form. A tagline that used to sit there moves into the goal box.
- **One frame for every type, top to bottom:** banner with tag, the goal box, the real scenario under it (a scenario picked from a menu is step 1 and shows there as its summary), the middle (which changes with the type), the ending, then teal Datum's send-off, then the end button for the type (see **Scenarios and the end button**) and the data sources. The goal box comes first in every type, Think Statistically included (decided 2026-10-10). **The goal box collapses in every type** (Hala 2026-12-06): Objective, How to Play, Instructions and How to Use This Tool all carry the same Show/Hide button in their heading (`hw-foldt` / `hw-foldbody`, model: Objective fold in `Interactive_3.3_Round_Up_or_Average.html`), open on load. The Play games had none until 2026-12-06 (3.1 Showdown, 3.3 Outlier Showdown, 4.2 Arena).
  - **Source notes at the bottom cover only the scenario on screen (decided 2026-10-12, Explore 2.4).** In a widget with a scenario menu, the note under the widget is one short line for the scenario chosen ("Lakemoor College is fictional."), hidden until a scenario is chosen. A long note about every scenario is too much, above all for a screen reader. A scenario that already carries its source or attribution on screen needs no note. A note never names a source when a question asks whether the source is shown (2.4's coffee graph says only "The prices are real."). Series numbers and other long codes stay on the graph or in the data line, not in the spoken note.
  - Goal box: **How to Play** for Play; **Instructions** for Think Statistically; a one-sentence **Objective** for Discover and Practice, where the numbered steps are the instructions; **How to Use This Tool** for Calculate, with steps only and no goal.
  - Ending: the final score and trophy (Play), "What you found" (Discover, Think Statistically), or the finished problem (Practice).
  - In every Explore widget the goal box comes first and the scenario sits under it, then the steps (decided 2026-10-10). This replaces the older rule that an opening scenario paragraph came first, above the Objective. The student reads what the activity is for before the situation it uses.
  - **When each part has its own scenario** (Explore 6.1: two classes in part c, wait times in part d), the box under the goal holds only what is true for every part, and each part's scenario opens that part's first step, below the tabs. The finished-step line keeps the context ("Two classes took the same test. Class A: μ = 75, σ = 5. ..."). A scenario in the box above the tabs reads as belonging to the whole activity, so a student cannot tell which part it is for (decided 2026-10-12). This narrows the frame rule above only for widgets whose parts use different scenarios; a single scenario still sits under the goal box. The same idea as the CYU rule that what every part uses goes above the tabs and what one part uses goes inside it.
  - Focus rings on what the widget focuses for the student (feedback, a new step, the ending) are teal `#0A5C6C`, and green `#186c3d` on correct-answer feedback, including a shown answer, as in the CYUs. Never red: a red ring around a right answer reads as wrong. Red stays only for the keyboard ring on controls (decided 2026-10-09).
  - **Part tabs (decided 2026-10-13, accessibility rule 50).** In a multi-part Explore widget, Next part, Back to the part before and choosing a tab all move focus to the newly selected tab, and nothing about the part is sent to the status message; Back on Part a focuses the Objective heading, and Reset part focuses the part heading. If the tabs are rebuilt on render, put focus back on the selected tab afterwards.

- **An Explore the Concept widget is never turned into a CYU** (decided Oct 2026): a widget with checked questions and nothing to explore is a Practice, Think Statistically or Play widget and follows the rules for its type. Three named exceptions, decided by the author on 2026-10-08: Interactive 1.2 *What Does Zero Mean?* became CYU 1.2b, Interactive 1.4 *What Are They Actually Measuring?* became CYU 1.5a, and Interactive 2.2 *What a Word Cloud Cannot Tell You* became CYU 2.2c. Do not turn any of them back into an Explore widget, and do not treat them as a precedent for converting any other widget.

**It does what its type claims only if** (check every widget of the type against its list; a widget that fails is fixed or re-sorted, never just relabeled):

| Play | Discover | Practice | Think Statistically |
|---|---|---|---|
| A decision every round | Every part needs a change before its question | The student makes every decision | The context decides the answer |
| The result shows why, on screen | The answer comes only from what was observed | The method is never handed over | Feedback names the reason in this context |
| Score, rounds and cheers | "What you found" names the big idea | One decision per step | More than one scenario |
| Answer readable at a glance | Nothing to calculate by hand | Show answer after a wrong try; Try another gives a new scenario with fresh numbers | Correct-answer feedback only when it is chosen |

**Goal wording by type (decided 2026-10-10).** The goal sentence's first verb tells the student what kind of work the widget asks for, so each type has its own verbs and pattern. A goal that opens with another type's verb means the goal is written wrong or the widget has the wrong type: fix one or the other, never just reword it. Calculate is the exception: a calculator has no goal sentence, only its How to Use This Tool steps (decided 2026-10-10). **The book's own verb comes first:** when the book names the skill in an example title (Example 1.3.6 "Identifying Parts of an Experiment"), the goal uses that verb ("Goal: Identify the parts of an experiment in each study."), even when it is not in the type's list (decided 2026-10-10).

| Type | Where the goal sits | Verbs | Pattern | Example |
|---|---|---|---|---|
| Play | How to Play box, "**Goal:**" line | game actions: sort, pick, call, place | "Goal: [game action] in each round. Get [N] or more right to win the trophy." | 4.2: "Goal: Sort 8 pairs of events correctly. Get 6 or more right to win the trophy." |
| Discover | one-sentence Objective | investigating: Find out how, Find out whether, See what happens to | "Find out how [what the student changes] affects [the concept]." | "Find out how the sample size affects the shape of the sampling distribution." |
| Practice | one-sentence Objective | the procedure, from the book's objective: organize, construct, find, calculate, write | "[Procedure verb] [the result] from [the starting point]." | 2.1: "Organize a data set into a frequency distribution." |
| Think Statistically | Instructions box, "**Goal:**" line | judging: decide, judge, determine | "Goal: Decide [the judgment]." Add ", based on [what a statistician weighs]" only when it does not hint at the answer (decided 2026-10-10): 2.2 and 2.3 keep it; 1.1 leaves it out, because naming what to weigh there gives the answer away. | 2.2 and 2.3: "Goal: Decide which graph best answers each question, based on the type of data and what the question needs to show." |

**Scenarios and the end button by type (decided 2026-10-10).** Whether students pick the scenario follows from what the type teaches. "Start over" is retired on Explore widgets, because it reads as redoing the same questions.

| Type | Scenario | End button | Why |
|---|---|---|---|
| Practice | Given (dealt at random); no scenario menu | **Try another**: a new scenario with new numbers | The skill is the procedure; fluency comes from repeating it with new data. Same label as the CYUs. |
| Think Statistically | Picked from the Scenario menu | **Try another scenario**: the next scenario not yet finished, in menu order (after all are finished, simply the next one). The menu stays. | The judgment depends on context, and choice engages (UDL). The lesson is that the reasoning carries over to a new setting. |
| Discover | Picked from the menu; switching is part of the exploration | None when there is no fixed end; **Try another scenario** when the steps end | Once a pattern is found, the next question is whether it holds somewhere else. |
| Play | Each round has its own setting | **Play again** | The game keeps its own words. |
| Calculate | Optional menu of real situations, named by the situation; opens on the first | None | A calculator has no end; students change values as long as they like. |

**Think Statistically layout (decided 2026-10-10; model Interactive 2.2 Matching Graphs to Questions).** Every Think Statistically widget looks and works alike. The design follows the goal: a student reads a real situation, makes one judgment at a time, and says why.
1. Banner with the Think Statistically tag.
2. **Instructions** box first: the Goal line (see **Goal wording by type**), then two or three short steps. Step 1 sends the student to the Scenario menu.
3. The Scenario menu, right under the Instructions. On opening it reads "Choose a scenario" ("Choose a graph" in 2.4) and **nothing else shows**: a menu-picked scenario never appears before the student picks it (decided 2026-10-10). This overrides the older rule that a control never sits above the scenario, which applied only when the scenario was already on screen. The placeholder option drops out after the first choice. The menu locks at the first Check (aria-disabled, a change snaps back) and unlocks after the last question, so a slip on the wrong menu cannot reset a scenario partway through; while locked, a note beside it reads "Answer all N questions to unlock a new scenario."
4. After the choice: the scenario, in full.
5. A row of numbered circles, one per question **in the current scenario** (display only, `aria-hidden`): a finished question turns into a green check mark, the current one is filled teal, the rest are outlined. The circles always count questions, never scenarios, and reset when the scenario changes. A finished scenario gets "✓" after its name in the Scenario menu. No progress bar and no step list.
6. The **question card**: the question ("**Question k of N.** …"), with its definition when there is one, in one bordered box (teal left border). Next question moves focus to the question, so a screen reader reads it once (accessibility rule 9); the card shows the focus ring (decided 2026-10-10).
7. The work area. When the choices are separate from the scenario (a menu or checkboxes: 2.2, 2.3, 2.4), the visual on the left shows what the student's current choice looks like (the chosen graph), and a fixed 250px column on the right holds the choice (never a typed box), then the feedback, then the buttons (Check, Next question), so the next action comes after the student reads why. When the choices ARE phrases in the scenario (1.1), use one column instead, in the order the student works: question card, scenario, feedback directly under it, Next question; a summary picture (1.1's population and sample diagram) goes inside What you found at the end, not beside the questions (decided 2026-10-10). Feedback is in the sans face at 14px, as in the CYUs. Below 620px everything stacks, and an empty visual is hidden until something is chosen.
   **Phrase style (decided 2026-10-12; models 1.1 and 1.3).** A phrase a student can click carries only a thin dotted gray underline (#5b6776), with no fill, box or padding, and a light tint on hover; every phrase looks the same, so the style never marks the answer. A found phrase keeps the body text color and takes a solid underline: the Explore teal for every part (1.3), or its diagram color when the diagram splits the parts into two groups (1.1: teal for population and parameter, blue for sample and statistic). A label above a found phrase is sentence case ("Control group"), regular weight, at the 14px floor; never all caps, bold or one color per role, which crowded the passage. The definition stays on its question card, one at a time; never all the definitions in a box at the top.
   A wrong choice shows its reason in this scenario and Show answer, and stays open; the right choice locks (accessibility rule 33) and Next question appears.
8. After the last question: **What you found** (the general rule the separate judgments add up to), teal Datum, then **Try another scenario**.
**Fewer questions than choices (lesson 2.2 walk H2, Hala 2026-12-04).** When every question in a scenario draws on the same set of choices (2.2's six graphs), deal fewer questions than there are choices, so the last question is never answered by elimination: 2.2 deals 4 questions per scenario for its 6 graphs, so three graphs are still unused at the last question. Across the scenarios every choice is still met.
When each menu item is its own scenario (2.4 Spot the Misleading Graph: each graph is a scenario), the menu is named for the item ("Graph"), the lock note reads "Answer both questions to unlock a new graph.", and the end button is "Try another graph". 2.4 has two questions per graph, the book's two-part question: "Question 1 of 2. What errors can you find in the graph?" (select, Check, feedback, Show answer), then "Question 2 of 2. What changed in the corrected graph?" (the question names its action: "Choose Corrected above the graph, then switch between As published and Corrected to compare."), answered with choices tied to the watch line (Hala 2026-12-07). Question 1 grading: a Check that is not exactly right unticks every box and gives counts only, never naming a choice; at most 3 Checks per graph, after which the line reads "Choose Show answer to see the errors."; once question 1 is complete, each choice the student ticked that is not an error is listed with its reason. The corrected graph and its description never name what changed (no "Same width…" subtitle). An **As published | Corrected** switch appears above the graph only once question 1 is answered (never before, and no separate Show button); after choosing Corrected, students flip between the two graphs, one at a time, full size. No "As published" / "Corrected" pill on the post itself: it looks like a button students cannot click. Choosing Corrected hides the feedback, so the feedback and the corrected graph are never on screen together: one goal at a time. What you found and Datum follow question 2. Each error's explanation (and each "not an error in this graph" note) is ONE short sentence naming what is wrong in this graph, no bullet dots (the check mark marks the line), so the feedback box stays beside the graph. Not a step list: the questions do not depend on each other, so steps that turn into checks (Practice) would suggest an order that is not being taught. All five Think Statistically widgets follow this layout: 1.1, 1.3 Anatomy (one column, as 1.1), 2.2, 2.3 and 2.4. 1.3 Five Ways to Choose a Sample is a **Discover** widget, not Think Statistically (decided 2026-10-10): its core is drawing a sample, drawing again and watching what each sampling method includes or misses; it keeps its parts-with-steps format and is fixed with the Discover group (parts in a new order each time, Show answer on the method choice, no hand calculation, no start screen, 14px text).

**Play rules (decided 2026-10-09; model 4.2 Addition Rule Arena):**
- The goal box is headed **How to Play** and opens with the goal of the game and what it takes to win: "**Goal:** Sort 8 pairs of events correctly. Get 6 or more right to win the trophy." Then two to four short steps.
- 8 rounds; 5 when one round has two steps. A round bar shows "Round k of N", the score and the streak.
- A round scores only when it is right on the first try, without Show answer. A wrong answer never locks (the other choice stays open); it ends the streak. A one-call game (the Showdowns) is the exception: the first call ends the round, and a miss opens the rescue panel (drag the mean, place the threshold). Once a round is answered correctly its choices lock with `aria-disabled` (accessibility rule 33).
- A correct answer gets a cheer that counts the streak ("Three in a row!"), and the result shows why on screen (the mean slides into place, the threshold is drawn, two circles overlap or sit apart).
- Use the book's own terms in everything a student reads. For outliers that is the **upper threshold** and **lower threshold** (Q3 + 1.5 IQR and Q1 - 1.5 IQR), never "fence" (decided 2026-10-09).
- Each round has a real setting. Pick settings that do not give the answer away (a variable that can come out skewed either way, not "household income").
- The ending replaces the play area: the trophy at 6 of 8 (4 of 5) with "You won the trophy!", or "So close! Get 6 or more right to win the trophy."; the final score; the best streak; a one-line takeaway only when the trophy is won; then teal Datum and **Play again**. The status message says all of it, ending with "Great job!".

**Layouts within the types.** The five layouts below describe how a widget is built; the type above says why it exists.

- **Explorer** (Discover). One screen: a one-line prompt (this is its Objective), the controls (boxes, sliders, region buttons), the figure and a result line. Nothing to get right or wrong, no steps, no Instructions box.
- **Guided discovery** (Discover). Numbered steps ask questions that are checked, beside a shared dashboard (the figure and its numbers) that every step refers to. Finished steps stay on screen, so the pattern builds up. A closing line states what was found, and the controls are handed over, so a guided discovery ends as an explorer.
  - **The hand-over is its own last part (decided 2026-10-12; model 2.3 Wealth and Health).** After the last question, Next part opens a final tab, **Explore on your own**, with no question and no check mark. Its left column holds every control and the questions to discuss; the figure stays on the right, so each change shows without scrolling (on a phone the figure comes first, the controls right under it). What you found sits under both columns; Datum celebrates on this last part, the real end. Never put the controls in a box under the figure: students had to scroll up and down to see a change.
  - **Names on a chart are never hidden (decided 2026-10-12).** Draw the Mean and Median plates first and the country or point names after them; a name that would land on a plate or on another name moves below its point or up a row. When a Find menu offers an item the current view does not plot (a country outside the 10), choosing it switches the view so the item appears, and the live region says so.
- **Step-by-step problem** (Practice). One layout for every Practice widget (decided 2026-10-10; all six follow it: 2.1, 3.3, 4.1, 4.4, 4.5, 4.6), top to bottom: (1) the **Objective** box: the one-sentence objective, then, when the widget has a definition or formula, its heading and content in the same box under a thin line ("Finding the Value of a Percentile" in 3.3, "Sample Space" in 4.1), never a separate box (decided 2026-10-10: fewer boxes); (2) the **scenario**, given at random, in one box under the Objective (left teal bar, light gray fill, thin border; the same style in every Practice widget), with anything students read off it (4.4's events, 4.6's question); (3) the numbered **steps** on the left that turn into checks as they are answered, with the data or picture on the right (one column when there is nothing to show beside them, as in 4.4); (4) once the problem is finished: the result box, **Datum**, then **Try another** at the bottom left. Nothing else: no scenario menu, no "choose a scenario" step (step 1 is the first real task), no typed-in word or value of the student's own (4.5 dropped "Type your own word" so nothing inappropriate can be entered), no Start over, Next scenario or Next level, and Try another is hidden until the end. Try another deals a scenario the student has not finished yet, at random (any other once all are finished), always with new numbers, and focus moves to the new scenario box (see **Scenarios and the end button**). The steps scaffold every decision and calculation (for example: choose P or C, find n and r, compute) and never hand over the method or the answer. A control appears only on the step that needs it, a wrong answer offers Show answer, and each finished step stays on screen, locked, with its result (no Practice widget has Back). It ends on the finished problem, not on free exploration.
  - **Practice checklist: the self-check (`__hwSelfCheck()`, lesson 4.5 walk T7, 2026-12-13).** Every Practice widget has a `window.__hwSelfCheck()` that walks each scenario in its bank through every step (a wrong value refused, Show answer offered, the right value accepted) and returns "all clear" or the list of problems; run it after every change. A bank whose words or data feed a formula also checks that no wrong method lands on the right answer for any entry in the bank. For a **distinguishable-permutation bank** (n!/(k<sub>1</sub>!·k<sub>2</sub>!·⋯), Explore 4.5), add these two lines inside the per-word loop, where `r` is the word's repeated letters as `{ n: count }` groups and `denomOf(r)` the product of their k!: `if(r.every(function(g){return g.n<=2;})) bad.push(w+': every repeat is 2, so k! equals k');` and `if(r.reduce(function(s,g){return s+fact(g.n);},0)===denomOf(r)) bad.push(w+': sum of k! equals the product');`. A word that trips either lets a student who types the counts, or adds the k! values, reach the key (LEVEL: 120/(2+2) = 30 passed the k! step; lesson 4.5 walk E1).
- **Think Statistically layout.** See **Think Statistically layout** above (Instructions first, then the Scenario menu reading "Choose a scenario" with nothing else shown, then after the choice the scenario, the question card and the work area). There is one way to drag. The choices stay clickable until the correct one is chosen, and feedback for the correct answer appears only when it is chosen. Choices follow **Writing the choices** (complete statements, parallel pairs).
- **Game** (the Play layout). Keeps its fun: emoji, characters or mascots, score, streak, cheers and rounds. That is the point of the game. It shows the scenario itself, not abstract clicks: the real setting with its people, a screen showing the live quantity, and counters for the numbers that decide the question. The answer is readable at a glance (a share read against the required threshold), never by counting items on a graph. A reward track ends at a trophy in every scenario. Emoji are decoration and hidden from screen readers (accessibility rule 10), and a cheer shown on screen is also said (accessibility rule 21).

**Send-off (decided 2026-10-09).** At the very end of a long Explore widget, a little confetti and Datum appears in teal with a party face and "Great job!" (body `#0E7C90`, feet and arms `#0A5C6C`). Datum is not part of the steps and is not mentioned in them. The picture is hidden from screen readers; "Great job!" is also said (accessibility rule 21). Reference: Explore 5.3 Poisson. This is the Explore send-off only; it never replaces Datum's reward in a CYU.

If a draft fits none of the five types, or its goal does not match its layout, say so and ask before building.

### Figures by widget type

- **CYU.** A figure may do one of three jobs: (1) show the question, never the answer; (2) be the answer choices; (3) appear with the feedback, to explain the answer.
  - Leave it out when the question doesn't need it.
  - Leave it out when picturing the question is part of the skill being practised (for example, working out that "greater than 1.2" means the area to the right).
  - When it isn't clear whether a figure belongs, or which job it would do, ask before building it.
- **Explorer.** The figure is the subject. It is always on screen and redraws as the controls change. Its description states the current state, including the result (nothing is being assessed, so there is no answer to give away).
- **Guided discovery.** One figure is the dashboard for every step.
  - When a step asks for a value students must work out themselves, nothing on screen shows that value until they answer.
  - When a step asks them to read a value off the dashboard, the dashboard may show it: the point is the comparison (6.5 Normal Approximation asks for the error at three settings so students see it shrink).
- **Step-by-step problem.** One figure for the problem, updated as steps are answered. It never shows a value a step asks for until that step is answered.
- **Think Statistically.** The figure shows what the student's current choice looks like (the chosen graph), or the question itself; it never shows which choice is right.

**Nothing names an answer before the step that asks for it (every Explore widget, decided 2026-10-10).** Before a step is answered, check everything the student can read: the Objective and its question list, the step's own text, the labels on the figure, and the wrong-answer feedback. A term or label that states a conclusion appears only after the step where the student reaches that conclusion.
- *Example (1.2 Elevation):* the Objective asked "What changes when height is measured from a true zero?", which told students that sea level is not one. The figure labeled the center of the Earth "True zero" before students decided it was one. A step stressed "282 ft *below* sea level" right before asking "Is sea level a true zero?". Fixed: the question names the center of the Earth, the label reads "Earth's center" until the student answers "Is the center of the Earth a true zero for height?", and the stem only asks the question.
- **Game.** The figure is the scenario: the setting, the live quantity and the counters. It never shows the answer before the student decides.

Every figure, in every type, follows `hawkes-widget-accessibility`: a description that matches the picture, hidden and rebuilt whenever the figure changes (accessibility rule 3), and, in an explorer, one short line announced after each change (accessibility rule 47). In a CYU it also follows **Question integrity**, rule 6.

## Technology Instructions button (Function Finder popup)

CYU and worked-example widgets whose answer comes from a **calculator function** carry a
`Technology Instructions` button in the header. Clicking it pops up the hosted **Function
Finder** (the "Technology Instructions" tool) filtered to the exact function the widget practices,
so a student who forgets the TI-84 / Excel / Desmos / R / Minitab / … syntax can get it without
leaving the question.

**Include it** whenever the answer is produced by a tool function. **Omit it** for concept-only
checks with no computation (e.g. "is this normal / Poisson / hypergeometric or not?",
identify-the-distribution, or a pure z-score formula conversion) — there is no function to show.

**Table, Technology Instructions, or both (decided Oct 2026).** Follow the method the book section teaches:
- The section teaches a table lookup → the table button only (`Standard Normal Table`; CYU 6.2b is the reference).
- It teaches a calculator or software function → `Technology Instructions` only (CYU 6.5a).
- It teaches both → both buttons, stacked on the right of the title bar with the table on top (see **Title bar (style C)**).
- No computation → neither (CYU 6.2a).

The table pop-up's name and keyboard behaviour are accessibility rules 34, 36 and 51: the table names itself once in a visible caption (bold name, then how to read it), the title bar stays empty for the table, and the table fills the pop-up. The same standard holds for every reference table (t, chi-square, critical z-values, minimum sample size; CYUs 7.3b, 8.3b to 8.5c). Either button may pulse to draw the eye, but the pulse runs twice and stops (accessibility rule 48).

**The 99% critical z is 2.576, never 2.575 (Hala, 2026-11-05).** The BEG book is changing its table value for z with 0.005 in each tail (99% confidence, two-tailed alpha = 0.01) from 2.575 to 2.576. Every critical-z table a widget shows, every LEVELS row it computes from, and every solution, feedback or screen-reader line that states it uses 2.576. The other rows stay as the book prints them (1.28, 1.44, 1.645, 1.96, 2.33). A widget that picks the confidence level at random computes its answer from the table row, so after the change test the 99% path: the key matches the book method with 2.576, no choice collides with the key, and any guard that keeps answers off a rounding line still passes for every fixed 99% scenario. The ten CYUs that carried 2.575 (8.1b, 8.3b, 8.4b, 8.4c, 9.1a, 9.1b, 9.2a, 9.4a, 10.2a, 10.3a) were changed on 2026-11-05. Never add a line that says what "the textbook" does: the book is changing (Hala, 2026-11-04).

**How to add:** paste `assets/tech_instructions_button.html` just before `</body>` and set the one
`QUERY` variable near the top of its script. Everything else — button, modal, scoped styles,
open/close, Esc + backdrop-close — is in the partial. It renders a white pill with navy text in the
header and is **frame-safe**: the popup is `position:fixed` and fills the iframe's own viewport, so
it fits the GT embed frame, a resize-listening iframe, and a from-disk open alike WITHOUT
growing the widget at all (verified: a 396 px modal inside the frame).
Do NOT grow the widget or post a taller height to open the popup — that would violate the fixed-frame
constraint above.

**Set `QUERY` to the function or topic the widget uses:**
- One function → `QUERY = "op=<slug>"` (the finder hides its search bar and shows just that card).
- A whole distribution → `QUERY = "topic=<Topic>"` (shows every tool in that family — use when the
  widget mixes P(X = x), P(X &le; x), tables, etc.).
- A whole section → `QUERY = "section=<x.y>"` (shows every tool for that book section — use when the
  widget covers several different functions from one section; CYU 6.5a uses `section=6.5`).

Common mappings (BEG ch. 5–6):

| Widget covers | `QUERY` |
|---|---|
| Standard-normal area, normal probability, continuity correction | `section=<x.y>`, the lesson's section (`section=6.2`, `section=6.3`, `section=6.5`, `section=7.2`). The Finder has no `op=` slug for these; eb6fe3bc7 moved all four CYUs to section filters (corrected 2026-12-05, lesson 6.3 walk) |
| z from a given area | `op=inverse-normal` |
| Binomial probability (any of P(X = x) / P(X &le; x) / table) | `topic=Binomial` |
| Poisson probability | `topic=Poisson` |
| Hypergeometric probability, mean &amp; SD | `op=hypergeometric-distribution` |
| Expected value &amp; SD of a discrete distribution (1-Var stats with probabilities) | `op=descriptive-statistics-one-variable` |

Slugs are `slugOf(function name)` (lowercase, non-alphanumeric → `-`); when two functions share a
slug the finder appends `-2` (e.g. binomial P(X &le; x) = `binomial-probability-p-x-x-2`). Prefer a
single-function `op=` unless the widget genuinely spans a whole family (`topic=`) or several functions from one section (`section=`). The finder's host is the same
canonical Azure host as the **Hosting** section — the partial keeps it in ONE constant, and the popup
URL appends `&compact=1` (compact embed mode). Change the host in one place on migration, exactly like
the QR base.

## HTML build rules (non-negotiable)

Start from `assets/skeleton.html` and fill it in. The skeleton already encodes the document shell, the example header, and the iframe auto-resize. For a CYU/example that uses a calculator function, also append `assets/tech_instructions_button.html` before `</body>` (see **Technology Instructions button** above).

**Document shell**
- Full document: `<!DOCTYPE html>`, `<html lang="en">`, `<head>` with `<meta charset="utf-8">` AND `<meta name="viewport" content="width=device-width, initial-scale=1">`. The viewport tag is what makes it size correctly on phones — without it, mobile browsers render at ~980px and shrink everything (the "looks tiny on the phone" bug).
- `<title>` = the example title.

**PURE-ASCII source — critical.** Never put raw multibyte characters (μ, σ, ×, —, ·, en/em dashes) directly in the file. The GT CMS / hosts can serve as Windows-1252 and mangle them into mojibake ("Î¼ â€" Ïƒ"). Instead:
- In HTML text: use entities — `&mu;` `&sigma;` `&middot;` `&mdash;` `&minus;` `&times;` (or numeric `&#956;` etc.).
- In JavaScript / canvas strings: use `\uXXXX` escapes — `'μ − σ'` for "μ − σ".
- After building, verify with: `grep -nP '[^\x00-\x7F]' file.html` → must return nothing.

**Conformance to the Word-doc style guide** (the source of truth for Gutenberg HTML files)
- Example title: `<h3>Example X.Y.Z: Title In Headline Caps</h3>` — colon after the number, headline-style caps. Wrap the widget in `class="example"`. (`class="example completion"` for completion examples.)
- Lesson/section titles (`<h1>`/`<h2>`) carry NO numbering or lettering.
- Solution: a SINGLE `<p class="solution">Solution</p>` for the whole example, even multi-part — never one per part, no colon, not plural. An interactive explorer usually has NO Solution block at all (its tabs/lenses are exploration, not a worked solution); if you must show the worked solution, it's one Solution header with parts beneath.
- Other documented classes when they apply: `table-data`/`table-stat` (tables), `aside role="note"` (blue note), `div class="cautionBox"` (red caution), `<kbd>`/`<samp>` (calculator input/output), `<p class="source">` (citations).

**Math**
- Symbols in PROSE → native MathML, no MathJax dependency: `<math xmlns="http://www.w3.org/1998/Math/MathML"><mi>&#956;</mi></math>`. Renders in all current browsers; degrades to showing the glyph as text otherwise.
- Math generated at RUNTIME (anything built from random values) → the `M` builder; see **Question integrity**, rule 4.
- Symbols painted on a `<canvas>` (axis labels, μ−σ markers) → **cannot** be MathML; draw them as `\uXXXX` glyph strings. They are part of the figure, like labels baked into an image.

**Displayed math (decided Oct 2026).** Math goes on its own line when it is hard to read inside a sentence; a short expression stays in the sentence.

- **Stays inline:** a single expression with no fraction, such as P(z < 0.75) = 0.7734 or x = 54.
- **On its own line:** any expression containing a fraction, and every worked solution with more than one step.
- **One step per line.** A chain with several equals signs is split at each equals sign. The first line holds the starting formula; each later line begins with "=":

      z = (x − μ)/σ
      = (54 − 60)/4
      = −1.50

  Every line has the same indent, so the equals signs do not line up under one another. Do not line them up: that would need a math table, which accessibility rule 49 allows only inside the hidden visual math.

  Each fraction is stacked with `M.frac` at display size; the slashes here are shorthand only (accessibility rule 15).
- **Left-aligned with an indent**, never centred: `#hw-cyu .hx-disp{ display:block; margin:6px 0 6px 1.5em; text-align:left; }`. An Explore the Concept widget uses the same rule under its own wrapper id (`#hw-x .hx-disp{ ... }`, or whatever id the widget is scoped to). Each line is its own `.hx-disp` block built with its own `M` call (the builder is not hand-edited).
- **Answer choices stay inline.** Display lines are for prompts, feedback and worked solutions. Inside a choice tile, a fraction is stacked at display size but stays in the line.
- **Wrong-answer feedback stops before the final line.** A chain in wrong feedback ends at the formula or a middle step, never the value (**Question integrity**, rule 3).
- **Check the height.** Stacked steps make feedback taller. The card grows with them (flexible height, no floor): open the tallest part with its feedback showing and check that nothing runs off the card at 320 and 375 px; never shrink type below 14px.

Accessibility for displayed math: accessibility rule 49.

**Fonts** — web-safe / system only, no external font downloads:
- Serif (body, prompt, figure labels): `"HwLiningDigits", Georgia, "Times New Roman", serif`, with the digits-only `@font-face` in **Question integrity**, rule 5.
- Sans (UI, controls, title): `system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`.
- If the platform standardizes on a specific face, set the widget text to match it or to `font-family: inherit` for embedded use (but keep an explicit stack for the standalone QR page).

**Styling & responsiveness**
- These self-contained files are exempt from the "no inline styles" Best-Practices rule (the Word doc governs them), so a scoped internal `<style>` is fine. Scope ALL CSS under a unique wrapper id (e.g. `#hw-explore`) so it can't collide with the host page.
- **Colour contrast** (4.5:1 for text, 3:1 for icons, axes and control borders, and the retired greys): see **Contrast** in `hawkes-widget-accessibility`.
- Fluid widths (max-width container, `margin:0 auto`), a mobile breakpoint, and any `<canvas>` must redraw to its container width (read `clientWidth`, handle `resize`, scale by `devicePixelRatio` for crispness). Keep a fixed y-scale on data plots so heights stay comparable as sliders move.

**iframe auto-resize** (already in the skeleton): the widget posts its content height to the parent so an embedding iframe can size itself. Guard with `if (window.parent === window) return;` so it's a no-op when opened standalone.

**Verify before delivering**
- `grep -nP '[^\x00-\x7F]' file.html` → clean (no output).
- Extract the inline script and `node --check` it → no syntax errors.
- Then run every check under **Verify before delivering** in `hawkes-widget-accessibility`: contrast, the audit, and the behaviour suites.

## Embed frame — NOT a hard constraint any more (corrected Aug 2026)

**The old rule in this section was wrong twice over, and the second version did
real damage.** It said the Embed/HTML block "does NOT honor a height field" and
that "the Dimensions Width/Height fields silently do nothing", and concluded:
design every widget to fit `≤ ~470px` tall. Both halves are false.

- **GT's Embed Media block has a working Dimensions control** — Width × Height
  with an Apply button. Height is settable. Whatever number you set becomes the
  iframe's `height` attribute.
- **Width is a standard 740px, not a moving target.** Every learn-screen widget
  declares `max-width:740px` and is meant to REACH it, so CYU, Interactives and
  OT are the same width as each other in a lesson. The card still shrinks below
  740 in a narrower frame (a tab block, a phone, a QR scan) — what changed is
  that 740 is the number to design to, not a ceiling to stay under. The `744`,
  `712`, `660`, `568` and `534` figures this skill has carried at various times
  were each one snapshot of a container that moves; 740 is a decision instead.

**What that cost.** Designing to a 470px ceiling meant shrinking type to fit.
Six BEG4 interactives ended up with figure labels at **8–10px** — Mean vs Median
Showdown reached 8px, Balance Point 9px — against a Learn body size of ~14–16px.
That is a legibility and accessibility defect, and it was self-inflicted by this
section. Fixed Aug 2026: every size under 13px scaled up one step across 13
files, and the six regained `min-height: 470 → 560`.

### 14px, not 12px — the Learn-screen target (2026-09-08)

This section used to say "nothing below 12px", which is the floor the **August
19 audit** measured against — all 288 of its type-size findings are text *below*
12px. But a floor is not a target, and with only a floor written down the corpus
drifted onto it.

**To be clear about provenance:** the BEG4 accessibility testing spreadsheet does
NOT specify a type size. Its only size findings are that images and graph
elements are *too large* (systematic 32) and the Z-labels on the 6.2 graph. 14px
is a house decision here, made because it matches the Learn screen's own body
text — not a finding handed down from testing. Record it as ours.

Measured across ch01–ch06 on 2026-09-08, before any sweep:

| Family | Most common sizes |
|---|---|
| Interactives | 13px (98 declarations), 12.5px (88), 12px (74), tailing to 9.5px |
| Check Your Understanding | 12.5px (151), 14px (117), 12px (98) |

CYU is already close to 14. **Interactives are the family that lagged**, and they
are the ones to sweep. `Interactive_1.2_What_Does_Zero_Mean` (ch01) is the first
built to 14 throughout and is the reference: its card floor went 420 → 530px in
the process, which is the trade this section already demands — raise the height,
never shrink the type.

Two things learned doing it:

- **An uppercase micro-label does not survive the bump.** Set in caps at 14px a
  section label shouts. Drop the `text-transform:uppercase` and keep the weight.
- **Re-run `check_contrast.py` after the bump, not before.** Nothing about the
  ratios changes, but a colour that was only ever used at 12px in a corner is
  suddenly body text, and it is worth confirming which surface it lands on.
- **`check_contrast.py` reads `var(--x)` colours (lesson 6.1 walk T1,
  2026-12-05).** It resolves each custom property from the file's own
  declarations (`:root`, the `#hw-*` wrapper, the rule itself; chains and
  `var(--x, fallback)` followed). A finding that exists only through a `var()`
  prints as `WARN  var` and does not fail the run. Explore 6.1's tabs
  (`color:var(--accent)` = `#0E7C90` on `#f2f5f8`, 4.46:1) were passed before.

### Writing the choices (what the 1.2 review cost)

Five defects, all found by a reviewer rather than by a tool, all cheap to avoid:

- **Never put the right answer in the same place every time.** Word choices are dealt in a random order once per round (kept while the student moves between parts, dealt again for a new scenario). Yes and No keep their order, and number choices are listed from smallest to largest (see rule 1 above for keeping the right number's position balanced). Found 2026-10-10 in Explore 4.3 and 5.1, where the right answer was always the first choice.

- **Every option must be a complete statement.** "Nothing &mdash; the scale stops
  at 400" is meaningless read on its own, and read on its own is exactly how a
  student meets it after the prompt scrolls out of view. Write "A score of 0 is
  impossible; the section scale stops at 200."
- **Every scenario needs a setting and enough of the scale for the numbers to
  mean anything.** "One student scored 1200" is not a question &mdash; 1200 out of
  what? Give the range in the stem: "The SAT Math section is scored from 200 to
  800."
- **Make each option pair strictly parallel, or length becomes the answer.**
  Measured on the 1.2 build before the fix: the correct answer was the longer
  tile in **8 of 10** scenarios, so always clicking the longer one scored 80%
  without reading. The fix is the same sentence with and without "not"; since
  the "No" answer is correct in half the items, the longer option is then correct
  exactly half the time. Check it, don't assume it.
- **Check the numbers against the world, not just the arithmetic.** A 12-minute
  mile is fine in a PE class and impossible at a track meet. A 40&deg;F high does
  not happen in Phoenix. A 600 SAT total is roughly the 1st percentile.

And one that only shows up in the tutor text: **for an interval variable, say
what a true zero WOULD look like.** Telling a student sea level was chosen leaves
them where they started; telling them that measured from the Earth's centre the
same two overlooks differ by 0.0001 shows what the real ratio is and why the 2
was never about the mountains. Kelvin for temperature, questions-correct for a
scaled score, years-elapsed for a calendar year, elapsed time for a clock.

### Design rules now

| | Rule |
|---|---|
| Width | **`width:100%; max-width:740px` — BOTH, always.** `max-width` alone does nothing: the card is a flex item of `body{display:flex}`, and a flex item sizes to its CONTENT, so the card stops wherever its content stops and 740 is a number that never happens. Most widgets hide this because four sentence-length choice buttons or a nine-tool tab strip push the card out to 740 anyway; a widget whose content is narrow (a short prompt plus figures) renders visibly narrow beside its siblings while every declaration in it says 740. Found Aug 2026 on CYU 2.2a; 211 of 220 widgets were missing `width:100%`. **`max-width:740px` is the STANDARD, and it is a target.** Every learn-screen widget takes it — CYU, Interactives, and Other Technologies alike — so the three families line up when a student meets them one after another in a lesson. No fixed `width`; the card still shrinks below 740 on a narrow frame. Corrected Aug 2026: this row read "744px as a CEILING, never a target", which is why widgets shipped with inner figures capped well under the card and 50px of dead space down each side. Retarget swept 220 widget files and the three Finder iframes to 740. |
| Height | **Flexible: no `height` and no `min-height` floor on the card** (decided by Hala; 58 CYU floors removed 2026-12-01). The content sets the height on every page and the widget posts it to the frame (`hw-resize`). A fixed `height` clips; a floor leaves blank space under a short page. |
| Type | **14px is the floor for anything a student reads.** It matches the Learn screen's own body text (~14–16px); type a step below that reads as a caption on the page it sits in. **12px is the absolute hard floor** — a remediation target, not a design choice. Figure micro-labels may go to ~10px only when the figure genuinely has no room. Never shrink type to hit a height budget — the height is flexible, so let the card grow. |

### Page padding belongs to `body.hw-standalone`, never bare `body` (Aug 2026)

The skeleton shipped `body{padding:18px 14px}` unconditionally. That spends
**28px of a 744px embed and pins the card at 716px**, so a widget that correctly
declares `max-width:744px` still reads as narrow inside its own frame — the
ceiling is never reached, and the symptom looks like a width bug in the widget
rather than in the shell.

The padding exists for the **standalone** view — opened from a printed QR or from
disk — where the card would otherwise touch the window edge. In an iframe the
frame already supplies the margin. So it is conditional:

```css
body{ padding:0; }
body.hw-standalone{ padding:18px 14px; }
@media (max-width:480px){ body.hw-standalone{padding:10px 8px;} }
```
```js
if (window.self === window.top){
  root.classList.add('standalone');          /* height:auto, page scrolls */
  document.body.classList.add('hw-standalone');   /* shell supplies the margin */
}
```

Same frame test as the height rule above, and for the same reason: a width media
query measures the frame, not the device.

**Auditing this across the corpus — read before you sweep.** The page shell is
NOT the only rule matching `body{`. Every file also carries the reset
`html,body{margin:0; padding:0;}`, and a naive `body\s*\{` scan matches THAT
first and reports `padding:0` — clean — for a file that is actually broken. A
sweep in Aug 2026 was reported as "25 files affected" on exactly that mistake;
the true count was one. Parse the rule whose selector list contains a bare
`body` **and** whose declarations paint the page (`background`, `100vh`,
`justify-content`), and spot-check a few results by eye before trusting the
total.

**When you raise a widget's height, raise the GT Dimensions height to match.** The
CSS floor and the embed height are two separate numbers, and if they disagree you
get either dead white space or a cropped widget.

Both spacings of the width declaration exist in the corpus (`max-width:712px` and
`max-width: 712px`). **Sweep with a pattern, never a literal string** — a literal
replace silently missed 22 of 37 files during the Aug 2026 retarget, and the
verification grep shared the same blind spot and reported all-clear.

### Standalone (QR) vs embedded — height must adapt

A widget is reached **three** ways and a fixed height is right for only one:

| Context | Frame | Correct height |
|---|---|---|
| Embedded in the GT / Learn iframe | flexible | the content's own height, posted to the frame on every change |
| Opened standalone from a printed QR | none | `height:auto`, the page scrolls once |
| Opened from a **section QR**, via a Finder modal | the Finder's iframe | the Finder sizes the frame from the height the widget posts |

The third row is the one that gets forgotten, and it is the one the **section QR**
takes: the printed section QR points at `Sections/chNN/Section_x.y.html`, which hands
off to a Finder, which opens the widget in a **modal iframe**. There
`window.self===window.top` is false, so `.standalone` never applies and the widget
cannot size itself. **The embedder must listen.** See "Finder modal" below.

Detect the **frame**, not the screen size:

```css
#hw-<id>.standalone{height:auto;overflow:visible}
```
```js
if(window.self===window.top){var _s=document.getElementById('hw-<id>');if(_s)_s.classList.add('standalone');}
```

A width media query cannot do this job. An iPhone **Pro Max (430px)** showed white
space plus an inner scrollbar while a standard iPhone (~390px) was fine, purely
because 390 falls under a `max-width:420px` breakpoint and 430 misses it. Raising
the breakpoint only moves the guess, and it cannot clear tablets without also
firing on a 608px tab embed, where `height:auto` would push content past the
iframe and clip it. `window.self===window.top` answers the real question and needs
no number.

Keep the postMessage resize code — it makes the widget correct in a Custom-HTML
iframe that listens — but it is not what makes the GT embed work (the Embed block
does not listen yet; see "GT auto-resize message" below).

### GT auto-resize message (Dec 2026) — every widget sends it

GT's note "Auto-resizing widgets in the HTML pattern" (2026-12-03): the GT page
listens for `{type:'widget:resize', height}` and may send `{type:'widget:request-height'}`.
GT built it for the **HTML pattern** only. Our widgets sit in **Embed Media**
blocks (live link to the Azure site), which still use the Dimensions height (tested
live 2026-12-03: widget reported 622, Embed frame stayed 480; the HTML pattern did
resize, 164 -> 365 -> 164). Hala asked GT for the same listener in the Embed block, so
**every widget carries the GT block now**, ready for when GT ships it.

The block is the last `<script>` before `</body>` (`assets/skeleton.html` has it; the
OT generator writes it). It is one shared text, kept by
`hawkes-interactive-html/scripts/add_gt_autoresize.py`
(idempotent; run it on any widget built without the block). Inside a frame only, it:
- sets `html,body{height:auto!important;min-height:0!important}`. Inside a frame that
  is sized to the content, `min-height:100vh` / `height:100%` mean "the frame", so the
  page could grow but never shrink, and GT would read back its own frame height;
- posts `widget:resize` with GT's measure, `Math.ceil(document.documentElement
  .getBoundingClientRect().height)`, with **no padding** (the +12 our Finder message
  adds would make a listening frame creep taller on every round), on load, on every
  size change (ResizeObserver on `<html>`) and when GT sends `widget:request-height`.

Keep the `hw-resize` / `hwExplorer` posts as they are: the Finders read those.
Do not set the GT block's Dimensions height to anything special: it is the start
height and the fallback, not a cap (GT caps at 20,000 px).

### Finder modal — the embedder must listen (Aug 2026)

The widget half of this has always worked: all 167 BEG4 widgets post their height,
in one or both of these shapes.

```js
window.parent.postMessage({type:'hw-resize',    height: v}, '*');
window.parent.postMessage({hwExplorer:'height', value:  v}, '*');
```

**FIXED — all three Finders now listen (verified Aug 2026).** Each carries the
listener below plus `lastPostedHeight`, `eframeFloor()`, and a `flowFrame()` that
injects `#hw-otech{height:auto}` into the widget document. The `470px`
(Interactives, CYU) and `432px` (Other Technologies) still in their CSS are the
DESKTOP FLOOR, not a ceiling: the frame is set to
`Math.max(eframeFloor(), lastPostedHeight)`, so a widget posting 600 gets 600, and
the floor drops to 0 under `max-width:820px` because the mobile sheet hugs the
frame. **Do not "fix" these Finders again** — read them first. This paragraph
previously read "None of the three Finders listened", which survived the fix and
has since sent at least one build off to rebuild working code.

The history it describes was real: a hardcoded frame is a short window onto a
taller document, which is what a student saw after scanning a section QR — correct
content, wrong height, scroll-within-scroll. It cropped the six interactives raised
to `min-height:560/570px`, and cropped every OT widget by the 48px between the
432px frame and the 480px widget.

Any NEW page that embeds a widget must carry this listener:

```js
window.addEventListener('message',function(ev){
  var f=$('eframe');
  if(!f||!ev.source||ev.source!==f.contentWindow) return;   // ignore other frames
  var d=ev.data; if(!d||typeof d!=='object') return;
  var h=(d.type==='hw-resize'&&d.height)||(d.hwExplorer==='height'&&d.value)||0;
  if(h) f.style.height=Math.max(floor,Math.ceil(h))+'px';
});
```

Four things this needs to get right:

- **Clear the measured height on open** (`f.style.height=''`), or a tall widget's
  height leaks into the next one the student opens.
- **The sheet hugs the frame.** On mobile `.embox` is `height:auto;max-height:100dvh`,
  **not** `height:100dvh`. Locked to `100dvh` the sheet is full screen whatever is in
  it, so a widget shorter than the phone leaves an empty band — and the *same* band on
  every widget, since only the content varies. That symptom reads as "the window is
  fixed for all widgets"; the sheet is the cause, not the frame.
- **Floor of 0 on mobile**, the desktop CSS number above `820px`. Once the sheet hugs
  the frame there is nothing to fill. Flooring the frame at the visible area to close
  the band above does not work — it only recolours it from the `.embody` grey to the
  frame's white.
- **The modal must be a real flex scroller** — `.emhead{flex:0 0 auto}` and
  `.embody{flex:1 1 auto;min-height:0}`. Without `min-height:0` a flex item refuses
  to shrink below its content, so a tall iframe pushes the header off the top
  instead of scrolling under it.

**A width media query inside a frame measures the frame, not the device.** The modal
frame is roughly `deviceWidth - 18`, so a widget whose escape hatch is
`@media (max-width:420px)` flows on a 430px Pro Max (~412px frame) and stays clamped on
a **440px iPhone 16 Pro Max** (~422px frame). Interactives and CYU are safe here only
because they use `min-height` rather than a fixed `height` — this is the concrete payoff
of the `min-height` rule above. `#hw-otech` is not, and the Finder has to unclamp it by
injecting a rule into the frame document; see the same section in
`hawkes-other-technologies-widget` for the code. Test at **440 × 956** and
**430 × 932**: if only one is right, the breakpoint is still deciding the outcome.

CYU widgets post a *larger* height when their Technology Instructions popup opens
and the natural height when it closes, so the frame must be free to shrink as well
as grow. Don't clamp it with a `min-height` in CSS.

**Being unclamped is not enough — the frame must clear the widget's DOCUMENT, not
its root.** Interactives and CYU flow, but they are sized from the height the
widget posts (`root + 12`), and the document runs several px taller than the root;
`#eframe` is `box-sizing:border-box` with a 1px border, which eats 2 more. A frame
even 5px short leaves the iframe's own document a small scroll range, and on iOS
the touch goes to that document, moves 5px, hits its end, and never chains out to
`.embody` — the student swipes over and over and the panel barely moves. Measured
Aug 2026: all eight OT panels sat 5-6px short; CYU and Interactives share the
identical Finder height code, so patch all three. The fix is a convergence loop
(`fitFrame()`) plus a `ResizeObserver`, because a CYU popup and late-decoding
images both change the height after `load` — full code and the verification
procedure in `hawkes-other-technologies-widget`, "A frame 5px short is a MOBILE
bug". A desktop browser cannot reproduce it at any width: a mouse wheel over an
iframe chains to the parent, touch does not.

### Never put `about:blank` in `srcdoc`

All three Finders shipped this in `closeEx`:

```js
$('eframe').srcdoc='about:blank';     // WRONG
```

`srcdoc` takes its value as **HTML source**, so the frame renders a document whose
body is the literal text `about:blank` — and because **`srcdoc` outranks `src`**, every
later `$('eframe').src=WIDGETS[id]` in `openEx` became a no-op. The symptom is
distinctive: the first widget opens fine, then every widget after it shows a blank
panel reading "about:blank" until the page is reloaded. Use:

```js
f.removeAttribute('srcdoc'); f.src='about:blank';
```

`build_finders.py` already rewrites `$('eframe').srcdoc=WIDGETS[id]` to `.src=` on the
**open** path — the close path was missed, which is how this survived. If you add a
`srcdoc` anywhere in a Finder, clear it before setting `src`.

Reference builds: `CYU_3.2a_Choosing_a_Dispersion_Formula.html` and
`CYU_3.2b_Coefficient_of_Variation.html`. CYU never suffered the squeeze, because
its card never had a fixed height. (Its old 460px floor was removed 2026-12-01: the
height is flexible, see the Height row above.) All 21 CYU files sit at a 12px floor.

## Title bar (style C) -- CYU and Interactives (decided Oct 2026)

Both families open with the same title bar so they read as one feature, and
the PRINT margin note beside the example uses the same icon, label and title.
This replaces the old bars (a bare `Check Your Understanding` line on CYUs, and
the widget title alone, sometimes with an emoji or an `Interactive:` prefix,
on Interactives). Any older rule in this file that says the CYU header is
"literally Check Your Understanding" is superseded by this section.

| | CYU | Interactive |
|---|---|---|
| Bar colour | `#125A9B` (CYU family) | `#0E7C90` (Interactives family) |
| Badge icon | check mark | pointer with click rays |
| Line 1 (label) | `Check Your Understanding` | `Explore the Concept` |
| Line 2 (title) | the `<title>` text after `Check Your Understanding: ` | the widget's own title |

The print side menu shows a lighter teal (`#0F8EA6`). Do NOT use it on a bar:
white text on it is about 3.8:1 and fails AA at the title size. Keep `#0E7C90`.

**Layout.** A 40px white rounded-square badge (radius 9px) holds the icon in
the bar colour; to its right, the label at 17px bold over the title at 14px
semibold, both white, system sans. Bar padding `8px 16px 8px 10px` (CYU
`8px 18px 8px 10px`). Right-side items stay on the right: the CYU table and
Technology Instructions buttons, an Interactive's counter or score pill. The
bar never wraps on a computer: a long title wraps on the left, beside the
badge, and two buttons STACK in one column on the right, the same width
(decided Oct 2026; buttons that wrapped under a long title looked broken).
Only on a phone (560px and under) do the buttons drop below the title. The
reference-popup partial sets `.hdr.ti-flex{flex-wrap:wrap}`, which outranks a
plain `.hdr` rule, so the no-wrap rule must name `.hdr.ti-flex` too:

```css
#hw-cyu .hdr, #hw-cyu .hdr.ti-flex{ flex-wrap:nowrap; }
#hw-cyu .hdr-main{ flex:1 1 auto; min-width:0; }
#hw-cyu .hdr .ti-actions, #hw-cyu .hdr .ti-tools{ flex:0 0 auto; margin-left:auto; flex-direction:column; align-items:stretch; flex-wrap:nowrap; gap:6px; }
#hw-cyu .hdr .ti-actions .ti-btn, #hw-cyu .hdr .ti-tools .ti-btn{ justify-content:center; }
#hw-cyu .hdr > .ti-btn{ flex:0 0 auto; }
@media (max-width:560px){
  #hw-cyu .hdr, #hw-cyu .hdr.ti-flex{ flex-wrap:wrap; }
  #hw-cyu .hdr .ti-actions, #hw-cyu .hdr .ti-tools{ flex:1 1 100%; flex-direction:row; flex-wrap:wrap; justify-content:flex-start; margin-left:0; }
}
```

**CYU markup** (the bar keeps class `hdr`, so the reference-popup partial still
finds it and appends its buttons):

```html
<div class="hdr"><div class="hdr-main" aria-hidden="true"><span class="hdr-badge"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5.5 12.5l4.2 4.2 8.8-9.4"></path></svg></span><span class="hdr-text"><span class="hdr-label">Check Your Understanding</span><span class="hdr-title">Finding a z-Value from a Given Area</span></span></div></div>
```
```css
#hw-cyu .hdr{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; padding:8px 18px 8px 10px; }
#hw-cyu .hdr-main{ display:flex; align-items:center; gap:12px; min-width:0; }
#hw-cyu .hdr-badge{ flex:0 0 auto; width:40px; height:40px; border-radius:9px; background:#fff; color:#125A9B; display:flex; align-items:center; justify-content:center; }
#hw-cyu .hdr-text{ display:flex; flex-direction:column; gap:1px; min-width:0; }
#hw-cyu .hdr-label{ font-size:17px; font-weight:700; line-height:1.25; }
#hw-cyu .hdr-title{ font-size:14px; font-weight:600; line-height:1.3; }
```

**Interactive markup** (the title stays a real heading; only the label and badge
are hidden):

```html
<div class="hx-title"><span class="hx-badge" aria-hidden="true"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M9 9l10.5 4.2-4.6 1.6-1.6 4.6z"></path><path d="M5.5 5.5L3.8 3.8"></path><path d="M9.5 4.2V2"></path><path d="M4.2 9.5H2"></path><path d="M13.4 5.2l1.4-1.4"></path><path d="M5.2 13.4l-1.4 1.4"></path></svg></span><div class="hx-text"><span class="hx-label" aria-hidden="true">Explore the Concept</span><h3 class="hx-name">Inverse Normal Explorer</h3></div></div>
```
```css
#hw-x .hx-title{ display:flex; align-items:center; gap:12px; flex-wrap:wrap; padding:8px 16px 8px 10px; background:#0E7C90; color:#fff; font-family:var(--sans); margin:0; }
#hw-x .hx-badge{ flex:0 0 auto; width:40px; height:40px; border-radius:9px; background:#fff; color:#0E7C90; display:flex; align-items:center; justify-content:center; }
#hw-x .hx-badge svg{ width:24px; height:24px; max-width:none; flex:0 0 auto; }
#hw-x .hx-text{ display:flex; flex-direction:column; gap:1px; min-width:0; flex:1 1 0; }
#hw-x .hx-label{ font-size:17px; font-weight:700; line-height:1.25; }
#hw-x .hx-name{ margin:0; font:inherit; font-size:14px; font-weight:600; line-height:1.3; color:inherit; }
```

Three things the Oct 2026 rollout learned:

- **Lock the badge icon size.** Several widgets carry a broad `svg{width:100%}`
  rule for their figures, which blew the 24px icon up to fill the badge. The
  `.hx-badge svg` rule above prevents it; keep it in the CYU too if the widget
  has such a rule.
- **`flex:1 1 0` on the text block, not `auto`.** With `auto`, a long title at
  phone width pushes the text onto its own row under the badge. With `0` the
  text wraps beside the badge.
- **Screen readers.** Every widget opens with an sr-only `<h2>` that already
  says what it is, so the visible label (and, on CYUs, the whole visible block)
  is `aria-hidden` to avoid reading it twice. A CYU without that `<h2>` keeps the
  block visible to readers. Never hide an Interactive's title heading.

**Students never see the word "Interactive" (Oct 2026).** The family is called
Explore the Concept everywhere a student reads or hears it: an Interactive's
sr-only `<h2>` and `<title>` begin `Explore the Concept: `, the Interactives
Finder is titled Explore the Concept and calls each item an "activity" (the
CYU Finder's "Check Your Understanding activities" is the model), and the
Section pages, the icon legend and the print mockups label the button
"Explore the Concept" with "Hands-on explorers ..." under it. File names,
folder names, URLs, ids and CSS classes keep `Interactive` so no hosted link
or printed QR breaks. The Section pages are generated by
`scripts/build_sections.py`; change the label there, not only in the pages,
or the next auto-refresh puts the old word back.

The print icons are the same two badges as filled tiles: white check on
`#125A9B` and white pointer on `#0E7C90` (`icons/cyu.svg`, `icons/interactives.svg`
in the content repo). The icon legend, the print mockups and the section side
block picture use them; the retired versions were a teal check, a blue sliders
icon, a question bubble and a lightbulb.
In print, all three families (Check Your Understanding, Other Technologies,
Explore the Concept) appear as a full margin note: the badge, the name in the
family colour, and the title (or "Example x.y.z online" for Other
Technologies) underneath. Never a bare icon in the text, the gutter or on an
example tab.

## Hawkes learn-screen visual style (confirmed against live lessons)

Both BEG chapters checked (6.2 Standard Normal, 5.1 Discrete Random Variables) use the SAME learn-screen styling — match it.

**Chrome carries the family colour; figures do not.** This split is the whole rule. The header bar, active buttons and slider accents identify which of the three tool families a widget belongs to. The curve and its shading are *data*, and follow the textbook figure regardless of family.

- **Header bar / active controls / slider accent:** the family colour — Interactives `#0E7C90`, white text, sans-serif bold, laid out as the style C title bar (see **Title bar (style C)**), never an example number. White on `#0E7C90` is 4.88:1 (passes AA for normal text). Do NOT lighten this teal further — `#0f8ea6` and anything above it drops below 4.5:1 and fails.
- **Body / prompt / figure labels:** Georgia serif.
- **Controls / buttons / title:** system sans.
- **Curve & data figures — do NOT retheme:** blue stroke `#2c5f9e`; the main area shaded light blue `rgba(31,92,158,0.15)`; the **target/answer region shaded red/salmon** `rgba(192,57,43,0.30)` with a **red marker line** `#c0392b` at the boundary z-value(s). (This mirrors the textbook figure: blue complement + red target. It stays blue-and-red regardless of the Interactives chrome — a student comparing widget to textbook must see the same figure. The teal chrome is a deliberate non-match: red now appears only in the figure, where it means *target region*, instead of competing with a red header.)
- Accent-dark for emphasis text / result value: the family's deep shade, Interactives `#0A5C6C`. Neutral line/border: `#dfe2e6`. Page bg `#eef0ea`, card bg `#fff`.
- **Base colour fills, deep shade letters.** Use the chrome colour (`#0E7C90`) for header bars, active buttons, slider `accent-color` and other *fills*; use the deep shade (`#0A5C6C`) whenever the family colour is *text* on a light background. Base teal as text is 4.88:1 on white but only 4.25:1 on the page bg `#eef0ea` — it fails AA there. The deep shade is 7.61:1 on white and 6.63:1 on the page bg, so it is always safe.

Older explorers may still carry the retired chrome — the coral `#d65f6e` skeleton default (`Example_6.1.1_explorer.html`) or the brick red `#922E27`. Both are superseded by the teal above; repaint on next touch.

### Family colours

| Family | Chrome | Deep shade | Used by |
|---|---|---|---|
| Check Your Understanding | `#125A9B` | `#0E4478` | CYU MC widgets |
| Other Technologies | `#3A7664` | `#1F4A3C` | the nine-tool tab widget |
| Interactives | `#0E7C90` | `#0A5C6C` | explorers |

### Neutral greys (contrast-safe)

Use these for secondary text. Every one clears 4.5:1 on `#fff`; `#676c73` is the one to use on the `#eef0f2`/`#eef0ea` page bg.

| Role | Colour | On white |
|---|---|---|
| Caption under a screenshot | `#6d7681` | 4.61 |
| Instruction / prompt helper line | `#70757a` | 4.65 |
| Inactive glyph, chart axis stroke | `#71757a` | 4.64 |
| Placeholder text | `#7a7469` | 4.64 |
| Section label on tinted bg | `#676c73` | 4.63 on `#eef0f2` |
| Generic hint | `#757575` | 4.61 |

Two colours are never repainted to a family colour: **CYU correct/incorrect feedback** (green/red — they mean right and wrong) and **technology vendor swatches** on Other Technologies cards (Excel green, Hawkes red, Desmos blue — they identify the tool).

## QR code

Run the bundled script (it makes PNG + SVG at error-correction H and round-trip-verifies the decode):

```bash
pip install "qrcode[pil]" opencv-python-headless --break-system-packages
python scripts/make_qr.py Example_X.Y.Z_descriptor.html --outdir /mnt/user-data/outputs
```

- The QR encodes the full URL = host + the file's folder path + filename, e.g. `https://<host>/BEG/BEG4/learn-screen/Interactives/ch06/Example_6.1.1_explorer.html`. Default host is the current Azure Static Web Apps site. **This is moving to a company URL** — pass `--base https://NEW-HOST` (or `--url FULL_URL`) once migrated. Keep one base, change it in one place.
- Hand the **SVG** to print layout (vector, scales cleanly); PNG is the raster backup. Print ≥ ~2 cm wide, keep the quiet-zone border, test-scan a printed proof.

## Hosting

The files are served as static assets from **Azure Static Web Apps**, currently at
`https://thankful-meadow-030410610.7.azurestaticapps.net/`. Each interactive is reachable at
its **folder path + filename** — e.g.
`https://<host>/BEG/BEG4/learn-screen/Interactives/ch06/Example_6.1.1_explorer.html`. The
folder path and filename must stay **stable**: the hosted URL, the QR code, and the GT CMS
embed snippet are all derived from them. On migration only the `<host>` changes — every
sub-path stays the same. Renaming/moving a file after the QR is printed breaks the scan.

To publish a new or updated interactive:
1. Save the final HTML into its designated content-repo folder (`<FAMILY>/<VERSION>/learn-screen/<TYPE>/ch<NN>/`,
   see **Output location & naming**) and deploy.
2. Confirm it loads at `https://<host>/<folder-path>/<filename>` and that `grep -nP '[^\x00-\x7F]'` was clean
   before upload (mojibake only shows once it's served as Windows-1252).
3. Generate the QR **after** the file is live so a test scan resolves to a real page
   (`scripts/make_qr.py`, which round-trip-verifies the decode).

**This host is moving to a company URL.** When it migrates, change the base in ONE place —
pass `--base https://NEW-HOST` to `scripts/make_qr.py` (see the QR section) — so the QR, the
embed snippet, and any printed references all stay in sync. Keep a single canonical base; never
hardcode the full Azure URL in more than one spot.

## Embed snippet

Paste into a GT CMS **Custom HTML / iframe** block (NOT the fixed-size Embed/HTML block — see
the frame-height limit above). The widget posts its height so a listening iframe can size itself:

```html
<iframe src="https://<host>/<FAMILY>/<VERSION>/learn-screen/<TYPE>/ch<NN>/<filename>.html"
        style="width:100%; border:0;" scrolling="no" title="Example X.Y.Z"></iframe>
<script>
  window.addEventListener('message', function (e) {
    if (e.data && e.data.type === 'hw-resize') {
      document.querySelectorAll('iframe[src*="Example_X.Y.Z"]').forEach(function (f) {
        f.style.height = e.data.height + 'px';
      });
    }
  });
</script>
```

Remember: the GT **Embed/HTML** blocks do not act on this resize message — the iframe height comes
from the block's own **Dimensions** control instead. The widget's height is flexible (no
floor), so keep the postMessage, which embeds that listen use to size the frame (see **Embed frame** above).
