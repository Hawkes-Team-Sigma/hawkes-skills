---
name: hawkes-beg-authoring-rules
description: "The house rules for building Hawkes statistics question-bank questions (BEG, DBS, DIS and any other stat title) and the validator that checks them. Use ALONGSIDE hawkes-qb-authoring whenever building or revising a stat question: the two files a build produces (writer JSON for the HQ Writer, bulk upload file), content rules (data, conditions, names, no giveaways), accepted technology answers and the table vs technology note, tutor header, Hint, Solution and error explanations, Expression Builder (numbers, units, negatives), data tables and Copy Data, spacing, figures and bell curves, accessibility and screen readers, answer-order lock, text box size, scenario field, objective. Triggers: build a stat question, build a BEG question, house rules, validator, validate_format_b, technology answer, table vs technology note, accept technology, expression builder, tutor header, Copy Data, bell curve, accessibility, NVDA, check the conditions."
---

# Hawkes Stat QB Building Rules

These are the rules for building a Hawkes statistics question (BEG, DBS, DIS and
other stat titles): what the question must say, which answers it accepts, and how
it is laid out for students. Follow every rule in this file. A note tied to one
book names the book.

**Use with:**

| Skill | For |
|---|---|
| `hawkes-qb-authoring` | The file format (Format B writer JSON) and the HQ Writer |
| `hawkes-qb-tech-answers` | The table, hand and technology answer for every version, and the Tolerance and DecimalAccuracy settings |
| `hawkes-qb-objectives` | The objective bank, the framework and the matcher (section 6) |
| `hawkes-qb-bulk-upload` | The bulk upload file for a batch of questions |

**Not part of these questions:** technology instruction blocks, method blocks,
Technology Instructions cards and screenshots. Do not build them, and do not load
`hawkes-qb-method-blocks` or the capture skills. The only technology content is
the accepted technology answers and the table vs technology note (section 4).

`references/TEAM_CONTENT_RULES.md` gives the content rules with examples and the
conditions for every section. The scripts are in `scripts/`.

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
| `Tolerance` | `"0"` (section 4) |
| `ShowPreviousStepAnswer` | `"true"` on a later step that uses an earlier step's answer, `"false"` otherwise (always `"false"` on step 1) |
| `TextBoxSize` | `Small`, `Medium` or `Large`, sized to the longest accepted answer in any version. Never `Auto`. Small is 100×30, Medium 200×60, Large 300×90. A Step-By-Step sub-step sets its own as `sbs.textBoxSize`, next to its metadata, not inside it. |

Write the full `metadata` object on every step, including the keys that are easy
to leave out: `AnswersPerLine`, `FRAnswersPerLine`, `MCAnswersPerLine`,
`Separator`, `CaseSensitive`, `RequireUnsimplifiedCheck`, `ShuffleSetOfValues`,
`CheckAdditionalUnsimplifiedForms`, `CheckUnsimplifiedCoefficientInFraction`.
A sub-step's DecimalAccuracy follows what that sub-step asks for (a z-score sub-step
rounded to 2 places is `"2"`), not the final answer's.

---

## 2. Words used in this skill

| Word | Meaning |
|---|---|
| **Format B / writer JSON** | The file format a question is written in; the HQ Writer reads it |
| **HQ Writer** | The browser extension that loads a writer JSON into the QB editor |
| **Expression Builder** | QB's math editor. Its items are stored as LaTeX (`value`) and MathML (`mathml`) |
| **Route** | One way to get the answer: the table, a hand calculation, or technology |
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

## 3. Content rules: data and conditions

Full text with examples: `references/TEAM_CONTENT_RULES.md` (Part 1, section A;
Part 2 gives the conditions for every section).

1. **The conditions hold in every version**, not only the first. Use the section's own threshold:

   | Question type | Condition |
   |---|---|
   | Normal approximation to the binomial (6.5) | np ≥ 10 and n(1 − p) ≥ 10 |
   | Sample mean (7.2 and later) | the population is normal, or n ≥ 30 |
   | Sample proportion (7.3) | np ≥ 10 and n(1 − p) ≥ 10 |
   | CI for a proportion (8.4) | np̂ ≥ 10 and n(1 − p̂) ≥ 10, with the sample proportion p̂ |
   | Test for a proportion (10.4) | np₀ ≥ 10 and n(1 − p₀) ≥ 10, with p₀, not p̂ |
   | CI for two proportions (9.4) | n₁p̂₁, n₁(1 − p̂₁), n₂p̂₂, n₂(1 − p̂₂) each ≥ 10; independent random samples |
   | Test for two proportions (11.4) | the same four counts with the pooled p̄, each ≥ 10 |
   | Two independent means (9.1, 9.2, 11.1, 11.2) | each population normal, or both n ≥ 30 |
   | Paired samples (9.3, 11.3) | the differences are approximately normal, or the number of pairs ≥ 30 |
   | Unpooled two-sample t (9.2, 11.2) | accept both degrees of freedom: the smaller of n₁ − 1 and n₂ − 1, and the technology (Satterthwaite) value |
   | Variance and standard deviation (8.5, 9.5, 10.5, 11.5) | normal populations, strictly |
   | One-way ANOVA (11.6) | largest sample SD ≤ 2 × smallest SD |
   | Chi-square (10.6, 10.7) | random sample; counts, not percentages; **every expected frequency ≥ 5** (no "20% below 5" allowance) |
   | Sampling without replacement (5.2, 7.2, 7.3, 8.4, 9.4, 10.4, 11.4) | n ≤ 5% of N |

   Other sections: Part 2 of the rules file. A section in neither place: ask before choosing numbers.
2. **The other requirements show in the stem too**: random sample, counts not percentages, the binomial setting. The number check is never the whole requirement.
3. **A question already in QB that fails a condition is reported, not re-numbered**: give the version and the numbers ("np = 6.14; np first reaches 10 at n = 121") to the Sigma team and wait for a decision.
4. **Normal model of a quantity that cannot be negative**: SD ≤ mean ÷ 3 in every version.
5. **Coefficient of variation needs ratio data**: prices, counts, weights, times. Never temperatures, years, IQ, SAT/ACT, ratings, pH, or data that can be negative. The mean is not close to zero.
6. **Empirical rule**: the stem says the data are bell-shaped (or approximately normal); values are exactly 1, 2 or 3 SD from the mean; the Solution says "approximately". **Chebyshev**: k > 1, and the question asks for a minimum ("at least").
7. **Real data (RD questions) match the cited source exactly.** The source line is in italics at the bottom of the stem, in the book's citation pattern (`Source: Last, First. "Title." Publisher. Day Mon. Year. URL (access date).`; an organization takes the author's place when there is no person), and never repeated in a tutor field. Check every count and statistic against the source before building, and say in the source line what each number is (the period it covers, and "compound average" or "mean"). GSS data use the main sample only. Other question types may use invented data, as long as the values are realistic.
8. **Sensitive topics** (politics, drugs, health) are fine when the question takes no position; in an RD question the data are real and cited. No religion.
9. **No invented sources**: never a made-up post, tweet or quote. A scenario character who makes a decision is fine.
10. **Names and roles**: names from a wide range of countries and ethnicities, not the same few names again; men and women outside traditional roles.
11. **Money** is treated as continuous; add a short note when the question relies on it.

---

## 4. Accepted answers, technology and the table vs technology note

The answer is checked by `hawkes-qb-tech-answers`, which computes the table, hand
and technology answer for every version and sets the settings below.

1. **The stem's rounding instruction sets the decimal places**, and it outranks everything else: "Round your answer to N decimal places." Use "Round up your answer to ..." when the Solution rounds up (class width, sample size). The instruction goes on the same line as the question, and only in the stem (`questionStatement` and `questionTemplate`), never in a tutor field.
2. **No rounding instruction on a multiple-choice step.**
3. **Tolerance is 0**, and `DecimalAccuracy` matches the rounding instruction. Never widen the tolerance to accept a second route: it also accepts the values next to the answer, where the wrong answers are.
4. **When two routes round to different answers, both are accepted at 100%.** The technology value, rounded half up, is the one marked correct (`isCorrect: true, credit: 100`); the table or hand value is a second answer stored `isCorrect: false, credit: 100`.
   - The TI-84 is a route of its own: its normal areas come from a textbook approximation, not the exact area, so they can differ from the other tools from about the 7th decimal place. `hawkes-qb-tech-answers` checks the TI-84 value too; when it rounds to a different answer, it is accepted as well.
5. **Check every route in every version.** No wrong answer may round to an accepted answer in any version.
   - When two routes are accepted, store each common mistake from **both** routes, with the same feedback (endpoints swapped, no square root, n in place of n − 1, α in place of α/2, s in place of s², the other confidence level). Otherwise a student who makes the mistake from the table route gets only the general feedback.
   - A mistake only one route can make (for example, reading the wrong row of the table) keeps one entry. Where both routes give the same number at the question's decimals, the second entry repeats the first.
6. **Choose versions so the routes agree where possible** (for example degrees of freedom that are rows of the t table). With fixed real data, keep the data and add the table value as the second answer.
7. **The "Therefore" line**: with two accepted answers it gives both and says technology's is more accurate; with one, it gives that one.
8. **99% critical z**: BEG4 and every BEG3 rebuild use **2.576** only, in every stem, answer, Solution and feedback. DBS and DIS books print 2.575. The BEG3 and DIS4 test banks accept 2.575, 2.576 and technology's value (2.5758...); 2.57 and 2.58 stay wrong.
9. **The table vs technology note.** Your builds carry no technology instructions; this note is their only technology content. Add it when the table (or hand) answer and technology can differ. It is the last thing in the Solution, after the "Therefore" line, and the note itself never names a tool or gives a tool's value. When you review a question that has a nine-tool technology block (Hawkes builds one wherever the student computes a value with technology), each tool's card shows the value exactly as that tool displays it, never rounded to the answer's decimal places; the rounded answer is in the "Therefore" line (Hala 2026-12-08). Use the wording for the case, exactly:

| Case | Note |
|---|---|
| Same answer, table | Note: Technology may show more decimal places than the table, but both give the same answer when rounded. |
| Same answer, formula | Note: Technology may show more decimal places than the formula, but both give the same answer when rounded. |
| z rounded to two places | Note: The table and technology may give slightly different answers because the table uses z-scores rounded to two decimal places. Both answers are accepted. |
| Table areas subtracted | Note: The table and technology may give slightly different answers because the areas in the table are already rounded before they are subtracted. Both answers are accepted. |
| Subtracted from 1 | Note: The table and technology may give slightly different answers because the table value is already rounded before it is subtracted from 1. Both answers are accepted. |
| Table probabilities added | Note: The table and technology may give slightly different answers because the probabilities in the table are already rounded before they are added. Both answers are accepted. |
| Degrees of freedom not in table | Note: The table and technology may give slightly different answers because the table does not list every number of degrees of freedom. Both answers are accepted. |
| Critical value shown to four places | Note: The table and technology may give slightly different answers because some technologies show the critical value with only four decimal places. Both answers are accepted. |
| Welch degrees of freedom | Note: The table and technology may give slightly different answers because technology finds the degrees of freedom with a different formula than the textbook. Both answers are accepted. |
| Welch, three answers | Note: The hand calculation and technology may give slightly different answers because technology finds the degrees of freedom with a different formula than the textbook, and some technologies drop the decimal places of the degrees of freedom. All of these answers are accepted. |
| Confidence interval by hand | Note: The hand calculation and technology may give slightly different answers because technology keeps all of its decimal places. The more decimal places you keep in the intermediate steps, the closer your hand answer will be to the technology answer. Both answers are accepted. |
| Percentiles | Note: The textbook’s method and technology may give different answers because technologies use different methods to find percentiles. All of these answers are accepted. |
| Tools round endpoints differently | Note: Answers found with different technologies may differ slightly because some technologies round the endpoints to a different number of decimal places. All of these answers are accepted. |

10. **Every stored answer has the decimals the stem asks for**, trailing zeros included (10.00, 16.80), wrong answers too.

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
7. The table vs technology note, when one applies (section 4).

Solutions do not recompute values the stem gives, repeat the setup, walk through
every wrong option, bring in outside facts, or add a "Thus, ..." sentence that
repeats the "Therefore" line. The calculation comes first, then the sentence that
states the result. Short paragraphs, one idea each. The Solution follows the same
steps as the Hint and derives the answer; it never starts from the answer.

**Later parts** name the quantity they are about (never "this"), refer to "Part 1"
with a capital P, and state the earlier value before using it: "From Part 1,
P(E or F) = 0.45."

**Work a value out once.** Where a value is found, the line goes formula, numbers
substituted, value: σp̂ = √(p(1 − p)/n) = √(0.83(1 − 0.83)/75) ≈ 0.043374, never the
formula straight to the value. When the value is rounded, show the full-precision value
first: σx̄ = 0.134/√36 = 0.022333… ≈ 0.022. After that, use the value: later in the same
Solution and in later parts, never the calculation again.
- A later part says where the value comes from and uses the unrounded one when its
  calculation needs it: "Using the unrounded standard error of the mean from Part 1,
  σx̄ = 0.022333… ppm, substitute the known values:". An exact value needs no
  "unrounded": "From Part 1, σx̄ = 0.20 minutes."
- The later formula writes the symbol, not the earlier formula: z = (x̄ − μ)/σx̄, never
  z = (x̄ − μ)/(σ/√n) again. The Hint keeps the general formula.
- A later part never uses a value the earlier part did not show.
- Givens listed before a formula and then substituted into it are not a repeat.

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
- 10.6: a category "adds the most to χ²". Do not use "term"; use "contribution" only where a technology labels it that way.

---

## 6. Choices, giveaways and versions

1. **Balanced choices**: about the same length; the correct answer is never the longest; every wrong choice is a misconception a student could hold.
2. **Choices must be told apart**: wrong values at least 0.04 from the correct value in every version; otherwise change the version and keep the misconception.
3. **No giveaways**: the stem never names the answer; no step that only reads the largest value from a table; the answer never depends on a fact the stem does not give; a fact one step needs goes in that step; a figure in the stem never shows the value to be found (a figure labelled with a derived value goes in the step that derives it).
4. **Versions**: 8 to 10 or more. The iteration table holds only what changes (a word, a phrase or a number); text that is the same in every version stays in the question. A value that never changes is typed into the Expression Builder, not made a variable. A figure column (a whole SVG with its description) may repeat its title and labels.
5. **"a @Variable" must read right in every version** (no "a applicant").
   - **Every version reads right**: the grammar follows the number ("1 hour", "1 success", "1 unit"; a number that is 1 in some version takes its unit from a cell); a fixed sentence that names a medium, a group, a purpose or a unit fits every version or becomes a cell ("unsafe water" cannot stay in a version about air quality); each choice's explanation answers that choice in every version (a choice cell that changes meaning needs an explanation cell too). Render and read every version, not only the first.
6. **Section fit**: a question belongs to the lesson whose objectives and exercises it matches. In BEG4, content the learn-screen widgets teach is in scope even when BEG3 did not cover it (for example, per-category contributions in 10.6).
7. **Conceptual (critique) items**: one misconception, a realistic setup, and a stem that does not assume an error exists ("Is there an error in ...? If so, which statement best explains it?"). Every choice answers the prompt; a "no error" choice is checked by computation. The shown calculation stays in the question.
8. **Discrete vs continuous**: discrete is a count with gaps between the possible values, never "whole numbers only". The type belongs to the quantity, not to how it was measured.
9. **Scenario `field`**: exactly one of Business / Management; Economics; Finance; Psychology; Sociology; Political Science; Biology; Public Health; Nursing / Allied Health; Engineering; Computer Science; Data Science / Analytics; Technology; Education; Environmental Science; Agriculture / Food Science; Communications / Journalism; Criminal Justice / Criminology; Medicine / Pre-Med; General; Mixed (Iterated scenario); Sports. "Mixed" only when versions span fields; "General" when none applies.
10. **Objective: use an existing one.** Run the matcher in `hawkes-qb-objectives` (`python scripts/match_objective.py "<objective>"`) and take the best fit: copy its text into `objective` and its code into `objectiveId`. Never make up an objective code.
    If no existing objective fits, write the objective text by the framework rules below and leave `objectiveId` empty (`""`); the Sigma team assigns the code. The matcher shows the topic, subtopic and cognitive type of the closest objectives; the new one belongs to the same framework slot.
    Framework rules: at most two verbs from the approved list, the most demanding first, stating the task, not the method. Approved: Identify, Describe, Explain, Interpret, Distinguish, Classify (understanding); Apply, Calculate, Compute, Construct, Perform, Estimate (application); Analyze, Compare, Determine, Assess, Verify, Differentiate, Evaluate, Justify, Critique, Conclude, Decide, Defend, Combine (reasoning). Never Understand, Recognize, Discuss, Categorize, Choose, Define, Investigate, Solve, Read, Organize, State, Use, Find, Reason.
11. **Difficulty** (`"difficulty"`: `Low`, `Medium` or `High`) comes from student data, never from judgment:
    - A question already in QB keeps its level.
    - A new question takes its objective's level: find its `objectiveId` in Part 3 of `references/TEAM_CONTENT_RULES.md`.
    - A new objective with no code takes its subtopic's level: find the subtopic code of the closest objective (the first part of its code, for example `CP-30` from `CP-30-A-03`) in the subtopic table of Part 3.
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
- A probability line starts "P(E) =", never "P =". A combination is worked to its result. A binomial formula follows defining X and naming it binomial. A distribution's mean and variance with many values use a table with a Total row.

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
- **Lookup-table excerpts** (z, t, χ², F) keep plain-text cells, never `<math>`. A highlighted cell is announced at the end of the `<caption>` (row, column and value); a negative row label is a twin: `<span aria-hidden="true">&#8722;3.4</span><span class="sr-only">negative 3.4</span>`.

---

## 10. Figures and bell curves

- **Build bell curves with `scripts/house_figure.py`.** Never draw one by hand or patch an existing one.
- One 255×175 SVG per panel (272×175 when it carries the axis name). Operators between panels sit outside the SVG, as math.
- Name the axis at the right end of the axis line: italic `z` on a standard normal axis, italic `x` on a raw-score axis, on every panel.
- The shaded region has a stroked edge (`#173a63`); no dashed cut-off lines. Contrast is at least 4.5:1 for text and 3:1 for the curve, axis and edges.
- An unknown cut-off is a bold italic `x`, never `?`. Tick labels name the quantity the text reasons about; no label gives the answer away. Labels look the same in the figure, the text and the description.
- No label collides with another in any version, and figure values use the step's decimal places.
- Every `<text>` carries both `font-size="N"` and `style="font-size:Npx"`; numbers use `font-family="'DejaVu Sans','Segoe UI',Arial,Helvetica,sans-serif"`.
- **Numbers on a figure are Math** (Elite): every tick number, cut-off and area value is `<foreignObject>` → `<div>` → `<math>`, made by `scripts/svg_math_labels.py` as the last build step (`house_figure.py` does it already). Words, the axis name and a year on its own stay plain text. Never a bare `<math>` inside an SVG: it draws nothing.
- **The description says exactly what is shaded**: "the area to the left of it" only when the whole left tail is shaded; a strip from the mean to the marker is "the area between the mean and that marker"; a left tail is "below", never "beyond". Name only labels that sit on the axis ("a mean of 100 labeled at the top of a dashed line"). A figure that shows a computed value comes after the step that computes it.
- **Accessible name**: the `<title>` is a short plain-text name and the description is an sr-only div, joined with `aria-describedby`. If the title only repeats the description, drop the title and point `aria-labelledby` at the description. The description gives each detail once, states the shading once, names every labelled value, and says negatives in words ("z = negative 1.50").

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
   0 errors is required. Clear the warnings too; read the notes.
2. Check by hand what the validator cannot:
   - the conditions (section 3) and every accepted answer (section 4) in **every** version, and each mistake stored from both routes when two are accepted;
   - every calculation line gives its shown result in every version, with `=` or `≈` right for that version;
   - every version reads right: grammar with the number, sentences that fit that version's scenario, and each choice's explanation answering that choice;
   - the table vs technology note is there when the routes can differ, in the approved wording;
   - the Solution order and closing line (section 5);
   - no giveaways and balanced choices (section 6);
   - the book's wording for every rule and definition;
   - whether each lone letter is a variable, and the spoken form of Roman numerals.
3. Make the files (section 1): the writer JSONs, and the bulk upload file for a batch.

**Not settled yet: ask before building these**
- Conditions for 4.4 (combinations and permutations), 12.1 (the test for r) and 12.4 are not confirmed.
- The settings of a multiple-choice Step-By-Step sub-step.
- How screen readers read the sign column for a value that is negative in some versions only (section 7) is not yet confirmed in QB.

When two rules seem to disagree, or a case is not covered here, ask the Sigma team before building.
