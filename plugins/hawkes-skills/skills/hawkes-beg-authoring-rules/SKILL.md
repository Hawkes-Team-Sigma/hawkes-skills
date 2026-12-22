---
name: hawkes-beg-authoring-rules
description: "House conventions and the delivery-gating validator for Hawkes statistics question-bank questions (BEG, DBS, DIS and any other stat title). Use ALONGSIDE hawkes-qb-authoring whenever building, revising or reviewing a stat Format B question: tutor-header standard, all numbers in the Expression Builder, multi-step layout, data tables and Copy Data, separators and div spacing, SVG bell curves and house figures, conceptual (CQ) and classification items, conditions every iteration must meet (np, n(1-p), n of 30 or more), accessibility and screen-reader reading order, braced negatives, answer-order lock, and content rules (verified data, balanced answers, no giveaways, diverse names). Triggers: build a stat question, build a BEG question, house rules, validator, validate_format_b, accessibility, NVDA, screen reader, alt text, expression builder, tutor header, eqalign, var vs em tags, house figure, bell curve SVG, data-table, multistep question, iteration xlsx, check the conditions, Elite review notes."
---

# Hawkes Stat Authoring Rules (house conventions)

Use this with `hawkes-qb-authoring` (which covers the Format B schema and the
writer), `hawkes-qb-method-blocks` for any table/technology method block —
which now carries the verified **Desmos** instructions (see
`BEG/BEG4/docs/Desmos_Technology_Instructions.docx`) — `hawkes-qb-tech-answers`
for the answer VALUE and the `Tolerance` / `DecimalAccuracy` those conventions
assume, and `hawkes-qb-objectives` for the objective. This skill adds the
conventions an SME has locked in for Hawkes statistics questions (BEG, DBS, DIS
and any other stat title); a note tied to one book says which book. **Run `scripts/validate_format_b.py question.json` before every
delivery — 0 errors required. This is the one validator: it makes the
structural checks and every house rule. `hawkes-qb-authoring/scripts/validate_format_b.py`
is only a shim that runs this one (the stale structural copy it replaced passed
18 Chapter 8 files this one fails, 2026-10-30).** Deep-dive docs are in `references/`.

> ## A PROOFED QUESTION OUTRANKS THIS DOCUMENT (2026-09-02)
>
> These rules are for **building new questions**. On a question that has already
> been through review, the file is the standard and this document is the
> commentary. When they disagree, **flag it and change nothing** until an editor
> says otherwise — including when the discrepancy looks provably wrong.
>
> **Absence in a proofed file is evidence of intent, not a gap to fill.**
> 6.4.RD3 had the "You may also use technology" sentence deliberately removed
> from its Solution and kept in its Hint. The rule then said both places, so it
> was re-added — reverting a reviewed editorial decision. The bank had already
> settled it 17-to-3 the other way; one grep across the chapter would have shown
> that, and the rule has since been corrected. **Check what the bank does before
> trusting what a rule says**, especially for anything phrased as "always" or
> "never".
>
> Two corollaries, both learned the same day:
>
> - **Read the section, not the grep hit.** A blocker was raised across four
>   questions from "Word export flattens inline SVG" — four lines above the
>   sentence saying tutor fields never export at all. Fragmentary reading finds
>   only what you already suspect.
> - **Verify the generator before fixing it.** `table_highlight()` was assumed
>   broken because six questions carried bad highlights; it computes correctly
>   and the questions predate it. Reproduce a defect from the tool that emits it
>   before editing that tool.

> **Accessibility is not optional.** Read
> `references/ACCESSIBILITY_MARKUP_STANDARDS.md` before emitting any table,
> formula, list, Roman numeral, or Technology Instructions block. Those rules came
> out of an NVDA pass on 3.1.CQ6 and are binding for every new question.

## The team's approved content rules (2026-11-10)

`references/TEAM_CONTENT_RULES_APPROVED_2026-11-10.md` is the content rule list
the team approved on 2026-11-10 and gave to Elite (40 rules: data and conditions,
accepted answers and the table vs technology note, writing, choices and
giveaways), and Part 2, the assumptions and requirements for every section
(Casey; 58 of 61 entries approved, 4.4, 12.1 and 12.4 still to verify). Its last
section lists the open items where Part 1 and Part 2 still differ. Part 1 is the
short form of this skill's content rules. Four rules were
revised in that review and overrule older text here:

- **A5:** coefficient of variation needs ratio data, and the mean must not be
  close to zero.
- **A8 (sensitive topics):** politics, drugs and health are allowed when the data
  are real and cited and the question takes no position (party affiliation by
  gender, students offered drugs, vaccinations, heart attacks). Religion is never
  introduced as a topic. This replaces "replace sensitive topics with neutral
  ones".
- **A10 (names and roles):** names from a wide range of countries of origin and
  ethnicities, not the same few reused; show men and women outside traditional
  gender roles (a woman who is the CEO, a man making lunch for his children).
- **C10 (wrong-choice explanations):** "Remember that ..." and the closer, never
  pointing at another choice. **Length (Hala 2026-12-05, from the 9.2 walk):** the
  "Remember that ..." sentence is at most 120 rendered characters (the closer is not
  counted), and it names what went wrong and points to the fix ("Remember that X,
  not Y."). Count the characters as Learn draws them: maths as its spoken-free
  visible text, entities as one character. **Exception:** when the wrong answer is a correct
  step of the right method and the student only has not finished, say so and
  name the missing step: "You're on the right track! Don't forget to write the
  answer as a percentage instead of a decimal." or "You're almost there; don't
  forget to round to 2 decimal places." Only for an answer that is a correct
  step of the right method. **When possible, ADD this answer:** the value a
  student gets by forgetting the last step (the decimal when a percentage is
  asked, the unrounded value, the value before the final subtraction) goes in
  as its own wrong answer with this feedback, on free-response steps as well as
  multiple choice. It is a listed wrong answer (C10), never part of the general
  error explanation (C8). This encouraging wording is the one exception to the
  book-voice rule (C1); reviewers do not flag it.
- **A11 (ANOVA, added 2026-11-10):** in a one-way ANOVA question the largest
  sample standard deviation is at most twice the smallest, in every iteration.
  Our rule; the book only assumes equal variances.

## Settled rules (2026-12-01, BINDING)

`scripts/settled_rules.py` lists the rules Elite and Hala have settled, with the note that settled each one, a
wrong and a right example, and the texts that contradict it. It runs before every commit in hawkes-skills and
QB-source, and a drift blocks the commit. Before asking Hala to rule on anything, look there, then in the
tracker notes, and quote the note with its date. A document that disagrees with a check is not a reason to
delete the check. When Elite or Hala settle a rule that a script can test, add it there the same day.

## Build it right the first time: BEG4 Ch5-6 Elite notes and close review (2026-11-18, BINDING)

Goal: fewer Elite notes. Every rule below is something Elite flagged, or a fresh close review of
already-passed questions found, in BEG4 Chapters 5 and 6. Apply them while building; the
validator enforces the ones a script can see. Card wording is in hawkes-qb-method-blocks ("Card
wording"); tool values in hawkes-qb-tech-answers (rules 6-8).

1. **Feedback shows the formula, not the substitution** (Elite, 5.3.TB13-16): a general error
   explanation gives the formula (and what each symbol is), never the line with this version's
   numbers put in. The Solution carries the worked line.
2. **Figures** (Elite, 6.2.CQ2/CQ3/CQ6): draw them 1.25 times the old size; write the
   description in Elite's model form ("Normal curve with a mean of … and a marker at z = …;
   the area … is shaded. The horizontal axis is labeled … and marked at …"). For a new or
   rebuilt figure use the fuller model Elite wrote on 2026-11-19 (rule 14 below).
   - **Say exactly what is shaded**: "to the left of it" only when the whole left tail is
     shaded; a strip from the mean to the marker is "the area between the mean and that
     marker"; a left tail is "below", never "beyond". Validator:
     `check_figure_shading_description` (WARN). (6.2.CQ4/CQ5/CQ7, 6.2.RD1 v6-8.)
   - **Name only labels that are on the axis**: when the mean label sits at the top of the
     dashed line, say so ("a mean of 100 labeled at the top of a dashed line") (6.4.RD4 v5/v8).
3. **Multi-step order** (Elite, 6.2.CQ9/CQ10): calculate the z-score before showing the figure;
   a later part that uses an earlier answer states that value in full before comparing.
4. **Grammar follows the number in every version**: "1 success" / "3 successes", "1 hour" /
   "1.25 hours", "1 unit". A per-version number before a fixed plural unit needs the unit in its
   own cell. Validator: `check_one_before_plural` (WARN). (Elite 5.3.TB7-10; review 6.3.CQ6,
   6.3.CQ5, 5.2.CQ3.)
5. **Sign cells**: "=" when the value is exact at the places shown, "≈" when it is rounded,
   checked per version (6.5.CQ2 v13, 6.5.CQ7 v6/v11/v13). A sign shown in MathML sits in
   `<mo>` with the cell holding '&gt;', '&lt;' or '=' (5.2.CQ6 pattern): a raw '<' breaks the
   MathML (validator ERROR `check_mathml_cell_raw_lt`), and a LaTeX command (\gt, \lt) in a cell
   shown in `<mtext>` prints as text (validator ERROR `check_mtext_cell_latex`). (5.2.CQ1_elite,
   6.5.CQ1a/b.)
6. **Real data: the source line says where each number comes from.** Check every count and
   statistic against the source before building, and name the period and the kind of average
   (6.3.RD1: "≈ 10%" is the 1928-2024 compound average, not the 1975-2024 mean of 13.6%;
   5.3.RD2: 309 hurricanes 1851-2025, not 291; 6.4.RD5/RD6: the 130-adult data set is Shoemaker
   1996, based on Mackowiak et al. 1992). Rule A8 still applies.
7. **Every version's text fits that version's scenario**: a fixed sentence that names a medium,
   a group or a purpose must hold in all versions, or become a cell (6.2.CQ8 v4 air-quality
   samples under "unsafe water"; 5.2.CQ2 v6 topic "comedy" with success "chose action"; 5.1.CQ2
   "fuel savings for each traveler"; 6.4.RD5 "hypothermia screening" for normal readings).
   The fresh review reads every version for this.
8. **Choice feedback answers its own choice in every version**: when a choice cell changes
   meaning in some versions (6.3.CQ1_elite z = 0: "cannot be compared because the standard
   deviation must be zero"), its feedback must change with it (a cell).

### Elite notes of 2026-11-19 (BINDING)

Rules 9-13 were already rules; they shipped because no check could see them. Each now has a
validator check (WARN, NOTE for 14), tested on the copies Elite flagged and on the fixes.

9. **The hint says what each letter of its formula stands for**, right after the formula:
   "Here, *λ* is the mean number of successes in each interval and *k* is the largest value of
   *x* to include." Use the same sentence as the general feedback (5.3.TB11-16; rule
   hint-gives-solution-formula). Validator: `check_hint_formula_symbols`.
10. **A technology card writes a function with its arguments as ONE expression**:
    `=NORM.S.DIST(z, TRUE)`, `CDF.NORMAL(z, 0, 1)`, never `<code>=NORM.S.DIST</code>` followed
    by an expression `(z, TRUE)` (6.2.RD1; method-blocks "Card wording"). Check every tool card.
    Validator: `check_card_function_one_expression`.
11. **The tutor header's opening line names the question only.** It does not repeat a
    probability or event that the setup below gives: "You were asked to identify the error in
    the student's work, for the following information.", not "...critique a student's normal
    approximation of P(X ≥ 52)..." when the setup says "A student approximates P(X ≥ 52)"
    (6.5.CQ3/CQ4; TUTOR_HEADER_STANDARD 1a). The full setup below stays, as the standard says.
    Validator: `check_header_paraphrase_repeats`.
12. **One break before a centred block: `<br />&nbsp;`**, never `<br /><br />&nbsp;` (two
    blank lines; Elite calls it "double spaces") (6.5.CQ7/RD2/RD3; div-spacing). Validator:
    `check_double_break_nbsp`.
13. **A legend never crosses a line of the plot.** Top-right only when nothing passes through
    it in ANY version (a boundary line moves with the version); otherwise one row under the axis
    title (6.5.CQ2_compare, 16 of 22 versions). Validator: `check_legend_clear_of_lines`.

New rules:

14. **Normal-curve description, Elite's model** (6.2.RD1): "A bell-shaped normal distribution
    curve drawn on a horizontal x-axis using a mean of 26.2 minutes and a standard deviation of
    13.2 minutes, with the values 26.2 and 45 labeled on the axis. A dashed vertical line marks
    the mean at 26.2, and a red tick mark marks 45. The area under the curve to the right of 45
    is shaded blue." Every phrase must match that version's figure (side, colour, labels).
    Validator: `check_normal_figure_description` (x-axis curves; a z-axis curve's standard
    deviation is 1).
15. **The last Step-By-Step step accepts every answer the main screen credits at 100%.** When
    the main screen takes the table and the technology value, the last sub-step takes both too:
    the sub-step's own route stays the shown answer, the other at credit 100, isCorrect false
    (6.2.CQ2). Validator: `check_sbs_last_accepts_main`.
16. **A figure description in a no-wrap row can wrap.** Inside a `white-space:nowrap` row (the
    three-curve subtraction row) the sr-only description carries `style="white-space:normal"`,
    or a reviewer's "show sr-only text" pushes the curves out of view (6.2.CQ2). `house_figure.py`
    writes it. Validator: `check_sr_desc_in_nowrap`.
17. **A shaded region must be visible.** When the area is too thin to see (a tail beyond
    z = ±2.5 is about one unit tall), outline it in the marker colour and point an arrow at it
    with its value; never stretch the curve (6.2.CQ9). Validator: `check_shaded_region_visible`.
18. **A visible table caption is centred above the table:** `<caption style="text-align:center">`
    (the platform sets captions left) (6.5.RD2/RD3). Screen-reader-only captions are exempt.
    Validator: `check_caption_centered`.

### Elite notes of 2026-12-16: work a value out once (BINDING)

19. **A value is worked out once, where it is found, and used by value after that** (Elite 7.3.RD1
    and 7.3.TB9; Hala 2026-12-16).
    - Where it is found, the line goes formula, numbers substituted, value:
      σp̂ = √(p(1 − p)/n) = √(0.83(1 − 0.83)/75) ≈ 0.043374, never σp̂ = √(p(1 − p)/n) ≈ 0.043374.
      Same for df: df = 10 + 10 − 2 = 18, not df = n₁ + n₂ − 2 = 18.
    - Later in the same Solution, use the value: z = (p̂ − p)/σp̂ = (0.78 − 0.83)/0.043374 ≈ −1.15,
      not the square root worked out again inside the z-score. "Here, ... and σp̂ ≈ 0.043374."
    - A later part takes what an earlier part found: "From Part 1, σp̂ ≈ 0.058583. From Part 2,
      σp̂ ≈ 0.029292." Never the calculation again, and never the whole earlier display repeated.
    - **Full precision first, then rounded; the later part says it uses the unrounded value** (Hala
      2026-12-16, 7.1.RD2). The earlier part shows both: σx̄ = 0.134/√36 = 0.022333… ≈ 0.022. The
      later part names its source: "Using the unrounded standard error of the mean from Part 1,
      σx̄ = 0.022333… ppm, substitute the known values:" (σx̄ ≈ 0.022 would move z from 14.96 to
      15.18). A later part never uses a value its earlier part did not show: 7.2.TB32 Part 3 divided
      by 0.125 where Part 1 showed only ≈ 0.13 (those versions were dropped). An exact value needs
      no "unrounded": "From Part 1, σx̄ = 0.20 minutes."
    - **The later formula uses the symbol, not the earlier formula**: z = (x̄ − μ)/σx̄ once Part 1
      found σx̄ = σ/√n; never z = (x̄ − μ)/(σ/√n) again in the Solution. The hint keeps the general
      formula (the hint teaches the general method).
    - Givens listed before a formula and then substituted into it are not a repeat (4.4.TH3).
    Validator: `check_work_once` (ERROR), which also flags a later part's Solution that writes an
    earlier part's formula again inside its own (σ/√n inside z). The main Solution repeating its
    Step-By-Step is by design and is not checked.

## Build for the QB editor and the screen reader, not only for Learn (Hala, 2026-11-23, BINDING)

Elite reviews in the QB editor and with a screen reader. Learn reads the stored MathML, so a walk
can pass while the editor or the reader breaks. All five are ERRORs (commit gate blocks new ones).

1. **`\lt`, never `<` before a letter, in LaTeX.** The Expression Builder reads `<X` as an HTML tag:
   `P\left(\variable[V][C]<X<\variable[V][D]\right)` loads as `P\left( [V[C]] V[D]\right)` and V[D]
   becomes typed text (6.3.CQ3/CQ6). Write `\variable[V][C]\lt X\lt \variable[V][D]`.
   Validator: `check_latex_tag_lt`.
2. **A number variable is never plain-text `@Variable`** -- prose and screen-reader captions included
   (6.3 Table-tab caption). Lookup-table cells stay plain, like the static z-table.
   Validator: `check_text_variable_number`.
3. **No card field runs into its value**, on every tool card: `<b>Mean</b> is @Expression[n]`,
   "Value 1 is 7 and Value 2 is 9" (6.3.CQ6/CQ7). Validator: `check_card_label_value`.
4. **A function name in pieces with one argument** (`\minorm{inv}\text{Norm}(0.25)`) reads "inv
   norm times 0.25" (6.4.RD4); `<mo>&#x2061;</mo>` alone drops the parentheses. Hold `(` in the
   name's text with `aria-label="... open paren"` and `)` labelled "close paren".
   Validator: `check_split_function_name`. A name followed by an opening `<mrow>` that holds `(`
   (`<mrow aria-label="NORM dot DIST"><mtext>NORM.DIST</mtext></mrow><mrow><mo>(</mo>...`,
   `<mi>SQRT</mi><mrow><mo>(</mo>`) also reads "times" (7.3.RD1/RD2 walk): put `<mo>&#x2061;</mo>` between
   them. Validator: `check_function_mrow_paren`. Card values that are plain-text variables are linked
   with "is" too (`check_card_label_value`). A name with `(` straight after it can read "times" too,
   depending on the argument: `qnorm(1 - (1 - 0.95)/2)` read "q norm times open paren" (8.1.RD1, Ch8
   walk), while `qnorm(0.25, 0, 1)` reads fine. Put `<mo>&#x2061;</mo>` after the name ("q norm of open
   paren"). Validator: `check_function_speech` runs Learn's speech engine (MathJax 4.1.0) on every
   expression; run `npm install` once in `scripts/speech`, or the check is skipped with a note.
5. **Clean variable manager:** no empty, repeated or unused columns; a column named only by an
   expression nothing shows is unused (6.4.CQ5/RD2/RD4-RD6). Validator: `check_variable_columns`.
   New expressions take `max(index) + 1`, not the list length (indices need not match positions).
6. **sr-only is class-only:** `<span class="sr-only">fifth</span>`, never with an inline style
   (Elite 6.4.CQ5; Hala 2026-11-23). Learn's `.sr-only` is measured working. Validator:
   `check_sronly_no_inline_style`. (a11y_table's class-free styled caption/cell is a separate pattern.)

## Hint and Step-By-Step levels (Hala, 2026-11-20, BINDING; replaces content rule C7)

Research on step-based tutors gives help for a step in levels, from weak to strong. Each level
gives away more:
- **Point:** names what in the problem shows which idea applies.
- **Teach, general:** states the idea in general form.
- **Teach, applied:** shows how the idea applies to this problem.
- **Bottom-out:** tells the student the step.

Sources: VanLehn, K. (2006), "The Behavior of Tutoring Systems", *IJAIED* 16(3), section "How
to hint the next step". Shute, V. J. (2008), "Focus on Formative Feedback", *Review of
Educational Research* 78(1), 153–189: Table 1 (p. 160) says hints guide without giving the
correct answer; Table 3 (p. 179) says avoid hints that always end in the correct answer.

| Level | Hawkes part |
|---|---|
| Point | **tutor header** ("You were asked to find P(X < 4), for the following information ...") |
| Teach, general | **Hint body** |
| Teach, applied | **Step-By-Step** (a step has a Hint or a Step-By-Step, never both: B10) |
| Bottom-out | **Solution** |

**The Hint body teaches in general form, and nothing more.** It is made of these parts and no others:
1. The idea, named in a few words: "Use the cumulative Poisson probability." The header already
   points, so the body never restates the question.
2. The formula in general form, letters only, centred.
3. What each letter means, in words (rule 9).
4. The technology link when the Solution has a technology block (existing house rule: link in
   the Hint, block in the Solution).
5. The condition the method needs, in general form, when the Solution checks it before a
   calculation (Hala 2026-12-08, Elite's 7.2.RD1 note: "The Solution says ... n = 40 ≥ 30, a
   normal approximation can be applied ... The Hint doesn't mention this condition"). It goes
   before part 1: "Recall that when the population is not normal, the distribution of sample
   means is approximately normal when *n* ≥ 30." The cut-off is a Builder expression, never this
   question's n. Not for a multiple-choice step that asks whether the conditions hold: there
   the Hint points to the conditions ("Recall the conditions for a confidence interval for a
   population proportion.") and stating the cut-off would give the answer away. Validator:
   `check_hint_names_condition` (free-response steps).

For a decision step, the body is the comparison to make, with a cutoff that the question
states: "Compare the probability from Part 1 with 0.05." For a find-the-error step, it is a
method reminder plus "Work the problem yourself and compare each step with the student's."

A Hint body **never** contains:
- this question's event rewritten (P(X < 4) = P(X ≤ 3); P(X ≥ 5) = 1 − P(X ≤ 4)). The same rewrite in
  letters only is part 2, a formula in general form, and belongs in the Hint when the Solution uses it
  (P(X ≥ k) = 1 − P(X ≤ k − 1) in 5.2.CQ9; p − d < p̂ < p + d for "differs from the population proportion by
  less than d", Elite 2026-12-17 on 7.3.TB12, Hala 'Yes, apply all' 2026-12-18);
- this question's numbers in a formula, or a value from an earlier part (λ = 1.16);
- a result or simplified form ("is e raised to the negative mean");
- steps in order ("add those probabilities, then subtract from 1");
- which way a comparison comes out, a fact about this question's data that decides the
  answer, or wording from the correct choice.

**Test:** with only the question and the Hint, a student cannot type or pick the answer without
doing the step.

**Formal language** (Hala, 2026-11-20). Use verbs like "Recall", "Use", "Compare", "Decide", "Determine",
"Consider". Never "ask whether", "think about", "you can think of it as", "be sure you", "tells you", or
contractions. No vague back-references either ("found that way"): name the thing. "The probability you found in
Part 1" stays (house form).

**The Step-By-Step is teaching, applied.** It may use this question's numbers and its own
event. It splits the work into parts and the student does each one: no sub-result is shown
before the student enters it. It never ends by handing over the final answer, which belongs to
the Solution. Each part's own hint follows the Hint rule.

**Wrong-answer feedback** explains the mistake using the general rule. It does not state the
deciding fact or reword the correct choice.

**Validator: `check_hint_level`.**
- ERROR when a Hint expression rewrites this question's probability (two P(...) with a version
  value, or 1 − P(...)).
- ERROR when a Hint uses a result phrase ("raised to the negative", "is the same as the
  cumulative probability through", "so evaluate", "which gives", "the answer is").
- WARN when a Hint expression puts a version value in a relation, other than the plain event
  X > value.
- WARN when a Hint, or the feedback on a wrong choice, shares 6 or more words with the correct
  choice.

The check catches the mechanical cases only. A body that walks through steps in words still
needs the review read.

**Approved examples** (Hala, 2026-11-20; the header is unchanged in each):

| Question | Before (body) | After (body) |
|---|---|---|
| 5.3.TB13-14, find P(X < 4) | Because the inequality is strict, P(X < 4) is the same as the cumulative probability through one less than k: P(X < 4) = P(X ≤ 3). That cumulative probability adds several Poisson probabilities. [formula] Here, λ ... k ... Add those probabilities, or read the cumulative value straight from a cumulative Poisson function. | Use the cumulative Poisson probability. [P(X ≤ k) = Σ e^(−λ)λ^x / x!] Here, λ is the mean number of successes in each interval and k is the largest value of x to include. |
| 5.3.TB15-16, find P(X ≥ 3) | "At least x = 3" is the complement of everything below it, so use the Complement Rule for Probability. [P(X ≥ 3) = 1 − P(X ≤ 2)] [formula] Here, λ ... k ... Add the probabilities up to x = 2, then subtract the total from 1. | Use the Complement Rule for Probability with a cumulative Poisson probability. [P(E) = 1 − P(E∁)] [P(X ≤ k) = Σ ...] Here, E∁ is the complement of the event E, λ is the mean number of successes in each interval and k is the largest value of x to include. |
| 5.3.TB11-12, find P(X ≤ 2) | Recall that P(X ≤ 2) is cumulative: it adds the individual Poisson probabilities from x = 0 through x = 2. [formula] Here, λ ... k ... Add those probabilities, or read ... | Use the cumulative Poisson probability. [formula] Here, λ ... and k is the largest value of x to include. |
| 5.3.RD3 Step 1, P(0–0) | A 0–0 means the goal count is exactly zero, so evaluate P(X = 0) for a mean of 2.93. For a Poisson model the probability of zero successes is e raised to the negative mean. | Use the Poisson probability formula. [P(X = x) = e^(−λ)λ^x / x!] Here, λ is the mean number of goals per match and x is the number of goals. |
| 5.2.CQ9 Step 1 (also CQ7, CQ8, CQ11) | Passing is the event X ≥ 4. Use the Complement Rule for Probability. [P(X ≥ 4) = 1 − P(X ≤ 3)] To read the cumulative binomial table, you need n ... and p .... Find the cumulative probability from the table. | Use the Complement Rule for Probability. [P(X ≥ k) = 1 − P(X ≤ k − 1)] Here, k is the passing mark. To read the cumulative binomial table, you need n, the number of trials (the questions), and p, the probability of success (the probability of guessing a question correctly). |
| 5.3.RD1 Step 2 | The probability of obtaining exactly x successes is found with the Poisson probability formula. [formula] Here, λ is the mean for the interval, λ = 1.16 from Part 1. | Use the Poisson probability formula. [formula] Here, λ is the mean for the interval, found in Part 1, and x is the number of successes. |

## Level of difficulty (LOD): set from student data, never by judgment (Hala, 2026-11-16)

The `"difficulty"` of every stat question (`Low`, `Medium`, `High`; audits store
0, 1, 2) comes from the student-performance formula: the share of answers missed
on Certify, blended toward the objective's average when few students answered,
split 25 / 50 / 25 at **17.2%** and **31.7%** missed. Look it up; do not estimate it.

- **A question in use** (BEG3, DBS2, DIS4 case or QB question): the `New LOD`
  column of its title audit (`beg3_audit.json`, `dbs2_audit.json`,
  `dis4_audit.json` in QB-source). `LOD basis` says why. Never use the old `LOD`
  column.
- **Tricky** (answered fast, missed often; `LOD basis` starts with "Held"): the
  level stays as it is until the question is reviewed for a design flaw. If the
  review finds a flaw, or a rebuild fixes it, it takes `Objective LOD`.
- **A new question** (BEG4, a thread, a new split or part): its objective's level.
  In QB-source run `python tools/new_lod.py <ObjectiveID>`; a new objective falls
  back to its subtopic (estimated). New BEG4 questions also carry it in the `LOD`
  column of `beg4_toc.json`. No objective ID means no level yet: settle the
  objective first (`hawkes-qb-objectives`).
- **Length is not difficulty.** Never raise a level because a question has many
  steps or takes long. Go one level up only when one answer bundles several
  skills (better: split it into parts).
- A new question's level is rechecked once 100 or more students have answered it.
- `python tools/new_lod.py <problem case ID, QB name or ObjectiveID>` prints the
  level and its basis. State both when you propose a question.

## WHICH RULE WINS, and the author's rulings on conflicts (author, 2026-10-25)

A full read of every skill file (2026-10-25) found about 95 places where two written
rules disagree. They are settled in this order, and an older passage elsewhere that
says otherwise is superseded by this section:

1. **The author's standing instructions win** (her saved rules, quoted in the
   skills as "author, <date>").
2. **Otherwise the newest dated ruling wins.**
3. **Anything still unclear goes to the author.** Never pick one silently.

Rulings on the conflicts no date settled (author, 2026-10-25):

- **Whole numbers less than 10 in sentences are plain text** (0 to 9, "the 3
  classes"). Numbers 10 and above, decimals, negatives, values with units and
  every equation go through the Expression Builder. **Exception** (Hala 2026-12-11, 9.2 walk R4): when a
  version cell puts a one-digit count beside a built count of the same kind ("9 patients ... 13 patients"),
  build both, so the sentence reads the same in every version.
- **The multiple-choice general error explanation is never shown to a student**
  when every incorrect choice has its own explanation: a multiple-choice step does
  not trigger the GEE. Its body is a placeholder, so any short redirect is correct,
  including "You may want to check your work and try again." It is not a defect and
  not a conflict. Do not flag its wording.
- **A wrong-answer explanation prefers "Remember that ..."**; a close equivalent
  ("Recall that", "Note that", "Keep in mind that") is fine when the context reads
  better with it. Exception (team rule C10, 2026-11-10): a wrong answer that is a
  correct step of the right method, left unfinished, gets "You're on the right
  track! Don't forget to ..." or "You're almost there; don't forget to ...",
  naming the missing step.
- **SUPERSEDED 2026-11-12 by the Copy Data rule in §4 (author):** ~~A data list is one
  row of values with no headers.~~ That shape pastes as one unnamed row, which R, SPSS,
  JMP and Minitab cannot read. A data list is ONE named column (a header row with the
  variable name, one value per row), with the title above the table (§4, "A Copy Data
  table must paste cleanly"). The Copy Data button still appears ONCE, in the stem; the
  tutor headers repeat the table without the button.
- **The iteration table holds only what varies**: a word, a phrase or a number. Text
  that is the same in every version stays in the question itself, with only the
  changing part as a variable ("How will the standard deviation be affected if
  @Variable...?", never the whole sentence in the table). Checked automatically: a
  text column whose every row starts or ends with the same four or more words is an
  ERROR ("static text in the iteration table", BEG3 3.2.PCN20, 2026-10-25).
  **A figure column is exempt** (author, 2026-10-28): when every cell is one whole
  figure (an `<svg>` with its screen-reader description, or a QB graph), its title,
  axis labels and description repeat because they belong to the figure, not to the
  stem. Elite reviews each figure as one object; what they check is that the title
  and description are plain text, the description states each detail once and names
  every labelled value, and the numbers drawn on the graph are Math.
  **A whole source line is exempt too** (Hala, 2026-12-22, BEG 4e 1.3.RD3): when a year or
  date in it varies, the complete line ("Source: ... (22 Dec. 2026).") goes in one column, with its
  `<small><em>...</em></small>` inside the cell, and the stem holds only `@Variable...`. On a
  one-step question's screen in Learn a variable loses the style of tags put around it in the stem.
- **No bold for the final answer** (and no decorative bold anywhere).
- **A label and its value are one expression**: "Mean = 4" is built as one
  expression, never "Mean =" typed as text beside a built number.

## The rule registry — check this BEFORE arguing about a rule
## (added 2026-08-19)

`../../RULES.json` and `../../RULE_COVERAGE.md` (regenerate with
`python ../../rule_registry.py`) are the single source of truth for **which
rules exist, which are enforced, and by what**. Read the coverage table before
you assume a rule is covered, and before you "fix" a whole chapter on the
strength of one sentence in one document.

It exists because rules were being missed for six reasons, and none of them were
visible without it:

1. **the same rule written twice, differently** — the `SEP` / `SEP_PARA` pair
   said one thing in one skill and another in the next; 726 fields were
   rewritten to the wrong standard before anyone noticed. **If two documents
   disagree, the registry names the winner — do not pick for yourself.**
2. **documented but not enforced in the GENERATOR** — list punctuation was ruled
   on 2026-08-14 and written up, while `steps_cards.py` kept emitting items
   without it.
3. **enforced as a WARNING only** — a warning that never blocks is a log line,
   not a rule. The coverage table lists these separately for that reason.
4. **the gate not actually running** — the ratchet baseline covered 102 of 445
   files, so most of the bank was never checked at all.
5. **superseded tooling left runnable** — `fix_a11y_5_3_TB7-10.py` finding F3
   was reversed on 2026-08-14 and would still have stripped 541 correct periods.
6. **a rule that lives only in a reviewer's email** — the "You were asked to
   solve the following problem." tutor header is in 32 questions and no spec.

**When a new rule arrives from review:** add it to `TOPICS` in
`rule_registry.py`, write it in the authoring doc, add the check to
`validate_format_b.py`, and add the reviewer-checklist line. A rule that lands in
only one of those four places is how this list got long.

## Three severities: ERROR, WARN, NOTE
## (added 2026-09-01)

`ratchet.py` counts only lines beginning `WARN`, so the severity a check emits
decides whether it can block a commit:

| severity | blocks a save | enters the ratchet baseline | for |
|---|---|---|---|
| `ERROR` | yes | — | a defect that must not ship |
| `WARN`  | no, but the ratchet blocks *new* ones | yes | a defect with back-catalogue debt |
| `NOTE`  | never | never | a **judgment call** the author decides |

### Rule precedence — read this before adding or applying a rule

**One rule per behaviour.** When an Elite (or author) ruling arrives:

1. **Search every skill for the behaviour first** — this SKILL, `hawkes-qb-authoring`
   (SKILL + `references/`), `qb-question-review/reference/review_rubric.md`, and
   the validator's messages. Search for the phrase, the markup and any worked
   example that shows the old form (an example teaches as strongly as a rule).
2. **Edit the older text in place** so it states the new rule, or mark it
   `SUPERSEDED (date, by …)` with a pointer to the new one. Never leave two
   texts that give different instructions for the same thing.
3. **When two rulings genuinely conflict, the NEWER dated ruling wins**, and the
   winning text says which one it overrules. An author ruling (Hala) and an
   Elite ruling carry the same weight; date decides.
4. **A reconciliation is not a conflict.** If both rulings can hold (they cover
   different step types, or one is a special case), write the scope into both
   so neither reads as universal — e.g. the GEE opener: free response vs
   select-all.

Reconciled 2026-09-25 (lesson 2.1/2.2 round): the closer wording (*correct*
required; the colon was added 2026-10-14), the GEE opener's scope, GEE bullets in the authoring
reference, the select-all GEE's "The answer you submitted is incorrect." line,
and every worked example that showed a comma in a number under 10,000.

`NOTE` exists because a rule two reviewers disagree about is not a rule. The
closing-statement rule is the case that created it: Elite cut *"Therefore, the
correct answer is…"* from 6.2.CQ2 (2026-08-13); the 6.4.RD5 reviewer asked for it
(2026-09-01). Both readings looked defensible and no regex seemed to separate
them, so the check reported and the author chose.

> **RESOLVED 2026-09-10 (Elite, via the 2.1 review).** The two rulings were never
> in conflict — they are the same rule applied to two different Solutions:
>
> **Elite adds the closer only when the final Solution does not already state the
> correct answer. If the last step already closes on the answer, the phrase is
> not repeated.**
>
> 6.2.CQ2 already named its answer, so the closer was padding and Elite cut it.
> 6.4.RD5 trailed off, so the reviewer asked for it. One rule, two outcomes.
>
> Two consequences for authoring:
>
> - **A question Elite passed WITHOUT flagging the closer is passing on purpose.**
>   Do not propagate the phrase into it for consistency with a sibling question
>   that was flagged.
> - **SETTLED 2026-09-28 — the closer depends on the answer type** (Elite,
>   2.1.RD2, 2026-09-28: *"For MCQ questions: Use 'Therefore, the correct
>   answer is "[Answer]."' … For free-response questions: Do not use 'the
>   correct answer.' Instead, directly mention what was asked in the
>   question."*). This OVERRULES every earlier closer note below and above it:
>
>   | step type | closer |
>   |---|---|
>   | multiple choice | `Therefore, the correct answer is: &ldquo;<option>.&rdquo;` — never `Therefore, the answer is`; colon after *is* (2026-10-14); period inside the closing quotation mark (rule 7c; Hala 2026-12-06 on 6.5.CQ2, 2026-12-22 on 9.1.RD1 and RD2) |
>   | free response | name the quantity asked: `Therefore, the relative frequency of the lowest magnitude class is approximately 72.2%.` — no "correct answer", no quotation marks around the value |
>
>   **Why this needed settling.** Elite's 2026-09-24 notes on 2.1.RD1, 2.1.RD2,
>   2.1.TB25 and 2.4.TB21 asked for `Therefore, the correct answer is` on every
>   part, free response included, and it was applied. Their 2026-09-28 note on
>   2.1.RD2 then sent the free-response part back for carrying it. The 09-24
>   note is superseded for free response; the multiple-choice half of it
>   stands. 2.1.RD2 Part 1 and 2.4.TB21 Part 2 were changed to name the
>   quantity on 2026-09-28; 2.1.RD1 and 2.1.TB25 are multiple choice and keep
>   the generic closer. Quotation marks: Elite's 09-28 example quotes the
>   value, their 3.3 examples (09-23, 09-25) do not; the author ruled **no
>   quotes on a free-response value** (Hala, 2026-09-28). The quotes stay on
>   multiple choice because the student matches the option on screen.
>   If a reviewer asks for the generic closer on a free-response part again,
>   do not apply it: reply with this ruling.
>   **SETTLED 2026-10-14 — the multiple-choice closer TAKES the colon**
>   (Hala, after the Elite review meeting, matching Elite's 3.2.CQ8 note of
>   2026-09-30 and their 4.1 notes of 2026-10-05: *"The colon (:) is used
>   because the learner is selecting the correct answer"*). Multiple choice:
>   `Therefore, the correct answer is: &ldquo;<option>.&rdquo;` Free response
>   is unchanged: name the quantity, no colon, no "correct answer", no
>   quotation marks (`Therefore, the z-score for the SAT is 1.20.`). This
>   OVERRULES the no-colon rulings of 2026-09-16 and 2026-09-28 and every
>   "no colon" line elsewhere in this skill. Questions already closed without
>   the colon are fixed one at a time as they come up, not swept.
> - **When the question asks for a named quantity, name the quantity** rather than
>   using the phrase: *"Therefore, the class width is 3.7."*, *"Therefore, the
>   number of countries that fall in the first class is 3."* Naming the quantity
>   IS stating the answer, so the phrase on top of it would be the repetition the
>   rule exists to prevent. Reserve the phrase for a Solution closing on a
>   description or a choice rather than a value (2.1.RD3 Step 3 takes it;
>   Steps 1 and 2 do not).
> - **Third instance, and the first on a FREE-RESPONSE step** (Elite, 3.3.TB8,
>   2026-09-23): *"This is a free-response question, but the conclusion is
>   written as 'Therefore, the correct answer is:', which is more appropriate
>   for an MCQ."* The 2026-09-10 reading holds on every answer type, not just
>   the 2.1 multiple-choice cases — name the quantity: *"Therefore, the
>   percentile of the Mean Travel Time to Work (minutes) value 23.5 is 40."*
>
> The check stays a NOTE: deciding whether a Solution "already states the answer"
> still reads prose. But the author now has a rule to decide WITH, so a NOTE on a
> Solution that already names its answer should be actioned, not waved through.

Emit one with `NOTES.append(...)`. Say **advisory, not enforced** in the message,
and name both rulings so the next reader does not "fix" it back. Reserve it for
genuine editorial judgment: a NOTE for something objectively wrong is just a
warning nobody sees.

## A REFERENCE RESOLVES BY `index`, NOT BY ARRAY POSITION
## (cost a false alarm, 2026-09-01)

`@Expression[N]` means *the expression whose `index` field is N* — the
`expressions[]` array is **not** stored in index order, and in a scraped file it
usually is not. Resolving by array position makes a correct question look
catastrophically broken: it reported 47 of 48 references "scrambled" on 6.4.RD2,
51 of 51 on RD4, 38 of 38 on RD5, and three good syncs were reverted before a
screenshot from QB showed the question rendering perfectly.

```python
BY = {e["index"]: e["value"] for e in q["expressions"]}   # RIGHT
q["expressions"][n]["value"]                              # WRONG
```

Two lessons worth keeping. **A clean validator run is not evidence the references
are right** — every reference resolved to a real expression, just the wrong one, so
nothing flagged. And **100 % mismatch is a bug in the checker, not the data**; a
real insertion shift leaves everything before the insertion point intact. Before
any sync, resolve one known reference by index and eyeball it — "a mean of …"
should be a number.

## ONE QUESTION AT A TIME — never a chapter-wide pass
## (author's standing instruction, 2026-08-20)

> "work on one question at a time instead of applying universal changes based on
> your prediction. treat each question as a separate thing so we do not end up
> with these kind of mistakes"

There is precedent in the log: `b144d61` ("Chapter 6 tutor headers: paraphrase +
setup, the ask appears once") was reverted wholesale by `2c49067`. Same cause.

**This is a measurement, not a preference.** A batch pass over lesson 6.3 on
2026-08-20 introduced five defects. **All five passed `validate_format_b.py`,
`ff_drift.py` and `check_div_spacing.py`.** Every one was caught only by reading
a single question end to end against its own data.

| Defect | Root cause |
|---|---|
| CQ7, RD1: alt text named the **boundary as the mean**, 8 of 20 figures | Read axis labels in DOCUMENT order and called the first one "the mean" |
| CQ6, TB5: between-regions described as left-tail | Classified each figure by reading its OWN existing description |
| CQ1: the scenario rendered **twice** | Put the stem in the tutor header without checking the body did not already open with it |
| Six questions: **QB refused to save** | Built expressions that referenced other expressions (§2a) |
| RD1, RD2: 0 errors → **6 errors** each | Embedded a stem carrying a `Source:` citation into a tutor field |

Four rules fall out of that, and they generalise past figures:

1. **Derive from the DATA, never from the artefact you are repairing.** The old
   descriptions said "the area to the left of the boundary is shaded" on
   between-questions. A classifier that reads that sentence agrees with the bug
   and rewrites the alt text to repeat it.
2. **Document order is not semantic order.** Axis labels are emitted
   left-to-right by x. In a **left-tail** figure the boundary comes FIRST;
   `axis[0]` is the mean only in right-tail figures.
3. **A repair pass must run to a FIXPOINT.** `</div><br /><br /><br />` collapses
   to `</div><br /><br />` on pass one — still the defect.
4. **A `.bak` written by a crashed batch is worthless.** A script that dies
   partway has already written the files earlier in its list, so the next run's
   "backup" captures its own output. **Git is the baseline.**

Two things that look like defects and are not: a label on the **second baseline**
(`y="231.0"`) is still a label — the generator staggers a colliding axis label,
and a check matching only `y="216.0"` reports a false miss; and a **stale ratchet
baseline** flags files the commit never touched (verify against `HEAD` instead).

## Quick rules (do all of these)

### 1. Tutor header standard  (references/TUTOR_HEADER_STANDARD.md)
- GEE / Hint / Solution / SBS header: open with **"You were asked to ..."** then
  the **full statement INCLUDING the graph/table**, all kept ABOVE the first
  `<br />\n<br />\n` divider.
- **The restatement names the ACTUAL question.** Never the generic
  "You were asked to provide a numeric answer for the question shown." Restate the
  real task and the real information: *"You were asked to determine the median
  home price for the following data."* (3.1.CQ6 review, Aug 2026.)
- **The connector is "for the following", not "given the following"**
  (QB editors, 2026-08-05). Both read naturally, so the wrong one survives review
  easily — but the house form is fixed:

  ✅ "You were asked to determine the median home price **for the following** data."
  ❌ "You were asked to determine the median home price **given the following** data."
- **GEE header ends with `<br />&nbsp;`** — after the restatement, before the
  `<br />\n<br />\n` divider, so an invisible blank line separates the question
  from the explanation. House formatting; apply to every General Error Explanation.

  > **ONE `<br />`, not two.** The failure mode is `<br /><br />&nbsp;<br />`,
  > which reads as correct because the `&nbsp;` is present — it is the break in
  > front of it that is doubled. Elite flagged this on 2.1.TB27, 2.1.TB30 and all
  > three steps of 2.1.RD3 with identical wording ("we usually use only one
  > `<br/>` and one `&nbsp;` at the end of the information in the general error
  > explanation tutor header section"), and a sweep found it in five Chapter 2
  > files. Unlike the closing statement this one is NOT a judgment call and NOT
  > per-question — it is regex-clean and swept lesson-wide. `validate_format_b.py`
  > warns on it (`gee-header-double-break`).
  >
  > ```
  > ❌ …@Variable.VAR[H]<br /><br />&nbsp;<br />\n<br />\n
  > ✅ …@Variable.VAR[H]<br />&nbsp;<br />\n<br />\n
  > ```
- Per-distractor EE: **no** "You were asked to", **no** graph/table; start
  "Remember that ..." and end **"You may want to check your work and try again."**
  On a numerical step it also points to the formula or rule that gives the
  correct answer, centred on its own line, never the value (Elite, 2026-11-05;
  rule 7a under the author's rulings). Exception: an unfinished correct step
  ("You're on the right track! Don't forget to ..."), team rule C10, 2026-11-10.
- **A multiple-choice step's GEE has the normal header and a ONE-SENTENCE body**
  (SME, 2026-08-05). On an MC step the GEE never triggers — the student always
  lands on the chosen distractor's own EE — so the **body** is a safety-net
  sentence rather than a full explanation. The **header is unchanged**: the
  restatement, `<br />&nbsp;`, then the divider.

  ```
  You were asked to …<full statement><br />&nbsp;<SEP>The answer you submitted
  is incorrect. Review your work and try again.
  ```

  > **Never ship the bare sentence with no divider.** The writer splits a tutor
  > field on the FIRST `<br />\n<br />\n`
  > (`patchPayload* → writeScopeField`); with no divider `parts.length == 1`
  > and **`header` is left empty**, so the question ships with a blank GEE
  > header and nothing says why. This was shipped once across lesson 6.5 and
  > had to be reverted.

  **Exception — a select-all (Checkbox) step** (Elite, 2.4.TB27, 2026-09-17).
  With several correct choices the student can submit any mix, so per-answer
  EEs are not written at all. The step carries **one General Error
  Explanation** addressing the common mistakes across the incorrect choices
  (Elite's list form: "It appears you made a mistake in one or more of the
  following areas:" + `<ol>`), and every answer's `explainError` is empty.
  The Solution then takes each choice in turn, says why it is or is not
  relevant, and concludes with the correct choices. Full rule and the GEE
  shape: `hawkes-qb-authoring/references/EE_GEE_SBS_RULES.md`, "Select-all step".

  A **free-response** GEE is the real EE — full header *and* a full body
  addressing the misconceptions. `validate_format_b.py` enforces both shapes
  off the step's `answerType` (and per sub-step for SBS).

- **The Solution ends with the answer, stated plainly** (SME, 2026-08-05). The
  last sentence states the answer, and its form follows the step type
  (SETTLED 2026-09-28, see the `solution-closer` note above): **multiple choice**
  ends `Therefore, the correct answer is: "..."` (colon after *is*, 2026-10-14) with the correct choice's text
  quoted exactly (the word *correct* is required; `Therefore, the answer is` was
  sent back, Elite 2026-09-24); **free response** names the quantity asked,
  `Therefore, the class width is 3.7.`, with its units and no quotation marks,
  never "the correct answer". A Solution that trails off after the working,
  or that buries the result mid-paragraph, gets sent back.
  **Do NOT bold it** — plain text inside the quotes. No rule calls for bolding
  the answer, and §8's no-unrequested-emphasis rule applies here like anywhere
  else.

### 2. Expression Builder — STRICT  (references/EXPRESSION_BUILDER_RULE.md)
- **Every number, percent, and equation** (stem, answers, tutor) is a top-level
  `expressions[]` entry referenced inline as `@Expression[N]`. No raw numeric
  HTML.
- **"Every number" includes bare INTEGERS and UNITS** (SME, 6.2.CQ3 and 6.2.CQ6,
  2026-08-14). A whole number typed into prose — `3 students`, `a sample of 40` —
  is the same defect as a typed decimal, and it is the one people talk
  themselves out of because it "looks fine". An abbreviated unit goes through the builder too,
  as `\unitapplication\unit{[unit]}`; a full name is plain text (§Units below). The only survivors are the documented exceptions: numbers drawn
  on an SVG figure (they cannot use the Builder, so they are MathML in a
  `<foreignObject>` instead, see the figure rules, 2026-12-03), citation labels, and codes and
  identifiers (ZIP codes, course numbers, jersey numbers; see Exceptions below).
- Variable columns hold **bare numbers only** (no `%`); add `%`, `=`, `( )` in
  the expression `value`.
- **The percent sign is `\percent`, never `\%`** (QB editors, 2026-08-05). `\%` is
  the LaTeX escape for a literal character; `\percent` is the Hawkes macro that
  marks it as a unit — the same reasoning as `\unit{$}\invistimes` for currency
  below. Write `\variable[VAR][C]\percent`, not `\variable[VAR][C]\%`. The
  `mathml` side is unchanged (`<mo>%</mo>`).
- Each entry: `id` (uuid4), `index` (= position = N), `value` (LaTeX, vars as
  `\variable[VAR][COL]`), `mathml` (vars as `@Variable.VAR[COL]` in `<mtext>`).
- **No HTML inside an expression — the sr-only twin is a PROSE pattern**
  (2026-09-04). §3's `<span aria-hidden="true">…</span><span class="sr-only">…</span>`
  belongs in field HTML. Put it inside an expression's `value` or `mathml` and
  two things go wrong at once: `<`, `>` and `"` break the LaTeX parse, so the
  formula ships as a red **"Math input error"**; and where it does parse, the
  `sr-only` half has no CSS to hide it inside `<math>` and prints **on top of**
  the visible text.

  ```
  ❌  \text{PERCENTILE.EXC}\left(\text{<span aria-hidden="true">A2:A53</span>
      <span class="sr-only">A2 to A53</span>},\variable[var][F]\right)
  ✅  \text{PERCENTILE.EXC}\left(\text{A2:A53},\variable[var][F]\right)
  ```

  > **The speech cost is accepted here.** The Builder says "A2 colon A53" and
  > §3's table wants "A2 to A53" — but the HTML twin needs the whole formula in
  > `<code>`, and these formulas carry a numeric column, so demoting them to
  > prose trips §2. The MIXED PIPELINE ruling already settled that direction:
  > demoting the arguments "is not an escape". Formula stays built; the twin is
  > for a formula with **no** variable in it.

  Six expressions shipped this way on 3.3.TB6, 3.3.TB8 and 3.3.TB5,7,9 — every
  Excel cell range in the chapter — and **every other expression check passed**,
  which is why `validate_format_b.py` now raises it as an ERROR.

  > **NARROWED 2026-09-23 (Elite, 3.3.TB8) — the accepted speech cost covers
  > ONLY a command that carries a variable column.** Elite re-tested the chapter
  > with a screen reader and rejected the reading outright: *"cell ranges such
  > as A1:A4 are not read as 'A1 to A4'"*. The reconciling rule is the last
  > sentence of the note above, which nobody had applied — *the twin is for a
  > formula with no variable in it* — and the Excel COUNT command is exactly
  > that formula.
  >
  > | the command | pipeline |
  > |---|---|
  > | no variable at all — `=SUBTOTAL(102,A2:A53)` | the WHOLE command leaves the Builder as `<code>` + an sr-only twin |
  > | a variable, no hostile glyph beside it — `SUM(C1 ≤ @var)`, `length(x[x ≤ @var])` | stays built; nothing to fix |
  > | a variable AND a hostile glyph — `=PERCENTILE.EXC(A2:A101,@var)` | **split AT the variable**: the static text on either side becomes an `aria-hidden` + `sr-only` pair, the variable stays built between them |
  >
  > **The split row was worked out on 3.3.TB6 and 3.3.TB5,7,9 (2026-09-23)** and
  > it is what makes the rule total — the first draft had only the two ends and
  > left every mixed command with no route. The split renders identically and
  > keeps §5a.3 (no per-iteration value in a twin: the value is the one thing
  > still built). TB6 had already been HALF-built this way — `expressions[21]`
  > held the arguments-only `\left(\text{A2:A53},\variable[var][D]\right)` and
  > was referenced nowhere. **An orphaned arguments-only expression is the
  > signature of this build stopping halfway**; grep for one before writing a new
  > command.
  >
  > **A twin wrapped AROUND built maths does not work, which is why the defect
  > survived a fix.** 3.3.TB8 already shipped
  > `<span aria-hidden="true">@Expression[8]</span><span class="sr-only">…A2 to
  > A53</span>` and Elite still heard the colon. `aria-hidden` on an ancestor
  > does not reliably silence rendered MathML — MathJax hangs its own speech
  > string on the expression (ACCESSIBILITY §0a) and that string is what the
  > reader speaks. **The range has to LEAVE the MathML; wrapping it is not a
  > fix.**
  >
  > MIXED PIPELINE is not tripped by this, because it counts formulas within
  > ONE card and the Excel card's only command is the one that moves. A card
  > holding two commands, one variable-bearing and one not, keeps both built —
  > the mixed-pipeline error outranks the range.
- **An expression may reference a VARIABLE and nothing else — never another
  expression** (QB, 2026-08-20). `@Expression[N]` resolves in field HTML only.
  Put one inside an expression's `value` or `mathml` and the save fails:

  > '@Expression[11]' is not a valid expression reference. Please reference an
  > expression by its numeric index, e.g. @Expression[0].

  The same defect wears two disguises and both shipped in Chapter 6: the literal
  token `\text{Expression}14` typed into the LaTeX (Elite's finding on 6.3.CQ3 —
  reported as "the word expression is used where the variable should be", which
  is a broken reference, not a wording choice), and a real-looking
  `@Expression[11]` passed in as an argument. Both mean *an expression tried to
  point at another expression*. Write the variable: `\variable[V][D]` /
  `@Variable.V[D]`, braced as `{\variable[V][D]}` when it can go negative.

  **Nothing in the repo catches this — only QB's save does.** The check is one
  line: flag any expression whose `value` or `mathml` contains `@Expression[`
  or `\text{Expression}`. Add it to `validate_format_b.py` before the next
  chapter.
- Center a standalone formula in `<div style="text-align:center">...</div>`.
  **This replaces `<p class="text-center">`** — the reviewer-corrected 3.1.CQ6
  converted every centered formula to the inline-style div, matching the inline
  `text-align:right` on the Copy Data block. To center a formula WITH its graph,
  wrap BOTH in one such div. (Older docs in `references/` still say
  `<p class="text-center">`; see the Aug 3 entry in `hawkes-qb-authoring/references/STANDARDS_LOG.md`.)
- **The dollar sign is `\unit{$}\invistimes`, never `\$`** (QB editors,
  2026-08-04). In an expression `value`, write a currency amount as
  `\unit{$}\invistimes` followed by the number — the `\unit{}` wrapper marks `$`
  as a unit rather than math, and `\invistimes` supplies an invisible-times so the
  symbol binds to the number without a rendered space or a spoken "times".
  `\$12{,}500` is wrong; `\unit{$}\invistimes 12{,}500` is right (an amount under 10,000 takes no comma: `\unit{$}\invistimes 1250`). Applies everywhere
  an amount appears — stem, answers, tutor, table cells — and to the FR
  `prefix`/`suffix` when the box is money.
- **A single-iteration question is NOT exempt** (QB editors, 2026-08-04). "There is
  only one iteration, so the numbers are static" is not a reason to type a number
  as text. **Every** numeric value and mathematical expression goes through the
  Expression Builder regardless of iteration count. Only **units and descriptive
  text** — `years`, `age`, `days`, `students`, column labels — stay as normal text.
  **This lands hardest in the tables** that are part of the question: a static
  one-iteration data-table is where raw numeric `<td>`s slip through. See §4.
- Exceptions: numbers drawn on an SVG figure (axis ticks; MathML in a `<foreignObject>`, not the Builder, 2026-12-03); citation labels;
  codes and identifiers.

  **Codes and identifiers stay plain text, like citation labels** (Hala 2026-12-21, BEG4 1.2 walk
  decision 46b). A number that names or labels something rather than measuring or counting it (a ZIP
  code, a course number, a jersey number, a room or ticket number, an area code: `ZIP code 35094`,
  `course 101`, `jersey 23`, `Room 412`, `Ticket #1023`, `area code 205`) is typed as text, so a screen
  reader reads it as a label and not as a quantity ("thirty-five thousand ninety-four"). It takes no
  thousands comma either (`35094`, never `35{,}094`). **Not a code:** a code legend written as an
  equation (`1 = very dissatisfied`, `1 = White, 2 = Black`) is still mathematics and is still built as
  an expression (1.2 walk item 45); so is any number the question computes with.

  **Where "citation label" stops and "data" starts** (2026-08-25, Chapter 6
  sweep). A source line usually contains both, and they go opposite ways:

  | in a `<small><em>Source: …` line | treatment | example |
  |---|---|---|
  | journal coordinates — year, volume, issue, page | **plain text** | `Medicina, 2024;60(3):436` |
  | a table or figure number | **plain text** | `Table 226.40` |
  | a quoted statistic the scenario uses | **Expression Builder** | `mean ≈ 10%`, `SD ≈ 16%`, `3462 g` |

  A reference string is not mathematics; building it makes a reader announce a
  bibliography as numbers. **The tell that settles an ambiguous case:** look at
  what sits beside it. In 6.5's RD1–RD3 the page number was already plain text
  while the year and volume carried hand-written MathML — so the MathML was
  accidental, not authored, and the whole coordinate went to plain text.

  This also fixes a second-order defect. Converting a citation number into an
  expression makes it visible to the "Header must carry ALL givens" check, which
  then fires on tutor headers that correctly omit the source line (§8: the source
  appears once, in the stem, never repeated in a tutor). Three such warnings
  appeared on 6.4.RD5/RD6 before the numbers went back to plain text.

### 3. Multi-step (multiStepMixed)
- `_writerMode: "multiStepMixed"`. Shared scenario + graph in top-level
  `questionHeader`. Each step keeps its own statement/answers/tutor +
  `step`/`totalSteps`.
- **Every step's tutor header STILL repeats "You were asked to ..." + the full
  shared scenario + graph.** The header does not exempt the steps.

### 4. Hawkes data-table  (REVISED — accessibility/QA review of 3.1.CQ6, Aug 2026)
Always `class="data-table"`, a NAME for the table, and `scope="col"` on each `<th>`
(thead/tbody; `scope="row"` on row-header `<th>`s). Attribute order: `class`,
`data-clipboard-source`, `aria-labelledby` (Copy Data table), `summary` (when a
summary is warranted). A table is a visual — it appears in the tutor Header like a graph.

**The name is a `<caption>`, EXCEPT on a Copy Data table** (author, 2026-11-12). Copy
Data copies the whole `<table>`, so a caption is pasted as the first line and R, SPSS,
JMP and Minitab read it as the column names. A Copy Data table takes its title from a
`<p id="qbx-<source>-title" style="text-align:center">` directly above it, and the
table points to it with `aria-labelledby="qbx-<source>-title"`. Both forms give the
table the same accessible name (tested in Learn: the accessibility tree names the
table with the title; the copied text starts at the column names). Accessibility and
Copy Data are BOTH honoured only in this form; do not put the caption back to satisfy
an older rule, and do not drop the `aria-labelledby`, which is what keeps the name. The
full Copy Data rule (columns, plain numbers, grouped minus, no hidden text in cells) is
further down this section.

- **NO fixed width — this reverses the old rule.** Do **not** put
  `style="width: 500px;"` (or a `width` attribute) on the `<table>`. Tables resize
  automatically to their content. Strip the width out of anything you copy from an
  older question.
- **`summary` only when it adds information beyond the `<caption>`.** A summary
  that repeats the caption is announced twice and tells the student nothing —
  **omit the attribute entirely** in that case. When kept, it carries what the
  caption does not: structure, units, how to read the table. **Confirmed
  2026-10-14 (author, after the Elite meeting): when the two repeat, the
  caption stays and the summary goes** — Elite's rule from 3.1.CQ6, CQ7 and
  TB26. Never drop the caption instead.
- **`<br />&nbsp;<br />` goes IN FRONT of a VARIABLE-INJECTED table** — the same
  spacer the `<div>` rule uses (§5b), for the same reason: `@Variable.VAR[K]` sits
  in the text flow, so a bare `<br /><br />` collapses and the statement runs into
  the table. Elite flagged the missing spacer on 2.1.TB27 and 2.1.TB30; 2.1.TB25
  already had it and passed, which is the reference form.

  ```
  ❌ …recorded in @Variable.VAR[C].<br /><br />@Variable.VAR[K]
  ✅ …recorded in @Variable.VAR[C].<br />&nbsp;<br />@Variable.VAR[K]
  ```

  Apply it in **every** field that restates the statement — the question
  statement, `questionTemplate`, and the hint / solution / GEE tutor headers — so
  the restatements stay byte-identical to the statement. Six places in a
  single-step question.

  > **SCOPE — a literal `<table>` is NOT covered** (narrowed 2026-09-10, and this
  > correction is the point of the entry). The first draft of this rule said the
  > spacer goes in front of *the table*, full stop. The 2.1 review does not support
  > that: Elite reviewed six questions and flagged spacing on the three that inject
  > the table through a variable — TB25, TB27, TB30 — while **2.1.RD1, RD2 and RD3
  > carry `<br /><br />` straight into a literal `<table>` and passed untouched**.
  > A literal `<table>` is a block element the renderer already gives margin to; an
  > inline variable reference is not. Measured across BEG4, the broad reading would
  > have swept 888 lead-ins in 140 files on an inference the review never made.
  >
  > So: variable-injected table → spacer required. Literal `<table>` in a field →
  > leave it as the author wrote it. **The exception is a file that contradicts
  > itself** — 3.1.CQ7 had `<br />\n&nbsp;\n` before its products table and a bare
  > `<br />` before its main data table, in the same solution. One file, one
  > convention: match the sibling that is already right.
  >
  > **Second instance, 2.3.RD1 (2026-09-11).** Its stem led into a literal
  > `<table>` with a single `<br />` while all three tutor fields used
  > `<br /><br />`; the stem was brought to the tutors' form, not given the
  > spacer. Worth knowing that the reasoning behind this scope note — a
  > block-level `<table>` already gets margin from the renderer — is an inference
  > about the renderer that nobody has measured on the portal. If Elite flags a
  > literal-table gap as too tight, that is evidence against this note, not a
  > one-off fix.
  >
  > **REVISED 2026-09-16 — Elite flagged exactly that, so the scope note above no
  > longer stands for a stem.** 2.4.RD1's stem ran `…shown below.<br />` straight
  > into a literal `<table>`, and the review said *"There should be sufficient
  > spacing between the Question Statement and the Table."* So in the **question
  > statement and its template**, a table that follows a sentence takes
  > `<br />&nbsp;<br />` whether it is literal or variable-injected. In a tutor
  > header the TRAP below still decides it: the spacer goes where a scenario
  > sentence sits between the opener and the table (2.4.RD1's headers are that
  > shape and took it too), never on the opener's own `<br /><br />`. 2.1.RD1–RD3
  > passing with `<br /><br />` is now read as that form being *enough*, not as
  > a single `<br />` being enough.
  > **TRAP — in a TUTOR field the break after the opener is NOT this spacer**
  > (2026-09-11). §1a's shape is `You were asked to …` + `<br /><br />` + the
  > setup. When the table follows the opener with no scenario sentence between
  > them, those two breaks are doing §1a's job, and replacing them with
  > `<br />&nbsp;<br />` blanks the header's blank line — `validate_format_b.py`
  > reports it as `tutor-shape-no-break`. Applied to 2.2.RD1 and caught on the
  > next run. The spacer belongs only where a scenario sentence sits between the
  > opener and the table (2.1.TB27 is the shape: opener, break, restated
  > scenario, `<br />&nbsp;<br />`, table).

- **Something always follows `</table>`** — the Copy Data `<div>` in the
  statement, or a single `<br />` when prose comes next. A table whose closing tag
  runs straight into text is the 2.1.RD3 Step 3 defect
  (`</table>A health agency wants…`).
- **"Copy Data" is RIGHT-aligned** — the button sits in a
  `<div style="text-align:right">` placed directly after `</table>`, followed by a
  `<br />`. (This replaces the old `</table><button …>&nbsp;` pattern; the `&nbsp;`
  is gone.)
- **Copy Data is only for DATA** (author, 2026-10-15). A stem table holding raw
  data that a student would paste into a tool for analysis carries
  `data-clipboard-source` and the Copy Data button. A table of **summary
  statistics** (for example n, x&#772; and s for each sample, as in the BEG3 9.2
  code-based clones), or a table laying out **solution steps**, is a **basic
  table**: `<table class="basic">` (the QB editor's basic table, not the Data
  Table), with a `<caption>` and `scope` as below, **no** `data-clipboard-source`
  and **no** button; a single `<br />` follows `</table>`.
  `validate_format_b.py` requires the button only on a stem table that carries
  `data-clipboard-source`.
- **SUPERSEDED 2026-11-12 (author, Copy Data rule below):** ~~A data LIST is a basic
  table with no headers (one row of `<td>` values, no `<caption>`, no `<th>`).~~ That
  shape pastes as one row with no name, which R, SPSS, JMP and Minitab cannot read. A data
  list is now ONE named column: a header row with the variable name, one value per row.
- **A Copy Data table must paste cleanly into R, Excel, JMP, SPSS and Minitab**
  (author, 2026-11-12: *"if the value of having the copy data functioning is more
  important then we can drop it"*). Copy Data copies the whole `<table>` as
  tab-separated text, so everything inside it is pasted. Measured in Learn and in each
  tool on 2026-11-12 (`QB-source/Claude outputs/CopyData_tool_tests_2026-11-12.md`,
  audit in `Claude outputs/copydata_audit/`). Inside a Copy Data table:
  1. **The title is NOT a `<caption>`.** It is `<p id="qbx-<source>-title"
     style="text-align:center">Title</p>` directly above the table, and the table carries
     `aria-labelledby="qbx-<source>-title"`. Tested: the title is not copied, and the
     accessibility tree still names the table with it. Tutor copies take the same form
     (§1a copy rule). `tools/copydata_title_out.py` converts a question. This overrules
     the `<caption>` requirement above for Copy Data tables only; a basic table keeps its
     caption.
  2. **One column per variable, one observation per row, a header row with the names.**
     Never variables in rows, never a grid of values, never one row with no header.
  3. **Plain numbers in the cells**: no thousands commas (an exception to the comma
     rule for numbers over 9,999, for these cells only), no `%` and no `$` in a cell; the
     unit goes in the column header: "Share of total electricity (%)", "Total gross ($)".
     `tools/copydata_plain_numbers.py`.
  4. **A negative number is the house minus GROUPED**: `<mrow><mo>&#x2212;</mo><mn>2.5</mn></mrow>`
     (or the braced Builder form). Tested: copies as "-2.5" and reads "negative 2.5". An
     ungrouped `<mo>&#x2212;</mo><mn>` copies as U+2212, which every tool but JMP reads as
     text; a hyphen inside `<mn>` reads "number minus 2 period 5".
  5. **No hidden screen-reader text in a cell** where a visible form can say it: a class
     range is written "50 to 54" in words, not "50&ndash;54" with an sr-only "to"
     (`tools/copydata_range_words.py`). Exception kept by the author: an acronym twin such
     as SQL / "S Q L" (Elite, 2.4.RD1).
  6. Summary statistics stay a basic table with no Copy Data (rule above).
  Student instructions per tool: R `read.delim(text = "...")`; SPSS Edit > Paste with
  Variable Names; JMP Edit > Paste With Column Names; Minitab paste into the C1 name cell;
  Rguroo pastes the names as a data row: delete row 1, then set each value column's Type to
  Numerical in Variable Properties (the column stays Nominal otherwise and no analysis lists
  it; Rguroo's guide: a column with any non-number is Nominal); Desmos: paste into an empty
  expression line (all-number columns only) and use y₁ in the inference list; Hawkes: paste
  the whole table into a Data box and choose the column in its Column menu. Every tech-block
  step that uses the table starts "Click **Copy Data** under the table in the question"
  (P2-A, Hala 2026-12-10; measured in `QB-source/Claude outputs/tech_block_alignment/copydata_P2A/`).
- **"Copy Data" NEVER appears in a tutor.** It belongs to the question statement /
  shared `questionHeader` only, where it already sits in the header the student
  sees. The tutor Header still repeats the `<table>` (§1) — repeat the table,
  **drop the button only**. **Keep `data-clipboard-source` on the tutor table** —
  verified against the reviewer-corrected 3.1.CQ6, whose hint, solution, and GEE
  tables all retain the attribute; only the `<button>` is gone.

```html
<!-- question statement / shared questionHeader: a Copy Data table (2026-11-12 form) -->
<p id="qbx-questionStatementTable1-title" style="text-align:center">Title</p>
<table class="data-table" data-clipboard-source="questionStatementTable1" aria-labelledby="qbx-questionStatementTable1-title" summary="<only if it adds something the title does not; otherwise omit>">
  <thead><tr><th scope="col">Hughes</th><th scope="col">Price ($)</th></tr></thead>
  <tbody><tr><td>@Expression[N]</td><td>@Expression[M]</td></tr></tbody>
</table>
<div style="text-align:right"><button class="btn btn-default" data-clipboard-target="questionStatementTable1" type="button">Copy Data</button></div>
<br />

<!-- tutor Header (GEE / Hint / Solution / SBS): SAME title and table, no button -->
<p id="qbx-questionStatementTable1-title" style="text-align:center">Title</p>
<table class="data-table" data-clipboard-source="questionStatementTable1" aria-labelledby="qbx-questionStatementTable1-title">
  ...
</table>

<!-- a table with NO Copy Data (summary statistics, solution steps): keeps its caption -->
<table class="basic">
  <caption>Title</caption>
  ...
</table>
```

The tutor copy repeats the title paragraph with the same id (the §1a copy rule); the
two ids name the same text, so either one gives the right name.

**QB table Style Classes (Hala 2026-12-05).** The QB editor's Insert Table dialog has a
Style Class list; each choice writes a class on `<table>`. Use the class that matches
the table, never `basic` for a table that has its own class. Class names were read from
Learn's stylesheet on 2026-12-05 (one class per menu entry; `magic-square` is in the CSS
but not in the menu):

| Style Class (menu) | `class=` | Use for |
|---|---|---|
| Anova | `anova` | ANOVA tables |
| Bank Statement | `bank-statement` | bank statements (finance titles) |
| Basic | `basic` | summary statistics, solution steps, any table with no class of its own |
| Borda | `borda-table` | Borda count (voting titles) |
| Checkbook Register | `checkbook-register` | checkbook registers |
| Data | `data-table` | raw data, with Copy Data (rules above) |
| Pairwise Comparison | `pairwise-comparison-table` | pairwise comparison (voting titles) |
| Stem and Leaf | `stem-and-leaf` | stem-and-leaf plots |
| Truth | `truth-table` | truth tables |
| Voting | `voting-table` | preference schedules |

**Stem-and-leaf plots** use `<table class="stem-and-leaf">`. Learn draws the vertical line
between the stem column and the leaves and the rule under the header row; the caption is
bold and keeps the plot's title and its key. Header row `<th scope="col">Stem</th><th
scope="col">Leaves</th>`, each stem a `<th scope="row">`, all leaves of a row in ONE cell.
- **Leaves are aligned LEFT, beside the stem line: `<td style="text-align:left">`** (book form; the
  row lengths show the shape). Learn's `stem-and-leaf` CSS centers every cell, so the style is needed
  (Hala 2026-12-05, 9.1.TB5 in Learn: "that is not how stem and leaf look like ... it should be
  aligned left").
- **A variable leaf cell holds the leaves with single spaces ("0 0 3 4 5") and its
  expression is `\variable[VAR][X]` with MathML `<mn>@Variable.VAR[X]</mn>`.** Never
  `<mtext>`, with or without `\text{…}`: Learn puts the cell's SetMathML in place of
  `<mtext>@Variable`, and the Writer/QB editor builds that SetMathML as digits joined by
  invisible times, so the row shows "00345" (BEG 4e 9.1.TB5, Learn walk 2026-12-05; a
  bulk SetMathML `<mn>00345</mn>` reads "three hundred forty-five"). `<mn>` shows the
  cell's text: tested in Learn's MathJax 4.1.0 on 2026-12-05, `<mn>0 0 0 0 1 2 2</mn>`
  draws spaced and reads "0 0 0 0 1 2 2"; `<mn>` shows cell text as typed (memory
  braced-comma-mtext).
- After upload, check one version in Learn: leaves spaced, line beside the stems.

**Baked variable-column tables need TWO columns.** When the table is baked into a
variable column and injected with `@Variable.VAR[X]`, one injected string cannot
serve both places — the stem needs the button, the tutor header must not have it.
Bake **two columns**: `[X]` = table + `data-clipboard-source` + the right-aligned
Copy Data `<div>` + its `<br />` (stem / `questionHeader` only), `[Y]` = the same
table with none of that (every tutor field). The validator cannot catch this one — a variable cell
is not labeled as a tutor field — so check it by eye.

> **The inline `style="text-align:right"` is deliberate here.** §4b discourages
> inline CSS, but this is the exact markup on the reviewer-corrected 3.1.CQ6 and it
> sidesteps the Bootstrap 4→5 rename (`text-right` → `text-end`) that would
> otherwise break a class-based version mid-migration. Use the inline style; do
> not "improve" it to a utility class.

**Table numbers go through the Expression Builder too** — a data-table is NOT
exempt from the strict rule (only SVG-baked numbers and citation labels are), and
**a single-iteration question is not exempt either** (§2). In a baked
variable-column table each numeric `<td>` holds the expression MathML:
`<td><math xmlns="http://www.w3.org/1998/Math/MathML"><mn>975,000</mn></math></td>`.
Text cells (addresses, labels, units) stay plain. Recurring review finding: the
tables are the last place raw numbers survive — sweep every `<td>` before delivery.

> **This is a DATA table rule. A LOOKUP table is the opposite** (scope resolved
> 2026-09-03). A table the student reads a published constant *from* — standard
> normal, t, chi-square, a Table F Poisson excerpt — keeps its cells as **plain
> text**, because MathJax hangs its own speech string on the cell as an
> `aria-label` on `role="img"` and it is announced "number 0 period 2 6 7 8".
> That is `ACCESSIBILITY_MARKUP_STANDARDS.md` §0a, which is BINDING and measured
> on a live page. An excerpt counts: five rows of Table F is still a lookup
> table. Do not sweep `<td>`s in one.

**`<var>` applies inside the table code too** (QB editors, 2026-08-04). A
single-character variable in a `<caption>`, a `<th>`, or a `<td>` is
`<var>n</var>` / `<var>x</var>` — **not** `<em>n</em>`. There is no table
exception to the `<var>` rule; `<em>` inside table markup is a defect to fix, not
a house pattern. Full rule and its boundaries:
`references/ACCESSIBILITY_MARKUP_STANDARDS.md` §3.

**Check the `summary` against the `<caption>` on every table.** The recurring
defect is a `summary` that restates the caption — a screen reader then announces
the same sentence twice. When the summary adds nothing, **delete the attribute**;
the `<caption>` stays. (This is the §4 rule above, called out again because it is
the most-flagged table finding.)

The Solution/Hint technology sentence is "**You may** also use technology…"
(not "You can also use…").

**Linked in the Hint, plain in the Solution** (QB editors, 2026-08-04). A question
with a tech block carries the same sentence in both fields, with different markup:

- **Hint** — the sentence **with the link** on the word `technology`.
- **Solution** — the same sentence as **plain text, no link**, sitting directly
  **above the tech block**. The instructions are already in the widget below it;
  a link there would send the student away from them.

**Answer feedback carries no link either** (ruling, 2026-11-06): a reviewer
request to link "technology" in an error explanation is not adopted; see the
5.2 findings of 2026-11-06.

**The technology link opens in a new tab.** Every link to the Technology
Instructions table carries `target="_blank"` (add `rel="noopener"`) — without it
the student loses their place in the question. (SME fix, Aug 2026.)

```html
<!-- Hint -->
<p>You may also use <a href="https://www2.hawkeslearning.com/Statistics/technology-table.html?view=topic&amp;topic=One%20Variable" target="_blank" rel="noopener">technology</a>.</p>

<!-- Solution, immediately before the 9-tool widget -->
<p>You may also use technology.</p>
```

The `topic=` value is the **old topic label** from `MAP` in
`beg-evaluation/stat-tools/Function_Finder_Link_Map.html` (the source of truth);
hierarchical topics encode `>` as `%3E`. Full rule:
`hawkes-qb-method-blocks` SKILL.md.

**Roman numerals in DATA, not just prose.** A course or product name ending in a
Roman numeral — "Physics I", "Calculus II" — is read by NVDA as the letter. Use the
Arabic form ("Physics 1") in variable columns and scenario text, or label it. This
bites hardest in variable sets, where it is easy to miss. (3.1.CQ6/CQ7, Aug 2026.)

### 4b. Inline CSS & reveals — engineering ruling, 2026-07-27  (`hawkes-qb-method-blocks/references/CSS_POLICY.md`)

Inline CSS in question content is **not an engineering-supported path**. It
renders, but QC and upkeep are ours: a platform change that breaks custom styling
is a **content** fix, not an engineering bug. Pass-through is CKEditor config in
the editor, **not a server-side guarantee**, and global CSS is mid Bootstrap
4 → 5 migration.

- **THE HARD RULE — CSS may enhance content, never gate it.** The default
  no-interaction state must show everything a student needs to answer.
- **A data-table or SVG figure in a stem is NEVER behind a reveal.** This is where
  it bites §4 and §7 directly: a table the student needs to compute from must
  render by default. (`BEG_4e_3_2_RD1_v1` hid both temperature tables behind
  click-to-expand while asking which city was more *consistent* — now fixed.)
- Interactive markup belongs in `solution` / `stepByStep` / `hint` /
  `explainError` only — never `questionStatement`, `questionHeader`,
  `steps[].questionStatement`, `questionTemplate` or answer text. Watch the
  variable channel (`@Variable.var[X]` can smuggle a `<style>` block into a stem)
  and the mirror fields (`questionHeader` / `questionTemplate` duplicate the stem).
- **Class naming:** every class `qbx-` prefixed and scoped to a container div.
  Never reuse `card`, `btn`, `badge`, `collapse`, `fade`, `show`, `active`,
  `hidden`, `d-none` or names derived from them. No bare tag selectors, no `*` /
  `:root` / `:has()`, prefix `@keyframes`, no `@import` / external `url()`, avoid
  `!important`, never style `qml_*` or `hotword`. Platform classes (`btn`,
  `btn-default`, `data-table`, `qml_*`) stay untouched.
- **`<details>` / `<summary>`: tutor fields only, never a stem.** They render
  fine for students (verified 2026-07-27, `BEG 3e 3.2.PCN2`); what they do not
  survive is Word export, and they print closed.
- **SVG bell curves (§7):** Word export flattens inline SVG to a static image, so
  keep fills/strokes as **presentation attributes on the elements**, not in a
  `<style>` block. Generic `.st0`…`.stNN` Illustrator classes are banned — they
  collide and their fills vanish if flattening fails.
- **Test scope follows the field.** Print and Word export cover **student-facing
  content only** — tutor fields (`solution`, `stepByStep`, `hint`, `explainError`)
  do **not** print and do **not** export. **Stem CSS → four places** (student view,
  paper-test print preview, **Word export**, styles disabled): `@media print`
  rescues paper printing and does **nothing** for Word, which drops CSS entirely
  and can render the `<style>` block as visible text. **Tutor CSS → two places**
  (student view, styles disabled); its risks are on-screen collision and possible
  future server-side sanitization, not print.

### 4c. Accessible markup — screen-reader rules  (references/ACCESSIBILITY_MARKUP_STANDARDS.md)
Governed by the official **"Question Builder Accessibility Support"** document
(Hawkes accessibility team, archived at `_a11y_official/`), as of 2026-08-13.
Full detail, symbol lookup table, and the pre-delivery greps live in
`references/ACCESSIBILITY_MARKUP_STANDARDS.md` §0. The short form:

- **One pattern for everything except SVG:**
  `<span aria-hidden="true">[visual]</span><span class="sr-only">[spoken]</span>`.
  Superscripts, subscripts, Roman numerals, en-dashes, abbreviations, formulas —
  all the same shape. **`aria-label` is retired for content markup** (it announces
  as a picture, truncates, and is the only category that would differ). It stays
  legitimate on buttons and links.
- **Formulas and commands get a spoken twin.** NVDA reads glyphs literally —
  `x` with a bar becomes "x", `*` becomes "star", `A1:A4` becomes "A1 colon A4",
  `/` becomes "slash", parentheses vanish. Pair the whole string:
  `<span aria-hidden="true"><code>=AVERAGE(A1:A4)</code></span><span class="sr-only">equals AVERAGE, open parenthesis, A1 to A4, close parenthesis</span>`.
  In prose, just write the words ("divided by", "times", "x bar").
  - **"Formulas" here means technology formulas and commands, never maths.** A
    maths formula (a variable and an operator, such as (O &minus; E)<sup>2</sup>/E
    or P(X = x)) is an Expression Builder expression wherever it appears: prose, an
    answer choice, and a **table header** (an @Expression in a `<th>` renders,
    for example "Predicted @Expression[25] of Sales"). Its HTML twin is an ERROR
    (`validate_format_b.py`: `formula typed as HTML`; TH8 10.6, 2026-11-09). The
    twin stays right for one sub/superscript or x-bar, a `<code>` command, a Roman
    numeral, a book lookup-table excerpt and text the student types into a tool.
  - **The spoken half says EVERY symbol the visible half shows, empty
    parentheses included** (Elite, 3.2.RD1, 2026-09-29). `stdev()` twinned as
    "S T dev" was reported: *"the parentheses in these expressions are not being
    read."* It is "S T dev, open parenthesis, close parenthesis". A hand-typed
    twin is where this goes wrong; `validate_format_b.py` warns
    (`drops the parentheses`).
  - **No one-letter list names in technology steps** (Elite, 3.2.RD1,
    2026-09-29). `a <- c( … )` and `sd(a)` were reported: *"the letters 'a' and
    'b' are not being heard clearly."* Name the list for what it holds:
    `denver <- c( … )`, `sd(denver)`. `x` and `y` pass (Elite's own 3.2.CQ1 uses
    `x`), and no other letter has been ruled on, so the check fires on `a` and
    `b` only and existing cards are not swept. Use a descriptive name in new work.
- **Roman numerals are spoken as number words, paired with what they qualify** —
  `<span aria-hidden="true">Type I Error</span><span class="sr-only">Type one Error</span>`.
  Not "Roman numeral one". `<ol type="I">` is not a substitute.
- **Superscripts and subscripts get the same twin** —
  `<span aria-hidden="true">4<sup>th</sup></span><span class="sr-only">fourth</span>`,
  `<span aria-hidden="true"><var>n</var><sub>1</sub></span><span class="sr-only">n subscript 1</span>`.
- **En-dash ranges and abbreviations too** — `&ndash;` → "to" (else it reads as
  "minus"); `Mon` → "Monday".
- **Check `.sr-only` renders hidden** on any new surface before building at
  volume — if the platform CSS lacks the class the spoken text shows on screen.
- **Lists are `<ol><li>` / `<ul><li>`.** Never `&bull;`, a bullet glyph, or
  `<br />`-separated pseudo-bullets.
  - **Which one is decided by ORDER (Elite, 2.2.RD2 hint, 2026-09-29).** Items
    with no sequence (definitions, a set of options, a list of causes) are
    `<ul>`; items that are a sequence (technology steps, the steps of a method)
    are `<ol>`. Elite: *"The content consists of definitions and does not follow
    a specific sequence or order. Therefore, use an unordered list (`<ul>`)."*
  - **Overruled for one field: the GEE list stays `<ol>`** (§5f, Elite 2.1.RD2,
    2026-09-24). Its points have no order either, but Elite's own standard numbers
    them, and that ruling wins inside a General Error Explanation. Everywhere else
    the order test decides.
  - The punctuation rule (§5a.4: semicolons, final period) applies to both kinds.
- **Single-character variables go in `<var>`** — `<var>n</var>`, `<var>x</var>`.
  **Never `<em>`**, and there is no table exception. Multi-character function
  names are `<code>`, not `<var>`; numbers still go through the Expression
  Builder (§2), not `<var>`.
  - **EXTENDED 2026-09-23 (Elite, 3.3.TB8): a letter naming part of a TOOL's own
    surface counts too** — a spreadsheet column (`column <var>A</var>`), a
    dialog's role box (`<var>Y</var>, Columns` in JMP). The rule had only ever
    been written about statistics variables, so the Technology Instructions
    cards across the bank carry untagged letters. **A tool's NAME is not one of
    these**: the `R` in "R returns 79 values" is the software, and tagging it
    sets a product name in italic. Elite listed it with the other two, so it is
    tagged on 3.3.TB8 pending a ruling — do not sweep that half.
- **Plain-text symbols are single characters too** — `<var>&lambda;</var>`,
  `<var>&mu;</var>`, `<var>&sigma;</var>` when the symbol is narrative prose.
  A symbol carrying a value still goes through the Expression Builder. §3a.
  **Which symbols may be text** (author, 2026-10-14, after the Elite
  meeting): a Greek letter or symbol that has a keyboard code (an HTML
  entity such as `&mu;`, `&sigma;`, `&lambda;`, `&rho;`) is written as text in
  `<var>`; one with no code, such as x&#772; (x-bar) or p&#770; (p-hat), goes
  in the Expression Builder. This OVERRULES Elite's broader 6.3.TB5 note
  that every symbol goes through the Builder. Inside an equation the symbol
  goes with the equation, as one expression.
- **Run-together function names must be spoken in full** — a screen reader
  announces `poissoncdf` as "Poisson" and drops the `cdf`. Route the command
  through the Expression Builder, whose speech string is generated rather than
  hand-typed. An `aria-label` is stored but is retired (§0); if the command must
  stay verbatim outside the builder, use the sr-only twin. §3b.
- **Answer text boxes are sized to the expected answer** — set
  `metadata.TextBoxSize` to `Small` / `Medium` / `Large` (per step, not per box);
  **never leave it on `Auto`**. `Small` = a short numeric answer.
- **A highlighted lookup cell is announced in words** — the teal row/column and
  yellow intersection of a standard normal or cumulative binomial table are
  *colour only*, and colour has no accessible name, so a screen-reader student
  gets an undifferentiated grid with nothing marking the cell that was looked
  up. State the row, the column, and the value **in the `<caption>`, appended
  after the sentence describing the table's structure — never as a `<thead>`
  row and never after `</table>`** (Elite, 2026-08-30: *"we can
  include it in the table caption itself"* — answering the Row 1 note and
  REVERSING their 2026-08-25 "not in the caption itself". Their 2026-08-26
  ordering still stands: *"Table information; Table caption; Highlighted values or
  rows; All values in the table. The highlighted values should not be mentioned
  in the table caption or at the bottom of the table."*). The `<caption>` carries
  the table's own information. Use a `<td colspan="N">`, not a `<th>` — it heads
  nothing — carrying the sr-only style itself, so the row has no visible height
  and `tbody tr:nth-child(k)` highlight rules are untouched. This sentence has
  moved **five** times — the full history, and the reading that reconciles all
  five Elite notes, is in ACCESSIBILITY §4a. **Do not move it again without
  moving it in all five places** (that file, this bullet, `a11y_table.py`,
  `validate_format_b.py`, `RULES.json` via `rule_registry.py`).

  > **Open, 2026-08-30 (Elite, 6.4.CQ4).** The `<thead>` row satisfies the stated
  > order but a screen reader announces it **as Row 1**, so the highlight is
  > heard as table row data and the real header row becomes Row 2. Elite's order
  > is unchanged; the mechanism is what is in question. Candidate fix —
  > `aria-describedby` on the `<table>` pointing at an sr-only div after
  > `</table>`, which is announced on entering the table (after the name, before
  > the first row) without being a row. **Not adopted** until NVDA confirms it
  > voices in browse mode; table description support is thinner than for images.
  > **CLOSED 2026-08-30 — the `<thead>` row stands; there is no alternative.**
  > `aria-describedby` on the `<table>` was built and tested with real NVDA: it
  > is read **after the entire grid**, which is "the bottom of the table", the
  > position Elite excluded. `<table>` accepts only
  > `caption`/`colgroup`/`thead`/`tbody`, so a leading `<thead>` row is the only
  > legal home. In continuous reading the order Elite asked for is already
  > delivered; their "announced as Row 1" note comes from table-navigation mode.
  > Do not retry this. ACCESSIBILITY §0a.

- **NEVER put `<math>` in a lookup-table cell or a highlight announcement**
  (BINDING, 2026-08-30). MathJax generates its own speech string and attaches it
  as `aria-label` on `role="img"` — the shape §0 retired — so `<mn>&#8722;2.5</mn>`
  is announced *"number minus 2 period 5"*. Captured from the live DOM on
  6.4.CQ4; the `<mn>`, the `<mo>&#x2212;</mo><mn>` lift, and braces were all
  tried and all speak "minus … period". A negative row label is the §0 twin:
  `<span aria-hidden="true">&#8722;3.4</span><span class="sr-only">negative 3.4</span>`.
  A bare `&#8722;` in plain text is **silent** at NVDA's default punctuation
  level, so the spoken half is not optional. The announcement is plain prose —
  plain digits, `&#8722;` for the sign, no `<math>`. Full mechanism and the
  evidence: ACCESSIBILITY §0a.
- **The z-table `<caption>` carries STRUCTURE, never the visible title again.**
  The `.ztcap` title sits outside the scroll box and the `<caption>` inside it,
  so a duplicate is announced twice. Use *"Rows are the `<var>z</var>`-score to
  one decimal place, columns are the hundredths digit, and each cell is the
  cumulative area to the left of that `<var>z</var>`-score."* (Elite's own
  2026-08-25 proposal; implemented and NVDA-verified 2026-08-30.)
- **Verify with real NVDA — a browser extension is not a screen reader.** An
  "NVDA WEB READER" extension does not honour `aria-hidden`, so it reads both
  halves of every twin and reports correct markup as broken. NVDA runs portable
  (installer → *Create portable copy*, no admin). For wiring only, DevTools →
  Accessibility → **Name** is the zero-install check and outranks any extension.
  `hawkes-qb-method-blocks`' `table_highlight()` emits it automatically
  (`scripts/a11y_table.py`). **Real text hidden by an inline `style`, not
  `aria-*`** — QB stores `role`/`aria-*` fine (verified 2026-08-12), but Elite
  tested 5.2.CQ9 *with* 24 aria-labels and still reported the value not announcing
  as highlighted (2026-08-06); real text is what they approved (2026-08-09).
  The `<mark>` half of that approval was **withdrawn 2026-08-14** — a row already
  painted yellow does not take a second, invisible highlight, and in an
  all-highlighted table it announced "highlighted" once per cell while
  distinguishing nothing. Real text stays; `<mark>` goes. Details: §4a.
- **When every row is highlighted, say it once.** `All of the values in the table
  above are highlighted, and all of them are used in the calculation.` — not a
  value-by-value list (SME, 5.3.TB11-12/13-14/15-16, 2026-08-14). Name the column
  when only that column is painted. `all_highlighted_note()` emits it.
- **Introduce a table before anything it contains is announced.** The order is
  fixed and Elite stated it as a list on 2026-08-26: (1) **table information** —
  the visible `.ztcap` sentence that introduces the table and says what it is
  for, (2) **table caption** — the `<caption>`, carrying the table's own
  information, (3) **highlighted values or rows** — one sentence, appended at the
  END of the `<caption>` after that information (**settled 2026-11-09**: Elite,
  2026-08-30/31, *"we can include it in the table caption itself"*; every
  Chapter 6 table follows it and Elite's later notes accept it. The older
  "leading sr-only `<thead>` row" form is retired), (4) **all values in the table**. A value
  announced ahead of the table lands on a listener who has no idea what table it
  belongs to; a value announced after the grid is "the bottom of the table",
  which Elite excludes by name. Nothing about the highlight follows `</table>` —
  only the `<style>` column that paints it. Applies to the Solution and to every
  tutor Step-By-Step. (SME, 6.2.CQ2, 2026-08-14; caption exclusion, 6.3.CQ6/CQ7,
  2026-08-25; the ordered list and the `<thead>` row, 6.3.RD1, 2026-08-26.)
- **A number in an expression must reach the reader as `<mn>`, and its sign as
  a real MINUS SIGN.** Two separate faults, and fixing only the first is why
  this came back twice.

  1. **`<mtext>` spells the token out.** `<mtext>` is a *text* token, so
     `-1.45` is read **"minus 1 period 45"** and `0.0465` is read
     "0 period 0465" — the negatives are just where someone noticed. Numeric
     variable placeholders emit `<mn>@Variable.var[X]</mn>`, never
     `<mtext>@Variable.var[X]</mtext>` and never
     `<mstyle data-latex="\mbox{…}"><mtext>…</mtext></mstyle>`. The word
     "period" for the decimal point is the tell. (SME, 6.2.CQ2, 2026-08-14;
     432 placeholders across Chapter 6 fixed 2026-08-17.)
  2. **An ASCII hyphen inside `<mn>` is still not a numeric literal.**
     `<mn>-1.45</mn>` can fall back to character-by-character for the same
     reason `<mtext>` does. Either store the sign as **U+2212 MINUS SIGN**, or —
     when the column is negative in *every* iteration — lift it out into its own
     `<mo>&#x2212;</mo>` against an absolute-value column:

     ```
     value : -\variable[var][ABS]
     mathml: <mo>&#x2212;</mo><mn>@Variable.var[ABS]</mn>
     ```

     **CORRECTED AGAIN 2026-08-31 — read this before the note below it.**
     The braces settle it, and the shape QB itself generates is the target:

     ```
     value : z={-\variable[V][V]}
     mathml: <mrow data-mjx-texclass="ORD" data-latex="{-{\mbox{@Variable.V[V]}}}">
               <mo data-latex="-">&#x2212;</mo>
               <mrow data-mjx-texclass="ORD" data-latex="{\mbox{@Variable.V[V]}}">
                 <mstyle data-latex="\mbox{@Variable.V[V]}">
                   <mtext>@Variable.V[V]</mtext></mstyle></mrow></mrow>
     ```

     Tested on the student page with real NVDA (author, 2026-08-31): it reads
     **"negative one point five five"**, and — unlike the hand-written
     `<mo>&#x2212;</mo><mn>…</mn>` form — it is NOT announced as
     *"clickable math"*. MathJax offers exploration when an expression has
     internal structure; two sibling tokens are structure, one braced ORD group
     is not.

     **So `<mtext>` is not the enemy; an UNBRACED value was.** That reconciles
     the schema line (which has always said variables go in `<mtext>`) with the
     2026-08-14 finding, and it means the `<mn>` rule below was a workaround for
     the pre-brace state rather than a standing requirement.

     **Get the shape by retyping, not by reconstructing it.** Open the
     expression in the Builder, click OK, save, scrape — QB writes the MathML
     and you copy it. Nine bare `z = −value` expressions across Chapter 6 were
     normalised that way on 2026-08-31; the result is byte-identical to QB's own
     output. Longer formulas keep the hand-written form and stay explorable,
     which is correct — a student *should* be able to arrow through a formula.

     ---

     *Superseded note, 2026-08-30 (Elite, 6.4.CQ5), kept for the reasoning:* 6.4.CQ5 was already in the "correct" state — U+2212
     stored, `<mn>` not `<mtext>`, both references braced per the 2026-08-26
     rule — and Elite still reported *"negative values are being read as
     'minus 1 period 5 5' instead of 'negative 1 point 55'… wherever negative
     numbers appear across the Tutor Screens."* MathJax generates the speech
     (§0a) and does not treat a sign **inside** a number token as negative; it
     spells the token out. Lifted into its own `<mo>`, the same engine reads a
     unary minus as "negative".

     **So: any column that is negative in every iteration takes the lift.**
     Braced as `{-\variable[VAR][ABS]}`, with
     `<mo>&#x2212;</mo><mn>@Variable.VAR[ABS]</mn>` in the `mathml`. The old
     claim that "the other 20 Chapter 6 files use U+2212 — deliberately" is
     withdrawn; those are unfixed, not a considered choice.

     **A MIXED-SIGN column takes a SIGN COLUMN** (Elite, 6.2.CQ4, 2026-11-12:
     "minus 0 point 50"). Add a magnitude column M and a sign column S that
     holds U+2212 for the negative versions and is EMPTY for the others, then
     write the token as
     `value  z={\variable[V][S]\variable[V][M]}`
     `mathml <mi>z</mi><mo>=</mo><mrow><mo>@Variable.V[S]</mo><mn>@Variable.V[M]</mn></mrow>`
     — the same inside a longer expression (`\approx{...}`, `pnorm({...})`,
     Rguroo's `lower={...}` with `1E99`). MathJax 3.2.2 speech, checked
     2026-11-12: "z equals negative 0.50" and "z equals 1.40" — the empty `<mo>`
     is silent. Empty set cells already ship in live Chapter 10 questions.
     **Still to confirm with NVDA in QB** (6.2.CQ4/CQ5 went back to Elite
     2026-11-12); if Elite reports it, this paragraph is wrong. Applied across
     Chapter 6 the same day (`fix_ch6_sweep_2026-11-12.py` in QB-source). Never
     re-sign a graded value — the rule below still applies. `MIXED_SIGN` in the
     validator flags a mixed-sign column shown in an `<mn>`/`<mtext>` token.

  3. **An unbraced negative in the LaTeX `value` is a third fault.** (Elite,
     6.3.RD1, 2026-08-26.) Wrap the whole negative number, sign included, in
     curly braces: `{-1.45}`, `{\variable[V][D]}`, `{-1\text{E}99}`,
     `{-\infty}`, and `{-\variable[var][ABS]}` for the lift form above. Bare, the
     leading `-` is parsed as a *binary* operator and spoken as "minus" attached
     to nothing; braced, it is one ordinary token and reads "negative 1.45". A
     genuine subtraction stays bare — in
     `z=\dfrac{{\variable[V][C]}-\variable[V][A]}{\variable[V][B]}` only `V[C]`
     is braced. Elite found this in the **technology instructions across all
     nine tools**, so fix every card, not just the reported one. Full rule and
     worked cases: `references/EXPRESSION_BUILDER_RULE.md`.

  **Never re-sign a graded value.** Before changing any stored value, check the
  column is not referenced from an `answers` subtree (`answers[].value`,
  `textBoxes[].value`, at any depth, including `stepByStep`). Display and
  grading share the same variable column, and the grader is not the place to
  find out that U+2212 does not compare equal to `-`.

  Check every iteration, not just the first: a column is often negative in only
  some of them.
- The table rules (no fixed width, caption/summary distinct, right-aligned
  Copy Data, no Copy Data in tutors) are in §4 above.

### A warning that never blocks anything is a log line, not a rule

The `<var>`/`<em>` and div-spacing rules had been documented and checked for
months, as WARNINGS — and came back from the reviewer as "Fixed by Elite" on
6.2.CQ3, CQ5 **and** CQ6, the same three items three times. Nothing failed, so
nothing changed. Escalating them to ERROR was not the answer either: 30 of the
54 files in Chapter 6 would have failed the gate on day one, and a gate that
fails everything gets switched off.

**The ratchet** (`scripts/ratchet.py`, baseline in
`QB-source/tools/house_rules_baseline.json`):

- a file may never exceed **its own** recorded warning count → regressions fail
- a file **not** in the baseline must be clean → new questions comply from day one
- counts that drop are banked on `--update` → debt only ever shrinks
- a file with **validator ERRORS never passes**, baseline or not

> ### The ratchet was written and then never armed (found 2026-09-04)
>
> The paragraph above said "is what made them stick" for two weeks. It had not.
> **`house_rules_baseline.json` did not exist**, and neither did the script's own
> `DEFAULT_BASELINE` — so every run banked nothing, blocked nothing, and the
> section describing the mechanism read as though it were live. `.github/
> workflows/rule-coverage.yml` ratchets the *registry* (no rule may get weaker)
> and gave the impression the content was gated too; it is a different repo and
> never touched a question file.
>
> That is the whole reason Chapter 3 shipped a repeated ask in 27 files, 207
> hand-written `<math>` blocks, and six expressions carrying raw HTML. **Every
> defect found in that review was in the warn-only or no-check bucket.** Nothing
> that could fail a build failed. 36 of the 63 tracked rules still cannot fail
> one — `rule_registry.py` prints the split.
>
> **Armed 2026-09-04.** Bank a chapter, then check it:
>
> ```
> B="QB-source/tools/house_rules_baseline.json"
> ratchet.py --root "QB-source/BEG4/json writer/Chapter 3" --baseline "$B" --update
> ratchet.py --root "QB-source/BEG4/json writer/Chapter 3" --baseline "$B"
> ```
>
> Run the second form before delivering any question. ~4.5s per chapter; the
> whole bank in one pass exceeds two minutes, which is why the unit is a chapter.
>
> **Green today: Chapters 2 and 3.** A regression in either now exits 1 — verified
> by injecting `</ul><br /><br />` into 3.2.CQ7 and watching it fail, and by
> dropping in a new file and watching "NEW FILES must be clean" catch it. The
> rest of the bank still carries **hard errors** (Ch 1: 50 files, Ch 12: 28,
> Ch 9: 20, Ch 8: 12, Ch 7 and Projects: 6 each), so those chapters cannot be
> gated until the errors are cleared. Bank each chapter as it is swept.
>
> The baseline lives in **QB-source**, not here: it describes that repo's
> content, so it has to version with it.

### State of the bank, measured 2026-08-26

Two full-bank counts, so a future session knows what "clean" currently means and
does not mistake a swept chapter for the norm. Both track the same thing — which
chapters have had a sweep — which is the useful signal in them.

| chapter | files | with validator errors | `<mtext>` share of variable placeholders |
|---|---|---|---|
| 2 | 18 | 0 | 18% |
| 6 | 54 | 0 | 7% |
| 4 | 70 | 7 | 52% |
| 11 | 37 | 13 | 2% |
| 12 | 35 | 28 | 1% |
| 3 | 38 | 35 | 52% |
| 10 | 48 | 41 | 100% |
| 5 | 48 | 42 | 99% |
| 1 | 53 | 50 | 49% |
| 7 / 8 / 9 | 38 | 38 (all) | 100% |

439 files, 185 clean. Chapters 2 and 6 are the only swept ones; 7, 8 and 9 have
zero `<mn>` placeholders anywhere, meaning they predate the rule entirely. The
ratchet holds this line — the debt is tracked, not unknown — but **do not read a
0-error chapter as evidence the bank is healthy.**

Caveat on the `<mtext>` column: `<mtext>` is *correct* for a variable column
holding a word or label, so those shares are upper bounds on the defect, not the
defect itself. Only numeric columns owe `<mn>`.

**Fixed bank-wide on 2026-08-26:** all 67 `\dfrac` / `\frac` expressions that
were missing `<mstyle displaystyle="true">` (25 files) — see the
`displaystyle` section of `references/EXPRESSION_BUILDER_RULE.md`. That count is
now zero and should stay there.

Existing debt blocks nobody; new debt cannot be created. Installed as a
pre-commit hook via `QB-source/tools/check_house_rules.sh`.

**Run the ratchet after EVERY lesson, not once at the end.** On 2026-08-25 a
chapter-wide pass was reported lesson by lesson as each finished, and only hit
the ratchet at the commit. Seven files had regressed — one decision made while
fixing 6.3 and carried through 6.4 and 6.5 — so the fix touched twenty files the
author had *already uploaded to QB* on the strength of "6.3 is done". The rework
was not the repo edit, it was the twenty re-uploads. A lesson is not done until
`ratchet.py` says so:

```bash
python3 "$SKILLS/ratchet.py" --root "QB-source/BEG4/json writer/Chapter N" \
        --baseline QB-source/tools/house_rules_baseline.json
```

**Run the auto-fixers BEFORE banking a baseline**, or you freeze in work a
script does in a second. On Chapter 6: `remediate_house_rules.py --apply` took
bare-`<var>` from **87 → 8** and "for the following" from **24 → 0**;
`fix_div_spacing.py --apply` then took div-spacing from **134 → 37**. Total
**285 → 84** warnings, still 0 errors, all 54 files parsing.

**Before "fix N warnings", check the warning isn't lying.** The div-spacing
check counted *every* `<div>`, so it reported "35 of 35" on a field with one
real defect and thirty-four widget internals — the scrollable z-table is
`<div class="zthl"><div class="ztwrap">…`, and nothing should precede those.
Across Chapter 6 that was 744 openings of which **605 were nested**: a check
roughly 80% false positive. That is the second reason this rule went
unactioned for months, and it is worse than the first — a check that cries wolf
teaches people to skim the whole list, so the *true* findings get skimmed too.
Counting top-level divs only turned "35 of 35" into "2 of 2".

Fixing the *check* also made the fixer safe to write. At depth 0 the preceding
text is unambiguous in 76 of 96 cases (plain text, or a single `<br />`);
`fix_div_spacing.py` repairs exactly those and **skips the 20 preceded by two
`<br />`** — that pair is either a paragraph break or the Header/Body divider,
which is precisely what broke CQ7 and CQ9 the last time someone automated this.
Never guess between them.

`scripts/validate_format_b.py` **enforces** most of this: fixed widths,
caption/summary duplication, Copy Data in a tutor, `&bull;` lists, an
`aria-label` in content (§0), and the banned generic restatement are hard
ERRORS; an unlabeled `<code>` formula, a non-right-aligned Copy Data button, a
GEE header missing its `<br />&nbsp;`, and a highlighted table cell with no
announcement (§4a) are WARNINGS.

### Three rules that were written down but never wired up (added 2026-08-13)

An SME reviewing 6.2.CQ2 and 6.2.CQ3 corrected three things by hand that the
validator should have caught. Each was in the docs; none had a check. That gap
is what a roughly 50/50 split across the bank looks like — 552 untagged letters
against 627 tagged ones. All three ship at **WARNING**; promote to ERROR once
the back catalogue is clean.

- **A single character with NO tag** — `z-score`, `x-value`, `p-hat`. The
  existing check only caught the *wrong* tag (`<em>`), so plain text passed
  silently. Deliberately narrow: only a lone letter bound to a statistics
  suffix, because a general single-letter rule would fire on every "a" and "I"
  in ordinary prose. ~297 warnings across 66 files.
- **`\frac` in display position** — the conventions table has said `\dfrac`
  since it was written. `\frac` is correct **only** inside a fractional
  exponent, which the check exempts. 43 files.
- **"for the following" with no noun** — `TUTOR_HEADER_STANDARD` rule 1 wants
  "for the following **information**." A bare "for the following:" leaves a
  dangling colon. 17 files, including the whole 6.2.CQ7–CQ10 cluster.

Worth knowing how well these pay: run against the SME's own corrected copies,
the checks still found two things *they* missed — one `z-value` left untagged
in a Step-By-Step instruction, and `expressions[11]` still on `\frac` after
12–15 had been converted.

### The rest of that review, wired up the same day

The same SME pass listed nine more corrections, none of which had a check
either. All WARNING; counts across 736 question files.

| Check | Rule | Hits / files |
|---|---|---|
| sub/sup as HTML | build them in the Expression Builder — **ordinals stay plain** (`35<sup>th</sup>`) | 68 / 35 |
| maths in a prefix box | a prefix renders verbatim, so it never reaches MathML | 80 / 50 |
| `<div>` with no `<br />&nbsp;` lead | §11c-ii spacing before a panel | 1204 / 360 |
| `<p>` on the line before a `<div>` | write it untagged; the `<br />&nbsp;` is the spacing | 119 / 37 |
| single `<br />` between paragraphs | two `<br />` separate paragraphs | 174 / 44 |
| GEE list punctuation | `<ol><li>`, semicolons, final period — **§5a.4**, supersedes the "remove the terminal period" finding | 125 / 125 |
| Technology Instructions list punctuation | same rule, now checked in tech cards too (SME 2026-08-14). Also check **variable cells** — §5a.5 | — |
| units: full form vs abbreviated | **SETTLED, units-form** (§Units): full names plain text, abbreviations through `\unitapplication\unit{}` | — |
| `<br />&nbsp;` on a non-GEE header | **only** the GEE header takes it; the check ran one direction and let the reverse through | — |
| highlight announcement before the table, or after `</table>` | it goes at the **end of the `<caption>`**, after the table's own information (settled 2026-11-09 on Elite 2026-08-30/31; the older "after the table" and `<thead>`-row forms are retired) | — |
| `<mark>` in an already-yellow cell | withdrawn 2026-08-14 — the background and the sentence both carry it | — |
| run-together name split mid-word | `poissond\|ist` speaks "poissond ist"; split before `pdf`/`cdf`/`dist`/`Norm` | — |
| Tutor Header reads like a solution step | the Header carries the question, never the working | 18 / 15 |
| answer restated at the end of the Solution | don't repeat a conclusion already stated | 143 / 143 |

Three things that went wrong while building these, all worth not repeating:

- **`rstrip("&nbsp;")` strips a character SET, not a suffix.** It ate the
  trailing `;` off every GEE list item and reported a correct list as wrong.
- **The header check first matched `calculat\w+`** and flagged 171 files —
  because "You were asked to **calculate** the mean" is the standard opening
  and that verb is the *question's*. It now skips the opening restatement and
  matches only process markers ("First,", "Substituting", "we compute").
  171 files → 15.
- **Two `<br />` after a `</div>` was already checked** (§5b S2). Duplicating a
  finding trains people to skim the warning list, so only the missing `&nbsp;`
  lead was added.

Verified: total ERRORs across the bank identical before and after (3293), so
nothing was silently promoted, and the SME's corrected 6.2.CQ3 comes back
completely clean.

Added 2026-08-11, all at WARNING level while the back catalog is cleaned up:
`<em>` around a single character (§3 of ACCESSIBILITY), a plain-text Greek symbol
outside `<var>` (§3a), a run-together function name like `poissoncdf` (§3b), two
`<br />` around a `<div>` (§5b), two stacked expression `<div>`s that should be
one `\eqalign` (§5c), and a rounding instruction repeated in a tutor field
(§1 rule 6). Promote these to errors once the existing questions are clean.

Roman-numeral alt text remains not machine-checkable — confirm it by hand (and
with NVDA) before delivery. The `<var>` checks catch the mechanical cases only;
whether a given letter is a *variable* still needs a human.

### 8b. A check that matches nothing reports clean forever
### (learned the hard way twice on 2026-08-11)

Two failures in one day, same root cause:

1. **§5b was dead for its whole life.** Its regex demanded the exact string
   `<div style="text-align:center">`, but every real file writes
   `<div style="text-align:center;margin:8px 0;">`. It matched **zero** divs and
   reported clean on every question — which is how the doubled-`<br />` defect
   reached the SME.
2. **The Table read-off fix silently skipped 3 of 4 questions.** The pattern was
   written against the one shape in 5.3.TB7-10 (`P(X = 2) = 0.2678`), verified on
   TB7-10, and reported done. TB13-14 and TB15-16 had a different shape
   (`P(X < 4) = 0.0002 + … = 0.0346`), matched nothing, and were left as raw text.

**Two rules follow.**

**Prove a new check FIRES.** Run it against a file that *should* fail it and
confirm a non-zero count, then against a fixed file and confirm zero. A check
that has never once fired is indistinguishable from a check that is broken.

**A third instance, 2026-08-17 — `[^<]*` does not cross a `<tspan>`.** The pass
that strips the worded axis title matched
`<text[^>]*>standard deviations from the mean \(z\)</text>`. That is exactly
6.2.CQ3's markup, so it cleaned CQ3 and reported success — while CQ4 through
CQ10, whose newer generator writes the `z` as
`…the mean (<tspan font-style="italic">z</tspan>)`, matched nothing and were
silently skipped. Two generations of the same figure, one regex, 10 files
cleaned and 70 not. **Any pattern spanning a label's text must assume the label
contains markup**, and the audit afterwards must count what is LEFT, not what
matched.

**Audit by what is LEFT, not by what matched.** "30 substitutions" says nothing
about the shapes you did not anticipate. Strip everything legitimately marked up
— `<math>`, `<table>`, `<style>`, `<var>` — and assert that **no maths remains**
in the residue. That residual test is shape-independent, and it is what caught
the read-off miss.

**Verify across every file and every iteration**, not the one the pattern was
built from. A variable's `set[]` repeats the same authored cell per iteration, so
one file's iteration 1 is the weakest possible sample.

### 8c. A check that fires on the CORRECTED state
### (3.3.TB8, 2026-09-23)

§8b is a check that can never fire. This is its twin: a check that fires
**because the question is now right**. Applying Elite's eight findings to
3.3.TB8 took the file from 3 warnings to 7, and every new one IS a finding:

| new warning | the ruling that caused it |
|---|---|
| `div-spacing` | the attached panel lost its spacer (§5b) |
| unlabeled `<code>` formula | the Excel command left the Builder (§2) |
| residual maths — `102` | …and took its literal argument with it |

A fourth, `tutor-shape-truncated` ×3, is NOT in this class however much it looked
like it: it came from dropping the data-set links out of the tutors, which was a
misreading of the review and not a ruling at all (§8). **The check was right, and
for an afternoon it was the only thing objecting.** Before silencing one, rule
out that it is telling you the truth.

That is worse than a false positive. The report reads as *work to do* on a
question that has just been reviewed, so the next author fixes it back and the
review is silently reverted — the 6.4.RD3 mechanism this document already
records, arriving by a different door.

**So when a ruling makes a check fire, the check moves in the same commit as
the rule.** Done on 2026-09-23: the `<code>` check now accepts a command
carrying an sr-only twin, and `residual_maths_audit.strip()` skips the same
shape. `_strip_apparatus()` was taught to drop a bare-link list on the same day
and that change was **reverted** — see the paragraph above.

**One is still open, and is recorded as a gap rather than left to be
rediscovered:** `div-spacing` cannot tell an attached panel from a floating one
without reading the panel's own `border-top`.

A fifth warning — *no hint links "technology"* — appeared for one turn and is
NOT in this class. It came from removing the hint's hyperlink, and the check was
right to complain: the link stays on the nearest topic as a placeholder until
the percentile page ships (`hawkes-qb-method-blocks`). **Read a warning on a
corrected question as a claim to test, not a verdict either way** — four of
these were the review, one was a genuine defect, and they arrived in the same
run.

Until div-spacing is wired, a 3.3.TB8-shaped question carries one warning that
is a correct state. Re-bank the ratchet at the new count with the reason in the
commit message, rather than reverting the rule to satisfy the gate.

### The sweep, finished 2026-09-23

The ruling reached its siblings the same day, one question at a time:

| question | what it needed |
|---|---|
| 3.3.TB8 | seven of the eight findings — the data-set links stay (§8) |
| 3.3.TB6 | card letters, the split command, spelled tails, the locator chain |
| 3.3.TB5,7,9 | the same in BOTH steps, plus both closers naming their quantity |
| 5.3.TB7-10 / TB11-12 / TB13-14 / TB15-16 | the repeated `P(X = k)` only |

Warnings after: **TB8 4** (3 pre-existing truncations + the attached panel),
**TB6 3**, **TB5,7,9 2** (both pre-existing distractor-count notes), Chapter 5
**1, 0, 0, 0**. Zero repeated left-hand sides remain in the bank. Chapters 3 and
5 both pass the ratchet.

**The Chapter 5 four are the case for editing MathML in place rather than
rebuilding it.** Their `mathml` is MathJax output carrying `data-latex`
attributes that mirror the LaTeX, and §2's "get the shape by retyping" cannot
run without opening each in the Builder. Emptying the second row's first
`<mtd>` and applying the same textual cut inside each `data-latex` is a local,
checkable edit — and the `data-latex` half is the one a reconstruction forgets.

### 4c-ter. The Elite review checklist — what they ask for every single time
### (from the 6.2.CQ3–CQ10 reviews, 2026-08-18)

Eight questions, eight review notes, almost entirely the same eight items. Build
to these and the review is mostly pre-answered:

| Recurring finding | Rule |
|---|---|
| Units | §Units, settled: an abbreviation is built into the expression; a full name stays plain text after it. |
| Tutor header | `<br /><br />` after the "You were asked …" line — TUTOR_HEADER_STANDARD rule 2 |
| Show Previous Step Answer | **Yes** whenever a later step uses an earlier step's answer |
| Single characters | `<var>`, never `<em>` or bare text |
| `<div>` spacing | `<br />&nbsp;` before, one `<br />` after — §5b |
| SVG axis | labelled `z` (standard normal) or `x` (raw score), at the far right end |
| SVG description | the four-part shape, one shading clause, no duplication |
| SVG title | plain text; no MathML, no Expression Builder |

**Added from the 6.2.CQ4–CQ8 notes (Elite, 2026-11-12)** — all four now have a
validator check:

| Finding | Rule |
|---|---|
| "a z-score of z = 1.40" | Never write "*z*-score of/is" before an expression that already shows `z =`. Write "which corresponds to @Expression[n]", or give the sentence a value-only twin expression ("has a *z*-score of 1.25"). Check: `ZSCORE_OF_Z`. |
| negative z read "minus 0 point 50" | A sign inside the number token is spelled out; a column whose sign changes takes a sign column (§4c, "A MIXED-SIGN column"). Check: `MIXED_SIGN`. |
| figure description read wrong | The sr-only description writes negatives in words: "a marker at z = negative 1.50", "drawn from negative 4 to 4". A bare U+2212 in plain text is silent at NVDA's default level. Check: `SR_BARE_MINUS`. |
| "µ" read as "macro" | Micrograms use the Greek letter mu U+03BC (`μg/m³`), never the micro sign U+00B5 — §Units. Check: `MICRO_SIGN`. |
| "double" break before a table | One `<br />` between a centred line and the z-table: `</div><br /><div class="qbx-zthl"><style>…</style><span class="qbx-ztcap">` — the table's `<style>` goes INSIDE its wrapper. A `<br />` both before and after the `<style>` renders two blank lines, and so does `</div><br />&nbsp;<div` (existing NOTE). |

Two of their notes are **not** actionable as written and should be answered
rather than obeyed:

- *"Maths in the SVG title/caption should use Math expressions."* Syam's
  2026-08-18 ruling: **title plain, description may be MathML.** The CQ3 and CQ10
  notes saying "plain text only" are the correct ones. See ACCESSIBILITY §0.
- *"We do not include the calculation in the question itself."* True for ordinary
  items, **false for a critique/CQ item** whose whole task is spotting an error in
  shown work (§CQ design). Do not strip the calculation out of a spot-the-error
  question — reply explaining the item type.

**Measure the tutor header with a regex that tolerates markup.** `You were
asked[^<]*\.<br /><br />` reports a false negative on any header containing
`<var>z</var>`, which is most of Chapter 6. Find the first break run after the
opening phrase and test whether it is `<br /><br />` or the newline form:

```python
m=re.search(r'(<br />\s*\n\s*<br />\s*\n|<br /><br />)', t)
ok = m and m.group(1)=='<br /><br />'
```

That error made a first pass report "header missing in 7 of 8" when the true
answer was 4 of 8 — and it would have sent four questions back for a fix they did
not need.

### 4c-bis. "The reviewer is reading a different record" — DIFF THE CONTENT
### (6.2.CQ2, 2026-08-17; confirmed again on 6.2.CQ7, 2026-08-18;
###  scoped down on 2026-08-19 — `questionId` and `folder` are NOT evidence)

> **`questionId` and `folder` are regenerated on every scrape** (author,
> 2026-08-19). A scrape of the same question taken twice gives two different
> UUIDs and may report a different folder. So they identify **nothing**, and a
> mismatch is **not** a sign of a duplicate record — 6.2.RD1 raised exactly that
> false alarm. Never conclude "the reviewer is on a different record" from an
> ID or a folder. Diff the **content**: the stem, the iteration set, the answer
> texts and the figures. If those match, it is the same question.
>
> What the check below is actually for is the *staleness* question — has the
> live record received the repo's fixes? Answer that by looking for the fixes
> themselves, not the metadata.

Before treating a review finding as work to do, **diff the scrape against
`QB-source`.** Twice now a finding has arrived against a defect that was fixed
in the repo weeks earlier and never reached the live record:

```
QB-source .......  the fix is present        <- what the repo tracks
the scrape ......  the fix is absent         <- what the SME opened
```

On 6.2.CQ7 that accounted for **three of the four open SVG findings** — the axis
label, the worded axis title, and the duplicated shading clause in the
description were all already correct in `QB-source` and stale everywhere else.
The right reply is a re-upload and an audit table, not 10 re-cut figures.

**When the live record already has the fix, the reply tells the reviewer how to
see it — a re-upload does not help** (Hala, 2026-09-28). The reviewer is looking
at a cached copy: *"If you still see the old version, you may be looking at a
stale copy. In QB, refresh the page. In the Learn screen, exit practice mode and
start the question again."* Promise a re-upload only when the repo fix has
genuinely not reached QB yet.

`beg-evaluation/qb-writer/` is a **mirror, not a source**. It was last written
before the 2026-08-17 chapter-wide pass, so it matches the stale live record —
if you diff against that copy you will "confirm" the finding and redo the work.
`QB-source/BEG4/json writer/` is the source of truth.

Run this first, every time:

```bash
python - <<'EOF'
import json,glob
scr=json.load(open(glob.glob('*.json')[0]))          # the scrape
rep=json.load(open('QB-source/BEG4/json writer/Chapter 6/<NAME>.json'))
# NOT questionId, NOT folder -- both are regenerated on every scrape.
print('same question:', scr['steps'][0]['questionStatement'][:80]
                     == rep['steps'][0]['questionStatement'][:80])
print('same data    :', scr['variables'][0]['set'] == rep['variables'][0]['set'])
print('figures same :', [r[-1] for r in scr['variables'][0]['set']]
                     == [r[-1] for r in rep['variables'][0]['set']])
EOF
```

### 4d. Settings the round-trip silently reverts — HARD CHECKS
### (SME-reported on 6.2.CQ2 three times; root-caused 2026-08-13/14)

When an SME reports that a setting they made "got reverted back", the default
assumption is **tooling, not the author**. Three settings on 6.2.CQ2 were made
correctly, saved, and then quietly undone by a collector→writer round trip:

| Setting | Reverted to | Root cause | Fixed in |
|---|---|---|---|
| Step-By-Step text box size | `Auto` | all four SBS sub-step builders hardcoded `TextBoxSize` | Writer **v2.11.46** |
| SBS rounding / tolerance | main step's 4 dp / 0.0001 | `sbs.metadata` inherited the MAIN step's values | Collector **v4.25** |
| Answer-order lock | unlocked | `Metadata.AnswerOrder` not scraped, writer re-applied defaults | Collector **v4.16** |

None of them errored. A silent revert is the failure mode of this pipeline, so:

- **Version floor before any sync: Writer ≥ v2.11.50, Collector ≥ v4.26.**
  (v2.11.46 covers the three settings in the table; **v2.11.49** is the floor for
  the answer-order lock on a main step whose answer carries `textBoxes[]`, and
  **v2.11.50** for a main step in the COLLAPSE shape — separate labelled answers,
  no `textBoxes[]`, which is the default. See 4e.)
  Below that floor these three revert on every save regardless of what the JSON
  says. `Auto` is a hard ERROR under ANATOMY #10, so a round trip on an old
  writer makes a compliant question non-compliant on the way in. Check the
  script version first when a reviewer reports a reverted setting — do not
  re-apply the setting and hope.
- **Order lock: AUTHOR BOTH FIELDS.** Full spec in **4e** below — read it before
  touching a multi-box answer. Short form: `allAnswersAreLocked: true` on the
  step (sibling of `metadata`) **and** `orderLocked: true` on every answer that
  carries more than one `textBox`. Both lower-camel, both required.
  `validate_format_b.py` ERRORs when either is missing.

### 4e. The answer-order lock — the exact JSON  (CONFIRMED 2026-09-04)

**Supersedes "Order lock is DERIVED, not authored" (Aug 2026), which was wrong
and cost several rounds of rework.** The lock does **not** appear on its own from
`textBoxes[]`. If it is not in the JSON, it does not paste, and QB shows
*Answer Order: Not Locked* however correct the rest of the shape is.

**The provenance, because this got re-litigated three times in one session.**
Commit `9f64343` (2026-08-14, *"BEG4 Ch6: apply the house rules the reviewer kept
fixing by hand"*) says it in the message — *"both lock fields set"* — and adds to
6.2.CQ2 exactly `"allAnswersAreLocked": true` on the step and `"orderLocked":
true` on the multi-box answer, plus explicit `false` on the single-box sub-steps.
**6.2.CQ2 is the only question in BEG4 that comes back Locked**, and that is why.

Two pieces of evidence look like they contradict this and do not:

- **A live payload shows `AllAnswersAreLocked: true` with `OrderLocked: false`
  on every answer.** That was 3.2.RD1 *with neither field in its JSON* — the
  writer derives the step half and never the per-answer half, so the edit screen
  read Locked and the preview read Not Locked. It is the symptom of the fields
  being absent, not proof they are unauthorable.
- **`FORMAT_B_SCHEMA.md` does not list either field** among the ones the writer
  reads. The schema table is incomplete here; the commit above and 6.2.CQ2's
  behaviour are the authority.

### THE PANEL STILL SAYS "Not Locked" — READ THIS FIRST

Asked and answered three times now (2026-09-04 root cause, 2026-09-20 twice in
one session). The order below is the order to check, and the first item is the
one that keeps being skipped.

1. **HQ Writer version.** v2.11.49 was confirmed installed on 2026-09-20 and
   raising it at the author twice in one session was wrong — that version was
   never the problem for the COLLAPSE shape, because v2.11.49 does not cover it.
   **v2.11.50 does, and it is the floor now.** Do not ask about the version
   again beyond confirming v2.11.50 is installed; below it, the collapse shape
   cannot lock however the JSON is written.
2. **Hard refresh, then read the Free Response Answers panel.** Until the page
   reloads from the server you are reading the writer's intent.
3. **Both fields, lower-camel** — `allAnswersAreLocked` on the step (sibling of
   `metadata`), `orderLocked` on each answer. One without the other reads Locked
   on one screen and Not Locked on the other.
4. **The JSON**, which the validator checks — and when it is already correct it
   SAYS SO, with this list. Do not "fix" the shape; see the next paragraph.
5. **What is left is the scrape.** If the record is correct, the writer is
   current and the panel still reads Not Locked, then nothing in this skill
   explains it: scrape the uploaded copy and read what `OrderLocked` actually
   landed as. That measurement is the only thing that can extend this entry.

**DO NOT restructure the answers to chase the lock.** `frPattern:
"multipleTextBoxes"` with separate answers and no `textBoxes[]` is the writer's
COLLAPSE branch: it folds N answers into one answer with N boxes and sets the
lock. Measured on 3.2.CQ1, 2026-09-04. An error on that shape was WITHDRAWN that
day because it was failing 3.2.CQ1_elite and 3.3.CQ1_elite, both correct in QB.
Converting such a step to one answer carrying `textBoxes[]` re-breaks exactly
what that investigation fixed. This was attempted again on 2026-09-20 against 21
shipped questions and reverted.

**Both fields, on MAIN steps and SBS sub-steps alike — and it REQUIRES HQ Writer
≥ v2.11.50** (≥ v2.11.49 for a `textBoxes[]` answer, ≥ v2.11.50 for the collapse
shape). Below that version the JSON is correct and simply does not reach QB.

**Why there are two fields, and what reads each** (root-caused 2026-09-04):

| screen | field it reads | how it gets there |
|---|---|---|
| **Edit screen** | `Steps[i].AllAnswersAreLocked` | writer derives it from `textBoxes[]` via `anyAnswerHasMultiBox()` |
| **Preview** | `Answers[j].OrderLocked` | GETs `/QuestionBuilder.Api/api/questions/preview/{id}` — its **own network fetch**, not the editor's scope |

They are separate data paths, so they can disagree, and both screens are then
reporting correctly. The classic symptom — **edit says Locked, preview says Not
Locked, a swap still scores** — is a record with the step field true and the
answer fields false.

**The writer bug behind it.** In the four `multipleAnswers` FR branches (scope +
payload × nativeSynthesis + multiStepMixed) every `FreeResponseAnswer` was created
with `OrderLocked: false` and the `forEach` never revisited it; only the step field
was set. **v2.11.48 fixed exactly this for the SBS builders and left the main-step
twins** — the same "fixed one half" pattern as v2.11.43 and v2.11.46. **v2.11.49**
gives all four the expression the SBS builders already used:

```js
fr.OrderLocked = (qa.orderLocked !== undefined ? !!qa.orderLocked
                   : !!(Array.isArray(qa.textBoxes) && qa.textBoxes.length > 1));
```

It honours an authored `orderLocked` and otherwise derives it from the same
trigger the step field uses, so the two can no longer diverge. Verified end to
end on 3.2.RD1: paste, hard refresh, preview reads **Locked**, no editor touch.

**And v2.11.49 was itself a half-fix — v2.11.50 closes the other half**
(root-caused 2026-09-20 on 5.4.RD2, the same symptom one shape down).

There are THREE shapes that can need the lock, and they take three different
routes through the writer:

| shape | route | honours authored fields since |
|---|---|---|
| SBS sub-step | the step-by-step builders | always — this is why **6.2.CQ2 is the only question in the bank that came back Locked**, and it is not because of what was authored |
| main step, ONE answer carrying `textBoxes[]` | the four `multipleAnswers` branches | **v2.11.49** |
| main step, N labelled answers, no `textBoxes[]` (**COLLAPSE** — the DEFAULT) | the four `multipleTextBoxes` branches | **v2.11.50** |

The collapse branches fold N answers into ONE answer with N boxes, set the STEP
field, then fill that answer's Value / Credit / Order / TextBoxes — and never
`OrderLocked`. **Your authored `orderLocked` never reaches QB in this shape,
because the answers you wrote it on do not survive the fold; only their boxes
do.** The lock has to go on the collapsed answer, which the writer creates.

Two details that make it more than a one-line change, both of them in v2.11.50:

- **The literal in the `push()` is not enough.** The branch trims the answer
  array to one entry first, and the trim REUSES the editor's existing answer
  object when there is one — so the `push()` default only runs on an empty
  array. It must be an explicit assignment on the collapsed answer.
- **It must be assigned after the TextBoxes are built and before the `Answers[]`
  mirror**, which deep-copies the FR answers. Assign it late and the mirror
  carries `false`.

All four sites — scope write and payload write, for both `nativeSynthesis` and
`multiStepMixed`. Patch one of a pair and the edit screen and the saved record
disagree, which is exactly the reported symptom.

**Measured on 5.4.RD2, 2026-09-20:** both fields authored correctly, writer at
v2.11.49, edit screen Locked, preview Not Locked, a swap between the Spring and
Summer boxes still scored.

**If the preview still disagrees**, check the writer version before anything else,
then read `orderLocked` out of the `/questions/preview/{id}` GET — that response
is the record the preview is judging, and it settles which side is wrong.

**When it applies:** any step where an answer carries **more than one**
`textBox` — the boxes together form ONE answer (mean AND median, Q1 AND Q3,
lower AND upper), so a student who swaps them must not score.

**The two fields — both, always:**

```json
"steps": [{
  "frPattern": "multipleAnswers",
  "metadata": { ... },
  "allAnswersAreLocked": true,          // ← SIBLING of metadata, not inside it
  "answers": [
    { "isCorrect": true, "credit": 100, "orderLocked": true,
      "textBoxes": [
        { "value": "\\variable[var][C]", "prefix": "@Expression[0]", "suffix": "&nbsp;&nbsp;" },
        { "value": "\\variable[var][D]", "prefix": "@Expression[1]" }
      ] }
  ]
}]
```

| field | where | who reads it |
|---|---|---|
| `allAnswersAreLocked: true` | on the **step**, sibling of `metadata` | the **edit screen** |
| `orderLocked: true` | on **each** multi-box answer | the **preview** |

**Set only one and the two screens disagree** — Locked on the edit screen, Not
Locked in the preview (6.2.CQ2, 2026-08-14). Both must be true.

**Verify the way the record verifies, not the way the editor does.** The editor
reflects the writer's scope, so it shows the value it *tried* to save. Read the
lock off the **Free Response Answers** panel after a **HARD REFRESH** (§4d), or
read `orderLocked` straight out of the `questions` response in the Network tab —
that is the record. Clicking the Answer Order control by hand also sets the
per-answer field, so it is a valid repair for one already-saved question, but it
does not put the fields in the JSON and the next paste loses them again.

**WHICH STEPS NEED THE LOCK — the test, not a guess** (2026-09-20, from 5.4.RD2
and 22 Thread steps that shipped unlocked).

Lock the step when the student fills **two or more DIFFERENT quantities**:

- one answer carrying **2+ `textBoxes`** — the house shape; or
- **2+ full-credit answers that each carry a `prefix` label** — "Spring mean =",
  "1990s standard deviation =", "upper threshold =".

**Do NOT lock these two, which look similar and are not:**

| shape | why it is not a lock case |
|---|---|
| several full-credit answers with **no label** | ALTERNATIVE values for ONE box — 5.4.RD1 step 1 accepts `220` or `221`. There is nothing to swap. |
| answers carrying `text` / `_template` | multiple CHOICE. Locking stops the options shuffling (5.4.RD2 step 3). |

**The label is the test.** It is what makes two answers two quantities instead
of two accepted spellings of one. Both wrong cases above were produced on the
day this rule was written by a looser test that counted answer entries, and one
of them would have frozen a multiple-choice step's options.

`validate_format_b.py` enforces both shapes as ERRORs.

**Four ways to get this wrong, all of them tried:**

1. **`AnswerOrder` does not exist.** Not as a metadata key, not anywhere. Zero
   hits across the whole bank and a live scrape. The Aug 2026 note sending
   authors to look for it is what made this take so long — chasing a field name
   that has no record behind it, concluding "no observed value exists," and
   reading the absent lock as correct.
2. **PascalCase is the QB MODEL spelling, not writer input.** The editor, the
   docs and `ANATOMY.md` all show `AllAnswersAreLocked` / `OrderLocked`. Writer
   input is **lower-camel**. Authoring the capitalized name writes a field the
   writer never reads — and it silently bypassed the validator until 2026-09-04.
3. **Not inside `metadata`.** `allAnswersAreLocked` is a sibling of it.
4. **Do not switch `frPattern` to `multipleTextBoxes` to get the lock.** It does
   not do that, and with `textBoxes[]` present the writer collapses the boxes —
   the validator ERRORs on the combination. The golden shape stays
   `multipleAnswers` + per-answer `textBoxes[]`.

**Author the FULL metadata object while you are here.** `metadata` is copied
into `pStep.Metadata` **before** defaults, so every key you omit gets a writer
default. A scraped step carries 15 keys; hand-authored steps often carry 6. The
nine usually missing: `AnswersPerLine`, `FRAnswersPerLine`, `MCAnswersPerLine`,
`Separator`, `CaseSensitive`, `RequireUnsimplifiedCheck`, `ShuffleSetOfValues`,
`CheckAdditionalUnsimplifiedForms`, `CheckUnsimplifiedCoefficientInFraction`.

**Authoring it is necessary, not sufficient.** Still read Answer Order off the
**Free Response Answers** panel after a **hard refresh** — reviewer item 13
stands, and the writer/collector version floor in 4d still applies.
- **Multiple answer boxes are spaced by the SUFFIX of the box before them** —
  on every box except the last, so they do not sit flush: `";&nbsp;"` or
  `",&nbsp;"` (one space) after a comma or semicolon, `"&nbsp;&nbsp;"` (two)
  when nothing or only a unit separates the boxes. It is a per-`textBox` field, not step metadata.
- **`TextBoxSize` is sized to the expected answer on the SBS sub-step too**, not
  just the main step (`sbs.textBoxSize`, a sibling of `metadata`). Never `Auto`.
- **A step's rounding is the step's own.** SBS sub-step `DecimalAccuracy` /
  `Tolerance` follow what THAT step asks for (6.2.CQ2's z-score step is 2 dp /
  0.01), never the main step's final-answer precision.

**Re-verify these four in QB after every save.** They are invisible in a diff of
the repo JSON, because the repo JSON was right both times.

**And a scrape is NOT sufficient evidence for two of them.** The QB editor and
the QB model can disagree, so the only proof is the editor panel on screen:

- **Text Box Size.** The editor derives the size it DISPLAYS from each
  TextBox's `PreviewWidthPx`/`PreviewHeightPx`, not from the step's
  `TextBoxSize` field. A sub-step can therefore carry `TextBoxSize: "Small"` in
  the model — which the collector faithfully scrapes — while the panel reads
  **Text Box Size: Auto** and the student gets an Auto-width box. That is
  exactly what 6.2.CQ2 did on 2026-08-14: the scrape said `Small`, the screen
  said `Auto`, and the screen was right. (Writer < v2.11.48 never wrote preview
  dims for SBS sub-steps at all.)
- **Answer Order is TWO fields, and they can disagree.** The step carries
  `AllAnswersAreLocked`; each free-response answer carries its own
  `OrderLocked`. **The edit screen reads the step field and the preview reads
  the answer field**, so a record with only one of them set shows *Locked* on
  one screen and *Not Locked* on the other. Both must be true.
  (6.2.CQ2, 2026-08-14 — the writer set the step field and left the answer at
  `false`, because its "lock it" branch only fires when `sbs.answers.length > 1`
  and the house shape is ONE answer carrying `textBoxes[]`. Fixed in writer
  v2.11.48; collector v4.27 now scrapes both.)
- **Read a setting only after a HARD REFRESH.** The writer updates the Angular
  scope as well as the payload, so the editor shows the value it *tried* to
  save. Until the page is reloaded from the server you are reading the writer's
  intent, not the record. Four rounds of screenshots on 6.2.CQ2 were spent on
  that difference; the hard refresh is what exposed it.

  Read both off the **Free Response Answers** panel of the step itself. If
  "Answer Order: Not Locked" or "Text Box Size: Auto" is on screen, it is
  broken, whatever the JSON says.

**Size the box to the expected answer — "not Auto" is not the standard.**
The reviewer asks for a *specific* size chosen from the longest accepted answer
across every iteration. A z-score step accepting `−1.45` and `1.96` is `Small`;
do not leave a step on `Auto` and do not reach for `Large` because it looks
safer. `Small` 100×30, `Medium` 200×60, `Large` 300×90.

### 5. Separators (exact)
- `SEP = "<br />\n<br />\n"` — Header/Body divider (use once per tutor field).
- `BR  = "<br />\n"` — keep-together break (hold graph/table inside the Header).
- `SEP_PARA = "<br /><br />"` — paragraph break, never a divider.

**This list is complete and it is not negotiable — do not "normalise" SEP_PARA.**
`hawkes-qb-authoring/SKILL.md` used to say bodies "must separate paragraphs with
`<br />\n<br />\n`, NOT `<br /><br />`", which reads as though every break should
be a divider. Corrected there on 2026-08-19, but only after a sweep rewrote 726
fields across Chapters 3–6 on the strength of it. The failure mode is quiet:
`<br />\n<br />\n` and `<br /><br />` render identically in the body, so nothing
looks wrong until a promoted break lands *above* the intended divider and moves
the split point — at which point the figure drops out of the Header and
`validate_format_b.py` reports *the graph/table must be IN the Header*.

The only real defect in this family is **a tutor field with no `SEP` at all**
(the Header saves blank, silently). When fixing one, do not insert at the first
paragraph break — in a Header that restates the givens and then shows the
figure, that break is intra-Header spacing and the divider belongs after the
figure. Insert, then re-run the validator and confirm the Header still carries
the graph or table.

### 5a. SETTLED — stop re-litigating these five
### (consolidated 2026-08-19 after the Ch 3–6 sweep re-opened all of them)

Each of these was already decided and written down somewhere. Each was still
re-argued from scratch, because the decision lived in one file and a looser
restatement lived in another. Where a rule below cites a date, that date wins.

**1. A dotted name and a run-together name are two different findings.**
Elite files them separately and they have different fixes. Collapsing them is
the single most repeated mistake in this area.

| | example | what the voice does | fix |
|---|---|---|---|
| **run-together** | `poissoncdf`, `normalcdf`, `invNorm` | segments on the word it knows and drops the rest — "Poisson" | **In math:** the word part is one `\minorm{}` name and the abbreviation part is one `\text{}` per letter: `\minorm{normal}\text{c}\text{d}\text{f}`, read "normal c d f" (Hala's ruling 2026-11-17, on Elite's 6.5.CQ2_compare note; replaces the one-name `\minorm{normalcdf}` of 2026-11-09, which a screen reader says as one word). **In plain HTML** (a card title, a menu label): the spoken twin, "normal C D F", "Poisson C D F" (§7d). R names are a different case and still split (§7c). |
| **dotted** | `NORM.S.DIST`, `CDF.BINOM`, `lower.tail` | says "period" | **spoken twin** — `aria-hidden` visible half + `sr-only` half. The Builder **cannot** carry it. |

Measured against speech-rule-engine 4.1.4, both rule sets, every variant —
`<mi>NORM</mi><mo>.</mo><mi>S</mi>`, merged `<mi>NORM.S.DIST</mi>`, and
`<mtext>NORM.S.DIST</mtext>` all say "period". `intent=` is not implemented.
Re-measure before claiming otherwise; the harness is `npm i speech-rule-engine`
then `sre.toSpeech(mathml)`.

**2. Twins go in tutor fields. Student-facing copy prefers the Expression Builder
— but the Word-export reason is WRONG and does not justify undoing one.**
`hint` / `solution` / `explainError` / `stepByStep` do not print and do not reach
Word export, so a hidden/spoken pair is unambiguously safe there. For
`questionStatement`, `questionTemplate`, `questionHeader` and answer-choice
`text` this section used to claim Word drops the CSS and renders the `sr-only`
half as **visible duplicate text** ("invNorminv Norm").

> **Tested 2026-08-25: it exports fine.** The author checked a Word export of an
> answer choice carrying `7<span aria-hidden="true">&ndash;</span><span
> class="sr-only">to</span>9` and the hidden half did not print. So the stated
> rationale does not hold, and **an sr-only twin already in student-facing copy
> is not a defect — do not "fix" one back out.** Elite added exactly that twin to
> 6.3.CQ6's answer text and it stands.

The Builder is still the better default where it can carry the meaning: it is
CSS-free, the glyphs do not change, and for a run-together function name the
split *is* the fix. Reach for a twin in student-facing copy when the Builder
cannot express the thing — an en-dash range being the case that came up.

**3. Never put a per-iteration VALUE in a spoken twin.** A twin that spells the
arguments needs `@Variable` refs in its text, which trips the *NUMERIC column
used raw* house rule. Twin the **function name only** and leave the arguments in
the Builder — SRE speaks them correctly from the MathML.

**1a. A spoken TAIL is spelled out letter by letter.** (Elite, 3.3.TB8,
2026-09-23.) The dotted rule fixes the separator and stops there, so the twin
for `PERCENTRANK.INC` was written "PERCENTRANK dot INC" — and the reader says
*"ink"*. The tail is an abbreviation, so inside the twin it takes
`acronym-spoken-letters` treatment:

```
❌  <span class="sr-only">PERCENTRANK dot INC</span>     -> "PERCENTRANK dot ink"
✅  <span class="sr-only">PERCENTRANK dot I N C</span>   -> "PERCENTRANK dot I N C"
```

**Spell the tail ONLY where Elite has asked for it — this is not a sweep.**
The first draft of this rule said "space every alphabetic tail of two or more
letters" and would have swept `.DIST` with the rest. Elite's own 5.3 review
(2026-08-17) asks for the opposite on that one: *"POISSON.DIST and PDF.POISSON
should be read as 'Poisson dot Dist' and 'PDF dot Poisson'."* So:

| tail | spoken | ruled |
|---|---|---|
| `.INC`, `.EXC` on PERCENTRANK / PERCENTILE | `I N C`, `E X C` | Elite, 3.3, 2026-09-23 |
| `.DIST` on POISSON, `.POISSON` on PDF | `Dist`, `Poisson` | Elite, 5.3, 2026-08-17 |

**The dividing line is not settled and must not be guessed.** "INC" said as a
word is *ink* — a different word, which is why it fails; "Dist" is a syllable
that survives being said. A one-letter tail (`.S`, `.P`) is already a letter and
needs nothing. For a name neither review covers, follow the nearer precedent and
say in the review note which one you followed, so the next ruling lands on a
question rather than on a sweep.

Whichever form is chosen, `say_dotted()` emits it un-spaced, so a spelled tail
is hand-written today.

**3a. Do not hand-type the twin — it is generated.** (2026-08-21.) The dotted
names live in `a11y.DOTTED_FN`, and `a11y.say_dotted()` emits the pair. It runs
inside `label_symbols()`, so every `_c(...)` formula in a generated card is
covered, and `steps_cards._hdr_for()` and `method_blocks._syncard/_menucard/_f`
route the panel headers and syntax lines through it too.

That last part is the finding: Elite's 6.3.CQ4 report was *"this is not applied
to all the areas where these type of functions are used"* — the panel **header**
had the twin and the **formula underneath** did not, because the formula went
through the Expression Builder, which cannot carry one. Whenever a dotted name
appears in more than one place in a panel, all of them need it.

Measured 2026-08-21 against speech-rule-engine 5.0.0-rc.4, mathspeak and
clearspeak: the old Builder form says *"NORM period S period DIST"*, the twin
says *"NORM dot S dot DIST"*, and stripping the name out of the MathML leaves no
"period" anywhere. One caveat worth knowing — an arguments-only expression of
the shape `(a, b)` is read by **clearspeak** as an interval ("the interval from
1.75 to infinity"); mathspeak, the default, reads it as parenthesised arguments.
Three or more arguments, or a non-numeric one, are unaffected.

**A run-together name in a raw `<code>` string is still open debt** — see the
`ff_snapshot.json` note in ACCESSIBILITY §3b. `say_dotted()` deliberately does
not touch those: Elite ruled on 2026-08-06 that run-together names are fixed in
the Builder, not by a hand-written label. (The Builder form for a calculator command is the word part in `\minorm{}` and the
abbreviation spelled out, `\minorm{normal}\text{c}\text{d}\text{f}` — Hala's ruling
2026-11-17, §7d.)

**4. List punctuation: semicolons, final period. (SME 2026-08-14.)**
`<ol><li>`, every item ends `;`, the last ends `.`. Applies to GEE lists **and**
Technology Instruction cards. This SUPERSEDES the 2026-08-12 "a stranded
terminal period is announced as dot, remove it" finding, and it supersedes
`fix_a11y_5_3_TB7-10.py` finding **F3**, whose write path is now guarded — it
would strip 541 correct final periods. Use
`sweep_apply_2026-08-19.py --pass li`.

**5. Lists and figures also live in VARIABLE CELLS.** Any pass that walks only
step and answer fields silently misses them. The Chapter 10 Elite questions bake
the entire technology card into a per-iteration variable column — 204 of 218
outstanding list violations were there. Walk `variables[].set[][]` too.

**Bonus, same class:** the highlighted-table announcement goes at the end of the
`<caption>` (settled 2026-11-09 on Elite 2026-08-30/31; the "after `</table>`" form of
2026-08-14/25 is retired). Keep the `<style>` block and the announcement in
the **same** variable cell and move that one ref after the table — splitting them
into two columns breaks the validator's style↔announcement pairing and reports
as `highlight-announce` regressions even though the render is correct.

### 5b. Expression spacing — solutions must breathe  (author, 2026-08-05;
### spacing around `<div>` corrected by QB editors, 2026-08-11)

A centred expression that butts straight against the text next to it renders as
one tight block. But the fix is **not** the same inside and outside a `<div>` —
this is the rule that was wrong in the first version of this section.

#### The `<div>` rule — `<br />&nbsp;` in front, ONE `<br />` behind

**Do not use two `<br />` tags for spacing around a `<div>`** (QB editors,
2026-08-11). A block-level `<div>` already breaks the line; a second `<br />`
stacked on top of that break opens a visible gap roughly two lines tall, which is
why the doubled form looked "spaced" in the editor and over-spaced on the
student's screen.

| | Where | Fix |
|---|---|---|
| **S0** | text runs into the centred expression below it | `<br />&nbsp;` **before** the opening `<div>` |
| **S2** | the sentence after an expression starts right at `</div>` | a **single** `<br />` after the closing `</div>` |
| **S3** | the "You may also use technology" sentence | blank line before it (see below) |

**Three `<div>`s this rule does NOT govern** (the first two settled
2026-08-13, the third 2026-09-23):

- **A `<div>` that opens its field.** A variable cell whose whole content is a
  figure row starts with `<div>`; nothing precedes it, so there is nothing to
  space it from. Judge by position, not by counting tags.
- **A `<div>` wrapping a table under its own caption** — the standard-normal
  table's scroll container sits directly beneath `<span class="qbx-ztcap">`.
  A break there separates a caption from the table it captions. The rule spaces
  a centred *panel* away from *prose*; neither applies.
- **A panel ATTACHED to the widget above it.** The "Important: methods differ!"
  note is drawn with a `border-top` against the technology instructions, so a
  blank line in front of it detaches the border from the thing it belongs to.
  Elite read the `<br />&nbsp;` as *"two extra spaces after the Technology
  Instructions table"* (3.3.TB8, 2026-09-23). The other 3.3 questions put the
  note INSIDE the widget container, where the question never arises — that is
  the shape to copy on a new build; on a shipped one, dropping the spacer is the
  smaller edit. Again: the rule spaces a panel away from **prose**, and nothing
  here is prose.

> **`</div><br /><br />` at the end of a Header is the DIVIDER, not spacing.**
> It looks exactly like the S2 defect and it is the opposite of one. In
> 6.2.CQ2's Solution the Header ends with the figure and the Body opens "First,
> standardize each score"; the two breaks between them are
> `<br />\n<br />\n`. "Correcting" it to a single `<br />` deletes the divider
> and blanks the Header — the same failure that broke CQ7 and CQ9. **Always
> count dividers before and after any spacing edit** and abort if the number
> moves.

```html
<!-- crowded (6.5.CQ2, before) -->
First find the mean and standard deviation:<br />
<div style="text-align:center">@Expression[10]</div><div style="text-align:center">@Expression[11]</div>Apply the continuity correction:

<!-- WRONG — two <br /> around the div (the retired 2026-08-05 form) -->
<div style="text-align:center">@Expression[10]</div><br /><br /><div style="text-align:center">@Expression[11]</div><br /><br />Apply the continuity correction:

<!-- CORRECT — one expression via \eqalign (§5c), <br />&nbsp; in front, one <br /> behind -->
First find the mean and standard deviation:<br />&nbsp;
<div style="text-align:center">@Expression[10]</div><br />
Apply the continuity correction:
```

The `&nbsp;` is what renders the blank line: an empty break run collapses, a
break followed by a non-breaking space does not. It is the same device the GEE
header uses before its divider (§1).

#### The spacing pass that ate its own tag — sweep for `<div s<br />`
#### (found 2026-08-18 while applying the 6.2.CQ7 review)

The pre-review spacing passes (`efa4fc8`, `5db01fc`, `94e2da0` — "BEG 4e 6.x:
pre-review pass against the ch5 rules") inserted `<br />&nbsp;` in front of every
centred `<div>` with a regex that consumed part of the tag it matched and wrote
back a **truncated copy** of it. The result is a literal `<div s` sitting in the
prose:

```html
<!-- SHIPPED IN THE REPO -->
Doing it correctly:<br /><br /><div s<br />&nbsp;<div style="text-align:center">@Expression[7]</div>
<!-- INTENDED -->
Doing it correctly:<br />&nbsp;<div style="text-align:center">@Expression[7]</div>
```

`<div s` is parsed as an unclosed element, so the browser swallows the rest of the
line and the student loses a sentence of the solution. **21 occurrences across 12
Chapter 6 files** were still in `QB-source` on 2026-08-18. It is invisible to
`validate_format_b.py`, invisible in a rendered preview of iteration 1 if the
missing text is short, and invisible in the live QB record — the corruption is
repo-side only, so a scrape comes back clean and the diff looks like the *live*
record is the stale one.

```bash
# run this before shipping anything a spacing pass has touched
grep -rc '<div s<br' --include=*.json "QB-source/BEG4/json writer/"
```

The repair is one substitution — collapse any run of breaks and `&nbsp;` before
the fragment and drop it:

```python
re.sub(r'(?:<br />|&nbsp;|\s)*<div s<br />&nbsp;<div style=',
       '<br />&nbsp;<div style=', text)
```

**Count dividers per tutor field before and after** (§5b above) and abort if the
number moves — the fragment sits next to real dividers in several files.

#### Outside a `<div>`, two `<br />` as usual

For ordinary lines and sections with **no** `<div>` involved, the paragraph break
is still `SEP_PARA` = `<br /><br />` (§5). Nothing about that changed. The
correction is scoped to the div boundary only.

> **The separator must be `<br /><br />` — NEVER `<br />\n<br />`.** The writer
> splits a tutor field with
> `qField.split(/<br\s*\/?>\s*\n\s*<br\s*\/?>\s*\n/)`, so a **newline between the
> two breaks makes it a header divider**, not a paragraph break. Appending a
> `<br />` after an existing `<br />\n` silently creates a second divider in the
> field. When topping a gap up to a blank line, **replace the whole trailing break
> run** with `<br /><br />` rather than appending to it. Capture divider counts
> per tutor field before and after any spacing pass and confirm 0 changed.

**S1 is gone — two stacked centred expressions are usually one expression.**
The old S1 rule ("put a break between two stacked centred divs") was papering
over a deeper defect: if the two lines are steps of one continuous calculation
they should never have been two expressions. Use `\eqalign{}` instead — see §5c.
Two adjacent expression divs are now a **warning**, not a spacing fix.

**S3 applies to BOTH placements of the technology sentence** (§4): the *plain*
form above the widget in the Solution **and the *linked* form in the Hint**. The
hint is the one that gets missed — the sentence is appended to the end of existing
prose, so with no break it runs straight on from the last sentence. When the
sentence follows a `</div>`, the div rule wins: one `<br />`, not two.

### 5c. One continuous calculation is ONE expression — use `\eqalign{}`
### (QB editors, 2026-08-11)

**Do not split a single continuous expression into separate expressions.** When a
calculation needs to be displayed on multiple lines, keep it as **one**
`expressions[]` entry and use `\eqalign{}` with `\\` for the line break:

```
\eqalign{line 1\\line 2}
```

This keeps the related calculations together as one mathematical object while
still rendering them on separate lines. It is also the accessible form: a screen
reader reads one continuous expression instead of two unrelated fragments, and
the alignment survives the round trip through the editor.

```json
// ❌ two expressions for one calculation — needs manual spacing, reads as
//    two disconnected statements
{"index": 10, "value": "\\mu=np=\\variable[VAR][A]\\left(\\variable[VAR][B]\\right)"},
{"index": 11, "value": "\\sigma=\\sqrt{npq}=\\sqrt{\\variable[VAR][C]}"}

// ✅ one expression, two rendered lines
{"index": 10, "value": "\\eqalign{\\mu=np=\\variable[VAR][A]\\left(\\variable[VAR][B]\\right)\\\\\\sigma=\\sqrt{npq}=\\sqrt{\\variable[VAR][C]}}"}
```

**Name the variable ONCE.** (Elite, 3.3.TB8, 2026-09-23.) Inside the
`\eqalign` the left-hand side is written on the first line only; every later
line starts at the relation.

```
❌  \eqalign{P&=\dfrac{l}{n}\cdot 100\\P&=\dfrac{21}{52}\cdot 100}
✅  \eqalign{P&=\dfrac{l}{n}\cdot 100\\&=\dfrac{21}{52}\cdot 100\\&\approx 40}
```

Repeating it reads as two separate assertions about `P` rather than one
derivation — the same objection this section already makes about two stacked
expressions. One object, named once.

**And the chain ends ON the answer, with the right relation.** Elite's example
closes `= 60`. Use `\approx` the moment ANY iteration does not divide evenly:
3.3.TB8's four give 40.3846…, 75, 59.615… and 26.923…, so `=` would be false in
three of them. Check every iteration before choosing the sign; one exact
iteration does not make the chain exact. Once the chain states the result, the
sentence that used to restate it — *"The percentile is 40."* — is the
repetition §8 already bans.

**The same rule applies INLINE, on one line** (SME, 6.2.CQ2, 2026-08-14).
A relation is one mathematical object even when it fits on a single line:
`P(X<4)=0.5` is **one** expression, never `P(X<4)` as an expression, `=` typed
as plain text, and `0.5` as a second expression. The split is invisible on
screen and audible everywhere else — a reader announces two fragments with a
stray "equals" between them, the `=` sits outside the Expression Builder in
violation of §2, and the spacing around the plain-text operator drifts.

**The operator is the tell: if an `=`, `<`, `>` or `−` is sitting in prose
between two expression references, it belongs inside one expression with them.**

```
❌  @Expression[4] = @Expression[5]          (= is plain text between two refs)
✅  @Expression[4]                            where [4] = "P\left(X<4\right)=0.5"
```

**When separate expressions ARE right:** two genuinely independent results that a
step discusses one at a time, each with its own sentence of prose between them.
The test is whether prose sits between the lines. If the lines run back-to-back
with nothing between them — or with only an operator between them — they are one
expression.

**Two calculations with the SAME steps go side by side, not stacked** (Elite,
3.2.CQ8, 2026-09-29). The lower and upper endpoint of an interval, each worked
the same way, were two centred expressions under two lead-ins. Elite: *"use a
basic table with two columns, placing the lower-endpoint calculation in one
column and the upper-endpoint calculation in the other, similar to the textbook
format. This will reduce unnecessary scrolling."* **This overrules the paragraph
above for that case:** separate expressions with their own lead-in are right for
two results discussed one at a time, but when the two follow the same steps, one
lead-in names both and a `data-table` holds them:

```html
For the lower endpoint, @Expression[6] …, and the upper endpoint, @Expression[7] …:<br />&nbsp;<table class="data-table"><caption>Number of Standard Deviations from the Mean at Each Endpoint</caption><thead><tr><th scope="col">Lower Endpoint</th><th scope="col">Upper Endpoint</th></tr></thead><tbody><tr><td>@Expression[17]</td><td>@Expression[18]</td></tr></tbody></table><br />
```

Each calculation stays ONE `\eqalign` expression per cell (the rule above still
holds inside the cell). `validate_format_b.py` warns
(`side by side in a two-column table`) on the lower/upper shape.

Note in JSON the `\\` line break is written `\\\\` — `\eqalign` is one backslash
escaped, the line break is two.

**Stored form: `<br />` inside `\eqalign` is NOT a defect.** The QB editor keeps
its source-box newlines as `<br />\n`, so a scraped `\eqalign` reads
`\eqalign{<br />\nline 1<br />\n\\<br />\nline 2<br />\n}`. The generated `mathml`
carries the same expression with real newlines and no `<br />`. Leave them alone.
Align the lines with `&` before the `=`.

### 5d. What the SME edits by hand — match it, don't re-litigate it
### (confirmed against 5.3.TB7-10 in QB, 2026-08-11)

A reviewer pass applies these, so author them in from the start:

| Convention | The reviewer's exact form |
|---|---|
| Auto-sizing parens | `P\left (X = \variable[VAR][B] \right)` — note the space after `\left` |
| Multi-line derivation | one `\eqalign{}` expression, `&` aligning the `=` |
| Single-char variable | `<var>X</var>` in statement, hint, solution AND every EE |
| Bare variable in prose | wrapped as its own expression — `@Variable.VAR[B]` becomes `@Expression[N]` |
| Rounding instruction | on the same line as the question, not its own paragraph — **and omitted entirely on a multiple-choice step, see §5e** |

### 5e. Two rules Elite confirmed in writing on 2026-08-21 (6.3.CQ5)

Both had been applied inconsistently across Chapter 6 because neither was
written down. They are not stylistic — Elite fixed them by hand and said so.

**1. No rounding instruction on a multiple-choice step.**

> *"The rounding instruction was included in the question even though it is a
> multiple-choice question. I removed the rounding instruction, as we generally
> do not include rounding instructions in multiple-choice questions."*

The student picks a printed choice; there is nothing to round, so the sentence
only adds noise and implies a free-response box that is not there. Delete it
from `questionStatement` **and** `questionTemplate`. A free-response step in the
same question still keeps its own instruction — the rule is per **step**, by
that step's `answerType`, not per question. (§4d already says a step's rounding
is the step's own; this is the same principle at the copy level.)

**2. `ShowPreviousStepAnswer` is `true` whenever a later part uses an earlier
part's answer.**

> *"If a subsequent part of the question uses the correct answer from a previous
> part, the 'Show Previous Step Answer' option should be set to Yes."*

Any step 2 phrased "Based on your probability…", "Using the value you found…",
"Based on your answer in Part 1…" qualifies — which is the whole CQ/RD two-part
pattern, so the default for a decision step is **Yes**. It lives in the step's
`metadata`, and it is per step: step 1 stays `false`.

Both are cheap to audit across a lesson:

```python
# rounding instruction surviving on an MC step
[s for s in q["steps"] if s["answerType"] == "multipleChoice"
                       and re.search(r"[Rr]ound", s["questionStatement"])]
# a later step that does not show the previous answer
[s for s in q["steps"][1:] if not s.get("metadata", {}).get("ShowPreviousStepAnswer")]
```

**What the reviewer does NOT fix is the technology block.** Converting those
formulas is the authoring side's job, and the trap is that a formula can be
"in the Expression Builder" and still be wrong — see the chip-vs-typeset failure
in `references/EXPRESSION_BUILDER_RULE.md`. A reference must be a **chip**
(`\variable[VAR][A]` / `<mtext>@Variable.VAR[A]</mtext>`), never the literal
words `\text{Variable}.\text{VAR}\text{A}`, which render as "Variable . VAR A"
and never take the iteration's value.

### 5f. The lesson 3.2 review — eleven rules that had nothing behind them
### (Elite, CQ2–CQ8 / RD1 / TB39 / TB40, 2026-09-18)

Ten review notes across ten questions. Three had a rule already
(`decimal-accuracy`, `tutor-header-wording`, `single-value-variable`). The rest
had **no check, no doc line and no reviewer item** — and every question they
were raised against had passed the gate at *0 errors, ready to load*. That is
the same shape as the 2.1 entry above, and it is why the registry exists.

| Finding | Rule |
|---|---|
| Spacing after the question | **No trailing spacing after the question ends.** A trailing break RUN, or a trailing `&nbsp;`, on `questionStatement` / `questionHeader` / `questionTemplate`. A *single* `<br />` is the house form after the Copy Data div and is not this defect. The `<br />&nbsp;` belongs to the GEE header alone (§1). |
| Tutor header | **The connector takes a comma** — *"You were asked to determine the median home price**,** for the following data."* The comma before `for the following` separates the ask from the information given to answer it. |
| Lists | **`<br />&nbsp;` is the spacer before a list**, exactly as before a panel `<div>`. §5b said it for `<div>`; `list-break-spacing` covered only what *follows* a list. The lead-in was the uncovered half. |
| Closing statement | **The closing statement quotes the option, verbatim:** `Therefore, the correct answer is: &ldquo;<option>&rdquo;` (colon after *is*: SETTLED 2026-10-14, see the closer block; the no-colon form this row carried from 2026-09-24 is retired) — the student is matching it against the choice on screen, so a paraphrase is worse than no closer. Whether to carry one at all is still `solution-closer`'s editorial call; this is its shape once it exists. Where the option ends in a period that period closes the sentence inside the quotes (§8, the 2.2 ruling); where it is a short noun phrase the period sits outside. |
| General error explanation | **On an MC step where EVERY incorrect option carries its own EE, the general error explanation is the short fallback** — it redirects, it does not explain. **Two sentences are approved and a check may not demand one:** §1's MC filler *"The answer you submitted is incorrect. Review your work and try again."* (SME 2026-08-05, scoped EXEMPT in the review rubric 2026-08-24) and Elite's *"You may want to check your work and try again."* (3.2.TB40). The defect is a body that explains. |
| Abbreviations | **A short form goes through `\minorm{}`** — `SD`, `CV`, `IQR`, `MAD` — the way `\miitalic{df}` carries degrees of freedom, so it is set as the maths it is rather than two capital letters in a sentence. |
| Subscripts | **A word subscript renders at full size** when it carries a variable placeholder in `<mtext>`: MathJax applies scriptlevel to `<mi>` and not to a text token substituted after the row is sized, so the MathML subscript matched the body text while the HTML `<sub>` beside it shrank. Write `<mi mathvariant="normal">`. |
| Letters in math | **An abbreviation inside an expression is `\minorm{SAT}` (`<mi mathvariant="normal">SAT</mi>`), never `\text{SAT}` (`<mtext>`).** Elite, 3.3.RD1, 2026-09-25: *"Whenever SAT and ACT are formatted in Math, screen readers pronounce each as a single word."* Measured with speech-rule-engine, MathSpeak (the default): `<mtext>SAT</mtext>` is read *"SAT"*, `<mi mathvariant="normal">SAT</mi>` *"upper S upper A upper T"*. The same glyphs render. **This supersedes** the line that used to end the Subscripts row, *"Not `\text{SAT}` from the Builder, which sizes correctly"*: that was about size only, and it steered the build to the form that is read as a word. Outside math the prose twin (`<span class="sr-only">S A T</span>`) still applies. |
| Thousands | **A display number over 9,999 carries a comma separator**, house form `10{,}000`. **A number under 10,000 carries none** — `1640`, not `1,640` — in a table cell, in prose, in an SVG label and in the figure's text description alike (Elite, 2.2.RD2, 2026-09-25: *"Values less than 10,000 should not include a comma separator"*). A builder that formats counts with `f"{n:,}"` gets this wrong for every four-digit value; format as `f"{n:,}" if n > 9999 else str(n)`. |
| Static text | **Text that is the same in every iteration is never a variable.** The EE closer *"You may want to check your work and try again."* sat at the end of three variable columns in 2.2.TB1-2; Elite: *"static information should not be written in a variable"* (2026-09-25). The column holds only what changes (the misconception sentence); the fixed closer is written into the option's `explainError` after the reference: `@Variable.VAR[I]<br /><br />You may want to check your work and try again.` |
| Lead-in to a list | **Text never runs straight into `<ol>`/`<ul>`.** One `<br />` and one `&nbsp;` go between the lead-in and the list: `…check the table for two things:<br />&nbsp;<ol>` (Elite, 2.2.TB5 hint and solution, 2026-09-25). The two-break form (`<br /><br /><ol>`) was already caught; the no-break form was not, and 72 BEG4 files carry it. |
| GEE list | **The points in a general error explanation are numbered, `<ol>`, never `<ul>` bullets** — restating the 2.4.TB21 rule in §lesson-2.4 findings (Elite, 2.1.RD2, 2026-09-24: *"present the content point-wise, not in bullet-point format"*). 23 BEG4 files still carry a `<ul>` GEE. |
| Later-part questions | **A later part never points back with "this".** Each part is read as its own question, so it names the quantity it is about: 2.2.TB7 Part 2 asked *"Which graph most directly gives you what you need to answer this?"* and Elite ruled "this" unclear (2026-09-25). It now reads *"Which graph most directly shows @Variable.VAR[N]?"*, where the column holds Part 1's quantity as a noun phrase (*the total enrollment in Statistics*). Chat wording such as *gives you what you need* goes too. |
| Later-part tutor header | **A later part's tutor header shows what THAT part shows.** When the shared setup carries a table and a later part asks about a chart of the same numbers, the part's tutor header carries the chart only: repeating the table is redundant, and the chart holds every value the part needs (Elite, 2.2.RD2 Part 2, 2026-09-28: *"Since the image represents the information already provided in the table in the Question Header, showing both is redundant."*). This narrows §1a's "copy `questionHeader`" for that case; it does NOT license dropping anything the part needs to answer. `tutor-shape-reworded` still warns on such a header; that warning is expected there and is not a defect. Full note: `references/TUTOR_HEADER_STANDARD.md`, "Exception: a later part that asks about a chart of the table". |
| Negatives | **A sign inside the number token** is read *"minus 1 period 71"*. The expression side has said this since 2026-08-26; the gap was hand-written MathML in a **variable cell** — 3.2.RD1's squared-deviation tables carried `<mn>-1.71</mn>` in every row. Lift the sign into its own `<mo>` inside a braced ORD row. |
| Ordinals | **An ordinal takes a spoken form.** It stays plain HTML per the Builder exception *and* still takes §0's twin — two rules that look like one, which is why the second went unwritten. A numeric ordinal reads as the word (*"fourth"*); a **variable** one reads *"i superscript t h"*. |
| Run-together names | `stdev` / `stdevp` take the twin, spoken **"S T dev"** / "S T dev p". The split that repairs `poissoncdf` does not apply — the pieces are not separate morphemes — so the run-together debt the dotted-name rule parks is discharged with a twin here. **Extended 2026-09-29 (Elite, 3.2.RD1):** when the name is written with its parentheses, `stdev()`, the twin speaks them too: "S T dev, open parenthesis, close parenthesis" (§4c). |

**The CO/MA finding is not in that table on purpose.** `acronym-spoken-letters`
already owned it; it was widened to name the `<place>, XX` shape rather than
registered twice. A second entry for one rule is failure mode (1), and this
document has been bitten by it before.

#### Two carve-outs on the thousands separator, and why they are measured

Neither is reasoned from the rule — both come from counting the bank on
2026-09-18, because the first draft of the fix was wrong:

- **A graded value, and a value shown as the number a TECHNOLOGY displays, stay
  bare.** 3.1.RD1's three bare figures are the answer-box values and the numbers
  each tool prints; a comma in the first breaks grading and in the second
  misreports the tool. Its data table already carries commas, so the question is
  consistent where a reader sees it.
- **An iteration-table cell writes a big number `1{,}947{,}792`, never the plain
  comma, and every expression holds that column as TEXT:
  `<mtext>@Variable.var[S]</mtext>`, never `<mn>@Variable.var[S]</mn>`** (ERROR
  `cell-braced-comma`, Elite 4.6.TB6/TB13, 2026-11-16). Proven live on 4.6.TB6: with
  the same `{,}` cells, `<mtext>` shows students `119,759,850` and `<mn>` shows
  `420{,}300{,}045`. Filling the table's student copy (SetMathML) does not fix it
  (tried as Writer v2.11.56, withdrawn). History: 2026-11-11 the cells went to plain
  commas, which Elite then flagged in the code. A column an answer box reads is exempt;
  a cell is never placed straight in prose.
  **A Copy Data table is the exception: its values stay bare numbers (`1498824`, no
  comma and no `{,}`)** so the paste works in R, Excel, SPSS and the other tools
  (Copy Data rule, 2026-11-12); a column that feeds both a data table and the math
  gets two columns, bare for the table and `{,}` for the math.

#### One thing for whoever writes the next checker

**`</ol></div>` is not a missing break.** A "text runs straight out of a list"
pattern that allows `<` after the close fires on every technology panel in the
bank — thirty-odd times in Chapter 3 alone, every one false. Require a letter or
an `@` after the closing tag, not any character.

### 5g. The author's standing rules for what students read
### (consolidated from her standing instructions, 2026-10-24)

These held in practice but were never written into the skill, so a helper's Claude
could not know them. Each one is the author's own ruling, dated.

1. **No table, figure or example numbers** in anything a student reads ("Table
   8.1.1", "Example 6.2.3"). Describe the resource: "the table of critical
   z-values". Those numbers change by edition; the bank is shared across editions
   and products (2026-09-24).
2. **Never use the word "rather"** in student text (or in messages to the
   author); say "not" or restructure ("qualitative, not quantitative").
3. **No "sit" / "sits"** for where something lies ("the mean sits", "the bubbles
   sit"). Use the book's terms: position, move, cluster, placed, lies (2026-10-15).
4. **Years are plain text** ("2025", a report titled "... 2026"), never an
   Expression Builder expression (2026-10-08).
5. **No "Thus, ..." sentence** (or "; thus, ...") that repeats the conclusion the
   closing "Therefore, ..." line already gives (2026-10-14).
6. **A step has either a hint or a Step-By-Step, never both** (2026-09-25,
   restated 2026-10-24). Never add a hint to a Step-By-Step step, not even to
   carry the technology link; the linked sentence goes in the hint only when the
   step has one (see `hawkes-qb-method-blocks`).
7. **A free-response GEE uses ONE structure (Elite, 2026-11-10; this OVERRULES the
   2026-10-16 "lists mistakes" wording, the 2026-11-02 "every free-response part has
   a list" bullet and the 2026-11-06 "rule first, then the list" shape).** Two
   shapes are allowed, never mixed:
   - **Definition form, the default for a part that is one calculation with one
     textbook formula** (a mean, one combination, one probability rule, the
     Complement Rule): the definition in the book's words, the formula centred on
     its own line, what each variable represents in THIS question, optionally one
     line on how to combine results, then "You may want to check your work and try
     again." No list, no "Remember that" reminder. Elite's own model (4.6.TB6):
     "A combination is a selection of objects from a group without regard to their
     arrangement. When order is not important, the following formula is used to
     calculate the number of combinations. [formula] In this formula, r objects are
     selected from a group of n distinct objects. Here, n is the number of
     violinists and r is the section size. Find the number of combinations for
     every acceptable section size, from the lower limit to the upper limit, and
     then add these counts to get the total." 5.2.CQ6 is the binomial model: "The
     mean of a binomial distribution is found with the following formula, where n
     is the number of trials and p is the probability of success."
   - **List form, only for a part with several distinct likely mistakes and no
     single formula** (a judgment, a reading of several values): "You may have made
     a mistake in one of the following:" then the numbered mistakes, then the
     closer. No formula and no "Remember that" line beside the list.
   A list next to a centred formula or a "Remember that ..." reminder is the
   defect Elite flagged on 4.6.RD1, RD2, TB6, TB13, 5.1.RD2 and 5.2.CQ7, CQ8,
   CQ11 ("mixes two structures"). WARN (`check_gee_one_structure`).
   Full shape: `hawkes-qb-authoring/references/EE_GEE_SBS_RULES.md`.
7a. **Error explanations guide to the method (Elite, 2026-11-05).** For a
   numerical question, each wrong-answer explanation says why the answer is
   incorrect AND how to reach the correct one: the formula or rule to use, on its
   own centred line. For a conceptual question, why it is incorrect is enough;
   add guidance when it can be given without revealing the answer. Never give the
   correct value (Elite, 2026-10-29). This overrules the earlier "the EE names
   the misconception, it does not prescribe the fix" for numerical questions.
7b. **Elite's 2026-11-05 notes, now checked by `validate_format_b.py`** (each was
   found again across Chapter 5, so they are general, not one-offs):
   - a formula or calculation inside a Hint or Solution sentence: put the
     formula, substitution and result on their own centred lines (5.1.RD1/RD3).
     Notation such as P(X = x) or n = 10 may stay in the sentence;
   - "X =" defining a random variable is Math (`X=` in the Builder); "the
     number of ..." stays plain text (5.1.CQ3);
   - "a @Variable" must read right in every version: no "a applicant" (5.1.CQ3);
   - substituted factors take `\cdot` (15·0.3²·0.7⁴, e^{−2.5}·2.5³), or they read
     as one number (5.2.CQ3);
   - a calculation that ends in a rounded value uses ≈; an exact one keeps =,
     with a per-version sign column when versions differ (5.2.CQ3);
   - no math in a technology card's title bar: it is invisible on the dark
     background (ERROR; 5.2.CQ3);
   - every Step-By-Step free-response step has its textBoxSize and settings,
     with Accurate To matching the answer's decimals (5.1.RD3);
   - a menu arrow (›) is paired with a spoken "then":
     `<span aria-hidden="true">&rsaquo;</span><span class="sr-only">then</span>`
     (5.2.CQ3, CQ9).
7c. **Elite's 2026-11-09 notes (Chapter 5, second round).** One had been flagged
   by the validator and shipped anyway, six had no written rule and eight had a
   rule nothing checked. Each is now a `validate_format_b.py` WARN unless marked
   *review*:
   - **Table spacing:** `<br />&nbsp;` before `<table>` and a single `<br />` after
     `</table>`, like a centred `<div>` (5.1.RD1, 5.1.CQ3, 5.2.RD1). Exception: in a
     tutor field whose header ends with the table, the `<br /><br />` after it is the
     Header/Body divider and stays;
   - **A table whose size changes by version is one variable column** holding the
     whole table (§4, baked table), never fixed headings plus a variable that adds
     the rest (5.2.RD1);
   - **A tutor header that repeats the table never says "the table above"**: in the
     tutor the table is below that sentence. Say "the distribution table" (5.2.RD1);
   - **Show the work, then state it:** each calculation (formula, substitution,
     result) is displayed first and the sentence stating the result follows, never
     "the expected gain is $31.90." and then the display (5.1.RD3). A Solution that
     states a value never skips the display that produces it: name n and p in
     notation, then the formula, substitution and result in one centred display
     (5.2.TB25 "mandatory", TB29) — *review* for the second half;
   - **A comparison the answer depends on gets its own centred line**
     ($16.00 < $170; $50.45 > $31.90) before the conclusion (5.1.RD1, RD3). Elite's
     own 9.4 CQ files compare a p-value with α in the sentence, so this stays a WARN;
   - **Substituted values are multiplied with a dot**, as the book writes them:
     50 · 0.2, not 50 × 0.2 (5.2.CQ6). Scientific notation keeps × 10ⁿ;
   - **A `\dfrac` renders at display size**: its MathML carries
     `displaystyle="true"` (an `<mstyle>` wrapper or the `\eqalign` table). Without
     it the GEE fractions looked small (5.4.RD2);
   - **One continuous calculation is one expression** (`\eqalign`): σ² = … and
     σ = √σ² stacked as two expressions in one `<div>` was flagged (5.4.RD2). Two
     separate results (spring and summer) stay two expressions;
   - **Free-response steps carry wrong answers too**, three from real mistakes where
     they exist, with feedback that shows the formula. A multi-box step does it with
     `textBoxes[]` on every answer and `frPattern` `multipleAnswers`, as 5.4.CQ2
     (5.4.RD2);
   - **A hint mentions technology once, as the link** (5.2.CQ11). Answer feedback
     keeps "technology" as plain text (§7b);
   - **A later part restates what it reuses:** "From Part 1, we know that the mean,
     np, is 10." before the substitution, and Part 3 states μ and σ before building
     μ ± 2σ (5.2.CQ6) — *review* now BINDING with a check: rule 19 (work a value out once);
   - **A hint never hands over the values or the answer's wording:** say what n and
     p are, not which numbers to multiply; say to find μ − 2σ and μ + 2σ, not the
     endpoints (5.2.CQ6); no hint sentence that matches the correct choice
     (5.2.TB29) — *review*: run the full-student audit on every lesson, not only
     threads;
   - **R function names are split in the MathML**, not only the TeX:
     `\text{p}\text{pois}` with `<mi>ppois</mi>` was still read "ppois" (5.3.RD2,
     RD3; 5.4.CQ7 `dhyper`). Write `<mi>p</mi><mi>pois</mi>`, as 5.2 writes
     `d binom` (Elite passed 5.2.CQ10). The `is unsplit` check now reads the MathML;
   - **A Solution ends with a full stop**, inside the closing quote:
     &ldquo;@Expression[2].&rdquo; (5.2.RD1). This was already a WARN and shipped:
     clear every WARN before a question goes to Elite.
7d. **Chapter 6 audit of Elite's notes (2026-11-09).** Of 295 items in 38 questions, 37
   were missing from the JSON and 25 of those were Elite's own live edits, which every
   sync from our JSON reverted. **"Issues fixed by Elite" are fixes WE must copy into the
   JSON the same day**, or the next sync undoes them; a "Fixed" reply is a claim to check
   against the file, not proof (the 10-06 replies said `Cdf.Normal` was spoken "dot"; ten
   files said otherwise). Now `validate_format_b.py` WARNs:
   - **A software name in plain HTML takes the spoken twin**, not only in MathML or
     `<code>`: an SPSS menu label `<b>Cdf.Normal</b>` / `<b>Idf.Normal</b>` is "Cdf dot
     Normal", a JMP file `DistributionCalculator.jsl` is "Distribution Calculator dot J S L",
     and a card title `Desmos · normaldist` is "normal dist" (6.2.RD1, 6.3.CQ3–CQ5, TB5);
   - **A single letter in a table heading or caption is `<var>`**: `<th><var>z</var></th>`,
     "the cumulative area to the left of `<var>z</var>`", "the row `<var>z</var>` = …"
     (6.2.CQ2/CQ10, 6.3.CQ3/CQ4, 6.5.CQ2). `method_blocks.py` wrote the bare form;
   - **Every tutor opener ends ", for the following information."** (TUTOR_HEADER_STANDARD
     rule 1; Elite added it by hand to 6.4.CQ2/CQ3/CQ6/RD1 and 6.5.CQ2/CQ5/CQ6);
   - **The Solution says "technology" once** outside the card ("Find it using a table or
     technology:"); "the table and technology give the same cutoff" was the repeat
     (6.4.CQ2/CQ3/RD2, 6.3.TB5). The availability note and the closing "Note: …" are exempt;
   - **No doubled spacing**: one `<br />&nbsp;` before a figure div, no `<br /><br />` before
     a card's `<style>`, nothing extra after the tutor divider (6.2.CQ2/RD1, 6.4.CQ3).
   *Review only (no check):* in technology steps name the variable or value, never the word
   "expression" (6.3.CQ3/CQ4); a figure's 0 must not look like the letter O (6.2.CQ2).
   **Two rulings, Hala 2026-11-09:**
   (a) **Units:** this ruling is RETIRED (2026-12-01). It was written too wide from two notes whose fixes were
   abbreviations (`ms`, `g`). The settled rule is §Units, units-form;
   (b) **A calculator command shows as the calculator writes it and is read word part, then
   abbreviation letter by letter** (REVISED 2026-11-17, Hala's ruling on Elite's
   6.5.CQ2_compare note: "normalcdf is being read as a single word. It should be read as
   normal C D F"). The one-name `\minorm{normalcdf}` of 2026-11-09 (from Elite's 6.2.CQ9 and
   6.4.RD4 edits) fixed "only normal is heard" but is read as one word, so it is retired.
   The goal is the same in all three notes: the student hears the whole name.

   | shown | math (value) | read |
   |---|---|---|
   | normalcdf, normalpdf | `\minorm{normal}\text{c}\text{d}\text{f}` | normal c d f |
   | binompdf, binomcdf | `\minorm{binom}\text{p}\text{d}\text{f}` | binom p d f |
   | poissonpdf, poissoncdf | `\minorm{poisson}\text{c}\text{d}\text{f}` | poisson c d f |
   | geometpdf, geometcdf | `\minorm{geomet}\text{p}\text{d}\text{f}` | geomet p d f |
   | tcdf, Fcdf, &chi;&sup2;cdf | `\text{t}`, `\text{F}` or `\chi^{2}`, then `\text{c}\text{d}\text{f}` | t c d f, F c d f, chi squared c d f |
   | invNorm, invT | `\minorm{inv}\text{Norm}`, `\minorm{inv}\text{T}` | inv Norm, inv T |

   MathML: the word part `<mi mathvariant="normal">normal</mi>`, each letter its own
   `<mtext>c</mtext>`. Nothing changes on screen. Measured with speech-rule-engine 4.1.4,
   MathSpeak and ClearSpeak: a single `<mi>` letter with mathvariant normal is read "normal c",
   and a mixed-case `<mi>Norm</mi>` is spelled "upper N o r m", which is why the letters and
   `Norm` are `<mtext>`. **Plain HTML** (a card header): the twin speaks the same words, "normal
   C D F", "inv Norm". **R names still split** after the first letter (`p norm`, `d binom`,
   §7c). `validate_format_b.py` WARNs on the one-name form (`check_calculator_name_spoken`).
7e. **Elite's notes of 2026-11-10 and 2026-11-11 (Chapters 4-5).** Now `validate_format_b.py`
   WARNs unless marked *review*; each check fires on the version Elite flagged:
   - **The hint gives the formula the Solution uses**, centred, with what each letter
     stands for, then the direction (5.1.RD2: no formula for the mean, variance or SD;
     4.6.RD1 Step 3: name classical probability, P(E) = n(E)/n(S), and say what n(E) and
     n(S) are here). The check catches a hint with no formula; a hint that gives some
     formulas but not the one the Solution relies on (4.6.TB13's n! for arranging) is
     *review*;
   - **A rule appears the same way in every tutor part**: the hint, the Solution and the
     general error explanation give the same formulas (4.6.TB13) — *review*;
   - **X is defined and named binomial before a binomial formula**: "Let X be the number of
     sales closed in 10 calls. X is a binomial random variable ..." ("The mean of a binomial
     random variable is" names the rule, not X). Once a part says it, later parts may build
     on it (5.2.CQ6, TB25);
   - **A probability line starts P(E) =**, as the formula does, never a bare "P ="
     (4.6.TB6, TB13);
   - **A combination is worked, not just stated**: formula, substitution, cancelled
     factorials, result — n(S) = ₃₇C₆ = 2,324,784 alone was flagged (4.6.TB13). A count
     carried over from an earlier part ("Part 1 also found ...") is a restatement;
   - **A distribution's mean and variance with many values go in a calculation table**:
     columns x, P(X = x), x · P(X = x), x² · P(X = x), a Total row, then μ, σ² and σ from
     the totals in one display — not long expanded sums (5.1.RD2);
   - **A sentence never states a value before the display that produces it**: "The company
     collects the premium for a full year, $216." then 12($18) = $216 was flagged (5.1.RD3);
     the §7c check now catches any sentence ending in the value, not only "is ...";
   - **An expression is never written as tagged letters**: `<var>N</var> &minus;
     <var>n</var>` is the expression N − n, built in the Builder (5.4.RD2);
   - **nCr is spoken one way in the whole item, "n choose r"**, the TI-84 command included
     (4.6.RD1, RD2). This replaces the §0b table's "n C r" for the command;
   - **Name the values in notation before the substitution** (n and r; n(S) and n(E) from
     Part 1), and **a later part computes with the value it restates** — use the Part 1
     mean in place of np rather than recomputing it (4.6.RD2, 4.6.TB6, 5.2.CQ6) — *review*;
   - **A general error explanation has one structure** (definition and centred formula, or a
     list, never both) — already checked since 2026-11-10 (5888d95).
7f. **Before a chapter goes to Elite, check it against the approved team content rules**
   (`references/TEAM_CONTENT_RULES_APPROVED_2026-11-10.md`), not only the validator. The
   Chapter 7 pre-review audit (2026-11-11) found 31 of 32 questions breaking an approved rule
   while the validator showed 0 errors, mostly from shared templates. `validate_format_b.py`
   now WARNs on the mechanical ones: **C4** the multiple-choice closing line has the colon
   and the quoted option; **D1** the correct option is not clearly the longest; **C10**
   wrong-choice feedback opens "Remember that ..." (not "The answer you submitted is
   incorrect."); **B8** two accepted answers are both in the Therefore line (a second accepted
   value is stored `isCorrect: false, credit: 100`); **D7** no column holds the same value in
   every version. The rest needs a read of every version row, one lesson at a time: A7-A10
   (sources, topics, names, roles), the section's conditions and "less than 5% of the
   population", C3, C5, C6, C8, D3.
8. **Tables are read caption first**, then the column and row headings, then the
   highlighted value. When the caption and the summary say the same thing, keep
   the caption and remove the summary (2026-10-14).
9. **SVGs:** when the title and the description say the same thing, drop the
   title (2026-10-14).
10. **The section is not a judgment call.** A question belongs to the lesson whose
   objectives and exercise pages it matches (2026-10-08).
11. **Normal models: each standard deviation is at most 1/3 of its mean**, so the
   normal model is appropriate (2026-10-17).
12. **Critical value 2.576 in BEG, 2.575 in DBS and DIS.** The BEG authors are
   changing the book's table value to 2.576; the DBS and DIS books stay on 2.575
   (2026-10-20).

### 6. UUIDs
RFC 4122 v4 (`uuid.uuid4()`) on `questionId`, every `variables[].id`,
`expressions[].id`, `visuals[].graphId`. Non-UUID -> 400.

### 6a. The component-vs-SVG decision — DECIDED FOR CHAPTER 6: stay on SVG
### (2026-08-18, after converting 17 questions and reverting all of them)

Chapter 6.2 and 6.3 were converted to QML curves and then **converted back**. The
component works and the conversion was clean — 63 KB → 12 KB per question, one
parameterised graph instead of ten baked figures. It was reverted for one reason:

> **The component cannot draw an axis name.** Elite asked for the horizontal axis
> to be labelled `z` on CQ4–CQ9. A hand-cut SVG does it with one `<text>`; the
> component has no slot for it. Both candidate mechanisms were tested live and
> ignored: `<axiscaption>` inside `<curvebaseline>`, and a `<grid><axis>`
> `<horizontal><variable>z</variable>` block copied from the statcurve test files
> (`beg3_6_1_statcurve_*`), with `<visible>` both false and true.

**Do not re-litigate this without new information from Elite.** The trade is:

| | SVG | component |
|---|---|---|
| axis name (`z` / `x`) | yes | **no** |
| ids + `aria-describedby` migration | 1,093 figures to migrate | none — no ids at all |
| description | hand-written, drifts | generated from the geometry |
| size | ~60–300 KB/question | ~12–50 KB |
| per-iteration figures | one baked SVG each | one parameterised graph |

The QML versions of all 17 are preserved as `*.json.qml_version.bak` beside each
file, so the decision is reversible without redoing the work.

**Hand-written descriptions drift — that is the cost of staying on SVG, and it is
not theoretical.** Reading the shaded path's x-extent against the tick positions
found three questions whose descriptions contradicted their own figures:
6.3.CQ3 and 6.3.CQ6 said "the area to the left of the boundary" for regions that
actually run from the lower boundary to the upper one (9 of 20 iterations), and
6.2.RD1 said "the region beyond 20 minutes" for a left tail (3 of 8). Chasing that
mismatch is what surfaced the 6.3.RD1 content error below.

### 6b. Before hand-cutting a bell curve — the QML component draws them
### (tested live in QB 2026-08-18; control was Team Elite's 6.2.CQ1)

A normal curve with a shaded area does **not** have to be a hand-cut SVG. The
platform's QML curve component draws it, and Elite ships 33 of them in
`BEG_4e_6_2_CQ1_elite.json`. `<distribution><type>z</type>` honours `<mean>` and
`<standarddeviation>`, so **raw-score curves work too** — mean 100 / sd 15
verified on screen. 360 of the bank's 1,093 figures are of this kind.

A component-drawn curve carries **no ids and no aria attributes**, so none of the
`aria-describedby` migration applies to it.

#### Use the `visuals[]` + `@Graph[n]` route. Verified working 2026-08-18.

**The pattern to copy is `BEG_3e_6_2_PCN01_writer.json`** (and PCN02–04), not
Elite's 6.2.CQ1. Both ship, but the PCN form is the documented one
(`hawkes-qb-authoring/references/GRAPH_BUILDER_SCHEMA.md`), it is parameterised,
and it is the only one that expresses a left tail.

```json
"visuals": [{
  "type": "graph", "index": 0, "graphId": "<uuid>",
  "ariaLabel": "Standard normal curve with the area to the left of z shaded.",
  "content": "",
  "xml": "<graph>…</graph>"
}]
```

```xml
<graph><isqagraph>true</isqagraph>
  <curvebaseline><size>small</size>
    <xgutter><left>15</left><right>15</right></xgutter>
    <ygutter><top>15</top><bottom>25</bottom></ygutter>
    <minvalue>-4</minvalue><maxvalue>4</maxvalue>
    <labels><label><value>-4</value></label>
            <label><value>0</value><text></text></label>
            <label><value>4</value></label></labels>
  </curvebaseline>
  <curveobjects><curve><usedescription>true</usedescription>
    <distribution><type>z</type><mean>0</mean><standarddeviation>1</standarddeviation>
      <stroketype>default</stroketype></distribution>
    <areas><areaundercurve>
      <name>Area Left of Z</name>
      <start>-Infinity</start><startlabelposition>center</startlabelposition>
      <end>@Variable.VAR[G]</end><endtext>@Variable.VAR[G]</endtext>
      <endlabelposition>center</endlabelposition>
      <areatext></areatext>
      <shadestyle>first</shadestyle><usedescription>true</usedescription>
      <interactiverole>norole</interactiverole>
    </areaundercurve></areas>
  </curve></curveobjects>
</graph>
```

Referenced from a tutor field as **`@Graph[0]`** — *not* `@Variable`:

```html
<p class="text-center">@Graph[0]</p>
```

**Six rules, each of them a page that hung or drew nothing first:**

1. **NO MathML anywhere in the XML.** Every value is plain text — `<minvalue>-4</minvalue>`, `<mean>0</mean>`, `<end>@Variable.VAR[G]</end>`, `<name>Area Left of Z</name>` with no `<script>`/CDATA wrapper. Wrapping numbers in `<math><mn>…</mn></math>` produces `<text> attribute x: Expected length, "NaN"` in the console and the curve does not draw.
2. **`-Infinity` and `Infinity` are the tail bounds**, plain text. Omit `<starttext>` when the start is `-Infinity`.
3. **Parameterise with `@Variable.VAR[X]` inside the XML** — one graph definition serves every iteration. Do **not** bake one graph per row into a variable cell.
4. **Never write `@Graph[n]` in prose.** It is substituted anywhere it appears, so a sentence describing it renders a second copy of the graph.
5. **`<areatext>` is the value written inside the shaded region.** The PCN template carries `?` because those questions ask the student to find the area. Leave it **empty** unless the figure is meant to pose that question — §7's no-answer-giveaway rule applies here too.
6. **Multi-panel figures are several graphs with the operator between them**, outside the XML — exactly as §7 requires: `<p class="text-center">@Graph[0]<math><mo>=</mo></math>@Graph[1]</p>`.

**Raw-score curves: set the real `<mean>` and `<standarddeviation>`.** Verified
with mean 100, sd 15, viewport 40–160 — renders at normal size on the `visuals[]`
route. Do **not** draw a standard normal and relabel the ticks: the generated
description reports the *geometry*, so a relabelled figure would show 40/100/160
on screen while telling a screen-reader user the mean is 0. That is the sighted
and non-sighted versions disagreeing — the failure the SME called indefensible on
6.2.CQ2.

#### Converting an existing SVG question — the recipe (worked on 6.2.CQ3)

Ten hand-cut SVGs collapse to one parameterised graph. **63.5 KB → 11.6 KB.**

1. **Work out what the figure shades**, per iteration, from the existing sr-only
   descriptions — not from the first iteration alone. 6.2.CQ3 shades *between the
   mean and the marker*, and the marker is **negative in 4 of its 10 iterations**.
2. **A two-sided region needs two bound columns**, because one static XML cannot
   swap start and end per iteration. Add `lower` and `upper` as
   **ASCII-signed** values: `('0', z)` when z > 0, `(z, '0')` when z < 0.
   *Do not reuse an existing signed column* — the display columns store their
   minus as U+2212, which will not parse.
3. **Add two more columns for the bound LABELS**, blank for whichever end sits at
   the mean. Otherwise the two labels print on top of each other — 6.2.CQ3's first
   pass rendered `−0.900`, which is `−0.90` and `0` collided. The axis `0` label
   is already empty in the house template, so blanking the bound loses nothing.

   ```
   J = lower value   K = upper value   L = lower label   M = upper label
   iter 1   0      1.30      ''       1.30
   iter 2  -0.90   0        -0.90     ''
   ```
4. **Swap the figure reference** `@Variable.VAR[X]` → `@Graph[0]` and **drop the
   SVG column**.
5. **Assert before shipping**: no `<svg>` left, no MathML in the XML, exactly one
   `@Graph[n]` per figure, iteration count unchanged, answers and credits
   unchanged, scenario columns byte-identical, no orphan columns. Check orphans
   against **both** `@Variable.VAR[X]` and `\variable[VAR][X]` — the expressions
   use the LaTeX form and a naive sweep reports false orphans.

#### Four traps that only appear on real questions

1. **The variable is not always called `VAR`.** Lesson 6.2 uses `VAR`, 6.3 uses
   `V`, 6.3.CQ1 uses `BEG4e`. Read it from `variables[0].name`; a hard-coded
   `VAR` silently matches nothing and the conversion writes a file with zero
   graph references.
2. **Past 26 columns the names go Excel-style — `Z` then `AA`.** 6.3.TB5 has 27
   columns before conversion and 30 after. `chr(65+i)` produces `[`, `\`, `]`,
   which look plausible in a diff and break every reference.
   ```python
   def cn(i):
       s=''; i+=1
       while i: i,r=divmod(i-1,26); s=chr(65+r)+s
       return s
   ```
   Match references with `\[(\w+)\]`, not `\[(\w)\]`, or `AA` parses as `A`.
3. **The graph needs ASCII, the prose needs U+2212 — they cannot share a
   column.** 6.3.RD1's boundary column holds `−10`; fed to `<end>` the component
   drops the sign, prints `10` and shades nothing. Add a separate ASCII column
   for the graph and leave the display column alone.
4. **Trust the geometry, not the sr-only text.** 6.3.CQ3 and CQ6 describe some
   iterations as "the area to the left of the boundary" when the shaded path
   actually runs from the lower boundary to the upper one. Read the fill path's
   x-extent and compare it against the tick-label positions; the descriptions
   were wrong in 9 of 20 iterations.

**A figure referenced from several tutor fields is fine.** 6.3's questions cite
the same figure from the question header and from all six tutor fields; the
header renders alongside the tutor and nothing collides. The one-per-field limit
is what matters, not one-per-question.

#### What the screen reader actually says (NVDA, 2026-08-18)

```
Probability distribution curve.
A normal distribution curve drawn from -4 to 4 using a mean of 0
  and a standard deviation of 1.
Area left of z.
The area under the curve to the left of the value labeled 2.00 is shaded
  and labeled <areatext>.
```

- **The description is generated and it is good** — range, mean, standard
  deviation, which side is shaded, the boundary value. Because it comes from the
  geometry it cannot drift out of sync with the picture, which is the failure mode
  of every hand-written sr-only description in §7.
- **`ariaLabel` on the visual is NOT read.** The component's own text wins. Do not
  rely on it to carry anything the student needs.
- **`<areatext>` IS read aloud**, as the "and labeled …" tail. Leave it empty
  unless the figure is deliberately posing the question — otherwise it announces
  the answer.
- **`<name>` becomes the area's spoken heading** ("Area left of z"), so write it
  as a phrase a listener would want, not a code.

> **The variable-cell form (Elite's 6.2.CQ1) is the other dialect and it is worse.**
> It bakes one MathML-heavy graph per iteration into a variable column, cannot
> take `-Infinity`, and **renders a blank white Solution tab on first view** until
> the student navigates away and back — reproduced on Elite's own shipping
> question. The `visuals[]` route does not have that defect. Do not copy CQ1.
>
> Its canvas also scales with the data range rather than the container: a viewport
> of 40–160 (span 128 instead of 8) rendered at **8580 × 4340 px**, which reads as
> a blank page because you are seeing one corner of it. Keep the geometry
> standard-normal and relabel the ticks if raw-score numbers are wanted.

Two things the component does **not** do: it draws **no axis name** (`z` / `x`),
so §7's axis-label rule has no equivalent; and nobody has yet read its
`usedescription` output with a screen reader, which is what decides whether the
SME's description rules are met or replaced. Full write-up:
`QML_curve_component_findings_2026-08-18.md`.

### 7. SVG bell curves

> **BINDING, 2026-08-13 — build the figure with `scripts/house_figure.py`.**
> Do not hand-author a bell curve and do not patch a shipped one. The house
> geometry is now known exactly, read out of live Hawkes markup, and every
> formula reproduces the shipped coordinates to the last decimal. Six patching
> scripts are marked WITHDRAWN in `scripts/`; each introduced a defect the
> previous one had not. Full spec: `references/FIGURE_STANDARD.md` §0.
>
> ```
> x(z) = 127.5 + 28.125·z      canvas 255 × 175, axis y = 150 from x = 15 to 240
> y(z) = 148 − 135·exp(−z²/2)  tick to y = 153.375, label <text y="162.875"><tspan dy="5.5">
> area value  y = (y_curve(x_mid) + 152) / 2, centred in its region
> shallow region → leader (y_curve+152)/2 up to 2·y_curve−146, label 9.5 above
> type 10px Arial
> ```
>
> **The four rules that fix the Chapter 6 complaints:**
>
> 1. **NO dashed cut-off lines.** The shaded region's own vertical edge marks
>    the cut-off. Four repair passes chased "the value overlaps the line"; the
>    house draws no line to overlap. (A dashed *mean* line is likewise gone.)
> 2. **Operators live OUTSIDE the SVG** — `=` and `−` as MathML between panels,
>    never `<text>` inside a wide canvas. Chapter 6's `font-size="20"` operators
>    against 10px labels are literally the "maths displayed in a large font"
>    complaint.
> 3. **Three panels = three separate 255×175 SVGs.** Not one wide canvas with
>    `translate()` groups.
> 4. **The mean label is CONDITIONAL** — printed when it clears the nearest
>    cut-off label, omitted when it does not. Both states occur in one shipped
>    figure set. Neither "always" (which produced 382/400 and 902/1050) nor
>    "never".
>
>    **But a dropped label is a defect to resolve, not a state to ship**
>    (SME, 6.2.CQ2 and 6.3.CQ3/CQ6, 2026-08-17). "The mean is missing from the
>    axis" came back as a review item, and the honest reading is that the
>    conditional is a *collision guard*, not permission to omit the mean. When
>    it fires, do one of these — never just let it drop:
>
>    - **Retarget the data** so the labels clear. 6.2.CQ2 moved the lower
>      cut-off in 4 of 8 iterations (902→810, 471→445, 204→192, 382→344) and
>      recomputed the z-values, areas and answers.
>    - **Move the mean off the tick row.** 6.3.CQ3 and 6.3.CQ6 put the mean
>      within ~0.2σ of a boundary, where no tick-row layout can hold both.
>      Boundaries keep the tick row; the mean is labelled at the top of the
>      dashed line it already had. Nothing can collide up there.
>    - **Whichever you choose, the sr-only description must match.** Those two
>      questions dropped the mean *or* the lower boundary depending on which
>      way the crowding fell, while the description went on saying "the
>      horizontal axis is marked at 120, 123, 129". A sighted student and a
>      screen-reader student then get different information, which is the part
>      that makes it indefensible rather than merely untidy. Generate the
>      "marked at" list from the labels actually drawn.

Gaussian path, **area-normalized heights** (wider = shorter).
**No answer-giveaway labels** (don't print the percentage/area the student must
find).

> **A label drawn on a figure is formatted the same way everywhere it is
> referenced.** (Elite, 6.4.CQ4, 2026-08-30.) *"If variables such as V₁ and V₂
> are used in the graph with Math formatting and subscripts, they should be
> formatted the same way wherever they are referenced in the solution text.
> Currently they are written as plain text without subscripts."*
>
> The two halves take different mechanisms, because §7 forbids `<math>` inside
> an `<svg>`:
>
> | where | form |
> |---|---|
> | on the figure | `<text …>V<tspan dy="3.5" font-size="9.5">1</tspan></text>` |
> | in the solution prose | an Expression Builder ref — `V_{1}` / `<msub><mi>V</mi><mn>1</mn></msub>` |
> | in the sr-only description | words: "V subscript 1" (§0's subscript row) |
>
> A figure that draws `V₁` while the text beside it says "the marks V1 and V2"
> is the defect. Check the description too — it is the third place the same
> label appears, and the one most often left behind.

> **A tick label names the quantity the surrounding prose reasons about.**
> (Elite, 6.4.CQ5, 2026-08-30.) The Solution read *"The two scores are 75.4 and
> 124.6. Each is 24.6 IQ points from the mean of 100 — one below, one above —
> which confirms the symmetry argument. The marks on the curve are mirror
> images across the mean."* — above a figure whose ticks read `5th`, `100`,
> `95th`. The ranks are not what the sentence compares, so the picture showed
> none of the symmetry it claimed. Ticks now read `75.4  100  124.6`.
>
> **The giveaway rule does not conflict**, because it is scoped by *where the
> figure appears*: CQ5's figure is referenced only from the Solution, never the
> stem, so the values are shown after the student has answered. Check that
> before adding any value to a figure — in a stem, the same label would be the
> giveaway defect.
>
> **But position WITHIN the Solution matters too** (SME, 6.4.RD5, 2026-09-02):
> *"this graph is placed in the wrong spot since it carries the solution — it
> needs to be at step 3 not 1."* A Solution-only figure is safe to label, yet a
> figure drawn under **Step 1 "Picture the distribution"** while carrying the
> cutoff that **Step 3** derives hands over the conclusion before Steps 2 and 3
> do any work. **A figure labelled with a derived value belongs at the step that
> derives it**, with the lead-in after the conversion — "The cutoff now sits on
> the axis, with the lowest 15% shaded to its left" — and Step 1 keeps its
> sentence about which tail, minus any "as shaded below".
>
> This is a property of the Step 1/2/3 critique template, not of one question:
> a Chapter 6 sweep found it in **4 of the 6 RD questions in 6.4** (RD3, RD4,
> RD5, RD6) and nowhere else in 37 figure-bearing questions. **How to check:**
> compare the step the figure sits in against the step that first references the
> column whose value the figure draws, counting anything in `questionStatement`
> *or* `questionHeader` as given. Omitting the header inflates this from 3 hits
> to 13 — every question whose setup lives in the header reads as if its given
> mean were derived.
>
> **And read a "not marked / no label" finding twice.** All three of Elite's
> figure findings on CQ5 — no axis label, both values not marked, both values
> not mentioned — looked stale: the axis label was present in all 8 figures,
> both percentiles were marked, and the description named both. The scrape was
> byte-identical to `git HEAD`. The real reading was that the **wrong
> quantity** was labelled, which makes all three one finding. A missing-element
> reading would have sent someone to re-cut 8 figures in the wrong direction;
> §4c-bis's "diff the content" is what stopped that.

> **Measure figure contrast at authoring time — no scanner will do it for you.**
> WAVE reports "no contrast errors" on every SVG figure in the bank and always
> will; its own Contrast tab says it cannot measure inside images. Measured on
> 6.2.CQ2 (2026-08-13), the palette was fine for *text* but the shaded region
> against the pale band was **1.53:1**, and against white **1.75:1** — under the
> 3:1 that WCAG 1.4.11 requires of a graphical object needed to understand the
> content. "Which area is shaded" *is* the content.
>
> So **a shaded region always carries a stroked boundary**, never a fill
> difference alone — that also satisfies 1.4.1, since colour stops being the
> only cue. `house_figure.py` does this (`#173a63`, 6.60:1 on the fill, 10.11:1
> on the band). Targets: **4.5:1** for label text, **3:1** for the curve, the
> axis and every region boundary.

- **EVERY bell curve names its axis, at the far right END of the axis line,
  vertically centred ON that line.** (SME, 6.2.CQ2, 2026-08-17. This supersedes
  the 2026-08-14 rule below it on both counts — read the history before
  arguing with either.)

  ```
  standard-normal axis (ticks are z values)   -> italic z
  raw-score axis (ticks are the scenario's own units: 755, 900, 1096) -> italic x
  baseline = axis_y + 0.36 × font-size        (centres the glyph on the line)
  x        = a little past the end of the axis, inside the canvas
  ```

  **Checker (fixed 2026-09-25).** Until this date `validate_format_b.py` still
  carried the 2026-08-05 warning *"bell curve still carries the retired axis
  label — remove it"*, the opposite of this rule. It only stayed quiet because
  the labels put `class` before `x`. It is gone; the checker now NOTES a bell
  curve with no `qbx-axislabel` and no italic x. Since 2026-10-01 a worded
  title below the tick row no longer silences that note (see the reversal
  below), and the figure test matches the word "bell" only as a whole word, so
  `aria-labelledby` no longer makes every bar chart look like a bell curve.

  Tag it `class="qbx-axislabel"`. That is not decoration: an audit that looks
  for "a bare `z` or `x` text" cannot tell the axis label from the **unknown
  cut-off marker** (below), and will report both a false positive and a false
  negative on the same figure. The class makes it unambiguous.

  **Two rules this REVERSES, and why.**
  - *"On the same baseline as the tick labels, so it reads as one row with
    them"* (2026-08-14) — no. It goes on the **axis line**, level with the axis
    itself, the way an axis-end label is drawn everywhere else. The earlier note
    called a `z` at `y="107"` "level with nothing"; on the 300×150 panel whose
    axis is at `y=104`, that was very nearly right and the tick-row placement
    was the defect.
  - *"A raw-score curve gets **no** axis label"* (2026-08-14) — no. It gets an
    italic **`x`**. Labelling it `z` would still be false, which is why the
    symbol changes with the scale, but an unlabelled axis is a finding in its
    own right. 172 raw-score curves in Chapter 6 were labelled on 2026-08-17.

  **Two carve-outs, both about not saying the same thing twice.**
  - **A bold italic `x` already marking an unknown cut-off tick** — 6.4.CQ2 /
    CQ3 / RD1 / RD2. Adding an axis `x` puts the same glyph on the same line
    meaning two different things, which is worse than the finding it fixes.
    Leave those alone; the description already names the cut-off. 40 figures.
  - **A worded title below the tick row does NOT replace the axis-end `x`**
    (Hala, 2026-10-01; this REVERSES the earlier carve-out that said "a named
    quantity beats a bare `x`"). Keep the worded title (*"SAT score"*,
    *"Lifetime (hours)"*) where it is, below the tick row, AND put the italic
    `x` at the far right end of the axis line. The earlier carve-out let
    3.2.CQ8 ship with the axis end empty after Elite's *"No horizontal label for
    the SVG"* (2026-09-25); Hala flagged that empty spot on 2026-10-01. Fixed
    that day: 3.2.CQ8 (10 figures), 6.1.CQ2 (20), 6.1.CQ3 (20), 6.1.RD1 (8),
    6.1.RD2 (8).
    Only exception: a title that already reads *"x = ..."* with an italic `x`
    (6.5.CQ2's *"x = number of defective items"*). A second `x` at the axis end
    would say the same thing twice, so leave it.
    Judge the title by **position**, not by text: a title sits BELOW the tick
    row. Testing on content alone wrongly caught 6.4.CQ6's *"current"*, which
    labels a curve half way up the figure.

  **A worded axis title is not a substitute on a standard-normal panel.**
  6.2.CQ3–CQ10 carried *"standard deviations from the mean (z)"* under the axis
  plus a *"mean (z = 0)"* callout. Both are gone as of 2026-08-17: the bare `z`
  names the axis, the `0` tick names the mean, and the callout was a second
  label for something already labelled.

  - **The label needs its own right margin — widen the canvas, don't crowd the
    end tick.** The house 255×175 panel puts the axis at x=15→240 and the
    end-of-axis tick label (`4`) at x=240, leaving 15px. A label dropped at
    x=248 renders as "4 z", which is the label-collision defect under another
    name. Widen that panel to `viewBox="0 0 272 175"` / `width="272"` (nothing
    else lives past x=240) and place the label at x=252, baseline y=153.6.
    On the wider tutor panels the end tick is far from the edge and no widening
    is needed. Re-render and LOOK at it — a collision here is one glyph wide and
    no validator sees it.
  - Applies to **every** panel in the question, including the multi-panel
    subtraction figures baked into their own variable column. On 6.2.CQ2 the
    first pass labelled the three tutor curves and missed the 24 panels in the
    three-panel column entirely — same rule, different column.
  - Chapter 6 draws these with **four** generators (255/272×175 and 300×150
    house panels, 460×256, 520×226, 440×200, 560×296). Each needs its own
    geometry constants; only the house one comes from `house_figure.py`. Do not
    assume the figure in front of you is a house panel.
- **The numbers drawn on a figure are Math, not plain text.** *(Elite, BEG 4e
  6.2.CQ2–CQ4 and 6.4.CQ2, CQ3, CQ6, RD1–RD3, 2026-08-12 to 09-02: "The
  numerical values shown on the graph should be formatted using Math notation
  rather than as plain text"; again on 7.1.CQ8, 2026-12-03. Made the default
  2026-12-03, Hala: "Yes, update the rule".)* Every tick number, cut-off,
  area value and `z = …` label on an axis, curve, bar or dot plot is
  `<foreignObject>` → XHTML `<div>` → `<math>` (the form below,
  FIGURE_STANDARD §5a). Only words stay plain text: the axis name
  (`qbx-axislabel`), legend and category words, and a label that is only a
  year (years are never math, Hala 2026-11-24). The `<title>` and the sr-only
  description stay plain text.
  - **How:** `scripts/svg_math_labels.py` converts every number label in a
    figure (`mathify(svg)` in a build script; `python svg_math_labels.py
    FILE.json --write` on a built file). `house_figure.py` already returns its
    panels converted. Draw the figure with plain `<text>` first, check the
    collisions on it, then convert as the last step.
  - **Enforced:** `validate_format_b.py` reports a number drawn as plain
    `<text>` in a figure as an ERROR (`check_figure_numbers_math`).
  - **Why it was missed:** Chapter 6 was converted on 2026-10-28 (QB-source
    `fix_ch6_figure_math_2026-10-28.py`, 1,161 labels), but this section still
    said "plain `<text>` remains the default", the generator still drew text
    and no check looked. Chapters 2–4 and 7.1.CQ8 shipped plain-text numbers
    and Elite flagged 7.1.CQ8 again.
- **A BARE `<math>` inside an `<svg>` draws nothing. Wrapped in a
  `<foreignObject>`, it renders — verified live in QB, 2026-09-02.**
  SVG is its own namespace; MathML is foreign content there and needs a
  `<foreignObject>` wrapper. Without one the browser draws **nothing** — the
  source looks perfect and the screen has a hole where the number should be.

  > **REVISED 2026-09-02.** This rule used to read "NEVER put `<math>` inside an
  > `<svg>`; a figure label is plain text", which over-generalised from the
  > 6.2.CQ3 defect below. A four-way test question was loaded into QB with the
  > same number rendered four ways in one figure:
  >
  > | | form | result on screen |
  > |---|---|---|
  > | A | `<math>` directly inside `<text>` | **blank** — the CQ3 defect, reproduced |
  > | B | `<foreignObject>` → `<math>` | renders |
  > | C | `<foreignObject>` → XHTML `<div>` → `<math>` | renders |
  > | D | plain `<text>` (control) | renders |
  >
  > QB's sanitizer strips neither `<foreignObject>` nor `<math>`. **C is the
  > house form** — the XHTML `<div>` is the only one of the two that takes a
  > `style` attribute, and `foreignObject` ignores `text-anchor`, so the `<div>`
  > is also what does the centring. See `references/FIGURE_STANDARD.md` §5a for
  > the geometry, sizing and collision rules.
  >
  > **Word export does not constrain this.** Print and Word cover
  > student-facing content only (§4b, "Test scope follows the field"); a figure
  > referenced from `solution` never reaches an export, so whether a rasteriser
  > keeps `foreignObject` is moot for tutor figures. Check the field before
  > raising it — that caveat was wrongly cited as a blocker across four
  > questions on 2026-09-02 before anyone checked which field the figure sat in.

  This one defect produced three separate reviewer items on 6.2.CQ3:
  *"the mean label displays `mean (z = )`"* (the value vanished),
  *"the axis should be labelled on both sides of the mean"* (the positive
  labels were MathML and disappeared; the negative ones were plain text and
  survived), and *"numbers on the graph should go through the Expression
  Builder"*. All three are the same line of markup.

  ```html
  <!-- WRONG — renders as "mean (z = )" -->
  <text …>mean (z = <math xmlns="…"><mn>0</mn></math>)</text>
  <!-- RENDERS, but RETIRED 2026-12-03: a number in plain text (Elite: Math) -->
  <text …>mean (<tspan font-style="italic">z</tspan> = 0)</text>
  <!-- RIGHT — the house form for every number on a figure -->
  <foreignObject x="170" y="204" width="120" height="22">
    <div xmlns="http://www.w3.org/1999/xhtml"
         style="font-size:11px;line-height:1;text-align:center;width:120px;color:#222;">
      <math xmlns="http://www.w3.org/1998/Math/MathML"><mn>98.25</mn></math>
    </div>
  </foreignObject>
  ```

  `validate_format_b.py` treats an **unwrapped** `<math>` as a hard **ERROR**.
  It judges each `<math>` individually (fixed 2026-09-02); before that it
  exempted a whole `<svg>` as soon as one `<foreignObject>` appeared anywhere in
  it, so a single wrapped label let every bare one through.

- **`<title>` is PLAIN TEXT. The description MAY be MathML.**
  *(REVISED 2026-08-18 — Syam, answering the 2026-08-14 clarification. The two
  halves of that review were never in conflict; they govern different slots.)*

  | Slot | Maths | Form |
  |---|---|---|
  | `<title>` | **no** | words, or simple notation with `^`: `7x^3 + 5x + 3` |
  | sr-only description | **allowed** (plain text equally fine) | it is outside the `<svg>`, so MathML is valid |
  | visible `<text>` in the `<svg>` | never `<math>` | words only; a number is a `<foreignObject>` with MathML instead (2026-12-03, rule above) |

  The `<title>` still feeds the accessible name, so markup there is inert at best
  and swallows the value at worst — `mean (z = )` on CQ3 was exactly that. Write
  "z equals 1.30" or "z = 1.30".

  **Existing plain-text descriptions do not need converting.** "Either is fine"
  means the 1,044 descriptions already in the bank are conformant; MathML buys
  nothing a spelled-out description does not already say, and re-cutting 927
  figures for it is risk with no reader-facing gain.

- **The description is wired with `aria-describedby`, not a second
  `aria-labelledby` id.** *(REVISED 2026-08-18. This retires the two-id form
  above it — read both before arguing with either.)*

  ```html
  <!-- RETIRED — 927 figures across 70 files are still on this -->
  <svg role="img" aria-labelledby="descId titleId"> … </svg>
  <div class="sr-only" id="descId">…</div>

  <!-- CURRENT -->
  <svg role="img" aria-labelledby="[…]-name" aria-describedby="[…]-desc"> … </svg>
  <div id="[…]-desc" class="sr-only">…</div>
  ```

  Ids are `[PRODUCT][SUBTYPE][LESSON][SCREEN]` + `-name` / `-desc`, **unique per
  figure**. `aria-describedby` resolves to the *first* matching id in the
  document, so a duplicate makes one figure narrate another's description.
  Audited 2026-08-18: 108 distinct title ids across 927 figures, **58 reused
  across more than one file** (`ch6Title3` in 37). Nothing collides today only
  because one question renders at a time.

  > **Migrate the structure and the ids in ONE pass.** Splitting `labelledby`
  > now and renaming ids when the convention lands means touching 927 figures
  > twice — the outcome the 2026-08-14 letter was written to avoid. The full id
  > format lives in `$/Hawkes/ContentTools/DEV/Documents/Best Practices/SVG
  > Best Practices` (TFS, not reachable from the workspace); get it exported
  > before starting the batch. Same folder covers the `svgMath`/`tspan` classes
  > (**0 of 927 figures use them today**) and the `figure`/`figcaption` rules.
  > Its Title-and-Description section still shows `<desc>` inside the SVG —
  > that part is superseded.

- **The `<title>` is a NAME; the sr-only div is the DESCRIPTION. Do not swap
  them.** `<title>` is a few words identifying the figure — `Standard normal
  curve`. Everything else — the mean, the marked cut-offs, which side is shaded,
  the axis range — belongs in the sr-only description. A `<title>` carrying the
  full description makes the accessible name a paragraph, and the reader
  announces the whole thing before the student reaches the figure.
  6.2.CQ3 shipped `Standard normal curve with the mean at z = 0 and a marker at
  z = 2.40; the area to the left of it is shaded.` as a *title*, which is the
  description's job; 6.2.CQ4/5/6 have it right with a bare `Standard normal
  curve`. (SME, 2026-08-14.)

- **When the `<title>` and the description say the same thing, DROP THE
  TITLE** (author, 2026-10-14, after the Elite meeting). The student hears
  each fact once. The description then names the figure: point
  `aria-labelledby` at the sr-only description div and leave out
  `aria-describedby`, so it is not read twice:

  ```html
  <svg role="img" aria-labelledby="[…]-desc"> <g aria-hidden="true">…</g> </svg>
  <div id="[…]-desc" class="sr-only">…</div>
  ```

  This OVERRULES the "a `<title>` is the house form" warnings for this case
  only: a short naming title that adds something (`Standard normal curve`
  above a description of the cut-offs) stays. Elite flagged an EMPTY
  `<title>` on 3.3.CQ3 and a figure with no title on 2.2.TB7; a figure whose
  description carries the name is the intended shape now, so reply with this
  rule if it is flagged again.

- **The description gives only what the student needs to solve the question,
  and says each detail once** (author, 2026-10-14). Name the values, labels
  and shaded region the question uses; leave out what it does not (the
  colours of a Venn diagram's circles, an axis scale the student never
  reads). Never repeat a fact: Elite's model, 6.3.CQ3 — *"Normal curve with
  a mean of 123 labeled at the top of a dashed line and boundaries at 120
  and 129 labeled on the axis; the area between them is shaded. The
  horizontal axis is labeled x."* — not a sentence that names the shading
  and the cut-offs a second time (6.2.CQ2, CQ9; 6.4.CQ2, CQ3, RD1). A figure
  the student sees before answering still describes nothing that gives the
  answer away.

> **Before acting on an "SVG description / accessibility" finding, AUDIT first.**
> The four-part shape above is the whole of the official spec (*Question Builder
> Accessibility Support*, plus the `Reply_to_Hala_ScreenReader_Format_1.md`
> follow-up). Audited 2026-08-14, **6.2.CQ2–CQ6 are 100% compliant**: 96 of 96
> figures carry `role="img"`, `aria-labelledby="[descId] [titleId]"` in that
> order, a matching `<title id>`, `<g aria-hidden="true">`, and the description
> in an sr-only `div` after `</svg>`. A finding that says "set up the SVG
> description per the document" against one of these is already satisfied — run
> the audit and reply with the numbers instead of re-cutting 40 figures.

- **Mark an unknown cutoff with an italic `x`, never a `?`.** A question mark is
  not a mathematical symbol and reads as punctuation:
  `<text … font-weight="700" font-style="italic" …>x</text>`.
- **Numerals go in a lining-figure face; letters stay in Georgia.** Georgia is
  an *oldstyle*-figure font — its zero is x-height and ring-shaped, so at the
  10–11px these labels render at, `0` is hard to tell from a capital `O`. The
  Chapter 6 review reported exactly that, as a content defect; it is a font
  choice. Use
  `font-family="'DejaVu Sans','Segoe UI',Arial,Helvetica,sans-serif"` on numeric
  labels only, so `x`, `z` and the Greek still read as mathematics.
- **No label may exceed the panel type size.** Chapter 6 shipped `−` and `=` at
  font-size **20** against 10–13 labels — that is what "the maths is displayed
  in a large font and overlaps" meant. Operators cap at 13.
- **CONFIRMED 2026-09-16 (was provisional, 2026-09-11) — a `font-size`
  PRESENTATION ATTRIBUTE is overridden by the portal's own stylesheet.** Elite reported 2.2.TB1-2's word
  cloud rendering every term at the same size on the student portal while the
  sizes were correct in QB. The markup was `<text … font-size="34">`, and a
  presentation attribute sits at the bottom of the CSS cascade: any rule in the
  portal's stylesheet that touches `text` beats it, where an inline `style`
  would not. The repair applied there was to carry both —
  `font-size="34" style="font-size:34px"` — on all 81 text nodes.

  **Confirmed by a student-view screenshot of 2.2.TB7 (author, 2026-09-16).**
  Every label rendered larger than drawn, so the "Number of students" axis title
  crowded the legend and ran into the tallest bar's value. Adding
  `svg text{font-size:14px}` to a test page reproduced the screenshot exactly,
  and the same override reproduced the other two review findings of that round
  — 2.4.TB19's "Leaks and other uses" running into its bar, and 2.4.TB21's
  "MOST POPULAR CATEGORY" spilling out of its dashboard card. Three figures,
  three findings, one cause.

  **The rule for any figure with text:**
  1. every `<text>` carries both `font-size="N"` and `style="font-size:Npx"`;
  2. leave room for the label as drawn — a label that only just fits is the one
     that breaks first (TB7's axis title moved to a vertical title beside a new
     vertical axis line; TB19's bars moved right);
  3. test by rendering the figure with that one-line override switched on,
     for every iteration, before shipping.

  **Still open: whether the portal keeps the inline `style`.** It should — only
  an `!important` rule beats it — but nobody has yet seen a re-uploaded figure on
  the student view. Check TB7, TB19 or TB21 there before sweeping. The other
  attribute-only figures (2.2.RD2, 2.2.TB9-10, 2.4.TB27 and far more across the
  bank) are fixed per question when next touched, not in a batch.

- **PROVISIONAL (2026-09-29) — centring a figure may need the SVG itself set to
  centre, not only its wrapper.** Elite reported 2.2.TB1-2's word cloud still
  not centred after it was wrapped in `<div style="text-align:center">`. The
  repo copy was correct, so this may be a stale copy; but `text-align` only
  centres an INLINE svg, and if the portal's stylesheet makes `svg` a block (the
  same kind of override as the font-size case above) the wrapper does nothing.
  The repair applied there: `style="display:block;margin:0 auto;"` on the `<svg>`
  as well, which centres it either way. **Not confirmed on the portal, so do not
  sweep it** and do not register it as a rule. If Elite confirms TB1-2 is centred
  now, promote this; if not, the cause is elsewhere and this note goes.

- **Size type in RENDERED pixels, not in `font-size` units.** A `font-size` is
  in viewBox units, so an SVG scaled up by its `width` renders type larger than
  the number says. 6.2.CQ2's question figure was `viewBox="0 0 255 150"` drawn
  at `width="319"` — a 1.251× upscale, so `font-size="10"` reached the screen at
  **12.5px** while the tutor panels beside it (`viewBox` 300 at `width` 300,
  1.0×) were a true 10.5px. Same source number, visibly bigger label; the
  reviewer called it "slightly large" and was right.
  **Compute it: `font-size × (width ÷ viewBox-width)` must land in 10–11px on
  every panel of the question.** For that figure the fix was `font-size="8"`
  (8 × 1.251 = 10.0px), not a redraw. When panels of one question disagree,
  match them before shipping — a reviewer sees them side by side.

  **Solve it per ITERATION, never once for the column.** The scale is not
  constant down a variable column: 6.2.CQ2's question figure ran `viewBox` 255
  @ 319px (1.251× **up**) in most iterations but 743 @ 700px (0.942× **down**) in
  iteration 8. A single `font-size="8"` fixed seven and left the eighth at
  7.5px — smaller than the defect it replaced.

  ```python
  vb = float(re.search(r'viewBox="0 0 ([\d.]+)', svg).group(1))
  w  = float(re.search(r'<svg[^>]*?\swidth="([\d.]+)"', svg).group(1))
  want = round(10.0 * vb / w, 2)        # -> 10.0px rendered, whatever the scale
  ```

  **But equal rendered px is NOT the standard — an equal CANVAS is.** Matching
  the type size still left 6.2.CQ2 looking wrong, because the eight figures were
  not the same size: `viewBox` 255→743 against a fixed height of 150, so aspect
  ratios ran 1.7:1 to 5:1 and the on-screen figure was anywhere from 319px to
  700px wide. A 10px label on a 319px figure reads nearly three times larger
  than the same label on a 700px one — 7.5% of the figure's width against 2.6%.
  **The apparent size of a label is its size relative to the figure, so the
  figure has to be constant first.** Chasing `font-size` while the canvas varies
  is treating the symptom, and the reviewer will keep saying "still looks big"
  because it still does.

  Widening the canvas to make long labels fit is the withdrawn approach (§7
  above): it is what produced the 743-wide iteration, and it collided anyway —
  `382` and `400` rendered as **`382400`**. The house canvas is FIXED at
  255×175 and the *mean label* drops out when it would crowd a cut-off.
  `house_figure.raw_panel(mu, sigma, cuts, shade, uid, title, desc)` draws a
  raw-score curve on that canvas: positions from `z = (x − mu) / sigma`, labels
  showing the raw values, the same conditional mean label. Rebuilt 6.2.CQ2's
  eight figures to one `viewBox 0 0 255 175`, one `font-size="10"`, zero
  collisions, and dropped the dashed cut-off lines they had been carrying.
- **Labels must not collide, in any iteration.** A label centred on a tick near
  the mean runs through the `0`. Measure across every iteration, not just the
  first: 19 collisions were shipping in Chapter 6, up to 22 units of overlap,
  and none of them were visible in iteration 1.

  **The old escalation ladder — thin the ticks → shrink to a 9pt floor →
  stagger onto a second row — is WITHDRAWN.** Staggering *is* the defect the
  reviewer reported ("the values are not aligned in proper order and appear
  unevenly positioned"), and shrinking is what "the font is too big" actually
  meant: the type was too large for the space, so the layout broke to
  accommodate it. `house_figure.py` cannot produce a collision — the geometry
  is fixed and the mean label drops out when it would crowd a cut-off. Verify
  across every iteration, never just the first.
- **A figure's precision must match the step's answer accuracy.** Chapter 6's
  z-labels carried 4 decimals while the Step-By-Step graded to 2, so the figure
  contradicted the rounding the question asked for. Shortening them fixed the
  collisions as a side effect — the two defects had one cause.
- **Every `<svg>` needs an accessible name** — `role="img"` alone is an unnamed
  graphic, and `aria-label` on the `<svg>` is **not** the approved fix (it is only
  announced on direct interaction with the image, and is missed by keyboard
  navigation). Use the four-part shape: `role="img"` +
  `aria-labelledby="[descId] [titleId]"`, a short `<title id="[titleId]">`,
  `<g aria-hidden="true">` around the paths, and the full description in a
  `<div class="sr-only" id="[descId]">` **after** `</svg>`. Ids unique per
  occurrence. §4b. The description states what the figure shows: the mean, the
  marked boundaries, **which side is shaded**, and any cutoff markers. Derive it
  from the SVG's own geometry (shaded-path extent vs. the boundary tick) rather
  than writing it from the scenario — that is what keeps it right per iteration.
  Say nothing the figure does not show, and give nothing away that the figure
  withholds.

  ```
  Normal curve with a mean of 17.3 and an unknown cutoff x below the mean; the area to the left of x is shaded.
  Two normal curves with the same mean of 500 but different spreads; a cutoff is marked on each: V1 on the narrower curve, V2 on the wider one.
  ```

  No HTML entities inside an `aria-label` — they are decoded by the parser and
  read unpredictably. Plain punctuation only.

- **Say what is shaded exactly ONCE.** The sr-only description states the
  shading as part of describing the figure; it does not then repeat it as a
  closing sentence. 6.2.CQ2 shipped
  *"Standard normal curve with the region between z-sub-1 and z-sub-2 shaded.
  The horizontal axis is marked at 0. The region between z-sub-1 and z-sub-2
  shaded."* — the listener hears the same fact twice and waits for a third.
  One shading clause per description, and keep the axis note between the
  shading clause and the end rather than sandwiched by duplicates.
  Written as a generator this is the trap: a template that appends a shading
  summary to a description that already opened with one. Diff the first and
  last clause before emitting. (SME, 6.2.CQ2, 2026-08-14.)

### 8. Content rules

#### 8.0 The model's conditions hold for THESE numbers, and for EVERY iteration (BINDING, 2026-09-18)

A question's arithmetic can be right while its model is not allowed. Before the numbers
are settled, check the condition the book states for that section against them. When
authoring you CHOOSE n and p, so a new question has no excuse for failing.

**What this costs when it is missed.** BEG4's learn-screen examples 7.3.3 and 7.3.4 used
p = 0.083 with n = 74 and n = 91, so np was 6.14 and 7.55 against a required 10. Nine
technology panels, twenty-seven screenshots and a chapter sign-off went past it, because
every check in place asked whether the arithmetic was right. It was, the whole way
through. Nothing asked whether the normal model applied. The repair was a full chapter
recapture and an edit to the printed book.

**Check every iteration, not the one in front of you.** An iterated question fails the
way iterations always fail -- the set drifts, and the row that breaks the condition is
never the first one. np = 12 on iteration 1 and np = 8 on iteration 14 is a broken
question, and a spot check will not find it. Compute the condition across the whole
iteration table.

**The conditions are a team rule.** The BEG4 team set these thresholds (2026-10); they
do not come from the questions, and are not quoted from the book. Use the threshold for
THAT section. Do not carry one section's threshold into another, and do not supply one
from memory.

| The question is about | Condition | Source |
|---|---|---|
| the normal approximation to the binomial (6.5) | the binomial conditions, and np >= 10 and n(1 - p) >= 10 | team rule |
| a sample mean (7.2, and later sections that use one) | the population is normal, or n >= 30 (heavily skewed populations may need more) | team rule |
| a sample proportion (7.3) | np >= 10 and n(1 - p) >= 10 | team rule |
| a confidence interval for a proportion (8.4) | n p-hat >= 10 and n(1 - p-hat) >= 10, computed with p-hat | team rule; Part 2 |
| a hypothesis test for a proportion (10.4) | n p0 >= 10 and n(1 - p0) >= 10, computed with the hypothesized p0, NOT p-hat | team rule; Part 2 |
| comparing TWO proportions, interval (9.4) | all four: n1*p1 >= 10, n1(1 - p1) >= 10, n2*p2 >= 10, n2(1 - p2) >= 10 | team rule |
| comparing TWO proportions, test (11.4) | all four with the POOLED p-bar: n1 p-bar, n1(1 - p-bar), n2 p-bar, n2(1 - p-bar), each >= 10 | Part 2 |
| two means, independent samples (9.1, 9.2, 11.1, 11.2) | each population (approximately) normal, or both n1 and n2 >= 30 | Part 2 |
| paired samples (9.3, 11.3) | the differences are approximately normal, or at least 30 pairs | Part 2 |
| a variance or two variances (8.5, 9.5, 10.5, 11.5) | the population(s) normal -- STRICT: a large n does not fix it | Part 2 |
| ANOVA (11.6) | each population approximately normal; largest sample standard deviation at most twice the smallest, in every iteration (our rule, not the book) | House rule A11 |
| chi-square goodness of fit (10.6) | every expected frequency >= 5, plus two more -- see below | team rule |
| chi-square test for association (10.7) | the same three requirements as 10.6 | team rule |

Sampling without replacement: n is at most 5% of N (5.2, 7.2, 7.3, 8.4, 9.4, 10.4, 11.4; Part 2).

**Every other section's assumptions are in Part 2** of
`hawkes-beg-authoring-rules/references/TEAM_CONTENT_RULES_APPROVED_2026-11-10.md`
("Assumptions and Requirements by Section", Casey, approved 2026-11-10). Its 4.4,
12.1 and 12.4 entries are marked Verify and are NOT approved: check them against the
book before relying on them. Part 2 was written from standard practice, not the
book's text, so it is never a source of book wording. A section in neither place:
ask the team before choosing numbers, and add the row.

**9.4 is the one place the book writes the condition with p-hat**, and it names all FOUR
quantities, one pair per sample -- a two-sample example clears the condition only when the
smaller sample's smaller count reaches 10, so check both. Its box also requires simple
random samples, that the samples are INDEPENDENT, and that the binomial conditions are met
for both. 8.4's conceptual item writes the same threshold with a plain p; for an interval
it is the sample proportion you actually have.

**The numeric condition is never the whole Requirements box.** Every section lists more:
the sample data are randomly selected; for chi-square, calculations use frequency counts
and not percentages; for 6.5, a fixed number of identical independent trials with only two
outcomes (6.5). Those live in the question's STEM, so read it -- the numeric one is
simply the only one arithmetic can settle.

**Chi-square is one rule across both tests**, and it is the condition most often supplied
from memory or from the wrong book. It is about EXPECTED frequencies, never the observed
counts collected in the data. Goodness of fit (10.6) and test for association (10.7) state
the same three requirements, in the same Requirements box:

- The sample data are randomly selected.
- Calculations use frequency counts of the data for each category, **not percentages**.
- **The expected frequency for each category is at least 5.** Every one. The book's
  Memory Booster gives the expected frequency as E_i = n * p_i, so "np >= 5" and
  "E_i >= 5" are the same statement in the book's own notation.

There is no proportion-of-categories allowance in either section, no two-category special
case, and no separate contingency-table rule.

**Do not substitute the wider literature's version.** The commonly cited criterion
(Cochran, and the form Sullivan uses) is no expected count below 1 with no more than 20%
below 5, which a general reference will also hand you as "the 80% rule" for association.
Triola uses the flat at-least-5. BEG4 uses the flat at-least-5 in both sections. The book
governs; a reference that is not the book is not evidence about the book. Both halves of
this were got wrong on 2026-09-18 -- the 20% form written into 10.6 and the 80% form into
10.7 -- by accepting pasted references as the book. Corrected against the two Requirements
boxes the same day.

**Both sections tell the student the conditions may be assumed met** for that section's
examples and exercises. That assurance is only true if we made it true, and nothing
downstream catches it if we did not -- a reason to check chi-square harder, not to relax it.

Retracted on 2026-09-18: an earlier version of this section flagged BEG4 10.6.CQ2, CQ3 and
CQ4 for printing a flat `np >= 5` on six- and seven-category items. That is the book's
requirement, in the book's notation. Those three items are correct and need no change.

**An EXISTING question that fails is FLAGGED, never quietly re-numbered.** Changing n, p
or a bound changes the printed question, its answer and its answer key, and may change the
book. Report which question and iteration fails and by how much, say the smallest n that
would satisfy it, and wait for the author.

**Say it in numbers.** "7.3.3 fails np >= 10: p = 0.083, n = 74, np = 6.14. np first
clears 10 at n = 121." Not "the sample looks small".

Sibling rule: `hawkes-other-technologies-widget` carries the same table for learn-screen
examples. If one moves, move both.

#### 8.0a The coefficient of variation needs ratio data (BINDING, author, 2026-10-25)

The coefficient of variation, CV = s / x̄ · 100%, says how large the spread is next to
the mean. That only means something when zero means "none of it": a ratio variable.
Prices, salaries, counts, attendance, points scored, weights, lengths and times all
qualify. On an interval scale the zero is set by convention, so the mean, and with it the
CV, changes when the units change while the data do not: the same temperatures give one CV
in °F and another in °C.

**Every data set in a CV question is a ratio variable, in every version.** Never use:

- temperatures in °F or °C (kelvin is ratio, but it is not a context students meet);
- calendar years or dates (a year built, a birth year);
- IQ scores or other standardized scores (SAT and ACT scaled scores, z-scores);
- pH, ratings and Likert-type scales;
- any data that can be negative: gains and losses, differences, changes, elevations.

The context names the variable, so the stem says what the numbers are ("the prices, in
dollars, of 14 used cars"), never only "the following sets of sample data". Every value is
zero or more and every mean is above zero, across the whole iteration table.

**Why this is written down.** The live BEG 3e 3.2 case 23 asked for the CV of two
unnamed data sets, and its versions included values shaped like test scores and IQ scores
(70 to 145). Nothing stopped an interval variable from being used, because no rule said
it could not be. The rebuild gives every data set a named ratio context.

**Not when the mean is close to zero** (BEG authors, added to the BEG text 2026-10-25).
Dividing by a very small mean inflates the CV to a large and uninformative value, so a CV
question uses data whose mean is well above zero in every version. The authors' text:
"CV should not be used when the mean is close to zero: dividing by a very small mean
inflates the CV to an artificially large and uninformative value."

**An existing question that breaks this is flagged, not quietly changed**, as in 8.0:
name the question, the version and the variable, and wait for the author.

Enforced by `check_cv_ratio_level` in `validate_format_b.py`: a question that mentions
the coefficient of variation is an ERROR when its question text or its shown data name
an interval cue (°F, °C, temperature, IQ, SAT, ACT, z-score, pH, rating, Likert, birth
year, year built), or when a data column it shows holds a negative value. The check reads
the words in the question, so it cannot tell an unnamed interval variable from a ratio
one: name the variable in the stem, and the check and the reviewer can both see it. The same
check WARNS when a keyed coefficient of variation is above 100% in any version: the mean is
then smaller than the standard deviation, the sign of a mean close to zero.

#### 8.0b The empirical rule and Chebyshev's Theorem have conditions (BINDING, author, 2026-10-25)

The author asked for the conditions to be looked up and written down before the 3.2
empirical rule and Chebyshev questions were rebuilt. They are the standard ones
(Saylor Introductory Statistics 2.5; OER Commons WP.2.4); check them against the book's
3.2 wording before quoting it.

**The empirical rule needs a bell-shaped distribution.** In every version:

- The stem says the data are bell-shaped (or approximately normal). Without it the rule
  does not apply, so a question that leaves the shape out cannot be answered with it.
- The values asked about are a WHOLE number of standard deviations from the mean: 1, 2
  or 3. The rule says nothing about 1.5 standard deviations.
- The percentages are approximate, so the solution says "approximately".
- Splitting the outside percentage into two equal tails (2.5% above 2 standard
  deviations) uses the symmetry of the bell shape; that is why the shape must be stated.
- The values 3 standard deviations from the mean are possible values of the variable. A
  hard limit inside that range (a GPA above 4.0, a negative time) cuts the bell shape off.
  For a quantity that cannot be negative, keep the standard deviation at most one third
  of the mean (8.0's normal-model rule).

**Chebyshev's Theorem gives a minimum, for any shape.** In every version:

- k is greater than 1 (the bound is 1 - 1/k², which is zero or less for k <= 1).
- The question asks for a minimum ("at least", "the minimum percentage"), never an exact
  or approximate percentage; the true share can be larger.
- It works for ANY distribution, bell-shaped or not. A question may state a bell shape
  and still ask for Chebyshev's bound; the bound is then weaker than the empirical rule's
  percentage, but it is still true. Nothing in a Chebyshev question checks or needs a
  shape (author, 2026-10-25).

Enforced by `check_empirical_chebyshev` in `validate_format_b.py`: an ERROR when a
question uses the empirical rule and never says the data are bell-shaped (or normal), or
uses Chebyshev's Theorem and never asks for a minimum; a WARN when an empirical rule
solution never says "approximately". The whole-number k and the key are checked version
by version by the practice student's empirical rule calculator.


#### Findings from the 4.1, 4.4 and 4.5 Elite review (2026-11-04)

Ten questions came back as Edits needed. Two were fixes that never reached the
student's screen, so check what the portal draws, not only the JSON.

- **A figure box sets `width:100%` beside its max-width.** The titled box
  (`<span style="display:inline-block;...;max-width:480px;width:100%;">`, title
  bar span, then the figure) is shrink-to-fit. With an SVG inside at
  `width:100%` and no width on the box, the browser sizes the box to its title
  bar: 4.1.CQ6/CQ7's tree drew at about 190 px, so labels set to 16 showed at
  6-7 px. Enlarging the font did nothing, and Elite reported it twice. With
  `width:100%` on the box the tree drew at 454 px, labels about 15.5 px
  (measured). ERROR (`check_figure_box_width`). The 4.2 figures already had it.
- **A Step-By-Step multiple-choice sub-step carries the full settings block.**
  Copy 4.4.TB8's: `ShowPreviousStepAnswer: false`, `MCAnswersPerLine: 1`, the
  rest of its metadata (no `TextBoxSize` inside a sub-step's metadata; see
  `check_sbs_metadata_textboxsize`), plus `textBoxSize: "Small"` and
  `allAnswersAreLocked: false` on the sub-step. 4.5.TB35-TB40 had
  `"metadata": {}` after a free-response sub-step, and the portal's screen
  reader read that sub-step's answer ("n", "1", "n - 1") before every choice.
  Filling the block is the fix applied; Elite's recheck is pending, so it is a
  WARN (`check_sbs_mc_settings`) until confirmed. Still flagged and untouched:
  4.3.CQ1_elite, 5.1.CQ2_elite, 5.1.RD3.
- **A formula in an error explanation goes on its own centered line**, as in
  the Solution: `...in the sample space.<br />&nbsp;<div
  style="text-align:center">@Expression[11]</div><br />You may want to check
  your work and try again.` Not at the end of the sentence (4.1.CQ7, 4.1.RD1).
  Point to the formula, never to the values that give the answer (see the 4.1
  findings of 2026-10-05).
- **Complement:** see "How A^c is read aloud" below; 4.4.TB3 was missed when
  the lesson was switched to `\complement`.

#### Findings from the 5.2 Elite review (2026-11-06)

Elite's notes on 5.2.CQ6, CQ7, CQ8 and CQ10, 5.3.RD2, RD3 and 5.4.CQ7. Checked
against the rules above. Two of the points were already rules that the files
had broken (the free-response closer, and R names read in parts); both now have
a validator check. One request was not adopted (the technology link, below).

- **A judgment step that turns on a cutoff states the cutoff in the stem**
  (Hala's ruling, 5.2.CQ8, 2026-11-06). "Can the store safely ignore it?",
  "a good chance of passing", "unlikely for a fair coin", "uncommon but not a
  freak": none of these has a number, so the tutor had to invent one, and the
  reviewer asked for "the agreed criterion" that no document held. Put the rule
  in the question ("The store treats an event as safe to ignore only if its
  probability is less than 0.05.") and carry it in every opener ("..., using
  the rule that an event is safe to ignore only if its probability is less than
  0.05, for the following information."). The Solution then runs rule, the
  earlier part's value, the comparison centred ("0.1465 > 0.05"), the
  conclusion; the hint points to the comparison without the result. Pick the
  cutoff so every version lands clearly on one side. Never cite a cutoff as
  "the book's" without the page: BEG3 chapters 4-7 do not define a 0.05
  "unusual" rule. When the cutoff is already in the question ("majority",
  "less than one-half"), the Solution still shows the comparison centred
  (5.2.CQ7 Step 2). NOT ENFORCED: needs a reader.
- **A general error explanation that keeps its list still names the rule.** The
  2026-11-05 rule lets a simple formula step drop the list; when the list stays,
  the rule or formula by its textbook name goes first, centred, then "You may
  have made a mistake in one of the following:" (Elite, 5.2.CQ6 mean and
  standard deviation, 5.2.CQ7/CQ8 "Complement Rule for Probability"). The list
  items use the formula's own letters: "Identifying the number of trials
  <var>n</var>, the number of tickets sold;". NOTE (`check_gee_list_names_rule`).
- **Name the rule by its textbook name, everywhere.** "The quickest route is the
  complement" and "Use the complement rule." become "Use the Complement Rule for
  Probability." (BEG3 4.2 box title) in the hint, Solution and error
  explanations alike, and the hint says what n and p are without their values
  (Elite, 5.2.CQ7/CQ8).
- **Every answer is stored to the decimals the stem asks for.** "Round your
  answer to two decimal places" means 10.00, 16.80 and 2.90 in the variable
  columns, distractors included, with or without "if necessary" (Elite,
  5.2.CQ6). A column used in a Solution follows (the endpoints 6.20 to 17.80);
  quote the same digits in any answer-choice text that repeats them. No
  exception for a given the stem prints with fewer places (sigma = 0.4 used as
  a distractor): the answer points to its own N-place copy column and the stem
  keeps its column (7.1.CQ7 column Y; Elite flagged the 0.4 a second time,
  2026-12-04). Literal answers and Step-By-Step answers too. Grading is not
  affected (Learn matched 0.7 to a stored 0.70 and 2.50 to a stored 2.5,
  2026-12-04); it is what Elite reads in the editor. ERROR since 2026-12-04
  (`check_answer_decimals_stored`); scan a folder with
  `QB-source/tools/scan_answer_decimals.py`.
- **"1 - function(...)" is one expression.** See EXPRESSION_BUILDER_RULE.md
  "A technology formula is ONE expression" (Elite, 5.2.CQ7/CQ8). WARN
  (`check_one_minus_split`).
- **R card headers read in parts.** The rule was already in
  ACCESSIBILITY_MARKUP_STANDARDS.md (6.3.CQ4, 2026-08-30); Chapter 5 shipped 16
  bare headers ("R &middot; dbinom") and Elite flagged four of them. WARN
  (`check_r_header_spoken`).
- **Free-response closer: already settled, now checked.** Elite asked again on
  5.2.CQ6/CQ7/CQ8 for "Therefore, the mean number of people who test positive is
  ..." in place of "Therefore, the correct answer is ...". That is the
  2026-09-28 ruling above; WARN (`check_fr_closer_names_quantity`).
- **NOT ADOPTED: a technology link in answer feedback.** Elite asked for
  "technology" to be a link everywhere except the Solution (5.2.CQ7/CQ8 Step 1
  error explanations). The house rule keeps the link in the hint only: the
  feedback sits under the question whose Solution already holds the nine-tool
  instructions, and the validator ERRORs on a link anywhere else ("technology
  link outside a hint"). The feedback keeps "technology" as plain text. If a
  reviewer asks again, do not apply it: reply with this ruling.

#### Findings from the 4.2 Elite review (2026-10-06)

Elite's notes on 4.2.CQ3, CQ4 and CQ5 (CQ2: no issues). Checked against the
rules above; none contradicts an existing rule. The same template was carried to
4.2.CQ6-CQ10 before review.

- **Answer-box prefix ends in "=".** "P(E or F) =", not "P(E or F)". WARN
  (`check_prefix_equals`).
- **Between two blocks, ONE `<br />`.** `<br />&nbsp;` is the lead before a
  panel when TEXT precedes it. When the thing before the panel is another
  block (`</div>` or a `display:block` span), use a single `<br />`:
  `</div><br />&nbsp;<div>` renders TWO blank lines (measured by rendering
  both), which Elite read as "2 spaces after the calculation". The div-lead
  check now accepts `</div><br /><div>`. A NOTE (`check_block_to_block_gap`) now points
  out the old form; it is advisory so the back catalogue does not trip the
  ratchet. Chapter 4 was cleared 2026-10-06 (12 gaps in 4.4.DIS1, DIS2,
  RD1-RD3).
- **Alt text names the figure's labels.** A Venn diagram's description says
  which circle carries which label ("the left circle is labeled Club, the
  right circle is labeled King, and the overlapping region is labeled both"),
  using the same variable cells the SVG text uses.
- **Visible text must not look like alt text.** Small grey text under an image
  reads as a leaked description; information students use (card counts) is
  ordinary question text.
- **Answer choices must be distinguishable.** Misconception values that land
  within two units of the last decimal place of the correct value (0.31 vs
  0.33 at two decimal places; two events sharing one card) read as duplicates;
  swap those versions for ones whose misconception values differ by 0.04 or
  more. Keep the misconceptions; change the version.
- **Do not repeat the shared setup in a part's question.** "Write E for … and
  F for …" in the header is not repeated in Part 1's statement.
- **The tutor opener names the task, not the scenario's details** ("the
  probability that the project faces at least one of the two risks", without
  the two risk names) — the existing opener rule, applied.
- **Solution: rule, then the given values in a sentence, then the
  substitution, then the conclusion** (Elite's model for 4.2.CQ4); no separate
  list of "the individual probabilities".
- **A comparison is shown as an inequality** ("0.71 > 0.50", centred), not
  only in words, and not repeated after the figure. A version-dependent
  operator takes two variable columns, `>`/`<` for the LaTeX value and
  `&gt;`/`&lt;` for the MathML.
  **Amended 2026-10-07:** the inequality replaces the worded comparison, NOT
  the sentence that states the earlier part's value. Applying this note to
  4.2.CQ4-CQ12 dropped that sentence, and Elite flagged it the next day: the
  Solution "never states the value of that probability before using it".
  Write "From Part 1, P(E or F) = 0.45. Comparing this probability with
  0.50:" and then the inequality (see the 2026-10-07 findings).
- **The general error explanation walks the reasoning**, not only the
  arithmetic slips: identify the probability asked for, choose the rule, read
  the values, substitute.

#### Findings from the 4.2 Elite review (2026-10-07)

Elite wrote one set of notes for 4.2.CQ11 and pasted them onto CQ4-CQ10; each
point was checked against each question before fixing (CQ12, CQ11's twin, got
the same fixes unflagged). Checked against every rule above: none contradicts
an existing rule. The 2026-10-06 inequality bullet is AMENDED (not overruled)
so the two read as one rule. Elite's table request is NOT adopted as a rule;
see the last bullet.

- **Refer back to an earlier part as capitalized Part N.** "Based on the
  probability you found in Part 1", never "part 1", in the question, Hint,
  Solution and Explain Errors alike. Every example in these rules already
  capitalized it, but nothing said so and a template shipped "part 1" in the
  Part 2 question and Hint beside "Part 1" in the Solution. "The previous
  step" / "the earlier step" in a multi-part question is the same defect in
  QB's wrong word: write "From Part 1, ..." (4.4.RD1-RD3, 4.5.RD3). Inside a
  Step-By-Step, "the previous step" is correct and is not flagged. WARN
  (`check_part_capitalized`).
- **A figure label uses the question's own notation.** When the question
  defines events (Write E for ... and F for ...), a value marked on a figure is
  labelled with that notation, "P(*E* or *F*) = 0.45" with E and F in italic
  `<tspan>`s, not a worded label such as "P(at least one)" or "P(referred to a
  specialist unit)". This is figure-label-consistency applied to probabilities:
  the figure names the quantity the way Part 1 named it. Not enforced: needs a
  reader.
- **A Solution states the earlier part's value before it uses it.** "From
  Part 1, P(E or F) = 0.65." comes before the inequality "0.65 > 0.50"; the
  number may not appear for the first time inside the comparison. This is the
  existing "A Solution that uses a value from an earlier part says so" rule,
  restated because the 2026-10-06 inequality fix broke it. WARN
  (`check_earlier_value_stated`): a later part's Solution that holds a
  comparison expression must state the earlier part's value first.
- **The Solution body does not repeat a sentence from the restated scenario.**
  When the scenario already carries the decision rule ("The project manager
  adds a schedule buffer ... only when the project is more likely than not to
  face at least one of the two risks."), the body opens with what is new:
  "More likely than not means the probability is greater than 0.50." Not
  enforced: needs a reader.
- **The Hint and Solution use the same words for the same quantity.** The
  Hint said "the total number of patients" and the Solution "the number of
  patients", which can be read as the number referred, the quantity asked for.
  The same applies to a verb: a scenario that says calls are "referred" does
  not switch to "transferred" in a later part. Not enforced: needs a reader.
- **A hidden description that "shows on screen":
  check the student preview first.** Elite reported the scale's description as red text cut off
  under the figure; the student preview showed it hidden, as it should be. It
  shows only in the editor's version table, where QB prints each cell's raw
  content. Nothing to fix; say so in the reply note.
- **NOT A RULE: building a per-version table once.** Elite asked for 4.2.CQ11's
  table to be written into the fields with only the probabilities as variables.
  Done for 4.2.CQ11 and CQ12 (cells are `@Expression[N]`, one per cell, per
  EXPRESSION_BUILDER_RULE.md's field-table case). The table baked into a
  variable column stays an accepted shape (EXPRESSION_BUILDER_RULE.md, about 40
  files); adopt Elite's form as a rule only when the author says so.

#### Findings from the 4.3.CQ5 and 4.4.RD1 Elite review (2026-10-13)

Checked against every rule above. One request was declined because the author's
own rule overrules it (first bullet); the rest extend existing rules.

- **DECLINED, author's rule stands: the threshold stays in the restated
  scenario, not the opener.** Elite asked (4.3.CQ5 Part 2) to move "greater than
  0.03" into "You were asked to decide ..., based on whether ... is greater
  than 0.03, for the following information." and drop the threshold sentence
  from the scenario. The author's rule (2026-09-25) overrules: the opener only
  asks the question and stays short; details such as a threshold stay in the
  restated stem word for word. Explain this in the reply note; do not apply.
- **Intermediate values in a calculation carry at most six decimal places, never
  an ellipsis.** `0.008096\horellipsis` is a defect; write `0.008096`, and use
  \approx on any line whose values are rounded. A value shown in one display is
  shown with the same digits wherever it is used again (P(B) = 0.045867 in both
  the sum and the Bayes division).
- **Bayes' Theorem questions follow the book's Example 4.4.3.** Define the
  events first ("Let A be ... and B be ..."), then state what is wanted, then
  Bayes' Theorem in the book's order, P(A | B) = P(B | A) . P(A) / P(B). Find
  P(B) as the sum P(A and B) + P(A^c and B), each by the Multiplication Rule.
  Section 4.4 never names the "Law of Total Probability"; do not name it. The
  complement is written A^c: Section 4.2 defines the complement of E as E^c
  (it also lists E' and E-bar). Example 4.4.3 writes "Not Spam" only because
  its events are named in words; with letter events, A^c is the book's form.
- **How A^c is read aloud — write `\complement` (author, 2026-11-03; replaces
  the 2026-11-02 spoken-twin rule).** The student portal's reader (MathJax
  speech, ClearSpeak) ignores MathML `intent`, so `A^{c}` with
  `intent="complement:postfix($a)"` is read "A to the c-th power" there, even
  though QB's preview says "A complement". Write the complement as
  `A^{\complement}` (shown A∁); the portal reads it "A complement". In
  hand-written MathML (iteration cells, answer choices from the table) that is
  `<msup><mi>A</mi><mi mathvariant="normal">&#x2201;</mi></msup>`, with no
  `intent`. This works in the Expression Builder and in iteration cells alike,
  so there is no spoken twin anywhere: the `<span aria-hidden>` +
  `sr-only` twins of 2026-11-02 were reverted on 4.4.TB1, TB2, TB4 and TB3.
  Done on 4.4.TB1 to TB10, 4.4.RD1, RD3 and 4.6.TB16. **When this fix is
  applied to a lesson, grep EVERY question in it for `complement:postfix` and
  `<mi>c</mi></msup>`** — 4.4.TB3 was missed on 2026-11-03 and came back from
  Elite as "issue not fixed" (2026-11-04). Do not switch to A' or A-bar.

#### Findings from the 4.3.RD1 Elite review (2026-10-12)

Checked against every rule above; both extend existing rules, none contradicts.

- **The block-to-block rule (2026-10-06) also covers a display expression and a
  `<style>` in between.** A `<math display="block">` expression is a block, so
  the panel after it takes one `<br />`, not `<br />&nbsp;`; the same holds when
  a fold-open box's `<style>` sits between two panels. Elite read both as
  "double spaces after the calculation and the Definitions link". The div-lead
  check now accepts both forms.
- **A calculation ends in its value.** The substitution display carries the
  result as its last line ("= 18/20 . 17/19" then "~ 0.8053", \approx when
  rounded), and the closing sentence repeats it. A display that stops at the
  unevaluated product is a defect (same as 4.3.CQ4's Calculate step).

#### Findings from the 4.3 Elite review (2026-10-09)

Elite's notes on 4.3.CQ3, CQ4 and CQ6. Checked against every rule above; none
contradicts an existing rule. The fold-open (checkbox) pattern stays the house
form for table and technology method blocks (hawkes-qb-method-blocks); the rule
below is about a probability rule or definition in a CQ tutor only.

- **The 4.2.CQ9-CQ11 tutor structure is the standard for a probability CQ.**
  Hint: what the wording means in this scenario, the rule named ("rule
  below"), then the rule stated in a sentence with its formula centered.
  Solution: why the rule applies, "The rule is given by:" with the formula,
  the given values named in the question's notation (P(E), P(F), P(E and F)),
  "Substituting the known values:" with the work as ONE aligned expression
  (\eqalign), then "Therefore, ..." naming the quantity. Free-response GEE:
  SUPERSEDED 2026-11-10 (rule 7 of "The author's standing rules"): a part that
  applies one probability rule gets the definition form (the rule in words, its
  formula centred, what each value is), not the list this line used to give.
- **A rule or definition a CQ tutor relies on is stated in the text, not in a
  fold-open box.** 4.2.CQ11 states its rule inline; the 4.3 boxes were removed
  for that reason. When the question's events use letters, the setup defines
  them ("Write E for ... and F for ...") in the stem and every tutor header,
  and the answer box uses the same notation (P(F | E) =, not P(spam | flagged) =).
- **Nothing follows the last block of a tutor field.** A fold-open box, table
  or centered expression that ends a hint or solution is not followed by a
  `<br />`; the trailing break shows as an extra blank line (4.3.CQ3). Inside a
  field the single `<br />` after a closed block stays.
- **A tutor or stem table carries no inline style.** The form is
  `<table class="data-table" data-clipboard-source="...">`; the house CSS does
  the layout. `style="border-collapse: ...; margin: ..."` on the table is a
  defect (4.3.CQ6).
- **"At least" is compared with >=, never >.** The comparison symbol matches
  the condition: "at least 0.80" gives 0.8740 >= 0.80 (TeX column \geq, XML
  column &#x2265;); a version below the threshold shows <. The hint defines the
  term neutrally ("At least 0.80 means greater than or equal to 0.80. Compare
  the probability you found in Part 1 with 0.80."), per the decision-hint rule
  of 2026-10-08. `check_value_mathml_refs_agree` now reads \geq / \leq / \neq
  in a TeX column as the same symbol as the entity in its XML twin.

#### Findings from the 4.2 Elite review (2026-10-08)

Elite's notes on 4.2.CQ12 and 4.2.RD1. Checked against every rule above; none
contradicts an existing rule.

- **A word referred to as a word goes in double quotes.** Feedback that talks
  about the word "or" itself writes `&ldquo;or&rdquo;`, never italic `<em>or</em>`
  and never plain text, and the same form in every message of the question.
  Italic and plain text both read as part of the sentence. Not enforced: needs
  a reader.
- **A decision hint defines both sides of the threshold.** A hint that names
  the cut-off for a yes/no decision ("more likely than not" means greater than
  0.50) also states the other side (less than 0.50 is less likely than not).
  Giving one side only reads as steering toward that answer. Keep it short:
  one sentence for both sides, then "Compare ... with 0.50." When the stem
  already states the decision rule ("predominantly low-carbon if more than
  half"), the hint does NOT restate it with both sides, which hands over the
  decision; it only ties the stem's word to the number, neutrally: "Half of the
  electricity corresponds to a probability of 0.50, marked on the scale below.
  Compare the probability you found in Part 2 with 0.50." (4.2.RD1). Never a
  circular line such as "greater than 0.50 is more than half". Not enforced:
  needs a reader.
- **No hyphen inside math text.** In the Expression Builder a hyphen in a
  word, `\text{low-carbon}`, is read as "minus" ("low minus carbon"). Drop the
  hyphen inside the math only: P(low carbon). Plain text keeps "low-carbon",
  which is read correctly. A marker label on a figure uses the same form as the
  math (figure-label-consistency). Not enforced: needs a reader.
- **The scale's description showing as red text under the figure** is the
  editor-only display already covered in the 2026-10-07 block. Nothing to fix;
  say so in the reply note.

#### Findings from the 4.1 Elite review (2026-10-05)

Elite's notes on 4.1.CQ4–CQ7, RD1 and RD2. Checked against every rule above;
none contradicts an existing rule except the closer's colon, which is ruled on
in the SETTLED closer block (colon, settled 2026-10-14).

- **Expression values link variables through the Variable Manager.** In an
  expression's LaTeX `value`, a variable is the chip `\variable[var][F]`, never
  the hand-typed text `@Variable.var[F]`. Typed text is not linked, and the
  Variable Manager does not open on it (CQ7, RD1, RD2). The `mathml` keeps
  `<mn>@Variable.var[F]</mn>` (EXPRESSION_BUILDER_RULE.md); only the `value`
  changes. `validate_format_b.py` now ERRORS on it
  (`check_expression_variable_chip`); the older value-vs-mathml check skipped
  these because it only compares when the value already has a chip.
- **The precision instruction is "Round your answer to N decimal places."**,
  never "Express your answer as a decimal." N is the step's `DecimalAccuracy`.
  The 2.1 "Round up" wording below still applies where the Solution rounds up.
  WARN (`check_rounding_instruction`).
- **Rule first: Concept/Rule → Apply → Calculate/Reason → Conclude.** When the
  question turns on a definition or rule (the sample space, classical
  probability), the Hint OPENS with it and the Solution states it before
  applying it. Classical probability is written as the rule plus a centred
  `P(E) = n(E)/n(S)` and a line naming `n(E)` and `n(S)`. Two limits: the Hint
  still gives nothing away (4.1.CQ6's hint leaves out the count of 8, because
  only one option has eight outcomes), and a Solution that SHOWS a figure does
  not narrate how to build it: say what it shows and use it (CQ6, CQ7, RD1).
  Not enforced: it needs a reader.
- **A stated rule uses the book's own words (Elite, 4.6.TB6/TB13, 2026-11-02).**
  Wherever a Hint, Solution or error explanation states a rule, formula or
  definition, copy the book's wording and notation; never paraphrase it or swap
  in another version. Section 4.4 (BEG3; same in BEG4): "When order is not
  important, the following formula is used to calculate the number of
  combinations." with nCr = n!/(r!(n - r)!), and "r objects are selected from a
  group of n distinct objects". The Fundamental Counting Principle: "For a
  multistage experiment with n stages where the first stage has k1 outcomes,
  the second stage has k2 outcomes, the third stage has k3 outcomes, and so
  forth, the total number of possible outcomes for the sequence of stages that
  make up the multistage experiment is k1 . k2 . k3 . ... . kn." (the m-and-n
  "two events" version is not the book's). Then Apply names each value in the
  rule's notation and Calculate shows every count found (one substitution line
  per case, e.g. 36C16, 36C17, 36C18), never a jump to the total. When the book
  text is not to hand, ask the author for the page.
- **Every free-response part has a real general error explanation** (Elite,
  2026-11-02): a header-plus-closer explanation is not enough. SUPERSEDED in its
  shape on 2026-11-10: the body is the definition form OR the list form, never a
  list plus a "Remember that ..." rule (rule 7 of "The author's standing rules").
- **Outcome sequences are read letter by letter.** Screen-reader text for an
  outcome such as HHT reads "H H T", matching the SVG, never "heads, heads,
  tails": spelled-out words run three tosses together and the listener cannot
  tell where one outcome ends (CQ6). WARN (`check_outcome_sequence_spoken`).
- **Lists: `</ol>` takes ONE `<br />` after it, including across a newline.**
  `list-break-spacing` matched `</ol><br /><br />` only, so `</ol>\n<br /><br />`
  in the 4.1 error explanations went through. The check now allows whitespace
  between the tag and the breaks.
- **Already-house rules Elite repeated:** the tutor header connector
  ("…, for the following information."), a centred figure or calculation in
  `<div style="text-align:center">` with `<br />&nbsp;` in front and one
  `<br />` behind, single letters in `<var>`, and the free-response closer that
  names the quantity. The generic header "You were asked to provide a numeric
  answer for the question shown" they quoted on CQ4, CQ5 and RD2 was already
  gone from the repo copies: a stale QB copy.

#### Four findings from the 2.1 Elite review (2026-09-10)

- **The rounding INSTRUCTION must match the direction the Solution rounds.** A
  class width is always rounded **up**, so the stem says *"Round **up** your
  answer to one decimal place."* — not *"Round your answer to…"*. Elite flagged
  the mismatch on 2.1.RD3 Step 1, where the Solution rounded up and the
  instruction did not say so. `DecimalAccuracy` pins what is ACCEPTED; it does not
  tell the student what to DO. Change the instruction in the statement and its
  `questionTemplate` only — never in the tutor headers, which do not carry the
  rounding instruction (§ "not repeating the rounding instruction in the tutor").
- **Do not re-run a calculation the stem already showed.** When the question
  information displays the working — a centred `<div>` with the division in it —
  the Solution body explains what the working MEANS; it does not print the same
  expression again. The tutor header legitimately restates the stem (§1), so a
  repeat in the body is the THIRD appearance. Elite on 2.1.TB26: *"Repeating the
  same calculation again in the Solution makes the content repetitive."* Rewrite
  the lead-in to refer back (*"Rounding it down, as shown above, gives…"*) rather
  than deleting the sentence and leaving a gap.
- **A Solution that says "these three questions" must list them.** Any phrase
  counting or pointing at options — *"three of these questions"*, *"the remaining
  question"* — has to name what it points at, or the student cannot tell which is
  which. Quote each option verbatim in a `<ul>` and pair it with the reason
  (2.1.TB27). Quoting beats paraphrasing: the student is matching against the
  answer list on screen.
- **Keep one name for one quantity across a GEE's points.** 2.1.RD3 Step 1 listed
  *"subtracting the smallest percentage from the largest"* as point 1 and
  *"dividing the range"* as point 2 — the same quantity under two names, in a
  numbered list a student reads as three distinct mistakes. Pick the term the
  lesson uses (*range*) and hold it across every point.

#### Three findings from the 2.2 Elite review (2026-09-11)

- **Dashes are set CLOSED UP.** No space either side of an en or em dash,
  anywhere in prose — a Solution body, a tutor header, an EE, a per-iteration
  variable cell: `once&mdash;which`, never `once &mdash; which`. A range dash
  between class limits was already closed up, so in practice this only fires on
  a parenthetical dash. Text baked into an SVG label is exempt, like every other
  §2/§7 figure numeral. `validate_format_b.py` warns (`check_dash_spacing`).
  Measured when the rule landed: 38 across Chapter 2, in a chapter otherwise
  reporting 0 errors, and ~134 across the live bank — most of them in the
  Threads.
- **A CLAUSE-style option takes a terminal period; a short noun phrase does
  not.** Elite asked for the period on 2.2.TB3 and 2.2.TB4, whose options read
  *"No, because these categories have a natural order to them."* — and passed
  2.2.RD1's *"A pie chart"* and 2.3.CQ1's *"Histogram"* untouched in the same
  round. So this is not "every option ends with a period": it is a period on an
  option that is a sentence. **Where the options are variable-driven the period
  goes in the variable cells**, not in `answers[].text`, which holds only the
  `@Variable` reference.
- **Then the Solution's closer quotes the option verbatim.** Once the option
  carries its own period, `Therefore, the correct answer is: &ldquo;…&rdquo;.`
  stacks a second full stop outside the quotes. Write `Therefore, the correct
  answer is: &ldquo;No, because these categories have a natural order to
  them.&rdquo;` — the answer's own period closes the sentence, which still
  satisfies the ends-with-a-full-stop rule.

#### Findings from the second 2.2 review round (2026-09-16)

Seven questions: 2.2.TB5, TB7, TB9-10, 2.3.RD1 and three that were filed under
2.2 but live in 2.4 (RD1, TB19, TB21).

- **Find the question by its CONTENT, not the number on the note.** Three notes
  were labelled 2.2 and belonged to 2.4 — the "SQL" note matched only 2.4.RD1
  and the only TB19 in the chapter is 2.4.TB19. Before editing, grep for a phrase
  the note quotes. Editing the question the number names would have rewritten
  2.2.RD1 (electricity) for a finding about a programming-languages table.
- **"You may want to check your work and try again." is STATIC text in the
  answer's Error Explanation, never inside a variable cell.** When a
  per-distractor EE is variable-driven, the cell holds only the "Remember that…"
  sentence and the answer carries `@Variable.VAR[F]<br /><br />You may want to
  check your work and try again.` (2.2.TB7, both steps — reviewer: *static
  information should not be written in a variable*).
- **An Error Explanation never points at another answer choice.** 2.2.TB7's
  *"that is an extra step the stacked graph has already done"* names the other
  option and hands over the answer. Say why the chosen option falls short —
  *"the side-by-side bar graph shows the freshmen and sophomores as separate bars
  and does not print a course's total"* — without comparing it to anything.
- **A labelled value is ONE expression, label included** (Elite, 3.2.CQ5,
  2026-09-25): *"mean = $4.50"* written as plain `mean =` beside a built `$4.50`
  splits the relation. Build `\text{mean}=\unit{$}\invistimes\variable[var][B]`
  (`<mtext>mean</mtext><mo>=</mo>…`) — the equals sign is an operator and lives
  inside the math. This is the `P(X<4)=0.5 as a single expression` rule applied
  to a word label; a word label uses `\text{}`, an abbreviation uses `\minorm{}`.
- **A formula the Solution uses appears in general form in the Hint, and again
  in the Solution before any substitution** (Elite, 3.2.CQ5 and 3.2.RD1,
  2026-09-25). The Hint names the method without revealing the answer —
  `CV = σ/μ · 100%`, not which category is larger — and the Solution shows the
  same general formula, then the substituted values.
- **A comparison the Solution concludes from is shown as an inequality**
  (Elite, 3.2.CQ5): once both values are computed, write `33.33% > 3.75%` as one
  expression, larger value first, before the sentence that names the winner.
  Per-iteration order needs its own larger/smaller columns.
- **One answer shows as correct; alternates take credit 100 without it**
  (Elite, 3.3.TB5,7,9, 2026-09-25). On a step that accepts several values
  (locator, PERCENTILE.EXC, PERCENTILE.INC), only the book-method answer has
  `isCorrect: true`; every alternate is `isCorrect: false, credit: 100`. See
  `hawkes-qb-tech-answers` Dual-CA, which said "both true" until this ruling.
  Validator: `check_one_correct_shown` (ERROR for BEG 4e, WARN elsewhere; added after QB
  showed two correct answers in BEG 4e 10.4.TH4, 2026-12-16).
- **A technology command that carries a per-iteration value is ONE built
  expression, never HTML with only the value built** (Elite, 3.3.TB5,7,9 and
  TB6, 2026-09-25: *"only 0.40 is formatted as math, which does not look
  visually consistent"*). Build `=\text{PERCENTILE}\text{.}\minorm{INC}\left(\text{A2:A101},\variable[var][N]\right)`;
  the `\minorm{INC}` half is read *"upper I upper N upper C"*, not *"ink"*
  (measured, MathSpeak). This is `tech-command-twin-when-static`'s other half: a
  command with no variable stays `<code>` plus a twin.
- **After a Technology Instructions panel, one `<br />` before the next text**
  (Elite, 3.3.TB8, 2026-09-25) — not none (`</div></div>Therefore`), not two.
- **RETIRED 2026-12-05 (Hala, 9.2 walk): "The Hint is specific to the question."**
  This bullet (2.2.TB5, TB7, 2.4.TB19, 2026-09) told the Hint to turn the concept
  into steps for THIS question. The BINDING rule "Hint and Step-By-Step levels"
  (Hala, 2026-11-20, near the top of this file) replaced it: the Hint body
  teaches in general form only, and applying the idea to this question is the
  Step-By-Step's job. Do not cite the old bullet in a review. What still holds
  from it: the Solution walks the method in the order the Hint names it.
  **The Solution DERIVES what the Hint asks for; it never starts from the answer
  and checks it** (Elite, 3.2.CQ8, 2026-09-25). The Hint said *"find how many
  standard deviations the interval covers on each side of the mean"*; the
  Solution assumed *2 standard deviations* and verified 3400 − 2(500) = 2400.
  Rewritten in the book's worked-example form: for each endpoint,
  *Distance from Mean = x − μ*, then *Deviations from Mean = Distance ÷ Standard
  Deviation*, then the empirical-rule percentage. The book abbreviates the
  second label *"Dev. from Mean"*; the QB spells it out so a screen reader does
  not read "Dev." as a word. This sharpens the bullet above; nothing it
  replaces.
- **A Solution that uses a value from an earlier part says so** —
  *"From Part 1, we know that today's sales total $2847."* (2.4.TB21). This
  is the multi-step twin of "Solution must mirror the Step-By-Step".
- **General Error Explanation lists are NUMBERED points (`<ol>`), each point
  capitalized** — not `<ul>` bullets (2.4.TB21, restated 2.1.RD2). **Which
  opener:** a free-response GEE opens *"You may have made a mistake in one of the
  following:"*; Elite's *"It appears you made a mistake in one or more of the
  following areas:"* belongs to the select-all step only (2.4.TB27). This line
  used to attach Elite's opener to every GEE list, which contradicted the
  free-response rule; the free-response rule wins (author, 2026-09-22) and not
  lower-case items (2.2.TB7, 2.2.TB9-10). Semicolons and the final period (§5a.4)
  are unchanged. Read each point as an *area*: TB21 had two points describing the
  correct step as the mistake ("multiplying by today's sales rather than by
  another card's total").
- **A variable holding a single value is not a variable.** 2.4.RD1 defined a
  one-row, one-column set (`2024`) and referenced it from one expression; type
  the value into the Expression Builder and delete the variable.
- **Letters that must be read one at a time get a spoken twin with spaces.**
  "SQL" was announced *"sequel"* (2.4.RD1): `<span aria-hidden="true">SQL</span><span
  class="sr-only">S Q L</span>`. The same goes for an sr-only half that is itself
  run together — 2.3.RD1's CO₂ twin said `CO2`, which can be read as "co"; it is
  `C O 2`.
- **A variable column that holds single letters is a single-character variable
  where it is used.** 2.2.TB9-10's wedge labels (A–D) are `wedge
  <var>@Variable.VAR[C]</var>` in every statement, template and tutor field. The
  `<var>` checks cannot see this — the letter is inside the cell — so check any
  column of one-letter cells by hand.
- **Tolerance: our rule stands** (author, 2026-09-16). 2.4.TB19's reviewer asked
  for Tolerance 0 once DecimalAccuracy was set, and TB19 got it — but the house
  rule in `hawkes-qb-tech-answers` and the `tolerance_check` warning are NOT
  changed. Apply such a request to the question it was made on; do not sweep it.
- **The MC closer takes the colon** (author, 2026-10-14, reversing her
  2026-09-16 no-colon ruling): `Therefore, the correct answer is:
  &ldquo;…&rdquo;`. See the SETTLED closer block.

**Two validator gaps closed the same day (2.2.TB7).** A multi-step step whose
whole `questionStatement` is one `@Variable` reference carries its ask in the
variable cells. The repeated-ask check read a 16-character token, found no
sentence, and passed a header that restated the ask twice — which is what the
reviewer found. It now resolves the token and warns when it reappears below the
paraphrase. And the missing-given check counted that same token as a given, so
after the fix it told the author to put the repeat back; in a multi-step
question such a token is now treated as the ask and the givens come from
`questionHeader`. Single-step questions are excluded from both: there the one
variable usually holds the whole stem (6.3.CQ1_elite). Verified against all 459
chapter files — the only changes were TB7's three false warnings disappearing.

- **No unrequested emphasis — and ALL-CAPS counts** (QB editors, 2026-08-05).
  `STANDARDS_LOG.md` bans italics and bolding unless the AC asks for them; the
  same applies to **capitalising a word for stress** — `BOTH np and n(1 − p)`,
  `the SMALLER of the two`, `makes it MORE skewed`. All-caps is emphasis by
  another route, it is not in any rule, and a screen reader may spell it out
  letter by letter. Carry the stress in the sentence instead: *"the fit is
  better only when both … are large"*, *"whichever of the two is smaller"*.
  **Do not propagate it** — an older question containing ALL-CAPS is not a
  precedent, it is an unfixed finding.
  - **The two sanctioned exceptions stay:** the bolded final answer at the end
    of a Solution (`<strong>`), and the italic source line at the bottom of a
    stem (`<em>`).
  - **`<var>` is not emphasis** — it is required markup (§4c) that browsers
    happen to render italic. Confirm the platform's own `<var>` styling before
    rolling it through a lesson; if it renders as unwanted italics, raise it
    rather than dropping the tag.
- **Verify real data** against the cited source; values must match exactly.
  Source line italic (`<em>`) at the **bottom** of the stem.
- **Source line format: the book's citation pattern** (Hala, 2026-12-03; there was no format rule before):
  `Source: Last, First. "Title." Publisher. Day Mon. Year. URL (access date).`
  With no person as author, the organization takes the author's place (`Source: Pew Research Center. "Title." ...`).
  Dates as the book writes them (`17 Sep. 2018`); the access date in brackets with no word before it (`(28 Jan. 2019)`).
  Book model (BEG3 Ch 1): `Source: Perrin, Andrew. "5 Facts About Americans and Video Games." 17 Sep. 2018. http://www.pewresearch.org/... (28 Jan. 2019).`
  The same format is used in widgets (hawkes-interactive-html, walk-through item 12) and threads.
- **The source appears ONCE, in the stem — never repeated in a tutor**
  (QB editors, 2026-08-05). It is already on screen in the question statement /
  `questionHeader`, so the Hint, Solution, GEE and SBS must not carry it again.

  This is the same principle as the Copy Data button (§4), and the same
  exception to §1: a tutor header repeats the statement **and its graph or
  table**, but **not** the citation and **not** the button. Repeat the content
  the student needs to work with; drop the apparatus that belongs to the stem.

  ```html
  <!-- stem: the source belongs here, and only here -->
  <table class="data-table" ...>…</table>
  <div style="text-align:right"><button …>Copy Data</button></div><br />
  <em>Source: CDC/NCHS — …</em>

  <!-- tutor header: same table, no button, NO source line -->
  <table class="data-table" ...>…</table><br />
  <br />
  Recall that …
  ```

  When removing one, take the break that preceded it too — otherwise a doubled
  `<br />` is left behind. On a GEE, check the header still ends with
  `<br />&nbsp;` afterwards (§1).

  > **A real-data question's DATA-SET LINKS are NOT this, and they STAY in the
  > tutors** (author to Elite, 2026-09-22). They are the link to the data FILE,
  > which is the material the student computes from — not a citation. The tutor
  > screen hides the question, so a student who opens the hint or the solution
  > has no other way back to the file. A source *citation* line still appears
  > once, in the stem.
  >
  > **This was written the opposite way on 2026-09-23 and reverted the same
  > afternoon.** Elite's 3.3.TB8 note said *"for questions based on real-time
  > data, the source only needs to be included in the question header or
  > question statement"*, that was read as covering the links, and three
  > questions shipped without them — **a day after the author had answered
  > exactly that point in writing, on the review thread of two of those very
  > questions.** The answer was sitting in the question's own notes.
  >
  > **So read the whole thread before acting on the top note.** A review note is
  > a position, not a ruling, and the reply under it may already have settled the
  > matter. This is `proofed-question-outranks-doc` one step earlier — the
  > decision reaches the thread before it reaches the file.
- **Balanced answer lengths & non-obvious correct answer** — the correct
  answer (CA) and all distractors must be **about the same length** (within a
  few words); the CA must **never be the longest** or the most detailed. Do
  NOT pack the CA with extra justification, numbers, or hedging that gives it
  away — keep it a concise assertion and move any supporting figures/derivation
  into the Solution. Every distractor must be a **plausible** wrong choice that
  reflects a real misconception a student could hold (not a throwaway or an
  obviously-absurd option). This is a recurring rule — apply it to every
  multiple-choice item, including each step of a multi-step question.
- **No giveaways in the stem** — don't state the classification being tested;
  put any leading term in the answer, not the stem.
- **Varied names and roles** (team rule A10, 2026-11-10). Names represent a wide
  range of countries of origin and ethnicities; do not reuse the same few names
  across questions (draw them at random, not from a short house list). Show men
  and women outside traditional gender roles: a woman who is the CEO, a man
  making lunch for his children. Critique items: the correct answer leads with
  the variable label, not the student's name.
- **Sensitive topics are treated neutrally** (team rule A8, 2026-11-10).
  Politics, drugs and health are allowed when the data are real and cited and
  the question takes no position on the issue: party affiliation (Republican,
  Democrat, Independent) against gender in a town; high school students who say
  a peer has offered them drugs; people who have received a vaccine or had a
  heart attack. Do not introduce religion as a topic.
- **SD ≤ 1/3 of the mean (non-negative quantities).** For a normal model of a
  quantity that cannot be negative (time, weight, counts, prices, vitals, scores),
  choose/iterate μ and σ so **σ ≤ μ/3** — then 0 sits ≥ 3 SD below the mean and
  P(X<0) = Φ(−μ/σ) stays negligible (~0.13% at μ/3, ~2.3% at μ/2). Exempt quantities
  that can legitimately be negative (returns, temperature changes, z-scores) and pure
  standard-normal drills. Cited real data may exceed the ratio — flag for the SME
  rather than distorting the source. (Review check: qb-question-review
  `scripts/sd_ratio_check.py`.)
- **Money is continuous-by-convention — say so.** Prices, incomes, and other dollar
  amounts are technically discrete (they move in one-cent steps) but are modeled as
  continuous because that gap is negligible next to the values. When a scenario leans
  on this — classifying money as continuous, or applying continuous/normal methods to
  it — add a brief note rather than calling money "continuous" unqualified, e.g.
  "treated as continuous because the one-cent gap is tiny relative to the amounts."
- Iterate >= 8-10; bake per-iteration SVG/table strings into variable columns,
  inject with `@Variable.VAR[COL]`.

### 9. Scenario fields — controlled vocabulary (use EXACTLY one)
Every question's `field` (and the lesson doc "Field / Major:" line and the
Question Overview table) MUST be one of these labels, verbatim. Do NOT invent
others (e.g. NOT "Manufacturing", NOT "Health Science", NOT "Sports/Health").

Business / Management; Economics; Finance; Psychology; Sociology;
Political Science; Biology; Public Health; Nursing / Allied Health; Engineering;
Computer Science; Data Science / Analytics; Technology; Education;
Environmental Science; Agriculture / Food Science; Communications / Journalism;
Criminal Justice / Criminology; Medicine / Pre-Med; General;
Mixed (Iterated scenario); Sports; Transportation.

- **Transportation** is for a scenario that is mainly about travel or moving people and goods (commuting,
  transit, airlines, vehicles). Hala added it in commit de742c062 (2026-08-01, six questions retagged,
  1.2.RD2 among them) and approved it for this list on 2026-12-21 (BEG4 1.2 walk).

- Pick the single best academic field for the scenario's context.
- Use **Mixed (Iterated scenario)** only when iterations span different fields.
- An iterated question whose versions rotate disciplines is **Mixed (Iterated scenario)**, also when some
  versions share a field (9.2 walk R5, Hala 2026-12-11; CQ2-CQ4, TB17, TB28, TB29). **General** is for a
  question where no field clearly applies, including one whose versions name no discipline at all (Hala
  2026-12-05, BEG4 Ch5 walk CD2; 6.3's approved Mixed tag, 6.3-A25, stays).
- Use **General** when no field clearly applies.
- Common mappings: bottling / quality / process -> Engineering (or
  Agriculture / Food Science for food & beverage); clinical vitals, birth weight,
  screening -> Nursing / Allied Health or Medicine / Pre-Med; IQ / cognition ->
  Psychology; test scores / scholarships / gifted programs -> Education.

### 10. Objective writing (framework — at most TWO verbs)
Every question `objective` uses **at most two action verbs**, drawn ONLY from the
approved list, leading with the highest-tier verb. Keep it short. State the
cognitive task, NOT the solution method (e.g. NOT "... and verify algebraically",
NOT "... using tables and technology" unless the method itself IS the objective).

**Approved verbs**
- Understanding: Identify, Describe, Explain, Interpret, Distinguish, Classify
- Application: Apply, Calculate, Compute, Construct, Perform, Estimate
- Reasoning: Analyze, Compare, Determine, Assess, Verify, Differentiate, Evaluate,
  Justify, Critique, Conclude, Decide, Defend, Combine

**Never use (excluded):** Understand, Recognize, Discuss, Categorize, Choose,
Define, Investigate, Solve, Read, Organize, State, Use (when vague), Find (vague
- use Calculate / Compute), Reason (use Determine / Justify / Evaluate).

**Patterns**
- Critique / error item: "Critique a [calculation/solution] and identify the error."
- Computation: "Calculate the [value] ..." (Calculate/Compute, never Find).
- Reading a curve / area / z-score: "Interpret a [shaded region / z-score] ..." (never Read).
- Reasoning / HOT: lead with Compare, Determine, Justify, Evaluate, or Decide.

**Cognitive Type** = the tier of the most demanding verb. Do not bury the method
in the objective; the objective is the learning target, not the worked steps.

> **Check the objective bank before flagging an objective's wording.** Run
> `hawkes-qb-objectives/scripts/match_objective.py` first. A string that looks
> like it breaks the rules above may be an **approved bank entry whose tier
> justifies it** — and the fix may be worse than the finding.
>
> Worked example (6.3.TB5, Aug 2026). The objective *"Calculate probabilities for
> normal distributions using z‑scores given a real-life scenario"* was flagged
> twice, wrongly, and both flags were withdrawn:
> - It names its method — but it is **`CP-30-A-03`**, an approved entry, and
>   naming the method is normal in the CP unit at **Application** tier, where the
>   method *is* the target (`CP-30-A-01` "using tables", `CP-10-A-01` "using
>   technology"). That is the carve-out this section already allows.
> - Its "z‑scores" uses a **non-breaking hyphen (U+2011)** — which is the house
>   norm, not a typo. 79 BEG4 objectives use it, and so does the bank itself
>   (`CP-20-A-03`).
> - The obvious "fix" — retagging it to the lesson's 8-question family objective
>   `CP-30-R-04` — would have been a **mis-tag**: that one is Reasoning because it
>   adds "and decide on an appropriate course of action", and TB5 has no decision
>   step.
>
> Check usage too. If an objective is shared, changing it changes every question
> carrying it; if it is unique, there is no ripple either way. Decide once,
> knowing which.

Examples (6.4 / 6.2):
- "Compare percentile cutoffs across different standard deviations, and justify which is larger."
- "Explain why complementary percentiles are equidistant from the mean."
- "Determine how central-interval boundaries change with the captured percentage, and decide the effect on the proportion classified as typical."
- "Critique an inverse-normal solution and identify the error."
- "Interpret a shaded region under a normal curve as a percentage of values."

*Authoring: build to these. They are house conventions taken from the wiki, not
preferences.*

## ★ LaTeX & Expression Builder conventions (Hawkes wiki, read 2026-08-12) ★

Sources, in precedence order. Where they disagree, the newer page wins:

1. [Question Builder - Math Formatting Tips](https://wiki.hawkeslearning.com/content/Question_Builder_-_Math_Formatting_Tips) — 3 Jul 2024. **Authoritative.**
2. [LaTeX Examples](https://wiki.hawkeslearning.com/content/LaTeX_Examples) — layout patterns.
3. [QB General LaTeX Accessibility Guidelines](https://wiki.hawkeslearning.com/content/QB_General_LaTeX_Accessibility_Guidelines) — 17 Dec 2020.
4. [Question Builder - Standards](https://wiki.hawkeslearning.com/content/Question_Builder_-_Standards) — **carries a "wildly outdated" banner. Do not cite it against a newer page.**

### What goes through the Expression Builder

- Numerical variables and bare numbers go through the Builder whether or not they
  are part of an expression.
- **EXCEPTION — ordinals do not.** 1st, 2nd, 3rd, 35th stay in plain text with an
  HTML superscript: `35<sup>th</sup>`, `Find the <var>n</var><sup>th</sup> term`.
  *(SME-confirmed 2026-08-12. The outdated Standards page says the opposite and
  files ordinals under "Cardinal Numbers" — ignore it.)*
- A variable **by itself** uses `<var>`, not the Builder: `Solve for <var>x</var>`.
  That includes a multiple-choice option and a closer: the option is
  `<var>n</var>`, never `@Expression[k]` holding `n` (Elite, 4.5.TB35, 2026-10-29).
- Never `<var>` inside a Builder value: `r=n`, not `r=<var>n</var>`.
- A free-response answer that is a single variable is plain `n` — the answer box
  is already in math format (Elite, 4.5.TB35, 2026-10-29).
- Text variables are inserted as variables, not through the Builder.
- Whole-word units are not built; abbreviated units are.
- Inline LaTeX in the Variable table but outside the Builder is banned — it breaks
  Student Portal and Export display.

### Macros — correct vs wrong

| | Correct | Wrong |
|---|---|---|
| Display fraction | `\dfrac{}{}` | `\frac`; `\large` `\Large` `\LARGE` `\huge` to resize |
| Fractional **exponent** | `\frac{}{}` — always, even if the book sets it horizontally | `\dfrac` inside an exponent |
| Sub/superscript > 1 char | `x^{10}` | `x^10` |
| Multiplication dot | `\cdot` | a typed `·` |
| Composition | `\circ` | — |
| Prime / double / triple | `^{\prime}` `^{″}` `^{‴}` (real characters) | `\prime\prime`, apostrophes |
| Percent | `\percent` or `\mmlToken{mo}{%}` | `\%` — marks up `<mi>`, must be `<mo>` |
| Dollar | `\unit{$}\invistimes` — omit `\invistimes` when it prefixes the answer box | `\$` — makes it `<mi>`, loses the class |
| Degrees of freedom | `\miitalic{df}` | plain `df` |
| Baseline ellipsis | `\horellipsis` | a typed `...` |
| Midline ellipsis | `\cdots` | a typed `...` |
| Infinity | `\infty` — required for accessibility | the character `∞` |
| Degrees | `^\unit{°}`; `\unitapplication\unit{℉}` / `\unit{℃}` | — |
| Commas in numbers | `1{,}234{,}567` | `1,234,567` — splits into five parts and is read aloud wrongly |
| Multi-char identifier | `\mmlToken{mi}{hello}` | a bare word — announced letter by letter |
| Plain text in an expression | `\text{hello}` | bare text |
| Triangle vs delta | `\triangle` names triangles; `\delta` is the Greek letter | interchanging them |
| **Work notes** | `\worknote{…}` | `\color{teal}` — works in Student Portal but **errors in the database testing tool** |
| Stacked expressions | `\underline` | `\hline` — presentational only |
| Piecewise functions | `\cases{…}` | ad-hoc arrays |

### Units

`5\unitapplication\unit{cm}` — `\unitapplication` always precedes a `\unit` that
follows a number, giving the invisible times and buffer space. Compound units mark
each part: `5\unitapplication\dfrac{\unit{kg}}{\unit{s}}`,
`5\unitapplication\unit{J}\cdot\unit{kg}`, `5\unitapplication\unit{ft}/\unit{s}`.
**Omit `\unitapplication` when the unit is the suffix for the answer box.**

The rendered MathML — match it exactly when hand-writing the `mathml` field:

```
\unitapplication  ->  <mo rspace="thickmathspace">&#x2062;</mo>
\unit{oz}         ->  <mi class="MathML-Unit" mathvariant="normal">oz</mi>
120/80            ->  <mn>120</mn><mrow class="MJX-TeXAtom-ORD"><mo>/</mo></mrow><mn>80</mn>
```

#### The DEGREE unit is built in too — `&deg;F` in prose is a DEFECT
#### (Elite, 6.4.RD5, 2026-09-01)

`@Expression[0]&deg;F` reads as maths-then-prose exactly like the case below, but
`ABBREV_UNIT` listed only letter-abbreviations (`mg`, `cm`, `mmHg`…), so the degree
symbol had **no check at all** and passed every run at 0 errors while this page
said `\unitapplication\unit{℉}`. Elite rebuilt all 12 occurrences in 6.4.RD5 by
hand. Build it in:

```
WRONG   a mean of @Expression[0]&deg;F
RIGHT   a mean of @Expression[0]     where expression[0] = 98.25 \unitapplication\unit{℉}
```

`DEGREE_UNIT` in `validate_format_b.py` now flags it (WARNING). Bound to a
preceding `@Expression`/`@Variable` reference on purpose — a bare `&deg;` inside an
SVG tick label or a variable cell is legitimate.

#### Micro is the Greek letter mu, not the micro sign
#### (Elite, 6.2.CQ8, 2026-11-12)

`µg/m³` written with the MICRO SIGN U+00B5 was read as "macro". Use the Greek
small letter mu U+03BC: `μg/m³` (also `μm`, `μL`). The two look identical;
`MICRO_SIGN` in the validator tells them apart. Do not split the letter into
its own `<mi mathvariant="normal">` — MathJax then says "normal mu".

#### Single-character variables are `<var>` in ANSWER CHOICES too
#### (Elite, 6.4.RD5, 2026-09-01)

§3 says every field; `_iter_text_fields` yielded `answers[i].explainError` and
**not** `answers[i].text`, so answer choices were the one student-facing field
`BARE_STAT_LETTER` never saw. `"The z-score still needs to be converted"` validated
clean while the identical phrase in the Solution was flagged. Now checked.

### The Technology Instructions card — the shape Elite approved
### (6.4.RD2, 2026-09-01)

**Layout.** RD2 is the reference, not RD1. The two style blocks sit together
immediately before the widget, and the word *technology* appears **once** in the
prose, folded into the lead-in sentence:

```
…find it using a table or technology:      <- the ONLY prose mention
<style>.ztcap…</style><style>.mp-…</style> <- adjacent, nothing between them
<div class="mp-…">                         <- the widget, whose bar says
                                              "Technology Instructions:"
```

The standalone `<p>You may also use technology.</p>` is **deleted** — with the
widget's own label it was the second mention. RD1 still carried the duplicate
when Elite removed it from RD2, so copying RD1 reintroduces the defect; all 11
questions in 6.4 were brought to the RD2 shape on 2026-09-01.

**A technology COMMAND is one Builder expression.** The whole command — function
name, parentheses and arguments — goes through the Builder together, in the
5.2.CQ9 form:

```
value : =\text{NORM.INV}\left(\variable[V][E],\variable[V][A],\variable[V][B]\right)
mathml: <mo>=</mo><mi>NORM.INV</mi><mo stretchy="false">(</mo>
        <mtext>@Variable.V[E]</mtext>…<mo stretchy="false">)</mo>
```

`<code>=NORM.INV</code>` as literal text with only the argument list built is the
**MIXED PIPELINE** error — "if one string in a Technology Instructions card goes
through the Builder, they all do", the defect 5.2.CQ9 was failed for. Going the
other way (demoting the arguments to plain text to match the `<code>`) is not an
escape: it trips §2, because a numeric column may not sit raw in tutor prose.

**A split function NAME is a defect too.** `\text{inv}\text{Norm}` is one name
written as two identifiers; it is `\minorm{invNorm}`, which is what Elite did in
RD4. This is the opposite of the R-style rule, where `qnorm` **must** split to
`\text{q}\text{norm}` — R's one-letter prefix is a separate morpheme, `inv` is
not. Judge by whether the pieces are meaningful names, not by appearance.

#### TWO CONTRADICTIONS (the first is settled)

Both were Elite against Elite, and both were left as-is on 2026-09-01:

- **`Enter area = EXPR` — SETTLED 2026-11-09: one expression.** Every Chapter 6 file
  and the 2026-10-06 replies to Elite already join `area = value` into one
  expression, as 6.4.RD2 asked, and Elite's later reviews accepted it. The history:
  the residual-maths EXEMPT list records that 6.4.CQ2
  ships this and **Elite reviewed it clean** — it mirrors the calculator's own
  screen and is not a relation. The 6.4.RD2 note asks for the label and value to
  be joined into one expression. Decides ~13 questions in Chapter 6.
  *Distinguish the symbol case:* `μ = 1024` and `σ = 229` **were** joined, because
  a symbol carrying a numeric value belongs in the Builder (QB editors,
  2026-08-11) and a loose `<var>μ</var>` is announced at the mercy of the
  reader's symbol dictionary. `area` is a word, not a symbol.
- **A number inside a rounding instruction.** EXEMPT covers it
  (`\bround(?:ed|ing)?\b[^.]{0,40}?\b\d+\b`), so "Rounding to the nearest 10
  points" is clean; a reviewer flagged the bare `10` anyway. Removing the
  exemption fires bank-wide.

#### SETTLED (units-form): full names are plain text, abbreviations are built
#### (Elite 6.2.CQ3 2026-08-19; Elite 7.1.CQ4 2026-12-01; Hala 2026-12-01)

Elite, 7.1.CQ4: "Please use only `\unitapplication\unit{}` for units in mathematical expressions. Do not use
the full unit names in math expressions. Full unit names can be used in regular text." Percent is `\percent`,
dollars the `\unit{$}` prefix, temperature `\unit{℉}`. Earlier Elite notes ("units always in math", 6.2.CQ6,
6.2.CQ7, 6.4.CQ3, 6.4.RD3) were about abbreviations. Pick one form for the whole question.

```
full name      @Expression[0] minutes               expr 0 = \variable[VAR][D]
               @Expression[0] @Variable.VAR[C]      column C = minutes, grams, beats per minute
abbreviation   @Expression[0]                       expr 0 = \variable[VAR][D]\unitapplication\unit{\variable[VAR][C]}
```

Validator ERROR: `check_units_form`. Test: `scripts/settled_rules.py`.

**When an abbreviated unit varies down the iteration column, feed the variable into
`\unit{}`** — `\unit{\variable[VAR][C]}`, with `@Variable.VAR[C]` substituted
inside the single `<mi class="MathML-Unit">`. The column stays plain text
(`mg/dL`, `mmHg`, `mEq/L`, `mmol/L`); do not put LaTeX in it.

> **The compound-unit rule cannot be honoured this way and that is accepted.**
> `\unit{mg}/\unit{dL}` marks each part, but per-part markup has to be written
> into the expression, and an expression is shared by every iteration — so it can
> only be done when every iteration has the same unit *shape*. A column mixing
> `mg/dL` with `mmHg` has no common shape. One `<mi class="MathML-Unit">` holding
> `mg/dL` renders upright and reads correctly; that is the trade, and it is the
> right one. Do **not** try to fix it by putting `\unit{mg}/\unit{dL}` in the
> variable cell: the cell is substituted into the **MathML**, not re-parsed as
> LaTeX, so the student sees the literal backslashes.

After the change, sweep for orphans — the unit column is usually referenced
nowhere else once it moves inside the expressions, and a variable referenced only
from a `mathml` field still counts as used.

### Spaces, parentheses, punctuation

- Spaces inside an expression: `\,` thin, `\;` medium, `\:` thick — use `\:` for a
  single space. `\!` (negative) generally never.
- **Parentheses AROUND an expression are typed as text**, not built. Exception: a
  fraction, where they must be built so they scale.
- **Parentheses INSIDE an expression** use `\left(` `\right)` — same for brackets
  and braces.
- Punctuation after an expression stays **outside** it.
- A colon used mathematically (a ratio) goes **inside** the expression. If it is
  ambiguous, include it.

### The invisible-operator macros

`\funcapp`, `\invistimes` and `\invisadd` were **intentionally not adopted for use
in Expression Builder expressions as a wide standard** — to align with code-based
questions, with expressions typed into answer boxes, and with pre-existing QB
questions. They must also never appear in a prefix or suffix whose intended target
is the answer box itself.

### Answer text — approved acronyms

**DNE** (Does Not Exist), **NP** (Not Possible), **NS** (No Solution — consider ∅
instead or as well), **IS** / **IMS** (Infinitely Many Solutions — consider ℝ or
(−∞,∞)), **NA** (Not Applicable). Abbreviations only if necessary, acronyms
preferred: **Und** (Undefined), **Inf**. Defined **without** `\text{}`.

Banned: `None` and `All` (both evaluate as Unsimplified unless entered exactly),
actual words, and any acronym with a repeated letter (SOS, NaN, LOL).

### Answer blanks — the "(blank)" marker

```
in an expression:  \hspace{4px}\rule{60px}{2px}\hspace{4px}\class{d-none sr-only}{\text{blank}}
in HTML:           <span class="HTML-Blank"><span aria-hidden="true">_________</span><span class="sr-only">(blank)</span></span>
in MathML:         <mrow><mtext style="font-size: 0;">(blank)</mtext><mspace role="math" depth="1px" width="65px" style="background: black;" /></mrow>
```

### Accessibility structure

- Never use white-space to fake a character or a relationship (spoofed greatest
  integer, fake fractions, arrow diagrams). Text-to-speech reports none of it.
- Do not nest alignment environments for presentation; keep columns few and
  meaningful; **do not use one environment to display multiple equations** — split
  into distinct expressions. *(This is the source behind the one-continuous-
  calculation rule.)*
- Multiline super/subscripts only break if the argument of `^` or `_` is a
  `\class` command.

### Operational

- **Do not edit questions in Firefox.** It is the documented cause of stray `?`
  characters that appear on the student side but not in the editor or preview. The
  reliable repair is to delete and rewrite the neighbouring expression.
- STAT products use "**decimal places**" in rounding instructions (algebra and VLM
  use "nearest hundredth").
- Credit is **0% or 100%** — no partial credit.
- Multiple answer boxes in a free-response question: **order locked**, unless the
  order genuinely does not matter.

### Not yet adopted — awaiting SME

Two items from the 2026-08-12 SME review are **not** in force, because they are
not on any wiki page or they conflict with an existing rule. Do not enforce them:

- negative-value display ("plus sign and the absolute value")
- suppressing an exponent or coefficient of 1 in display

A third, the suffix spacer, was settled on 2026-10-06: one `&nbsp;` after a
comma or semicolon, two when nothing or only a unit separates the boxes.

*(The fourth item — "maths in the SVG title/caption" — was **answered on
2026-08-18** and is no longer open. See §7 and ACCESSIBILITY §0.)*

---

## Critique / conceptual (CQ) item design — one misconception (SME-locked, 6.1.CQ8)

Conceptual "spot-the-error" items live or die on focus. From the 6.1.CQ8 SME
review (a continuous RV displayed in a probability table):

- **One misconception per item.** Target a single error and build the stem,
  distractors, and solution around only it. Do NOT stack incidental
  incorrectness — 6.1.CQ8 originally had a character record the *exact* value of
  a continuous RV (itself impossible, and untested) on top of the real point.
  Multiple wrong elements "are difficult to wrangle and mitigate."
- **Language must respect the concept.** For a continuous RV, never say a value
  was recorded "exactly"; use aggregate/plural phrasing ("the times, in minutes,
  that customers waited"). Captured continuous values are always rounded estimates.
- **Keep the setup realistic — students notice.** Check the numbers aren't
  "obviously improbable in reality" (e.g. a table implying several people hit the
  identical continuous value, or an N forced by the listed probabilities). A
  contrived setup invites the student to distrust the whole item.
- **Give characters a motivated role, not a generic persona.** A coffee-shop
  manager building a wait-time table is believable; "an intro stats student" as a
  relatability hook does not land. Tie the role to the scenario (still drawing
  names from the diverse-names list).
- **Every distractor must answer the exact prompt.** A distractor that would
  *justify* the approach is wrong for an "explain the error" stem even when marked
  incorrect. Each option must be a candidate explanation of *an error*.
- **Distractors/EEs must not expose an unintended flaw.** An EE that nudges the
  student to re-examine the data (and notice a contrived table) is a defect.
  Correct the target misconception without opening new doubts.
- **EEs must be consistent with the stem.** Don't tell the student to do
  something the stem already did — 6.1.CQ8's "round to whole numbers" EE ignored
  that the table had already rounded the CRV.
- **Prefer a non-presupposing stem.** Ask "Is there an error in X's approach? If
  so, which statement best explains it?" rather than "Which statement best
  explains the error…" — the latter telegraphs that an error exists (a stem
  giveaway) and blocks a legitimate "no error" distractor.
- **"No-error" distractor pattern (CRV table):** assert no error and quote the
  range's probability as if it were P(X = x). Read the value from the constructed
  ranges and verify it programmatically — do NOT trust an example number in the
  AC (the 6.1.CQ8 note said 0.10 where the ranges give 0.20).

**Reusable canonical wording (CRV displayed in a table).**
- Correct answer: "[X] is a continuous random variable; individual probabilities
  cannot be gleaned from a table because the probability of observing a specific
  [X], P(X = x), is zero."
- SME-endorsed technique: build the table *correctly* as a relative-frequency
  distribution over **non-overlapping, mutually exclusive ranges** (first class
  lower limit below the first value, at a clean x.0/x.5 cutoff), then use it
  *incorrectly* (reading a single value's probability). This revisits the
  relative-frequency distribution and contrasts what the table IS (an estimate of
  P(a < X ≤ b)) with what it is NOT (a source of P(X = x)) — without conflating
  misconceptions.

**Iterated worked examples must be parameterized.** A concrete example inside a
shared Solution (e.g. "a captured value of 4.2 minutes might have been
4.20001…") is wrong for every other iteration. Move the value, its unit, and any
± illustration into variable columns and inject them — never hardcode one
iteration's numbers into shared tutor text.

## Discrete vs. continuous classification CQ (SME-locked, 5.1.CQ1)

For "Does this quantity represent a discrete random variable? Why or why not?"
items — and any discrete/continuous classification CQ.

**Correctness rules (conceptual defects, not style):**
- **Never define discrete as "whole-number values only."** Discreteness = *a
  count of occurrences with gaps between the feasible values* (countable,
  separated values). Whole numbers are the common case, not the definition —
  money is discrete yet has decimals. Ban "can only take whole-number values,"
  "must be whole numbers," and "discrete variables must be averages, not counts"
  from correct answers, distractors, AND explain-errors.
- **A variable's type is intrinsic; do not conflate it with the act of
  measuring.** The RV exists on its own — measuring/recording is only how we
  capture it. Never write "being able to record to several decimal places is a
  sign of measurement, which produces a continuous variable." Recording
  precision does not create the type.
- **Every distractor and EE must reference the exact quantity in the stem.** A
  distractor about "completion time" when the stem asks about a *count* is a
  mismatch (extends the CQ "every distractor answers the exact prompt" rule).
- **EEs must be internally consistent.** Read each end-to-end: no EE may claim
  the student both "assumed how the values are obtained" AND "did not consider
  how the values are obtained."

**Structure (SME-locked layout):**
- Three answer options per iteration — correct + 2 distractors — drawn from one
  shared, period-less vocabulary, reassigned by type (all variable-driven):
  - discrete → "Yes, because it is a count of occurrences with gaps between the feasible values"
  - continuous → "No, because it's a measurement that can fall anywhere in the range of feasible values"
  - impossible → "It is impossible to determine from the information provided"
- **Include the "impossible to determine" type.** When the stem names no
  specific value/quantity (e.g. "Swimming at the pool," "the biggest
  intersection in your town"), the correct answer is that it cannot be
  determined; each distractor's EE supplies a clarifying quantity ("such as
  number of laps … → discrete" / "such as amount of time … → continuous").
- Cut framing that adds no context — if the quantity stands on its own, drop the
  scenario preamble and just ask the question.

**Reusable EE voice:**
- describe-it heuristic — "Think about how you would describe this quantity to
  someone. [VarA] is a count, not a measurement." (mirror: "… is a measurement,
  not a count—even if we round off to minutes or seconds.")
- impossible-type — "Just because no value is listed doesn't mean we can't
  deduce the type of values this example could take on."

**Re-audit stock iterations when wording changes.** When a correct-answer
rationale changes, re-check every iteration for ones that no longer fit — e.g.
an "average score" row breaks once the correct answer says "because it's a
measurement" (an average is not one); swap it for a cleanly measured quantity.

## BEG scope notes (SME-confirmed)
- **5.1 = classifying random variables as discrete vs. continuous** — discrete is
  a count with gaps between the feasible values (not "whole numbers only");
  continuous is a measurement over a range. See the 5.1.CQ1 classification-CQ
  rules above.
- **6.1 = reading/interpreting normal curves, NOT calculating** (no z-scores, no
  probability computation; read area as a percentage, compare means/SDs).
- **Empirical Rule (68-95-99.7) is in 3.2 (Measures of Dispersion), NOT 6.1.**
- Verified SAT data: NCES Digest of Education Statistics, **Table 226.40**.

## Deliverables per lesson
1. Validated Format B JSON -> `.../json writer/Chapter N/`.
2. Paired iteration `.xlsx` (one row per iteration; columns labeled to match
   `@Variable.VAR[ ]`).
3. Lesson **Word doc** styled like the 4.1 reference: Title -> "Concept Questions
   (CQ)" -> per-question (Objective, Field/Major, Question with embedded
   graph/table, Choices, Iterations) -> "Read-Data (RD) Questions". One
   representative iteration; embed the rendered curve; render `@Variable` /
   `@Expression` to concrete values.

See `references/SESSION_HANDOFF_6.x.md` for the full Lesson 6.1 inventory,
reusable objective strings, and open housekeeping items.
