# Input Schema - scraped Hawkes QB question JSON

A single object or an array of question objects. Evaluate any question that has a
`name` and a non-empty `steps` array. Relevant fields:

```
{
  "name":      "Question name",                 // -> Question ID
  "difficulty":"Low | Medium | High",           // optional source tag (context only)
  "folder":    "... Ch.3 ...",                  // chapter detection
  "answerType":"MC | FR",                       // MCQ vs free-response (drives Q)
  "note":      "preview_disabled_skipped",      // if present -> skipped record
  "steps": [
    {
      "questionStatement": "stem (may contain \\variable[..][A], @Expression[n], HTML)",
      "answers": [
        { "text": "...", "isCorrect": true,  "credit": 100, "explainError": "..." },
        { "text": "...", "isCorrect": false, "credit": 0,   "explainError": "..." }
      ],
      "hint": "...", "solution": "...", "explainError": "...",
      "stepByStep": [ { "instruction": "...", "answers": [...] } ]   // optional
    }
  ],
  "variables":  [ { "name": "x", "set": [ ["...","..."], ... ] } ],
  "iterations": [ { "iteration":1, "questionStatement":"...", "iterationValues": {...} } ],
  "expressions":[ { "index":0, "value":"\\LaTeX" } ],
  "visuals":    [ { "ariaLabel": "alt text" } ]   // optional
}
```

Evaluate on **iteration 1** resolved values. Count `steps` (and `stepByStep` entries)
for the S* step count. Use `answerType`/answer shape to decide MCQ vs FR for Q.
Apply the variable-content rule: never penalize blank slots, "00000000" placeholders,
or "Lower Bound:"/"Upper Bound:" labels.
