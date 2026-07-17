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
  loaded and your review pre-filled across the three role checklists, verdicts set,
  and (optionally) the iteration quality check. The API banner is hidden.

## Workflow

1. **Get the question JSON.** If pasted into chat, save it verbatim to
   `outputs/scraped.json`. If uploaded, use the uploaded file directly. Do not
   reformat or "fix" it — the report app parses the raw text itself.

2. **Read the rubric.** Read `reference/review_rubric.md` (the three role checklists,
   platform rules, and the **calculus-specific rules** — solution step-by-step math
   consistency, u/du and chain-rule consistency, broken-graph detection, variablized-
   content rule, and the iteration math-verification rules) and `reference/data_schema.md`
   (input + output shapes and the exact per-role item counts).

3. **Review each question.** For every question (0-based index), resolve iteration-1
   values and evaluate all three checklists:
   - `copy_all` — 20 items (idx 0–19) — Copy / Tutor / Pedagogy
   - `qb_all`  — 17 items (idx 0–16) — QB / Platform / Technical
   - `sme_all` — 15 items (idx 0–14) — SME / Math Integrity
   For each item produce `{idx, status (pass|fail|na), note}`, and for every `fail`
   add a `severity` (`urgent|critical|moderate|minor`) and prefix the note with that
   tier in brackets — see the Severity Tagging section of the rubric. Quote exact text
   for every `fail`. Mark items that genuinely need QB platform access as `na` (and SME
   idx 14, which the app computes automatically). Do not hedge — cite a specific
   value/field/step or pass. Set each role's `verdict` and the question's top-level
   `verdict` (worst of the three). Optionally add `iterCheckResult` for the per-iteration
   math + difficulty check.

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
  switcher, findings panel, CSV/Report export. Only the live API call is removed.
- For many questions, review them all into one `reviews.json` and build a single
  report (the sidebar lists every question with its verdict badge).
- `scripts/` paths are relative to this skill directory; run the build from here.
