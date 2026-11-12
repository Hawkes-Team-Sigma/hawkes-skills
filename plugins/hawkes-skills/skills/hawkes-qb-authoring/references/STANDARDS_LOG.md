# Standards & Feedback Log

A running record of the standards that govern question generation in this toolkit, organized chronologically by source. When a rule shows up in `ANATOMY.md`, `EXAMPLES.md`, or `AI_PROMPT.md`, it traces back to one of the entries here.

Use this doc to:
- Understand WHY a rule exists (not just WHAT the rule is)
- Onboard new SMEs and curriculum specialists
- Trace which feedback drove which change

---

## Nov 12, 2026 — Copy Data must paste into statistics software (author; Elite rule D9)

An instructor asked for Copy Data output that R and other tools can read. The exact
clipboard text was recorded and pasted into R, Excel, JMP, SPSS and Minitab. A
`<caption>` was pasted as the first line (R stopped there); a one-row data list had
no column name; `$`, `%`, thousands commas and an ungrouped true minus made numbers
text in at least one tool; sr-only twins in cells were pasted as extra words.

The rule (full text in `hawkes-beg-authoring-rules` §4, "A Copy Data table must
paste cleanly"):

1. one named column per variable, one observation per row; a data list is one
   named column (SUPERSEDES the 2026-10-25 one-row data list);
2. the title in `<p id="qbx-<source>-title" style="text-align:center">` above the
   table, `aria-labelledby` on the `<table>`, no caption;
3. plain numbers, the unit in the header;
4. negatives as `<mrow><mo>&#x2212;</mo><mn>…</mn></mrow>`;
5. no sr-only twin in a cell when a visible form says it (acronyms excepted).

**Accessibility is kept, not traded.** The `aria-labelledby` title gives the same
accessible name a caption does (checked in the Learn accessibility tree); the
grouped minus is still read "negative". The validator counts a table named by
`aria-labelledby` as named and reports a caption on a Copy Data table as a NOTE.
Tables without Copy Data keep their caption. Applied to all BEG4 Copy Data tables
(2026-11-12); the BEG3/DBS2/DIS4 bank is logged in the To fix tracker (107 questions).

---

## Aug 21, 2026 — Elite review of BEG **6.3.CQ4 / 6.3.CQ5**

Two findings returned, plus five fixes Elite had already applied to CQ5. Working
them turned up four more rules that existed but were never enforced.

**1. Dotted function names are still read "period".** *"NORM.S.DIST is currently
read as NORM period S period DIST … Please review the other technology-specific
functions as well. This is not applied to all the areas where these type of
functions are used."*

The rule already existed (§3b, spoken twin, never the Expression Builder). What
was missing was *coverage*: the panel **header** carried the twin and the
**formula underneath** did not, because the formula went through the Builder,
which cannot carry one. Measured against speech-rule-engine 5.0.0-rc.4 in both
rule sets — old form says "period", twin says "dot", and stripping the name out
of the MathML leaves no "period" anywhere.

Fixed at the generator, not per question: `a11y.DOTTED_FN` + `say_dotted()`, run
inside `label_symbols()` and wired into `steps_cards._hdr_for()` and
`method_blocks._syncard/_menucard/_f`. Every dotted name in a generated card is
now twinned automatically.

**2. The table announcement moved — and the 2026-08-14 move was a misreading.**
*"…should first announce the table information and then identify the highlighted
row. It should not announce the highlighted value before describing the table
**or not at the end of the table**."*

Elite asked for the same thing on 2026-08-14. That note was read as an
instruction about PLACEMENT ("not before the table" taken as "not before the
`<table>` element") and the sentence was moved after `</table>`. Both notes are
about the ORDER of two pieces of information; the per-cell `<mark>` was what was
actually announcing values out of order, and removing it was the correct half.
The four new words close the misreading.

The announcement now lives in the table's own `<caption>` — announced on
entering the table, after the prose that describes it, before any cell. That is
the only placement satisfying both notes. **Do not re-derive this from the
reviewer's wording; it has now been misread once and cost two rounds.**

**Elite's five fixes to 6.3.CQ5, two of which were undocumented rules:**

- no rounding instruction on a **multiple-choice** step — the student picks a
  printed choice, so there is nothing to round;
- `ShowPreviousStepAnswer: true` whenever a later part uses an earlier part's
  answer;
- `<br />&nbsp;` before an opening `<div>`, a single `<br />` after `</div>`,
  two `<br />` for prose;
- the word "technology" once per hint, on the link;
- plain-text values routed through the Expression Builder.

Both undocumented ones are now §5e of `hawkes-beg-authoring-rules/SKILL.md` and
are checked by `validate_format_b.py`.

**Four rules that existed but nothing enforced** (all found by the author, not
the validator, while working Chapter 6):

| Rule | Why it was invisible |
|---|---|
| Source citation in `<small>` | check read only the two top-level fields |
| Citation goes LAST, under the question | position was never checked |
| Blank line after "You were asked …" | Elite's div rule was checked for `<div>` openings only, never the prose case |
| "the lowest **percent**" with no value | header-givens check is token-based and the token appeared elsewhere in the header |

All four are now checks in `validate_format_b.py`.

**`\text{Expression}N` is not a reference.** 95 occurrences bank-wide. It stores
as `<mi>Expression</mi><mn>7</mn>` — the words, typeset — the same signature as
the documented-broken `\text{Variable}.\text{VAR}\text{A}`. In Chapter 6 every
one pointed at an expression that was a bare `\variable[..][..]`, so they were
inlined, which is correct whether or not QB ever resolved the old form. **17
references in Chapter 5 point at literal constants instead and still need a
decision.**

Chapter 6 result: 54 questions, 0 errors. The 15 remaining warnings are all
recorded judgment calls (two `\eqalign` false positives where prose separates
the lines, three `ShowPreviousStepAnswer` decisions where the later part does
not use the earlier answer).

---

## Aug 3, 2026 — Accessibility / QA review of BEG **3.1.CQ6** (NVDA testing)

Source: accessibility pass on a shipped 3.1 concept question, plus the fixes the
reviewer applied directly to it.

### Standards established

#### 1. Screen readers must hear the math, not the glyphs

> *"NVDA reads x̄ as 'x' instead of 'x bar'; cell ranges such as A1:A4 are not read
> as 'A1 to A4'; the '/' symbol is not announced as 'divided by' where appropriate;
> the multiplication symbol is read as 'star' instead of 'times'; and parentheses
> are not announced correctly."*

**Implementation:** every formula, command, or cell range shown to a student gets
one spoken label — `<code role="img" aria-label="...">` spelling the string out in
words. In prose, write the word instead of the glyph.

**Where encoded:** `ACCESSIBILITY_MARKUP_STANDARDS.md` §1 (canonical, in
`hawkes-beg-authoring-rules/references/`) · `ANATOMY.md` #9 ·
`hawkes-qb-method-blocks` SKILL.md · `hawkes-other-technologies-widget` SKILL.md

#### 2. Roman numerals need alternate text

> *"NVDA does not announce Roman numerals (e.g., I, V, X) correctly in the
> question. Where appropriate, alternate text should be provided."*

**Implementation:** `<span role="img" aria-label="Roman numeral three">III</span>`,
or real list semantics (`<ol type="I">`) with the typed numeral dropped.

**Where encoded:** `ACCESSIBILITY_MARKUP_STANDARDS.md` §1 · `ANATOMY.md` #9

#### 3. No fixed table widths

> *"Removed the fixed table width (style='width: 500px'), as we typically avoid
> fixed table widths and allow tables to resize automatically based on their
> content."*

**Reverses** the previous house rule, which required `style="width: 500px;"`.
Strip the width from anything copied out of an older question.

**Where encoded:** `hawkes-beg-authoring-rules` SKILL.md §4 (+ `SESSION_HANDOFF_6.x.md`
marked superseded) · `ACCESSIBILITY_MARKUP_STANDARDS.md` §4

#### 4. "Copy Data" is right-aligned, and never appears in a tutor

> *"The 'Copy Data' button was left-aligned. Since our standard practice is to
> align it to the right, it has been updated accordingly."*
> *"Removed the 'Copy Data' button from the tutor sections, as it is already
> available in the question header/question statement and is not included in tutors
> as per our standard practice."*

**Implementation** (verbatim from the corrected question):

```html
</table>
<div style="text-align:right"><button class="btn btn-default" data-clipboard-target="questionStatementTable1" type="button">Copy Data</button></div>
<br />
```

Inline `style="text-align:right"`, not a utility class — it survives the Bootstrap
4→5 `text-right`/`text-end` rename. The trailing `&nbsp;` from the old pattern is
gone; a `<br />` follows the `<div>`. Question statement / `questionHeader` only —
tutor headers still repeat the `<table>`, without the button and without
`data-clipboard-source`.

**Where encoded:** `hawkes-beg-authoring-rules` SKILL.md §4 ·
`TUTOR_HEADER_STANDARD.md` · `FORMAT_B_SCHEMA.md` checklist

#### 5. Answer text boxes are sized to the expected answer

> *"Updated the answer text box size from Auto to the appropriate size based on the
> expected answer, following our standard design practice."*

**Implementation:** `metadata.TextBoxSize` — the editor's **Text Box Size**
dropdown, values `Auto` / `Small` / `Medium` / `Large`, set **per step** (one
control above Answer 1 governs every box in the step). Set it from the longest
accepted answer across all iterations; never leave it on `Auto`. 3.1.CQ6 ships
`Small`, whose answer is `82.75` — 5 characters at 2 decimal places. The Medium
and Large thresholds remain uncalibrated; the editor does not expose them (its
answer card renders at Bootstrap column width regardless of the setting), so only
the student/preview `<input>` would show the difference.

**Where encoded:** `ANATOMY.md` #10 · `FORMAT_B_SCHEMA.md` checklist ·
`hawkes-qb-authoring` SKILL.md intake

#### 6. Tutor restatements name the actual question

> *"The tutor text uses the generic statement, 'You were asked to provide a numeric
> answer for the question shown.' As per our standard practice, the tutor should
> reference the actual question. For example, 'You were asked to determine the
> [question] for the following information.'"*

**Where encoded:** `TUTOR_HEADER_STANDARD.md` (now a validator ERROR) ·
`ANATOMY.md` #6 · `hawkes-beg-authoring-rules` SKILL.md §1

#### 7. Table `caption` and `summary` must not be identical

> *"The table caption and summary contain the same text. If there is no additional
> information to include in the summary, it is better to remove it. Otherwise, the
> summary should provide additional context beyond the caption."*

**Where encoded:** `hawkes-beg-authoring-rules` SKILL.md §4 ·
`ACCESSIBILITY_MARKUP_STANDARDS.md` §4

#### 8. Lists use `<ol>` / `<ul>`, not `&bull;`

> *"Usually, we use `<ol><li></li></ol>` for numbered lists and `<ul><li></li></ul>`
> for bullet points. In this question, `&bull;` was used instead, so I changed it to
> our standard format."*

**Where encoded:** `ANATOMY.md` #7 · `ACCESSIBILITY_MARKUP_STANDARDS.md` §2

#### 9. GEE header ends with `<br/>&nbsp;`

> *"In the General Error Explanation tutor header, we typically use `<br/>&nbsp;` at
> the end of the question. This adds an invisible blank line before the next
> sentence for consistent formatting."*

**Where encoded:** `TUTOR_HEADER_STANDARD.md` · `EE_GEE_SBS_RULES.md` (FR GEE
structure) · `hawkes-beg-authoring-rules` SKILL.md §1

#### 10. Single-character variables go in `<var>`

> *"Single-character variables should be enclosed in `<var>` tags."*

**Where encoded:** `ANATOMY.md` #8 · `ACCESSIBILITY_MARKUP_STANDARDS.md` §3

---

## Apr 28, 2026 — Rebecca Johnson, Senior SME (15 years), VLM2 13.2 Case 2 review

Source: review of the Sports Banquet rebuild (the first fully tool-generated rebuild that was sent to her after the v3 captures).

### Standards established

#### 1. No italics or bolding without explicit AC instruction

> *"We would prefer that no italics or bolding be used unless somehow explicitly asked for in the provided Acceptance Criteria."*

**Where it applies:** all question content — `questionStatement`, `instruction`, `hint`, `solution`, `explainError`.

**Exceptions:** the bolded final answer at the end of `solution` (e.g., `SD = <strong>1,250</strong>`); explicit AC instructions like "bold this term."

**Where encoded:** `ANATOMY.md` (Formatting standards section) · `EXAMPLES.md` ("don't" list) · `AI_PROMPT.md` (DO NOT section)

#### 2. Standalone calculations must be centered

> *"Calculations not included as part of sentences should be centered."*

**Implementation:** wrap standalone math in `<div style="text-align:center;">…</div>`. Embedded math (part of a sentence) stays inline.

**Where encoded:** `ANATOMY.md` (Formatting standards section #2) · `EXAMPLES.md` (don't list) · `AI_PROMPT.md` (DO NOT section)

#### 3. Numbers should use ExpressionBuilder

> *"Although there are some exceptions to this, numbers should be in ExpressionBuilder even if they are not variables."*

**Implementation:** prefer `<expression>` rendering over raw HTML text for numeric values — even literals. Some inline integers in prose are exceptions; default to ExpressionBuilder when in doubt.

**Where encoded:** `ANATOMY.md` (Formatting standards section #3)

#### 4. SBS instructions do NOT open with "Step N."

> *"The question statements of each SBS screen do not need to begin with 'Step 1.'"*

**Scope:** universal — applies to ALL new questions, including CB rebuilds. Even when the original CB question had "Step 1." formatting, **drop it** in the rebuild. QB labels the steps automatically.

**Why this matters:** the CB rebuilds shipped before this date (VLM2 13.2/13.3 cases 2-5) all opened SBS with `<strong>Step 1.</strong>` because the originals did. That convention is now retired.

**Where encoded:** `ANATOMY.md` (Formatting standards section #4 + voice description) · `EXAMPLES.md` (all 3 examples cleaned + don't list) · `AI_PROMPT.md` (DO NOT section + verification checklist)

#### 5. Named references must be preserved exactly

> *"The AC for SBS4 said: 'Provide the completed Pairwise Comparison Grid for Banquet Cuisine table.' Instead of providing the table that is titled 'Pairwise Comparison Grid for Banquet Cuisine,' the SBS wording says 'see the grid in the previous step.' But the table used in the previous step is not the same as the one we wanted shown in this step."*

**Implementation:** if the AC mentions a specific table, figure, or grid by name, the generated content MUST use that exact name. Do NOT substitute generic phrasing. If the AC names something but doesn't provide its content, STOP and ASK.

**Why this matters:** this is the most operationally important rule from this round of feedback. The AI substituted a generic reference when the AC explicitly named a specific element, and the wrong table was shown to students. SMEs cannot reliably catch this on review without comparing to the original AC.

**Where encoded:** `ANATOMY.md` (Formatting standards section #5) · `EXAMPLES.md` (don't list) · `AI_PROMPT.md` (DO NOT section)

#### 6. Explain Errors must be sourced explicitly

> *"No Explain Errors were created; can we include that information for question creation in the future? In this case, they would be copied from the existing code-based questions, so nothing was mentioned about them in the provided Acceptance Criteria."*

**Implementation:** the AI must NOT silently skip Explain Errors. If the AC doesn't specify EE wording or its source, the AI ASKS before generating:

> *"The AC doesn't specify Explain Errors. For CB rebuilds, EE typically comes from the existing CB. For new AC questions, the AC should provide them. How should I source the EE for this question?"*

**Where encoded:** `AI_PROMPT.md` (DO NOT section + field completeness section [g])

### Things flagged but NOT encoded as automated rules

These are SME-review responsibilities, not AI rules:

- **Wording preferences** that don't violate AC: minor stylistic edits SMEs make based on preference. Not an AI failure mode; expected SME proofing work.
- **Solution wording precision** that involves variables: harder for SME proofers to catch. Currently relies on the SME comparing against the original CB. Future improvement opportunity, not an immediate rule.
- **Iteration verification**: Rebecca confirmed iterations matched the original CB correctly. No change needed — current pipeline works.

---

## Jun 29, 2026 — SD-to-mean ratio for normal models

### Standard established

#### 7. SD ≤ one-third of the mean (non-negative quantities)
When a normal model describes a quantity that cannot be negative (time, weight, counts,
prices, vitals, scores), choose/iterate μ and σ so **σ ≤ μ/3**. Then 0 lies ≥ 3 SD below
the mean and P(X<0) = Φ(−μ/σ) is negligible (~0.13% at μ/3, ~2.3% at μ/2, ~16% at μ).
Exempt quantities that can legitimately be negative (investment returns, temperature
changes, z-scores) and pure standard-normal (z) drills. Cited real data may exceed the
ratio — flag for the SME rather than distorting the source. Enforced on the review side
by qb-question-review (`scripts/sd_ratio_check.py`); see also hawkes-beg-authoring-rules
§8 and hawkes-interactive-html.

## Jul 20, 2026 — SME, BEG4 6.1.CQ8 review (continuous RV in a probability table)

Source: SME rationale on 6.1.CQ8, a "spot-the-error" item where a character built
a probability table pairing single continuous values with probabilities. The
core complaint: "The pedagogical goal is confusing … multiple incorrect elements
of a problem are difficult to wrangle and mitigate."

### Standards established

#### 8. One misconception per conceptual (CQ) item

> *"There should not be this additional element of incorrectness included because
> multiple incorrect elements of a problem are difficult to wrangle and mitigate."*

Target a single error; build stem, distractors, and solution around only it. Do
not add incidental incorrectness (6.1.CQ8 called a continuous measurement
"exact," which is impossible and untested). Language must respect the concept —
for a continuous RV, use plural/aggregate phrasing, never "the exact value."

#### 9. Setups must be realistic; distractors must answer the exact prompt

> *"It's not just impossible due to the nature of the RV, it's completely and
> obviously improbable in reality, and a student might notice such a setup."*

Sanity-check that listed probabilities/counts don't imply an absurd scenario
(several people hitting the identical continuous value). Every distractor must be
a candidate answer to the exact prompt — a statement that would *justify* the
approach is wrong for an "explain the error" stem. Distractors and their EEs must
not steer a student toward an unintended flaw, and an EE must not contradict what
the stem already did (the "round to whole numbers" EE ignored that the table had
already rounded the CRV).

#### 10. Non-presupposing stem + "no-error" distractor

Prefer "Is there an error in X's approach? If so, which statement best explains
it?" over "Which statement best explains the error…" (the latter is a stem
giveaway and blocks a legitimate "no error" option). Canonical CRV-table wording:
"[X] is a continuous random variable; individual probabilities cannot be gleaned
from a table because the probability of observing a specific [X], P(X = x), is
zero." Endorsed technique: build the table correctly as a relative-frequency
distribution over non-overlapping ranges, then use it incorrectly (reading a
single value's probability). Read the "no-error" distractor's probability from
the constructed ranges and verify programmatically — the AC's example number
(0.10) disagreed with the ranges (0.20).

#### 11. Iterated worked examples must be parameterized

A concrete number inside a shared Solution ("a captured value of 4.2 minutes…")
is wrong for every other iteration. Move the value, unit, and any ± illustration
into variable columns and inject them.

**Where encoded:** `hawkes-beg-authoring-rules/SKILL.md` (§ "Critique /
conceptual (CQ) item design") · `hawkes-beg-authoring-rules/references/TUTOR_HEADER_STANDARD.md`
(restatement-divider note) · `qb-question-review/reference/review_rubric.md`
(§ "Conceptual / critique (error-spotting) item checks" — the review-side mirror).

---

---

## Aug 14, 2026 — SME review of BEG 4e 5.3.TB7-10 / TB11-12 / TB13-14 / TB15-16: the Table-panel highlight announcement is REVERSED

Source: SME accessibility review, 2026-08-14. Authorised by the author the same
day. This **supersedes the shape Elite approved on 2026-08-09** and recorded in
`ACCESSIBILITY_MARKUP_STANDARDS.md` §4a. §4a itself is NOT yet rewritten — read
this entry alongside it.

### What the reviewer asked for

> *"When the alt text is read for a table and a value is highlighted, the screen
> reader should first announce the table information and then identify the
> highlighted row. It should not announce the highlighted value before describing
> the table. Also, when a row is already visually highlighted in yellow,
> additional highlighting to indicate the selected row is not necessary."*

> *"When all values in the table are highlighted, there is no need to add
> additional highlighting to each value. Instead, mention at the end of the table
> that all values are highlighted for the calculation. If only a specific row or
> value is highlighted, it should be identified accordingly in the alt text."*

### Standards changed

#### 1. The announcement moves AFTER `</table>` — reversal

§4a said the sr-only sentence lands "directly before the table" so the student
hears it on arrival. The reviewer wants the table described first and the
highlight identified second. **After the table is now correct.**

#### 2. `<mark>` on the highlighted cell is dropped — reversal

§4a's PROVISIONAL guidance (Aug 7) was to wrap the payload in `<mark>` "as well",
so the highlight carried semantics and not only a description of itself. The
reviewer's position: the yellow background already conveys it, and the second
signal is redundant. Decisive in the all-highlighted case — TB15-16 was marking
122 cells, so NVDA announced "highlighted" 122 times while reading a table in
which nothing was *un*-highlighted.

The sr-only sentence remains the carrier, and it is still real text, not
`aria-label`. That part of §4a is untouched and still correct.

#### 3. Two announcement shapes, chosen by how much is highlighted

- **Every data row highlighted** — one sentence, no enumeration:
  `All of the values in the table above are highlighted, and all of them are used
  in the calculation.` Name the column when only that column is painted
  (`All of the P(X = x) values in the table above are highlighted, …` — TB11-12).
- **One row highlighted** — name it by position, then its cells, per the
  reviewer's format: `Row 4 of the table above is highlighted, column 1 x is 2,
  column 2 P(X = x) is 0.2678.` The row number counts the header as row 1,
  matching what the reader itself says.

### Applied to

`BEG_4e_5_3_TB7-10 / TB11-12 / TB13-14 / TB15-16`, all 40 iterations, by
`QB-source/fix_table_a11y_5_3_2026-08-14.py`. Scope was deliberately limited to
these four questions.

### Still open

- **`validate_format_b.py` still enforces the old rule** and now emits a false
  "highlighted by colour only" WARN on all 40 iterations, because it looks for the
  announcement before the table. It needs to accept either position — or the
  reversal needs to be narrowed to these four questions and the warning left
  alone. Not changed here; that is a bank-wide decision.
- **`a11y_table.py` / `table_highlight()` still emit the old shape**, so the next
  generated table will regress to before-the-table plus `<mark>`.
- **§4a is not yet rewritten.** Whoever reconciles it should note that the Aug 9
  approval and this reversal disagree only on placement and `<mark>` — the
  real-text-not-ARIA finding survives both.

---

## Aug 14, 2026 — a year is a label, not a quantity (SME precedent, 5.4.RD2)

Source: the SME-edited live copy of BEG 4e 5.4.RD2, read 2026-08-14.

### The evidence

One sentence of the hint, as the SME left it:

> "In **2020**, the walleye in Cadotte Lake, Minnesota, were estimated twice using
> tag-and-recapture. In the spring survey, **@Expression[0]** walleye were tagged
> and released; a later catch of **@Expression[1]** walleye contained
> **@Expression[2]** tagged fish, giving an estimate of about **@Expression[3]**."

491, 136, 106 and 630 all go through the Expression Builder. 2020 does not. Same
sentence, same author, deliberate distinction.

### The standard

**A year, or any date label, stays plain text.** Added as exception 4 in
`EXPRESSION_BUILDER_RULE.md`. Two reasons beyond the precedent:

- Nothing computes with it. It names a point in time, which puts it in the same
  class as the "Table 226.40" citation-label exception.
- It degrades the speech the rule exists to protect: `<mn>2020</mn>` is spoken
  "two thousand twenty"; a year reads "twenty twenty".

### Applied

`BEG_4e_5_2_RD2.json` had `<math><mn>2024</mn></math>` in its data-table caption
across all 8 iterations — reverted to plain `2024`. The copy of that same variable
stranded in 5.4.RD2 (see the orphan-variable entry above) still had it as plain
text, which dates the conversion to a later pass rather than to the SME.

**Not confirmed against live 5.2.RD2** — no scrape was taken. Check the live copy
before loading, in case it has diverged.

## How to use this log

When you encounter conflicting feedback or an unclear rule, find the entry that established it. The verbatim quote tells you what the SME actually said; the implementation note tells you how it was encoded; the "where encoded" lines tell you which docs to update if the rule changes.

When new feedback comes in, add a new dated section. Don't edit old entries — add a "supersedes" note to old standards if a newer one replaces them.

---

## Future standards to confirm

These are open questions that haven't been raised in feedback yet but may need clarification:

- **Bolding of variable-substituted candidate names** in MC questions (e.g., `<strong>@Variable.var[A]</strong>`). Currently used in shipped questions; may or may not fall under Rule #1's "no bolding" prohibition.
- **Inline math vs. ExpressionBuilder threshold**: where exactly does "exception for inline integers" apply? Currently judged case by case.
- **Solution voice consistency** between original CB wording and rebuild: Rebecca noted "minor wording changes" between original and rebuild that should be SME-caught. Whether to add automatic exact-match validation is an open question.

---

## Aug 3, 2026 — derived from diffing the reviewer's live 3.1.CQ6 against the repo JSON

Not from written feedback: these came out of comparing the reviewer's corrected
question in QB against `BEG_4e_3_1_CQ6.json` in the repo. Both **contradict rules
this toolkit previously stated**, so they are recorded here explicitly.

#### 1. Centered formulas use an inline div, not `<p class="text-center">`

The reviewer converted every `<p class="text-center">@Expression[N]</p>` to
`<div style="text-align:center">@Expression[N]</div>`. Consistent with the inline
`style="text-align:right"` they used on the Copy Data block — the house is
preferring inline alignment styles over Bootstrap utility classes, which also
sidesteps the 4→5 `text-right`/`text-end` rename.

**Supersedes:** `EXPRESSION_BUILDER_RULE.md` §"centering",
`EE_GEE_SBS_RULES.md` ("Every formula block in `<p class="text-center">`, not
styled divs"), `SESSION_HANDOFF_6.x.md`. Those still say `<p class="text-center">`
and should be re-read in light of this before the next build.

#### 2. Tutor tables KEEP `data-clipboard-source`

Only the `<button>` is removed from tutor fields. The reviewer's hint, solution,
and GEE all retain `data-clipboard-source="questionStatementTable1"` on the
`<table>`. An earlier draft of the Copy Data rule said to drop the attribute too —
wrong; corrected.

#### 3. Other reviewer conventions visible in the diff

- The `summary` was **removed entirely**, not rewritten — it had duplicated the
  caption (`Course Grade Components`). Confirms "omit rather than pad."
- `<p dir="ltr">` wrappers were dropped; GEE body text is plain with `<br />`
  breaks, and the error list is a bare `<ul>` (no `dir`).
- GEE list items end with **semicolons**, with a period on the last one.
- `Interpretation:` was italicised (`<em>`) as a run-in label.
- `<style>` became `<style type="text/css">` and attribute order/whitespace was
  normalised throughout — **CKEditor artifacts, not deliberate edits.** Do not
  treat them as house style.

#### 4. OPEN — the GEE `<br/>&nbsp;` is NOT present in the corrected question

The written feedback lists the GEE trailing `<br/>&nbsp;` under "issues fixed,"
but the reviewer's live 3.1.CQ6 GEE header ends `</table><br />\n<br />\n` with no
`&nbsp;` anywhere in the field. The `&nbsp;` that *was* in the repo version sat
next to the Copy Data button they deleted. Either the convention applies only when
the header ends in text rather than a table, or it was not applied here.
**Kept as a WARN, not an ERROR, in `validate_format_b.py` pending clarification.**

---

## Aug 3, 2026 — tooling: the Text Box Size round-trip was broken at both ends

Found while applying the 3.1.CQ6 accessibility fixes: the reviewer set Text Box
Size to `Small`, but the value never survived a round trip.

- **HQ Writer ≤ v2.11.42** — `TextBoxSize` is a **step-level field** in QB's model,
  a sibling of `Metadata` (the writer's own SBS sub-step builders show this:
  `TextBoxSize: 'Auto'` sits next to `Metadata: subMetadata`). v2.11.39 copied
  writer-input `qStep.metadata` into `pStep.Metadata`, so `metadata.TextBoxSize`
  landed where QB never reads it and the step field kept the editor default.
  **Fixed in v2.11.43** — mirrored onto `pStep.TextBoxSize` in both payload paths.
- **Collector ≤ v4.12** — read only `Metadata.Tolerance` and
  `Metadata.DecimalAccuracy`; never `TextBoxSize`. A scrape came back with no step
  `metadata` at all. **Fixed in v4.13** — captures the step field and emits
  `step.metadata.TextBoxSize`, skipping `Auto`.

The v2.11.39 changelog claims "combined with scraper v4.16 which now captures these
fields, this enables full round-trip preservation." **No v4.16 exists in
`QB-source/tools/`** (v4.10-v4.12 only), so that round trip was never actually
closed. Worth re-checking the other fields v2.11.39 lists (`EvaluateAs`,
`Evaluation`, `RequireUnsimplifiedCheck`, `AnswersPerLine`, `AnswerOrder`,
`ShuffleSetOfValues`, `Separator`, `CaseSensitive`, `ShowPreviousStepAnswer`) —
v4.12 does not scrape any of them either, so they are likely lost on round trip too.

### Same bug, worse: Tolerance and DecimalAccuracy (found Aug 3, 2026)

`TextBoxSize` was not the only casualty. The Collector attaches
`tolerance` / `decimalAccuracy` to the **correct ANSWER** (`qa.tolerance`), but the
**writer never reads them from there** — it takes them only from step
`Metadata.Tolerance` / `Metadata.DecimalAccuracy`. So a scraped FR question loads
with those absent and the writer's own defaults fire:

```
m.Tolerance      = "0"     // was 0.05
m.DecimalAccuracy = "6"    // was 2
```

**Every free-response question round-tripped through the collector silently lost
its answer tolerance** and had decimal accuracy widened to 6. Nothing errors; the
question just starts accepting or rejecting different answers than it was
authored to.

**Fixed in Collector v4.13** — Tolerance and DecimalAccuracy are now ALSO emitted
as `step.metadata`, the shape the writer actually reads. They remain on the answer
for readability.

**Authoring rule:** an FR step's `metadata` should carry `Tolerance` and
`DecimalAccuracy` explicitly. Do not rely on per-answer values surviving a load.
Cross-check against `hawkes-qb-tech-answers`, which sets these deliberately —
a silently-reset tolerance defeats the whole multi-technology acceptance design.

### TextBoxSize: the full mechanism (RESOLVED, Aug 3 2026)

Three `🐛 Dump QB model` captures plus the save request/response settled this.
Diffing an `Auto` dump against a `Small` dump showed **exactly one** differing
field:

```
Question.Steps[0].TextBoxSize:  "Auto"  ->  "Small"
```

`Steps[0].Metadata.TextBoxSize` is **inert** — writer-input `metadata` lands there
(v2.11.39) and QB never reads it.

**But setting the step field is not sufficient.** A save carrying
`Steps[0].TextBoxSize = "Small"` was verified in the request payload and still came
back `Auto`. The reason is the text boxes: the editor derives the size it
**displays** from each TextBox's `PreviewWidthPx` / `PreviewHeightPx`, and **every**
TextBox builder in the writer nulls those on rebuild (15 sites). So the payload
said `Small` while the dims said otherwise, and the dims won.

Measured from a saved dump:

| TextBoxSize | PreviewWidthPx | PreviewHeightPx |
|---|---|---|
| `Auto`  | content-derived (136, 133 — differs per box) | 24 |
| `Small` | 100 | 30 |
| `Medium` / `Large` | *not yet measured* | |

**Fixed in HQ Writer v2.11.43** — the dispatcher snapshots the incoming preview
dims; for a step whose `TextBoxSize` we set it writes that size's dimensions
(Small = 100×30), and for every other step it restores the incoming dims instead of
leaving them null. Confirmed working in QB: the size now sticks on save, with no
reload needed.

**To extend the table:** set a question to Medium (or Large) by hand, save, then
`🐛 Dump QB model` and read `TextBoxes[0].PreviewWidthPx` / `PreviewHeightPx`. Add
the row to `TEXTBOX_SIZE_DIMS` in the writer. Until then those sizes fall back to
the incoming dims rather than inventing numbers.

**Lesson:** when QB renders a value that is *derived* from other fields, patching
the stored field alone is not enough — the derived inputs have to agree, or the
editor recomputes right over you.



---

## Aug 3, 2026 — QB strips `role` and `aria-*` on save (BLOCKING)

> **SUPERSEDED — see the Aug 12, 2026 entry.** QB does not strip `role`/`aria-*`;
> this entry's conclusion is withdrawn.

Established while applying the 3.1.CQ6 accessibility fixes. A question carrying 48
`role="img"` + `aria-label` spans and 10 `aria-hidden` attributes was saved, the
page hard-reloaded, and the QB model dumped fresh from the server:
**every one of them was gone.** `style` attributes and `&nbsp;` survived.

Sequence of elimination, so this is not re-litigated:

1. Scrape showed 0 labels -> suspected the collector's `clean()`. It does not touch
   tags. (It *was* eating `&nbsp;` -- separate bug, fixed in v4.14.)
2. Suspected CKEditor filtering at tab-click; added a pre-click model snapshot
   (collector v4.15). **No change** -- the model already lacked them.
3. Hard-reloaded and dumped fresh from the server: **0**. The server never stored
   them. Nothing downstream can recover what was never persisted.

**Consequence:** ARIA-based accessibility markup is not currently possible anywhere
in QB question content -- not just Technology Instructions. The Aug 3 accessibility
review asked for screen-reader fixes that the platform cannot presently store.

**The ask for engineering:** allowlist `role` and `aria-*` on question and tutor
content in QB's content filter. Until then the only options that survive are
visible-text rewording, or a visually-hidden duplicate via `style`.

**Collector v4.15 is therefore pointless** (its premise was disproven) -- v4.14 is
the version to run. v4.14's `&nbsp;` fix is real and independent.


---

## Aug 3, 2026 — accessibility sign-off + two follow-on fixes

> **SUPERSEDED in part — see the Aug 12, 2026 entry.** Item 1's closing claim that
> QB strips `role`/`aria-*` is withdrawn. The per-symbol sign-off itself stands.

**1. Per-symbol labelling APPROVED.** Accessibility testing of 3.1.CQ6 and 3.1.CQ7
passed with the generated-card pattern (static glyphs wrapped in
`role="img"` + `aria-label`, decorative chevrons `aria-hidden`, dynamic
`@Expression[N]` values left in normal text). It is now the house standard; the
earlier BLOCKED note is superseded.

Still true and still worth fixing: QB strips `role`/`aria-*` on save, so the labels
live in the repo and are re-applied on load. Engineering ask stands.

**2. Technology link must open in a new tab.** The link to the Technology
Instructions table was missing `target="_blank"`; without it the student navigates
away mid-question. Added to every technology link in 3.1 CQ6/CQ7/RD1/TB26 and
3.2 RD1_v1. 3.2 CQ1_elite already had it — and note it points at a different URL
(`www.` not `www2.`, topic `Descriptive Statistics > One Variable`), which is worth
reconciling.

**3. Roman numerals in DATA.** "Physics I" in a variable column is announced by NVDA
as the letter I. Changed to "Physics 1". The Roman-numeral rule was written for
prose and missed the variable sets — check `variables[].set` too.

**Not a scraper bug.** The "Physics 1" fix appearing to revert was a sequencing
issue: all four QB model dumps and every scrape show `Physics I`, so QB never held
the corrected value. Loading a repo JSON that predates a QB-side edit overwrites
that edit on save. **Re-scrape before loading if anyone has edited in QB since the
repo copy was made.**


---

## Aug 4, 2026 — 3.1.RD1 review (multi-box answers, part wording, source line)

Six items. Values below were read from a QB model dump of the reviewer's corrected
question, not guessed.

#### 1. Answer order must be locked for multi-box answers

> *"If the answer order is not locked, students can swap the answers between the
> boxes and still receive credit."*

QB shape: `Steps[0].AllAnswersAreLocked = true`, and `OrderLocked = true` on each
`FreeResponseAnswer`. Authoring shape: a per-answer `textBoxes[]` array, which the
writer (v2.11.38+) turns into N FRAnswers x M TextBoxes with the lock set. Both
RD1s already had that shape.

#### 2. A spacer in the suffix, on every box but the last

> *"an empty space (&nbsp;) should be added in the suffix field to provide proper
> spacing between the answer boxes."*

The dump shows **two** `&nbsp;` and only on the FIRST of two boxes; the last box has
no suffix.

**Corrected 2026-10-06:** Elite's note says one `&nbsp;`, their 3.3 CQ1 uses
`;&nbsp;`, and their 3.1 RD1 and 5.4 CQ2 use `&nbsp;&nbsp;` between bare boxes.
All three agree under this rule: ONE `&nbsp;` after a comma or semicolon, TWO when
nothing (or only a unit) separates the boxes. Older questions with a comma
followed by two are fine and need no edit.

#### 3. `ShowPreviousStepAnswer` where a part uses an earlier answer

Boolean. `false` on part 1, `true` on parts 2 and 3 of RD1.

#### 4. "part", not "step", when referring back

#### 5. Real-time data: source line in the stem only, not in every tutor

#### 6. Hints and EEs must not reveal the answer  (manual check)

**Also corrected here:** RD1's `TextBoxSize` — I had guessed `Medium` from the
answer length; the reviewer set **Small**. Both RD1s now match.

**Tooling:** these settings live in step `Metadata`, which the collector did not
scrape before v4.16 — `AnswerOrder`, `ShowPreviousStepAnswer`, `ShuffleSetOfValues`,
`Evaluation`, `EvaluateAs`, `AnswersPerLine`, `Separator`, `CaseSensitive` and
`RequireUnsimplifiedCheck` were all dropped on every round trip and silently
replaced by writer defaults. v4.16 carries the whole Metadata object.


---

## Aug 12, 2026 — correction: QB does **not** strip `role` and `aria-*`

Supersedes the Aug 3 "QB strips `role` and `aria-*` on save (BLOCKING)" entry and
item 1's closing paragraph in the Aug 3 sign-off entry.

**The measurement.** An `aria-label` was typed into a Solution in the QB editor,
saved, and scraped back: **intact**. `BEG_4e_3_2_CQ1_elite.json` currently holds
128 `role="img"` + 128 `aria-label` in `Steps[*].Solution.Content`, and that
question is Elite-approved. QB stores authored `role`/`aria-*` verbatim.

**Where the false claim came from.** It re-entered on Aug 10 citing *"5.2.CQ9
carried 48 in and stored 0"*. That is not reproducible; it appears to be an
inference written up as a measurement. The Aug 3 elimination sequence reached the
same conclusion and was also wrong somewhere between the save and the dump — the
specific step has not been identified, so treat the whole chain as unproven rather
than as evidence for a narrower version of the claim.

**What does not change: the guidance.** The preference for real text and the
Expression Builder stands, for a better reason. Elite tested 5.2.CQ9 **with** 24
aria-labels in place and reported on **2026-08-06** that *"the highlighted value is
still not being announced as highlighted by the screen reader"*, then asked for the
maths to go consistently through the Expression Builder. ARIA did not achieve the
announcement; the Expression Builder + `<mark>` did, and Elite **approved that on
2026-08-09**. So:

- A mathematical string in question or tutor content goes through the Expression
  Builder (MathJax generates the speech string at render time).
- A highlighted table cell is announced in real text, hidden by an inline `style`.
- Per-symbol `role="img"` + `aria-label` on generated cards remains the approved
  pattern from the Aug 3 sign-off — it is stored, and 3.2.CQ1_elite is the
  precedent.

**Moot:** the engineering ask to allowlist `role`/`aria-*` in QB's content filter.
There is nothing to allowlist.

**Tooling:** `validate_format_b.py` demoted its ARIA check from ERROR to WARNING and
restated the reason. No shipped question needs changing — the 36 questions that
lost 894 labels had them replaced with what the SME asked for.

**Lesson:** an inference and a measurement read identically once they are written
down in the same voice. This claim survived nine days and propagated into ten
documents because it was phrased with a number in it. Cite the artefact you can
re-open, not the conclusion you drew from it.

---

## Aug 13, 2026 — the official accessibility document arrives; `aria-label` is retired

Source: **"Question Builder Accessibility Support"** (Hawkes accessibility team),
supplied by the author, plus the format reply of the same date breaking it out by
element type. Both archived at `_a11y_official/` in the working repo.

This is the first time the house had an **official, cross-product** specification
for this. Everything in this log before today was inferred from individual NVDA
reviews of individual questions. Where the two disagree, the official document
wins — including where it disagrees with entries above that were correct as
measurements but wrong as generalisations.

### The standard

One pattern for all content markup:

```html
<span aria-hidden="true">[visual]</span><span class="sr-only">[spoken]</span>
```

covering superscripts (`4th` → "fourth"), subscripts (`n₁` → "n subscript 1"),
Roman numerals (`Type I Error` → "Type one Error"), en-dash ranges (`–` → "to"),
abbreviations (`Mon` → "Monday"), and math expressions alike.

SVG is the sole exception, because it is an actual graphic: `role="img"` +
`aria-labelledby="[descId] [titleId]"`, a short `<title id>`, a
`<g aria-hidden="true">` around the graphics, and the description moved out of
`<desc>` into a `<div class="sr-only" id>` after `</svg>`.

### Why `aria-label` went

Not persistence — the Aug 12 correction below stands, QB stores `role`/`aria-*`
verbatim. Three reasons, from the official reply:

1. `role="img"` announces the content as a picture, which fits a graphic and not
   a math expression, and makes children presentational so the string can no
   longer be arrowed through character by character.
2. Long labels full of "open parenthesis"/"comma" are easy to mistype or
   truncate, and some reader/browser pairs do not speak them in full.
3. It would be the only category not matching the official pattern.

This subsumes the Aug 9 finding (§1a): ARIA did not achieve the announcement when
Elite tested 5.2.CQ9. That was an outcome measurement about one defect; this is
the general rule it turned out to be an instance of.

### What changed in the toolkit

- `ACCESSIBILITY_MARKUP_STANDARDS.md` — new §0 (the house pattern), §4b rewritten
  for the four-part SVG shape, §1 kept but superseded; its symbol→word lookup is
  unchanged and now populates the sr-only span instead of an attribute.
- `a11y.py` — `say()` emits the twin pair; `spoken()` reads both the new shape
  and the legacy one, so old cards can still be read back.
- `normal_curve_svg.py` — emitted `role="img"` with **no name at all** until
  today. Now emits the full four-part shape with generated descriptions.
- `other_technologies_widget_generator.py` — same shape, plus it now ships its
  own `.sr-only` CSS rule, since a self-contained widget cannot assume the host
  page defines the class.
- `validate_format_b.py` — `aria-label` in content is a hard **ERROR**; the
  formula-check exemption moved from `aria-label` to `aria-hidden`; the old
  "prefer the Expression Builder" ARIA note no longer fires on correct markup.
- `qb-question-review/reference/review_rubric.md` §11 — reviewers now FAIL
  `aria-label` and PASS the twin pattern.

### Migration

`hawkes-beg-authoring-rules/scripts/a11y_sronly_convert.py` converted the whole
bank in one pass: **50 files, 971 SVGs restructured, 357 inline spans/code
paired**, each file backed up as `*.pre_sronly.bak`. Verified: 50/50 parse,
0 remaining `aria-label`, every SVG's `aria-labelledby` resolving to a real
`<title id>`, no duplicate ids.

Two defects were caught in verification and are worth remembering, because both
would have shipped silently:

1. **Nested spans.** A labelled span inside a styled span was skipped by a
   non-greedy matcher — 104 missed. Matching innermost-out and repeating until
   stable fixed it, and took 3.2.CQ1 from 93 conversions to its documented 128.
2. **Authored `<title>`.** 205 SVGs already had a `<title>`, so pointing
   `aria-labelledby` at a generated id left a dangling reference and an unnamed
   figure. Those now adopt or receive the id.

### Open item

`.sr-only` must be defined wherever the content renders. If the platform CSS
lacks the class, the spoken half renders **visibly** — 1,328 of them across the
migrated bank. Self-contained widgets now ship their own rule; QB-hosted content
needs one check in the student preview before this is considered closed.
