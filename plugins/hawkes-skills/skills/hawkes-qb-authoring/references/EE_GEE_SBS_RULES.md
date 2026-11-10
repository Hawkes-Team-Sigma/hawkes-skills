# EE / GEE / SBS Rules for Hawkes QB Questions

These rules are authoritative for how Tutor components (Explain Error,
Solution, Hint, Step By Step) work in QB and how to author them.

**Core principle: replicate Hawkes Tutor word-for-word, parameterize 
iteration-specific values with variable refs. Do not invent or streamline.**

---

## Multiple Choice questions

### Per-distractor `explainError`

Triggers on selection. Each wrong answer choice has its OWN EE field
specific to that choice.

Body order (matches live Hawkes):
1. Scenario prose (the questionStatement content)
2. Preference table or other context table (variable reference)
3. (blank line — `<br />\n<br />\n`)
4. `<p>Your answer: @Variable.var[X]</p>` where X is the variable for THAT distractor's answer text
5. Body content (the explanation text from the captured Hawkes EE)

Example (Case 2 distractor 1 — wrong choice "Thai"):
```html
The planning committee... Why or why not?<br />
<br />
@Variable.var[C]<br />
<br />
<p>Your answer: @Variable.var[N]</p><p>You have either determined the wrong winner or drawn the wrong conclusion as to whether or not the Condorcet criterion has been satisfied—or you may have done both.</p><p>Using the pairwise method...</p>
```

### Top-level `explainError` (GEE)

Rarely triggers -- students pick one of the choices, and each choice has its own
EE. So the **BODY** is a one-sentence safety net rather than a full explanation.
The **HEADER is unchanged** (SME-confirmed 2026-08-05):

```
You were asked to …<full statement><br />&nbsp;<SEP>The answer you submitted is
incorrect. Review your work and try again.
```

> **Do NOT ship the bare sentence on its own.** The writer splits a tutor field
> on the FIRST `<br />\n<br />\n`:
>
> ```js
> const parts = qField.split(/<br\s*\/?>\s*\n\s*<br\s*\/?>\s*\n/);
> let header = '', content = qField;
> if (parts.length > 1) { header = parts[0].trim(); … }
> ```
>
> With no divider `parts.length === 1`, so **`header` stays empty** and the
> question ships with a blank GEE header — silently. This was shipped across
> all of lesson 6.5 on 2026-08-05 and reverted the same day.
>
> `validate_format_b.py` applies the header standard to an MC GEE like any
> other tutor field, and warns only if the BODY runs long. A free-response GEE
> keeps both the header and a full body. Same per SBS sub-step.

### Select-all step (Checkbox) — ONE General Error Explanation, no per-answer EEs
### (Elite, 2.4.TB27, 2026-09-17)

A multiple-choice step with **more than one correct answer** ("Select all that
apply", saved as `Mode: Checkbox`) is the exception to the safety-net GEE above.
The student can submit any mix of choices, so no single per-answer EE fits what
they chose.

- **No per-answer EEs.** Every answer's `explainError` is `""` — correct and
  incorrect alike.
- **The GEE carries the explanation.** Normal header (restatement,
  `<br />&nbsp;`, divider), then a full body that addresses the common mistakes
  **across** the incorrect choices, so it helps whichever wrong answer was picked.
  Use Elite's list form:

```
You were asked to …<full statement><br />&nbsp;<SEP>It appears you made a mistake
in one or more of the following areas:<br />
&nbsp;
<ol>
	<li>Selecting a metric that is interesting but does not drive the decision;</li>
	<li>Leaving out a metric that acts as a warning signal for the goal;</li>
	<li>Stopping after one useful metric instead of checking each choice.</li>
</ol>
<br />
You may want to check your work and try again.
```

> **No "The answer you submitted is incorrect." here** (author, 2026-09-22,
> supersedes the Elite 2.4.TB27 example this block first showed). That sentence
> belongs only to a GEE that redirects on an ordinary MC step; on a select-all
> step the GEE is what the student reads.

- **The Solution takes each choice in turn**, the way the Hint does: a list of
  every answer choice, each quoted and paired with why it is or is not relevant,
  then the conclusion naming the correct choices.
- Distractor-specific wording that used to sit in per-answer EEs moves into the
  Solution's list (one reason per choice), not into the GEE.
- The writer cannot set Checkbox mode; flip the step to Checkbox in the QB editor
  before pasting (see `hawkes-qb-authoring` SKILL.md, "Only one answer can be
  marked correct in Radio mode").

`validate_format_b.py` warns on a select-all step that still carries per-answer
EEs, or whose GEE body is only the one-sentence safety net.

The opener "It appears you made a mistake in one or more of the following
areas:" is **required** here and nowhere else: the "It appears you…" ban
(review_rubric.md) covers per-answer EEs and free-response GEEs only.
`check_rubric.py` exempts exactly this opener on a select-all step (an MC step
with more than one correct answer) and still fails any other "It appears you"
(2026-10-30).

---

## Free Response questions (top-level, not SBS)

### Top-level `explainError` (GEE)

= the REAL EE. Triggers for ANY wrong input. Should address general
misconceptions, often covering multiple wrong-answer scenarios. This is the
captured Hawkes EE from the source.

For FR, **DO NOT include** a literal `<p>Your answer: ...</p>` line in the
EE field — QB auto-renders the actual student submission above the body.
Strip any sentinel values (e.g., the `999` used during scraping).

Body order:
1. Scenario prose
2. Context table (variable reference)
3. (blank line)
4. Body content (Hawkes EE addressing misconceptions)

**GEE body: a list is not always needed (Elite, 2026-11-05, rule going
forward).** For a simple or basic formula-based step (find the mean, a single
combination, one probability rule), the body can be the definition of the
quantity and its formula, centred on its own line, then the redirect. A long
list of steps or mistakes is not needed for those; Elite observed many questions
using a list where a definition and formula would do. Keep the
"You may have made a mistake in one of the following:" + `<ol>` form for steps
with several distinct likely mistakes.

**One structure, never both (Elite, 2026-11-10; OVERRULES the 2026-11-06
"rule first, then the list" shape that used to stand here).** A GEE that puts the
rule or formula, centred, and then "You may have made a mistake in one of the
following:" with a list "mixes two structures" (Elite on 4.6.RD1, RD2, TB6, TB13,
5.1.RD2, 5.2.CQ7, CQ8, CQ11). For a part that is one calculation with one textbook
formula the body is the definition form below: the definition in the book's words,
the formula centred, what each variable represents in this question, optionally one
line on how to combine results, then the redirect. Elite's model (4.6.TB6):

```
…<br />&nbsp;<br />\n<br />\n
A combination is a selection of objects from a group without regard to their
arrangement. When order is not important, the following formula is used to
calculate the number of combinations.<br />&nbsp;<div style="text-align:center">@Expression[7]</div><br />
In this formula, <var>r</var> objects are selected from a group of <var>n</var>
distinct objects. Here, <var>n</var> is the number of violinists and <var>r</var>
is the section size.<br /><br />
Find the number of combinations for every acceptable section size, from the lower
limit to the upper limit, and then add these counts to get the total.<br /><br />
You may want to check your work and try again.
```

The list form is kept only for a part with several distinct mistakes and no single
formula, and then it carries no formula and no "Remember that" line.
WARN: `check_gee_one_structure` (`validate_format_b.py`).

```
You were asked to …<br />&nbsp;<br />\n<br />\n
The mean is the sum of the data values divided by the number of values.
<br />&nbsp;<div style="text-align:center">@Expression[k]</div><br />
You may want to check your work and try again.
```

`check_rubric.py` (`gee-shape`) accepts either form on a free-response GEE: the
mistake list, or a body with a centred formula line. Both at once is the mixed
shape (2026-11-10) and `validate_format_b.py` warns on it.

### Per-distractor EEs

**CORRECTED 2026-09-03. "n/a for FR" is wrong** — an FR step can carry
*anticipated wrong answers*: extra `answers[]` entries at credit 0 whose value is
a wrong result the student is likely to type. QB matches the submission against
them and shows that entry's own EE instead of the general one. **114 FR steps in
BEG4 already use this**, so the old line was describing the schema, not the bank.

Count: **three**, the same as MC. An FR step may carry none at all (34 do), but
one that catches some misconceptions should catch three — 5.4.CQ7 shipped with
one. Every added value must clear the FR `Tolerance` against the correct answer
*and* against the other distractors in **every** iteration, or a wrong answer
scores 100. Checked by `check_answer_choice_count`.

**UPDATED 2026-11-05 (Elite, adopted by Hala as a rule going forward). The EE
says why the answer is wrong, then, for a numerical question, guides the student
to the method; it never gives the correct value.**

- **Numerical question (a computed answer):** explain why the submitted answer is
  incorrect AND point the student to how the correct answer is reached: name the
  formula or rule to use, and put the formula on its own centred line
  (`<br />&nbsp;<div style="text-align:center">@Expression[k]</div><br />`), with
  what each symbol stands for in this question. Elite 4.6.RD2 (mandatory) and
  4.6.TB6 / TB13: "explains why the answer is incorrect but does not show how to
  get the correct answer".
- **Conceptual question (a word-choice answer):** explaining why the answer is
  incorrect is enough; add guidance toward the correct answer when it can be done
  without giving the answer away.
- **Never reveal the answer** (Elite, 2026-10-29): no correct value, no
  "the answer is", and no fact that IS the final step (the 0! = 1 row below).
  The formula and the concept are guidance; the result is not.

The table below is kept for its "never reveal" rows. Its earlier advice "No
formula, no function name, no 'instead do X'" is **overruled** for numerical
questions by the rule above.

**Superseded wording (pre-2026-11-05), kept for history:** The EE names the
misconception. It does not prescribe the fix. This is the
recurring defect and it is easy to write by accident, because explaining the
error well and explaining the method are one sentence apart. The student has
another attempt coming; handing over the method spends it.

| | |
|---|---|
| ✗ | "Remember that this is the cumulative probability … **so use the hypergeometric probability of exactly 1**." |
| ✗ | "Remember that this is the probability of at least 1, **found as 1 minus the probability of none**." |
| ✗ | "Remember that **0! = 1**, so the denominator of the combination formula is never zero." (4.5.TB35, option 0: the fact IS the step that gives the answer — Elite, 2026-10-29) |
| ✓ | "Remember that the second factor in the denominator is the factorial (n − n)!, and a factorial is never zero." |
| ✓ | "Remember that this value covers every outcome up to and including that number of defective chips, not the single count the question asks about." |
| ✓ | "Remember that this value treats every draw as having the same chance of a defect, which is not the case when chips are removed from a finite batch and not replaced." |

Name what the submitted value *is*, and what the question asked for instead. For a
numerical question, then name the formula or rule that leads to the correct
answer, with the formula centred on its own line (2026-11-05 rule above). Never
give the correct value.

**The same applies to the stem.** 5.4.CQ7 opened *"Because the chips are selected
without replacement from a finite batch, **the correct model is the
hypergeometric distribution**"* — on a question whose objective is to critique a
binomial approximation and compute the correct value. The condition that
determines the model is a given and stays; the model's name is the answer to half
the item and goes.

---

## SBS (Step By Step) sub-steps

### Sub-step `instruction` field

A single block of text/HTML for that sub-step's prompt. NO scenario
embedding (that's handled by `stepByStepHeader` at the parent step level).

**Rule: SBS instructions must NOT begin with "Step N." prefix.**

✗ Bad: `<strong>Step 2.</strong> The Completed Pairwise Comparison Grid is shown below...`
✓ Good: `The Completed Pairwise Comparison Grid for Banquet Cuisine is shown below...`

QB auto-numbers SBS sub-steps in the student view ("Step By Step 1 of 5",
etc.). Don't author the numbering manually.

### Sub-step `explainError`, `hint`, `solution`

Each SBS sub-step has its own optional Hint, Solution, and General Explain
Error fields. These are sub-step specific — they're the explanation for
that one SBS step's task, not the whole question.

For SBS sub-step EEs, follow MC or FR rules above based on the sub-step's
answer type.

### `stepByStepHeader` (parent step level)

= the shared scenario rendered above EVERY SBS sub-step view. Equivalent
to the "Step by Step Header (optional)" field in the QB editor UI. Should
contain the same content as the question's `questionHeader` / scenario.

Its opening "You were asked to …" sentence is the Solution's, word for word, and a
displayed expression sits in `<br />&nbsp;<div style="text-align:center">…</div><br />`
like the Solution's (Elite, 4.5.TB35, 2026-10-29). See TUTOR_HEADER_STANDARD.md §1.

```json
{
  "step": 1,
  "stepByStepHeader": "<scenario prose with table reference>",
  "stepByStep": [
    {"sbsStep": 1, "instruction": "...", ...},
    {"sbsStep": 2, "instruction": "...", ...}
  ]
}
```

The userscript v2.11.18 reads this field and writes it to
`payload.Steps[0].StepByStep.Description`.

---

## Question-level fields

### `questionHeader` (top-level)

= the shared scenario rendered above ALL Tutor components (EE / Solution / Hint).
Renders at the top of the question above the tabs.

```json
{
  "questionId": "...",
  "name": "...",
  "questionHeader": "<scenario prose with table reference>",
  "questionStatement": "<same content>",
  "_writerMode": "nativeSynthesis",
  ...
}
```

The userscript v2.11.18 reads this field and writes it to `payload.Header`
and `payload.QuestionHeader`.

### `questionStatement` (top-level + step level)

The question's main statement, including the table reference. Same content
as `questionHeader`. Both at the document root and inside `steps[0]`.

---

## Body content rules for EE / Solution / Hint

The body of each component should be structured as:
- Scenario prose (the questionStatement content)
- Context table (variable reference for the preference table or enrollment table)
- (blank line)
- Specific component content (the captured Hawkes Tutor body)

**For Solution and Hint**, the captured Hawkes body typically opens with
content like "We should first remember..." (Hawkes voice — not a "You were
asked to..." opener). Keep the captured content verbatim.

**For EE**, the captured Hawkes body typically opens with diagnostic content
like "You have either determined the wrong winner..." (Hawkes voice). Keep
the captured content verbatim, with the per-distractor "Your answer:" line
inserted between the table and the body.

---

## Formatting rules (Sarah's Apr 28 review)

### No bold, no italic
- Do NOT wrap text in `<strong>` or `<em>` tags
- Strip these from captured Hawkes content
- Exception: if explicit AC says to bold/italicize specific text, only then add
- Variable references like `@Variable.var[A]` should appear as plain text, not bolded

### Calculations centered
- Standalone calculations (formulas, equations) wrapped in `<p class="text-center">`
- Inline math within sentences stays inline
- Captured Hawkes content already has this; preserve it

### Numbers in MathML / ExpressionBuilder
- Numbers in formulas should be in `<math><mn>X</mn></math>` format
- Captured Hawkes content already does this; preserve it

### Apostrophes encoded as `&apos;`
- Required by QB validation
- The build pipeline does this automatically

---

## What changes between iterations

The variable values change per iteration. Within one iteration:
- Variable A might be "American" (the winner)
- Variable B might be "plurality with elimination method"
- Variable C might be the preference table HTML for that iteration's vote counts
- Variable N, O, P might be specific wrong answer texts

The scenario prose stays the same; only variable values rotate. Make sure
all variable references in EE / Solution / Hint / SBS use `@Variable.var[X]`
syntax so QB substitutes correctly per iteration.

---

End of rules.

---

## ExpressionBuilder / MathML rules (added Apr 29 evening)

Sarah's rule "numbers should use ExpressionBuilder" applies to ALL numbers
in the question, not just the captured Hawkes content.

### Where this matters

Captured Hawkes content already uses MathML correctly. The risk area is
**AI-drafted SBS sub-step instructions** which often default to plain-text
numbers and need explicit MathML wrapping.

### What to wrap

When a variable holds a NUMERIC value used in a formula or calculation,
wrap each occurrence in `<math><mn>@Variable.var[X]</mn></math>`.

✗ Plain text:
```html
@Variable.var[E] + @Variable.var[F] + @Variable.var[G] = ?
```

✓ MathML wrapped:
```html
<math><mn>@Variable.var[E]</mn></math> + <math><mn>@Variable.var[F]</mn></math> + <math><mn>@Variable.var[G]</mn></math> = ?
```

### What NOT to wrap

Variables that hold STRINGS (names, methods, captions) stay as plain
`@Variable.var[X]`. Examples:
- Variable A holding a campus name like "Berkeley" → no math
- Variable B holding a method name like "plurality with elimination method" → no math
- Variable C holding a preference table HTML → no math

### Centered formula blocks

Standalone formula blocks must use `<p class="text-center">`, NOT inline
styled divs.

✗ Don't use:
```html
<div style="text-align:center;margin:0.5em 0;">SD = (Total Population) &divide; (Total to be Apportioned)</div>
```

✓ Use:
```html
<p class="text-center">SD = (Total Population) &divide; (Total to be Apportioned)</p>
```

This applies to BOTH AI-drafted SBS instructions AND any other authored
content. Captured Hawkes content already uses `<p class="text-center">`.

### Audit checklist for SBS sub-step instructions

When drafting or reviewing SBS sub-step instructions, check:
1. ☐ Every numeric variable wrapped in `<math><mn>@Variable.var[X]</mn></math>`
2. ☐ Every formula block in `<p class="text-center">` (not styled divs)
3. ☐ No `<strong>` or `<em>` tags
4. ☐ No "Step N." prefix
5. ☐ Variables that are NAMES (campus, method, etc.) stay plain text

---

## Deep MathML rule (added Apr 29 late evening, second pass)

The "ExpressionBuilder" rule goes BEYOND wrapping individual numbers. **All
calculation expressions and formula declarations must be in proper MathML,
matching how Hawkes encodes them in captured content.**

### Multi-operand expressions go in ONE math block

✗ Don't do (separate math islands with plain-text operators):
```html
<math><mn>@Variable.var[E]</mn></math> + <math><mn>@Variable.var[F]</mn></math> + <math><mn>@Variable.var[G]</mn></math> = ?
```

✓ Do (single math block with operators inside):
```html
<math><mn>@Variable.var[E]</mn><mo>+</mo><mn>@Variable.var[F]</mn><mo>+</mo><mn>@Variable.var[G]</mn><mo>=</mo><mtext>?</mtext></math>
```

The single-block form renders consistently as a math expression. The
multi-island form renders as math-text-math-text-math, which breaks the
typesetting.

### Formula declarations use mstyle + mfrac

For declarative formulas like "SD = total population ÷ total to apportion":

✗ Don't do (plain text):
```html
SD = (Total Population) &divide; (Total to be Apportioned)
```

✓ Do (MathML with displaystyle and mfrac):
```html
<math><mstyle displaystyle="true">
  <mi>SD</mi>
  <mo>=</mo>
  <mfrac>
    <mtext>total&#160;population&#160;in&#160;a&#160;group</mtext>
    <mtext>total&#160;number&#160;of&#160;items&#160;to&#160;be&#160;apportioned</mtext>
  </mfrac>
</mstyle></math>
```

Note: use `&#160;` (non-breaking space) inside `<mtext>` blocks so the words
don't break across lines mid-formula. Match Hawkes' phrasing exactly
("total population in a group" not "Total Population").

### Standard formula MathML for VLM2 13.3

For reference, the Hawkes-canonical formulas as used in 13.3 cases:

**Standard Divisor:**
```html
<math><mstyle displaystyle="true"><mi>SD</mi><mo>=</mo><mfrac><mtext>total&#160;population&#160;in&#160;a&#160;group</mtext><mtext>total&#160;number&#160;of&#160;items&#160;to&#160;be&#160;apportioned</mtext></mfrac></mstyle></math>
```

**Standard Quota:**
```html
<math><mstyle displaystyle="true"><mi>SQ</mi><mo>=</mo><mfrac><mtext>population&#160;of&#160;the&#160;subgroup</mtext><mtext>standard&#160;divisor</mtext></mfrac></mstyle></math>
```

**Division calculation (e.g., SD = X ÷ Y):**
```html
<math><mi>SD</mi><mo>=</mo><mn>@Variable.var[H]</mn><mo>&divide;</mo><mn>@Variable.var[I]</mn></math>
```

### Updated audit checklist for SBS sub-step instructions

1. ☐ Every numeric variable wrapped in MathML
2. ☐ Multi-operand expressions in a SINGLE `<math>` block (not separate islands)
3. ☐ Formula declarations use `<math><mstyle displaystyle="true">...</mstyle></math>` with `<mfrac>` for fractions
4. ☐ Variable names that are STRINGS (campus name, method) stay plain text
5. ☐ Centered math wrapped in `<p class="text-center">`
6. ☐ No `<strong>` or `<em>` tags
7. ☐ No "Step N." prefix

---

## ExpressionBuilder format (added Apr 29 night, third pass — final)

**ExpressionBuilder is NOT MathML.** It uses LaTeX-like syntax stored in
the top-level `expressions` array, referenced inline as `@Expression[N]`.

### Storage format

Top-level `expressions` array entries:
```json
{
  "id": "<UUID>",
  "index": 0,
  "value": "SD=\\dfrac{\\variable[var][H]}{\\variable[var][I]}",
  "mathml": "<math xmlns=\"http://www.w3.org/1998/Math/MathML\" display=\"block\">...</math>"
}
```

- `value` = the LaTeX representation (the canonical source of truth for QB)
- `mathml` = the rendered MathML (used for display)
- `index` = the integer used in `@Expression[N]` refs
- Variable references in LaTeX use `\variable[var][X]` (NOT `@Variable.var[X]`, NOT `VAR[X]`)
- Variable references in MathML use `@Variable.var[X]` inside `<mtext>...</mtext>`

### Inline reference

In any field (instruction, solution, EE, hint, questionStatement) reference
expressions as:
```html
<p class="text-center">@Expression[0]</p>
```

QB substitutes the rendered expression when displaying.

### LaTeX macros used by Hawkes

- `\dfrac{numerator}{denominator}` — display-style fraction
- `\cdot` — multiplication dot
- `\cancel{X}` — strikethrough
- `\overset{X}{Y}` — X above Y
- `\underset{X}{Y}` — X below Y
- `\text{...}` — text inside math
- `\variable[var][X]` — variable reference
- `\unitapplication\unit{mL}` — unit notation
- `\left(...\right)` — auto-sizing parens

### Standard formulas for VLM2 13.3

| Purpose | LaTeX `value` |
|---|---|
| SD formula declaration | `SD=\dfrac{\text{total population in a group}}{\text{total number of items to be apportioned}}` |
| SQ formula declaration | `SQ=\dfrac{\text{population of the subgroup}}{\text{standard divisor}}` |
| SD calculation | `SD=\dfrac{\variable[var][H]}{\variable[var][I]}` (vars depend on case) |
| SQ calculation | `SQ=\dfrac{\variable[var][K]}{\variable[var][J]}` (vars depend on case) |
| Addition | `\variable[var][E] + \variable[var][F] + \variable[var][G] = ?` |
| Bare variable | `\variable[var][K]` |

### Audit checklist (final, supersedes all earlier versions)

When drafting SBS sub-step instructions:
1. ☐ All formulas/expressions stored as entries in top-level `expressions` array
2. ☐ Each entry has `id` (UUID), `index`, `value` (LaTeX with `\variable[var][X]`), `mathml`
3. ☐ Inline references use `@Expression[N]` matching the index
4. ☐ Bare variables that are NUMBERS in calculations also become expressions (e.g., "the SD is @Expression[N]")
5. ☐ String variables (campus names, methods) stay as `@Variable.var[X]` plain text
6. ☐ Centered formulas wrapped in `<p class="text-center">@Expression[N]</p>`
7. ☐ No raw MathML in fields (it goes inside the expression entry's `mathml` field)
8. ☐ No plain-text formulas like "SD = X / Y"
9. ☐ No `<strong>`, `<em>`, `<div style>`
10. ☐ No "Step N." prefix in SBS instructions

### Why this matters

QB's ExpressionBuilder treats expressions as first-class objects. Each
expression has a single canonical LaTeX representation that QB can re-render
as MathML, copy as LaTeX for export, validate, etc. Inline MathML breaks
this — QB doesn't know it's a formula, just sees raw HTML.

---

## FR wrong-answer EEs + FR GEE format (added Jul 20 2026, TH6 review — BINDING)

FR calculation steps should carry a few **wrong-answer entries** (credit 0)
for the common misconceptions, each with its own `explainError` — plus a
full GEE. Two hard rules learned the hard way in TH6:

### FR wrong-answer EE = SAME format as the MC per-distractor EE

One "Remember that ..." reminder sentence (Hawkes voice, states the correct
concept), inline `@Expression[N]` refs for every number, then the closer.
Nothing else.

**Exception (team rule C10, 2026-11-10):** when the wrong answer is a correct
step of the right method and the student only has not finished (a decimal where
a percentage is asked, an unrounded value), the EE says so and names the missing
step: "You're on the right track! Don't forget to write the answer as a
percentage instead of a decimal." or "You're almost there; don't forget to round
to 2 decimal places." Use it only for an answer that is a correct step of the
right method.

**When possible, add it.** On an FR calculation step, the value a student gets by
forgetting the last step (the decimal when a percentage is asked, the unrounded
value, the value before the final subtraction) is one of the wrong-answer entries
(credit 0), with this feedback. Check it does not round to an accepted answer in
any iteration.

```html
Remember that the sample standard deviation divides by n minus @Expression[5], not by n.<br /><br />You may want to check your work and try again.
```

- **NO scenario / question stem / data table** — the tutor header already
  renders above every EE. The stem lives ONLY in the tutor header.
- **NO "The answer you submitted is incorrect." opener** (that phrase is only
  the MC filler GEE / captured-content contexts — never authored FR EEs).
- **NO `<p>Your answer: ...</p>` line** (QB auto-renders the student input).
- **NO centered `<p class="text-center">` blocks** — keep expression refs inline.
- Never attach an `explainError` to a credit-100 answer.
- Wrong values must clear the step Tolerance band around every correct answer
  (collision check via `hawkes-qb-tech-answers`).

### FR GEE = header + "mistake in one of the following" list

The FR step's `explainError` (the GEE, which fires on any unmatched wrong
input) is NOT one phrase. Structure:

1. The standard header block ("You were asked to ..." + scenario + data
   table — same as Hint/Solution, and naming the ACTUAL question, never
   "a numeric answer for the question shown"), ending with `<br />&nbsp;`, then
   the `<br />\n<br />\n` divider;
2. EITHER the definition form (one formula: the definition, the formula centred,
   what each variable represents; Elite 2026-11-10, see "One structure, never
   both" above) OR `You may have made a mistake in one of the following:` followed by a
   numbered `<ol>` of the step's common errors (numbers via `@Expression[N]`),
   never `<ul>` bullets and never `&bull;` lines (Elite, 2.4.TB21 and 2.1.RD2,
   2026-09-24; supersedes the `<ul>` this line used to prescribe);
3. `You may want to check your work and try again.`

The trailing `<br />&nbsp;` on the GEE header is house formatting: it renders an
invisible blank line between the restated question and the explanation. The data
table repeats in the header **without** its "Copy Data" button — the button lives
only in the question statement / `questionHeader`.

Reference implementation: **TH6** `BEG_4e_3_1/3_2/3_3/12_1/12_2_TH6.json`
(all eight FR steps). Grouped answer boxes (e.g. three method-consistent
(Q1, Q3) pairs) use per-answer `textBoxes` with `frPattern:
"multipleAnswers"` — see FORMAT_B_SCHEMA §3.
