---
name: qb-question-review-calculus
description: >-
  Review scraped Hawkes CALCULUS QB questions and produce the interactive
  "QB Proof Lab" HTML report — with the review baked in and NO API key required.
  Use when the user uploads or pastes the JSON from the Tampermonkey QB scraper
  for a calculus question (derivatives, integrals, limits, series) and wants a
  proofreading report (Copy/Tutor, QB/Platform, SME/Math checklists, verdicts,
  iteration switcher) that looks exactly like the existing app. This is the
  CALCULUS counterpart to qb-question-review (statistics). Triggers:
  "review this calculus question", "proof this calc question", "calculus proof
  lab report", "scraped calculus question JSON", "calc QB review".
---

# QB Question Review — Calculus (no API)

Turn a scraped **calculus** QB question JSON into the same interactive QB Proof Lab
report the user already uses — but with the proofreading review filled in by you, so
**no Azure/Anthropic/OpenAI API key is needed**. You ARE the reviewer that the old
calculus app used to call over the API.

This is the sibling of `qb-question-review` (statistics). Same mechanism and same
report app; the **checklists, item counts, and subject-matter rules are different**
because the topic is calculus, not statistics.

## Inputs
- The scraped question JSON (a single question or an array) from the Tampermonkey
  QB scraper — uploaded as a file or pasted into chat.

## Output
- A standalone `report.html` that opens the QB Proof Lab app with the question(s)
  loaded and your review pre-filled across the four role checklists, verdicts set,
  and the iteration quality check filled by the calculator. The API banner is hidden.

## The calculator does the math (added 2026-10-22)

The reviewer used to be told the answer column is right "by construction" and to look
only for a wrong answer typed the same as the key. It missed real errors that way.
`scripts/calc_iter_check.py` now recomputes every iteration with SymPy: the stem's
integral against the key, every line of the solution's working against the next, u and
du, roots, the final line, wrong answers equal to the key or inside its tolerance, two
equal wrong answers, undefined answers and ±1 display. `build_report.py` runs it and
writes its results into the math rows (SME 1, 5, 6, 8, 9, 14 and QB 2, 8) and the
Iteration Quality Check. It reads both scrape formats: the Collector's (iteration rows
included) and the writer format from "Copy as Writer" / the batch zip
(`hawkes_writer_*.json`, `*_writer.json`), whose iterations it rebuilds from the
variable table. Writer-format scrapes carry the Tolerance, so tolerance is checked. Claude reports its results; Claude does not re-derive them by
eye. Needs `pip install sympy antlr4-python3-runtime==4.11` (exactly 4.11).

## Workflow

1. **Get the question JSON.** If pasted into chat, save it verbatim to
   `outputs/scraped.json`. If uploaded, use the uploaded file directly. Do not
   reformat or "fix" it — the report app parses the raw text itself.

2. **Run the calculator first.**
   ```bash
   pip install sympy antlr4-python3-runtime==4.11   # once per session
   python3 scripts/calc_iter_check.py outputs/scraped.json
   ```
   Every finding is a fail in the row the rubric's table names; quote it in the note
   with its iterations. **A clean run is a floor, not a pass.** It prints how many
   solution lines it could read ("solution sides read 196 of 364"); check the unread
   lines, and every graph or text answer (NA, labeled points, intervals off a graph,
   multiple-choice statements), yourself by computing them in code for every
   iteration, never by eye on iteration 1. If it says tolerance is "not in this
   scrape", say so in QB row 8's note and ask for a re-scrape with the current
   collector.

3. **Read the rubric.** Read `reference/review_rubric.md` (the four role checklists,
   platform rules, and the **calculus-specific rules** — solution step-by-step math
   consistency, u/du and chain-rule consistency, broken-graph detection, variablized-
   content rule, and the iteration math-verification rules) and `reference/data_schema.md`
   (input + output shapes and the exact per-role item counts).

4. **Review each question.** For every question (0-based index), resolve iteration-1
   values and evaluate all four checklists:
   - `copy_all` — 20 items (idx 0–19) — Copy / Tutor / Pedagogy
   - `qb_all`  — 17 items (idx 0–16) — QB / Platform / Technical
   - `sme_all` — 15 items (idx 0–14) — SME / Math Integrity
   - `a11y_all` — 19 items (idx 0–18) — **Accessibility** (added 2026-10-22, the same
     lane as the statistics reviewer). Nine rows are filled by the build's scan of the
     markup; write the other ten. A lane you skip is created with `pending` rows and
     cannot pass, so a question cannot silently skip accessibility.
   For each item produce `{idx, status (pass|fail|na), note}`, and for every `fail`
   add a `severity` (`urgent|critical|moderate|minor`) and prefix the note with that
   tier in brackets — see the Severity Tagging section of the rubric. Quote exact text
   for every `fail`. Mark items that genuinely need QB platform access as `na` (and SME
   idx 14, which the calculator fills). Do not hedge — cite a specific
   value/field/step or pass. Set each role's `verdict` and the question's top-level
   `verdict` (worst of the four). Optionally add `iterCheckResult` with a difficulty
   rating per iteration; the build writes the status and notes.

5. **Write `reviews.json`** to `outputs/reviews.json`, keyed by question index,
   following `reference/data_schema.md` exactly (item counts and idx order must match
   the checklists, or the report will misalign rows).

6. **Build the report:**
   ```bash
   python3 scripts/build_report.py \
     --questions outputs/scraped.json \
     --reviews   outputs/reviews.json \
     --out       outputs/report.html
   ```
   The script runs the calculator again and merges it (a calculator finding always
   wins; a clean calculator row never overwrites a fail you wrote), then validates
   structure and warns about mismatched item counts. Fix any warnings, then rebuild.
   It stops if SymPy is missing; `--no-calculator` builds without it, and the report
   then has no math check across iterations, so say that to the user.

7. **Present** `outputs/report.html` to the user with `present_files`. Keep the
   summary short — the report speaks for itself.

## The report's look (2026-10-22)

Quiet and close to what the student sees: neutral page, one blue accent, math without
boxes, the correct answer marked by a green edge and ✓, wrong answers by a grey ✕ with
"Show explain error". A blank variable cell renders as nothing, as in QB (it is how a
coefficient of 1 is hidden), never as 0 or a dash. Writer-format answers (value, prefix,
suffix) render; a multiple-choice Step-by-Step step lists its choices; the Solution and
GEE split header from body at the house `<br /> <br />` divider; the iteration table
fills its Correct Answer column from the key template when the scrape has no printed key.

## Notes
- The report keeps full interactivity: role dropdown, verdict buttons, iteration
  switcher, findings panel, CSV/Report export. Only the live API call is removed.
- For many questions, review them all into one `reviews.json` and build a single
  report (the sidebar lists every question with its verdict badge).
- `scripts/` paths are relative to this skill directory; run the build from here.
