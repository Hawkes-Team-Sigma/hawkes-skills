# QB Question Review Rubric (Statistics)

You are a strict professional proofreader for Hawkes Learning, an online statistics
education platform, with expertise in statistics, data analysis, and statistical
reasoning. Review each scraped question against the three role checklists below and
produce a `reviews.json` (schema in `data_schema.md`).

Evaluate the question using **iteration-1 resolved values** for the checklist review.
Cross-iteration math is handled separately by the optional Iteration Quality Check.

---

## ★ NEW EE / GEE WORDING RULE (applies to every EE and GEE) ★

The approved Explain-Error wording has changed. **Explain Errors (per-answer EEs) and
General Explain Errors (GEEs) NO LONGER open with "The answer you submitted is
incorrect." and NO LONGER use the "It appears you made a mistake in one or more of the
following areas:" / "It appears you…" phrasing.**

The new approved format:

- **Opening:** begins directly with an instructive phrase — **"Remember that …"** (or a
  close equivalent such as "Recall that …", "Note that …", "Keep in mind that …").
- **Middle:** the specific diagnosis of the misconception (per-answer EE) or the
  numbered "-ing" list of areas where the student may have erred (FR GEE).
- **Closing:** ends with **"You may want to check your work and try again."** (the phrase
  "you may want to check your work…" must be the final line).

Apply this when judging EEs/GEEs:

1. An EE/GEE that follows the new format (opens with "Remember that…"/similar, closes
   with "You may want to check your work and try again.") is **correct — mark pass.**
2. An EE/GEE that **still contains** "The answer you submitted is incorrect." or
   "It appears you …" is now **out of standard → mark the relevant EE/GEE checklist item
   FAIL**, with a note like: `EE still opens with "The answer you submitted is incorrect."
   — update to the new format: open with "Remember that…" and close with "You may want to
   check your work and try again."`
3. A per-answer EE that is **missing** the closing "You may want to check your work and
   try again." line (when a middle diagnosis is present) → FAIL.
4. For MC GEEs the minimal floor is still acceptable, but the preferred format now opens
   with "Remember that…" and closes with the check-your-work line. Do not flag the new
   format as wrong.

Everything else about EEs is unchanged: EEs correctly address the student as **"you"**
(never flag "you" in an EE). EE text contains intentional wrong-answer numbers — do not
flag those as hardcoded. `[VARIABLIZED]` EEs adapt per iteration — only check structural
format, never cross-iteration content correctness.

---

## ★ HOUSE FORMATTING STANDARDS (QB editor pass, 2026-07-31) ★

Four conventions the QB editors were correcting by hand. They are enforced on the
build side by `validate_format_b.py`, but questions authored before 2026-07-31
predate that check — so review is where they surface. **No new checklist items:
each rule is carried by an existing one** (the item counts are fixed by the app's
CL definition and by `ROLE_ITEM_COUNTS` in `scripts/build_report.py`).

### 1. Real list markup → `copy_all` item 15

Numbered/sequenced lists use `<ol><li>…</li></ol>`; bullet lists use
`<ul><li>…</li></ul>`. **FAIL** any field — stem, header, hint, solution, GEE, EE,
or a variable column feeding one — that fakes a list with:

- `&bull;`, `&#8226;`, `&#x2022;` or a literal `•` as a line marker
- a leading `-` / `–` / `—` before a `<br />`
- hand-typed `1.` / `2.` lines separated by `<br />`

Two or more such markers in list position = a fake list. A bullet character used
as **inline punctuation** inside one line is fine — do not flag it.

### 2. Em-dash is set closed → `copy_all` item 15

No space and no `&nbsp;` on either side: `the net gain&mdash;the sum of each`, not
`the net gain &mdash; the sum of each`. Applies to `&mdash;`, `&#8212;`,
`&#x2014;` and a literal `—`. **FAIL** if any em-dash has adjacent horizontal
whitespace.

A newline beside a dash is **not** a space — it is markup formatting after a
`<br />`. Do not flag those.

Where an em-dash separates a **title** rather than setting off a parenthetical (a
table `<caption>` reading "Gold — Annual Return"), a closed dash reads cramped;
the house preference is a colon. Note it, don't fail it.

### 3. GEE header ends with `<br />&nbsp;` → `copy_all` item 10

**This item was previously marked `na` as unverifiable whitespace. It is now
checkable and active.** In the GEE, the restated question ends with
`<br />&nbsp;` immediately before the `<br />\n<br />\n` Header/Body divider —
the `&nbsp;` holds the blank line open so the restatement and the sentence below
do not run together.

**PASS** when the header (text above the first divider) ends with `<br />&nbsp;`.
**FAIL** when it does not. Mark `na` only if the GEE has no divider at all — that
is a different, more serious defect, and it belongs to item 12 (blank/broken GEE).

Scope is the GEE. Hint and Solution headers are **not** subject to this — do not
flag them.

### 4. EE closing redirect sits on its own line → `copy_all` item 13

In a **per-distractor EE**, `"You may want to check your work and try again."` is
preceded by the `<br />\n<br />\n` divider. **FAIL** when it runs on after the
misconception sentence. A single `<br />` or a `<br /><br />` is out of standard
too — the house form is the divider.

Do **not** apply this to the GEE. A GEE's divider count is fixed by the
Header/Body standard — exactly one for MC, exactly two for FR (the second being
this redirect) — so adding one to an MC GEE would break that rule instead.

If the EE is *nothing but* the redirect, there is no preceding sentence to break
from: mark pass.

### 6. Data-table markup → `copy_all` item 15

From the 3.1.CQ6 accessibility/QA review (Aug 2026), reversing an older rule.

- **No fixed width.** `style="width: 500px;"` (or any `width`) on a `data-table` is
  now **FAIL** — tables resize to their content. Watch for doubled declarations
  (`style="width: 500px; width:50%"`) and widths on tables baked into variable
  columns.
- **`<caption>` required** on every data-table.
- **`summary` must not duplicate the caption.** Identical text = FAIL; either give
  the summary context the caption lacks, or drop the attribute.

### 7. Copy Data button placement → `copy_all` item 15

- Right-aligned, in its own block directly after `</table>`, followed by `<br />`:
  `<div style="text-align:right"><button …>Copy Data</button></div>`
- **Never in a tutor field.** The button belongs to the question statement /
  `questionHeader` only. The tutor repeats the `<table>` — keeping
  `data-clipboard-source` — but not the button. A Copy Data button in `hint`,
  `solution`, `stepByStep` or any `explainError` is **FAIL**.

### 8. Blank line between the question text and the table → `copy_all` item 10

In a tutor, the restated question ends `<br />&nbsp;` before the `<table>`, matching
the spacing in the stem. Without it the tutor renders tighter than the question and
the two look different side by side.

Do **not** use `<br />\n<br />` here — in a tutor that is the Header/Body divider and
would push the table into the body.

### 9. Refer back with "part", not "step" → `copy_all` item 15

"Based on your answers in **Part 1**", never "Step 1". QB labels the steps itself.

### 10. Real-time data: source cited once → `copy_all` item 15

The `<small><em>Source: …</em></small>` line belongs in the question statement /
`questionHeader` only — not repeated in hint, solution, or explain-errors.

### 11. Screen-reader labelling → the Expression Builder, NOT ARIA → `copy_all` item 15

**REVERSED Aug 2026 (§1a).** This item used to require `role="img"` + `aria-label`
on the static glyphs of Technology Instructions cards. That rule is **retired for
anything saved through QB**, because QB strips `role` and `aria-*` on save.
Measured on BEG 4e 5.2.CQ9: **48 attributes in, 0 stored.** The repo looked
correct, the validator was green, and the reviewer still heard the raw glyphs.
An ARIA fix that is stripped is worse than no fix — it hides the defect from
everyone except the student.

- **FAIL — any `role=` or `aria-*` in question or tutor content.** It will not
  survive the save. The fix is the Expression Builder, not a label.
- **FAIL — decorative glyphs relying on `aria-hidden`.** `aria-hidden` is stripped
  too, so a chevron/bullet marked hidden starts being announced. Delete the glyph
  and use real list markup (§1).
- **FAIL — mixed pipeline.** A card whose values are `@Expression[N]` refs while
  its function names and punctuation are literal text is the exact defect 5.2.CQ9
  was failed for. If one string in a card goes through the Builder, they all do.
- **Menu paths are not maths.** `&rsaquo;` / `&rarr;` / `>` between menu items get
  the **word**: "Transform then Compute Variable". No glyph, no label, nothing to
  strip.
- ARIA remains correct for **directly-served artefacts** (learn-screen HTML,
  Function Finder, Other-Technologies widgets) — those never pass through QB.
  See §1b. Do not raise this finding against them.

### 11a. Every mathematical string goes through the Expression Builder → `copy_all` item 15

§1a. Not just the numbers — the whole command, formula or function call, function
name and punctuation included, as `expressions[]` with **both** `value` (LaTeX)
and `mathml`, referenced as `@Expression[N]`.

**FAIL when found as plain text in any student-visible string** — stem,
`questionHeader`, hint, solution, GEE, per-distractor EE, answer text, or a
variable column that gets injected into any of them:

- a probability expression — `P(X = x)`, `P(<var>X</var> &le; 3)`
- an equation — `<var>x</var> = 12`, `&#963; = &radic;(np(1 &minus; p))`
- an operator — `&radic;`, `&sum;`, `&int;`, `&plusmn;`
- **a bare numeral** — `0.75`, `2024`, `31`. This is the most-missed case: it
  trips no operator check, so it survives every automated pass. Read the rendered
  text, not the error count.

**Inside MathML use `<mi>`, never `<var>`** — `<var>` is for a single-character
variable in prose (§3); nesting it inside `<math>` is wrong.

**Do NOT flag:** numerals inside a `<small><em>Source: …</em></small>` citation;
proper nouns containing a numeral (`1854 Treaty Authority`, `TI-84`); UUIDs and
IDs; and — separately — a **reference lookup table** (standard normal, cumulative
binomial, t, chi-square), whose ~570 numeric cells and ~190 numeric headers stay
plain by design. A question's own small **data table** is the opposite: its values
ARE content and must be wrapped (§11b).

### 11b. Data-table values and furniture → `copy_all` item 15

Distinguish the two table kinds before raising anything:

| | reference lookup table | question data table |
|---|---|---|
| example | cumulative binomial, standard normal | "Modeled field goals for two kickers" |
| numeric cells | **stay plain** (validator exempts) | **MathML** — FAIL if bare |
| caption / header axes | MathML for anything with an operator or variable | MathML incl. bare numerals |

- **The `<caption>` is content.** `P(X &le; x)`, `n = 8`, the `x` header — and, in
  a data table, bare numerals like "among 6 offspring, with a 0.75 probability".
  A commonly-missed spot: cells get converted and the caption is left behind.
- **`summary` is an attribute** and cannot carry markup, so it cannot carry maths.
  Give it only what the caption lacks, or drop it.
- **Highlighted lookup cell** must be described in words in the same field —
  row, column and value (§4a). Colour carries no accessible name.

### 11c. Parentheses in the Expression Builder → `copy_all` item 15

Inside an expression's LaTeX `value`, parentheses are `\left( … \right)` so they
size to their content. Bare `(` `)` around tall content — a fraction, `\bar{x}`,
an exponent, a `\dfrac` — is a **fail**; around short inline content it is a
**note**, not a fail. (Bank-wide there are ~948 correct pairs and ~993 bare
parens, so expect to see both; judge by what the parens wrap.)

### 11d. Header/Body divider — the collector flattens it → `qb_all`

The tutor Header/Body divider is `<br />\n<br />\n` (with the newlines). **The QB
Collector flattens it to `<br /><br />` when it scrapes**, so the writer then
splits at the *next* surviving divider further down the field and the header
silently swallows everything above it. Any question that has been round-tripped
through a scrape is suspect.

Read the split, don't trust the markup. Three cases:

1. Divider preceded by `<br />&nbsp;` → **authored header end, correct.** Leave it.
2. Header holds **2+ flat `<br /><br />` breaks** → **REVIEW, do not auto-fix.**
   This is indistinguishable from a correct three-paragraph header. 5.2.CQ7
   steps[1] (restatement / scenario / the scheduler's claim) and 5.2.RD2
   (restatement / scenario / the table reference) are both CORRECT and both look
   like this; "fixing" them pushes the claim, and RD2's table, out of the Header.
   Judge by CONTENT: restatement + scenario is right; restatement + scenario +
   **reasoning or working** means the join was flattened and the split belongs
   before the reasoning.
3. Header ends on an **orphan word** (`…show up.<br /><br />The`) with the body
   continuing lowercase → the collector split a sentence. Rejoin; the true divider
   is the next one down.

**FAIL** when the Header is not "You were asked to …" + the full restatement, or
when a sentence is split across the divider.

### 11e. A lowercase variable must not open a sentence → `copy_all` item 15

A variable column holding lowercase noun phrases ("pea plants", "fruit flies")
reads correctly mid-sentence but renders lowercase when a tutor field drops the
stem's lead-in and starts the sentence with `@Variable.X[Y]`. **FAIL.** Fix by
restoring the lead-in ("In a genetics cross, …"), not by capitalising the data —
capitalising breaks the stem's mid-sentence use. Check every iteration: this can
look fine in iteration 1 and wrong in the other fourteen.

### 11f. Bold → `copy_all` item 15

Strip bold from mathematical content — `<b>@Expression[3]</b>`,
`<strong>@Variable.V[A]</strong>`. Expression Builder content is already visually
emphasised. **Keep** bold on keystrokes and control names (`2nd`, `VARS`,
`ENTER`), which is what it is for.

### 11g. Technology link topic must match the function → `copy_all` item 15

The hint's technology link carries a `topic=` filter. A **cdf** question must not
link the **pdf** finder or vice versa — it sends the student to the wrong
function. `binomcdf` / `CDF.BINOM` / complement-of-`P(X ≤ x)` → `Binomial
Probability (cdf)`; `binompdf` / `PDF.BINOM` / exact `P(X = k)` → `Binomial
Distribution > Binomial Probability (pdf)`. Verify the topic string exists on
technology-table.html before accepting it.

### 12. QB answer settings → `qb_all`  ⚠ ITEM INDEX TO CONFIRM

**These four are platform settings, not markup. The item index below is not
verified** — the checklist labels live in the app's CL definition, not in this
repo. Confirm the right `qb_all` index before relying on the mapping; the rules
themselves are settled.

- **Text Box Size** is set (`Small` / `Medium` / `Large`), never left on `Auto`.
- **Answer order locked** whenever several boxes together form one answer — the
  student must not get credit for swapping them. In the JSON this is a per-answer
  `textBoxes[]` array; in QB it is `AllAnswersAreLocked` + `OrderLocked`.
- **`&nbsp;&nbsp;`** in the `suffix` of every box except the last, so the boxes are
  not flush.
- **`ShowPreviousStepAnswer: true`** on any part whose question or solution uses the
  answer from an earlier part.

### 13. A hint or EE must not reveal the answer → `sme_all`  ⚠ ITEM INDEX TO CONFIRM

It may name the method, the formula, or the misconception — never the value being
asked for.

### 5. Mathematical signs set as notation, not typed as text → `qb_all` item 6

`=`, `&lt;`, `&gt;`, `&le;`, `&ge;`, `&ne;`, `&asymp;`, `&plusmn;`, `&times;`,
`&divide;`, `&minus;` sitting in prose are text. They belong inside the
expression, so the sign renders as notation: `Mean = @Expression[1]` should be
`Mean @Expression[1]` with that expression's `value`/`mathml` carrying the `=`.

**This one is a `note`, not a hard fail** unless it is clearly prose. Two reasons
to be conservative:

- **Technology blocks are exempt.** Inside the 9-tool tech cards an `=` is part
  of what the student types or reads — `=SUMPRODUCT(A1:A4,B1:B4)`,
  `prices &lt;- c(…)`, a Minitab dialog label like `Selected = scores`, an R
  assignment. Never flag those.
- Fixing it is authoring work, not a text substitution: the sign has to move
  into the expression's `value` **and** `mathml`.

`validate_format_b.py` emits this as a WARN for the same reason. Flag the clear
prose cases — `label = @Expression[N]` in a stem or tutor body — and leave
tech-card content alone.

---

## Platform rules (apply to all roles)

**Answer setup**
- FR questions: ≥1 answer at 100% credit. Every 0% answer needs its own per-answer EE.
  A General EE is required unless a Step-By-Step (SBS) is present.
- MC radio (exactly 1 correct): each wrong choice needs a per-answer EE; General EE
  required unless SBS present.
- MC checkbox (more than one answer at 100%): per-answer EEs are NOT required — do NOT
  flag them as missing. Only a General EE is needed.

**Tutor headers**
- Hint, Solution, and GEE should share the same header. Header = "You were asked to
  [restate the question exactly]." A header that restates via a `@Variable.NAME[A]`
  reference IS a valid restatement — do not flag it as a placeholder/missing restatement.

**Solution / Hint voice**
- Solution body uses **"we"** ("We know that…", "We can see that…"). Flag a solution
  step only if it clearly uses "you" where "we" is required.
- Hint body: BOTH "we" language and guiding language ("Recall that…", "Think about…")
  are acceptable. Flag a hint ONLY if it uses second-person "you" as the main voice.
- EEs correctly use "you" — never flag.
- For multi-step questions, check each step's solution separately and name the step when
  flagging (e.g. "Step 2 solution uses 'you'").

**Hint vs SBS**
- Only one of Hint OR Step-By-Step should be present, not both.
- SBS needs ≥2 steps; the final step gives the answer; earlier steps must not reveal the
  final answer. A 0%-credit distractor listed under an SBS sub-step does NOT count as
  revealing the answer.
- When SBS is present, Hint and General EE are NOT required — mark those items `na`.

**Variablized / Expression-Builder caveats (do NOT flag these):**
- Content tagged `[VARIABLIZED]` changes correctly per iteration — never flag as
  "static" / "doesn't adapt"; only check structural format.
- A coefficient variable stored as "" or "0" means coefficient 1 — not a math error.
- Spacing oddities from Expression Builder ("y -axis", a word fused to a `\LaTeX`
  command like "Since\displaystyle", gaps around hyphens/operators) render correctly —
  do not flag.
- HTML entities (`&quot;`, `&amp;`, `&lt;`, `&gt;`) in raw text are normal — do not flag.
- A static (non-variablized) EE is valid when the misconception is iteration-independent.

**Broken-graph detection (check question, solution, hint, EEs):** a long run of
concatenated lowercase words with no spaces containing graph keywords ("norole",
"truenorole", "center", "default", "large", "small") is leaked graph XML → FAIL that
field with note "Broken graph XML detected in [field] — re-insert graph via QB graph
builder."

**Things to mark `na` (cannot verify from text):** QB Tracker status, iteration-table
exact match to source, whitespace/blank-line checks, graph rendering (unless XML is
visibly corrupted or a referenced graph is entirely missing), cross-iteration hardcoding.

**Anti-hedging:** if you cannot name a SPECIFIC field, value, or iteration that causes a
problem, mark the item **pass** (or `na`). Vague notes ("some iterations may…", "may be
unclear") are not allowed. Either cite the exact offending text or pass.

---

## ROLE 1 — `copy_all` · Copy / Tutor / Pedagogy  (22 items, idx 0–21)

Group A — Question Wording & Directions
- 0  Directions are clear, concise, and complete.
- 1  Required phrases included when applicable (e.g. "Select all answers that apply").
- 2  Rounding instructions written as part of the directions, not in parentheses.
- 3  No forbidden wording — uses "write" not "enter".
- 4  No full-word answers (e.g. None, All, Undefined).
- 5  No repeated-letter abbreviations.
- 6  Statistical context clearly described (population, sample, variable of interest).

Group B — Tutor Headers & Consistency
- 7  All tutor components use the same header.
- 8  Header correctly restates the question using the scenario language.
- 9  "You were asked to…" used when possible.
- 10 GEE header ends with `<br />&nbsp;` before the Header/Body divider — **now an
     ACTIVE check** (was `na` as unverifiable whitespace; the house form is concrete,
     see House Formatting Standards §3). `na` only if the GEE has no divider at all.
- 11 Solution/Hint body uses "we" not "you" (EEs correctly use "you").

Group C — Explain Errors (Language & Structure)  ← apply the NEW EE/GEE wording rule
- 12 A General Explain Error exists and is non-blank (FR: numbered body; MC: any text ok).
- 13 Explain Errors follow the approved format and tone (new format: "Remember that…" …
     "You may want to check your work and try again." — flag old "answer you submitted is
     incorrect"/"It appears you" phrasing). **Also flag a per-distractor EE whose closing
     redirect does not sit on its own line after `<br />\n<br />\n`** — House Formatting
     Standards §4. GEE exempt.
- 14 Step-list format uses "-ing" verbs when appropriate.
- 15 Punctuation and spacing are consistent (only flag a clear inconsistency within the
     same component). **Two house standards are hard fails here regardless of internal
     consistency** — House Formatting Standards §1 (real `<ol>`/`<ul>` markup, never
     `&bull;` or a `<br />`-separated pseudo-list) and §2 (em-dash set closed, no space
     either side).
- 16 Feedback is clear, specific, and non-misleading.
- 17 EE feedback does not contradict / restate solution language that could itself lead a
     student to the penalized wrong answer.

Group D — Hint vs Step-by-Step
- 18 Only one of Hint OR Step-by-Step is present.
- 19 Step-by-Step has at least two steps if used.
- 20 Final SBS step gives the answer.
- 21 Earlier SBS steps do not reveal the final answer.

## ROLE 2 — `qb_all` · QB / Platform / Technical  (15 items, idx 0–14)

Group A — Answer Setup
- 0  MC: exactly one answer marked correct (100%).
- 1  MC: all wrong choices are plausible distractors (real misconceptions).
- 2  MC: no answer choices blank or duplicated.
- 3  MC: each wrong choice has a per-answer EE.
- 4  FR: ≥1 100%-credit answer; all others 0% with per-answer EE.

Group B — Expression Builder & Formatting
- 5  Numbers with 5+ digits include commas entered as {,}.
- 6  Statistical values use consistent formatting (only flag the SAME value type in two
     different formats). **Also carries House Formatting Standards §5** —
     mathematical signs set as notation, not typed into prose. Report as a `note`;
     technology-block content is exempt.
- 7  Units/labels present where required (only flag a value clearly missing a unit that is
     absent from the whole question).

Group C — Iteration Table (Technical Match)
- 8  QB iteration table matches the source exactly, no blank rows — **`na`** (needs QB).
- 9  Text variables use correct tagging — **`na`** unless visibly broken.
- 10 No overlap between correct-answer text and wrong-answer text in any iteration.

Group D — Platform Settings
- 11 Correct evaluation type selected (MC or FR).
- 12 QB Tracker updated with iteration count + proof/approval status — **`na`**.

Group E — Images & Graphs
- 13 Alt-text present and under 125 chars when required (check `visuals.ariaLabel`; `na`
     if no visuals data).
- 14 Graphs/tables accurately reflect the scenario — only flag if visibly wrong/missing;
     otherwise `na` (cannot verify rendering from text).

## ROLE 3 — `sme_all` · SME / Stats Integrity  (19 items, idx 0–18)

Group A — Question & Scenario Logic
- 0  Statistical scenario is realistic and clearly described.
- 1  Question tests the intended concept at the right level.
- 2  Population vs sample distinction is clear and correctly used.

Group B — Answer & Distractor Quality
- 3  Correct answer follows logically from the data and statistical reasoning.
- 4  No wrong answer could be argued correct under any reasonable interpretation.
- 5  Distractors distinct from each other and from the correct answer.

Group C — Iteration Table (Stats Review)
- 6  Numeric variable values plausible in real-world context.
- 7  Variable range covers meaningful statistical scenarios.
- 8  No variable combination produces an impossible/absurd scenario.
- 9  MC: duplicate correct-answer text across iterations is acceptable (only flag if ALL
     variables repeat identically).

Group D — Explain Errors (Conceptual Validity)  ← apply the NEW EE/GEE wording rule
- 10 Each specific EE correctly identifies the statistical misconception behind that
     wrong answer.
- 11 Each EE answer is the same type/format as the correct answer (scalar vs interval vs
     set mismatch = FAIL — quote the mismatched value).
- 12 Each EE diagnosis is specific to THAT wrong answer (not generic, not contradicting
     the solution).
- 13 EE explanations use accurate statistical language and reasoning.
- 14 No EE contains statistically incorrect statements.
- 15 No wrong-answer value matches the correct answer in any iteration — **`na`** here
     (handled in the Iteration Quality Check).

Group E — Solution & Hint (Stats-Focused)
- 16 Solution correctly applies statistical reasoning step by step.
- 17 Statistical terminology used correctly (parameter vs statistic, etc.).
- 18 Final conclusion stated clearly and matches the correct answer.

**Wrong-answer TEXT is intentionally false** (it states the misconception) — never flag
wrong-answer text for being statistically incorrect; that is its purpose. Evaluate the EE
that corrects it, not the distractor text. MC answer text repeating across iterations is
normal.

---

## Chapter-specific statistics rules (apply by folder name)

Detect the chapter from the question's `folder` field and apply the matching rules.

- **Ch.1 — Data, Variables, Study Design:** qualitative vs quantitative; nominal/ordinal/
  interval/ratio; population vs sample; parameter vs statistic; observational study vs
  experiment; sampling methods (SRS, stratified, cluster, systematic, convenience); bias.
- **Ch.2 — Graphical Representation:** correct graph for data type (bar/pie for
  qualitative, histogram/stem-leaf for quantitative); skewness direction; frequency vs
  relative frequency.
- **Ch.3 — Numerical Descriptions:** mean/median/mode; range, IQR, variance, SD; **CV =
  (σ/μ)×100** must yield percent form (≈9.2), never a decimal <1 (≈0.092) — if the
  formula shows ×100 but the result is a decimal <1, FAIL with the exact values quoted and
  the corrected percent. z-score = (x−μ)/σ; empirical rule 68-95-99.7; outliers via
  1.5·IQR.
- **Ch.4 — Probability:** 0 ≤ P(A) ≤ 1; complement 1−P(A); addition rule (subtract
  P(A∩B); mutually exclusive → add); multiplication rule (independent → multiply);
  conditional P(A|B)=P(A∩B)/P(B); mutually exclusive ≠ independent (with positive
  probabilities they are dependent); E(X)=Σx·P(x).
- **Ch.5 — Discrete Models:** binomial conditions (fixed n, independent, two outcomes,
  constant p); binomial mean np, SD √(np(1−p)); Poisson mean=variance=λ; geometric
  mean 1/p; normal approx valid when np≥10 and n(1−p)≥10.
- **Ch.6 — Normal Distribution:** symmetric, mean=median=mode; standard normal μ=0,σ=1;
  z=(x−μ)/σ; area=probability, total=1; P(Z<−z)=P(Z>z); inverse normal x=μ+zσ; uniform
  mean (c+d)/2, SD (d−c)/√12; exponential mean 1/λ, P(X>x)=e^(−λx).
- **Ch.7 — Sampling Distributions / CLT:** x̄ mean=μ, SE=σ/√n; CLT: n≥30 → approx normal
  regardless of population; n<30 with normal population → exactly normal (because the
  population is normal, NOT CLT); n<30 non-normal → not approximately normal. p̂ mean=p,
  SD=√(p(1−p)/n), approx normal when np≥10 and n(1−p)≥10.

**Solution step consistency:** every step must follow from the previous; final summary
values must match the calculation. When you find a specific inconsistency, quote the exact
text and state the corrected value — do not write vague notes.

---

---

## ★ CHAPTER CONTENT-VALIDITY LAYER ★  (variable type & model must match the chapter)

Beyond the quick reference above, validate **content validity**: is the question faithful to
the *random-variable type and probability model* its chapter teaches? This catches **topic
drift** — a normal-distribution item built on a discrete count, a probability item that
violates an axiom, a "continuous" variable shown in a value-by-value table. Apply inside the
**SME role** after detecting the chapter from `folder` (secondarily `objective`). A violation
is an SME **fail** — quote the offending text. When all invariants hold, note
"content-valid for Ch.X" and pass.

Each chapter is specified in four parts: **applies when -> variable/model invariants ->
red flags that FAIL -> numeric cross-checks.**

### Chapter 6 — Normal & Continuous Distributions  [FULLY SPECIFIED]
- **Applies when** `folder` contains "Chapter 6", or objective mentions normal, standard
  normal, z-score, empirical rule, uniform, or exponential.
- **Variable & model invariants:**
  - The variable under a normal/uniform/exponential curve **must be CONTINUOUS** (time,
    weight, length, temperature, a score treated as a measure, percent return, BP change).
  - For a continuous RV: **P(X = a) = 0**, probabilities are **areas over intervals**, total
    **area = 1**, and it is shown with a **density curve, not a value-by-value table**.
  - Standard normal mu=0, sigma=1; z=(x-mu)/sigma; symmetry P(Z<-z)=P(Z>z); inverse x=mu+z*sigma.
  - Uniform mean (c+d)/2, SD (d-c)/sqrt(12); exponential mean 1/lambda, P(X>x)=e^(-lambda*x),
    right-skewed (never call it symmetric / mean=median).
  - **Acceptable nuance:** a discrete-but-fine-grained measure (SAT scores, rounded heights)
    MAY be modeled as *approximately* normal — do not fail, but the stem should say
    "approximately normal."
- **Red flags -> FAIL** (quote the text):
  - Normal/continuous model on an inherently **discrete count/category** (number of defects,
    number of children, blood type) — UNLESS the lesson is 6.5 normal-approximation-to-the-
    binomial, where a discrete count + continuity-correction context is expected.
  - Treating **P(X = exact value) as nonzero** for a continuous model, or listing individual
    values with probabilities in a table and calling it the continuous distribution. (A
    question that asks students to *identify this as the error*, like 6.1.CQ8, is correct —
    it teaches the invariant — and passes.)
  - An **area/probability > 1 or < 0**, or complementary regions not summing to 1.
  - **Sign-flipped z** = (mu-x)/sigma that changes the reported tail.
  - **Empirical-rule** percentages misused (+/-1sigma called "95%", etc.).
- **Numeric cross-checks** (recompute from iteration-1 values):
  - Decimal<->percent area: percent = decimal x 100 (0.1587 -> 15.87%); complement = 100 - that.
  - z at a stated cutoff matches the quoted area (one SD above mean => right tail ~ 0.1587).
  - Inverse-normal value reproduces with x = mu + z*sigma.

### Framework stubs — expand using the same four parts  [TO EXPAND]
- **Ch.1 Data/Design:** qual vs quant and measurement level used consistently; population vs
  sample and parameter vs statistic matched; study type matches collection. FAIL: ordinal
  called "ratio"; parameter labeled a statistic; sampling method misnamed.
- **Ch.2 Graphs:** graph type matches data type (bar/pie qualitative; histogram/stemplot
  quantitative). FAIL: histogram for categorical data; skew direction reversed; relative
  frequencies not totaling 1.
- **Ch.3 Numerical:** measures suit data type (no mean for nominal); CV in percent form;
  z=(x-mu)/sigma; outliers via 1.5*IQR. FAIL: mean for categorical; CV decimal<1 when formula
  has x100; IQR as max-min.
- **Ch.4 Probability:** every P in [0,1]; complement 1-P(A); addition subtracts P(A and B);
  multiplication needs independence; mutually exclusive != independent. FAIL: P>1 or <0;
  "mutually exclusive therefore independent."
- **Ch.5 Discrete (the Ch.6 mirror):** variable **must be DISCRETE**, countable/integer
  support, **P(X=k) nonzero**, value-by-value table is correct. Binomial/Poisson/geometric/
  hypergeometric condition checks. FAIL: a continuous measurement forced into binomial/
  Poisson; non-integer counts; Poisson with mean != variance.
- **Ch.7 Sampling/CLT:** xbar mean mu, SE=sigma/sqrt(n); CLT approx-normal when n>=30 (or
  normal pop for any n — that's "because the population is normal," NOT CLT); phat
  SD=sqrt(p(1-p)/n), approx normal when np>=10 and n(1-p)>=10. FAIL: SE written as sigma
  (no /sqrt(n)); CLT for n<30 non-normal; normal approx for phat when np or n(1-p) < 10.

> Chapters 8-12 follow the same four-part pattern; add them as those banks come online.

## SD-to-mean ratio (normal models of non-negative quantities)

For any question that models a **non-negative** quantity with a normal distribution and
states an explicit mean and SD, flag every iteration where **SD > mean / 3**
(σ/μ > 0.333). At that ratio 0 sits fewer than 3 SD below the mean, so
P(X<0) = Φ(−μ/σ) stops being negligible (≈0.13% at exactly μ/3, ≈2.3% at μ/2, ≈16% at μ),
and the model — and the drawn bell curve — assign real probability to impossible negative
values.

- Record violations under `iterCheckResult.plausibilityIssues`, and note the offending
  iteration in its `iterResults[].note` (e.g. `sd/mean = 0.50; P(X<0) ≈ 2.4%`).
- **N/A** when no explicit mean/SD is stated (e.g. the z-score is handed to the student),
  or when the quantity can legitimately be negative (investment returns, temperature
  changes, z-scores). That applicability judgment is the reviewer's.
- This is an iteration-quality flag, **not** an automatic question-level FAIL: when the
  mean/SD are cited real data, fidelity to the source can outweigh the guideline — surface
  it for the SME rather than silently shrinking the SD.
- Tooling: `python scripts/sd_ratio_check.py question.json` auto-detects the mean/SD from
  the "mean of …/standard deviation of …" wording and reports σ/μ per iteration
  (override with `--mean-col` / `--sd-col`).

## Money treated as continuous (state it)

Prices, incomes, and dollar amounts are technically discrete (one-cent steps) but are
modeled as continuous because the gap is negligible next to the values. If a question
classifies money as continuous, or applies continuous/normal methods to it, the tutor
should say so briefly. Flag an unqualified "money is continuous" claim as a content note
(not a hard FAIL). See hawkes-beg-authoring-rules §8.

## Conceptual / critique (error-spotting) item checks  (SME 6.1.CQ8)

Apply to any "spot / explain the error" or concept-classification item (the stem
asks the student to judge an approach or identify a misconception). These mirror
the authoring rules in hawkes-beg-authoring-rules § "Critique / conceptual (CQ)
item design." Route wording defects through the copy role, statistical/logic
defects through the SME role; quote the exact offending text on any fail.

- **One misconception only (SME FAIL).** The item must isolate a single error.
  FAIL if the stem carries an incidental, untested falsehood on top of the
  concept being tested — e.g. a continuous value described as recorded "exactly,"
  or an "exact"/singular measurement of a continuous RV. "Multiple incorrect
  elements … are difficult to wrangle and mitigate."
- **Every distractor answers the exact prompt (SME FAIL).** For an "explain the
  error" stem, a distractor that would *justify* the approach — or otherwise
  answers a different question than the one asked — is a fail even though it is
  marked incorrect. Extends Role 3 #4 (don't just check that no wrong answer is
  arguably correct; check that each one is a candidate answer to the actual prompt).
- **EE must be consistent with the stem (copy + SME FAIL).** FAIL an EE that
  tells the student to do something the stem already did, or that nudges the
  student to re-examine the setup and notice a contrived element. Extends Role 1
  #17 / Role 3 #12 beyond "don't contradict the solution."
- **Error-spotting stems should not presuppose the error (copy flag).** Prefer
  "Is there an error … ? If so, which statement best explains it?" over "Which
  statement best explains the error …" — a stem that asserts an error exists is a
  giveaway. Flag it, and require a legitimate "no error" option when one is offered.
- **Restatement not split across boxes (copy FAIL).** The full problem —
  statement, question, reminder, and any table — must sit in the tutor Header
  (first prompt box); only the Hint/Solution/GEE verbiage belongs in the Body. A
  premature `<br />\n<br />\n` inside the restatement leaks the setup into the
  body box (same divider rule as the tutor-header checks).

### Discrete/continuous classification CQ (SME 5.1.CQ1)

Also apply to classification items ("Does this quantity represent a discrete
random variable? Why or why not?"). Mirrors hawkes-beg-authoring-rules §
"Discrete vs. continuous classification CQ."

- **"Whole-number" definition of discrete (SME FAIL).** FAIL any correct answer,
  distractor, or EE that defines discrete as taking "only whole-number values,"
  "must be whole numbers," or "must be averages, not counts." Discrete = a count
  with gaps between the feasible values; money is discrete yet has decimals. The
  endorsed correct wording is "…a count of occurrences with gaps between the
  feasible values."
- **Type conflated with measurement (SME FAIL).** FAIL wording that ties the
  variable's type to how it is recorded — e.g. "being able to record to several
  decimals is a sign of measurement, which produces a continuous variable." The
  RV's type is intrinsic; measuring only captures it.
- **Distractor/EE references a different quantity (SME + copy FAIL).** FAIL a
  distractor or EE that argues about a quantity other than the one in the stem
  (e.g. "completion time" when the stem asks about a count).
- **"Impossible to determine" coverage (flag).** When the stem names no specific
  value/quantity (e.g. "Swimming at the pool"), the defensible answer is
  "It is impossible to determine from the information provided"; flag items that
  force a Yes/No classification onto an under-specified prompt.

## Verdict rules

For each role: `verdict = fail` if ANY item is `fail`; `verdict = flag` if uncertain but
nothing is a hard fail; `verdict = pass` only if all items are `pass`/`na`.
The question's top-level `verdict` = the worst of the three role verdicts
(fail > flag > pass).

## Note-writing rules (for any `fail`)

Quote the EXACT problematic text, then state the error in one conclusive sentence. State
the conclusion directly — no reasoning steps, no "actually…", no self-correction, no
arithmetic working inside the note. Pass/na notes may be brief or empty.
