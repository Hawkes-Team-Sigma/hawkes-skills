# Data schemas (Calculus)

## 1. Scraped question JSON (input — from the Tampermonkey scraper)

Either a single object or an array of question objects. The app keeps any question
that has a `name` and a non-empty `steps` array. Relevant fields per question:

```
{
  "name":      "Question name",
  "difficulty":"Low | Medium | High",         // optional
  "folder":    "... Calculus Ch.5 ...",        // used for context
  "answerType":"MC | FR",                       // optional
  "steps": [                                    // ≥1 step; multi-step = multiple entries
    {
      "questionStatement": "stem (may contain \\variable[..][A], @Expression[n], HTML)",
      "answerType": "FR | MC",
      "answers": [
        { "text": "resolved/template text", "_template": "raw template",
          "isCorrect": true,  "credit": 100, "explainError": "per-answer EE text" },
        { "text": "...",                    "isCorrect": false, "credit": 0,
          "explainError": "Per-answer EE … You may want to check your work and try again." }
      ],
      "hint":         "hint text",
      "solution":     "solution text (uses 'we')",
      "explainError": "General EE text",
      "stepByStep":   [ { "instruction": "...", "answers": [...], "solution": "..." } ]  // optional
    }
  ],
  "variables":   [ { "name": "var", "set": [ ["row1col1","row1col2"], ... ] } ],
  "iterations":  [ { "iteration":1, "correctAnswers":[...],
                     "iterationValues": { "var[A]": "5", ... } } ],
  "expressions": [ { "index": 0, "value": "\\LaTeX" } ],
  "visuals":     [ { "xml": "...", "ariaLabel": "alt text" } ],       // optional
  "_desmosGraphs": [ { "index": 0, "graphId": "...", "width": 480, "height": 360,   // Collector v4.36+
                       "viewport": {"xmin":-11,"xmax":11,"ymin":-8,"ymax":8},
                       "expressions": [ {"type":"expression","id":"v_{varA}",
                                         "latex":"v_{varA}=[1,-2,3][v_{varIndex}]"},
                                        {"type":"expression","id":"1",
                                         "latex":"f\\left(x\\right)=\\frac{v_{varB}}{x-v_{varA}}"},
                                        {"type":"expression","latex":"x=v_{varA}","lineStyle":"DASHED"} ] } ]
}
```

Read the WORDING on **iteration 1** resolved values, but check the MATH in every
iteration: `iterations` (or the `variables[0].set` rows) give the per-iteration values,
and the calculator covers them all. Never judge the math from iteration 1 alone. Treat `[VARIABLIZED]` content as
adapting automatically per iteration.

The build script passes the **raw file text** straight into the app's own `parseJSON()`,
so you do NOT need to transform or resolve anything for rendering. You only read the JSON
to produce the review.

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
          {"idx": 0,  "status": "pass", "note": ""},
          {"idx": 9,  "status": "na",   "note": "Whitespace check — verify visually in QB."},
          {"idx": 12, "status": "fail", "severity": "critical", "note": "[Critical] Per-answer EE for answer 2 is missing the closing \"You may want to check your work and try again.\" line."}
        ]
      },
      "qb_all":  { "summary": "...", "verdict": "pass", "items": [ ...17 items... ] },
      "sme_all": { "summary": "...", "verdict": "flag", "items": [ ...15 items... ] }
    },
    "iterCheckResult": { ... optional, see below ... }
  }
}
```

### aiResults rules
- Keys are exactly `copy_all`, `qb_all`, `sme_all`, `a11y_all`.
- `items` length must match the checklist: **copy = 20, qb = 17, sme = 15, a11y = 19**, with
  `idx` running 0..N-1 in the order listed in `review_rubric.md`. The app maps each
  `idx` to that flat position, so order and count must be exact.
- `status` ∈ `pass | fail | na` (`pending` = not yet read; the build creates the
  accessibility lane with `pending` rows when you leave it out, and a pending row
  keeps the lane from passing). (`flag` is used at the verdict level, not per item.)
- `severity` (fail items only) ∈ `urgent | critical | moderate | minor` — see the
  Severity Tagging section of `review_rubric.md`. Also prefix the `note` with the tier
  in brackets (e.g. `[Urgent] …`) so it shows in the baked report. Pass/`na` items omit
  `severity`.
- `note`: required for `fail` (tier prefix + quote exact text + the fix), brief/empty for
  pass/na.
- **Calculator rows.** SME idx 1, 5, 6, 8, 9, 14 and QB idx 2 and 8 are written by the
  calculator when `build_report.py` runs (see "Iteration math verification" in
  `review_rubric.md`). Write your own judgement in them as usual: a calculator finding
  replaces your row with a fail; a clean calculator row replaces a pass or `na` with a
  pass, and never replaces your fail. Always mark **SME idx 14** `na`; the build fills it.
- Optional `flagged_iterations`: array of 1-based iteration numbers, only for
  iteration-specific fails. Omit otherwise.
- `verdict` per role: fail if any item fails; flag if uncertain; else pass.
- The top-level question `verdict` = worst of the four role verdicts.

### iterCheckResult (written by the build; you may add difficulty)

`build_report.py` writes `overallVerdict`, `summary`, each row's `status` and `note`,
`issues` and `mathPlausibilityIssues` from the calculator. If you include an
`iterCheckResult`, only `difficulty`, `difficultyReason`, `difficultySummary` and
`plausibilityIssues` are kept. The shape:
```json
{
  "overallVerdict": "pass",
  "summary": "2-3 sentences.",
  "iterResults": [
    {"iter":1, "status":"pass", "difficulty":"Medium",
     "difficultyReason":"Fractions appear in the intermediate integration-by-parts step.", "note":""}
  ],
  "difficultySummary": {"dominant":"Medium","low":[],"medium":[1],"high":[],"note":"1 sentence"},
  "plausibilityIssues": [],
  "issues": []
}
```

**Calculus difficulty scale:** `Low` = whole numbers, clean arithmetic; `Medium` =
fractions in intermediate steps; `High` = complex fractions throughout, multi-technique.
Same structure across iterations ⇒ same rating.

Provide exactly one `iterResults` entry per iteration. `status` ∈ `pass|fail|flag`;
pass notes must be `""`; fail notes are one sentence citing the specific column+value.
If you are not rating difficulty, omit `iterCheckResult`; the build creates it.
