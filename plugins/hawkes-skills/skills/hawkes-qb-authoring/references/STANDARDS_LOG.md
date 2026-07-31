# Standards & Feedback Log

A running record of the standards that govern question generation in this toolkit, organized chronologically by source. When a rule shows up in `ANATOMY.md`, `EXAMPLES.md`, or `AI_PROMPT.md`, it traces back to one of the entries here.

Use this doc to:
- Understand WHY a rule exists (not just WHAT the rule is)
- Onboard new SMEs and curriculum specialists
- Trace which feedback drove which change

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

## Jul 31, 2026 — QB Editors, copy-edit pass (list markup + GEE header spacing)

Source: editor feedback on a shipped BEG4 question. Both items are **house
formatting standards**, not one-off fixes — the editor corrected them in place
and asked that new builds match.

### Standards established

#### 1. Real list markup — never a bullet character

> *"Usually, we use `<ol><li></li></ol>` for numbered lists and
> `<ul><li></li></ul>` for bullet points. In this question, `&bull;` was used
> instead, so I changed it to our standard format."*

**Rule:** any list — in a stem, hint, solution, GEE, per-distractor EE, method
block, or a variable column that feeds one — uses semantic HTML list markup.

- Ordered / sequenced items (steps, ranked options) → `<ol><li>…</li></ol>`
- Unordered items (common mistakes, givens, checks) → `<ul><li>…</li></ul>`

**Banned as list markers:** `&bull;`, `&#8226;`, `&#x2022;`, a literal `•`, a
leading `-`/`–`/`—` followed by `<br />`, and hand-numbered `1.` / `2.` lines
separated by `<br />`. A `<br />`-separated pseudo-list is not a list: it loses
the semantics screen readers announce and the indentation the platform styles.

Bullet characters are still fine as *inline punctuation* (e.g. a `&bull;`
separating two items on a single caption line) — the rule is about lists.

**Where encoded:** `hawkes-qb-authoring/SKILL.md` (§ "HTML list markup") ·
`references/HAWKES_TUTOR_RULES.md` (§6 GEE-FR, §13 checklist) ·
`hawkes-beg-authoring-rules/SKILL.md` (§8b) · enforced by
`validate_format_b.py`.

#### 2. GEE tutor header ends with `<br/>&nbsp;`

> *"In the General Error Explanation tutor header, we typically use `<br/>&nbsp;`
> at the end of the question. This adds an invisible blank line before the next
> sentence for consistent formatting."*

**Rule:** in the **GEE** (`steps[].explainError`) the restated question in the
Header ends with `<br />&nbsp;` immediately before the Header/Body divider:

```
You were asked to … <full restatement, graph/table included><br />&nbsp;<br />\n<br />\n<body>
```

The `&nbsp;` gives the otherwise-empty line something to occupy, so the renderer
keeps a blank line between the restated question and the sentence that follows.
Without it the spacing collapses and the GEE reads as one run-on block.

Scope: **GEE only** as stated by the editor. Hint and Solution headers were not
called out — do not retrofit them until an editor asks.

**Where encoded:** `hawkes-qb-authoring/SKILL.md` (§ "Tutor field headers") ·
`references/HAWKES_TUTOR_RULES.md` (§5, §13 checklist) ·
`hawkes-beg-authoring-rules/SKILL.md` (§1) ·
`hawkes-beg-authoring-rules/references/TUTOR_HEADER_STANDARD.md` · enforced by
`validate_format_b.py`.

#### 3. Em-dash is set closed

An em-dash takes **no space** — and no `&nbsp;` — on either side:
`the net gain&mdash;the sum of each net gain times its probability&mdash;and
recall what a positive value means`. Applies to all encodings the repo mixes
(`&mdash;`, `&#8212;`, `&#x2014;`, literal `—`); prefer `&mdash;`.

Caveat found while applying it: where an em-dash separates a **title** rather
than setting off a parenthetical — a table `<caption>` reading "Gold — Annual
Return" — closing it up reads cramped. Use a colon there instead. Two such
captions exist in BEG 4e 5.1.RD2.

A newline beside a dash is not a space: in this repo it is markup formatting
following a `<br />`. Neither the fixer nor the validator touches those.

**Where encoded:** `hawkes-beg-authoring-rules/SKILL.md` (§8c) ·
`scripts/validate_format_b.py` (`check_em_dash`) · fixer
`QB-source/fix_emdash_spacing.py`.

#### 4. The EE closing redirect sits on its own line

In a per-distractor EE, `"You may want to check your work and try again."` is
preceded by the `<br />\n<br />\n` divider — never run on after the misconception
sentence, and not a single `<br />` or a `<br /><br />`.

Found in BEG4 Ch3/5/6 in four shapes: 364 already correct, 125 with
`<br /><br />`, 25 running on inline, 7 with a single `<br />`. All 521
normalized to the divider.

**Scope: EE only.** The GEE was deliberately left alone. Its divider count is
fixed by the Header/Body standard — one for MC, two for FR, the second being
exactly this redirect — so applying the EE rule there would break that one. A
per-distractor EE has no Header/Body split, so a divider inside it is pure
formatting and costs nothing structurally.

**Where encoded:** `hawkes-beg-authoring-rules/SKILL.md` (§1) ·
`references/TUTOR_HEADER_STANDARD.md` (per-distractor EE, item 4) ·
`scripts/validate_format_b.py` (`check_ee_field`) · fixer
`QB-source/fix_ee_redirect_line.py`.

#### 5. Mathematical signs set as notation, not typed as text

> *"Usually, mathematical signs should also be written using mathematical
> notation. However, in this case, they were written in text form, so I changed
> them to mathematical notation."*

An extension of rule #3 in the Apr 28 entry (numbers through the Expression
Builder) to the **signs** as well as the values. `=`, `&lt;`, `&gt;`, `&le;`,
`&ge;`, `&ne;`, `&asymp;`, `&plusmn;`, `&times;`, `&divide;`, `&minus;` typed
into prose belong inside the expression, so `Mean = @Expression[1]` becomes
`Mean @Expression[1]` with the `=` folded into that expression's `value` and
`mathml`.

**Not enforced as an error, and not bulk-fixed.** Both decisions come from the
same measurement. A scan of BEG4 Ch3/5/6 found 2,272 text-form signs across 72
questions, but the `=` signs alone broke down as:

    257  label = @Expression[N]     the real case
    183  label = @Variable...       mostly inside tech blocks
    207  tech/code                  =SUMPRODUCT(...), prices <- c(...)
    997  other prose                mixed; many Minitab/R dialog labels

So a large share must stay as text: inside the 9-tool technology cards an `=` is
part of what the student types or reads, and converting it would be wrong. And
the genuine fixes are authoring work — the sign has to move into the
expression's `value` and `mathml` — not a substitution.

Hence: `validate_format_b.py` emits a **WARN** (with tech-context suppression),
the review rubrics carry it as a **`note`**, and the existing questions are left
for the reviewer rather than mass-edited.

**Where encoded:** `hawkes-beg-authoring-rules/SKILL.md` (§2) ·
`scripts/validate_format_b.py` (`check_math_notation`) ·
`qb-question-review/reference/review_rubric.md` (House Formatting Standards §5 →
`qb_all` item 6) · `qb-question-review-calculus` (→ `qb_all` item 0).

---

## How to use this log

When you encounter conflicting feedback or an unclear rule, find the entry that established it. The verbatim quote tells you what the SME actually said; the implementation note tells you how it was encoded; the "where encoded" lines tell you which docs to update if the rule changes.

When new feedback comes in, add a new dated section. Don't edit old entries — add a "supersedes" note to old standards if a newer one replaces them.

---

## Future standards to confirm

These are open questions that haven't been raised in feedback yet but may need clarification:

- **Bolding of variable-substituted candidate names** in MC questions (e.g., `<strong>@Variable.var[A]</strong>`). Currently used in shipped questions; may or may not fall under Rule #1's "no bolding" prohibition.
- **Inline math vs. ExpressionBuilder threshold**: where exactly does "exception for inline integers" apply? Currently judged case by case.
- **Solution voice consistency** between original CB wording and rebuild: Rebecca noted "minor wording changes" between original and rebuild that should be SME-caught. Whether to add automatic exact-match validation is an open question.
