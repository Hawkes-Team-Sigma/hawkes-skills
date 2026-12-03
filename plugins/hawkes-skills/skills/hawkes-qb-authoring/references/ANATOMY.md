# Writer JSON Anatomy
## Field-by-field reference, grounded in real shipped questions

This document dissects a real, deployed Hawkes question and explains what each field is, what it should look like, and what it should NOT look like. Use it as a reference when generating writer JSON from AC.

**The single most important rule:** every field has a *purpose* and a *voice*. Match Hawkes patterns rather than producing generic "textbook" output.

---

## Formatting standards (Rebecca Johnson, Apr 28 2026; #6-#10 from the 3.1.CQ6 accessibility/QA review, Aug 2026)

These rules apply to ALL question content — `questionStatement`, `instruction`, `hint`, `solution`, `explainError`. They override anything else in this doc that conflicts.

### 1. No italics or bolding unless the AC explicitly asks for them

Do NOT add `<em>`, `<i>`, `<strong>`, or `<b>` tags as decoration. Plain text is the default.

**Exceptions** — bold is appropriate when:
- A boxed/bolded final answer in `solution` (the answer at the end of the worked solution)
- A specific variable value the student needs to identify (e.g., `<strong>@Variable.var[A]</strong>` when the question is about that specific candidate)
- The AC explicitly says "bold this term" or similar

If you find yourself adding emphasis "for clarity" or "for emphasis" without the AC asking, **remove it.**

### 2. Calculations not part of a sentence are centered

When a math expression stands alone (not embedded in a sentence), wrap it in a centered div:

```html
<div style="text-align:center;">SD = total population &divide; items to apportion</div>
```

NOT this (left-aligned and embedded):
```html
SD = total population &divide; items to apportion
```

When a calculation IS part of a sentence, leave it inline:
```html
The standard divisor is total population &divide; items to apportion.
```

### 3. Numbers should be in ExpressionBuilder

Even when a number is a literal (not a variable), prefer rendering it through ExpressionBuilder rather than as raw text in the HTML. This ensures consistent typography.

There are some exceptions where raw numbers are acceptable (e.g., simple integers inline in prose). When in doubt, use ExpressionBuilder.

### 4. SBS instructions do NOT begin with "Step N."

The QB platform handles step labeling automatically. Do NOT open `instruction` with `<strong>Step 1.</strong>` or "Step 1." or any variant.

✅ Good: `"First, count the total first-place votes by reading across the top row."`  
❌ Bad: `"<strong>Step 1.</strong> First, count the total first-place votes..."`  
❌ Bad: `"Step 1. First, count..."`

This applies to ALL new questions — both AC-authored and CB rebuilds. Even when the original CB question used "Step 1." formatting, **drop it in the rebuild.**

### 5. Named references in the AC must be preserved exactly

If the AC mentions a specific table, figure, or grid by name (e.g., "Pairwise Comparison Grid for Banquet Cuisine"), the generated content MUST use that exact name. Do NOT substitute generic phrasing like "the grid above" or "see the previous step."

This rule applies even when the named element appears in a different SBS step. If the AC says *"Provide the [Specific Named Table] in this step,"* the question content must reference that table by name and ensure the right table is shown — not the table from the previous step.

If the AC names something but doesn't provide its content, **stop and ask** rather than substituting.

### 6. Tutor restatements name the ACTUAL question

Every tutor header ("You were asked to ...") must restate the real task and the
real information. The generic filler is banned:

❌ Bad: `"You were asked to provide a numeric answer for the question shown."`
✅ Good: `"You were asked to determine the median home price for the following data."`

This applies to the Hint, Solution, SBS step headers, and the GEE. A student who
opens a tutor should be able to read the question from the tutor alone.

### 7. Lists use `<ol>` / `<ul>`, never bullet characters

`<ol><li>…</li></ol>` for numbered/ordered items, `<ul><li>…</li></ul>` for
bullets. Do **not** hand-build a list with `&bull;`, a bullet glyph, `-`, `*`, or
`<br />`-separated lines — screen readers announce no list, no item count, and no
position, and the indentation drifts from the rest of the bank.

❌ Bad: `&bull; the sample mean<br />&bull; the sample standard deviation`
✅ Good: `<ul><li>the sample mean</li><li>the sample standard deviation</li></ul>`

### 8. Single-character variables are wrapped in `<var>`

`<var>n</var>`, `<var>x</var>`, `<var>p</var>`, `<var>s</var>` — every standalone
single-letter variable in prose or tutor text. Multi-character function names
(`NORM.DIST`, `IQR`) are `<code>` or plain text, not `<var>`. Numbers still go
through the ExpressionBuilder (#3); `<var>` is for letter symbols only.

### 9. Accessibility: formulas, cell ranges, and Roman numerals need spoken labels

NVDA reads glyphs literally — `x` with a bar becomes "x", `*` becomes "star",
`A1:A4` becomes "A1 colon A4", `/` becomes "slash", parentheses are dropped. Hide
the visual string and give the whole thing one spoken twin beside it:

```html
<span aria-hidden="true"><code>=AVERAGE(A1:A4)</code></span><span class="sr-only">equals AVERAGE, open parenthesis, A1 to A4, close parenthesis</span>
<span aria-hidden="true">Type I Error</span><span class="sr-only">Type one Error</span>
```

**`aria-label` is retired for content** (official standard, 2026-08-13) and is a
hard ERROR in `validate_format_b.py`. SVGs are the one exception, using
`aria-labelledby` + `<title id>` + `<g aria-hidden>` + a trailing `sr-only` div.

Full symbol→word table and the pre-delivery checks:
`hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md`.

### 10. Answer text boxes are sized to the expected answer

The QB editor's **Text Box Size** dropdown (in the Answer(s) panel) offers exactly
four values: **Auto**, **Small**, **Medium**, **Large**. They map to
`metadata.TextBoxSize` in Format B.

- **Never ship `Auto`.** That is the default and it is what the 3.1.CQ6 review
  flagged. Pick a real size.
- **The control is per STEP, not per text box** — it sits above Answer 1 and
  governs every box in the step. A step with a lower/upper pair gets one size for
  both, so size to the **longer** of the two.
- Size to the **longest accepted answer across all iterations**, counting the sign,
  decimal point, and thousands separators — but *not* anything that renders in the
  `prefix`/`suffix` (a `$` or `%` sitting outside the box doesn't consume width).
> **Writer version matters.** Setting `metadata.TextBoxSize` only takes effect with
> **HQ Writer v2.11.43+** — earlier versions filed it under `Metadata`, where QB never
> reads it, and the box silently stayed on `Auto`. The Collector also does not scrape
> step `Metadata`, so a round-tripped question loses the size unless it is re-set.

**Calibration (extend this table as questions are approved):**

| Size | Confirmed on | Answer string |
|---|---|---|
| `Small` | 3.1.CQ6 | `82.75` — 5 characters, 2 decimal places |
| `Medium` | *(not yet calibrated)* | |
| `Large` | *(not yet calibrated)* | |

Read `Small` as "a short numeric answer" — a statistic, a count, a percent, on the
order of half a dozen characters. The exact character thresholds between the three
sizes are not documented platform-side, and **the editor does not reveal them** —
verified by A/B: the same question saved at `Small` and again at `Medium` renders
an identical `519.33 × 43.14` answer card (`div#answer-1-1-1.card-body`, Bootstrap
column width), and the `select#textBoxSizes` control is a fixed `202.84 × 38`
either way. Only the student/preview `<input>` reflects the choice, so don't
re-run this experiment in the editor. Until Medium and Large are
calibrated, **match the most recent approved question of similar answer length**,
and preview the student view if an answer is unusually long.

### 11. Multi-box answers: lock the order and space the boxes

From the 3.1.RD1 review (Aug 2026). Verified against QB's model, not inferred.

**Lock the answer order.** When several boxes together form one answer (mean AND
median, lower AND upper), a student who swaps them must NOT get credit. Author the
answer with a per-answer `textBoxes[]` array — the writer then emits N
FreeResponseAnswers x M TextBoxes and sets `AllAnswersAreLocked = true`, with
`OrderLocked = true` on each answer. Do NOT use separate top-level answers for the
two values; those are independently swappable.

**Space the boxes.** Every box EXCEPT the last gets a spacer in its `suffix`, or
the boxes render flush against each other:

- **After a comma or semicolon, ONE space:** `";&nbsp;"` or `",&nbsp;"`, the way
  the answer would be typed in a sentence (Elite's 3.3 CQ1).
- **Nothing between the boxes, or only a unit such as `%`, TWO spaces:**
  `"&nbsp;&nbsp;"` or `"%&nbsp;&nbsp;"`, so two bare boxes do not read as one
  (Elite's 3.1 RD1 and 5.4 CQ2).

Spaces never move a box to a new line; that takes a `<br />`. Older questions
with a comma followed by two spaces are fine and need no edit:

```json
"textBoxes": [
  { "value": "\\variable[var][C]", "prefix": "@Expression[0]", "suffix": "&nbsp;&nbsp;" },
  { "value": "\\variable[var][D]", "prefix": "@Expression[1]" }
]
```

### 12. `ShowPreviousStepAnswer` on any part that builds on an earlier one

`metadata.ShowPreviousStepAnswer` is a **boolean**. `false` on the first part;
`true` on every later part whose question or solution uses the answer from an
earlier part — the student can then see what they answered. 3.1.RD1 ships
`false / true / true` across its three parts.

### 13. Say "part", not "step"

When referring back, write "Based on your answers in **Part 1**", never "Step 1".
QB labels the steps itself and the two words together confuse students.

### 14. Real-time data: cite the source once

For live/real-time data the `<small><em>Source: ...</em></small>` line belongs in
the question statement / `questionHeader` **only**. Do not repeat it in the hint,
solution, or explain-errors — the tutor already restates the scenario.
The line follows the book's citation pattern (Hala 2026-12-03):
`Source: Last, First. "Title." Publisher. Day Mon. Year. URL (access date).`
(hawkes-beg-authoring-rules "Source line format").

### 15. Never reveal the answer in a hint or explain-error

A hint or EE may name the method, the formula, or the misconception. It must not
state the value the student is being asked for. (Not machine-checkable — read the
tutors before delivery.)

---

## The four Hawkes feedback channels — get these right

These are the four places students get text from Hawkes. They serve different jobs and have different voices. **Confusing them is the #1 failure mode.**

| Channel | When students see it | Length | Voice |
|---------|---------------------|--------|-------|
| **`hint`** | Student clicks "Hint" before answering | 1–3 sentences | Leading; orients without giving away |
| **`explainError`** (top-level) | Student gets the FINAL question wrong | 3–6 sentences | Diagnostic; identifies likely misconception |
| **`solution`** | Student answers the full question (right or wrong) | 5–15 lines | Pedagogical; shows the work step-by-step |
| **`explainError`** (per-substep) | Student gets a specific SBS sub-step wrong | 2–4 sentences | Targeted; addresses that specific step's error |

These are sometimes abbreviated as:
- **EE** = explainError on the top-level step (overall wrong-answer feedback)
- **GEE** = "generic" or "granular" explainError on each SBS sub-step
- **SEE** = solution explainError (rare; only if the solution itself has branching)

---

## The structural skeleton

```
{
  "questionId": "...",                    [auto-generated UUID]
  "name": "...",                          [the SME's title — "VLM2 13.3 Case 2..."]
  "folder": "...",                        [where it lives in QB]
  "difficulty": "Low Difficulty",         [Low / Medium / High]
  "scenario": "...",                      [SME's plain-English scenario summary]
  "answerType": "freeResponse" | "multipleChoice",   [TOP-level answer type]
  "questionStatement": "...",             [the MAIN scenario text — see below]
  "_writerMode": "create",                [usually "create"]
  "variables": [...],                     [iteration data]
  "iterations": [],
  "expressions": [...],                   [if MathML/LaTeX expressions are used]
  "visuals": [...],                       [if a graph is needed]
  "steps": [
    {
      "step": 1,
      "totalSteps": 1,
      "questionStatement": "...",         [usually the SAME as top-level]
      "questionTemplate": "...",          [usually the SAME as questionStatement]
      "answerType": "freeResponse" | "multipleChoice",
      "answers": [...],                   [the FINAL answer to the question]
      "hint": "...",
      "solution": "...",
      "explainError": "...",              [TOP-level wrong-answer feedback]
      "stepByStep": [                     [the SBS sub-steps — for multi-step Qs]
        { sbsStep: 1, instruction: "...", answers: [...] },
        ...
      ]
    }
  ]
}
```

---

## Field-by-field, with real examples

### `name`
The SME's title. Should clearly identify the question for someone browsing QB.

✅ Good: `"VLM2 13.3 Case 2 (Standard Divisor — apportionment)"`  
❌ Bad: `"Question 5"` or `"Untitled"`

### `scenario`
A short plain-English description of what the question is about. Used internally for navigation and search.

✅ Good: `"Standard divisor with FTE/enrollment branching"`  
❌ Bad: `"Math question"`

### `questionStatement` (top-level AND inside step 1)

This is the **main scenario** — the umbrella problem statement that wraps all SBS sub-steps. **For multi-step problems, this is critical and the AI often misses it.**

It should:
- Set up the real-world context (the scenario)
- State what the student needs to find
- NOT include step-by-step instructions (those go in `stepByStep[i].instruction`)
- Use `@Variable.var[X]` for substitutions

**Real example (VLM2 13.3 Case 2):**
```html
As part of a "green" initiative pilot program, California wants to apportion 200
new electric vehicles to three universities&mdash;@Variable.var[A], @Variable.var[B],
and @Variable.var[C]&mdash;based on @Variable.var[K]:<br /><br />
@Variable.var[H]<br /><br />
Find the standard divisor (SD) for this apportionment.
```

Notice:
- Sets up scenario (California, electric vehicles, 3 universities)
- States the goal ("Find the standard divisor")
- Uses `@Variable.var[X]` substitutions
- Does NOT explain HOW to find SD — that's the SBS sub-steps' job

**For single-step questions** (no SBS), the questionStatement IS the question. For multi-step, it's the wrapper.

✅ Good: Sets context + states what to find  
❌ Bad: Just "Solve for x." with no scenario  
❌ Bad: "Step 1, do this. Step 2, do that." (steps belong in SBS)

### `questionTemplate`
Usually IDENTICAL to `questionStatement`. The userscript needs both fields populated. Just copy the same value.

### `answerType`
Either `"freeResponse"` or `"multipleChoice"`. Set this both at top-level AND inside `step[0]`. They should match.

### `answers` (top-level / final answer)
The final answer to the entire question. For FR, an array with the correct value (and optionally distractor values for partial credit). For MC, an array of options.

**FR example:**
```json
"answers": [
  { "value": "\\variable[var][L]", "isCorrect": true, "credit": 100 }
]
```

**MC example:**
```json
"answers": [
  { "text": "Yes, the majority criterion is satisfied.", "isCorrect": true, "credit": 100 },
  { "text": "No, the majority criterion is not satisfied.", "isCorrect": false, "credit": 0 }
]
```

Notice the difference: FR uses `value` with `\variable[var][X]` (LaTeX format for the math evaluator). MC uses `text` with `@Variable.var[X]` (HTML format for rendering).

### `hint`

**Voice:** brief, leading, doesn't give away the answer.

**Real example (CLC 2.5.1a):**
```html
You were asked to determine the interval(s) where @Expression[7] is continuous,
given its graph.<br /><br />
A function is continuous on an interval if its graph has no holes, jumps, or breaks
on that interval.
```

Notice:
- Restates what was asked (helps reorient the student)
- Provides the key concept they need
- Does NOT show how to apply it
- Does NOT give the answer

**Length:** 2–4 short sentences. NOT a paragraph of theory.

✅ Good: "Recall that the standard divisor is total population ÷ items to apportion."  
❌ Bad: "First, add up populations: 5000 + 7000 + 3000 = 15,000. Then divide..."  (gives away the work)  
❌ Bad: "" (empty hint — for some questions hint is intentionally empty if SBS sub-steps already provide guidance)

**Important:** Many shipped questions have **empty hint fields** (`""`) when the SBS sub-step instructions are sufficient. Empty is fine.

### `explainError` (top-level — the EE)

**Voice:** diagnostic. Identifies the likely misconception. Does NOT show the full solution (that's what `solution` is for).

**Real example (VLM2 13.3 Case 2):**
```html
You were asked to find the standard divisor (SD) for the apportionment of 200
electric vehicles among three university campuses.<br /><br />
The answer you submitted is incorrect.<br /><br />
A common error is forgetting to add all the campus populations before dividing.
Recall: SD = total population ÷ number of items to apportion.<br /><br />
Try recalculating, making sure you include every campus's value in the total.
```

Notice the four-part structure:
1. Restate what was asked (1 sentence)
2. State that the answer is incorrect (1 sentence — almost always literally `"The answer you submitted is incorrect."`)
3. Identify likely error or pattern (1–2 sentences)
4. Direct the student back to action (1 sentence)

**Length:** 3–6 sentences. About 200–500 chars.

✅ Good: Names the misconception ("A common error is..."); points the student back to a concrete next action.  
❌ Bad: Just "Wrong, try again."  
❌ Bad: A full re-derivation (that's what `solution` is for)  
❌ Bad: Vague encouragement with no diagnostic content

### `solution`

**Voice:** pedagogical, shows the work, ends with the answer in **bold** or boxed.

**Real example (VLM2 13.3 Case 2):**
```html
You were asked to find the standard divisor (SD) for the apportionment of 200
electric vehicles among three university campuses.<br /><br />
The total population is the sum of the student enrollments:<br />
@Variable.var[D] + @Variable.var[E] + @Variable.var[F] = @Variable.var[G]<br /><br />
The total number of items to apportion is 200.<br /><br />
SD = total population ÷ items to apportion<br />
SD = @Variable.var[G] ÷ 200<br />
SD = <strong>@Variable.var[L]</strong>
```

Notice:
- Restates the goal (1 sentence — same opener as EE, since both start by reorienting)
- Shows the formula
- Plugs in actual values from the iteration
- Ends with the answer in `<strong>` tags

**Length:** 5–15 lines. Shows enough work for the student to learn from, doesn't write paragraphs.

✅ Good: Shows formula → substitution → answer (boxed/bolded)  
❌ Bad: Long verbal explanation with no math  
❌ Bad: Just the final answer with no work  
❌ Bad: Reproduces the entire textbook section

**Use `@Variable.var[X]`** for any value that varies per iteration. Inside math, use `<math><mn>@Variable.var[X]</mn></math>` for numeric substitution within MathML.

### `stepByStep` — the SBS sub-steps

For multi-step questions, this is an array. Each entry is a sub-step with its own instruction and answer.

**Sub-step structure:**
```json
{
  "sbsStep": 1,
  "answerType": "freeResponse" | "multipleChoice",
  "instruction": "<strong>Step 1.</strong> ...",
  "answers": [...]
}
```

**`instruction` voice:** action-oriented, tells the student what to DO. Concise, leading. Real examples (with the now-deprecated "Step N." prefix removed per Apr 28 standards):

✅ Good: `The standard divisor (SD) is calculated using the following formula: ...<br />First, find the total population by adding the campus values.`

✅ Good: `There are still <strong>@Variable.var[M]</strong> vehicle(s) left to give out. The Hamilton method gives leftover items to the campus(es) with the largest fractional remainder.`

❌ Bad: `<strong>Step 1.</strong> Calculate the standard divisor.` (don't open with "Step N." — QB handles labeling)

❌ Bad: `Step 1: Calculate the standard divisor.` (too terse, no formula, no guidance, AND has "Step 1:")

### `explainError` (per-substep — the GEE)

When a sub-step has multiple answer options (especially MC), the wrong options can have their own `explainError` text. This is the per-substep wrong-answer feedback.

**Real example (VLM2 13.2 Case 4, SBS1 — wrong answer):**
```html
The answer you submitted is incorrect.<br /><br />
It appears your sum is off. Read across the top row of the preference table and
add each first-place vote count carefully.
```

Notice:
- Same opener as top-level EE: "The answer you submitted is incorrect."
- Identifies the specific error for THIS sub-step
- Points back to the action
- Shorter than top-level EE (about 2–3 sentences)

**Common pattern:** the correct answer in an SBS sub-step has **no** `explainError` field. Only the wrong answer(s) do. So an MC sub-step's answers array often looks like:

```json
"answers": [
  { "text": "638",  "isCorrect": true,  "credit": 100 },                          // correct: no EE
  { "text": "1275", "isCorrect": false, "credit": 0, "explainError": "..." }      // wrong: has EE
]
```

---

## The two trickiest patterns to get right

### Pattern 1: Multi-step problem with main scenario

The single most common failure mode is **forgetting to write the main scenario** (the umbrella `questionStatement` at top-level + step[0]). The AI sees the SBS sub-steps and writes those but skips the umbrella.

**Always check:** does the JSON have a `questionStatement` that sets up the scenario BEFORE the SBS sub-steps walk through it? If not, the question is broken — students see the SBS instructions with no context.

### Pattern 2: EE vs GEE distinction

| Field | Where | When | Example |
|-------|-------|------|---------|
| Top-level `explainError` | `steps[0].explainError` | Student got the FINAL answer wrong | "You were asked to find SD... The answer you submitted is incorrect. A common error is..." |
| Sub-step `explainError` | `steps[0].stepByStep[i].answers[j].explainError` | Student got SBS sub-step `i`'s answer wrong | "The answer you submitted is incorrect. It appears your sum is off. Read across the top row..." |

The top-level EE addresses the WHOLE question. The per-substep EE addresses ONE sub-step. They have different purposes — don't conflate them.

---

## Quick checklist before you submit YAML

When you finish converting AC to YAML, walk this list:

- [ ] Top-level `name` is descriptive (not "Untitled")
- [ ] Top-level `questionStatement` sets up the scenario with `@Variable.var[X]` substitutions
- [ ] If multi-step: the main scenario is in `questionStatement` (top + step[0]), NOT inlined in SBS sub-steps
- [ ] `hint` is 2-4 sentences, leading but not revealing — OR intentionally empty if SBS guides enough
- [ ] Top-level `explainError` follows the 4-part pattern: restate goal → "incorrect" → diagnose → redirect
- [ ] `solution` shows formula → substitution → bolded answer
- [ ] Each SBS sub-step's `instruction` is action-oriented and tells the student what to do — does NOT begin with "Step N." (QB labels the steps automatically)
- [ ] Wrong answers in SBS MC sub-steps have their own `explainError`; correct answers don't
- [ ] FR answer values use `\variable[var][X]` (LaTeX); MC answer text uses `@Variable.var[X]` (HTML)
- [ ] All apostrophes encoded as `&apos;`
- [ ] HTML entities used for special characters: `&mdash;`, `&divide;`, `&times;`, etc.

## A static question has an EMPTY Variable Manager (reviewer, 2.1.RD2, 2026-09-09)

A question is dynamic because its content REFERENCES `@Variable.NAME[COL]`, not
because rows are listed in the Variable Manager. If a question uses no variable
reference, `variables` is `[]` and the manager should be empty.

This one cannot be validated from the file: leftover rows live in QB, and a
Format B JSON that declares `"variables": []` does not necessarily clear them on
save (the writer patches the payload — see BATCH_SAVE_MECHANISM). So it is a
POST-SAVE check in the editor, alongside the text box size, the SBS
rounding/tolerance and the answer-order lock: open the Variable Manager and
delete anything the question does not reference.
