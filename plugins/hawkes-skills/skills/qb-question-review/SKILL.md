---
name: qb-question-review
description: >-
  Review scraped Hawkes QB statistics questions and produce the interactive
  "QB Proof Lab" HTML report — with the review baked in and NO API key required.
  Use when the user uploads or pastes the JSON from the Tampermonkey QB scraper
  and wants a proofreading report (Copy/Tutor, QB/Platform, SME/Stats checklists,
  verdicts, iteration switcher) that looks exactly like the existing app. Triggers:
  "review this QB question", "proof this question", "scraped question JSON",
  "QB proof lab report", "Hawkes question review".
---

# QB Question Review (no API)

Turn a scraped QB question JSON into the same interactive QB Proof Lab report the
user already uses — but with the proofreading review filled in by you, so **no
Anthropic/OpenAI API key is needed**. You ARE the reviewer that the old app used to
call over the API.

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

## Inputs
- The scraped question JSON (a single question or an array) from the Tampermonkey
  QB scraper — uploaded as a file or pasted into chat.

## Output
- A standalone `report.html` that opens the QB Proof Lab app with the question(s)
  loaded and your review pre-filled across the four role checklists, verdicts set,
  and (optionally) the iteration quality check. The API path is gone from the
  template entirely — no key banner, no model picker, no live call.

## Workflow

1. **Get the question JSON.** If pasted into chat, save it verbatim to
   `outputs/scraped.json`. If uploaded, use the uploaded file directly. Do not
   reformat or "fix" it — the report app parses the raw text itself.

1a. **Review the LESSON, not just the question.** Before anything else:
   ```bash
   python3 ../hawkes-beg-authoring-rules/scripts/check_lesson.py \
       "<...>/BEG4/json writer/Chapter N" 6_4
   ```
   It runs the house-rule checks over every question in the lesson and groups the
   findings **by rule**, marking any rule that fires across the lesson
   `LESSON-WIDE`.

   > **Why this is step one (2026-08-21).** Per-question review is how a whole
   > class of defects reached Elite in August 2026: each question looked fine or
   > merely warned, and nobody saw the same warning firing on 43 of them at once.
   > A rule firing on ONE question is a slip; the same rule firing across the
   > lesson is a rule nobody is enforcing. Only the grouped view tells them
   > apart — the run that introduced this script immediately surfaced 7 of 9
   > questions in 6.3 missing the "You may also use technology" sentence, which
   > had been dismissed as per-question noise for weeks.
   >
   > **Every warning group needs an explicit decision:** fix it across the
   > lesson, or write down why it does not apply. Do not carry a group forward
   > untriaged.

2. **Then run the validator on the question under review.**
   ```bash
   python3 ../hawkes-beg-authoring-rules/scripts/validate_format_b.py <question.json>
   ```
   Every ERROR is a finding; record it against the mapped checklist item rather
   than re-deriving it by eye. **WARNINGS are findings too** unless you can say
   why not — treating them as advisory is exactly what let the 2026-08-21 batch
   through. **A clean run is not a pass.** The validator has
   twice been the reason a defect shipped: an `aria-label` used to *suppress* its
   formula check (so ARIA-remediated files passed and correct ones failed), and it
   has no check
   for a bare numeral in prose (so `P(X = x)` and `0.75` sat in hints while it
   reported 0 errors). Treat 0 errors as "the mechanical checks passed", then
   review §11–§11g by reading the rendered text.

   **What the validator can see changed with Collector v4.18 (2026-08-11).** It
   used to be true that it "cannot see the QB platform settings in §12 and cannot
   judge the Header/Body split (§11d)" — because the scrape was lossy. It is not
   true any more:

   - **Step metadata round-trips in full** — `TextBoxSize`, `Tolerance`,
     `DecimalAccuracy`, `ShowPreviousStepAnswer`, `AnswerOrder`, `Separator`,
     `ShuffleSetOfValues`, `RequireUnsimplifiedCheck`, `Evaluation`,
     `EvaluateAs`, plus per-answer `tolerance`/`decimalAccuracy`/`credit`. Three
     of §12's four rules are therefore checkable from the JSON, not "platform
     access required".

     **The key set depends on the step's `answerType` — an absent key is not a
     defect.** A `freeResponse` step carries ~15 keys including `TextBoxSize`,
     `Tolerance` and `DecimalAccuracy`; a `multipleChoice` step carries ~7 and
     legitimately has none of those three (10.5.PCN16 step 0 is MC, steps 1–2
     are FR). Judge `TextBoxSize` only on FR steps.
   - **The Header/Body split is authoritative.** QB stores each tutor field as
     two textareas and v4.18 joins them with the canonical divider, so §11d is a
     judgement the validator CAN make.

   Mark a §12 item `na` only when the setting genuinely is not in the scrape
   (answer-order locking is the one that still needs the editor). Do not mark it
   `na` out of habit.

   None of this weakens the paragraph above: a clean run is still not a pass. The
   §5b div regex demanded one exact `style` string and so matched **nothing** for
   its entire life while reporting clean — a check that has never fired looks
   identical to a check that passes.

2b. **Read the rubric.** Read `reference/review_rubric.md` (the four role checklists,
   platform rules, chapter-specific stats rules, the **Chapter Content-Validity Layer** (variable type & probability model must match the chapter — e.g. Ch.6 normal questions must use a CONTINUOUS variable), the **NEW EE/GEE wording rule**, and the **Accessibility / Expression Builder
   standards §11–§11g** — ARIA is a NOTE, not a requirement and not a fail (QB
   stores it; it just is not the fix — corrected 2026-08-12), every mathematical
   string including bare numerals goes through the Expression Builder, data-table
   values and captions are MathML while reference lookup tables stay plain; note
   §11d's "the collector flattens the divider" no longer applies to scrapes taken
   with **Collector v4.18 or later** — the split is authoritative and a
   re-scrape/reload round trip is byte-identical)
   and `reference/data_schema.md` (input + output shapes). **The EE/GEE wording rule
   was SCOPED on 2026-08-12 — read it before applying it.** The "Remember that…"
   opening is a **per-answer EE** rule only. A General Explain Error opens
   "You may have made a mistake in one of the following:" and must **not** be failed
   for lacking "Remember that…" — that misreading produced a false finding against a
   correct 3.3.TB5. A one-formula free-response GEE may use the definition form
   instead (definition, centred formula, what each variable is); a GEE that mixes a
   list with a formula or a "Remember that" rule is a finding (Elite, 2026-11-10).
   Both EEs and GEEs still close with "You may want to check your
   work and try again.", and you must FLAG either that still says "The answer you
   submitted is incorrect." or "It appears you…".

3. **Review each question.** For every question (0-based index), resolve iteration-1
   values and evaluate all four checklists:
   - `copy_all` — 25 items (idx 0–24)
   - `qb_all` — 19 items (idx 0–18)
   - `sme_all` — 19 items (idx 0–18) — also apply the **Chapter Content-Validity Layer**
   - `a11y_all` — 19 items (idx 0–18) — **Accessibility.** Nine rows are
     auto-filled from the markup by `build_report.py` (rows 0, 1, 2, 4: aria-label,
     lone aria-hidden, sup/sub pairing, en-dash ranges; rows 7, 8, 9, 11: the SVG
     shape, ids and entities, plus image alt text on row 7; row 12: shaded regions
     and label contrast), so write the other ten and leave the auto rows to the
     scanner — it overwrites them. (Before 2026-10-22 three of these checks wrote to
     rows 17 and 18, under the wrong checklist text.) If you omit the lane entirely the scanner creates it,
     which is deliberate: a question cannot silently skip accessibility.
     here; a variable-type / model mismatch for the chapter is an SME `fail`
   For each item produce `{idx, status (pass|fail|na), note}`. Quote exact text for
   every `fail`. Mark items that genuinely need QB platform access as `na`. Do not
   hedge — cite a specific value/field or pass. Set each role's `verdict` and the
   question's top-level `verdict` (worst of the three). Optionally add
   `iterCheckResult` for the per-iteration quality check.

3b. **Inline-CSS check (mandatory when the question carries a `<style>` block, a
   click-to-reveal, or a tab widget).** Per engineering's 2026-07-27 ruling,
   custom CSS is **not an engineering-supported path** — QC is ours. Read
   `hawkes-qb-method-blocks/references/CSS_POLICY.md`, then record these as
   **QB checklist findings**:

   - **`fail` — gating (the hard rule).** Any reveal, tab, or `display:none`
     container in a **pre-answer** field (`questionStatement`, `questionHeader`,
     `steps[].questionStatement`, `questionTemplate`, `directions`, answer text)
     that hides a data table, figure, or values the student needs to answer. *CSS
     may enhance content, never gate it.* Resolve `@Variable.var[X]` references
     before clearing a stem — a `<style>` block can arrive through a variable —
     and remember `questionHeader` / `questionTemplate` usually mirror the stem.
   **First, establish the field.** Print and export cover **student-facing content
   only**. `questionStatement` / `questionHeader` / `questionTemplate` /
   `steps[].questionStatement` / `directions` / answer text **do** print and **do**
   go to Word export. `solution` / `stepByStep` / `hint` / `explainError` render on
   the tutor page and **do not print and do not export**. A widget in a tutor field
   therefore has **no print/export exposure** — do not raise export findings
   against it. Its risks are on-screen collision, future server-side sanitization,
   and maintenance.

   - **`fail` — `<details>` / `<summary>` in a STEM only.** It does not survive
     Word export and prints closed, so anything inside is lost from student-facing
     content. In a **tutor** field it renders fine and is in fact the lowest-risk
     reveal available — native HTML, no `<style>` block, no class names — so do
     **not** fail it there. Verified on the live student view 2026-07-27
     (`BEG 3e 3.2.PCN2`); the older "stripped by the student renderer" reading is
     retired, and applying it produced false findings against the 14 BEG3 PCN
     glossaries, which are correct as built.
   - **`fail` — class naming.** Any class not `qbx-` prefixed and scoped to a
     container div; any reuse of `card`, `btn`, `badge`, `collapse`, `fade`,
     `show`, `active`, `hidden`, `d-none` or names derived from them
     (`collapse-label`, `collapse-content`); bare tag selectors; `*` / `:root` /
     `:has()`; unprefixed `@keyframes`; `@import`; external `url()`;
     `position:fixed`; large `z-index`; styling on `qml_*` or `hotword`. Platform
     classes (`btn`, `btn-default`, `data-table`, `qml_*`) are exempt.
   - **`fail` — missing `@media print` on a STEM-resident reveal only.** Without it
     the paper test renders the unrevealed state. In a tutor field its absence is
     **not** a finding (that content never prints).
   - **Note, don't fail — `!important`.** Flag the count and recommend container
     scoping, but don't fail on it alone; the portal's global CSS is mid Bootstrap
     4 → 5 migration and `!important` may currently be load-bearing.
   - **Export exposure — only for stem-resident CSS.** There, Word export drops
     CSS entirely, flattens inline SVG to a static image, dumps every reveal panel
     in raw markup order, and can render the `<style>` block as **visible text**;
     `@media print` does **not** help Word. State in the finding that the author
     owes the **four-place check** — student view, paper-test print preview, Word
     export, styles disabled — before SME sign-off. For a **tutor-field** widget
     the owed check is **two places**: student view and styles disabled.

4. **Write `reviews.json`** to `outputs/reviews.json`, keyed by question index,
   following `reference/data_schema.md` exactly (item counts and idx order must match
   the checklists, or the report will misalign rows).

5. **Build the report:**
   ```bash
   python3 scripts/build_report.py \
     --questions outputs/scraped.json \
     --reviews   outputs/reviews.json \
     --out       outputs/report.html
   ```
   The script validates structure and warns about mismatched item counts. Fix any
   warnings, then rebuild.

6. **Present** `outputs/report.html` to the user with `present_files`. Keep the
   summary short — the report speaks for itself.

## Notes
- The report keeps full interactivity: role dropdown, verdict buttons, iteration
  switcher, findings panel, CSV/Report export. What was removed (2026-08-12) is the
  whole live-API path — key banner, model picker, Azure config, `callAPI`,
  `buildPrompt`, `buildIterCheckPrompt`, and the AI runner functions — about 80 KB,
  27% of the template. Every renderer that displays baked review data is untouched.
  If a checklist or iteration check has no baked result, the card now says so
  instead of offering a dead "Run" button.
- For many questions, review them all into one `reviews.json` and build a single
  report (the sidebar lists every question with its verdict badge).
- **Three renderer fixes, 2026-08-12.** All three were pre-existing; the first one
  hid the other two.
  1. `parseJSON` ran `Object.values()` on a single-question scrape — the
     Collector's normal output — which exploded the question into its property
     values, and the filter on the next line then dropped all of them. The report
     showed an empty sidebar with **no error**. A bare question object is now
     recognised and wrapped. Reports built before this date are blank; rebuild them.
  2. A multi-step question keeps its scenario at question level
     (`questionHeader`); each step's statement is only that step's part. The card
     rendered only `step.questionStatement`, so on all 221 multi-step questions the
     scenario — often the data table the question depends on — was invisible. It
     now renders as its own collapsible **Scenario** card, and the step card is
     retitled "This Step".
  3. **Every free-response answer rendered blank.** `text` is the
     multiple-choice field; an FR answer carries `value` with `prefix`/`suffix`
     (the literals QB prints either side of the input box). The renderer read only
     `text`/`_template`, so FR questions showed a ✓ with nothing beside it and 0%
     rows with just "credit: 0%". Now composed as prefix + value + suffix. An
     answer with genuinely no value in the scrape says so rather than rendering
     an empty row that looks like a rendering bug.
  4. The iteration table is capped at 360 px with a sticky header and carries
     **Expand** / **Hide** buttons.
- The **Manual Checklist** card (checkboxes per item, plus the Notes box and the
  Findings panel) is how a reviewer records their own observations against the
  rendered question. It needs no baked review.
- `scripts/` paths are relative to this skill directory; run the build from here.
