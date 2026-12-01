---
name: hawkes-qb-authoring
description: "Build Hawkes question-bank questions for any title as writer-input (Format B) JSON for the HQ Writer, and the bulk upload file for a batch. Covers the file format, iteration tables, variables and expressions, the house rules every title shares (tutor header, Hint, Solution, error explanations, wording, choices and giveaways, Expression Builder, spacing, tables and Copy Data, accessibility, answer-order lock, text box size, objective) and the known save errors. Statistics questions also follow hawkes-beg-authoring-rules. Triggers: build a QB question, Format B, writer JSON, HQ Writer, QB editor, iteration table, variables, expressions, text box size, Copy Data, eqalign, tutor header, 400 error on save, Math input error, bulk upload."
---

# Hawkes QB Building Rules (any title)

These are the rules for building a Hawkes question-bank question in any title:
the file you write, what the question must say, and how it is laid out for
students. Follow every rule in this file.

**Use with:**

| Skill | For |
|---|---|
| `hawkes-beg-authoring-rules` | Statistics titles (BEG, DBS, DIS): the rules only statistics needs (conditions, accepted technology answers and the table vs technology note, bell curves, the difficulty table). Its other rules are the same as this file. |
| `hawkes-qb-objectives` | The objective bank, the framework and the matcher (section 6) |
| `hawkes-qb-bulk-upload` | The bulk upload file for a batch of questions |

**Not part of these questions:** technology instruction blocks, method blocks,
Technology Instructions cards and screenshots. Do not build them.

The references in `references/` give the full file format: `FORMAT_B_SCHEMA.md`,
`ANATOMY.md`, `GRAPH_BUILDER_SCHEMA.md`, `SERVER_FIELD_REFERENCE.md`, and a
working example, `known_good_format_b.json`.

---

## 1. What a build gives you: two kinds of files

| File | What it is | How it gets into QB |
|---|---|---|
| **Writer JSON**, one per question | The question in Format B (see `hawkes-qb-authoring`) | Load it into the **HQ Writer** (v2.11.50 or later) in the QB editor and save. Use this for one question, or for a fix to a question already in QB, which it updates in place. |
| **Bulk upload file**, one per batch | All the writer JSONs of a batch converted into QB's upload format (`hawkes-qb-bulk-upload`), built with `--new-questions`: every writer file must first pass the validator with 0 errors | In QB, open **Bulk Upload**, choose the folder, pick the file. |

Both come from the same writer JSON, so every rule here applies to both. Keep the
writer JSONs: they are the record of each question.

About Bulk Upload:
- It **always creates new questions**, even when the file came from questions
  already in QB. Upload each file once, or you get duplicates.
- It does not carry the **objective**. Set each question's objective in QB after
  the upload (it is in the question's writer JSON).
- A file may be at most 5 MB. A bigger batch is split into `_part1`, `_part2`, ...;
  upload every part once, into the same folder.
- A cell an expression shows as text (`<mtext>`) is shown in Learn from its MathML
  form; the converter fills that in and makes no file when a cell has none. Fix
  the cell in the writer JSON, then convert again.
- After an upload, open one version of each question in Learn and read the stem
  and Solution: a gap where a number or sign belongs means a cell is wrong.

**Settings every free-response step must have.** Bulk Upload does not fill in
defaults, so a missing setting changes how students are graded. The bulk upload
converter stops with an error when `DecimalAccuracy` or `ShowPreviousStepAnswer`
is missing; set the other two as well:

| Setting | Value |
|---|---|
| `DecimalAccuracy` | The decimal places the stem's rounding instruction asks for, as text (`"2"`). Without it, QB grades by whole numbers. |
| `Tolerance` | `"0"` |
| `ShowPreviousStepAnswer` | `"true"` on a later step that uses an earlier step's answer, `"false"` otherwise (always `"false"` on step 1) |
| `TextBoxSize` | `Small`, `Medium` or `Large`, sized to the longest accepted answer in any version. Never `Auto`. Small is 100×30, Medium 200×60, Large 300×90. A Step-By-Step sub-step sets its own as `sbs.textBoxSize`, next to its metadata, not inside it. |

Write the full `metadata` object on every step, including the keys that are easy
to leave out: `AnswersPerLine`, `FRAnswersPerLine`, `MCAnswersPerLine`,
`Separator`, `CaseSensitive`, `RequireUnsimplifiedCheck`, `ShuffleSetOfValues`,
`CheckAdditionalUnsimplifiedForms`, `CheckUnsimplifiedCoefficientInFraction`.
A sub-step's DecimalAccuracy follows what that sub-step asks for (a sub-step
rounded to 2 places is `"2"`), not the final answer's.

---

## 2. Words used in this skill

| Word | Meaning |
|---|---|
| **Format B / writer JSON** | The file format a question is written in; the HQ Writer reads it |
| **HQ Writer** | The browser extension that loads a writer JSON into the QB editor |
| **Expression Builder** | QB's math editor. Its items are stored as LaTeX (`value`) and MathML (`mathml`) |
| **Stem** | The question statement the student reads first (`questionStatement`, or the shared `questionHeader` of a multi-part question) |
| **Step / Part** | One answer the student gives. A multi-part question calls them Part 1, Part 2, ... |
| **Version** | One row of the iteration table: one set of numbers the student may get. The rules file calls it an iteration. |
| **Variable** | A column of the iteration table, used as `@Variable.NAME[COL]` |
| **Expression** | A math item built in the Expression Builder, used in text as `@Expression[N]` |
| **Tutor fields** | Hint, Solution, Step-By-Step (SBS), General Error Explanation (GEE) and the error explanation (EE) on each wrong answer |
| **Tutor header** | The top of a tutor field: "You were asked to ..." and the full question, above the divider |
| **Divider** | `<br />\n<br />\n`, the break that splits a tutor field into header and body |
| **Spoken twin** | `<span aria-hidden="true">visible</span><span class="sr-only">spoken</span>`: what a screen reader says in place of the visible text (`sr-only` text is read aloud but not shown) |
| **CQ / RD / TB** | Question types: conceptual, real data, textbook-style |

---

## 3. The writer JSON (Format B)

| Format | What it is |
|---|---|
| **A (scraped)** | An array `[{...}]` with `_collector` and filled `iterations[]`. Comes out of QB through the collector. |
| **B (writer input)** | One object, `_writerMode: "nativeSynthesis"`, empty `iterations[]`. This is what you write. |
| **C (server payload)** | PascalCase, built by the writer and the bulk converter. Never written by hand. |

- **One object** `{...}`, never an array.
- **Required top-level fields**: `questionId`, `name`, `folder`, `difficulty`, `scenario`, `answerType`, `questionStatement`, `_writerMode: "nativeSynthesis"`, `variables`, `iterations: []` (empty), `expressions`, `visuals`, `steps`; plus `objectiveId`, `objective` and `field` (section 6).
- **Every id is a real UUID v4**: `questionId`, every `variables[].id`, `expressions[].id` and `visuals[].graphId`. A made-up string gives a 400 on save. `scripts/build_format_b.py` stamps fresh ones into a draft.
- **Name**: BEG 4e files are `BEG_4e_<chapter>_<lesson>_<CODE>.json` with `"name": "BEG 4e <chapter>.<lesson>.<CODE>"`, where `<CODE>` is `CQ`, `RD` or `TB` plus a number. Other titles: the name the Sigma team gives you.
- Multiple-choice answers use `text`; free-response answers use `value`.
- A multi-part question uses `_writerMode: "multiStepMixed"`, with the shared scenario in `questionHeader`; every step's tutor header still repeats the full scenario and its table or figure.
- `stepByStep` is a list of sub-steps with lowercase keys (`sbsStep`, `instruction`, `answerType`, `answers`, and optionally `hint`, `solution`, `explainError`); `answerType` is required on each.

**Versions (the iteration table)**
- A fixed question has an empty `variables` list and literal numbers.
- An iterated question keeps every version in `variables[N].set`: one row per version, one column per value, `type: "Set"`. `iterations[]` stays empty.
- Text refers to a cell as `@Variable.NAME[COL]` (`@Variable.VAR[A]`), where `NAME` is the variable's `name` and `COL` its column letter.
- Put each derived value (a key, a wrong answer, an intermediate result) in its own column; never build an answer from several references.
- A per-version figure (a whole SVG with its description) can be one column. A data table is never held in one cell: each value is its own expression (section 9). Copy Data buttons stay in the stem, never in a cell.
- At least 8 to 10 versions. Use more, up to about 50, when every version stays realistic; never pad with unrealistic, repeated or name-only rows.
- Every number in every version is realistic, and real data matches its source.

**Graphs**: prefer geometry defined by points (`<parabola definedby="points">` with three points, `<line definedby="twopoint">` with two) over coefficients. Full schema: `references/GRAPH_BUILDER_SCHEMA.md`.

---

## 4. Saving with the HQ Writer, and save errors

Saving is four steps:
1. Load the writer JSON into the HQ Writer.
2. Click **Save**: the writer pastes it into the editor.
3. **Disarm** the writer.
4. Click **Save** again. Skipping the disarm is the most common cause of a 500 error.

When a save fails, open the browser's DevTools, **Network** tab, and read the **Response** of the failed request. A **400** is a field the server refused (check the UUIDs first, then the required fields, then object vs array). A **500** usually means the writer was still armed: disarm and save again.

| Error | Cause and fix |
|---|---|
| "Only one answer can be marked correct in Radio mode" | A select-all step (two or more correct answers). In the QB editor switch that step's answer mode to **Checkbox** before pasting; the writer cannot set it. `Steps[N]` counts from 0. |
| "Metadata key 'TextBoxSize' is not recognised" | A Step-By-Step sub-step has `TextBoxSize` inside its `metadata`. Keep only its own `textBoxSize`. |
| "Expression MathML is required" | An expression has an empty `mathml`. Every expression needs MathML made from its LaTeX (MathJax `tex2mml`), with each `\variable[NAME][COL]` as `<mn>@Variable.NAME[COL]</mn>`. Never empty an unused expression: remove it and renumber the later ones and their `@Expression[n]` references. |
| "Answer[0] Text Box[0] MathML is required" | A free-response answer with structure (a fraction, power or root). Give the answer a `textBoxes` entry with its MathML and set the step's `frPattern` to `"multipleAnswers"`. |
| "Math input error" in the preview | An expression's `mathml` holds LaTeX. Make the MathML with `tex2mml`, never by wrapping LaTeX in `<math>`. A column that goes into MathML holds plain values, never LaTeX. |
| "Unexpected character ... StartingDesmosGraph" | An old file carries a graph object in a sub-step's metadata. Delete the key, or save with HQ Writer v2.11.53 or later. |

---

## 5. Tutor fields: Hint, Solution and error explanations

**Tutor header** (GEE, Hint, Solution and every SBS sub-step):
- Opens "You were asked to ..." and names the real task, then gives the full question **including its table or figure**, all above the divider. Never the generic "You were asked to provide a numeric answer for the question shown."
- The connector is "..., for the following information." ("for the following", never "given the following"). A threshold the question depends on stays word for word in the restated stem.
- In a multi-part question every part's tutor header repeats the shared setup and what that part shows.
- The header carries the question only, never working. It never says "the table above".

**Hint.** The tutor header points to the question; the Hint teaches the idea in general form; the Step-By-Step applies it to this question; the Solution gives the finished work.
- Why: research on step-based tutoring gives help for a step in levels from weak to strong: point (what in the problem shows which idea applies), teach in general form, teach applied to the problem, and bottom-out (the step itself); the first levels give away little so the student does the thinking (VanLehn, K. (2006). The Behavior of Tutoring Systems. *International Journal of Artificial Intelligence in Education*, 16(3), section "How to hint the next step"). Hints guide the learner without presenting the correct answer, and hints that always end in the correct answer are to be avoided (Shute, V. J. (2008). Focus on Formative Feedback. *Review of Educational Research*, 78(1), 153–189, Table 1 p. 160 and Table 3 p. 179). In a Hawkes step the header is the point level, the Hint the general teach level, the Step-By-Step the applied level, and the Solution the bottom-out.
- The header already restates the question, so the Hint does not repeat it.
- Name the idea in a few words ("Use the cumulative Poisson probability."), give the formula in general form with letters only, centred, then say what each letter means ("Here, *λ* is the mean number of successes in each interval and *k* is the largest value of *x* to include.").
- Add the technology link when the Solution has a technology block.
- A decision step names the comparison with the cutoff the question states: "Compare the probability from Part 1 with 0.05."
- A find-the-error step gives a method reminder, then "Work the problem yourself and compare each step with the student's."
- Never in a Hint: the question's event rewritten (P(X < 4) = P(X ≤ 3)); the question's numbers or an earlier part's value in a formula; a result; the steps in order; which way a comparison comes out; the correct choice's wording or the fact that decides it. When the rule itself is the answer, name what to look at instead.
- Formal language: Recall, Use, Compare, Decide, Determine, Consider. Never "think about", "ask whether", "tells you", contractions, or vague endings such as "found that way".
- Test: with only the question and the Hint, a student cannot type or pick the answer without doing the step.
- Example. Before: "Because the inequality is strict, P(X < 4) is the same as … P(X < 4) = P(X ≤ 3). … Add those probabilities …" After: "Use the cumulative Poisson probability. [P(X ≤ k) = Σ e^(−λ)λ^x / x!] Here, *λ* is the mean number of successes in each interval and *k* is the largest value of *x* to include."
- A step has a Hint **or** a Step-By-Step, never both. The Step-By-Step may use the question's numbers; the student does each part, and it does not hand over the final answer. A Step-By-Step carries the plain sentence "You may also use technology." with no link.

**Solution**, in this order:
1. The rule or definition in the book's own words and notation, never paraphrased.
2. Why it applies.
3. The formula, centred on its own line.
4. The given values in one sentence, named in notation.
5. "Substituting the known values:" and one aligned calculation that ends on the value (section 7).
6. The closing line:
   - Multiple choice: `Therefore, the correct answer is: &ldquo;<option text, exactly>&rdquo;.` (colon after *is*). When the option is a sentence, its own period ends the line inside the quotes; after a short noun phrase the period goes outside.
   - Free response: name the quantity, with its units and no quotes: `Therefore, the class width is 3.7.`

Solutions do not recompute values the stem gives, repeat the setup, walk through
every wrong option, bring in outside facts, or add a "Thus, ..." sentence that
repeats the "Therefore" line. The calculation comes first, then the sentence that
states the result. Short paragraphs, one idea each. The Solution follows the same
steps as the Hint and derives the answer; it never starts from the answer.

**Later parts** name the quantity they are about (never "this"), refer to "Part 1"
with a capital P, and state the earlier value before using it: "From Part 1,
P(E or F) = 0.45."

**General Error Explanation (GEE)**: the full tutor header, then `<br />&nbsp;`, then the divider, then the body:

```
You were asked to …<full question><br />&nbsp;<br />
<br />
<body>
```
(one `<br />` before the `&nbsp;`, never two).
- **Free response, definition form** (a part that is one calculation with one formula): the definition, the formula centred, what each variable is in this question, then "You may want to check your work and try again." No "Remember that" line and no list. The formula is shown in general form, never the line with this version's numbers put in (that line belongs in the Solution).
- **Free response, list form** (only a part with several distinct likely mistakes and no single formula): "You may have made a mistake in one of the following:" and a numbered `<ol>` of mistakes a student might make (not the correct steps). No formula and no "Remember that" line beside it. Never mix the two forms.
- **Multiple choice**: one short sentence, for example "You may want to check your work and try again."
- **Select-all (checkbox) step**: no EE on the answers (every `explainError` is `""`). One GEE: "It appears you made a mistake in one or more of the following areas:" and an `<ol>`; this opener is used on a select-all step only. The Solution takes each choice in turn and ends with the correct choices.

**Error explanation on a wrong answer (EE)**: no tutor header, no table or figure.
- Opens "Remember that ..." (or "Recall that", "Note that") and ends "You may want to check your work and try again."
- On a numerical step it says why the answer is wrong and gives the formula on its own centred line, never the correct value. On a conceptual step it says why only.
- It never points at another choice.
- Exception: when the wrong answer is a correct step of the right method left unfinished, say so and name the missing step: "You're on the right track! Don't forget to write the answer as a percentage instead of a decimal." or "You're almost there; don't forget to round to 2 decimal places." Where possible, add that unfinished value (the decimal for a percentage, the unrounded value) as its own wrong answer, on free response too.
- "You may want to check your work and try again." is typed in the explanation, never held in a variable.

**Wording**
- Write in the book's voice: no idioms, slang, contractions or chatty phrasing. The one exception is the unfinished-step explanation above ("You're on the right track! ...").
- Never "rather" (say "not"), never "sit"/"sits" for where something lies, no table, figure or example numbers ("Table 8.1.1"); describe the resource ("the table of critical z-values").
- No bold, italics or all caps for emphasis, and no bold on the final answer. (`<var>` for a variable is not emphasis.)
- A comparison the answer depends on is an inequality on its own centred line, with the symbol that matches the wording ("at least" is ≥), larger value first.
- A word mentioned as a word goes in curly quotes (`&ldquo;or&rdquo;`), not italics.
- Name a rule by its textbook name ("Complement Rule for Probability"). Use the same words for the same quantity in the Hint, Solution and GEE.

---

## 6. Choices, giveaways and versions

1. **Balanced choices**: about the same length; the correct answer is never the longest; every wrong choice is a misconception a student could hold.
2. **Choices must be told apart**: wrong values at least 0.04 from the correct value in every version; otherwise change the version and keep the misconception.
3. **No giveaways**: the stem never names the answer; no step that only reads the largest value from a table; the answer never depends on a fact the stem does not give; a fact one step needs goes in that step; a figure in the stem never shows the value to be found (a figure labelled with a derived value goes in the step that derives it).
4. **Versions**: 8 to 10 or more. The iteration table holds only what changes (a word, a phrase or a number); text that is the same in every version stays in the question. A value that never changes is typed into the Expression Builder, not made a variable. A figure column (a whole SVG with its description) may repeat its title and labels.
5. **"a @Variable" must read right in every version** (no "a applicant").
   - **Every version reads right**: the grammar follows the number ("1 hour", "1 success", "1 unit"; a number that is 1 in some version takes its unit from a cell); a fixed sentence that names a medium, a group, a purpose or a unit fits every version or becomes a cell ("unsafe water" cannot stay in a version about air quality); each choice's explanation answers that choice in every version (a choice cell that changes meaning needs an explanation cell too). Render and read every version, not only the first.
6. **Conceptual (critique) items**: one misconception, a realistic setup, and a stem that does not assume an error exists ("Is there an error in ...? If so, which statement best explains it?"). Every choice answers the prompt; a "no error" choice is checked by computation. The shown calculation stays in the question.
7. **Scenario `field`**: exactly one of Business / Management; Economics; Finance; Psychology; Sociology; Political Science; Biology; Public Health; Nursing / Allied Health; Engineering; Computer Science; Data Science / Analytics; Technology; Education; Environmental Science; Agriculture / Food Science; Communications / Journalism; Criminal Justice / Criminology; Medicine / Pre-Med; General; Mixed (Iterated scenario); Sports. "Mixed" only when versions span fields; "General" when none applies.
8. **Objective: use an existing one.** Run the matcher in `hawkes-qb-objectives` (`python scripts/match_objective.py "<objective>"`) and take the best fit: copy its text into `objective` and its code into `objectiveId`. Never make up an objective code.
    If no existing objective fits, write the objective text by the framework rules below and leave `objectiveId` empty (`""`); the Sigma team assigns the code. The matcher shows the topic, subtopic and cognitive type of the closest objectives; the new one belongs to the same framework slot.
    Framework rules: at most two verbs from the approved list, the most demanding first, stating the task, not the method. Approved: Identify, Describe, Explain, Interpret, Distinguish, Classify (understanding); Apply, Calculate, Compute, Construct, Perform, Estimate (application); Analyze, Compare, Determine, Assess, Verify, Differentiate, Evaluate, Justify, Critique, Conclude, Decide, Defend, Combine (reasoning). Never Understand, Recognize, Discuss, Categorize, Choose, Define, Investigate, Solve, Read, Organize, State, Use, Find, Reason.
9. **Difficulty** (`"difficulty"`: `Low`, `Medium` or `High`) comes from student data, never from judgment:
    - A question already in QB keeps its level.
    - A new question takes its objective's level, which the Sigma team gives you. Statistics titles look it up in `hawkes-beg-authoring-rules`.
    - Length is not difficulty. Go one level up only when one answer bundles several skills (better: split it into parts).

---

## 7. Math: the Expression Builder

**What is built**
- Every number 10 and above, decimal, negative, percent, value with a unit and equation, in the stem, answers and every tutor field, is an expression (`@Expression[N]`). Whole numbers 0 to 9 in a sentence ("the 3 classes") and years are plain text.
- A number that changes by version is never placed straight into prose as `@Variable.V[C]`; it goes through an expression. Sub- and superscripts in math are built in the Builder, not typed as HTML `<sub>`/`<sup>` (ordinals excepted, below).
- A label and its value are one expression ("Mean = 4", `\text{mean}=\unit{$}\invistimes\variable[V][A]`). A relation (`P(X<4)=0.5`) is one expression: never leave `=`, `<`, `>` or `−` as text between two expressions.
- A symbol with a value (μ = 1024), x̄ and p̂ go in the Builder. A lone single letter in a sentence is `<var>x</var>`, never `<em>`, including in choices, closers, table headings and captions (`<var>z</var>-score`). Greek letters on their own are entities in `<var>` (`<var>&mu;</var>`).
- An expression refers to variables only, never to another expression. In its LaTeX `value` a variable is a chip, `\variable[VAR][A]`, never the typed words `@Variable` or `\text{Variable}`; in its MathML a variable is `@Variable.VAR[A]`.
- No HTML inside an expression. An answer-box prefix ends in "=" ("P(E or F) =") and holds no other math.

**Notation**

| Item | Write |
|---|---|
| Fraction | `\dfrac{a}{b}` in display; `\frac` only inside an exponent |
| Multiplying substituted values | `\cdot` (scientific notation keeps × 10ⁿ) |
| Percent | `\percent`, never `\%` |
| Units | full names are plain text after the number (`@Expression[0] minutes`); abbreviations go inside the expression (`5\unitapplication\unit{cm}`, `\unit{ms}`, degrees `98.25\unitapplication\unit{℉}`). A unit that changes by version: `\unit{\variable[VAR][C]}`. Never an abbreviation typed as text after an expression. Answer-box suffix: no `\unitapplication`. |
| Dollars | `\unit{$}\invistimes 12{,}500`, never `\$` |
| Thousands | a comma above 9,999 only, braced: `10{,}000`. In iteration cells write `1{,}947{,}792`, and expressions hold that column as `<mtext>@Variable.V[C]</mtext>`, never `<mn>`. Copy Data cells have no commas (section 9), so a column used in both places needs two columns. |
| Negatives | braced: `{-1.45}`, `{\variable[V][D]}`, `{-\infty}`; a real subtraction stays bare. Retype the value in the Builder and keep the MathML QB makes. Never a minus inside `<mn>`. |
| Negative in some versions only | a magnitude column M and a sign column S (U+2212 or empty): value `z={\variable[V][S]\variable[V][M]}`, MathML `<mi>z</mi><mo>=</mo><mrow><mo>@Variable.V[S]</mo><mn>@Variable.V[M]</mn></mrow>` |
| Complement | `A^{\complement}`, never A′ or A-bar |
| Abbreviations in math | `\minorm{SD}`, `\minorm{IQR}`; degrees of freedom `\miitalic{df}` |
| Word subscript | `<mi mathvariant="normal">` |
| Parentheses | typed around an expression (`\left( \right)` inside), auto-size form `P\left (X = … \right)`; punctuation outside |
| Spaces | `\:` |
| Ordinals | plain `35<sup>th</sup>` with a spoken twin "thirty-fifth" |

Never a hyphen inside `\text{}` (it is read "minus"). Never tag letters to fake an expression.

**Iteration cells**
- A text cell with a number in it ("13 patients") holds the number as MathML inside the cell, not as plain text.
- A cell used inside an expression holds no LaTeX command (`6\text{, }16` shows blank in Learn). A plain subscript cell such as `Q_{3}` is fine.
- A sign that changes by version (<, >, =, ≈) sits in `<mo>` and its cell holds `&lt;`, `&gt;`, `=` or `≈`: a raw `<` breaks the MathML, and `\gt` or `\lt` in a cell shown through `<mtext>` prints as text ("7.00 \gt 3"). `=` only when the value is exact at the places shown, checked in every version.
- A cell that holds a sum or a sign and sits directly inside a fraction, power, subscript or root is grouped: `{...}` in LaTeX, `<mrow>` in MathML. Otherwise Learn splits it.

**Calculations**
- One continuous calculation is ONE expression with `\eqalign{}`: `&` before each `=`, the variable named on the first line only, later lines start `&=`. In JSON the line break is written `\\\\`.
- The chain ends on the answer, and the numbers a line shows give the result it shows, in every version (recompute the cells from the values shown).
- `=` only before an exact value, `\approx` before a rounded one. When some versions are exact and some rounded, the sign is a cell shown as `<mo>@Variable.V[S]</mo>`. Intermediate values have at most 6 decimals, and the same digits wherever reused.
- Two calculations with the same steps (lower and upper endpoint) sit side by side in a two-column table, one `\eqalign` per cell.

---

## 8. Layout and spacing

| Where | Markup |
|---|---|
| Divider (header / body), once per tutor field | `<br />\n<br />\n`, after the table or figure, never before it |
| Paragraph break in the body | `<br /><br />` (a newline between the two `<br />` makes it a divider) |
| Centred formula after text | `<br />&nbsp;<div style="text-align:center">@Expression[N]</div><br />` (not `<p class="text-center">`); a formula and its graph share one div |
| Centred formula right after another block | one `<br />` before the div, not `<br />&nbsp;` |
| Before a table that follows text | `<br />&nbsp;` |
| After a block (`</div>`, `</table>`, `</ol>`, a display expression) | one `<br />`, never two |
| Lead-in to a list | `…the following:<br />&nbsp;<ol>` |
| End of the question and of every tutor field | nothing after the last block (no trailing `<br />` or `&nbsp;`), except the single `<br />` after a Copy Data button |
| Multiple answer boxes | the box before carries the space in its `suffix`: `",&nbsp;"` or `";&nbsp;"` after punctuation, `"&nbsp;&nbsp;"` otherwise; not on the last box |

Lists are `<ol>` or `<ul>`, never bullets typed with `<br />`. The GEE list is
always `<ol>`. Each item ends with `;`, the last with `.`. Dashes are closed up
(`once&mdash;which`). No inline CSS that hides content; a table or figure in the
stem is never behind a reveal.

---

## 9. Tables and Copy Data

- **Data table**: `class="data-table"`, `scope="col"` on each `<th>` (`scope="row"` on row headers), no fixed width. Numeric cells are expressions (`<mn>@Variable.VAR[X]</mn>`), one expression per cell, so every version has the same number of values. Text cells stay plain. A column computed from a formula is headed by the formula, for example (O − E)²/E.
- **Raw data a student would paste into a tool gets Copy Data**, in the stem only:

```html
<p id="qbx-questionStatementTable1-title" style="text-align:center">Title</p>
<table class="data-table" data-clipboard-source="questionStatementTable1" aria-labelledby="qbx-questionStatementTable1-title">
  <thead><tr><th scope="col">Hughes</th><th scope="col">Price ($)</th></tr></thead>
  <tbody><tr><td>@Expression[N]</td><td>@Expression[M]</td></tr></tbody>
</table>
<div style="text-align:right"><button class="btn btn-default" data-clipboard-target="questionStatementTable1" type="button">Copy Data</button></div>
<br />
```

  Inside a Copy Data table: the title is the `<p>` above it, not a `<caption>`; one column per variable and one row per observation, with a header row; plain numbers (no thousands commas, `%` or `$`; the unit goes in the header); a negative is `<mrow><mo>&#x2212;</mo><mn>2.5</mn></mrow>`; no hidden screen-reader text in a cell (write "50 to 54").
- **Tutor fields repeat the table** with the same title and `data-clipboard-source`, **without the button**.
- **Summary statistics or solution steps** use a basic table: `<table class="basic">` with a `<caption>`, no `data-clipboard-source`, no button.
- `summary` only when it adds something the title or caption does not.

---

## 10. Figures

A figure is an SVG with a short plain-text `<title>` and an sr-only description joined with `aria-describedby`; the description gives each detail once and names every labelled value.

- **The description says exactly what is shaded**: "the area to the left of it" only when the whole left tail is shaded; a strip from the mean to the marker is "the area between the mean and that marker"; a left tail is "below", never "beyond". Name only labels that sit on the axis ("a mean of 100 labeled at the top of a dashed line"). A figure that shows a computed value comes after the step that computes it. Every `<text>` carries both `font-size="N"` and `style="font-size:Npx"`. No bare `<math>` inside an SVG. No label gives the answer away, and labels look the same in the figure, the text and the description.

---

## 11. Accessibility

- One pattern for spoken text: `<span aria-hidden="true">visible</span><span class="sr-only">spoken</span>`. No `aria-label` on content.
- A formula (a variable with an operator) is always an expression, never a twin.
- The spoken half says every symbol. Ranges with `&ndash;` are spoken "to"; abbreviations are spoken in full ("Mon" is "Monday"); letters read one at a time are spaced ("S Q L"); outcome sequences are letter by letter ("H H T"); nCr is "n choose r".
- Roman numerals: use Arabic numbers ("Physics 1") or a twin ("Type one Error"); never `<ol type="I">`.
- Never put a per-version value inside a spoken twin; twin the name only.
- Micrograms use the Greek mu U+03BC (μg), not U+00B5.
- No HTML entities inside an `aria-label`.

---

## 12. Answer boxes, the answer-order lock and IDs

- **A step where the student fills two or more different quantities** (one answer with 2+ `textBoxes`, or 2+ full-credit answers each with its own `prefix` label) is locked. Set both fields, in this spelling:

```json
"steps": [{
  "frPattern": "multipleAnswers",
  "metadata": { ... },
  "allAnswersAreLocked": true,
  "answers": [
    { "isCorrect": true, "credit": 100, "orderLocked": true,
      "textBoxes": [
        { "value": "\\variable[var][C]", "prefix": "@Expression[0]", "suffix": "&nbsp;&nbsp;" },
        { "value": "\\variable[var][D]", "prefix": "@Expression[1]" }
      ] }
  ]
}]
```

  `allAnswersAreLocked` sits next to `metadata`, not inside it. There is no `AnswerOrder` field. Do not lock unlabelled alternative values or multiple choice.
- After saving with the HQ Writer, hard refresh and read **Answer Order** and **Text Box Size** on the Free Response Answers panel. "Not Locked" or "Auto" there means the save is wrong.
- `questionId`, `variables[].id`, `expressions[].id` and `visuals[].graphId` are UUID v4.

---

## 13. Before you hand it in

1. Run the validator on every writer JSON and fix every ERROR:
   ```
   python scripts/validate_format_b.py question.json
   ```
   0 errors is required. Clear the warnings too; read the notes. (It runs the house validator in `hawkes-beg-authoring-rules`; install that plugin too.)
2. Check by hand, in **every** version:
   - the scenario and numbers are realistic;
   - every correct answer is correct, and every calculation line gives its shown result, with `=` or `≈` right for that version;
   - every version reads right: grammar with the number, sentences that fit that version's scenario, and each choice's explanation answering that choice;
   - every wrong answer is a real misconception with an accurate explanation, and none rounds to a correct answer;
   - the wording is clear, in the book's voice, and the book's wording is used for every rule and definition;
   - the Solution follows the book's method and the Solution order (section 5);
   - no giveaways and balanced choices (section 6);
   - whether each lone letter is a variable, and the spoken form of Roman numerals.
3. Make the files (section 1): the writer JSONs, and the bulk upload file for a batch.

When two rules seem to disagree, or a case is not covered here, ask the Sigma team before building.
