# 2026-08-20 — repair questions ONE AT A TIME, and what a batch pass got wrong

Author's instruction, given three times in one session and now the standing rule:

> "work on one question at a time instead of applying universal changes based on
> your prediction. treat each question as a separate thing so we do not end up
> with these kind of mistakes"

There is precedent in the log: `b144d61` ("Chapter 6 tutor headers: paraphrase +
setup, the ask appears once") was reverted wholesale by `2c49067`. Same cause —
a batch pass across a chapter.

**This is not caution, it is a measurement.** During this session a batch pass
over lesson 6.3 introduced five defects. All five passed
`validate_format_b.py`, `ff_drift.py` and `check_div_spacing.py`. Every one was
caught only by reading a single question end to end against its own data.

## The five, and the shape of each mistake

| # | Defect | Root cause |
|---|---|---|
| 1 | **CQ7, RD1: alt text named the boundary as the mean** — 8 of 20 figures | Read the axis labels in DOCUMENT order and called the first one "the mean" |
| 2 | **CQ6, TB5: figures described as left-tail when they are between-regions** | Classified each figure by reading its OWN existing description |
| 3 | **CQ1: the scenario rendered twice** | Put the stem in the tutor header without checking the body did not already open with it |
| 4 | **Six questions: QB refused to save** | Built expressions that referenced other expressions |
| 5 | **RD1, RD2: 0 errors → 6 errors each** | Embedded a stem carrying a source citation into a tutor field |

### 1. Document order is not semantic order
Axis labels are emitted left-to-right by x position. In a **left-tail** question
the boundary is left of the mean, so the boundary text element comes FIRST.
`axis[0]` is the mean only in right-tail figures. Derive mean and bounds from the
DATA columns; never from label position.

### 2. Never classify an artefact by reading the artefact you are repairing
The old descriptions said "the area to the left of the boundary is shaded" on
between-questions whose lower bound sat on the mean. A classifier that reads that
sentence agrees with the bug, skips the missing tick, and rewrites the alt text
to repeat the false claim. **Decide from the data columns, or from the SVG
geometry — never from the prose under repair.**

### 3. A stem is not automatically absent from the body
CQ1's scenario lives in a variable (`@Variable.BEG4e[A]`) and its tutor body
already opened with it. Check before prepending.

### 4. An expression may NOT reference another expression
QB rejects the save:

> '@Expression[11]' is not a valid expression reference.

`@Expression[N]` resolves in field HTML only, never inside the Expression
Builder. An expression may reference a **variable** (`\variable[V][X]` /
`@Variable.V[X]`) and nothing else. This is the SAME defect class as the original
Elite finding, which was the literal token `\text{Expression}14` — both mean "an
expression tried to point at another expression".

**No checker in the repo catches this.** Only QB's own save does. A one-line
rule would: flag any expression whose `value` or `mathml` contains
`@Expression[` or `\text{Expression}`.

### 5. A citation belongs to the stem only
`validate_format_b.py` errors when a `<small><em>Source: …</em></small>` line
appears in a tutor field. RD1 and RD2 are the two 6.3 questions with one, so
embedding their stems verbatim cost 6 errors each. Strip the citation from the
tutor copy; leave it in the stem.

## Traps that cost time and are not defects

- **A label on the SECOND baseline is still a label.** The figure generator drops
  a colliding axis label to `y="231.0"`. A check that matches only `y="216.0"`
  reports a false missing label (CQ5 it8).
- **`.bak` files written by a crashed batch are worthless.** A script that dies
  partway has already written the files earlier in its list, so the next run's
  "backup" captures its own output. **Git is the baseline** — that is how the
  CQ1 duplicate was proven to be new rather than pre-existing.
- **A repair pass must run to a FIXPOINT.** `</div><br /><br /><br />` collapses
  to `</div><br /><br />` on pass one, which is still the defect.
- **Orphaned figure columns.** TB5 carried three SVG columns (Y, Z, AA — 18 KB)
  that no field referenced, so it showed no curve on any step. Nothing flags an
  unreferenced variable column. Worth a check.
- **The 27th column is `AA`.** Verified against `BEG_4e_3_1_TB26.json`.

## Two content rules confirmed this session

**Prefer removing a dotted function name at source over twinning it.** `pnorm(z,
lower.tail=FALSE)` needs a spoken twin because SRE says "lower period tail" and
§3b says the Builder cannot fix a dotted name. But the Function Finder teaches
plain `pnorm(x, mean, sd)`, so writing the right tail as `1 - pnorm(z)` matches
the FF, removes the pronunciation problem entirely, and matches how Excel,
Minitab, SPSS and JMP already do it in the same card set. Twin only when the
tool genuinely has no undotted route.

**One technology pointer per Solution.** Five 6.3 questions carried both
"Find it using a table or technology:" and "You may also use technology." before
the widget. Elite's CQ3/CQ4 keep only the lead-in. Note that
`validate_format_b.py` string-matches the literal house sentence, so the correct
state now produces a benign warning on every question that has it.

**A method note closes the widget.** The table-vs-technology tolerance note
("either value is accepted") goes AFTER the panels as a sibling, not before them
— the student should meet both methods before being told they can disagree.

## See also

`2026-08-20_div-spacing-checker.md` — why the `<br />` / `<div>` rule kept
breaking (three meanings for one token, a 94% false-positive warning), and why
that checker is report-only.
