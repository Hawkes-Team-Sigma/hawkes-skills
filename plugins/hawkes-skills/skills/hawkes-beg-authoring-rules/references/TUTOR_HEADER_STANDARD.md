# Tutor Header Standard (ENFORCED)

This is the rule that kept getting missed by hand. It is now enforced by
`validate_format_b.py` — a build that breaks it **fails validation** and is not
shipped. Add this section to `references/HAWKES_TUTOR_RULES.md` (or SKILL.md) and
replace the old `scripts/validate_format_b.py` with the upgraded one.

## The rule

A tutor field is split into a **Header** (above the first divider) and a **Body**
(below it). The divider is the first `<br />\n<br />\n` (two `<br>` with a real
newline between them).

**GEE (step `explainError`), Hint, Solution, and SBS step header** — the Header
must:

1. Start with `"You were asked to <task>"` (a short paraphrase of the question,
   lowercased first verb). **The paraphrase must name the ACTUAL question** —
   what the student was asked to find, for what information. The generic
   `"You were asked to provide a numeric answer for the question shown."` is
   **banned** (3.1.CQ6 accessibility/QA review, Aug 2026); write
   `"You were asked to determine the <quantity> for the following <information>."`

   **The connector is `for the following`, never `given the following`**
   (QB editors, 2026-08-05). Both read naturally, which is exactly why the wrong
   one slips through review — the house form is fixed.

1a. **The Header must be SELF-SUFFICIENT — on the tutor screen the student can
   no longer see the question** (author ruling, 2026-08-19). That is the whole
   reason the question information is repeated in the Header at all.

   So the Header **may paraphrase** — it may not **lose** anything. Everything
   the student needs to follow the tutor without the question in front of them
   has to be there:

   - the scenario (what was measured, on whom, in what study)
   - every given value the question states
   - the figure or data table
   - what was asked

   **The test is informational completeness, not a verbatim copy.** Rewording
   is fine and often better; dropping is not.

   ```
   PASSES  6.3.CQ3 — reworded ("Recall that systolic blood pressure is
           approximately normally distributed with a mean of … and a standard
           deviation of …") and kept the mean, SD, interval and figure.

   FAILS   6.2.RD1 — "You were asked to find about what percentage of
           professionals took longer than 30 minutes … given that the time …"
           Numbers survived; the entire MIT / ChatGPT / writing-task scenario
           did not. A student on the tutor screen has no idea what was measured.
           (It also used the banned connector — see §1.)
   ```

   The reviewer's response to that failure was to replace the paraphrase
   wholesale with `"You were asked to solve the following problem."` + the stem
   verbatim. That is *one* way to be complete, and it spread to 32 questions
   without ever being written down — but it is not required, and **the generic
   opener stays banned** by §1: the paraphrase must still name the actual
   question.

   `validate_format_b.py` enforces this by checking that every `@Expression[n]`
   and `@Variable` ref the stem states also appears in the Header. Measured
   2026-08-19: **15 of 54** Chapter 6 headers were missing at least one — among
   them 6.5.CQ4 (missing μ and σ) and 6.2.CQ1 elite (missing both z-scores).
2. **End the `"You were asked to …"` line with `<br /><br />`** — two breaks, no
   newline between them, so it is a paragraph break and not a second divider
   (§5). One `<br />` runs the restatement straight on from the prompt and the
   two read as a single paragraph. (SME, 6.2.CQ7, 2026-08-18; the same note had
   already been applied by hand on 6.2.CQ2.)

   This is **not** in tension with point 5 below. Point 5 governs the break that
   sits immediately in front of a `<table>`; this one governs the break after the
   `"You were asked"` sentence. When a table follows directly, the sentence still
   ends `<br /><br />` and the table still gets its own single `<br />`.

3. Then carry the **full question context the student needs — including any data
   table and any graph/image** — joined with single `<br />` or `<br /><br />`
   breaks so it all stays *above* the divider. Repeat the `<table>` but **not the
   "Copy Data" button** — that button lives only in the question statement /
   `questionHeader`.

   **Nor the source line.** `<em>Source: …</em>` belongs to the stem only and is
   already on screen; repeating it in the Hint, Solution, GEE or SBS is noise
   (QB editors, 2026-08-05). Repeat the content the student works *with* — the
   table, the graph, the numbers — and drop the apparatus that belongs to the
   stem: the button and the citation. When you remove either, remove the break
   in front of it as well, or a doubled `<br />` is left behind.
4. **GEE only: end the restatement with `<br />&nbsp;`** before the divider. The
   non-breaking space renders an invisible blank line between the question and the
   explanation that follows — house formatting for every General Error
   Explanation. When the restatement ends in a data table, this goes **after
   `</table>`**:

   ```
   …</table><br />&nbsp;<br />\n<br />\n<body starts here>
   ```

   The divider is still the FIRST `<br />\n<br />`, so the split is unaffected.
5. **A `<br />` between the restated sentence and the table.** The tutor must match
   the question statement's spacing — `…scores listed.<br />` then the `<table>`.
   Without it the tutor renders tighter than the stem and the two look different
   side by side. (Both confirmed against the reviewer-corrected 3.1.CQ6.)
6. The single `<br />\n<br />\n` divider comes **only** between this Header and
   the explanation Body. Everything before it — graph/table included — is the
   Header.

Do **not** put the graph/table below the divider. If it renders in the body, the
Header/Body split was placed too early (a `<br />\n<br />\n` was used before the
graph instead of a single break).

7. **Do not repeat the rounding instruction** (QB editors, 2026-08-11). When the
   required number of decimal places is already stated in the Question or the
   Tutor Header, do not restate it in the Tutor Header or the Tutor Body. The
   student is looking at it; a second copy in the hint and a third in the
   solution is noise, and the copies drift apart when the accuracy changes —
   `metadata.DecimalAccuracy` gets updated and a stale "round to two decimal
   places" is left behind in a tutor field, contradicting the stem.

   ```
   ❌ Solution body: "…so the probability is 0.0668. Round your answer to four
      decimal places."          (the stem already said four)
   ✅ Solution body: "…so the probability is 0.0668."
   ```

   The one place a rounding instruction belongs is the **directions**, written as
   part of the sentence rather than in parentheses (review rubric item 2). Where
   a step genuinely rounds to something *different* from the stem, say so once,
   at that step — that is a real instruction, not a repeat.

**Per-distractor EE** (a wrong MC answer's `explainError`) — the opposite:

1. **No** `"You were asked to"` header.
2. **No** graph/table (it is already shown above in the GEE).
3. State the misconception briefly (start with `"Remember that ..."`) and end
   with `"You may want to check your work and try again."`

## Why it breaks if you get the separator wrong

The writer makes the **first** `<br />\n<br />\n` the Header/Body divider. So:

- Single break `<br />` (or `<br /><br />` with no newline) = stays in the same
  region. Use these *inside* the Header to keep the graph/table up top.
- `<br />\n<br />\n` = the divider. Use it **once**, right before the body.

## Enforced checks (validate_format_b.py)

- ERROR — GEE/Hint/Solution/SBS-header Header does not start with `You were
  asked to`.
- ERROR — the field has no divider at all (Header would render blank).
- ERROR — the question shows a graph/table but it is missing from the Header
  (i.e. it leaked into the body).
- ERROR — a per-distractor EE uses the `You were asked to` header, or repeats the
  graph/table.
- WARN — a per-distractor EE does not end with `... try again.`
- ERROR — a tutor header uses the banned generic restatement ("provide a numeric
  answer for the question shown" / "for the question above").
- WARN — a GEE header does not end with `<br />&nbsp;` before the divider.
- ERROR — a "Copy Data" button appears in `hint` / `solution` / `stepByStep` /
  any `explainError`.
- WARN — a rounding instruction is repeated in a tutor field when the stem
  already states the decimal places (rule 7 above).
- WARN — the `"You were asked to …"` line ends with a single `<br />` instead of
  `<br /><br />` (rule 2 above).
- WARN — two `<br />` used for spacing around a `<div>`; the house form is
  `<br />&nbsp;` before the opening tag and a single `<br />` after the closing
  one (SKILL.md §5b).
- WARN — two centred expression `<div>`s stacked back-to-back; if they are one
  continuous calculation they belong in a single `\eqalign{}` expression
  (SKILL.md §5c).
- WARN — `<em>` around a single character; single-character variables and
  plain-text symbols are `<var>` (ACCESSIBILITY §3, §3a).
- WARN — a run-together function name (`poissoncdf`, `normalcdf`, …) as literal
  text; screen readers announce only the leading word (ACCESSIBILITY §3b).

Run before every delivery: `python validate_format_b.py question.json`

## The restatement itself must not contain a divider (SME 6.1.CQ8)

The whole problem — statement, question, and any reminder — belongs in the first
prompt box (the Header); only the Hint/Solution/GEE verbiage belongs in the
second (the Body). Because the writer splits on the **first** `<br />\n<br />\n`,
a stray divider *inside* the restatement splits the problem across both boxes —
the exact defect flagged in 6.1.CQ8, where the setup landed half in the prompt
box and half in the answer box. Inside the restatement use single `<br />`
breaks only; spend the one `<br />\n<br />\n` divider solely between the full
restatement and the body.

## Multi-step (multiStepMixed) addendum

In a 2+ step question the shared scenario and graph/table live in the top-level
`questionHeader` (rendered above every step). That does NOT exempt the steps:
**each step's GEE/Hint/Solution header must still open with `You were asked to …`
and carry the full statement + graph/table**, exactly like a single-step item.
The graph therefore appears in both `questionHeader` (question display) and in
every step's tutor header (tutor panel).

`validate_format_b.py` now enforces this: it accepts
`_writerMode: "multiStepMixed"`, treats `questionHeader` as a graph/table source,
and flags any step whose tutor header is missing the shared graph/table.
