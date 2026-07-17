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
   platform rules, chapter-specific stats rules, the **Chapter Content-Validity Layer** (variable type & probability model must match the chapter — e.g. Ch.6 normal questions must use a CONTINUOUS variable), and the **NEW EE/GEE wording rule**)
   and `reference/data_schema.md` (input + output shapes). The EE/GEE wording rule is
   the key recent change: EEs/GEEs must open with "Remember that…" (or similar) and
   close with "You may want to check your work and try again." — and you must FLAG any
   EE/GEE that still says "The answer you submitted is incorrect." or "It appears you…".

3. **Review each question.** For every question (0-based index), resolve iteration-1
   values and evaluate all three checklists:
   - `copy_all` — 22 items (idx 0–21)
   - `qb_all` — 15 items (idx 0–14)
   - `sme_all` — 19 items (idx 0–18) — also apply the **Chapter Content-Validity Layer**
     here; a variable-type / model mismatch for the chapter is an SME `fail`
   For each item produce `{idx, status (pass|fail|na), note}`. Quote exact text for
   every `fail`. Mark items that genuinely need QB platform access as `na`. Do not
   hedge — cite a specific value/field or pass. Set each role's `verdict` and the
   question's top-level `verdict` (worst of the three). Optionally add
   `iterCheckResult` for the per-iteration quality check.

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
