# Output Schema - evaluations.json (you write this)

An object with a `questions` array, one entry per input question, in input order.

```json
{
  "meta": { "title": "Question Evaluation", "source": "questions.json" },
  "questions": [
    {
      "question_id": "Ch3 - Sample Standard Deviation",
      "skipped": false,
      "quality_score": 9,
      "quality_rationale": "Stem is unambiguous and notation is correct; ...",
      "udl_score": 8,
      "udl_rationale": "Accessible language; the data table lacks a caption ...",
      "gaise": "Analyze",
      "gaise_rationale": "Student computes a summary statistic (SD) ...",
      "skill_objective": "Calculate the sample standard deviation of a data set",
      "bloom": 3,
      "cognitive_type": "application",
      "question_type": "procedural",
      "lod_agent": 1,
      "lod_instructional": 1,
      "lod_rationale": "Single computation type, 2 steps, no interpretation -> Medium.",
      "lod_breakdown": { "C":1, "S":1, "M":0, "D":0, "R":0, "Q":0, "K":0,
                         "scaffold_discount": false, "base_score": 0.40 }
    }
  ]
}
```

## Field rules
- `question_id` - from `name`. Required, non-empty.
- `skipped` - true only for preview_disabled / empty-steps records. When true, set both
  scores to 0, all classification strings to "N/A", both LOD ints to null, and every
  rationale to "Record skipped - preview_disabled."
- `quality_score`, `udl_score` - integers 0-10.
- `gaise` - one of Analyze | Collect | Formulate | Interpret.
- `skill_objective` - starts with an APPROVED verb; never an excluded verb.
- `bloom` - integer 1-6.
- `cognitive_type` - understanding | application | reasoning.
- `question_type` - procedural | conceptual | mixed.
- `lod_agent`, `lod_instructional` - integers 0/1/2 (null only if skipped).
- `lod_breakdown` - the C/S/M/D/R/Q/K component scores actually used. `S` and `M` are the
  ADJUSTED S* and M* values. `scaffold_discount` is the boolean you applied. `base_score`
  is your computed Base Score. The build script recomputes base_score from the components
  and warns if it disagrees with your `lod_agent` mapping.

All rationales: 1-2 sentences, cite the specific field/value, no markdown.
