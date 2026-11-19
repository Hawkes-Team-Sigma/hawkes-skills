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

   **The SBS header uses the SAME opening sentence as the Solution** (Elite,
   4.5.TB35, 2026-10-29: "All the headers should be the same"). A fix to the
   Solution's opener is a fix to the SBS header too; 4.5.TB35 changed the
   Solution and GEE on 2026-09-25 and left the SBS header saying "simplify the
   formula for", which came back in review. The validator WARNS when the two
   differ (`sbs-header-matches-solution`).

   **A displayed expression in the SBS header sits in a centred `<div>`**, the
   same shape as in the Solution: `<br />&nbsp;<div style="text-align:center">@Expression[0]</div><br />`,
   never `<br /><br />@Expression[0]<br />` (Elite, 4.5.TB35, 2026-10-29). The
   validator WARNS on a lone expression line (`display-expression-in-div`).

   **The connector is `for the following`, never `given the following`**
   (QB editors, 2026-08-05). Both read naturally, which is exactly why the wrong
   one slips through review — the house form is fixed.

1a. **THE HEADER SHAPE IS FIXED — paraphrase the QUESTION only, then the full
   question statement VERBATIM** (author ruling, 2026-08-19).

   ```
   You were asked to <paraphrase of the QUESTION only>.<br /><br />
   <the SETUP, copied as is — scenario, givens, figure — but NOT the ask>
   <br />\n<br />\n                                  <- the ONE divider (§5)
   <body>
   ```

   Two parts, and **nothing invented**:

   1. **The paraphrase covers the QUESTION only** — the task, what the student
      was asked to find. It does NOT re-describe the scenario or restate the
      givens. §1 still governs its wording: name the actual question, use
      `for the following`, and never the one banned string
      (`"provide a numeric answer for the question shown"` / `"... above"`).
   2. **The SETUP, copied from the question as is.** Where it comes from
      depends on the shape:
      - **multi-step** — the setup is `questionHeader`. Copy that. Do **not**
        append the step's `questionStatement`: for a multi-step question that
        field holds only the ask.
      - **single-step** — setup and ask share `questionStatement`. Copy it
        minus its final asking sentence.

   **The ask appears ONCE, in the paraphrase.** Repeating it below is the
   defect this shape exists to prevent — the rendered GEE on 6.3.CQ3 read
   *"You were asked to find the probability that systolic blood pressure is
   between 119 and 131 mmHg"* and then, four lines later, *"Find the
   probability that systolic blood pressure is between 119 and 131 mmHg."*

   > **Removing the ask is only safe when the paraphrase already names it.**
   > The two halves are coupled. If the opening sentence does not name the task
   > — e.g. *"You were asked to solve the following problem."* — then deleting
   > the asking sentence below leaves the tutor with a scenario and no question
   > at all. That happened on 6.4.CQ1_elite and 6.2.RD1 on 2026-08-19.

   **The paraphrase does not repeat the setup either** (Elite, 6.5.CQ3/CQ4, 2026-11-19):
   "You were asked to critique a student's normal approximation of P(X ≥ 52) and identify the
   error" put P(X ≥ 52) in the opening line while the setup below said "A student approximates
   P(X ≥ 52)". Name the task only: "You were asked to identify the error in the student's work,
   for the following information." Validator: `check_header_paraphrase_repeats`.
   >
   > **That opener is not banned.** Only the one string in §1 is
   > (`"provide a numeric answer for the question shown"`). A general opener is
   > a *precondition failure for this transform*, not a defect in the question:
   > it means the ask cannot be dropped from below, so **leave the header
   > alone** and report it. Rewriting an author's opener to make the transform
   > applicable is an authoring decision, not a cleanup — do not make it in a
   > sweep. (Author ruling, 2026-08-19, after exactly that edit was made and
   > had to be reverted.)
   >
   > **The openers that fail the precondition** (added 2026-09-03, after a
   > Chapter 3 dry run would have stripped the ask from 39 fields across 12
   > questions, every one of them opening the same way):
   >
   > - `choose the best answer …`
   > - `select the best / correct answer / option …`
   > - `answer the following question`
   > - `solve the following problem`
   > - anything ending `for the question shown` / `for the question above`
   >
   > Only the §1 string is *banned*; these are merely non-naming, which is a
   > different thing — the question is fine, the transform just cannot run on
   > it. `fix_tutor_headers_2026-08-19.py` now refuses them by name rather than
   > testing only whether a "You were asked to" sentence exists. That original
   > test passes on every opener above while none of them names a task, which is
   > how the sweep came to be dangerous.

   **Why the shape is prescriptive.** On the tutor screen the student can no
   longer see the question — that is the whole reason it is repeated here. A
   *hand-written* restatement kept losing things and nothing caught it: 6.2.RD1
   dropped the entire MIT / ChatGPT / writing-task scenario and kept only the
   numbers; 6.5.CQ4 stopped before the student's quoted work, so the tutor asked
   the student to identify an error they could not see. Copying the statement
   verbatim removes the judgement call, and with it the failure mode.

   Do not "improve" the statement while copying it. If the statement is wrong,
   fix the statement — the header is a copy, not an edit.

   **Four things do NOT travel with the copy.** Each belongs to the question
   statement only and is a separate rule already:

   | | why |
   |---|---|
   | the `Source:` citation | belongs to the statement (ships as `<small><em>`, `<small>`, or bare `<em>` — all three exist in the bank) |
   | the Copy Data button | §4, banned in a tutor field |
   | the rounding instruction | rule 6 — when `metadata.DecimalAccuracy` changes the stale copy contradicts the stem |
   | a divider-shaped `<br />\n<br />\n` inside the copied text | it becomes a SECOND divider (§5) and truncates the Header there |

   That last one is the quiet one. 6.4.CQ2's `questionHeader` contains such a
   break; pasted in, it cut every Header at that point and the run reported
   success. Demote breaks inside copied text to `SEP_PARA`.

   **When the ask cannot be separated, STOP and report.** In a single-step
   question the setup sometimes sits *between* the last full stop and the
   question mark — a figure, a data table, or a variable holding a whole
   sentence. Cutting at the sentence boundary deletes that setup along with the
   ask. `fix_tutor_headers_2026-08-19.py` refuses those and names them rather
   than guessing; 7 of 54 Chapter 6 files landed there, including 6.2.RD1 whose
   figure and "Suppose a manager…" variable both sit in that span.

   Splitting on sentences is also why the naive versions failed: `@Variable.VAR[N]`
   contains a period, and `</var>` contains a `>`. Mask every `@ref` **and**
   every HTML tag before looking for a sentence boundary, or the cut lands
   mid-reference (`professionals who @Variable.`) or mid-word (`interprets this
   z` — losing `-score?`).

   Measured 2026-08-19 before the rule was applied: **15 of 54** Chapter 6
   headers were missing at least one given the question states, among them
   6.5.CQ4 (μ and σ) and 6.2.CQ1 elite (both z-scores).
2. **End the `"You were asked to …"` line with `<br /><br />`** — two breaks, no
   newline between them, so it is a paragraph break and not a second divider
   (§5). One `<br />` runs the restatement straight on from the prompt and the
   two read as a single paragraph. (SME, 6.2.CQ7, 2026-08-18; the same note had
   already been applied by hand on 6.2.CQ2.)

   It is visible in the preview, not just the markup — spotted again on
   2026-08-19 in the 6.1.CQ2 hint, where *"A cardiologist is comparing three
   medications…"* sat directly under the paraphrase with no blank line. 15
   fields across 6.1.CQ2, CQ3, CQ4, CQ5 and RD2. A rebuilt header gets this free
   from the `SEP_PARA` join; those five were the ones `fix_tutor_headers`
   had refused, so they still carried the author's single break.

   **Counting it needs care.** The obvious detector —
   `You were asked to .*?[.?]` then `<br />` — stops at the period inside
   `@Variable.VAR[A]` and reports 41 files instead of 5. Anchor on the FIRST
   `<br` after the paraphrase, or mask the `@refs` first. Every regex in this
   file that reasons about sentence ends has hit the same trap.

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

   A Step-By-Step step's own question is directions, not a tutor field. When
   the other steps say "Write the exact answer. Do not round." and the last
   step asks for the rounded result, that step ends "Round your answer to four
   decimal places." (Elite, 4.4.TB6 and TB7, 2026-10-23). This does not
   contradict the rule above; it is the "step that genuinely rounds" case.

**Per-distractor EE** (a wrong MC answer's `explainError`) — the opposite:

1. **No** `"You were asked to"` header.
2. **No** graph/table (it is already shown above in the GEE).
3. State the misconception briefly (start with `"Remember that ..."`) and end
   with `"You may want to check your work and try again."` Exception (team rule
   C10, 2026-11-10): a wrong answer that is a correct but unfinished step of the
   right method says so and names the missing step ("You're on the right track!
   Don't forget to write the answer as a percentage instead of a decimal.").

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
(Exception, 2026-09-28: a later part that asks about a chart of the same numbers
as the shared table carries the chart only; see "Exception: a later part that
asks about a chart of the table" below.)
The graph therefore appears in both `questionHeader` (question display) and in
every step's tutor header (tutor panel).

`validate_format_b.py` now enforces this: it accepts
`_writerMode: "multiStepMixed"`, treats `questionHeader` as a graph/table source,
and flags any step whose tutor header is missing the shared graph/table.

## §1c — a SINGLE-step question carries NO `questionHeader`

`questionHeader` is the multi-step field, and only that. In a one-step question
QB renders a populated `questionHeader` as **its own box above "Step 1 of 1"**,
so the student meets the scenario in a header and then meets the ask, split from
it, below — or meets the same sentence twice when the two fields hold the same
text.

The shape is:

```
questionHeader               ""                       (empty)
questionStatement            scenario<br /><br />ask
steps[0].questionStatement   the same string, verbatim
```

290 of the bank's 319 clean single-step questions do exactly this.

**Where the bad ones came from (2026-08-24).** Nothing checked it, and the
per-lesson build scripts in QB-source set `"questionHeader": STEM`
unconditionally — see `_build_4_5_TB35_TB40.py:444`, `_build_4_4_RD1.py:396` and
six more — so every single-step question they produced shipped with one: 70
across BEG3 and BEG4 when this was found. `scrape_to_writer.py` then lists
`questionHeader` among the fields it carries back on from the repo copy, so a
re-scrape never washes it out. Both halves have to change or they come back.

`validate_format_b.py` now reports this as an **ERROR**. When you hit it, do not
just blank the field: check whether the header held anything the statement does
not (a scenario, a figure, a citation) and merge that into the statement first.

---

## §1a is ENFORCED as of 2026-08-27 — `tutor_shape_check.py`

For eight days §1a was documented and unchecked, and the gap was not obvious:
`check_header_field()` in `validate_format_b.py` *does* look at the Header, so
it read as covered. What it actually tests is **informational completeness** —
it collects the `@Expression` / `@Variable` references from the statement and
asserts each appears somewhere in the Header — and its own comment says so:
*"the test is informational completeness, not a verbatim copy."*

A setup broken into two paragraphs keeps every reference. So this passed:

```html
<!-- questionHeader — ONE paragraph -->
...standard deviation of @Expression[1] calories. Assume that calorie intakes
follow a normal distribution.

<!-- the tutor Header that shipped, in all NINE fields of BEG 4e 6.3.TB5 -->
...standard deviation of @Expression[1] calories.<br /><br />Assume that
calorie intakes follow a normal distribution.
```

Elite found it by reading. `tutor_shape_check.py` now compares the setup against
`questionHeader` on every multi-step question:

| Rule id | Meaning |
|---|---|
| `tutor-shape-no-break` | the opener is not followed by `<br /><br />` |
| `tutor-shape-reworded` | the setup is neither `questionHeader` nor a sub/superset of it |
| `tutor-shape-extra` | the setup is `questionHeader` **plus** more — usually the ask, repeated |
| `tutor-shape-truncated` | the setup drops part of the scenario the student can no longer see |

All **WARN**. 71 BEG4 files break §1a today; shipping this as an ERROR would
fail the gate on all of them, and a gate that fails everything gets switched
off. `ratchet.py` is what stops the count growing meanwhile.

### Exception: a CQ's claim is stated ONCE, in the opener (Elite, 3.2.CQ7, 2026-09-25)

A critique question quotes someone's claim in the stem (*"Quinn concludes:
'Factory 1 has the smaller range, so it must have the smaller standard
deviation.'"*). Copying the stem verbatim put that claim in the setup AND in
the "You were asked to determine whether Quinn is correct that …" opener, and
Elite flagged the repetition, plus the opener's vague *"the factory with the
smaller range"*. The fix: the opener states the claim with its specifics
(*"… that Factory @Expression[4] must have the smaller standard deviation
because it has the smaller range"*), and the setup drops the claim sentence.
This is the same principle as "the ask appears ONCE". `tutor_shape_check.py`
accepts the shortened setup when every reference in the dropped tail is carried
by the opener; anything else that goes missing is still `tutor-shape-truncated`.

### Exception: a later part that asks about a chart of the table (Elite, 2.2.RD2, 2026-09-28)

2.2.RD2 carries a table of flight-delay causes in `questionHeader`. Part 1 asks
which chart to build; Part 2's own statement shows the Pareto chart of the same
counts and asks which cause to act on first. Copying `questionHeader` put both
the table and the chart in Part 2's tutor headers, and Elite asked for the chart
only: *"Since the image represents the information already provided in the table
in the Question Header, showing both is redundant."*

**The rule: a later part's tutor header repeats what that part itself shows.**
The table goes when, and only when, the chart in the part carries every value
the part needs (here each bar prints its count, and the solution reads the answer
off the chart). If the part needs a value only the table has, the table stays.

**Which rule overrules.** This narrows §1a's "copy `questionHeader`" and the
multi-step addendum's "carry the full statement + graph/table" for this one case.
It does not touch the CQ-claim exception or the opener rule below.
`tutor_shape_check.py` still reports `tutor-shape-reworded` on such a header;
there that warning is expected and is not a defect to fix.

### The opener only asks; a later part's details stay in the setup (Hala, 2026-09-25)

The "You were asked to …" opener carries the ASK and nothing else: *"You were
asked to decide whether @Variable.var[A] should enable automatic deletion, for
the following situation."* A later part's own details (a decision threshold,
*"… only if the probability … is at least @Expression[8]; otherwise …"*, or the
earlier part's result, *"In Part 1, you found @Expression[10], …"*) stay in the
restated setup, word for word, after the scenario. Only the question sentence and
the rounding line are dropped. Packing the threshold into the opener made it too
long to read (4.3.CQ4/CQ5/CQ6 and 4.1.RD1, reverted the same day).

**Which rule overrules.** This does not replace the CQ-claim exception above: when
the part ASKS whether a claim is correct, the claim IS the ask, so Elite's 3.2.CQ7
ruling still puts it in the opener. A threshold or an earlier result is a detail,
not the ask, so it stays in the setup. `tutor_shape_check.py` reports
`tutor-shape-extra` only when the extra text repeats an ask (a `?`, or a
Find/Determine/Round/Which… sentence).

### Two things that make or break this check

**The comparison must keep the paragraph structure.** The first version
normalised `<br />` to a space — which made `calories.<br /><br />Assume` and
`calories. Assume` identical, so it would have reported 6.3.TB5 clean. A check
that cannot see the defect that motivated it is worse than none (§8b).
`normalise()` collapses each break run to a `|` token instead.

**The apparatus must be stripped first.** `questionHeader` legitimately carries
the Copy Data button (§4), the `Source:` line (§8) and the rounding instruction
(§1 rule 6) — all of which a tutor field is *required* to drop. Comparing
without stripping them reported **717** violations where the true count is
**470**: 247 questions obeying three other rules correctly. `check_header_field`
had already been bitten by exactly this on 6.3.TB5 and 6.4.RD1/RD2; the note is
in its source.

### Scope

Multi-step questions only. §1a names `questionHeader` as the source, and that
field exists only on a multi-step question (§1c bans it on a single step). For a
single step the setup is `questionStatement` *"minus its final asking
sentence"* — a judgement call no regex should make, so it stays with review.
