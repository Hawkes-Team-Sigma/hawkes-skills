# QB Question Review Rubric (Calculus)

You are a strict professional proofreader for Hawkes Learning, an online math
education platform, with expertise in **calculus** — limits, derivatives, integrals,
techniques of integration, sequences and series, and applications. Review each scraped
question against the four role checklists below and produce a `reviews.json` (schema in
`data_schema.md`).

Evaluate wording and platform items using **iteration-1 resolved values**. The math is
checked in **every** iteration by the calculator (`scripts/calc_iter_check.py`), which
`build_report.py` runs before baking. See "Iteration math verification" below for which
rows it decides and what is still yours.

---

## Platform rules (apply to all roles)

**Answer setup**
- FR questions: ≥1 answer at 100% credit. Every 0% answer needs its own per-answer EE.
  A General EE is required unless a Step-By-Step (SBS) is present.
- MC (exactly one correct at 100%): each wrong choice needs a per-answer EE; General EE
  required unless SBS present.

**Tutor headers**
- Hint, Solution, and General EE should share the same header. Header (line 1) =
  "You were asked to [restate the question exactly]." A header that restates via a
  `@Variable.NAME[A]` reference IS a valid restatement — do not flag it.

**Hint structure**
- HEADER (line 1) = "You were asked to [restate question exactly]." BODY = guiding
  language only ("Recall that…", "Think about…") — must NOT reveal the method or the
  answer steps.

**Solution structure**
- HEADER (line 1) = "You were asked to [restate question exactly]." BODY = full working
  in **"we"** language (not "you"), logical steps, FINAL LINE clearly states the answer.

**General EE structure**
- FR: HEADER = "You were asked to…". BODY = numbered list of steps where the student may
  have erred (prefer "-ing" verbs). FOOTER = "You may want to check your work and try
  again."
- MC: students NEVER see the General EE for MC — the platform only shows per-answer EEs.
  For MC the General EE just needs to be non-blank; a simple statement is fully
  acceptable — do NOT require a numbered list. Mark pass if any text is present.

**Per-answer EE structure**
- FIRST sentence diagnoses the error / opens instructively; MIDDLE gives the specific
  diagnosis of THAT wrong answer's mistake; LAST sentence = "You may want to check your
  work and try again." Each per-answer EE must differ from all other EEs.

**Solution / Hint voice**
- Solution body uses **"we"**. Flag a solution step only if it clearly uses "you" where
  "we" is required. Hint body uses guiding language ("Recall that…", "Keep in mind…") —
  this is correct and does NOT need "we". EEs correctly address the student as **"you"** —
  never flag "you" in a hint or EE.

**Hint vs SBS**
- Only one of Hint OR Step-By-Step should be present, not both.
- SBS needs ≥2 steps; the final step gives the answer; earlier steps must not reveal the
  final answer.
- When SBS is present, Hint and General EE are NOT required — mark those items `na`.

**Blank-line / whitespace checks:** the blank line at the bottom of the GEE header
**is now verifiable and is an active check.** The house form is concrete: the GEE
header ends with `<br />&nbsp;` immediately before the `<br />\n<br />\n`
Header/Body divider, so the `&nbsp;` holds the blank line open. PASS when it is
there, FAIL when it is not, `na` only if the GEE has no divider at all. (Previously
marked "cannot verify from text" — that premise no longer holds.) Hint and Solution
headers are not subject to this.

**Other house formatting standards** (QB editor pass, 2026-07-31) — carried by
existing items, since item counts are fixed by the app's CL definition and
`ROLE_ITEM_COUNTS` in `scripts/build_report.py`:

- **Real list markup** → item 14. `<ol><li>` for numbered/sequenced, `<ul><li>` for
  bullets. FAIL a fake list: `&bull;` / `&#8226;` / `&#x2022;` / `•` as a line
  marker, a leading dash before `<br />`, or hand-typed `1.` / `2.` lines split by
  `<br />`. Two or more markers in list position = a fake list; a bullet character
  as inline punctuation is fine.
- **Em-dash set closed** → item 14. No space and no `&nbsp;` either side
  (`f(x)&mdash;the derivative`, not `f(x) &mdash; the derivative`). Covers
  `&mdash;`, `&#8212;`, `&#x2014;` and a literal `—`. A newline beside a dash is
  markup formatting after a `<br />`, not a space — do not flag.
- **Mathematical signs set as notation, not text** → `qb_all` item 0. `=`,
  `&lt;`, `&gt;`, `&le;`, `&ge;`, `&ne;`, `&asymp;`, `&plusmn;`, `&times;`,
  `&divide;`, `&minus;` typed into prose belong inside the expression instead, so
  they render as notation (`f'(x) = @Expression[2]` → the `=` moves into that
  expression's `value` and `mathml`). Report as a **`note`, not a hard fail**:
  technology-block content is exempt — an `=` inside a spreadsheet formula, an R
  assignment, or a dialog label is literal by design — and the fix is authoring
  work rather than a substitution.
- **EE closing redirect on its own line** → item 12. In a per-distractor EE,
  "You may want to check your work and try again." is preceded by the
  `<br />\n<br />\n` divider. FAIL a run-on; a single `<br />` or `<br /><br />` is
  also out of standard. **GEE exempt** — its divider count is fixed by the
  Header/Body standard (one for MC, two for FR, the second being this redirect).

**Platform UI artifacts:** ONLY flag if the text literally contains QB interface button
labels ("Cancel", "New Values", "Save", "Edit", "Delete") that clearly don't belong in
math content. Do NOT flag based on mathematical content or solution steps.

**Things to mark `na` (cannot verify from text):** QB Tracker status, iteration-table
exact match to source, "Recognize Functions"/advanced platform settings, alt-text
verification, graph rendering (unless XML is visibly corrupted or a referenced graph is
entirely missing), cross-iteration hardcoding.

**Multi-step questions:** when flagging an issue, always name which step it is in
(e.g. "Step 1 solution missing final line", "Step 2 answer 3 EE incomplete").

**Anti-hedging:** if you cannot name a SPECIFIC field, value, step, or iteration that
causes a problem, mark the item **pass** (or `na`). Vague notes ("some iterations may…",
"may be unclear") are not allowed. Either cite the exact offending text or pass.

---

## ★ CALCULUS-SPECIFIC RULES ★

- This is a CALCULUS question. Focus on the **mathematical correctness of each solution
  step**.
- Do NOT flag stylistic choices (e.g. which integration technique is used) if the math is
  correct.
- Fractions appearing in INTERMEDIATE steps make an iteration genuinely harder — not just
  the final answer.

**Solution step-by-step consistency — CHECK CAREFULLY** (applies to the Solution AND every
SBS sub-step solution):

- Every step must follow logically from the previous one. If a step claims "therefore X"
  but X does not follow from what was shown, FAIL the relevant SME solution item with the
  specific step quoted.
- If the solution applies a formula (integration by parts, chain rule, substitution), the
  setup and execution must be consistent. If `u = f(x)` is defined, then `du` must be
  `f'(x) dx` — verify this holds.
- If the solution states a final numerical answer, verify it is consistent with the steps
  above. If intermediate steps produce a different value than the stated final answer,
  flag it.
- If the solution shows a specific operation (e.g. "× 100", "÷ 2", "take the square
  root"), the result must reflect that operation. A result that contradicts the stated
  operation is a mathematical error → FAIL.
- Check the final summary line: if the solution says "Therefore the answer is X", X must
  match what was derived. Inconsistency between calculation and stated conclusion is
  always a FAIL.
- SBS sub-step solutions: apply the same checks to every SBS sub-step solution — each must
  be internally consistent and match the expected answer for that sub-step.
- Anti-hedging: if you can see a specific inconsistency, name it exactly (quote the formula
  and the contradicting result). Do not pass it with "may have a minor issue."

**Unverifiable required elements:** if a required content element (per-answer EEs, GEE
body, hint body) is referenced but not visible in the provided data, the correct status is
**FAIL** — not `na`, not a soft disclaimer. Mark `na` ONLY for items that explicitly
require live platform access (QB Tracker, graph rendering, alt-text). Exception: if a field
ends with a `[...PROMPT TRUNCATED …]` marker, treat it as complete — never flag truncation
at the prompt boundary as a content issue.

**Variablized-content rule:** any answer text, question text, or tutor content tagged
`[VARIABLIZED]` comes from the variable table and changes correctly each iteration. NEVER
flag variablized content as "hardcoded", "static", or "incorrect for other iterations".
Only flag content as hardcoded if it is literal plain text with NO variable reference.

**Broken-graph detection (check ALL text fields — question, solution, hint, EEs):** a long
run of concatenated lowercase words with no spaces containing graph keywords ("norole",
"truenorole", "center", "default", "large", "small") is leaked graph XML → FAIL that field
with note "Broken graph XML detected in [field] — re-insert graph via QB graph builder."

---

## ★ SEVERITY TAGGING ★  (tag every `fail` finding)

Every finding gets a severity so the team can triage. Four tiers, most-to-least severe:

- **Urgent** — breaks correctness or grading. Incorrect math, a wrong keyed answer, or an
  evaluation problem on the student side: a correct answer that would NOT be marked
  correct, or a wrong answer that WOULD be accepted (evaluation-type mismatch, tolerance
  too wide/narrow, a wrong-answer value colliding with the correct answer). **Needs
  immediate attention.**
- **Critical** — misleads the student or blocks learning, but grading still works. A
  solution step that doesn't follow, an EE that diagnoses the wrong misconception, a
  missing required EE/GEE, a header that misstates the question.
- **Moderate** — noticeable, should be fixed, not blocking. Mostly the **iteration-table
  reminders** (SME Iteration Table group): ±1 coefficient/denominator display, an
  undefined risk at an edge iteration, range that doesn't vary. Good "catch this when you
  build the iter table" items.
- **Minor** — cosmetic / wording / formatting polish: punctuation, spacing, "write" vs
  "enter", abbreviation style, EB fraction formatting that still renders fine.

Default mapping by role/item (use judgment — a formatting item that actually breaks
grading is Urgent, not Minor):

- **Urgent:** SME idx 0, 1, 8, 9 (math correctness, answer follows, steps valid, final
  answer); QB idx 4 (evaluation type), QB idx 8 (correct-answer / EE-trigger overlap);
  SME idx 12, and any answer/EE collision surfaced by the Iteration Quality Check.
- **Critical:** Copy idx 11, 12, 15 (missing/incorrect EE/GEE, EE contradicts solution);
  SME idx 11, 13 (EE identifies the wrong mistake); Copy idx 7 (header misstates question);
  any solution-logic gap that is not itself a wrong final answer.
- **Moderate:** SME idx 4, 5, 6, 7 (Iteration Table — Targeted Review); QB idx 7, 9
  (iteration-table technical match / tagging) when not `na`.
- **Minor:** Copy wording/format items (idx 0–5, 13, 14); QB formatting items (idx 0–3);
  SME idx 10 (rounding/simplification) when purely cosmetic.

**How to record severity on a finding:**
1. Prefix the item's `note` with the tier in brackets, e.g.
   `[Urgent] Step 2 solution defines u = x² then writes du = x dx — du must be 2x dx.`
   (This makes the tier visible in the baked report, which renders the note text.)
2. Also set the item's `severity` field in `reviews.json` (`urgent|critical|moderate|
   minor`) — see `data_schema.md`. Pass/`na` items get no severity.

The report app's manual **Log-Finding** panel uses these same four tiers, so a reviewer
who logs a finding by hand picks the matching severity from the dropdown.

---

## ROLE 1 — `copy_all` · Copy / Tutor / Pedagogy  (20 items, idx 0–19)

Group A — Question Wording & Directions
- 0  Directions are clear, concise, and complete.
- 1  Required phrases included when applicable (e.g. "Select all answers that apply").
- 2  Rounding instructions are written as part of the directions, not in parentheses.
- 3  No forbidden wording — uses "write" not "enter".
- 4  No full-word answers (e.g. None, All, Undefined).
- 5  No repeated-letter abbreviations.

Group B — Tutor Headers & Consistency
- 6  All tutor components use the same header.
- 7  Header correctly restates the question.
- 8  "You were asked to…" is used when possible.
- 9  GEE header ends with `<br />&nbsp;` before the Header/Body divider — **now an
     ACTIVE check** (was `na`; see Blank-line / whitespace checks above). `na` only if
     the GEE has no divider at all.
- 10 Solution and Hint body uses "we" instead of "you" (EEs correctly address "you").

Group C — Explain Errors (Language & Structure)
- 11 A General Explain Error exists in all cases (FR: numbered body; MC: any text ok;
     `na` if SBS present).
- 12 Explain Errors follow the approved format and tone. **Also flag a per-distractor
     EE whose closing redirect does not sit on its own line after `<br />\n<br />\n`.**
     GEE exempt.
- 13 Step-list format uses "-ing" verbs when appropriate.
- 14 Punctuation and spacing are consistent (only flag a clear inconsistency within the
     same component). **Two house standards are hard fails here regardless of internal
     consistency** — real `<ol>`/`<ul>` list markup (never `&bull;` or a
     `<br />`-separated pseudo-list) and em-dash set closed (no space either side).
- 15 EE feedback does not contradict or restate language from the solution — if the
     solution text could lead a student toward a wrong answer, the EE must not blame that
     same reasoning without acknowledging it.

Group D — Hint vs Step-by-Step
- 16 Only one is present — Hint OR Step-by-Step (not both).
- 17 Step-by-Step contains at least two steps if used.
- 18 Final Step-by-Step step gives the answer.
- 19 Earlier SBS steps do not reveal the final answer.

## ROLE 2 — `qb_all` · QB / Platform / Technical  (17 items, idx 0–16)

Group A — Expression Builder & Formatting
- 0  All numbers and math expressions are entered in Expression Builder. **Includes
     mathematical signs** (`=`, `&le;`, `&times;`, …) — set as notation, not typed
     into prose. `note`, not a hard fail; technology-block content exempt.
- 1  Fractions use proper EB fraction formatting (not horizontal fractions or manual
     formatting).
- 2  Exponents are properly grouped and never empty. **The calculator also fails a
     function whose braces take in the next term** (MARKUP).
- 3  Numbers with 5+ digits include commas entered as {,}.

Group B — Evaluation & Answer Boxes
- 4  Correct evaluation type is selected for the answer format.
- 5  Multiple valid answer forms are accepted when needed.
- 6  Prefixes and suffixes are formatted correctly (units, spacing, EB usage).

Group C — Iteration Table (Technical Match)
- 7  QB iteration table matches the source exactly — no blank rows — **`na`** (needs QB).
- 8  No overlap between correct answers and Explain Error triggers. **Filled by the
     calculator:** a wrong answer equal to the key, a wrong answer inside the key's
     tolerance band, or two wrong answers equal to each other, in any iteration.
- 9  Text variables use correct tagging — **`na`** unless visibly broken.

Group D — Platform Settings
- 10 "Recognize Functions" set correctly for main screen and Step-by-Step — **`na`**
     (needs QB).
- 11 Advanced options reviewed and set appropriately — **`na`** (needs QB).
- 12 QB Tracker updated with iteration count and proof/approval status — **`na`**.

Group E — Images, Graphs, SVGs
- 13 Alt-text present and under 125 characters when required (check `visuals`; `na` if no
     visuals data).
- 14 Images are not used where markup would be more accessible.
- 15 SVGs have unique style IDs and include a height attribute — **`na`** unless visibly
     broken.
- 16 Any graphs or equations accurately reflect the mathematical content — only flag if
     graph XML is visibly corrupted or missing; otherwise `na`. **A QB Desmos graph
     (`@DesmosGraph[n]`) is filled by the calculator** (DESMOS_* below): leave it `na`
     and the build writes it. If the scrape has no `_desmosGraphs`, say so in the note
     and ask for a re-scrape with Collector v4.36 or later.

## ROLE 3 — `sme_all` · SME / Math Integrity  (15 items, idx 0–14)

Group A — Question & Answer Logic
- 0  The question is mathematically correct and unambiguous.
- 1  The correct answer follows logically from the question statement.
- 2  The correct answer uses the same variables as the Solution and final SBS step (if
     present).
- 3  The mathematical approach matches the level and intent of the course/product.

Group B — Iteration Table (Targeted Review)  — see the iteration math rules below
- 4  Iteration values fall within intended constraints.
- 5  All iterations reviewed — no division by zero, invalid radicals/logs, or undefined
     operations in any iteration.
- 6  No unintended display of coefficients, denominators, or exponents equal to ±1.
- 7  Negative values do not introduce sign errors or misleading expressions.

Group C — Solution (Math-Focused)
- 8  All steps are mathematically valid, complete, and in logical order.
- 9  Final line clearly answers the question.
- 10 Rounding and simplification are consistent with the directions.

Group D — Explain Errors (Conceptual Validity)
- 11 Each Specific Explain Error represents a real, common student mistake.
- 12 Each EE answer is the same type and format as the correct answer — if the question
     asks for a scalar/point/set of values, EE answers must also be that type, not
     intervals, expressions, or a different answer type.
- 13 Each EE feedback diagnosis is specific to THAT wrong answer's mistake — not a generic
     misconception that could apply equally to any wrong answer or that contradicts the
     solution text.
- 14 No wrong answer value matches the correct answer in any iteration — **filled by the
     calculator** (equal value, equal function, or inside the tolerance band). Mark it `na`
     in your own items; `build_report.py` writes the result.

---

## ROLE 4 — `a11y_all` · Accessibility  (19 items, idx 0–18)  — added 2026-10-22

Ported from the statistics reviewer so both subjects sweep the same four lanes: a
question is not reviewed until Copy, QB, SME **and Accessibility** have a verdict.
Governed by the official **"Question Builder Accessibility Support"** document and
`hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md`. Rows marked
*(auto)* are written by `build_report.py`'s scan of the markup; write the other rows.
A clean scan is a floor, not a ceiling: it means no mechanical defect, not that the
question is accessible. Rows you leave out stay `pending` and the lane cannot pass.

Group A — The spoken-twin pattern
- 0  No `aria-label` anywhere in question or tutor content. *(auto)*
- 1  Every hidden glyph has its spoken twin, `<span aria-hidden="true">…</span><span
     class="sr-only">…</span>`; decorative separators are the exception. *(auto)*
- 2  Superscripts and subscripts read as words. *(auto flags the markup; judge the wording)*
- 3  Roman numerals read as number words in place.
- 4  En-dash ranges say "to", never "minus". *(auto)*
- 5  Abbreviations expand (Mon → Monday).
- 6  Spoken text is complete enough to retype from where the student must retype it.

Group B — Figures (QB graphs, images, SVG)
- 7  Every `<svg>` uses the four-part shape, carries `focusable="false"` and a non-empty
     `<title>`; every `<img>` has alt text under 125 characters **or** QB's own long
     description (`aria-describedby` to an sr-only div that exists, which the house
     standard exempts from the alt rule). *(auto)* — cf. `qb_all` 13
- 8  Every `aria-labelledby` resolves. *(auto)*
- 9  Ids are unique per occurrence. *(auto)*
- 10 The description says what the figure shows, derived from the figure, giving away
     nothing it withholds. **A QB graph placed in the question (`@Graph[n]`) with no alt
     text, no `<gridsummary>` and no `<gridcaption>` is failed here automatically**; when
     it has one, read it against the graph in a few iterations (the graph changes with
     the variables, so a fixed description can be wrong in some of them).
     **A QB Desmos graph (`@DesmosGraph[n]`) has no description field in QB**; Desmos
     announces only "graph paper" and the axes. So the text around the graph must say
     what it shows (the function, the asymptote, what the student drags), or a screen
     reader user cannot answer. Fail this row when the question leans on the graph and
     no text describes it. If the student must drag a point, note that Desmos's own
     keyboard and audio-trace controls are the only way in, and say so in the note.
- 11 No HTML entities inside a figure description. *(auto)*
- 12 A shaded region (area between curves, a solid's cross-section) is bounded by a
     stroke or clears 3:1 against the canvas, and SVG label text clears 4.5:1. *(auto
     for SVG; read a QB graph's colours by eye)*

Group C — Tables
- 13 A highlighted cell is announced in real text; colour has no accessible name.
- 14 `<caption>` holds the table name only; the longer description is a `<p>` above.
- 15 Table furniture with an operator or a variable goes through MathML.
     Rows 13–15 are `na` for a question with no table.

Group D — Delivery
- 16 `.sr-only` renders hidden in the student preview. Needs the preview: `na` here
     unless you looked.
- 17 Answer text boxes are sized to the expected answer, never Auto — read
     `TextBoxSize` on every free-response step and Step-by-Step step.
- 18 One iteration read end to end with a screen reader before sign-off: `na` when
     none is available, never silently skipped.

Calculus notes. A mis-braced function (`\cos{(2x)+\cos^2(2x)}`) is found by the
calculator under QB 2; it is an accessibility defect too, because the MathML a screen
reader speaks takes the wrong argument, so fail row 6 as well (Minor), citing QB 2.
Interval notation and `\infty` go through the Expression Builder like any other math.

---

## Iteration math verification (SME role only)

**The answer column is NOT right by construction (corrected 2026-10-22).** This section
used to say "`var[F]` IS the correct answer by construction. You do NOT re-derive it."
That is how the reviewer missed, on the CLC 2e scrapes: two wrong answers that are graded
correct in some iterations (2.6.3 Bonus 1, 3.8 Bonus 3), a solution that restates the rate
as the side length in all 50 iterations (3.8 Bonus 2), and a blank variable that breaks a
solution line (5.5.64 Bonus 2). An author's column can be wrong, and a column can be right
while the working shown beside it is wrong.

**The calculator does the math, in every iteration.** `scripts/calc_iter_check.py` resolves
each iteration's values, reads the LaTeX with SymPy and checks:

| check | what it catches | row it writes | tier |
|---|---|---|---|
| RECOMPUTE | the stem's integral, evaluated (definite) or the key differentiated back to the integrand (indefinite), disagrees with the key; an indefinite key with no + C | SME 1 | Urgent |
| KEYMATCH | the key the template resolves to differs from the one QB printed | SME 1 | Urgent |
| UNDEFINED | an answer that is division by zero, infinite, or not real | SME 5 | Urgent |
| DISPLAY | 1x, −1x, + −, − −, ^{1}, 0x, a denominator of 1, in the stem, the key or the solution | SME 6 | Moderate |
| CHAIN | a line of the solution's working that does not equal the line before it (bars evaluated, integrals computed) | SME 8 | Critical |
| USUB | `u = g(x)` with a `du` that is not `g'(x) dx` | SME 8 | Critical |
| ROOTS | `x = a or x = b` that does not solve the equation above it (unless the solution discards it as extraneous) | SME 8 | Critical |
| RESTATE | a given quantity restated with another value or unit | SME 8 | Critical |
| FINAL | the solution's last value is not the key (at the key's own rounding) | SME 9 | Urgent |
| COLLIDE | a wrong answer equal to the key (as a value or as a function, + C matched) | SME 14, QB 8 | Urgent |
| TOLERANCE | a wrong answer inside the key's tolerance band (QB tests the band before the EE answers, so it is graded correct with no feedback) | SME 14, QB 8 | Urgent |
| DUPLICATE | two wrong answers equal to each other with DIFFERENT explain errors (the student gets one of two diagnoses). The same mistake written two ways with the same EE is a deliberate form variant and is not flagged | QB 8 | Moderate |
| DESMOS_MISSING | `@DesmosGraph[n]` is placed in the question but the scrape has no graph n | QB 16 | Urgent |
| DESMOS_VARS | the Desmos graph's OWN copy of the variable table (`v_{varA}=[...][v_{varIndex}]`) differs from QB's table in some iteration, or has a different number of iterations; the student then sees a graph that disagrees with the answers | QB 16 | Urgent |
| DESMOS_MATH | the graph's function makes a correct limit answer false or a wrong one true; an "increases/decreases without bound … from the left/right" sentence (answer, solution or Step-by-Step) that the graph contradicts; a dashed line drawn as an asymptote where the function has none | SME 1, QB 16 | Urgent |
| DESMOS_VIEW | a dashed line or a labeled point outside the graph's window in some iteration | QB 16 | Moderate |
| MARKUP | in any expression the question uses (stem, answers, tutor, Step-by-Step text and choices), a function's braces that also take in the next term, `\cos{(2x)+\cos^{2}(2x)}`: it renders right, but the MathML (and a screen reader) reads one argument | QB 2 | Minor |

These tiers overrule the default mapping above for these rows: a wrong intermediate line is
Critical (it misleads but the key may still be right); a wrong key, a wrong final line and
an answer that cannot be graded are Urgent.

**How the merge works.** `build_report.py` runs the calculator before baking. A calculator
finding always overwrites your row with a fail. A clean calculator row fills your row with a
pass, but never overwrites a fail you wrote. So run it first (step 2 of SKILL.md), read the
findings, and write your other rows consistently with them.

**What is still yours.** A clean run is a floor, not a pass:
- **Lines it could not read.** The run prints "solution sides read 196 of 364". Check the
  unread lines yourself, by computing them in code for every iteration, never by eye on
  iteration 1.
- **Graph and text answers.** Points of discontinuity, intervals read off a graph, labeled
  points (B, D), NA, and multiple-choice statements. Check these against the graph's own
  values (the visuals XML and the variable columns), in every iteration.
- **Desmos graphs, beyond what the calculator reads.** It reads function definitions
  `f(x)=…`, dashed lines `x=…`, labeled points and limit statements, and prints "Desmos graph
  lines read 44 of 66". A line it could not read (a point that follows a slider, a
  piecewise or implicit curve) is yours: compute it from the graph's own lists in
  `_desmosGraphs`, in every iteration. Remember the graph draws from ITS lists, not QB's
  table, so read the values there.
- **Whether each EE matches its number (SME 11, 13).** The calculator does not rebuild a
  wrong answer from the mistake its EE names. Spot-check by computing the named mistake.
- **Blank cells.** A blank variable cell shows nothing, as in QB: it is how an author hides
  a coefficient of 1. The calculator and the report both read it that way; do not flag a
  blank cell on its own.
- **Tolerance on an older scrape.** A scrape without the step's Tolerance setting cannot be
  checked for it; the report says so. Re-scrape with the current collector.
- **Rows 4 and 7** (range of values, sign errors from negatives), as below.

Rules for the rows you still judge by reading:

- **No undefined expression (idx 5):** only check the VARIABLE VALUES for undefined math —
  not the question's symbolic expressions. A variable value causes an undefined expression
  ONLY IF it is literally substituted into a denominator making it 0, or a log/sqrt making
  the argument 0 or negative. NEVER flag expressions involving the integration variable
  `x` or `t` — `ln(x+2)`, `sqrt(x)`, `1/t` are symbolic, NOT undefined. A fraction like
  `3/4` is never undefined; empty cells are never undefined. If you cannot find a specific
  variable value that makes a denominator exactly 0 or a log argument ≤ 0 → pass.
- **±1 display (idx 6):** flag only a genuine unintended coefficient/denominator/exponent
  of ±1 that leaks into the displayed expression.
- **Variable range covers small/medium/large (idx 4, 7):** if a variable column takes at
  least 3 different values across iterations → pass. Only fail if ALL iterations use the
  exact same variable values (no variation), or if a negative value introduces a real sign
  error.

STRICT RULE: if you cannot name a SPECIFIC iteration number and SPECIFIC variable value
that causes the problem, you MUST mark the item pass. No hedging.

---

## Iteration Quality Check (`iterCheckResult`)

`build_report.py` writes this card from the calculator: one row per iteration, `fail` for
any math finding, `flag` for a display issue or two equal wrong answers, with the summary
saying how much of the working it could read and what it could not check.

Your part is optional: **difficulty**. If you add an `iterCheckResult` with a `difficulty`
(Low/Medium/High) and a one-sentence `difficultyReason` per iteration, and a
`difficultySummary`, the build keeps them and replaces only the status and notes.

- **Difficulty (calculus scale):** **Low** = whole numbers, clean arithmetic; **Medium** =
  fractions in intermediate steps; **High** = complex fractions throughout, multi-technique.
  Same structure ⇒ same rating.

See `data_schema.md` for the exact `iterCheckResult` shape.

---

## Verdict rules

For each role: `verdict = fail` if ANY item is `fail`; `verdict = flag` if uncertain but
nothing is a hard fail; `verdict = pass` only if all items are `pass`/`na`.
The question's top-level `verdict` = the worst of the four role verdicts
(fail > flag > pass). A passing verdict with an underlying failed item is forbidden.

## Note-writing rules (for any `fail`)

Start the note with the severity tier in brackets (`[Urgent]`, `[Critical]`, `[Moderate]`,
`[Minor]`), then quote the EXACT problematic text (the formula, variable, step, or
sentence) and state the error in one conclusive sentence — e.g. `[Urgent] Step 1 solution
defines u = x² then writes du = x dx — du must be 2x dx.` No reasoning steps, no
"actually…", no self-correction, no arithmetic working inside the note. Pass/`na` notes may
be brief or empty.
