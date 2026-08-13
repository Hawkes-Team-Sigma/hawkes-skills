# Data schemas

## 1. Scraped question JSON (input — from the Tampermonkey scraper)

Either a single object or an array of question objects. The app keeps any question
that has a `name` and a non-empty `steps` array. Relevant fields per question:

```
{
  "name":      "Question name",
  "difficulty":"Low | Medium | High",        // optional
  "folder":    "... Ch.3 ...",               // used for chapter detection
  "answerType":"MC | FR",                     // optional
  "steps": [                                   // ≥1 step; multi-step = multiple entries
    {
      "questionStatement": "stem (may contain \\variable[..][A], @Expression[n], HTML)",
      "questionTemplate":  "alt of the above",
      "answers": [
        { "text": "resolved/template text", "_template": "raw template",
          "isCorrect": true,  "credit": 100, "explainError": "per-answer EE text" },
        { "text": "...",                    "isCorrect": false, "credit": 0,
          "explainError": "Remember that ... You may want to check your work and try again." }
      ],
      "hint":         "hint text",
      "solution":     "solution text (uses 'we')",
      "explainError": "General EE text",
      "stepByStep":   [ { "instruction": "...", "answers": [...] } ]   // optional
    }
  ],
  "variables":   [ { "name": "x", "set": [ ["row1col1","row1col2"], ... ] } ],
  "iterations":  [ { "iteration":1, "questionStatement":"...", "correctAnswers":[...],
                     "iterationValues": { "x[A]": "5", ... } } ],
  "expressions": [ { "index": 0, "value": "\\LaTeX" } ],
  "visuals":     [ { "ariaLabel": "alt text", ... } ]                  // optional
}
```

You generally review using **iteration 1** resolved values. `iterations[0]` (or the
`variables[0].set` rows) give the per-iteration values. Treat `[VARIABLIZED]` content as
adapting automatically per iteration.

The build script passes the **raw file text** straight into the app's own
`parseJSON()` — you do NOT need to transform or resolve anything for rendering. You only
read the JSON to produce the review.

## 2. reviews JSON (output — you write this)

An object keyed by the **0-based question index** (string keys are fine). One entry per
question you reviewed.

```json
{
  "0": {
    "verdict": "fail",
    "notes": "",
    "aiResults": {
      "copy_all": {
        "summary": "2-3 sentences naming the exact field, the exact wrong text, and the fix.",
        "verdict": "fail",
        "items": [
          {"idx": 0, "status": "pass", "note": ""},
          {"idx": 1, "status": "na",   "note": "Requires QB platform access."},
          {"idx": 13,"status": "fail", "note": "GEE opens with \"The answer you submitted is incorrect.\" — update to open with \"Remember that…\" and close with \"You may want to check your work and try again.\""}
        ]
      },
      "qb_all":  { "summary": "...", "verdict": "pass", "items": [ ...15 items... ] },
      "sme_all": { "summary": "...", "verdict": "flag", "items": [ ...19 items... ] },
      "a11y_all": { "summary": "...", "verdict": "fail", "items": [ ...18 items... ] }
    },
    "iterCheckResult": { ... optional, see below ... }
  }
}
```

### aiResults rules
- Keys are exactly `copy_all`, `qb_all`, `sme_all`, `a11y_all`.
- `a11y_all` is created by `build_report.py` if you leave it out, and its
  eight auto rows (idx 0, 1, 2, 4, 7, 8, 9, 11) are overwritten from a scan
  of the markup regardless of what you write. Statuses may be `pending` for
  human rows not yet reviewed.
- `items` length must match the checklist: **copy = 25, qb = 19, sme = 19**, with
  `idx` running 0..N-1 in the order listed in `review_rubric.md`. The app maps each
  `idx` to that flat position, so order and count must be exact.
- `status` ∈ `pass | fail | na`. (`flag` is used at the verdict level, not per item.)
- `note`: required for `fail` (quote exact text + the fix), brief/empty for pass/na.
- Optional `flagged_iterations`: array of 1-based iteration numbers, only for
  iteration-specific fails. Omit otherwise.
- `verdict` per role: fail if any item fails; flag if uncertain; else pass.
- The top-level question `verdict` = worst of the four role verdicts.

### iterCheckResult (optional — include only if you do the iteration quality check)
```json
{
  "overallVerdict": "pass",
  "summary": "2-3 sentences.",
  "iterResults": [
    {"iter":1, "status":"pass", "difficulty":"Medium",
     "difficultyReason":"1 sentence", "note":""}
  ],
  "difficultySummary": {"dominant":"Medium","low":[],"medium":[1],"high":[],"note":"1 sentence"},
  "plausibilityIssues": [],
  "issues": []
}
```
**SD-to-mean ratio:** when the question models a non-negative quantity with an explicit
mean and SD, list any iteration with `SD > mean/3` in `plausibilityIssues` (e.g.
`"sd/mean = 0.50 (iter 1); P(X<0) ≈ 2.4%"`) and flag that iteration's `note`. Use
`scripts/sd_ratio_check.py` to compute it. See `review_rubric.md` → "SD-to-mean ratio".

Provide exactly one `iterResults` entry per iteration. `status` ∈ `pass|fail|flag`;
pass notes must be `""`; fail notes are one sentence citing the specific column+value.
If you skip the iteration check, omit `iterCheckResult` entirely — the app handles its
absence.
```
